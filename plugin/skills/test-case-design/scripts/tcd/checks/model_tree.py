"""分类树模型检查（B41）：根与顶层分类结构、最小化/最大化覆盖与 T 统计。"""

from itertools import product
from typing import Any, Optional

from .. import loader, report, vocab
from . import _shared

_TREE_FORM = "分类树"


def _model_objects(docs: loader.Docs) -> list[tuple[int, dict[str, Any]]]:
    """按声明顺序返回 models 中的分类树对象模型及其下标；非列表跳过。"""
    raw = docs.raw(loader.FILE_MODEL)
    if not isinstance(raw, dict):
        return []
    models = raw.get("models")
    if not isinstance(models, list):
        return []
    return [
        (index, model)
        for index, model in enumerate(models)
        if isinstance(model, dict) and model.get("model_form") == _TREE_FORM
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


def _tree_entries(tree: Any) -> Optional[list[tuple[str, bool]]]:
    """按声明顺序前序遍历树，返回 (节点 id, 是否叶) 列表；结构不可用返回 None。"""
    entries: list[tuple[str, bool]] = []
    stack: list[Any] = [tree]
    while stack:
        node = stack.pop()
        if not isinstance(node, dict):
            return None
        node_id = node.get("id")
        if not isinstance(node_id, str):
            return None
        children = node.get("children")
        if not isinstance(children, list):
            return None
        entries.append((node_id, len(children) == 0))
        for child in reversed(children):
            stack.append(child)
    return entries


def _display_key(key: Any) -> str:
    """键显示：最大化 frozenset 键按排序叶 id 列表显示，其余原样。"""
    if isinstance(key, frozenset):
        return "、".join(sorted(key))
    return str(key)


def _report_model_level(
    rep: report.Report,
    model_id: str,
    expected_order: list[Any],
    actual: dict[Any, list[str]],
    extra: dict[Any, list[str]],
) -> None:
    """模型级覆盖集合比较：重复、缺少、多余；定位 FILE_CASE / 模型 id / coverage_items。"""
    rule = vocab.RULE_TREE_COVERAGE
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
        rep.err(
            loader.FILE_CASE,
            model_id,
            "coverage_items",
            rule,
            f"模型 {model_id} 出现期望集合外的覆盖项：{'、'.join(entries)}",
        )


def _check_root(
    rep: report.Report, index: int, tree: dict[str, Any], model_id: str
) -> bool:
    """B41 根 id 与顶层分类非空检查；返回是否继续做覆盖检查。"""
    tree_id = tree.get("id")
    if isinstance(tree_id, str) and tree_id != vocab.TREE_ROOT_ID:
        rep.err(
            loader.FILE_MODEL,
            model_id,
            f"models[{index}].tree.id",
            vocab.RULE_TREE_COVERAGE,
            f"分类树根节点 id 必须为 ROOT，实际是「{tree_id}」",
        )
    children = tree.get("children")
    if isinstance(children, list) and len(children) == 0:
        rep.err(
            loader.FILE_MODEL,
            model_id,
            f"models[{index}].tree.children",
            vocab.RULE_TREE_COVERAGE,
            "分类树 ROOT 下至少要有一个顶层分类",
        )
        return False
    return True


def _check_minimal(
    docs: loader.Docs,
    rep: report.Report,
    entries: list[tuple[str, bool]],
    model_id: str,
) -> None:
    """最小化档：叶 id 双射、非叶/未知 TCOV 级报错、重复/缺少与 T 统计。"""
    leaf_order: list[str] = []
    leaf_set: set[str] = set()
    for node_id, is_leaf in entries:
        if is_leaf and node_id not in leaf_set:
            leaf_set.add(node_id)
            leaf_order.append(node_id)
    rows = _shared.tcov_rows_for_model(docs, model_id)
    actual: dict[Any, list[str]] = {}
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
                vocab.RULE_TREE_COVERAGE,
                f"指向分类树模型 {model_id} 的 element_ids 长度必须为 1"
                "（最小化档写单个叶 id）",
            )
            continue
        key = elements[0]
        if key not in leaf_set:
            rep.err(
                loader.FILE_CASE,
                tcov_id,
                field,
                vocab.RULE_TREE_COVERAGE,
                f"「{key}」不是叶节点，不能作为最小化档覆盖项",
            )
            continue
        actual.setdefault(key, []).append(tcov_id)
    _report_model_level(rep, model_id, leaf_order, actual, {})
    total = len(leaf_set) - _shared.infeasible_count(rows)
    covered = _shared.coverage_count(rows, _shared.first_coverage_rows(docs))
    _shared.add_coverage(
        rep, model_id, _TREE_FORM, vocab.TREE_VARIANT_MIN, total, covered
    )


def _check_maximal(
    docs: loader.Docs,
    rep: report.Report,
    index: int,
    tree: dict[str, Any],
    model_id: str,
) -> None:
    """最大化档：顶层分类子树叶集笛卡尔积键、每类恰 1 叶与 T 统计。"""
    top_children = tree["children"]
    all_leaves: set[str] = set()
    top_sets: list[tuple[str, set[str], list[str]]] = []
    for top in top_children:
        sub_entries = _tree_entries(top)
        if sub_entries is None:
            return
        leaves: list[str] = []
        leaf_set: set[str] = set()
        for node_id, is_leaf in sub_entries:
            if is_leaf and node_id not in leaf_set:
                leaf_set.add(node_id)
                leaves.append(node_id)
        if not leaf_set:
            rep.err(
                loader.FILE_MODEL,
                model_id,
                f"models[{index}].tree.children",
                vocab.RULE_TREE_COVERAGE,
                f"顶层分类「{_item_id(top)}」的子树内没有叶节点",
            )
            return
        all_leaves.update(leaf_set)
        top_sets.append((_item_id(top), leaf_set, leaves))
    expected_order: list[frozenset[str]] = []
    expected_set: set[frozenset[str]] = set()
    choice_lists = [sorted(leaves) for _tid, _leaf_set, leaves in top_sets]
    for combo in product(*choice_lists):
        key = frozenset(combo)
        if key not in expected_set:
            expected_set.add(key)
            expected_order.append(key)
    rows = _shared.tcov_rows_for_model(docs, model_id)
    actual: dict[Any, list[str]] = {}
    extra: dict[Any, list[str]] = {}
    for row_index, tcov, elements in rows:
        if not _elements_usable(tcov, model_id):
            continue
        tcov_id = _item_id(tcov)
        field = f"coverage_items[{row_index}].trace_refs"
        invalid: list[str] = []
        seen_bad: set[str] = set()
        for element in elements:
            if element in all_leaves or element in seen_bad:
                continue
            seen_bad.add(element)
            invalid.append(element)
        if invalid:
            for element in invalid:
                rep.err(
                    loader.FILE_CASE,
                    tcov_id,
                    field,
                    vocab.RULE_TREE_COVERAGE,
                    f"「{element}」不是叶节点，不能作为最大化档覆盖项",
                )
            continue
        counts = [
            (top_id, sum(1 for element in elements if element in leaf_set))
            for top_id, leaf_set, _leaves in top_sets
        ]
        failed = [
            (top_id, count) for top_id, count in counts if count != 1
        ]
        if failed:
            for top_id, count in failed:
                rep.err(
                    loader.FILE_CASE,
                    tcov_id,
                    field,
                    vocab.RULE_TREE_COVERAGE,
                    "最大化档的每个顶层分类必须恰含 1 个叶节点，"
                    f"实际分类 {top_id} 出现 {count} 个",
                )
            continue
        key = frozenset(elements)
        bucket = actual if key in expected_set else extra
        bucket.setdefault(key, []).append(tcov_id)
    _report_model_level(rep, model_id, expected_order, actual, extra)
    total = len(expected_set) - _shared.infeasible_count(rows)
    covered = _shared.coverage_count(rows, _shared.first_coverage_rows(docs))
    _shared.add_coverage(
        rep, model_id, _TREE_FORM, vocab.TREE_VARIANT_MAX, total, covered
    )


def _check_coverage(
    docs: loader.Docs, rep: report.Report, index: int, model: dict[str, Any],
    model_id: str,
) -> None:
    """B41：结构检查与按档位的覆盖比较、覆盖率行。"""
    tree = model.get("tree")
    if not isinstance(tree, dict):
        return
    if not _check_root(rep, index, tree, model_id):
        return
    entries = _tree_entries(tree)
    if entries is None:
        return
    variant = _shared.model_variant_of(model)
    if variant is None:
        return
    if variant == vocab.TREE_VARIANT_MIN:
        _check_minimal(docs, rep, entries, model_id)
    elif variant == vocab.TREE_VARIANT_MAX:
        _check_maximal(docs, rep, index, tree, model_id)


def run(docs: loader.Docs, rep: report.Report) -> None:
    """按模型声明顺序执行 B41 分类树检查。"""
    for index, model in _model_objects(docs):
        _check_coverage(docs, rep, index, model, _item_id(model))
