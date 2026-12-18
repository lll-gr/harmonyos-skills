#!/usr/bin/env python3
"""云测试结果数据的共享判定与共享解析。"""

from __future__ import annotations

import json
from pathlib import Path


def overview_is_clean(overview) -> bool:
    """依据总览的规则计数判定零问题（全部通过）。

    仅当 overallAnalysis 的 errorRuleNum 与 waringRuleNum 均为 0 时成立；
    字段缺失时保守按“可能有问题”处理。
    """
    overall = ((overview or {}).get("analysisSummary") or {}).get("overallAnalysis") or {}
    return overall.get("errorRuleNum") == 0 and overall.get("waringRuleNum") == 0


def load_json_file(path: Path, label: str = "[cloud]"):
    """读取一个云测试接口数据文件，失败时抛 SystemExit（前缀与调用方出口一致）。"""
    try:
        with path.open("r", encoding="utf-8") as fh:
            return json.load(fh)
    except (OSError, json.JSONDecodeError) as exc:
        raise SystemExit(f"{label} 无法读取 {path}: {exc}")


def extract_payload(obj):
    """从接口响应中提取业务数据，兼容裸数据与三种包装格式。

    解包优先级：
    1. 裸业务数据（接入方 downloadReport 直接 JSON.stringify 落盘，无 {code,msg} 外壳）→ 原样返回。
       判定条件：不含 code+data 配对，或 data 不是 dict/list，视为裸数据。
    2. 标准 {code, msg, data} 响应 → 返回 data。
    3. MCP structuredContent 包装 → 递归解包 structuredContent。
    4. MCP content[0].text 包装 → 解析 JSON 后递归解包。
    """
    if isinstance(obj, list):
        return obj
    if not isinstance(obj, dict):
        return None
    # 标准 {code, msg, data} 响应外壳：code 和 data 同时存在时取 data
    if "code" in obj and isinstance(obj.get("data"), (dict, list)):
        return obj["data"]
    # MCP structuredContent 包装
    result = obj.get("result")
    if isinstance(result, dict):
        structured = result.get("structuredContent")
        if isinstance(structured, dict):
            return extract_payload(structured)
        content = result.get("content")
        if isinstance(content, list) and content and isinstance(content[0], dict):
            text = content[0].get("text")
            if isinstance(text, str):
                try:
                    return extract_payload(json.loads(text))
                except json.JSONDecodeError:
                    return None
    # 裸业务数据：原样返回
    return obj


def maybe_json(value):
    """字段可能是 JSON 字符串（如 screenshotUrls），尽力解析，失败原样返回。"""
    if isinstance(value, str):
        try:
            return json.loads(value)
        except (json.JSONDecodeError, TypeError):
            return None
    return value
