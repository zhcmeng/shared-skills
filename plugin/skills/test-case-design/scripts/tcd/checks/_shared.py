"""checks 包内私有辅助：类型名、文本规范化、深比较、infeasible 判定、订正链末端与 5-3 档位/覆盖率。"""

import re
from decimal import Decimal, ROUND_HALF_EVEN
from typing import Any, Optional

from .. import loader, report, vocab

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


def model_variant_of(model: Any) -> Optional[str]:
    """按 model_form 返回合法档位；不合法或无法判定返回 None，无档位四形态返回 ""。"""
    if not isinstance(model, dict):
        return None
    form = model.get("model_form")
    if not isinstance(form, str) or form not in vocab.MODEL_FORMS:
        return None
    strategy = model.get("strategy")
    if not isinstance(strategy, dict):
        return None
    variant = strategy.get("variant")
    if form == "状态转移":
        if isinstance(variant, str) and vocab.STATE_VARIANT_RE.fullmatch(variant):
            return variant
        return None
    if form == "分类树":
        if isinstance(variant, str) and variant in vocab.TREE_VARIANTS:
            return variant
        return None
    if form == "组合":
        if not (isinstance(variant, str) and variant == ""):
            return None
        strength = model.get("strength")
        if isinstance(strength, str) and strength in vocab.STRENGTHS:
            return strength
        return None
    if isinstance(variant, str) and variant == "":
        return ""
    return None


def _ids_of(items: Any) -> Optional[set[str]]:
    """从对象数组取字符串 id 集合；数组或元素结构不可用时返回 None。"""
    if not isinstance(items, list):
        return None
    ids: set[str] = set()
    for item in items:
        if not isinstance(item, dict):
            return None
        item_id = item.get("id")
        if not isinstance(item_id, str):
            return None
        ids.add(item_id)
    return ids


def _states_pool(states: Any) -> Optional[set[str]]:
    """从 states 字符串数组取集合；非列表或含非字符串元素返回 None。"""
    if not isinstance(states, list):
        return None
    pool: set[str] = set()
    for state in states:
        if not isinstance(state, str):
            return None
        pool.add(state)
    return pool


def _tree_pool(tree: Any) -> Optional[set[str]]:
    """递归收集分类树全部节点 id；树结构不可用时返回 None。"""
    if not isinstance(tree, dict):
        return None
    pool: set[str] = set()
    stack = [tree]
    while stack:
        node = stack.pop()
        if not isinstance(node, dict):
            return None
        node_id = node.get("id")
        if not isinstance(node_id, str):
            return None
        pool.add(node_id)
        children = node.get("children")
        if not isinstance(children, list):
            return None
        for child in children:
            stack.append(child)
    return pool


def element_pool(model: Any) -> Optional[set[str]]:
    """按形态与合法档位给出 B32 用的元素 id 池；组合或不可构造返回 None。"""
    if not isinstance(model, dict):
        return None
    form = model.get("model_form")
    if not isinstance(form, str) or form not in vocab.MODEL_FORMS:
        return None
    if form == "状态转移":
        variant = model_variant_of(model)
        if variant is None:
            return None
        if variant == vocab.STATE_VARIANT_ALL:
            return _states_pool(model.get("states"))
        return _ids_of(model.get("transitions"))
    if form == "判定表":
        return _ids_of(model.get("rules"))
    if form == "分类树":
        return _tree_pool(model.get("tree"))
    if form == "等价类":
        return _ids_of(model.get("classes"))
    if form == "边界值":
        return _ids_of(model.get("boundaries"))
    if form == "场景":
        return _ids_of(model.get("scenarios"))
    return None


def trace_elements_for(tcov: Any, tm_id: str) -> list[str]:
    """从单条 TCOV 拼接指定模型项的 element_ids 字符串，保持项顺序。"""
    if not isinstance(tcov, dict):
        return []
    refs = tcov.get("trace_refs")
    if not isinstance(refs, list):
        return []
    elements: list[str] = []
    for ref in refs:
        if not isinstance(ref, dict) or ref.get("tm_ref") != tm_id:
            continue
        ids = ref.get("element_ids")
        if not isinstance(ids, list):
            continue
        for item in ids:
            if isinstance(item, str):
                elements.append(item)
    return elements


def _has_trace_ref(tcov: dict[str, Any], tm_id: str) -> bool:
    """判断 TCOV 的 trace_refs 是否有对象项的 tm_ref 等于 tm_id。"""
    refs = tcov.get("trace_refs")
    if not isinstance(refs, list):
        return False
    for ref in refs:
        if isinstance(ref, dict) and ref.get("tm_ref") == tm_id:
            return True
    return False


def tcov_rows_for_model(
    docs: loader.Docs, tm_id: str
) -> list[tuple[int, dict[str, Any], list[str]]]:
    """返回每条引用该模型的 TCOV 行（索引、原对象、对应该模型拼接后的元素列表）。"""
    case = docs.raw(loader.FILE_CASE)
    if not isinstance(case, dict):
        return []
    items = case.get("coverage_items")
    if not isinstance(items, list):
        return []
    rows: list[tuple[int, dict[str, Any], list[str]]] = []
    for index, item in enumerate(items):
        if not isinstance(item, dict):
            continue
        if not _has_trace_ref(item, tm_id):
            continue
        rows.append((index, item, trace_elements_for(item, tm_id)))
    return rows


def first_coverage_rows(
    docs: loader.Docs,
) -> dict[str, tuple[int, dict[str, Any]]]:
    """按 coverage_map 声明顺序，为每个 tcov id 记第一条对象行。"""
    case = docs.raw(loader.FILE_CASE)
    if not isinstance(case, dict):
        return {}
    rows = case.get("coverage_map")
    if not isinstance(rows, list):
        return {}
    first: dict[str, tuple[int, dict[str, Any]]] = {}
    for index, row in enumerate(rows):
        if not isinstance(row, dict):
            continue
        tcov = row.get("tcov")
        if isinstance(tcov, str) and tcov not in first:
            first[tcov] = (index, row)
    return first


def coverage_count(
    rows: list[tuple[int, dict[str, Any], list[str]]],
    coverage_rows: dict[str, tuple[int, dict[str, Any]]],
) -> int:
    """按 N 口径统计：可行且首条 coverage_map 行 tc_refs 为非空列表的 TCOV 行数。"""
    count = 0
    for _index, tcov, _elements in rows:
        if not isinstance(tcov, dict):
            continue
        if tcov.get("infeasible_reason") != "":
            continue
        tcov_id = tcov.get("id")
        if not isinstance(tcov_id, str):
            continue
        entry = coverage_rows.get(tcov_id)
        if entry is None:
            continue
        _row_index, map_row = entry
        if not isinstance(map_row, dict):
            continue
        tc_refs = map_row.get("tc_refs")
        if isinstance(tc_refs, list) and len(tc_refs) > 0:
            count += 1
    return count


def infeasible_count(
    rows: list[tuple[int, dict[str, Any], list[str]]],
) -> int:
    """统计 rows 中 infeasible_reason 严格不等于空串的 TCOV 行数。"""
    count = 0
    for _index, tcov, _elements in rows:
        if isinstance(tcov, dict) and tcov.get("infeasible_reason") != "":
            count += 1
    return count


def percent_text(n: int, t: int) -> str:
    """按覆盖率口径输出百分数：半位取偶、整数不写 .0、T 边界按口径。"""
    if t == 0 and n == 0:
        return "100%"
    if t <= 0:
        return "0.0%"
    value = (Decimal(n) * Decimal(100) / Decimal(t)).quantize(
        Decimal("0.1"), rounding=ROUND_HALF_EVEN
    )
    if value == value.to_integral_value():
        return f"{int(value)}%"
    return f"{value}%"


def coverage_line(
    model_id: str, form: str, variant: str, t: int, n: int
) -> str:
    """生成一行覆盖率文本；有档位写 [variant]，无档位不写方括号。"""
    label = f"{form}[{variant}]" if variant else form
    return f"{model_id} {label}：T={t}，N={n}，C={percent_text(n, t)}"


def add_coverage(
    rep: report.Report,
    model_id: str,
    form: str,
    variant: str,
    t: int,
    n: int,
) -> None:
    """生成覆盖率行并追加到 Report；不参与退出码。"""
    rep.coverage(coverage_line(model_id, form, variant, t, n))
