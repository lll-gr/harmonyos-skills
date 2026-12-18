#!/usr/bin/env python3
"""validate_scenarios.py — 场景库质量门禁（下游唯一基础的准入校验）。

校验规则（不通过进 scenarios_blocker.md，禁止进入用例生成）：
  1. 必备字段：id / name / desc / converted / test_intent
  2. 可观察业务效果：desc 须含效果关键词（新增/删除/…），纯导航词（进入/打开/跳转XX页）
     且无效果词 = 拦截
  3. 入口可定位：page_path 或前置路径字段存在（深层链路须写明）
  4. converted=false 必须带 reason（未迁移/能力缺失/暂不测试）
  5. 行为预期依据：source_ref / spec_ref 至少其一（默认值/联动从源码或规格推导）

用法: python3 validate_scenarios.py scenarios.json [--out scenarios_blocker.md]
退出码：0=全过（或仅警告）；1=存在 blocker。
"""
import argparse
import json
import re
import sys

REQUIRED = ['id', 'name', 'desc', 'converted', 'test_intent']
EFFECT_WORDS = ['新增', '删除', '修改', '保存', '收藏', '取消', '成功', '失败', '提示',
                '计数', '状态', '切换', '变为', '出现', '消失', '显示', '回显', '+1', '变更为']
NAV_ONLY = re.compile(r'^(进入|打开|跳转|前往|查看)[^，。]{1,12}(页|面|界面)$')
INTENTS = ('资源渲染', '功能交互', '配置生效', '导航流转', '状态机', '数据输入')


def check(sc):
    bid = sc.get('id', '?')
    errs, warns = [], []
    for f in REQUIRED:
        if not str(sc.get(f, '')).strip():
            errs.append(f'缺必备字段 {f}')
    desc = str(sc.get('desc', ''))
    if desc:
        if NAV_ONLY.match(desc.strip()):
            errs.append('desc 纯导航无可观察效果（"进入XX页"不是业务效果）')
        elif not any(w in desc for w in EFFECT_WORDS):
            errs.append(f'desc 无效果关键词（须含 {"/".join(EFFECT_WORDS[:6])}… 之一）')
    if not (sc.get('page_path') or sc.get('precond_pages') or '前置' in desc or '路径' in desc):
        warns.append('入口路径未标注（深层链路须在 desc 写前置路径）')
    if sc.get('converted') is False and not str(sc.get('reason', '')).strip():
        errs.append('converted=false 必须带 reason（未迁移/能力缺失/暂不测试）')
    if not (sc.get('source_ref') or sc.get('spec_ref') or sc.get('evidence')):
        warns.append('行为预期无源码/规格依据标注（默认值/联动禁直觉推断）')
    ti = str(sc.get('test_intent', ''))
    if ti and not any(t in ti for t in INTENTS):
        errs.append(f'test_intent 非法 "{ti}"')
    return bid, errs, warns


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('scenarios')
    ap.add_argument('--out', default='scenarios_blocker.md')
    args = ap.parse_args()
    try:
        scenes = json.load(open(args.scenarios, encoding='utf-8'))
    except Exception as e:
        print(f'✗ scenarios.json 解析失败: {e}')
        sys.exit(1)
    if not scenes:
        print('✗ 场景库为空——空库不允许生成用例（空跑=伪覆盖）')
        sys.exit(1)

    lines = ['# 场景库 Blocker（未通过质量门禁，禁止进入用例生成）', '']
    n_err = n_warn = 0
    for sc in scenes:
        bid, errs, warns = check(sc)
        for e in errs:
            lines.append(f'- **BLOCKER** {bid}: {e}')
        for w in warns:
            lines.append(f'- ⚠ {bid}: {w}')
        n_err += len(errs)
        n_warn += len(warns)
    print(f'场景库校验: {len(scenes)} 场景 | {n_err} blocker / {n_warn} 警告')
    if n_err:
        open(args.out, 'w', encoding='utf-8').write('\n'.join(lines) + '\n')
        print(f'→ {args.out}（blocker 场景退回宿主 agent 修复）')
        sys.exit(1)
    print('✓ 全部通过（警告项自行斟酌）')


if __name__ == '__main__':
    main()
