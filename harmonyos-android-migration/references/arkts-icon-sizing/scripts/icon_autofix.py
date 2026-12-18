#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""全自动单入口 —— 一次跑完 审计→测量→修复→复审，输出单个机读 JSON，无任何人工 gate。

由调用方或 CI 在输入边界明确时调用；也可直接使用 --apply。

为什么无人工审核也安全：
  尺寸 = 像素 ÷ 密度 是确定性计算；只动「无尺寸 / 单尺寸无 aspectRatio」的 Image，
  绝不碰已带尺寸的；幂等（重复跑第二次 fixed_count=0）；调用者负责保护已有工作区改动。
  动态源图片 / 无 raster 项只记录、不修改，由调用方判断其是否阻塞当前请求。

用法
  python icon_autofix.py --apply --output-json icon_autofix.json
  python icon_autofix.py --apply --android-res <a>/app/src/main/res <a>/base/src/main/res \
      --output-json icon_autofix.json
  python icon_autofix.py --apply --density 3 --output-json icon_autofix.json   # 无 Android 源
"""
import os, json, argparse
import sys
from pathlib import Path

# 允许从本脚本目录直接 import 同级模块
sys.path.insert(0, str(Path(__file__).parent))
from icon_audit import discover_roots, audit
from icon_dims import find_media_dir, build_plan
from icon_fix import apply_fixes


def autofix(android_res, density, apply=True):
    """审计→测量→修复→复审，返回结构化结果 dict。"""
    roots = discover_roots()
    if not roots:
        return {'passed': True, 'skipped': True, 'reason': '未找到 */src/main/ets 根'}
    report = audit(roots)
    media = find_media_dir()
    names = sorted({f['icon'] for f in report['flagged'] if f.get('icon')})
    if media:
        plan, no_raster = build_plan(names, media, android_res, density)
    else:
        plan, no_raster = {}, names
    applied, dynamic = apply_fixes(plan, report, apply=apply)
    # 复审：验证收敛。有 raster 却仍被标记的静态图标 = 异常
    report2 = audit(roots)
    residual = [f for f in report2['flagged']
                if not f['dynamic'] and f.get('icon') in plan]
    return {
        'passed': True,                       # 自愈永不阻断；执行异常时由外层 main 置 False
        'media': media,
        'scanned': report['scanned'],
        'flagged_before': len(report['flagged']),
        'flagged_after': len(report2['flagged']),
        'fixed_count': len(applied),
        'fixed': applied,
        'dynamic_unresolved': dynamic,        # Image(this.foo()) / 三元等，记录不修
        'no_raster_unresolved': no_raster,    # 纯 svg shape / 矢量图，记录不修
        'fill_for_review': report.get('fill', []),
        'residual_static': [{'file': f['file'], 'line': f['line'], 'icon': f['icon']} for f in residual],
        'density_source': ('android-res' if android_res else f'fallback {density}x'),
    }


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--project-root', default='.', help='HarmonyOS 工程根（脚本会 chdir 到此）')
    ap.add_argument('--android-res', nargs='*', default=[], help='Android res 根，用于逐图密度（缺省回退 --density）')
    ap.add_argument('--density', type=float, default=3.0, help='回退密度倍数（默认 3 = xxhdpi）')
    ap.add_argument('--apply', action='store_true', help='落盘（默认 dry-run，仅计算）')
    ap.add_argument('--output-json', required=True, help='结果 JSON 输出路径')
    a = ap.parse_args()

    out_path = Path(a.output_json).resolve()      # chdir 前先解析为绝对路径
    android_res = [str(Path(r).resolve()) for r in a.android_res] or None
    if a.project_root and a.project_root != '.':
        os.chdir(a.project_root)

    try:
        out = autofix(android_res, a.density, apply=a.apply)
    except Exception as e:
        out = {'passed': False, 'error': str(e)}

    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(json.dumps(out, ensure_ascii=False, indent=2), encoding='utf-8')
    brief = {k: out.get(k) for k in ('passed', 'fixed_count', 'dynamic_unresolved', 'density_source', 'skipped', 'error')}
    print(json.dumps({k: v for k, v in brief.items() if v is not None}, ensure_ascii=False))


if __name__ == '__main__':
    main()
