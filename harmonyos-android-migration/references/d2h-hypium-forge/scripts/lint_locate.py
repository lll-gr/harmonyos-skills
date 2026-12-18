#!/usr/bin/env python3
"""lint_locate.py — 脚本定位方式自检门禁（铁律①的执行期强制）。

统计 testcases/*.py 的定位调用（id_click 等 BY.key 原语 vs text_click/click_text），
text 定位占比超阈值（默认 20%）即 FAIL 并列出改写建议（ids.json 有映射优先）。
写完脚本后必须先过本门禁再执行。

用法: python3 lint_locate.py --dir testcases [--ids ids.json] [--threshold 20]
"""
import argparse
import glob
import json
import os
import re
import sys

KEY_PRIMS = r'\bid_click\(|BY\.key\('
TEXT_PRIMS = r'\btext_click\(|\bclick_text\(|BY\.text\((?![^)]*CONTAINS)|find_component\(\s*BY\.text'


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--dir', required=True)
    ap.add_argument('--ids', default=None)
    ap.add_argument('--threshold', type=int, default=20)
    args = ap.parse_args()
    ids = {}
    if args.ids and os.path.exists(args.ids):
        ids = json.load(open(args.ids, encoding='utf-8'))
    total_key = total_text = 0
    offenders = []
    for p in sorted(glob.glob(os.path.join(args.dir, 'TC*.py'))):
        src = open(p, encoding='utf-8').read()
        k = len(re.findall(KEY_PRIMS, src))
        t = len(re.findall(TEXT_PRIMS, src))
        total_key += k
        total_text += t
        if t > k:
            hint = ''
            m = re.findall(r'(?:text_click|click_text)\(\s*d\s*,\s*[\'"]([^\'"]+)[\'"]', src)
            mapped = [f"{x} → {ids[x]}" for x in m if x in ids][:3]
            if mapped:
                hint = ' | ids.json 有映射: ' + '; '.join(mapped)
            offenders.append(f"{os.path.basename(p)}: key={k} text={t}{hint}")
    total = total_key + total_text
    pct = round(total_key / total * 100) if total else 100
    print(f"定位统计: BY.key={total_key} / text={total_text} → key 占比 {pct}%（阈值 ≥{100 - args.threshold}%）")
    if offenders:
        print(f"text 主导的脚本 {len(offenders)} 个：")
        for o in offenders[:15]:
            print('  -', o)
    if total and pct < 100 - args.threshold:
        print(f"✗ FAIL：text 定位占比 {100 - pct}% > {args.threshold}% —— 须把 ids.json 有映射的 text_click 改写为 id_click 后重过门禁")
        sys.exit(1)
    print('✓ PASS')
    sys.exit(0)


if __name__ == '__main__':
    main()
