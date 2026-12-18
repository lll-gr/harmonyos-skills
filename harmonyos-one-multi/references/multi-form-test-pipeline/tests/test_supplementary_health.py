import json
from pathlib import Path
import tempfile
import pytest
from assets.hypium.health_batch import run
from assets.hypium.health_cases import prepare, read
from assets.hypium.supplementary_health import summary


def test_summary_advisory_reclassification():
    # v2.3.8 建议级（配套 ux-judge v2.2.12）：advisory fail 不计 fail、单列
    # advised；真实 fail 与建议并存时 fail 主导；存量行（无 advisory 注记）
    # 口径不变（历史 run 重渲染一致）。
    rows = [{"verdict": "fail", "advisory": True}, {"verdict": "pass"}, {"verdict": "skip"}]
    s = summary(rows)
    assert s["fail"] == 0 and s["advised"] == 1 and s["pass"] == 1 and s["skip"] == 1
    assert s["verdict"] == "pass"
    s2 = summary(rows + [{"verdict": "fail"}])
    assert s2["fail"] == 1 and s2["advised"] == 1
    assert s2["verdict"] == "fail"
    s3 = summary([{"verdict": "fail"}, {"verdict": "pass"}])
    assert s3["fail"] == 1 and s3["advised"] == 0 and s3["verdict"] == "fail"


def test_summary_advisory_only_verdict_pass():
    # 仅含建议项 = pass（「通过（附建议）」——用户裁决 2026-11-09）
    s = summary([{"verdict": "fail", "advisory": True}])
    assert s["fail"] == 0 and s["advised"] == 1 and s["pass"] == 0
    assert s["verdict"] == "pass"


def fixture(root):
    prompts=root/"prompts.json"
    prompts.write_text(json.dumps({"items":[{"id":f"UX-H-{n:02d}","evidenceRequirements":[{"role":"page_top" if n==1 else "missing","min":1}]} for n in range(1,7)]}))
    config=root/"config.yaml"
    config.write_text("execute_model: {}")
    for cid in ("A","B"):
        d=root/"cases"/cid
        d.mkdir(parents=True)
        (d/"case.json").write_text(json.dumps(dict(caseId=cid, category="adapt",device_sn="sn",
          pageIdentity={"sourcePath":"home","state":"initial"}, detectionItems=[{"itemId":"adapt"}],
          healthEvidence={"page_top":["initial"]})))
        (d/"view.png").write_bytes(b"image")
        (d/"tree.json").write_text("{}")
        (d/"captures.json").write_text(json.dumps([dict(capture_id="initial",screenshot="view.png",
          layout_tree="tree.json",device_state={"display_width":100})]))
        (d/"result.json").write_text(json.dumps(dict(case_id=cid,judgment_status="completed",
          results=[dict(item_id="adapt",verdict="pass")])))
    return prompts,config


def test_dedup_without_execution_receipts_and_repeat():
    with tempfile.TemporaryDirectory() as t:
        r=Path(t); p,c=fixture(r)
        phase=run(r,p,c,prepare_only=True)
        assert len(phase["caseIds"])==1
        health=read(r/"cases"/phase["caseIds"][0]/"case.json")
        assert set(health["healthEvidenceSet"]["sourceCaseIds"])=={"A","B"}
        assert run(r,p,c,prepare_only=True)["caseIds"]==phase["caseIds"]
        assert run(r,complete=True)["status"]=="pending"


def test_unfinished_adapt_rejected():
    with tempfile.TemporaryDirectory() as t:
        r=Path(t); p,c=fixture(r)
        (r/"cases/A/result.json").unlink()
        import pytest
        with pytest.raises(ValueError,match="适配内容"):
            run(r,p,c,prepare_only=True)


@pytest.mark.parametrize("evidence", [None, {}])
def test_absent_roles_fail_instead_of_empty_completion(evidence):
    with tempfile.TemporaryDirectory() as t:
        r=Path(t); p,c=fixture(r)
        for cid in ("A","B"):
            f=r/"cases"/cid/"case.json"
            value=read(f)
            if evidence is None:
                value.pop("healthEvidence")
            else:
                value["healthEvidence"]=evidence
            f.write_text(json.dumps(value))
        with pytest.raises(ValueError,match="healthEvidence"):
            run(r,p,c,prepare_only=True)
        assert read(r/"health-phase.json")["status"]=="failed"
        with pytest.raises(ValueError):
            run(r,complete=True)


def test_explicit_disabled_before_health_starts():
    with tempfile.TemporaryDirectory() as t:
        r=Path(t); fixture(r)
        assert run(r,disabled=True)["duration_ms"]==0


@pytest.mark.parametrize("failure_scene", [False, True])
def test_zero_cases_only_when_all_adapt_unavailable_without_target_captures(failure_scene):
    with tempfile.TemporaryDirectory() as t:
        r=Path(t); p,c=fixture(r)
        for cid in ("A","B"):
            folder=r/"cases"/cid
            if not failure_scene:
                (folder/"captures.json").unlink()
            case=read(folder/"case.json"); case.pop("healthEvidence")
            (folder/"case.json").write_text(json.dumps(case))
            value=read(folder/"result.json")
            value["results"][0]["verdict"]="skip" if cid=="A" else "blocked"
            (folder/"result.json").write_text(json.dumps(value))
        phase=run(r,p,c,["unused-judge"])
        assert phase["status"]=="completed"
        assert phase["caseIds"]==[]
        assert "skip/blocked" in phase["empty_reason"]
        assert run(r,p,c,["unused-judge"])["status"]=="completed"


def test_partial_missing_annotation_cannot_silently_reduce_health():
    with tempfile.TemporaryDirectory() as t:
        r=Path(t); p,c=fixture(r)
        f=r/"cases/A/case.json"
        value=read(f); value.pop("healthEvidence")
        f.write_text(json.dumps(value))
        with pytest.raises(ValueError,match="A"):
            run(r,p,c,prepare_only=True)
        value["healthEvidence"]={"page_top":["initial"]}
        f.write_text(json.dumps(value))
        assert len(run(r,p,c,prepare_only=True)["caseIds"])==1


def test_annotated_but_no_eligible_checks_is_not_completed():
    with tempfile.TemporaryDirectory() as t:
        r=Path(t); p,c=fixture(r)
        rules=read(p)
        for rule in rules["items"]:
            rule["evidenceRequirements"].append({"role":"another_required_view","min":1})
        p.write_text(json.dumps(rules))
        with pytest.raises(ValueError,match="未生成任何 UX检测"):
            run(r,p,c,prepare_only=True)
        assert read(r/"health-phase.json")["status"]=="failed"
        with pytest.raises(ValueError):
            run(r,complete=True)


def test_copy_failure_keeps_failure_and_rejects_deleting_roles_then_can_retry():
    from unittest.mock import patch
    with tempfile.TemporaryDirectory() as t:
        r=Path(t); p,c=fixture(r)
        with patch("assets.hypium.health_cases.shutil.copy2",side_effect=OSError("[WinError 3] copy failed")):
            with pytest.raises(OSError,match="WinError 3"):
                run(r,p,c,prepare_only=True)
        phase=read(r/"health-phase.json")
        assert phase["status"]=="failed" and "WinError 3" in phase["error"]
        assert not (r/".health-batch.lock").exists()
        assert not (r/".health-cases.lock").exists()
        assert not list(r.glob(".health-stage-*"))
        f=r/"cases/A/case.json"; original=f.read_bytes()
        value=read(f); value.pop("healthEvidence")
        f.write_text(json.dumps(value))
        with pytest.raises(ValueError,match="角色标注已变化"):
            run(r,p,c,prepare_only=True)
        with pytest.raises(ValueError):
            run(r,complete=True)
        with pytest.raises(ValueError,match="不能关闭"):
            run(r,disabled=True)
        assert "WinError 3" in read(r/"health-phase.json")["error"]
        f.write_bytes(original)
        assert len(run(r,p,c,prepare_only=True)["caseIds"])==1


def test_health_paths_fit_windows_limit_at_real_task_depth():
    import shutil
    from unittest.mock import patch
    with tempfile.TemporaryDirectory() as t:
        r=Path(t)/"artifacts"/"multidev-runs"/"20261029-174346-c861ba5c"/"project"/".onemulti"/"output"/"run-20261029-175529-40e5dca3"
        r.mkdir(parents=True)
        p,c=fixture(r)
        copied=[]; copy=shutil.copy2
        def windows_copy(src,dst):
            copied.append(str(dst))
            assert len(str(dst))<260, str(dst)
            return copy(src,dst)
        originals={f:f.read_bytes() for f in (r/"cases").rglob("*") if f.is_file()}
        with patch("assets.hypium.health_cases.shutil.copy2",side_effect=windows_copy):
            ids=prepare(r,["A","B"],p,c)
        assert len(ids)==1 and len(ids[0])==23
        case=read(r/"cases"/ids[0]/"case.json")
        assert len(case["healthEvidenceSet"]["fingerprint"])==64
        assert copied
        assert originals=={f:f.read_bytes() for f in originals}
        cap=read(r/"cases"/ids[0]/"captures.json")[0]
        assert (r/"cases"/ids[0]/cap["screenshot"]).read_bytes()==b"image"
        assert read(r/"cases"/ids[0]/cap["layout_tree"])=={}
        assert prepare(r,["A","B"],p,c)==ids


def test_short_health_id_collision_rejected_without_reusing_evidence():
    from unittest.mock import patch
    with tempfile.TemporaryDirectory() as t:
        r=Path(t); p,c=fixture(r)
        from assets.hypium.health_cases import digest
        ids=prepare(r,["A"],p,c)
        fingerprint=read(r/"cases"/ids[0]/"case.json")["healthEvidenceSet"]["fingerprint"]
        def collision(value):
            original=digest(value)
            return fingerprint[:16]+"0"*48 if "bindings" in value else original
        with patch("assets.hypium.health_cases.digest",side_effect=collision):
            with pytest.raises(ValueError,match="身份不一致"):
                prepare(r,["A"],p,c)


def test_cli_health_judge_roundtrip_and_failed_empty_exit():
    import subprocess
    import sys
    with tempfile.TemporaryDirectory() as t:
        r=Path(t); p,c=fixture(r)
        judge=r/"judge.py"
        judge.write_text('''import argparse,json
from pathlib import Path
p=argparse.ArgumentParser()
p.add_argument("--run-dir")
p.add_argument("--cases",nargs="+")
a=p.parse_args()
for cid in a.cases:
    folder=Path(a.run_dir)/"cases"/cid
    case=json.loads((folder/"case.json").read_text(encoding="utf-8"))
    result=dict(case_id=cid,judgment_status="completed",
                results=[dict(item_id=i["itemId"],verdict="pass") for i in case["detectionItems"]],
                tokens=dict(prompt_tokens=10,completion_tokens=2,total_tokens=12))
    (folder/"result.json").write_text(json.dumps(result),encoding="utf-8")
''',encoding="utf-8")
        cli=Path(__file__).resolve().parents[1]/"assets/hypium/health_batch.py"
        command=[sys.executable,"-X","utf8",str(cli),"--run-dir",str(r),"--prompts",str(p),"--config",str(c),
                 "--judge-command",sys.executable,"-X","utf8",str(judge)]
        completed=subprocess.run(command,capture_output=True,encoding="utf-8")
        assert completed.returncode==0, completed.stderr
        phase=json.loads(completed.stdout)
        assert phase["status"]=="completed" and len(phase["caseIds"])==1
        assert phase["usage"]["total_tokens"]==12
        # A completed manifest cannot hide deletion of the role bindings either.
        f=r/"cases/A/case.json"; value=read(f); value.pop("healthEvidence")
        f.write_text(json.dumps(value))
        rejected=subprocess.run(command,capture_output=True,encoding="utf-8")
        assert rejected.returncode!=0
        assert read(r/"health-phase.json")["status"]=="failed"


def test_cli_judge_command_with_bare_separator_passed_through_verbatim():
    """v2.4.1 修 5：--judge-command 值内裸 `--` 原样透传——SKILL 判定模板内层
    assemble_judge_config --exec-with-key -- python llm_judge.py 形态（首战实战漏网：
    argparse REMAINDER 对裸 -- 的处理随版本变化）。"""
    import subprocess
    import sys
    with tempfile.TemporaryDirectory() as t:
        r=Path(t); p,c=fixture(r)
        argv_record=r/"judge-argv.json"
        judge=r/"judge.py"
        judge.write_text('''import json,sys
from pathlib import Path
Path(sys.argv[1]).write_text(json.dumps(sys.argv),encoding="utf-8")
root=sys.argv[sys.argv.index("--run-dir")+1]
cases=sys.argv[sys.argv.index("--cases")+1:]
for cid in cases:
    folder=Path(root)/"cases"/cid
    case=json.loads((folder/"case.json").read_text(encoding="utf-8"))
    (folder/"result.json").write_text(json.dumps(dict(case_id=cid,judgment_status="completed",
        results=[dict(item_id=i["itemId"],verdict="pass") for i in case["detectionItems"]],
        tokens=dict(prompt_tokens=3,completion_tokens=1,total_tokens=4))),encoding="utf-8")
''',encoding="utf-8")
        cli=Path(__file__).resolve().parents[1]/"assets/hypium/health_batch.py"
        command=[sys.executable,"-X","utf8",str(cli),"--run-dir",str(r),"--prompts",str(p),"--config",str(c),
                 "--judge-command",sys.executable,"-X","utf8",str(judge),str(argv_record),
                 "--exec-with-key","--"]
        completed=subprocess.run(command,capture_output=True,encoding="utf-8")
        assert completed.returncode==0, completed.stderr
        phase=json.loads(completed.stdout)
        assert phase["status"]=="completed"
        assert phase["usage"]["total_tokens"]==4
        recorded=json.loads(argv_record.read_text(encoding="utf-8"))
        # 裸 -- 与其前 --exec-with-key 原样到达判定进程（不经 argparse 二次解释）
        assert recorded[recorded.index("--exec-with-key")+1]=="--"
        assert "--run-dir" in recorded and "--cases" in recorded


def test_batch_judge_then_complete_does_not_repeat_requests():
    from unittest.mock import patch
    from types import SimpleNamespace
    with tempfile.TemporaryDirectory() as t:
        r=Path(t); p,c=fixture(r)
        def judge(command, **kwargs):
            ids=command[command.index("--cases")+1:]
            for cid in ids:
                folder=r/"cases"/cid
                case=read(folder/"case.json")
                (folder/"result.json").write_text(json.dumps(dict(case_id=cid,judgment_status="completed",
                    results=[dict(item_id=i["itemId"],verdict="fail") for i in case["detectionItems"]],
                    tokens={"total_tokens":123})))
            return SimpleNamespace(returncode=0)
        with patch("assets.hypium.health_batch.subprocess.run",side_effect=judge) as mocked:
            assert run(r,p,c,["python","judge.py","--concurrency","8"])["status"]=="completed"
            raw_results = {f: f.read_bytes() for f in (r/"cases").glob("*/result.json")}
            assert run(r,complete=True)["status"]=="completed"
            assert all(f.read_bytes() == raw for f, raw in raw_results.items())
            assert any(item["verdict"] == "fail" for f in (r/"cases").glob("HEALTH*/result.json") for item in read(f)["results"])
            index=read(r/"02-test-cases.json")
            assert len(index["adaptTestCases"])==2
            assert len(index["uxHealthTestCases"])==1
            assert run(r,p,c,["python","judge.py","--concurrency","8"])["usage"]["total_tokens"]==123
            assert mocked.call_count==1


def test_disabled_cannot_reenable():
    import pytest
    with tempfile.TemporaryDirectory() as t:
        r=Path(t); p,c=fixture(r)
        run(r,disabled=True)
        with pytest.raises(ValueError,match="UX检测"):
            run(r,p,c,prepare_only=True)
        assert run(r,complete=True)["disabled"]


def test_failed_judge_keeps_pending_and_releases_lock():
    from unittest.mock import patch
    from types import SimpleNamespace
    with tempfile.TemporaryDirectory() as t:
        r=Path(t); p,c=fixture(r)
        with patch("assets.hypium.health_batch.subprocess.run",return_value=SimpleNamespace(returncode=2)):
            phase=run(r,p,c,["python","judge.py"])
        assert phase["status"]=="pending"
        assert phase["judge_exit_code"]==2
        assert not (r/".health-batch.lock").exists()
        assert run(r,complete=True)["status"]=="pending"
