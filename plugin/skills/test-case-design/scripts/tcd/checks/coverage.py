"""覆盖率映射检查（B50–B52）：TCOV↔coverage_map 一一对应、第①层挂载与孤儿 TC。"""

from typing import Any, Optional

from .. import loader, report, vocab
from . import _shared


def _case_doc(docs: loader.Docs) -> Optional[dict[str, Any]]:
    """取 Test Case Specification.json 顶层对象；非对象返回 None。"""
    raw = docs.raw(loader.FILE_CASE)
    if not isinstance(raw, dict):
        return None
    return raw


def _tcov_ids(items: list[Any]) -> list[str]:
    """按声明顺序返回去重的 TCOV 字符串 id 列表。"""
    order: list[str] = []
    seen: set[str] = set()
    for item in items:
        if not isinstance(item, dict):
            continue
        item_id = item.get("id")
        if isinstance(item_id, str) and item_id not in seen:
            seen.add(item_id)
            order.append(item_id)
    return order


def _check_b50(
    rep: report.Report,
    items: list[Any],
    maps: list[Any],
    tcov_order: list[str],
) -> None:
    """B50：coverage_map 行与 TCOV 一一对应。"""
    rule = vocab.RULE_COVERAGE_MAP
    tcov_set = set(tcov_order)
    seen: set[str] = set()
    for j, row in enumerate(maps):
        if not isinstance(row, dict):
            continue
        tcov = row.get("tcov")
        if not isinstance(tcov, str):
            continue
        if tcov not in tcov_set:
            rep.err(
                loader.FILE_CASE,
                tcov,
                f"coverage_map[{j}].tcov",
                rule,
                f"coverage_map 行引用了不存在的 TCOV {tcov}",
            )
        if tcov in seen:
            rep.err(
                loader.FILE_CASE,
                tcov,
                f"coverage_map[{j}].tcov",
                rule,
                f"TCOV {tcov} 有多行 coverage_map",
            )
        seen.add(tcov)
    for tcov_id in tcov_order:
        if tcov_id not in seen:
            rep.err(
                loader.FILE_CASE,
                tcov_id,
                "coverage_map",
                rule,
                f"TCOV {tcov_id} 缺少 coverage_map 行",
            )


def _check_b51(
    docs: loader.Docs,
    rep: report.Report,
    items: list[Any],
) -> None:
    """B51：可行 TCOV 必须挂 TC，不可行 TCOV 的 tc_refs 必须为空。"""
    rule = vocab.RULE_COVERAGE_LAYER1
    first = _shared.first_coverage_rows(docs)
    for item in items:
        if not isinstance(item, dict):
            continue
        tcov_id = item.get("id")
        if not isinstance(tcov_id, str):
            continue
        entry = first.get(tcov_id)
        if entry is None:
            continue
        row_index, row = entry
        tc_refs = row.get("tc_refs")
        if not isinstance(tc_refs, list):
            continue
        reason = item.get("infeasible_reason")
        if not isinstance(reason, str):
            continue
        field = f"coverage_map[{row_index}].tc_refs"
        if reason == "" and len(tc_refs) == 0:
            rep.err(
                loader.FILE_CASE,
                tcov_id,
                field,
                rule,
                f"可行 TCOV {tcov_id} 的 coverage_map.tc_refs 不能为空，"
                "请挂 TC 或核实后标为不可行",
            )
        elif reason != "" and len(tc_refs) != 0:
            rep.err(
                loader.FILE_CASE,
                tcov_id,
                field,
                rule,
                f"不可行 TCOV {tcov_id} 的 coverage_map.tc_refs 必须为空数组",
            )


def _check_b52(
    rep: report.Report,
    maps: list[Any],
    cases: Any,
) -> None:
    """B52：每个 TC 必须出现在至少一条 coverage_map 行的 tc_refs 中。"""
    if not isinstance(cases, list):
        return
    tc_ids: list[str] = []
    seen: set[str] = set()
    for item in cases:
        if not isinstance(item, dict):
            continue
        tc_id = item.get("id")
        if isinstance(tc_id, str) and tc_id not in seen:
            seen.add(tc_id)
            tc_ids.append(tc_id)
    referenced: set[str] = set()
    for row in maps:
        if not isinstance(row, dict):
            continue
        tc_refs = row.get("tc_refs")
        if not isinstance(tc_refs, list):
            continue
        for ref in tc_refs:
            if isinstance(ref, str):
                referenced.add(ref)
    rule = vocab.RULE_TC_COVERAGE
    for tc_id in tc_ids:
        if tc_id not in referenced:
            rep.err(
                loader.FILE_CASE,
                tc_id,
                "coverage_map",
                rule,
                f"TC {tc_id} 未出现在任何 coverage_map.tc_refs 中（孤儿 TC）",
            )


def run(docs: loader.Docs, rep: report.Report) -> None:
    """执行 B50–B52 覆盖率映射检查；不追加覆盖率行。"""
    case = _case_doc(docs)
    if case is None:
        return
    items = case.get("coverage_items")
    maps = case.get("coverage_map")
    if not isinstance(items, list) or not isinstance(maps, list):
        return
    tcov_order = _tcov_ids(items)
    _check_b50(rep, items, maps, tcov_order)
    _check_b51(docs, rep, items)
    _check_b52(rep, maps, case.get("cases"))
