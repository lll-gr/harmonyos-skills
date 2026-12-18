#!/usr/bin/env python3
"""读取外部测试结果并回写 Workflow；不执行测试或改写测试目录。"""
from __future__ import annotations

import argparse
import json
from pathlib import Path
import sys
import signal
import time

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from onemulti.ledger import validate_ledger
from onemulti.test_backend import (BackendError, active_runs, backend, begin,
                                   case_issues, read_json, read_runs, report_projection,
                                   ux_runs_for, write_json)
from onemulti.pipeline_sync import sync_batch, sync_project
from onemulti.ux import validate_ux_issues


def _run_root(om: Path, run_dir: Path) -> Path:
    """校验结果目录位于 .onemulti/output 下已有目录，返回其绝对路径。"""
    root = run_dir.resolve()
    if not root.is_dir() or not root.is_relative_to((om / "output").resolve()):
        raise BackendError("结果目录必须是 .onemulti/output 下已有的目录")
    return root


def _check_run_batch(root: Path, ledger: dict, bid: str) -> None:
    """校验 run 的用例归属批次与 task.currentBatch 一致。

    begin/read 按游标批次登记轮次并核算检查项；游标未归位时会把 run 错挂
    到其他批次的轮次池（链接错批 Issue），随后 sync 按错批刷新且该批
    run 池里查不到此目录，后续读取报“已绑定到其他批次/历史轮次”。
    归属判定只看交接与 ADAPT 用例的 issueIds；run 未生成用例时不拦。
    """
    cases_doc = root / "02-test-cases.json"
    if not cases_doc.is_file():
        return
    doc = read_json(cases_doc)
    run_issues: set[str] = set()
    for value in (doc.get("testInput") or {}).get("issueIds", []) or []:
        if isinstance(value, str) and value:
            run_issues.add(value)
    for case in doc.get("adaptTestCases", []) or []:
        if isinstance(case, dict):
            run_issues |= case_issues(case)
    if not run_issues:
        return
    owned = {i.get("issueId"): i.get("batchId") for i in ledger.get("issues", [])}
    foreign = {iid for iid in run_issues if owned.get(iid) != bid}
    if foreign:
        actual = sorted({owned.get(iid) or "未知批次" for iid in foreign})
        raise BackendError(
            f"该 run 的用例属于批次 {'、'.join(actual)}（Issue: {'、'.join(sorted(foreign))}），"
            f"当前 task.currentBatch={bid}；先用 task-ledger.py set-task 归位游标后再读取，"
            "避免轮次与检查结果错挂到其他批次"
        )


def _reject_supplement_run(root: Path) -> None:
    """补测 run 防呆：补测轮（testInput.isSupplementaryTest / mode=supplement|retest）不进业务轮池。

    mode 口径与 read_runs 的回归产物白名单一致（regression/supplement/retest，
    后两者为补测通道）。业务 begin/read 遇补测 run 会把它当新业务轮登记
    （过滤后的池里查不到该 runDir），随后 sync_batch 按子集整批刷新、轮次
    推导也会占号——补测结果的唯一入口是 supplement-test-ledger.py write-back。
    """
    cases_doc = root / "02-test-cases.json"
    if cases_doc.is_file() and (read_json(cases_doc).get("testInput") or {}).get(
            "isSupplementaryTest") is True:
        raise BackendError("这是补测 run（testInput.isSupplementaryTest）：业务 begin/read 不消费补测轮，"
                           "结果请经 supplement-test-ledger.py write-back --manifest <作废清单> --run-dir 回写")
    regression_doc = root / "regression.json"
    if regression_doc.is_file() and read_json(regression_doc).get("mode") in ("supplement", "retest"):
        raise BackendError("这是补测 run（regression mode=supplement/retest）：业务 begin/read 不消费补测轮，"
                           "结果请经 supplement-test-ledger.py write-back --manifest <作废清单> --run-dir 回写")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("status", "begin", "read", "collect", "watch"))
    parser.add_argument("project", nargs="?", default=".")
    parser.add_argument("--run-dir", type=Path, help="实际返回的结果目录；read 可直接读取，无需先 begin")
    parser.add_argument("--round", type=int, help="实际修复轮次；首次默认 1")
    parser.add_argument("--repair-summary", help="本轮实际代码修复说明，供 pipeline read/begin 使用")
    parser.add_argument("--ux-repair", action="store_true",
                        help="UX 修复验证轮：独立于外层 Issue 循环，最多 3 轮，仅 pipeline begin/read/collect 使用")
    parser.add_argument("--finished", action="store_true", help="确认本轮外部执行与报告刷新已结束，仅 collect 使用")
    parser.add_argument("--interrupted", action="store_true", help="记录已中断并读取已有结果，供 read/collect 使用")
    parser.add_argument("--resume", action="store_true", help="恢复同一结果目录的读取，供 read/collect 使用")
    parser.add_argument("--interval", type=float, default=5, help="watch 同步间隔秒数，默认 5")
    args = parser.parse_args()
    om = Path(args.project).resolve() / ".onemulti"
    try:
        if args.interval < 1 or sum((args.finished, args.interrupted, args.resume)) > 1:
            raise BackendError("同步间隔至少1秒；finished/interrupted 不能同时使用")
        if args.interrupted and args.action not in {"read", "collect"}:
            raise BackendError("--interrupted 只用于 read/collect")
        if args.resume and args.action not in {"read", "collect"}:
            raise BackendError("--resume 只用于 read/collect")
        if args.action == "watch":
            watch(om, args.interval)
            return 0
        existing = read_json(om / "decisions.json") if (om / "decisions.json").is_file() else {}
        selected = backend(om, existing) if existing.get("task") else backend(om)
        if args.action == "status":
            notes = []
            if (om / "decisions.json").is_file():
                existing = read_json(om / "decisions.json")
                if existing.get("task"):
                    notes = sync_project(om)
                    selected = backend(om, existing)
            print(json.dumps({"testBackend": selected, "config": str(om / "verification-config.json"),
                              "reference": f"references/verification-{'pipeline' if selected == 'pipeline' else 'builtin'}.md",
                              "syncWarnings": notes}, ensure_ascii=False))
            return 0
        ledger_path, index_path = om / "decisions.json", om / "evidence" / "index.json"
        ledger, index = read_json(ledger_path), read_json(index_path)
        errors = validate_ledger(ledger)
        if errors or index.get("taskId") != ledger["task"]["taskId"]:
            raise BackendError("账本无效或 evidence 不属于本任务: " + "; ".join(errors))
        if args.finished and args.action != "collect":
            raise BackendError("--finished 只用于 collect")
        if args.run_dir and args.action not in {"begin", "read"}:
            raise BackendError("--run-dir 只用于 read/begin")
        if args.repair_summary is not None and args.action not in {"begin", "read"}:
            raise BackendError("--repair-summary 只用于 read/begin")
        if args.ux_repair and args.action not in {"begin", "read", "collect"}:
            raise BackendError("--ux-repair 只用于 read/begin/collect")
        bid = ledger["task"]["currentBatch"]
        selected = backend(om, ledger, bid)
        if args.action == "begin":
            if args.run_dir is not None:
                root = _run_root(om, args.run_dir)
                _reject_supplement_run(root)
                _check_run_batch(root, ledger, bid)
            record = begin(om, ledger, index, args.round if args.round is not None else 1,
                           args.run_dir, args.repair_summary, ux_repair=args.ux_repair)
            if selected == "builtin":
                for issue in ledger["issues"]:
                    if issue["batchId"] == bid and issue["changeStatus"] == "modified":
                        for check in issue["verification"]:
                            check.update(status="not_verified", reason="原有测试待执行")
            else:
                sync_batch(om, ledger, index, bid)
            persist(ledger_path, index_path, ledger, index)
            print(json.dumps(record["data"], ensure_ascii=False))
            return 0
        # 轮次池隔离：--ux-repair 操作 uxEntries 池（begin/read/collect），Issue 轮在 entries 池。
        records = ux_runs_for(index, bid) if args.ux_repair else active_runs(index, bid)
        if args.action == "read" and args.run_dir is not None:
            if selected != "pipeline":
                raise BackendError("--run-dir 仅用于读取 pipeline 结果")
            root = _run_root(om, args.run_dir)
            _reject_supplement_run(root)
            if not args.ux_repair:
                _check_run_batch(root, ledger, bid)
            relative = root.relative_to(om.resolve()).as_posix()
            pool = records
            existing = next((e for e in pool if e.get("data", {}).get("runDir") == relative), None)
            if existing is None:
                if args.ux_repair:
                    # UX 修复轮次独立于外层 issue 轮：按本批已有 uxRepair 记录推导 1..3，
                    # 不沿用 issue 轮次（可能已是 4/5，会被 begin 拒绝）。
                    round_number = (args.round if args.round is not None
                                    else 1 + len(pool))
                else:
                    round_number = args.round if args.round is not None else (
                        records[-1]["round"] + bool(args.repair_summary)
                        if records and records[-1]["data"]["backend"] == "pipeline" else 1)
                # Retain source provenance in Workflow only, during result reading.
                begin(om, ledger, index, round_number, root, args.repair_summary, ux_repair=args.ux_repair)
                records = ux_runs_for(index, bid) if args.ux_repair else active_runs(index, bid)
                # begin 补登记后同步别名：pool 必须与刷新后的 records 指向同一池，
                # 否则空池首读在下方 pool[-1] 越界、非空池新目录会错靶旧记录。
                pool = records
            elif not pool or existing is not pool[-1]:
                raise BackendError("结果目录已用于其他批次或历史轮次，请读取本次调用返回的目录")
            elif (args.round is not None and args.round != existing["round"]) or (
                args.repair_summary is not None and args.repair_summary != existing["data"].get("repairSummary")):
                raise BackendError("同一结果目录不能改写修复轮次或修复说明")
            # Explicit reads refresh changed source files; legacy collect stays supported.
            for name in ("reportDigest", "casesDigest", "localDigest"):
                pool[-1]["data"].pop(name, None)
        if selected != "pipeline" or not records or records[-1]["data"]["backend"] != "pipeline":
            raise BackendError("当前批次没有测试结果，请用 read --run-dir 提供本次实际结果目录")
        if args.action == "collect" and args.finished:
            records[-1]["data"]["finished"] = True
            # 显式封版取代此前的中断标记，避免 finished/interrupted 同真。
            records[-1]["data"]["interrupted"] = False
            for name in ("reportDigest", "mapDigest", "casesDigest", "localDigest"):
                records[-1]["data"].pop(name, None)
        if args.interrupted or args.resume:
            records[-1]["data"]["finished"] = False
        # Streaming reports may change after an earlier collect; only finalized
        # runs are sealed. Interrupted runs remain resumable.
        if not records[-1]["data"].get("finished"):
            for name in ("reportDigest", "casesDigest", "localDigest"):
                records[-1]["data"].pop(name, None)
        sync_warnings = sync_batch(om, ledger, index, bid, interrupted=args.interrupted,
                                   resume=args.resume, ux_repair=args.ux_repair)
        _, _, info = report_projection(om, ledger, index)
        if args.ux_repair:
            # UX 修复轮读取：输出本轮 UX 通道视图；Issue 侧统计视图不受 UX 轮影响。
            current = {"backend": "pipeline", "runs": read_runs(om, ledger, [records[-1]])}
        else:
            current = info[bid]
        if args.action == "collect":
            latest = current["runs"][-1]
            for entry in [*index["entries"], *index.get("uxEntries", [])]:
                if entry["evidenceId"] == records[-1]["evidenceId"]:
                    for name in ("reportDigest", "casesDigest", "localDigest"):
                        if args.finished and name in latest:
                            entry["data"][name] = latest[name]
        persist(ledger_path, index_path, ledger, index)
        latest_results = current["runs"][-1]["results"]
        print(json.dumps({"batchId": bid, **current,
                          "counts": {s: sum(r["status"] == s for r in latest_results)
                                     for s in ("passed", "failed", "not_verified", "not_applicable")},
                          "syncWarnings": sync_warnings, "written": True}, ensure_ascii=False))
        return 0
    except (BackendError, OSError, KeyError, TypeError, ValueError) as error:
        print(f"ERROR: {error}", file=sys.stderr)
        return 2


def watch(om: Path, interval: float) -> None:
    """Run alongside the external executor; graceful stop makes one last sync.

    SIGKILL/host loss cannot run cleanup. status/read/report recover from files.
    """
    stopped = False
    def stop(signum, frame):
        nonlocal stopped
        stopped = True
    signal.signal(signal.SIGTERM, stop)
    signal.signal(signal.SIGINT, stop)
    bid = read_json(om / "decisions.json")["task"]["currentBatch"]
    records = active_runs(read_json(om / "evidence/index.json"), bid)
    if not records or records[-1]["data"]["backend"] != "pipeline":
        raise BackendError("watch 需要当前批已绑定 pipeline run")
    last = None
    while not stopped:
        notes = sync_project(om, [bid])
        ledger = read_json(om / "decisions.json")
        index = read_json(om / "evidence/index.json")
        _, _, info = report_projection(om, ledger, index)
        run = (info.get(bid, {}).get("runs") or [{}])[-1]
        view = [{"issueId": i["issueId"], "verification": i["verification"]}
                for i in ledger["issues"] if i["batchId"] == bid]
        message = json.dumps({"batchId": bid, "progress": view, "finished": run.get("finished", False),
                              "interrupted": run.get("interrupted", False), "syncWarnings": notes}, ensure_ascii=False)
        if message != last:
            print(message, flush=True)
            last = message
        if run.get("finished") or run.get("interrupted"):
            return
        time.sleep(interval)
    sync_project(om, [bid], interrupted=True)


def persist(ledger_path: Path, index_path: Path, ledger: dict, index: dict) -> None:
    """Validate before replacing either file; roll back both on a write failure."""
    from onemulti.reporting import validate_evidence
    errors = validate_ledger(ledger)
    if errors:
        raise BackendError("; ".join(errors))
    ux_errors = validate_ux_issues(ledger)
    if ux_errors:
        raise BackendError("uxIssues 校验失败: " + "; ".join(ux_errors))
    validate_evidence(index, ledger, ledger_path.parent)
    previous_ledger, previous_index = read_json(ledger_path), read_json(index_path)
    try:
        write_json(index_path, index)
        write_json(ledger_path, ledger)
    except OSError:
        write_json(index_path, previous_index)
        write_json(ledger_path, previous_ledger)
        raise


if __name__ == "__main__":
    raise SystemExit(main())
