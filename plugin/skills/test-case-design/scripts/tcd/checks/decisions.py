"""决策依据检查：alternatives 空壳与雷同、step/source 归属、B20 固定句式与 B27 只增不改。"""

import json
import subprocess
from pathlib import Path
from typing import Any, Iterator, Optional

from .. import loader, report, vocab
from . import _shared

_DEC_ARRAYS = ("user_decisions", "model_decisions")
_DEC_FIELDS = ("id", "step", "decision", "alternatives", "rationale", "source")


def run(
    docs: loader.Docs,
    rep: report.Report,
    baseline: Optional[list[Any]],
) -> None:
    """依次查 B13、B15、B27（给出基线时）、B20 第 1 条与第 2 条。"""
    raw = docs.raw(loader.FILE_DECISION)
    _check_alternatives_and_step(raw, rep)
    if baseline is not None:
        _check_append_only(raw, baseline, rep)
    _check_decision_ranges(raw, rep)
    for entry in _shared.decision_tails(docs):
        _check_decision_order(docs, entry, rep)


def _iter_decision_items(raw: Any) -> Iterator[tuple[str, int, dict]]:
    """按 user_decisions 后 model_decisions 的顺序产出字典元素对象。"""
    if not isinstance(raw, dict):
        return
    for array_name in _DEC_ARRAYS:
        items = raw.get(array_name)
        if not isinstance(items, list):
            continue
        for index, item in enumerate(items):
            if isinstance(item, dict):
                yield array_name, index, item


def _entry_id(item: dict) -> str:
    value = item.get("id")
    return value if isinstance(value, str) else ""


def _check_alternatives_and_step(raw: Any, rep: report.Report) -> None:
    for array_name, index, item in _iter_decision_items(raw):
        entry_id = _entry_id(item)
        base_path = f"{array_name}[{index}]"
        _check_alternatives(item, entry_id, base_path, rep)
        _check_step_and_source(item, array_name, entry_id, base_path, rep)


def _check_alternatives(
    item: dict, entry_id: str, base_path: str, rep: report.Report
) -> None:
    alternatives = item.get("alternatives")
    if not isinstance(alternatives, str):
        return
    alt = alternatives.strip()
    if alt == "":
        return
    if alt in vocab.DEC_ALTERNATIVES_SHELL:
        rep.err(
            loader.FILE_DECISION,
            entry_id,
            f"{base_path}.alternatives",
            vocab.RULE_ALT_SHELL,
            f"alternatives 只写了「{alt}」，要写当时考虑过的其他做法",
        )
        return
    decision = item.get("decision")
    if isinstance(decision, str) and alt == decision.strip():
        rep.err(
            loader.FILE_DECISION,
            entry_id,
            f"{base_path}.alternatives",
            vocab.RULE_ALT_SHELL,
            "alternatives 与 decision 一字不差，要写其他做法与为什么不取",
        )


def _check_step_and_source(
    item: dict,
    array_name: str,
    entry_id: str,
    base_path: str,
    rep: report.Report,
) -> None:
    step = item.get("step")
    if isinstance(step, str) and vocab.DEC_STEP_RE.fullmatch(step) is None:
        rep.err(
            loader.FILE_DECISION,
            entry_id,
            f"{base_path}.step",
            vocab.RULE_DEC_STEP_SOURCE,
            f"step 要写成「第 N 步」（N 为 0 到 6），实际是「{step}」",
        )
    source = item.get("source")
    if not isinstance(source, str) or source not in vocab.DEC_SOURCES:
        return
    if array_name == "user_decisions":
        if source != vocab.DEC_USER_SOURCE:
            rep.err(
                loader.FILE_DECISION,
                entry_id,
                f"{base_path}.source",
                vocab.RULE_DEC_STEP_SOURCE,
                "user_decisions 的 source 必须是「用户给的」",
            )
    elif source not in vocab.DEC_MODEL_SOURCES:
        rep.err(
            loader.FILE_DECISION,
            entry_id,
            f"{base_path}.source",
            vocab.RULE_DEC_STEP_SOURCE,
            "model_decisions 的 source 只能是「技能定的」或「从测试项推的」",
        )


def _check_append_only(
    raw: Any, baseline: list[Any], rep: report.Report
) -> None:
    if not isinstance(raw, dict):
        return
    current_items = raw.get("model_decisions")
    if not isinstance(current_items, list):
        return
    current_by_id: dict[str, tuple[int, dict]] = {}
    for index, item in enumerate(current_items):
        if isinstance(item, dict) and isinstance(item.get("id"), str):
            if item["id"] not in current_by_id:
                current_by_id[item["id"]] = (index, item)
    for base_item in baseline:
        if not isinstance(base_item, dict):
            continue
        dec_id = base_item.get("id")
        if not isinstance(dec_id, str):
            continue
        found = current_by_id.get(dec_id)
        if found is None:
            rep.err(
                loader.FILE_DECISION,
                dec_id,
                "model_decisions",
                vocab.RULE_APPEND_ONLY,
                f"model_decisions 里的 {dec_id} 在当前文件中不见了；"
                "只增不改，旧条目不能删除",
            )
            continue
        index, current = found
        changed_fields = [
            name
            for name in _DEC_FIELDS
            if not _shared.json_same(current.get(name), base_item.get(name))
        ]
        if changed_fields:
            joined = "、".join(changed_fields)
            rep.err(
                loader.FILE_DECISION,
                dec_id,
                f"model_decisions[{index}]",
                vocab.RULE_APPEND_ONLY,
                f"model_decisions 里的 {dec_id} 被改动了（字段：{joined}）；"
                "只增不改，请新增以「订正 DEC-<n>：」或「撤销 DEC-<n>：」起头的条目",
            )


def _check_decision_ranges(raw: Any, rep: report.Report) -> None:
    for array_name, index, item in _iter_decision_items(raw):
        decision = item.get("decision")
        if not isinstance(decision, str):
            continue
        entry_id = _entry_id(item)
        field = f"{array_name}[{index}].decision"
        for match in vocab.DEC_RANGE_COUNT_BEFORE.finditer(decision):
            _report_range_count(
                rep,
                entry_id,
                field,
                vocab.PREFIX_TC,
                int(match.group(2)),
                int(match.group(3)),
                int(match.group(1)),
            )
        for match in vocab.DEC_RANGE_COUNT_AFTER.finditer(decision):
            _report_range_count(
                rep,
                entry_id,
                field,
                vocab.PREFIX_TC,
                int(match.group(1)),
                int(match.group(2)),
                int(match.group(3)),
            )
        for match in vocab.DEC_RANGE_DATA_AFTER.finditer(decision):
            _report_range_count(
                rep,
                entry_id,
                field,
                vocab.PREFIX_DATA,
                int(match.group(1)),
                int(match.group(2)),
                int(match.group(3)),
            )


def _report_range_count(
    rep: report.Report,
    dec_id: str,
    field: str,
    prefix: str,
    a: int,
    b: int,
    n: int,
) -> None:
    if a > b or b - a > loader.RANGE_SPAN_MAX:
        return
    actual = b - a + 1
    if actual == n:
        return
    rep.err(
        loader.FILE_DECISION,
        dec_id,
        field,
        vocab.RULE_DEC_PATTERN,
        f"{dec_id} 的 decision 里写的区间 {prefix}{a} 至 {prefix}{b} "
        f"实际有 {actual} 条，不是 {n} 条",
    )


def _check_decision_order(
    docs: loader.Docs, entry: loader.Entry, rep: report.Report
) -> None:
    decision = entry.raw.get("decision")
    if not isinstance(decision, str):
        return
    anchor = vocab.DEC_ORDER_ANCHOR.search(decision)
    if anchor is None:
        return
    tps = vocab.DEC_ORDER_TP.findall(decision)
    if len(tps) != 1:
        return
    tp_num = int(tps[0])
    if tp_num <= 0:
        return
    tp_seq = _procedure_tc_sequence(docs, f"{vocab.PREFIX_TP}{tp_num}")
    if tp_seq is None:
        return
    tail = decision[anchor.end():].rstrip()
    if tail.endswith("。"):
        tail = tail[:-1].rstrip()
    if not tail:
        return
    seq = _parse_order_tail(tail)
    if seq is None or seq == tp_seq:
        return
    rep.err(
        loader.FILE_DECISION,
        entry.id,
        f"{entry.path}.decision",
        vocab.RULE_DEC_PATTERN,
        _order_mismatch_message(tp_num, seq, tp_seq),
    )


def _procedure_tc_sequence(
    docs: loader.Docs, tp_id: str
) -> Optional[list[int]]:
    proc_doc = docs.raw(loader.FILE_PROC)
    if not isinstance(proc_doc, dict):
        return None
    procedures = proc_doc.get("procedures")
    if not isinstance(procedures, list):
        return None
    procedure = None
    for item in procedures:
        if isinstance(item, dict) and item.get("id") == tp_id:
            procedure = item
            break
    if procedure is None:
        return None
    refs = procedure.get("ordered_tc_refs")
    if not isinstance(refs, list):
        return None
    seq: list[int] = []
    for ref in refs:
        number = _canonical_tc_number(ref)
        if number is None:
            return None
        seq.append(number)
    return seq


def _canonical_tc_number(value: Any) -> Optional[int]:
    if not isinstance(value, str) or not value.startswith(vocab.PREFIX_TC):
        return None
    digits = value[len(vocab.PREFIX_TC):]
    if not digits or digits[0] not in "123456789":
        return None
    for char in digits:
        if char not in "0123456789":
            return None
    return int(digits)


def _parse_order_tail(tail: str) -> Optional[list[int]]:
    seq: list[int] = []
    for group in tail.split("→"):
        text = group.strip()
        match = vocab.DEC_ORDER_GROUP_FULL.fullmatch(text)
        if match is None:
            match = vocab.DEC_ORDER_GROUP_HALF.fullmatch(text)
        if match is None:
            return None
        title, inner = match.group(1), match.group(2)
        if vocab.PREFIX_TC in title or inner.strip() == "":
            return None
        for item in vocab.DEC_ORDER_ITEM_SPLIT.split(inner):
            token = item.strip()
            if token == "":
                return None
            range_match = vocab.DEC_ORDER_RANGE.fullmatch(token)
            if range_match is not None:
                a = int(range_match.group(1))
                b = int(range_match.group(2))
                if a > b or b - a > loader.RANGE_SPAN_MAX:
                    return None
                seq.extend(range(a, b + 1))
                continue
            one_match = vocab.DEC_ORDER_ONE.fullmatch(token)
            if one_match is None:
                return None
            seq.append(int(one_match.group(1)))
    return seq


def _order_mismatch_message(
    tp_num: int, seq: list[int], tp_seq: list[int]
) -> str:
    prefix = (
        "decision 里「顺序为」列的 TC 序列与 "
        f"{vocab.PREFIX_TP}{tp_num} 的 ordered_tc_refs 不一致："
    )
    common = min(len(seq), len(tp_seq))
    for index in range(common):
        if seq[index] != tp_seq[index]:
            return (
                f"{prefix}第 {index + 1} 项写的是 {vocab.PREFIX_TC}{seq[index]}，"
                f"规程栏是 {vocab.PREFIX_TC}{tp_seq[index]}"
            )
    if len(seq) < len(tp_seq):
        extra = "、".join(
            f"{vocab.PREFIX_TC}{number}" for number in tp_seq[len(seq):]
        )
        return f"{prefix}规程栏多出 {extra}，「决定」里没写"
    extra = "、".join(
        f"{vocab.PREFIX_TC}{number}" for number in seq[len(tp_seq):]
    )
    return f"{prefix}「决定」里多出 {extra}，规程栏没有"


def _run_git(args: list[str], revision: str) -> Any:
    try:
        return subprocess.run(args, capture_output=True)
    except OSError as exc:
        raise loader.InputError(f"读不了基线：{revision}（{exc}）")


def _read_baseline_json(
    root: Path, file_name: str, revision: str
) -> Optional[Any]:
    """从 git 基线读一份 JSON；空树或不含该文件返回 None。"""
    if revision == "" or revision.startswith("-"):
        raise loader.InputError(f"读不了基线：{revision}")
    root = Path(root)
    top_result = _run_git(
        ["git", "-C", str(root), "rev-parse", "--show-toplevel"], revision
    )
    top_text = top_result.stdout.decode("utf-8", errors="replace").strip()
    if top_result.returncode != 0 or not top_text:
        raise loader.InputError(
            f"读不了基线：{revision}（不是 git 仓库或读不到提交）"
        )
    top = Path(top_text).resolve()
    try:
        relative = (root / file_name).resolve().relative_to(top).as_posix()
    except ValueError:
        raise loader.InputError(
            f"读不了基线：{revision}（不是 git 仓库或读不到提交）"
        )
    type_result = _run_git(
        ["git", "-C", str(top), "cat-file", "-t", revision], revision
    )
    if type_result.returncode != 0:
        raise loader.InputError(f"读不了基线：{revision}（读不到提交）")
    object_type = type_result.stdout.decode("utf-8", errors="replace").strip()
    if object_type not in ("commit", "tree"):
        raise loader.InputError(f"读不了基线：{revision}（不是提交或树）")
    spec = f"{revision}:{relative}"
    exists_result = _run_git(
        ["git", "-C", str(top), "cat-file", "-e", spec], revision
    )
    if exists_result.returncode != 0:
        return None
    show_result = _run_git(["git", "-C", str(top), "show", spec], revision)
    if show_result.returncode != 0:
        raise loader.InputError(f"读不了基线文件：{file_name}")
    try:
        text = show_result.stdout.decode("utf-8", errors="strict")
    except UnicodeDecodeError:
        raise loader.InputError(f"基线的 {file_name} 不是 UTF-8")
    try:
        return json.loads(text)
    except json.JSONDecodeError as exc:
        raise loader.InputError(f"基线的 {file_name} 不是合法 JSON：{exc}")


def _baseline_model_decisions(
    root: Path, base: str
) -> Optional[list[Any]]:
    """读基线 Decision Basis.json 并校验 model_decisions 结构。"""
    data = _read_baseline_json(root, loader.FILE_DECISION, base)
    if data is None:
        return None
    if not isinstance(data, dict) or not isinstance(
        data.get("model_decisions"), list
    ):
        raise loader.InputError(
            "基线 Decision Basis.json 的 model_decisions 结构不对"
        )
    items = data["model_decisions"]
    seen: set[str] = set()
    for item in items:
        if not isinstance(item, dict) or not isinstance(item.get("id"), str):
            raise loader.InputError(
                "基线 Decision Basis.json 的 model_decisions 条目缺字符串 id"
            )
        if item["id"] in seen:
            raise loader.InputError(
                "基线 Decision Basis.json 的 model_decisions "
                f"有重复 id：{item['id']}"
            )
        seen.add(item["id"])
    return items
