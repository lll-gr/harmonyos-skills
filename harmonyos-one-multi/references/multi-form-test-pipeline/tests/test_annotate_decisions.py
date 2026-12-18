"""annotate_decisions.py 契约测试（v2.3.2 断点/家族/姿态标注资产）。

规则锚定：R1 句首档词 / R2 窗口短语 / R3 checkId 后缀命中写 breakpoint；
R4 家族词（三折 → trifold / 阔折 → wide → foldKind，纯文本探测、上游无该字段）；
R5 状态词回填（折叠态|外屏 → folded / 全展|完全展开|全屏 → full / 展开态|内屏|双屏 → expanded；
横屏|横置|landscape → landscape / 竖屏|竖置|portrait → portrait；仅字段缺失时回填、字段优先）；
断点无匹配不加键（形态默认档归生成侧 v2.3.2 家族态表推导）；源 decisions.json 零触碰；
确定性幂等；显式 --out / --audit-json；check 为 null 按无文案处理；结构违规干净 exit 1；
--out 与源同路径拒绝；反向输入 exit 1（stderr 指明原因）。
"""
import hashlib
import json
from pathlib import Path

import pytest

from assets.hypium.annotate_decisions import main as annotate_main


def plan(**overrides):
    base = {"form": "foldable", "checkId": "c1", "routeId": "R1",
            "check": "各形态下页面布局与控件完整"}
    base.update(overrides)
    return base


def decisions(*plans):
    return {"issues": [{"issueId": "I1", "targetForms": ["foldable"],
                        "verification": list(plans)}]}


def write_src(tmp_path, doc):
    p = tmp_path / "decisions.json"
    p.write_text(json.dumps(doc, ensure_ascii=False, indent=2), encoding="utf-8")
    return p


def annotate(src, out=None, extra=()):
    argv = ["--decisions", str(src)]
    if out is not None:
        argv += ["--out", str(out)]
    return annotate_main([*argv, *extra])


def copy_doc(p):
    return json.loads(Path(p).read_text(encoding="utf-8"))


def verification(p):
    return copy_doc(p)["issues"][0]["verification"]


def test_r1_sentence_prefix(tmp_path):
    src = write_src(tmp_path, decisions(plan(check="sm 下底部页签恢复且四页签完整")))
    assert annotate(src) == 0
    assert verification(tmp_path / "decisions.breakpoint.json")[0]["breakpoint"] == "sm"


def test_r2_window_phrase(tmp_path):
    src = write_src(tmp_path, decisions(
        plan(check="lg 宽度窗口下主导航为左侧纵向页签", form="tablet")))
    assert annotate(src) == 0
    assert verification(tmp_path / "decisions.breakpoint.json")[0]["breakpoint"] == "lg"


def test_r3_checkid_suffix(tmp_path):
    src = write_src(tmp_path, decisions(plan(checkId="home-swiper-md", check="轮播同屏 2 张")))
    assert annotate(src) == 0
    assert verification(tmp_path / "decisions.breakpoint.json")[0]["breakpoint"] == "md"


def test_no_match_keeps_form_default_fallback(tmp_path):
    """断点无匹配 → 不加 breakpoint 键（走生成侧 v2.3.2 家族态表的形态默认档推导）。"""
    src = write_src(tmp_path, decisions(
        plan(check="平板安装并启动应用可达主页", checkId="packaging-device-types"),
        plan(check="无任何档位词汇的检查")))
    assert annotate(src) == 0
    for v in verification(tmp_path / "decisions.breakpoint.json"):
        assert "breakpoint" not in v


def test_r4_family_words(tmp_path):
    """R4 家族词：三折 → trifold、阔折 → wide；无家族词不加 foldKind 键。"""
    src = write_src(tmp_path, decisions(
        plan(check="三折叠全展开三栏布局"),
        plan(check="阔折叠内屏导航为侧栏"),
        plan(check="折叠屏双列布局")))
    assert annotate(src) == 0
    v = verification(tmp_path / "decisions.breakpoint.json")
    assert v[0]["foldKind"] == "trifold"
    assert v[1]["foldKind"] == "wide"
    assert "foldKind" not in v[2]


def test_r5_state_words_fill_when_field_absent(tmp_path):
    """R5 状态词回填：折叠态/全屏/展开态 → foldState；横屏/竖屏 → orientation。"""
    src = write_src(tmp_path, decisions(
        plan(check="折叠态列表单列完整"),
        plan(check="三折叠全屏横屏三栏布局"),
        plan(check="展开态双列布局"),
        plan(check="平板横屏双栏适配", form="tablet"),
        plan(check="平板竖屏单栏适配", form="tablet")))
    assert annotate(src) == 0
    v = verification(tmp_path / "decisions.breakpoint.json")
    assert v[0]["foldState"] == "folded"
    assert v[1]["foldState"] == "full"
    assert v[1]["foldKind"] == "trifold"
    assert v[1]["orientation"] == "landscape"
    assert v[2]["foldState"] == "expanded"
    assert v[3]["orientation"] == "landscape"
    assert v[4]["orientation"] == "portrait"


def test_r5_field_priority_over_text(tmp_path):
    """上游字段优先：已有 foldState/orientation 不被文本词覆盖。"""
    src = write_src(tmp_path, decisions(
        plan(check="横屏竖屏布局", foldState="folded", orientation="portrait")))
    assert annotate(src) == 0
    v = verification(tmp_path / "decisions.breakpoint.json")[0]
    assert v["foldState"] == "folded"
    assert v["orientation"] == "portrait"


def test_r5_false_positive_guards(tmp_path):
    """「折叠屏」不触发 folded（须整词「折叠态」）；「全展开」命中 full 而非 expanded。"""
    src = write_src(tmp_path, decisions(
        plan(check="折叠屏展开态双列布局"),
        plan(check="全展开三栏布局")))
    assert annotate(src) == 0
    v = verification(tmp_path / "decisions.breakpoint.json")
    assert v[0]["foldState"] == "expanded"
    assert v[1]["foldState"] == "full"


def test_r5_no_fill_on_non_foldable_forms(tmp_path):
    """E2E 实证锚（Recipes mainentry-bottom-tabs-sm）：phone 条目文本含「折叠态」（共享档位
    语境「sm（直板/折叠态）」）不回填 foldState——回填将构成 validate 拒绝的非法声明；
    fold-* 复合形态属折叠家族、照常回填；orientation 全形态回填不受门控。"""
    src = write_src(tmp_path, decisions(
        plan(check="sm（直板/折叠态）下底部页签恢复且四页签完整", form="phone"),
        plan(check="三折横屏三栏布局", form="phone"),
        plan(check="sm 下折叠态底部页签完整", form="fold-expanded"),
        plan(check="横屏双栏", form="tablet")))
    assert annotate(src) == 0
    v = verification(tmp_path / "decisions.breakpoint.json")
    for key in ("foldState", "foldKind"):
        assert key not in v[0]  # phone + 折叠态/三折 → 不回填
        assert key not in v[1]
    assert v[2]["foldState"] == "folded"  # fold-* 复合 = 折叠家族
    assert v[3]["orientation"] == "landscape"  # orientation 不门控


def test_r4_r5_coexist_with_breakpoint_annotation(tmp_path):
    """R4/R5 与断点规则并行互不冲突：三折全展横屏 → trifold + full + landscape。"""
    src = write_src(tmp_path, decisions(
        plan(check="三折叠全展横屏三栏布局", checkId="c1")))
    assert annotate(src) == 0
    v = verification(tmp_path / "decisions.breakpoint.json")[0]
    assert v["foldKind"] == "trifold"
    assert v["foldState"] == "full"
    assert v["orientation"] == "landscape"
    assert "breakpoint" not in v  # 无档位词 → 断点不加键，走形态默认档


def test_source_zero_touch(tmp_path):
    src = write_src(tmp_path, decisions(plan(check="lg 下轮播同屏 3 张"), plan(check="无词检查")))
    before = hashlib.sha256(src.read_bytes()).hexdigest()
    assert annotate(src) == 0
    assert hashlib.sha256(src.read_bytes()).hexdigest() == before


def test_idempotent_rerun(tmp_path):
    src = write_src(tmp_path, decisions(plan(check="sm 下底部页签"), plan(check="xl 档文本")))
    assert annotate(src) == 0
    first = (tmp_path / "decisions.breakpoint.json").read_bytes()
    assert annotate(src) == 0
    assert (tmp_path / "decisions.breakpoint.json").read_bytes() == first


def test_explicit_out_path(tmp_path):
    src = write_src(tmp_path, decisions(plan(check="xl 下图表无拉伸变形")))
    out = tmp_path / "nested" / "annotated.json"
    assert annotate(src, out=out) == 0
    assert verification(out)[0]["breakpoint"] == "xl"
    assert not (tmp_path / "decisions.breakpoint.json").exists()


def test_audit_json_written(tmp_path):
    src = write_src(tmp_path, decisions(plan(checkId="c1-lg", check="检查")))
    audit = tmp_path / "audit.json"
    assert annotate(src, extra=("--audit-json", str(audit))) == 0
    rows = json.loads(audit.read_text(encoding="utf-8"))
    assert rows[0]["breakpoint"] == "lg"
    assert rows[0]["result"] == "annotated"
    assert set(rows[0]) == {"issueId", "checkId", "form", "foldState", "orientation",
                            "foldKind", "breakpoint", "result", "textFilled"}


@pytest.mark.parametrize("mutate, fragment", [
    (lambda p: p.unlink(), "源缺失"),
    (lambda p: p.write_text("not-json{", encoding="utf-8"), "不可解析"),
    (lambda p: p.write_text("[]", encoding="utf-8"), "顶层不是对象"),
    (lambda p: p.write_text(json.dumps({"other": 1}), encoding="utf-8"), "issues 缺失或为空"),
    (lambda p: p.write_text(json.dumps({"issues": []}), encoding="utf-8"), "issues 缺失或为空"),
])
def test_negatives_exit_1(tmp_path, capsys, mutate, fragment):
    src = write_src(tmp_path, decisions(plan(check="sm 下页签")))
    mutate(src)
    assert annotate(src) == 1
    assert fragment in capsys.readouterr().err


def test_null_check_treated_as_no_text(tmp_path):
    """check 为 null 按无文案处理（形态默认档），不崩溃；schema 硬校验归生成器。"""
    src = write_src(tmp_path, decisions(plan(check=None)))
    before = src.read_bytes()
    assert annotate(src) == 0
    v = verification(tmp_path / "decisions.breakpoint.json")[0]
    assert "breakpoint" not in v
    assert src.read_bytes() == before


def test_issue_without_verification_key(tmp_path):
    """无 verification 键的 issue 原样保留，不产生审计行，不影响其他 issue 标注。"""
    doc = {"issues": [{"issueId": "I1", "targetForms": ["foldable"]},
                      {"issueId": "I2", "targetForms": ["phone"],
                       "verification": [plan(check="lg 下轮播同屏 3 张")]}]}
    src = write_src(tmp_path, doc)
    assert annotate(src) == 0
    out = copy_doc(tmp_path / "decisions.breakpoint.json")
    assert out["issues"][0] == {"issueId": "I1", "targetForms": ["foldable"]}
    assert out["issues"][1]["verification"][0]["breakpoint"] == "lg"


def test_structural_violation_clean_exit_1(tmp_path, capsys):
    """issues 含非对象条目 → 干净 exit 1（stderr 有原因，无 traceback）。"""
    src = write_src(tmp_path, {"issues": ["not-an-object"]})
    assert annotate(src) == 1
    assert capsys.readouterr().err


def test_out_same_as_source_rejected(tmp_path, capsys):
    """--out 与源同路径 → 拒绝执行，源零触碰。"""
    src = write_src(tmp_path, decisions(plan(check="lg 下轮播同屏 3 张")))
    before = src.read_bytes()
    assert annotate(src, out=src) == 1
    assert "同路径" in capsys.readouterr().err
    assert src.read_bytes() == before
    assert not (tmp_path / "decisions.breakpoint.json").exists()
