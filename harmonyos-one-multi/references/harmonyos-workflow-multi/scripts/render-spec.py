#!/usr/bin/env python3
"""依据 decisions.json 生成只读的批次 SPEC HTML，不更改任务或验证状态。"""
from __future__ import annotations

import argparse
import json
import os
from pathlib import Path
import sys
import tempfile

sys.path.insert(0, str(Path(__file__).resolve().parent))
from onemulti.ledger import require_unarchived  # noqa: E402
from onemulti.spec import load_spec, spec_documents  # noqa: E402


def write_atomic(path: Path, html: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, temporary = tempfile.mkstemp(prefix=f".{path.name}-", dir=path.parent)
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as stream:
            stream.write(html)
            stream.flush()
            os.fsync(stream.fileno())
        os.replace(temporary, path)
    finally:
        if os.path.exists(temporary):
            os.unlink(temporary)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("om_root", help="流程资源及账本目录，例如 .onemulti")
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--batch-id", help="生成本批详细方案，例如 B01")
    mode.add_argument("--all-batches", action="store_true", help="生成各批详细方案和完整聚合视图")
    args = parser.parse_args()
    om = Path(args.om_root).resolve()
    try:
        require_unarchived(om)
        ledger, routes = load_spec(om)
        template = (om / "assets/spec/spec-template.html").read_text(encoding="utf-8")
        documents = spec_documents(om, template, ledger, routes, args.batch_id)
        for name, html in documents.items():
            write_atomic(om / name, html)
    except (OSError, ValueError, KeyError, TypeError) as error:
        print(f"ERROR: {error}", file=sys.stderr)
        return 2
    print(json.dumps({"status": "generated", "kind": "spec", "batchIds": [args.batch_id] if args.batch_id is not None else
                      [batch["batchId"] for batch in ledger["batches"]],
                      "output": str(om / (f"spec-{args.batch_id}.html" if args.batch_id is not None else "spec-review.html")),
                      "outputs": [str(om / name) for name in documents]}, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
