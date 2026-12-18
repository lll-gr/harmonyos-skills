#!/usr/bin/env python3
"""lint_asserts.py — 断言强度门禁（白盒直写形态，2026-09-29 none 臂对照实证落地）。

背景：none 臂（无 skill）LLM 凭通用能力达成 34% 强断言（hilog 防污染/dump Toast 轮询/
剪贴板），B 线（抄模板）仅 15%——模板能力边界效应。本门禁把下限固化：
  - 强断言步骤占比 ≥ 30%（默认阈值），低于即 FAIL
  - vacuous 用例点名（纯点击链、无任何值级断言）——对应 assert_audit.py 语义（.py 版）

值级断言原语：checked/unchecked/enabled/equals/text_equals/text_absent/toast_text_seen/
hilog_tail(关键字)/pasteboard/剪贴板/_dump_layout 断言性使用/text_contains/count
用法: python3 lint_asserts.py --dir testcases [--threshold 30]
"""
import argparse
import glob
import os
import re
import sys

STRONG_CALLS = re.compile(
    r'\b(checked|unchecked|enabled\(|disabled|text_equals|text_absent|toast_text_seen|'
    r'hilog_clear|hilog_tail|pasteboard|剪贴板|text_contains|find_all_components\s*\(\s*BY\.)'
    r'[^)]*\)|\bchecked\s*\(\s*True\)|assert\s')
STEP_PAT = re.compile(r'^\s*(?:Step\(|step_shot\(|#)', re.M)
ACTION_PAT = re.compile(r'\b(id_click|text_click|click_text|click_tab|id_input|d\.touch|press_back|swipe|scroll_click)\b')


STRONG_STEP_WORDS = ('断言', '校验', 'equals', 'checked', 'absent', 'toast', 'hilog',
                     '剪贴板', 'pasteboard', '包含', '等于', '消失', '翻转为', '已开启', '已关闭',
                     '一致性', '业务数据', '关键字', 'dump')


VALUE_CALLS = re.compile(
    r'\b(text_equals|text_absent|toast_text_seen|hilog_clear|hilog_tail|pasteboard|'
    r'find_all_components|checked\s*\(|asserts?\s*\.|\.assert)')


def audit_file(path):
    """双轨审计（两种白盒写法都覆盖）：
    轨1 Step 结构：Step 描述含值级断言语义词 = 强步骤；
    轨2 无 Step（内联代码）：值级断言调用数 / (值级调用+动作调用) 为强度。"""
    src = open(path, encoding='utf-8').read()
    steps_all = re.findall(r'Step\(\s*"([^"]+)"', src)
    value_calls = len(VALUE_CALLS.findall(src))
    if steps_all:
        strong = sum(1 for t in steps_all if any(w in t.lower() for w in STRONG_STEP_WORDS))
        return len(steps_all), 0, strong, strong > 0 or value_calls > 0
    actions = len(ACTION_PAT.findall(src))
    return value_calls + actions, 0, value_calls, value_calls > 0


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--dir', required=True)
    ap.add_argument('--threshold', type=int, default=30)
    args = ap.parse_args()
    total_steps = total_strong = vacuous = n = 0
    vacuous_list = []
    for p in sorted(glob.glob(os.path.join(args.dir, 'TC*.py'))):
        steps, marks, strong_steps, has_value = audit_file(p)
        n += 1
        total_steps += steps
        total_strong += (strong_steps or marks)
        if not has_value:
            vacuous += 1
            vacuous_list.append(os.path.basename(p))
    pct = round(total_strong / total_steps * 100, 1) if total_steps else 0
    print(f'断言强度: 强断言 {total_strong}/{total_steps} 步 = {pct}%（下限 {args.threshold}%）')
    if vacuous_list:
        print(f'⚠ vacuous 用例（无任何值级断言）{vacuous} 个: {", ".join(vacuous_list[:8])}')
    if n and pct < args.threshold:
        print(f'✗ FAIL：断言强度 {pct}% < {args.threshold}%——按场景目的补值级断言（最佳区间 40~70%）'
              f'（Toast→toast_text_seen；系统事件→hilog 轮询+用例前 hilog_clear；'
              f'状态→checked；文案→text_equals；消失→text_absent）后重检')
        sys.exit(1)
    print('✓ PASS')
    sys.exit(0)


if __name__ == '__main__':
    main()
