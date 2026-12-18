#!/usr/bin/env python3
"""Read-only physical source-line counts; no feature or implementation inference."""
import argparse
import json
import os
from pathlib import Path
import subprocess

LANGUAGES = {'.kt': 'Kotlin', '.kts': 'Kotlin', '.java': 'Java', '.ets': 'ArkTS', '.ts': 'TypeScript',
             '.tsx': 'TypeScript', '.js': 'JavaScript', '.jsx': 'JavaScript', '.c': 'C', '.h': 'C/C++ headers',
             '.cpp': 'C++', '.cc': 'C++', '.hpp': 'C++', '.py': 'Python', '.swift': 'Swift', '.m': 'Objective-C',
             '.mm': 'Objective-C++', '.rs': 'Rust', '.vue': 'Vue', '.html': 'HTML', '.css': 'CSS', '.gradle': 'Groovy'}
EXCLUDED = {'.git', '.gradle', '.codegraph', '.codegraph-appgraph', '.migration', '.hvigor', 'node_modules', 'oh_modules', 'build', 'dist'}


def collect(project, excluded=None):
    root = Path(project).resolve()
    if not root.is_dir():
        raise ValueError('project must be a directory')
    excluded = EXCLUDED if excluded is None else set(excluded)
    # Walk the selected tree only. Do not follow links to external code or guess generated source.
    rows, unreadable = {}, []
    for directory, dirs, files in os.walk(root, followlinks=False):
        dirs[:] = sorted(d for d in dirs if d not in excluded and not Path(directory, d).is_symlink())
        for name in sorted(files):
            file = Path(directory, name)
            language = LANGUAGES.get(file.suffix.lower())
            if language is None or file.is_symlink():
                continue
            try:
                lines, size, last = 0, 0, b''
                with file.open('rb') as source:
                    while True:
                        chunk = source.read(65536)
                        if not chunk:
                            break
                        lines += chunk.count(b'\n')
                        size += len(chunk)
                        last = chunk[-1:]
                lines += int(size > 0 and last != b'\n')
            except OSError:
                unreadable.append(str(file.relative_to(root)))
                continue
            row = rows.setdefault(language, {'name': language, 'files': 0, 'lines': 0})
            row['files'] += 1
            row['lines'] += lines
    try:
        revision = subprocess.run(['git', '-C', str(root), 'rev-parse', 'HEAD'], capture_output=True, text=True, timeout=10)
        source_revision = revision.stdout.strip() if revision.returncode == 0 else None
    except (OSError, subprocess.TimeoutExpired):
        source_revision = None
    return {'schema': 'd2h-code-metrics/v1', 'project_root': str(root),
            'source_revision': source_revision,
            'code': {'files': sum(r['files'] for r in rows.values()), 'lines': sum(r['lines'] for r in rows.values()),
                     'languages': [rows[name] for name in sorted(rows)],
                     'method': 'Physical LF-delimited lines including blank lines/comments; known source extensions only; symlinks skipped; directory exclusions listed in report.',
                     'complete': not unreadable, 'unreadable_files': unreadable},
            'excluded_directories': sorted(excluded), 'unreadable_files': unreadable}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--project', type=Path, required=True)
    parser.add_argument('--exclude-dir', action='append', help='Replace default excluded directory names; repeat for each name')
    args = parser.parse_args()
    try:
        print(json.dumps(collect(args.project, args.exclude_dir), ensure_ascii=False, indent=2))
        return 0
    except (OSError, ValueError, subprocess.TimeoutExpired) as error:
        print(json.dumps({'error': str(error)}, ensure_ascii=False))
        return 2


if __name__ == '__main__':
    raise SystemExit(main())
