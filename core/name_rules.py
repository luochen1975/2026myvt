#!/usr/bin/env python3
"""
频道名称清洗、重命名与分组规则模块
优先使用 config/name_rules.yaml，失败时回退到空规则（不崩溃）
"""
from __future__ import annotations

import re
from pathlib import Path
from typing import List, Optional, Dict, Any, TYPE_CHECKING

from config.settings import NAME_RULES_FILE

if TYPE_CHECKING:
    from core.parser import Channel


def _yaml_scalar(value: str) -> str:
    value = value.strip()
    if not value:
        return ""
    if (value.startswith("'") and value.endswith("'")) or (
        value.startswith('"') and value.endswith('"')
    ):
        return value[1:-1]
    # 去掉行尾注释
    if " #" in value:
        value = value.split(" #", 1)[0].rstrip()
    return value


def load_name_rules(path: str | Path = None) -> List[Dict[str, Any]]:
    """
    加载 name_rules.yaml（简化 YAML 解析，不依赖 PyYAML）
    支持格式：
    - filter: '...'
      rename: '...'
      group: '...'
    - filter: '...'
      replace: ''
    """
    path = Path(path or NAME_RULES_FILE)
    if not path.exists():
        print(f"[WARNING] name_rules.yaml 不存在: {path}")
        return []

    rules: List[Dict[str, Any]] = []
    current: Optional[Dict[str, Any]] = None

    for raw in path.read_text(encoding="utf-8").splitlines():
        line = raw.rstrip()
        if not line.strip() or line.lstrip().startswith("#"):
            continue

        stripped = line.lstrip()
        if stripped.startswith("- "):
            if current:
                rules.append(current)
            current = {}
            rest = stripped[2:].strip()
            if rest and ":" in rest:
                key, value = rest.split(":", 1)
                current[key.strip()] = _yaml_scalar(value)
            continue

        if current is None or ":" not in stripped:
            continue

        key, value = stripped.split(":", 1)
        current[key.strip()] = _yaml_scalar(value)

    if current:
        rules.append(current)

    print(f"[INFO] 已加载 {len(rules)} 条名称规则")
    return rules


def apply_name_rules(
    channels: List[Channel], rules: Optional[List[Dict[str, Any]]] = None
) -> List[Channel]:
    """
    应用规则流水线（按顺序执行）：
    1. 带 replace 的规则 → 清洗后缀/噪音
    2. 带 rename 的规则 → 精确重命名（首次匹配即停止该频道的后续 rename）
    3. 带 group 的规则 → 设置分组（可多次覆盖，后写优先）
    """
    if rules is None:
        rules = load_name_rules()

    if not rules:
        return channels

    # 预编译
    compiled = []
    for rule in rules:
        pattern = rule.get("filter")
        if not pattern:
            continue
        try:
            regex = re.compile(pattern, re.IGNORECASE)
            compiled.append((regex, rule))
        except re.error as e:
            print(f"[WARNING] 规则编译失败 '{pattern}': {e}")

    for ch in channels:
        name = (ch.name or "").strip()
        if not name:
            continue

        renamed = False  # 是否已经执行过 rename（只取第一条匹配）

        for regex, rule in compiled:
            # 1. 清洗类规则（replace）——始终执行
            if "replace" in rule and "rename" not in rule:
                name = regex.sub(rule.get("replace", ""), name).strip()
                continue

            # 2. 重命名 + 分组
            if regex.search(name):  # 用 search 比 fullmatch 更宽松，兼容残留字符
                if "rename" in rule and not renamed:
                    name = rule["rename"]
                    renamed = True
                if "group" in rule:
                    ch.group = rule["group"]

        ch.name = name.strip() or ch.name

    return channels


def fallback_group_by_keywords(channels: List[Channel]) -> List[Channel]:
    """
    对仍未分组的频道做兜底关键词分组（兼容旧逻辑）。
    只处理 group 为空的频道，不覆盖已有规则分组。
    """
    keyword_map = [
        ("❤️Radio", ["radio", "qingting", "电台", "广播"]),
        ("❤️歌舞", ["歌曲", "合集", "精选", "舞曲", "mv"]),
        ("❤️新电视", ["newtv", "ihot", "iptv"]),
        ("❤️央视", ["cctv", "央视", "cgtn"]),
        ("❤️卫视", ["卫视"]),
        ("浙江地方", ["浙江", "杭州", "宁波", "温州", "绍兴", "金华", "台州", "嘉兴", "湖州", "衢州", "丽水", "舟山"]),
        ("江苏地方", ["江苏", "南京", "苏州", "无锡", "常州", "南通", "徐州"]),
        ("上海地方", ["上海", "上视", "东方影视", "第一财经", "五星体育"]),
        ("北京地方", ["北京", "brtv", "卡酷"]),
        ("广东地方", ["广东", "广州", "深圳", "珠海", "佛山", "东莞", "中山", "南方"]),
        ("山东地方", ["山东", "济南", "青岛", "齐鲁"]),
        ("河南地方", ["河南", "郑州"]),
        ("四川地方", ["四川", "成都"]),
        ("湖南地方", ["湖南", "长沙", "金鹰"]),
        ("湖北地方", ["湖北", "武汉"]),
        ("安徽地方", ["安徽", "合肥"]),
        ("福建地方", ["福建", "福州", "厦门", "海峡"]),
        ("江西地方", ["江西", "南昌"]),
        ("重庆地方", ["重庆"]),
        ("天津地方", ["天津"]),
        ("河北地方", ["河北", "石家庄"]),
        ("山西地方", ["山西", "太原"]),
        ("辽宁地方", ["辽宁", "沈阳", "大连"]),
        ("吉林地方", ["吉林", "长春"]),
        ("黑龙江地方", ["黑龙江", "哈尔滨"]),
        ("广西地方", ["广西", "南宁"]),
        ("贵州地方", ["贵州", "贵阳"]),
        ("云南地方", ["云南", "昆明"]),
        ("陕西地方", ["陕西", "西安"]),
        ("甘肃地方", ["甘肃", "兰州"]),
        ("青海地方", ["青海"]),
        ("宁夏地方", ["宁夏"]),
        ("新疆地方", ["新疆"]),
        ("海南地方", ["海南", "海口"]),
        ("港澳台", ["凤凰", "翡翠", "明珠", "tvb", "中天", "三立", "tvbs", "香港", "澳门", "台湾"]),
    ]

    for ch in channels:
        if ch.group:  # 已有规则分组则跳过
            continue
        name_lower = (ch.name or "").lower()
        for group_name, kws in keyword_map:
            if any(kw.lower() in name_lower for kw in kws):
                ch.group = group_name
                break
        if not ch.group:
            ch.group = "其他"

    return channels
