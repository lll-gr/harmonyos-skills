"""Render a read-only SPEC view from the current ledger and acceptance routes."""
from __future__ import annotations

from html import escape
import json
from pathlib import Path
import re

from .ledger import validate_ledger
from .route_map import load_route_map, validate_verification_routes


class SpecError(ValueError):
    pass


FORMS = {"phone": "直板手机", "foldable": "折叠屏", "tablet": "平板"}
SOURCES = {"task_analysis": "代码分析", "cloud_test": "云测试", "baseline": "适配前发现",
           "execution_found": "执行中发现", "batch_regression": "回归发现"}
RISKS = {"high": "高", "medium": "中", "low": "低", "unknown": "待评估"}
PLACEHOLDER = re.compile(r"\{\{([A-Z_]+)\}\}")


def esc(value: object) -> str:
    return escape(str(value), quote=True)


def load_spec(om: Path) -> tuple[dict, dict[str, dict]]:
    try:
        ledger = json.loads((om / "decisions.json").read_text(encoding="utf-8"))
    except (OSError, ValueError) as error:
        raise SpecError(f"无法读取方案账本: {error}") from error
    errors = validate_ledger(ledger)
    if errors:
        raise SpecError("方案账本无效: " + "; ".join(errors))
    if not ledger.get("task") or not ledger["batches"]:
        raise SpecError("尚未建立任务和批次计划")
    if ledger["task"].get("routeMap") != "output/route-map.json":
        raise SpecError("方案路由表必须为 output/route-map.json")
    batches = {batch["batchId"]: set(batch["pages"]) for batch in ledger["batches"]}
    routes = load_route_map(str(om / "output/route-map.json"), required_batches=set(batches), batch_pages=batches)
    validate_verification_routes(routes, ledger)
    return ledger, {route["routeId"]: route for route in routes["routes"]}


def page_name(page: str) -> str:
    return Path(page).stem


def paragraphs(value: str) -> str:
    return "".join(f"<p>{esc(line)}</p>" for line in value.splitlines() if line.strip())


def files_html(files: list[str]) -> str:
    return '<ul class="file-list">' + "".join(f"<li><code>{esc(file)}</code></li>" for file in files) + '</ul>'


def render_issue(issue: dict) -> str:
    title = issue.get("component") or "、".join(page_name(page) for page in issue["pages"])
    forms = " / ".join(FORMS.get(form, form) for form in issue["targetForms"]) or "未单独限定"
    return (
        f'<article class="issue-card" id="issue-{esc(issue["issueId"])}" data-issue>'
        '<header class="issue-header"><div>'
        f'<span class="issue-id">{esc(issue["issueId"])}</span><h3>{esc(title)}</h3></div>'
        f'<span class="source-tag">{esc(SOURCES[issue["source"]])}</span></header>'
        f'<div class="problem"><span class="field-label">问题现象</span>{paragraphs(issue["problem"])}</div>'
        f'<p class="issue-meta">涉及页面：{esc("、".join(page_name(page) for page in issue["pages"]))}　设备：{esc(forms)}</p>'
        '<div class="analysis-grid"><div><h4>根因分析</h4>'
        f'{paragraphs(issue["rootCause"])}</div><div class="proposal"><h4>修复方案</h4>'
        f'{paragraphs(issue["proposal"])}</div></div>'
        f'<div class="planned-files"><h4>计划修改文件</h4>{files_html(issue["plannedFiles"])}</div>'
        '</article>'
    )


def render_batch(batch: dict, issues: list[dict], om: Path) -> str:
    bid = batch["batchId"]
    details = []
    if batch.get("predecessors"):
        details.append(f'<p>前置批次：{esc("、".join(batch["predecessors"]))}</p>')
    if batch.get("dependencies"):
        details.append(f'<details><summary>公共依赖</summary>{files_html(batch["dependencies"])}</details>')
    hifi = om / "output/html" / f"hifi-{bid}.html"
    if batch.get("hifiRequired"):
        details.append(f'<a class="text-link" href="{esc(hifi.relative_to(om).as_posix())}">查看界面预览</a>'
                       if hifi.is_file() else '<p class="muted">已要求界面预览，尚未生成。</p>')
    body = "".join(render_issue(issue) for issue in issues)
    if not body:
        body = '<p class="empty">本批暂无已登记问题。</p>'
    return (
        f'<section class="batch-section" id="batch-{esc(bid)}"><header class="batch-header">'
        f'<div><span class="eyebrow">批次 {esc(bid)}</span><h2>{esc("、".join(page_name(p) for p in batch["pages"][:3]))}'
        f'{"等" if len(batch["pages"]) > 3 else ""}</h2></div>'
        '</header>'
        f'<p class="batch-meta">{len(issues)} 个问题 · {len(batch["pages"])} 个范围内页面 · 影响风险：{esc(RISKS.get(batch["risk"], batch["risk"]))}</p>'
        f'<details class="batch-scope"><summary>查看批次范围与依赖</summary>{files_html(batch["pages"])}{"".join(details)}</details>'
        f'{body}</section>'
    )


def render_spec(template: str, ledger: dict, om: Path,
                batch_ids: list[str], *, aggregate: bool = False) -> str:
    batches = [next(batch for batch in ledger["batches"] if batch["batchId"] == bid) for bid in batch_ids]
    issues = [issue for issue in ledger["issues"] if issue["batchId"] in batch_ids]
    title = "一多适配方案 · 全部批次" if aggregate else f"一多适配方案 · {batch_ids[0]}"
    forms = " / ".join(FORMS[form] for form in ledger["task"]["targetForms"])
    pages = {page for issue in issues for page in issue["pages"]}
    files = {file for issue in issues for file in issue["plannedFiles"]}
    metrics = "".join(
        f'<div class="metric"><strong>{value}</strong><span>{name}</span></div>'
        for name, value in (("批次", len(batches)), ("问题", len(issues)), ("涉及页面", len(pages)), ("计划修改文件", len(files)))
    )
    nav = ['<a href="#overview">方案总览</a>']
    content = []
    for batch in batches:
        current = sorted([issue for issue in issues if issue["batchId"] == batch["batchId"]], key=lambda issue: issue["issueId"])
        nav.append(f'<a class="nav-batch" href="#batch-{esc(batch["batchId"])}">批次 {esc(batch["batchId"])}</a>')
        nav.extend(f'<a class="nav-issue" href="#issue-{esc(issue["issueId"])}">{esc(issue["issueId"])}</a>' for issue in current)
        content.append(render_batch(batch, current, om))
    fields = {"TITLE": esc(title), "SUBTITLE": esc(f"详细修复方案 · {forms}"),
              "NAVIGATION": "".join(nav), "METRICS": metrics, "CONTENT": "".join(content),
              "TASK_SCOPE": ('<details class="task-scope"><summary>查看工程范围</summary>'
                             + files_html(ledger["task"]["scope"]) + '</details>') if ledger["task"]["scope"] else ""}
    tokens = set(PLACEHOLDER.findall(template))
    if tokens != set(fields):
        raise SpecError(f"SPEC 模板占位符无效: {sorted(tokens ^ set(fields))}")
    return PLACEHOLDER.sub(lambda match: fields[match.group(1)], template)


def spec_documents(om: Path, template: str, ledger: dict, routes: dict[str, dict],
                   batch_id: str | None = None) -> dict[str, str]:
    validate_verification_routes({"routes": list(routes.values())}, ledger)
    available = [batch["batchId"] for batch in ledger["batches"]]
    selected = [batch_id] if batch_id is not None else available
    if any(bid not in available for bid in selected):
        raise SpecError(f"批次不存在: {batch_id}")
    if any(not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9._-]*", bid) for bid in selected):
        raise SpecError("批次标识不能用于 SPEC 文件名")
    documents = {f"spec-{bid}.html": render_spec(template, ledger, om, [bid]) for bid in selected}
    if batch_id is None:
        documents["spec-review.html"] = render_spec(template, ledger, om, selected, aggregate=True)
    return documents
