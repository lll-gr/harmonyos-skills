"""冒烟共享资产：scripts 路径引导、报告模板、基础账本夹具。

run_evals.py 与 ux_smoke.py 共同引用；本模块最先导入以完成 sys.path 引导。
"""
from __future__ import annotations

from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

TEMPLATE = (ROOT / "assets/report/report-template.html").read_text(encoding="utf-8")
FIXTURE_PAGE = "entry/src/main/ets/pages/Index.ets"


def fixture() -> dict:
    return {
        "schemaVersion": 4,
        "task": {"taskId": "task-203d309a-4ca7-4f02-8ae7-bda7f06268cd", "scope": [FIXTURE_PAGE], "targetForms": ["tablet"],
                 "confirmationMode": "batch", "routeMap": "output/route-map.json",
                 "status": "executing", "currentBatch": "B01"},
        "decisions": [],
        "batches": [{"batchId": "B01", "pages": [FIXTURE_PAGE], "dependencies": [], "predecessors": [],
                     "domains": ["size-layout"], "risk": "low", "status": "executing",
                     "specConfirmed": True, "testConclusion": "not_run", "testBackend": "builtin"}],
        "issues": [{"issueId": "B01-UI-001", "batchId": "B01", "pages": [FIXTURE_PAGE],
                    "domain": "size-layout", "targetForms": ["tablet"], "source": "task_analysis",
                    "problem": "按钮被截断", "rootCause": "固定宽度", "proposal": "使用父容器约束",
                    "plannedFiles": [FIXTURE_PAGE], "changedFiles": [FIXTURE_PAGE],
                    "changeStatus": "modified", "changeSummary": "已移除固定宽度",
                    "verification": [{"form": "tablet", "checkId": "layout",
                                          "routeId": "R-B01", "check": "按钮完整可见",
                                          "status": "not_verified", "reason": "尚未执行"}]}],
    }
