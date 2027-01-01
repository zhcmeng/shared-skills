"""组合模型检查（B45–B47）：结构前提、TCOV 形状、期望组合键与禁配、T 统计。"""

from itertools import combinations, product
from typing import Any, Optional

from .. import loader, report, vocab
from . import _shared

_COMBO_FORM = "组合"


def _model_objects(docs: loader.Docs) -> list[tuple[int, dict[str, Any]]]:
    """按声明顺序返回 models 中的组合对象模型及其下标；非列表跳过。"""
    raw = docs.raw(loader.FILE_MODEL)
    if not isinstance(raw, dict):
        return []
    models = raw.get("models")
    if not isinstance(models, list):
        return []
    return [
        (index, model)
        for index, model in enumerate(models)
        if isinstance(model, dict) and model.get("model_form") == _COMBO_FORM
    ]


def _item_id(item: Any) -> str:
    """取对象条目的字符串 id；不可用时返回空串。"""
    if isinstance(item, dict):
        item_id = item.get("id")
        if isinstance(item_id, str):
            return item_id
    return ""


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


def _display(value: Any) -> str:
    """消息里展示 JSON 值：字符串原样，布尔/数字/null 用 JSON 写法，其余给类型名。"""
    if isinstance(value, str):
        return value
    if isinstance(value, bool):
        return "true" if value else "false"
    if isinstance(value, (int, float)):
        return str(value)
    if value is None:
        return "null"
    return _shared.type_name(value)


def _display_key(key: tuple[tuple[str, str], ...]) -> str:
    """组合规范键显示为「参数=值」，各对以「、」连接。"""
    return "、".join(f"{name}={value}" for name, value in key)


def _param_values_map(parameters: Any) -> dict[str, Optional[set[str]]]:
    """从 parameters 提取 参数名 -> 字符串取值集合；values 非列表时为 None。"""
    mapping: dict[str, Optional[set[str]]] = {}
    if not isinstance(parameters, list):
        return mapping
    for item in parameters:
        if not isinstance(item, dict):
            continue
        name = item.get("name")
        if not isinstance(name, str):
            continue
        if name in mapping:
            continue
        values = item.get("values")
        if isinstance(values, list):
            mapping[name] = {v for v in values if isinstance(v, str)}
        else:
            mapping[name] = None
    return mapping


def _param_names(parameters: Any) -> Optional[list[str]]:
    """parameters 为非空对象列表且各项 name 为字符串时返回参数名列表（声明顺序去重），否则 None。"""
    if not isinstance(parameters, list) or len(parameters) == 0:
        return None
    names: list[str] = []
    seen: set[str] = set()
    for item in parameters:
        if not isinstance(item, dict):
            return None
        name = item.get("name")
        if not isinstance(name, str):
            return None
        if name not in seen:
            seen.add(name)
            names.append(name)
    return names


def _check_structure(
    rep: report.Report,
    index: int,
    model: dict[str, Any],
    model_id: str,
) -> None:
    """B45：parameters 非空、name 不含 "=" 且唯一、成对参数数、forbid 与 base_values。"""
    rule = vocab.RULE_COMBO_STRUCTURE
    parameters = model.get("parameters")
    if isinstance(parameters, list) and len(parameters) == 0:
        rep.err(
            loader.FILE_MODEL,
            model_id,
            f"models[{index}].parameters",
            rule,
            "parameters 不能为空数组",
        )
    seen_names: set[str] = set()
    legal_count = 0
    if isinstance(parameters, list):
        for j, item in enumerate(parameters):
            if not isinstance(item, dict):
                continue
            name = item.get("name")
            if not isinstance(name, str):
                continue
            legal_count += 1
            if name.strip() == "":
                continue
            field = f"models[{index}].parameters[{j}].name"
            if vocab.COMBO_PAIR_SEP in name:
                rep.err(
                    loader.FILE_MODEL,
                    model_id,
                    field,
                    rule,
                    f'参数 {j} 的 name 不能含 "=" 且在模型内唯一：'
                    f'「{name}」含 "="',
                )
            if name in seen_names:
                rep.err(
                    loader.FILE_MODEL,
                    model_id,
                    field,
                    rule,
                    f'参数 {j} 的 name 不能含 "=" 且在模型内唯一：'
                    f"「{name}」与前面的参数重名",
                )
            else:
                seen_names.add(name)
    strength = model.get("strength")
    if (
        isinstance(parameters, list)
        and strength == vocab.STRENGTH_PAIR
        and legal_count < 2
    ):
        rep.err(
            loader.FILE_MODEL,
            model_id,
            f"models[{index}].strength",
            rule,
            "成对档要求参数数不少于 2",
        )
    param_names = _param_names(parameters)
    values_map = _param_values_map(parameters)
    constraints = model.get("constraints")
    if param_names is not None and isinstance(constraints, list):
        for j, constraint in enumerate(constraints):
            if not isinstance(constraint, dict):
                continue
            forbid = constraint.get("forbid")
            if not isinstance(forbid, dict):
                continue
            field = f"models[{index}].constraints[{j}].forbid"
            if len(forbid) == 0:
                rep.err(
                    loader.FILE_MODEL,
                    model_id,
                    field,
                    rule,
                    f"constraints[{j}].forbid 不能为空对象",
                )
                continue
            unknown_names: list[str] = []
            bad_values: list[str] = []
            for name, value in forbid.items():
                if name not in values_map:
                    unknown_names.append(str(name))
                    continue
                allowed = values_map[name]
                if allowed is None:
                    continue
                if not (isinstance(value, str) and value in allowed):
                    bad_values.append(f"{name}={_display(value)}")
            if unknown_names or bad_values:
                parts: list[str] = []
                if unknown_names:
                    parts.append("未知参数名：" + "、".join(unknown_names))
                if bad_values:
                    parts.append("非法取值：" + "、".join(bad_values))
                rep.err(
                    loader.FILE_MODEL,
                    model_id,
                    field,
                    rule,
                    f"constraints[{j}].forbid 的参数名/取值不在"
                    f" parameters 定义内：" + "；".join(parts),
                )
    base_values = model.get("base_values")
    if strength == vocab.STRENGTH_BASIC and base_values is None:
        rep.err(
            loader.FILE_MODEL,
            model_id,
            f"models[{index}].base_values",
            rule,
            "基本选择档必须提供 base_values",
        )
    if isinstance(base_values, dict) and param_names is not None:
        name_set = set(param_names)
        missing = [name for name in param_names if name not in base_values]
        extra = [key for key in base_values if key not in name_set]
        if missing or extra:
            parts = []
            if missing:
                parts.append("缺少 " + "、".join(missing))
            if extra:
                parts.append("多出 " + "、".join(extra))
            rep.err(
                loader.FILE_MODEL,
                model_id,
                f"models[{index}].base_values",
                rule,
                "base_values 的键集必须等于全部参数名集："
                + "；".join(parts),
            )
        for name in param_names:
            if name not in base_values:
                continue
            allowed = values_map.get(name)
            if allowed is None:
                continue
            value = base_values[name]
            if not (isinstance(value, str) and value in allowed):
                rep.err(
                    loader.FILE_MODEL,
                    model_id,
                    f"models[{index}].base_values.{name}",
                    rule,
                    f"base_values.{name} 的取值「{_display(value)}」"
                    "不在该参数 values 内",
                )


def _usable_definitions(
    model: dict[str, Any],
) -> Optional[
    tuple[
        str,
        list[tuple[str, list[str]]],
        Optional[dict[str, str]],
    ]
]:
    """参数定义满足 B46/B47 前置时返回 (strength, params, base_map)，否则 None。"""
    strength = _shared.model_variant_of(model)
    if strength is None:
        return None
    parameters = model.get("parameters")
    if not isinstance(parameters, list) or len(parameters) == 0:
        return None
    params: list[tuple[str, list[str]]] = []
    seen: set[str] = set()
    for item in parameters:
        if not isinstance(item, dict):
            return None
        if not isinstance(item.get("id"), str):
            return None
        name = item.get("name")
        if not isinstance(name, str) or name.strip() == "":
            return None
        if vocab.COMBO_PAIR_SEP in name:
            return None
        if name in seen:
            return None
        seen.add(name)
        values = item.get("values")
        if not isinstance(values, list) or len(values) == 0:
            return None
        if not all(isinstance(value, str) for value in values):
            return None
        if len(set(values)) != len(values):
            return None
        params.append((name, list(values)))
    base_map: Optional[dict[str, str]] = None
    if strength == vocab.STRENGTH_BASIC:
        base_values = model.get("base_values")
        if not isinstance(base_values, dict):
            return None
        if set(base_values.keys()) != seen:
            return None
        base_map = {}
        for name, allowed in params:
            value = base_values.get(name)
            if not isinstance(value, str) or value not in allowed:
                return None
            base_map[name] = value
    if strength == vocab.STRENGTH_PAIR and len(params) < 2:
        return None
    return strength, params, base_map


def _build_expected(
    strength: str,
    params: list[tuple[str, list[str]]],
    base_map: Optional[dict[str, str]],
) -> list[tuple[tuple[str, str], ...]]:
    """按档位构造期望组合键 E 的规范键列表（声明顺序去重保序）。"""
    order: list[tuple[tuple[str, str], ...]] = []
    seen: set[tuple[tuple[str, str], ...]] = set()

    def add(key: tuple[tuple[str, str], ...]) -> None:
        if key not in seen:
            seen.add(key)
            order.append(key)

    names = [name for name, _values in params]
    if strength == vocab.STRENGTH_FULL:
        value_lists = [values for _name, values in params]
        for combo in product(*value_lists):
            add(tuple(sorted(zip(names, combo))))
    elif strength == vocab.STRENGTH_PAIR:
        for (name_a, values_a), (name_b, values_b) in combinations(params, 2):
            for value_a in values_a:
                for value_b in values_b:
                    add(tuple(sorted(((name_a, value_a), (name_b, value_b)))))
    elif strength == vocab.STRENGTH_SINGLE:
        for name, values in params:
            for value in values:
                add(((name, value),))
    else:
        if base_map is None:
            return []
        add(tuple(sorted((name, base_map[name]) for name in names)))
        for name, values in params:
            for value in values:
                if value == base_map[name]:
                    continue
                add(
                    tuple(
                        sorted(
                            (
                                other,
                                value if other == name else base_map[other],
                            )
                            for other in names
                        )
                    )
                )
    return order


def _usable_forbids(
    model: dict[str, Any],
    values_by_name: dict[str, set[str]],
) -> list[tuple[int, frozenset[tuple[str, str]]]]:
    """结构可用的 forbid 约束 (索引, 键值对集合)；不合法跳过（B45 已报）。"""
    constraints = model.get("constraints")
    if not isinstance(constraints, list):
        return []
    result: list[tuple[int, frozenset[tuple[str, str]]]] = []
    for j, constraint in enumerate(constraints):
        if not isinstance(constraint, dict):
            continue
        forbid = constraint.get("forbid")
        if not isinstance(forbid, dict) or len(forbid) == 0:
            continue
        pairs: list[tuple[str, str]] = []
        usable = True
        for name, value in forbid.items():
            if name not in values_by_name:
                usable = False
                break
            if not isinstance(value, str) or value not in values_by_name[name]:
                usable = False
                break
            pairs.append((name, value))
        if usable:
            result.append((j, frozenset(pairs)))
    return result


def _check_shape(
    rep: report.Report,
    strength: str,
    pairs: list[tuple[str, str]],
    param_names: list[str],
    base_map: Optional[dict[str, str]],
    tcov_id: str,
    field: str,
) -> bool:
    """B46 档位形状检查；合法返回 True，不合法报错并返回 False。"""
    rule = vocab.RULE_COMBO_SHAPE
    shown = "、".join(f"{name}={value}" for name, value in pairs)
    names = {name for name, _value in pairs}
    if strength == vocab.STRENGTH_SINGLE:
        if len(pairs) != 1:
            rep.err(
                loader.FILE_CASE,
                tcov_id,
                field,
                rule,
                f"{strength}档的 element_ids 形状不符合：必须恰写 1 个"
                f"「参数名=值」，实际 {len(pairs)} 个（{shown}）",
            )
            return False
        return True
    if strength == vocab.STRENGTH_PAIR:
        if len(pairs) != 2 or len(names) != 2:
            rep.err(
                loader.FILE_CASE,
                tcov_id,
                field,
                rule,
                f"{strength}档的 element_ids 形状不符合：必须恰写 2 个"
                f"不同参数的「参数名=值」，实际 {len(pairs)} 个（{shown}）",
            )
            return False
        return True
    if strength == vocab.STRENGTH_FULL:
        if names != set(param_names):
            rep.err(
                loader.FILE_CASE,
                tcov_id,
                field,
                rule,
                f"{strength}档的 element_ids 形状不符合：必须覆盖全部参数"
                f" {'、'.join(param_names)}，实际（{shown}）",
            )
            return False
        return True
    if names != set(param_names):
        rep.err(
            loader.FILE_CASE,
            tcov_id,
            field,
            rule,
            f"{strength}档的 element_ids 形状不符合：必须覆盖全部参数"
            f" {'、'.join(param_names)}，实际（{shown}）",
        )
        return False
    changed = [
        name
        for name, value in pairs
        if base_map is not None and value != base_map[name]
    ]
    if len(changed) > 1:
        rep.err(
            loader.FILE_CASE,
            tcov_id,
            field,
            rule,
            f"{strength}档的 element_ids 形状不符合：至多 1 个参数取非基准值，"
            f"实际 {len(changed)} 个（{'、'.join(changed)}）",
        )
        return False
    return True


def _report_model_level(
    rep: report.Report,
    model_id: str,
    expected_order: list[tuple[tuple[str, str], ...]],
    actual: dict[Any, list[str]],
    extra: dict[Any, list[str]],
) -> None:
    """模型级覆盖集合比较：重复、缺少、多余；定位 FILE_CASE / 模型 id / coverage_items。"""
    rule = vocab.RULE_COMBO_COVERAGE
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
        rep.err(
            loader.FILE_CASE,
            model_id,
            "coverage_items",
            rule,
            f"模型 {model_id} 的覆盖项缺少："
            + "、".join(_display_key(key) for key in missing),
        )
    if extra:
        entries = [
            f"{_display_key(key)}（{'、'.join(tcov_ids)}）"
            for key, tcov_ids in extra.items()
        ]
        rep.err(
            loader.FILE_CASE,
            model_id,
            "coverage_items",
            rule,
            f"模型 {model_id} 出现期望集合外的覆盖项：{'、'.join(entries)}",
        )


def _check_coverage(
    docs: loader.Docs,
    rep: report.Report,
    model: dict[str, Any],
    model_id: str,
) -> None:
    """B46 TCOV 形状、B47 期望键集/禁配与覆盖率行。"""
    definitions = _usable_definitions(model)
    if definitions is None:
        return
    strength, params, base_map = definitions
    values_by_name = {name: set(values) for name, values in params}
    param_names = [name for name, _values in params]
    expected_order = _build_expected(strength, params, base_map)
    expected_set = set(expected_order)
    forbid_sets = _usable_forbids(model, values_by_name)
    rows = _shared.tcov_rows_for_model(docs, model_id)
    actual: dict[Any, list[str]] = {}
    extra: dict[Any, list[str]] = {}
    valid_rows: list[tuple[int, dict[str, Any], str, Any]] = []
    for row_index, tcov, elements in rows:
        if not _elements_usable(tcov, model_id):
            continue
        tcov_id = _item_id(tcov)
        field = f"coverage_items[{row_index}].trace_refs"
        pairs: list[tuple[str, str]] = []
        seen_params: set[str] = set()
        reported_dups: set[str] = set()
        broken = False
        for element in elements:
            name, sep, value = element.partition(vocab.COMBO_PAIR_SEP)
            if sep == "":
                rep.err(
                    loader.FILE_CASE,
                    tcov_id,
                    field,
                    vocab.RULE_COMBO_SHAPE,
                    f"组合 element_ids 元素「{element}」不是合法的「参数名=值」"
                    "（缺少 =）",
                )
                broken = True
                continue
            if name not in values_by_name:
                rep.err(
                    loader.FILE_CASE,
                    tcov_id,
                    field,
                    vocab.RULE_COMBO_SHAPE,
                    f"组合 element_ids 元素「{element}」不是合法的「参数名=值」"
                    f"（未知参数名「{name}」）",
                )
                broken = True
                continue
            if value not in values_by_name[name]:
                rep.err(
                    loader.FILE_CASE,
                    tcov_id,
                    field,
                    vocab.RULE_COMBO_SHAPE,
                    f"组合 element_ids 元素「{element}」不是合法的「参数名=值」"
                    f"（参数「{name}」没有取值「{value}」）",
                )
                broken = True
                continue
            if name in seen_params:
                if name not in reported_dups:
                    reported_dups.add(name)
                    rep.err(
                        loader.FILE_CASE,
                        tcov_id,
                        field,
                        vocab.RULE_COMBO_SHAPE,
                        f"同一 TCOV 内参数名「{name}」重复",
                    )
                broken = True
                continue
            seen_params.add(name)
            pairs.append((name, value))
        if broken:
            continue
        if not _check_shape(
            rep,
            strength,
            pairs,
            param_names,
            base_map,
            tcov_id,
            field,
        ):
            continue
        key = tuple(sorted(pairs))
        valid_rows.append((row_index, tcov, tcov_id, key))
        bucket = actual if key in expected_set else extra
        bucket.setdefault(key, []).append(tcov_id)
    _report_model_level(rep, model_id, expected_order, actual, extra)
    for row_index, tcov, tcov_id, key in valid_rows:
        if tcov.get("infeasible_reason") != "":
            continue
        key_pairs = set(key)
        hits = [
            j for j, forbid_pairs in forbid_sets if forbid_pairs <= key_pairs
        ]
        if hits:
            listed = "、".join(f"constraints[{j}]" for j in hits)
            rep.err(
                loader.FILE_CASE,
                tcov_id,
                f"coverage_items[{row_index}].infeasible_reason",
                vocab.RULE_COMBO_COVERAGE,
                f"组合键 {_display_key(key)} 命中禁配约束 {listed}"
                " 但未标为不可行",
            )
    total = len(expected_order) - _shared.infeasible_count(rows)
    covered = _shared.coverage_count(rows, _shared.first_coverage_rows(docs))
    _shared.add_coverage(rep, model_id, _COMBO_FORM, "", total, covered)


def run(docs: loader.Docs, rep: report.Report) -> None:
    """按模型声明顺序执行 B45–B47 组合检查。"""
    for index, model in _model_objects(docs):
        model_id = _item_id(model)
        _check_structure(rep, index, model, model_id)
        _check_coverage(docs, rep, model, model_id)
