"""复审范围 S、降级全量触发器与复审 brief 生成（prep-rereview）。"""

import json
import math
import os
import re
import tempfile
from collections import deque
from dataclasses import dataclass
from decimal import Decimal, InvalidOperation
from pathlib import Path
from typing import Any, Optional, Sequence

from . import brief_tables, diff, loader, report, vocab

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


_WHITESPACE_RE = re.compile(r"\s+")
_MISSING_MARK = "（未找到）"


def _as_dict(value: Any) -> dict[str, Any]:
    return value if isinstance(value, dict) else {}


def _as_list(value: Any) -> list[Any]:
    return value if isinstance(value, list) else []


def _text(value: Any) -> str:
    return value if isinstance(value, str) else ""


def _squash(text: str) -> str:
    """压缩连续空白为一个空格并去首尾。"""
    return _WHITESPACE_RE.sub(" ", text).strip()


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
        f"- 复审范围：只审 `S` 内每个对象，应用 1～{vocab.GROUP_COUNT} 组全部适用判据；"
        "机械项一律不查不报；`S` 由脚本机械算出，"
        f"旧 `TC` 不进 `S` 与 `{vocab.CHECKED_HEADING}`。",
        f"- 复审报告写到：{report_path}（唯一允许写的文件）；"
        f"按 `{vocab.REREVIEW_CRITERIA_HEADING}` 的四段结构写："
        "`## 上轮不符合项复核`、`## 新引入问题与波及核对不符合项`、"
        f"`## 范围外观察`、最后写 `{vocab.CHECKED_HEADING}`；"
        f"`{vocab.CHECKED_HEADING}` 每行一个 `S` 内完整编号，须覆盖 `S` 全集。",
        "- `R.1-口径`：跨条目口径冲突报在本轮改动 TC 上，"
        "`关联条目` 写对照旧 TC；改动锚点口径对照附表只列不在 `S` 内的"
        f"纯对照旧 TC（只读对照），`{vocab.CHECKED_HEADING}` 始终按 `S` "
        "应审键清单填写。",
        "- 判据附件对照表：本 brief 内附的判据附件对照表已给齐全量判据附件与索引"
        "（不按 `S` 裁掉上下文行），供对 `S` 内对象核对对应判据使用，"
        "审查范围仍以 `S` 为准；属于 brief 给定材料，不需也不应去翻旧轮 "
        "`brief-N.md` 顶替。",
        "- 工具硬边界：只用 `Read`/`Grep`/`Glob` 只读六个 JSON、依据文件、"
        "本 brief 给定材料（含本文件内附的判据附件对照表、跨条目上下文表与"
        "改动锚点口径对照附表，附件已给事实优先读附件）、`review-criteria.md` "
        "与派单给定的源码路径；六个 JSON 原文亦可按判据核对；"
        "不改六个 JSON 与 git 状态；不另找旧轮 `brief-N.md`、README 或其它"
        "历史产物顶替 brief 附件；不派子代理；不执行被测程序；"
        "不运行临时脚本验证被测行为；只写自己的报告文件。",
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
    lines.append(
        "- brief 内附判据附件：本 brief 内「判据附件对照表」节已附齐判据点名的"
        "各全量对照表与索引（属于本 brief 给定材料，不需也不应翻旧轮 "
        "brief-N.md 顶替）"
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


def _find_in_list(
    items: Sequence[Any], identifier: str
) -> Optional[dict[str, Any]]:
    for item in items:
        if isinstance(item, dict) and item.get("id") == identifier:
            return item
    return None


def _decimal_of(value: Any) -> Optional[Decimal]:
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        return None
    try:
        return Decimal(str(value))
    except InvalidOperation:
        return None


def _num_text(value: Any) -> str:
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        return _text(value)
    try:
        return format(Decimal(str(value)), "f")
    except InvalidOperation:
        return str(value)


def _variant_of(model: Any) -> Optional[str]:
    """按 model_form 与 strategy.variant 取档位；非法返回 None。

    组合取 strength（且要求 variant 为空串）；分类树取 variant；
    状态转移取合法 variant；其余四门要求 variant 为空串。
    """
    if not isinstance(model, dict):
        return None
    form = model.get("model_form")
    if not isinstance(form, str) or form not in vocab.MODEL_FORMS:
        return None
    strategy = model.get("strategy")
    if not isinstance(strategy, dict):
        return None
    variant = strategy.get("variant")
    if form == "状态转移":
        if isinstance(variant, str) and vocab.STATE_VARIANT_RE.fullmatch(
            variant
        ):
            return variant
        return None
    if form == "分类树":
        if isinstance(variant, str) and variant in vocab.TREE_VARIANTS:
            return variant
        return None
    if form == "组合":
        if not (isinstance(variant, str) and variant == ""):
            return None
        strength = model.get("strength")
        if isinstance(strength, str) and strength in vocab.STRENGTHS:
            return strength
        return None
    if isinstance(variant, str) and variant == "":
        return ""
    return None


def _boundary_points(
    boundary: Any, cls: Any, method: str
) -> list[str]:
    """用 Decimal(str(x)) 计算边界点值（二值/三值规则），返回字符串列表。"""
    boundary_dict = _as_dict(boundary)
    cls_dict = _as_dict(cls)
    low = _decimal_of(cls_dict.get("min"))
    high = _decimal_of(cls_dict.get("max"))
    step = _decimal_of(cls_dict.get("step"))
    if low is None or high is None or step is None:
        return []
    side = boundary_dict.get("side")
    if side == "lower":
        if method == vocab.BOUNDARY_TERTIARY:
            values = [low - step, low, low + step]
        else:
            values = [low, low - step]
    elif side == "upper":
        if method == vocab.BOUNDARY_TERTIARY:
            values = [high - step, high, high + step]
        else:
            values = [high, high + step]
    else:
        return []
    return [format(value, "f") for value in dict.fromkeys(values)]


def _tree_path(
    node: Any, target_id: str
) -> Optional[list[tuple[str, str]]]:
    """沿分类树父链找目标节点，返回 [(节点 id, label), ...]；找不到返回 None。"""
    node_dict = _as_dict(node)
    node_id = node_dict.get("id")
    if not isinstance(node_id, str):
        return None
    label = _text(node_dict.get("label"))
    if node_id == target_id:
        return [(node_id, label)]
    for child in _as_list(node_dict.get("children")):
        sub = _tree_path(child, target_id)
        if sub is not None:
            return [(node_id, label)] + sub
    return None


def _expand_element(model: Any, element_id: str) -> str:
    """按所属 model_form 与档位展开单个元素 id（5-4 设计同规则私有实现）。"""
    model_dict = _as_dict(model)
    form = model_dict.get("model_form")
    if form == "状态转移":
        if _variant_of(model_dict) == vocab.STATE_VARIANT_ALL:
            return f"状态「{element_id}」"
        transition = _find_in_list(
            _as_list(model_dict.get("transitions")), element_id
        )
        if transition is None:
            return f"{element_id}（未找到转换）"
        guard = _text(transition.get("guard")) or "（空）"
        valid = transition.get("valid")
        if valid is True:
            valid_text = "true"
        elif valid is False:
            valid_text = "false"
        else:
            valid_text = "（非布尔值）"
        return (
            f"{element_id}: from={_text(transition.get('from'))}，"
            f"event={_text(transition.get('event'))}，"
            f"guard={guard}，"
            f"to={_text(transition.get('to'))}，"
            f"action={_text(transition.get('action'))}，"
            f"valid={valid_text}"
        )
    if form == "判定表":
        rule = _find_in_list(_as_list(model_dict.get("rules")), element_id)
        if rule is None:
            return f"{element_id}（未找到规则）"
        condition_stubs = [
            stub
            for stub in _as_list(model_dict.get("condition_stubs"))
            if isinstance(stub, dict)
        ]
        action_stubs = [
            stub
            for stub in _as_list(model_dict.get("action_stubs"))
            if isinstance(stub, dict)
        ]
        conditions = _as_dict(rule.get("conditions"))
        actions = _as_dict(rule.get("actions"))
        condition_parts: list[str] = []
        condition_tuple: list[str] = []
        for stub in condition_stubs:
            stub_id = _text(stub.get("id"))
            stub_name = _text(stub.get("name"))
            value = conditions.get(stub_id)
            value_text = value if isinstance(value, str) else "（缺）"
            condition_parts.append(f"{stub_id}/{stub_name}={value_text}")
            condition_tuple.append(value_text)
        action_parts: list[str] = []
        for stub in action_stubs:
            stub_id = _text(stub.get("id"))
            stub_name = _text(stub.get("name"))
            value = actions.get(stub_id)
            value_text = value if isinstance(value, str) else "（缺）"
            action_parts.append(f"{stub_id}/{stub_name}={value_text}")
        reason = _text(rule.get("infeasible_reason")) or "（空）"
        merged = _text(rule.get("merged_note")) or "（空）"
        return (
            f"规则 {element_id}：条件[{'，'.join(condition_parts)}]；"
            f"动作[{'，'.join(action_parts)}]；"
            f"infeasible_reason={reason}；"
            f"merged_note={merged}；"
            f"条件元组=({', '.join(condition_tuple)})"
        )
    if form == "分类树":
        path = _tree_path(model_dict.get("tree"), element_id)
        if path is None:
            return f"{element_id}（未找到节点）"
        return " > ".join(f"{node_id}({label})" for node_id, label in path)
    if form == "等价类":
        cls = _find_in_list(
            _as_list(model_dict.get("classes")), element_id
        )
        if cls is None:
            return f"{element_id}（未找到等价类）"
        return (
            f"{element_id}（{_text(cls.get('kind'))}／"
            f"{_text(cls.get('stage'))}／{_text(cls.get('group'))}）："
            f"{_text(cls.get('condition'))}"
        )
    if form == "组合":
        return element_id
    if form == "边界值":
        boundary = _find_in_list(
            _as_list(model_dict.get("boundaries")), element_id
        )
        if boundary is None:
            return f"{element_id}（未找到边界）"
        class_id = _text(boundary.get("class_id"))
        cls = _find_in_list(_as_list(model_dict.get("classes")), class_id)
        cls_dict = _as_dict(cls)
        method = _text(model_dict.get("boundary_method"))
        points = _boundary_points(boundary, cls_dict, method)
        point_text = ", ".join(points) if points else vocab.EMPTY_LIST_MARK
        return (
            f"{element_id}：param={_text(cls_dict.get('param'))}，"
            f"class={class_id}/{_text(cls_dict.get('name'))}，"
            f"range=[{_num_text(cls_dict.get('min'))}, "
            f"{_num_text(cls_dict.get('max'))}]，"
            f"step={_num_text(cls_dict.get('step'))}，"
            f"side={_text(boundary.get('side'))}，"
            f"value={_num_text(boundary.get('value'))}；"
            f"点值集={{{point_text}}}"
        )
    if form == "场景":
        scenario = _find_in_list(
            _as_list(model_dict.get("scenarios")), element_id
        )
        if scenario is None:
            return f"{element_id}（未找到场景）"
        actors: dict[str, str] = {}
        for actor in _as_list(model_dict.get("actors")):
            if isinstance(actor, dict) and isinstance(actor.get("id"), str):
                actors[actor["id"]] = _text(actor.get("name"))
        steps: dict[str, dict[str, Any]] = {}
        for step in _as_list(model_dict.get("steps")):
            if isinstance(step, dict) and isinstance(step.get("id"), str):
                steps[step["id"]] = step
        step_texts: list[str] = []
        for step_id in _str_list(scenario.get("step_ids")):
            step = steps.get(step_id)
            if step is None:
                step_texts.append(f"{step_id}（未找到步骤）")
                continue
            actor_id = _text(step.get("actor"))
            actor_text = actors.get(actor_id) or actor_id
            step_texts.append(
                f"{step_id}｜{actor_text}：{_text(step.get('action'))}"
            )
        return (
            f"{element_id}（{_text(scenario.get('kind'))}）："
            f"{_text(scenario.get('title'))}；步骤："
            + (
                "；".join(step_texts)
                if step_texts
                else vocab.EMPTY_LIST_MARK
            )
        )
    return f"{element_id}（未知形态）"


def _expand_elements(model: Any, element_ids: Sequence[str]) -> str:
    form = _text(_as_dict(model).get("model_form"))
    expanded = [
        _expand_element(model, element_id) for element_id in element_ids
    ]
    if form == "状态转移" and _variant_of(model) != vocab.STATE_VARIANT_ALL:
        return " → ".join(expanded)
    return "、".join(expanded)


def _expand_tcov(index: _Index, tcov: Any) -> list[str]:
    """展开一条 TCOV：头行、infeasible_reason、trace_refs 与 target_value。"""
    tcov_dict = _as_dict(tcov)
    tcov_id = _text(tcov_dict.get("id"))
    lines = [
        f"{tcov_id}｜{_text(tcov_dict.get('technique'))}｜"
        f"{_text(tcov_dict.get('variant'))}｜"
        f"{_text(tcov_dict.get('description'))}"
    ]
    reason = _text(tcov_dict.get("infeasible_reason"))
    if reason:
        lines.append(f"infeasible_reason：{reason}")
    for ref in _as_list(tcov_dict.get("trace_refs")):
        ref_dict = _as_dict(ref)
        tm_ref = _text(ref_dict.get("tm_ref"))
        element_ids = _str_list(ref_dict.get("element_ids"))
        ids_text = (
            "、".join(element_ids) if element_ids else vocab.EMPTY_LIST_MARK
        )
        model = _find_in_list(index.models, tm_ref)
        if model is None:
            lines.append(f"trace_ref：{tm_ref}（缺失） → {ids_text}")
            continue
        expanded = (
            _expand_elements(model, element_ids) or vocab.EMPTY_LIST_MARK
        )
        lines.append(f"trace_ref：{tm_ref} → {ids_text}：{expanded}")
    target = tcov_dict.get("target_value")
    if target is not None and not isinstance(target, bool):
        lines.append(f"target_value={_num_text(target)}")
    return lines


def _pre_closure(cases: list[Any], tc_id: str) -> list[str]:
    """pre_tc_refs 传递闭包：不含自身、防环，按 TC 数字升序。"""
    edges: dict[str, list[str]] = {}
    for case in cases:
        case_dict = _as_dict(case)
        case_id = case_dict.get("id")
        if isinstance(case_id, str):
            edges[case_id] = _str_list(case_dict.get("pre_tc_refs"))
    visited: set[str] = set()
    queue: deque[str] = deque()
    for ref in edges.get(tc_id, []):
        if ref != tc_id and ref not in visited:
            visited.add(ref)
            queue.append(ref)
    while queue:
        current = queue.popleft()
        for ref in edges.get(current, []):
            if ref != tc_id and ref not in visited:
                visited.add(ref)
                queue.append(ref)
    return _sort_ids(list(visited))


def _tc_summary(case: dict[str, Any]) -> str:
    """TC 摘要行：`TC-x：goal=…；input=…；expected=…`（压缩空白）。"""
    return (
        f"{_text(case.get('id'))}：goal={_squash(_text(case.get('goal')))}；"
        f"input={_squash(_text(case.get('input')))}；"
        f"expected={_squash(_text(case.get('expected')))}"
    )


def _tc_pre_summary(case: dict[str, Any]) -> str:
    """前置 TC 摘要行：`TC-x：goal=…；preconditions=…；input=…；expected=…`。"""
    return (
        f"{_text(case.get('id'))}：goal={_squash(_text(case.get('goal')))}；"
        f"preconditions={_squash(_text(case.get('preconditions')))}；"
        f"input={_squash(_text(case.get('input')))}；"
        f"expected={_squash(_text(case.get('expected')))}"
    )


def _subsection(title: str, body: Sequence[str]) -> list[str]:
    """四级小节：标题、空行、内容（空写（无））、空行。"""
    return [f"#### {title}", ""] + (
        list(body) if body else [vocab.EMPTY_LIST_MARK]
    ) + [""]


def _object_ref_lines(
    items: Sequence[Any], refs: Sequence[str]
) -> list[str]:
    """按引用顺序列完整对象：找到给标签与 JSON 代码块，找不到写（未找到）。"""
    lines: list[str] = []
    for ref in refs:
        obj = _find_in_list(items, ref)
        if obj is None:
            lines.append(f"{ref}{_MISSING_MARK}")
            continue
        if lines:
            lines.append("")
        lines.append(ref)
        lines.append("")
        lines.extend(
            _code_block(json.dumps(obj, ensure_ascii=False, indent=2))
        )
    return lines


def _tcov_ids_for_tc(index: _Index, tc_id: str) -> list[str]:
    """coverage_map 中覆盖该 TC 的 TCOV，按声明顺序去重保序。"""
    result: list[str] = []
    for row in index.coverage_map:
        tcov_id = row.get("tcov")
        if not isinstance(tcov_id, str):
            continue
        if tc_id in _str_list(row.get("tc_refs")) and tcov_id not in result:
            result.append(tcov_id)
    return result


def _tcs_for_tcov(index: _Index, tcov_id: str) -> list[str]:
    """coverage_map 中该 TCOV 对应的 TC，按声明顺序去重保序。"""
    result: list[str] = []
    for row in index.coverage_map:
        if row.get("tcov") != tcov_id:
            continue
        for tc_id in _str_list(row.get("tc_refs")):
            if tc_id not in result:
                result.append(tc_id)
    return result


def _current_dec_map(index: _Index) -> dict[str, dict[str, Any]]:
    return {dec["id"]: dec for dec in _current_decs(index)}


def _dec_line(dec: dict[str, Any]) -> str:
    """相关 DEC 摘录行：`DEC-n｜step｜decision｜rationale`（压缩空白）。"""
    return (
        f"{_text(dec.get('id'))}｜{_squash(_text(dec.get('step')))}｜"
        f"{_squash(_text(dec.get('decision')))}｜"
        f"{_squash(_text(dec.get('rationale')))}"
    )


def _dec_ref_line(dec: dict[str, Any]) -> str:
    """DEC 关联行：`DEC-n｜decision`（压缩空白）。"""
    return (
        f"{_text(dec.get('id'))}｜{_squash(_text(dec.get('decision')))}"
    )


def _dec_mention_lines(index: _Index, tc_id: str) -> list[str]:
    """decision/alternatives/rationale 提到该 TC 的当前 DEC 摘录。"""
    tail = tc_id[len(vocab.PREFIX_TC):]
    if not tail.isdigit():
        return []
    number = int(tail)
    dec_map = _current_dec_map(index)
    lines: list[str] = []
    for dec_id in _sort_ids(list(dec_map)):
        text = _dec_text(dec_map[dec_id], include_alternatives=True)
        if number in loader.ref_numbers(text, vocab.PREFIX_TC):
            lines.append(_dec_line(dec_map[dec_id]))
    return lines


def _render_tc_context(
    index: _Index, tc_id: str, case: Optional[dict[str, Any]]
) -> list[str]:
    case_dict = _as_dict(case)
    lines = _subsection(
        "引用的 DATA 原文",
        _object_ref_lines(
            index.data_items, _str_list(case_dict.get("data_refs"))
        ),
    )
    lines.extend(
        _subsection(
            "引用的 ENV 原文",
            _object_ref_lines(
                index.environment_items,
                _str_list(case_dict.get("env_refs")),
            ),
        )
    )
    closure_lines: list[str] = []
    for ref in _pre_closure(index.cases, tc_id):
        ref_case = _find_in_list(index.cases, ref)
        if ref_case is None:
            closure_lines.append(f"{ref}{_MISSING_MARK}")
        else:
            closure_lines.append(_tc_pre_summary(ref_case))
    lines.extend(
        _subsection("pre_tc_refs 传递闭包前置 TC 摘要", closure_lines)
    )
    tcov_lines: list[str] = []
    for tcov_id in _tcov_ids_for_tc(index, tc_id):
        tcov = _find_in_list(index.tcovs, tcov_id)
        if tcov is None:
            tcov_lines.append(f"{tcov_id}{_MISSING_MARK}")
            continue
        if tcov_lines:
            tcov_lines.append("")
        tcov_lines.append(tcov_id)
        tcov_lines.append("")
        tcov_lines.extend(
            _code_block(json.dumps(tcov, ensure_ascii=False, indent=2))
        )
        tcov_lines.append("")
        tcov_lines.extend(_expand_tcov(index, tcov))
    lines.extend(_subsection("覆盖的 TCOV 与模型元素展开", tcov_lines))
    host_lines: list[str] = []
    for proc in index.procedures:
        proc_id = _text(proc.get("id"))
        for position, ref in enumerate(
            _str_list(proc.get("ordered_tc_refs")), start=1
        ):
            if ref != tc_id:
                continue
            if host_lines:
                host_lines.append("")
            host_lines.append(f"{proc_id}｜位次：{position}")
            host_lines.append("")
            host_lines.extend(
                _code_block(json.dumps(proc, ensure_ascii=False, indent=2))
            )
    lines.extend(_subsection("所在 TP 信息", host_lines))
    lines.extend(
        _subsection("相关 DEC 摘录", _dec_mention_lines(index, tc_id))
    )
    return lines


def _render_tcov_context(
    index: _Index, tcov_id: str, tcov: Optional[dict[str, Any]]
) -> list[str]:
    if tcov is None:
        expand_lines = [f"{tcov_id}{_MISSING_MARK}"]
    else:
        expand_lines = _expand_tcov(index, tcov)
    lines = _subsection("trace_refs 元素展开", expand_lines)
    tc_lines: list[str] = []
    for tc_id in _tcs_for_tcov(index, tcov_id):
        case = _find_in_list(index.cases, tc_id)
        if case is None:
            tc_lines.append(f"{tc_id}{_MISSING_MARK}")
        else:
            tc_lines.append(_tc_summary(case))
    lines.extend(_subsection("覆盖它的 TC 摘要", tc_lines))
    return lines


def _render_tp_context(
    index: _Index, proc: Optional[dict[str, Any]]
) -> list[str]:
    proc_dict = _as_dict(proc)
    tc_lines: list[str] = []
    for tc_id in _str_list(proc_dict.get("ordered_tc_refs")):
        case = _find_in_list(index.cases, tc_id)
        if case is None:
            tc_lines.append(f"{tc_id}{_MISSING_MARK}")
        else:
            tc_lines.append(_tc_summary(case))
    lines = _subsection("下辖 TC 摘要", tc_lines)
    lines.extend(
        _subsection(
            "引用的 DATA 原文",
            _object_ref_lines(
                index.data_items, _str_list(proc_dict.get("data_refs"))
            ),
        )
    )
    lines.extend(
        _subsection(
            "引用的 ENV 原文",
            _object_ref_lines(
                index.environment_items,
                _str_list(proc_dict.get("env_refs")),
            ),
        )
    )
    return lines


def _render_data_env_context(
    index: _Index, item_id: str, ref_key: str
) -> list[str]:
    tc_ids = _sort_ids(
        list(
            dict.fromkeys(
                case["id"]
                for case in index.cases
                if item_id in _str_list(case.get(ref_key))
            )
        )
    )
    tc_lines: list[str] = []
    for tc_id in tc_ids:
        case = _find_in_list(index.cases, tc_id)
        if case is not None:
            tc_lines.append(_tc_summary(case))
    tp_ids: list[str] = []
    for proc in index.procedures:
        proc_id = _text(proc.get("id"))
        if proc_id and item_id in _str_list(proc.get(ref_key)):
            if proc_id not in tp_ids:
                tp_ids.append(proc_id)
    tp_lines = ["、".join(tp_ids)] if tp_ids else []
    lines = _subsection("引用它的 TC 摘要", tc_lines)
    lines.extend(_subsection("引用它的 TP 编号", tp_lines))
    return lines


def _render_tm_context(index: _Index, tm_id: str) -> list[str]:
    lines: list[str] = []
    for tcov in index.tcovs:
        if tm_id not in _trace_tm_refs(tcov):
            continue
        tcov_id = _text(tcov.get("id"))
        if lines:
            lines.append("")
        lines.append(tcov_id)
        lines.append("")
        lines.extend(
            _code_block(json.dumps(tcov, ensure_ascii=False, indent=2))
        )
        lines.append("")
        lines.extend(_expand_tcov(index, tcov))
    return _subsection("引用它的 TCOV 与展开", lines)


def _render_dec_context(index: _Index, dec_id: str) -> list[str]:
    dec_map = _current_dec_map(index)
    adjacent: set[str] = set()
    dec = dec_map.get(dec_id)
    if dec is not None:
        decision = _text(dec.get("decision"))
        match = vocab.DEC_CORRECTION_RE.match(
            decision
        ) or vocab.DEC_REVOKE_RE.match(decision)
        if match is not None:
            target = f"{vocab.PREFIX_DEC}{match.group(1)}"
            if target in dec_map and target != dec_id:
                adjacent.add(target)
    for other_id, other in dec_map.items():
        decision = _text(other.get("decision"))
        match = vocab.DEC_CORRECTION_RE.match(
            decision
        ) or vocab.DEC_REVOKE_RE.match(decision)
        if match is None:
            continue
        target = f"{vocab.PREFIX_DEC}{match.group(1)}"
        if target == dec_id and other_id != dec_id:
            adjacent.add(other_id)
    adjacent_lines = [
        _dec_ref_line(dec_map[did]) for did in _sort_ids(list(adjacent))
    ]

    mentioned: set[str] = set()
    if dec is not None:
        numbers = loader.ref_numbers(
            _dec_text(dec, include_alternatives=True), vocab.PREFIX_DEC
        )
        for number in numbers:
            candidate = f"{vocab.PREFIX_DEC}{number}"
            if candidate in dec_map:
                mentioned.add(candidate)
    mention_lines = [
        _dec_ref_line(dec_map[did]) for did in _sort_ids(list(mentioned))
    ]
    lines = _subsection("订正链直接相邻 DEC", adjacent_lines)
    lines.extend(_subsection("文本提及的 DEC", mention_lines))
    return lines


def _render_context_entry(index: _Index, entry_id: str) -> list[str]:
    lines = [f"### {entry_id}", ""]
    raw = index.raw_by_id.get(entry_id)
    if raw is None:
        lines.append(_MISSING_MARK)
    else:
        lines.extend(
            _code_block(json.dumps(raw, ensure_ascii=False, indent=2))
        )
    lines.append("")
    if entry_id.startswith(vocab.PREFIX_TCOV):
        lines.extend(
            _render_tcov_context(
                index, entry_id, _find_in_list(index.tcovs, entry_id)
            )
        )
    elif entry_id.startswith(vocab.PREFIX_TC):
        lines.extend(
            _render_tc_context(
                index, entry_id, _find_in_list(index.cases, entry_id)
            )
        )
    elif entry_id.startswith(vocab.PREFIX_TP):
        lines.extend(
            _render_tp_context(
                index, _find_in_list(index.procedures, entry_id)
            )
        )
    elif entry_id.startswith(vocab.PREFIX_DATA):
        lines.extend(
            _render_data_env_context(index, entry_id, "data_refs")
        )
    elif entry_id.startswith(vocab.PREFIX_ENV):
        lines.extend(
            _render_data_env_context(index, entry_id, "env_refs")
        )
    elif entry_id.startswith(vocab.PREFIX_TM):
        lines.extend(_render_tm_context(index, entry_id))
    elif entry_id.startswith(vocab.PREFIX_DEC):
        lines.extend(_render_dec_context(index, entry_id))
    while lines and lines[-1] == "":
        lines.pop()
    return lines


def _render_context_section(material: _Material) -> list[str]:
    """渲染 ## 跨条目上下文表：按 S 逐条列原文与类型对应的直接关联上下文。"""
    lines = [vocab.REREVIEW_CONTEXT_SECTION, ""]
    if not material.scope:
        lines.append(vocab.EMPTY_LIST_MARK)
        return [report.safe_text(line) for line in lines]
    index = material.new_index
    for position, entry_id in enumerate(material.scope):
        if position:
            lines.append("")
        lines.extend(_render_context_entry(index, entry_id))
    return [report.safe_text(line) for line in lines]


# 改动锚点口径对照附表：特征提取正则（与 5-4 特征同口径）。
_SCOPE_CMD_RE = re.compile(r"^[A-Za-z][A-Za-z0-9_.-]*$")
_SCOPE_FLAG_RE = re.compile(r"(?:^|\s)--?[A-Za-z][\w-]*")
_SCOPE_EXIT_RES = (
    re.compile(r"退出码[为是]?\s*(\d+)"),
    re.compile(r"exit(?:\s+code)?\s*[=:]?\s*(\d+)"),
    re.compile(r"exit\s+(\d+)"),
)
_SCOPE_ERROR_CODE_RE = re.compile(r"\b[A-Z][A-Z0-9_]{2,}\b")
_SCOPE_LITERAL_RES = tuple(
    re.compile(pattern) for pattern in vocab.LITERAL_PATTERNS
)


@dataclass(frozen=True)
class _TcFeatures:
    """一个当前 TC 的七项字面特征；只在内存中使用，不序列化。"""

    tc_id: str
    command: str
    flags: tuple[str, ...]
    data_refs: tuple[str, ...]
    exit_codes: tuple[str, ...]
    error_codes: tuple[str, ...]
    literals: tuple[str, ...]
    tm_ids: tuple[str, ...]


def _positional_unique(
    matches: Sequence[tuple[int, str]],
) -> tuple[str, ...]:
    """按出现位置排序去重保序；空串忽略。"""
    seen: set[str] = set()
    result: list[str] = []
    for _position, value in sorted(matches, key=lambda item: item[0]):
        if not value or value in seen:
            continue
        seen.add(value)
        result.append(value)
    return tuple(result)


def _tc_features(index: _Index, tc: Any) -> _TcFeatures:
    """提取当前 TC 的七项字面特征：命令主词、旗标、data_refs、退出码、
    错误码、引号字面量、所属 TM。"""
    tc_dict = _as_dict(tc)
    tc_id = _text(tc_dict.get("id"))
    input_text = _text(tc_dict.get("input"))
    expected = _text(tc_dict.get("expected"))

    command = ""
    for token in _squash(input_text).split(" "):
        if token and _SCOPE_CMD_RE.fullmatch(token):
            command = token
            break
    flags = tuple(
        sorted({match.strip() for match in _SCOPE_FLAG_RE.findall(input_text)})
    )
    data_refs = tuple(dict.fromkeys(_str_list(tc_dict.get("data_refs"))))
    exit_codes = _positional_unique(
        [
            (match.start(), match.group(1))
            for pattern in _SCOPE_EXIT_RES
            for match in pattern.finditer(expected)
        ]
    )
    error_codes = _positional_unique(
        [
            (match.start(), match.group(0))
            for match in _SCOPE_ERROR_CODE_RE.finditer(expected)
        ]
    )
    literals = _positional_unique(
        [
            (match.start(), match.group(0)[1:-1])
            for pattern in _SCOPE_LITERAL_RES
            for match in pattern.finditer(expected)
        ]
    )
    tm_refs: set[str] = set()
    for tcov_id in _tcov_ids_for_tc(index, tc_id):
        tcov = _find_in_list(index.tcovs, tcov_id)
        if tcov is not None:
            tm_refs.update(_trace_tm_refs(tcov))
    return _TcFeatures(
        tc_id=tc_id,
        command=command,
        flags=flags,
        data_refs=data_refs,
        exit_codes=exit_codes,
        error_codes=error_codes,
        literals=literals,
        tm_ids=tuple(_sort_ids(list(tm_refs))),
    )


def _current_tc_cases(index: _Index) -> list[dict[str, Any]]:
    """全库当前 TC 条目（合法 TC 编号，同 id 先出现者为准，数字升序）。"""
    seen: set[str] = set()
    cases: list[dict[str, Any]] = []
    for case in index.cases:
        case_id = case.get("id")
        if not isinstance(case_id, str) or case_id in seen:
            continue
        if not case_id.startswith(vocab.PREFIX_TC):
            continue
        if case_id not in index.ids:
            continue
        seen.add(case_id)
        cases.append(case)
    cases.sort(key=lambda item: _id_sort_key(item["id"]))
    return cases


def _scope_basis(index: _Index, diff_result: dict[str, Any]) -> list[str]:
    """基准 TC：当前 TC 中 changed_fields 含 input/expected 或属 cov_changed_tcs。"""
    changed_fields = diff_result.get("changed_fields", {})
    cov_changed = set(diff_result.get("cov_changed_tcs", []))
    basis: list[str] = []
    for tc_id in _current_ids(index, vocab.PREFIX_TC):
        fields = changed_fields.get(tc_id, {})
        if tc_id in cov_changed or "input" in fields or "expected" in fields:
            basis.append(tc_id)
    return _sort_ids(basis)


def _match_reasons(base: _TcFeatures, other: _TcFeatures) -> list[str]:
    """按 data_refs 交集、旗标交集、同 TM 且代码交集的固定顺序判命中。"""
    reasons: list[str] = []

    other_data = set(other.data_refs)
    shared_data = list(
        dict.fromkeys(ref for ref in base.data_refs if ref in other_data)
    )
    if shared_data:
        reasons.append("data_refs 交集：" + "、".join(shared_data))

    other_flags = set(other.flags)
    shared_flags = [flag for flag in base.flags if flag in other_flags]
    if shared_flags:
        reasons.append("旗标交集：" + "、".join(shared_flags))

    common_tm = set(base.tm_ids) & set(other.tm_ids)
    if common_tm:
        exit_shared = sorted(
            set(base.exit_codes) & set(other.exit_codes),
            key=lambda value: (int(value), value),
        )
        error_shared = sorted(
            set(base.error_codes) & set(other.error_codes)
        )
        codes = list(dict.fromkeys(list(exit_shared) + error_shared))
        if codes:
            tm_text = _sort_ids(list(common_tm))[0]
            reasons.append(
                f"同 TM={tm_text} 且代码交集：" + "、".join(codes)
            )
    return reasons


def _scope_feature_lines(features: _TcFeatures) -> list[str]:
    """渲染一条基准 TC 的七项特征；列表空写（无）。"""

    def joined(values: tuple[str, ...]) -> str:
        return "、".join(values) if values else vocab.EMPTY_LIST_MARK

    return [
        "- 命令主词：" + (features.command or vocab.EMPTY_LIST_MARK),
        "- 旗标：" + joined(features.flags),
        "- data_refs：" + joined(features.data_refs),
        "- 退出码：" + joined(features.exit_codes),
        "- 错误码：" + joined(features.error_codes),
        "- 引号字面量：" + joined(features.literals),
        "- 所属 TM：" + joined(features.tm_ids),
    ]


def _render_scope_other(
    other: dict[str, Any], reasons: Sequence[str]
) -> list[str]:
    """渲染一条对照 TC：命中特征与 id/input/preconditions/expected 原文。"""
    other_id = _text(other.get("id"))
    lines = [
        f"#### 对照 {other_id}",
        "",
        "命中特征：" + "；".join(reasons),
    ]
    for field in ("id", "input", "preconditions", "expected"):
        value = other_id if field == "id" else _text(other.get(field))
        lines.extend(["", f"{field}：", ""])
        lines.extend(_code_block(value))
    return lines


def _render_scope_section(material: _Material) -> list[str]:
    """渲染 ## 改动锚点口径对照附表：附注、基准特征与只读对照 TC。"""
    lines = [vocab.REREVIEW_SCOPE_SECTION, "", vocab.REREVIEW_SCOPE_NOTE, ""]
    index = material.new_index
    basis = _scope_basis(index, material.diff_result)
    if not basis:
        lines.append(vocab.EMPTY_LIST_MARK)
        return [report.safe_text(line) for line in lines]
    tc_cases = _current_tc_cases(index)
    features = {case["id"]: _tc_features(index, case) for case in tc_cases}
    scope_set = set(material.scope)
    for position, tc_id in enumerate(basis):
        if position:
            lines.append("")
        lines.append(f"### {tc_id}")
        lines.append("")
        base_features = features.get(tc_id)
        if base_features is None:
            base_features = _tc_features(index, {"id": tc_id})
        lines.extend(_scope_feature_lines(base_features))
        matched: list[list[str]] = []
        for other in tc_cases:
            other_id = other["id"]
            if other_id == tc_id or other_id in scope_set:
                continue
            reasons = _match_reasons(base_features, features[other_id])
            if not reasons:
                continue
            matched.append(_render_scope_other(other, reasons))
        if not matched:
            lines.append("")
            lines.append(vocab.EMPTY_LIST_MARK)
        for block_lines in matched:
            lines.append("")
            lines.extend(block_lines)
    return [report.safe_text(line) for line in lines]


def _render_rereview_dec_changes(
    material: _Material, ctx: Any
) -> list[str]:
    """渲染 8.1-③a 所需本轮新增/本轮修改 DEC 清单（相对 FIX_BASE）。"""
    diff_result = material.diff_result
    series = diff_result.get("series")
    dec_series = series.get("DEC") if isinstance(series, dict) else None
    base_rev = diff_result.get("base_rev")
    base_text = (
        str(base_rev) if isinstance(base_rev, str) else material.request.base
    )
    lines = [
        "### 本轮新增/本轮修改的 DEC 清单",
        "判据引用名：本轮新增/本轮修改的 DEC（判据 8.1-③a）",
        "",
        f"- FIX_BASE（相对基线 base_rev）：{base_text}，对照目标为 HEAD 当前快照",
    ]
    lines.extend(brief_tables.dec_change_list_lines(ctx, dec_series))
    lines.append(
        "- 8.1-③a 复审修复轮核对「本轮新增 model_decisions」与「本轮修改 user_decisions」"
        "两项（相对 FIX_BASE）；补充两项按同一 diff 的 added/changed 与当前所属数组列出，空写「无」。"
    )
    return lines


def _render_rereview_user_summary(material: _Material) -> list[str]:
    """渲染复审 brief 内附用户输入摘要（供 4.1 豁免与 8.1-② 核对）。"""
    lines = [
        "### 用户输入摘要",
        "判据引用名：brief 所附用户输入摘要（判据用户确认豁免与 8.1-②）",
        "",
    ]
    path = material.user_summary_path
    if path is None:
        lines.append(
            "未附用户输入摘要文本（判据 8.1-②：brief 未给可用用户输入摘要时，"
            "不因无法核实 source 或用户原话本身报不符合）"
        )
        return lines
    try:
        text = _read_text(path)
    except loader.InputError:
        lines.append(
            f"摘要文件当前读取失败：{Path(path).resolve()}"
            "（按未给可用用户输入摘要处理，判据 8.1-② 不因无法核实原话本身报不符合）"
        )
        return lines
    lines.append(f"- 摘要文件路径：{Path(path).resolve()}")
    lines.append("")
    lines.extend(_code_block(text))
    return lines


def _render_attachments_section(material: _Material) -> list[str]:
    """渲染 ## 判据附件对照表：全量内附判据点名依赖的全部附件表与索引。

    所有附件默认给全量版本（不按 S 裁剪上下文行），供对 S 内对象核对判据；
    放在 ## reconcile 应审键清单 之前，不影响对账键解析。
    """
    ctx = brief_tables.build_context(material.new_docs)
    label = brief_tables.label_section
    sections: list[list[str]] = [
        label(
            brief_tables.risk_variant_table_section(ctx),
            "有档位三门模型选档对照表",
            "判据 5.4；脚本内小节名为 有档位模型选档对照表",
        ),
        label(
            brief_tables.risk_dec_tail_section(ctx),
            "选档 DEC 订正链末端文本",
            "判据 5.4；含订正链末端 decision 与 rationale",
        ),
        label(
            brief_tables.technique_combo_section(ctx),
            "全方案技术组合结构表",
            "判据 5.5；判据中「备料中的全方案技术组合结构表」即本表",
        ),
        label(
            brief_tables.model_trace_expand_section(ctx),
            "展开对照（5.5 全方案技术组合结构表与展开对照）",
            "判据 5.5 中「展开对照」对应本小节模型摘要与全部 TCOV 元素展开",
        ),
        label(
            brief_tables.tcov_relation_table_section(ctx),
            "TCOV 与模型 trace_refs 关系对照（5.5 辅助）",
            "按 TCOV 汇总 tm_refs 与 model_forms，供核对模型间组合关系",
        ),
        label(
            brief_tables.tp_tc_context_section(ctx),
            "`TP-TC` 汇总表、`host_tps`（TP-TC 汇总表与 host_tps）",
            "判据 7.2-a、7.2-c；对应全量备料 g7-tp-tc-context，TP 行亦含 direct_successors",
        ),
        label(
            brief_tables.tp_successor_precondition_section(ctx),
            "direct_successors 与后继首条前置（判据 7.1-a ②）",
            "含后继 TP 首条 TC 的 preconditions 与后继 TP 的 startup，并供 7.3-a ② 跨 TP 末位紧邻后继前置推演",
        ),
        label(
            brief_tables.pre_ref_candidates_section(ctx),
            "备料候选分句（判据 7.1-a ②）",
            "判据「备料候选分句含否定词是刻意保留的」对应本小节 g7-pre-ref-candidates",
        ),
        label(
            brief_tables.tp_pair_matrix_section(ctx),
            "跨 TP 两两条件对照（7.1-a、7.3-a relation 顺序参考）",
            "脚本小节名 g7-tp-pair-matrix",
        ),
        label(
            brief_tables.data_reset_pairs_section(ctx),
            "`g7-data-reset-pairs` 后继对照表",
            "判据 7.3-a ②；TP 内紧邻下一条 TC 的 preconditions 在本表，TP 末位跨 TP 后继首条 preconditions 见上方「TP 直接后继与后继首条前置表」",
        ),
        label(
            brief_tables.data_env_ref_diff_section(
                ctx,
                (),
                warn_note=(
                    "（复审 brief 未复算机械 warn.txt，本附注段不适用；"
                    "判据 7.3-c 以差集表与原分句为准、不以 warn 清单本身报不符合）"
                ),
            ),
            "`g7-data-env-ref-diff` 差集表与原分句",
            "判据 7.3-c ③；含 M - R 差集与原分句",
        ),
        label(
            brief_tables.env_and_step0_section(ctx),
            "`step=\"第 0 步\"` 的 DEC 与 ENV 清单（判据 7.3-b ②）",
            "判据「brief 附 step=第 0 步 的 DEC」对应本节第 0 步 DEC",
        ),
        label(
            brief_tables.chain_section(ctx),
            "订正链末端对照表",
            "判据 8.1-①b、8.1-③b；brief 订正链末端对照表即本表",
        ),
        label(
            brief_tables.reverse_section(ctx),
            "反向提及索引",
            "判据 8.1-③b；判据中的「反向提及索引」即本表（脚本小节名 DEC 文本互提反向索引）",
        ),
        label(
            brief_tables.dec_full_table_section(ctx),
            "全部 DEC 原文与全部后续 DEC（判据 8.1、5.4）",
            "含每条 DEC 的 source、decision、rationale、alternatives，供核对全部后续 DEC 与 source",
        ),
        _render_rereview_dec_changes(material, ctx),
        brief_tables.label_section(
            brief_tables.combo_boundary_hint_section(ctx),
            "Decimal 边界点集与合并参数参考（判据 6.1）",
            "判据 6.1 提到的边界点集与组合约束参考提示，只作提示不作硬判依据",
        ),
        _render_rereview_user_summary(material),
    ]
    lines = [
        vocab.REREVIEW_ATTACHMENTS_SECTION,
        "",
        "本表内附各表均为当前六个 JSON 的全量版本（不按 `S` 裁剪上下文行），"
        "供对 `S` 内对象核对对应判据使用，审查范围仍以 `S` 为准；"
        "各表属于本 brief 给定材料，附件已提供事实优先读附件，"
        "不需也不应去翻旧轮 `brief-N.md` 顶替。",
    ]
    for section in sections:
        lines.append("")
        lines.extend(section)
    return [report.safe_text(line) for line in lines]


def _render_brief(material: _Material) -> str:
    """渲染复审 brief：判据说明、材料路径、判据附件、键清单、差异、上下文与口径附表。"""
    keys_block = [vocab.BRIEF_KEYS_HEADING, ""]
    if material.scope:
        keys_block.extend(material.scope)
    else:
        keys_block.append(vocab.EMPTY_LIST_MARK)
    blocks: list[list[str]] = [
        [vocab.REREVIEW_TITLE],
        _render_criteria_section(material),
        _render_paths_section(material),
        _render_attachments_section(material),
        keys_block,
        _render_diff_section(material),
        _render_context_section(material),
        _render_scope_section(material),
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
