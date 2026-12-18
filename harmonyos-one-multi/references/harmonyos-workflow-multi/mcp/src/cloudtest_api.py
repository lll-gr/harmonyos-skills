#!/usr/bin/env python3
"""云测试 REST API 客户端。

端点与参数：
  - 基地址: https://connect-api.cloud.huawei.com + /api/app-quality-test-service
  - 鉴权: X-API-Key 头
  - /device/available-list 的 data 直接是分组对象（deviceList 字段）
  - x-gray-flag 头会把请求路由到灰度环境（账户无数据；createTask 报 "app is not exist"），
    默认不携带，如确需灰度路由设 HM_CLOUDTEST_GRAY_FLAG=1

鉴权两种模式：
  - apikey: X-API-Key 头（独立执行时的鉴权方式）
  - oauth2-static: oauth2Token/teamId/productId 头（对照用）
"""

from __future__ import annotations

import hashlib
import http.client
import json
import os
import time
import urllib.error
import urllib.parse
import urllib.request

API_PREFIX = "/api/app-quality-test-service"
REQUEST_TIMEOUT_S = 15
OBS_TIMEOUT_S = 120
UPLOAD_CHUNK = 1024 * 1024


class CloudTestError(Exception):
    """云测试 API 业务错误（携带可读信息）。"""


class TaskNotFoundError(Exception):
    """按 taskGroupId 查不到任务：任务已归档，调用方据此视为已完成。"""


def read_text_file(path: str) -> str:
    with open(path, "r", encoding="utf-8") as handle:
        return handle.read()


class AuthProvider:
    """统一鉴权头提供者。"""

    def __init__(self, mode: str, api_key: str = "", oauth2_token: str = "",
                 team_id: str = "", product_id: str = ""):
        self.mode = mode
        self.api_key = api_key
        self.oauth2_token = oauth2_token
        self.team_id = team_id
        self.product_id = product_id

    @classmethod
    def from_env(cls) -> "AuthProvider":
        mode = os.environ.get("HM_CLOUDTEST_AUTH_MODE", "apikey")
        if mode == "apikey":
            api_key = os.environ.get("HM_CLOUDTEST_API_KEY", "")
            if api_key.startswith("@"):
                api_key = read_text_file(api_key[1:]).strip()
            if not api_key:
                raise CloudTestError("apikey 模式需要 HM_CLOUDTEST_API_KEY（或 @文件路径）")
            return cls(mode, api_key=api_key)
        if mode == "oauth2-static":
            token = os.environ.get("HM_CLOUDTEST_OAUTH2_TOKEN", "")
            if not token:
                raise CloudTestError("oauth2-static 模式需要 HM_CLOUDTEST_OAUTH2_TOKEN")
            return cls(mode, oauth2_token=token,
                       team_id=os.environ.get("HM_CLOUDTEST_TEAM_ID", ""),
                       product_id=os.environ.get("HM_CLOUDTEST_PRODUCT_ID", ""))
        raise CloudTestError(f"未知鉴权模式: {mode}")

    def headers(self) -> dict:
        if self.mode == "apikey":
            return {"X-API-Key": self.api_key}
        if self.mode == "oauth2-static":
            headers = {"oauth2Token": self.oauth2_token}
            if self.team_id:
                headers["teamId"] = self.team_id
            if self.product_id:
                headers["productId"] = self.product_id
            return headers
        raise CloudTestError(f"未知鉴权模式: {self.mode}")

    def describe(self) -> dict:
        if self.mode == "apikey":
            return {"mode": "apikey", "header": "X-API-Key",
                    "key": self.api_key[:6] + "****"}
        return {"mode": "oauth2-static", "teamId": self.team_id or "(empty)",
                "productId": self.product_id or "(empty)",
                "token": self.oauth2_token[:4] + "****"}


class CloudTestClient:
    def __init__(self, base_url: str, auth: AuthProvider):
        self.base_url = base_url.rstrip("/")
        self.auth = auth

    # ------------------------------------------------------------------ 基础

    def build_url(self, path: str, params: dict | None = None) -> str:
        url = f"{self.base_url}{API_PREFIX}{path}"
        if params:
            url += ("&" if "?" in url else "?") + urllib.parse.urlencode(params)
        return url

    def request_json(self, method: str, path: str, params: dict | None = None,
                     body: dict | None = None, extra_headers: dict | None = None,
                     timeout: float = REQUEST_TIMEOUT_S):
        url = self.build_url(path, params)
        headers = {"Content-Type": "application/json", **self.auth.headers(), **(extra_headers or {})}
        data = json.dumps(body, ensure_ascii=False).encode("utf-8") if body is not None else None
        request = urllib.request.Request(url, data=data, method=method, headers=headers)
        try:
            with urllib.request.urlopen(request, timeout=timeout) as resp:
                text = resp.read().decode("utf-8", errors="replace")
        except urllib.error.HTTPError as err:
            detail = err.read().decode("utf-8", errors="replace")[:300]
            raise CloudTestError(f"{path} HTTP {err.code}: {detail}") from err
        except urllib.error.URLError as err:
            raise CloudTestError(f"{path} 网络请求失败: {err.reason}") from err
        except TimeoutError:
            raise CloudTestError(f"{path} 请求超时（{timeout:.0f}s）") from None
        try:
            payload = json.loads(text)
        except json.JSONDecodeError:
            raise CloudTestError(f"{path} 响应解析失败: {text[:300]}") from None
        # 兼容 {code,msg,data} 与 {result,errorCode,message} 两种响应外壳
        if isinstance(payload, dict):
            if "code" in payload and payload["code"] not in (0, None):
                raise CloudTestError(payload.get("msg") or f"code={payload['code']}")
            if payload.get("result") is False:
                raise CloudTestError(payload.get("message") or payload.get("errorCode") or "result=false")
            if "data" in payload:
                return payload["data"]
        return payload

    # -------------------------------------------------------------- 应用包

    @staticmethod
    def compute_file_sha256(path: str) -> str:
        digest = hashlib.sha256()
        with open(path, "rb") as handle:
            for chunk in iter(lambda: handle.read(UPLOAD_CHUNK), b""):
                digest.update(chunk)
        return digest.hexdigest()

    def get_upload_link(self, file_name: str, file_size: int, sha256: str) -> dict:
        return self.request_json("POST", "/app/generate-upload-link",
                                 body={"fileName": file_name, "fileSize": file_size, "sha256": sha256})

    def upload_file(self, path: str, link: dict) -> None:
        """OBS 直传：链接自带一次性鉴权头，不走业务鉴权；流式分块，不整包读入内存。"""
        parsed = urllib.parse.urlsplit(link["url"])
        conn_cls = http.client.HTTPSConnection if parsed.scheme == "https" else http.client.HTTPConnection
        headers = {**link.get("headers", {}),
                   "Content-Length": str(os.path.getsize(path))}
        conn = conn_cls(parsed.hostname, parsed.port, timeout=OBS_TIMEOUT_S)
        try:
            method = link.get("method", "PUT")
            conn.putrequest(method, parsed.path + (f"?{parsed.query}" if parsed.query else ""))
            for name, value in headers.items():
                conn.putheader(name, value)
            conn.endheaders()
            with open(path, "rb") as handle:
                while True:
                    chunk = handle.read(UPLOAD_CHUNK)
                    if not chunk:
                        break
                    conn.send(chunk)
            resp = conn.getresponse()
            if resp.status != 200:
                detail = resp.read().decode("utf-8", errors="replace")[:200]
                raise CloudTestError(f"OBS 上传失败: HTTP {resp.status} {detail}")
        except OSError as err:
            raise CloudTestError(f"OBS 上传失败: {err}") from err
        finally:
            conn.close()

    def submit_upload_app(self, object_id: str) -> str:
        return self.request_json("POST", "/app/submit-upload-app", body={"objectId": object_id})

    def get_upload_result(self, object_id: str) -> dict | None:
        return self.request_json("GET", "/app/upload-result", params={"objectId": object_id})

    def list_app_packages(self, app_type: int = 10, page_index: int = 1, page_size: int = 10) -> dict:
        return self.request_json("POST", "/app/list",
                                 body={"appType": app_type, "pageIndex": page_index, "pageSize": page_size})

    # ------------------------------------------------------------ 设备与任务

    def get_available_devices(self, app_type: int = 10, api_level: str | None = None,
                              device_kinds: list | None = None,
                              page_index: int = 1, page_size: int = 10) -> dict:
        # 固定参数: taskType=28, categoryList=[24]
        data = self.request_json("POST", "/device/available-list", body={
            "taskType": 28, "categoryList": [24], "appType": app_type, "apiLevel": api_level,
            "deviceKinds": device_kinds or [], "pageIndex": page_index, "pageSize": page_size,
        })
        # 接口行为：data 直接是分组对象（deviceList 字段）；兼容 {records:[]} 包装
        group = data["records"][0] if isinstance(data, dict) and isinstance(data.get("records"), list) else data
        devices = (group or {}).get("deviceList") or []
        return {**data, "deviceList": devices} if isinstance(data, dict) else {"deviceList": devices}

    def get_running_task_list(self, page_index: int = 1, page_size: int = 10,
                              name: str | None = None) -> dict:
        # 固定参数: taskType=[28], appTypes=[10,11]
        body = {"taskType": [28], "appTypes": [10, 11], "pageIndex": page_index, "pageSize": page_size}
        if name:
            body["name"] = name
        return self.request_json("POST", "/task/taskgroup-list", body=body)

    def get_task_by_id(self, task_group_id: str, name: str | None = None) -> dict:
        data = self.get_running_task_list(page_size=50, name=name)
        records = (data or {}).get("records") or []
        if not records:
            raise TaskNotFoundError(f"未查询到任务: {task_group_id}")
        for record in records:
            if record.get("id") == task_group_id:
                return record
        raise TaskNotFoundError(f"任务列表中没有该任务: {task_group_id}")

    def create_task(self, app_id: str, api_levels: list, app_type: int,
                    task_name: str, device_param_lists: list) -> str:
        # 固定参数: category=1, taskType=28, agcOpenHarmonyTask=true,
        # testCategoryLists=[{category:24,timeSpan:60}], thirdClass="Tool"
        body = {
            "category": 1, "taskType": 28, "appType": app_type,
            "agcOpenHarmonyTask": True,
            "testCategoryLists": [{"category": 24, "timeSpan": 60}],
            "thirdClass": "Tool", "taskName": task_name,
            "deviceParamLists": device_param_lists,
            "appId": app_id, "apiLevels": api_levels,
        }
        extra = {"x-gray-flag": "1"} if os.environ.get("HM_CLOUDTEST_GRAY_FLAG") == "1" else {}
        return self.request_json("POST", "/task/submit-custom-test", body=body,
                                 extra_headers=extra, timeout=30)

    def terminate_task(self, task_group_id: str) -> bool:
        return bool(self.request_json("POST", "/task/termination", body={"taskGroupId": task_group_id}))

    # ---------------------------------------------------------------- 报告

    def get_test_result(self, task_group_id: str) -> dict | None:
        return self.request_json("GET", "/report/overview-result", params={"taskGroupId": task_group_id})

    def get_problem_overview(self, task_group_id: str, result_level: int = 1) -> list | None:
        # resultLevel: 1=未通过 2=警告；category=24 固定
        return self.request_json("GET", "/report/overview-problem",
                                 params={"taskGroupId": task_group_id,
                                        "resultLevel": result_level, "category": 24})

    def get_problem_detail(self, task_group_id: str, task_id: str):
        return self.request_json("GET", "/report/task-detail",
                                 params={"taskGroupId": task_group_id, "taskId": task_id})


def build_device_param(device: dict) -> dict:
    """按 DeviceParam 字段集构造。"""
    return {
        "groupId": device["groupId"],
        "propertySwitch": 0,
        "deviceType": device.get("type", ""),
        "deviceKind": device["deviceKind"],
        "resolution": device.get("resolution", ""),
        "hosVersion": device.get("hosVersion") or "",
        "harmonySdk": device.get("harmonySdk") or "",
        "chargeMode": device.get("chargeMode", 0),
        "freeLimitedTimes": device.get("freeLimitedTimes", False),
        "rooted": device.get("rooted", 0),
        "typeAlias": device.get("typeAlias", ""),
        "openharmonySdk": device.get("openharmonySdk") or "",
        "alias": device.get("alias", ""),
        "openharmonyVersion": device.get("openharmonyVersion") or "",
    }
