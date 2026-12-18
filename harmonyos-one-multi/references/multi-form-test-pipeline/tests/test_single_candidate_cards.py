"""v2.4.6 单候选确认卡与禁用知情提示锚点。

起因 = 单模型场景协议化裁决（2026-11-16 用户裁决）：A3 首次组装 1 候选与
A3r 1 候选≠XX 两处原为免询问默认填充直填——用户对唯一选项没有点头机会；
连带 A2c 续用已禁用模型的信息不对称（卡面不可见、点「是」照跑——密钥解析
有意忽略 enabled）由 C 禁用知情提示补知情（非阻断非确认）。锚点钉关键句
在场，防未来编辑静默丢纪律（B05 实证铁律：规则须钉在 bot 决策瞬间在场
位置；v2.4.2 test_gate_question_discipline 同款套路——明文纪律 = 遵守、
无明文 = 违反）。
"""
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PROTOCOL = ROOT / 'references' / 'harmonybot-judge-config.md'


class SingleCandidateCardsTests(unittest.TestCase):
    """卡 1 / 卡 2 / C——单候选交互协议锚点钉扎。"""

    def test_card1_single_candidate_confirmation(self):
        # A3 缺失路径：1 候选不再免询问直填，弹单候选确认卡
        text = PROTOCOL.read_text(encoding='utf-8')
        self.assertIn('单候选确认卡（v2.4.6）', text)
        self.assertIn('是否使用 XX 进行多模判定', text)
        self.assertIn('唯一可用多模态模型即 XX，请到平台配置其他多模态模型后回复', text)
        # 与 A2 授权卡两卡分离纪律沿用（v2.4.2）
        self.assertIn('与 A2 授权卡两卡分离（各一次交互）', text)

    def test_card2_swap_confirmation_with_reason(self):
        # A3r 1 候选≠XX：换用确认卡（二值+原因行），原因行取材边界钉扎
        text = PROTOCOL.read_text(encoding='utf-8')
        self.assertIn('换用确认卡（v2.4.6）', text)
        self.assertIn('是否换用 YY', text)
        self.assertIn('唯一可用多模态模型即 YY，请配置其他多模态模型后回复', text)
        # 无 key 与判定中 400 不触发卡 2（XX 仍在池 → 选择卡或 1=XX）
        self.assertIn('无 key 与判定中 400 不属此列', text)
        self.assertIn('config 原样留盘不动', text)

    def test_c_disabled_model_hint_nonblocking(self):
        # C：model_enabled 信息字段 + 非阻断语义 + agent 转述纪律句在场
        text = PROTOCOL.read_text(encoding='utf-8')
        self.assertIn('model_enabled', text)
        self.assertIn('不影响判定执行', text)
        self.assertIn('同会话首次见时向用户转述一句、后续静默', text)
        self.assertIn('知情补充非确认', text)

    def test_a2c_reject_wording_unified(self):
        # A2c 否→A「只剩 B」措辞与 A3r 未变化确认卡统一（v2.4.6）
        text = PROTOCOL.read_text(encoding='utf-8')
        self.assertIn('未变化确认卡（即「告知实情」，v2.4.6 与 A3r 节措辞统一）', text)
        # D5 决策类清单收编单候选确认卡
        self.assertIn('单候选确认卡（A3 首次组装 1 候选 / A3r 1 候选≠XX，v2.4.6）', text)


if __name__ == '__main__':
    unittest.main()
