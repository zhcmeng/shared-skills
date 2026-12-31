"""场景模型检查（B43–B44）：步骤/角色引用、场景覆盖双射与 T 统计。"""

from typing import Any, Optional

from .. import loader, report, vocab
from . import _shared

_SCENARIO_FORM = "场景"


def _model_objects(docs: loader.Docs) -> list[tuple[int, dict[str, Any]]]:
    """按声明顺序返回 models 中的场景对象模型及其下标；非列表跳过。"""
    raw = docs.raw(loader.FILE_MODEL)
    if not isinstance(raw, dict):
        return []
    models = raw.get("models")
    if not isinstance(models, list):
        return []
    return [
        (index, model)
        for index, model in enumerate(models)
        if isinstance(model, dict) and model.get("model_form") == _SCENARIO_FORM
    ]


def _item_id(item: Any) -> str:
    """取对象条目的字符串 id；不可用时返回空串。"""
    if isinstance(item, dict):
        item_id = item.get("id")
        if isinstance(item_id, str):
            return item_id
    return ""


def _all_string_ids(items: list[Any]) -> Optional[set[str]]:
    """对象数组且每项 id 为字符串时返回 id 集合，否则 None。"""
    ids: set[str] = set()
    for item in items:
        if not isinstance(item, dict):
            return None
        item_id = item.get("id")
        if not isinstance(item_id, str):
            return None
        ids.add(item_id)
    return ids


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


def _check_refs(
    rep: report.Report,
    index: int,
    model: dict[str, Any],
    model_id: str,
) -> None:
    """B43：steps[].actor 与 scenarios[].step_ids 的存在性检查。"""
    rule = vocab.RULE_SCENARIO_REFS
    actors = model.get("actors")
    actor_ids: Optional[set[str]] = (
        _all_string_ids(actors) if isinstance(actors, list) else None
    )
    steps = model.get("steps")
    step_objects = (
        steps
        if isinstance(steps, list)
        and all(isinstance(item, dict) for item in steps)
        else None
    )
    if step_objects is not None and actor_ids is not None:
        for j, step in enumerate(step_objects):
            actor = step.get("actor")
            if isinstance(actor, str) and actor not in actor_ids:
                rep.err(
                    loader.FILE_MODEL,
                    model_id,
                    f"models[{index}].steps[{j}].actor",
                    rule,
                    f"steps[{j}].actor「{actor}」不在 actors[].id 内",
                )
    step_ids: Optional[set[str]] = (
        _all_string_ids(step_objects) if step_objects is not None else None
    )
    scenarios = model.get("scenarios")
    if (
        step_ids is not None
        and isinstance(scenarios, list)
        and all(isinstance(item, dict) for item in scenarios)
    ):
        for j, scenario in enumerate(scenarios):
            refs = scenario.get("step_ids")
            if not isinstance(refs, list):
                continue
            for item in refs:
                if isinstance(item, str) and item not in step_ids:
                    rep.err(
                        loader.FILE_MODEL,
                        model_id,
                        f"models[{index}].scenarios[{j}].step_ids",
                        rule,
                        f"scenarios[{j}].step_ids 引用的步骤「{item}」"
                        "不在 steps[].id 内",
                    )


def _build_expected(scenarios: Any) -> Optional[tuple[list[str], set[str]]]:
    """scenarios 可用时返回按声明顺序去重的场景 id 列表与集合，否则 None。"""
    if not isinstance(scenarios, list):
        return None
    order: list[str] = []
    seen: set[str] = set()
    for item in scenarios:
        if not isinstance(item, dict):
            return None
        scenario_id = item.get("id")
        if not isinstance(scenario_id, str):
            return None
        if scenario_id not in seen:
            seen.add(scenario_id)
            order.append(scenario_id)
    return order, seen


def _check_coverage(
    docs: loader.Docs,
    rep: report.Report,
    model: dict[str, Any],
    model_id: str,
) -> None:
    """B44：element_ids 长度、场景键双射与覆盖率行。"""
    built = _build_expected(model.get("scenarios"))
    if built is None:
        return
    expected_order, expected_set = built
    rows = _shared.tcov_rows_for_model(docs, model_id)
    actual: dict[Any, list[str]] = {}
    extra: dict[Any, list[str]] = {}
    rule = vocab.RULE_SCENARIO_COVERAGE
    for row_index, tcov, elements in rows:
        if not _elements_usable(tcov, model_id):
            continue
        tcov_id = _item_id(tcov)
        field = f"coverage_items[{row_index}].trace_refs"
        if len(elements) != 1:
            rep.err(
                loader.FILE_CASE,
                tcov_id,
                field,
                rule,
                f"指向场景模型 {model_id} 的 element_ids 长度必须为 1"
                "（写单个 scenarios[].id）",
            )
            continue
        key = elements[0]
        bucket = actual if key in expected_set else extra
        bucket.setdefault(key, []).append(tcov_id)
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
    _shared.add_coverage(rep, model_id, _SCENARIO_FORM, "", total, covered)


def run(docs: loader.Docs, rep: report.Report) -> None:
    """按模型声明顺序执行 B43–B44 场景检查。"""
    for index, model in _model_objects(docs):
        model_id = _item_id(model)
        _check_refs(rep, index, model, model_id)
        _check_coverage(docs, rep, model, model_id)
