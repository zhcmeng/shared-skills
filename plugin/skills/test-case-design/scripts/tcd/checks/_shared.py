"""checks 包内私有辅助：类型名、文本规范化、深比较、infeasible 判定与订正链末端。"""

import re
from typing import Any, Optional

from .. import loader, vocab

_DEC_ID_RE = re.compile(r"^" + re.escape(vocab.PREFIX_DEC) + r"(\d+)$")


def type_name(value: Any) -> str:
    """JSON 值的类型名：null/boolean/number/string/array/object。"""
    if value is None:
        return "null"
    if isinstance(value, bool):
        return "boolean"
    if isinstance(value, (int, float)):
        return "number"
    if isinstance(value, str):
        return "string"
    if isinstance(value, list):
        return "array"
    if isinstance(value, dict):
        return "object"
    return type(value).__name__


def parse_int(digits: str) -> Optional[int]:
    """把十进制数字串转为整数；超出解释器位数上限等非法数字返回 None。"""
    try:
        return int(digits)
    except ValueError:
        return None


def norm_text(text: str) -> str:
    """把 CRLF 统一为 LF 并去掉首尾空白。"""
    return text.replace("\r\n", "\n").strip()


def json_same(a: Any, b: Any) -> bool:
    """严格类型深比较：bool 与 int 不等，int 与 float 类型不同不等。"""
    if type(a) is not type(b):
        return False
    if isinstance(a, dict):
        if set(a) != set(b):
            return False
        return all(json_same(a[key], b[key]) for key in a)
    if isinstance(a, list):
        if len(a) != len(b):
            return False
        return all(json_same(x, y) for x, y in zip(a, b))
    return a == b


def infeasible_problem(value: str) -> Optional[tuple[str, str]]:
    """判定 infeasible_reason 空值、空白、空壳词与借口词，返回 (规则, 消息) 或 None。"""
    if value == "":
        return None
    if value.strip() == "":
        return (
            vocab.RULE_INFEASIBLE,
            'infeasible_reason 是空白串；可行项必须严格写成空串 ""，'
            "不可行项要写具体的不可行理由",
        )
    stripped = value.strip()
    if stripped in vocab.INFEASIBLE_SHELL:
        return (
            vocab.RULE_INFEASIBLE,
            f"infeasible_reason 只写了空壳词「{stripped}」，要写为什么不可行",
        )
    core = stripped.rstrip("。.！!").strip()
    if core in vocab.INFEASIBLE_EXCUSES:
        return (
            vocab.RULE_EXCUSE_WORD,
            f"infeasible_reason 只写了借口词「{core}」，要写客观不可行的理由",
        )
    return None


def decision_tails(docs: loader.Docs) -> list[loader.Entry]:
    """返回 DEC 订正链末端的有效条目，按扫描顺序排列。"""
    entries = [
        entry
        for entry in docs.entries(vocab.PREFIX_DEC)
        if isinstance(entry.raw, dict)
        and isinstance(entry.raw.get("decision"), str)
    ]
    # 每个被订正或撤销的目标数字号，只记源条目数字号与扫描位置最大的一条入边。
    kept: dict[int, tuple[int, int]] = {}
    for index, entry in enumerate(entries):
        decision = entry.raw["decision"]
        match = vocab.DEC_CORRECTION_RE.match(decision)
        if match is None:
            match = vocab.DEC_REVOKE_RE.match(decision)
        if match is None:
            continue
        source = _DEC_ID_RE.fullmatch(entry.id)
        if source is None:
            continue
        target_num = parse_int(match.group(1))
        source_num = parse_int(source.group(1))
        if target_num is None or source_num is None:
            continue
        rank = (source_num, index)
        if target_num not in kept or rank > kept[target_num]:
            kept[target_num] = rank
    tails: list[loader.Entry] = []
    for entry in entries:
        own = _DEC_ID_RE.fullmatch(entry.id)
        if own is None:
            continue
        own_num = parse_int(own.group(1))
        if own_num is None:
            continue
        if own_num in kept:
            continue
        if vocab.DEC_REVOKE_RE.match(entry.raw["decision"]):
            continue
        tails.append(entry)
    return tails
