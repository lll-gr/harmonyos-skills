#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""upgrade_asserts.py — 存量用例断言批量升级（EXEC-041）。

目标：把「仅 exist」的用例批量升级为值级断言，让存量测试具备发现能力。

升级规则（保守机械，不造新值——只把已有期望变强）：
  R1  expect:"exist" + 文本型 target（非 snake_case id）→ expect:"equals"（同 target）
      理由：equals 是 EQUALS 精确匹配，能抓 CONTAINS 命中的前缀污染（❄️Gallery 类）
  R2  expect:"exist" + key 型 target → 保留（页面锚点合法），但在用例末尾若
      仍无值级断言，追加 count 断言（target=该 key，value=1，唯一性）
  R3  absent/checked 等已是值级，不动
  每次升级在 note 里追加留痕（防驯化审计）。

用法: python3 upgrade_asserts.py [--cases cases.json] [--dry-run]
"""
import argparse
import json
import re

ID_LIKE = re.compile(r'^(tc_[a-z0-9_]+|[a-z][a-z0-9]*(_[a-z0-9]+)+|line\d+:\w+)$')


def upgrade(cases, dry=False):
    changed = 0
    for c in cases:
        has_value = any(s.get('expect') in
                        ('equals', 'absent', 'text', 'text_contains', 'count',
                         'below', 'checked', 'unchecked', 'enabled', 'disabled', 'toast')
                        for s in c.get('steps', []))
        for s in c.get('steps', []):
            if s.get('expect') != 'exist':
                continue
            t = str(s.get('target', ''))
            if t and not ID_LIKE.match(t):
                # R1: 文本期望 → 精确
                s['expect'] = 'equals'
                c.setdefault('note', '')
                c['note'] += f"[断言升级R1 exist→equals: {t[:20]}]"
                changed += 1
            elif t and ID_LIKE.match(t):
                # R2: key 锚点保留，仅当全例无值级时补 count
                if not has_value and s is c['steps'][-1]:
                    c['steps'].append({'action': '断言升级R2:控件唯一性', 'target': t,
                                       'expect': 'count', 'value': '1'})
                    c['note'] = (c.get('note', '') + f"[断言升级R2 补count: {t[:20]}]")
                    changed += 1
    return changed


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--cases', default='cases.json')
    ap.add_argument('--dry-run', action='store_true')
    args = ap.parse_args()
    cases = json.load(open(args.cases, encoding='utf-8'))
    n = upgrade(cases, args.dry_run)
    if args.dry_run:
        print(f'[dry-run] 将升级 {n} 处')
    else:
        json.dump(cases, open(args.cases, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
        print(f'[written] 升级 {n} 处 → {args.cases}')


if __name__ == '__main__':
    main()
