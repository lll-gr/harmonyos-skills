#!/usr/bin/env python3
"""HarmonyOS 云测试 MCP server。

用途：skill 独立使用（无接入方）时，由 agent 通过 MCP 完成云测试全流程：
  上传签名包 → 查询云真机 → 创建 UX 检测任务 → 轮询状态 → 下载报告（按 skill 目录契约落盘）

端点行为说明：
  - 鉴权: X-API-Key 头（OAuth2 头 oauth2Token/teamId/productId 作为兼容模式保留）
  - x-gray-flag 会路由灰度环境导致 "app is not exist"，默认不携带
  - 任务完成判定看 status（3=已完成/4=已终止），已完成任务仍保留在任务列表
  - /device/available-list 的 data 直接是分组对象（deviceList 字段）

配置（环境变量）：
  HM_CLOUDTEST_BASE_URL       默认 https://connect-api.cloud.huawei.com
  HM_CLOUDTEST_AUTH_MODE      apikey | oauth2-static（默认 apikey）
  apikey:        HM_CLOUDTEST_API_KEY  apikey 值或 @文件路径（云测试控制台获取）
  oauth2-static: HM_CLOUDTEST_OAUTH2_TOKEN / HM_CLOUDTEST_TEAM_ID / HM_CLOUDTEST_PRODUCT_ID

工具面（供 skill 编排）：
  cloudtest_check_auth / upload_app / list_apps / list_devices /
  create_task / task_status / download_report / terminate_task
"""

from __future__ import annotations

import json
import os
import sys
import time
import uuid
from pathlib import Path

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
# 共享判定在 scripts/ 下（源码布局与安装布局均为同级目录）
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "scripts"))

from cloud_common import overview_is_clean  # noqa: E402
from cloudtest_api import (  # noqa: E402
    AuthProvider,
    CloudTestClient,
    CloudTestError,
    TaskNotFoundError,
    build_device_param,
)

PROTOCOL_VERSION = "2024-11-05"


def log(message: str) -> None:
    sys.stderr.write(f"[cloudtest-mcp] {message}\n")
    sys.stderr.flush()


# ---------------------------------------------------------------------------
# 启动配置
# ---------------------------------------------------------------------------

BASE_URL = os.environ.get("HM_CLOUDTEST_BASE_URL", "https://connect-api.cloud.huawei.com")
AUTH: AuthProvider | None = None
CLIENT: CloudTestClient | None = None
try:
    AUTH = AuthProvider.from_env()
    CLIENT = CloudTestClient(BASE_URL, AUTH)
except CloudTestError as err:
    # 不直接退出：server 仍可响应 initialize，但所有工具调用回报配置错误
    log(f"config error: {err}")

# 进程内设备缓存：list_devices 后供 create_task 复原 DeviceParam
DEVICE_CACHE: dict = {}


def require_client() -> CloudTestClient:
    if CLIENT is None:
        raise CloudTestError("MCP server 配置错误（凭据缺失），检查 HM_CLOUDTEST_* 环境变量")
    return CLIENT


# ---------------------------------------------------------------------------
# 工具实现
# ---------------------------------------------------------------------------

def check_auth() -> dict:
    require_client()
    probe = CLIENT.list_app_packages(page_size=1)
    return {"ok": True, "auth": AUTH.describe(), "baseUrl": BASE_URL,
            "probe": {"total": (probe or {}).get("total", 0)}}


def upload_app(args: dict, notify) -> dict:
    client = require_client()
    file_path = str(Path(args["filePath"]).resolve())
    file_name = os.path.basename(file_path)
    app_type = args.get("appType", 10)
    poll_max = args.get("pollMax", 30)
    poll_interval = args.get("pollIntervalMs", 3000) / 1000.0

    notify({"stage": "computing_hash", "message": "正在计算文件信息..."})
    sha256 = client.compute_file_sha256(file_path)
    file_size = os.path.getsize(file_path)

    notify({"stage": "getting_upload_link", "message": "正在获取上传链接..."})
    link = client.get_upload_link(file_name, file_size, sha256)

    notify({"stage": "uploading_file", "message": f"正在上传文件（{file_size // 1024} KB）..."})
    client.upload_file(file_path, link)

    notify({"stage": "submitting", "message": "正在提交上传..."})
    object_id = client.submit_upload_app(link["objectId"])
    result = {"objectId": object_id, "appName": file_name,
              "packageName": os.path.splitext(file_name)[0]}

    if not args.get("waitAnalysis", True):
        return {**result, "analysis": {"skipped": True}}

    for index in range(poll_max):
        notify({"stage": "waiting_analysis",
                "message": f"正在解析应用包（{index + 1}/{poll_max}）..."})
        time.sleep(poll_interval)
        poll = client.get_upload_result(object_id) or {}
        if poll.get("result"):
            # 解析完成后立即查询应用列表，取最新上传的一条补齐 appId 与应用记录；
            # 包名由云端从包内容解析，与文件名无关，不做文件名匹配
            try:
                apps = client.list_app_packages(app_type=app_type, page_size=10) or {}
                records = apps.get("records") or []
                latest = max(records, key=lambda r: r.get("uploadTime") or 0, default=None)
                if latest is not None:
                    result["appId"] = latest["id"]
                    result["appRecord"] = {
                        "appName": latest.get("appName"),
                        "packageName": latest.get("packageName"),
                        "appVersion": latest.get("appVersion"),
                        "geApiLevel": latest.get("geApiLevel"),
                        "appType": latest.get("appType"),
                        "deviceKinds": latest.get("deviceKinds"),
                    }
            except CloudTestError as err:
                log(f"resolve appId after analysis failed: {err}")
            return {**result, "analysis": {"done": True, "step": poll.get("step")}}
        if poll.get("errorCode") not in (0, None):
            return {**result, "analysis": {
                "failed": True, "errorCode": poll.get("errorCode"),
                "message": poll.get("errorMessageCn") or poll.get("errorMessageEn")}}
    return {**result, "analysis": {"failed": True, "message": "应用包解析超时"}}


def list_apps(args: dict, notify=None) -> dict:
    client = require_client()
    data = client.list_app_packages(
        app_type=args.get("appType", 10),
        page_index=args.get("pageIndex", 1),
        page_size=args.get("pageSize", 10)) or {}
    return {
        "records": [{"id": r.get("id"), "appName": r.get("appName"),
                     "packageName": r.get("packageName"), "appVersion": r.get("appVersion"),
                     "geApiLevel": r.get("geApiLevel"), "appType": r.get("appType"),
                     "deviceKinds": r.get("deviceKinds"), "uploadTime": r.get("uploadTime")}
                    for r in data.get("records") or []],
        "total": data.get("total", 0), "pageIndex": data.get("pageIndex", 1),
        "pages": data.get("pages", 0),
    }


def list_devices(args: dict, notify=None) -> dict:
    client = require_client()
    data = client.get_available_devices(
        app_type=args.get("appType", 10),
        api_level=args.get("apiLevel"),
        device_kinds=args.get("deviceKinds") or [])
    # 查询成功后再替换缓存：create_task 只消费最近一次结果；查询失败保留既有缓存
    DEVICE_CACHE.clear()
    groups = []
    for device in data.get("deviceList") or []:
        DEVICE_CACHE[device["groupId"]] = device
        groups.append({
            "groupId": device["groupId"], "displayName": device.get("displayName"),
            "typeAlias": device.get("typeAlias"), "deviceKind": device.get("deviceKind"),
            "resolution": device.get("resolution"), "hosVersion": device.get("hosVersion"),
            "idleDeviceCount": device.get("idleDeviceCount"), "waitTime": device.get("waitTime"),
        })
    return {"groups": groups, "cached": len(DEVICE_CACHE)}


def create_task(args: dict, notify=None) -> dict:
    client = require_client()
    task_name = args.get("taskName") or f"skill_cloud_test_{uuid.uuid4().hex[:8]}"
    device_param_lists = []
    missing = []
    for group_id in args["groupIds"]:
        device = DEVICE_CACHE.get(group_id)
        if device is None:
            missing.append(group_id)
        else:
            device_param_lists.append([build_device_param(device)])
    if missing:
        raise CloudTestError(f"设备未在缓存中（先调用 cloudtest_list_devices）: {', '.join(missing)}")
    if not device_param_lists:
        raise CloudTestError("groupIds 不能为空")
    task_group_id = client.create_task(
        app_id=args["appId"], api_levels=[args["apiLevel"]],
        app_type=args.get("appType", 10), task_name=task_name,
        device_param_lists=device_param_lists)
    return {"taskGroupId": task_group_id, "taskName": task_name, "deviceGroups": args["groupIds"]}


# 状态语义：
#   status: 1=排队中 2=测试中 3=测试完成 4=测试失败 5=已终止 6=创建失败 8=终止中
#   终态集合 {3,4,5,6}；终态任务仍保留在任务列表中，不依赖列表移除判定完成。
#   测试失败/已终止不等于无数据：报告是否可下载由下载器按云端实际返回判定。
# resultStatus: 0=无结果（进行中） 1=通过 2=不通过 3=执行失败
TASK_STATUS_LABELS = {1: "排队中", 2: "测试中", 3: "测试完成", 4: "测试失败",
                      5: "已终止", 6: "创建失败", 8: "终止中"}
TASK_TERMINAL_STATUSES = {3, 4, 5, 6}
RESULT_STATUS_LABELS = {0: "", 1: "通过", 2: "不通过", 3: "执行失败"}


def task_status(args: dict, notify=None) -> dict:
    client = require_client()
    try:
        record = client.get_task_by_id(args["taskGroupId"], args.get("taskName"))
    except TaskNotFoundError:
        # 查不到 = 任务已归档移除，视为已结束，可尝试下载报告
        return {"found": False, "completed": True,
                "hint": "任务不在列表中（已归档），可直接下载报告"}
    status = record.get("status")
    result_status = record.get("resultStatus")
    return {
        "found": True,
        "completed": status in TASK_TERMINAL_STATUSES,
        "task": {
            "id": record.get("id"),
            "taskGroupName": record.get("taskGroupName"),
            "status": status,
            "statusLabel": TASK_STATUS_LABELS.get(status, f"状态{status}"),
            "resultStatus": result_status,
            "resultStatusLabel": RESULT_STATUS_LABELS.get(result_status, ""),
            "businessStatus": record.get("businessStatus"),
            "hasTerminationReport": record.get("hasTerminationReport"),
            "deviceCount": record.get("deviceCount"),
            "processedTestTaskCount": record.get("processedTestTaskCount"),
            "taskCount": record.get("taskCount"),
            "endTime": record.get("endTime"),
        },
    }


def _is_error_level(value) -> bool:
    """未通过（Error）级别判定：兼容数字形式（"1"/1）与文字形式（"error"）。"""
    return str(value).lower() in ("1", "error")


def _merge_problems(failed_items, warning_items) -> list:
    """合并未通过项（resultLevel=1）与警告项（resultLevel=2）。

    同一 (useCase, ruleNumber) 只保留一条：errorTask 按 taskId 归并，
    ruleLevel 以未通过优先（警告不覆盖未通过），count 取较大值。
    ruleLevel 取值形态：数字字符串 "1"=未通过、"2"=警告（与云端一致）。
    """
    merged: dict = {}
    for items in (failed_items, warning_items):
        for item in items or []:
            key = (item.get("useCase"), item.get("ruleNumber"))
            if key not in merged:
                merged[key] = dict(item)
                continue
            existing = merged[key]
            if _is_error_level(item.get("ruleLevel")):
                existing["ruleLevel"] = item["ruleLevel"]
            existing["count"] = max(existing.get("count") or 0, item.get("count") or 0)
            seen = {t.get("taskId") for t in existing.get("errorTask") or []}
            for task in item.get("errorTask") or []:
                if task.get("taskId") not in seen:
                    existing.setdefault("errorTask", []).append(task)
                    seen.add(task.get("taskId"))
    return list(merged.values())


def download_report(args: dict, notify=None) -> dict:
    """拉取报告并按 skill 目录契约落盘（<projectRoot>/.onemulti/cloud-test/<taskGroupId>/）。

    零问题（全部通过）时只落 overview.json；否则未通过项与警告项分别按
    resultLevel=1/2 查询并合并写入 problems.json，再下载各设备问题详情。
    """
    client = require_client()
    task_group_id = args["taskGroupId"]
    out_dir = Path(args["projectRoot"]).resolve() / ".onemulti" / "cloud-test" / task_group_id
    out_dir.mkdir(parents=True, exist_ok=True)

    errors = []
    overview = None
    try:
        overview = client.get_test_result(task_group_id)
    except CloudTestError as err:
        errors.append(f"overview: {err}")
    if overview is None:
        raise CloudTestError(f"下载报告失败: {'; '.join(errors) or '无返回'}")

    saved = ["overview.json"]
    (out_dir / "overview.json").write_text(
        json.dumps(overview, ensure_ascii=False, indent=2), encoding="utf-8")

    if overview_is_clean(overview):
        return {"dir": str(out_dir), "saved": saved}

    failed_items = warning_items = None
    for level in (1, 2):
        try:
            items = client.get_problem_overview(task_group_id, result_level=level)
        except CloudTestError as err:
            errors.append(f"problems(resultLevel={level}): {err}")
            continue
        if level == 1:
            failed_items = items
        else:
            warning_items = items
    if failed_items is None and warning_items is None:
        # 问题总览全部下载失败：数据未就绪，不伪装成零问题
        raise CloudTestError(f"问题总览下载失败: {'; '.join(errors) or '无返回'}")

    problems = _merge_problems(failed_items, warning_items)
    (out_dir / "problems.json").write_text(
        json.dumps(problems, ensure_ascii=False, indent=2), encoding="utf-8")
    saved.append("problems.json")
    for problem in problems:
        for task in problem.get("errorTask") or []:
            task_id = task.get("taskId")
            if not task_id:
                continue
            try:
                detail = client.get_problem_detail(task_group_id, task_id)
            except CloudTestError as err:
                log(f"getProblemDetail failed taskId={task_id}: {err}")
                continue
            if detail is not None:
                name = f"detail-{task_id}.json"
                (out_dir / name).write_text(
                    json.dumps(detail, ensure_ascii=False, indent=2), encoding="utf-8")
                saved.append(name)
    return {"dir": str(out_dir), "saved": saved}


def terminate_task(args: dict, notify=None) -> dict:
    client = require_client()
    return {"terminated": client.terminate_task(args["taskGroupId"])}


# ---------------------------------------------------------------------------
# 工具表（描述即 skill 编排的接口契约）
# ---------------------------------------------------------------------------

def _device_kind_note() -> str:
    return "0 手机 / 1 平板 / 15 折叠屏 / 19 三折叠 / 21 阔折叠"


TOOLS = [
    {"name": "cloudtest_check_auth",
     "description": "校验云测试凭据与连通性。apikey 模式下会探测应用列表接口。",
     "inputSchema": {"type": "object", "properties": {}, "additionalProperties": False},
     "handler": lambda args, notify: check_auth()},
    {"name": "cloudtest_upload_app",
     "description": ("上传应用包（.app/.hap，用户自备签名包）并等待云端解析完成。流程：sha256 → "
                     "获取上传链接 → OBS 直传 → 提交 → 轮询解析结果。解析完成后尽力返回 appId 与 "
                     "geApiLevel/deviceKinds（创建任务所需）。"),
     "inputSchema": {"type": "object", "properties": {
         "filePath": {"type": "string", "description": "本地签名包路径"},
         "appType": {"type": "number", "default": 10},
         "waitAnalysis": {"type": "boolean", "default": True},
         "pollMax": {"type": "number", "default": 30},
         "pollIntervalMs": {"type": "number", "default": 3000}},
         "required": ["filePath"], "additionalProperties": False},
     "handler": upload_app},
    {"name": "cloudtest_list_apps",
     "description": "分页查询已上传的应用包（含 id、geApiLevel、deviceKinds，创建任务需要）。",
     "inputSchema": {"type": "object", "properties": {
         "appType": {"type": "number", "default": 10},
         "pageIndex": {"type": "number", "default": 1},
         "pageSize": {"type": "number", "default": 10}}, "additionalProperties": False},
     "handler": list_apps},
    {"name": "cloudtest_list_devices",
     "description": f"查询可用云真机分组并缓存完整设备信息；返回 groupId 供创建任务使用。deviceKind：{_device_kind_note()}。",
     "inputSchema": {"type": "object", "properties": {
         "appType": {"type": "number", "default": 10},
         "apiLevel": {"type": "string"},
         "deviceKinds": {"type": "array", "items": {"type": "number"}}},
         "additionalProperties": False},
     "handler": list_devices},
    {"name": "cloudtest_create_task",
     "description": ("创建云测试任务（UX 检测，固定 category=24/taskType=28/thirdClass=Tool，"
                     "检测时长固定 60 分钟）。需先 cloudtest_list_devices 缓存设备。返回 taskGroupId。"),
     "inputSchema": {"type": "object", "properties": {
         "appId": {"type": "string", "description": "应用包 id（来自上传结果或 cloudtest_list_apps）"},
         "apiLevel": {"type": "string", "description": "来自应用包 geApiLevel"},
         "appType": {"type": "number", "default": 10},
         "groupIds": {"type": "array", "items": {"type": "string"}},
         "taskName": {"type": "string"}},
         "required": ["appId", "apiLevel", "groupIds"], "additionalProperties": False},
     "handler": create_task},
    {"name": "cloudtest_task_status",
     "description": ("查询任务状态。返回 completed（终态：status 3=测试完成 4=测试失败 5=已终止 "
                     "6=创建失败）与中文状态文案；终态任务仍保留在列表中，completed=true 即可下载报告"
                     "（测试失败/部分设备失败的场景同样可下载，数据是否就绪由下载器判定）。"),
     "inputSchema": {"type": "object", "properties": {
         "taskGroupId": {"type": "string"}, "taskName": {"type": "string"}},
         "required": ["taskGroupId"], "additionalProperties": False},
     "handler": task_status},
    {"name": "cloudtest_download_report",
     "description": ("下载测试报告并按 skill 目录契约落盘到 "
                     "<projectRoot>/.onemulti/cloud-test/<taskGroupId>/（overview.json / problems.json / "
                     "detail-*.json），供 cloud-report.py 消费。"),
     "inputSchema": {"type": "object", "properties": {
         "taskGroupId": {"type": "string"}, "projectRoot": {"type": "string", "description": "工程根目录"}},
         "required": ["taskGroupId", "projectRoot"], "additionalProperties": False},
     "handler": download_report},
    {"name": "cloudtest_terminate_task",
     "description": "终止云测试任务。",
     "inputSchema": {"type": "object", "properties": {"taskGroupId": {"type": "string"}},
                     "required": ["taskGroupId"], "additionalProperties": False},
     "handler": terminate_task},
]


# ---------------------------------------------------------------------------
# 极简 MCP stdio（JSON-RPC，一行一条）
# ---------------------------------------------------------------------------

def send(msg: dict) -> None:
    sys.stdout.write(json.dumps(msg, ensure_ascii=False) + "\n")
    sys.stdout.flush()


def dispatch(msg: dict) -> None:
    method = msg.get("method")
    msg_id = msg.get("id")
    if method == "initialize":
        send({"jsonrpc": "2.0", "id": msg_id, "result": {
            "protocolVersion": PROTOCOL_VERSION,
            "capabilities": {"tools": {}},
            "serverInfo": {"name": "harmonyos-cloudtest", "version": "0.1.0"}}})
        return
    if method in ("notifications/initialized",):
        return
    if method == "ping":
        send({"jsonrpc": "2.0", "id": msg_id, "result": {}})
        return
    if method == "tools/list":
        send({"jsonrpc": "2.0", "id": msg_id, "result": {
            "tools": [{"name": t["name"], "description": t["description"],
                       "inputSchema": t["inputSchema"]} for t in TOOLS]}})
        return
    if method == "tools/call":
        params = msg.get("params") or {}
        tool = next((t for t in TOOLS if t["name"] == params.get("name")), None)
        if tool is None:
            send({"jsonrpc": "2.0", "id": msg_id,
                  "error": {"code": -32602, "message": f"未知工具: {params.get('name')}"}})
            return
        notifications = []

        def notify(progress: dict) -> None:
            notifications.append({"level": "info", "data": progress})

        try:
            payload = tool["handler"](params.get("arguments") or {}, notify)
        except CloudTestError as err:
            log(f"tool {tool['name']} failed: {err}")
            send({"jsonrpc": "2.0", "id": msg_id, "result": {
                "content": [{"type": "text", "text": f"ERROR: {err}"}], "isError": True}})
            return
        except Exception as err:  # noqa: BLE001 —— 任何工具异常都以 MCP 错误结果回报，不崩进程
            log(f"tool {tool['name']} crashed: {err!r}")
            send({"jsonrpc": "2.0", "id": msg_id, "result": {
                "content": [{"type": "text", "text": f"ERROR: {err}"}], "isError": True}})
            return
        for note in notifications:
            send({"jsonrpc": "2.0", "method": "notifications/message", "params": note})
        send({"jsonrpc": "2.0", "id": msg_id, "result": {
            "content": [{"type": "text", "text": json.dumps(payload, ensure_ascii=False)}],
            "structuredContent": payload}})
        return
    if msg_id is not None:
        send({"jsonrpc": "2.0", "id": msg_id,
              "error": {"code": -32601, "message": f"未知方法: {method}"}})


def main() -> None:
    # Windows 下强制 UTF-8，避免中文消息乱码/崩溃
    for stream in (sys.stdin, sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8")
    log(f"ready (baseUrl={BASE_URL}, authMode={AUTH.mode if AUTH else 'unset'})")
    for line in sys.stdin:
        line = line.strip()
        if not line:
            continue
        try:
            dispatch(json.loads(line))
        except json.JSONDecodeError:
            log(f"bad json line: {line[:120]}")
        except Exception as err:  # noqa: BLE001
            log(f"dispatch error: {err!r}")


if __name__ == "__main__":
    main()
