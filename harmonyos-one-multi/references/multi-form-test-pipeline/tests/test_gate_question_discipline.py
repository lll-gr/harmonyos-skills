"""v2.4.2 闸门卡两卡分离纪律锚点。

起因 = RecipesOrigin 会话（2026-11-12）实证：A2 授权卡与 A3 选择卡被合并进同一次
question 调用——「不同意 → 硬停」的闸门语义被架空，候选模型（用户平台私有配置
派生）在授权落定前披露，bot 现场自造「拒绝则忽略第二问」规则（协议无此规则）。
同会话 4 次提问中 2 次闸门合并全部发生在无明文纪律处，4 处已有明文纪律点全部
被遵守——明文纪律 = 遵守、无明文 = 违反。本测试钉关键句在场，防未来编辑静默
丢纪律。

v2.4.9 增补：A2c「否」分支概要句、缺失路径按候选数交互概要句（review F2）、
后续选择卡/选择卡逐字卡面、卡面逐字纪律（起因 = CaseAdaptiveLayoutStretch6
会话 2026-11-17 实证；review 修正 F1-F3 详见 CHANGELOG v2.4.9 节）。

v2.5.3 增补：A2c 弹出时点纪律锚（起因 = harmonybot 会话 2026-11-19T11-25-35
实证：--status 在 Case 生成前返回模型名，A2c 卡被拖到采证后判定前才弹）。
"""
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PROTOCOL = ROOT / 'references' / 'harmonybot-judge-config.md'


class GateCardSeparationTests(unittest.TestCase):
    """闸门卡（授权/确认）与其分支卡不得合并为一次交互——锚点钉扎。"""

    def test_a2_gate_separation(self):
        # A2 授权卡答复落定后才可进入 A3；候选信息授权前不得披露
        text = PROTOCOL.read_text(encoding='utf-8')
        self.assertIn('禁止与 A2 合并进同一次 question 调用', text)
        self.assertIn('授权落定前不得披露', text)

    def test_a2c_gate_separation(self):
        # 确认卡与「否」分支后续选择卡分离
        text = PROTOCOL.read_text(encoding='utf-8')
        self.assertIn('点「否」落定后才弹后续选择卡', text)

    def test_d5_general_principle(self):
        # 一般化原则 + 独立问题判据（防过度矫正：独立问题允许批量）
        text = PROTOCOL.read_text(encoding='utf-8')
        self.assertIn('闸门卡与其分支卡不得合并为一次交互', text)
        self.assertIn('仅适用于相互独立的问题', text)

    def test_skill_compressed_clause(self):
        # SKILL.md 压缩纪律句在场（不读协议也可见）
        text = (ROOT / 'SKILL.md').read_text(encoding='utf-8')
        self.assertIn('两卡分离（v2.4.2）', text)

    def test_skill_a2c_negative_branch_summary(self):
        # v2.4.9 起因 = CaseAdaptiveLayoutStretch6 会话（2026-11-17）实证：SKILL 概要
        # 句只写「是」分支，bot 凭概要自造「取消判定」选项并跳过后续选择卡——「否」
        # 分支与选项文案必须在决策瞬间在场（B05：规则钉在 bot 在场位置）。
        text = (ROOT / 'SKILL.md').read_text(encoding='utf-8')
        self.assertIn('点「否」→ 后续选择卡', text)
        self.assertIn('A. 换个模型 / B. 停止测试', text)
        self.assertIn('不同意 → 硬停', text)
        # review F3：SKILL 概要句自带的逐字纪律引用句入锚
        self.assertIn('不得改写选项文案', text)

    def test_skill_missing_path_cards_summary(self):
        # v2.4.9 review F2：缺失路径概要句不得把 A3 交互压缩消失——0/1/N 候选
        # 的交互（暂停话术/单候选确认卡/选择卡）须在决策瞬间在场，与 A2c「否」
        # 分支概要补全同一教训（CaseAdaptiveLayoutStretch6 实证：概要空白 = 即兴）。
        text = (ROOT / 'SKILL.md').read_text(encoding='utf-8')
        self.assertIn('按候选数交互', text)
        self.assertIn('1 → 单候选确认卡；N → 选择卡', text)

    def test_followup_card_verbatim_copy(self):
        # 后续选择卡逐字卡面（v2.4.9 补齐——原只有分支描述、无问句文案）
        text = PROTOCOL.read_text(encoding='utf-8')
        self.assertIn('已确认不使用 **XX** 进行多模判定', text)
        self.assertIn('请选择后续处理方式', text)

    def test_selection_card_verbatim_copy(self):
        # N 候选选择卡逐字问句（v2.4.9 补齐——原只有中性呈现纪律、无问句文案）
        text = PROTOCOL.read_text(encoding='utf-8')
        self.assertIn('检测到多个可用多模态模型，请选择用于 UX 判定的模型', text)
        self.assertIn('卡面同 A3 选择卡', text)

    def test_card_copy_verbatim_discipline(self):
        # 卡面逐字纪律：给出卡面的卡不得改写选项标签/附加协议外语义/预绑分支
        text = PROTOCOL.read_text(encoding='utf-8')
        self.assertIn('卡面逐字纪律（v2.4.9）', text)
        self.assertIn('逐字照抄', text)
        self.assertIn('不得增删选项描述', text)
        self.assertIn('不得附加协议外语义', text)
        # review F3：「不得预绑分支结果」是「取消判定」事故的语义要害，必须钉
        self.assertIn('不得预绑分支结果', text)

    def test_a2c_immediate_pop_timing(self):
        # v2.5.3 起因 = harmonybot 会话 2026-11-19T11-25-35 实证：--status 在 Case
        # 生成前返回模型名，A2c 卡被拖到采证后判定前才弹（step 41→107）——「首次
        # 判定前」被读成最晚截止点而非触发点。时点纪律明文在场，防未来编辑静默丢。
        text = PROTOCOL.read_text(encoding='utf-8')
        self.assertIn('立即弹 A2c 确认卡', text)
        self.assertIn('返回与弹卡之间零插入', text)
        self.assertIn('最晚截止点', text)
        self.assertIn('不得拖到判定前才查', text)
        skill = (ROOT / 'SKILL.md').read_text(encoding='utf-8')
        self.assertIn('返回与弹卡之间零插入', skill)
        self.assertIn('最晚截止点', skill)
