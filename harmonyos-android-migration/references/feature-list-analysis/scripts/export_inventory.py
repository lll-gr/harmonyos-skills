#!/usr/bin/env python3
"""Export canonical inventory JSON to UTF-8 CSV, Markdown, and a report."""

from __future__ import annotations

import argparse
import csv
import json
from collections import Counter
from pathlib import Path


STATUS_ZH = {
    "implemented": "有", "partial": "部分实现", "mock": "有（mock）",
    "unreachable": "代码存在但入口不可达", "absent": "无",
    "uncertain": "待确认", "not-applicable": "不适用",
}
CONFIDENCE_ZH = {"high": "高", "medium": "中", "low": "低"}
RELEASE_STAGE_ZH = {"mvp": "MVP版本", "core": "核心功能版本", "full": "全量功能版本", "uncertain": "待确认"}
TECHNICAL_STATUS_ZH = {"present": "存在依赖", "none": "未发现依赖", "uncertain": "是否依赖待确认", "not-applicable": "不适用"}
PROVENANCE_ZH = {
    "open-source": "开源",
    "closed-source": "闭源",
    "mixed": "开源与闭源混合",
    "unknown": "待核实（仓库内证据不足）",
}
DEPENDENCY_KIND_ZH = {"sdk": "SDK", "so": "SO 动态库"}
LINKAGE_ZH = {"direct": "直接依赖", "transitive": "传递依赖", "dynamic": "动态加载", "unknown": "待核实"}


def evidence_text(items: list[dict]) -> str:
    return "；".join(f"{item.get('path')}:{item.get('line_start')}（{item.get('type')}，{item.get('summary', '')}）" for item in items)


def dependency_text(value: dict) -> str:
    status = TECHNICAL_STATUS_ZH.get(value.get("status"), value.get("status", ""))
    items = []
    for item in value.get("items", []):
        required = "主流程必需" if item.get("required") else "非主流程必需/辅助体验"
        kind = DEPENDENCY_KIND_ZH.get(item.get("kind"), item.get("kind", "待核实"))
        provenance = PROVENANCE_ZH.get(item.get("provenance"), item.get("provenance", "待核实（仓库内证据不足）"))
        linkage = LINKAGE_ZH.get(item.get("linkage"), item.get("linkage", "待核实"))
        items.append(
            f"{item.get('name')}【依赖类型：{kind}；开闭源属性：{provenance}；"
            f"主流程必要性：{required}；链接方式：{linkage}；用途：{item.get('purpose', '待补充')}】"
        )
    return status if not items else f"{status}：" + "；".join(items)


def permission_text(value: dict) -> str:
    status = TECHNICAL_STATUS_ZH.get(value.get("status"), value.get("status", ""))
    items = [f"{item.get('name')}（{item.get('requirement')}，{item.get('required_when', '')}，{item.get('purpose', '')}）" for item in value.get("items", [])]
    return status if not items else f"{status}：" + "；".join(items)


def rows(data: dict) -> tuple[list[str], list[list[str]]]:
    repos = data["repositories"]
    header = ["一级模块", "二级模块", "三级模块", "四级模块", "入口上下文", "类型", "触发方式", "结果/目标", "功能版本", "版本判定依据"]
    for repo in repos:
        header.extend([f"{repo['label']}状态", f"{repo['label']}置信度", f"{repo['label']}技术栈", f"{repo['label']}第三方 SDK/SO 依赖明细", f"{repo['label']}权限依赖", f"{repo['label']}证据", f"{repo['label']}备注"])
    header.extend(["条件", "公共备注"])
    output: list[list[str]] = []
    for feature in data["features"]:
        path = list(feature["path"]) + [""] * (4 - len(feature["path"]))
        row = path + [feature["entry_context"], feature["kind"], feature["trigger"], feature.get("effect", ""), RELEASE_STAGE_ZH.get(feature.get("release_stage"), feature.get("release_stage", "")), feature.get("release_rationale", "")]
        for repo in repos:
            impl = feature["implementations"][repo["id"]]
            row.extend([
                STATUS_ZH.get(impl["status"], impl["status"]),
                CONFIDENCE_ZH.get(impl["confidence"], impl["confidence"]),
                " + ".join(impl.get("technology_stack", [])),
                dependency_text(impl.get("external_dependencies", {})),
                permission_text(impl.get("android_permissions", {})),
                evidence_text(impl.get("evidence", [])),
                impl.get("notes", ""),
            ])
        row.extend(["；".join(feature.get("conditions", [])), feature.get("notes", "")])
        output.append(row)
    return header, output


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("inventory", type=Path)
    parser.add_argument("--output", required=True, type=Path)
    args = parser.parse_args()
    data = json.loads(args.inventory.read_text(encoding="utf-8"))
    args.output.mkdir(parents=True, exist_ok=True)
    header, output_rows = rows(data)

    csv_path = args.output / "feature-inventory.csv"
    with csv_path.open("w", encoding="utf-8-sig", newline="") as handle:
        writer = csv.writer(handle)
        writer.writerow(header)
        writer.writerows(output_rows)

    md_path = args.output / "feature-inventory.md"
    md_lines = [f"# {data.get('title', '应用功能清单')}", "", "| " + " | ".join(header) + " |", "| " + " | ".join(["---"] * len(header)) + " |"]
    for row in output_rows:
        md_lines.append("| " + " | ".join(str(cell).replace("|", "\\|").replace("\n", "<br>") for cell in row) + " |")
    md_path.write_text("\n".join(md_lines) + "\n", encoding="utf-8")

    counts = Counter()
    technology_counts = Counter()
    dependency_status_counts = Counter()
    dependency_name_counts = Counter()
    permission_status_counts = Counter()
    permission_name_counts = Counter()
    release_counts = Counter(feature.get("release_stage", "uncertain") for feature in data["features"])
    for feature in data["features"]:
        for repo_id, impl in feature["implementations"].items():
            counts[(repo_id, impl["status"])] += 1
            for technology in impl.get("technology_stack", []):
                technology_counts[(repo_id, technology)] += 1
            dependencies = impl.get("external_dependencies", {})
            dependency_status_counts[(repo_id, dependencies.get("status", "uncertain"))] += 1
            for item in dependencies.get("items", []):
                dependency_name_counts[(repo_id, item.get("name", "未命名"), item.get("provenance", "unknown"))] += 1
            permissions = impl.get("android_permissions", {})
            permission_status_counts[(repo_id, permissions.get("status", "uncertain"))] += 1
            for item in permissions.get("items", []):
                permission_name_counts[(repo_id, item.get("name", "未命名"))] += 1
    report = [f"# {data.get('title', '应用功能清单')}分析报告", "", f"- 功能路径：{len(data['features'])}", f"- 仓库数量：{len(data['repositories'])}", f"- 最大层级：{data.get('max_depth')}", "", "## 版本阶段统计", ""]
    for stage in ("mvp", "core", "full", "uncertain"):
        if release_counts[stage]:
            report.append(f"- {RELEASE_STAGE_ZH[stage]}：{release_counts[stage]}")
    report.extend(["", "## 状态统计", ""])
    for repo in data["repositories"]:
        report.append(f"### {repo['label']}")
        report.append("")
        for status in STATUS_ZH:
            value = counts[(repo["id"], status)]
            if value:
                report.append(f"- {STATUS_ZH[status]}：{value}")
        report.append("")
        report.append("#### 技术栈")
        report.append("")
        for (repo_id, technology), value in sorted(technology_counts.items()):
            if repo_id == repo["id"]:
                report.append(f"- {technology}：{value}")
        report.append("")
        report.append("#### SDK/SO 依赖")
        report.append("")
        for status in ("present", "none", "uncertain", "not-applicable"):
            value = dependency_status_counts[(repo["id"], status)]
            if value:
                report.append(f"- {TECHNICAL_STATUS_ZH[status]}：{value}")
        for (repo_id, name, provenance), value in sorted(dependency_name_counts.items()):
            if repo_id == repo["id"]:
                report.append(f"- {name}：出现于 {value} 条功能；开闭源属性：{PROVENANCE_ZH.get(provenance, provenance)}")
        report.append("")
        report.append("#### Android 权限")
        report.append("")
        for status in ("present", "none", "uncertain", "not-applicable"):
            value = permission_status_counts[(repo["id"], status)]
            if value:
                report.append(f"- {TECHNICAL_STATUS_ZH[status]}：{value}")
        for (repo_id, name), value in sorted(permission_name_counts.items()):
            if repo_id == repo["id"]:
                report.append(f"- {name}：{value}")
        report.append("")
    excluded = []
    for item in data.get("excluded_candidates", []):
        excluded.append(f"- {item.get('name')}：{item.get('reason')}" if isinstance(item, dict) else f"- {item}")
    report.extend(["## 待确认", ""] + [f"- {item}" for item in data.get("open_questions", [])] + ["", "## 已排除候选", ""] + excluded)
    (args.output / "analysis-report.md").write_text("\n".join(report).rstrip() + "\n", encoding="utf-8")
    print(json.dumps({"csv": str(csv_path), "markdown": str(md_path), "report": str(args.output / 'analysis-report.md')}, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

