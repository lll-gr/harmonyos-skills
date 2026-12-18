#!/usr/bin/env python3
from __future__ import annotations

import argparse
import sys
from pathlib import Path

from utg_common import UtgError, load_json, summary, validate_pair
from build_page_json import validate_page_plan


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Validate a utg.json/click_paths.json pair.")
    parser.add_argument("--utg", required=True, type=Path)
    parser.add_argument("--click-paths", required=True, type=Path)
    parser.add_argument(
        "--page-json",
        type=Path,
        help="page.json to validate; defaults to a sibling of utg.json when present",
    )
    parser.add_argument("--project-root", type=Path)
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    try:
        utg = load_json(args.utg.resolve())
        click_paths = load_json(args.click_paths.resolve())
    except UtgError as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 2
    project_root = args.project_root.resolve() if args.project_root else None
    if project_root and not project_root.is_dir():
        print(f"ERROR: project root is not a directory: {project_root}", file=sys.stderr)
        return 2
    errors = validate_pair(utg, click_paths, project_root)
    page_path = args.page_json.resolve() if args.page_json else args.utg.resolve().parent / "page.json"
    if page_path.exists():
        try:
            page_plan = load_json(page_path)
            errors.extend(
                validate_page_plan(
                    page_plan,
                    utg,
                    click_paths,
                    utg_path=str(args.utg.resolve()),
                    click_paths_path=str(args.click_paths.resolve()),
                )
            )
        except UtgError as exc:
            errors.append(str(exc))
    elif args.page_json:
        errors.append(f"page.json does not exist: {page_path}")
    if errors:
        print("INVALID", file=sys.stderr)
        for error in errors:
            print(f"- {error}", file=sys.stderr)
        return 1
    counts = summary(utg, click_paths)
    print(
        f"VALID nodes={counts['nodes']} edges={counts['edges']} "
        f"reachable={counts['reachable']} unreachable={counts['unreachable']}"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
