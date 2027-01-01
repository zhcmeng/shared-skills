"""复审范围 S、降级全量触发器与复审 brief 生成（prep-rereview）。"""

import json
import math
import os
import re
import tempfile
from collections import deque
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Optional, Sequence

from . import diff, loader, report, vocab

CRITERIA_PATH: Path = (
    Path(__file__).resolve().parents[2] / "references" / "review-criteria.md"
)

# changed_TC 中会向后续 TC 传导运行态的字段；其余变化只让本条进 S。
_DYNAMIC_TC_FIELDS = (
    "input",
    "preconditions",
    "pre_tc_refs",
    "data_refs",
    "env_refs",
)


@dataclass(frozen=True)
class PrepRereviewRequest:
    root: Path
    out_dir: Path
    base: str
    basis: tuple[Path, ...]
    sources: tuple[Path, ...] = ()
    findings: Optional[Path] = None
    fix_notes: Optional[Path] = None
    user_summary: Optional[Path] = None


@dataclass
class _Index:
    ids: set[str]
    raw_by_id: dict[str, dict[str, Any]]
    models: list[dict[str, Any]]
    tcovs: list[dict[str, Any]]
    cases: list[dict[str, Any]]
    procedures: list[dict[str, Any]]
    data_items: list[dict[str, Any]]
    environment_items: list[dict[str, Any]]
    user_decs: list[dict[str, Any]]
    model_decs: list[dict[str, Any]]
    coverage_map: list[dict[str, Any]]


@dataclass
class _Material:
    request: PrepRereviewRequest
    out_dir: Path
    findings_path: Path
    fix_notes_path: Path
    criteria_path: Path
    diff_result: dict[str, Any]
    scope: tuple[str, ...]
    old_docs: loader.Docs
    new_docs: loader.Docs
    old_index: _Index
    new_index: _Index
    basis_paths: tuple[Path, ...]
    source_paths: tuple[Path, ...]
    user_summary_path: Optional[Path]


def _read_text(path: Path) -> str:
    """读 UTF-8 文本；不存在、目录、非 UTF-8 或读不了都抛输入错。"""
    path = Path(path)
    if not path.is_file():
        raise loader.InputError(f"读不了文件：{path}（读不到或不是 UTF-8）")
    try:
        return path.read_text(encoding="utf-8")
    except (OSError, UnicodeDecodeError):
        raise loader.InputError(f"读不了文件：{path}（读不到或不是 UTF-8）")


def _check_criteria(text: str) -> None:
    """按行检查判据文件的必需二级标题各恰好出现一次。"""
    lines = [line.strip() for line in text.splitlines()]
    for heading in (vocab.CRITERIA_TOTAL_HEADING, vocab.REREVIEW_CRITERIA_HEADING):
        count = sum(1 for line in lines if line == heading)
        if count != 1:
            problem = "缺少节" if count == 0 else "节重复"
            raise loader.InputError(f"判据文件不可用：{problem}「{heading}」")
    for number in range(1, vocab.GROUP_COUNT + 1):
        prefix = f"{vocab.CRITERIA_GROUP_PREFIX}{number}："
        count = sum(1 for line in lines if line.startswith(prefix))
        if count != 1:
            problem = "缺少节" if count == 0 else "节重复"
            raise loader.InputError(f"判据文件不可用：{problem}「{prefix}」")


def _valid_id_re() -> re.Pattern:
    """由 vocab.BUILTIN_PREFIXES 派生的内建完整编号正则。"""
    names = "|".join(re.escape(prefix[:-1]) for prefix in vocab.BUILTIN_PREFIXES)
    return re.compile(r"^(?:" + names + r")-[1-9]\d*$")


def _ids_in_text(text: str) -> set[str]:
    """文本中出现的全部内建完整编号（区间展开、数字整体匹配）。"""
    valid = _valid_id_re()
    found: set[str] = set()
    for prefix in vocab.BUILTIN_PREFIXES:
        for number in loader.ref_numbers(text, prefix):
            candidate = f"{prefix}{number}"
            if valid.match(candidate):
                found.add(candidate)
    return found


def _dict_items(value: Any, key: Optional[str]) -> list[dict[str, Any]]:
    """取列表中的字典项；给出 key 时要求该项该键为字符串。"""
    if not isinstance(value, list):
        return []
    items: list[dict[str, Any]] = []
    for item in value:
        if not isinstance(item, dict):
            continue
        if key is not None and not isinstance(item.get(key), str):
            continue
        items.append(item)
    return items


def _array(docs: loader.Docs, file_name: str, array_name: str, key: str) -> list[dict[str, Any]]:
    container = docs.raw(file_name)
    if not isinstance(container, dict):
        return []
    return _dict_items(container.get(array_name), key)


def _index_docs(docs: loader.Docs) -> _Index:
    """从 loader.Docs 建当前/基线索引：合法编号、原文与按类型列表。"""
    valid = _valid_id_re()
    ids: set[str] = set()
    raw_by_id: dict[str, dict[str, Any]] = {}
    for entry in docs.all_entries:
        if not valid.match(entry.id):
            continue
        ids.add(entry.id)
        if entry.id not in raw_by_id and isinstance(entry.raw, dict):
            raw_by_id[entry.id] = entry.raw
    return _Index(
        ids=ids,
        raw_by_id=raw_by_id,
        models=_array(docs, loader.FILE_MODEL, "models", "id"),
        tcovs=_array(docs, loader.FILE_CASE, "coverage_items", "id"),
        cases=_array(docs, loader.FILE_CASE, "cases", "id"),
        procedures=_array(docs, loader.FILE_PROC, "procedures", "id"),
        data_items=_array(docs, loader.FILE_DATA, "data_items", "id"),
        environment_items=_array(
            docs, loader.FILE_ENV, "environment_items", "id"
        ),
        user_decs=_array(docs, loader.FILE_DECISION, "user_decisions", "id"),
        model_decs=_array(docs, loader.FILE_DECISION, "model_decisions", "id"),
        coverage_map=_array(docs, loader.FILE_CASE, "coverage_map", "tcov"),
    )


def _str_list(value: Any) -> list[str]:
    if not isinstance(value, list):
        return []
    return [item for item in value if isinstance(item, str)]


def _id_sort_key(entry_id: str) -> tuple[int, int, str]:
    """内建前缀顺序，再按编号数字升序，兜底按原文。"""
    for rank, prefix in enumerate(vocab.BUILTIN_PREFIXES):
        if entry_id.startswith(prefix):
            tail = entry_id[len(prefix):]
            if tail.isdigit():
                return (rank, int(tail), entry_id)
    match = re.search(r"(\d+)$", entry_id)
    if match:
        return (len(vocab.BUILTIN_PREFIXES), int(match.group(1)), entry_id)
    return (len(vocab.BUILTIN_PREFIXES) + 1, 0, entry_id)


def _sort_ids(ids: Sequence[str]) -> list[str]:
    return sorted(ids, key=_id_sort_key)


def _current_ids(index: _Index, prefix: str) -> set[str]:
    return {entry_id for entry_id in index.ids if entry_id.startswith(prefix)}


def _series_changed(diff_result: dict[str, Any], series_key: str) -> set[str]:
    series = diff_result["series"][series_key]
    return set(series["added"]) | set(series["deleted"]) | set(series["changed"])


def _trace_tm_refs(tcov: dict[str, Any]) -> set[str]:
    trace = tcov.get("trace_refs")
    refs: set[str] = set()
    if not isinstance(trace, list):
        return refs
    for item in trace:
        if isinstance(item, dict) and isinstance(item.get("tm_ref"), str):
            refs.add(item["tm_ref"])
    return refs


def _dec_text(dec: dict[str, Any], include_alternatives: bool = False) -> str:
    keys = ("decision", "alternatives", "rationale") if include_alternatives else (
        "decision",
        "rationale",
    )
    parts = []
    for key in keys:
        value = dec.get(key)
        if isinstance(value, str):
            parts.append(value)
    return "\n".join(parts)


def _direct_impact(
    index_old: _Index, index_new: _Index, diff_result: dict[str, Any]
) -> set[str]:
    """直接波及集 Imp：只从真实改动源头扇出一层，不二次扩散。"""
    imp: set[str] = set()
    changed_tc = _series_changed(diff_result, "TC")
    changed_tp = _series_changed(diff_result, "TP")
    changed_data = _series_changed(diff_result, "DATA")
    changed_env = _series_changed(diff_result, "ENV")
    changed_dec = _series_changed(diff_result, "DEC")
    changed_tm = set(diff_result["changed_TM"])
    changed_tcov = set(diff_result["changed_TCOV"])
    deleted_tc = set(diff_result["series"]["TC"]["deleted"])
    changed_fields = diff_result["changed_fields"]

    for data_id in changed_data:
        for case in index_new.cases:
            if data_id in _str_list(case.get("data_refs")):
                imp.add(case["id"])
        for index in (index_old, index_new):
            for proc in index.procedures:
                if data_id in _str_list(proc.get("data_refs")):
                    imp.update(_str_list(proc.get("ordered_tc_refs")))

    for env_id in changed_env:
        for case in index_new.cases:
            if env_id in _str_list(case.get("env_refs")):
                imp.add(case["id"])
        for index in (index_old, index_new):
            for proc in index.procedures:
                if env_id in _str_list(proc.get("env_refs")):
                    imp.update(_str_list(proc.get("ordered_tc_refs")))

    dynamic_tcs = [
        tc_id
        for tc_id in changed_tc
        if tc_id in deleted_tc
        or any(
            field in changed_fields.get(tc_id, {})
            for field in _DYNAMIC_TC_FIELDS
        )
    ]
    if dynamic_tcs:
        reverse: dict[str, set[str]] = {}
        for index in (index_old, index_new):
            for case in index.cases:
                case_id = case["id"]
                for pre in _str_list(case.get("pre_tc_refs")):
                    reverse.setdefault(pre, set()).add(case_id)
        for tc_id in dynamic_tcs:
            visited = {tc_id}
            queue = deque([tc_id])
            while queue:
                current = queue.popleft()
                for dependent in reverse.get(current, ()):
                    if dependent not in visited:
                        visited.add(dependent)
                        queue.append(dependent)
            imp.update(visited - {tc_id})
            for index in (index_old, index_new):
                for proc in index.procedures:
                    refs = _str_list(proc.get("ordered_tc_refs"))
                    for pos, ref in enumerate(refs):
                        if ref == tc_id:
                            imp.update(refs[pos + 1:])

    for tcov_id in changed_tcov:
        for index in (index_old, index_new):
            for row in index.coverage_map:
                if row.get("tcov") == tcov_id:
                    imp.update(_str_list(row.get("tc_refs")))

    for tm_id in changed_tm:
        tcov_ids: set[str] = set()
        for index in (index_old, index_new):
            for tcov in index.tcovs:
                if tm_id in _trace_tm_refs(tcov):
                    tcov_ids.add(tcov["id"])
        for index in (index_old, index_new):
            for row in index.coverage_map:
                if row.get("tcov") in tcov_ids:
                    imp.update(_str_list(row.get("tc_refs")))

    for tp_id in changed_tp:
        for index in (index_old, index_new):
            for proc in index.procedures:
                if proc.get("id") == tp_id:
                    imp.update(_str_list(proc.get("ordered_tc_refs")))

    for dec_id in changed_dec:
        for index in (index_old, index_new):
            for dec in index.user_decs + index.model_decs:
                if dec.get("id") == dec_id:
                    for number in loader.ref_numbers(
                        _dec_text(dec), vocab.PREFIX_TC
                    ):
                        imp.add(f"{vocab.PREFIX_TC}{number}")

    return imp


def _current_decs(index: _Index) -> list[dict[str, Any]]:
    """当前 DEC 条目：user_decisions 后 model_decisions，同 id 先出现者为准。"""
    seen: set[str] = set()
    result: list[dict[str, Any]] = []
    for dec in index.user_decs + index.model_decs:
        if dec["id"] in seen:
            continue
        seen.add(dec["id"])
        result.append(dec)
    return result


def _one_hop(
    index_old: _Index,
    index_new: _Index,
    diff_result: dict[str, Any],
    finding_ids: set[str],
) -> set[str]:
    """一跳紧邻与订正链直接相邻；只取一层，不向外递归。"""
    onehop: set[str] = set()
    changed_tp = _series_changed(diff_result, "TP")
    changed_tc = _series_changed(diff_result, "TC")
    changed_dec = _series_changed(diff_result, "DEC")

    tp_sources = (set(finding_ids) | changed_tp) & _current_ids(
        index_new, vocab.PREFIX_TP
    )
    for proc in index_new.procedures:
        if proc["id"] in tp_sources:
            onehop.update(_str_list(proc.get("ordered_tc_refs")))

    tc_sources = (set(finding_ids) | changed_tc) & _current_ids(
        index_new, vocab.PREFIX_TC
    )
    for proc in index_new.procedures:
        refs = _str_list(proc.get("ordered_tc_refs"))
        for pos, ref in enumerate(refs):
            if ref not in tc_sources:
                continue
            if pos > 0:
                onehop.add(refs[pos - 1])
            if pos + 1 < len(refs):
                onehop.add(refs[pos + 1])

    dec_sources = (set(finding_ids) | changed_dec) & _current_ids(
        index_new, vocab.PREFIX_DEC
    )
    if dec_sources:
        decs = _current_decs(index_new)
        correction_target: dict[str, str] = {}
        corrected_by: dict[str, set[str]] = {}
        for dec in decs:
            decision = dec.get("decision")
            if not isinstance(decision, str):
                continue
            match = vocab.DEC_CORRECTION_RE.match(
                decision
            ) or vocab.DEC_REVOKE_RE.match(decision)
            if match is None:
                continue
            target = f"{vocab.PREFIX_DEC}{match.group(1)}"
            correction_target[dec["id"]] = target
            corrected_by.setdefault(target, set()).add(dec["id"])
        for dec in decs:
            if dec["id"] not in dec_sources:
                continue
            text = _dec_text(dec, include_alternatives=True)
            for number in loader.ref_numbers(text, vocab.PREFIX_DEC):
                onehop.add(f"{vocab.PREFIX_DEC}{number}")
            target = correction_target.get(dec["id"])
            if target is not None:
                onehop.add(target)
            onehop.update(corrected_by.get(dec["id"], ()))
    return onehop


def _compute_scope(
    index_old: _Index,
    index_new: _Index,
    diff_result: dict[str, Any],
    finding_ids: set[str],
) -> list[str]:
    """S = (finding_ids | changed_ids | cov_changed_tcs | Imp | onehop) ∩ 当前编号。"""
    imp = _direct_impact(index_old, index_new, diff_result)
    onehop = _one_hop(index_old, index_new, diff_result, finding_ids)
    scope = (
        set(finding_ids)
        | set(diff_result["changed_ids"])
        | set(diff_result["cov_changed_tcs"])
        | imp
        | onehop
    ) & index_new.ids
    return _sort_ids(scope)


def _value_text(value: Any) -> str:
    if value is None:
        return vocab.EMPTY_LIST_MARK
    if isinstance(value, str):
        return value
    return json.dumps(value, ensure_ascii=False)


def _trigger_reasons(
    diff_result: dict[str, Any],
    scope: Sequence[str],
    index_new: _Index,
) -> list[str]:
    """按固定顺序判断降级全量三触发器并收集原因。"""
    reasons: list[str] = []
    if diff_result["global_precond_changed"] is True:
        reasons.append(vocab.REROUTE_PRECOND_REASON)

    series_tm = diff_result["series"]["TM"]
    changed_fields = diff_result["changed_fields"]
    added_tm = set(series_tm["added"])
    deleted_tm = set(series_tm["deleted"])
    tm_ids = _sort_ids(
        list(added_tm | deleted_tm | set(series_tm["changed"]))
    )
    for tm_id in tm_ids:
        fields = changed_fields.get(tm_id, {})
        if "model_form" not in fields:
            continue
        change = fields["model_form"]
        before_text = _value_text(change.get("before"))
        after_text = _value_text(change.get("after"))
        if tm_id in added_tm:
            reasons.append(
                f"模型形态发生变化：{tm_id}（新增，model_form={after_text}）"
            )
        elif tm_id in deleted_tm:
            reasons.append(
                f"模型形态发生变化：{tm_id}（删除，原 model_form={before_text}）"
            )
        else:
            reasons.append(
                f"模型形态发生变化：{tm_id}（{before_text} → {after_text}）"
            )

    current_tc_ids = _current_ids(index_new, vocab.PREFIX_TC)
    n_tc = len(current_tc_ids)
    s_tc = len(set(scope) & current_tc_ids)
    threshold = min(
        vocab.REROUTE_TC_LIMIT,
        math.ceil(vocab.REROUTE_TC_RATIO * n_tc),
    )
    if s_tc > threshold:
        reasons.append(
            f"波及 TC 条数 {s_tc} 超过降级阈值 {threshold}"
            f"（min({vocab.REROUTE_TC_LIMIT}, "
            f"ceil({vocab.REROUTE_TC_RATIO:g} × 当前 TC 总数 {n_tc}))）"
        )
    return reasons


_BACKTICK_RUN_RE = re.compile(r"`+")
_STATUS_LABELS = (("added", "新增"), ("deleted", "删除"), ("changed", "修改"))


def _escape_cell(text: str) -> str:
    """表格单元里的 | 转义为 \\|；只用于表格行，不改变代码块原文。"""
    return text.replace("|", "\\|")


def _cell_json(value: Any) -> str:
    """表格单元里的值：None 写（无），否则单行 JSON 文本并转义 |。"""
    if value is None:
        return vocab.EMPTY_LIST_MARK
    return _escape_cell(
        json.dumps(value, ensure_ascii=False, separators=(",", ":"))
    )


def _refs_cell(refs: Any) -> str:
    """coverage_map 表的引用列表单元：null/空写（无），非空用、连接。"""
    if not isinstance(refs, list) or not refs:
        return vocab.EMPTY_LIST_MARK
    return _escape_cell("、".join(str(item) for item in refs))


def _code_block(text: str) -> list[str]:
    """把原文包进代码块；围栏长度大于内容里最长连续反引号且至少 3。"""
    runs = [len(run) for run in _BACKTICK_RUN_RE.findall(text)]
    fence_len = max([3] + [length + 1 for length in runs])
    fence = "`" * fence_len
    body = text.rstrip("\n")
    return [f"{fence}text", body, fence]


def _status_map(diff_result: dict[str, Any]) -> dict[str, str]:
    """由 series 三列表判定每个 changed_id 的状态：新增/删除/修改。"""
    mapping: dict[str, str] = {}
    for data in diff_result.get("series", {}).values():
        for key, label in _STATUS_LABELS:
            for entry_id in data.get(key, []):
                mapping.setdefault(entry_id, label)
    return mapping


def _render_criteria_section(material: _Material) -> list[str]:
    """渲染 ## 判据读取说明：判据路径、必读节、范围、报告结构与工具硬边界。"""
    criteria = str(Path(material.criteria_path).resolve())
    report_path = str(
        (material.out_dir / vocab.REPORT_REREVIEW_MD).resolve()
    )
    first_group = f"{vocab.CRITERIA_GROUP_PREFIX}1"
    last_group = f"{vocab.CRITERIA_GROUP_PREFIX}{vocab.GROUP_COUNT}"
    return [
        vocab.REREVIEW_CRITERIA_SECTION,
        "",
        f"- 判据文件：{criteria}。必读 `{vocab.CRITERIA_TOTAL_HEADING}`、"
        f"`{first_group}` 至 `{last_group}`、`{vocab.REREVIEW_CRITERIA_HEADING}`；"
        f"`{vocab.CRITERIA_OVERALL_HEADING}` 只用于整体审查，不适用于复审。",
        "- 复审范围：只审 `S` 内每个对象，应用 1～8 组全部适用判据；"
        "机械项一律不查不报；`S` 由脚本机械算出，"
        f"旧 `TC` 不进 `S` 与 `{vocab.CHECKED_HEADING}`。",
        f"- 复审报告写到：{report_path}（唯一允许写的文件）；"
        f"按 `{vocab.REREVIEW_CRITERIA_HEADING}` 的四段结构写："
        "`## 上轮不符合项复核`、`## 新引入问题与波及核对不符合项`、"
        f"`## 范围外观察`、最后写 `{vocab.CHECKED_HEADING}`；"
        f"`{vocab.CHECKED_HEADING}` 每行一个 `S` 内完整编号，须覆盖 `S` 全集。",
        "- `R.1-口径`：跨条目口径冲突报在本轮改动 TC 上，"
        "`关联条目` 写对照旧 TC。",
        "- 工具硬边界：只读六个 JSON、依据文件、brief 给定材料、"
        "`review-criteria.md`、源码路径与报告路径；不改六个 JSON 与 git 状态；"
        "不派子代理；不执行被测程序；不运行临时脚本验证被测行为；"
        "只写自己的报告文件。",
    ]


def _render_paths_section(material: _Material) -> list[str]:
    """渲染 ## 材料绝对路径：按设计第 3 项顺序逐行列出绝对路径。"""
    lines = [vocab.REREVIEW_PATHS_SECTION, ""]
    root = Path(material.new_docs.root)
    for name in loader.SIX_FILES:
        lines.append(f"- 六个 JSON（{name}）：{(root / name).resolve()}")
    lines.append(
        f"- 判据文件：{Path(material.criteria_path).resolve()}"
    )
    lines.append(
        f"- findings：{Path(material.findings_path).resolve()}"
    )
    lines.append(
        f"- fix-notes：{Path(material.fix_notes_path).resolve()}"
    )
    lines.append(
        f"- {vocab.DIFF_JSON}："
        f"{(material.out_dir / vocab.DIFF_JSON).resolve()}"
    )
    lines.append(
        f"- {vocab.RULES_TXT}："
        f"{(material.out_dir / vocab.RULES_TXT).resolve()}"
    )
    for path in material.basis_paths:
        lines.append(f"- 测试依据文件（--basis）：{Path(path).resolve()}")
    if material.source_paths:
        for path in material.source_paths:
            lines.append(f"- 源码路径（--src）：{Path(path).resolve()}")
    else:
        lines.append(
            "- 源码路径（--src）："
            "未提供源码路径，对照测试依据审，不因未查源码报不符合"
        )
    if material.user_summary_path is not None:
        lines.append(
            "- 用户输入摘要（--user-summary）："
            f"{Path(material.user_summary_path).resolve()}"
        )
    else:
        lines.append("- 用户输入摘要（--user-summary）：未提供用户输入摘要")
    lines.append(
        f"- {vocab.REPORT_REREVIEW_MD}（唯一可写文件）："
        f"{(material.out_dir / vocab.REPORT_REREVIEW_MD).resolve()}"
    )
    return lines


def _render_diff_section(material: _Material) -> list[str]:
    """渲染 ## changed_fields 差异表 的三个子小节。"""
    diff_result = material.diff_result
    lines = [vocab.REREVIEW_DIFF_SECTION, ""]

    lines.extend(["### 条目字段变化", ""])
    status = _status_map(diff_result)
    changed_fields = diff_result.get("changed_fields", {})
    field_rows: list[str] = []
    for entry_id in diff_result.get("changed_ids", []):
        fields = changed_fields.get(entry_id, {})
        for field in sorted(fields):
            change = fields[field]
            field_rows.append(
                f"| {_escape_cell(entry_id)} "
                f"| {status.get(entry_id, '修改')} "
                f"| {_escape_cell(field)} "
                f"| {_cell_json(change.get('before'))} "
                f"| {_cell_json(change.get('after'))} |"
            )
    if field_rows:
        lines.extend(
            [
                "| 条目 | 变更 | 字段 | 旧值 | 新值 |",
                "|:---|:---|:---|:---|:---|",
            ]
        )
        lines.extend(field_rows)
    else:
        lines.append(vocab.EMPTY_LIST_MARK)
    lines.append("")

    lines.extend(["### coverage_map 变化", ""])
    changed_rows = diff_result.get("coverage_map", {}).get("changed_rows", [])
    if changed_rows:
        lines.extend(
            [
                "| tcov | 旧 tc_refs | 新 tc_refs | 并集 |",
                "|:---|:---|:---|:---|",
            ]
        )
        for row in changed_rows:
            lines.append(
                f"| {_escape_cell(str(row.get('tcov', '')))} "
                f"| {_refs_cell(row.get('before'))} "
                f"| {_refs_cell(row.get('after'))} "
                f"| {_refs_cell(row.get('union'))} |"
            )
    else:
        lines.append(vocab.EMPTY_LIST_MARK)
    lines.append("")

    lines.extend(["### 顶层字段变化", ""])
    preconds = diff_result.get("common_preconditions", {})
    if diff_result.get("global_precond_changed") is True:
        lines.append("common_preconditions：有变化")
        lines.append("")
        lines.append("旧值：")
        lines.extend(_code_block(str(preconds.get("before", ""))))
        lines.append("")
        lines.append("新值：")
        lines.extend(_code_block(str(preconds.get("after", ""))))
    else:
        lines.append("common_preconditions：无变化")
    lines.append("")
    model_trace = diff_result.get("model_trace", {})
    if model_trace.get("changed") is True:
        lines.append("model_trace：有变化")
        lines.append("")
        refs = model_trace.get("changed_tm_refs") or []
        joined = "、".join(str(item) for item in refs)
        lines.append("changed_tm_refs：" + (joined or vocab.EMPTY_LIST_MARK))
    else:
        lines.append("model_trace：无变化")
    return lines


def _render_brief(material: _Material) -> str:
    """渲染复审 brief；本任务写判据说明、材料路径与差异表三节，其余两节占位。"""
    keys_block = [vocab.BRIEF_KEYS_HEADING, ""]
    if material.scope:
        keys_block.extend(material.scope)
    else:
        keys_block.append(vocab.EMPTY_LIST_MARK)
    blocks: list[list[str]] = [
        [vocab.REREVIEW_TITLE],
        _render_criteria_section(material),
        _render_paths_section(material),
        keys_block,
        _render_diff_section(material),
        [vocab.REREVIEW_CONTEXT_SECTION, "", vocab.EMPTY_LIST_MARK],
        [vocab.REREVIEW_SCOPE_SECTION, "", vocab.EMPTY_LIST_MARK],
    ]
    text = "\n\n".join("\n".join(block) for block in blocks) + "\n"
    text = text.replace("\r\n", "\n").replace("\r", "\n")
    return report.safe_text(text)


def _write_text_atomic(path: Path, text: str) -> None:
    """同目录临时文件写出后 os.replace；失败清理临时文件并重抛 OSError。"""
    path = Path(path)
    fd, tmp = tempfile.mkstemp(
        dir=path.parent, prefix=".tcd-", suffix=".tmp"
    )
    try:
        try:
            handle = os.fdopen(fd, "w", encoding="utf-8", newline="\n")
        except BaseException:
            try:
                os.close(fd)
            except OSError:
                pass
            raise
        with handle:
            handle.write(text)
        os.replace(tmp, path)
    except BaseException:
        try:
            os.unlink(tmp)
        except OSError:
            pass
        raise


def _build_material(request: PrepRereviewRequest) -> _Material:
    """按设计第 1～9 步校验、读取、算差异、算 S 并组装 _Material。"""
    root_input = Path(request.root)
    out_input = Path(request.out_dir)
    if not root_input.is_dir():
        raise loader.InputError(f"读不到目录：{root_input}")
    root = root_input.resolve()
    resolved_out = out_input.resolve()
    if resolved_out == root or root in resolved_out.parents:
        raise loader.InputError(f"--out 不能等于或位于产出目录内：{out_input}")
    if out_input.exists():
        if not out_input.is_dir():
            raise loader.InputError(f"--out 不是目录：{out_input}")
    else:
        try:
            out_input.mkdir(parents=True, exist_ok=True)
        except OSError as exc:
            raise loader.InputError(f"创建不了目录：{out_input}（{exc}）")
    out_dir = out_input.resolve()

    rules_path = out_dir / vocab.RULES_TXT
    if not rules_path.is_file():
        raise loader.InputError(
            f"规则文件缺失：{rules_path}（先用 check_docs.py --rules 写出）"
        )

    if not request.basis:
        raise loader.InputError("至少需要一个 --basis 依据文件")
    basis_paths: list[Path] = []
    for raw in request.basis:
        path = Path(raw).resolve()
        _read_text(path)
        basis_paths.append(path)

    source_paths: list[Path] = []
    for raw in request.sources:
        path = Path(raw).resolve()
        if not path.exists():
            raise loader.InputError(f"源码路径不存在：{path}")
        source_paths.append(path)

    user_summary_path: Optional[Path] = None
    if request.user_summary is not None:
        path = Path(request.user_summary).resolve()
        _read_text(path)
        user_summary_path = path

    findings_raw = (
        request.findings
        if request.findings is not None
        else out_dir / vocab.FINDINGS_MD
    )
    findings_path = Path(findings_raw).resolve()
    findings_text = _read_text(findings_path)

    fix_notes_raw = (
        request.fix_notes
        if request.fix_notes is not None
        else out_dir / vocab.FIX_NOTES_MD
    )
    fix_notes_path = Path(fix_notes_raw).resolve()
    _read_text(fix_notes_path)

    criteria_path = CRITERIA_PATH.resolve()
    try:
        criteria_text = _read_text(criteria_path)
    except loader.InputError as exc:
        raise loader.InputError(f"判据文件不可用：{exc}")
    _check_criteria(criteria_text)

    diff_result = diff.compute(root, request.base, "HEAD")
    old_docs = diff.snapshot(root, request.base)
    new_docs = diff.snapshot(root, "HEAD")
    finding_ids = _ids_in_text(findings_text)
    old_index = _index_docs(old_docs)
    new_index = _index_docs(new_docs)
    scope = _compute_scope(old_index, new_index, diff_result, finding_ids)
    return _Material(
        request=request,
        out_dir=out_dir,
        findings_path=findings_path,
        fix_notes_path=fix_notes_path,
        criteria_path=criteria_path,
        diff_result=diff_result,
        scope=tuple(scope),
        old_docs=old_docs,
        new_docs=new_docs,
        old_index=old_index,
        new_index=new_index,
        basis_paths=tuple(basis_paths),
        source_paths=tuple(source_paths),
        user_summary_path=user_summary_path,
    )


def cmd_prep_rereview(request: PrepRereviewRequest) -> int:
    """校验、计算 S 与触发器，写 diff.json 与（未降级时）rereview-brief.md。"""
    try:
        material = _build_material(request)
    except loader.InputError as exc:
        report.emit(f"prep-rereview 输入错误：{exc}")
        return report.EXIT_USAGE

    reasons = _trigger_reasons(
        material.diff_result, material.scope, material.new_index
    )
    brief_text = "" if reasons else _render_brief(material)
    out_dir = material.out_dir
    diff_path = out_dir / vocab.DIFF_JSON
    try:
        report.write_json(diff_path, material.diff_result)
    except OSError as exc:
        report.emit(f"写不了复审材料：{diff_path}（{exc}）")
        return report.EXIT_USAGE

    if reasons:
        report.emit(vocab.REROUTE_TO_FULL_LINE)
        report.emit(vocab.REROUTE_REASONS_HEADING)
        for reason in reasons:
            report.emit("- " + reason)
        return report.EXIT_REROUTE

    brief_path = out_dir / vocab.REREVIEW_BRIEF_MD
    try:
        _write_text_atomic(brief_path, brief_text)
    except OSError as exc:
        report.emit(f"写不了复审材料：{brief_path}（{exc}）")
        return report.EXIT_USAGE

    report.emit(
        f"已生成复审材料：{vocab.DIFF_JSON}、{vocab.REREVIEW_BRIEF_MD}"
        f"（S 共 {len(material.scope)} 键；目录：{out_dir}）"
    )
    return report.EXIT_OK
