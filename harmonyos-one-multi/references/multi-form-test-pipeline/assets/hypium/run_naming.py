"""run 根目录命名规范正典 + 入口闸门（v2.5.8；v2.5.9 增补测第五形态；v2.5.13 增补测轮第六形态）。

六形态（轮次即身份，名字只答「何时/何种轮次」，语义从 02/evidence/index 查）：

| 形态 | 通道 | 目录形态 | 例 |
|---|---|---|---|
| 首测·平台（有批次归属） | generate_cases，test-input.json 带 batchId 且无 issueIds/uxIssueIds | `run-<批次>-<YYYYMMDD>-<HHMMSS>` | `run-B01-20261124-093015` |
| 首测·裸会话（无批次） | generate_cases，未检测到 test-input.json（CLI 现状路） | `run-<YYYYMMDD>-<HHMMSS>[-hex8]` | `run-20261124-093015` |
| Issue 复验 | prepare_regression；或 test-input.json 带 issueIds | `run-reval-<批次>-<YYYYMMDD>-<HHMMSS>` | `run-reval-B01-20261124-093015` |
| UX 复验 | test-input.json 带 uxIssueIds | `run-uxr-<批次>-<YYYYMMDD>-<HHMMSS>` | `run-uxr-B01-20261124-093015` |
| 断点补测 | prepare_regression supp 模式，test-input.json 带 supplementBreakpoints 或 CLI `--supplement-breakpoints` | `run-supp-<批次>-<断点段>-<YYYYMMDD>-<HHMMSS>` | `run-supp-B01-lg-20261124-150000` |
| 补测轮 | 有源 prepare_regression 补测模式 / 无源 generate_cases 实例化，test-input.json 带 isSupplementaryTest（账本驱动欠账补跑，issueIds 空 = 无需补测；只能经预创建 run 根触发） | `run-supp-<批次>-<YYYYMMDD>-<HHMMSS>` | `run-supp-B01-20261124-150000` |

配套规则（方案1 裁决，2026-11-24；方案3 增补，同日；方案9 增补，2026-11-27）：
- 批次段 = 字母数字 1~16 位（B01）；一次 run 跨多批写 `multi`（推荐值，不做语义校验）；
- 断点段（v2.5.9 补测形态）= 声明断点排序去重、连字符相连（lg / lg-xl），每段字母数字 1~16 位；
- run-supp- 前缀两种形态共用（v2.5.13 用户裁决「按以前的 supp 来」）：带断点段 = 断点补测，
  不带 = 补测轮；段数即判据，两正则无交集，闸门双向拦（漏写断点段按断点补测通道被拒、
  多写一段按补测轮通道被拒）；`run-supp-20261124-150000`（批次段=supp）仍是平台形态；
- 顺序统一「批次在前、时间戳收尾」，与 reval/uxr 同构；历史习惯（日期在前）不追认，历史目录一律保留不代改；
- hex8 可选后缀仅限裸会话首测（防同秒冲突）；轮次号不进名；时间戳 = run 目录创建时刻（本地时间）。

闸门教义：被拒即教——报错附期望形态与可抄样例，零写入 exit 1；被拒后按样例改名重建，
不得绕闸、不得自创前缀。违规实录：revalidate-b01-20261123-201922（自创前缀，契约偏离）。
"""

import re
from datetime import datetime

_TS = r"\d{8}-\d{6}"
_BATCH = r"[A-Za-z0-9]{1,16}"

PLATFORM_RE = re.compile(r"^run-{batch}-{ts}$".format(batch=_BATCH, ts=_TS))
BARE_RE = re.compile(r"^run-{ts}(-[0-9a-f]{{4,8}})?$".format(ts=_TS))
REVAL_RE = re.compile(r"^run-reval-{batch}-{ts}$".format(batch=_BATCH, ts=_TS))
UXR_RE = re.compile(r"^run-uxr-{batch}-{ts}$".format(batch=_BATCH, ts=_TS))
# v2.5.9 断点补测：run-supp-<批次>-<断点1>[-断点2...]-<ts>；断点段 ≥1 段，时间戳收尾
# 使解析唯一（断点段为字母数字、不含 8 位日期+6 位时间的尾部形状）。
SUPP_RE = re.compile(r"^run-supp-{batch}-(?:{batch}-)+{ts}$".format(batch=_BATCH, ts=_TS))
# v2.5.13 补测轮：run-supp-<批次>-<ts>（不带断点段）——与断点补测同前缀、段数区分；
# SUPP_RE 要求 ≥1 断点段、本形态恰好无，两正则无交集（run-supp-<ts> 仍是平台形态，批次段=supp）。
RETEST_RE = re.compile(r"^run-supp-{batch}-{ts}$".format(batch=_BATCH, ts=_TS))

# 形态登记表：form_id → (regex, 期望形态, 可抄样例, 通道说明)
FORM_SPECS = {
    "platform": (PLATFORM_RE, "run-<批次>-<YYYYMMDD>-<HHMMSS>", "run-B01-20261124-093015",
                 "平台首测（test-input.json 带 batchId，无 issueIds/uxIssueIds）"),
    "bare": (BARE_RE, "run-<YYYYMMDD>-<HHMMSS>[-hex8]", "run-20261124-093015",
             "裸会话首测（无 test-input.json，CLI 现状路；default_output 产物天然合规）"),
    "reval": (REVAL_RE, "run-reval-<批次>-<YYYYMMDD>-<HHMMSS>", "run-reval-B01-20261124-093015",
              "Issue 复验（prepare_regression；或 test-input.json 带 issueIds）"),
    "uxr": (UXR_RE, "run-uxr-<批次>-<YYYYMMDD>-<HHMMSS>", "run-uxr-B01-20261124-093015",
            "UX 复验（test-input.json 带 uxIssueIds）"),
    "supp": (SUPP_RE, "run-supp-<批次>-<断点段>-<YYYYMMDD>-<HHMMSS>", "run-supp-B01-lg-20261124-150000",
             "断点补测（prepare_regression supp 模式，supplementBreakpoints 声明；断点段 = 声明断点排序相连，如 lg / lg-xl）"),
    "retest": (RETEST_RE, "run-supp-<批次>-<YYYYMMDD>-<HHMMSS>", "run-supp-B01-20261124-150000",
               "补测轮（有源 prepare_regression 补测模式 / 无源 generate_cases 实例化，test-input.json 带 "
               "isSupplementaryTest；账本驱动欠账补跑，issueIds 空 = 无需补测；与断点补测同前缀、不带断点段）"),
}


def classify(name):
    """run 根名 → 形态 id；不合规返回 None。"""
    for form_id, spec in FORM_SPECS.items():
        if spec[0].match(name or ""):
            return form_id
    return None


def reject_message(name, expected_form):
    """闸门报错文案（被拒即教）。expected_form 未登记时按裸会话期望兜底。"""
    pattern, expected, example, channel = FORM_SPECS.get(expected_form, FORM_SPECS["bare"])
    return ("run 根名不合规: \"{}\"\n"
            "期望形态: {}（可抄样例: {}）\n"
            "该形态通道: {}\n"
            "被拒后请按样例改名重建，不得绕闸、不得自创前缀。").format(name, expected, example, channel)


def validate_run_name(name, expected_form):
    """校验 run 根名符合期望形态；合规返回 None，不合规返回报错文案（调用方 exit 1，零写入）。"""
    if classify(name) == expected_form:
        return None
    return reject_message(name, expected_form)


def timestamp():
    """时间戳段：run 目录创建时刻（本地时间）。"""
    return datetime.now().strftime("%Y%m%d-%H%M%S")


def reval_name(batch):
    """Issue 复验默认根名（--output 未提供时 CLI 按源 run 批次生成）。"""
    return "run-reval-{}-{}".format(batch, timestamp())


def supp_name(batch, breakpoints):
    """断点补测默认根名（v2.5.9）：断点段 = 声明断点排序去重连字符相连（lg / lg-xl）。

    每段须为字母数字 1~16 位（与批次段同规）；违规抛 ValueError——调用方（prepare
    main）以 exit 1 呈现，零写入。
    """
    bps = sorted(dict.fromkeys(breakpoints))
    bad = [bp for bp in bps if not re.fullmatch(_BATCH, bp)]
    if not bps or bad:
        raise ValueError("supplementBreakpoints 断点段须为字母数字 1~16 位（与 run 命名断点段同规）：" + repr(bad or breakpoints))
    return "run-supp-{}-{}-{}".format(batch, "-".join(bps), timestamp())
