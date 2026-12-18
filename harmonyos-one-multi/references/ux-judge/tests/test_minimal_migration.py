from __future__ import annotations
import json, os, pathlib, subprocess, sys
import tempfile
ROOT = pathlib.Path(__file__).resolve().parents[1]
SUBPROCESS_ENV = {**os.environ, "PYTHONIOENCODING": "utf-8"}
VALID_CONFIG = pathlib.Path(__file__).with_name("valid_config.yaml")

def test_runtime_files_present():
    expected = [ROOT / p for p in ["assets/hypium/llm_judge.py", "assets/hypium/ux_judge_prompts.json", "assets/agent_ux_health.md", "assets/hypium/test_llm_judge_parse.py", "config.example.yaml"]]
    assert all(p.is_file() for p in expected)

def test_prompt_library_shape():
    data = json.loads((ROOT / "assets/hypium/ux_judge_prompts.json").read_text(encoding="utf-8"))
    assert data["version"] == "2.2.23"
    assert [x["id"] for x in data["items"]] == [f"UX-H-{i:02d}" for i in range(1, 7)]
    ux_h02 = next(x for x in data["items"] if x["id"] == "UX-H-02")
    assert [r["role"] for r in ux_h02["evidenceRequirements"]] == ["before_scroll", "after_scroll"]

def test_system_prompt_documents_data_insufficiency_skip():
    # v2.2.8 规则 8 契约锚定：数据量不足 skip 四要素（标题/量化证据/双重职责/窄口防泛化）
    text = (ROOT / "assets/hypium/prompts/system.md").read_text(encoding="utf-8")
    assert "数据量不足 skip" in text
    assert "触发下限" in text
    assert "照常逐条判定" in text
    assert "禁止泛化" in text

def test_system_prompt_documents_adapt_scope_limit():
    # v2.2.9 规则 9 契约锚定：挂靠信号 / 意图口径 / 静默（2A）/ 双重职责收窄（1A）/ 不改判定规则
    text = (ROOT / "assets/hypium/prompts/system.md").read_text(encoding="utf-8")
    assert "adapt-" in text                    # 挂靠信号：item id 前缀
    assert "只检测修改内容" in text              # 条款标题
    assert "意图清单" in text                    # 意图口径：判定与上报范围
    assert "不在 reason 中作缺陷定性" in text     # 2A：静默口径
    assert "限定在修改内容区域内执行" in text      # 1A：规则 5 收窄
    assert "不改变判定规则" in text              # 只限上报范围，防借范围条款虚 skip
    assert "skip 意图不产生 issue" in text       # issues 与 fail 意图一一对应


def test_system_prompt_documents_column_determinability():
    # v2.2.9 规则 7/8 补丁锚定：列数由横向分布确定 + 铺满整行不适用数据量 skip（防漏报）
    text = (ROOT / "assets/hypium/prompts/system.md").read_text(encoding="utf-8")
    assert "栅格列数由条目横向分布确定" in text    # 规则 7：垂直可见性不构成 skip 理由
    assert "条目已铺满容器整行" in text           # 规则 8：布局完整呈现照常 fail


def test_system_prompt_documents_data_insufficiency_attribution():
    # v2.2.11 规则 8 契约锚定：结构化窄口 + 归因方向裁决 + 反容量推理 + 存疑收窄
    text = (ROOT / "assets/hypium/prompts/system.md").read_text(encoding="utf-8")
    assert "瀑布流" in text                     # 窄口结构词：不止业务枚举（2.15 出生案例）
    assert "FlowItem" in text                   # 瀑布流条目节点可数
    assert "示例非穷举" in text                  # 业务词降为示例，压制「禁止泛化」误伤
    assert "归因一律为数据量不足" in text          # 归因方向：低计数+未铺满 ⇒ 强制 skip
    assert "未渲染条目" in text                   # 封「懒加载失效」改判 fail 出口
    assert "容量推理" in text                     # 反容量：容器可容纳 N 列不是缺陷证据
    assert "无法确认条目数" in text                # 存疑收窄：仅数不出条目才照常判
    assert "归因存疑" not in text                 # 旧存疑逃生口已拆除（低计数场景不得借存疑 fail）


def test_system_prompt_documents_floating_bar_semantics():
    # v2.2.9 规则 2 补丁锚定：悬浮栏衔接语义（可滚动查看的截断不是遮挡缺陷）
    text = (ROOT / "assets/hypium/prompts/system.md").read_text(encoding="utf-8")
    assert "悬浮栏衔接语义" in text
    assert "属正常滚动布局" in text
    assert "不得作为 issue 上报" in text

def test_parser_regression():
    result = subprocess.run([sys.executable, str(ROOT / "assets/hypium/test_llm_judge_parse.py")],
                            capture_output=True, text=True, encoding="utf-8", env=SUBPROCESS_ENV)
    assert result.returncode == 0, result.stdout + result.stderr


def test_case_dir_missing_renders_clean_error():
    with tempfile.TemporaryDirectory() as tmp:
        missing = pathlib.Path(tmp) / "missing-case"
        result = subprocess.run(
            [sys.executable, str(ROOT / "assets/hypium/llm_judge.py"),
             "--case-dir", str(missing), "--config", str(VALID_CONFIG)],
            capture_output=True, text=True, encoding="utf-8", env=SUBPROCESS_ENV)
        assert result.returncode != 0
        assert str(missing) in result.stderr
        assert "--case-dir" in result.stderr
        assert "Traceback" not in result.stderr


def test_run_dir_missing_cases_renders_clean_error():
    with tempfile.TemporaryDirectory() as tmp:
        run = pathlib.Path(tmp) / "run"
        result = subprocess.run(
            [sys.executable, str(ROOT / "assets/hypium/llm_judge.py"),
             "--run-dir", str(run), "--config", str(VALID_CONFIG)],
            capture_output=True, text=True, encoding="utf-8", env=SUBPROCESS_ENV)
        assert result.returncode != 0
        assert str(run / "cases") in result.stderr
        assert "--run-dir" in result.stderr
        assert "Traceback" not in result.stderr


def test_example_config_placeholder_is_rejected():
    result = subprocess.run(
        [sys.executable, str(ROOT / "assets/hypium/llm_judge.py"),
         "--check-config", "--config", str(ROOT / "config.example.yaml")],
        capture_output=True, text=True, encoding="utf-8", env=SUBPROCESS_ENV)
    assert result.returncode != 0
    assert "api_key" in result.stderr
    assert "空或占位" in result.stderr


def test_case_and_run_dir_are_mutually_exclusive():
    result = subprocess.run(
        [sys.executable, str(ROOT / "assets/hypium/llm_judge.py"),
         "--case-dir", "one", "--run-dir", "two"],
        capture_output=True, text=True, encoding="utf-8", env=SUBPROCESS_ENV)
    assert result.returncode == 2
    assert "not allowed with argument" in result.stderr


def test_items_trims_and_rejects_no_match():
    with tempfile.TemporaryDirectory() as tmp:
        case = pathlib.Path(tmp) / "case"
        case.mkdir()
        (case / "captures.json").write_text(
            json.dumps([{
                "captureId": "initial", "scenario": "initial", "name": "initial",
                "screenshot": "initial.png", "layout_tree": "initial.json",
                "device_state": {"display_width": 1000, "display_height": 2000,
                                 "orientation": "portrait"}
            }], ensure_ascii=False), encoding="utf-8")
        (case / "case.json").write_text(json.dumps({"evidence_schema": "ux-judge.evidence/v1", "capturePoints": [{"id": "initial", "description": "top"}], "detectionItems": [{"itemId": "UX-H-01", "evidence": {"page_top": ["initial"]}}]}), encoding="utf-8")
        captures = json.loads((case / "captures.json").read_text(encoding="utf-8"))
        captures[0]["capture_id"] = "initial"
        (case / "captures.json").write_text(json.dumps(captures), encoding="utf-8")
        (case / "initial.png").write_bytes(b"png")
        (case / "initial.json").write_text("{}", encoding="utf-8")
        result = subprocess.run(
            [sys.executable, str(ROOT / "assets/hypium/llm_judge.py"),
             "--case-dir", str(case), "--config", str(VALID_CONFIG),
             "--items", " NOPE "],
            capture_output=True, text=True, encoding="utf-8", env=SUBPROCESS_ENV)
        assert result.returncode != 0
        assert "--items" in result.stderr
        assert "NOPE" in result.stderr
        assert "Traceback" not in result.stderr


def test_refresh_only_does_not_require_config():
    with tempfile.TemporaryDirectory() as tmp:
        run = pathlib.Path(tmp) / "run"
        case = run / "cases" / "case"
        case.mkdir(parents=True)
        result = {"case_dir": str(case), "execution_status": "executed", "total": 2,
                  "passed": 1, "failed": 0, "skipped": 1, "blocked": 0, "success": True,
                  "results": [{"model": "test-model"}]}
        (case / "result.json").write_text(json.dumps(result), encoding="utf-8")
        proc = subprocess.run([sys.executable, str(ROOT / "assets/hypium/llm_judge.py"),
                               "--run-dir", str(run), "--refresh-only"],
                              capture_output=True, text=True, encoding="utf-8",
                              env=SUBPROCESS_ENV, cwd=tmp)
        assert proc.returncode == 0, proc.stdout + proc.stderr
        report = json.loads((run / "03-ux-health-report.json").read_text(encoding="utf-8"))
        assert report["model"] == "test-model"
        assert report["skipped_items"] == 1
        assert report["pass_rate"] == 100.0


def test_baseline_relative_path_resolves_from_case_dir():
    from importlib.util import spec_from_file_location, module_from_spec
    path = ROOT / "assets/hypium/llm_judge.py"
    spec = spec_from_file_location("llm_judge_for_test", path)
    module = module_from_spec(spec)
    spec.loader.exec_module(module)
    with tempfile.TemporaryDirectory() as tmp:
        case = pathlib.Path(tmp) / "case"
        case.mkdir()
        (case / "baseline.png").write_bytes(b"png")
        resolved = module.resolve_baseline({"baseline_image": "baseline.png"},
                                           "portrait", str(case))
        assert resolved == {"path": str(case / "baseline.png"), "desc": "baseline.png"}


def test_explicit_zero_timeout_is_preserved():
    from importlib.util import spec_from_file_location, module_from_spec
    path = ROOT / "assets/hypium/llm_judge.py"
    spec = spec_from_file_location("llm_judge_zero_timeout", path)
    module = module_from_spec(spec)
    spec.loader.exec_module(module)
    judge = module.LLMJudge({"name": "test", "base_url": "http://localhost",
                             "api_key": "test"}, timeout=0, timeout_base=None)
    assert judge.timeout_for(2) == 0


def test_judge_item_writes_non_overwriting_request_evidence():
    from importlib.util import spec_from_file_location, module_from_spec
    path = ROOT / "assets/hypium/llm_judge.py"
    spec = spec_from_file_location("llm_judge_request_evidence", path)
    module = module_from_spec(spec)
    spec.loader.exec_module(module)
    with tempfile.TemporaryDirectory() as tmp:
        case = pathlib.Path(tmp) / "case"
        case.mkdir()
        capture = {"captureId": "initial", "scenario": "initial", "name": "initial",
                   "tag": "initial", "screenshot": "initial.png",
                   "layout_tree": "initial.json",
                   "device_state": {"display_width": 600, "display_height": 1200,
                                    "orientation": "portrait", "density": 320}}
        from PIL import Image
        Image.new("RGB", (4, 3), "red").save(case / "initial.png", format="PNG")
        (case / "initial.json").write_text(json.dumps({
            "attributes": {"type": "Column", "visible": True, "bounds": "[0,0][4,3]"},
            "children": [{"attributes": {"type": "Text", "text": "hello",
                                         "visible": True}}]
        }, ensure_ascii=False), encoding="utf-8")
        judge = module.LLMJudge({"name": "test-model", "base_url": "http://localhost",
                                 "api_key": "secret"}, timeout=17,
                                timeout_base=None)
        item = {"id": "UX-REQUEST", "name": "request evidence", "prompt": "check",
                "_explicit_captures": [capture]}

        second = dict(capture, capture_id="after", name="after", layout_tree="after.json")
        (case / "after.json").write_text('{"attributes":{"type":"Text","text":"after content"}}', encoding="utf-8")
        item["_explicit_captures"].append(second)

        def fail_chat(*args, **kwargs):
            raise RuntimeError("offline expected failure")

        judge.chat = fail_chat
        try:
            module.judge_item(judge, str(case), item, [capture])
        except RuntimeError:
            pass
        else:
            raise AssertionError("expected offline chat failure")

        primary = json.loads((case / "requests" / "UX-REQUEST.json").read_text(encoding="utf-8"))
        assert primary["item_id"] == "UX-REQUEST"
        assert primary["item_name"] == "request evidence"
        assert primary["model"] == "test-model"
        assert primary["system_prompt"] == module.SYSTEM_PROMPT
        assert primary["user_text"].startswith("【检测项】request evidence（UX-REQUEST）")
        assert len(primary["images"]) == 2
        layouts = "\n".join(primary["layout_tree_text_parts"])
        assert "hello" in layouts
        assert "after content" in layouts
        assert "capture_id=after" in layouts
        primary_raw = (case / "requests" / "UX-REQUEST.json").read_text(encoding="utf-8")
        assert "secret" not in primary_raw
        assert "base_url" not in primary_raw
        assert "Authorization" not in primary_raw
        assert "base64" not in primary_raw

        def succeed_chat(*args, **kwargs):
            return json.dumps({"verdict": "pass", "reason": "width 4px",
                               "checks": [{"intent": "x", "verdict": "pass",
                                           "evidence": "4px"}]}), {}, []

        judge.chat = succeed_chat
        try:
            module.judge_item(judge, str(case), item, [capture],
                              rejudge_directive="REJUDGE", rejudge=True)
        except Exception:
            pass
        rejudge_path = case / "requests" / "UX-REQUEST-rejudge.json"
        assert rejudge_path.is_file()
        rejudged = json.loads(rejudge_path.read_text(encoding="utf-8"))
        assert rejudged["rejudge"] is True
        assert "REJUDGE" in rejudged["user_text"]
        assert (case / "requests" / "UX-REQUEST.json").read_text(encoding="utf-8") == primary_raw


def test_judge_item_writes_non_overwriting_response_evidence():
    from importlib.util import spec_from_file_location, module_from_spec
    path = ROOT / "assets/hypium/llm_judge.py"
    spec = spec_from_file_location("llm_judge_response_evidence", path)
    module = module_from_spec(spec)
    spec.loader.exec_module(module)
    with tempfile.TemporaryDirectory() as tmp:
        case = pathlib.Path(tmp) / "case"
        case.mkdir()
        capture = {"captureId": "initial", "scenario": "initial", "name": "initial",
                   "tag": "initial", "screenshot": "initial.png",
                   "layout_tree": "initial.json",
                   "device_state": {"display_width": 600, "display_height": 1200,
                                    "orientation": "portrait", "density": 320}}
        from PIL import Image
        Image.new("RGB", (4, 3), "red").save(case / "initial.png", format="PNG")
        (case / "initial.json").write_text(json.dumps({
            "attributes": {"type": "Column", "visible": True, "bounds": "[0,0][4,3]"},
            "children": [{"attributes": {"type": "Text", "text": "hello",
                                         "visible": True}}]
        }, ensure_ascii=False), encoding="utf-8")
        judge = module.LLMJudge({"name": "test-model", "base_url": "http://localhost",
                                 "api_key": "secret"}, timeout=17,
                                timeout_base=None)
        item = {"id": "UX-RESPONSE", "name": "response evidence", "prompt": "check",
                "_explicit_captures": [capture]}
        raw_content = json.dumps({"verdict": "pass", "reason": "width 4px",
                                  "checks": [{"intent": "x", "verdict": "pass",
                                              "evidence": "4px"}]},
                                 ensure_ascii=False)

        def succeed_chat(*args, **kwargs):
            return raw_content, {"prompt_tokens": 11, "completion_tokens": 7,
                                 "total_tokens": 18}, []

        judge.chat = succeed_chat
        module.judge_item(judge, str(case), item, [capture])
        primary_path = case / "responses" / "UX-RESPONSE.json"
        primary = json.loads(primary_path.read_text(encoding="utf-8"))
        assert primary == {
            "item_id": "UX-RESPONSE",
            "item_name": "response evidence",
            "model": "test-model",
            "rejudge": False,
            "request_evidence": "requests/UX-RESPONSE.json",
            "raw_content": raw_content,
            "parsed_answer": {"verdict": "pass", "reason": "width 4px",
                              "checks": [{"intent": "x", "verdict": "pass",
                                          "evidence": "4px"}]},
            "usage": {"prompt_tokens": 11, "completion_tokens": 7,
                      "total_tokens": 18},
        }
        primary_raw = primary_path.read_text(encoding="utf-8")
        assert "secret" not in primary_raw
        assert "base_url" not in primary_raw
        assert "Authorization" not in primary_raw

        judge.chat = succeed_chat
        module.judge_item(judge, str(case), item, [capture],
                          rejudge_directive="REJUDGE", rejudge=True)
        rejudge_path = case / "responses" / "UX-RESPONSE-rejudge.json"
        rejudged = json.loads(rejudge_path.read_text(encoding="utf-8"))
        assert rejudged["rejudge"] is True
        assert rejudged["request_evidence"] == "requests/UX-RESPONSE-rejudge.json"
        assert rejudged["raw_content"] == raw_content
        assert rejudged["parsed_answer"]["verdict"] == "pass"
        assert primary_path.read_text(encoding="utf-8") == primary_raw


def test_judge_item_writes_response_evidence_on_parse_failure():
    from importlib.util import spec_from_file_location, module_from_spec
    path = ROOT / "assets/hypium/llm_judge.py"
    spec = spec_from_file_location("llm_judge_response_parse_error", path)
    module = module_from_spec(spec)
    spec.loader.exec_module(module)
    with tempfile.TemporaryDirectory() as tmp:
        case = pathlib.Path(tmp) / "case"
        case.mkdir()
        capture = {"captureId": "initial", "scenario": "initial", "name": "initial",
                   "tag": "initial", "screenshot": "initial.png",
                   "layout_tree": "initial.json",
                   "device_state": {"display_width": 600, "display_height": 1200,
                                    "orientation": "portrait", "density": 320}}
        from PIL import Image
        Image.new("RGB", (4, 3), "red").save(case / "initial.png", format="PNG")
        (case / "initial.json").write_text(json.dumps({
            "attributes": {"type": "Column", "visible": True, "bounds": "[0,0][4,3]"},
            "children": [{"attributes": {"type": "Text", "text": "hello",
                                         "visible": True}}]
        }, ensure_ascii=False), encoding="utf-8")
        judge = module.LLMJudge({"name": "test-model", "base_url": "http://localhost",
                                 "api_key": "secret"}, timeout=17, timeout_base=None)
        item = {"id": "UX-PARSE-ERROR", "name": "parse failure", "prompt": "check",
                "_explicit_captures": [capture]}
        raw_content = "not json"

        def succeed_chat(*args, **kwargs):
            return raw_content, {"prompt_tokens": 3, "completion_tokens": 2,
                                 "total_tokens": 5}, []

        judge.chat = succeed_chat
        try:
            module.judge_item(judge, str(case), item, [capture])
        except ValueError as e:
            parse_message = str(e)
        else:
            raise AssertionError("expected parse failure")
        evidence = json.loads(
            (case / "responses" / "UX-PARSE-ERROR.json").read_text(encoding="utf-8"))
        assert evidence["item_id"] == "UX-PARSE-ERROR"
        assert evidence["item_name"] == "parse failure"
        assert evidence["model"] == "test-model"
        assert evidence["rejudge"] is False
        assert evidence["request_evidence"] == "requests/UX-PARSE-ERROR.json"
        assert evidence["raw_content"] == "not json"
        assert evidence["parsed_answer"] is None
        assert evidence["usage"] == {"prompt_tokens": 3, "completion_tokens": 2,
                                     "total_tokens": 5}
        assert evidence["parse_error"]["type"] == "ValueError"
        assert evidence["parse_error"]["message"] == parse_message


# ---- v2.2.10 双形态（api_key 内联 / api_key_env 指针）----

POINTER_CONFIG_BODY = ("execute_model:\n  name: m1\n"
                       "  base_url: https://gw.example.test/v1\n"
                       "  api_key_env: HARMONYBOT_UX_JUDGE_KEY\n")


def _write_pointer_config(tmp):
    cfg = pathlib.Path(tmp) / "config.yaml"
    cfg.write_text(POINTER_CONFIG_BODY, encoding="utf-8")
    return cfg


def test_pointer_form_check_config_passes_without_env():
    # 指针形态纯格式校验：env 未设置也通过（可解析性归 assemble --resolve-check）
    with tempfile.TemporaryDirectory() as tmp:
        cfg = _write_pointer_config(tmp)
        env = {**os.environ, "PYTHONIOENCODING": "utf-8", "HARMONYBOT_UX_JUDGE_KEY": ""}
        result = subprocess.run(
            [sys.executable, str(ROOT / "assets/hypium/llm_judge.py"),
             "--check-config", "--config", str(cfg)],
            capture_output=True, text=True, encoding="utf-8", env=env)
        assert result.returncode == 0, result.stdout + result.stderr
        assert "平台指针" in result.stdout
        assert "env 未设置" in result.stdout


def test_pointer_form_direct_run_without_env_errors_cleanly():
    # 未经包装器直调 + env 缺失 → 清洁报错 + 包装命令指引，无 Traceback
    with tempfile.TemporaryDirectory() as tmp:
        cfg = _write_pointer_config(tmp)
        case = pathlib.Path(tmp) / "case"
        case.mkdir()
        env = {**os.environ, "PYTHONIOENCODING": "utf-8", "HARMONYBOT_UX_JUDGE_KEY": ""}
        result = subprocess.run(
            [sys.executable, str(ROOT / "assets/hypium/llm_judge.py"),
             "--case-dir", str(case), "--config", str(cfg)],
            capture_output=True, text=True, encoding="utf-8", env=env)
        assert result.returncode != 0
        assert "--exec-with-key" in result.stderr
        assert "HARMONYBOT_UX_JUDGE_KEY" in result.stderr
        assert "Traceback" not in result.stderr


def test_config_dual_key_ambiguity_rejected():
    # api_key 与 api_key_env 同时出现 = 歧义错
    with tempfile.TemporaryDirectory() as tmp:
        cfg = pathlib.Path(tmp) / "config.yaml"
        cfg.write_text("execute_model:\n  name: m1\n"
                       "  base_url: https://gw.example.test/v1\n"
                       "  api_key: 0123456789abcdef0123456789abcdef\n"
                       "  api_key_env: HARMONYBOT_UX_JUDGE_KEY\n", encoding="utf-8")
        result = subprocess.run(
            [sys.executable, str(ROOT / "assets/hypium/llm_judge.py"),
             "--check-config", "--config", str(cfg)],
            capture_output=True, text=True, encoding="utf-8", env=SUBPROCESS_ENV)
        assert result.returncode != 0
        assert "二选一" in result.stderr
        assert "api_key" in result.stderr
        assert "api_key_env" in result.stderr


def test_config_missing_both_key_forms_rejected():
    # 两个密钥字段都不出现 = 缺失错（指引两种形态）
    with tempfile.TemporaryDirectory() as tmp:
        cfg = pathlib.Path(tmp) / "config.yaml"
        cfg.write_text("execute_model:\n  name: m1\n"
                       "  base_url: https://gw.example.test/v1\n", encoding="utf-8")
        result = subprocess.run(
            [sys.executable, str(ROOT / "assets/hypium/llm_judge.py"),
             "--check-config", "--config", str(cfg)],
            capture_output=True, text=True, encoding="utf-8", env=SUBPROCESS_ENV)
        assert result.returncode != 0
        assert "api_key" in result.stderr
        assert "api_key_env" in result.stderr
        assert "缺失" in result.stderr


def test_pointer_env_name_format_validated():
    # 指针值须为合法环境变量名（占位/非法字符被拦）
    with tempfile.TemporaryDirectory() as tmp:
        for bad in ("your_api_key_env", "HARMONYBOT UX KEY", "1BAD"):
            cfg = pathlib.Path(tmp) / "config.yaml"
            cfg.write_text("execute_model:\n  name: m1\n"
                           "  base_url: https://gw.example.test/v1\n"
                           "  api_key_env: %s\n" % bad, encoding="utf-8")
            result = subprocess.run(
                [sys.executable, str(ROOT / "assets/hypium/llm_judge.py"),
                 "--check-config", "--config", str(cfg)],
                capture_output=True, text=True, encoding="utf-8", env=SUBPROCESS_ENV)
            assert result.returncode != 0, bad
            assert "api_key_env" in result.stderr


def test_pointer_env_resolves_in_load_model_config():
    # 单元级：env 已设置 → 解析出具体 key（下游 LLMJudge 无形态感知）；env 缺失 → ValueError 含包装器指引
    from importlib.util import spec_from_file_location, module_from_spec
    spec = spec_from_file_location("llm_judge_dual_form", ROOT / "assets/hypium/llm_judge.py")
    module = module_from_spec(spec)
    spec.loader.exec_module(module)
    with tempfile.TemporaryDirectory() as tmp:
        cfg = _write_pointer_config(tmp)
        saved = os.environ.get("HARMONYBOT_UX_JUDGE_KEY")
        try:
            os.environ["HARMONYBOT_UX_JUDGE_KEY"] = "sk-env-injected-key-000000000001"
            em = module.load_model_config(str(cfg))
            assert em["api_key"] == "sk-env-injected-key-000000000001"
            assert em["name"] == "m1"
            assert em["base_url"] == "https://gw.example.test/v1"
            del os.environ["HARMONYBOT_UX_JUDGE_KEY"]
            try:
                module.load_model_config(str(cfg))
                raise AssertionError("expected ValueError for missing env")
            except ValueError as e:
                assert "--exec-with-key" in str(e)
        finally:
            if saved is None:
                os.environ.pop("HARMONYBOT_UX_JUDGE_KEY", None)
            else:
                os.environ["HARMONYBOT_UX_JUDGE_KEY"] = saved


def test_check_config_never_prints_env_key_value():
    # 密钥纪律锚定：指针形态 env 已设置时，--check-config 只报变量名不报值
    with tempfile.TemporaryDirectory() as tmp:
        cfg = _write_pointer_config(tmp)
        env = {**os.environ, "PYTHONIOENCODING": "utf-8",
               "HARMONYBOT_UX_JUDGE_KEY": "sk-secret-value-never-print-0001"}
        result = subprocess.run(
            [sys.executable, str(ROOT / "assets/hypium/llm_judge.py"),
             "--check-config", "--config", str(cfg)],
            capture_output=True, text=True, encoding="utf-8", env=env)
        assert result.returncode == 0, result.stdout + result.stderr
        assert "sk-secret-value-never-print-0001" not in result.stdout
        assert "sk-secret-value-never-print-0001" not in result.stderr
        assert "env 已设置" in result.stdout


if __name__ == "__main__":
    if sys.stdout.encoding and sys.stdout.encoding.lower() not in ("utf-8", "utf8"):
        sys.stdout.reconfigure(encoding="utf-8")
    tests = [(name, fn) for name, fn in sorted(globals().items())
             if name.startswith("test_") and callable(fn)]
    for name, fn in tests:
        fn()
        print(f"[PASS] {name}")
    print(f"通过 {len(tests)}/{len(tests)}")
