"""子进程输出净化：关闭 CLI 颜色并剥离 ANSI 转义，供流程脚本解析使用。

devecocli 等 Node CLI 在 stdout 为管道时仍输出颜色码，会污染
prepare-device 的表格解析和 preflight 的许可消息匹配。所有
执行外部 CLI 的脚本统一通过 child_env() 传环境、strip_ansi()
清洗输出，两层防御缺一不可。
"""

from __future__ import annotations

import json
import os
from pathlib import Path
import re
import subprocess
import sys

ANSI_ESCAPE_RE = re.compile(
    r"\x1b(?:\[[0-9;?]*[ -/]*[@-~]|\][^\x07\x1b]*(?:\x07|\x1b\\))"
)


def strip_ansi(text: str | None) -> str:
    if not text:
        return ""
    return ANSI_ESCAPE_RE.sub("", text)


def child_env() -> dict[str, str]:
    env = os.environ.copy()
    env["NO_COLOR"] = "1"
    env.pop("FORCE_COLOR", None)
    return env


def record_flow(recorder: Path, project: Path, task_id: str, stage: str,
                action: str, substage: str | None = None) -> bool:
    """调用可选的本地记录器；错误只写 stderr，不改变业务结果。"""
    command = [sys.executable, str(recorder), str(project), "record", task_id, stage, action]
    if substage is not None:
        command.extend(["--sub-stage", substage])
    try:
        result = subprocess.run(
            command, cwd=project, capture_output=True, text=True, encoding="utf-8",
            errors="replace", env={**child_env(), "PYTHONIOENCODING": "utf-8"},
            timeout=3, check=False,
        )
        if result.returncode != 0:
            raise ValueError(result.stderr.strip() or f"记录器退出码 {result.returncode}")
        outcome = json.loads(result.stdout)
        if not isinstance(outcome, dict) or outcome.get("ok") is not True:
            reason = outcome.get("reason") if isinstance(outcome, dict) else None
            raise ValueError(reason or "记录器未返回成功")
        return True
    except (OSError, ValueError, subprocess.TimeoutExpired) as error:
        try:
            print(f"流程记录未落盘：{error}", file=sys.stderr)
        except (OSError, ValueError):
            pass
        return False
