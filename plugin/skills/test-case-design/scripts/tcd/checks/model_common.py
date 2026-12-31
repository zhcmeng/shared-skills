"""模型公共检查（B30–B34）：模型内部元素 id、枚举数组、trace_refs 存在性与形态、引用数组重复。"""

import re
from typing import Any

from .. import loader, report, vocab
from . import _shared

_BUILTIN_TM_RE = re.compile(
    r"^" + re.escape(vocab.PREFIX_TM) + r"\d+$"
)


def _model_objects(docs: loader.Docs) -> list[tuple[int, dict[str, Any]]]:
    """按声明顺序返回 models 中的对象模型及其下标；非列表跳过。"""
    raw = docs.raw(loader.FILE_MODEL)
    if not isinstance(raw, dict):
        return []
    models = raw.get("models")
    if not isinstance(models, list):
        return []
    return [
        (index, model)
        for index, model in enumerate(models)
        if isinstance(model, dict)
    ]


def _model_index(
    models: list[tuple[int, dict[str, Any]]],
) -> dict[str, dict[str, Any]]:
    """按字符串 id 建模型索引；重复 id 取首次出现。"""
    index: dict[str, dict[str, Any]] = {}
    for _i, model in models:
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


def _object_items(value: Any) -> list[tuple[int, dict[str, Any]]]:
    """列出数组中的对象项 (原下标, 项)；非列表返回空。"""
    if not isinstance(value, list):
        return []
    return [
        (index, item)
        for index, item in enumerate(value)
        if isinstance(item, dict)
    ]


def _list_field(docs: loader.Docs, file_name: str, key: str) -> list[Any]:
    """取文件顶层对象中的数组；非对象或非列表返回空列表。"""
    raw = docs.raw(file_name)
    if not isinstance(raw, dict):
        return []
    items = raw.get(key)
    if not isinstance(items, list):
        return []
    return items


def _id_entries(
    value: Any, base_path: str
) -> list[tuple[str, dict[str, Any]]]:
    """把对象数组展开为 (path.id, 对象项) 列表，保持声明顺序。"""
    return [
        (f"{base_path}[{index}].id", item)
        for index, item in _object_items(value)
    ]


def _report_duplicate_ids(
    rep: report.Report,
    entry_id: str,
    entries: list[tuple[str, dict[str, Any]]],
) -> None:
    """B30：一个数组内字符串 id 重复，每个重复 id 报一次并定位第二次出现处。"""
    seen: set[str] = set()
    reported: set[str] = set()
    for path, item in entries:
        item_id = item.get("id")
        if not isinstance(item_id, str):
            continue
        if item_id in seen:
            if item_id not in reported:
                reported.add(item_id)
                rep.err(
                    loader.FILE_MODEL,
                    entry_id,
                    path,
                    vocab.RULE_MODEL_ELEMENT_ID,
                    f"{path}：id「{item_id}」在模型内重复",
                )
        else:
            seen.add(item_id)


def _report_tree_duplicate_ids(
    rep: report.Report, index: int, model: dict[str, Any]
) -> None:
    """B30：分类树递归全树查重，重复定位 models[i].tree。"""
    tree = model.get("tree")
    if not isinstance(tree, dict):
        return
    entry_id = _item_id(model)
    path = f"models[{index}].tree"
    seen: set[str] = set()
    reported: set[str] = set()
    stack: list[Any] = [tree]
    while stack:
        node = stack.pop()
        if not isinstance(node, dict):
            continue
        node_id = node.get("id")
        if isinstance(node_id, str):
            if node_id in seen:
                if node_id not in reported:
                    reported.add(node_id)
                    rep.err(
                        loader.FILE_MODEL,
                        entry_id,
                        path,
                        vocab.RULE_MODEL_ELEMENT_ID,
                        f"{path}：id「{node_id}」在模型内重复",
                    )
            else:
                seen.add(node_id)
        children = node.get("children")
        if isinstance(children, list):
            for child in reversed(children):
                stack.append(child)


def _check_model_ids(
    rep: report.Report, models: list[tuple[int, dict[str, Any]]]
) -> None:
    """B30：按 model_form 查启用数组的字符串 id 唯一。"""
    for index, model in models:
        form = model.get("model_form")
        entry_id = _item_id(model)
        base = f"models[{index}]"
        if form == "状态转移":
            _report_duplicate_ids(
                rep,
                entry_id,
                _id_entries(model.get("transitions"), f"{base}.transitions"),
            )
        elif form == "判定表":
            entries = _id_entries(
                model.get("condition_stubs"), f"{base}.condition_stubs"
            )
            entries += _id_entries(
                model.get("action_stubs"), f"{base}.action_stubs"
            )
            _report_duplicate_ids(rep, entry_id, entries)
            _report_duplicate_ids(
                rep,
                entry_id,
                _id_entries(model.get("rules"), f"{base}.rules"),
            )
        elif form == "分类树":
            _report_tree_duplicate_ids(rep, index, model)
        elif form == "等价类":
            _report_duplicate_ids(
                rep,
                entry_id,
                _id_entries(model.get("classes"), f"{base}.classes"),
            )
        elif form == "边界值":
            _report_duplicate_ids(
                rep,
                entry_id,
                _id_entries(model.get("classes"), f"{base}.classes"),
            )
            _report_duplicate_ids(
                rep,
                entry_id,
                _id_entries(model.get("boundaries"), f"{base}.boundaries"),
            )
        elif form == "组合":
            _report_duplicate_ids(
                rep,
                entry_id,
                _id_entries(model.get("parameters"), f"{base}.parameters"),
            )
            _report_duplicate_ids(
                rep,
                entry_id,
                _id_entries(model.get("constraints"), f"{base}.constraints"),
            )
        elif form == "场景":
            _report_duplicate_ids(
                rep,
                entry_id,
                _id_entries(model.get("actors"), f"{base}.actors"),
            )
            _report_duplicate_ids(
                rep,
                entry_id,
                _id_entries(model.get("steps"), f"{base}.steps"),
            )
            _report_duplicate_ids(
                rep,
                entry_id,
                _id_entries(model.get("scenarios"), f"{base}.scenarios"),
            )


def _report_array_unique(
    rep: report.Report, entry_id: str, path: str, value: Any
) -> None:
    """B31：枚举数组非空且字符串元素不重复。"""
    if not isinstance(value, list):
        return
    if len(value) == 0:
        rep.err(
            loader.FILE_MODEL,
            entry_id,
            path,
            vocab.RULE_MODEL_ARRAY_UNIQUE,
            f"{path}：数组不能为空",
        )
        return
    seen: set[str] = set()
    reported: set[str] = set()
    for item in value:
        if not isinstance(item, str):
            continue
        if item in seen:
            if item not in reported:
                reported.add(item)
                rep.err(
                    loader.FILE_MODEL,
                    entry_id,
                    path,
                    vocab.RULE_MODEL_ARRAY_UNIQUE,
                    f"{path}：数组内有重复值：{item}",
                )
        else:
            seen.add(item)


def _check_model_arrays(
    rep: report.Report, models: list[tuple[int, dict[str, Any]]]
) -> None:
    """B31：按 model_form 查枚举数组非空不重复。"""
    for index, model in models:
        form = model.get("model_form")
        entry_id = _item_id(model)
        base = f"models[{index}]"
        if form == "状态转移":
            _report_array_unique(
                rep, entry_id, f"{base}.states", model.get("states")
            )
            _report_array_unique(
                rep, entry_id, f"{base}.events", model.get("events")
            )
        elif form == "判定表":
            for j, stub in _object_items(model.get("condition_stubs")):
                _report_array_unique(
                    rep,
                    entry_id,
                    f"{base}.condition_stubs[{j}].values",
                    stub.get("values"),
                )
        elif form == "组合":
            for j, param in _object_items(model.get("parameters")):
                _report_array_unique(
                    rep,
                    entry_id,
                    f"{base}.parameters[{j}].values",
                    param.get("values"),
                )


def _builtin_tm_ref(tm_ref: str) -> bool:
    """tm_ref 是否为 TM- 加全数字的内置形制（缺失时由 B5 负责）。"""
    return _BUILTIN_TM_RE.fullmatch(tm_ref) is not None


def _check_trace_elements(
    docs: loader.Docs,
    model_index: dict[str, dict[str, Any]],
    rep: report.Report,
) -> None:
    """B32：trace_refs 与 element_ids 非空、tm_ref 存在、元素在模型池内。"""
    items = _list_field(docs, loader.FILE_CASE, "coverage_items")
    for i, tcov in enumerate(items):
        if not isinstance(tcov, dict):
            continue
        entry_id = _item_id(tcov)
        refs = tcov.get("trace_refs")
        if not isinstance(refs, list):
            continue
        if len(refs) == 0:
            rep.err(
                loader.FILE_CASE,
                entry_id,
                f"coverage_items[{i}].trace_refs",
                vocab.RULE_TRACE_ELEMENT,
                "trace_refs 不能为空",
            )
            continue
        for j, ref in enumerate(refs):
            if not isinstance(ref, dict):
                continue
            element_ids = ref.get("element_ids")
            if not isinstance(element_ids, list):
                continue
            base = f"coverage_items[{i}].trace_refs[{j}]"
            if len(element_ids) == 0:
                rep.err(
                    loader.FILE_CASE,
                    entry_id,
                    f"{base}.element_ids",
                    vocab.RULE_TRACE_ELEMENT,
                    "element_ids 不能为空",
                )
            tm_ref = ref.get("tm_ref")
            if not isinstance(tm_ref, str):
                continue
            model = model_index.get(tm_ref)
            if model is None:
                if not _builtin_tm_ref(tm_ref):
                    rep.err(
                        loader.FILE_CASE,
                        entry_id,
                        f"{base}.tm_ref",
                        vocab.RULE_TRACE_ELEMENT,
                        "tm_ref 指向的模型不存在",
                    )
                continue
            pool = _shared.element_pool(model)
            if pool is None:
                continue
            missing: list[str] = []
            missing_seen: set[str] = set()
            for element in element_ids:
                if not isinstance(element, str):
                    continue
                if element not in pool and element not in missing_seen:
                    missing_seen.add(element)
                    missing.append(element)
            if missing:
                listed = "".join(f"「{item}」" for item in missing)
                rep.err(
                    loader.FILE_CASE,
                    entry_id,
                    f"{base}.element_ids",
                    vocab.RULE_TRACE_ELEMENT,
                    f"element_ids 引用的元素{listed}在模型 {tm_ref} 中不存在",
                )


def _resolved_models(
    refs: list[Any], model_index: dict[str, dict[str, Any]]
) -> list[tuple[str, dict[str, Any]]]:
    """按 trace_refs 出现顺序取已存在模型，同一 tm_ref 只取一次。"""
    resolved: list[tuple[str, dict[str, Any]]] = []
    seen: set[str] = set()
    for ref in refs:
        if not isinstance(ref, dict):
            continue
        tm_ref = ref.get("tm_ref")
        if not isinstance(tm_ref, str) or tm_ref in seen:
            continue
        model = model_index.get(tm_ref)
        if model is None:
            continue
        seen.add(tm_ref)
        resolved.append((tm_ref, model))
    return resolved


def _check_trace_form(
    docs: loader.Docs,
    model_index: dict[str, dict[str, Any]],
    rep: report.Report,
) -> None:
    """B33：trace_refs 形态唯一、technique 与 variant 和指向模型一致。"""
    items = _list_field(docs, loader.FILE_CASE, "coverage_items")
    for i, tcov in enumerate(items):
        if not isinstance(tcov, dict):
            continue
        refs = tcov.get("trace_refs")
        if not isinstance(refs, list) or len(refs) == 0:
            continue
        entry_id = _item_id(tcov)
        resolved = _resolved_models(refs, model_index)
        if not resolved:
            continue
        forms: list[str] = []
        for _tm_ref, model in resolved:
            form = model.get("model_form")
            if (
                isinstance(form, str)
                and form in vocab.MODEL_FORMS
                and form not in forms
            ):
                forms.append(form)
        if not forms:
            continue
        if len(forms) > 1:
            rep.err(
                loader.FILE_CASE,
                entry_id,
                f"coverage_items[{i}].trace_refs",
                vocab.RULE_TRACE_FORM,
                f"trace_refs 不能跨不同 model_form（{'、'.join(forms)}）",
            )
            continue
        form = forms[0]
        technique = tcov.get("technique")
        if isinstance(technique, str) and technique in vocab.TECHNIQUES:
            expected_technique = vocab.TECHNIQUE_BY_FORM[form]
            if technique != expected_technique:
                rep.err(
                    loader.FILE_CASE,
                    entry_id,
                    f"coverage_items[{i}].technique",
                    vocab.RULE_TRACE_FORM,
                    f"technique 应为「{expected_technique}」，"
                    f"实际是「{technique}」",
                )
        variant = tcov.get("variant")
        if isinstance(variant, str):
            mismatches: list[str] = []
            for tm_ref, model in resolved:
                expected_variant = _shared.model_variant_of(model)
                if expected_variant is None:
                    continue
                if variant != expected_variant:
                    mismatches.append(
                        f"{tm_ref} 期望「{expected_variant}」，"
                        f"实际「{variant}」"
                    )
            if mismatches:
                rep.err(
                    loader.FILE_CASE,
                    entry_id,
                    f"coverage_items[{i}].variant",
                    vocab.RULE_TRACE_FORM,
                    "variant 与指向模型不一致：" + "；".join(mismatches),
                )


def _report_ref_duplicates(
    rep: report.Report,
    file_name: str,
    entry_id: str,
    path: str,
    value: Any,
) -> None:
    """B34：引用数组中重复的字符串值，每个重复值报一条。"""
    if not isinstance(value, list):
        return
    seen: set[str] = set()
    reported: set[str] = set()
    for item in value:
        if not isinstance(item, str):
            continue
        if item in seen:
            if item not in reported:
                reported.add(item)
                rep.err(
                    file_name,
                    entry_id,
                    path,
                    vocab.RULE_REF_DUP,
                    f"{path}：引用数组内有重复项「{item}」",
                )
        else:
            seen.add(item)


def _is_nswitch_ref(
    ref: dict[str, Any], model_index: dict[str, dict[str, Any]]
) -> bool:
    """trace_refs 项是否指向状态转移 N-switch 模型（B34 豁免条件）。"""
    tm_ref = ref.get("tm_ref")
    if not isinstance(tm_ref, str):
        return False
    model = model_index.get(tm_ref)
    if model is None or model.get("model_form") != "状态转移":
        return False
    variant = _shared.model_variant_of(model)
    return (
        isinstance(variant, str)
        and vocab.N_SWITCH_RE.fullmatch(variant) is not None
    )


def _check_ref_duplicates(
    docs: loader.Docs,
    models: list[tuple[int, dict[str, Any]]],
    model_index: dict[str, dict[str, Any]],
    rep: report.Report,
) -> None:
    """B34：按设计固定数组顺序查引用数组内部重复。"""
    for i, case in enumerate(_list_field(docs, loader.FILE_CASE, "cases")):
        if not isinstance(case, dict):
            continue
        entry_id = _item_id(case)
        for field in ("data_refs", "env_refs", "pre_tc_refs"):
            _report_ref_duplicates(
                rep,
                loader.FILE_CASE,
                entry_id,
                f"cases[{i}].{field}",
                case.get(field),
            )
    for i, procedure in enumerate(
        _list_field(docs, loader.FILE_PROC, "procedures")
    ):
        if not isinstance(procedure, dict):
            continue
        entry_id = _item_id(procedure)
        for field in (
            "ordered_tc_refs",
            "pre_tp_refs",
            "env_refs",
            "data_refs",
        ):
            _report_ref_duplicates(
                rep,
                loader.FILE_PROC,
                entry_id,
                f"procedures[{i}].{field}",
                procedure.get(field),
            )
    for i, row in enumerate(
        _list_field(docs, loader.FILE_CASE, "coverage_map")
    ):
        if not isinstance(row, dict):
            continue
        _report_ref_duplicates(
            rep,
            loader.FILE_CASE,
            "",
            f"coverage_map[{i}].tc_refs",
            row.get("tc_refs"),
        )
    for i, row in enumerate(
        _list_field(docs, loader.FILE_MODEL, "model_trace")
    ):
        if not isinstance(row, dict):
            continue
        _report_ref_duplicates(
            rep,
            loader.FILE_MODEL,
            "",
            f"model_trace[{i}].tm_refs",
            row.get("tm_refs"),
        )
    for i, model in models:
        if model.get("model_form") != "场景":
            continue
        entry_id = _item_id(model)
        for j, scenario in _object_items(model.get("scenarios")):
            _report_ref_duplicates(
                rep,
                loader.FILE_MODEL,
                entry_id,
                f"models[{i}].scenarios[{j}].step_ids",
                scenario.get("step_ids"),
            )
    for i, tcov in enumerate(
        _list_field(docs, loader.FILE_CASE, "coverage_items")
    ):
        if not isinstance(tcov, dict):
            continue
        refs = tcov.get("trace_refs")
        if not isinstance(refs, list):
            continue
        entry_id = _item_id(tcov)
        for j, ref in enumerate(refs):
            if not isinstance(ref, dict):
                continue
            if _is_nswitch_ref(ref, model_index):
                continue
            _report_ref_duplicates(
                rep,
                loader.FILE_CASE,
                entry_id,
                f"coverage_items[{i}].trace_refs[{j}].element_ids",
                ref.get("element_ids"),
            )


def run(docs: loader.Docs, rep: report.Report) -> None:
    """按设计顺序执行 B30→B31→B32→B33→B34。"""
    models = _model_objects(docs)
    model_index = _model_index(models)
    _check_model_ids(rep, models)
    _check_model_arrays(rep, models)
    _check_trace_elements(docs, model_index, rep)
    _check_trace_form(docs, model_index, rep)
    _check_ref_duplicates(docs, models, model_index, rep)
