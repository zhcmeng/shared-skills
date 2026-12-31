"""边界值模型检查（B48–B49）：结构、target_value 与点值全集覆盖/T 统计。"""

from decimal import Decimal, InvalidOperation
from typing import Any, Optional

from .. import loader, report, vocab
from . import _shared

_BOUNDARY_FORM = "边界值"


def _models_list(docs: loader.Docs) -> list[Any]:
    """取 Test Model Specification.json 的 models 数组；非列表返回空。"""
    raw = docs.raw(loader.FILE_MODEL)
    if not isinstance(raw, dict):
        return []
    models = raw.get("models")
    if not isinstance(models, list):
        return []
    return models


def _model_objects(docs: loader.Docs) -> list[tuple[int, dict[str, Any]]]:
    """按声明顺序返回 models 中的边界值对象模型及其下标；非列表跳过。"""
    return [
        (index, model)
        for index, model in enumerate(_models_list(docs))
        if isinstance(model, dict) and model.get("model_form") == _BOUNDARY_FORM
    ]


def _model_index(docs: loader.Docs) -> dict[str, dict[str, Any]]:
    """按字符串 id 建全部模型索引；重复 id 取首次出现。"""
    index: dict[str, dict[str, Any]] = {}
    for model in _models_list(docs):
        if not isinstance(model, dict):
            continue
        model_id = model.get("id")
        if isinstance(model_id, str) and model_id not in index:
            index[model_id] = model
    return index


def _item_id(item: Any) -> str:
    """取对象条目的字符串 id；不可用时返回空串。"""
    if isinstance(item, dict):
        item_id = item.get("id")
        if isinstance(item_id, str):
            return item_id
    return ""


def _as_decimal(value: Any) -> Optional[Decimal]:
    """JSON 数字（非布尔）按 Decimal(str(x)) 转十进制；其它类型或非有限值返回 None。"""
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        return None
    try:
        number = Decimal(str(value))
    except (InvalidOperation, ValueError):
        return None
    if not number.is_finite():
        return None
    return number


def _point_text(number: Decimal) -> str:
    """点值显示：普通十进制，去掉多余尾零，整数不写 .0。"""
    if number == 0:
        return "0"
    text = format(number, "f")
    if "." in text:
        text = text.rstrip("0").rstrip(".")
    return text


def _check_structure(
    rep: report.Report,
    index: int,
    model: dict[str, Any],
    model_id: str,
) -> None:
    """B48：classes 的 min/max/step 与 boundaries 的引用、端点等式、重复与未引用类。"""
    rule = vocab.RULE_BOUNDARY_STRUCTURE
    classes = model.get("classes")
    boundaries = model.get("boundaries")
    class_by_id: dict[str, tuple[int, dict[str, Any]]] = {}
    class_ids: list[str] = []
    if isinstance(classes, list):
        for j, item in enumerate(classes):
            if not isinstance(item, dict):
                continue
            base = f"models[{index}].classes[{j}]"
            min_d = _as_decimal(item.get("min"))
            max_d = _as_decimal(item.get("max"))
            step_d = _as_decimal(item.get("step"))
            if min_d is not None and max_d is not None and min_d > max_d:
                rep.err(
                    loader.FILE_MODEL,
                    model_id,
                    f"{base}.min",
                    rule,
                    f"classes[{j}].min 不能大于 max",
                )
            if step_d is not None and step_d <= 0:
                rep.err(
                    loader.FILE_MODEL,
                    model_id,
                    f"{base}.step",
                    rule,
                    f"classes[{j}].step 必须大于 0",
                )
            cid = item.get("id")
            if isinstance(cid, str) and cid not in class_by_id:
                class_by_id[cid] = (j, item)
                class_ids.append(cid)
    referenced: set[str] = set()
    seen_pairs: set[tuple[str, str]] = set()
    if isinstance(boundaries, list):
        for j, item in enumerate(boundaries):
            if not isinstance(item, dict):
                continue
            base = f"models[{index}].boundaries[{j}]"
            cid = item.get("class_id")
            side = item.get("side")
            if isinstance(cid, str):
                if cid not in class_by_id:
                    rep.err(
                        loader.FILE_MODEL,
                        model_id,
                        f"{base}.class_id",
                        rule,
                        f"boundaries[{j}].class_id「{cid}」不在 classes 内",
                    )
                else:
                    referenced.add(cid)
            if (
                isinstance(cid, str)
                and cid in class_by_id
                and isinstance(side, str)
                and side in vocab.BOUNDARY_SIDES
            ):
                value_d = _as_decimal(item.get("value"))
                cls_obj = class_by_id[cid][1]
                endpoint_key = "min" if side == "lower" else "max"
                endpoint_d = _as_decimal(cls_obj.get(endpoint_key))
                if (
                    value_d is not None
                    and endpoint_d is not None
                    and value_d != endpoint_d
                ):
                    rep.err(
                        loader.FILE_MODEL,
                        model_id,
                        f"{base}.value",
                        rule,
                        f"side={side} 时 value 必须等于对应类端点 "
                        f"{_point_text(endpoint_d)}",
                    )
            if isinstance(cid, str) and isinstance(side, str):
                pair = (cid, side)
                if pair in seen_pairs:
                    rep.err(
                        loader.FILE_MODEL,
                        model_id,
                        base,
                        rule,
                        f"class_id「{cid}」与 side「{side}」的边界重复",
                    )
                else:
                    seen_pairs.add(pair)
    if isinstance(boundaries, list) and all(
        isinstance(item, dict) for item in boundaries
    ):
        unreferenced = [cid for cid in class_ids if cid not in referenced]
        if unreferenced:
            rep.err(
                loader.FILE_MODEL,
                model_id,
                f"models[{index}].boundaries",
                rule,
                "classes 中的类没有任何 boundaries 引用："
                + "、".join(unreferenced),
            )


def _check_global_target(
    docs: loader.Docs,
    rep: report.Report,
    model_index: dict[str, dict[str, Any]],
) -> dict[int, Decimal]:
    """B49 全局检查：target_value 存在条件与边界 TCOV 形状；返回可参与键比较的 TCOV 行。"""
    raw = docs.raw(loader.FILE_CASE)
    if not isinstance(raw, dict):
        return {}
    items = raw.get("coverage_items")
    if not isinstance(items, list):
        return {}
    rule = vocab.RULE_BOUNDARY_COVERAGE
    candidates: dict[int, Decimal] = {}
    for i, tcov in enumerate(items):
        if not isinstance(tcov, dict):
            continue
        tcov_id = _item_id(tcov)
        refs = tcov.get("trace_refs")
        forms: set[str] = set()
        if isinstance(refs, list):
            for ref in refs:
                if not isinstance(ref, dict):
                    continue
                tm_ref = ref.get("tm_ref")
                if not isinstance(tm_ref, str):
                    continue
                target_model = model_index.get(tm_ref)
                if target_model is None:
                    continue
                form = target_model.get("model_form")
                if isinstance(form, str) and form in vocab.MODEL_FORMS:
                    forms.add(form)
        base = f"coverage_items[{i}]"
        if forms == {_BOUNDARY_FORM}:
            if "target_value" not in tcov:
                rep.err(
                    loader.FILE_CASE,
                    tcov_id,
                    f"{base}.target_value",
                    rule,
                    "边界值 TCOV 必须写 target_value",
                )
            if not isinstance(refs, list) or len(refs) != 1:
                rep.err(
                    loader.FILE_CASE,
                    tcov_id,
                    f"{base}.trace_refs",
                    rule,
                    "边界值 TCOV 的 trace_refs 必须恰指 1 个边界值模型",
                )
                continue
            target = _as_decimal(tcov.get("target_value"))
            if target is not None:
                candidates[i] = target
        elif forms and _BOUNDARY_FORM not in forms:
            if "target_value" in tcov:
                rep.err(
                    loader.FILE_CASE,
                    tcov_id,
                    f"{base}.target_value",
                    rule,
                    "只有边界值 TCOV 可以写 target_value",
                )
    return candidates


def _usable_structure(
    model: dict[str, Any],
) -> Optional[tuple[dict[str, dict[str, Any]], list[tuple[str, str, str]]]]:
    """判断 B49「结构与档位可用」；可用时返回 (class_info, boundary_entries)。"""
    classes = model.get("classes")
    boundaries = model.get("boundaries")
    if not (
        isinstance(classes, list) and all(isinstance(c, dict) for c in classes)
    ):
        return None
    if not (
        isinstance(boundaries, list)
        and all(isinstance(b, dict) for b in boundaries)
    ):
        return None
    class_info: dict[str, dict[str, Any]] = {}
    for item in classes:
        cid = item.get("id")
        if not isinstance(cid, str) or cid in class_info:
            return None
        min_d = _as_decimal(item.get("min"))
        max_d = _as_decimal(item.get("max"))
        step_d = _as_decimal(item.get("step"))
        if min_d is None or max_d is None or step_d is None:
            return None
        if min_d > max_d or step_d <= 0:
            return None
        param = item.get("param")
        if not isinstance(param, str) or param.strip() == "":
            return None
        class_info[cid] = {
            "min": min_d,
            "max": max_d,
            "step": step_d,
            "param": param,
        }
    boundary_entries: list[tuple[str, str, str]] = []
    seen_pairs: set[tuple[str, str]] = set()
    referenced: set[str] = set()
    for item in boundaries:
        bid = item.get("id")
        cid = item.get("class_id")
        side = item.get("side")
        if not isinstance(bid, str):
            return None
        if not isinstance(cid, str) or cid not in class_info:
            return None
        if not (isinstance(side, str) and side in vocab.BOUNDARY_SIDES):
            return None
        value_d = _as_decimal(item.get("value"))
        if value_d is None:
            return None
        cls = class_info[cid]
        endpoint = cls["min"] if side == "lower" else cls["max"]
        if value_d != endpoint:
            return None
        pair = (cid, side)
        if pair in seen_pairs:
            return None
        seen_pairs.add(pair)
        referenced.add(cid)
        boundary_entries.append((bid, cid, side))
    if referenced != set(class_info):
        return None
    return class_info, boundary_entries


def _points_for(
    cls: dict[str, Any], side: str, method: str
) -> list[Decimal]:
    """按边界方向与边界方法生成该边界的点值（Decimal 精确加减）。"""
    if side == "lower":
        if method == vocab.BOUNDARY_BINARY:
            return [cls["min"], cls["min"] - cls["step"]]
        return [
            cls["min"] - cls["step"],
            cls["min"],
            cls["min"] + cls["step"],
        ]
    if method == vocab.BOUNDARY_BINARY:
        return [cls["max"], cls["max"] + cls["step"]]
    return [
        cls["max"] - cls["step"],
        cls["max"],
        cls["max"] + cls["step"],
    ]


def _key_text(key: tuple[str, Decimal]) -> str:
    """边界覆盖键显示为「参数名=点值」。"""
    param, point = key
    return f"{param}={_point_text(point)}"


def _compare_keys(
    rep: report.Report,
    model_id: str,
    expected_order: list[tuple[str, Decimal]],
    actual: dict[tuple[str, Decimal], list[str]],
    extra: dict[tuple[str, Decimal], list[str]],
) -> None:
    """模型级覆盖集合比较：重复、缺少、多余；定位 FILE_CASE / 模型 id / coverage_items。"""
    rule = vocab.RULE_BOUNDARY_COVERAGE
    for key, tcov_ids in actual.items():
        if len(tcov_ids) > 1:
            rep.err(
                loader.FILE_CASE,
                model_id,
                "coverage_items",
                rule,
                f"模型 {model_id} 的覆盖项重复：{_key_text(key)}"
                f"（{'、'.join(tcov_ids)}）",
            )
    missing = [key for key in expected_order if key not in actual]
    if missing:
        listed = "、".join(_key_text(key) for key in missing)
        rep.err(
            loader.FILE_CASE,
            model_id,
            "coverage_items",
            rule,
            f"模型 {model_id} 的覆盖项缺少：{listed}",
        )
    if extra:
        entries = [
            f"{_key_text(key)}（{'、'.join(tcov_ids)}）"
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
    candidates: dict[int, Decimal],
) -> None:
    """B49：点值全集 P、边界 TCOV 键双射、T/N 统计与覆盖率行。"""
    method = model.get("boundary_method")
    if not (isinstance(method, str) and method in vocab.BOUNDARY_METHODS):
        return
    usable = _usable_structure(model)
    if usable is None:
        return
    class_info, boundary_entries = usable
    boundary_points: dict[str, set[Decimal]] = {}
    boundary_param: dict[str, str] = {}
    expected_order: list[tuple[str, Decimal]] = []
    expected_set: set[tuple[str, Decimal]] = set()
    for bid, cid, side in boundary_entries:
        cls = class_info[cid]
        points = _points_for(cls, side, method)
        if bid not in boundary_points:
            boundary_points[bid] = set(points)
            boundary_param[bid] = cls["param"]
        for point in points:
            key = (cls["param"], point)
            if key not in expected_set:
                expected_set.add(key)
                expected_order.append(key)
    rows = _shared.tcov_rows_for_model(docs, model_id)
    actual: dict[tuple[str, Decimal], list[str]] = {}
    extra: dict[tuple[str, Decimal], list[str]] = {}
    for row_index, tcov, elements in rows:
        if row_index not in candidates:
            continue
        tcov_id = _item_id(tcov)
        refs = tcov.get("trace_refs")
        ref = refs[0] if isinstance(refs, list) and len(refs) == 1 else None
        element_ids = ref.get("element_ids") if isinstance(ref, dict) else None
        if not isinstance(element_ids, list):
            continue
        if any(not isinstance(item, str) for item in element_ids):
            continue
        if len(elements) != 1:
            rep.err(
                loader.FILE_CASE,
                tcov_id,
                f"coverage_items[{row_index}].trace_refs",
                vocab.RULE_BOUNDARY_COVERAGE,
                f"指向边界值模型 {model_id} 的 element_ids 长度必须为 1"
                "（写单个边界 id）",
            )
            continue
        bid = elements[0]
        if bid not in boundary_points:
            continue
        target = candidates[row_index]
        if target not in boundary_points[bid]:
            rep.err(
                loader.FILE_CASE,
                tcov_id,
                f"coverage_items[{row_index}].target_value",
                vocab.RULE_BOUNDARY_COVERAGE,
                f"target_value {_point_text(target)} 不属于边界 {bid} 生成的点值",
            )
            continue
        key = (boundary_param[bid], target)
        bucket = actual if key in expected_set else extra
        bucket.setdefault(key, []).append(tcov_id)
    _compare_keys(rep, model_id, expected_order, actual, extra)
    total = len(expected_set) - _shared.infeasible_count(rows)
    covered = _shared.coverage_count(rows, _shared.first_coverage_rows(docs))
    _shared.add_coverage(rep, model_id, _BOUNDARY_FORM, "", total, covered)


def run(docs: loader.Docs, rep: report.Report) -> None:
    """按设计顺序执行 B48→B49 全局 target_value→B49 边界覆盖。"""
    models = _model_objects(docs)
    for index, model in models:
        _check_structure(rep, index, model, _item_id(model))
    candidates = _check_global_target(docs, rep, _model_index(docs))
    for _index, model in models:
        _check_coverage(docs, rep, model, _item_id(model), candidates)
