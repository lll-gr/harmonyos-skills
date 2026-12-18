"""UX-H-03 v4.25 判据四条款契约锚定（ux-judge 2.2.20）。

起因：shopTest 三轮 12 个 UX-H-03 字号判定 2 fail 均误判（11 用例 12 判定、
10 pass 2 fail）——
- run-20261123-134600 HEALTH-f170d（md 首页）：副标题容器 H=32px 实为截断
  残高（底边=List 底=1980，完整行框 39px——同组件 sm 侧实测），judge 以残高
  「推算 16-18px」判 fail，无算术路径（越规则发明）；
- run-20261123-142000 HEALTH-4c0d（sm 商品页）：全部实测读数 ≥39px（阈值
  24px@480dpi），仅凭「视觉约 20px」目测推翻判 fail（D 越权）。
两案全部实测数字没有一个低于阈值——唯一低于阈值的数字都是未经测量的目测/推算。

契约（四条款，①承重墙②③④关门）：
- ① fail 发起权两条路径（B 主指标「存在至少一个有效样本」+ A+C 双条件缺一不可）；
  全部有效样本读数均不低于阈值 → 判 pass
- ② 样本有效性：截断嫌疑剔除（残高≠上界）+ 包含关系约束（仅滚动容器子孙、
  ±2px 贴边；容器外文本边缘重合不算）
- ③ D 无判定发起权（不得目测推翻实测）
- ④ 「不得仅凭单一指标下结论」废止（与 B 主判矛盾）+ v4.20/v4.24 旧授权退役
- 机器注记扩展：截断嫌疑文本清单（含包含关系判定、垂直看上下边/水平看左右边、
  跨帧去重、上限 6）+ 字号剔除判读段
"""
import importlib.util
import json
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("h03v425_judge", ROOT / "assets/hypium/llm_judge.py")
judge = importlib.util.module_from_spec(spec)
spec.loader.exec_module(judge)

PROMPT = (ROOT / "assets/hypium/prompts/UX-H-03.md").read_text(encoding="utf-8")


class H03V425PromptContractTests(unittest.TestCase):
    def test_v425_fail_initiation_paths(self):
        # ①④：fail 发起权条款化——B 主指标 + 「存在至少一个有效样本」枚举措辞
        self.assertIn("fail 仅可由以下两条路径发起", PROMPT)
        self.assertIn("B 容器级（主指标，语言无关）", PROMPT)
        self.assertIn("存在至少一个", PROMPT)
        self.assertIn("两条件缺一不可", PROMPT)
        self.assertIn("全部有效样本读数均不低于阈值 → 判 pass", PROMPT)
        self.assertNotIn("满足任一即判定过小", PROMPT)

    def test_v425_zero_tolerance_on_threshold(self):
        # 合成真阳性实证缺口（SYNTH-smallfont-18b1：H=22px vs 24px 被判
        # 「临界通过·渲染容差」，二跑改漏列样本谎报最小 39px）——零容差 +
        # 全样本枚举措辞在场堵两个逃逸形态（P3 数字-结论矛盾家族实证）
        self.assertIn("阈值比对零容差", PROMPT)
        self.assertIn("「渲染容差」「临界通过」等理由放行", PROMPT)
        self.assertIn("无任何判读余量", PROMPT)
        self.assertIn("不得发明「渲染容差」「临界通过」等未定义概念", PROMPT)
        self.assertIn("完整枚举", PROMPT)
        self.assertIn("漏列低于阈值的样本", PROMPT)

    def test_v425_truncation_validity_clause(self):
        # ②：截断样本先剔除——残高≠上界 + 包含关系必须成立
        self.assertIn("样本有效性（v4.25：先剔除截断样本，再谈判定）", PROMPT)
        self.assertIn("截断残高而非字号上界", PROMPT)
        self.assertIn("子孙节点", PROMPT)
        self.assertIn("包含关系必须成立", PROMPT)
        self.assertIn("截断样本，字号取样不足", PROMPT)
        self.assertIn("满行样本", PROMPT)          # W/N 仅限满行（A 指标限定）
        self.assertIn("不在滚动容器内的文本不适用", PROMPT)   # 容器外文本（tabbar 反例）
        # 合成真阳性第 5 跑逃逸形态：自创「疑截断」剔除有效样本 + 非满行 W/N 反向放行
        self.assertIn("截断嫌疑以机器注记清单为唯一权威", PROMPT)
        self.assertIn("无注记或清单为空 = 无截断嫌疑", PROMPT)
        self.assertIn("W/N 读数不得反向放行 B 命中", PROMPT)

    def test_v425_d_has_no_initiation_right(self):
        # ③：D 无判定发起权——不得目测推翻实测
        self.assertIn("D 无判定发起权", PROMPT)
        self.assertIn("不得以视觉目测推翻实测读数", PROMPT)
        self.assertIn("不得与阈值比较", PROMPT)
        self.assertNotIn("作最终确认", PROMPT)      # v4.20 规则 3 退役
        self.assertNotIn("以 B 与 D 为准", PROMPT)  # 拉丁文本旧授权退役
        self.assertNotIn("D 视觉确认", PROMPT)

    def test_v425_single_metric_clause_retired(self):
        # ④：旧矛盾句废止——与 B 主判冲突（B 单独读数即可发起判定）。
        # 废止句以「引用原文 + 废止声明」形态在场（防模型凭历史记忆沿用），
        # 断言钉废止声明而非零残留
        self.assertIn("「不得仅凭单一指标下结论」自 v4.25 废止", PROMPT)
        self.assertNotIn("任何单一指标都不可靠", PROMPT)
        self.assertIn("B 单独读数即可发起判定", PROMPT)
        self.assertIn("D 永不单独有效", PROMPT)

    def test_v425_unmeasured_values_forbidden(self):
        self.assertIn("不得以任何未经测量的数值", PROMPT)
        self.assertIn("按比例推算", PROMPT)
        self.assertIn("视觉估计约 N px", PROMPT)


# —— 机器注记截断嫌疑清单（真实 dump 数字） ——
MD_SCREEN = "[0,0][2128,2232]"    # md 2128×2232：垂直阈值高>669.6
SM_SCREEN = "[0,0][1216,2720]"    # sm 1216×2720：垂直阈值高>816


def _node(type_, bounds, scrollable=None, children=None, text=None):
    a = {"type": type_, "bounds": bounds, "visible": True}
    if scrollable is not None:
        a["scrollable"] = scrollable
    if text is not None:
        a["text"] = text
    return {"attributes": a, "children": children or []}


def _fillers(n, start_y=500):
    # 无文本填充节点（凑可见节点数；位置远离任何容器边缘，不产生截断嫌疑）
    return [_node("Text", f"[100,{start_y + i * 30}][400,{start_y + i * 30 + 20}]")
            for i in range(n)]


def _tree(screen, children):
    return {"attributes": {"type": "Screen", "bounds": screen, "visible": True},
            "children": children}


def _note(tmp, tree, name="tree.json", item_id="UX-H-03", recs=None):
    Path(tmp, name).write_text(json.dumps(tree, ensure_ascii=False), encoding="utf-8")
    if recs is None:
        recs = [{"capture_id": "top", "screenshot": "s.png", "layout_tree": name}]
    return judge._h03_scroll_container_note({"id": item_id}, recs, tmp)


class H03V425TruncationNoteTests(unittest.TestCase):
    def test_md_home_flags_edge_flushed_texts(self):
        # run-20261123-134600 HEALTH-f170d 实证形态：List 内两文本底边贴容器底
        # （1979/1980 vs List 底 1980，±2px 内）→ 截断嫌疑清单 2 处；
        # 卡1 标题底边 1979 距底 1px 属「完整文本误标」——接受的过报代价（注记
        # 只是清单不否决判定，judge 按 v4.25 条款②自查后仍可回退）
        tree = _tree(MD_SCREEN, [
            _node("Scroll", "[0,398][2128,1980]", scrollable=True, children=[
                _node("List", "[36,1166][2092,1980]", children=[
                    _node("Column", "[36,1793][2092,1980]", children=[
                        _node("Text", "[66,1881][691,1979]", text="商品标题一行贴底完整"),
                        _node("Text", "[751,1948][1376,1980]", text="2K曲面屏 一碰传多设备协同办公"),
                    ]),
                ]),
            ]),
            _node("Tabs", "[0,1980][2128,2232]", children=[
                _node("Text", "[0,1980][532,2084]", text="首页"),
            ]),
        ] + _fillers(8))
        with tempfile.TemporaryDirectory() as tmp:
            note = _note(tmp, tree)
            self.assertIn("截断嫌疑文本（v4.25 字号取样剔除，共 2 处）", note)
            self.assertIn("Text「2K曲面屏 一碰传多设备协同办公」bounds=[751,1948][1376,1980]", note)
            self.assertIn("Text「商品标题一行贴底完整」bounds=[66,1881][691,1979]", note)
            # 包含关系：tabbar 标签顶边恰=Scroll 底边 1980 但非其子孙——不列
            self.assertNotIn("Text「首页」", note)
            # 字号剔除判读段随清单在场
            self.assertIn("字号子意图（检测标准 1，v4.25）", note)
            self.assertIn("截断样本，字号取样不足", note)
            self.assertIn("包含关系必须成立", note)

    def test_sm_goods_far_from_edge_not_flagged(self):
        # run-20261123-142000 HEALTH-4c0d 实证形态：副标题距容器底 37px——
        # 有效样本，不进截断嫌疑清单（零噪音）
        tree = _tree(SM_SCREEN, [
            _node("Scroll", "[0,278][1216,2232]", scrollable=True, children=[
                _node("List", "[36,398][1104,2190]", children=[
                    _node("Text", "[600,2114][1074,2153]", text="黑胶pro三摄 一亿像素直出"),
                ]),
            ]),
        ] + _fillers(9))
        with tempfile.TemporaryDirectory() as tmp:
            note = _note(tmp, tree)
            self.assertIn("滚动容器事实", note)
            self.assertNotIn("截断嫌疑文本", note)
            self.assertNotIn("字号子意图", note)   # 无清单不注入剔除指令（零噪音）

    def test_horizontal_strip_uses_left_right_edges(self):
        # 水平容器看左右边：右缘贴合（1216 vs 容器右 1216）标、居中文本不标
        tree = _tree(SM_SCREEN, [
            _node("List", "[0,300][1216,400]", scrollable=True, children=[
                _node("Text", "[1000,310][1216,326]", text="最后一张横滑卡片"),
                _node("Text", "[200,340][600,356]", text="居中文本不受影响"),
            ]),
        ] + _fillers(10))
        with tempfile.TemporaryDirectory() as tmp:
            note = _note(tmp, tree)
            self.assertIn("截断嫌疑文本", note)
            self.assertIn("Text「最后一张横滑卡片」bounds=[1000,310][1216,326]", note)
            self.assertNotIn("Text「居中文本不受影响」", note)

    def test_truncated_dedup_across_frames_and_cap(self):
        # 跨帧去重：同 (文本,bounds) 两帧只列 1 处；不同 bounds 分列
        tree = _tree(SM_SCREEN, [
            _node("Scroll", "[0,278][1216,2232]", scrollable=True, children=[
                _node("Text", "[100,2200][700,2232]", text="底部贴边文本样本"),
            ]),
        ] + _fillers(9))
        recs = [{"capture_id": "a", "screenshot": "a.png", "layout_tree": "tree.json"},
                {"capture_id": "b", "screenshot": "b.png", "layout_tree": "tree.json"}]
        with tempfile.TemporaryDirectory() as tmp:
            note = _note(tmp, tree, recs=recs)
            self.assertIn("共 1 处", note)
            self.assertNotIn("共 2 处", note)

    def test_nested_scroll_ancestors_both_checked(self):
        # Scroll>List 嵌套：外层视口边缘贴合同样命中（md 实证 List 底=Scroll 底
        # 1980——两层同时贴边，任一命中即列）
        tree = _tree(MD_SCREEN, [
            _node("Scroll", "[0,398][2128,1980]", scrollable=True, children=[
                _node("List", "[36,1166][2092,1980]", scrollable=True, children=[
                    _node("Text", "[751,1948][1376,1980]", text="2K曲面屏 一碰传多设备协同办公"),
                ]),
            ]),
        ] + _fillers(10))
        with tempfile.TemporaryDirectory() as tmp:
            note = _note(tmp, tree)
            self.assertIn("截断嫌疑文本（v4.25 字号取样剔除，共 1 处）", note)
            self.assertIn("2K曲面屏", note)

    def test_truncation_cap_six(self):
        # 上限 6：7 处嫌疑只列前 6 行、计数如实（防注记膨胀）
        children = [_node("Text", "[100,2200][700,2232]", text=f"贴边文本{i}")
                    for i in range(7)]
        tree = _tree(SM_SCREEN, [
            _node("Scroll", "[0,278][1216,2232]", scrollable=True, children=children),
        ] + _fillers(8))
        with tempfile.TemporaryDirectory() as tmp:
            note = _note(tmp, tree)
            self.assertIn("共 7 处", note)          # 计数如实（不因上限截断而失真）
            self.assertEqual(note.count("Text「贴边文本"), 6)   # 展开上限 6 条（顺序无关）

    def test_invisible_text_not_flagged(self):
        # 不可见节点不进截断嫌疑清单（与可见计数同口径）
        tree = _tree(SM_SCREEN, [
            _node("Scroll", "[0,278][1216,2232]", scrollable=True, children=[
                _node("Text", "[100,2200][700,2232]", text="隐藏贴边文本"),
            ]),
        ] + _fillers(10))
        tree["children"][0]["children"][0]["attributes"]["visible"] = False
        with tempfile.TemporaryDirectory() as tmp:
            note = _note(tmp, tree)
            self.assertNotIn("隐藏贴边文本", note)


if __name__ == "__main__":
    unittest.main()
