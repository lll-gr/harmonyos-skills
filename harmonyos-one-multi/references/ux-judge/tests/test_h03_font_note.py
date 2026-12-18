"""UX-H-03 字号 B 指标事实机器注记 v4.26（ux-judge 2.2.23）。

探针 probe-ef-20261126 C 臂 42 项 H-03（41 项带注记、r10 空树按护栏不出注记）全量零矛盾（reason 引用机器事实、
density 缺失正确 skip），本文件锚定注记函数的机械行为：护栏（非 H-03 /
逃生阀 / 树缺失 / 不可读 / 退化树）、阈值行与低于阈值命中清单、截断嫌疑
剔除口径（滚动容器子孙 ±2px 贴边，同 v4.25 滚动容器注记）、跨帧去重、
density 缺失或界外显式降级（同 2.2.22 值域守卫教义——禁止静默猜系数）；review
补 4 案：横向容器贴边嫌疑、命中清单超 6 条标明截断、有效样本为空不落「未命中」、
根节点 bounds 不可解析整树跳过。
"""
import importlib.util
import json
import os
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("h03font_judge", ROOT / "assets/hypium/llm_judge.py")
judge = importlib.util.module_from_spec(spec)
spec.loader.exec_module(judge)

H03 = {"id": "UX-H-03", "name": "字号与图片高度"}
H06 = {"id": "UX-H-06", "name": "重叠遮挡"}


def _nd(t="Text", text="", b="[0,0][100,40]", children=(), **extra):
    a = {"type": t, "text": text, "bounds": b, "visible": True}
    a.update(extra)
    return {"attributes": a, "children": list(children)}


def _tree(children, w=1000, h=2000):
    return _nd("Root", "", f"[0,0][{w},{h}]", children)


def _fillers(prefix, n=10, h=40):
    """n 个互不重复的可见文本节点（容器高 = h），撑起非退化树。"""
    return [_nd("Text", f"{prefix}{i}", f"[0,{i * 50}][300,{i * 50 + h}]")
            for i in range(n)]


class FontNoteBase(unittest.TestCase):
    def _run(self, item=H03, recs=(), density=480, tree_files=None):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        case_dir = tmp.name
        rec_list = []
        if tree_files:
            os.makedirs(os.path.join(case_dir, "layout_trees"), exist_ok=True)
            for i, content in enumerate(tree_files):
                rel = f"layout_trees/t{i}.json"
                with open(os.path.join(case_dir, rel), "w", encoding="utf-8") as f:
                    f.write(content)
                rec_list.append({"layout_tree": rel})
        rec_list.extend(recs)
        return judge._h03_font_note(item, rec_list, case_dir, density)


class FontNoteGuardTests(FontNoteBase):
    """护栏逐条锚定（照 v2.2.5/v4.21 先例口径：证据不足不注入）。"""

    def test_non_h03_returns_empty(self):
        note = self._run(item=H06, tree_files=[json.dumps(_tree(_fillers("甲")))])
        self.assertEqual(note, "")

    def test_escape_valve_off(self):
        os.environ["HYPIUM_H03_FONT_NOTE"] = "0"
        try:
            note = self._run(tree_files=[json.dumps(_tree(_fillers("乙")))])
        finally:
            del os.environ["HYPIUM_H03_FONT_NOTE"]
        self.assertEqual(note, "")

    def test_no_layout_tree_returns_empty(self):
        self.assertEqual(self._run(recs=[{"screenshot": "a.jpeg"}]), "")

    def test_missing_tree_file_returns_empty(self):
        self.assertEqual(self._run(recs=[{"layout_tree": "layout_trees/gone.json"}]), "")

    def test_unreadable_tree_returns_empty(self):
        self.assertEqual(self._run(tree_files=["{not-json"]), "")

    def test_degenerate_tree_returns_empty(self):
        self.assertEqual(self._run(tree_files=[json.dumps(_tree(_fillers("丙", n=2)))]), "")

    def test_root_bounds_unparseable_skips_tree(self):
        # 屏幕尺寸不可解析 → 该树整体不产出事实（容器几何分流依赖屏宽高，不猜）；
        # 坏树里的 H=20 文本不得混入好树的统计
        bad_root = _nd("Root", "", "bounds-unknown",
                       _fillers("坏", n=12) + [_nd("Text", "坏树过小", "[0,900][300,920]")])
        good = _tree(_fillers("寅"))
        note = self._run(tree_files=[json.dumps(bad_root), json.dumps(good)], density=480)
        self.assertIn("可见文本节点 10 个", note)
        self.assertIn("低于阈值的文本节点：0 个", note)
        self.assertNotIn("坏树过小", note)


class FontNoteContentTests(FontNoteBase):
    """注记正文：阈值行、命中清单、嫌疑剔除、跨帧去重、density 降级。"""

    def test_below_threshold_listed(self):
        nodes = _fillers("样")
        nodes.append(_nd("Text", "小字样本", "[0,600][300,622]"))  # H=22 < 24
        note = self._run(tree_files=[json.dumps(_tree(nodes))], density=480)
        self.assertIn("【字号 B 指标事实（UX-H-03 机器注记 v4.26，机械事实不否决判定）】", note)
        self.assertIn("- 阈值：8vp[≈24px@density480]", note)
        self.assertIn("低于阈值的文本节点 1 个 → B 主指标命中（零容差）", note)
        self.assertIn("「小字样本」", note)
        self.assertIn("H=22px", note)
        self.assertIn("有效样本最小 H=22px", note)

    def test_zero_below_and_min_h(self):
        note = self._run(tree_files=[json.dumps(_tree(_fillers("丁")))], density=480)
        self.assertIn("低于阈值的文本节点：0 个 → B 主指标未命中", note)
        self.assertIn("有效样本最小 H=40px", note)
        self.assertIn("可见文本节点 10 个", note)

    def test_truncation_suspect_excluded(self):
        # Scroll 高 700 > 30%×2000=600 → 滚动容器；子文本贴容器底边（±2px 内）→ 截断嫌疑
        scroll = _nd("Scroll", "", "[0,0][1000,700]",
                     children=[_nd("Text", "截断嫌疑样本", "[0,699][300,721]")])
        note = self._run(tree_files=[json.dumps(_tree(_fillers("戊") + [scroll]))],
                         density=480)
        self.assertIn("截断嫌疑 1 个已剔除、不参与 B 判定", note)
        # H=22<24 的嫌疑样本不得进入命中清单（残高≠字号上界，golden 2.19 口径）
        self.assertIn("低于阈值的文本节点：0 个", note)
        # 最小 H 只在有效样本上取
        self.assertIn("有效样本最小 H=40px", note)

    def test_no_density_degrades(self):
        note = self._run(tree_files=[json.dumps(_tree(_fillers("己")))], density=0)
        self.assertIn("本次捕获无合法 density，不产出阈值比对", note)
        self.assertNotIn("8vp[", note)
        self.assertIn("有效样本最小 H=40px", note)

    def test_scaling_factor_density_rejected(self):
        # 2.2.22 同名碰撞：缩放系数（如 2.875→int 截断 2）不是 dpi，不得静默换算
        note = self._run(tree_files=[json.dumps(_tree(_fillers("庚")))], density=2)
        self.assertIn("本次捕获无合法 density，不产出阈值比对", note)
        self.assertNotIn("8vp[", note)

    def test_dedup_across_frames(self):
        shared = _nd("Text", "跨帧同款", "[0,0][300,40]")
        t1 = _tree([shared] + _fillers("子"))
        t2 = _tree([shared] + _fillers("丑"))
        note = self._run(tree_files=[json.dumps(t1), json.dumps(t2)], density=480)
        # 两帧合计 22 个文本节点，跨帧按 (文本,bounds) 去重后 21 个
        self.assertIn("可见文本节点 21 个", note)

    def test_judgment_layer_boundary_clause(self):
        note = self._run(tree_files=[json.dumps(_tree(_fillers("辛")))], density=480)
        self.assertIn("机械事实不否决判定", note)
        self.assertIn("照检测标准由判定层执行", note)

    def test_horizontal_container_edge_suspect(self):
        # Swiper 宽 1000 > 80%×1000、高 200 < 20%×2000 → 水平滚动容器；
        # 子文本贴容器左/右边（±2px 内）→ 截断嫌疑（口径同 v4.25：水平容器看左右边）
        swiper = _nd("Swiper", "", "[0,100][1000,300]",
                     children=[_nd("Text", "横滑左贴边", "[0,120][300,142]"),    # H=22 嫌疑
                               _nd("Text", "横滑右贴边", "[700,120][1000,142]"),  # H=22 嫌疑
                               _nd("Text", "横滑居中", "[400,120][700,180]")])    # H=60 有效
        note = self._run(tree_files=[json.dumps(_tree(_fillers("壬") + [swiper]))],
                         density=480)
        self.assertIn("截断嫌疑 2 个已剔除、不参与 B 判定", note)
        # 两个 H=22<24 的贴边样本不得进入命中清单（残高≠字号上界）
        self.assertIn("低于阈值的文本节点：0 个", note)
        self.assertIn("有效样本最小 H=40px", note)

    def test_below_list_truncated_with_marker(self):
        # 命中清单上限 6 条（防注记膨胀，同 v4.25 嫌疑清单）；超出时总数照实、
        # 清单须标明截断——否则「N 个」与实列条数对不上
        nodes = _fillers("癸") + [_nd("Text", f"过小{i}", f"[0,{600 + i * 30}][300,{600 + i * 30 + 20}]")
                                  for i in range(8)]  # 8 个 H=20 < 24
        note = self._run(tree_files=[json.dumps(_tree(nodes))], density=480)
        self.assertIn("低于阈值的文本节点 8 个 → B 主指标命中（零容差，仅列前 6 条）：", note)
        self.assertEqual(sum(1 for ln in note.splitlines() if ln.startswith("  - ")), 6)
        self.assertIn("「过小0」", note)
        self.assertNotIn("「过小6」", note)
        self.assertIn("有效样本最小 H=20px", note)

    def test_no_valid_samples_no_miss_claim(self):
        # 全部可见文本都是截断嫌疑 → 有效样本 0 个：不得落「0 个 → 未命中」
        # （无样本可比对 ≠ 未命中），按检测标准判 skip 并注记取样不足
        scroll = _nd("Scroll", "", "[0,0][1000,700]",
                     children=[_nd("Text", f"贴边{i}", f"[0,{680 + i}][300,{702 + i}]")
                               for i in range(12)])  # 底边 ≥ 容器底−2 → 全嫌疑
        note = self._run(tree_files=[json.dumps(_tree([scroll]))], density=480)
        self.assertIn("截断嫌疑 12 个已剔除、不参与 B 判定", note)
        self.assertIn("有效样本 0 个", note)
        self.assertIn("截断样本，字号取样不足", note)
        self.assertNotIn("B 主指标未命中", note)
        self.assertNotIn("B 主指标命中", note)


if __name__ == "__main__":
    unittest.main()
