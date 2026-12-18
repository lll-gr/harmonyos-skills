import importlib.util
import json
import tempfile
import threading
import time
import unittest
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("concurrency_judge", ROOT / "assets/hypium/llm_judge.py")
m = importlib.util.module_from_spec(spec)
spec.loader.exec_module(m)


class ConcurrencyTests(unittest.TestCase):
    def make_case(self, root, name, count=1):
        p = root / name
        p.mkdir()
        (p / "shot.png").write_bytes(b"evidence")
        (p / "case.json").write_text(json.dumps({"caseId": name,
            "evidence_schema": "ux-judge.evidence/v1",
            "capturePoints": [{"id": "view", "description": "current page"}],
            "detectionItems": [{"itemId": "CUSTOM-" + str(i), "prompt": "Check layout",
                "evidence": {"observations": ["view"]}} for i in range(count)]}), encoding="utf-8")
        (p / "captures.json").write_text(json.dumps([{"capture_id": "view", "screenshot": "shot.png"}]), encoding="utf-8")
        return p

    def exercise(self, counts, concurrency, fail_case=None):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            paths = [self.make_case(root, str(i + 1), count) for i, count in enumerate(counts)]
            judge = m.LLMJudge({"name": "test", "base_url": "http://unused", "api_key": "fake"})
            lock = threading.Lock()
            active = peak = 0
            calls = []

            def post(session, url, **kwargs):
                nonlocal active, peak
                name = kwargs["json"]["messages"][0]["content"]
                with lock:
                    active += 1
                    peak = max(peak, active)
                    calls.append(name)
                try:
                    time.sleep(0.025)
                    n = int(name)
                    data = {"usage": {"prompt_tokens": n * 10, "completion_tokens": n,
                                     "total_tokens": n * 11},
                            "choices": [{"message": {"content": "ok"}}]}
                    class Response:
                        status_code = 200
                        def json(self): return data
                    return Response()
                finally:
                    with lock: active -= 1

            def item(child, case_dir, definition, captures, **kwargs):
                name = Path(case_dir).name
                child.chat([{"role": "user", "content": name}])
                if name == fail_case:
                    raise RuntimeError("injected item failure")
                return {"item_id": definition["id"], "verdict": "pass", "reason": "ok"}

            with patch.object(m.requests.Session, "post", post), patch.object(m, "judge_item", item), patch.object(m, "needs_rejudge", return_value=False):
                results, errors = m.judge_cases(paths, judge, concurrency=concurrency, resume=False, det_skip=False)
            self.assertFalse(errors)
            self.assertLessEqual(peak, concurrency)
            for i, path in enumerate(paths):
                result = json.loads((path / "result.json").read_text(encoding="utf-8"))
                self.assertEqual(result["case_id"], path.name)
                self.assertEqual(result["tokens"]["total_tokens"], (i + 1) * 11 * counts[i])
                self.assertEqual(len(list((path / "judgments").glob("*.json"))), counts[i])
                self.assertEqual(result["total"], counts[i])
                if path.name == fail_case:
                    self.assertEqual(result["interrupted"], counts[i])
                else:
                    self.assertTrue(result["success"])
            return peak

    def test_three_single_item_cases_share_three_request_slots(self):
        self.assertEqual(self.exercise([1, 1, 1], 3), 3)

    def test_mixed_cases_never_multiply_request_limit(self):
        self.assertEqual(self.exercise([4, 2, 3], 2), 2)

    def test_one_means_serial(self):
        self.assertEqual(self.exercise([2, 1, 2], 1), 1)

    def test_item_failure_does_not_stop_other_cases_or_lose_usage(self):
        self.exercise([1, 2, 1], 3, fail_case="2")

    def test_invalid_case_is_isolated_and_duplicates_rejected(self):
        with tempfile.TemporaryDirectory() as temp:
            p = self.make_case(Path(temp), "valid")
            judge = m.LLMJudge({"name": "test", "base_url": "http://unused", "api_key": "fake"})
            with self.assertRaises(ValueError):
                m.judge_cases([p, p], judge)
            with self.assertRaises(ValueError):
                m.judge_cases([p], judge, concurrency=0)
            with patch.object(m, "judge_case", side_effect=lambda path, *a, **k: {} if path == str(p) else (_ for _ in ()).throw(ValueError("bad evidence"))):
                results, errors = m.judge_cases([p, Path(temp) / "invalid"], judge)
            self.assertEqual(len(results), 1)
            self.assertEqual(len(errors), 1)

    def test_cli_selected_cases_real_http_and_resume(self):
        import subprocess
        import sys
        from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
        from PIL import Image
        active = peak = calls = 0
        lock = threading.Lock()

        class Handler(BaseHTTPRequestHandler):
            def log_message(self, *args): pass
            def do_POST(self):
                nonlocal active, peak, calls
                self.rfile.read(int(self.headers["Content-Length"]))
                with lock:
                    active += 1
                    calls += 1
                    peak = max(peak, active)
                try:
                    time.sleep(0.08)
                    answer = {"verdict": "pass", "reason": "Image 1 shows 2 columns without overlap",
                              "checks": [{"intent": "layout", "verdict": "pass", "evidence": "image 1"}], "issues": []}
                    body = json.dumps({"choices": [{"message": {"content": json.dumps(answer)}}],
                        "usage": {"prompt_tokens": 10, "completion_tokens": 2, "total_tokens": 12}}).encode()
                    self.send_response(200)
                    self.send_header("Content-Length", str(len(body)))
                    self.end_headers()
                    self.wfile.write(body)
                finally:
                    with lock: active -= 1

        server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
        thread = threading.Thread(target=server.serve_forever, daemon=True)
        thread.start()
        try:
            with tempfile.TemporaryDirectory() as temp:
                root = Path(temp)
                (root / "cases").mkdir()
                for name in ["A", "B", "untouched"]:
                    case = self.make_case(root / "cases", name)
                    Image.new("RGB", (30, 30), "white").save(case / "shot.png")
                (root / "config.yaml").write_text("execute_model:\n  name: local-model\n  base_url: http://127.0.0.1:" + str(server.server_port) + "/v1\n  api_key: 0123456789abcdef0123456789abcdef\n", encoding="utf-8")
                cmd = [sys.executable, "-X", "utf8", str(ROOT / "assets/hypium/llm_judge.py"),
                       "--run-dir", str(root), "--cases", "A", "B", "--concurrency", "2", "--no-refresh"]
                first = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", timeout=30)
                self.assertEqual(first.returncode, 0, first.stdout + first.stderr)
                self.assertEqual(peak, 2)
                self.assertFalse((root / "cases/untouched/result.json").exists())
                self.assertFalse((root / "03-ux-health-report.json").exists())
                for name in ["A", "B"]:
                    result = json.loads((root / "cases" / name / "result.json").read_text(encoding="utf-8"))
                    self.assertEqual(result["tokens"]["total_tokens"], 12)
                before = calls
                second = subprocess.run(cmd[:-1], capture_output=True, text=True, encoding="utf-8", timeout=30)
                self.assertEqual(second.returncode, 0, second.stdout + second.stderr)
                self.assertEqual(calls, before)
                self.assertTrue((root / "03-ux-health-report.json").exists())
        finally:
            server.shutdown()
            server.server_close()
            thread.join()
