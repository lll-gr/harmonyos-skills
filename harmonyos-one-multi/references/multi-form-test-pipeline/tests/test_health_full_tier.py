"""v2.3.8：UX-H-01 断点豁免废止（v4.19，用户裁决 2026-11-09）——全档挂载回归。

v2.2.144 时代 md/lg/xl 档在生成侧挂载闸豁免（不挂载 + excluded「断点豁免」
留痕）；v2.3.8 豁免废止：sm/md/lg/xl 全档挂载检测，留白异常降级建议修改级
（judgments advisory 注记由 ux-judge v2.2.12 落盘，本仓报告侧重分类）。
"""
import json
from pathlib import Path
import tempfile
import pytest
from assets.hypium.supplementary_health import select_health


def folder(root):
    """单个 Health case 的最小可判定夹具：六项证据契约 + 真实采证文件。

    沿用 v2.2.144 豁免测试的夹具形态（本文件为其废止后的改写）。
    """
    d = root/"cases"/"CASE-1"
    d.mkdir(parents=True)
    (d/"case.json").write_text(json.dumps({"caseId": "CASE-1",
      "detectionItems": [{"itemId": "ADAPT-1"}],
      "healthEvidence": {"page_top": ["a"], "page_views": ["a"]}}))
    for name in ("a.png", "a.json", "b.png", "b.json"):
        (d/name).write_text("evidence")
    prompts = root/"prompts.json"
    roles = [["page_top"], ["before_scroll", "after_scroll"], ["page_views"],
             ["before_keyboard", "keyboard_shown"], ["popup_open"], ["page_views"]]
    prompts.write_text(json.dumps({"items": [{"id": f"UX-H-{n:02d}",
        "evidenceRequirements": [{"role": r, "min": 1} for r in rs]} for n, rs in enumerate(roles, 1)]}))
    return d, prompts


def cap(width, density, cid="a"):
    state = {} if density is None else {"display_width": width, "density": density}
    return {"capture_id": cid, "screenshot": cid + ".png", "layout_tree": cid + ".json",
            "device_state": state}


@pytest.mark.parametrize("width,density", [
    (2127, 480), (3184, 480), (4320, 480),   # md / lg / xl：旧豁免档，现全档挂载
    (1080, 480), (0, 0), (None, None)])      # sm / 无法定档：原本就保留，不变
def test_uxh01_full_tier_mounting(width, density):
    # v2.3.8：断点豁免废止——任何档位（含旧豁免档 md/lg/xl 与无法定档）均挂载
    # UX-H-01，excluded 不再出现断点豁免留痕。
    with tempfile.TemporaryDirectory() as t:
        d, prompts = folder(Path(t))
        (d/"captures.json").write_text(json.dumps([cap(width, density)]))
        marker, items, evidence = select_health(d, prompts)
        assert "UX-H-01" in marker["healthItemIds"]
        assert "UX-H-01" not in marker["excluded"]
        assert "断点豁免" not in json.dumps(marker["excluded"], ensure_ascii=False)


def test_uxh01_mixed_tier_mounts():
    # 混合档（md + sm 采证）：全档语义下同样挂载（旧保守保留逻辑随豁免废止退役）。
    with tempfile.TemporaryDirectory() as t:
        d, prompts = folder(Path(t))
        (d/"captures.json").write_text(json.dumps([cap(2127, 480, "a"), cap(1080, 480, "b")]))
        marker, _, _ = select_health(d, prompts)
        assert "UX-H-01" in marker["healthItemIds"]
        assert "UX-H-01" not in marker["excluded"]


def test_evidence_insufficiency_exclusion_still_works():
    # 豁免退役后 excluded 通道仍服务证据不足（v2.2.144 同款审计模式保留）。
    with tempfile.TemporaryDirectory() as t:
        d, prompts = folder(Path(t))
        (d/"captures.json").write_text(json.dumps([cap(1080, 480)]))
        case = json.loads((d/"case.json").read_text(encoding="utf-8"))
        case["healthEvidence"] = {}  # UX-H-01 需 page_top，证据清空 → 排除留痕
        (d/"case.json").write_text(json.dumps(case), encoding="utf-8")
        marker, items, _ = select_health(d, prompts)
        assert "UX-H-01" not in marker["healthItemIds"]
        assert marker["excluded"]["UX-H-01"].startswith("已有证据不足")
