"""assemble_judge_config.py 沙箱回归（v2.2.148；分支 payload v2.2.152；
无密钥落盘 + 包装器/解析器 v2.2.153）。

覆盖 harmonybot 判定配置组装方案（2026-10-30，裁决 D-A~D-G）的核心契约：
- 宿主自证：token 命中双宿主；非 harmonybot 路径拒绝组装（宁可不组装不可组装错）
- 纯名单匹配（D-F）：收录命中才候选；排除表压过声明（glm-5.3 声明 image 仍被拦）；
  未收录一律不进候选；无声明 provider 无候选
- 2026-11-18 名单增补钉（v2.5.1）：新收录 10 条候选命中；glm-5.2/hy3 新排除；
  kimi-k2.7-code 与 deepseek-v4-1 连字符形 unless 修正；doubao 连字符形显式命中；
  未核实变体（qwen4-turbo 等）窄 patterns 不进候选
- 密钥纪律：api_key 永不出现在 stdout/stderr（dry-run / --list / --status /
  --resolve-check / --exec-with-key 全查）——v2.2.153 起密钥连 config.yaml
  都不写（指针形态 api_key_env），注入正确性用 sha256 哈希断言、永不打印值
- --write 三分支：多候选缺 --model 拒绝；候选无 key 拒绝；单候选默认填充
  + --status 读回模型名（不含 key）；写盘零密钥
- --resolve-check：inline → 0；指针+宿主可读+name/base_url 匹配 → 0；
  standalone 误用指针 → 1 带修复指引；宿主不可读 → 2；匹配不到/无 key → 3
- --resolve-check 成功 payload（v2.4.6）：指针形态携带 model_enabled 信息
  字段——当前模型 enabled=false 仍 rc=0（知情不阻断：禁用只拦新组装
  候选池，不拦已组装配置的密钥解析）；inline 无宿主可查不带该字段
- --exec-with-key：指针形态注入宿主实时 key（哈希断言）；内联形态透明直通
  （不注 env）；rc 透传；key 轮转/provider id 轮转天然适应（每次判定重读）
- 零候选 rc=3（调用方据此走自然语言暂停话术）
- 分支 payload（v2.2.152）：exit 1 → manual_config（template/target 绝对路径）；
  exit 2 宿主不可读 → platform_config_unreadable；名单缺失 exit 2 无 payload（分流）
"""

import hashlib
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
SCRIPT = REPO / "assets" / "hypium" / "assemble_judge_config.py"
LIST = REPO / "assets" / "verification" / "multimodal-models.json"

GW = "https://gw.example.test/v1"
FAKE_KEY_A = "sk-fake-aaaaaaaaaaaaaaaaaaaaaaaa"
FAKE_KEY_B = "sk-fake-bbbbbbbbbbbbbbbbbbbbbbbb"

DEVECO_PROVIDERS = {
    "custom_aaa": {
        "name": "qwen3.8-max",
        "npm": "@ai-sdk/openai-compatible",
        "options": {"baseURL": GW, "headers": {"x-opencode-session": "hb-session-x"}},
        "models": {"qwen3.8-max": {"name": "qwen3.8-max", "enabled": True,
                                   "modalities": {"input": ["text", "image"],
                                                  "output": ["text"]}}},
    },
    "custom_bbb": {
        "name": "test1",
        "npm": "@ai-sdk/openai-compatible",
        "options": {"baseURL": GW},
        # E10/P3 证明案例：声明 text+image，但名单排除表必须压过声明
        "models": {"glm-5.3": {"name": "glm-5.3", "enabled": True,
                               "modalities": {"input": ["text", "image"],
                                              "output": ["text"]}}},
    },
    "custom_ccc": {
        "name": "backup",
        "options": {"baseURL": GW},
        # 名单收录（gpt-4o*）但 provider 无 key → 候选存在但不可写
        "models": {"gpt-4o": {"enabled": True,
                              "modalities": {"input": ["text", "image"],
                                             "output": ["text"]}}},
    },
    "zhipuai-coding-plan": {"options": {"baseURL": "https://open.example.test/api"}},
}

VSCODE_PROVIDERS = {
    "custom_ddd": {
        "name": "qwen3.8-max",
        "npm": "@ai-sdk/openai-compatible",
        "options": {"baseURL": GW},
        "models": {"qwen3.8-max": {"name": "qwen3.8-max", "enabled": True,
                                   "modalities": {"input": ["text", "image"],
                                                  "output": ["text"]}}},
    },
}

GLM_ONLY_PROVIDERS = {
    "custom_bbb": {
        "name": "test1",
        "options": {"baseURL": GW},
        "models": {"glm-5.3": {"enabled": True,
                               "modalities": {"input": ["text", "image"],
                                              "output": ["text"]}}},
    },
}


def _write_home(home, deveco_providers, vscode_providers, model="custom_aaa/qwen3.8-max"):
    for host, providers in (("deveco", deveco_providers), ("vscode", vscode_providers)):
        cfg_dir = home / ".harmonybot" / "opencode" / host / "config"
        auth_dir = home / ".harmonybot" / "opencode" / host / "data" / "opencode"
        cfg_dir.mkdir(parents=True, exist_ok=True)
        auth_dir.mkdir(parents=True, exist_ok=True)
        cfg = {"provider": providers}
        if host == "deveco" and model:
            cfg["model"] = model
        (cfg_dir / "opencode.json").write_text(
            json.dumps(cfg, indent=1), encoding="utf-8")
        auth = {}
        for pid in providers:
            if pid == "custom_ccc":
                continue  # 无 key provider：gpt-4o 候选存在但 --write 必须拒绝
            auth[pid] = {"type": "api", "key": FAKE_KEY_A}
        (auth_dir / "auth.json").write_text(
            json.dumps(auth, indent=1), encoding="utf-8")


class AssembleJudgeConfigTest(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp(prefix="assemble_judge_"))
        self.addCleanup(shutil.rmtree, self.tmp, True)
        self.home = self.tmp / "home"
        _write_home(self.home, DEVECO_PROVIDERS, VSCODE_PROVIDERS)
        self.plain_root = self._deploy(self.tmp / "plain")

    def _deploy(self, base):
        """摆出三 skill 同目录部署形态并返回部署根（含 ux-judge/）。"""
        hypium = base / "multi-form-test-pipeline" / "assets" / "hypium"
        (hypium).mkdir(parents=True, exist_ok=True)
        (base / "multi-form-test-pipeline" / "assets" / "verification").mkdir(
            parents=True, exist_ok=True)
        (base / "ux-judge").mkdir(parents=True, exist_ok=True)
        shutil.copy(SCRIPT, hypium / "assemble_judge_config.py")
        shutil.copy(LIST, base / "multi-form-test-pipeline" / "assets" /
                    "verification" / "multimodal-models.json")
        return base

    def _run(self, root, *extra, home=None):
        env = dict(os.environ)
        env["USERPROFILE"] = str(home or self.home)   # Windows expanduser
        env["HOME"] = str(home or self.home)          # posix expanduser
        script = root / "multi-form-test-pipeline" / "assets" / "hypium" / \
            "assemble_judge_config.py"
        return subprocess.run([sys.executable, str(script), *extra],
                              capture_output=True, text=True, env=env,
                              cwd=str(self.tmp))

    # ---- 宿主自证（D2 / D-E）----

    def test_attestation_fails_outside_harmonybot(self):
        r = self._run(self.plain_root)  # 无 token、未传 --host
        self.assertEqual(r.returncode, 1, r.stderr)
        self.assertIn("self-attestation failed", r.stderr)

    def test_attestation_token_deveco(self):
        root = self._deploy(self.tmp / "webview-bundle" / "harmonybot-deveco" / "h1")
        r = self._run(root)  # 不传 --host
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(json.loads(r.stdout)["host"], "deveco")

    def test_attestation_token_vscode(self):
        root = self._deploy(self.tmp / "opencode-bundle" / "vscode" / "h2")
        r = self._run(root)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(json.loads(r.stdout)["host"], "vscode")

    # ---- 纯名单匹配（D3 / D-F）----

    def test_dry_run_matching_deveco(self):
        r = self._run(self.plain_root, "--host", "deveco")
        self.assertEqual(r.returncode, 0, r.stderr)
        out = json.loads(r.stdout)
        self.assertEqual([c["model"] for c in out["candidates"]],
                         ["qwen3.8-max", "gpt-4o"])  # is_current 优先排序
        qwen = out["candidates"][0]
        self.assertTrue(qwen["is_current"])
        self.assertEqual(qwen["base_url"], GW)
        self.assertTrue(qwen["has_key"])                 # custom_aaa 有 key
        self.assertFalse(out["candidates"][1]["has_key"])  # custom_ccc 无 key
        status = {i["model"]: i["status"] for i in out["inventory"]}
        self.assertEqual(status.get("glm-5.3"), "excluded")       # 排除表压过声明
        self.assertEqual(status.get("qwen3.8-max"), "candidate")
        self.assertEqual(status.get("gpt-4o"), "candidate")
        self.assertIn("no_declared_models",
                      [i["status"] for i in out["inventory"]])    # zhipuai 无声明
        self.assertTrue(any("no usable key" in e for e in out["errors"]))

    def test_unlisted_model_never_candidate(self):
        # mystery-vision-x 声明 image 但不在名单 → not_listed（宁可漏配不可错配）
        providers = json.loads(json.dumps(DEVECO_PROVIDERS))
        providers["custom_eee"] = {
            "name": "mystery", "options": {"baseURL": GW},
            "models": {"mystery-vision-x": {
                "enabled": True,
                "modalities": {"input": ["text", "image"], "output": ["text"]}}},
        }
        home = self.tmp / "home_unlisted"
        _write_home(home, providers, VSCODE_PROVIDERS)
        r = self._run(self.plain_root, "--host", "deveco", home=home)
        out = json.loads(r.stdout)
        self.assertNotIn("mystery-vision-x", [c["model"] for c in out["candidates"]])
        inv = {i["model"]: i for i in out["inventory"]}
        self.assertEqual(inv["mystery-vision-x"]["status"], "not_listed")

    def test_zero_candidates_exit_3(self):
        home = self.tmp / "home_glm_only"
        _write_home(home, GLM_ONLY_PROVIDERS, GLM_ONLY_PROVIDERS, model=None)
        r = self._run(self.plain_root, "--host", "deveco", home=home)
        self.assertEqual(r.returncode, 3, r.stdout)
        self.assertEqual(json.loads(r.stdout)["candidates"], [])

    # ---- 2026-11-18 名单增补（v2.5.1：收录 10 / 排除增改 4）----

    def test_v251_list_update_statuses(self):
        # 新收录：qwen4-max、Hy4、MiniMax-M3、DeepSeek-V4.1（含 deepseek-flash
        # 别名）、Gemma-4、Step-3、LongCat-2.5、Nemotron VL、Inkling 2、MiMo-V2.6、
        # kimi-k2.7-code（官方视觉模型，dot 形原不命中任何条目——收录 patterns 增补）；
        # deepseek-v4-1 连字符形 unless 防误伤；doubao 连字符形显式命中；
        # 新排除：glm-5.2（官方 text 线三源互证）、hy3（Hy4「首次引入视觉」反证）、
        # deepseek-v4-pro 回归钉（排除维持）；窄 patterns 钉：未核实变体一律
        # not_listed——宁可漏配不可错配；v2.5.11 增补：glm-5.4（基座即多模态，
        # 官方 docs 主源 2026-11-26 直取复核、检索摘要辅证）、zhipu/glm-5.4（opencode vol 目录
        # 实测模型 id 形态——fnmatch 整串锚定，裸 pattern 不命中带斜杠形，须第二
        # pattern zhipu*glm-5.4*）
        ids = {
            "candidate": [
                "qwen4-max-preview", "hy4-flash", "MiniMax-M3", "deepseek-flash",
                "deepseek-v4.1-flash", "gemma-4-31b-it", "step-3",
                "longcat-2.5-free", "nemotron-3.5-super-vl-free",
                "inkling-2-small-free", "mimo-v2.6-flash-free",
                "kimi-k2.7-code", "deepseek-v4-1-flash", "doubao-seed-2-1-lite",
                "glm-5.4", "zhipu/glm-5.4",
            ],
            "excluded": ["glm-5.2", "hy3", "deepseek-v4-pro"],
            "not_listed": ["qwen4-turbo", "longcat-2.0", "mimo-v2.5-flash"],
        }
        models = {}
        for group in ids.values():
            for m in group:
                models[m] = {"enabled": True,
                             "modalities": {"input": ["text", "image"],
                                            "output": ["text"]}}
        providers = {"custom_v251": {"name": "v251",
                                     "options": {"baseURL": GW},
                                     "models": models}}
        home = self.tmp / "home_v251"
        _write_home(home, providers, VSCODE_PROVIDERS, model=None)
        r = self._run(self.plain_root, "--host", "deveco", home=home)
        self.assertEqual(r.returncode, 0, r.stderr)
        status = {i["model"]: i["status"] for i in json.loads(r.stdout)["inventory"]}
        for group, expected in ids.items():
            for m in expected:
                self.assertEqual(status.get(m), group, m)

    def test_v251_new_model_write_path(self):
        # 新收录候选全链路可写：qwen4-max-preview --write 落盘指针形态配置
        providers = {"custom_v251": {
            "name": "v251", "options": {"baseURL": GW},
            "models": {"qwen4-max-preview": {
                "enabled": True,
                "modalities": {"input": ["text", "image"],
                               "output": ["text"]}}}}}
        home = self.tmp / "home_v251w"
        _write_home(home, providers, VSCODE_PROVIDERS, model=None)
        r = self._run(self.plain_root, "--host", "deveco", "--write",
                      "--model", "qwen4-max-preview", home=home)
        self.assertEqual(r.returncode, 0, r.stderr)
        out = json.loads(r.stdout)
        self.assertTrue(out["written"])
        self.assertEqual(out["written_model"], "qwen4-max-preview")

    # ---- 密钥纪律（D6）----

    def test_key_never_in_output(self):
        for extra in (("--host", "deveco"), ("--host", "deveco", "--list")):
            r = self._run(self.plain_root, *extra)
            self.assertNotIn(FAKE_KEY_A[:16], r.stdout)
            self.assertNotIn(FAKE_KEY_A[:16], r.stderr)
            self.assertNotIn(FAKE_KEY_B[:16], r.stdout)
            self.assertNotIn(FAKE_KEY_B[:16], r.stderr)
    # ---- --status（A0：只报模型名不碰 key）----

    def test_status_missing_config(self):
        r = self._run(self.plain_root, "--status")
        self.assertEqual(r.returncode, 0, r.stderr)
        out = json.loads(r.stdout)
        self.assertFalse(out["config_exists"])
        self.assertIsNone(out["model_name"])

    # ---- --write 三分支 ----

    def test_write_requires_model_when_multiple(self):
        r = self._run(self.plain_root, "--host", "deveco", "--write")
        self.assertEqual(r.returncode, 4, r.stdout)
        self.assertIn("multiple candidates require --model", r.stderr)

    def test_write_refuses_keyless_candidate(self):
        r = self._run(self.plain_root, "--host", "deveco", "--write",
                      "--model", "gpt-4o")
        self.assertEqual(r.returncode, 4, r.stdout)
        self.assertIn("no usable api key", r.stderr)

    def test_write_single_candidate_default_fill_and_status_readback(self):
        root = self._deploy(self.tmp / "wb" / "opencode-bundle" / "vscode" / "h3")
        r = self._run(root, "--host", "vscode", "--write")
        self.assertEqual(r.returncode, 0, r.stderr)
        out = json.loads(r.stdout)
        self.assertTrue(out["written"])
        self.assertEqual(out["written_model"], "qwen3.8-max")
        target = root / "ux-judge" / "config.yaml"
        self.assertTrue(target.is_file())
        text = target.read_text(encoding="utf-8")
        self.assertIn('name: "qwen3.8-max"', text)
        self.assertIn('base_url: "%s"' % GW, text)
        # v2.2.153：指针形态落盘（只有变量名），密钥零落盘
        self.assertIn('api_key_env: "HARMONYBOT_UX_JUDGE_KEY"', text)
        self.assertNotIn("api_key:", text)
        self.assertNotIn(FAKE_KEY_A, text)
        # 写后 --status 读回模型名（A2c 卡片所需 XX），且不含 key
        r2 = self._run(root, "--status")
        out2 = json.loads(r2.stdout)
        self.assertTrue(out2["config_exists"])
        self.assertTrue(out2["valid"])
        self.assertEqual(out2["model_name"], "qwen3.8-max")
        self.assertNotIn(FAKE_KEY_A[:16], r2.stdout)

    def test_write_unknown_model_rejected(self):
        r = self._run(self.plain_root, "--host", "deveco", "--write",
                      "--model", "not-a-model")
        self.assertEqual(r.returncode, 4, r.stdout)
        self.assertIn("matches no candidate", r.stderr)

    # ---- 分支 payload（v2.2.152：M 手动配置 / P 平台侧）----

    def test_manual_config_payload_on_attestation_failure(self):
        r = self._run(self.plain_root)  # 沙箱路径无 token、未传 --host
        self.assertEqual(r.returncode, 1, r.stderr)
        out = json.loads(r.stdout)
        self.assertEqual(out["branch"], "manual_config")
        self.assertEqual(out["reason"], "host_self_attestation_failed")
        self.assertEqual(out["template"], str(
            self.plain_root / "ux-judge" / "config.example.yaml"))
        self.assertEqual(out["target"], str(
            self.plain_root / "ux-judge" / "config.yaml"))
        self.assertFalse(out["template_exists"])  # 沙箱未摆模板

    def test_manual_config_payload_template_exists(self):
        (self.plain_root / "ux-judge" / "config.example.yaml").write_text(
            "execute_model:\n  name: x\n", encoding="utf-8")
        r = self._run(self.plain_root)
        self.assertEqual(r.returncode, 1, r.stderr)
        self.assertTrue(json.loads(r.stdout)["template_exists"])

    def test_platform_unreadable_payload_on_missing_host_config(self):
        empty = self.tmp / "home_empty"
        empty.mkdir()
        r = self._run(self.plain_root, "--host", "deveco", home=empty)
        self.assertEqual(r.returncode, 2, r.stderr)
        out = json.loads(r.stdout)
        self.assertEqual(out["branch"], "platform_config_unreadable")
        self.assertEqual(out["host"], "deveco")
        self.assertIn("host config missing", out["reason"])

    def test_curated_list_missing_has_no_payload(self):
        root = self._deploy(self.tmp / "nolist")
        (root / "multi-form-test-pipeline" / "assets" / "verification" /
         "multimodal-models.json").unlink()
        r = self._run(root, "--host", "deveco")  # 宿主配置正常、名单缺失
        self.assertEqual(r.returncode, 2, r.stderr)
        self.assertIn("curated list missing", r.stderr)
        self.assertEqual(r.stdout.strip(), "")  # 自损不进用户指引分支

    def test_branch_payloads_carry_no_secret(self):
        empty = self.tmp / "home_empty2"
        empty.mkdir()
        r1 = self._run(self.plain_root)  # exit 1 payload
        r2 = self._run(self.plain_root, "--host", "deveco", home=empty)
        for r in (r1, r2):
            out = json.loads(r.stdout)
            self.assertNotIn("api_key", out)  # payload 无密钥字段
            self.assertNotIn(FAKE_KEY_A[:16], r.stdout)  # 密钥值不出现
            self.assertNotIn(FAKE_KEY_B[:16], r.stdout)
            self.assertNotIn(FAKE_KEY_A[:16], r.stderr)

    # ---- v2.2.153：--resolve-check（闸口段二：密钥可解析）----

    def test_resolve_check_pointer_resolvable(self):
        root = self._deploy(self.tmp / "rc" / "opencode-bundle" / "vscode" / "h5")
        self.assertEqual(self._run(root, "--host", "vscode", "--write").returncode, 0)
        r = self._run(root, "--resolve-check")   # 沙箱路径自带 vscode token → 自证成功
        self.assertEqual(r.returncode, 0, r.stderr)
        out = json.loads(r.stdout)
        self.assertTrue(out["resolvable"])
        self.assertEqual(out["form"], "pointer")
        self.assertEqual(out["env"], "HARMONYBOT_UX_JUDGE_KEY")
        self.assertNotIn(FAKE_KEY_A[:16], r.stdout)
        self.assertNotIn(FAKE_KEY_A[:16], r.stderr)

    def test_resolve_check_reports_disabled_model_nonblocking(self):
        # v2.4.6：当前模型 enabled=false → 密钥解析照常成功（rc=0），payload
        # 携带 model_enabled:false——知情不阻断（禁用只拦新组装候选池）
        root = self._deploy(self.tmp / "dm" / "opencode-bundle" / "vscode" / "h10")
        self.assertEqual(self._run(root, "--host", "vscode", "--write").returncode, 0)
        cfg_path = self.home / ".harmonybot" / "opencode" / "vscode" / "config" / "opencode.json"
        cfg = json.loads(cfg_path.read_text(encoding="utf-8"))
        cfg["provider"]["custom_ddd"]["models"]["qwen3.8-max"]["enabled"] = False
        cfg_path.write_text(json.dumps(cfg, indent=1), encoding="utf-8")
        r = self._run(root, "--resolve-check")
        self.assertEqual(r.returncode, 0, r.stderr)
        out = json.loads(r.stdout)
        self.assertTrue(out["resolvable"])
        self.assertIs(out["model_enabled"], False)
        self.assertNotIn(FAKE_KEY_A[:16], r.stdout)
        self.assertNotIn(FAKE_KEY_A[:16], r.stderr)

    def test_resolve_check_reports_enabled_model_true(self):
        # v2.4.6：enabled=true → model_enabled:true（指针成功 payload 稳定携带）
        root = self._deploy(self.tmp / "en" / "opencode-bundle" / "vscode" / "h11")
        self.assertEqual(self._run(root, "--host", "vscode", "--write").returncode, 0)
        r = self._run(root, "--resolve-check")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIs(json.loads(r.stdout)["model_enabled"], True)

    def test_resolve_check_inline_form_ok(self):
        (self.plain_root / "ux-judge" / "config.yaml").write_text(
            "execute_model:\n  name: m1\n  base_url: https://gw.example.test/v1\n"
            "  api_key: %s\n" % FAKE_KEY_A, encoding="utf-8")
        r = self._run(self.plain_root, "--resolve-check")
        self.assertEqual(r.returncode, 0, r.stderr)
        out = json.loads(r.stdout)
        self.assertTrue(out["resolvable"])
        self.assertEqual(out["form"], "inline")
        self.assertNotIn("model_enabled", out)   # inline 无宿主可查，不带该字段（v2.4.6）

    def test_resolve_check_missing_config(self):
        r = self._run(self.plain_root, "--resolve-check")
        self.assertEqual(r.returncode, 3, r.stderr)
        self.assertFalse(json.loads(r.stdout)["resolvable"])

    def test_resolve_check_standalone_pointer_misuse(self):
        # 指针形态 + 非 harmonybot 路径（自证失败）→ exit 1 带修复指引
        (self.plain_root / "ux-judge" / "config.yaml").write_text(
            "execute_model:\n  name: m1\n  base_url: https://gw.example.test/v1\n"
            "  api_key_env: HARMONYBOT_UX_JUDGE_KEY\n", encoding="utf-8")
        r = self._run(self.plain_root, "--resolve-check")
        self.assertEqual(r.returncode, 1, r.stderr)
        out = json.loads(r.stdout)
        self.assertEqual(out["form"], "pointer")
        self.assertIn("inline", out["reason"])   # 修复指引指向内联形态

    def test_resolve_check_host_unreadable(self):
        root = self._deploy(self.tmp / "ru" / "opencode-bundle" / "vscode" / "h6")
        (root / "ux-judge" / "config.yaml").write_text(
            "execute_model:\n  name: m1\n  base_url: https://gw.example.test/v1\n"
            "  api_key_env: HARMONYBOT_UX_JUDGE_KEY\n", encoding="utf-8")
        empty = self.tmp / "home_rc_empty"
        empty.mkdir()
        r = self._run(root, "--resolve-check", home=empty)
        self.assertEqual(r.returncode, 2, r.stderr)

    def test_resolve_check_no_model_match(self):
        root = self._deploy(self.tmp / "nm" / "opencode-bundle" / "vscode" / "h7")
        self.assertEqual(self._run(root, "--host", "vscode", "--write").returncode, 0)
        # 轮换宿主配置：模型被移除 → name+base_url 匹配不到 → exit 3 带 re-assemble 指引
        cfg_path = self.home / ".harmonybot" / "opencode" / "vscode" / "config" / "opencode.json"
        cfg = json.loads(cfg_path.read_text(encoding="utf-8"))
        cfg["provider"]["custom_ddd"]["models"] = {"other-model": {}}
        cfg_path.write_text(json.dumps(cfg, indent=1), encoding="utf-8")
        r = self._run(root, "--resolve-check")
        self.assertEqual(r.returncode, 3, r.stderr)
        self.assertIn("re-assemble", json.loads(r.stdout)["reason"])

    def test_resolve_check_keyless_match(self):
        root = self._deploy(self.tmp / "kl" / "harmonybot-deveco" / "h8")
        self.assertEqual(self._run(root, "--host", "deveco", "--write",
                                   "--model", "qwen3.8-max").returncode, 0)
        # provider 在、key 没了（auth.json 仍非空）→ exit 3 指引补 key
        auth_path = self.home / ".harmonybot" / "opencode" / "deveco" / "data" / "opencode" / "auth.json"
        auth = json.loads(auth_path.read_text(encoding="utf-8"))
        auth.pop("custom_aaa")
        auth_path.write_text(json.dumps(auth, indent=1), encoding="utf-8")
        r = self._run(root, "--resolve-check")
        self.assertEqual(r.returncode, 3, r.stderr)
        self.assertIn("no usable key", json.loads(r.stdout)["reason"])

    # ---- v2.2.153：--exec-with-key（判定命令包装器）----

    # 探针：只报 env 在场性与 sha256 摘要——密钥值永不进入输出（纪律断言依赖）
    PROBE = ("import hashlib, os\n"
             "v = os.environ.get('HARMONYBOT_UX_JUDGE_KEY', '')\n"
             "print('PRESENT' if v else 'MISSING')\n"
             "print(hashlib.sha256(v.encode()).hexdigest() if v else '-')\n")

    def test_exec_with_key_pointer_injects_env(self):
        root = self._deploy(self.tmp / "ex" / "opencode-bundle" / "vscode" / "h9")
        self.assertEqual(self._run(root, "--host", "vscode", "--write").returncode, 0)
        r = self._run(root, "--exec-with-key", "--", sys.executable, "-c", self.PROBE)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("PRESENT", r.stdout)
        # 注入的正是宿主 provider key：sha256 哈希断言（值本身永不出现）
        self.assertIn(hashlib.sha256(FAKE_KEY_A.encode()).hexdigest(), r.stdout)
        self.assertNotIn(FAKE_KEY_A, r.stdout)
        self.assertNotIn(FAKE_KEY_A, r.stderr)

    def test_exec_with_key_inline_passthrough_no_env(self):
        # 内联（standalone/存量）形态：透明直通，不注 env
        (self.plain_root / "ux-judge" / "config.yaml").write_text(
            "execute_model:\n  name: m1\n  base_url: https://gw.example.test/v1\n"
            "  api_key: %s\n" % FAKE_KEY_A, encoding="utf-8")
        r = self._run(self.plain_root, "--exec-with-key", "--", sys.executable, "-c", self.PROBE)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("MISSING", r.stdout)

    def test_exec_with_key_propagates_rc(self):
        (self.plain_root / "ux-judge" / "config.yaml").write_text(
            "execute_model:\n  name: m1\n  base_url: https://gw.example.test/v1\n"
            "  api_key: %s\n" % FAKE_KEY_A, encoding="utf-8")
        r = self._run(self.plain_root, "--exec-with-key", "--",
                      sys.executable, "-c", "raise SystemExit(7)")
        self.assertEqual(r.returncode, 7)

    def test_exec_with_key_rotation_absorbed(self):
        # key 轮转：换 auth.json 后下一次包装判定读到新 key——无需重组装（治「HTTP 失败才暴露」痛点）
        root = self._deploy(self.tmp / "rot" / "opencode-bundle" / "vscode" / "ha")
        self.assertEqual(self._run(root, "--host", "vscode", "--write").returncode, 0)
        r1 = self._run(root, "--exec-with-key", "--", sys.executable, "-c", self.PROBE)
        self.assertIn(hashlib.sha256(FAKE_KEY_A.encode()).hexdigest(), r1.stdout)
        auth_path = self.home / ".harmonybot" / "opencode" / "vscode" / "data" / "opencode" / "auth.json"
        auth = json.loads(auth_path.read_text(encoding="utf-8"))
        auth["custom_ddd"]["key"] = FAKE_KEY_B
        auth_path.write_text(json.dumps(auth, indent=1), encoding="utf-8")
        r2 = self._run(root, "--exec-with-key", "--", sys.executable, "-c", self.PROBE)
        self.assertIn(hashlib.sha256(FAKE_KEY_B.encode()).hexdigest(), r2.stdout)
        self.assertNotIn(hashlib.sha256(FAKE_KEY_A.encode()).hexdigest(), r2.stdout)

    def test_exec_with_key_provider_id_rotation_immunity(self):
        # provider id 轮转：宿主重组 provider id 后，name+base_url 匹配照常解析（id 只是 opencode 内部标识）
        root = self._deploy(self.tmp / "pid" / "opencode-bundle" / "vscode" / "hb")
        self.assertEqual(self._run(root, "--host", "vscode", "--write").returncode, 0)
        cfg_path = self.home / ".harmonybot" / "opencode" / "vscode" / "config" / "opencode.json"
        cfg = json.loads(cfg_path.read_text(encoding="utf-8"))
        cfg["provider"]["custom_rotated"] = cfg["provider"].pop("custom_ddd")
        cfg["model"] = "custom_rotated/qwen3.8-max"
        cfg_path.write_text(json.dumps(cfg, indent=1), encoding="utf-8")
        auth_path = self.home / ".harmonybot" / "opencode" / "vscode" / "data" / "opencode" / "auth.json"
        auth = json.loads(auth_path.read_text(encoding="utf-8"))
        auth["custom_rotated"] = auth.pop("custom_ddd")
        auth_path.write_text(json.dumps(auth, indent=1), encoding="utf-8")
        r = self._run(root, "--exec-with-key", "--", sys.executable, "-c", self.PROBE)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("PRESENT", r.stdout)
        self.assertIn(hashlib.sha256(FAKE_KEY_A.encode()).hexdigest(), r.stdout)

    def test_exec_with_key_missing_config(self):
        r = self._run(self.plain_root, "--exec-with-key", "--",
                      sys.executable, "-c", "print('x')")
        self.assertEqual(r.returncode, 3, r.stderr)

    def test_exec_with_key_command_not_runnable(self):
        # 包装命令不可启动（解释器 typo 等）→ 清洁报错 rc 127，无 Traceback
        (self.plain_root / "ux-judge" / "config.yaml").write_text(
            "execute_model:\n  name: m1\n  base_url: https://gw.example.test/v1\n"
            "  api_key: %s\n" % FAKE_KEY_A, encoding="utf-8")
        r = self._run(self.plain_root, "--exec-with-key", "--",
                      "definitely-not-a-command-xyz", "--flag")
        self.assertEqual(r.returncode, 127, r.stderr)
        self.assertIn("failed to start", r.stderr)
        self.assertNotIn("Traceback", r.stderr)


if __name__ == "__main__":
    unittest.main()
