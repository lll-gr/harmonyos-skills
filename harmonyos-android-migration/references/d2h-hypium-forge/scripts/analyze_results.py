#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""失败结果机械分类器（EXPERIENCE-LIB EXEC-011/012 的落地）。

输入 run_direct.py / run_parallel.py 产出的 results*.json，结合 cases.json 与
runtime_pages.json，把每条失败归入证据明确的簇，并对门禁疑似簇给出 BLOCKED-GATE
改判建议（最终改判仍需 hilog 路由日志确认，分类器只做候选提名）。

分类规则（按优先级）：
  DEVICE        设备连接类错误（Fail to get device / connector）——环境问题，非用例问题
  DESIGN-ERROR  断言文本在 runtime_pages 任何页都找不到——用例引用了采集期不存在的文本
  NAV-CONTEXT-LOSS 断言文本存在、但只出现在其他页（常见于我的域门禁：执行时入口点击
                无路由，页面停在母页导致目标文本缺失）；若文本所在页含门禁标记词
                （关联账户/登录/充值）标 gate_suspect=True
  ASSERT-FAIL   文本存在于本页上下文，属状态断言失败（数据/时序问题），需人工看截图

用法:
  python3 analyze_results.py --results results.json --cases cases.json \
      [--runtime-pages runtime_pages.json] [--out analysis.md] [--reclassify]
"""
import argparse
import json
import os
import re
import sys
from collections import Counter

GATE_MARKERS = ('关联账户', '登录', '充值', '绑定手机', '实名')

TEXT_NOT_FOUND = re.compile(r'text not found[:：]\s*(.+?)(?:\s*\||$)')


def load(path):
    if not path or not os.path.exists(path):
        return None
    with open(path, encoding='utf-8') as f:
        return json.load(f)


def build_text_index(runtime_pages):
    """文本 → 出现过的页 key 列表；同时返回 页 key → texts 反查表。"""
    idx, by_page = {}, {}
    for p in runtime_pages or []:
        by_page[p['key']] = p.get('texts', [])
        for t in p.get('texts', []):
            idx.setdefault(t, []).append(p['key'])
    return idx, by_page


def classify_one(res, case, text_idx, by_page):
    """返回 (cluster, detail_dict)。"""
    msg = str(res.get('msg', ''))

    if 'Fail to get device' in msg or 'connector' in msg:
        return 'DEVICE', {'reason': '设备连接失败', 'device': res.get('device', '')}

    m = TEXT_NOT_FOUND.search(msg)
    if not m:
        return 'ASSERT-FAIL', {'reason': msg[:120] or '无消息'}

    text = m.group(1).strip()
    pages = text_idx.get(text) if text_idx else None
    if pages is None:
        return 'UNKNOWN', {'reason': '无 runtime_pages 证据，无法定位文本', 'text': text}
    if not pages:
        return 'DESIGN-ERROR', {'reason': '断言文本不在任何采集页中', 'text': text}

    # 门禁疑似：文本所在页含门禁标记词（关联账户/登录/充值等，可按工程扩展）
    gate = any(any(g in t for g in GATE_MARKERS) for t in by_page.get(pages[0], []))
    return 'NAV-CONTEXT-LOSS', {
        'reason': '文本存在于采集页但执行时未出现（导航/门禁上下文丢失）',
        'text': text,
        'pages': pages,
        'gate_suspect': gate,
    }


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--results', required=True)
    ap.add_argument('--cases', default=None)
    ap.add_argument('--runtime-pages', default=None)
    ap.add_argument('--out', default=None)
    ap.add_argument('--reclassify', action='store_true',
                    help='输出改判后的 results 文件（BLOCKED-GATE 候选仍标 FAIL，仅附注）')
    args = ap.parse_args()

    results = load(args.results) or []
    cases = {c['id']: c for c in (load(args.cases) or [])}
    runtime_pages_cache = load(args.runtime_pages) or []
    text_idx, by_page = build_text_index(runtime_pages_cache)

    rows = []
    counter = Counter()
    for res in results:
        status = res.get('status')
        if status == 'PASS':
            continue
        case = cases.get(res.get('case', '').replace('_case', ''), {})
        cluster, detail = classify_one(res, case, text_idx, by_page)
        counter[cluster] += 1
        rows.append({'case': res.get('case'), 'status': status,
                     'cluster': cluster, **detail,
                     'title': case.get('title', ''), 'dur': res.get('dur')})

    total = len(results)
    passed = sum(1 for r in results if r.get('status') == 'PASS')
    lines = [
        f'# 失败分类报告 — {os.path.basename(args.results)}',
        '',
        f'总计 {total} 条：PASS {passed} / 失败 {len(rows)}',
        '',
        '## 簇分布',
        '',
    ]
    for c, n in counter.most_common():
        lines.append(f'- **{c}**: {n}')
    lines += ['', '## 明细', '']
    for r in rows:
        gate = ' ⚠️门禁疑似(BLOCKED-GATE 候选，需 hilog 确认)' if r.get('gate_suspect') else ''
        pages = f"（文本所在页: {', '.join(r['pages'])}）" if r.get('pages') else ''
        lines.append(f"- `{r['case']}` **{r['cluster']}**{gate} — {r.get('title','')}：{r.get('reason','')}"
                     + (f" `{r.get('text','')}`{pages}" if r.get('text') else ''))
    lines += [
        '',
        '## 处置建议',
        '',
        '- DEVICE：环境问题，重跑即可，不计用例失败',
        '- DESIGN-ERROR：回 cases.json 修正 target（引用 runtime_pages 中真实存在的文本）',
        '- NAV-CONTEXT-LOSS：先 `probe.py hilog JSAPP 800` 查目标入口点击是否有路由事件——无事件即 EXEC-011 门禁，改判 BLOCKED-GATE；有事件则 `probe.py tree --grep <入口文案>` 查 Tab 切换/back 链（EXEC-012）',
        '- ASSERT-FAIL：看截图核状态，属数据/时序断言失败；定案用 `probe.py db-pull <pkg>` + `probe.py db-sql <db> "<sql>"` 对照业务落库（Grit 实证有效）',
        '',
        '## 下一步命令（照抄执行，禁直接 --all）',
        '',
        '```bash',
        '# DEVICE → 环境恢复后: run_direct.py --retry-failed',
        '# DESIGN-ERROR → probe.py find <id> / ids 核对（ids.json vs 运行时）',
        '# 修复验证 → run_direct.py --case <失败用例>（调试期可 FORGE_WAIT_SCALE=0.5 加速失败复现）',
        '# 修产品码后 → run_direct.py --retry-failed（范围回归自动收窄）',
        '```',
    ]

    report = '\n'.join(lines)
    print(report)
    if args.out:
        with open(args.out, 'w', encoding='utf-8') as f:
            f.write(report + '\n')
        print(f'\n[written] {args.out}')
    if args.reclassify:
        out_path = re.sub(r'\.json$', '', args.results) + '.classified.json'
        merged = []
        rowmap = {r['case']: r for r in rows}
        for res in results:
            r = rowmap.get(res.get('case'))
            if r:
                res = dict(res, cluster=r['cluster'],
                           gate_suspect=bool(r.get('gate_suspect')))
            merged.append(res)
        with open(out_path, 'w', encoding='utf-8') as f:
            json.dump(merged, f, ensure_ascii=False, indent=1)
        print(f'[written] {out_path}')


if __name__ == '__main__':
    main()
