"""状态转移模型检查（B35–B37）：结构、全状态/0-switch/全转移覆盖、N-switch 序列覆盖。"""

from typing import Any

from .. import loader, report, vocab
from . import _shared

_N_SWITCH_SUFFIX = "-switch"
_STATE_FORM = "状态转移"


def _model_objects(docs: loader.Docs) -> list[tuple[int, dict[str, Any]]]:
    """按声明顺序返回 models 中的状态转移对象模型及其下标；非列表跳过。"""
    raw = docs.raw(loader.FILE_MODEL)
    if not isinstance(raw, dict):
        return []
    models = raw.get("models")
    if not isinstance(models, list):
        return []
    return [
        (index, model)
        for index, model in enumerate(models)
        if isinstance(model, dict) and model.get("model_form") == _STATE_FORM
    ]


def _item_id(item: Any) -> str:
    """取对象条目的字符串 id；不可用时返回空串。"""
    if isinstance(item, dict):
        item_id = item.get("id")
        if isinstance(item_id, str):
            return item_id
    return ""


def _is_string_list(value: Any) -> bool:
    """是否为元素全为字符串的列表。"""
    return isinstance(value, list) and all(
        isinstance(item, str) for item in value
    )


def _nswitch_limit_message(model_id: str) -> str:
    """N-switch 枚举超限或 N 无法解析时的 InputError 消息。"""
    return (
        f"{_STATE_FORM}模型 {model_id} 的 N-switch 枚举候选超过 10 万，"
        "无法一次完成机械检查；请改用较小档位或精简转换。"
    )


def _check_structure(
    rep: report.Report, index: int, model: dict[str, Any], model_id: str
) -> None:
    """B35：from/to/event 的存在性与 (states × events) 格子完备。"""
    states = model.get("states")
    events = model.get("events")
    transitions = model.get("transitions")
    state_names = (
        {item for item in states if isinstance(item, str)}
        if isinstance(states, list)
        else None
    )
    event_names = (
        {item for item in events if isinstance(item, str)}
        if isinstance(events, list)
        else None
    )
    if isinstance(transitions, list):
        for j, trans in enumerate(transitions):
            if not isinstance(trans, dict):
                continue
            base = f"models[{index}].transitions[{j}]"
            from_value = trans.get("from")
            if (
                isinstance(from_value, str)
                and state_names is not None
                and from_value not in state_names
            ):
                rep.err(
                    loader.FILE_MODEL,
                    model_id,
                    f"{base}.from",
                    vocab.RULE_STATE_STRUCTURE,
                    f"from「{from_value}」不在 states 内",
                )
            to_value = trans.get("to")
            if (
                isinstance(to_value, str)
                and state_names is not None
                and to_value not in state_names
            ):
                rep.err(
                    loader.FILE_MODEL,
                    model_id,
                    f"{base}.to",
                    vocab.RULE_STATE_STRUCTURE,
                    f"to「{to_value}」不在 states 内",
                )
            event_value = trans.get("event")
            if (
                isinstance(event_value, str)
                and event_names is not None
                and event_value not in event_names
            ):
                rep.err(
                    loader.FILE_MODEL,
                    model_id,
                    f"{base}.event",
                    vocab.RULE_STATE_STRUCTURE,
                    f"event「{event_value}」不在 events 内",
                )
    if not (
        _is_string_list(states)
        and _is_string_list(events)
        and isinstance(transitions, list)
    ):
        return
    object_transitions = [
        trans for trans in transitions if isinstance(trans, dict)
    ]
    if not all(
        isinstance(trans.get("from"), str)
        and isinstance(trans.get("event"), str)
        for trans in object_transitions
    ):
        return
    actual_cells = {
        (trans["from"], trans["event"]) for trans in object_transitions
    }
    missing: list[tuple[str, str]] = []
    seen: set[tuple[str, str]] = set()
    for state in states:
        for event in events:
            cell = (state, event)
            if cell in seen:
                continue
            seen.add(cell)
            if cell not in actual_cells:
                missing.append(cell)
    if missing:
        listed = "、".join(f"{state}×{event}" for state, event in missing)
        rep.err(
            loader.FILE_MODEL,
            model_id,
            f"models[{index}].transitions",
            vocab.RULE_STATE_STRUCTURE,
            f"(states × events) 格子不完备，缺少：{listed}",
        )


def _transitions_usable(transitions: Any, need_endpoints: bool) -> bool:
    """transitions 是否为对象列表且每项 id/valid 可用；need_endpoints 时再要求 from/to 为字符串。"""
    if not isinstance(transitions, list):
        return False
    for trans in transitions:
        if not isinstance(trans, dict):
            return False
        if not isinstance(trans.get("id"), str):
            return False
        if not isinstance(trans.get("valid"), bool):
            return False
        if need_endpoints and not (
            isinstance(trans.get("from"), str)
            and isinstance(trans.get("to"), str)
        ):
            return False
    return True


def _elements_usable(tcov: Any, model_id: str) -> bool:
    """指向该模型的 trace_refs 项 element_ids 均为字符串列表时才可用。"""
    if not isinstance(tcov, dict):
        return False
    refs = tcov.get("trace_refs")
    if not isinstance(refs, list):
        return False
    for ref in refs:
        if not isinstance(ref, dict) or ref.get("tm_ref") != model_id:
            continue
        element_ids = ref.get("element_ids")
        if not isinstance(element_ids, list):
            return False
        for item in element_ids:
            if not isinstance(item, str):
                return False
    return True


def _display_key(key: Any) -> str:
    """键显示：N-switch 有序序列用 → 连接，其余原样。"""
    if isinstance(key, tuple):
        return "→".join(key)
    return str(key)


def _compare_keys(
    rep: report.Report,
    model_id: str,
    expected_order: list[Any],
    actual: dict[Any, list[str]],
    extra: dict[Any, list[str]],
    rule: str,
    zero_switch: bool = False,
) -> None:
    """模型级覆盖集合比较：重复、缺少、多余；定位 FILE_CASE / 模型 id / coverage_items。"""
    for key, tcov_ids in actual.items():
        if len(tcov_ids) > 1:
            rep.err(
                loader.FILE_CASE,
                model_id,
                "coverage_items",
                rule,
                f"模型 {model_id} 的覆盖项重复：{_display_key(key)}"
                f"（{'、'.join(tcov_ids)}）",
            )
    missing = [key for key in expected_order if key not in actual]
    if missing:
        listed = "、".join(_display_key(key) for key in missing)
        rep.err(
            loader.FILE_CASE,
            model_id,
            "coverage_items",
            rule,
            f"模型 {model_id} 的覆盖项缺少：{listed}",
        )
    if extra:
        entries = [
            f"{_display_key(key)}（{'、'.join(tcov_ids)}）"
            for key, tcov_ids in extra.items()
        ]
        suffix = "（0-switch 档只导出 valid:true 的转换）" if zero_switch else ""
        rep.err(
            loader.FILE_CASE,
            model_id,
            "coverage_items",
            rule,
            f"模型 {model_id} 出现期望集合外的覆盖项："
            f"{'、'.join(entries)}{suffix}",
        )


def _check_state_coverage(
    docs: loader.Docs,
    rep: report.Report,
    model: dict[str, Any],
    model_id: str,
    variant: str,
) -> None:
    """B36：全状态 / 0-switch / 全转移的期望键集 E 与 TCOV 覆盖比较。"""
    transitions = model.get("transitions")
    if variant == vocab.STATE_VARIANT_ALL:
        states = model.get("states")
        if not _is_string_list(states):
            return
        unit_desc = "状态名"
        candidates = list(states)
    else:
        if not _transitions_usable(transitions, need_endpoints=False):
            return
        unit_desc = "转换 id"
        if variant == vocab.STATE_VARIANT_ZERO:
            candidates = [
                trans["id"]
                for trans in transitions
                if trans["valid"] is True
            ]
        else:
            candidates = [trans["id"] for trans in transitions]
    expected_order: list[str] = []
    expected_set: set[str] = set()
    for candidate in candidates:
        if candidate not in expected_set:
            expected_set.add(candidate)
            expected_order.append(candidate)

    rows = _shared.tcov_rows_for_model(docs, model_id)
    actual: dict[Any, list[str]] = {}
    extra: dict[Any, list[str]] = {}
    for row_index, tcov, elements in rows:
        if not _elements_usable(tcov, model_id):
            continue
        tcov_id = _item_id(tcov)
        if len(elements) != 1:
            rep.err(
                loader.FILE_CASE,
                tcov_id,
                f"coverage_items[{row_index}].trace_refs",
                vocab.RULE_STATE_COVERAGE,
                f"element_ids 长度必须为 1（写单个{unit_desc}）",
            )
            continue
        key = elements[0]
        bucket = actual if key in expected_set else extra
        bucket.setdefault(key, []).append(tcov_id)
    _compare_keys(
        rep,
        model_id,
        expected_order,
        actual,
        extra,
        vocab.RULE_STATE_COVERAGE,
        zero_switch=variant == vocab.STATE_VARIANT_ZERO,
    )
    total = len(expected_set) - _shared.infeasible_count(rows)
    covered = _shared.coverage_count(rows, _shared.first_coverage_rows(docs))
    _shared.add_coverage(rep, model_id, _STATE_FORM, variant, total, covered)


def _enumerate_nswitch(
    effective: list[dict[str, Any]],
    by_from: dict[str, list[dict[str, Any]]],
    target_len: int,
    model_id: str,
) -> tuple[set[tuple[str, ...]], list[tuple[str, ...]]]:
    """显式栈 DFS 枚举长度 target_len 的有效转换 id 序列；累计候选超限抛 InputError。"""
    limit = vocab.NSWITCH_ENUM_MAX
    generated = 0
    expected_set: set[tuple[str, ...]] = set()
    expected_order: list[tuple[str, ...]] = []
    path: list[str] = []

    def record() -> None:
        key = tuple(path)
        if key not in expected_set:
            expected_set.add(key)
            expected_order.append(key)

    for start in effective:
        generated += 1
        if generated > limit:
            raise loader.InputError(_nswitch_limit_message(model_id))
        path.clear()
        path.append(start["id"])
        if len(path) == target_len:
            record()
            continue
        stack: list[list[Any]] = [[by_from.get(start["to"], []), 0]]
        while stack:
            frame = stack[-1]
            successors = frame[0]
            next_index = frame[1]
            if next_index >= len(successors):
                stack.pop()
                path.pop()
                continue
            frame[1] = next_index + 1
            nxt = successors[next_index]
            generated += 1
            if generated > limit:
                raise loader.InputError(_nswitch_limit_message(model_id))
            path.append(nxt["id"])
            if len(path) == target_len:
                record()
                path.pop()
            else:
                stack.append([by_from.get(nxt["to"], []), 0])
    return expected_set, expected_order


def _check_nswitch(
    docs: loader.Docs,
    rep: report.Report,
    model: dict[str, Any],
    model_id: str,
    variant: str,
) -> None:
    """B37：N-switch 有效序列全集的枚举与 TCOV 逐序列校验。"""
    digits = variant[: -len(_N_SWITCH_SUFFIX)]
    switch_n = _shared.parse_int(digits)
    if switch_n is None:
        raise loader.InputError(_nswitch_limit_message(model_id))
    transitions = model.get("transitions")
    if not _transitions_usable(transitions, need_endpoints=True):
        return
    effective: list[dict[str, Any]] = []
    by_id: dict[str, dict[str, Any]] = {}
    for trans in transitions:
        if trans["valid"] is not True:
            continue
        if trans["id"] in by_id:
            continue
        by_id[trans["id"]] = trans
        effective.append(trans)
    by_from: dict[str, list[dict[str, Any]]] = {}
    for trans in effective:
        by_from.setdefault(trans["from"], []).append(trans)
    target_len = switch_n + 1
    expected_set, expected_order = _enumerate_nswitch(
        effective, by_from, target_len, model_id
    )

    rows = _shared.tcov_rows_for_model(docs, model_id)
    actual: dict[Any, list[str]] = {}
    extra: dict[Any, list[str]] = {}
    for row_index, tcov, elements in rows:
        if not _elements_usable(tcov, model_id):
            continue
        tcov_id = _item_id(tcov)
        field = f"coverage_items[{row_index}].trace_refs"
        if len(elements) != target_len:
            rep.err(
                loader.FILE_CASE,
                tcov_id,
                field,
                vocab.RULE_STATE_NSWITCH,
                f"N-switch 的 element_ids 长度必须为 {target_len}，"
                f"实际是 {len(elements)}",
            )
            continue
        bad_ids: list[str] = []
        for element in elements:
            if element not in by_id and element not in bad_ids:
                bad_ids.append(element)
        if bad_ids:
            for bad_id in bad_ids:
                rep.err(
                    loader.FILE_CASE,
                    tcov_id,
                    field,
                    vocab.RULE_STATE_NSWITCH,
                    f"N-switch 序列中的转换「{bad_id}」"
                    "不存在或 valid 不是 true",
                )
            continue
        mismatched = False
        for position in range(len(elements) - 1):
            prev_trans = by_id[elements[position]]
            next_trans = by_id[elements[position + 1]]
            if prev_trans["to"] != next_trans["from"]:
                mismatched = True
                rep.err(
                    loader.FILE_CASE,
                    tcov_id,
                    field,
                    vocab.RULE_STATE_NSWITCH,
                    f"相邻转换不衔接：{elements[position]} 的 to 与 "
                    f"{elements[position + 1]} 的 from 不同",
                )
        if mismatched:
            continue
        key = tuple(elements)
        bucket = actual if key in expected_set else extra
        bucket.setdefault(key, []).append(tcov_id)
    _compare_keys(
        rep,
        model_id,
        expected_order,
        actual,
        extra,
        vocab.RULE_STATE_NSWITCH,
    )
    total = len(expected_set) - _shared.infeasible_count(rows)
    covered = _shared.coverage_count(rows, _shared.first_coverage_rows(docs))
    _shared.add_coverage(rep, model_id, _STATE_FORM, variant, total, covered)


def run(docs: loader.Docs, rep: report.Report) -> None:
    """按设计顺序执行 B35→B36→B37，按模型声明顺序处理状态转移模型。"""
    for index, model in _model_objects(docs):
        model_id = _item_id(model)
        _check_structure(rep, index, model, model_id)
        variant = _shared.model_variant_of(model)
        if variant in (
            vocab.STATE_VARIANT_ALL,
            vocab.STATE_VARIANT_ZERO,
            vocab.STATE_VARIANT_FULL,
        ):
            _check_state_coverage(docs, rep, model, model_id, variant)
        elif isinstance(variant, str) and vocab.N_SWITCH_RE.fullmatch(variant):
            _check_nswitch(docs, rep, model, model_id, variant)
