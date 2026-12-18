# -*- coding: utf-8 -*-
"""annotate_decisions.py -- 断点标注副本生成（v2.3.1 管线资产）。

读开发侧 decisions.json，产出加 breakpoint 声明的副本（decisions.breakpoint.json），
原文件零改动。测试流程的 decisions 实际输入一律为副本（SKILL 阶段 1 双线路共用）。

断点推导规则（确定性，逐条留痕）：
  R1 check 文本句首 ^(sm|md|lg|xl)\\s*[下档] → 该档
  R2 check 文本含 (sm|md|lg|xl)\\s*(?:宽度)?窗口 → 该档（如「lg 宽度窗口下」「lg 窗口下」）
  R3 checkId 后缀 -(sm|md|lg|xl)$ → 该档
  R4 家族词 → foldKind（上游无该字段，纯文本探测；仅折叠家族形态回填）：三折 → trifold；阔折 → wide
  R5 状态词回填（仅上游字段缺失时，字段优先；各维度固定顺序首命中）：
     foldState/foldKind 仅折叠家族（foldable/fold-* 复合）回填——phone/tablet 文本中的
     姿态词多为共享档位语境（如「sm（直板/折叠态）」），回填会构成非法声明；
     orientation 全形态回填：
     foldState：折叠态|外屏 → folded；全展|完全展开|全屏 → full；展开态|内屏|双屏 → expanded
     orientation：横屏|横置|landscape → landscape；竖屏|竖置|portrait → portrait
  断点无匹配 → 不加声明（走生成侧 v2.3.2 家族态表的形态默认档；预期仅包装类检查）

不变量：
  - 只写 --out，源 decisions.json 零触碰（--out 与源同路径 → exit 1）；
  - 确定性、幂等（同输入同输出），每次运行无条件重生成（单跑模式副本永远新鲜）；
  - 源缺失 / 不可解析 / 顶层非对象 / issues 缺失或为空 → exit 1（stderr 指明原因）；
  - 其他结构性违规（非对象条目、非字符串字段等）同样 exit 1，不抛 traceback
    （与 generate_cases main 同款兜底；check 为 null 按无文案处理，schema 硬校验归生成器）。

用法：
  python annotate_decisions.py --decisions <工程>/.onemulti/decisions.json \\
      [--out <副本路径>]        # 缺省 = 源文件同目录 decisions.breakpoint.json
      [--audit-json <路径>]     # 缺省仅 stdout 逐条审计
"""
import argparse
import json
import os
import re
import sys
from copy import deepcopy
from pathlib import Path

R1 = re.compile(r"^(sm|md|lg|xl)\s*[下档]")
R2 = re.compile(r"(sm|md|lg|xl)\s*(?:宽度)?窗口")
R3 = re.compile(r"-(sm|md|lg|xl)$")

R4_TRIFOLD = re.compile(r"三折")
R4_WIDE = re.compile(r"阔折")
R5_FOLDED = re.compile(r"折叠态|外屏")
R5_FULL = re.compile(r"全展|完全展开|全屏")
R5_EXPANDED = re.compile(r"展开态|内屏|双屏")
R5_LANDSCAPE = re.compile(r"横屏|横置|landscape")
R5_PORTRAIT = re.compile(r"竖屏|竖置|portrait")

AUDIT_KEYS = ("issueId", "checkId", "form", "foldState", "orientation", "foldKind", "breakpoint", "result")


def annotate(doc):
    """对已解析的 decisions 文档做断点/家族/姿态标注，返回 (副本文档, 审计行列表)。"""
    out = deepcopy(doc)
    audit = []
    for issue in out["issues"]:
        for v in issue.get("verification", []) or []:
            check, cid = v.get("check") or "", v.get("checkId") or ""
            form = v.get("form") or ""
            base = {"fold": "foldable", "phone": "phone", "tablet": "tablet"}.get(form.split("-")[0], form)
            fold_family = base == "foldable"
            m = R1.match(check) or R2.search(check) or R3.search(cid)
            if m:
                v["breakpoint"] = m.group(1)
            filled = []
            if fold_family and not v.get("foldKind"):  # R4：上游无该字段；纯文本探测（仅折叠家族）
                if R4_TRIFOLD.search(check):
                    v["foldKind"] = "trifold"
                elif R4_WIDE.search(check):
                    v["foldKind"] = "wide"
                if "foldKind" in v:
                    filled.append("foldKind")
            if fold_family and not v.get("foldState"):  # R5：仅字段缺失时回填；固定顺序首命中
                # 仅折叠家族回填：phone/tablet 条目文本中的姿态词描述的是共享档位语境
                # （如「sm（直板/折叠态）」），回填会构成非法声明（validate 仅 foldable 可声明）
                if R5_FOLDED.search(check):
                    v["foldState"] = "folded"
                elif R5_FULL.search(check):
                    v["foldState"] = "full"
                elif R5_EXPANDED.search(check):
                    v["foldState"] = "expanded"
                if "foldState" in v:
                    filled.append("foldState")
            if not v.get("orientation"):
                if R5_LANDSCAPE.search(check):
                    v["orientation"] = "landscape"
                elif R5_PORTRAIT.search(check):
                    v["orientation"] = "portrait"
                if "orientation" in v:
                    filled.append("orientation")
            audit.append({"issueId": issue.get("issueId"), "checkId": cid,
                          "form": v.get("form"), "foldState": v.get("foldState"),
                          "orientation": v.get("orientation"), "foldKind": v.get("foldKind"),
                          "breakpoint": m.group(1) if m else None,
                          "result": "annotated" if m else "form-default fallback",
                          "textFilled": filled})
    return out, audit


def main(argv=None):
    parser = argparse.ArgumentParser(
        description="读 decisions.json 产出断点标注副本（源文件零改动）")
    parser.add_argument("--decisions", type=Path, required=True,
                        help="开发侧 decisions.json 路径")
    parser.add_argument("--out", type=Path, default=None,
                        help="副本输出路径（缺省 = 源同目录 decisions.breakpoint.json）")
    parser.add_argument("--audit-json", type=Path, default=None,
                        help="逐条审计落盘路径（可选；缺省仅 stdout）")
    args = parser.parse_args(argv)

    src = args.decisions
    try:
        if not src.is_file():
            print(f"decisions 源缺失：{src}", file=sys.stderr)
            return 1
        try:
            doc = json.loads(src.read_text(encoding="utf-8"))
        except (json.JSONDecodeError, UnicodeDecodeError) as exc:
            print(f"decisions 源不可解析：{exc}", file=sys.stderr)
            return 1
        if not isinstance(doc, dict):
            print("decisions 顶层不是对象", file=sys.stderr)
            return 1
        issues = doc.get("issues")
        if not isinstance(issues, list) or not issues:
            print("decisions.issues 缺失或为空", file=sys.stderr)
            return 1

        out, audit = annotate(doc)
        dst = args.out or src.parent / "decisions.breakpoint.json"
        same_path = os.path.normcase(str(dst.resolve())) == os.path.normcase(str(src.resolve()))
        if same_path:
            print("副本输出不能与 decisions 源同路径（源零触碰）", file=sys.stderr)
            return 1
        dst.parent.mkdir(parents=True, exist_ok=True)
        dst.write_text(json.dumps(out, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

        for row in audit:
            print("  " + " | ".join(str(row[k]) for k in AUDIT_KEYS))
        n_ann = sum(1 for r in audit if r["result"] == "annotated")
        print(f"\n共 {len(audit)} 条：标注 {n_ann} / 形态默认 {len(audit) - n_ann} → {dst}")
        if args.audit_json:
            args.audit_json.write_text(
                json.dumps(audit, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
            print(f"审计落盘：{args.audit_json}")
        return 0
    except Exception as exc:
        print(str(exc), file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
