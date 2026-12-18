#!/usr/bin/env python3
"""Create the initial batch_report.json from a validated pages.json plan."""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import sys
import tempfile
from datetime import datetime
from pathlib import Path


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def require_int(value: object, where: str) -> int:
    if not isinstance(value, int) or isinstance(value, bool):
        raise ValueError(f"{where} must be an integer")
    return value


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pages-plan", required=True, type=Path)
    parser.add_argument("--output-root", required=True, type=Path)
    args = parser.parse_args()

    pages_plan = args.pages_plan.resolve()
    output_root = args.output_root.resolve()
    report_path = output_root / "batch_report.json"
    if not pages_plan.is_file():
        raise FileNotFoundError(f"missing page plan: {pages_plan}")
    if report_path.exists():
        raise FileExistsError(
            f"refusing to overwrite existing execution history: {report_path}; update it in place"
        )
    legacy_report = output_root / "batch_report.md"
    if legacy_report.exists():
        raise FileExistsError(
            f"existing Markdown ledger requires history-preserving migration: {legacy_report}"
        )

    payload = json.loads(pages_plan.read_text(encoding="utf-8"))
    if not isinstance(payload, dict) or payload.get("schema_version") != "d2h-page-plan/v1":
        raise ValueError("pages plan must use schema d2h-page-plan/v1")
    pages = payload.get("pages")
    if not isinstance(pages, list) or not pages:
        raise ValueError("pages plan must contain a non-empty pages array")

    normalized: list[dict[str, object]] = []
    seen_packages: set[str] = set()
    seen_page_ids: set[str] = set()
    for index, page in enumerate(pages):
        if not isinstance(page, dict):
            raise ValueError(f"pages[{index}] must be an object")
        order = require_int(page.get("order"), f"pages[{index}].order")
        if order != index + 1:
            raise ValueError(f"pages[{index}].order must be {index + 1}")

        package = page.get("package")
        page_id = page.get("page_id")
        if not isinstance(package, str) or not package:
            raise ValueError(f"pages[{index}].package must be a non-empty string")
        if Path(package).name != package or not package.startswith(f"page_{order:04d}_"):
            raise ValueError(
                f"pages[{index}].package must be a single directory named page_{order:04d}_<name>-<id>"
            )
        if package in seen_packages:
            raise ValueError(f"duplicate package: {package}")
        seen_packages.add(package)
        if not isinstance(page_id, str) or not page_id:
            raise ValueError(f"pages[{index}].page_id must be a non-empty string")
        if page_id in seen_page_ids:
            raise ValueError(f"duplicate page_id: {page_id}")
        seen_page_ids.add(page_id)

        spec_path = output_root / package / "spec.md"
        if not spec_path.is_file():
            raise FileNotFoundError(
                f"all page specs must exist before batch report generation; missing {spec_path}"
            )
        package_files = sorted(path.name for path in spec_path.parent.iterdir() if path.is_file())
        if package_files != ["spec.md"]:
            raise ValueError(
                f"page package must contain only spec.md: {spec_path.parent} contains {package_files}"
            )

        ledger = page.get("decision_ledger")
        if not isinstance(ledger, dict):
            raise ValueError(f"pages[{index}].decision_ledger must be an object")
        dimensions: dict[str, int] = {}
        for dimension in ("enablement", "ordinary_reachability", "shallowness"):
            item = ledger.get(dimension)
            if not isinstance(item, dict):
                raise ValueError(f"pages[{index}].decision_ledger.{dimension} must be an object")
            dimensions[dimension] = require_int(
                item.get("rating"), f"pages[{index}].decision_ledger.{dimension}.rating"
            )

        normalized.append(
            {
                "order": order,
                "task_id": f"PAGE-{order:04d}",
                "page_id": page_id,
                "kind": page.get("kind", "page"),
                "page_score": require_int(page.get("page_score"), f"pages[{index}].page_score"),
                "package": package,
                "page_path": page.get("page_path", []),
                "dependencies": page.get("dependencies", []),
                **dimensions,
            }
        )

    created_at = datetime.now().astimezone().isoformat(timespec="seconds")
    plan_link = Path(os.path.relpath(pages_plan, output_root)).as_posix()
    report = {
        "schema_version": "d2h-page-batch-report/v1",
        "source": {"pages_plan": plan_link, "sha256": sha256(pages_plan)},
        "created_at": created_at,
        "updated_at": created_at,
        "summary": {"total": len(normalized), "pending": len(normalized),
                    "in_progress": 0, "completed": 0, "blocked": 0, "failed": 0},
        "tasks": [
            {**page, "spec": f"./{page['package']}/spec.md",
             "development": "pending", "build": "not_run", "validation": "not_run",
             "implementation_files": [], "test_files": [], "android_evidence": [],
             "implementation_commit": None, "source_snapshot": None,
             "build_evidence": [], "test_evidence": [], "differences": [],
             "started_at": None, "ended_at": None, "updated_at": None,
             "blockers": [], "history": []}
            for page in normalized
        ],
        "regression": {"status": "not_run", "hap": None, "device": None,
                       "evidence": [], "behavior_review": None, "unresolved": [],
                       "updated_at": None, "history": []},
    }

    output_root.mkdir(parents=True, exist_ok=True)
    report_text = json.dumps(report, ensure_ascii=False, indent=2) + "\n"
    with tempfile.NamedTemporaryFile(
        mode="w", encoding="utf-8", dir=output_root, prefix=".batch-report-", delete=False
    ) as stream:
        stream.write(report_text)
        temporary_path = Path(stream.name)
    try:
        # Publish atomically without replacing a ledger created by another process.
        os.link(temporary_path, report_path)
    finally:
        temporary_path.unlink(missing_ok=True)
    print(
        json.dumps(
            {
                "ok": True,
                "task_count": len(normalized),
                "pages_plan": str(pages_plan),
                "batch_report": str(report_path),
            },
            ensure_ascii=False,
            indent=2,
        )
    )
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except (FileNotFoundError, FileExistsError, ValueError, KeyError, json.JSONDecodeError) as error:
        print(f"error: {error}", file=sys.stderr)
        raise SystemExit(2)
