#!/usr/bin/env python3
"""
inject_resource_ids.py — 资源化文案工程的 ID 注入器（DFT-010 场景）。

流程：target 文本 → string.json 资源名 → 全工程搜 $r('app.string.X') 引用点
     → 组件属性链内注入 .id('tc_<file>_<hash>')（幂等，已有 tc_ id 复用）

输出 injected_ids.json（target → id 映射，供脚本生成器消费）
用法: inject_resource_ids.py <harmony_root> <targets_json文件或逗号分隔> [--cases cases.json]
"""
import argparse
import json
import os
import re
import hashlib


def build_res_map(root):
    res_map = {}
    for dp, _d, files in os.walk(root):
        if 'oh_modules' in dp or '/build' in dp or '.testdesign' in dp or '.hypium_forge' in dp:
            continue
        for f in files:
            if f == 'string.json':
                try:
                    for item in json.load(open(os.path.join(dp, f), encoding='utf-8')).get('string', []):
                        res_map.setdefault(item['value'], item['name'])
                except Exception:
                    pass
    return res_map


def collect_src(root):
    out = []
    for dp, _d, files in os.walk(root):
        if 'oh_modules' in dp or '/build' in dp or '.testdesign' in dp or '.hypium_forge' in dp:
            continue
        for f in files:
            if f.endswith('.ets'):
                out.append(os.path.join(dp, f))
    return out


ID_RE = re.compile(r"\.id\('tc_[a-z0-9_]+'\)")


def inject_in_file(sf, rx):
    """在 sf 中找 rx 引用行，属性链内注入 id；返回 (tid or None)。幂等。"""
    src = open(sf, encoding='utf-8', errors='ignore').read()
    lines = src.split('\n')
    for i, ln in enumerate(lines):
        if rx.search(ln):
            seg = '\n'.join(lines[i:i + 12])
            m = ID_RE.search(seg)
            if m:
                return m.group(0)[5:-2]  # 已有 → 复用
            for k in range(i, min(len(lines), i + 10)):
                if re.match(r'^\s*\.[a-zA-Z]', lines[k]):
                    indent = re.match(r'(\s*)', lines[k]).group(1)
                    tid = 'tc_' + os.path.splitext(os.path.basename(sf))[0].lower() + '_' + \
                          hashlib.md5(ln.encode()).hexdigest()[:6]
                    lines.insert(k, f"{indent}.id('{tid}')")
                    open(sf, 'w', encoding='utf-8').write('\n'.join(lines))
                    return tid
    return None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('root')
    ap.add_argument('--cases', help='forge 格式 cases.json（取 target）')
    ap.add_argument('--targets', help='逗号分隔 target 列表（二选一）')
    ap.add_argument('--out', default=None)
    args = ap.parse_args()

    targets = []
    if args.cases:
        for c in json.load(open(args.cases, encoding='utf-8')):
            for s in c.get('steps', []):
                t = s.get('target')
                if t and not t.startswith('请输入') and t != '数量':
                    targets.append(t)
    else:
        targets = args.targets.split(',')
    targets = list(dict.fromkeys(targets))

    res_map = build_res_map(args.root)
    src_files = collect_src(args.root)

    injected, unresolved = {}, []
    for t in targets:
        resname = res_map.get(t)
        tid = None
        if resname:
            rx = re.compile(r"\$r\(\s*['\"]app\.string\." + re.escape(resname) + r"['\"]")
            for sf in src_files:
                tid = inject_in_file(sf, rx)
                if tid:
                    injected[t] = tid
                    break
        if not tid:
            unresolved.append(t)

    out = args.out or os.path.join(args.root, '.hypium_forge', 'injected_ids.json')
    json.dump(injected, open(out, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print(f'资源命中注入: {len(injected)} / 未解析: {len(unresolved)} → {out}')
    for t, tid in sorted(injected.items()):
        print(f'  + {t} → {tid}')
    if unresolved:
        print('未解析（动态文案/图标按钮，脚本走文本/兜底定位）:', unresolved[:15])


if __name__ == '__main__':
    main()
