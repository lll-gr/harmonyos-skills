"""一多适配任务账本的校验、结果聚合和原子写入。"""

from __future__ import annotations

from contextlib import contextmanager
from copy import deepcopy
from datetime import datetime, timezone
import json
import os
from pathlib import Path
import re
import shutil
import tempfile
import time
from typing import Any, Callable
from uuid import uuid4

DEFAULT_TARGET_FORMS = ("phone", "foldable", "tablet")


SCHEMA_VERSION = 4
MAX_ISSUE_PAGES = 3
TASK_STATUSES = {"planning", "executing", "completed"}
BATCH_STATUSES = {"pending", "executing", "completed", "stopped"}
CHANGE_STATUSES = {"pending", "modified", "not_modified", "blocked"}
VERIFY_STATUSES = {"not_verified", "passed", "failed", "not_applicable"}
TEST_CONCLUSIONS = {"not_run", "passed", "failed"}
CONFIRMATION_MODES = {"batch", "aggregate"}
TASK_FIELDS = {
    "taskId", "scope", "targetForms", "confirmationMode",
    "routeMap", "status", "currentBatch",
}
BATCH_FIELDS = {
    "batchId", "pages", "dependencies", "predecessors", "domains",
    "risk", "status", "specConfirmed", "testConclusion", "hifiRequired", "testBackend",
    "uxCheck",  # UX 规范检测通道的可选批次开关，语义见 ux_sync 模块。
}
ISSUE_FIELDS = {
    "issueId", "batchId", "pages", "component", "domain", "issueType", "platform",
    "targetForms", "problem", "source", "rootCause", "proposal", "plannedFiles",
    "verification", "changeStatus", "changedFiles",
    "changeSummary", "notChangedReason", "deferredRegressions",
}
OPTIONAL_ISSUE_FIELDS = (
    "component", "changedFiles", "changeSummary",
    "notChangedReason", "deferredRegressions",
)
DEFERRED_REGRESSION_FIELDS = {"page", "batchId", "reason", "suggestedCheck"}
ISSUE_SOURCES = {"baseline", "task_analysis", "execution_found", "batch_regression", "cloud_test"}
ISSUE_TYPES = {str(code) for code in range(20)}
ISSUE_PLATFORMS = {"arkts", "h5", "flutter", "rn"}
# 决策来源只区分“用户明确确认”和“无法交互时的最小假设”。
# 不允许使用含糊的 agent/system 值，避免把模型自己的选择伪装成人工确认。
DECISION_AUTHORS = {"user", "assumed"}
SAFE_ID = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._-]*$")
TASK_ID = re.compile(r"task-[0-9a-f]{8}-[0-9a-f]{4}-4[0-9a-f]{3}-[89ab][0-9a-f]{3}-[0-9a-f]{12}")


class LedgerError(ValueError):
    """账本输入或结构校验错误。"""


def utc_now() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def generated_task_id() -> str:
    return f"task-{uuid4()}"


def _is_string_list(value: object) -> bool:
    return isinstance(value, list) and all(isinstance(item, str) for item in value)


def _objects(value: object) -> bool:
    return isinstance(value, list) and all(isinstance(item, dict) for item in value)


def normalize_task(task: dict[str, Any] | None = None) -> dict[str, Any]:
    """补齐任务级默认字段；一多任务未限定设备时覆盖默认三设备。"""
    result = deepcopy(task or {})
    if "taskId" not in result:
        result["taskId"] = generated_task_id()
    result.setdefault("scope", [])
    if not result.get("targetForms"):
        result["targetForms"] = list(DEFAULT_TARGET_FORMS)
    result.setdefault("confirmationMode", "batch")
    result.setdefault("routeMap", None)
    # Task 总体状态只由批次状态聚合，初始化输入不能预设或覆盖。
    result["status"] = "planning"
    result.setdefault("currentBatch", None)
    return result


def new_ledger(task: dict[str, Any] | None = None) -> dict[str, Any]:
    """创建空账本。后续所有增量都必须经 CLI 原子写入。"""
    return {
        "schemaVersion": SCHEMA_VERSION,
        "task": normalize_task(task),
        "decisions": [],
        "batches": [],
        "issues": [],
    }


def is_bootstrap_ledger(data: object) -> bool:
    """判断是否为安装器创建、尚未绑定任务的空账本。

    安装器会预创建 ``task=null`` 的 schemaVersion=4 文件。只有其余集合
    全为空时才允许视为安全占位，防止把已有任务数据误当成空账本覆盖。
    """
    return (
        isinstance(data, dict)
        and data.get("schemaVersion") == SCHEMA_VERSION
        and data.get("task") is None
        and data.get("decisions") == []
        and data.get("batches") == []
        and data.get("issues") == []
        and data.get("uxIssues", []) == []
        and set(data) - {"uxIssues"} == {"schemaVersion", "task", "decisions", "batches", "issues"}
    )


def omit_empty_fields(item: dict[str, Any], fields: tuple[str, ...]) -> None:
    """仅省略可选字段的空值；不清理必填状态或验证结果的 reason=null。"""
    for key in fields:
        if key in item and item[key] in (None, [], ""):
            del item[key]


def reject_test_mode_input(batches: list[dict[str, Any]], source: str) -> None:
    """bootstrap/put-batch 输入不得预写测试方式字段：预写等于替用户预选。

    只检查原始输入，不检查合并结果——第四步经 transition-batch/begin 写入
    的既有字段在后续 put-batch 合并时保留，不构成违规。
    """
    for batch in batches:
        carried = {"testBackend", "uxCheck"} & set(batch)
        if carried:
            raise LedgerError(
                f"{source} 输入不得携带 {sorted(carried)}；"
                "测试方式只能在第四步经 transition-batch 写入")


def normalize_batch(item: dict[str, Any]) -> dict[str, Any]:
    """为批次补齐交付要求、执行和测试状态。"""
    batch = deepcopy(item)
    batch.setdefault("pages", [])
    batch.setdefault("dependencies", [])
    batch.setdefault("predecessors", [])
    batch.setdefault("domains", [])
    batch.setdefault("risk", "unknown")
    batch.setdefault("status", "pending")
    batch.setdefault("specConfirmed", False)
    # 这是用户的高保真交付要求，不表示 HTML 已生成或已确认。
    batch.setdefault("hifiRequired", False)
    batch.setdefault("testConclusion", "not_run")
    return batch


def normalize_issue(item: dict[str, Any]) -> dict[str, Any]:
    """为问题 SPEC 补齐施工状态及验证容器。"""
    issue = deepcopy(item)
    issue.setdefault("targetForms", [])
    issue.setdefault("source", "task_analysis")
    issue.setdefault("plannedFiles", [])
    issue.setdefault("verification", [])
    for check in issue["verification"] if isinstance(issue["verification"], list) else []:
        if isinstance(check, dict):
            check.setdefault("status", "not_verified")
            check.setdefault("reason", "尚未执行")
    issue.setdefault("changeStatus", "pending")
    omit_empty_fields(issue, OPTIONAL_ISSUE_FIELDS)
    return issue


def normalize_decision(item: dict[str, Any]) -> dict[str, Any]:
    """补齐一条结构决策的非业务默认字段。

    ``summary/reason/by`` 不设默认值：缺失时必须让校验失败，不能由工具
    悄悄推断。``scope`` 为空表示任务级决策；页面级决策应写完整页面路径。
    """
    decision = deepcopy(item)
    omit_empty_fields(decision, ("scope", "conflictsWith"))
    decision.setdefault("createdAt", utc_now())
    return decision


def verification_status(issue: dict[str, Any], test_backend: str = "builtin") -> str:
    """Both backends refresh the same checks; aggregate their current results."""
    if test_backend not in {"builtin", "pipeline"}:
        raise LedgerError("testBackend 只接受 builtin/pipeline")
    if issue.get("changeStatus") == "not_modified":
        return "not_applicable"
    checks = issue.get("verification")
    if not isinstance(checks, list) or not checks:
        return "not_verified"
    statuses: list[str] = []
    for item in checks:
        if not isinstance(item, dict):
            return "not_verified"
        status = item.get("status")
        if status not in VERIFY_STATUSES:
            return "not_verified"
        statuses.append(status)
    if "failed" in statuses:
        return "failed"
    if "not_verified" in statuses:
        return "not_verified"
    if statuses and all(status == "not_applicable" for status in statuses):
        return "not_applicable"
    return "passed"


def validate_verification(source: dict, label: str) -> list[str]:
    """Validate one array containing frozen requirements and current results."""
    errors = []
    plan = source.get("verification")
    if not _objects(plan) or not plan:
        return [f"{label}.verification 必须是非空对象数组"]
    plan_keys = set()
    for item in plan:
        if set(item) - {"form", "checkId", "routeId", "check", "orientation", "foldState", "status", "reason"}:
            errors.append(f"{label}.verification 包含未定义字段")
        values = [item.get(k) for k in ("form", "checkId", "routeId", "check")]
        if not all(isinstance(value, str) and value for value in values):
            errors.append(f"{label} verification 缺少 form/checkId/routeId/check")
            continue
        for field, allowed in (("orientation", ("portrait", "landscape")),
                               ("foldState", ("folded", "expanded", "half", "full"))):
            if field in item and item[field] not in allowed:
                errors.append(f"{label} verification.{field} 只接受 {'/'.join(allowed)}")
        key = tuple(values[:2])
        if key in plan_keys:
            errors.append(f"{label} 重复验证计划: {key[0]}+{key[1]}")
        plan_keys.add(key)
        status = item.get("status")
        if status not in VERIFY_STATUSES:
            errors.append(f"{label} 验证结果状态非法: {status}")
        reason = item.get("reason")
        if "reason" not in item or (status == "passed" and reason is not None) or (
            status != "passed" and (not isinstance(reason, str) or not reason.strip())
        ):
            errors.append(f"{label} {status} 的 reason 与状态不一致")
    return errors


def page_batch_map(ledger: dict[str, Any]) -> dict[str, str]:
    """从批次范围派生页面归属，不再持久化第二份页面清单。"""
    return {
        path: batch["batchId"]
        for batch in ledger.get("batches", [])
        if isinstance(batch, dict) and isinstance(batch.get("batchId"), str)
        and _is_string_list(batch.get("pages"))
        for path in batch["pages"]
    }


def related_page_paths(ledger: dict[str, Any], issue: dict[str, Any]) -> set[str]:
    """返回验收页面及恰好命中批次页面范围的计划/实改文件。"""
    pages = page_batch_map(ledger)
    candidates: list[object] = []
    for key in ("pages", "plannedFiles", "changedFiles"):
        value = issue.get(key)
        if isinstance(value, list):
            candidates.extend(value)
    return {path for path in candidates if isinstance(path, str) and path in pages}


def aggregate_test_conclusion(ledger: dict[str, Any]) -> str:
    """从全部批次实时计算任务测试结论，不写入 task。"""
    conclusions = [
        batch.get("testConclusion", "not_run")
        for batch in ledger.get("batches", []) if isinstance(batch, dict)
    ]
    if "failed" in conclusions:
        return "failed"
    if conclusions and all(value == "passed" for value in conclusions):
        return "passed"
    return "not_run"


def derive_task_status(ledger: dict[str, Any]) -> str:
    """根据全部批次状态计算任务总体进度，不修改账本。"""
    statuses = [
        batch.get("status")
        for batch in ledger.get("batches", [])
        if isinstance(batch, dict)
    ]
    if not statuses or all(status == "pending" for status in statuses):
        return "planning"
    if all(status in {"completed", "stopped"} for status in statuses):
        return "completed"
    return "executing"


def refresh_task_status(ledger: dict[str, Any]) -> str:
    """根据全部批次状态刷新任务总体进度，并返回刷新后的值。"""
    task = ledger.get("task")
    if not isinstance(task, dict):
        raise LedgerError("task 必须是对象")
    status = derive_task_status(ledger)
    task["status"] = status
    return status


def _validate_task(task: object, errors: list[str]) -> None:
    if not isinstance(task, dict):
        errors.append("task 必须是对象")
        return
    if set(task) != TASK_FIELDS:
        errors.append(f"task 字段必须且只能是: {sorted(TASK_FIELDS)}")
    if not isinstance(task.get("taskId"), str) or not TASK_ID.fullmatch(task["taskId"]):
        errors.append("task.taskId 必须为 task-<UUIDv4>")
    if not _is_string_list(task.get("scope")):
        errors.append("task.scope 必须是字符串数组")
    if not _is_string_list(task.get("targetForms")):
        errors.append("task.targetForms 必须是字符串数组")
    if task.get("confirmationMode") not in CONFIRMATION_MODES:
        errors.append("task.confirmationMode 只能是 batch/aggregate")
    if task.get("routeMap") is not None and (
        not isinstance(task.get("routeMap"), str) or not task.get("routeMap")
    ):
        errors.append("task.routeMap 必须是非空字符串或 null")
    if task.get("status") not in TASK_STATUSES:
        errors.append(f"task.status 非法: {task.get('status')}")
    if task.get("currentBatch") is not None and not isinstance(task.get("currentBatch"), str):
        errors.append("task.currentBatch 必须是字符串或 null")


def validate_ledger(ledger: object) -> list[str]:
    """校验完整账本的结构、字段取值和跨对象引用。"""
    errors: list[str] = []
    if not isinstance(ledger, dict):
        return ["账本顶层必须是 JSON 对象"]
    if ledger.get("schemaVersion") != SCHEMA_VERSION:
        errors.append(f"schemaVersion 必须为 {SCHEMA_VERSION}")
    task = ledger.get("task")
    if task is None:
        if not is_bootstrap_ledger(ledger):
            errors.append("task=null 只允许用于安装器创建的全空账本")
    else:
        _validate_task(task, errors)
    expected_top = {"schemaVersion", "task", "decisions", "batches", "issues"}
    # uxIssues 为 UX 规范检测通道的可选顶层键，内容由 ux_sync 模块自校验。
    if not expected_top <= set(ledger) or set(ledger) - expected_top - {"uxIssues"}:
        errors.append(f"账本顶层字段必须且只能是: {sorted(expected_top)}")
    for key in ("decisions", "batches", "issues"):
        if not _objects(ledger.get(key)):
            errors.append(f"{key} 必须是对象数组")
    # 类型级检查：内容校验由 ux_sync.validate_ux_issues 在各入口承担。
    if not _objects(ledger.get("uxIssues", [])):
        errors.append("uxIssues 必须是对象数组")
    # decisions 是可复用的结构选择，不承担 issue 的施工状态。
    decisions = ledger.get("decisions") if isinstance(ledger.get("decisions"), list) else []
    decision_ids: set[str] = set()
    for index, decision in enumerate(decisions):
        if not isinstance(decision, dict):
            continue
        decision_id = decision.get("decisionId")
        if not isinstance(decision_id, str) or not SAFE_ID.fullmatch(decision_id):
            errors.append(f"decisions[{index}].decisionId 格式非法")
            continue
        if decision_id in decision_ids:
            errors.append(f"重复 decisionId: {decision_id}")
        decision_ids.add(decision_id)
        if decision.get("by") not in DECISION_AUTHORS:
            errors.append(f"decisions[{decision_id}].by 只能是 user/assumed")
        if not isinstance(decision.get("summary"), str) or not decision.get("summary"):
            errors.append(f"decisions[{decision_id}].summary 必须是非空字符串")
        if not isinstance(decision.get("createdAt"), str) or not decision.get("createdAt"):
            errors.append(f"decisions[{decision_id}].createdAt 必须是非空字符串")
        for key in ("scope", "conflictsWith"):
            if not _is_string_list(decision.get(key, [])):
                errors.append(f"decisions[{decision_id}].{key} 必须是字符串数组")
    for decision in decisions:
        if not isinstance(decision, dict):
            continue
        for conflict in decision.get("conflictsWith", []):
            if conflict not in decision_ids:
                errors.append(
                    f"decisions[{decision.get('decisionId')}] 引用不存在的冲突决策: {conflict}"
                )

    batches = ledger.get("batches") if isinstance(ledger.get("batches"), list) else []
    batch_ids: set[str] = set()
    pages: dict[str, str] = {}
    for index, batch in enumerate(batches):
        if not isinstance(batch, dict):
            continue
        batch_id = batch.get("batchId")
        if not isinstance(batch_id, str) or not SAFE_ID.fullmatch(batch_id):
            errors.append(f"batches[{index}].batchId 格式非法")
            continue
        if batch_id in batch_ids:
            errors.append(f"重复 batchId: {batch_id}")
        batch_ids.add(batch_id)
        unknown_batch_fields = set(batch) - BATCH_FIELDS
        if unknown_batch_fields:
            errors.append(f"batches[{batch_id}] 存在未知字段: {sorted(unknown_batch_fields)}")
        for key in ("pages", "dependencies", "predecessors", "domains"):
            if not _is_string_list(batch.get(key, [])):
                errors.append(f"batches[{batch_id}].{key} 必须是字符串数组")
        if _is_string_list(batch.get("pages", [])):
            for page in batch.get("pages", []):
                if not page:
                    errors.append(f"batches[{batch_id}].pages 不能包含空路径")
                if page in pages and pages[page] != batch_id:
                    errors.append(f"页面 {page} 同时属于批次 {pages[page]} 和 {batch_id}")
                pages[page] = batch_id
        if batch.get("status") not in BATCH_STATUSES:
            errors.append(f"batches[{batch_id}].status 非法: {batch.get('status')}")
        if "testBackend" in batch and batch["testBackend"] not in {"builtin", "pipeline"}:
            errors.append(f"batches[{batch_id}].testBackend 必须为 builtin/pipeline")
        if not isinstance(batch.get("specConfirmed"), bool):
            errors.append(f"batches[{batch_id}].specConfirmed 必须是布尔值")
        if not isinstance(batch.get("hifiRequired", False), bool):
            errors.append(f"batches[{batch_id}].hifiRequired 必须是布尔值")
        if batch.get("testConclusion") not in TEST_CONCLUSIONS:
            errors.append(f"batches[{batch_id}].testConclusion 非法: {batch.get('testConclusion')}")

    for batch in batches:
        if not isinstance(batch, dict):
            continue
        for predecessor in batch.get("predecessors", []):
            if predecessor not in batch_ids:
                errors.append(f"batches[{batch.get('batchId')}] 前置批次不存在: {predecessor}")

    task = ledger.get("task") if isinstance(ledger.get("task"), dict) else {}
    current = task.get("currentBatch")
    if current is not None and current not in batch_ids:
        errors.append(f"task.currentBatch 不存在: {current}")
    if task and task.get("status") in TASK_STATUSES:
        expected_status = derive_task_status(ledger)
        if task.get("status") != expected_status:
            errors.append(
                f"task.status 应由批次状态聚合为 {expected_status}，"
                f"当前为 {task.get('status')}"
            )

    issue_ids: set[str] = set()
    issues = ledger.get("issues") if isinstance(ledger.get("issues"), list) else []
    for index, issue in enumerate(issues):
        if not isinstance(issue, dict):
            continue
        issue_id = issue.get("issueId")
        if not isinstance(issue_id, str) or not SAFE_ID.fullmatch(issue_id):
            errors.append(f"issues[{index}].issueId 格式非法")
            continue
        if issue_id in issue_ids:
            errors.append(f"重复 issueId: {issue_id}")
        issue_ids.add(issue_id)
        unknown_issue_fields = set(issue) - ISSUE_FIELDS
        if unknown_issue_fields:
            errors.append(f"issues[{issue_id}] 存在未知字段: {sorted(unknown_issue_fields)}")
        if "issueType" in issue:
            issue_type = issue["issueType"]
            if not isinstance(issue_type, str) or issue_type not in ISSUE_TYPES:
                errors.append(f'issues[{issue_id}].issueType 必须为 "0"～"19" 的编码字符串')
        if "platform" in issue:
            platform = issue["platform"]
            if not isinstance(platform, str) or platform not in ISSUE_PLATFORMS:
                errors.append(f"issues[{issue_id}].platform 必须为 arkts/h5/flutter/rn")
        batch_id = issue.get("batchId")
        if batch_id not in batch_ids:
            errors.append(f"issues[{issue_id}] 引用不存在的批次: {batch_id}")
        issue_pages = issue.get("pages")
        if not _is_string_list(issue_pages) or not issue_pages or any(not p.strip() for p in issue_pages):
            errors.append(f"issues[{issue_id}].pages 必须是非空页面路径数组")
        else:
            if len(issue_pages) > MAX_ISSUE_PAGES or len(set(issue_pages)) != len(issue_pages):
                errors.append(f"issues[{issue_id}].pages 必须包含 1–{MAX_ISSUE_PAGES} 个不重复页面")
            for page in issue_pages:
                if os.path.isabs(page) or "\\" in page or ":" in page or any(
                    part in {"", ".", ".."} for part in page.split("/")
                ):
                    errors.append(f"issues[{issue_id}].pages 必须使用工程相对页面路径: {page}")
                if page not in pages:
                    errors.append(f"issues[{issue_id}] 引用不存在的页面: {page}")
                elif pages[page] != batch_id:
                    errors.append(f"issues[{issue_id}].pages 中 {page} 属于批次 {pages[page]}，应为 {batch_id}")
        for key in ("problem", "rootCause", "proposal"):
            if not isinstance(issue.get(key), str) or not issue.get(key):
                errors.append(f"issues[{issue_id}].{key} 必须是非空字符串")
        for key in ("targetForms", "plannedFiles", "changedFiles"):
            if not _is_string_list(issue.get(key, [])):
                errors.append(f"issues[{issue_id}].{key} 必须是字符串数组")
        if issue.get("source") not in ISSUE_SOURCES:
            errors.append(f"issues[{issue_id}].source 非法: {issue.get('source')}")
        if issue.get("changeStatus") not in CHANGE_STATUSES:
            errors.append(f"issues[{issue_id}].changeStatus 非法: {issue.get('changeStatus')}")
        if issue.get("changeStatus") == "modified":
            if not issue.get("changedFiles") or not issue.get("changeSummary"):
                errors.append(f"issues[{issue_id}] modified 必须有 changedFiles/changeSummary")
        if issue.get("changeStatus") in {"not_modified", "blocked"} and not issue.get("notChangedReason"):
            errors.append(
                f"issues[{issue_id}] {issue.get('changeStatus')} 必须有 notChangedReason"
            )

        deferred = issue.get("deferredRegressions", [])
        if not _objects(deferred):
            errors.append(f"issues[{issue_id}].deferredRegressions 必须是对象数组")
            deferred = []
        deferred_keys: set[tuple[object, object]] = set()
        for item in deferred:
            if set(item) != DEFERRED_REGRESSION_FIELDS:
                errors.append(
                    f"issues[{issue_id}] deferredRegressions 条目必须只含 "
                    "page/batchId/reason/suggestedCheck"
                )
                continue
            if not all(isinstance(item.get(key), str) and item.get(key) for key in DEFERRED_REGRESSION_FIELDS):
                errors.append(f"issues[{issue_id}] deferredRegressions 条目字段必须为非空字符串")
                continue
            deferred_key = (item["page"], item["batchId"])
            if deferred_key in deferred_keys:
                errors.append(
                    f"issues[{issue_id}] 重复延后回归页面: {item['batchId']}+{item['page']}"
                )
            deferred_keys.add(deferred_key)
            if item["batchId"] == batch_id:
                errors.append(f"issues[{issue_id}] deferredRegressions 只能记录其他批次页面")
            if item["batchId"] not in batch_ids:
                errors.append(
                    f"issues[{issue_id}] deferredRegressions 引用不存在的批次: {item['batchId']}"
                )
            if item["page"] not in pages:
                errors.append(
                    f"issues[{issue_id}] deferredRegressions 引用不存在的页面: {item['page']}"
                )
            elif pages[item["page"]] != item["batchId"]:
                errors.append(
                    f"issues[{issue_id}] deferredRegressions 页面 {item['page']} 的 batchId="
                    f"{pages[item['page']]}，应为 {item['batchId']}"
                )

        errors.extend(validate_verification(issue, f"issues[{issue_id}]"))
        if issue.get("changeStatus") == "not_modified" and isinstance(issue.get("verification"), list) and any(
            item.get("status") != "not_verified" for item in issue["verification"] if isinstance(item, dict)
        ):
            errors.append(f"issues[{issue_id}] not_modified 不得填写已执行的验证结果")
        for related_path in related_page_paths(ledger, issue):
            related_batch = pages[related_path]
            if related_batch != batch_id:
                errors.append(
                    f"issues[{issue_id}] 关联页面 {related_path} 的 batchId={related_batch}，"
                    f"应为 {batch_id}"
                )

    return errors


def load_json(path: str) -> Any:
    try:
        with open(path, "r", encoding="utf-8") as handle:
            return json.load(handle)
    except OSError as error:
        raise LedgerError(f"无法读取 {path}: {error}") from error
    except json.JSONDecodeError as error:
        raise LedgerError(f"JSON 解析失败 {path}: {error}") from error


def load_ledger(path: str) -> dict[str, Any]:
    data = load_json(path)
    errors = validate_ledger(data)
    if errors:
        raise LedgerError("\n".join(errors))
    return data


def require_unarchived(path: str | Path) -> None:
    resolved = Path(path).resolve()
    if any(part.name == "archive" and part.parent.name == ".onemulti"
           for part in (resolved, *resolved.parents)):
        raise LedgerError("归档任务只读，不能重新激活或修改")


@contextmanager
def task_slot_lock(path: str):
    """与公共记录器共用锁，避免并发新建或结束任务。"""
    root = Path(path).parent
    if root.name != ".onemulti":
        yield
        return
    require_unarchived(path)
    lock = root / ".flow-record.lock"
    if root.is_symlink() or lock.is_symlink():
        raise LedgerError("任务目录和任务锁不得是符号链接")
    root.mkdir(exist_ok=True)
    with lock.open("a+b") as handle:
        if os.name == "nt":
            import msvcrt
            acquire = lambda: msvcrt.locking(handle.fileno(), msvcrt.LK_NBLCK, 1)
            release = lambda: msvcrt.locking(handle.fileno(), msvcrt.LK_UNLCK, 1)
        else:
            import fcntl
            acquire = lambda: fcntl.flock(handle, fcntl.LOCK_EX | fcntl.LOCK_NB)
            release = lambda: fcntl.flock(handle, fcntl.LOCK_UN)
        deadline = time.monotonic() + 1
        while True:
            try:
                handle.seek(0)
                acquire()
                break
            except OSError:
                if time.monotonic() >= deadline:
                    raise LedgerError("当前任务锁等待超时") from None
                time.sleep(0.02)
        try:
            yield
        finally:
            handle.seek(0)
            release()


def validate_active_slot(path: str, task_id: str) -> None:
    require_unarchived(path)
    root = Path(path).parent
    if root.name != ".onemulti":
        return
    local = root / "flow-local-tasks.json"
    marker = root / "flow-active-task.json"
    if local.exists() and load_json(str(local)):
        raise LedgerError("已有当前独立任务，新增 Workflow 前需先结束该任务")
    if marker.exists():
        active = load_json(str(marker))
        if active != {"taskId": task_id, "kind": "workflow"}:
            raise LedgerError("账本任务号与当前 Workflow 任务不一致")
    archived = root / "archive" / task_id
    if archived.exists() or archived.is_symlink():
        raise LedgerError("归档任务不能重新激活")


def atomic_write(path: str, ledger: dict[str, Any]) -> None:
    """同目录写临时文件并原子替换，保证失败时原账本保持不变。"""
    errors = validate_ledger(ledger)
    if errors:
        raise LedgerError("\n".join(errors))
    if ledger.get("task"):
        validate_active_slot(path, ledger["task"]["taskId"])
    else:
        require_unarchived(path)
    # 只在成功写入时去掉可选空值，保留计划、结果和非空提醒。
    ledger = deepcopy(ledger)
    for issue in ledger["issues"]:
        omit_empty_fields(issue, OPTIONAL_ISSUE_FIELDS)
    for decision in ledger["decisions"]:
        omit_empty_fields(decision, ("scope", "conflictsWith"))
    directory = os.path.dirname(os.path.abspath(path))
    os.makedirs(directory, exist_ok=True)
    descriptor, temporary = tempfile.mkstemp(prefix=".decisions-", suffix=".tmp", dir=directory)
    try:
        with os.fdopen(descriptor, "w", encoding="utf-8") as handle:
            json.dump(ledger, handle, ensure_ascii=False, indent=2)
            handle.write("\n")
            handle.flush()
            os.fsync(handle.fileno())
        parsed = load_json(temporary)
        errors = validate_ledger(parsed)
        if errors:
            raise LedgerError("\n".join(errors))
        os.replace(temporary, path)
    finally:
        if os.path.exists(temporary):
            os.unlink(temporary)


def mutate(path: str, operation: Callable[[dict[str, Any]], None]) -> dict[str, Any]:
    """所有写命令的统一入口：先加载有效账本，再修改、聚合并原子落盘。"""
    require_unarchived(path)
    ledger = load_ledger(path)
    updated = deepcopy(ledger)
    operation(updated)
    atomic_write(path, updated)
    return updated


def put_by_id(items: list[dict[str, Any]], incoming: list[dict[str, Any]], key: str,
              normalizer: Callable[[dict[str, Any]], dict[str, Any]]) -> None:
    positions = {item.get(key): index for index, item in enumerate(items)}
    for raw in incoming:
        value = raw.get(key)
        if not isinstance(value, str) or not value:
            raise LedgerError(f"输入缺少非空 {key}")
        if value in positions:
            merged = {**items[positions[value]], **deepcopy(raw)}
            normalized = normalizer(merged)
            items[positions[value]] = normalized
        else:
            normalized = normalizer(raw)
            positions[value] = len(items)
            items.append(normalized)


def issue_by_id(ledger: dict[str, Any], issue_id: str) -> dict[str, Any]:
    for issue in ledger["issues"]:
        if issue.get("issueId") == issue_id:
            return issue
    raise LedgerError(f"找不到 issueId: {issue_id}")


def issue_or_ux_by_id(ledger: dict[str, Any], issue_id: str) -> dict[str, Any]:
    """施工状态回写的定位入口：外层 Issue 优先，uxIssue 兜底。

    供 transition-issue 使用；put-verification 等验证专用入口仍走
    issue_by_id，uxIssue 结果只能由 UX 检测读取器回写。
    """
    try:
        return issue_by_id(ledger, issue_id)
    except LedgerError:
        for issue in ledger.get("uxIssues") or []:
            if isinstance(issue, dict) and issue.get("issueId") == issue_id:
                return issue
        raise


def batch_by_id(ledger: dict[str, Any], batch_id: str) -> dict[str, Any]:
    for batch in ledger["batches"]:
        if batch.get("batchId") == batch_id:
            return batch
    raise LedgerError(f"找不到 batchId: {batch_id}")


def add_verification(ledger: dict[str, Any], issue_id: str, raw: dict[str, Any]) -> None:
    issue = issue_by_id(ledger, issue_id)
    if issue.get("changeStatus") == "not_modified":
        raise LedgerError("not_modified 不进入验证；结论由账本派生为 not_applicable")
    form, check_id = raw.get("form"), raw.get("checkId")
    plan = next(
        (item for item in issue["verification"]
         if item.get("form") == form and item.get("checkId") == check_id),
        None,
    )
    if plan is None:
        raise LedgerError(f"计划中不存在验证项: {form}+{check_id}")
    if set(raw) != {"form", "checkId", "status", "reason"}:
        raise LedgerError("验证结果必须且只能包含 form/checkId/status/reason")
    if raw.get("status") not in VERIFY_STATUSES:
        raise LedgerError(f"验证结果状态非法: {raw.get('status')}")
    if (raw.get("status") == "passed") != (raw.get("reason") is None):
        raise LedgerError("passed 的 reason 必须为 null，其他状态必须填写 reason")
    plan.update(status=raw["status"], reason=raw["reason"])


def add_deferred_regression(ledger: dict[str, Any], issue_id: str, raw: dict[str, Any]) -> None:
    """幂等记录第四步发现的跨批次潜在影响。"""
    if set(raw) != DEFERRED_REGRESSION_FIELDS:
        raise LedgerError(
            "延后回归条目必须且只能包含 page/batchId/reason/suggestedCheck"
        )
    if not all(isinstance(raw.get(key), str) and raw.get(key) for key in DEFERRED_REGRESSION_FIELDS):
        raise LedgerError("延后回归条目字段必须为非空字符串")
    issue = issue_by_id(ledger, issue_id)
    current_batch = ledger.get("task", {}).get("currentBatch")
    if issue.get("batchId") != current_batch:
        raise LedgerError("只能为当前批次 issue 记录延后回归")
    item = deepcopy(raw)
    key = (item["page"], item["batchId"])
    issue.setdefault("deferredRegressions", [])
    positions = {
        (value.get("page"), value.get("batchId")): index
        for index, value in enumerate(issue["deferredRegressions"])
    }
    if key in positions:
        issue["deferredRegressions"][positions[key]] = item
    else:
        issue["deferredRegressions"].append(item)


def reset_task_outputs(path: str, task_id: str) -> dict[str, Any]:
    """无公共记录器时，按明确任务号归档或清理当前 Workflow。"""
    require_unarchived(path)
    ledger_path = os.path.abspath(path)
    om_root = os.path.dirname(ledger_path)
    if (os.path.basename(ledger_path) != "decisions.json"
            or os.path.basename(om_root) != ".onemulti"
            or os.path.islink(om_root) or os.path.islink(ledger_path)):
        raise LedgerError("reset 只允许清理工程内非符号链接的 .onemulti/decisions.json")
    task = load_ledger(ledger_path).get("task") or {}
    if task.get("taskId") != task_id:
        raise LedgerError("只能结束指定的当前 Workflow 任务")
    validate_active_slot(ledger_path, task_id)
    root = Path(om_root)
    preserved = {"SKILL.md", "assets", "references", "scripts", "mcp", ".git",
                 "verification-config.json", ".flow-record.lock", "archive"}
    marker = root / "flow-active-task.json"
    if marker.is_symlink():
        raise LedgerError("当前任务标记不得是符号链接")
    outputs = sorted(item for item in root.iterdir() if item.name not in preserved and item != marker)
    if task["status"] == "completed":
        base = root / "archive"
        if base.is_symlink():
            raise LedgerError("归档目录不得是符号链接")
        archive = base / task_id
        archive.mkdir(parents=True)
        moved = []
        try:
            for target in outputs:
                target.rename(archive / target.name)
                moved.append(target)
            marker.unlink(missing_ok=True)
        except OSError:
            for target in reversed(moved):
                (archive / target.name).rename(target)
            archive.rmdir()
            raise
        return {"disposition": "archived", "archive": str(archive)}
    for target in sorted(outputs, key=lambda item: item.name == "decisions.json"):
        if target.is_dir() and not target.is_symlink():
            shutil.rmtree(target)
        else:
            target.unlink()
    marker.unlink(missing_ok=True)
    return {"disposition": "discarded"}
