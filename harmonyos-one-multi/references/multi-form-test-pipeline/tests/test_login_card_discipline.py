"""v2.4.3 前置登录卡事件驱动纪律锚点。

起因 = RecipesOrigin 双会话（2026-11-12）实证：①11-21-30 会话——B01-r1 用例不含
登录态，卡面自述「本批次不依赖登录态」仍无条件发卡（L7365）；B01-r1 末三态排序
屏障 bm clean 抹掉登录态（L8409）使 B02 的卡 load-bearing（L15861）；修复轮 r2/r3
未发卡系漂移（references/regression.md 零字提登录，bot 按「流程没写的不做」跳过）。
②12-31-36 会话——B02 无清数据动作、B03 登录态完好仍被发卡，用户进 app 验证
「已登录」：冗余卡成本 = 打断 + 一次设备验证往返。用户裁决目标 = 最少「登录造成
的断点」，完整版达理论下界（每次真实状态丢失恰好问一次，典型 6 批次任务
~2-3 卡 vs 现行 ~10-12）。方案事实源：未完成的方案/登录门提醒.md。本测试钉
关键句在场，防未来编辑静默丢纪律。
"""
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SKILL = ROOT / 'SKILL.md'
REGRESSION = ROOT / 'references' / 'regression.md'


class LoginCardEventDrivenTests(unittest.TestCase):
    """前置登录卡事件驱动（登录纪元模型）——锚点钉扎。"""

    def test_event_driven_gate_in_skill(self):
        # 登录态用例门 + 保守回退方向（多发不漏发）
        text = SKILL.read_text(encoding='utf-8')
        self.assertIn('发卡判定', text)
        self.assertIn('无登录态用例', text)
        self.assertIn('保守回退：错误方向永远是多发，不是漏发', text)

    def test_reset_events_in_skill(self):
        # 重置事件枚举 + install -r 豁免 + 同 run clean 作废本 run 确认
        text = SKILL.read_text(encoding='utf-8')
        self.assertIn('重置事件 = run 末清数据（三态排序屏障）与卸载重装', text)
        self.assertIn('install -r 覆盖安装不算重置', text)
        self.assertIn('同 run 清数据恒作废本 run 确认', text)

    def test_state_record_contract_in_skill(self):
        # 落盘契约：未落盘不得收尾；不发卡也落痕；仅已登录建锚
        text = SKILL.read_text(encoding='utf-8')
        self.assertIn('login-choice.json', text)
        self.assertIn('未落盘不得收尾 run', text)
        self.assertIn('不发卡的 run 同样落痕', text)
        self.assertIn('仅「已登录」答复建立确认锚点', text)
        self.assertIn('此后本 run 内不再安排任何登录专项流程', text)
        # v2.5.12：收尾门禁机械执行 + runtime_auth_walls 如实记法——防「跳过判定」
        # 死灰复燃（2026-11-25 会话 11/11 run 零判定实证，纯纪律两方向各失效一次）
        self.assertIn('v2.5.12 起机械执行', text)
        self.assertIn('runtime_auth_walls', text)
        self.assertIn('视同拿不准 → 下轮发卡，一次为限', text)

    def test_regression_same_rule(self):
        # 回归 run 同主流程清单——消灭 r2/r3 型漂移（regression.md 曾零字提登录）
        text = REGRESSION.read_text(encoding='utf-8')
        self.assertIn('回归 run 的发卡判定与主流程同一份事件驱动清单', text)
        self.assertIn('源 run 末清过数据', text)
        self.assertIn('install -r 覆盖安装不算重置', text)
        self.assertIn('未落盘不得收尾 run', text)


if __name__ == '__main__':
    unittest.main()
