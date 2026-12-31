"""等价类模型检查（B42）：classes 覆盖双射、trace_refs 唯一性与 T 统计。"""

from typing import Any, Optional

from .. import loader, report, vocab
from . import _shared

_EQUIV_FORM = "等价类"


def _model_objects(docs: loader.Docs) -> list[tuple[int, dict[str, Any]]]:
    """按声明顺序返回 models 中的等价类对象模型及其下标；非列表跳过。"""
    raw = docs.raw(loader.FILE_MODEL)
    if not isinstance(raw, dict):
        return []
    models = raw.get("models")
    if not isinstance(models, list):
        return []
    return [
        (index, model)
        for index, model in enumerate(models)
        if isinstance(model, dict) and model.get("model_form") == _EQUIV_FORM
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


def _build_expected(classes: Any) -> Optional[tuple[list[str], set[str]]]:
    """classes 可用时返回按声明顺序去重的类 id 列表与集合，否则 None。"""
    if not isinstance(classes, list):
        return None
    order: list[str] = []
    seen: set[str] = set()
    for item in classes:
        if not isinstance(item, dict):
            return None
        class_id = item.get("id")
        if not isinstance(class_id, str):
            return None
        if class_id not in seen:
            seen.add(class_id)
            order.append(class_id)
    return order, seen


def _check_coverage(
    docs: loader.Docs,
    rep: report.Report,
    model: dict[str, Any],
    model_id: str,
    shape_reported: set[int],
) -> None:
    """B42：trace_refs 唯一性、element_ids 长度、类键双射与覆盖率行。"""
    built = _build_expected(model.get("classes"))
    if built is None:
        return
    expected_order, expected_set = built
    rows = _shared.tcov_rows_for_model(docs, model_id)
    actual: dict[Any, list[str]] = {}
    extra: dict[Any, list[str]] = {}
    for row_index, tcov, elements in rows:
        tcov_id = _item_id(tcov)
        field = f"coverage_items[{row_index}].trace_refs"
        refs = tcov.get("trace_refs")
        if not isinstance(refs, list) or len(refs) != 1:
            if row_index not in shape_reported:
                shape_reported.add(row_index)
                rep.err(
                    loader.FILE_CASE,
                    tcov_id,
                    field,
                    vocab.RULE_EQUIV_COVERAGE,
                    "等价类 TCOV 的 trace_refs 必须恰指 1 个模型",
                )
            continue
        if not _elements_usable(tcov, model_id):
            continue
        if len(elements) != 1:
            rep.err(
                loader.FILE_CASE,
                tcov_id,
                field,
                vocab.RULE_EQUIV_COVERAGE,
                f"指向等价类模型 {model_id} 的 element_ids 长度必须为 1"
                "（写单个 classes[].id）",
            )
            continue
        key = elements[0]
        bucket = actual if key in expected_set else extra
        bucket.setdefault(key, []).append(tcov_id)
    rule = vocab.RULE_EQUIV_COVERAGE
    for key, tcov_ids in actual.items():
        if len(tcov_ids) > 1:
            rep.err(
                loader.FILE_CASE,
                model_id,
                "coverage_items",
                rule,
                f"模型 {model_id} 的覆盖项重复：{key}（{'、'.join(tcov_ids)}）",
            )
    missing = [key for key in expected_order if key not in actual]
    if missing:
        rep.err(
            loader.FILE_CASE,
            model_id,
            "coverage_items",
            rule,
            f"模型 {model_id} 的覆盖项缺少：{'、'.join(missing)}",
        )
    if extra:
        entries = [
            f"{key}（{'、'.join(tcov_ids)}）"
            for key, tcov_ids in extra.items()
        ]
        rep.err(
            loader.FILE_CASE,
            model_id,
            "coverage_items",
            rule,
            f"模型 {model_id} 出现期望集合外的覆盖项：{'、'.join(entries)}",
        )
    total = len(expected_set) - _shared.infeasible_count(rows)
    covered = _shared.coverage_count(rows, _shared.first_coverage_rows(docs))
    _shared.add_coverage(rep, model_id, _EQUIV_FORM, "", total, covered)


def run(docs: loader.Docs, rep: report.Report) -> None:
    """按模型声明顺序执行 B42 等价类检查。"""
    shape_reported: set[int] = set()
    for _index, model in _model_objects(docs):
        _check_coverage(docs, rep, model, _item_id(model), shape_reported)
