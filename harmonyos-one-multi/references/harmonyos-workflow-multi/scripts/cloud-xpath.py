#!/usr/bin/env python3
"""云测试 xpath 数据的问题定位摘要生成器。

读取 `.onemulti/cloud-test/<taskGroupId>/` 下的可选数据 `xpath-<taskId>.json`，
与 `problems.json`、`detail-<taskId>.json` 关联，生成模型可直接消费的 Markdown
定位摘要 `<taskGroupId>/xpath-summary.md`。

**为什么不直接读 xpath 原始文件**：单个 xpath 文件 1MB+，绝大部分是与问题
无关的通过记录；且问题→子用例的关联需要三级 join
（errorPositions → detail.screenshotUrls → subTestcases.position/message）。
本脚本把"哪个规则、在哪台设备、哪个页面、哪个组件、怎么到达"裁剪成
数百行以内的摘要，供页面定位与 SPEC/decisions 写入使用。

关联链::

    problems.json errorTask[].errorPositions
      → detail-<taskId>.json screenshotUrls[position].url
      → xpath-<taskId>.json testCaseList[].subTestcases[].position
    （备用键：detail errorInfos[].messageUrl → subTestcases[].message）

页面名反查工程源码：routerPage 走模块 main_pages 注册表，
navigationPage 走模块 route_map.json（routerMap）；未命中保留原始名，
不猜测映射。组件坐标为设备物理像素；"页面线索"是检测前后页面状态，
最终页面以源码核实为准。

用法::

    python3 cloud-xpath.py <工程根>/.onemulti/cloud-test/<taskGroupId>/ [--project <工程根>] [--output <md路径>]

无 xpath-*.json 时输出说明并以 0 退出，页面定位回退规则推断。
"""

from __future__ import annotations

import argparse
import datetime
import os
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from cloud_common import extract_payload, load_json_file, maybe_json  # noqa: E402

try:
    from onemulti.project import find_page_registries
except ImportError:  # 缺 onemulti 包时页面反查不可用，不影响摘要生成
    find_page_registries = None

RULE_LEVEL_NAMES = {"1": "未通过", "2": "警告"}
ROUTER_PAGE = "routerPage"
NAV_PAGE = "navigationPage"
# 不建 Issue 的规则（见 references/cloud-test-intake.md 同名章节）。过滤键必须用
# ruleNumber：useCase 命名在不同接口间不稳定（实测问题总览与 xpath 明细对同一
# 规则的 useCase 命名不一致），按 useCase 过滤会误伤。
IGNORED_RULES = {
    "7.1.1.5.5": "依赖视频证据，无 xpath 定位数据",
    "7.1.1.5.6": "依赖视频证据，无 xpath 定位数据",
    "7.1.1.4.3": "检测对象为应用级图标，与页面遍历无关",
    "7.1.1.3.1": "系统手势区域交互冲突，非页面适配问题",
    "7.1.2.7.3": "元服务退出行为，与页面遍历无关",
}
# 同一组件在多次检测中的位置抖动阈值（像素）：中心点两轴距离均不超过该值视为同一组件
CLUSTER_RADIUS_PX = 80


# ---------------------------------------------------------------------------
# 页面名解析与源码反查
# ---------------------------------------------------------------------------

def parse_page_ref(value):
    """解析 `routerPage: entry/pages/Index` 这类页面引用。

    返回 (kind, qualifier, name)；`null`、空值或无法解析返回 None。
    """
    if not isinstance(value, str) or not value.strip() or value.strip() == "null":
        return None
    text = value.strip()
    kind = None
    for prefix in (ROUTER_PAGE, NAV_PAGE):
        marker = prefix + ":"
        if text.startswith(marker):
            kind = prefix
            text = text[len(marker):].strip()
            break
    if kind is None:  # 无 kind 前缀的裸页面名，按 navigation 处理
        kind = NAV_PAGE
    if not text or text == "null":
        return None
    if "/" in text:
        qualifier, name = text.split("/", 1)
    else:
        qualifier, name = "", text
    if not name.strip():
        return None
    return kind, qualifier, name


class RouteIndex:
    """工程页面索引：router 路由（main_pages）与 navigation 路由（route_map.json）。"""

    def __init__(self, project_root: str | None):
        self.root = project_root
        self.router: dict[str, str] = {}     # "pages/Index" -> 工程相对路径
        self.nav: dict[str, str] = {}        # "VipOpenCenter" -> 工程相对路径
        self.modules: set[str] = set()
        if project_root and find_page_registries:
            self._build(project_root)

    def _build(self, root: str) -> None:
        for registry in find_page_registries(root):
            module_name = registry.get("moduleName") or ""
            self.modules.add(module_name)
            src_main = registry.get("srcMainDir") or ""
            for route in registry.get("routes") or []:
                rel = (Path(src_main) / "ets" / (route + ".ets")).as_posix()
                self.router.setdefault(route, rel)
        for path in _iter_route_map_files(root):
            data = _load_raw_json(path)
            entries = data.get("routerMap") if isinstance(data, dict) else None
            if not isinstance(entries, list):
                continue
            rel_path = os.path.relpath(path, root)
            module_dir = _module_dir_of(rel_path)
            for entry in entries:
                if not isinstance(entry, dict):
                    continue
                name = entry.get("name")
                source = entry.get("pageSourceFile")
                if not isinstance(name, str) or not isinstance(source, str):
                    continue
                rel = _page_source_to_project(module_dir, source)
                if rel:
                    self.nav.setdefault(name, rel)

    def resolve(self, kind: str, qualifier: str, name: str) -> tuple[str | None, str]:
        """返回 (工程相对路径或 None, 说明)。"""
        if kind == ROUTER_PAGE:
            if name in self.router:
                return self.router[name], "main_pages 注册页"
            return None, "未在工程 main_pages 注册表命中"
        if name in self.nav:
            return self.nav[name], "route_map 注册页"
        if qualifier and qualifier not in self.modules and self.root:
            return None, "非本应用页面（系统/其他 bundle）"
        return None, "未在工程 route_map 命中"


def _iter_route_map_files(root: str):
    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = [d for d in dirnames if d not in
                       ("oh_modules", "node_modules", ".git", ".hvigor", ".preview",
                        ".onemulti", "build", ".cxx")]
        for filename in filenames:
            if filename == "route_map.json":
                yield os.path.join(dirpath, filename)


def _load_raw_json(path: str):
    try:
        import json
        with open(path, "r", encoding="utf-8") as handle:
            return json.load(handle)
    except (OSError, ValueError):
        return None


def _module_dir_of(route_map_path: str) -> str:
    """route_map.json 位于 <模块>/src/main/resources/<profile>/route_map.json，取模块目录。"""
    parts = Path(route_map_path).parts
    for index, part in enumerate(parts):
        if part == "src" and index + 1 < len(parts) and parts[index + 1] == "main":
            return str(Path(*parts[:index]))
    return ""


def _page_source_to_project(module_dir: str, page_source: str) -> str | None:
    """route_map 的 pageSourceFile 形如 `src/main/ets/components/X.ets`，拼回工程相对路径。"""
    if not module_dir:
        return None
    return (Path(module_dir) / page_source).as_posix()


# ---------------------------------------------------------------------------
# 关联与聚合
# ---------------------------------------------------------------------------

def index_shots_by_task(details: dict[str, dict]) -> dict[str, dict[int, dict]]:
    """taskId -> position -> screenshotUrls 条目（含干净 url）。"""
    result: dict[str, dict[int, dict]] = {}
    for task_id, data in details.items():
        shots = maybe_json(data.get("screenshotUrls")) or []
        result[task_id] = {int(s.get("position", -1)): s for s in shots
                           if isinstance(s, dict)}
    return result


def index_messages_by_task(details: dict[str, dict]) -> dict[str, dict[int, str]]:
    """taskId -> position -> errorInfos[].messageUrl（备用关联键）。"""
    result: dict[str, dict[int, str]] = {}
    for task_id, data in details.items():
        messages: dict[int, str] = {}
        for info in data.get("errorInfos") or []:
            if not isinstance(info, dict):
                continue
            pos = info.get("screenshotPosition")
            url = info.get("messageUrl") or ""
            if isinstance(pos, int) and url:
                messages.setdefault(pos, url)
        result[task_id] = messages
    return result


def index_subcases(xpath_data: dict) -> tuple[dict[str, dict], dict[str, dict]]:
    """返回 (按 position 路径索引, 按 message 路径索引) -> subTestcase。"""
    by_position: dict[str, dict] = {}
    by_message: dict[str, dict] = {}
    for case in xpath_data.get("testCaseList") or []:
        if not isinstance(case, dict):
            continue
        for sub in case.get("subTestcases") or []:
            if not isinstance(sub, dict):
                continue
            if isinstance(sub.get("position"), str) and sub["position"]:
                by_position.setdefault(sub["position"], sub)
            if isinstance(sub.get("message"), str) and sub["message"]:
                by_message.setdefault(sub["message"], sub)
    return by_position, by_message


def _strip_query(url: str) -> str:
    return url.split("?", 1)[0] if isinstance(url, str) else ""


def join_subcases(problem: dict, shots_by_task, messages_by_task, xpath_by_task):
    """把一个问题的所有出错位置关联到 xpath 子用例。

    返回 [{taskId, position, sub}]；关联失败的位置计入 missing。
    """
    joined: list[dict] = []
    missing: list[tuple[str, int]] = []
    for task in problem.get("errorTask") or []:
        task_id = str(task.get("taskId") or "")
        for pos in task.get("errorPositions") or []:
            sub = None
            by_position, by_message = xpath_by_task.get(task_id, ({}, {}))
            shot = shots_by_task.get(task_id, {}).get(int(pos))
            if shot is not None:
                sub = by_position.get(_strip_query(shot.get("url") or ""))
            if sub is None:
                message = messages_by_task.get(task_id, {}).get(int(pos))
                if message:
                    sub = by_message.get(_strip_query(message))
            if sub is not None:
                joined.append({"taskId": task_id, "position": int(pos), "sub": sub})
            else:
                missing.append((task_id, int(pos)))
    return joined, missing


def _center(bounds):
    if not (isinstance(bounds, list) and len(bounds) == 4):
        return None
    try:
        x1, y1, x2, y2 = (float(v) for v in bounds)
    except (TypeError, ValueError):
        return None
    return (x1 + x2) / 2, (y1 + y2) / 2, (x1, y1, x2, y2)


def cluster_components(observations: list[dict]) -> list[dict]:
    """把 [(type, bounds, fold, errorMsg, pages)] 按类型+位置邻近聚成组件组。

    多次检测会对同一组件留下位置略异的记录（页面状态切换的抖动），
    中心点两轴距离均 <= CLUSTER_RADIUS_PX 视为同一组件；折叠/展开两态
    尺寸差异大（如整屏 List 宽度差一倍），天然分到不同组，各自标注状态。
    组内保留观测时所在页面（检测前后页），供"组件↔页面"绑定参考。
    """
    clusters: list[dict] = []
    for item in observations:
        center = _center(item.get("bounds"))
        if center is None:
            continue
        for cluster in clusters:
            if cluster["type"] != item.get("type"):
                continue
            cx, cy, _ = cluster["center"]
            if abs(cx - center[0]) <= CLUSTER_RADIUS_PX and abs(cy - center[1]) <= CLUSTER_RADIUS_PX:
                cluster["count"] += 1
                if item.get("fold") and item["fold"] not in cluster["folds"]:
                    cluster["folds"].append(item["fold"])
                if item.get("errorMsg") and item["errorMsg"] not in cluster["msgs"]:
                    cluster["msgs"].append(item["errorMsg"])
                if item.get("pages") and item["pages"] not in cluster["pagePairs"]:
                    cluster["pagePairs"].append(item["pages"])
                # 代表 bounds 取观测到的最大范围，避免单帧偏差误导
                cluster["bounds"] = _merge_bounds(cluster["bounds"], center[2])
                break
        else:
            clusters.append({
                "type": item.get("type") or "Unknown",
                "center": center,
                "bounds": center[2],
                "count": 1,
                "folds": [item["fold"]] if item.get("fold") else [],
                "msgs": [item["errorMsg"]] if item.get("errorMsg") else [],
                "pagePairs": [item["pages"]] if item.get("pages") else [],
            })
    for cluster in clusters:
        cluster.pop("center", None)
    return clusters


def _merge_bounds(a, b):
    return (min(a[0], b[0]), min(a[1], b[1]), max(a[2], b[2]), max(a[3], b[3]))


def _fold_state(position_path: str, device_kind) -> str:
    name = (position_path or "").lower()
    if "fold" in name:
        return "折叠态"
    if device_kind == 15:
        return "展开态"
    return ""


def _compact_page(ref) -> str:
    parsed = parse_page_ref(ref)
    if parsed is None:
        return "未记录"
    _, qualifier, name = parsed
    return f"{qualifier}/{name}" if qualifier else name


def _page_pair(infos: dict):
    """子用例的检测前后页面，压缩成 (before, after) 元组供聚类携带。"""
    before = infos.get("pageOperateBefore")
    after = infos.get("pageOperateAfter")
    if before is None and after is None:
        return None
    return (_compact_page(before), _compact_page(after))


def _norm_ws(text) -> str:
    return " ".join(str(text or "").split())


def _tail_ops(subs: list[dict], limit: int = 2) -> list[str]:
    """取各子用例到达轨迹的末步操作，去重限条数。

    渲染 operType + xpath + bounds；轨迹无 text 时补屏幕序位标注（xpath 的
    ListItem/GridItem 下标，嵌套列表取最内层——即实际点击所在列表）或
    “无文本回传”。序位与 text 是条目身份的两条线索：序位可结合源码展示
    顺序推导实际点击的数据条目，推导不出即“内容身份未核实”。
    """
    seen: list[str] = []
    for sub in subs:
        infos = (sub.get("extInfos") or {}) if isinstance(sub, dict) else {}
        ops = infos.get("graphCompressOper") or []
        if not isinstance(ops, list) or not ops:
            continue
        last = ops[-1]
        if not isinstance(last, dict):
            continue
        xpath = last.get("xpath") or ""
        text = _norm_ws(last.get("text"))
        label = f"{last.get('operType') or ''} {xpath}".strip()
        bounds = _norm_ws(last.get("bounds"))
        if bounds:
            label += f" bounds={bounds}"
        if text:
            label += f'（"{text}"）'
        else:
            indexes = _LIST_INDEX_RE.findall(xpath)
            if indexes:
                index = int(indexes[-1])
                label += f"（列表第 {index + 1} 项，0 基下标 {index}，无文本回传）"
            else:
                label += "（无文本回传）"
        if label not in seen:
            seen.append(label)
    return seen[:limit]


_LIST_INDEX_RE = re.compile(r"(?:ListItem|GridItem)\[(\d+)\]")


# ---------------------------------------------------------------------------
# 摘要生成
# ---------------------------------------------------------------------------

def build_summary(task_dir: Path, project_root: str | None) -> tuple[str, dict]:
    problems_path = task_dir / "problems.json"
    problems: list = []
    if problems_path.exists():
        problems = extract_payload(load_json_file(problems_path, "[cloud-xpath]")) or []
    if not isinstance(problems, list):
        problems = []

    details: dict[str, dict] = {}
    for path in sorted(task_dir.glob("detail-*.json")):
        task_id = path.stem[len("detail-"):]
        data = extract_payload(load_json_file(path, "[cloud-xpath]")) or {}
        if isinstance(data, dict):
            details[task_id] = data

    xpath_by_task: dict[str, tuple[dict, dict]] = {}
    for path in sorted(task_dir.glob("xpath-*.json")):
        task_id = path.stem[len("xpath-"):]
        data = extract_payload(load_json_file(path, "[cloud-xpath]")) or {}
        if isinstance(data, dict):
            xpath_by_task[task_id] = index_subcases(data)

    shots_by_task = index_shots_by_task(details)
    messages_by_task = index_messages_by_task(details)
    route_index = RouteIndex(project_root)

    stats = {"rules": 0, "ignored": 0, "joined": 0, "missing": 0, "pages": 0,
             "pagesResolved": 0, "xpathTasks": len(xpath_by_task)}
    lines: list[str] = []
    lines.append(f"# 云测试问题定位摘要（taskGroupId {task_dir.name}）")
    lines.append("")
    lines.append("> 由 cloud-xpath.py 依据 xpath/problems/detail 关联生成；供页面定位与")
    lines.append("> SPEC/decisions 写入使用。组件与轨迹坐标均为设备物理像素；“页面线索”是")
    lines.append("> 检测前后页面状态，以源码核实为准；“列表第 N 项”为屏幕序位（依据结构")
    lines.append("> 下标），内容身份未回传，须结合源码展示顺序推导；两者均不得直接当作结论。")
    lines.append("")

    for problem in problems:
        rule = problem.get("ruleNumber") or ""
        level = RULE_LEVEL_NAMES.get(str(problem.get("ruleLevel")), str(problem.get("ruleLevel") or ""))
        name = problem.get("useCaseCn") or problem.get("useCase") or ""
        stats["rules"] += 1
        lines.append(f"## 规则 {rule} {name} — {level}（{problem.get('count', 0)} 次）")
        lines.append("")

        if rule in IGNORED_RULES:
            stats["ignored"] += 1
            lines.append(f"> 本规则按契约不建 Issue（{IGNORED_RULES[rule]}）：不进入页面定位与")
            lines.append("> 待定位记录，也不进入 SPEC 与验证计划；云测试报告仍如实展示原始命中。")
            lines.append("")
            continue

        joined_all, missing_all = join_subcases(problem, shots_by_task, messages_by_task, xpath_by_task)
        stats["joined"] += len(joined_all)
        stats["missing"] += len(missing_all)

        # 命中页面全集（跨设备去重）：Issue.pages 只是验收子集，全集供 evidence 使用
        inventory: list[str] = []
        for sub in (j["sub"] for j in joined_all):
            infos = sub.get("extInfos") or {}
            for key in ("pageOperateBefore", "pageOperateAfter"):
                compact = _compact_page(infos.get(key))
                if compact != "未记录" and compact not in inventory:
                    inventory.append(compact)
        if inventory:
            lines.append(f"- 命中页面全集（跨设备去重，{len(inventory)} 页）：{'、'.join(inventory)}")
        else:
            lines.append("- 命中页面全集：无（子用例未记录页面）")

        for task in problem.get("errorTask") or []:
            task_id = str(task.get("taskId") or "")
            device = task.get("deviceInfo") or {}
            device_kind = device.get("deviceKind")
            positions = task.get("errorPositions") or []
            joined = [j for j in joined_all if j["taskId"] == task_id]
            missing = [m for m in missing_all if m[0] == task_id]

            lines.append(f"### {device.get('displayName') or device.get('typeAlias') or task_id}"
                         f"（{device.get('model') or ''} · {device.get('resolution') or ''}"
                         f" · taskId {task_id}）")
            lines.append("")
            pos_text = "、".join(str(p) for p in positions)
            note = f"（关联 {len(joined)}/{len(positions)}" + \
                   (f"；未关联：{'、'.join(str(p) for _, p in missing)}，xpath 数据缺口" if missing else "") + "）"
            lines.append(f"- 证据位置：{pos_text or '-'}{note}")

            if task_id not in xpath_by_task:
                lines.append("- 无 xpath 数据，按规则推断定位。")
                lines.append("")
                continue

            # 页面线索：before/after 全部列出，反查源码
            page_refs: list[str] = []
            for sub in (j["sub"] for j in joined):
                infos = sub.get("extInfos") or {}
                for key in ("pageOperateBefore", "pageOperateAfter"):
                    value = infos.get(key)
                    if isinstance(value, str) and value not in page_refs:
                        page_refs.append(value)
            if page_refs:
                lines.append("- 页面线索：")
                for ref in page_refs:
                    stats["pages"] += 1
                    parsed = parse_page_ref(ref)
                    if parsed is None:
                        lines.append(f"  - {ref}（页面未记录）")
                        continue
                    kind, qualifier, page_name = parsed
                    file, note = route_index.resolve(kind, qualifier, page_name)
                    stats["pagesResolved"] += 1 if file else 0
                    if file:
                        lines.append(f"  - {ref} → `{file}`（{note}）")
                    else:
                        lines.append(f"  - {ref}（{note}）")
            else:
                lines.append("- 页面线索：无（子用例未记录页面）")

            # 问题组件聚类
            observations: list[dict] = []
            for j in joined:
                infos = j["sub"].get("extInfos") or {}
                fold = _fold_state(j["sub"].get("position") or "", device_kind)
                pages = _page_pair(infos)
                for comp in infos.get("issueComponents") or []:
                    if not isinstance(comp, dict):
                        continue
                    observations.append({
                        "type": comp.get("type"),
                        "bounds": comp.get("location"),
                        "fold": fold,
                        "errorMsg": _norm_ws(comp.get("errorMsg")),
                        "pages": pages,
                    })
            clusters = cluster_components(observations)
            if clusters:
                lines.append(f"- 问题组件（聚类后 {len(clusters)} 组）：")
                for cluster in clusters:
                    bits = [f"观测 {cluster['count']} 次"]
                    if cluster["folds"]:
                        bits.append("/".join(cluster["folds"]))
                    if cluster["pagePairs"]:
                        pages_text = "、".join(f"{b} → {a}" for b, a in cluster["pagePairs"][:3])
                        bits.append(f"页面 {pages_text}")
                    lines.append(f"  - {cluster['type']} bounds=[{','.join(str(int(v)) for v in cluster['bounds'])}]"
                                 f"（{' · '.join(bits)}）")
                    for msg in cluster["msgs"][:2]:
                        lines.append(f"    - {msg}")
            elif joined:
                lines.append("- 问题组件：子用例无 issueComponents（仅页面线索可用）。")

            traces = _tail_ops([j["sub"] for j in joined])
            if traces:
                lines.append("- 到达轨迹（末步）：" + "；".join(f"`{t}`" for t in traces))
            lines.append("")

        lines.append("")

    footer = (f"\n---\n生成时间 {datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')}"
              f" · 摘要统计：规则 {stats['rules']}（不建 Issue {stats['ignored']}），"
              f"证据 {stats['joined']} 关联成功"
              f"/{stats['missing']} 缺口，页面 {stats['pagesResolved']}/{stats['pages']} 反查成功"
              f"，xpath 子任务 {stats['xpathTasks']} 个\n")
    return "\n".join(lines).rstrip() + "\n" + footer, stats


def infer_project_root(task_dir: Path) -> str | None:
    """从 `.onemulti/cloud-test/<id>/` 结构上溯工程根。"""
    if task_dir.parent.name == "cloud-test" and task_dir.parent.parent.name == ".onemulti":
        return str(task_dir.parent.parent.parent)
    return None


def main() -> None:
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8", errors="replace")
    parser = argparse.ArgumentParser(description="云测试 xpath 数据问题定位摘要生成器")
    parser.add_argument("task_dir", help="云测试任务组目录 <工程>/.onemulti/cloud-test/<taskGroupId>/")
    parser.add_argument("--project", default=None, help="工程根（默认从任务目录上溯推断）")
    parser.add_argument("--output", default=None, help="输出 Markdown 路径（默认 <task_dir>/xpath-summary.md）")
    args = parser.parse_args()

    task_dir = Path(args.task_dir).resolve()
    if not task_dir.is_dir():
        raise SystemExit(f"[cloud-xpath] 目录不存在: {task_dir}")
    if not list(task_dir.glob("xpath-*.json")):
        print(f"[cloud-xpath] 目录无 xpath-*.json，无需生成定位摘要: {task_dir}")
        return
    if not (task_dir / "problems.json").exists():
        print(f"[cloud-xpath] 目录缺少 problems.json，无问题需要定位: {task_dir}")
        return

    project_root = args.project or infer_project_root(task_dir)
    markdown, stats = build_summary(task_dir, project_root)

    out_path = Path(args.output).resolve() if args.output else task_dir / "xpath-summary.md"
    out_path.parent.mkdir(parents=True, exist_ok=True)
    with out_path.open("w", encoding="utf-8") as fh:
        fh.write(markdown)
    print(f"[cloud-xpath] 定位摘要已生成: {out_path}")
    print(f"[cloud-xpath] 关联统计：规则 {stats['rules']}（不建 Issue {stats['ignored']}），"
          f"证据关联 {stats['joined']}/{stats['joined'] + stats['missing']}"
          f"，页面反查 {stats['pagesResolved']}/{stats['pages']}"
          f"（工程根 {project_root or '未提供，页面未反查'}）")


if __name__ == "__main__":
    try:
        main()
    except SystemExit as exc:
        if str(exc).startswith("[cloud-xpath]"):
            print(exc, file=sys.stderr)
            sys.exit(2)
        raise
