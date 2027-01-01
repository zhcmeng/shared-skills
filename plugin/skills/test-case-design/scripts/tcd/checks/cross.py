"""跨项一致性检查（B53–B58、W1）：规程排程、前置依赖、执行器配对、互斥挂载、模型追踪与零引用提示。"""

from typing import Any, Optional

from .. import loader, report, vocab
from . import _shared

_COMBO_FORM = "组合"
_TREE_FORM = "分类树"


def _doc_list(docs: loader.Docs, file_name: str, key: str) -> list[Any]:
    """取指定文件顶层对象的列表字段；文件或字段不是对象/列表时返回空列表。"""
    raw = docs.raw(file_name)
    if not isinstance(raw, dict):
        return []
    value = raw.get(key)
    if not isinstance(value, list):
        return []
    return value


def _strings(value: Any) -> list[str]:
    """取列表中的字符串元素并保持原顺序；非列表返回空列表。"""
    if not isinstance(value, list):
        return []
    return [item for item in value if isinstance(item, str)]


def _entries_by_id(
    items: list[Any],
) -> tuple[list[str], dict[str, tuple[int, dict[str, Any]]]]:
    """按声明顺序去重对象 id，返回 (id 顺序, id 首个条目的 (下标, 对象))。"""
    order: list[str] = []
    by_id: dict[str, tuple[int, dict[str, Any]]] = {}
    for index, item in enumerate(items):
        if not isinstance(item, dict):
            continue
        item_id = item.get("id")
        if not isinstance(item_id, str):
            continue
        if item_id not in by_id:
            by_id[item_id] = (index, item)
            order.append(item_id)
    return order, by_id


def _find_cycle(
    vertices: list[str], edges: dict[str, list[str]]
) -> Optional[list[str]]:
    """按顶点与边声明顺序深度优先查找第一个环，返回首尾同顶点的环路径。"""
    state = {vertex: 0 for vertex in vertices}
    for start in vertices:
        if state[start] != 0:
            continue
        path = [start]
        position = {start: 0}
        state[start] = 1
        stack: list[tuple[str, list[str], int]] = [
            (start, edges.get(start, []), 0)
        ]
        while stack:
            vertex, neighbors, index = stack[-1]
            if index >= len(neighbors):
                state[vertex] = 2
                stack.pop()
                path.pop()
                position.pop(vertex, None)
                continue
            neighbor = neighbors[index]
            stack[-1] = (vertex, neighbors, index + 1)
            if neighbor not in state:
                continue
            if state[neighbor] == 0:
                state[neighbor] = 1
                position[neighbor] = len(path)
                path.append(neighbor)
                stack.append((neighbor, edges.get(neighbor, []), 0))
            elif state[neighbor] == 1:
                return path[position[neighbor]:] + [neighbor]
    return None


def _tp_before(
    pid: str, tp_by_id: dict[str, tuple[int, dict[str, Any]]]
) -> set[str]:
    """规程 pid 的前序规程 id 传递闭包（不含自身，仅已存在规程）。"""
    result: set[str] = set()
    entry = tp_by_id.get(pid)
    if entry is None:
        return result
    stack = [
        ref
        for ref in _strings(entry[1].get("pre_tp_refs"))
        if ref in tp_by_id and ref != pid
    ]
    while stack:
        current = stack.pop()
        if current in result:
            continue
        result.add(current)
        current_entry = tp_by_id.get(current)
        if current_entry is None:
            continue
        for ref in _strings(current_entry[1].get("pre_tp_refs")):
            if ref in tp_by_id and ref != pid and ref not in result:
                stack.append(ref)
    return result


def _check_b53(
    rep: report.Report,
    procedures: list[Any],
    tc_order: list[str],
) -> None:
    """B53：规程 ordered_tc_refs 非空，且每个 TC 都被某个规程排到。"""
    rule = vocab.RULE_PROCEDURE_ORDER
    for index, proc in enumerate(procedures):
        if not isinstance(proc, dict):
            continue
        pid = proc.get("id")
        if not isinstance(pid, str):
            continue
        refs = proc.get("ordered_tc_refs")
        if isinstance(refs, list) and len(refs) == 0:
            rep.err(
                loader.FILE_PROC,
                pid,
                f"procedures[{index}].ordered_tc_refs",
                rule,
                f"规程 {pid} 的 ordered_tc_refs 不能为空",
            )
    scheduled: set[str] = set()
    for proc in procedures:
        if not isinstance(proc, dict):
            continue
        for ref in _strings(proc.get("ordered_tc_refs")):
            scheduled.add(ref)
    for tc_id in tc_order:
        if tc_id not in scheduled:
            rep.err(
                loader.FILE_PROC,
                tc_id,
                "procedures",
                rule,
                f"TC {tc_id} 未被任何规程的 ordered_tc_refs 排到",
            )


def _check_b54(rep: report.Report, procedures: list[Any]) -> None:
    """B54：pre_tp_refs 无自引用与无环。"""
    rule = vocab.RULE_PRE_TP
    tp_order, tp_by_id = _entries_by_id(procedures)
    for index, proc in enumerate(procedures):
        if not isinstance(proc, dict):
            continue
        pid = proc.get("id")
        if not isinstance(pid, str):
            continue
        refs = proc.get("pre_tp_refs")
        if not isinstance(refs, list):
            continue
        if any(isinstance(ref, str) and ref == pid for ref in refs):
            rep.err(
                loader.FILE_PROC,
                pid,
                f"procedures[{index}].pre_tp_refs",
                rule,
                f"规程 {pid} 的 pre_tp_refs 不能包含自身",
            )
    edges: dict[str, list[str]] = {}
    for pid in tp_order:
        _index, proc = tp_by_id[pid]
        out: list[str] = []
        seen: set[str] = set()
        for ref in _strings(proc.get("pre_tp_refs")):
            if ref == pid or ref not in tp_by_id or ref in seen:
                continue
            seen.add(ref)
            out.append(ref)
        edges[pid] = out
    cycle = _find_cycle(tp_order, edges)
    if cycle is not None:
        entry = min(cycle[:-1], key=lambda pid: tp_by_id[pid][0])
        index = tp_by_id[entry][0]
        rep.err(
            loader.FILE_PROC,
            entry,
            f"procedures[{index}].pre_tp_refs",
            rule,
            "规程前置依赖成环：" + " → ".join(cycle),
        )


def _check_b55(
    rep: report.Report,
    procedures: list[Any],
    cases: list[Any],
) -> None:
    """B55：pre_tc_refs 无自引用、无环，且满足同规程位次与跨规程前序。"""
    rule = vocab.RULE_PRE_TC
    tc_order, tc_by_id = _entries_by_id(cases)
    _tp_order, tp_by_id = _entries_by_id(procedures)
    for index, case in enumerate(cases):
        if not isinstance(case, dict):
            continue
        cid = case.get("id")
        if not isinstance(cid, str):
            continue
        refs = case.get("pre_tc_refs")
        if not isinstance(refs, list):
            continue
        if any(isinstance(ref, str) and ref == cid for ref in refs):
            rep.err(
                loader.FILE_CASE,
                cid,
                f"cases[{index}].pre_tc_refs",
                rule,
                f"用例 {cid} 的 pre_tc_refs 不能包含自身",
            )
    tc_locations: dict[str, list[tuple[int, str, int]]] = {}
    for proc_index, proc in enumerate(procedures):
        if not isinstance(proc, dict):
            continue
        pid = proc.get("id")
        if not isinstance(pid, str):
            continue
        refs = proc.get("ordered_tc_refs")
        if not isinstance(refs, list):
            continue
        for position, ref in enumerate(refs):
            if isinstance(ref, str):
                tc_locations.setdefault(ref, []).append(
                    (proc_index, pid, position)
                )
    edges: dict[str, list[str]] = {}
    for cid in tc_order:
        _index, case = tc_by_id[cid]
        out: list[str] = []
        seen: set[str] = set()
        for ref in _strings(case.get("pre_tc_refs")):
            if ref == cid or ref not in tc_by_id or ref in seen:
                continue
            seen.add(ref)
            out.append(ref)
        edges[cid] = out
    cycle = _find_cycle(tc_order, edges)
    if cycle is not None:
        entry = min(cycle[:-1], key=lambda cid: tc_by_id[cid][0])
        index = tc_by_id[entry][0]
        rep.err(
            loader.FILE_CASE,
            entry,
            f"cases[{index}].pre_tc_refs",
            rule,
            "用例前置成环：" + " → ".join(cycle),
        )
        return
    reported: set[tuple[str, int, str]] = set()
    for cid in tc_order:
        hosts = tc_locations.get(cid)
        if not hosts:
            continue
        index, case = tc_by_id[cid]
        field = f"cases[{index}].pre_tc_refs"
        candidates: list[str] = []
        seen_candidates: set[str] = set()
        for ref in _strings(case.get("pre_tc_refs")):
            if ref == cid or ref not in tc_by_id or ref in seen_candidates:
                continue
            seen_candidates.add(ref)
            candidates.append(ref)
        for proc_index, pid, position in hosts:
            before = _tp_before(pid, tp_by_id)
            for dep in candidates:
                key = (cid, proc_index, dep)
                if key in reported:
                    continue
                lawful = any(
                    (host_index == proc_index and dep_position < position)
                    or host_tp in before
                    for host_index, host_tp, dep_position in (
                        tc_locations.get(dep, [])
                    )
                )
                if lawful:
                    continue
                reported.add(key)
                rep.err(
                    loader.FILE_CASE,
                    cid,
                    field,
                    rule,
                    f"用例 {cid} 的前置 {dep} 在规程 {pid} 中不满足顺序："
                    "既不在同规程的先行位次，也不在任何前序规程"
                    "（pre_tp_refs 传递闭包）内",
                )


def _check_b56(
    rep: report.Report,
    procedures: list[Any],
    tc_by_id: dict[str, tuple[int, dict[str, Any]]],
) -> None:
    """B56：executor 为脚本的规程，其用例 assertion_layer 必须落在输出上。"""
    rule = vocab.RULE_EXECUTOR_LAYER
    for proc in procedures:
        if not isinstance(proc, dict):
            continue
        pid = proc.get("id")
        if not isinstance(pid, str):
            continue
        if proc.get("executor") != vocab.EXECUTOR_SCRIPT:
            continue
        seen: set[str] = set()
        for ref in _strings(proc.get("ordered_tc_refs")):
            if ref in seen:
                continue
            seen.add(ref)
            entry = tc_by_id.get(ref)
            if entry is None:
                continue
            index, case = entry
            layer = case.get("assertion_layer")
            if (
                isinstance(layer, str)
                and layer in vocab.ASSERTION_LAYERS
                and layer != vocab.ASSERTION_OUTPUT
            ):
                rep.err(
                    loader.FILE_CASE,
                    ref,
                    f"cases[{index}].assertion_layer",
                    rule,
                    f"规程 {pid} 的 executor 是「{vocab.EXECUTOR_SCRIPT}」，"
                    f"其用例 {ref} 的 assertion_layer 必须是"
                    f"「{vocab.ASSERTION_OUTPUT}」，实际是「{layer}」",
                )


def _check_combo_mutex(
    rep: report.Report,
    tc_id: str,
    field: str,
    tm_id: str,
    elements: list[str],
) -> None:
    """B57 组合模型：同一参数下出现多个取值。"""
    param_values: dict[str, list[str]] = {}
    for element in elements:
        name, sep, value = element.partition(vocab.COMBO_PAIR_SEP)
        if sep == "" or name == "":
            continue
        values = param_values.setdefault(name, [])
        if value not in values:
            values.append(value)
    violations = [
        (name, values)
        for name, values in param_values.items()
        if len(values) >= 2
    ]
    if not violations:
        return
    parts = [
        f"参数「{name}」的多个取值：{'、'.join(values)}"
        for name, values in violations
    ]
    rep.err(
        loader.FILE_CASE,
        tc_id,
        field,
        vocab.RULE_MUTEX_MOUNT,
        f"用例 {tc_id} 在同一组合模型 {tm_id} 下覆盖了" + "；".join(parts),
    )


def _tree_leaf_tops(tree: Any) -> dict[str, str]:
    """建立分类树叶 id 到顶层分类 id 的映射；结构不可用的部分跳过。"""
    leaf_to_top: dict[str, str] = {}
    if not isinstance(tree, dict):
        return leaf_to_top
    children = tree.get("children")
    if not isinstance(children, list):
        return leaf_to_top
    for top in children:
        if not isinstance(top, dict):
            continue
        top_id = top.get("id")
        if not isinstance(top_id, str):
            continue
        stack = [top]
        while stack:
            node = stack.pop()
            if not isinstance(node, dict):
                continue
            node_id = node.get("id")
            if not isinstance(node_id, str):
                continue
            node_children = node.get("children")
            if not isinstance(node_children, list):
                continue
            if len(node_children) == 0:
                leaf_to_top.setdefault(node_id, top_id)
            else:
                for child in reversed(node_children):
                    stack.append(child)
    return leaf_to_top


def _check_tree_mutex(
    rep: report.Report,
    tc_id: str,
    field: str,
    tm_id: str,
    model: dict[str, Any],
    elements: list[str],
) -> None:
    """B57 分类树模型：同一顶层分类下出现多个叶节点。"""
    leaf_to_top = _tree_leaf_tops(model.get("tree"))
    if not leaf_to_top:
        return
    grouped: dict[str, list[str]] = {}
    for element in elements:
        top = leaf_to_top.get(element)
        if top is None:
            continue
        leaves = grouped.setdefault(top, [])
        if element not in leaves:
            leaves.append(element)
    violations = [
        (top, leaves)
        for top, leaves in grouped.items()
        if len(leaves) >= 2
    ]
    if not violations:
        return
    parts = [
        f"顶层分类「{top}」的多个叶节点：{'、'.join(leaves)}"
        for top, leaves in violations
    ]
    rep.err(
        loader.FILE_CASE,
        tc_id,
        field,
        vocab.RULE_MUTEX_MOUNT,
        f"用例 {tc_id} 在同一分类树模型 {tm_id} 下覆盖了" + "；".join(parts),
    )


def _check_b57(
    rep: report.Report,
    case_doc: dict[str, Any],
    tc_order: list[str],
    model_by_id: dict[str, dict[str, Any]],
) -> None:
    """B57：同一 TC 在组合/分类树模型下不得覆盖互斥项。"""
    items = case_doc.get("coverage_items")
    maps = case_doc.get("coverage_map")
    if not isinstance(items, list) or not isinstance(maps, list):
        return
    tcov_by_id: dict[str, dict[str, Any]] = {}
    for item in items:
        if not isinstance(item, dict):
            continue
        tcov_id = item.get("id")
        if isinstance(tcov_id, str) and tcov_id not in tcov_by_id:
            tcov_by_id[tcov_id] = item
    for tc_id in tc_order:
        first_row: Optional[int] = None
        tcov_ids: list[str] = []
        seen_tcov: set[str] = set()
        for row_index, row in enumerate(maps):
            if not isinstance(row, dict):
                continue
            tc_refs = row.get("tc_refs")
            if not isinstance(tc_refs, list) or tc_id not in tc_refs:
                continue
            if first_row is None:
                first_row = row_index
            tcov_id = row.get("tcov")
            if not isinstance(tcov_id, str) or tcov_id in seen_tcov:
                continue
            seen_tcov.add(tcov_id)
            tcov = tcov_by_id.get(tcov_id)
            if tcov is None or tcov.get("infeasible_reason") != "":
                continue
            tcov_ids.append(tcov_id)
        if first_row is None:
            continue
        field = f"coverage_map[{first_row}].tc_refs"
        per_model: dict[str, list[str]] = {}
        for tcov_id in tcov_ids:
            tcov = tcov_by_id[tcov_id]
            refs = tcov.get("trace_refs")
            if not isinstance(refs, list):
                continue
            seen_models: set[str] = set()
            for ref in refs:
                if not isinstance(ref, dict):
                    continue
                tm_id = ref.get("tm_ref")
                if not isinstance(tm_id, str) or tm_id in seen_models:
                    continue
                seen_models.add(tm_id)
                model = model_by_id.get(tm_id)
                if model is None:
                    continue
                if model.get("model_form") not in (_COMBO_FORM, _TREE_FORM):
                    continue
                per_model.setdefault(tm_id, []).extend(
                    _shared.trace_elements_for(tcov, tm_id)
                )
        for tm_id, elements in per_model.items():
            model = model_by_id[tm_id]
            if model.get("model_form") == _COMBO_FORM:
                _check_combo_mutex(rep, tc_id, field, tm_id, elements)
            elif model.get("model_form") == _TREE_FORM:
                _check_tree_mutex(rep, tc_id, field, tm_id, model, elements)


def _check_b58(
    rep: report.Report,
    model_trace: list[Any],
    model_order: list[str],
) -> None:
    """B58：每个模型必须被某条 model_trace 的 tm_refs 引用。"""
    rule = vocab.RULE_MODEL_TRACE
    referenced: set[str] = set()
    for row in model_trace:
        if not isinstance(row, dict):
            continue
        referenced.update(_strings(row.get("tm_refs")))
    for model_id in model_order:
        if model_id not in referenced:
            rep.err(
                loader.FILE_MODEL,
                model_id,
                "model_trace",
                rule,
                f"模型 {model_id} 未被任何 model_trace 的 tm_refs 引用",
            )


def _references(items: list[Any], key: str) -> set[str]:
    """收集对象列表中指定引用数组字段的字符串元素集合。"""
    result: set[str] = set()
    for item in items:
        if isinstance(item, dict):
            result.update(_strings(item.get(key)))
    return result


def _check_w1(
    rep: report.Report,
    docs: loader.Docs,
    cases: list[Any],
    procedures: list[Any],
) -> None:
    """W1：DATA/ENV 条目未被任何 data_refs/env_refs 引用时给提示。"""
    rule = vocab.RULE_UNUSED_DATA_ENV
    data_refs = _references(cases, "data_refs") | _references(
        procedures, "data_refs"
    )
    env_refs = _references(cases, "env_refs") | _references(
        procedures, "env_refs"
    )
    data_items = _doc_list(docs, loader.FILE_DATA, "data_items")
    for index, item in enumerate(data_items):
        if not isinstance(item, dict):
            continue
        item_id = item.get("id")
        if isinstance(item_id, str) and item_id not in data_refs:
            rep.warn(
                loader.FILE_DATA,
                item_id,
                f"data_items[{index}]",
                rule,
                "data_refs 字段未引用（文本是否提及见对照材料）",
            )
    env_items = _doc_list(docs, loader.FILE_ENV, "environment_items")
    for index, item in enumerate(env_items):
        if not isinstance(item, dict):
            continue
        item_id = item.get("id")
        if isinstance(item_id, str) and item_id not in env_refs:
            rep.warn(
                loader.FILE_ENV,
                item_id,
                f"environment_items[{index}]",
                rule,
                "env_refs 字段未引用（文本是否提及见对照材料）",
            )


def run(docs: loader.Docs, rep: report.Report) -> None:
    """按 B53–B58、W1 的顺序执行跨项一致性检查。"""
    procedures = _doc_list(docs, loader.FILE_PROC, "procedures")
    cases = _doc_list(docs, loader.FILE_CASE, "cases")
    raw_case = docs.raw(loader.FILE_CASE)
    case_doc = raw_case if isinstance(raw_case, dict) else {}
    tc_order, tc_by_id = _entries_by_id(cases)
    _check_b53(rep, procedures, tc_order)
    _check_b54(rep, procedures)
    _check_b55(rep, procedures, cases)
    _check_b56(rep, procedures, tc_by_id)
    models = _doc_list(docs, loader.FILE_MODEL, "models")
    model_order, model_entries = _entries_by_id(models)
    model_by_id = {
        model_id: entry[1] for model_id, entry in model_entries.items()
    }
    _check_b57(rep, case_doc, tc_order, model_by_id)
    model_trace = _doc_list(docs, loader.FILE_MODEL, "model_trace")
    _check_b58(rep, model_trace, model_order)
    _check_w1(rep, docs, cases, procedures)
