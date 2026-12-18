"""ux-judge 2.2.22 density 值域守卫契约锚定。

同名碰撞实录（newsTest1 2026-11-24 三折模拟器）：探测注册表
signature.density=2.875（缩放系数 = dpi/160）被抄进 captures
device_state.density（期望 dpi=460），旧码 int(2.875)=2 静默截断 →
vp 附注「16vp[≈0.2px@density2]」+ 口径块「1vp ≈ 0.01px」荒谬系数 →
46px÷2.875=16.0vp 分毫不差的用例被误判 FAIL（false FAIL 实录）。

守卫（ux-judge 2.2.22）：合法 dpi ∈ [100, 800]；界外正值不截断不换算，
显式降级（口径块「vp 判据未换算」分支）+ DENSITY_GUARD stderr 警告
（每进程一次，暴露被拒值与正源）；d<=0 维持旧语义静默跳过。
"""
import contextlib
import importlib.util
import io
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("dg_judge", ROOT / "assets/hypium/llm_judge.py")
judge = importlib.util.module_from_spec(spec)
spec.loader.exec_module(judge)


def _rec(d):
    return {"device_state": {"density": d}}


class DensityDpiGuardTests(unittest.TestCase):
    def setUp(self):
        judge._DENSITY_GUARD_SHOWN.clear()

    def test_incident_regression_scale_factor_never_converted(self):
        """事故回归锚：2.875 绝不产生 @density2——附注原文返回走降级。"""
        density = judge._annotation_density([_rec(2.875)])
        self.assertEqual(density, 0)
        out = judge.annotate_vp_px("banner 间距 16vp", density)
        self.assertEqual(out, "banner 间距 16vp")
        self.assertNotIn("@density", out)
        self.assertNotIn("0.2px", out)

    def test_valid_dpi_converts_as_before(self):
        """合法 dpi 路径逐字节不变（460/480 实测 + 边界 100/800）。"""
        self.assertEqual(judge._annotation_density([_rec(460)]), 460)
        self.assertEqual(judge._annotation_density([_rec(100)]), 100)
        self.assertEqual(judge._annotation_density([_rec(800)]), 800)
        self.assertIn("16vp[≈46px@density460]", judge.annotate_vp_px("16vp", 460))
        self.assertIn("8vp[≈24px@density480]", judge.annotate_vp_px("8vp", 480))

    def test_scan_skips_invalid_takes_valid(self):
        """混合记录：界外正值跳过继续扫，取首个合法 dpi。"""
        self.assertEqual(judge._annotation_density([_rec(2.875), _rec(460)]), 460)

    def test_unit_context_block_excludes_out_of_range(self):
        """口径块不再产出 density=2 / 0.01px 荒谬系数，走显式降级声明。"""
        blk = judge.unit_context_block([_rec(2.875)])
        self.assertNotIn("density=2", blk)
        self.assertNotIn("0.01px", blk)
        self.assertIn("vp 判据未换算", blk)
        measured = judge.unit_context_block([_rec(460)])
        self.assertIn("本机实测 density=460", measured)
        self.assertIn("1vp ≈ 2.88px", measured)

    def test_nonpositive_silent_no_warning(self):
        """d<=0 维持旧语义：静默跳过，不打 DENSITY_GUARD。"""
        self.assertEqual(judge._annotation_density([_rec(0)]), 0)
        self.assertEqual(judge._annotation_density([_rec(-5)]), 0)
        err = io.StringIO()
        with contextlib.redirect_stderr(err):
            judge._annotation_density([_rec(0), _rec(-5)])
        self.assertNotIn("DENSITY_GUARD", err.getvalue())

    def test_guard_warning_visible_once_per_process(self):
        """DENSITY_GUARD stderr 可见，暴露被拒值与正源；每进程仅一次。"""
        err = io.StringIO()
        with contextlib.redirect_stderr(err):
            judge._annotation_density([_rec(2.875)])
        first = err.getvalue()
        self.assertIn("DENSITY_GUARD", first)
        self.assertIn("2.875", first)
        self.assertIn("device_state()", first)
        err2 = io.StringIO()
        with contextlib.redirect_stderr(err2):
            judge._annotation_density([_rec(2.875)])
        self.assertEqual(err2.getvalue(), "")

    def test_skill_contract_row_documents_dpi(self):
        """SKILL 契约行钉住：dpi 单位 + 禁抄注册表缩放系数 + 界外拒用。"""
        skill = (ROOT / "SKILL.md").read_text(encoding="utf-8")
        self.assertIn("do NOT copy the probe registry's `signature.density`", skill)
        self.assertIn("out-of-range values are rejected", skill)


if __name__ == "__main__":
    unittest.main()
