"""目标驱动 Adapt 闭环后复用证据进行独立 Health 检查，无设备操作。"""
import argparse
from datetime import datetime, timezone
import hashlib
import json
import subprocess
import sys
import time
from pathlib import Path
try:
    from .health_cases import prepare, health_cases, read, write
    from .report_builder import collect_run_report
except ImportError:
    from health_cases import prepare, health_cases, read, write
    from report_builder import collect_run_report


def now():
    return datetime.now(timezone.utc).isoformat()


def validate_sources(root, adapt, phase, freeze=False):
    """Freeze declared evidence before generation, so a failed attempt cannot shed roles."""
    snapshot, sources, missing = {}, [], []
    for row in adapt:
        cid = row["caseId"]
        folder = root/"cases"/cid
        case = read(folder/"case.json")
        captures = read(folder/"captures.json") if (folder/"captures.json").exists() else []
        value = {k: case.get(k) for k in ("healthEvidence", "pageIdentity", "device_sn", "app_package", "form")}
        value["captures"] = captures
        snapshot[cid] = hashlib.sha256(json.dumps(value, sort_keys=True, ensure_ascii=False).encode()).hexdigest()
        evidence = case.get("healthEvidence")
        # Unavailable cases may contain only a failure scene, not target-page evidence.
        if row["status"] in ("skip", "blocked") and not evidence:
            continue
        if captures:
            sources.append(cid)
            if not isinstance(evidence, dict) or not any(evidence.values()):
                missing.append(cid)
        elif row["status"] not in ("skip", "blocked"):
            missing.append(cid)
    if phase.get("sourceEvidence") is not None and phase["sourceEvidence"] != snapshot:
        raise ValueError("UX检测来源证据或角色标注已变化，不能删除标注或采证来跳过失败")
    if missing:
        raise ValueError("UX检测来源缺少采证或 healthEvidence 角色标注：" + ", ".join(missing))
    if freeze:
        phase["sourceEvidence"] = snapshot
    return sources


def run(root, prompts=None, config=None, command=None, prepare_only=False, complete=False, disabled=False):
    root = Path(root).resolve()
    lock = root / ".health-batch.lock"
    with lock.open("x"):
        pass
    path = root/"health-phase.json"
    phase = dict(started_at=now(), schema="onemulti.health-phase/v1")
    try:
        if path.exists():
            phase = read(path)
        report = collect_run_report(root)
        adapt = [c for c in report["cases"] if not read(root/"cases"/c["caseId"]/"case.json").get("healthEvidenceSet")]
        if not adapt or any(c["status"] == "pending" for c in adapt):
            raise ValueError("所有适配内容必须先完成判定")
        if disabled:
            if health_cases(root) or phase.get("sourceEvidence") is not None or phase.get("status") == "failed":
                raise ValueError("UX检测已开始或失败，不能关闭来跳过")
            phase.update(disabled=True, status="completed", duration_ms=0, usage={}, caseIds=[])
            write(path, phase)
            return phase
        if phase.get("disabled"):
            if complete:
                return phase
            raise ValueError("UX检测已关闭，不能在同一 run 中重新启用")
        sources = validate_sources(root, adapt, phase)
        if phase.get("status") == "completed" and sources and not phase.get("caseIds"):
            raise ValueError("已有适配内容采证但 UX检测集合为空，不能报告完成")
        if phase.get("status") == "completed" and not complete:
            # Validate frozen inputs and results, without reopening a finished phase.
            if prompts and config:
                fingerprint = hashlib.sha256(Path(prompts).read_bytes()+b"\0"+Path(config).read_bytes()).hexdigest()
                if phase.get("configuration") != fingerprint:
                    raise ValueError("UX检测契约或配置已变化")
            return run_completed(root, phase)
        if not complete:
            if not prompts or not config or not prepare_only and not command:
                raise ValueError("需要 --prompts、--config 和 --judge-command（或 --prepare-only）")
            fingerprint = hashlib.sha256(Path(prompts).read_bytes()+b"\0"+Path(config).read_bytes()).hexdigest()
            if phase.get("configuration") not in (None, fingerprint):
                raise ValueError("UX检测契约或配置已变化")
            phase["configuration"] = fingerprint
            started = time.monotonic()
            validate_sources(root, adapt, phase, freeze=True)
            phase.update(status="preparing")
            phase.pop("error", None)
            phase.pop("last_error", None)
            write(path, phase)
            try:
                from .supplementary_health import select_health
            except ImportError:
                from supplementary_health import select_health
            phase["excludedChecks"] = {cid: select_health(root/"cases"/cid, prompts)[0].get("excluded", []) for cid in sources}
            ids = prepare(root, sources, prompts, config)
            if sources and not ids:
                raise ValueError("已有适配内容采证但未生成任何 UX检测，请检查真实场景的角色绑定；不能报告完成")
            phase.update(caseIds=ids, generation_duration_ms=round((time.monotonic()-started)*1000), status="prepared")
            if not sources:
                phase["empty_reason"] = "所有适配内容均为 skip/blocked，且无可复用的目标页采证"
            write(path, phase)
            if prepare_only:
                return phase
            pending = [cid for cid in ids if not (root/"cases"/cid/"result.json").exists()
                       or read(root/"cases"/cid/"result.json").get("judgment_status") != "completed"]
            if pending:
                phase["status"] = "judging"
                write(path, phase)
                started = time.monotonic()
                try:
                    result = subprocess.run([*command, "--run-dir", str(root), "--cases", *pending], check=False)
                    phase["judge_exit_code"] = result.returncode
                finally:
                    phase["judgment_duration_ms"] = phase.get("judgment_duration_ms", 0)+round((time.monotonic()-started)*1000)
                    write(path, phase)
        elif not path.exists() or "caseIds" not in phase:
            raise ValueError("尚未生成 UX检测")
        elif phase.get("status") == "failed":
            raise ValueError("UX检测生成失败，修复原因后重新运行，不能直接确认完成")
        if sources and not phase["caseIds"]:
            raise ValueError("已有适配内容采证但 UX检测集合为空，不能报告完成")
        report = collect_run_report(root)
        ids = set(phase["caseIds"])
        if ids != {c["caseId"] for c in health_cases(root)}:
            raise ValueError("UX检测用例集合与阶段清单不一致")
        rows = [c for c in report["cases"] if c["caseId"] in ids]
        pending = [c["caseId"] for c in rows if c["status"] == "pending"]
        phase["usage"] = {k: sum((c["result"] or {}).get("tokens", {}).get(k, 0) for c in rows)
                          for k in ("prompt_tokens", "completion_tokens", "total_tokens")}
        phase["pending"] = pending
        phase["status"] = "pending" if pending else "completed"
        if phase["status"] == "completed":
            phase["completed_at"] = phase.get("completed_at") or now()
            phase["duration_ms"] = round((datetime.fromisoformat(phase["completed_at"])-datetime.fromisoformat(phase["started_at"])).total_seconds()*1000)
        write(path, phase)
        return phase
    except Exception as exc:
        if phase.get("status") == "failed" and phase.get("error"):
            phase["last_error"] = str(exc)
        else:
            phase["error"] = str(exc)
        phase["status"] = "failed"
        phase.pop("completed_at", None)
        phase.pop("duration_ms", None)
        write(path, phase)
        raise
    finally:
        lock.unlink(missing_ok=True)


def run_completed(root, phase):
    rows = collect_run_report(root)["cases"]
    ids = set(phase["caseIds"])
    health_ids = {c["caseId"] for c in health_cases(root)}
    if health_ids != ids or any(c["status"] == "pending" for c in rows if c["caseId"] in ids):
        raise ValueError("已完成 UX检测的结果缺失或集合已变化")
    return phase


def _split_judge_command(argv):
    """v2.4.1 修 5：--judge-command 的值常含裸 `--`（SKILL 判定模板内层
    assemble_judge_config --exec-with-key -- python llm_judge.py ...），argparse REMAINDER
    对裸 `--` 的处理随版本变化（3.12 实测报 unrecognized arguments: --，首战即此故障）。
    故在 parse 前手工切分：--judge-command 之后的全部 token 原样透传给判定命令，不走 argparse。"""
    if "--judge-command" in argv:
        index = argv.index("--judge-command")
        tail = argv[index + 1:]
        if tail:
            return list(argv[:index]), tail
    return list(argv), None


def main(argv=None):
    raw = list(sys.argv[1:] if argv is None else argv)
    raw, judge_command = _split_judge_command(raw)
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--run-dir", required=True)
    p.add_argument("--prompts")
    p.add_argument("--config")
    p.add_argument("--prepare-only", action="store_true")
    p.add_argument("--complete", action="store_true")
    p.add_argument("--disabled", action="store_true")
    p.add_argument("--judge-command", nargs=argparse.REMAINDER,
                   help="判定命令及其参数（值内裸 -- 亦原样透传，v2.4.1 手工切分）")
    a = p.parse_args(raw)
    import json
    result = run(a.run_dir, a.prompts, a.config, judge_command if judge_command is not None else a.judge_command,
                 a.prepare_only, a.complete, a.disabled)
    print(json.dumps(result, ensure_ascii=False))
    if result["status"] == "pending":
        p.exit(2, "UX检测尚有未完成判定\n")


if __name__ == "__main__":
    main()
