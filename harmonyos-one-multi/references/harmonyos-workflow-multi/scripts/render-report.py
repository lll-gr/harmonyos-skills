#!/usr/bin/env python3
"""读取账本、evidence 及已绑定的外部测试报告，生成批次或最终 HTML 报告。"""

from __future__ import annotations

import argparse
import json
import os
from pathlib import Path
import sys
import tempfile

sys.path.insert(0, str(Path(__file__).resolve().parent))

from onemulti.ledger import LedgerError, require_unarchived  # noqa: E402
from onemulti.proc import record_flow  # noqa: E402
from onemulti.reporting import (  # noqa: E402
    ReportError,
    batch_model,
    load_inputs,
    render,
    safe_batch_id,
    summary_model,
    verification_label,
)


def write_atomic(path: Path, content: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    descriptor, temporary = tempfile.mkstemp(
        prefix=f".{path.name}-", suffix=".tmp", dir=path.parent
    )
    try:
        with os.fdopen(descriptor, "w", encoding="utf-8") as stream:
            stream.write(content)
            stream.flush()
            os.fsync(stream.fileno())
        os.replace(temporary, path)
    finally:
        if os.path.exists(temporary):
            os.unlink(temporary)


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("om_root", help="Skill 安装根目录，例如 .onemulti 或 $OM")
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--batch-id", help="生成指定批次报告，例如 B01")
    mode.add_argument("--summary", action="store_true", help="生成最终汇总报告")
    parser.add_argument("--flow-recorder", type=Path, metavar="PATH",
                        help="可选：HTML 落盘成功后调用公共记录器结束已开始的报告阶段")
    return parser


def main() -> int:
    args = build_parser().parse_args()
    om_root = Path(args.om_root).resolve()
    try:
        require_unarchived(om_root)
        # Recover incremental test progress even after the executor was stopped.
        from onemulti.pipeline_sync import sync_project
        from onemulti.test_backend import BackendError
        try:
            sync_project(om_root)
        except BackendError as error:
            raise ReportError(str(error)) from error
        ledger, index = load_inputs(om_root)
        template = (om_root / "assets" / "report" / "report-template.html").read_text(
            encoding="utf-8"
        )
        if args.summary:
            model = summary_model(ledger, index, om_root)
            output = om_root / "adaptation-summary.html"
        else:
            batch_id = safe_batch_id(args.batch_id)
            model = batch_model(ledger, index, om_root, batch_id)
            output = om_root / f"adaptation-report-{batch_id}.html"
        write_atomic(output, render(template, model))
    except (OSError, ReportError, LedgerError) as error:
        print(f"ERROR: {error}", file=sys.stderr)
        return 2

    if args.flow_recorder and om_root.name == ".onemulti":
        recorder = args.flow_recorder.absolute()
        project, task_id = om_root.parent, ledger["task"]["taskId"]
        # 输出已落盘才收口；汇总子步骤必须先于主阶段结束。
        child_finished = not args.summary or record_flow(
            recorder, project, task_id, "report", "finish", "summary_report",
        )
        if child_finished:
            record_flow(recorder, project, task_id, "report", "finish")

    result = {
        "status": "generated",
        "kind": model["kind"],
        "tier": model["tier"],
        "testConclusion": model["conclusion"],
        "flowStatus": model["flowStatus"],
        "verificationState": model["verificationState"],
        "verificationLabel": verification_label(model["verificationState"], model),
        "onlyMultimodalSkipped": model["onlyMultimodalSkipped"],
        "output": str(output),
        "counts": model["counts"],
    }
    if model["kind"] == "batch":
        result["batchId"] = model["batch"]["batchId"]
    result["multimodal"] = {
        key: value for key, value in model["multimodal"].items() if key != "items"
    }
    print(json.dumps(result, ensure_ascii=False, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
