# -*- coding: utf-8 -*-
"""
llm_judge.py —— 一多 UX 检测多模态大模型判定客户端（multi-form-test-pipeline 阶段3）

职责：对 hypium 采集归档的每个用例目录，把「检测项 prompt + 截图（可多张）+ 布局树」
一起提交给多模态大模型（qwen3.7-plus，OpenAI 兼容接口），解析结构化判定并归档。

配置来源（config.yaml，HarmonyAgenticTesting 格式，取 execute_model 节，v2.2.10 双形态）：
  execute_model:                        # 形态一：standalone 内联（自备密钥，显式存储）
    name: "qwen3.7-plus"
    base_url: "https://coding.dashscope.aliyuncs.com/v1"
    api_key: "sk-..."
  execute_model:                        # 形态二：harmonybot 平台指针（密钥不落盘）
    name: "qwen3.7-plus"
    base_url: "https://coding.dashscope.aliyuncs.com/v1"
    api_key_env: "HARMONYBOT_UX_JUDGE_KEY"   # 只存变量名；密钥由组装脚本包装器
                                              # （assemble_judge_config.py --exec-with-key）
                                              # 每次判定实时从宿主 auth.json 读出注入 env，
                                              # 不写入任何文件；两字段同时出现=歧义错

config 路径解析（v2.2.3 单一事实源，--config 可选）：
  1. --config 显式指定（给了但文件不存在或未填值 → 立即报错，防 typo/占位桩静默换源）
  2. run 根/case 目录 config.yaml（存量兼容：旧 run 自带的照旧就近使用，不覆盖；
     run-215804 孤 run 实证教训保留）
  3. skill 根 config.yaml（唯一事实源——standalone 部署者 cp config.example.yaml 为
     config.yaml 后填 name/base_url/api_key 三项；平台形态由组装协议写入指针形态；
     未填值/占位桩 → exit 1 并指引填写；v2.2.3 起不再自动复制进 run 根——新 run
     零 config，跨机重判跟目标机器配置走）
  全部缺失 → sys.exit 列出已查路径；--check-config = 阶段 1 建 run 时配置自检（v2.2.43），
  纯格式校验（含双形态合法性），不校验指针 env 可解析性（该项由组装脚本
  --resolve-check 承担，--check-config 运行环境本就不带 env）

用法：
  python llm_judge.py --case-dir <cases/UX-HEALTH-XXX> [--config <config.yaml>] [--prompts ux_judge_prompts.json]
  python llm_judge.py --run-dir <output/run-xxx> [--config <config.yaml>]   # 批量判定全部用例
  python llm_judge.py --run-dir <output/run-xxx> --refresh-only             # 零 LLM 只刷新 03（流水线收尾）
  python llm_judge.py --check-config [--run-dir <output/run-xxx>]           # 配置自检（阶段1建run前置步）

并发（v2.2.16）：--concurrency N（默认 8）——跨 case/检测项共享最多 N 个 LLM 请求（
保证 judgments 归档顺序与 detectionItems 一致）；1 = 所有 case 和检测项串行。
判定质量零变化：每项仍是独立请求/独立 JSON/独立审计链/独立重试。

断点续判（v2.2.24 A2）：judgments/<item_id>.json 存在且 verdict 合法（pass/fail/skip、
非中断标记）→ 直接复用，零 LLM 调用——超时/停滞重跑只补缺失项，已落盘判定不作废。
--rejudge 强制全量重判（prompt 库/阈值更新后使用）。重跑历史 run 默认全续判。
输入指纹（v2.2.25 审计①）：续判还要求判定文件晚于 captures.json 定稿（mtime）——
重执行换过证据后旧判定作废重判（修复循环 4 轮翻转判定依赖此语义；hypium_lib
重跑清理 judgments/ 是第一道闸，这里是第二道，防清理被绕过/手工替换捕获物）。

证据选择：必须由 case.json 声明角色到 capture_id 的显式引用，不按文件名或 tag 推断。

单位口径（v2.2.53，vp/px 错配治理）：判据侧 vp（鸿蒙逻辑单位——断点阈值
  600/840/1440、xlsx 判定标准/verificationPlan 的边距宽度值）与证据侧 px
  （布局树 bounds、截图、device_state.display_width/height）分属两个单位系，
  判定层此前无换算指令——LLM 拿 vp 判据直接比 px 证据差 density/160 倍
  （真机 3.0~3.5x）。组包时三件事：① 判据文本「N vp」确定性换算附注
  （annotate_vp_px，如 8vp[≈24px@480dpi]，零 LLM 依赖）；② 消息注入
  【单位口径】块（unit_context_block：换算系数/断点 vp 口径/fp 不换算声明）；
  ③ SYSTEM_PROMPT 全局规则 6。density 取 captures device_state.density
  （hypium_lib v2.2.53 捕获时实测注入，按屏缓存）；缺失 → 显式声明未换算、
  禁止猜系数（device-matrix「不硬推 vp」红线同源）。UX-HEALTH 判据为 px
  原生。v2.2.13 补两条：① 判据中未标注单位的数值（尺寸/间距/位置类）默认
  按 vp 口径处理（开发约定）——unit_context_block 两分支声明，百分比/条目数/
  倍数/时长不适用，源头不补写单位保持开发原文（审计链溯源）；② UX-H-03
  v4.20 起字号下限 8vp 为 vp 判据（组包自动附注），其余判据 px 原生零影响。

动态超时（v2.2.24 A4）：单次调用 timeout = timeout_base + timeout_per_image × 本请求
图像数（默认 90 + 45×N，clamp 120-900s）——固定 300s 实证杀掉长尾项（run 实测单项
352s）。--timeout 固定值逃生（兼容旧行为）。

参数自适应（v2.2.14 方案2）：判定请求 400 参数契约不兼容时按错误文本点名采样
参数适配并免 sleep 重发——k3 实证 "invalid temperature: only 1 is allowed for
this model"（API 锁 temperature=1，判定器固定发 0 属参数契约不兼容，非页面
缺陷非鉴权）。适配记忆类级（_ADAPTED_PARAMS）= 本 run 进程内跨 case/跨
child judge 生效；未点名参数/适配不动走原 raise+sleep 重试链。审计双轨：
requests 证据的 request_options 与实发 payload 同源（此前硬编码 8192/0/False
会与适配后实发脱节，记的是预发快照），判定条目 params_adapted 记本项判定
途中实际发生的适配。

前置确定性 skip（v2.2.24 A3）：UX-H-04（键盘遮挡）——captures 引用的全部布局树
均无输入类节点（TextInput/TextField/SearchField/RichEditor/TextArea 或非空 hint
占位）→ skip 零 LLM。全语料 9 run 30/30 实判一致（LLM 也判 skip「页面无输入框」）；
树退化（<10 节点）不触发防假 skip。--no-det-skip 逃生。
（UX-H-05 不做确定性规则：ContainerModal 是原子化服务容器常驻噪声、自定义弹窗
无统一指示词、171840 自发权限弹窗反例——收紧会假 skip 虚增通过率，实证放弃。）
（v2.2.25 审计⑤：树含 Web 容器节点时禁用 det-skip——Web 组件内输入框在 a11y
树不展开是文档自认常态（agent_ux_health v4.3），树零输入 token ≠ 页面无输入
能力，H5 页假 skip 会虚增通过率。语料 322 树暂无 Web 节点，防护为前瞻性。）

audit 泛化重判（v2.2.24 A6）：verdict ∈ pass/fail 且 audit_warning 命中且 reason
零数字（无量化证据）→ 附加补证据指令重判一次；重判 verdict 同原判且不再泛化 →
采纳（rejudged）；verdict 翻转 → 保原判标 rejudge_conflict（人工复核，不否决
原判定——防单次重判采样噪声改结论）；重判失败 → 保原判。

unsubstantiated-fail 终态修正（v2.2.7 R-a/R-b）：零支撑 fail 采信 checks 审计链。
R-a：两轮均 unsubstantiated-fail 且重判 checks 至少一条 pass（排除全 skip——
「没检查」≠「通过」）→ 原判 verdict 修正为 pass，verdict_reconciled 留痕、
reason 保持模型原文（报告口径终态干净，复核痕迹只落 JSON 不进报告文案）。
R-b：原判零支撑且重判翻转为 pass → 采纳 pass——防噪声保护（rejudge_conflict
保原判）只属于有审计链支撑的原判，零支撑原判没有「被噪声推翻」可保护。实证：
run-20261104-123913-3ecf1d3c HEALTH-afac55d6c5842310 UX-H-03（两轮 verdict 字段
fail、checks 全 pass、reason 自认 pass，报告红 badge 与文案自相矛盾）；出身案
run-20261023-182708 HEALTH-38f5d2（v2.2.1 守卫生成案例，同为假 fail）。重判
指令分守卫：usf 触发时追加结论一致性复核指令——现行「补证据」指令对该场景是
错药（证据本就在场，缺的是 verdict 字段与 checks 的一致性）。

reason 量化契约（v2.2.26）：SYSTEM_PROMPT 强制 pass/fail 的 reason 含具体数字
（像素/占比/列数/字号/阈值对比结果），skip 不强制——把 A6 的「零数字重判」压力
前移到首判输出，目标 generic-reason 警告趋零、A6 触发率下降（重判是双倍 token 的
质量兜底，少触发即省钱；A6 机制保留，作为契约失守时的兜底）。

流水线并行（v2.2.26）：--no-refresh 后台判定进程判后不刷新 run 级 03；03 落盘
改原子写（tmp + os.replace，防执行侧/多个后台判定进程并发写坏）。编排模式：
  执行用例 N 完成 → 后台 llm_judge.py --case-dir cases/N --no-refresh
  → 同时驱动设备执行用例 N+1（判定不占设备，与执行天然并行）
  → 全部完成后 --run-dir <run> --refresh-only 统一刷新 03（零 LLM；不复用
    --run-dir 判定路径，避免 resume 语义把已判项误标 resumed 污染计数）。
收益实测口径：run-224221 判定墙钟 435s / 执行 464s，重叠后判定期基本隐藏；
9 用例满编 run 预计省 8-10 分钟（判定串行等执行 vs 重叠）。

判定输出（每用例 judgments/{item_id}.json）：
  { "item_id", "item_name", "verdict": "pass|fail|skip", "reason",
    "checks": [{"intent","verdict","evidence"}],       # 审计链：逐意图/逐区域结论，pass 也必须有
    "issues": [{"type","location","description","screenshot"}], "confidence",
    "model", "latency_ms", "audit_warning"?(仅输出合规 lint 命中时),
    "advisory"?(仅 advisory 检测项的 fail 判定携带——v2.2.12 建议级：verdict 不改写，
    汇总/报告重分类为「建议修改」，剔出 failed 与通过率分母、单列 advised) }
  issues/checks 落盘前规范化为 list[dict]（v2.2.25 审计②）：LLM 显式输出 null/
  字符串时 setdefault 不救，下游 report_builder 逐元素取键 TypeError 会断掉
  整 run 报告链。

detectionItems 必须是含 itemId 和 evidence 的对象数组。库外自定义项需提供 checkpoints 或 prompt。
所有用例必须声明显式证据引用；不再支持字符串条目或默认全库判定。
"""

import argparse
import base64
import json
import mimetypes
import os
import re
import subprocess
import sys
import threading
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from contextlib import nullcontext

import requests
import yaml

# GBK 控制台自愈（v2.2.22 D2）：chcp 936 下 print 中文直接 UnicodeEncodeError 崩断执行链，
# 头部统一兜底（errors=replace 保证永不因编码中断）
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    sys.stderr.reconfigure(encoding="utf-8", errors="replace")

DEFAULT_PROMPTS_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "ux_judge_prompts.json")
SKILL_ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

def read_prompt_file(path):
    """Read prompt text verbatim; whitespace is part of the model input."""
    with open(path, encoding="utf-8") as stream:
        text = stream.read()
    if not text.strip():
        raise ValueError(f"Prompt file is empty: {path}")
    return text


def load_prompt_library(path):
    """Resolve prompt_file relative to the selected JSON library."""
    with open(path, encoding="utf-8") as stream:
        library = json.load(stream)
    items = library if isinstance(library, list) else library.get("items", [])
    for item in items:
        if "prompt_file" in item:
            if "prompt" in item:
                raise ValueError(f"Choose prompt_file or prompt, not both: {item.get('id')}")
            reference = item["prompt_file"]
            if not isinstance(reference, str) or not reference.strip():
                raise ValueError(f"Invalid prompt_file: {item.get('id')}")
            item["prompt"] = read_prompt_file(os.path.join(os.path.dirname(os.path.abspath(path)), reference))
    return items


# 判定通用系统提示：角色 + 全局强制规则（来源 assets/agent_ux_health.md，判定相关子集）
SYSTEM_PROMPT = read_prompt_file(os.path.join(os.path.dirname(DEFAULT_PROMPTS_FILE), "prompts", "system.md"))

# ADAPT 用例级判据——意图清单模式（主路径）：checkpoints 即检测意图（02 用例 test_steps
# 逐条透传），组包时确定性展开为编号清单。意图边界在生成侧固定，不依赖 LLM 判定时现场
# 拆分——两次判定的 checks 可 diff、可回归。
INTENT_LIST_DIRECTIVE = """
【判定方法】上方【检测意图清单】是本检测项的全部验证意图：
1. 逐条输出 checks 元素：{"intent": "意图复述", "verdict": "pass|fail|skip", "evidence": "具体证据（元素名+位置+数值，注明依据哪张截图）"}；
2. 总体 verdict = 意图中最差者（fail > skip > pass）；
3. 意图判 skip 时 evidence 说明不可判定的原因（如"该形态未捕获截图"）。"""

# ADAPT 用例级判据——整段 prompt 模式（兼容路径）：仅当 case.json 未提供 checkpoints
# 清单时使用，由 LLM 现场拆分意图（新转换的 case.json 不应走此路径）
INTENT_SPLIT_DIRECTIVE = """
【复合判据处理规则】本检测项的判定标准包含多个独立验证意图（分号/句号/括号注记分隔）：
1. 先把判定标准拆解为编号意图清单，每条必须是单一、可独立判定的陈述；
2. 逐意图输出 checks 元素：{"intent": "意图复述", "verdict": "pass|fail|skip", "evidence": "具体证据（元素名+位置+数值，注明依据哪张截图）"}；
3. 总体 verdict = 意图中最差者（fail > skip > pass）；
4. 意图判 skip 时 evidence 说明不可判定的原因（如"该形态未捕获截图"）。"""

# 设计基准对照判定指令（v2.2.14，高保真基准图接线）：case.json 声明 baseline_image 时，
# 基准图作为第 1 张输入，判定范式从「阈值猜预期」升级为「对照设计基准」。
# 实验实证（eval-v2 Calendar C1/C2，2026-09-20）：纯文字判据 0 命中的结构性缺陷
# （单列未铺展/卡片固定窄宽）加基准图后 3 意图全命中，证据为「基准 vs 实机」双向描述。
BASELINE_COMPARE_DIRECTIVE = """
【对照判定方法】（第 1 张图为**设计基准图**——目标形态下的预期效果；其余为实机截图。
结构性对照，非像素级）：
1. 逐项比对结构要素：内容列数/栅格划分、主要卡片的宽度与铺展方式、导航形态、
   两侧留白比例、文字与卡片的相对大小关系；
2. 设计与实现允许工程性微差（字体细节、间距像素、装饰元素）——判 pass 的标准是
   结构性一致（上述结构要素全部对得上）；
3. 任何结构要素显著偏离基准（基准多列而实机单列拉满、基准铺展而实机大片留白、
   基准卡宽自适应而实机固定窄条）→ 该意图 fail，evidence 写明「基准 vs 实机」的
   具体差异（元素 + 方位 + 程度）；
4. 实机形态与基准形态不一致时按全局规则 5 双重职责：形态限定的意图判 skip，
   但当前形态的结构异常照常检查报告。"""


def resolve_baseline(case: dict, orientation: str, case_dir: str):
    """解析 case.json 的 baseline_image 字段 → 本次判定的基准图描述（dict 或 None）。

    支持两种形态：
      "path/to/baseline.png"                     — 单基准（全形态共用）
      {"landscape": "a.png", "portrait": "b.png",
       "default": "c.png"}                       — 形态级基准（按实机 orientation 取，
                                                    无匹配键回退 default；都没有则不启用）
    基准文件缺失 → path=None 并在 desc 说明（不阻断判定，降级回纯阈值路径）。
    """
    b = case.get("baseline_image")
    if not b:
        return None
    declared = b if isinstance(b, str) else (b.get(orientation) or b.get("default"))
    if not declared:
        return None
    candidate = (declared if os.path.isabs(declared)
                 else os.path.normpath(os.path.join(case_dir, declared)))
    if not os.path.isfile(candidate):
        return {"path": None, "desc": f"（baseline_image 声明了 {declared} 但文件不存在——降级纯阈值判定）"}
    return {"path": candidate, "desc": os.path.basename(candidate)}


# 输出合规 lint：笼统话术黑名单（judge 后机械检查，命中标 audit_warning 而非否决——
# 供报告与人工复核定位"pass 不可审计"的判定，与 checkpoint_source_lint.py 同一思路）
_GENERIC_PATTERNS = [
    r"所有截图.{0,12}(正常|无问题|没有问题|无异常)",
    r"(均|都)?(无|未发现|没有)(任何)?(明显)?(问题|异常|遮挡|裁切)",
    r"已检查(所有|全部)",
    r"整体?(布局|页面|显示)?正常",
    r"布局(均|都)?(正常|无异常)",
]

# UX-H-03：仅向该规则的布局树增加近全屏图片分类提示，避免给其他规则加噪声。
_BOUNDS_RE = re.compile(r"\[(-?\d+),(-?\d+)\]\[(-?\d+),(-?\d+)\]")
_BG_EXEMPT_EVIDENCE = (
    ("图片 bounds", re.compile(r"\[-?\d+\s*,\s*-?\d+\]\s*\[-?\d+\s*,\s*-?\d+\]")),
    ("屏占比", re.compile(r"\d+(?:\.\d+)?\s*%")),
    ("底层证据", re.compile(r"z\s*序|最底|底层|铺底")),
    ("无交互证据", re.compile(r"无交互|不可点|无 onClick|clickable.{0,6}(否|无|false)")),
    ("前景内容层", re.compile(r"前景|内容层|叠加.{0,8}(内容|信息|文字)|浮层")),
    ("非展示主体判定", re.compile(r"展示主体|去掉这?张?图|装饰|铺底|氛围")),
)
_BG_CONTENT_WORD = re.compile(r"封面|海报|轮播|banner|商品图|广告图|hero 主图|促销")
_BG_EXEMPTION_DENIAL = re.compile(
    r"(?:不|未|不能|不得|不可|不应|不再|不适用|无需)\s*(?:被)?豁免|"
    r"豁免.{0,8}(?:不成立|不适用|不得|不能|不可|不满足)"
)
# v4.23 决策表：声明 A/B 类（整页/轮播海报、物料长图）的豁免主张按类别判据复核，
# 不套背景四条件；内容词冲突与六证据审计只作用于未声明类别的豁免主张。
_CLASS_EXEMPT_CLAIM = re.compile(r"A\s*类|B\s*类|分支[①②12]|整页海报|轮播海报|物料长图")
_CAROUSEL_EVIDENCE = re.compile(r"Swiper|轮播|指示点|跨帧")


def _bg_candidate_marker(bounds: str, screen_w: int, screen_h: int):
    """Mark near-full-screen images for explicit decorative/content classification."""
    match = _BOUNDS_RE.match(bounds or "")
    if not match or screen_w <= 0 or screen_h <= 0:
        return None
    x1, y1, x2, y2 = (int(value) for value in match.groups())
    width, height = x2 - x1, y2 - y1
    if width <= 0 or height <= 0:
        return None
    coverage = width * height / float(screen_w * screen_h)
    spans_screen = width >= screen_w * 0.9 and height >= screen_h * 0.9
    if coverage >= 0.8 or spans_screen:
        return (f"near_full_screen_image(coverage={coverage:.0%}); classify per image-height "
                "exemption decision table (v4.23): decorative background only if all four "
                "exemption conditions are evidenced, full-page/carousel poster may hit "
                "class A, otherwise treat as content image")
    return None


def _bg_exempt_ungrounded_hits(answer: dict) -> list:
    """Audit UX-H-03 pass answers that exempt an image without required evidence.

    v4.23：豁免主张先按决策表类别分流——声明 A/B 类（整页/轮播海报、物料长图）
    的主张按类别证据（bounds/屏占比，分支②另需轮播证据）复核；未声明类别的
    主张沿用背景豁免审计（内容词冲突 + 六证据齐全）。"""
    if answer.get("verdict") != "pass":
        return []
    texts = [str(answer.get("reason") or "")]
    for check in answer.get("checks") or []:
        if isinstance(check, dict):
            texts.extend((str(check.get("evidence") or ""), str(check.get("intent") or "")))
    for issue in answer.get("issues") or []:
        if isinstance(issue, dict):
            texts.append(str(issue.get("description") or ""))
    joined = "\n".join(text for text in texts if text)
    if "豁免" not in joined:
        return []

    hits = []
    sentences = re.split(r"[。；\n]", joined)
    claim_sentences = [sentence for sentence in sentences
                       if "豁免" in sentence and not _BG_EXEMPTION_DENIAL.search(sentence)]
    if not claim_sentences:
        return []  # 仅说明内容图不豁免时，不视为豁免主张
    class_claims = [sentence for sentence in claim_sentences
                    if _CLASS_EXEMPT_CLAIM.search(sentence)]
    bg_claims = [sentence for sentence in claim_sentences
                 if not _CLASS_EXEMPT_CLAIM.search(sentence)]
    for sentence in bg_claims:
        content_match = _BG_CONTENT_WORD.search(sentence)
        if content_match:
            hits.append("exemption conflicts with explicit content-image classification")
            break
    # Conditions may be documented in adjacent check evidence without repeating “豁免”.
    if bg_claims:
        missing = [name for name, pattern in _BG_EXEMPT_EVIDENCE if not pattern.search(joined)]
        if missing:
            hits.append("background exemption evidence missing: " + ", ".join(missing))
    # v4.23 A/B 类主张：须有 bounds 与屏占比；分支②/轮播海报另需轮播证据。
    if class_claims:
        missing = [name for name, pattern in
                   (("图片 bounds", _BG_EXEMPT_EVIDENCE[0][1]),
                    ("屏占比", _BG_EXEMPT_EVIDENCE[1][1]))
                   if not pattern.search(joined)]
        wants_carousel = any(_CAROUSEL_EVIDENCE.search(sentence) or "分支②" in sentence
                             for sentence in class_claims)
        if wants_carousel and not _CAROUSEL_EVIDENCE.search(joined):
            missing.append("轮播证据")
        if missing:
            hits.append("class exemption evidence missing: " + ", ".join(missing))
    return hits[:2]


# --------------------------------------------------------------------------
def load_model_config(config_path: str) -> dict:
    """解析 config.yaml 的 execute_model 节（v2.2.10 双形态）。

    api_key（standalone 内联，显式存储）与 api_key_env（harmonybot 平台指针，
    密钥不落盘）二选一：同时出现=歧义错，都不出现=缺失错。指针形态从
    os.environ 实时解析（组装脚本包装器 --exec-with-key 每次判定注入）；
    env 缺失立即报错并给包装命令指引，绝不静默降级。返回的 dict 带
    已解析的具体 api_key，下游 LLMJudge 无形态感知。"""
    with open(config_path, encoding="utf-8") as f:
        cfg = yaml.safe_load(f)
    em = (cfg or {}).get("execute_model") or {}
    for k in ("name", "base_url"):
        if not em.get(k):
            raise ValueError(f"config.yaml execute_model 缺少字段 {k}")
    inline = str(em.get("api_key") or "").strip()
    pointer = str(em.get("api_key_env") or "").strip()
    if inline and pointer:
        raise ValueError("config.yaml execute_model 的 api_key 与 api_key_env 只能二选一（同时出现为歧义配置）")
    if pointer:
        key = str(os.environ.get(pointer) or "").strip()
        if not key:
            raise ValueError(
                f"config.yaml 为平台指针形态（api_key_env={pointer}）但该环境变量未设置——"
                "平台形态密钥不落盘，由组装脚本包装器每次判定实时注入，请勿直调 llm_judge。"
                "平台判定命令形态：python <multi-form-test-pipeline>/assets/hypium/"
                "assemble_judge_config.py --exec-with-key -- python <ux-judge>/assets/"
                "hypium/llm_judge.py --config <config.yaml> <参数...>")
        return dict(em, api_key=key)
    if not inline:
        raise ValueError("config.yaml execute_model 缺少 api_key 或 api_key_env（二选一：standalone 内联 / 平台指针）")
    return em


def resolve_config_path(args) -> str:
    """config 路径解析（v2.2.3 单一事实源，取代 v2.2.43 模板级自动复制）：
    显式 --config（不存在/未填值 → 立即报错，防 typo 与占位桩静默换源）>
    run 根/case 目录 config.yaml（存量兼容：旧 run 自带的照旧就近使用，
    不覆盖；无效报错不静默跳级）> skill 根 config.yaml（唯一事实源——
    部署者 cp config.example.yaml 后填三项；v2.2.3 起不再自动复制进
    run 根）> 全缺失 → 报错列出已查路径与填写指引。"""
    if args.config:
        if not os.path.isfile(args.config):
            sys.exit(f"[config] --config 指定的 {args.config} 不存在（显式路径不回退，防 typo 静默换源）")
        _, problems = validate_config_file(args.config)
        if problems:
            sys.exit(_config_problems_text(args.config, problems, role="--config 指定的"))
        return args.config
    cands = []
    if args.run_dir:
        cands.append(os.path.join(os.path.normpath(args.run_dir), "config.yaml"))
    if args.case_dir:
        d = os.path.normpath(args.case_dir)
        cands.append(os.path.join(d, "config.yaml"))  # 孤 case 目录自带 config
        parent = os.path.dirname(d)
        cands.append(os.path.join(parent, "config.yaml"))
        if os.path.basename(parent) == "cases":
            cands.append(os.path.join(os.path.dirname(parent), "config.yaml"))
    for c in cands:
        if os.path.isfile(c):
            print(f"[config] 未指定 --config，回退命中 {c}")
            _, problems = validate_config_file(c)
            if problems:
                sys.exit(_config_problems_text(c, problems, role="回退命中的"))
            return c
    template = os.path.join(SKILL_ROOT, "config.yaml")
    if os.path.isfile(template):
        _, problems = validate_config_file(template)
        if problems:
            sys.exit(_config_problems_text(template, problems, role="skill 根"))
        print(f"[config] 未指定 --config，回退命中 {template}")
        return template
    sys.exit("[config] 未找到 config.yaml，已按解析顺序尝试：\n  "
             + "\n  ".join(f"{c}（缺失）" for c in cands + [template])
             + "\n建议：复制 skill 根 config.example.yaml 为实际 config.yaml，填入 "
               "execute_model 的 name/base_url/api_key 三项后重跑（harmonybot 平台形态"
               "由组装协议自动写入指针形态，勿手写；新 run 不落 config，判定就近读 "
               "skill 根；占位桩会被拦）")


def _config_problems_text(path: str, problems, role: str) -> str:
    text = f"[config] {role} {path} 未填值或字段无效：\n  " + "\n  ".join(problems)
    if role == "skill 根":
        text += ("\n请编辑 skill 根 config.yaml 的 execute_model 三项填入真实值后重跑"
                 "（自检：python assets/hypium/llm_judge.py --check-config）")
    else:
        text += "\n请修正该文件后重跑（或改用 --config 指向有效配置）"
    return text


# v2.2.43：占位桩判定——非空校验挡不住「name: xx」，请求必败却拖到判定环节才暴露
_CONFIG_PLACEHOLDER_TOKENS = {
    "xx", "xxx", "xxxx", "your_api_key", "your_key", "your_model_name",
    "your_base_url", "your_api_key_here", "your_key_here", "changeme", "change_me",
    "placeholder", "example", "填入", "待填", "sk-xxx", "sk-...", "...",
}


def _config_is_placeholder(value: str) -> bool:
    t = (value or "").strip().lower()
    if not t:
        return True
    if t in _CONFIG_PLACEHOLDER_TOKENS:
        return True
    if t.startswith("<") and t.endswith(">"):
        return True
    if t.replace("-", "").replace("_", "").replace(" ", "") in (
            "yourapikey", "yourmodelname", "yourbaseurl", "yourkey",
            "yourkeyhere", "yourapikeyhere", "yourapikeyenv",
            "yourenvvar", "yourenvvarname"):  # v2.2.10：api_key_env 指针占位桩
        return True
    return False


_ENV_VAR_NAME_RE = re.compile(r"^[A-Za-z_][A-Za-z0-9_]*$")


def validate_config_file(path: str):
    """v2.2.43/2.2.10：解析并校验 config.yaml（execute_model 双形态合法性）。

    name/base_url 有值且非占位桩；密钥形态 api_key（内联）/ api_key_env
    （指针）二选一——同时出现=歧义错、都不出现=缺失错。指针形态仅校验
    变量名合法（非占位、合法标识符），不校验 env 可解析性（--check-config
    运行环境本就不带 env，可解析性由组装脚本 --resolve-check 承担）。
    返回 (cfg, problems)；problems 元素只含字段名与原因，永不回显字段值
    （api_key 不入日志/输出）。"""
    try:
        with open(path, encoding="utf-8") as f:
            cfg = yaml.safe_load(f) or {}
    except yaml.YAMLError as e:
        return None, [f"YAML 解析失败（{type(e).__name__}）"]
    if not isinstance(cfg, dict):
        return None, ["config 内容不是 YAML 映射"]
    em = cfg.get("execute_model") or {}
    if not isinstance(em, dict):
        return cfg, ["execute_model 节缺失或不是映射"]
    name = str(em.get("name") or "").strip()
    base = str(em.get("base_url") or "").strip()
    inline_key = str(em.get("api_key") or "").strip()
    pointer = str(em.get("api_key_env") or "").strip()
    problems = []
    if _config_is_placeholder(name):
        problems.append("name：空或占位（填模型名，如 qwen3.7-plus）")
    if _config_is_placeholder(base):
        problems.append("base_url：空或占位（填 OpenAI 兼容端点，含 /v1）")
    elif not (base.startswith("http://") or base.startswith("https://")):
        problems.append("base_url：须以 http:// 或 https:// 开头")
    if inline_key and pointer:
        problems.append("api_key 与 api_key_env：只能二选一（同时出现为歧义配置）")
    elif pointer:
        if _config_is_placeholder(pointer):
            problems.append("api_key_env：空或占位（填环境变量名，如 HARMONYBOT_UX_JUDGE_KEY）")
        elif not _ENV_VAR_NAME_RE.match(pointer):
            problems.append("api_key_env：须为合法环境变量名（字母/下划线开头，仅含字母数字下划线）")
    elif not inline_key:
        problems.append("api_key 或 api_key_env：缺失（二选一：standalone 内联 api_key / 平台指针 api_key_env）")
    elif _config_is_placeholder(inline_key):
        problems.append("api_key：空或占位（填密钥；harmonybot 平台形态由组装协议写 api_key_env 指针，密钥不落盘）")
    elif len(inline_key) < 10:
        problems.append("api_key：长度异常（真实密钥远长于此）")
    return cfg, problems


def encode_image_with_evidence(path: str, max_side: int = 1200,
                               quality: int = 80) -> tuple[dict, dict]:
    """截图转多模态 image_url 消息段，并返回请求证据用的尺寸元数据。

    截图为 2x DPI（1320x2856），降采样到最长边 max_side 对布局异常判定无信息损失，
    可显著降低请求体与 token 消耗（原单张 ~240KB → ~80KB）。
    """
    from io import BytesIO

    from PIL import Image

    with Image.open(path) as im:
        im = im.convert("RGB")
        original_w, original_h = im.size
        scale = max_side / max(original_w, original_h)
        if scale < 1:
            im = im.resize((int(original_w * scale), int(original_h * scale)),
                           Image.LANCZOS)
        sent_w, sent_h = im.size
        buf = BytesIO()
        im.save(buf, "JPEG", quality=quality)
        b64 = base64.b64encode(buf.getvalue()).decode()
    part = {"type": "image_url",
            "image_url": {"url": f"data:image/jpeg;base64,{b64}"}}
    evidence = {"mime_type": "image/jpeg",
                "original_width": original_w, "original_height": original_h,
                "sent_width": sent_w, "sent_height": sent_h}
    return part, evidence


def encode_image(path: str, max_side: int = 1200, quality: int = 80) -> dict:
    """截图转多模态 image_url 消息段（兼容入口；证据元数据见上）。"""
    return encode_image_with_evidence(path, max_side=max_side, quality=quality)[0]


def compact_layout_tree(tree_path: str, max_nodes: int = 400,
                        mark_background_candidates: bool = False) -> list:
    """布局树压缩：仅保留可见节点的 type/key/text/bounds/clickable/scrollable/font 摘要。"""
    with open(tree_path, encoding="utf-8") as f:
        root = json.load(f)
    out = []
    root_attrs = root.get("attributes", {}) if isinstance(root, dict) else {}
    root_bounds = _BOUNDS_RE.search(str(root_attrs.get("bounds") or ""))
    try:
        screen_w = int(root_bounds.group(3)) - int(root_bounds.group(1)) if root_bounds else 0
        screen_h = int(root_bounds.group(4)) - int(root_bounds.group(2)) if root_bounds else 0
    except (ValueError, IndexError):
        screen_w = screen_h = 0

    def walk(node):
        if len(out) >= max_nodes:
            return
        a = node.get("attributes", {})
        if a.get("visible", True) not in (False, "false", 0):
            rec = {k: a[k] for k in ("type", "key", "text", "bounds", "clickable", "scrollable")
                   if a.get(k) not in (None, "", False)}
            if mark_background_candidates and "image" in str(a.get("type") or "").lower():
                marker = _bg_candidate_marker(rec.get("bounds"), screen_w, screen_h)
                if marker:
                    rec["bg_candidate"] = marker
            if rec.get("type") or rec.get("text") or rec.get("key"):
                out.append(rec)
        for c in node.get("children", []):
            walk(c)

    walk(root)
    return out


class LLMJudge:
    # 采样参数基线（v2.2.14 方案2 自 chat() 内联字面量迁出）：
    # - temperature: 0 —— 结构化判定显式贪心解码，降低边缘案例漂移
    # - enable_thinking: False —— 关闭端点默认 thinking：reasoning_tokens 计入
    #   completion_tokens，会侵占 max_tokens 的 checks 审计链输出额度
    #   （coding.dashscope 实测默认开）
    # - max_tokens: 8192 —— v2.2.36 4096→8192：多图用例 checks 审计链逐意图给
    #   证据，长判定输出余量防截断
    # 参数自适应（v2.2.14 方案2）：400 参数契约不兼容按错误文本点名适配，非
    # 模型特例（k3 实证 invalid temperature: only 1 is allowed for this
    # model → temperature=1；API 锁 temperature=1 属参数契约，判定器贪心解码
    # 设计在锁值模型上无 0 可用）。_ADAPTED_PARAMS 类级记忆 = 本进程（本 run）
    # 内跨 case/跨 child judge 生效——judge_cases 每 case 经 for_case 建独立
    # child（v2.2.16），实例属性带不动；value=None 表示后续请求剔除该参数。
    _ADAPT_LOCK = threading.Lock()
    _ADAPTED_PARAMS = {}
    BASE_REQUEST_PARAMS = {"max_tokens": 8192, "temperature": 0, "enable_thinking": False}

    def __init__(self, model_cfg: dict, timeout: int = 300,
                 timeout_base: int = None, timeout_per_image: int = None):
        self.model = model_cfg["name"]
        self.base_url = model_cfg["base_url"].rstrip("/")
        self.api_key = model_cfg["api_key"]
        self.timeout = timeout
        # 动态超时（v2.2.24 A4）：timeout_base 设定时按图像数伸缩，None = 固定 timeout
        # （--timeout 逃生兼容旧行为）。固定 300s 实证杀长尾（单项 352s）。
        self.timeout_base = timeout_base
        self.timeout_per_image = timeout_per_image or 45
        self.session = requests.Session()
        # token 用量累计（usage 快照来自每次 chat/completions 响应）；
        # _usage_lock：并发判定（v2.2.16）下 total_usage 累计与快照读的互斥保护
        self.total_usage = {"prompt_tokens": 0, "completion_tokens": 0, "total_tokens": 0}
        self.recent_usage = {}
        self._usage_lock = threading.Lock()
        self.request_limit = None

    def timeout_for(self, n_images: int) -> int:
        """A4：单次调用超时 = base + per_image × 图像数，clamp [120, 900]。
        固定模式（timeout_base=None）返回 self.timeout。基线 90+45×N：4 图 270s、
        8 图 450s（覆盖实测 352s 长尾），下限 120s 防小请求过短。"""
        if self.timeout_base is None:
            return self.timeout
        return max(120, min(900, self.timeout_base + self.timeout_per_image * n_images))

    @staticmethod
    def _acc_usage(usage: dict) -> dict:
        keep = ("prompt_tokens", "completion_tokens", "total_tokens")
        return {k: int(usage.get(k) or 0) for k in keep}

    def chat(self, messages: list, max_retries: int = 3, timeout: int = None):
        """调 LLM 返回 (content, 本次 usage, 本次参数适配记录)。

        返回本次调用的 usage（而非读 self.recent_usage）是并发正确性的关键：
        并发判定时 recent_usage 是全局"最后完成的调用"，线程 A 读到线程 B 的
        用量——per-item tokens 归属会错。usage 返回值随调用走，天然线程私有。
        timeout（v2.2.24 A4）：None = 默认（动态模式由调用方按图数传入，见
        LLMJudge.timeout_for）；显式值覆盖单次调用。
        参数适配（v2.2.14 方案2）：400 参数契约不兼容按错误文本点名适配，
        免 sleep 立即重发（原参数重发必再 400）；适配记录随返回值走——
        本调用私有、并发判定下零竞态，由 judge_item 落判定条目 params_adapted
        （审计链）。适配不动或非参数类 400 → 走原 raise+sleep 重试链。
        """
        last_err = None
        adapted = []
        for i in range(max_retries):
            payload = {"model": self.model, "messages": messages}
            payload.update(self.request_params())   # v2.2.14：采样参数随类级适配走
            try:
                with self.request_limit if self.request_limit is not None else nullcontext():
                    r = self.session.post(
                        f"{self.base_url}/chat/completions",
                        headers={"Authorization": "Bearer " + self.api_key},
                        json=payload,   # 采样参数迁至 BASE_REQUEST_PARAMS（v2.2.14 从内联字面量迁出，
                                        # 注释史随迁见常量定义处），实发参数支持锁值/剔除/改名适配
                        timeout=(self.timeout if timeout is None else timeout))
                if r.status_code != 200:
                    # v2.2.14 参数自适应：400 且错误文本点名采样参数 → 适配后
                    # 免 sleep 直发新参数；适配不动（未点名/已适配仍 400）→ 原链
                    if r.status_code == 400:
                        entry = self._adapt_params_on_400(r)
                        if entry is not None:
                            adapted.append(entry)
                            continue
                    raise RuntimeError(f"HTTP {r.status_code}: {r.text[:300]}")
                data = r.json()
                raw_usage = data.get("usage")
                usage = self._acc_usage(raw_usage or {})
                if raw_usage:
                    with self._usage_lock:
                        self.recent_usage = usage
                        for k, v in usage.items():
                            self.total_usage[k] = self.total_usage.get(k, 0) + v
                return data["choices"][0]["message"]["content"], usage, adapted
            except Exception as e:  # noqa: BLE001 网络重试
                last_err = e
                time.sleep(3 * (i + 1))
        raise RuntimeError(f"LLM 调用失败（重试{max_retries}次）: {last_err}")

    def request_params(self) -> dict:
        """本次将发送的采样参数（BASE + 类级适配叠加，None=剔除）。

        v2.2.14 审计链修正：judge_item 的请求证据（requests/<item>.json 的
        request_options）与实发 payload 同源——此前证据硬编码 8192/0/False，
        适配发生后与实发脱节。证据先于 chat() 落盘 = 预发参数快照；本项判定
        途中发生的适配由判定条目 params_adapted 补齐（双轨审计）。
        """
        with self._ADAPT_LOCK:
            return self._effective_params_locked()

    def _effective_params_locked(self) -> dict:
        # 调用方必须已持有 _ADAPT_LOCK（request_params 与 _adapt_params_on_400
        # 双向调用，锁内重入会死锁——锁内路径只走本函数不再拿锁）
        params = dict(self.BASE_REQUEST_PARAMS)
        for key, value in self._ADAPTED_PARAMS.items():
            if value is None:
                params.pop(key, None)
            else:
                params[key] = value
        return params

    def _adapt_params_on_400(self, r):
        """400 参数契约不兼容时按错误文本点名适配；返回本次适配记录或 None。

        通用机制非模型特例（方案2 定稿）：只认错误文本点名的采样参数——
        ① temperature 锁值：invalid temperature → 1（k3 实证）；
        ② 点名剔除/改名：OpenAI 风格 "Unrecognized request argument supplied:
        enable_thinking" → 剔除；o 系 max_tokens 提示改用 max_completion_tokens
        → 改名映射。已适配仍 400（无新适配空间）/ 未点名参数 → None，走原
        raise+sleep 重试链（max_retries 兜底，无死循环）。
        """
        text = ""
        try:
            text = (r.text or "")[:300]
        except Exception:  # noqa: BLE001 r.text 访问异常不吞掉 400 分流
            pass
        low = text.lower()
        with self._ADAPT_LOCK:
            effective = self._effective_params_locked()
            if "temperature" in low and effective.get("temperature") != 1:
                self._ADAPTED_PARAMS["temperature"] = 1
                return {"param": "temperature", "value": 1, "http_error": text}
            for param in ("enable_thinking", "max_tokens"):
                if param in low and param in effective:
                    if param == "max_tokens" and "max_completion_tokens" in low:
                        self._ADAPTED_PARAMS["max_tokens"] = None
                        self._ADAPTED_PARAMS["max_completion_tokens"] = effective["max_tokens"]
                        return {"param": "max_tokens→max_completion_tokens",
                                "value": effective["max_tokens"], "http_error": text}
                    self._ADAPTED_PARAMS[param] = None
                    return {"param": param, "value": None, "http_error": text}
        return None

    def for_case(self, request_limit):
        """独立会话和用量，所有 case 共用同一个 HTTP 并发上限。"""
        child = LLMJudge({"name": self.model, "base_url": self.base_url, "api_key": self.api_key},
                         self.timeout, self.timeout_base, self.timeout_per_image)
        child.request_limit = request_limit
        return child

    def snapshot_usage(self) -> dict:
        """锁内快照 total_usage（并发判定下 per-case tokens 差值的读写基准）。"""
        with self._usage_lock:
            return dict(self.total_usage)

    @staticmethod
    def parse_json_answer(text: str) -> dict:
        """从模型输出提取 JSON（容忍 markdown 包裹/前后杂文）。

        改动本函数后必跑同目录回归测试：python test_llm_judge_parse.py
        """
        text = text.strip()
        m = re.search(r"\{.*\}", text, re.S)
        if not m:
            raise ValueError(f"输出中未找到 JSON: {text[:200]}")
        raw = m.group(0)
        try:
            return json.loads(raw)
        except json.JSONDecodeError as e:
            # EvalExercise run-20261008-152351 实测：模型在 evidence/screenshot 字段回显
            # Windows 反斜杠路径（如 "screenshots\04_popup_open_1.jpeg" 的 \0/\4 非
            # 法转义）→ Invalid \escape。把不构成合法 JSON 转义的反斜杠加倍后重试；
            # 仅修复转义层，不动语义字段（判定内容不受影响）。
            if "escape" in str(e):
                # 豁免仅限合法转义本身：\u 仅在后面恰跟 4 位 hex 时豁免——
                # "C:\users\..." 的 \u+sers 同属非法转义需加倍（否则修复后二次解析仍炸）。
                # 注意 u 不能进单字符豁免类，否则 \u+任意 都被豁免、4hex 分支永不生效
                repaired = re.sub(r'\\(?!["\\/bfnrt]|u[0-9a-fA-F]{4})', r"\\\\", raw)
                return json.loads(repaired)
            if "Extra data" in str(e):
                # v2.2.20：模型自我修正形态（SYNTH-smallfont-18b1 实证，qwen3.8-max）——
                # 首份 JSON 闭合后追加复核评论再发第二份更正 JSON；贪心首尾大括号把两份
                # 连成一段，loads 在首份闭合处报 Extra data。逐位平衡扫描收集全部可完整
                # 解析的顶层候选（解码成功即跳到其后，嵌套对象不重复入选），取最后一份
                # ——后发者胜（自我修正语义，与 04 渲染 last-wins 同款幂等哲学）。
                # 第二份截断无闭合时不入选，本分支不触发、贪心路径照旧返回首份。
                decoder = json.JSONDecoder()
                candidates = []
                pos = 0
                while True:
                    start = text.find("{", pos)
                    if start < 0:
                        break
                    try:
                        obj, end = decoder.raw_decode(text, start)
                    except json.JSONDecodeError:
                        pos = start + 1
                        continue
                    if isinstance(obj, dict):
                        candidates.append(obj)
                        pos = end
                    else:
                        pos = start + 1
                if candidates:
                    return candidates[-1]
            raise


# --------------------------------------------------------------------------
def normalize_detection_items(detection, lib_items: list) -> list:
    """Resolve explicit library references or inline rules; reject invalid inputs."""
    if not isinstance(detection, list) or not detection:
        raise ValueError("detectionItems must be a non-empty array of objects with evidence_schema and evidence bindings")
    pairs = []
    for cfg in detection:
        if not isinstance(cfg, dict) or not isinstance(cfg.get("itemId"), str) or not cfg["itemId"].strip():
            raise ValueError("detectionItems requires objects with itemId and evidence_schema/evidence bindings")
        if "capture_tags" in cfg or "image_policy" in cfg:
            raise ValueError("Legacy capture_tags/image_policy are unsupported; use evidence role references")
        iid = cfg["itemId"]
        item = next((i for i in lib_items if i.get("id") == iid), None)
        if item is None:
            if not (cfg.get("checkpoints") or cfg.get("prompt")):
                raise ValueError("Unknown detection item without inline criteria: " + iid)
            item = {"id": iid, "name": cfg.get("name") or iid,
                    "checkpoints": cfg.get("checkpoints"), "expected": cfg.get("expected"),
                    "prompt": cfg.get("prompt"), "inline": True}
        pairs.append((item, cfg))
    return pairs


# ------------------------------------------------------------- 单位口径（v2.2.53）
# 判据侧 vp（鸿蒙逻辑单位：断点 600/840/1440、xlsx 判定标准/verificationPlan
# 的边距宽度值）vs 证据侧 px（布局树 bounds/截图/display_width）——两个单位系
# 在判定消息相交而此前无换算指令，LLM 直接比对差 density/160 倍（真机 3.0~3.5x）。
# 治理：组包时确定性换算附注 + 【单位口径】注入块；density 缺失显式降级不静默。
_RE_VP_VALUE = re.compile(r"(\d+(?:\.\d+)?)\s*vp")


def annotate_vp_px(text, density: int):
    """判据文本中的「N vp」换算为 px 附注：`8vp` → `8vp[≈24px@480dpi]`。

    确定性渲染（零 LLM 依赖），意图边界与编号不变——checks 可 diff 可回归
    语义保留。density 缺失（<=0：历史 captures 或读取失败）→ 原文返回不
    换算，由 unit_context_block 显式声明降级——禁止静默猜系数（device-matrix
    「不硬推 vp」红线）。无 vp 字样的文本零改动（UX-HEALTH 的 px 阈值等
    不受影响）。"""
    if not isinstance(text, str) or not density or density <= 0:
        return text

    def _sub(m):
        px = float(m.group(1)) * density / 160.0
        px_txt = f"{px:.0f}" if abs(px - round(px)) < 0.05 else f"{px:.1f}"
        return f"{m.group(0)}[≈{px_txt}px@density{density}]"

    return _RE_VP_VALUE.sub(_sub, text)


_DENSITY_GUARD_SHOWN = set()
_DENSITY_DPI_MIN, _DENSITY_DPI_MAX = 100, 800


def _density_is_dpi(d) -> bool:
    """density 值域守卫（ux-judge 2.2.22）：合法 dpi ∈ [100, 800]。

    同名碰撞实录（newsTest1 2026-11-24 三折模拟器）：探测注册表
    signature.density 是缩放系数（= dpi/160，如 2.875），被抄进 captures
    device_state.density 后旧码 int(2.875)=2 静默截断，vp 附注出
    「16vp[≈0.2px@density2]」、口径块出「1vp≈0.01px」——46px÷2.875
    恰为 16.0vp 分毫不差的用例被误判 FAIL。界外正值一律不截断不换算：
    降级可见（DENSITY_GUARD 警告 + 口径块显式声明），禁止静默猜系数
    （同 annotate_vp_px「不硬推 vp」红线教义）。"""
    return isinstance(d, (int, float)) and _DENSITY_DPI_MIN <= d <= _DENSITY_DPI_MAX


def _annotation_density(capture_records: list) -> int:
    """判据附注用的 density：取时间序首个带合法 dpi 域 density 的捕获记录。

    界外正值（0<d<100 或 >800，常见为缩放系数）跳过该记录继续找；
    无合法值时返回 0 走既有缺 density 降级路径，并每进程一次打
    DENSITY_GUARD stderr 警告暴露被拒值与正源。d<=0 维持旧语义静默跳过。"""
    rejected = []
    for c in capture_records:
        d = (c.get("device_state") or {}).get("density")
        if not isinstance(d, (int, float)) or d <= 0:
            continue
        if _density_is_dpi(d):
            return int(d)
        rejected.append(d)
    if rejected:
        key = tuple(sorted(set(rejected)))
        if key not in _DENSITY_GUARD_SHOWN:
            _DENSITY_GUARD_SHOWN.add(key)
            print(f"DENSITY_GUARD: captures device_state.density={list(key)} 不在合法 dpi 域 "
                  f"[{_DENSITY_DPI_MIN}, {_DENSITY_DPI_MAX}]（常见为把探测注册表的缩放系数 "
                  f"signature.density，如 2.875=dpi/160，抄进了 density 字段）——vp 附注与"
                  f"单位口径块按缺 density 显式降级不换算；正源 = 捕获时 device_state() "
                  f"实测注入的 dpi（如 460）", file=sys.stderr)
    return 0


def unit_context_block(capture_records: list, annotation_density: int = 0) -> str:
    """构造【单位口径】注入块：本次判定输入的单位基线 + vp↔px 换算系数。

    density 来源 = captures device_state.density（hypium_lib v2.2.53 捕获时
    实测注入）。历史 captures 无此字段 → 显式声明 vp 判据未换算、不得直接
    与 px 证据比较——降级可见，不静默。界外正值（缩放系数一类，如 2.875）
    同走降级（ux-judge 2.2.22 _density_is_dpi 值域守卫——旧码 int() 截断
    出荒谬系数的实测堵漏）。"""
    dens = sorted({int((c.get("device_state") or {}).get("density"))
                   for c in capture_records
                   if _density_is_dpi((c.get("device_state") or {}).get("density"))})
    lines = [
        "【单位口径】（判据 vp 与证据 px 分属两个单位系，按下列规则统一）",
        "- 证据全部为物理像素 px：布局树 bounds、截图尺寸、display_width/height。",
        "- 判据中带 vp 的数值为鸿蒙逻辑单位，已附注换算（如「8vp[≈24px@density480]」），"
        "比对一律用附注 px 值；无附注的 vp 值先按下方系数自行换算再比对。",
    ]
    if dens:
        for d in dens:
            lines.append(f"- 本机实测 density={d}：px = vp × {d}/160（1vp ≈ {d / 160:.2f}px）。")
        if len(dens) > 1:
            lines.append(f"- 多块屏/换屏并存（density {dens}）：判据附注统一取 "
                         f"{annotation_density or dens[0]}，跨屏证据按各自捕获的 density 换算。")
        lines.append("- 断点阈值 600/840/1440 为 vp 口径——换算为 px 后对照 display_width，"
                     "或按 px/(density/160) 折回 vp 比对。")
        lines.append("- 判据中未标注单位的数值（尺寸/间距/位置类）默认按 vp 口径处理（开发"
                     "约定）：按本机系数换算为 px 后再与证据比对；百分比/条目数/倍数/时长等"
                     "非尺寸数值不适用本条。")
    else:
        lines.append("- 本次捕获无实测 density（历史数据或读取失败）：vp 判据未换算——"
                     "禁止根据机型、截图尺寸或经验猜测 density，禁止直接拿 vp 数值与 px 证据比较；优先使用无需换算的视觉/相对证据，若结论依赖该换算则返回 skip 并说明证据不足，evidence 需注明「vp/px 单位未换算」。")
        lines.append("- 判据中未标注单位的数值（尺寸/间距/位置类）同样默认按 vp 口径处理（开发约定）——与 vp 判据同受上一条约束：未换算不得与 px 证据直接比较。")
    lines.append("- fp（字号点数）判据依赖系统字号缩放（未采集），不做自动换算，按相对大小/占比判。")
    return "\n".join(lines)


def render_inline_criteria(item: dict, density: int = 0) -> str:
    """内联检测项（ADAPT 用例级判据）的判据文本渲染。

    checkpoints 清单优先（主路径）：02 用例 test_steps 的 checkpoint 逐条透传，
    组包时确定性展开为编号意图清单——意图边界固定，checks 可 diff 可回归；
    无清单时退回整段 prompt + LLM 现场拆分指令（兼容旧 case.json）。
    v2.2.53：density>0 时 checkpoints/expected/prompt 的「N vp」附注 px
    换算（annotate_vp_px——防 vp 判据 vs px 证据的单位错配，零 LLM 依赖）。"""
    def ann(s):
        return annotate_vp_px(s, density)

    cps = item.get("checkpoints")
    if cps:
        lines = "\n".join(f"{i}. {ann(c)}" for i, c in enumerate(cps, 1))
        text = f"【检测意图清单】（逐条判定，每条输出一个 checks 元素）\n{lines}"
        expected = item.get("expected")
        if expected:
            text += f"\n\n【用例预期结果】\n{ann(expected)}"
        return text + "\n" + INTENT_LIST_DIRECTIVE
    return ann(item["prompt"]) + "\n" + INTENT_SPLIT_DIRECTIVE


def _h01_fabricated_margin(ans: dict, w: int) -> bool:
    """UX-H-01 fail 判定的留白数字自洽性检查（fabricated-geometry fail 侧，
    自老线 v2.2.86 移植——ux-judge 迁移 P1，供 audit_judgment 调用）。

    实证（run-20261012-125002 旧 run SET-001-FOLD-LAND）：fail 的
    reason/checks 自引 DOM「List bounds[44,321][2540,608]」算出留白 88px/
    3.4%，随即以「目视测量」凭空推翻为 1040px/40.2%（reason 报 1060px/
    41.0%）——fail 由自引容器 bounds 可证伪的数字支撑，即编造缺陷。

    口径（全部满足才报矛盾）：
    - reason+checks 的留白声称（「留白/空白」后 60 字内首个 px 或 % 数字，
      px 按屏宽折算为占比）取最大值 > 10%（证伪线沿用 v4.4 合计阈值口径——
      老线 v2.2.113 挂账：触发线未随 v4.17 分档阈值收紧调整，沿原口径移植；
      fail 必由超阈值数字支撑，取最大防 check 自算小数字混入稀释）；
    - 同文本自引的宽体容器 bounds（宽 ≥50% 屏宽）存在两侧留白 ≤ 10% 的
      ——自己的证据否决自己的结论。
    窄口径护栏：纯文本自洽性检查，不加载树做容器选定（卡片式布局的内容
    留白以卡片 bounds 为准；若判定同时自引全宽滚动容器又按卡片报留白，属
    证据引用混乱照样本警——audit 标警不否决、A6 单次重判保原判，误报代价
    有界，交人工复核可辨）。屏宽不可得（screen_w=0）不审计：无从证伪不当
    结论。"""
    text = str(ans.get("reason") or "")
    for c in ans.get("checks") or []:
        if isinstance(c, dict):
            text += "\n" + str(c.get("evidence") or "") + " " + str(c.get("intent") or "")
    claimed = 0.0
    for m in re.finditer(r"(?:留白|空白)[^。！？\n]{0,60}?([\d.]+)\s*(px|%|％)",
                         text):
        val = float(m.group(1))
        claimed = max(claimed, val * 100.0 / w
                      if m.group(2).lower().startswith("p") else val)
    if claimed <= 10.0:
        return False
    for m in _BOUNDS_RE.finditer(text):
        x1, x2 = int(m.group(1)), int(m.group(3))
        if x2 - x1 >= 0.5 * w and (x1 + (w - x2)) * 100.0 / w <= 10.0:
            return True
    return False


def _cited_bounds_missing_in_tree(ans: dict, layout_tree_text: str) -> bool:
    """判定文本自引的 bounds 是否全部真实存在于实际发送的布局树文本中。

    防编造坐标（引用树中不存在的节点边界）。零误报口径：自引树中不存在
    的 bounds 必为编造（压缩树以 "[x1,y1][x2,y2]" 原样字符串落文本，
    子串匹配即可）。与路径A互补——A 抓「坐标真实但结论与之矛盾」（本案
    实证：自引 [48,309][2080,1911] 全宽数据却声称留白 354px/16.6%），
    B 抓「坐标本身就是编造」（如虚构 [354,285][1774,1980]）。
    注：不用「树中最宽容器 margin」口径——GridRow/页面根/底栏恒全宽，
    adapt 真缺陷（内容居中留白）场景下该口径必误报：结构性全宽容器不
    构成「内容全宽」的反证（原版 _h01_fabricated_margin 选自引口径同因，
    判定学边界见其 docstring）。"""
    text = str(ans.get("reason") or "")
    for c in ans.get("checks") or []:
        if isinstance(c, dict):
            text += "\n" + str(c.get("evidence") or "") + " " + str(c.get("intent") or "")
    for m in _BOUNDS_RE.finditer(text):
        if m.group(0) not in (layout_tree_text or ""):
            return True
    return False


# v2.2.21 conclusion-mismatch：check.evidence 尾窗（尾约 300 字）终判词——结论引导词
# （Final decision/最终结论/Verdict）后接终判结果（pass|fail），间隔容忍 ≤8 个非字母
# 数字字符（": " / "：" / " 应为 " 等）。取尾窗内最后一次出现（终判 = 最后说的算）。
_CM_FINAL_WORD_RE = re.compile(
    r"(?:final\s+decision|最终结论|verdict)[^a-zA-Z0-9]{0,8}(pass|fail)", re.IGNORECASE)


def audit_judgment(ans: dict, item_id: str = "", screen_w: int = 0,
                   layout_tree_text: str = "") -> None:
    """输出合规 lint（判定后机械检查，标 audit_warning 不否决）：
    pass 且 reason 命中笼统话术黑名单、或 checks 审计链缺失 → 警告，供报告与人工复核。
    P1（自老线 v2.2.86 移植）：fail 侧 fabricated-geometry——留白
    声称 >10% 而自引宽体容器 bounds 算出的两侧留白 ≤10% 即编造缺陷（旧 run
    SET-001-FOLD-LAND 实证）。v2.2.4 放开 item_id 限定覆盖全部检测项
    （adapt 栅格类实证 run-20261030-120407-f99c5392），并加路径B：自引
    bounds 必须真实存在于实际发送的布局树文本（编造坐标检测，零误报）。
    标警告且触发 A6 重判（needs_rejudge 对该警告
    旁路零数字规则——数字在场但与自引证据矛盾，零数字规则不适用）。
    v2.2.1：fail 侧加 unsubstantiated-fail——verdict=fail 而 checks 非空且
    无任何 fail 检查项（fail 结论无审计链支撑，run-20261023-182708
    HEALTH-38f5d2 UX-H-03 实证：两轮 checks 5/5 pass、reason 自认 pass
    而 verdict 字段均 fail）。同样标警+强制 A6 重判、不机械改判——终态由
    执行侧复核按 failure-review 处置（量化达标 → false_positive）。
    v2.2.21：pass 侧补盲两条——①机械校正外置 audit_unsubstantiated_pass（挂
    aggregate_checks 同位先行调用：pass+issues 非空 → 升 fail 留痕）；②本函数加
    conclusion-mismatch：check.evidence 尾窗终判词与该 check 自身 verdict 矛盾
    （双向）标警。对比对象只限 check 自身 verdict、不比对整体——多 check 检测项
    「某 check 尾词 pass 而整体 fail」是合法场景（另一 check 挂了）。已机械校正
    （unsubstantiated-pass 在场）时 conclusion-mismatch 只留痕不进重判（豁免在
    needs_rejudge 侧）；unsubstantiated-fail 对已校正判定同样跳过（防互踩：其
    审计链支撑 = issues 记账本身）。"""
    if ans.get("verdict") not in ("pass", "fail"):
        return
    warnings = []
    if not (ans.get("checks")):
        warnings.append("no-checks")
    if ans.get("verdict") == "pass":
        reason = ans.get("reason") or ""
        if any(re.search(p, reason) for p in _GENERIC_PATTERNS):
            warnings.append("generic-reason")
    # v2.2.4 路径A放开：全部检测项 fail——留白声称与自引宽体容器 bounds
    # 矛盾（原仅 UX-H-01）。adapt 栅格类是同型重灾区（前科 UX-H-01
    # run-20261012 自引 bounds 被目视推翻；本次 adapt run-20261030-120407-
    # f99c5392：自引全宽数据却声称留白 354px/16.6%，原审计因 item_id 限定
    # 未覆盖而静默 fail）。
    if (ans.get("verdict") == "fail" and screen_w > 0
            and _h01_fabricated_margin(ans, screen_w)):
        warnings.append("fabricated-geometry")
    # v2.2.4 路径B：全部检测项 fail——自引 bounds 存在性核验（零误报口径，
    # 不依赖 screen_w）：判定文本自引的 bounds 必须真实存在于本请求实际
    # 发送的 layout_tree_text_parts 中，出现树中不存在的 bounds 即编造坐标。
    # 标警不否决 + A6 单次重判保原判，误报代价有界。
    if (ans.get("verdict") == "fail" and layout_tree_text
            and _cited_bounds_missing_in_tree(ans, layout_tree_text)):
        warnings.append("fabricated-geometry")
    # v2.2.1 不可审计 fail：verdict=fail 而 checks 非空且无任何 fail 检查项——
    # fail 无审计链支撑（输出契约违规，非页面缺陷）。标警+强制重判，不机械
    # 改判：终态由执行侧复核处置（量化达标 → false_positive，见 failure-review）。
    # v2.2.21 窄豁免防互踩：audit_unsubstantiated_pass 已把 pass+issues 机械升为
    # fail（先于本函数调用），该形态的审计链支撑 = issues 记账本身，不再扫进
    # unsubstantiated-fail 重判；未校正的「fail + 无支撑」形态照旧触发。
    if (ans.get("verdict") == "fail" and (ans.get("checks"))
            and not any(isinstance(c, dict) and c.get("verdict") == "fail"
                        for c in ans["checks"])
            and "unsubstantiated-pass" not in (ans.get("audit_warning") or "").split(",")):
        warnings.append("unsubstantiated-fail")
    # v2.2.21 终判词矛盾：check.evidence 尾窗终判词与该 check 自身 verdict 矛盾
    # （双向）标警+单次重判，不机械改判——issues 为空时缺陷只活在推演文本、无
    # 结构化记账，改判证据不足，交重判后既有 settle 三分支处置。实证标本
    # revalidate-b01-20261123-201922 HEALTH-681ea4 UX-H-01（checks[1].verdict
    # 为 pass 而 evidence 尾笔自陈 "Final decision: Fail."）。
    if isinstance(ans.get("checks"), list):
        for c in ans["checks"]:
            if not isinstance(c, dict) or c.get("verdict") not in ("pass", "fail"):
                continue
            tail = str(c.get("evidence") or "")[-300:]
            final_words = _CM_FINAL_WORD_RE.findall(tail)
            if final_words and final_words[-1].lower() != str(c.get("verdict")):
                warnings.append("conclusion-mismatch")
                break
    if warnings:
        # v2.2.21：先并入既有 warning 再 join（UX-H-03 bg_exempt 块同款合并模式）——
        # audit_unsubstantiated_pass 先行落 unsubstantiated-pass，整串覆盖会吃掉留痕；
        # 旧路径无既有值时合并结果与原串逐字一致，存量重放零差异。
        existing = [w for w in (ans.get("audit_warning") or "").split(",") if w]
        merged = existing + [w for w in warnings if w not in existing]
        ans["audit_warning"] = ",".join(merged)


def aggregate_checks(ans: dict) -> None:
    """总体 verdict 校正：checks 中出现 fail 而声明总体非 fail 时升级为 fail（只升不降——
    漏报/假 pass 的代价远大于多报；skip 语义留给"整项不适用"，由 LLM reason 说明）。"""
    rank = {"pass": 0, "skip": 1, "fail": 2}
    verdicts = [c.get("verdict") for c in (ans.get("checks") or [])
                if isinstance(c, dict) and c.get("verdict") in rank]
    if verdicts and max(rank[v] for v in verdicts) == 2 and ans.get("verdict") != "fail":
        ans["verdict"] = "fail"
        ans["reason"] = ("checks 审计链含 fail 但总体被声明为 "
                         f"{ans.get('verdict')}，已按审计链校正：{ans.get('reason', '')}")


def audit_unsubstantiated_pass(ans: dict) -> None:
    """v2.2.21 pass 侧机械校正：verdict=pass 而 issues 非空（规范化后）→ 升 fail。

    issues = 缺陷记录（输出契约四元组），pass+issues 按定义为自相矛盾——机制是
    输出契约 verdict 先行 × 自回归 write-once：结论字段在作业之前只能靠目视先验
    猜、发射后不可撤回（标本 revalidate-b01-20261123-201922 HEALTH-681ea4
    UX-H-01：verdict=pass 而 issues 如实记账完整缺陷，真缺陷蒸发、advised=0，
    用户定性漏报型严重误判）。与 aggregate_checks 同一教义、同一接线位、同一
    文案风格：只升不降——漏报/假 pass 的代价远大于多报；升级方向机械做，降级
    方向经重判二次举证（settle_rejudge）。reason 前缀留校正痕；audit_warning 落
    unsubstantiated-pass 供报告/人工复核定位。下游零改动自动到位：verdict 变
    fail → apply_advisory_mark 盖 advisory:true → issues 条目传播（v2.2.17）→
    汇总单列 advised → 04/ux_sync 建议修改项。误伤实证（61 份真实判定全量重放）：
    pass+issues 仅标本 1 份，UX-H-01 为全库唯一 advisory 检测项——万一误伤落
    「建议修改项」软落点可 failure-review 翻案；非 advisory 项误伤走 hard fail
    复核兜底，实证 0 次。"""
    if (ans.get("verdict") == "pass"
            and any(isinstance(i, dict) for i in (ans.get("issues") or []))):
        ans["verdict"] = "fail"
        ans["reason"] = ("issues 已记录缺陷但总体声明为 pass，已按 issues 审计链校正："
                         + str(ans.get("reason") or ""))
        warnings = [w for w in (ans.get("audit_warning") or "").split(",") if w]
        if "unsubstantiated-pass" not in warnings:
            warnings.append("unsubstantiated-pass")
        ans["audit_warning"] = ",".join(warnings)


# --------------------------------------------------------------------------
# v2.2.24 判定调度三件（A3 确定性 skip / A2 断点续判 / A6 泛化重判）——纯函数，离线可测

# A3：前置确定性 skip 规则注册表（item id → 信号名）。只收「证据可机械确证」的规则：
# UX-H-04 键盘遮挡的前提是页面有输入能力，而布局树的输入节点有强指示（类型名或
# 非空 hint 占位）。**UX-H-05 不在此列**：弹窗指示词无法收敛（ContainerModal 是
# 原子化服务容器常驻噪声、DialogCall 等自定义弹窗无统一类型、171840 自发权限弹窗
# 反例——收紧会假 skip 虚增通过率，实证放弃，见文件头）。
DET_SKIP_RULES = {"UX-H-04": "no_text_input"}

# 输入类节点指示：a11y 树 type 词表 + 非空 hint（占位符是输入框特征，实测
# SearchField+「搜索关键词」）。判定树只扫 captures.json 引用的（_probe/_sig 探针
# 树不进判定输入）。
_INPUT_TYPE_TOKENS = ("textinput", "textfield", "searchfield", "richeditor",
                      "textarea", "editor")

# v2.2.25 审计⑤：Web 容器节点指示——树不展开 Web 内部输入框（a11y 已知常态），
# 零输入 token 不构成「页面无输入」证据，含此节点的树禁用确定性 skip。
_WEB_TYPE_TOKENS = ("web",)


EVIDENCE_SCHEMA_VERSION = "ux-judge.evidence/v1"


def resolve_explicit_evidence(case, pairs, captures):
    """Resolve role -> capture IDs; never infer a role from filenames or tags."""
    if case.get("evidence_schema") != EVIDENCE_SCHEMA_VERSION:
        raise ValueError("Explicit evidence requires evidence_schema: " + EVIDENCE_SCHEMA_VERSION)
    if not pairs:
        raise ValueError("Explicit evidence requires detectionItems")
    if not isinstance(captures, list) or not all(isinstance(c, dict) for c in captures):
        raise ValueError("captures.json must be an array of capture objects")
    points = case.get("capturePoints")
    if not isinstance(points, list) or not points:
        raise ValueError("capturePoints must be a non-empty array")
    point_ids = set()
    for point in points:
        key = point.get("id") if isinstance(point, dict) else None
        if not isinstance(key, str) or not key.strip() or key in point_ids:
            raise ValueError("Invalid or duplicate capturePoints.id: " + str(key))
        if not isinstance(point.get("description"), str) or not point["description"].strip():
            raise ValueError("capturePoints.description is required: " + key)
        point_ids.add(key)
    by_id = {}
    for capture in captures:
        key = capture.get("capture_id")
        if not isinstance(key, str) or key not in point_ids or key in by_id:
            raise ValueError("Undeclared, missing or duplicate captures.capture_id: " + str(key))
        by_id[key] = capture
    resolved, item_ids = [], set()
    for item, cfg in pairs:
        iid = item.get("id")
        if iid in item_ids:
            raise ValueError("Duplicate detection item: " + str(iid))
        item_ids.add(iid)
        if item.get("_missing"):
            raise ValueError("Unknown detection item: " + str(iid))
        binding = cfg.get("evidence")
        if not isinstance(binding, dict) or not binding:
            raise ValueError(f"{iid}: evidence role bindings are required")
        requirements = item.get("evidenceRequirements") or [
            {"role": "observations", "min": 1}]
        roles = {r["role"]: r for r in requirements}
        if set(binding) - set(roles):
            raise ValueError(f"{iid}: unknown evidence roles: {sorted(set(binding)-set(roles))}")
        selected = {}
        for role, requirement in roles.items():
            refs = binding.get(role)
            if (not isinstance(refs, list) or any(not isinstance(v, str) for v in refs)
                    or len(set(refs)) != len(refs) or len(refs) < requirement.get("min", 1)):
                raise ValueError(f"{iid}: role {role} requires at least {requirement.get('min', 1)} unique capture references")
            for ref in refs:
                if ref not in point_ids or ref not in by_id:
                    raise ValueError(f"{iid}: role {role} references missing capture {ref}")
                record = selected.setdefault(ref, dict(by_id[ref], evidence_roles=[]))
                record["evidence_roles"].append(role)
        if iid == "UX-H-02" and set(binding["before_scroll"]) & set(binding["after_scroll"]):
            raise ValueError(f"{iid}: before_scroll and after_scroll must use distinct captures")
        if iid == "UX-H-02":
            before_paths = {os.path.normcase(os.path.normpath(by_id[r].get("screenshot", "")))
                            for r in binding["before_scroll"]}
            after_paths = {os.path.normcase(os.path.normpath(by_id[r].get("screenshot", "")))
                           for r in binding["after_scroll"]}
            if before_paths & after_paths:
                raise ValueError(f"{iid}: before_scroll and after_scroll must use distinct screenshot files")
        configured = dict(cfg, _explicit_captures=list(selected.values()))
        resolved.append((item, configured))
    return resolved


def _select_captures(item: dict, capture_records: list) -> list:
    """Only resolved capture ID references may select judgment evidence."""
    if not item.get("_explicit_captures"):
        raise ValueError("Explicit evidence must be resolved before selecting captures")
    return list(item["_explicit_captures"])


def validate_capture_inputs(case_dir, pairs, captures):
    """Validate selected evidence before any model request; never turn bad mapping into skip."""
    problems = []
    for item, config in pairs:
        if item.get("_missing"):
            continue
        merged = dict(item)
        merged.update({k: v for k, v in config.items()
                       if k in ("_explicit_captures",) and v})
        selected = _select_captures(merged, captures)
        for capture in selected:
            for key in ("screenshot", "layout_tree"):
                value = capture.get(key)
                if key == "layout_tree" and not value:
                    continue  # Layout evidence is optional in the public input contract.
                if not isinstance(value, str) or not value or not os.path.isfile(os.path.join(case_dir, value)):
                    problems.append(f"{item['id']}: {capture.get('name')!r} missing {key}: {value!r}")
    if problems:
        raise ValueError("UX input validation failed before model call: " + "; ".join(problems))


def _walk_visible(tree_path: str):
    """逐节点 yield 原始树 attributes（visible 过滤与 compact_layout_tree 一致）。"""
    with open(tree_path, encoding="utf-8") as f:
        root = json.load(f)
    stack = [root]
    while stack:
        n = stack.pop()
        if not isinstance(n, dict):
            continue
        a = n.get("attributes", {}) or {}
        if a.get("visible", True) not in (False, "false", 0):
            yield a
        stack.extend(n.get("children", []))


def deterministic_skip(item: dict, case_dir: str, capture_records: list):
    """A3：前置确定性规则判 skip（零 LLM）——命中返回 skip answer，None = 继续走 LLM。

    规则（当前仅 UX-H-04 / no_text_input）：本项判定输入（captures 引用的全部布局树，
    选择逻辑与 judge_item 一致：_select_captures）中零输入类节点 →
    页面无输入能力，键盘遮挡检测不适用。护栏：树缺失/退化（总可见节点 <10）不触发
    ——a11y dump 失败不能当「无输入」证据（防假 skip 虚增通过率）；树含 Web 容器
    节点不触发（Web 内输入框不进 a11y 树，零 token 不是「无输入」证据，v2.2.25）。
    语料验证：9 run 30/30 与 LLM 实判一致（LLM 均判 skip「页面无输入框」）。"""
    rule = DET_SKIP_RULES.get(item.get("id"))
    if rule != "no_text_input" or not item.get("uses_layout_tree", True):
        return None
    recs = _select_captures(item, capture_records)
    tree_paths = [os.path.join(case_dir, c["layout_tree"])
                  for c in recs if c.get("layout_tree")]
    if not tree_paths:
        return None
    n_nodes, n_trees = 0, len(tree_paths)
    for tp in tree_paths:
        try:
            for a in _walk_visible(tp):
                n_nodes += 1
                t = str(a.get("type") or "").lower()
                if any(tok in t for tok in _WEB_TYPE_TOKENS):
                    return None  # Web 容器：内部输入框不进树，零 token ≠ 无输入
                if (any(tok in t for tok in _INPUT_TYPE_TOKENS)
                        or str(a.get("hint") or "").strip()):
                    return None  # 发现输入能力 → 不 skip，照常送 LLM
        except (json.JSONDecodeError, OSError):
            return None  # 树不可读 = 证据不足，不判「无输入」
    if n_nodes < 10:
        return None  # 退化树（dump 失败/空页）不构成「无输入」证据
    return {"item_id": item["id"], "item_name": item.get("name"), "verdict": "skip",
            "reason": f"确定性前置规则：{n_trees} 棵布局树共 {n_nodes} 可见节点均无输入类"
                      "节点（TextInput/TextField/SearchField/RichEditor/TextArea 或非空"
                      " hint）——页面无输入能力，键盘遮挡检测不适用（零 LLM）",
            "issues": [], "checks": [], "confidence": 0.95,
            "deterministic": True, "model": None,
            "screenshots_used": []}


def _single_frame_scroll_note(item: dict, imgs: list, recs: list, case_dir: str) -> str:
    """UX-H-06 单帧证据形态机器注记（v2.2.5）。

    触发：UX-H-06 且证据截图仅 1 张（无滚动序列，跨截图对照不可用——悬浮识别、
    滚动终点确认全部失效，边缘截断在「滚动位置」与「真实截断」之间不可区分）。
    扫描该帧布局树，几何判据与 agent_ux_health.md 检测项 6 情况 B 同源：
    - 垂直滚动容器：scrollable/Scroll/List 命中且高度 > 屏高 30%（同时占满
      宽高的主页面滚动容器按此归类）
    - 水平滚动容器：scrollable/Scroll/List/Swiper 命中且宽 > 屏宽 80%、
      高 < 屏高 20%（窄条横滑）
    分流：滚动容器内的上/下（垂直）与左/右（水平）边缘截断、底部系统导航对
    滚动内容的遮挡、悬浮元素压盖滚动内容 → 指示记 pass（reason 注明单帧+
    可滚动）；单帧可判定类照常判定；无任何滚动容器 → 反向收紧（单帧即全页，
    边缘截断不得以「可能滚动移出」豁免）。
    护栏（照 deterministic_skip 先例）：树缺失/不可读/退化（<10 可见节点）→
    返回空串不注入（无机器事实不豁免，照常判定）；屏幕尺寸不可解析的树不产出
    事实；逃生阀 HYPIUM_SINGLE_FRAME_SCROLL_NOTE=0。机械提供事实与分流指令，
    不否决判定。"""
    if item.get("id") != "UX-H-06" or len(imgs) != 1:
        return ""
    if os.environ.get("HYPIUM_SINGLE_FRAME_SCROLL_NOTE", "1") == "0":
        return ""
    tree_paths = [os.path.join(case_dir, c["layout_tree"])
                  for c in recs if c.get("layout_tree")]
    if not tree_paths:
        return ""
    vertical, horizontal = [], []
    n_visible = 0
    for tp in tree_paths:
        try:
            with open(tp, encoding="utf-8") as f:
                root = json.load(f)
        except (json.JSONDecodeError, OSError):
            return ""  # 树不可读 = 证据不足，不豁免
        if not isinstance(root, dict):
            continue
        m = _BOUNDS_RE.search(str((root.get("attributes") or {}).get("bounds") or ""))
        if not m:
            continue  # 屏幕尺寸不可解析 → 几何判据无从验证，该树不产出事实
        try:
            screen_w = int(m.group(3)) - int(m.group(1))
            screen_h = int(m.group(4)) - int(m.group(2))
        except (ValueError, IndexError):
            continue
        if screen_w <= 0 or screen_h <= 0:
            continue
        stack = [root]
        while stack:
            n = stack.pop()
            if not isinstance(n, dict):
                continue
            a = n.get("attributes", {}) or {}
            if a.get("visible", True) not in (False, "false", 0):
                n_visible += 1
                t = str(a.get("type") or "").lower()
                if (a.get("scrollable") in (True, "true", 1)
                        or any(tok in t for tok in ("scroll", "list", "swiper"))):
                    bm = _BOUNDS_RE.search(str(a.get("bounds") or ""))
                    if bm:
                        try:
                            w = int(bm.group(3)) - int(bm.group(1))
                            h = int(bm.group(4)) - int(bm.group(2))
                        except (ValueError, IndexError):
                            w = h = 0
                        if h > screen_h * 0.3:
                            vertical.append((a.get("type"), str(a.get("bounds") or ""),
                                             h, screen_h))
                        elif w > screen_w * 0.8 and h < screen_h * 0.2:
                            horizontal.append((a.get("type"), str(a.get("bounds") or ""),
                                               w, screen_w))
            stack.extend(n.get("children", []))
    if n_visible < 10:
        return ""  # 退化树不构成豁免证据（与 deterministic_skip 护栏同口径）
    header = ("【单帧滚动事实（机器注记 v2.2.5，机械事实不否决判定）】"
              "本检测项证据仅 1 张截图，无滚动序列——跨截图对照（悬浮识别/滚动终点）"
              "不可用。DOM 扫描结果：")
    if not vertical and not horizontal:
        return (header + "无任何垂直/水平滚动容器——单帧即全页（静态页内容不可能滚出"
                "可视区）。边缘截断照常判定，不得以「可能滚动移出」为由豁免。")
    lines = [header]
    for typ, b, h, sh in vertical[:3]:
        lines.append(f"- 垂直滚动容器 type={typ} bounds={b}（高 {h}px / 屏高 {sh}px）")
    for typ, b, w, sw in horizontal[:3]:
        lines.append(f"- 水平滚动容器 type={typ} bounds={b}（宽 {w}px / 屏宽 {sw}px）")
    lines.append(
        "判定分流：\n"
        "① 记 pass 且 reason 注明「单帧+可滚动容器，按 pass 处理」：垂直滚动容器内"
        "内容在可视区上/下边缘的截断、底部系统导航对滚动内容的遮挡；水平滚动容器内"
        "内容在左/右边缘的截断；悬浮元素对滚动内容的压盖（v4.2 豁免沿用——单帧下悬浮"
        "识别以被压盖对象 bounds 是否落在上述滚动容器内为归属判据，替代跨截图对照）。\n"
        "② 照常判定（单帧可判定类，防线不撤）：顶部状态栏入侵（含沉浸式豁免）；同视口"
        "控件互相压盖/文字裁切；上下边缘截断且内容不属于垂直滚动容器（固定底栏按钮缺角"
        "等）；左右边缘截断且内容不属于水平滚动容器；悬浮元素遮挡滚动容器外的固定交互"
        "控件（底部 TabBar/常驻按钮/输入框）；悬浮元素自身被屏幕边缘裁切/越界。")
    return "\n".join(lines)


_LIST_END_MARKERS = ("已经到达底部", "没有更多", "到底了")


def _h03_scroll_container_note(item: dict, recs: list, case_dir: str) -> str:
    """UX-H-03 滚动容器事实机器注记（v4.21；v4.24 扩横向扫描/Grid 精确匹配/截断豁免；
    v4.25 扩截断嫌疑文本清单——含包含关系判定）。

    触发：UX-H-03（不限截图张数——滚动序列末帧同样适用排除项④，与 v2.2.5
    单帧限定为有意设计差异）且任一证据树扫到垂直或水平滚动容器。扫描口径与
    _single_frame_scroll_note（v2.2.5）同源：scrollable 属性 / Scroll/List/
    WaterFlow/Swiper 子串命中 + Grid 精确匹配（t=="grid"——GridRow/GridCol
    是断点栅格不滚动、GridItem 是条目，子串 "grid" 会三者全误命中，必须
    精确匹配）。几何分流照 v2.2.5：高 > 屏高 30% → 垂直；宽 > 屏宽 80% 且
    高 < 屏高 20% → 水平（窄条横滑）。附加事实：条目节点计数
    （FlowItem/GridItem/ListItem——瀑布流/栅格语义识别）与列表终结标记
    （Text 含 _LIST_END_MARKERS 词表——保守子串匹配，命中才注记，未命中
    不阻断排除项适用；「查看更多/加载更多」不在词表，不误命中）。多帧证据
    （page_views 逐屏滚动序列）跨帧合并：容器按 (type,bounds) 去重、条目
    计数取各帧最大（逐帧求和虚增计数会反向阻断排除项④豁免）、终结标记按
    文本去重。
    v4.25 截断嫌疑：文本节点是任一几何达标滚动容器的子孙、且底边≥容器
    底−2px 或顶边≤容器顶+2px（水平容器同理左右贴边，±2px 容差=包含关系
    判定）时列入截断嫌疑清单——其容器高度是截断残高而非字号上界（实证：
    残高 32px、完整行框 39px），字号判定先剔除再谈判定。包含关系必须成立：
    不在滚动容器内的文本不列（tabbar 反例：顶边恰与 Scroll 底边重合但非
    子孙）。滚动祖先仅计几何达标的容器（与垂直/水平分流同源），祖先链随
    DFS 携带；跨帧按 (文本,bounds) 去重、上限 6 处防注记膨胀。 shopTest
    run-20261123-134600 HEALTH-f170d 实证触发：md 副标题底边=List 底=1980
    （同组件 sm 侧行框 39px），judge 曾以残高 32px 推算 16-18px 判 fail。
    交付：滚动位置语义判读指令——瀑布流变高卡片、末态不满铺不构成排版
    缺陷证据（v4.21）；滚动容器内及其视口边缘的内容截断/裁切单帧无法区分
    滚动位置投影与结构性裁切，判 skip 注记「滚动容器内截断，单帧不可归因」
    （v4.24 排除项⑥）；结构性缺陷需正面判据（重叠/越界/零负间距、滚动
    容器外的挤压裁切）；截断嫌疑样本的字号剔除指令（v4.25）。
    护栏（照 v2.2.5 先例）：树缺失/不可读/退化（<10 可见节点）→ 空串；
    无垂直且无水平滚动容器 → 空串（非滚动页不适用滚动位置语义，照常判定）。
    逃生阀 HYPIUM_H03_SCROLL_NOTE=0。机械提供事实与判读指令，不否决判定。"""
    if item.get("id") != "UX-H-03":
        return ""
    if os.environ.get("HYPIUM_H03_SCROLL_NOTE", "1") == "0":
        return ""
    tree_paths = [os.path.join(case_dir, c["layout_tree"])
                  for c in recs if c.get("layout_tree")]
    if not tree_paths:
        return ""
    vertical, horizontal, item_counts, end_markers = [], [], {}, []
    truncated = []
    n_visible = 0
    for tp in tree_paths:
        try:
            with open(tp, encoding="utf-8") as f:
                root = json.load(f)
        except (json.JSONDecodeError, OSError):
            return ""  # 树不可读 = 证据不足，不注入
        if not isinstance(root, dict):
            continue
        m = _BOUNDS_RE.search(str((root.get("attributes") or {}).get("bounds") or ""))
        if not m:
            continue  # 屏幕尺寸不可解析 → 该树不产出事实
        try:
            screen_w = int(m.group(3)) - int(m.group(1))
            screen_h = int(m.group(4)) - int(m.group(2))
        except (ValueError, IndexError):
            continue
        if screen_w <= 0 or screen_h <= 0:
            continue
        tree_vertical, tree_horizontal, tree_counts, tree_markers = [], [], {}, []
        tree_truncated = []
        stack = [(root, ())]
        while stack:
            n, scroll_ancestors = stack.pop()
            if not isinstance(n, dict):
                continue
            a = n.get("attributes", {}) or {}
            container_geometry = None
            container_horizontal = False
            if a.get("visible", True) not in (False, "false", 0):
                n_visible += 1
                t = str(a.get("type") or "").lower()
                if (a.get("scrollable") in (True, "true", 1)
                        or any(tok in t for tok in ("scroll", "list", "waterflow", "swiper"))
                        or t == "grid"):
                    bm = _BOUNDS_RE.search(str(a.get("bounds") or ""))
                    if bm:
                        try:
                            cx1, cy1, cx2, cy2 = (int(bm.group(i)) for i in (1, 2, 3, 4))
                        except (ValueError, IndexError):
                            cx1 = cy1 = cx2 = cy2 = 0
                        w = cx2 - cx1
                        h = cy2 - cy1
                        if h > screen_h * 0.3:
                            tree_vertical.append((a.get("type"), str(a.get("bounds") or "")))
                            container_geometry = (cx1, cy1, cx2, cy2)
                        elif w > screen_w * 0.8 and h < screen_h * 0.2:
                            tree_horizontal.append((a.get("type"), str(a.get("bounds") or "")))
                            container_geometry = (cx1, cy1, cx2, cy2)
                            container_horizontal = True
                if any(tok in t for tok in ("flowitem", "griditem", "listitem")):
                    key = str(a.get("type") or "条目")
                    tree_counts[key] = tree_counts.get(key, 0) + 1
                txt = str(a.get("text") or "")
                if txt and any(k in txt for k in _LIST_END_MARKERS):
                    tree_markers.append((txt, str(a.get("bounds") or "")))
                # v4.25 截断嫌疑：文本是几何达标滚动容器的子孙且边缘贴合
                # （±2px 容差）——垂直容器看上下边、水平容器看左右边；包含
                # 关系由祖先链携带保证（不在容器内的文本不列，tabbar 反例）
                if txt and scroll_ancestors:
                    tb = _BOUNDS_RE.search(str(a.get("bounds") or ""))
                    if tb:
                        try:
                            tx1, ty1, tx2, ty2 = (int(tb.group(i)) for i in (1, 2, 3, 4))
                        except (ValueError, IndexError):
                            tx1 = ty1 = tx2 = ty2 = -1
                        for (gx1, gy1, gx2, gy2), ah in scroll_ancestors:
                            hit = ((ty2 >= gy2 - 2 or ty1 <= gy1 + 2) if not ah
                                   else (tx2 >= gx2 - 2 or tx1 <= gx1 + 2))
                            if hit:
                                tree_truncated.append((txt, str(a.get("bounds") or "")))
                                break
            child_ancestors = scroll_ancestors
            if container_geometry is not None:
                child_ancestors = scroll_ancestors + ((container_geometry, container_horizontal),)
            stack.extend((c, child_ancestors) for c in (n.get("children") or []))
        # 跨帧合并（page_views 逐屏滚动序列是多帧常态）：容器按 (type,bounds)
        # 去重；条目计数取各帧最大——逐帧求和会虚增（排除项④按条目数归因，
        # 计数虚增会反向阻断豁免）；终结标记按文本去重
        for v in tree_vertical:
            if v not in vertical:
                vertical.append(v)
        for hz in tree_horizontal:
            if hz not in horizontal:
                horizontal.append(hz)
        for k, c in tree_counts.items():
            if c > item_counts.get(k, 0):
                item_counts[k] = c
        for mk in tree_markers:
            if not any(mk[0] == e[0] for e in end_markers):
                end_markers.append(mk)
        # 截断嫌疑跨帧按 (文本,bounds) 去重（同帧文本在不同容器边缘重复贴合
        # 只列首命中；滚动序列各帧同文本位置漂移按位置分列）
        for tk in tree_truncated:
            if tk not in truncated:
                truncated.append(tk)
    if n_visible < 10:
        return ""  # 退化树不构成事实（与 v2.2.5 护栏同口径）
    if not vertical and not horizontal:
        return ""  # 无滚动容器：非滚动页照常判定，不注入
    lines = [("【滚动容器事实（UX-H-03 机器注记 v4.25，机械事实不否决判定）】"
              "本页存在滚动容器——排版判定须区分「滚动位置表现」与「结构性缺陷」。"
              "DOM 扫描结果：")]
    for typ, b in vertical[:3]:
        lines.append(f"- 垂直滚动容器 type={typ} bounds={b}")
    for typ, b in horizontal[:3]:
        lines.append(f"- 水平滚动容器 type={typ} bounds={b}")
    if item_counts:
        seg = "、".join(f"{k}×{v}" for k, v in sorted(item_counts.items()))
        lines.append(f"- 容器内条目节点（单帧最大）：{seg}")
    for txt, b in end_markers[:2]:
        lines.append(f"- 列表终结标记：Text「{txt}」bounds={b}")
    if truncated:
        lines.append(f"- 截断嫌疑文本（v4.25 字号取样剔除，共 {len(truncated)} 处）：")
        for txt, b in truncated[:6]:
            lines.append(f"  - Text「{txt}」bounds={b}")
    lines.append(
        "判读（检测标准 3 排除项③④⑥）：瀑布流（WaterFlow/FlowItem）变高卡片、"
        "滚动容器末态不满铺（末列断档/单侧列空白）不构成排版缺陷证据——内容量"
        "耗尽在瞬时视口上的投影，单帧或滚动末帧均无法区分数据归因与布局归因，"
        "出现终结标记时按内容量耗尽处理。上述滚动容器内及其视口边缘的内容"
        "截断/裁切（文字半截、图片切边、卡片半露）同样不构成缺陷证据——单帧"
        "截图无法区分「滚动位置投影（滚动后内容完整可见）」与「结构性裁切"
        "（滚动也救不回）」，可滚动前提下误报概率远大于漏报：不判 fail，"
        "确需定性时判 skip 并注记「滚动容器内截断，单帧不可归因」，不得以"
        "截图目视「被裁」为由对滚动容器内内容适用「内部挤压裁切」正面判据。"
        "结构性排版缺陷须以正面判据为准（布局树可证且跨滚动位置稳定：卡片"
        "重叠/越界/相邻间距零或负、滚动容器外的卡片内部挤压裁切），"
        "「高度差+空白」无结构性事实支撑不得判 fail。")
    if truncated:
        lines.append(
            "字号子意图（检测标准 1，v4.25）：上述截断嫌疑样本的容器高度是"
            "截断残高而非字号上界（实证：残高 32px、完整行框 39px）——一律"
            "剔除、不参与 A/B/C 判定，不得以残高或比例推算字号；剔除后该类"
            "无有效样本判 skip 并注记「截断样本，字号取样不足」。不在滚动"
            "容器内的文本（容器外的底栏标签等）不适用截断嫌疑——边缘重合"
            "不算，包含关系必须成立。")
    return "\n".join(lines)


def _h03_font_note(item: dict, recs: list, case_dir: str, density: int = 0) -> str:
    """UX-H-03 字号 B 指标事实机器注记（ux-judge 2.2.23，v4.26：枚举/求最小/比阈值由
    Python 算到底，探针 probe-ef-20261126 三臂对照定稿）。

    指标 B = 文字容器高度 H = bounds 上下边之差（字号上界，语言无关的主指标）。
    v4.25 注记只列截断嫌疑样本，枚举有效样本、求最小 H、与阈值比较仍由判定层
    手算——readTest run-supp-B01-lg-20261125-163259 HEALTH-d85d6a4a UX-H-03 实证：
    模型枚举样本、剔除嫌疑全部正确，却把「42px vs 24px」写成「低于」判 fail
    （evidence 尾部自纠「本条更正为pass」，但 verdict 字段已发出收不回）。
    本注记把确定性部分做完：可见文本节点（跨帧按 (文本,bounds) 去重）→ 剔除
    截断嫌疑（口径与 _h03_scroll_container_note v4.25 同源）→ 低于阈值的节点
    清单（上限 6 条，超出标明截断）→ 有效样本最小 H；有效样本为空时显式写
    「0 个」而不落「未命中」（无样本可比对 ≠ 未命中，检测标准此时判 skip）。
    边界：只覆盖 B 指标。A+C 次级路径（中文且满行样本 W/N——朴素计算在折行/
    中英混排样本上系统性失真，不可机械）、样本范围归属（海报图内文字、系统
    组件等豁免）照检测标准由判定层执行。
    护栏（照 v2.2.5/v4.21 先例）：非 UX-H-03 → 空串；树缺失/不可读/退化
    （<10 可见节点）→ 空串；density 缺失或界外（_density_is_dpi）→ 不产出
    阈值比对行（显式降级，禁止静默猜系数）。逃生阀 HYPIUM_H03_FONT_NOTE=0。
    机械提供事实，不否决判定。"""
    if item.get("id") != "UX-H-03":
        return ""
    if os.environ.get("HYPIUM_H03_FONT_NOTE", "1") == "0":
        return ""
    tree_paths = [os.path.join(case_dir, c["layout_tree"])
                  for c in recs if c.get("layout_tree")]
    if not tree_paths:
        return ""
    samples = {}  # (text, bounds) -> {"h": 容器高, "type": 节点类型, "suspect": 截断嫌疑}
    n_visible = 0
    for tp in tree_paths:
        try:
            with open(tp, encoding="utf-8") as f:
                root = json.load(f)
        except (json.JSONDecodeError, OSError):
            return ""  # 树不可读 = 证据不足，不注入
        if not isinstance(root, dict):
            continue
        m = _BOUNDS_RE.search(str((root.get("attributes") or {}).get("bounds") or ""))
        if not m:
            continue  # 屏幕尺寸不可解析 → 该树不产出事实
        try:
            screen_w = int(m.group(3)) - int(m.group(1))
            screen_h = int(m.group(4)) - int(m.group(2))
        except (ValueError, IndexError):
            continue
        if screen_w <= 0 or screen_h <= 0:
            continue
        stack = [(root, ())]
        while stack:
            n, scroll_ancestors = stack.pop()
            if not isinstance(n, dict):
                continue
            a = n.get("attributes", {}) or {}
            container_geometry = None
            container_horizontal = False
            if a.get("visible", True) not in (False, "false", 0):
                n_visible += 1
                t = str(a.get("type") or "").lower()
                if (a.get("scrollable") in (True, "true", 1)
                        or any(tok in t for tok in ("scroll", "list", "waterflow", "swiper"))
                        or t == "grid"):
                    bm = _BOUNDS_RE.search(str(a.get("bounds") or ""))
                    if bm:
                        try:
                            cx1, cy1, cx2, cy2 = (int(bm.group(i)) for i in (1, 2, 3, 4))
                        except (ValueError, IndexError):
                            cx1 = cy1 = cx2 = cy2 = 0
                        if cy2 - cy1 > screen_h * 0.3:
                            container_geometry = (cx1, cy1, cx2, cy2)
                        elif cx2 - cx1 > screen_w * 0.8 and cy2 - cy1 < screen_h * 0.2:
                            container_geometry = (cx1, cy1, cx2, cy2)
                            container_horizontal = True
                txt = str(a.get("text") or "")
                if txt:
                    tb = _BOUNDS_RE.search(str(a.get("bounds") or ""))
                    if tb:
                        try:
                            tx1, ty1, tx2, ty2 = (int(tb.group(i)) for i in (1, 2, 3, 4))
                        except (ValueError, IndexError):
                            tx1 = ty1 = tx2 = ty2 = -1
                        suspect = False
                        for (gx1, gy1, gx2, gy2), ah in scroll_ancestors:
                            hit = ((ty2 >= gy2 - 2 or ty1 <= gy1 + 2) if not ah
                                   else (tx2 >= gx2 - 2 or tx1 <= gx1 + 2))
                            if hit:
                                suspect = True
                                break
                        key = (txt, str(a.get("bounds") or ""))
                        rec = samples.setdefault(key, {
                            "h": ty2 - ty1, "type": str(a.get("type") or ""), "suspect": False})
                        rec["suspect"] = rec["suspect"] or suspect
            child_ancestors = scroll_ancestors
            if container_geometry is not None:
                child_ancestors = scroll_ancestors + (
                    (container_geometry, container_horizontal),)
            stack.extend((c, child_ancestors) for c in (n.get("children") or []))
    if n_visible < 10:
        return ""  # 退化树不构成事实（与 v2.2.5 护栏同口径）
    valid = sorted(((v["h"], k, v["type"]) for k, v in samples.items() if not v["suspect"]))
    suspects = [k for k, v in samples.items() if v["suspect"]]
    lines = [("【字号 B 指标事实（UX-H-03 机器注记 v4.26，机械事实不否决判定）】"
              "指标 B = 文字容器高度 H = bounds 上下边之差（字号上界）；截断嫌疑口径与"
              "滚动容器注记同源（滚动容器子孙且边缘贴合 ±2px）。DOM 扫描结果：")]
    threshold_px = None
    if isinstance(density, (int, float)) and density > 0 and _density_is_dpi(density):
        threshold_px = 8 * density / 160.0
        px_txt = (f"{threshold_px:.0f}" if abs(threshold_px - round(threshold_px)) < 0.05
                  else f"{threshold_px:.1f}")
        lines.append(f"- 阈值：8vp[≈{px_txt}px@density{density}]（与判据附注同源换算，px 对 px 比对）")
    else:
        lines.append("- 阈值：本次捕获无合法 density，不产出阈值比对"
                     "（字号下限子意图按检测标准判 skip）")
    lines.append(f"- 可见文本节点 {len(samples)} 个（跨帧去重，含状态栏等系统文本）；"
                 f"截断嫌疑 {len(suspects)} 个已剔除、不参与 B 判定")
    if threshold_px is not None and valid:
        below = [s for s in valid if s[0] < threshold_px]
        if below:
            # 命中清单上限 6 条防注记膨胀（同 v4.25 嫌疑清单）；超出须标明——
            # 否则「N 个」与实列条数对不上，判定层可能把截断清单当全量
            mark = "，仅列前 6 条" if len(below) > 6 else ""
            lines.append(f"- 低于阈值的文本节点 {len(below)} 个 → B 主指标命中（零容差{mark}）：")
            for h, (txt, b), typ in below[:6]:
                lines.append(f"  - {typ}「{txt[:24]}」bounds={b} H={h}px")
        else:
            lines.append("- 低于阈值的文本节点：0 个 → B 主指标未命中")
    if valid:
        h, (txt, b), typ = valid[0]
        lines.append(f"- 有效样本最小 H={h}px：{typ}「{txt[:24]}」bounds={b}")
    else:
        # 无有效样本 ≠ 未命中（ux-judge 2.2.23 review 硬化）：valid 为空时旧写法
        # 仍落「0 个 → 未命中」，与检测标准「剔除后无有效样本判 skip」相悖
        lines.append("- 有效样本 0 个（无可见文本或全部为截断嫌疑）：B 主指标无样本"
                     "可比对、不构成「未命中」——按检测标准判 skip 并注记"
                     "「截断样本，字号取样不足」")
    lines.append(
        "判读：本注记只覆盖 B 容器级主指标的枚举与阈值比较，不是检测项结论——"
        "低于阈值节点的范围归属（海报图内文字、系统组件等豁免）与 A+C 次级路径"
        "（中文且满行样本 W/N）照检测标准由判定层执行；字号子意图的 check 须引用"
        "上述事实（低于阈值节点数与最小 H），结论与本注记不一致时必须在 evidence "
        "写明依据（如 A+C 命中样本）。")
    return "\n".join(lines)


def load_valid_judgment(jf: str, captures_file: str = None):
    """A2 断点续判：judgments/<item>.json 存在且 verdict 合法 → 复用。

    合法 = verdict ∈ {pass,fail,skip} 且非中断标记（interrupted=True 是调用失败
    的 fail 占位——重跑必须重判，不能把网络错误当判定结论续传）。
    v2.2.25 审计①输入指纹：判定文件必须晚于 captures.json 定稿（mtime）——
    captures 更新 = 证据已被重执行替换，旧判定对着新截图判旧结论，作废重判。
    --run-dir 重放不重执行（captures 旧于判定）不受影响；captures.json 不存在
    （blocked/gated 无捕获）时跳过指纹校验。"""
    if not os.path.isfile(jf):
        return None
    try:
        with open(jf, encoding="utf-8") as f:
            prior = json.load(f)
    except (json.JSONDecodeError, OSError):
        return None
    if prior.get("verdict") not in ("pass", "fail", "skip") or prior.get("interrupted"):
        return None
    if captures_file and os.path.isfile(captures_file):
        try:
            if os.path.getmtime(jf) < os.path.getmtime(captures_file):
                return None  # 判定早于捕获物定稿：证据已换代，作废
        except OSError:
            return None
    return prior


def audit_capture_references(answer: dict, captures: list) -> None:
    """只校验结构化引用；不从自由文本或文件名模式猜测引用。"""
    allowed = {key: {str(c[key]) for c in captures if c.get(key)}
               for key in ("capture_id", "screenshot", "layout_tree")}
    invalid = []
    for section in ("checks", "issues"):
        for row in answer.get(section) or []:
            if not isinstance(row, dict):
                continue
            for key in ("capture_id", "screenshot", "layout_tree"):
                value = row.get(key)
                if value and str(value) not in allowed[key]:
                    invalid.append({"section": section, "field": key, "value": value})
            refs = {key: str(row[key]) for key in allowed if row.get(key)}
            if len(refs) > 1 and all(value in allowed[key] for key, value in refs.items()):
                if not any(all(str(c.get(key, "")) == value for key, value in refs.items())
                           for c in captures):
                    invalid.append({"section": section, "field": "capture_pair",
                                    "value": refs})
    if invalid:
        warnings = list(filter(None, (answer.get("audit_warning") or "").split(",")))
        if "invalid_capture_reference" not in warnings:
            warnings.append("invalid_capture_reference")
        answer["audit_warning"] = ",".join(warnings)
        answer["invalid_capture_references"] = invalid


def needs_rejudge(ans: dict) -> bool:
    """A6 泛化触发：verdict ∈ pass/fail 且 audit_warning 命中且 reason 零数字。

    三重确认防重判风暴：字面 <50 字触发实测 80%（135 判定 108 触发，中文 reason
    30-45 字含数值即达质量线）；audit 单独 37%；audit+零数字 23%（32/135，样本
    全为「布局正常/无异常」真泛化）——量化数值在场即视为证据达标（regex 黑名单
    对含数值 reason 的命中属误伤，不触发）。
    v2.2.21：conclusion-mismatch 入强制集合（check 尾窗终判词与其自身 verdict
    矛盾——数字在场也须复核）；已机械校正判定（unsubstantiated-pass 在场）豁免：
    conclusion-mismatch 只留痕不触发——机械校正已是终态，不对已校正判定再掷
    骰子。unsubstantiated-pass 自身不触发重判（升级方向机械做，非重判场景）。"""
    if ans.get("verdict") not in ("pass", "fail"):
        return False
    if not ans.get("audit_warning"):
        return False
    warnings = set((ans.get("audit_warning") or "").split(","))
    if {"bg_exempt_ungrounded", "invalid_capture_reference",
        "fabricated-geometry", "unsubstantiated-fail"}.intersection(warnings):
        return True  # UX-H-03 背景豁免 / UX-H-01 编造几何 / 不可审计 fail：数字在场也必须复核
    if "conclusion-mismatch" in warnings and "unsubstantiated-pass" not in warnings:
        return True  # v2.2.21 尾判词矛盾：强制复核；已机械校正则只留痕豁免
    return not re.search(r"\d", str(ans.get("reason") or ""))


REJUDGE_DIRECTIVE = """
【引用要求】checks/issues 的 capture_id、screenshot、layout_tree 只能引用本检测项实际提供的证据，且同一条引用的字段必须属于同一个采集点；纠正不存在或属于其他检测项的引用，不得编造。
【证据补强要求】（本次为重判：上一次结论的 reason 缺乏可审计的具体证据——泛化
描述、无量化数值）。重新判定时 reason 必须引用具体元素名+位置+数值（如控件
bounds/宽度像素/百分比/字号 px），checks 每条 evidence 落到具体对象；禁止
「整体正常」「无明显问题」类笼统结论。"""

# v2.2.7：unsubstantiated-fail 专项重判指令——该守卫场景证据本就在场（reason 满篇
# 量化数值），缺的是 verdict 字段与 checks 结论的一致性；「补证据」主指令对此是
# 错药。run-20261104-123913-3ecf1d3c HEALTH-afac55d6c5842310 UX-H-03 实证：主指令
# 下重判一轮仍复刻同款「字段 fail、checks 全 pass」。
USF_REJUDGE_ADDENDUM = """
【结论一致性复核】（本次为重判：上一次判定的 verdict 字段为 fail，但其 checks
检查项无任何一条 verdict=fail 支撑——输出契约违规，非页面缺陷）。重新判定时
verdict 字段必须与 checks 结论、reason 最终结论三者一致：若所有检查项均未超
阈值，verdict 必须为 pass；若确有缺陷，必须给出至少一条 verdict=fail 的检查项
（含超标数值与元素 bounds 证据）。"""

# v2.2.21：conclusion-mismatch 专项重判指令（镜像 USF_REJUDGE_ADDENDUM 分守卫思路）：
# 该场景证据本就在场（evidence 满篇作业数值），缺的是 check 尾部结论词与其自身
# verdict 字段的一致性——「补证据」主指令不对症。标本 revalidate-b01-20261123-
# 201922 HEALTH-681ea4 UX-H-01：checks[1].verdict 为 pass 而 evidence 尾笔自陈
# "Final decision: Fail."。
CM_REJUDGE_ADDENDUM = """
【结论一致性复核】（本次为重判：上一次判定的某条 check 的 evidence 尾部结论词
与其自身 verdict 字段矛盾）。重新判定时每条 check 的 verdict 必须与其 evidence
的最终结论一致，且 verdict 字段、checks 结论、reason 最终结论三者一致：若检查
项作业得出的结论为通过，该条 verdict 必须为 pass；若确有缺陷，该条 evidence
结论与 verdict 同为 fail（含超标数值与元素 bounds 证据）。"""


def _unsubstantiated(ans: dict) -> bool:
    return "unsubstantiated-fail" in (ans.get("audit_warning") or "").split(",")


def _has_pass_check(ans: dict) -> bool:
    return any(isinstance(c, dict) and c.get("verdict") == "pass"
               for c in (ans.get("checks") or []))


def settle_rejudge(ans: dict, ans2: dict) -> dict:
    """A6 终态裁决（v2.2.7，纯函数离线可测）。

    既有三分支（v2.2.24）：同判且达标 → 采纳重判（rejudged）；同判仍泛化 →
    rejudge_attempted 保原判；实质翻转 → 保原判标 rejudge_conflict（单次重判的
    采样噪声不能改结论）。

    v2.2.7 新增两条采信审计链分支（unsubstantiated-fail 专项，镜像 aggregate_checks
    的「证据说了算」——升级方向 v2.2.24 已机械做，降级方向经重判二次举证后做）：
    - R-a：两轮均 unsubstantiated-fail 且重判 checks 至少一条 pass（排除全 skip，
      「没检查」≠「通过」）→ 原判 verdict 修正为 pass，verdict_reconciled 留两轮
      痕迹。重判即第二次举证机会：真缺陷存在则第二轮会把 fail 编进 checks（走
      既有同判采纳分支，fail 成立）；两轮都举不出任何 fail 证据 → 该 fail 从未
      存在（守卫至今两例实证均为假 fail：run-20261023-182708 HEALTH-38f5d2、
      run-20261104-123913 HEALTH-afac55d6c5842310，均 UX-H-03）。
    - R-b：原判 unsubstantiated-fail 且重判翻转为 pass → 采纳 pass。防噪声保护
      （rejudge_conflict 保原判）只属于有审计链支撑的原判——零支撑原判没有
      「被噪声推翻」可保护，重判的 pass 是契约修正而非采样噪声。

    修正只改 verdict 字段与结构化痕迹（verdict_reconciled / rejudged），reason
    保持模型原文——报告口径终态干净，复核过程痕迹只落 result.json 不进报告。
    """
    if ans2.get("verdict") == ans.get("verdict"):
        if _unsubstantiated(ans) and _unsubstantiated(ans2) and _has_pass_check(ans2):
            # R-a：两轮零支撑 fail，采信 checks 审计链改判 pass
            ans["verdict"] = "pass"
            # v2.2.12：改判 pass 剥除建议级注记（fail 才是建议载体）；v2.2.17 扩到
            # 条目级——issues[] 传播的 advisory 同步剥净，pass 行不得残留建议注记
            # （review F5：与行级剥除同一不变量，防下游按条目过滤时误判建议级）。
            ans.pop("advisory", None)
            for entry in ans.get("issues") or []:
                if isinstance(entry, dict):
                    entry.pop("advisory", None)
            ans["verdict_reconciled"] = ("unsubstantiated-fail: rounds fail/fail, "
                                         "no fail check either round")
            ans["rejudged"] = True
            return ans
        if needs_rejudge(ans2):
            ans["rejudge_attempted"] = True
            return ans
        ans2["rejudged"] = True
        return ans2
    if _unsubstantiated(ans) and ans2.get("verdict") == "pass":
        # R-b：零支撑 fail 原判 + 重判 pass → 采纳（不计 rejudge_conflict）
        ans2["rejudged"] = True
        ans2["verdict_reconciled"] = "unsubstantiated-fail: orig fail unsupported"
        return ans2
    ans["rejudge_conflict"] = (f"orig={ans.get('verdict')} "
                               f"rejudge={ans2.get('verdict')}")
    return ans


def is_advisory_fail(answer: dict) -> bool:
    """v2.2.12 建议级判定谓词：advisory 检测项（UX-H-01 页面留白）的 fail 判定
    不构成失败。要求 verdict==fail 与 advisory 注记同真——pass/skip 不是建议载体，
    对 R-a 改判后的历史残留注记同样免疫。"""
    return answer.get("verdict") == "fail" and bool(answer.get("advisory"))


def apply_advisory_mark(answer: dict, item: dict) -> dict:
    """v2.2.12 建议级注记（用户裁决 2026-11-09）：advisory 检测项的 fail 判定加
    advisory:true——verdict 不改写（检测事实保留，同 contract_status 另立字段
    模式），由汇总/报告层重分类为「建议修改」：剔出 failed 与通过率分母、单列
    advised。判定规则与阈值零变化；模型不感知建议级（防「只是建议」放松判定），
    审计链（fabricated-geometry/unsubstantiated-fail）仍按 fail verdict 触发。

    v2.2.17 条目级传播：advisory 注记同步写入 issues[] 每条明细——workflow
    ux_sync 按条目过滤（issue.advisory is True 跳过），而其 read_run 现不转发
    行级字段，不传播则 UX 复验轮建议项会全部按真失败回写 uxIssues（review E 项）。
    pass/skip 不是建议载体，不传播。"""
    if item.get("advisory") and answer.get("verdict") == "fail":
        answer["advisory"] = True
        for issue in answer.get("issues") or []:
            if isinstance(issue, dict):
                issue["advisory"] = True
    return answer


def write_request_evidence(case_dir: str, item: dict, model: str,
                           system_prompt: str, user_text: str,
                           images: list, layout_tree_text_parts: list,
                           request_options: dict, rejudge: bool) -> str:
    """把实际发送的 LLM 请求证据原子写入 case_dir/requests/。

    首判与泛化重判使用不同文件名，互不覆盖；调用方必须在 judge.chat() 之前调用，
    保证网络/解析失败后仍能回看本次真实输入。证据只含消息内容与图片元数据，
    不落 base64、API key、Authorization 或 base_url。
    """
    requests_dir = os.path.join(case_dir, "requests")
    os.makedirs(requests_dir, exist_ok=True)
    filename = (f"{item['id']}-rejudge.json" if rejudge else f"{item['id']}.json")
    path = os.path.join(requests_dir, filename)
    data = {
        "item_id": item["id"],
        "item_name": item.get("name"),
        "model": model,
        "system_prompt": system_prompt,
        "user_text": user_text,
        "images": images,
        "layout_tree_text_parts": layout_tree_text_parts,
        "request_options": request_options,
        "rejudge": rejudge,
    }
    tmp = (f"{filename}.tmp-{os.getpid()}-{threading.get_ident()}")
    tmp_path = os.path.join(requests_dir, tmp)
    try:
        with open(tmp_path, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
        os.replace(tmp_path, path)
    finally:
        if os.path.exists(tmp_path):
            os.unlink(tmp_path)
    return path


def write_response_evidence(case_dir: str, item: dict, model: str, rejudge: bool,
                            request_path: str, raw_content: str, usage: dict,
                            parsed_answer: dict = None,
                            parse_error: dict = None) -> str:
    """把 judge.chat() 成功返回的原始证据原子写入 case_dir/responses/。

    首判与泛化重判使用不同文件名，互不覆盖。parsed_answer 是
    parse_json_answer 的原始解析结果（未做 issues/checks 规范化与审计加标）；
    解析失败时 parsed_answer 为 null，parse_error 记录异常类型与信息。
    不落 API key、Authorization 或 base_url。
    """
    responses_dir = os.path.join(case_dir, "responses")
    os.makedirs(responses_dir, exist_ok=True)
    filename = (f"{item['id']}-rejudge.json" if rejudge else f"{item['id']}.json")
    path = os.path.join(responses_dir, filename)
    request_evidence = os.path.relpath(request_path, case_dir).replace(os.sep, "/")
    data = {
        "item_id": item["id"],
        "item_name": item.get("name"),
        "model": model,
        "rejudge": rejudge,
        "request_evidence": request_evidence,
        "raw_content": raw_content,
        "parsed_answer": parsed_answer,
        "usage": dict(usage),
    }
    if parse_error is not None:
        data["parse_error"] = parse_error
    tmp = (f"{filename}.tmp-{os.getpid()}-{threading.get_ident()}")
    tmp_path = os.path.join(responses_dir, tmp)
    try:
        with open(tmp_path, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
        os.replace(tmp_path, path)
    finally:
        if os.path.exists(tmp_path):
            os.unlink(tmp_path)
    return path


def judge_item(judge: LLMJudge, case_dir: str, item: dict, capture_records: list,
               extra_context: str = "", baseline: dict = None,
               rejudge_directive: str = "", rejudge: bool = False) -> dict:
    """对单个检测项执行一次多模态判定。

    item 结构（ux_judge_prompts.json 条目）：
      id / name / prompt / _explicit_captures（已解析证据） /
      uses_layout_tree(bool) / mode(judge|extract)
    baseline（可选，resolve_baseline 产物 {"path","desc"}）：设计基准对照判定——
      基准图作为第 1 张图、检测标准前插 BASELINE_COMPARE_DIRECTIVE（v2.2.14）。
    rejudge_directive（v2.2.24 A6）：泛化重判时附加的补证据指令（非空时拼入
      判定消息，要求 reason/checks 给出元素名+位置+数值的量化证据）。
    """
    t0 = time.time()
    # 只选取显式引用的证据。
    recs = _select_captures(item, capture_records)
    if not recs:
        return {"item_id": item["id"], "item_name": item.get("name"),
                "verdict": "skip", "reason": "无可用截图捕获记录", "issues": [],
                "confidence": 1.0, "model": judge.model}
    imgs = [c for c in recs if c.get("screenshot")]
    # 截图清单带 purpose 语义说明：LLM 据此理解每张图在场景中的位置
    # （如 02_keyboard_before 是键盘弹出前基线）——多图对比判定的前提
    shot_list_txt = "\n".join(
        f"- {c['screenshot']}（{c.get('name','')}，形态 {c.get('form','')}）"
        + (f" — {c['purpose']}" if c.get("purpose") else "")
        + (f" [capture_id={c.get('capture_id')}; roles={','.join(c['evidence_roles'])}]" if c.get("evidence_roles") else "")
        for c in imgs)

    # v2.2.5 UX-H-06 单帧证据形态注记：单图 + DOM 滚动容器扫描 → pass/照判分流
    single_frame_note = _single_frame_scroll_note(item, imgs, recs, case_dir)
    # v4.21 UX-H-03 滚动容器事实注记：滚动位置语义（瀑布流变高/末态不满铺 ≠ 结构缺陷）
    h03_scroll_note = _h03_scroll_container_note(item, recs, case_dir)

    # 基准图先行（若启用且文件在）：作为第 1 张视觉输入，与实验验证的图序一致
    baseline_txt = ""
    if baseline:
        if baseline.get("path"):
            baseline_txt = (f"\n【设计基准图】baseline-1 张（{baseline['desc']}）——"
                            f"对照判定，见下方对照判定方法。\n")
        else:
            baseline_txt = f"\n【设计基准图】{baseline['desc']}\n"

    # v2.2.53 单位口径：判据「N vp」确定性换算附注 + 【单位口径】注入块。
    # density 取 captures device_state 实测（hypium_lib 捕获时注入）；缺失
    # （历史 run）→ 不换算 + 显式声明未换算，禁止静默猜系数。
    density = _annotation_density(recs)
    unit_txt = unit_context_block(recs, density)
    # ux-judge 2.2.23：UX-H-03 字号 B 指标事实注记（v4.26，探针
    # probe-ef-20261126 三臂对照定稿——B 指标枚举/求最小/比阈值由 Python
    # 算到底，density 缺失或界外显式降级不产出阈值比对行）
    h03_font_note = _h03_font_note(item, recs, case_dir, density)

    user_parts = [{
        "type": "text",
        "text": (f"【检测项】{item.get('name')}（{item['id']}）\n\n"
                 f"【检测标准与判定方法】\n"
                 + (render_inline_criteria(item, density) if item.get("inline")
                    else annotate_vp_px(item["prompt"], density))
                 + (BASELINE_COMPARE_DIRECTIVE if baseline and baseline.get("path") else "")
                 + (rejudge_directive + "\n" if rejudge_directive else "")
                 + f"\n{baseline_txt}\n"
                 f"【设备形态】{imgs[0].get('device_state', {})}\n\n"
                 f"{unit_txt}\n\n"
                 f"【截图清单】（共{len(imgs)}张实机截图，按时间顺序；另有设计基准图 1 张在最前）\n{shot_list_txt}\n"
                 + (single_frame_note + "\n" if single_frame_note else "")
                 + (h03_scroll_note + "\n" if h03_scroll_note else "")
                 + (h03_font_note + "\n" if h03_font_note else "")
                 + (extra_context + "\n" if extra_context else ""))
    }]
    image_evidence = []

    def _append_image(abs_path: str):
        part, meta = encode_image_with_evidence(abs_path)
        image_evidence.append({
            "path": os.path.relpath(abs_path, case_dir),
            **meta,
        })
        user_parts.append(part)

    if baseline and baseline.get("path"):
        _append_image(baseline["path"])  # 基准图第 1 张
    for c in imgs:
        _append_image(os.path.join(case_dir, c["screenshot"]))

    layout_tree_text_parts = []
    if item.get("uses_layout_tree", True):
        blobs = []
        for capture in recs:
            tree = capture.get("layout_tree")
            if not tree:
                continue
            nodes = compact_layout_tree(
                os.path.join(case_dir, tree),
                mark_background_candidates=(item.get("id") == "UX-H-03"))
            identity = capture.get("capture_id", capture.get("name", ""))
            roles = ",".join(capture.get("evidence_roles", []))
            blobs.append(f"—— capture_id={identity}; roles={roles} ——\n"
                         + json.dumps(nodes, ensure_ascii=False))
            if any(node.get("bg_candidate") for node in nodes):
                blobs[-1] += ("\n近全屏 Image 已标记 bg_candidate：按图片高度豁免决策表明确分类——"
                              "装饰背景须四项证据齐全，整页/轮播海报须命中 A 类（分支②给轮播证据），"
                              "不能仅凭视觉像背景豁免。")
        if blobs:
            tree_text = "【布局树（DOM，已压缩，仅可见节点；逐采集点对应）】\n" + "\n".join(blobs)
            layout_tree_text_parts.append(tree_text)
            user_parts.append({"type": "text", "text": tree_text})

    # A4 动态超时：按本请求实际图像数（实机截图 + 基准图）伸缩——固定 300s 实证
    # 杀长尾（单项 352s），4 图 270s / 8 图 450s 覆盖长尾；记录 timeout_used 可审计
    n_images = len(imgs) + (1 if baseline and baseline.get("path") else 0)
    timeout_used = judge.timeout_for(n_images)
    # 请求证据先于 judge.chat() 落盘：网络失败/解析失败时也能回看本次真实输入。
    # 首判 requests/<item_id>.json，泛化重判 requests/<item_id>-rejudge.json，
    # 文件名分立互不覆盖；图片只记相对路径/mime/原始与发送尺寸，绝不落 base64。
    request_path = write_request_evidence(
        case_dir, item, judge.model, SYSTEM_PROMPT, user_parts[0]["text"],
        image_evidence, layout_tree_text_parts,
        {"timeout_seconds": timeout_used, "max_retries": 3,
         **judge.request_params()},
        rejudge=rejudge)
    content, usage, adapted_params = judge.chat(
        [{"role": "system", "content": SYSTEM_PROMPT},
         {"role": "user", "content": user_parts}],
        timeout=timeout_used)
    try:
        answer = judge.parse_json_answer(content)
    except Exception as e:  # noqa: BLE001 先落盘原始返回，再沿用原解析异常路径
        try:
            write_response_evidence(
                case_dir, item, judge.model, rejudge, request_path, content, usage,
                parse_error={"type": type(e).__name__, "message": str(e)})
        except Exception as evidence_error:  # noqa: BLE001 证据写失败不能掩盖原始解析异常
            print(f"response evidence write failed: {evidence_error}", file=sys.stderr)
        raise
    write_response_evidence(
        case_dir, item, judge.model, rejudge, request_path, content, usage,
        parsed_answer=answer)
    answer.setdefault("verdict", "fail")
    # v2.2.25 审计②：issues/checks 规范化为 list[dict]。LLM 显式输出 null/字符串时
    # setdefault 不救（只防键缺失不防值畸形）——下游 report_builder 逐元素取键会
    # TypeError 断掉整 run 报告链（单个畸形判定即断链，实测复现）。非 dict 元素过滤。
    for k in ("issues", "checks"):
        v = answer.get(k)
        answer[k] = [x for x in v if isinstance(x, dict)] if isinstance(v, list) else []
    aggregate_checks(answer)   # checks 含 fail 时总体只升不降
    # v2.2.21 pass 侧补盲：pass+issues 非空 → 机械升 fail（同教义同位：只升不降、
    # 升级方向机械做；audit_warning 留痕 unsubstantiated-pass，下游 advisory/
    # advised/建议修改项链自动到位）
    audit_unsubstantiated_pass(answer)
    # P1（v4.17 迁移配套）：编造留白审计需屏宽折算 px 声称——取
    # captures 实测 device_state.display_width（缺失 → 0 不审计，无从证伪）
    # v2.2.4：几何审计（fabricated-geometry 路径B）覆盖全部检测项——
    # adapt 栅格类同型实证（run-20261030-120407-f99c5392），不再限 UX-H-01
    _screen_w = 0
    for _c in recs:
        _sw = ((_c.get("device_state") or {}).get("display_width") or 0)
        if isinstance(_sw, (int, float)) and _sw > 0:
            _screen_w = int(_sw)
            break
    # 笼统话术 / 缺审计链 / 编造留白 → audit_warning（A6 由 needs_rejudge 决策）
    audit_judgment(answer, item_id=item["id"], screen_w=_screen_w,
                   layout_tree_text="\n".join(layout_tree_text_parts))
    audit_capture_references(answer, recs)
    if item.get("id") == "UX-H-03":
        background_hits = _bg_exempt_ungrounded_hits(answer)
        if background_hits:
            warnings = [value for value in (answer.get("audit_warning") or "").split(",") if value]
            if "bg_exempt_ungrounded" not in warnings:
                warnings.append("bg_exempt_ungrounded")
            answer["audit_warning"] = ",".join(warnings)
            answer["bg_exempt_ungrounded"] = background_hits
    answer["item_id"] = item["id"]
    answer["item_name"] = item.get("name")
    # v2.2.12 建议级注记：advisory 检测项（UX-H-01）fail 判定不改写 verdict，
    # 仅加注 advisory:true 供汇总/报告重分类（审计链仍按 fail verdict 触发）
    apply_advisory_mark(answer, item)
    answer["model"] = judge.model
    if adapted_params:
        # v2.2.14 参数适配审计：本项判定请求发生过 400 参数适配（k3 类参数
        # 契约不兼容）——requests 证据记的是预发参数快照，实测参数差在此留痕
        answer["params_adapted"] = adapted_params
    answer["latency_ms"] = int((time.time() - t0) * 1000)
    answer["tokens"] = dict(usage)
    answer["timeout_used"] = timeout_used
    answer["screenshots_used"] = [c["screenshot"] for c in imgs]
    return answer


# E3/A9 blocked 补采建议（v2.2.23）
BLOCK_ADVICE = {
    "form_mismatch": "形态不可判——声明形态与实测不符（旋转全败常见于折叠屏物理折叠态）："
                     "确认设备物理展开态或换可达成形态的设备后重跑补采",
    "app_not_foreground": "前台非被测应用（App 意外退出/被占，稳定性存疑）：排查关弹窗误退/"
                          "滚动触发手势后重跑补采",
    "no_evidence": "captures 为空——执行未产出判定证据，重跑执行",
}


def _env_block_reasons(case: dict, captures: list) -> list:
    """E3/A9 判定入口前置断言（v2.2.23）：返回 [(kind, reason)]，空列表=可判定。

    - E3 形态：capture 声明 form 标签（land/port 关键词）与 device_state 实测
      orientation **全量**不符 → form_mismatch（run-220220 实证：旋转失败 WARN
      后继续，竖屏截图判「横屏检测」；run-213100 FOLD-LAND 全 4 捕获点实测
      portrait 仍判横屏用例）。部分不符不阻断——混合形态是旋转/RESIZE 用例的
      合法中间态。
    - A9 前台：capture 记录 foreground_package（v2.2.23 B5 起执行侧落）≠
      case.app_package → app_not_foreground（run-213100 实证：App 退出后桌面
      截图照常判出 84.2% 通过率）。历史数据无该字段（None）→ 软放行（无从校验）。
    - captures 空 → no_evidence。"""
    if not captures:
        return [("no_evidence", "captures.json 为空——无判定证据")]
    reasons = []
    for kw, want, bad in (("land", "landscape", "portrait"), ("port", "portrait", "landscape")):
        declared = [c for c in captures if kw in (c.get("form") or "").lower()]
        mismatched = [c for c in declared
                      if (c.get("device_state") or {}).get("orientation") == bad]
        if declared and len(mismatched) == len(declared):
            reasons.append(("form_mismatch",
                            f"声明 {want} 的 {len(declared)} 个捕获点实测全部 {bad}"
                            f"（如 {declared[0].get('name')}）——形态未达成，"
                            "证据对形态类判据无效"))
            break
    app_pkg = case.get("app_package")
    if app_pkg:
        off = [c for c in captures
               if c.get("foreground_package") and c["foreground_package"] != app_pkg]
        if off:
            names = ", ".join(c.get("name", "?") for c in off[:3])
            reasons.append(("app_not_foreground",
                            f"{len(off)} 个捕获点前台非被测应用 {app_pkg}"
                            f"（{names}，前台为 {off[0].get('foreground_package')}）"
                            "——App 稳定性存疑，桌面/他应用截图对判定无效"))
    return reasons


RESULT_SCHEMA_VERSION = "ux-judge.result/v1"


def write_case_result(case_dir, case, summary):
    """Publish the versioned public result; judgment semantics remain unchanged."""
    summary["schema_version"] = RESULT_SCHEMA_VERSION
    summary["case_id"] = case.get("caseId") or os.path.basename(os.path.normpath(case_dir))
    summary["judgment_status"] = (
        "blocked" if summary.get("blocked") else
        "interrupted" if summary.get("interrupted") else "completed")
    path = os.path.join(case_dir, "result.json")
    temporary = path + ".tmp"
    with open(temporary, "w", encoding="utf-8") as f:
        json.dump(summary, f, ensure_ascii=False, indent=2)
    os.replace(temporary, path)
    return summary


def judge_case(case_dir: str, judge: LLMJudge, prompts_file: str = DEFAULT_PROMPTS_FILE,
               only_items: list = None, concurrency: int = 8,
               resume: bool = True, det_skip: bool = True) -> dict:
    """判定一个用例目录：读 captures.json + 用例的 detection items 定义 → 逐项判定 → 归档。

    并发（v2.2.16）：最多 concurrency 个检测项并发判定（批量入口共享 HTTP 上限）——判定段是阶段3
    第一瓶颈（eval-v2 实测占 53-83%，UX 用例 6 项串行 ~2min）。每项仍独立请求/独立
    JSON/独立重试，判定质量与串行完全一致；judgments 归档与 results 顺序恒等于
    detectionItems 顺序（results[idx] 定位写入）。concurrency=1 退化为
    原逐项串行。

    v2.2.24 判定调度：resume=True 断点续判（judgments/<item>.json 合法即复用零 LLM，
    --rejudge 置 False）；det_skip=True 前置确定性 skip（UX-H-04 无输入节点 → skip
    零 LLM，--no-det-skip 置 False）；泛化判定（audit_warning 且零量化）自动重判
    一次、不否决原判。三项全部逐项独立、与并发正交。
    """
    items = load_prompt_library(prompts_file)

    case_file = os.path.join(case_dir, "case.json")
    detection = []
    case = {}
    if os.path.isfile(case_file):
        with open(case_file, encoding="utf-8") as f:
            case = json.load(f)
        detection = case.get("detectionItems") or []

    captures_path = os.path.join(case_dir, "captures.json")
    if not os.path.isdir(case_dir):
        raise FileNotFoundError(f"--case-dir 目录不存在：{case_dir}")
    if not os.path.isfile(captures_path):
        raise FileNotFoundError(f"case 目录缺少 captures.json：{captures_path}")
    with open(captures_path, encoding="utf-8") as f:
        captures = json.load(f)

    # result.json 双写兼容：执行侧先落 hypium 执行结果（{"id","result","asserts"}），
    # 判定侧覆盖为本判定 summary 时把执行结果保留进 exec_result（审计链不断）
    exec_result = None
    prior_tokens = {}
    rf = os.path.join(case_dir, "result.json")
    if os.path.isfile(rf):
        try:
            with open(rf, encoding="utf-8") as f:
                prev = json.load(f)
            if only_items and os.path.getmtime(rf) >= os.path.getmtime(captures_path):
                prior_tokens = prev.get("tokens") or {}
            exec_result = prev.get("exec_result")
            if "total" not in prev:  # 非 llm_judge summary 格式 → 执行侧产物
                exec_result = prev
        except (json.JSONDecodeError, OSError):
            pass

    pairs = normalize_detection_items(detection, items) if detection else []
    pairs = resolve_explicit_evidence(case, pairs, captures)
    evidence_file = case_file
    evidence_mtime = max(os.path.getmtime(captures_path), os.path.getmtime(evidence_file))

    # E3/A9 前置断言（v2.2.23）：证据不可判 → 全项 blocked，零 LLM 调用、不进
    # 通过率分母（execution_status=env_mismatch）——run-195809 形态错配假 FAIL×2、
    # run-213100 桌面截图假数据、run-220220 竖屏判横屏检测，全部在此拦截
    env_reasons = _env_block_reasons(case, captures)
    if env_reasons:
        kind = env_reasons[0][0]
        detail = "; ".join(f"[{k}] {r}" for k, r in env_reasons)
        summary = {
            "case_dir": case_dir,
            "execution_status": "env_mismatch",
            "total": 1, "passed": 0, "failed": 0, "skipped": 0, "blocked": 1,
            "audit_warnings": 0, "success": False,
            "env_block": {"kind": kind, "reason": detail},
            **({"exec_result": exec_result} if exec_result else {}),
            "tokens": {"prompt_tokens": 0, "completion_tokens": 0, "total_tokens": 0},
            "results": [{
                "item_id": "__env_block__",
                "item_name": "环境受阻（blocked·不进分母）",
                "verdict": "blocked",
                "blocked_kind": kind,
                "reason": detail,
                "advice": BLOCK_ADVICE.get(kind, "证据不可判——重跑补采"),
                "issues": [], "checks": [], "model": judge.model,
            }],
        }
        return write_case_result(case_dir, case, summary)

    all_pairs = list(pairs)
    if only_items:  # --items 过滤判定集（v2.2.23 顺带修复：原先过滤 prompt 库，未列出的
        # 引用全部落 _missing 假 fail——与帮助文本「仅判定指定检测项」不符）
        pairs = [p for p in pairs if p[0].get("id") in only_items]
        if not pairs:
            available = "、".join(sorted({p[0].get("id") for p in
                                          normalize_detection_items(detection, items)
                                          if p[0].get("id")}) if detection
                                else {i.get("id") for i in items if i.get("id")})
            raise ValueError(f"--items 未命中任何检测项（传入：{'、'.join(only_items)}；"
                             f"可用：{available or '无'}）")
    validate_capture_inputs(case_dir, pairs, captures)
    # 用例上下文（v3.2）：判定消息带 title/页面——LLM 知道在判哪条用例的什么页面，
    # judgment 可追溯到用例而非孤立图片判定；page 字段兼容 str/dict 双形态
    _page = case.get("page")
    _page_name = case.get("pageName") or (_page if isinstance(_page, str)
                                          else (_page or {}).get("name", ""))
    case_ctx = f"【用例上下文】{case.get('title', '')}（页面：{_page_name or '—'}）"
    # 设计基准（v2.2.14）：case.json 声明 baseline_image 时启用对照判定——按首捕获的
    # 实机 orientation 解析形态级基准
    _first_orient = (captures[0].get("device_state", {}).get("orientation")
                     if captures else "") or ""
    baseline = resolve_baseline(case, _first_orient, case_dir)
    judgments_dir = os.path.join(case_dir, "judgments")
    os.makedirs(judgments_dir, exist_ok=True)

    def _judge_one(idx: int) -> dict:
        item, det_cfg = pairs[idx]
        if item.get("_missing"):
            # 配置缺失必须显性化：skip 会计入通过率，"零判定"不能伪装成"判定通过"
            return {"item_id": item["id"], "item_name": item.get("name"),
                    "verdict": "fail",
                    "reason": item.get("_missing_reason") or (
                        "检测项配置缺失：detectionItems 引用了 prompt 库中不存在"
                        "且未内联 prompt 的 itemId（检查阶段2生成或 ux_judge_prompts.json）"),
                    "checks": [], "issues": [], "model": judge.model}
        merged = dict(item)
        merged.update({k: v for k, v in det_cfg.items()
                       if k in ("prompt", "checkpoints", "expected", "_explicit_captures") and v})
        jf = os.path.join(judgments_dir, f"{item['id']}.json")
        # A2 断点续判（v2.2.24）：已落盘合法判定直接复用（零 LLM）——超时/停滞重跑
        # 只补缺失项。合法 = pass/fail/skip 且非 interrupted（调用失败的 fail 占位
        # 不续传）。v2.2.25 审计①：加输入指纹——判定须晚于 captures.json 定稿，
        # 证据被重执行替换后旧判定作废（修复循环翻转判定依赖此语义）。
        if resume:
            prior = load_valid_judgment(jf, os.path.join(case_dir, "captures.json"))
            if prior is not None and os.path.getmtime(jf) >= evidence_mtime:
                prior["resumed"] = True
                with open(jf, "w", encoding="utf-8") as f:
                    json.dump(prior, f, ensure_ascii=False, indent=2)
                return prior
        # A3 前置确定性 skip（v2.2.24）：UX-H-04 布局树零输入节点 → skip 零 LLM
        if det_skip:
            det = deterministic_skip(merged, case_dir, captures)
            if det is not None:
                with open(jf, "w", encoding="utf-8") as f:
                    json.dump(det, f, ensure_ascii=False, indent=2)
                return det
        extra = case_ctx
        if det_cfg.get("note"):
            extra += "\n【用例附加上下文】" + det_cfg["note"]
        try:
            ans = judge_item(judge, case_dir, merged, captures, extra_context=extra,
                             baseline=baseline)  # 设计基准对照（声明时启用）
        except Exception as e:  # noqa: BLE001 单项失败不阻断
            # interrupted 标记：A2 重跑时此类 fail 必须重判，网络错误不能当判定结论
            ans = {"item_id": item["id"], "item_name": merged.get("name"), "verdict": "fail",
                   "reason": f"判定调用失败: {e}", "issues": [], "checks": [],
                   "model": judge.model, "interrupted": True}
        else:
            # A6 泛化重判（v2.2.24）：audit_warning 且 reason 零数字 → 附补证据指令重判
            # 一次。v2.2.7：unsubstantiated-fail 触发时追加结论一致性复核指令（分守卫
            # 重判）；v2.2.21：conclusion-mismatch 触发时追加终判词一致性复核指令
            # （镜像分守卫）；终态裁决统一走 settle_rejudge（R-a/R-b 采信审计链，见 docstring）。
            if needs_rejudge(ans):
                try:
                    rejudge_directive = REJUDGE_DIRECTIVE
                    if {"bg_exempt_ungrounded", "invalid_capture_reference"}.intersection(
            (ans.get("audit_warning") or "").split(",")):
                        rejudge_directive += (
                            "\n【UX-H-03 图片高度豁免复核（v4.23 决策表）】重新核对命中类别：A 类分支①整页海报"
                            "（宽≥95% 屏宽且高≥90% 屏高、无 Scroll/Swiper 祖先、无交互、文字节点≤10）；"
                            "A 类分支②轮播海报（位于 Swiper/轮播组件内且目视为海报类图片，须给轮播证据）；"
                            "B 类详情页物料长图（Scroll/H5 内宽≥95% 纵向长图）；C 类装饰背景（近全屏、最底层、"
                            "无交互、非展示主体四条件）。封面、商品图、广告图、hero 主图、轮播 banner 等非海报类"
                            "内容图不得豁免。若仍判 pass，checks 必须注明命中类别（A 类注明分支①/②）并给出该图 "
                            "bounds/屏占比等证据；证据不足不得豁免。")
                    if _unsubstantiated(ans):
                        rejudge_directive += USF_REJUDGE_ADDENDUM
                    elif "conclusion-mismatch" in (ans.get("audit_warning") or "").split(","):
                        rejudge_directive += CM_REJUDGE_ADDENDUM
                    ans2 = judge_item(judge, case_dir, merged, captures, extra_context=extra,
                                      baseline=baseline, rejudge_directive=rejudge_directive,
                                      rejudge=True)
                except Exception:  # noqa: BLE001 重判失败不影响已有判定
                    ans["rejudge_failed"] = True
                else:
                    ans = settle_rejudge(ans, ans2)
        with open(jf, "w", encoding="utf-8") as f:
            json.dump(ans, f, ensure_ascii=False, indent=2)
        return ans

    results = [None] * len(pairs)
    usage_start = judge.snapshot_usage()  # 本用例 token 起点快照（锁内）
    if concurrency <= 1 or len(pairs) <= 1:
        for i in range(len(pairs)):
            results[i] = _judge_one(i)
    else:
        with ThreadPoolExecutor(max_workers=concurrency) as ex:
            for i, ans in enumerate(ex.map(_judge_one, range(len(pairs)))):
                results[i] = ans

    # --items selects model work, not the scope of the case summary. Keep other
    # current-evidence judgments, including interrupted items requiring later repair.
    if only_items:
        current = {r["item_id"]: r for r in results}
        for item, _ in all_pairs:
            item_id = item["id"]
            if item_id in current:
                continue
            path = os.path.join(judgments_dir, f"{item_id}.json")
            try:
                if os.path.getmtime(path) < evidence_mtime:
                    continue
                with open(path, encoding="utf-8") as f:
                    prior = json.load(f)
                if prior.get("item_id") == item_id and prior.get("verdict") in ("pass", "fail", "skip", "blocked"):
                    current[item_id] = prior
            except (OSError, ValueError, TypeError):
                continue
        results = [current[item["id"]] for item, _ in all_pairs if item["id"] in current]

    if os.path.isfile(rf) and os.path.getmtime(rf) < evidence_mtime:
        prior_tokens = {}
    usage_end = judge.snapshot_usage()
    passed = sum(1 for r in results if r["verdict"] == "pass")
    summary = {
        "case_dir": case_dir,
        "execution_status": "executed",  # E4（v2.2.23）：与 verdict 解耦的执行口径
        "total": len(results),
        "passed": passed,
        "failed": sum(1 for r in results if r["verdict"] == "fail" and not r.get("interrupted")
                      and not is_advisory_fail(r)),
        "skipped": sum(1 for r in results if r["verdict"] == "skip"),
        # v2.2.12 建议级（用户裁决 2026-11-09）：advisory 检测项（UX-H-01）fail 判定
        # 剔出 failed 与通过率分母、单列 advised——报告呈现为「建议修改」
        "advised": sum(1 for r in results if is_advisory_fail(r)),
        "blocked": 0,
        # v2.2.61 语义分家：调用失败占位（interrupted=True，A2 重跑必重判）不再计入
        # failed——infra 中断不是 app 缺陷，计入 failed 会伪装成假 FAIL 进通过率
        # （run-20261008-152351 UX-H-05「Invalid \escape」两次假 FAIL 教训）。单列
        # interrupted，03/04 报告从分母剔除并显式展示「中断（待重判）」
        "interrupted": sum(1 for r in results if r.get("interrupted")),
        "audit_warnings": sum(1 for r in results if r.get("audit_warning")),
        "resumed": sum(1 for r in results if r.get("resumed")),          # A2 断点续判项
        "det_skipped": sum(1 for r in results if r.get("deterministic")),  # A3 确定性 skip 项
        "rejudged": sum(1 for r in results if r.get("rejudged")),        # A6 重判采纳项
        # v2.2.12：仅含建议项（advisory fail）不构成失败——「通过（附建议）」
        "success": all((r["verdict"] in ("pass", "skip") or is_advisory_fail(r))
                       and not r.get("interrupted") for r in results),
        **({"exec_result": exec_result} if exec_result else {}),
        "tokens": {k: prior_tokens.get(k, 0) + usage_end.get(k, 0) - usage_start.get(k, 0)
                   for k in ("prompt_tokens", "completion_tokens", "total_tokens")},
        "results": results,
    }
    return write_case_result(case_dir, case, summary)


def judge_cases(case_dirs, judge, prompts_file=DEFAULT_PROMPTS_FILE, only_items=None,
                concurrency=8, resume=True, det_skip=True, on_complete=None):
    """跨 case 判定；唯一 concurrency 限制所有检测项、重试及补证重判的 HTTP 请求。"""
    if concurrency < 1:
        raise ValueError("concurrency 必须至少为 1")
    paths = [os.path.realpath(p) for p in case_dirs]
    if len(set(os.path.normcase(p) for p in paths)) != len(paths):
        raise ValueError("不允许重复 case 目录")
    limit = threading.BoundedSemaphore(concurrency)
    results, errors = {}, {}

    def run(path):
        child = judge.for_case(limit)
        try:
            return judge_case(path, child, prompts_file, only_items, concurrency,
                              resume=resume, det_skip=det_skip)
        finally:
            child.session.close()

    with ThreadPoolExecutor(max_workers=concurrency) as pool:
        futures = {pool.submit(run, path): path for path in paths}
        for future in as_completed(futures):
            path = futures[future]
            try:
                results[path] = future.result()
            except Exception as exc:
                errors[path] = str(exc)
            if on_complete:
                on_complete(path, results.get(path), errors.get(path))
    return results, errors


def collect_run_report(run_dir: str, model: str = None) -> dict:
    """聚合 cases/ 下已有 result.json 的用例 → run 级报告（写 03-ux-health-report.json）。

    边执行边判定的报告层：每个用例判定完成即落盘 result.json，本函数随时可增量重建
    run 级汇总（已判定用例计入、未判定用例不在场），无需等全部用例执行完。

    v2.2.23 E4 口径：通过率分母只含实执行（executed）用例的判定项——门禁跳过
    （not_executed_gated）/环境受阻（env_mismatch）不进分母也不进分子。
    v2.2.34（用户裁决 2026-09-28）：形态不可达（env_block.kind=form_unreachable）
    重分类为 error 并计入分母——用例声明了形态、执行链交付不了就是执行错误，
    不再统计隐身；旧产物（execution_status=env_mismatch）按 kind 兼容重分类。
    报告头部强制列「生成 N / 门禁跳过 K / 环境受阻 B / 执行错误 E / 实执行 J」。
    旧产物兼容：无 execution_status 的 device_gate 结果（带 device_gate 键）视作
    gated、其余视作 executed。"""
    cases_root = os.path.join(run_dir, "cases")
    agg, pending = [], 0
    generated = 0
    if os.path.isdir(cases_root):
        names = sorted(os.listdir(cases_root))
        for name in names:  # 生成 N = case.json 计数（E4 头部口径）
            if os.path.isfile(os.path.join(cases_root, name, "case.json")):
                generated += 1
        for name in names:
            rf = os.path.join(cases_root, name, "result.json")
            if os.path.isfile(rf):
                try:
                    with open(rf, encoding="utf-8") as f:
                        s = json.load(f)
                except (json.JSONDecodeError, OSError):
                    continue
                if "total" in s:  # llm_judge summary 格式；执行格式（无 total）= 尚未判定
                    agg.append(s)
                else:
                    pending += 1

    def _status(s):
        if s.get("execution_status"):
            return s["execution_status"]
        return "not_executed_gated" if s.get("device_gate") else "executed"

    def _is_form_err(s):
        # v2.2.34：形态不可达 = 执行错误（新旧产物统一口径）
        # v2.2.47：rotation_locked_by_app（app 锁方向=真实发现）同口径计入——
        # 分型判据第一原则：真实发现不隐身；rotation_channel_dead/assist_timeout
        # 保持 blocked 不进分母（通道死禁止下不可达结论，待人工复核）
        return (s.get("env_block") or {}).get("kind") in (
            "form_unreachable", "rotation_locked_by_app")

    def _kind_counts(cases):
        # v2.2.47 分型计数（03 报告头部新增 form_error_kinds/blocked_kinds——
        # 03 侧透传；04 方向支持矩阵由 report_builder 从 captures 聚合）
        counts = {}
        for s in cases:
            k = (s.get("env_block") or {}).get("kind")
            if k:
                counts[k] = counts.get(k, 0) + 1
        return counts

    executed = [s for s in agg if _status(s) == "executed"]
    gated = [s for s in agg if _status(s) == "not_executed_gated"]
    env_blocked = [s for s in agg if _status(s) == "env_mismatch" and not _is_form_err(s)]
    errored = [s for s in agg if _status(s) == "error"
               or (_status(s) == "env_mismatch" and _is_form_err(s))]
    # 分母 = 实执行判定项 + 形态不可达错误项（v2.2.34：error 不再隐身）
    # v2.2.61：判定中断项（interrupted）剔出分母——infra 未完成既非缺陷也非通过，
    # 单列 interrupted_items 显式展示；judged = total - interrupted 为有效判定数
    total = (sum(s.get("total", 0) for s in executed)
             + sum(s.get("total", 0) for s in errored))
    interrupted_items = sum(s.get("interrupted", 0) for s in executed)
    skipped_items = sum(s.get("skipped", 0) for s in executed)
    # v2.2.12 建议级：advisory 检测项（UX-H-01）fail 剔出分母、单列 advised_items
    # （存量 case summary 无 advised 键 → 0，历史 run 重渲染口径不变）
    advised_items = sum(s.get("advised", 0) for s in executed)
    judged = total - interrupted_items - skipped_items - advised_items
    passed = sum(s.get("passed", 0) for s in executed)
    if model is None:
        model = next((r.get("model") for s in agg for r in s.get("results", [])
                      if r.get("model")), "unknown")
    report = {"run_dir": run_dir, "generated": generated, "cases": len(agg),
              "executed_cases": len(executed), "gated_cases": len(gated),
              "blocked_cases": len(env_blocked), "error_cases": len(errored),
              # v2.2.47 分型明细（03 透传；04 方向支持矩阵数据源）
              "form_error_kinds": _kind_counts(errored),
              "blocked_kinds": _kind_counts(env_blocked),
              "pending_judgment": pending,
              "interrupted_items": interrupted_items,
              "skipped_items": skipped_items,
              "advised_items": advised_items,
              "pass_rate": round(passed / judged * 100, 1) if judged else 0,
              "blocked_items": sum(s.get("blocked", 0) for s in agg),
              "audit_warnings": sum(s.get("audit_warnings", 0) for s in executed),
              "model": model,
              "tokens_total": {k: sum(s.get("tokens", {}).get(k, 0) for s in executed)
                               for k in ("prompt_tokens", "completion_tokens", "total_tokens")},
              "case_summaries": agg}
    # 原子写（v2.2.26）：先写 .tmp 再 os.replace——后台流水线模式下执行/判定进程
    # 并发刷新 03 时防读到半截 JSON（os.replace 同盘原子替换，Windows/Linux 一致）
    out = os.path.join(run_dir, "03-ux-health-report.json")
    tmp = out + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(report, f, ensure_ascii=False, indent=2)
    os.replace(tmp, out)
    return report


def _sibling_report_builder():
    """兄弟 multi-form-test-pipeline 报告生成器路径（三技能同目录部署契约，与
    pipeline 侧 generate_cases.judge_check_command 反向同款推导）。"""
    skill_root = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    return os.path.join(os.path.dirname(skill_root), "multi-form-test-pipeline",
                        "assets", "hypium", "report_builder.py")


def auto_render_report(run_dir):
    """v2.2.19 S2：--run-dir 判定终了自动渲染 04 + 落 run-state（best-effort）。

    readTest run4 实证（2026-11-21）：UX 修复轮不走 health_batch，判完 03 已写而
    04/run-state 无人生成，缺口对下游不可见。本钩子拉兄弟 report_builder 收尾
    （其内部 03 落盘后渲染 04、再写 run-state——渲染失败状态不落）。best-effort：
    失败只警告不拖死判定，03 仍为有效产物，消费侧由「缺 run-state 即拒读」兜底。
    只挂 --run-dir（含 --refresh-only）；--case-dir 逐例模式不挂（频繁 spawn，
    边判边刷新已由既有 collect_run_report 覆盖 03）。"""
    cases_root = os.path.join(run_dir, "cases")
    if not (os.path.isdir(cases_root) and any(
            os.path.isfile(os.path.join(cases_root, n, "case.json"))
            for n in os.listdir(cases_root))):
        # pipeline 形态守卫：无 case.json 的裸判定目录（ux-judge 独立消费的输入）
        # 不是 pipeline run——report_builder 会按空 run 重写 03，此处静默跳过、
        # 保护 llm_judge 自身的汇总产物
        return
    builder = _sibling_report_builder()
    if not os.path.isfile(builder):
        print(f"[auto-report] 跳过：未找到兄弟 report_builder（{builder}）", flush=True)
        return
    try:
        proc = subprocess.run([sys.executable, builder, "--run-dir", run_dir],
                              capture_output=True, encoding="utf-8", errors="replace")
    except OSError as exc:
        print(f"[auto-report] report_builder 调用失败（不阻断判定）：{exc}", flush=True)
        return
    if proc.returncode != 0:
        lines = (proc.stderr or proc.stdout or "").strip().splitlines()
        print(f"[auto-report] report_builder 退出码 {proc.returncode}（不阻断判定）："
              f"{lines[-1] if lines else '无输出'}", flush=True)
    else:
        print("[auto-report] 04 报告与 run-state 已随判定生成", flush=True)


def main():
    ap = argparse.ArgumentParser(description="UX 检测多模态判定客户端")
    target = ap.add_mutually_exclusive_group()
    target.add_argument("--case-dir", help="单用例目录（含 captures.json）——边执行边判定的逐用例入口")
    target.add_argument("--run-dir", help="批量：output/run-xxx，判定 cases/ 下全部用例（补判/重判用）")
    ap.add_argument("--cases", nargs="+", help="配合 --run-dir，只判定指定的 cases 子目录名（例如当前页面组）")
    ap.add_argument("--config", help="config.yaml 路径（可选；缺省解析顺序：case/run 目录（存量兼容）→ "
                                     "skill 根 config.yaml（唯一事实源，v2.2.3 起不再复制进 run 根）)")
    ap.add_argument("--prompts", default=DEFAULT_PROMPTS_FILE, help="检测项 prompt 库 JSON")
    ap.add_argument("--items", help="仅判定指定检测项 id，逗号分隔")
    ap.add_argument("--concurrency", type=int, default=8,
                    help="同时发送的 LLM 请求总上限，跨 case/检测项共享（默认8，1=串行）")
    ap.add_argument("--rejudge", action="store_true",
                    help="强制全量重判：忽略已落盘 judgments（默认断点续判——存在合法判定即复用"
                         "零 LLM；prompt 库/判定标准更新后用此开关）")
    ap.add_argument("--no-det-skip", action="store_true",
                    help="关闭 A3 前置确定性 skip（UX-H-04 树无输入节点→skip 零 LLM）——"
                         "输入节点词表覆盖不全的人工逃生阀")
    ap.add_argument("--timeout", type=int, default=None,
                    help="固定单次 LLM 调用超时秒（默认动态：base + per_image×图数，见文件头）")
    ap.add_argument("--timeout-base", type=int, default=90, help="动态超时基线秒（默认 90）")
    ap.add_argument("--timeout-per-image", type=int, default=45, help="每张图追加超时秒（默认 45）")
    ap.add_argument("--no-refresh", action="store_true",
                    help="判后不刷新 run 级 03 报告（v2.2.26 流水线并行模式：后台判定进程用，"
                         "避免与执行侧并发写 03；收尾统一 --refresh-only 刷新）")
    ap.add_argument("--refresh-only", action="store_true",
                    help="零 LLM 只聚合刷新 run 级 03 报告（v2.2.26 流水线收尾：与 --run-dir "
                         "连用，不进判定路径——避免 resume 语义误标 resumed 计数）")
    ap.add_argument("--check-input", action="store_true", help="校验证据引用与文件，不调用模型，不需要 API 配置")
    ap.add_argument("--check-config", action="store_true",
                    help="配置自检（v2.2.43）：按解析顺序校验 config 可用性后退出——阶段 1 "
                         "建 run 时前置步；config 缺失/占位桩即 exit 1 并给填写指引。v2.2.3 "
                         "起不再复制任何 config 进 run 根")
    args = ap.parse_args()
    if args.concurrency < 1:
        ap.error("--concurrency 必须至少为 1")
    if args.cases and (not args.run_dir or args.refresh_only or args.check_config or args.check_input):
        ap.error("--cases 仅用于 --run-dir 判定")
    if not args.case_dir and not args.run_dir and not args.check_config:
        ap.error("需要 --case-dir 或 --run-dir（--check-config 可单独使用）")

    if args.check_input:
        if not args.case_dir:
            ap.error("--check-input requires --case-dir")
        try:
            with open(os.path.join(args.case_dir, "case.json"), encoding="utf-8") as f:
                case = json.load(f)
            with open(os.path.join(args.case_dir, "captures.json"), encoding="utf-8") as f:
                captures = json.load(f)
            items = load_prompt_library(args.prompts)
            pairs = normalize_detection_items(case.get("detectionItems"), items)
            if not pairs:
                raise ValueError("case.json must declare detectionItems for --check-input")
            pairs = resolve_explicit_evidence(case, pairs, captures)
            validate_capture_inputs(args.case_dir, pairs, captures)
        except (OSError, ValueError, TypeError, KeyError) as exc:
            ap.error(str(exc))
        print(json.dumps({"valid": True, "case_id": case.get("caseId"), "items": len(pairs)}, ensure_ascii=False))
        return

    if args.check_config:
        # 阶段 1 初始进入自检：失败消息由 resolve_config_path 的 sys.exit 给出（exit 1）。
        # 纯格式校验：指针形态不要求 env 已设置（生成闸环境本就不带 env，可解析性由
        # 组装脚本 --resolve-check 承担），只附信息性注记。
        path = resolve_config_path(args)
        cfg, _ = validate_config_file(path)
        em = (cfg or {}).get("execute_model") or {}
        model = str(em.get("name") or "?")
        pointer = str(em.get("api_key_env") or "").strip()
        if pointer:
            env_note = ("env 已设置" if str(os.environ.get(pointer) or "").strip()
                        else "env 未设置（判定时由组装脚本包装器注入，可解析性由 assemble --resolve-check 校验）")
            print(f"[check-config] 配置可用：{path}（model={model}，key=平台指针 {pointer}，{env_note}）")
        else:
            print(f"[check-config] 配置可用：{path}（model={model}，key=standalone 内联）")
        return

    if args.refresh_only:
        if not args.run_dir:
            ap.error("--refresh-only 需与 --run-dir 连用（只聚合刷新 03 报告，不判定）")
        rep = collect_run_report(args.run_dir)
        kinds = "，".join(f"{k}×{v}" for k, v in sorted(rep.get("form_error_kinds", {}).items())) or "无"
        bkk = "，".join(f"{k}×{v}" for k, v in sorted(rep.get("blocked_kinds", {}).items())) or "无"
        print(f"[refresh-only] 生成 {rep['generated']} / 门禁跳过 {rep['gated_cases']} / "
              f"环境受阻 {rep['blocked_cases']}（{bkk}）/ "
              f"执行错误（形态·真实发现）{rep['error_cases']}（{kinds}）/ "
              f"实执行 {rep['executed_cases']}，"
              f"通过率（分母含形态错误）{rep['pass_rate']}%，audit 警告 {rep['audit_warnings']} 项 "
              f"→ 03-ux-health-report.json（原子写，零 LLM）")
        auto_render_report(args.run_dir)
        return
    if args.timeout is not None and args.timeout < 0:
        ap.error("--timeout 不能为负数")
    fixed_timeout = args.timeout is not None
    try:
        model_cfg = load_model_config(resolve_config_path(args))
    except ValueError as exc:
        # v2.2.10：双形态/指针 env 缺失等配置语义错误 → 清洁报错（含包装命令指引），
        # 不裸抛 Traceback；resolve_config_path 自身的 sys.exit 照旧直通。
        sys.exit(f"[config] {exc}")
    judge = LLMJudge(model_cfg,
                     timeout=args.timeout if fixed_timeout else 300,
                     timeout_base=None if fixed_timeout else args.timeout_base,
                     timeout_per_image=args.timeout_per_image)
    only = [x.strip() for x in args.items.split(",") if x.strip()] if args.items else None
    resume = not args.rejudge
    det_skip = not args.no_det_skip

    if args.case_dir:
        try:
            summary = judge_case(args.case_dir, judge, args.prompts, only, args.concurrency,
                                 resume=resume, det_skip=det_skip)
        except FileNotFoundError as exc:
            ap.error(str(exc))
        except ValueError as exc:
            ap.error(str(exc))
        print(json.dumps({k: summary[k] for k in ("total", "passed", "failed", "skipped",
                                                  "advised", "blocked", "audit_warnings",
                                                  "resumed", "det_skipped", "rejudged",
                                                  "success")},
                          ensure_ascii=False))
        for r in summary["results"]:
            flag = f" ⚠audit:{r['audit_warning']}" if r.get("audit_warning") else ""
            marks = ""
            if r.get("advisory"):
                marks += " ⟨建议修改⟩"
            if r.get("resumed"):
                marks += " ⟨断点续判⟩"
            if r.get("deterministic"):
                marks += " ⟨确定性skip⟩"
            if r.get("rejudged"):
                marks += " ⟨重判⟩"
            if r.get("rejudge_conflict"):
                marks += f" ⟨重判冲突:{r['rejudge_conflict']}⟩"
            print(f"  [{r['verdict'].upper():7}] {r['item_id']} {r.get('item_name','')} - {r.get('reason','')[:80]}{flag}{marks}")
            if r.get("verdict") == "blocked":
                print(f"          补采建议：{r.get('advice', '')}")
        # 边执行边判定：case 目录位于 <run>/cases/ 布局时，判定后立即刷新 run 级报告
        # （--no-refresh：v2.2.26 流水线并行模式——后台判定进程跳过刷新，收尾统一
        #   --run-dir --refresh-only，避免执行侧与多个后台判定进程并发写 03）
        if (not args.no_refresh
                and os.path.basename(os.path.normpath(os.path.dirname(args.case_dir))) == "cases"):
            run_dir = os.path.normpath(os.path.dirname(os.path.dirname(args.case_dir)))
            rep = collect_run_report(run_dir, judge.model)
            print(f"[run 报告已刷新] 生成 {rep['generated']} / 门禁跳过 {rep['gated_cases']} / "
                  f"环境受阻 {rep['blocked_cases']} / 执行错误（形态不可达）{rep['error_cases']} / "
                  f"实执行 {rep['executed_cases']}，"
                  f"通过率（分母含形态错误）{rep['pass_rate']}%，audit 警告 {rep['audit_warnings']} 项 "
                  f"→ 03-ux-health-report.json")
    elif args.run_dir:
        cases_root = os.path.join(args.run_dir, "cases")
        if not os.path.isdir(cases_root):
            ap.error(f"--run-dir 目录无效或缺少 cases/ 子目录：{cases_root}")
        names = args.cases if args.cases else sorted(os.listdir(cases_root))
        if args.cases and (len(set(names)) != len(names) or any(
                name in {".", ".."} or "/" in name or "\\" in name or
                not os.path.isfile(os.path.join(cases_root, name, "captures.json"))
                for name in names)):
            ap.error("--cases 必须是互不重复、存在 captures.json 的 cases 子目录名")
        paths = [os.path.join(cases_root, name) for name in names
                 if os.path.isfile(os.path.join(cases_root, name, "captures.json"))]

        def completed(path, s, error):
            name = os.path.basename(path)
            if error is not None:
                print(f"[{name}] ERROR: {error}", flush=True)
                return
            est = s.get("execution_status") or "executed"
            # v2.2.34：旧产物形态不可达按 kind 重分类 → ERROR
            # v2.2.47：rotation_locked_by_app（真实发现）同口径
            if (est == "env_mismatch"
                    and (s.get("env_block") or {}).get("kind") in (
                        "form_unreachable", "rotation_locked_by_app")):
                est = "error"
            tag = {"env_mismatch": "BLOCKED", "not_executed_gated": "GATED",
                   "error": "ERROR"}.get(est, "PASS" if s["success"] else "FAIL")
            extra = "".join(f"，{lbl} {s.get(k, 0)}" for lbl, k in
                            (("断点续判", "resumed"), ("确定性skip", "det_skipped"),
                             ("重判", "rejudged")) if s.get(k, 0))
            print(f"[{name}] {tag} ({s['passed']}/{s['total']}，skip {s['skipped']}，"
                  f"blocked {s.get('blocked', 0)}，audit {s['audit_warnings']}{extra})", flush=True)

        _, errors = judge_cases(paths, judge, args.prompts, only, args.concurrency,
                                resume, det_skip, on_complete=completed)
        if args.no_refresh:
            if errors:
                raise SystemExit(1)
            return
        rep = collect_run_report(args.run_dir, judge.model)
        kinds = "，".join(f"{k}×{v}" for k, v in sorted(rep.get("form_error_kinds", {}).items())) or "无"
        bkk = "，".join(f"{k}×{v}" for k, v in sorted(rep.get("blocked_kinds", {}).items())) or "无"
        print(f"总计：生成 {rep['generated']} / 门禁跳过 {rep['gated_cases']} / 环境受阻 "
              f"{rep['blocked_cases']}（{bkk}）/ 执行错误（形态·真实发现）"
              f"{rep['error_cases']}（{kinds}）/ 实执行 "
              f"{rep['executed_cases']}，"
              f"通过率（分母含形态错误）{rep['pass_rate']}%，受阻项 {rep['blocked_items']}，"
              f"audit 警告 {rep['audit_warnings']} 项")
        auto_render_report(args.run_dir)
        if errors:
            raise SystemExit(1)
    else:
        ap.error("需要 --case-dir 或 --run-dir")


if __name__ == "__main__":
    main()
