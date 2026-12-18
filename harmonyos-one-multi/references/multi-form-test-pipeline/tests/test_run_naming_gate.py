"""run 命名规范正典与入口闸门回归（v2.5.8；v2.5.9 增 supp 第五形态，run_naming.py / generate_cases / prepare_regression）。

六形态：平台首测 run-<批次>-<ts>（batchId 声明）、裸会话 run-<ts>[-hex8]（CLI 现状路）、
Issue 复验 run-reval-<批次>-<ts>（prepare_regression / issueIds）、UX 复验
run-uxr-<批次>-<ts>（uxIssueIds）、断点补测 run-supp-<批次>-<断点段>-<ts>
（supplementBreakpoints，v2.5.9——supp 通道专项回归见 tests/test_supplement_gate.py）、
补测轮 run-supp-<批次>-<ts>（isSupplementaryTest，v2.5.13——与断点补测同前缀、段数
区分；补测轮专项回归见 tests/test_supplementary_test_gate.py）。
闸门教义：被拒即教（报错附期望形态与可抄样例）+ 零写入 exit 1。违规实录形态
revalidate-b01-20261123-201922 即负例原型（自创前缀）。

覆盖：正则分类正/负例、报错文案要素、generate_cases 四通道闸门（被拒不写；平台形态
生成范围 = 批次全部 Issue；--issue-ids 只能收窄且不得跨批；batchId 段规/双键并存走
issue 门回退语义）、prepare_regression 闸门（被拒不写 / 默认名批次推导 + multi 回落）。
"""
import contextlib
import importlib.util
import io
import json
import shutil
import sys
from pathlib import Path

import pytest

from assets.hypium.generate_cases import main as generate_main
from assets.hypium.run_naming import REVAL_RE, classify, reject_message, validate_run_name
from assets.hypium.test_input import load_test_input

ROOT = Path(__file__).resolve().parents[1]
FIXTURE = ROOT / "tests" / "fixtures" / "recipes"
SN = "recipes-xt2-fixture"

_spec = importlib.util.spec_from_file_location(
    "prepare_regression_gate", ROOT / "assets/hypium/prepare_regression.py")
prepare_module = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(prepare_module)


def batch_issues():
    doc = json.loads((FIXTURE / "decisions.json").read_text(encoding="utf-8"))
    return sorted(i["issueId"] for i in doc["issues"] if i.get("batchId") == "B01")


@pytest.fixture()
def project(tmp_path):
    workspace = tmp_path / ".onemulti"
    (workspace / "output").mkdir(parents=True)
    shutil.copy(FIXTURE / "decisions.json", workspace / "decisions.json")
    shutil.copy(FIXTURE / "route-map.json", workspace / "output" / "route-map.json")
    return tmp_path


@pytest.fixture()
def ux_project(tmp_path):
    """UX 门最小工程：decisions 带 uxIssues（B06-UX-001，单批 B06）。"""
    workspace = tmp_path / ".onemulti"
    (workspace / "output").mkdir(parents=True)
    (workspace / "decisions.json").write_text(json.dumps(dict(
        schemaVersion=4,
        issues=[dict(issueId="B01-PKG-001", batchId="B01", pages=["p"], targetForms=["phone"])],
        uxIssues=[dict(issueId="B06-UX-001", batchId="B06",
                       pages=["pages/BillPage.ets"], targetForms=["tablet"])]), ensure_ascii=False),
        encoding="utf-8")
    (workspace / "output" / "route-map.json").write_text("{}", encoding="utf-8")
    return tmp_path


def write_input(run_dir, doc):
    (run_dir / "workflow-input").mkdir(parents=True)
    (run_dir / "workflow-input" / "test-input.json").write_text(
        json.dumps(doc, ensure_ascii=False, indent=2), encoding="utf-8")
    return run_dir


def bind_issue_input(run_dir, issue_ids, **doc_overrides):
    doc = {"schema_version": "onemulti.test-input/v1", "issueIds": list(issue_ids),
           "decisions": ".onemulti/decisions.json",
           "routeMap": ".onemulti/output/route-map.json"}
    doc.update(doc_overrides)
    return write_input(run_dir, doc)


def bind_platform_input(run_dir, batch_id="B01", **doc_overrides):
    doc = {"schema_version": "onemulti.test-input/v1", "batchId": batch_id,
           "decisions": ".onemulti/decisions.json",
           "routeMap": ".onemulti/output/route-map.json"}
    doc.update(doc_overrides)
    return write_input(run_dir, doc)


def bind_ux_input(run_dir, ux_ids=("B06-UX-001",)):
    doc = {"schema_version": "onemulti.test-input/v1", "uxIssueIds": list(ux_ids),
           "decisions": ".onemulti/decisions.json",
           "routeMap": ".onemulti/output/route-map.json"}
    return write_input(run_dir, doc)


def run(run_dir, extra=()):
    argv = ["--phase", "case", "--devices", str(FIXTURE / "devices.json"), "--sn", SN,
            "--bundle", "test.recipes", "--skip-check"]
    if run_dir is not None:
        argv += ["--output", str(run_dir)]
    return generate_main([*argv, *extra])


def report_of(run_dir):
    return json.loads((run_dir / "02-test-cases.json").read_text(encoding="utf-8"))


# --- run_naming 单元（正典六形态；补测轮第六形态专项回归见 test_supplementary_test_gate.py） ---

@pytest.mark.parametrize("name,expected", [
    ("run-B01-20261124-093015", "platform"),
    ("run-multi-20261124-093015", "platform"),
    ("run-reval-B01-20261124-093015", "reval"),
    ("run-uxr-B01-20261124-093015", "uxr"),
    ("run-20261124-093015", "bare"),
    ("run-20261124-093015-ab12cd34", "bare"),
    ("run-20261124-093015-1234", "bare"),
])
def test_classify_positive(name, expected):
    assert classify(name) == expected


@pytest.mark.parametrize("name", [
    "revalidate-b01-20261123-201922",       # 违规实录：自创前缀
    "RUN-B01-20261124-093015",              # 大小写敏感
    "run-B01-20261124-093015-ab",           # 平台形不带十六进制后缀
    "run-B0123456789012345-20261124-093015",  # 批次段 17 位超限
    "run-reval-b01-20261123",               # 时间戳缺第二段
    "run-reval-B01-20261124-093015-x",      # 多余尾缀
    "run-uxr-B01-20261124-09301",           # 时间戳第二段 5 位
    "plain-run",
    "run-x",
    "",
])
def test_classify_negative(name):
    # 注：run-uxr-20261124-093015 属合法平台形态（批次段可为 "uxr"）——形态判定只看
    # 结构；跨形态误用（UX 通道传平台形名）由通道闸门按期望形态比对拒绝。
    assert classify(name) is None


def test_reject_message_teaching_elements():
    msg = reject_message("revalidate-b01-20261123-201922", "reval")
    assert "revalidate-b01-20261123-201922" in msg
    assert "期望形态: run-reval-<批次>-<YYYYMMDD>-<HHMMSS>" in msg
    assert "可抄样例: run-reval-B01-20261124-093015" in msg
    assert "不得绕闸" in msg


def test_validate_run_name_ok_and_bad():
    assert validate_run_name("run-reval-B01-20261124-093015", "reval") is None
    assert validate_run_name("run-20261124-093015", "reval") is not None
    assert validate_run_name("run-B01-20261124-093015", "bare") is not None


# --- test_input 平台首测形态（batchId 声明） ---

def test_load_test_input_platform_form(project):
    run_dir = bind_platform_input(project / ".onemulti" / "output" / "run-B01-20261124-093000")
    manifest, reason = load_test_input(run_dir)
    assert reason is None
    assert manifest["batchId"] == "B01"
    assert manifest["batchIssueIds"] == batch_issues()
    assert manifest["isHealth"] is False


def test_load_test_input_platform_unknown_batch(project):
    run_dir = bind_platform_input(project / ".onemulti" / "output" / "run-B99-20261124-093000",
                                  batch_id="B99")
    manifest, reason = load_test_input(run_dir)
    assert manifest is None
    assert "批次在 decisions 中没有 Issue" in reason


# --- generate_cases 闸门：四通道被拒即教 + 零写入 ---

def test_reval_manifest_rejects_nonconforming_name(project, capsys):
    run_dir = bind_issue_input(
        project / ".onemulti" / "output" / "revalidate-b01-20261123-201922", ["B01-PKG-001"])
    rc = run(run_dir)
    assert rc == 1
    err = capsys.readouterr().err
    assert "期望形态: run-reval-" in err
    assert "可抄样例: run-reval-B01-20261124-093015" in err
    # 零写入：run 根仅剩 workflow-input
    assert sorted(p.name for p in run_dir.iterdir()) == ["workflow-input"]


def test_uxr_gate_rejects_nonconforming_name(ux_project, capsys):
    run_dir = bind_ux_input(ux_project / ".onemulti" / "output" / "run-uxr-20261124-093015")
    rc = run(run_dir)
    assert rc == 1
    err = capsys.readouterr().err
    assert "期望形态: run-uxr-" in err
    assert sorted(p.name for p in run_dir.iterdir()) == ["workflow-input"]


def test_platform_manifest_rejects_wrong_form(project, capsys):
    run_dir = bind_platform_input(
        project / ".onemulti" / "output" / "run-reval-B01-20261124-093000")
    rc = run(run_dir)
    assert rc == 1
    err = capsys.readouterr().err
    assert "期望形态: run-<批次>-<YYYYMMDD>-<HHMMSS>" in err
    assert sorted(p.name for p in run_dir.iterdir()) == ["workflow-input"]


def test_platform_manifest_generates_batch_scope(project):
    run_dir = bind_platform_input(project / ".onemulti" / "output" / "run-B01-20261124-093000")
    rc = run(run_dir)
    assert rc == 0
    report = report_of(run_dir)
    expected = batch_issues()
    assert report["testInput"] == {"source": "manifest", "batchId": "B01",
                                   "issueIds": expected, "isHealth": False}
    assert {case["issueId"] for case in report["adaptTestCases"]} == set(expected)


def test_platform_manifest_narrowing_beyond_batch_rejected(project, capsys):
    run_dir = bind_platform_input(project / ".onemulti" / "output" / "run-B01-20261124-093001")
    rc = run(run_dir, extra=("--issue-ids", "B02-UI-001"))
    assert rc == 1
    assert "超出批次 B01 的绑定范围" in capsys.readouterr().err


def test_platform_manifest_bad_batch_falls_back_to_cli(project, capsys):
    # 沿 issue 门「不正确一律视为没有」回退语义；CLI 现状路根名按裸会话形态
    run_dir = bind_platform_input(
        project / ".onemulti" / "output" / "run-20261123-201922", batch_id="B 01")
    rc = run(run_dir, extra=(
        "--decisions", str(project / ".onemulti" / "decisions.json"),
        "--route-map", str(project / ".onemulti" / "output" / "route-map.json")))
    assert rc == 0
    assert "batchId 须为字母数字 1~16 位" in capsys.readouterr().err
    assert report_of(run_dir)["testInput"] == {"source": "decisions"}


def test_issue_ids_with_batch_id_rejected_as_fallback(project, capsys):
    # 一次一轮次：issueIds（复验）与 batchId（平台首测）并存 → 不正确 → 回退 CLI 现状路
    run_dir = bind_issue_input(
        project / ".onemulti" / "output" / "run-20261123-201922", ["B01-PKG-001"], batchId="B01")
    rc = run(run_dir, extra=(
        "--decisions", str(project / ".onemulti" / "decisions.json"),
        "--route-map", str(project / ".onemulti" / "output" / "route-map.json")))
    assert rc == 0
    assert "不得同时携带 issueIds 与 batchId" in capsys.readouterr().err


def test_bare_cli_rejects_nonconforming_output(project, tmp_path, capsys):
    run_dir = tmp_path / "revalidate-b01-20261123-201922"
    rc = run(run_dir, extra=(
        "--decisions", str(project / ".onemulti" / "decisions.json"),
        "--route-map", str(project / ".onemulti" / "output" / "route-map.json")))
    assert rc == 1
    assert "期望形态: run-<YYYYMMDD>-<HHMMSS>[-hex8]" in capsys.readouterr().err
    assert not run_dir.exists()    # 零写入：目录根本没建


# --- prepare_regression 闸门（main 层） ---

def _source_run(tmp_path, with_batch=True):
    source = tmp_path / "source-run"
    folder = source / "cases" / "A"
    folder.mkdir(parents=True)
    (folder / "case.json").write_text(json.dumps(dict(caseId="A", issueId="I1")))
    (folder / "result.json").write_text(json.dumps(dict(
        case_id="A", judgment_status="completed",
        results=[dict(item_id="x", verdict="fail")])))
    if with_batch:
        (source / "compilation-source.json").write_text(json.dumps(dict(
            schema="onemulti.case-generation/v1",
            selectedIssues=[dict(issueId="I1", batchId="B01")])))
    return source


def _run_main(*argv):
    stdout, stderr = io.StringIO(), io.StringIO()
    code = 0
    with contextlib.redirect_stdout(stdout), contextlib.redirect_stderr(stderr):
        argv_backup = sys.argv
        try:
            sys.argv = ["prepare_regression.py", *argv]
            prepare_module.main()
        except SystemExit as exc:
            code = exc.code
        finally:
            sys.argv = argv_backup
    return code, stdout.getvalue(), stderr.getvalue()


def test_prepare_regression_gate_rejects_nonconforming_output(tmp_path):
    source = _source_run(tmp_path)
    bad = tmp_path / "revalidate-b01-20261123-201922"
    code, _, stderr = _run_main("--run-dir", str(source), "--issue-ids", "I1", "--output", str(bad))
    assert code == 1
    assert "期望形态: run-reval-" in stderr
    assert not bad.exists()        # 零写入：闸门先于一切写动作


def test_prepare_regression_gate_accepts_conforming_output(tmp_path):
    source = _source_run(tmp_path)
    out = tmp_path / "run-reval-B01-20261124-093000"
    code, stdout, _ = _run_main("--run-dir", str(source), "--issue-ids", "I1", "--output", str(out))
    assert code == 0
    result = json.loads(stdout)
    assert result["case_ids"] == ["A"]
    assert result["output"] == str(out)


def test_prepare_regression_default_name_derives_batch(tmp_path):
    source = _source_run(tmp_path, with_batch=True)
    code, stdout, _ = _run_main("--run-dir", str(source), "--issue-ids", "I1")
    assert code == 0
    out = Path(json.loads(stdout)["output"])
    assert out.parent == source.parent
    assert REVAL_RE.match(out.name) is not None
    assert out.name.startswith("run-reval-B01-")


def test_prepare_regression_default_name_multi_fallback(tmp_path):
    # 源 run 无 compilation-source.json（推导不出批次）→ multi 回落，不做语义校验
    source = _source_run(tmp_path, with_batch=False)
    code, stdout, _ = _run_main("--run-dir", str(source), "--issue-ids", "I1")
    assert code == 0
    out = Path(json.loads(stdout)["output"])
    assert REVAL_RE.match(out.name) is not None
    assert out.name.startswith("run-reval-multi-")
