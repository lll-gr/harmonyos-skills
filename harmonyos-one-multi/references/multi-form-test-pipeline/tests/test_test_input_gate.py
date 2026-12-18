"""绑定输入 test-input.json（onemulti.test-input/v1）接线回归（main v2.2.150 移植适配）。

main 原 tests/test_test_input_gate.py 测 verification_plan / issue_execution_plan
的 main()（两个 impl 本线不在场）；按其用例语义适配到 generate_cases：探测锁
范围与地址、CLI 输入忽略、--issue-ids 只能收窄、超出报错、不正确走现状路、
缺失现状行为、无输入报错、02-test-cases.json testInput 溯源两态、污染 run 根
拒绝。范围终检在本线由单命令生成天然成立（cases 仅由锁定范围派生）。
v2.3.11 加 isHealth 组：true/false/缺省/非布尔（宽松归缺省+警告+范围锁定保持）、
CLI 路无 isHealth 键、采集重写 02 后 isHealth 保留。
"""
import json
from pathlib import Path
import shutil

import pytest

from assets.hypium.generate_cases import main as generate_main
from assets.hypium.report_builder import collect_run_report

ROOT = Path(__file__).resolve().parents[1]
FIXTURE = ROOT / "tests" / "fixtures" / "recipes"
SN = "recipes-xt2-fixture"
IDS = ["B01-PKG-001", "B01-UI-001"]


@pytest.fixture()
def project(tmp_path):
    """工程根：<tmp>/.onemulti/{decisions.json,output/route-map.json}，run 预创建于 output/ 下。"""
    workspace = tmp_path / ".onemulti"
    (workspace / "output").mkdir(parents=True)
    shutil.copy(FIXTURE / "decisions.json", workspace / "decisions.json")
    shutil.copy(FIXTURE / "route-map.json", workspace / "output" / "route-map.json")
    return tmp_path


def bind_input(project, issue_ids, run_name="run-reval-B01-20261124-093000", **doc_overrides):
    run = project / ".onemulti" / "output" / run_name
    doc = {"schema_version": "onemulti.test-input/v1", "issueIds": list(issue_ids),
           "decisions": ".onemulti/decisions.json", "routeMap": ".onemulti/output/route-map.json"}
    doc.update(doc_overrides)
    (run / "workflow-input").mkdir(parents=True)
    (run / "workflow-input" / "test-input.json").write_text(
        json.dumps(doc, ensure_ascii=False, indent=2), encoding="utf-8")
    return run


def run(project, run_dir, extra=()):
    argv = ["--phase", "case", "--devices", str(FIXTURE / "devices.json"), "--sn", SN,
            "--bundle", "test.recipes", "--skip-check"]
    if run_dir is not None:
        argv += ["--output", str(run_dir)]
    return generate_main([*argv, *extra])


def report_of(run_dir):
    return json.loads((run_dir / "02-test-cases.json").read_text(encoding="utf-8"))


def test_manifest_locks_range_addresses_and_ignores_cli(project, capsys):
    run_dir = bind_input(project, IDS[:1])
    rc = run(project, run_dir, extra=("--decisions", "bogus-decisions.json", "--route-map", "bogus-routes.json"))
    assert rc == 0
    report = report_of(run_dir)
    issues = {case["issueId"] for case in report["adaptTestCases"]}
    assert issues == {IDS[0]}
    assert report["testInput"] == {"source": "manifest", "issueIds": [IDS[0]], "isHealth": False}
    assert "忽略 --decisions/--route-map" in capsys.readouterr().err


def test_cli_issue_ids_can_only_narrow_manifest_range(project):
    run_dir = bind_input(project, IDS)
    rc = run(project, run_dir, extra=("--issue-ids", IDS[0]))
    assert rc == 0
    report = report_of(run_dir)
    assert {case["issueId"] for case in report["adaptTestCases"]} == {IDS[0]}
    assert report["testInput"]["issueIds"] == IDS          # 溯源记绑定全范围，非收窄后


def test_issue_ids_beyond_manifest_rejected(project, capsys):
    run_dir = bind_input(project, IDS[:1])
    rc = run(project, run_dir, extra=("--issue-ids", IDS[1]))
    assert rc == 1
    assert "超出 test-input 绑定范围" in capsys.readouterr().err


def test_invalid_manifest_falls_back_to_cli(project, capsys):
    # v2.5.8：不正确 → CLI 现状路，根名按裸会话首测形态（run 命名闸门）
    run_dir = bind_input(project, IDS, run_name="run-20261123-201922", schema_version="onemulti.test-input/v0")
    rc = run(project, run_dir, extra=(
        "--decisions", str(project / ".onemulti" / "decisions.json"),
        "--route-map", str(project / ".onemulti" / "output" / "route-map.json")))
    assert rc == 0
    assert "不正确，走现状路" in capsys.readouterr().err
    assert report_of(run_dir)["testInput"] == {"source": "decisions"}


# main 9 案语义补全：七类「不正确」形态全部走现状路（test_input.py 照收自 main，
# 其校验分支在本线经 generate_cases 探测路径全覆盖；schema 类见上一用例）。
@pytest.mark.parametrize("mutate", [
    pytest.param(lambda doc: "not-json{", id="unparseable"),
    pytest.param(lambda doc: {**doc, "issueIds": []}, id="issue_ids_empty"),
    pytest.param(lambda doc: {**doc, "issueIds": IDS + IDS[:1]}, id="issue_ids_duplicate"),
    pytest.param(lambda doc: {**doc, "decisions": ".onemulti/missing.json"}, id="decisions_addr_unresolved"),
    pytest.param(lambda doc: {**doc, "routeMap": ""}, id="route_map_addr_missing"),
    pytest.param(lambda doc: {**doc, "issueIds": ["B99-NOT-EXIST"]}, id="issue_ids_unknown"),
])
def test_invalid_manifest_classes_fall_back_to_cli(project, capsys, mutate):
    # v2.5.8：不正确 → CLI 现状路，根名按裸会话首测形态（run 命名闸门）
    run_dir = bind_input(project, IDS, run_name="run-20261123-201922")
    doc_path = run_dir / "workflow-input" / "test-input.json"
    payload = mutate(json.loads(doc_path.read_text(encoding="utf-8")))
    doc_path.write_text(payload if isinstance(payload, str) else
                        json.dumps(payload, ensure_ascii=False), encoding="utf-8")
    rc = run(project, run_dir, extra=(
        "--decisions", str(project / ".onemulti" / "decisions.json"),
        "--route-map", str(project / ".onemulti" / "output" / "route-map.json")))
    assert rc == 0
    assert "不正确，走现状路" in capsys.readouterr().err
    assert report_of(run_dir)["testInput"] == {"source": "decisions"}


def test_missing_manifest_and_no_cli_decisions_rejected(project, capsys):
    run_dir = project / ".onemulti" / "output" / "run-20261124-093012"
    run_dir.mkdir()
    rc = run(project, run_dir)
    assert rc == 1
    assert "未探测到有效的 test-input.json" in capsys.readouterr().err


def test_status_quo_cli_records_decisions_provenance(project, tmp_path):
    run_dir = tmp_path / "run-20261124-093010"
    rc = run(project, None, extra=(
        "--decisions", str(project / ".onemulti" / "decisions.json"),
        "--route-map", str(project / ".onemulti" / "output" / "route-map.json"),
        "--output", str(run_dir)))
    assert rc == 0
    report = report_of(run_dir)
    assert report["testInput"] == {"source": "decisions"}
    assert {case["issueId"] for case in report["adaptTestCases"]} == set(IDS) | {
        case["issueId"] for case in json.loads((FIXTURE / "decisions.json").read_text(encoding="utf-8"))["issues"]}


def test_polluted_precreated_run_rejected(project, capsys):
    run_dir = bind_input(project, IDS)
    (run_dir / "stray.txt").write_text("x", encoding="utf-8")
    rc = run(project, run_dir)
    assert rc == 1
    assert "拒绝覆盖" in capsys.readouterr().err


# --- v2.3.11 isHealth：manifest 健康检查指令（true/false/缺省/非布尔 + CLI 路 + 02 重写保留） ---


def test_manifest_ishealth_true_recorded_and_echoed(project, capsys):
    run_dir = bind_input(project, IDS[:1], isHealth=True)
    rc = run(project, run_dir)
    assert rc == 0
    assert report_of(run_dir)["testInput"] == {
        "source": "manifest", "issueIds": [IDS[0]], "isHealth": True}
    assert json.loads(capsys.readouterr().out)["isHealth"] is True


def test_manifest_ishealth_false_recorded_and_echoed(project, capsys):
    run_dir = bind_input(project, IDS[:1], isHealth=False)
    rc = run(project, run_dir)
    assert rc == 0
    assert report_of(run_dir)["testInput"]["isHealth"] is False
    assert json.loads(capsys.readouterr().out)["isHealth"] is False


def test_manifest_ishealth_absent_defaults_false(project, capsys):
    run_dir = bind_input(project, IDS[:1])
    rc = run(project, run_dir)
    assert rc == 0
    assert report_of(run_dir)["testInput"]["isHealth"] is False      # 缺省显式补 false
    assert json.loads(capsys.readouterr().out)["isHealth"] is False


def test_manifest_ishealth_nonboolean_lenient_keeps_lock(project, capsys):
    run_dir = bind_input(project, IDS[:1], isHealth="yes")
    rc = run(project, run_dir)
    assert rc == 0
    report = report_of(run_dir)
    assert {case["issueId"] for case in report["adaptTestCases"]} == {IDS[0]}   # 范围锁定不受影响
    assert report["testInput"]["isHealth"] is False
    err = capsys.readouterr().err
    assert "isHealth 非布尔" in err
    assert "视为缺省" in err


def test_cli_path_records_no_ishealth(project, tmp_path, capsys):
    run_dir = tmp_path / "run-20261124-093011"
    rc = run(project, None, extra=(
        "--decisions", str(project / ".onemulti" / "decisions.json"),
        "--route-map", str(project / ".onemulti" / "output" / "route-map.json"),
        "--output", str(run_dir)))
    assert rc == 0
    assert report_of(run_dir)["testInput"] == {"source": "decisions"}
    assert json.loads(capsys.readouterr().out)["isHealth"] is None


def test_report_rewrite_preserves_ishealth(project):
    run_dir = bind_input(project, IDS[:1], isHealth=True)
    assert run(project, run_dir) == 0
    collect_run_report(run_dir)   # 采集重写 02（report_builder 整块保留 testInput，v2.2.150 接线）
    assert report_of(run_dir)["testInput"]["isHealth"] is True
