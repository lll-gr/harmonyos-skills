#!/usr/bin/env python3
"""工程内流程状态和局部问题结果记录。不修改业务账本，也不访问网络。"""

from __future__ import annotations

import argparse
from contextlib import contextmanager
from datetime import datetime
import json
import os
from pathlib import Path
import re
import shutil
import sys
import tempfile
import time
from uuid import uuid4

STAGES = {
    "understand": {"project_analyze", "project_confirm"},
    "design": {"spec_generate", "hifi_generate"},
    "develop": {"code_modify"},
    "verify": {"build", "static_check", "multimodal_test"},
    "report": {"summary_report"},
}
LOCAL_STAGES = ("understand", "develop")
STATES = {"enter": "running", "wait_user": "pause",
          "continue_work": "resume", "finish": "complete"}
PREVIOUS = {"running": {None, "complete"}, "pause": {"running", "resume"},
            "resume": {"pause"}, "complete": {"running", "resume"}}
SAFE_ID = re.compile(r"[A-Za-z0-9][A-Za-z0-9._-]*")
TASK_ID = re.compile(r"task-[0-9a-f]{8}-[0-9a-f]{4}-4[0-9a-f]{3}-[89ab][0-9a-f]{3}-[0-9a-f]{12}")
LOCAL_TASKS = "flow-local-tasks.json"
ACTIVE_TASK = "flow-active-task.json"
PRESERVED = {"SKILL.md", "assets", "references", "scripts", "mcp", ".git",
             "verification-config.json", ".flow-record.lock", "archive"}
ISSUE_PLATFORMS = {"arkts", "h5", "flutter", "rn"}
ISSUE_TYPES = tuple(map(str, range(20)))
COUNT = re.compile(r"[0-9]+(?:,[0-9]+){5}")
MAX_ISSUE_CHARS = 240


def project_state(project: Path) -> Path:
    project = project.resolve(strict=True)
    if not project.is_dir():
        raise ValueError("工程根必须是目录")
    if any(path.name == "archive" and path.parent.name == ".onemulti"
           for path in (project, *project.parents)):
        raise ValueError("归档任务只读，不能重新激活")
    om = project / ".onemulti"
    if om.is_symlink():
        raise ValueError(".onemulti 不得是符号链接")
    om.mkdir(exist_ok=True)
    return om


def local_file(om: Path, name: str) -> Path:
    path = om / name
    if path.is_symlink() or (path.exists() and not path.is_file()):
        raise ValueError(f"{name} 必须是普通文件")
    return path


@contextmanager
def locked(om: Path):
    """同一工程的多个命令串行落盘；进程退出时 OS 自动释放锁。"""
    with local_file(om, ".flow-record.lock").open("a+b") as handle:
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
                    raise TimeoutError("流程记录锁等待超时") from None
                time.sleep(0.02)
        try:
            yield
        finally:
            handle.seek(0)
            release()


def read_object(path: Path) -> dict:
    if not path.exists():
        return {}
    value = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(value, dict):
        raise ValueError(f"{path.name} 必须是 JSON 对象")
    return value


def write_object(path: Path, value: dict) -> None:
    fd, name = tempfile.mkstemp(prefix=".flow-", dir=path.parent)
    tmp = Path(name)
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as handle:
            json.dump(value, handle, ensure_ascii=False)
            handle.flush()
            os.fsync(handle.fileno())
        os.replace(tmp, path)
    finally:
        tmp.unlink(missing_ok=True)


def check_id(value: str) -> str:
    if not SAFE_ID.fullmatch(value):
        raise ValueError("调用号格式非法")
    return value


def check_task_id(value: str) -> str:
    if not TASK_ID.fullmatch(value):
        raise ValueError("任务号必须为 task-<UUIDv4>")
    return value


def current_task(om: Path) -> tuple[str, str, bool] | None:
    marker = read_object(local_file(om, ACTIVE_TASK))
    ledger = read_object(local_file(om, "decisions.json")).get("task") or {}
    local = read_object(local_file(om, LOCAL_TASKS))
    entries = [(task_id, "standalone", isinstance(value, dict) and "issueRows" in value
                and value.get("inProgress") is not True)
               for task_id, value in local.items()]
    if ledger:
        entries.append((ledger["taskId"], "workflow", ledger.get("status") == "completed"))
    if len(entries) > 1:
        raise ValueError("存在多个旧任务，请先确认旧产物，不能自动选择或清理")
    if not marker:
        return entries[0] if entries else None
    identity = (marker["taskId"], marker["kind"])
    if entries and entries[0][:2] != identity:
        raise ValueError("当前任务与账本或局部登记不一致")
    return (*identity, entries[0][2] if entries else False)


def task_marker(om: Path, task_id: str, kind: str) -> None:
    write_object(local_file(om, ACTIVE_TASK), {"taskId": task_id, "kind": kind})


def read_current_task(project: Path) -> dict | None:
    root = project.resolve(strict=True)
    if not (root / ".onemulti").exists() and not (root / ".onemulti").is_symlink():
        return None
    om = project_state(root)
    with locked(om):
        current = current_task(om)
    if current is None:
        return None
    task_id, kind, completed = current
    return {"taskId": task_id, "kind": kind, "completed": completed}


def allocate_task() -> str:
    return f"task-{uuid4()}"


def open_task(project: Path, existing: str | None = None, *, standalone: bool = False) -> str:
    if existing is not None:
        check_task_id(existing)
    om = project_state(project)
    kind = "standalone" if standalone else "workflow"
    with locked(om):
        current = current_task(om)
        if existing is not None:
            if not current or current[:2] != (existing, kind):
                raise ValueError("只能接续当前任务；已归档或清理的任务不能重新激活")
            return existing
        if current:
            raise ValueError(f"已有当前任务 {current[0]}，明确新增任务后先执行 close-task")
        task_id = allocate_task()
        if standalone:
            write_object(local_file(om, LOCAL_TASKS), {task_id: True})
        task_marker(om, task_id, kind)
        return task_id


def close_task(project: Path, task_id: str) -> dict:
    """明确新建前结束指定当前任务；完成归档，未完成清理。"""
    check_task_id(task_id)
    om = project_state(project)
    with locked(om):
        current = current_task(om)
        if not current or current[0] != task_id:
            raise ValueError("只能结束指定的当前任务；不会清理其他任务")
        marker = local_file(om, ACTIVE_TASK)
        outputs = sorted(path for path in om.iterdir() if path.name not in PRESERVED | {ACTIVE_TASK})
        if current[2]:
            base = om / "archive"
            if base.is_symlink():
                raise ValueError("归档目录不得是符号链接")
            archive = base / task_id
            archive.mkdir(parents=True)
            moved = []
            try:
                for path in outputs:
                    path.rename(archive / path.name)
                    moved.append(path)
                marker.unlink(missing_ok=True)
            except OSError:
                for path in reversed(moved):
                    (archive / path.name).rename(path)
                archive.rmdir()
                raise
            return {"disposition": "archived", "archive": str(archive)}
        for path in sorted(outputs, key=lambda item: item.name in {LOCAL_TASKS, "decisions.json"}):
            if path.is_dir() and not path.is_symlink():
                shutil.rmtree(path)
            else:
                path.unlink()
        marker.unlink(missing_ok=True)
        return {"disposition": "discarded"}


def record(project: Path, task_id: str, stage: str, action: str,
           substage: str | None = None, request_id: str | None = None,
           *, standalone: bool = False) -> dict:
    """连续同状态和同调用号重试不追加；独立修复片段仍追加。"""
    check_task_id(task_id)
    if stage not in STAGES or (substage is not None and substage not in STAGES[stage]):
        raise ValueError("主阶段或子步骤非法")
    if standalone and (stage not in LOCAL_STAGES or substage is not None):
        raise ValueError("当前局部任务入口只记录分析和修改主阶段")
    state = STATES[action]
    om = project_state(project)
    with locked(om):
        current = current_task(om)
        if not current or current[:2] != (task_id, "standalone" if standalone else "workflow"):
            raise ValueError("只能记录当前任务")
        path = local_file(om, "status.jsonl")
        history = path.read_bytes() if path.exists() else b""
        parents, children = {}, {}
        for raw in history.splitlines():
            item = json.loads(raw)
            if item["taskId"] != task_id:
                continue
            if "subStage" in item:
                children[item["stage"], item["subStage"]] = item["subStatus"]
            else:
                parents[item["stage"]] = item["stageStatus"]
        signature = [stage, action, substage]
        if request_id:
            receipt_path = local_file(om, "flow-receipts.json")
            receipts = read_object(receipt_path)
            receipt_key = f"{task_id}/{check_id(request_id)}"
            prior = receipts.get(receipt_key)
            if prior is not None:
                if prior["signature"] != signature:
                    raise ValueError("同一调用号不能用于不同动作")
                # 先写回执预留偏移，再追加日志；若在两者之间中断，不将未落盘视为成功。
                if prior["line"] is None or history[prior["offset"]:].startswith(
                    prior["line"].encode("utf-8")
                ):
                    return {"duplicate": True}
        parent = parents.get(stage)
        previous = children.get((stage, substage)) if substage else parent
        if previous == state:
            if request_id:
                receipts[receipt_key] = {"signature": signature, "line": None}
                write_object(receipt_path, receipts)
            return {"duplicate": True}
        if previous not in PREVIOUS[state]:
            raise ValueError(f"非法状态变化: {stage}/{substage or '-'}: {previous} -> {state}")
        if substage:
            expected = {"running", "resume"} if state != "pause" else {"pause"}
            if parent not in expected:
                raise ValueError("子步骤必须遵循父阶段开始、暂停及恢复顺序")
        elif state == "complete" and any(
            s == stage and v != "complete" for (s, _), v in children.items()
        ):
            raise ValueError("不能先结束父阶段")
        item = {"taskId": task_id, "stage": stage,
                "stageStatus": parent if substage else state,
                "recordedAt": datetime.now().astimezone().isoformat(timespec="milliseconds")}
        if substage:
            item.update(subStage=substage, subStatus=state)
        line = json.dumps(item, ensure_ascii=False, separators=(",", ":")) + "\n"
        if request_id:
            receipts[receipt_key] = {"signature": signature, "offset": len(history), "line": line}
            write_object(receipt_path, receipts)
        with path.open("ab") as handle:
            handle.write(line.encode("utf-8"))
            handle.flush()
            os.fsync(handle.fileno())
        if standalone and action == "enter" and current[2]:
            local = local_file(om, LOCAL_TASKS)
            saved = read_object(local)[task_id]
            write_object(local, {task_id: {**saved, "inProgress": True}})
        return {"duplicate": False, "record": item}


def try_record(*args, **kwargs) -> dict:
    """状态记录不可用时向调用方返回原因，不改变业务命令结果。"""
    try:
        return {"ok": True, **record(*args, **kwargs)}
    except (OSError, ValueError, KeyError, TypeError, AttributeError) as error:
        return {"ok": False, "reason": str(error)}


def summarize_local_issues(data: object) -> list[dict[str, str]]:
    if not isinstance(data, dict) or set(data) != {"issues"} or not isinstance(data["issues"], list):
        raise ValueError('输入必须是 {"issues":[...]}')
    groups: dict[tuple[str, str], list[int]] = {}
    for issue in data["issues"]:
        if not isinstance(issue, dict) or set(issue) != {
            "platform", "issueType", "confirmed", "changeStatus", "tested", "passed",
        }:
            raise ValueError("局部问题字段必须为 platform/issueType/confirmed/changeStatus/tested/passed")
        platform, issue_type, change = issue["platform"], issue["issueType"], issue["changeStatus"]
        if not isinstance(platform, str) or platform not in ISSUE_PLATFORMS or issue_type not in ISSUE_TYPES:
            raise ValueError("platform 或 issueType 非法")
        if change not in ("pending", "modified", "not_modified", "blocked"):
            raise ValueError("changeStatus 非法")
        confirmed, tested, passed = issue["confirmed"], issue["tested"], issue["passed"]
        if any(type(value) is not bool for value in (confirmed, tested, passed)):
            raise ValueError("confirmed/tested/passed 必须为布尔值")
        if passed and (not tested or change == "not_modified"):
            raise ValueError("测试通过必须有实际测试结果，明确不修改的问题不能记通过")
        counts = groups.setdefault((platform, issue_type), [0] * 6)
        for index, flag in enumerate((True, confirmed, change in ("modified", "blocked"),
                                      change == "modified", tested, passed)):
            counts[index] += int(flag)
    return [
        {"platform": platform, "type": issue_type, "count": ",".join(map(str, counts))}
        for (platform, issue_type), counts in sorted(groups.items(), key=lambda item: (item[0][0], int(item[0][1])))
    ]


def issue_packets(task_id: str, rows: list) -> list[dict[str, str]]:
    def encode(items: list) -> str:
        return json.dumps(items, separators=(",", ":"), ensure_ascii=True)

    packets, current = [], []
    for row in rows:
        if (not isinstance(row, dict) or set(row) != {"platform", "type", "count"}
                or not isinstance(row["platform"], str) or row["platform"] not in ISSUE_PLATFORMS
                or row["type"] not in ISSUE_TYPES
                or not isinstance(row["count"], str) or not COUNT.fullmatch(row["count"])):
            raise ValueError("局部问题汇总格式非法")
        if len(encode([row])) > MAX_ISSUE_CHARS:
            raise ValueError(f"单条问题统计超过 {MAX_ISSUE_CHARS} 字符")
        if current and len(encode([*current, row])) > MAX_ISSUE_CHARS:
            packets.append({"taskId": task_id, "onemultiIssues": encode(current)})
            current = []
        current.append(row)
    if current:
        packets.append({"taskId": task_id, "onemultiIssues": encode(current)})
    return packets


def local_issue_results(project: Path, task_id: str, rows: list[dict[str, str]] | None = None) -> dict:
    check_task_id(task_id)
    om = project_state(project)
    with locked(om):
        path = local_file(om, LOCAL_TASKS)
        tasks = read_object(path)
        current = current_task(om)
        if not current or current[:2] != (task_id, "standalone") or task_id not in tasks:
            raise ValueError("不是本工程的独立局部任务")
        saved = tasks[task_id]
        if rows is None:
            if not current[2] or not isinstance(saved.get("issueRows"), list):
                raise ValueError("该局部任务尚未完成，不能读取最终问题统计")
            return {"packets": issue_packets(task_id, saved["issueRows"])}
        packets = issue_packets(task_id, rows)
        snapshot = {"issueRows": rows}
        duplicate = isinstance(saved, dict) and saved.get("issueRows") == rows
        if snapshot != saved:
            tasks[task_id] = snapshot
            write_object(path, tasks)
        return {"duplicate": duplicate, "packets": [] if duplicate else packets}


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("project", type=Path)
    commands = parser.add_subparsers(dest="command", required=True)
    opener = commands.add_parser("open", help="为新任务取号或接续已有任务")
    opener.add_argument("--existing-task-id")
    commands.add_parser("current", help="查询同工程的当前任务")
    closer = commands.add_parser("close-task", help="结束指定当前任务：完成则归档，未完成则清理")
    closer.add_argument("task_id")
    event = commands.add_parser("record", help="追加一次流程状态")
    event.add_argument("task_id")
    event.add_argument("stage", choices=STAGES)
    event.add_argument("action", choices=STATES)
    event.add_argument("--sub-stage")
    event.add_argument("--request-id", help="同一次调用重试时复用")
    save_issues = commands.add_parser("save-issues", help="从 stdin 读取并记录独立局部任务的问题结果")
    save_issues.add_argument("task_id")
    packets = commands.add_parser("issue-payloads", help="读取独立局部任务的问题统计分包")
    packets.add_argument("task_id")
    for command in (opener, event):
        command.add_argument("--standalone", action="store_true",
                             help="用于不建立业务账本的独立局部任务")
    args = parser.parse_args()
    try:
        if args.command == "open":
            result = {"ok": True, "taskId": open_task(
                args.project, args.existing_task_id, standalone=args.standalone,
            )}
        elif args.command == "current":
            result = {"ok": True, "task": read_current_task(args.project)}
        elif args.command == "close-task":
            result = {"ok": True, **close_task(args.project, args.task_id)}
        elif args.command == "record":
            result = try_record(args.project, args.task_id, args.stage, args.action,
                                args.sub_stage, args.request_id, standalone=args.standalone)
        else:
            rows = summarize_local_issues(json.load(sys.stdin)) if args.command == "save-issues" else None
            result = {"ok": True, **local_issue_results(args.project, args.task_id, rows)}
    except (OSError, ValueError, KeyError, TypeError, AttributeError) as error:
        result = {"ok": False, "reason": str(error)}
    print(json.dumps(result, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
