# -*- coding: utf-8 -*-
"""参数自适应（v2.2.14 方案2）契约锚定。

实证来源 harmonybot-session-2026-11-13T06-29-58 L4310（k3 炸单现场）：
"invalid temperature: only 1 is allowed for this model"——k3 API 锁
temperature=1，判定器固定发 0（贪心解码设计）→ HTTP 400 全量炸单；
属参数契约不兼容，非页面缺陷非鉴权。方案2 = 通用按错误文本点名适配
（非模型特例），适配记忆类级（本 run 进程内跨 case/跨 child 生效）。

锚定面：
- chat()：400 点名采样参数 → 适配免 sleep 立即重发；未点名/无关 400 → 原链
- 记忆跨实例（for_case child 模拟）：适配后新实例首发即带适配参数
- 剔除/改名分支：Unrecognized argument → 剔除；o 系 max_tokens → max_completion_tokens
- 审计双轨：requests 证据 request_options 与实发同源（预发快照）；判定条目
  params_adapted 留痕本项判定途中实际发生的适配
"""

import importlib.util
import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("param_judge", ROOT / "assets/hypium/llm_judge.py")
m = importlib.util.module_from_spec(spec)
spec.loader.exec_module(m)

K3_ERROR = ('{"error":{"message":"invalid temperature: only 1 is allowed '
            'for this model","type":"invalid_request_error"}}')
UNRECOGNIZED = ('{"error":{"message":"Unrecognized request argument supplied: '
                'enable_thinking","type":"invalid_request_error"}}')
MAX_TOKENS_ERROR = ('{"error":{"message":"Unsupported parameter: \'max_tokens\' is not '
                    'supported with this model. Use \'max_completion_tokens\' instead."}}')
ANSWER = ('{"verdict": "pass", "reason": "两侧留白各44px(2.4%)对称，低于md档10%上限183px", '
          '"checks": [{"intent": "留白量化", "verdict": "pass", '
          '"evidence": "左44px右44px，占屏宽1828px各2.4%"}], "issues": []}')


def make_judge():
    return m.LLMJudge({"name": "test", "base_url": "http://unused", "api_key": "fake"})


class FakeServer:
    """fake chat/completions：前 fail_first_n 次返回 err_text（400），其余 200。"""

    def __init__(self, fail_first_n=0, err_text=K3_ERROR):
        self.fail_first_n = fail_first_n
        self.err_text = err_text
        self.payloads = []

    def post(self, *args, **kwargs):
        # 绑定方法 patch 到 Session 类上不会自动传 session 实参（url 落 args）
        self.payloads.append(kwargs["json"])
        if len(self.payloads) <= self.fail_first_n:
            err_text = self.err_text

            class Err:
                status_code = 400
                text = err_text
            return Err()

        class Ok:
            status_code = 200
            text = json.dumps({"choices": [{"message": {"content": ANSWER}}],
                               "usage": {"prompt_tokens": 1, "completion_tokens": 1,
                                         "total_tokens": 2}})

            def json(self):
                return json.loads(self.text)
        return Ok()


class ParamAdaptationTests(unittest.TestCase):
    def setUp(self):
        m.LLMJudge._ADAPTED_PARAMS.clear()

    def test_k3_temperature_lock_adapts_and_retries_without_sleep(self):
        # k3 案例复刻：首发 temperature=0 → 400 → 适配 1 免 sleep 直发 → 200
        server = FakeServer(fail_first_n=1)
        with patch.object(m.requests.Session, "post", server.post), \
             patch.object(m.time, "sleep") as slept:
            content, usage, adapted = make_judge().chat([{"role": "user", "content": "x"}])
        self.assertEqual(len(server.payloads), 2)
        self.assertEqual(server.payloads[0]["temperature"], 0)
        self.assertEqual(server.payloads[1]["temperature"], 1)
        self.assertEqual(adapted[0]["param"], "temperature")
        self.assertEqual(adapted[0]["value"], 1)
        slept.assert_not_called()  # 适配路径免 sleep：原参数重发必再 400

    def test_adaptation_persists_for_new_judge_instance(self):
        # for_case 每 case 建独立 child（v2.2.16）——类级记忆跨实例生效
        first = FakeServer(fail_first_n=1)
        with patch.object(m.requests.Session, "post", first.post):
            make_judge().chat([{"role": "user", "content": "x"}])
        second = FakeServer()
        with patch.object(m.requests.Session, "post", second.post):
            make_judge().chat([{"role": "user", "content": "y"}])
        self.assertEqual(second.payloads[0]["temperature"], 1)
        self.assertEqual(m.LLMJudge._ADAPTED_PARAMS["temperature"], 1)

    def test_unrecognized_argument_dropped(self):
        server = FakeServer(fail_first_n=1, err_text=UNRECOGNIZED)
        with patch.object(m.requests.Session, "post", server.post):
            _, _, adapted = make_judge().chat([{"role": "user", "content": "x"}])
        self.assertIn("enable_thinking", server.payloads[0])
        self.assertNotIn("enable_thinking", server.payloads[1])
        self.assertEqual(adapted[0]["param"], "enable_thinking")
        self.assertIsNone(adapted[0]["value"])

    def test_max_tokens_renamed_to_completion_form(self):
        server = FakeServer(fail_first_n=1, err_text=MAX_TOKENS_ERROR)
        with patch.object(m.requests.Session, "post", server.post):
            _, _, adapted = make_judge().chat([{"role": "user", "content": "x"}])
        self.assertNotIn("max_tokens", server.payloads[1])
        self.assertEqual(server.payloads[1]["max_completion_tokens"], 8192)
        self.assertEqual(adapted[0]["param"], "max_tokens→max_completion_tokens")

    def test_unrelated_400_keeps_original_retry_chain(self):
        # 未点名采样参数的 400：不适配、不走捷径——原 raise+sleep 重试链完整
        server = FakeServer(fail_first_n=99, err_text='{"error":{"message":"invalid api key"}}')
        with patch.object(m.requests.Session, "post", server.post), \
             patch.object(m.time, "sleep") as slept:
            with self.assertRaises(RuntimeError):
                make_judge().chat([{"role": "user", "content": "x"}])
        self.assertEqual(len(server.payloads), 3)
        self.assertEqual(slept.call_count, 3)
        self.assertEqual(m.LLMJudge._ADAPTED_PARAMS, {})

    def test_request_params_follow_adaptations(self):
        # 审计链同源：request_params() 随类级适配走（证据与实发一致性的根）
        judge = make_judge()
        self.assertEqual(judge.request_params(),
                         {"max_tokens": 8192, "temperature": 0, "enable_thinking": False})
        server = FakeServer(fail_first_n=1)
        with patch.object(m.requests.Session, "post", server.post):
            make_judge().chat([{"role": "user", "content": "x"}])
        self.assertEqual(judge.request_params()["temperature"], 1)


class JudgeChainTests(unittest.TestCase):
    """judge_item 审计双轨：requests 证据预发快照 + 判定条目 params_adapted 留痕。"""

    def setUp(self):
        m.LLMJudge._ADAPTED_PARAMS.clear()
        library = json.loads(Path(m.DEFAULT_PROMPTS_FILE).read_text(encoding="utf-8"))["items"]
        self.library = {i["id"]: i for i in library}

    def make_case(self, root, name):
        case = root / name
        case.mkdir()
        # 真 judge_item 会用 PIL 解码截图——假字节在图片编码段就断（b"image"
        # 走不到 chat）；与存量测试同法写真 PNG
        Image.new("RGB", (20, 40)).save(case / "shot.png")
        Image.new("RGB", (20, 40)).save(case / "after.png")
        iid = "UX-H-01"
        evidence = {r["role"]: (["b"] if r["role"] == "after_scroll"
                                else ["a", "b"][:max(1, r.get("min", 1))])
                    for r in self.library[iid]["evidenceRequirements"]}
        (case / "case.json").write_text(json.dumps({
            "caseId": name, "evidence_schema": "ux-judge.evidence/v1",
            "capturePoints": [{"id": "a", "description": "before"},
                              {"id": "b", "description": "after"}],
            "detectionItems": [{"itemId": iid, "evidence": evidence}]}),
            encoding="utf-8")
        (case / "captures.json").write_text(json.dumps([
            {"capture_id": "a", "screenshot": "shot.png"},
            {"capture_id": "b", "screenshot": "after.png"}]), encoding="utf-8")
        return case

    def test_first_case_adapts_mid_flight_second_case_uses_memory(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            case1, case2 = self.make_case(root, "one"), self.make_case(root, "two")
            server = FakeServer(fail_first_n=1)  # 全局仅第一发 400（k3 原文）
            with patch.object(m.requests.Session, "post", server.post):
                out1 = m.judge_case(str(case1), make_judge(), resume=False, det_skip=False)
                out2 = m.judge_case(str(case2), make_judge(), resume=False, det_skip=False)
            # 第一 case：判定条目 params_adapted 留痕；证据记预发快照（temperature 0）
            self.assertEqual(out1["results"][0]["params_adapted"][0]["param"], "temperature")
            req1 = json.loads((case1 / "requests" / "UX-H-01.json").read_text(encoding="utf-8"))
            self.assertEqual(req1["request_options"]["temperature"], 0)
            self.assertEqual(req1["request_options"]["max_tokens"], 8192)
            # 第二 case：类级记忆生效——证据即预发 temperature=1，无新适配留痕
            req2 = json.loads((case2 / "requests" / "UX-H-01.json").read_text(encoding="utf-8"))
            self.assertEqual(req2["request_options"]["temperature"], 1)
            self.assertNotIn("params_adapted", out2["results"][0])


if __name__ == "__main__":
    unittest.main()
