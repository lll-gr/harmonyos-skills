#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""assert_audit.py — 断言强度审计（按场景测试目的选型，EXEC-045 修订）。
功能交互类场景必须有效果断言（EFFECT_LEVEL）；资源渲染类的 exist 合法——审计标记 vacuous
的含义是"无任何值级断言"，由评审结合场景类型判断是否无效（非一刀切反 exist）。

扫描 cases.json，按「能否发现问题」给每条用例的断言分级评分：

  0 分（锚点级）  exist          —— 只证"页面活着"，不能证"功能对"
  1 分（值级）    equals/absent/text/text_contains/count/below/checked/
                  unchecked/enabled/disabled/toast
  特殊           无断言步骤（纯点击链）= 0 分

判定：
  strong   值级断言 >= 2 且覆盖至少 2 个不同维度（如 值+计数）
  weak     值级断言 >= 1
  vacuous  全部 exist 或无断言 —— 「断言强度不足」，评审红灯

用法（.hypium_forge 目录）:
  python3 assert_audit.py [--cases cases.json] [--out assert_audit.md]
"""
import argparse
import json
import os

VALUE_LEVEL = {'equals', 'absent', 'text', 'text_contains', 'count', 'below',
               'checked', 'unchecked', 'enabled', 'disabled', 'toast'}
# 效果断言（2026-09-29 合并强化）：直接证明"功能发生了"的维度
EFFECT_LEVEL = {'text', 'text_contains', 'count', 'checked', 'unchecked',
                'absent', 'toast', 'below'}
DIMS = {
    'equals': '精确文本', 'absent': '反向', 'text': '值', 'text_contains': '值包含',
    'count': '计数', 'below': '几何', 'checked': '开关态', 'unchecked': '开关态',
    'enabled': '可用态', 'disabled': '可用态', 'toast': 'Toast',
}


def audit_case(case):
    """返回 (score, dims, detail_rows)。"""
    score, dims, rows = 0, set(), []
    effect_flags = set()
    for s in case.get('steps', []):
        e = s.get('expect')
        if not e:
            rows.append((s.get('action', ''), '无断言(动作)', 0))
            continue
        if e in VALUE_LEVEL:
            score += 1
            dims.add(DIMS[e])
            if e in EFFECT_LEVEL:
                effect_flags.add(e)
            rows.append((s.get('action', ''), e, 1))
        else:
            rows.append((s.get('action', ''), e, 0))
    has_effect = any(e in EFFECT_LEVEL for e in effect_flags)
    if score == 0:
        verdict = 'vacuous'
    elif not has_effect:
        verdict = 'weak'          # 有值级但无效果断言（纯存在性/可达组合）
    elif score < 2 or len(dims) < 2:
        verdict = 'weak'
    else:
        verdict = 'strong'
    return score, dims, verdict, rows


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--cases', default='cases.json')
    ap.add_argument('--out', default=None)
    args = ap.parse_args()
    cases = json.load(open(args.cases, encoding='utf-8'))

    stats = {'strong': [], 'weak': [], 'vacuous': []}
    for c in cases:
        score, dims, verdict, _ = audit_case(c)
        stats[verdict].append((c.get('id'), score, sorted(dims)))

    L = [f'# 断言强度审计 — {os.path.basename(os.getcwd())}', '',
         '> 目标是发现问题：exist 只证"页面活着"，值级断言才证"功能对"（EXEC-041）', '',
         f'- strong（值级≥2 且跨≥2 维度）: **{len(stats["strong"])}**',
         f'- weak（值级=1）: **{len(stats["weak"])}**',
         f'- **vacuous（仅 exist/无断言——评审红灯）: {len(stats["vacuous"])}**', '']

    if stats['vacuous']:
        L += ['## 🔴 断言强度不足（须补值级断言后才能过评审）', '']
        for cid, sc, dm in stats['vacuous']:
            L.append(f'- `{cid}`：0 个值级断言——全部 exist/纯点击')
        L.append('')
    if stats['weak']:
        L += ['## 🟡 弱断言（单一值级）', '']
        for cid, sc, dm in stats['weak']:
            L.append(f'- `{cid}`：{sc} 分（{", ".join(dm) or "无"}）')
        L.append('')
    L += ['## ✅ 强断言', '']
    for cid, sc, dm in stats['strong']:
        L.append(f'- `{cid}`：{sc} 分（{", ".join(dm)}）')

    out = '\n'.join(L)
    print(out)
    if args.out:
        open(args.out, 'w', encoding='utf-8').write(out + '\n')
        print(f'\n[written] {args.out}')


if __name__ == '__main__':
    main()
