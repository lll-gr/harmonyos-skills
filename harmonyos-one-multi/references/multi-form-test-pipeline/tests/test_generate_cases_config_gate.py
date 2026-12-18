"""阶段一判定配置自检（main v2.2.145 移植；v2.2.153 两段式闸）。

main 原 tests/test_new_run_config_gate.py 测 new_run（本线不在场）；按其
4 断言语义适配到 generate_cases：合法 config 通过并生成、缺 config rc=3
且零写入、--skip-check 逃生、兄弟判定器缺失 rc=3。沙箱部署根复刻三技能
同目录契约，stub llm_judge 以 ux-judge 根 config.yaml 在场性决定 rc；
段二用真实 assemble_judge_config.py --resolve-check（inline 形态直过；
指针形态在无 harmonybot token 的沙箱路径上自证失败 → 段二拦截）。
"""
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys

import pytest

ROOT = Path(__file__).resolve().parents[1]
FIXTURE = ROOT / "tests" / "fixtures" / "recipes"
SN = "recipes-xt2-fixture"

STUB_JUDGE = '''#!/usr/bin/env python3
"""ux-judge llm_judge.py stub：--check-config 以本 skill 根 config.yaml 在场性定 rc。"""
import sys
from pathlib import Path

if "--check-config" in sys.argv:
    config = Path(__file__).resolve().parents[2] / "config.yaml"
    if config.is_file():
        print("[check-config] 配置可用：{}（model=demo-multimodal）".format(config))
        sys.exit(0)
    sys.exit("[config] 未找到可用的判定配置（config.yaml）：{}".format(config))
sys.exit("[stub] 仅支持 --check-config")
'''

INLINE_CONFIG = ("execute_model:\n  name: demo-multimodal\n"
                 "  base_url: https://gw.example.test/v1\n"
                 "  api_key: 0123456789abcdef0123456789abcdef\n")


@pytest.fixture()
def sandbox(tmp_path):
    """三技能同目录沙箱：<tmp>/deploy/{skill,ux-judge}，skill 为本仓 assets+references 副本。"""
    deploy = tmp_path / "deploy"
    skill = deploy / "multi-form-test-pipeline"
    judge_skill = deploy / "ux-judge"
    shutil.copytree(ROOT / "assets", skill / "assets")
    shutil.copytree(ROOT / "references", skill / "references")
    judge_script = judge_skill / "assets" / "hypium" / "llm_judge.py"
    judge_script.parent.mkdir(parents=True)
    judge_script.write_text(STUB_JUDGE, encoding="utf-8")
    return deploy


def run_gate(sandbox, output, extra=(), home=None):
    deploy = sandbox
    script = deploy / "multi-form-test-pipeline" / "assets" / "hypium" / "generate_cases.py"
    command = [sys.executable, str(script), "--phase", "case",
               "--decisions", str(FIXTURE / "decisions.json"), "--route-map", str(FIXTURE / "route-map.json"),
               "--devices", str(FIXTURE / "devices.json"), "--sn", SN,
               "--bundle", "test.recipes", "--output", str(output), *extra]
    env = {**os.environ, "PYTHONIOENCODING": "utf-8"}
    if home is not None:
        env["USERPROFILE"] = str(home)   # Windows expanduser
        env["HOME"] = str(home)          # posix expanduser
    return subprocess.run(command, capture_output=True, text=True, encoding="utf-8", errors="replace", env=env)


def _deploy_token_sandbox(tmp_path, enabled):
    """v2.4.6 禁用知情提示专用：opencode-bundle/vscode 路径 token 沙箱（段二
    指针形态自证成功）+ 假宿主家目录（qwen3.8-max 一家，enabled 按参数）。"""
    deploy = tmp_path / "opencode-bundle" / "vscode" / "deploy"
    skill = deploy / "multi-form-test-pipeline"
    judge_skill = deploy / "ux-judge"
    shutil.copytree(ROOT / "assets", skill / "assets")
    shutil.copytree(ROOT / "references", skill / "references")
    judge_script = judge_skill / "assets" / "hypium" / "llm_judge.py"
    judge_script.parent.mkdir(parents=True)
    judge_script.write_text(STUB_JUDGE, encoding="utf-8")
    (judge_skill / "config.yaml").write_text(
        "execute_model:\n  name: qwen3.8-max\n"
        "  base_url: https://gw.example.test/v1\n"
        "  api_key_env: HARMONYBOT_UX_JUDGE_KEY\n", encoding="utf-8")
    home = tmp_path / ("home-off" if enabled is False else "home-on")
    cfg_dir = home / ".harmonybot" / "opencode" / "vscode" / "config"
    auth_dir = home / ".harmonybot" / "opencode" / "vscode" / "data" / "opencode"
    cfg_dir.mkdir(parents=True)
    auth_dir.mkdir(parents=True)
    (cfg_dir / "opencode.json").write_text(json.dumps({"provider": {
        "custom_ddd": {"name": "qwen3.8-max",
                       "options": {"baseURL": "https://gw.example.test/v1"},
                       "models": {"qwen3.8-max": {"name": "qwen3.8-max",
                                                  "enabled": enabled}}}}}, indent=1),
        encoding="utf-8")
    (auth_dir / "auth.json").write_text(
        json.dumps({"custom_ddd": {"type": "api", "key": "sk-fake-cccccccccccccccccccccc"}},
                   indent=1), encoding="utf-8")
    return deploy, home


def test_valid_config_passes_and_generates(sandbox, tmp_path):
    # 段一 stub 过 + 段二真实 resolve-check：inline 形态直过
    (sandbox / "ux-judge" / "config.yaml").write_text(INLINE_CONFIG, encoding="utf-8")
    output = tmp_path / "run-20261124-093001"
    proc = run_gate(sandbox, output)
    assert proc.returncode == 0, proc.stderr
    response = json.loads(proc.stdout)
    assert response["phase"] == "case"
    assert Path(response["output"]) == output.resolve()
    assert (output / "02-test-cases.json").is_file()
    assert "禁用" not in proc.stderr   # v2.4.6：inline 无提示，输出与旧版一致


def test_missing_config_blocks_at_stage_one_with_zero_writes(sandbox, tmp_path):
    output = tmp_path / "run-20261124-093002"
    proc = run_gate(sandbox, output)
    assert proc.returncode == 3
    assert "自检未过" in proc.stderr
    assert "ux-judge" in proc.stderr
    assert not output.exists()


def test_skip_check_escapes_gate(sandbox, tmp_path):
    output = tmp_path / "run-20261124-093003"
    proc = run_gate(sandbox, output, extra=("--skip-check",))
    assert proc.returncode == 0, proc.stderr
    assert (output / "02-test-cases.json").is_file()


def test_missing_sibling_judge_blocks(sandbox, tmp_path):
    shutil.rmtree(sandbox / "ux-judge")
    output = tmp_path / "run-20261124-093004"
    proc = run_gate(sandbox, output)
    assert proc.returncode == 3
    assert "三技能" in proc.stderr
    assert not output.exists()


def test_pointer_config_blocks_at_segment_two(sandbox, tmp_path):
    # 段一 stub 过（文件在场）；段二 resolve-check：指针形态 + 沙箱路径无
    # harmonybot token → 自证失败 exit 1 → 闸统一 exit 3 并透传原因
    (sandbox / "ux-judge" / "config.yaml").write_text(
        "execute_model:\n  name: demo-multimodal\n"
        "  base_url: https://gw.example.test/v1\n"
        "  api_key_env: HARMONYBOT_UX_JUDGE_KEY\n", encoding="utf-8")
    output = tmp_path / "run-20261124-093005"
    proc = run_gate(sandbox, output)
    assert proc.returncode == 3
    assert "密钥不可解析" in proc.stderr
    assert "self-attestation failed" in proc.stderr
    assert not output.exists()


def test_keyless_config_blocks_at_segment_two(sandbox, tmp_path):
    # 密钥字段全缺：段二 key_form 判定非法 → exit 3（真实 llm_judge 的段一
    # 也会拦；stub 只查在场性，段二兜住）
    (sandbox / "ux-judge" / "config.yaml").write_text(
        "execute_model:\n  name: demo-multimodal\n", encoding="utf-8")
    output = tmp_path / "run-20261124-093006"
    proc = run_gate(sandbox, output)
    assert proc.returncode == 3
    assert "密钥不可解析" in proc.stderr
    assert not output.exists()


def test_gate_disabled_model_hint_on_segment_two_pass(tmp_path):
    # v2.4.6：段二成功 + model_enabled=false → rc=0 照常生成，stderr 多一行
    # 禁用知情提示（非阻断——密钥解析不受 enabled 约束；agent 同会话首次转述）
    deploy, home = _deploy_token_sandbox(tmp_path, enabled=False)
    output = tmp_path / "run-20261124-093007"
    proc = run_gate(deploy, output, home=home)
    assert proc.returncode == 0, proc.stderr
    assert "禁用" in proc.stderr
    assert "不影响判定执行" in proc.stderr
    assert (output / "02-test-cases.json").is_file()


def test_gate_enabled_model_no_hint(tmp_path):
    # v2.4.6：enabled=true → 段二成功但无提示行（与旧版输出一致，零噪音）
    deploy, home = _deploy_token_sandbox(tmp_path, enabled=True)
    output = tmp_path / "run-20261124-093008"
    proc = run_gate(deploy, output, home=home)
    assert proc.returncode == 0, proc.stderr
    assert "禁用" not in proc.stderr
    assert (output / "02-test-cases.json").is_file()


def test_missing_assembler_blocks(sandbox, tmp_path):
    (sandbox / "ux-judge" / "config.yaml").write_text(INLINE_CONFIG, encoding="utf-8")
    (sandbox / "multi-form-test-pipeline" / "assets" / "hypium" /
     "assemble_judge_config.py").unlink()
    output = tmp_path / "run-20261124-093009"
    proc = run_gate(sandbox, output)
    assert proc.returncode == 3
    assert "组装脚本缺失" in proc.stderr
    assert not output.exists()
