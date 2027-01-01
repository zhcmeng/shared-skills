"""判定表模型检查（B38–B40）：结构、不可行通配覆盖与 R_ok 覆盖/T 统计。"""

from typing import Any, Optional

from .. import loader, report, vocab
from . import _shared

_TABLE_FORM = "判定表"


def _model_objects(docs: loader.Docs) -> list[tuple[int, dict[str, Any]]]:
    """按声明顺序返回 models 中的判定表对象模型及其下标；非列表跳过。"""
    raw = docs.raw(loader.FILE_MODEL)
    if not isinstance(raw, dict):
        return []
    models = raw.get("models")
    if not isinstance(models, list):
        return []
    return [
        (index, model)
        for index, model in enumerate(models)
        if isinstance(model, dict) and model.get("model_form") == _TABLE_FORM
    ]


def _item_id(item: Any) -> str:
    """取对象条目的字符串 id；不可用时返回空串。"""
    if isinstance(item, dict):
        item_id = item.get("id")
        if isinstance(item_id, str):
            return item_id
    return ""


def _stub_entries(stubs: Any) -> Optional[list[tuple[str, dict[str, Any]]]]:
    """桩数组可用（列表、每项对象且 id 为字符串）时返回 (id, 桩对象) 列表，否则 None。"""
    if not isinstance(stubs, list):
        return None
    entries: list[tuple[str, dict[str, Any]]] = []
    for stub in stubs:
        if not isinstance(stub, dict):
            return None
        stub_id = stub.get("id")
        if not isinstance(stub_id, str):
            return None
        entries.append((stub_id, stub))
    return entries


def _unique_entries(
    entries: list[tuple[str, dict[str, Any]]],
) -> list[tuple[str, dict[str, Any]]]:
    """按声明顺序对桩 id 去重（重复 id 由 B30 报，这里取首个）。"""
    seen: set[str] = set()
    unique: list[tuple[str, dict[str, Any]]] = []
    for stub_id, stub in entries:
        if stub_id in seen:
            continue
        seen.add(stub_id)
        unique.append((stub_id, stub))
    return unique


def _rules_struct_usable(rules: Any) -> bool:
    """rules 是否满足 B38/B39 的结构可用条件（五项字段类型齐全）。"""
    if not isinstance(rules, list):
        return False
    for rule in rules:
        if not isinstance(rule, dict):
            return False
        if not isinstance(rule.get("id"), str):
            return False
        if not isinstance(rule.get("conditions"), dict):
            return False
        if not isinstance(rule.get("actions"), dict):
            return False
        if not isinstance(rule.get("infeasible_reason"), str):
            return False
        if not isinstance(rule.get("merged_note"), str):
            return False
    return True


def _rules_cover_usable(rules: Any) -> bool:
    """rules 是否满足 B40 构造 R_ok 的最小条件（id 与 infeasible_reason 为字符串）。"""
    if not isinstance(rules, list):
        return False
    for rule in rules:
        if not isinstance(rule, dict):
            return False
        if not isinstance(rule.get("id"), str):
            return False
        if not isinstance(rule.get("infeasible_reason"), str):
            return False
    return True


def _display_value(value: Any) -> str:
    """消息里展示条件/动作实际值：字符串原样，布尔/数字/null 用 JSON 写法，其余给类型名。"""
    if isinstance(value, str):
        return value
    if isinstance(value, bool):
        return "true" if value else "false"
    if isinstance(value, (int, float)):
        return str(value)
    if value is None:
        return "null"
    return _shared.type_name(value)


def _stub_allowed_values(stub: dict[str, Any]) -> set[str]:
    """桩 values 中的字符串值集合；values 非列表时视为空集。"""
    values = stub.get("values")
    if not isinstance(values, list):
        return set()
    return {item for item in values if isinstance(item, str)}


def _report_key_mismatch(
    rep: report.Report,
    model_id: str,
    field: str,
    key_name: str,
    stub_name: str,
    rule_id: str,
    missing: list[str],
    extra: list[str],
) -> None:
    """一条合并报错：规则键集与桩 id 集不一致（缺/多各自非空才列出）。"""
    parts: list[str] = []
    if missing:
        parts.append(f"缺少 {'、'.join(missing)}")
    if extra:
        parts.append(f"多出 {'、'.join(extra)}")
    rep.err(
        loader.FILE_MODEL,
        model_id,
        field,
        vocab.RULE_TABLE_STRUCTURE,
        f"规则 {rule_id} 的 {key_name} 键与 {stub_name} 不一致：{'；'.join(parts)}",
    )


_Analysis = Optional[tuple[
    list[tuple[str, dict[str, Any]]],
    set[str],
    list[tuple[str, dict[str, Any]]],
    set[str],
    list[tuple[str, dict[str, Any]]],
    list[dict[str, Any]],
]]


def _analysis(
    model: dict[str, Any],
) -> _Analysis:
    """两组桩与 rules 结构可用时返回检查汇总，否则 None。

    返回 (cond_entries, cond_ids, cond_unique, act_ids, act_unique, infos)：
    cond_entries 保持 condition_stubs 声明顺序（含重复 id），cond_unique 为按 id 去重结果；
    infos 每项记录规则下标、id、对象、键集是否完备以及条件值是否全为字符串。
    """
    cond_entries = _stub_entries(model.get("condition_stubs"))
    act_entries = _stub_entries(model.get("action_stubs"))
    rules = model.get("rules")
    if cond_entries is None or act_entries is None:
        return None
    if not _rules_struct_usable(rules):
        return None
    cond_ids = {stub_id for stub_id, _stub in cond_entries}
    act_ids = {stub_id for stub_id, _stub in act_entries}
    cond_unique = _unique_entries(cond_entries)
    act_unique = _unique_entries(act_entries)
    infos: list[dict[str, Any]] = []
    for index, rule in enumerate(rules):
        conditions = rule["conditions"]
        actions = rule["actions"]
        cond_complete = set(conditions) == cond_ids
        act_complete = set(actions) == act_ids
        infos.append(
            {
                "index": index,
                "id": rule["id"],
                "rule": rule,
                "cond_complete": cond_complete,
                "act_complete": act_complete,
                "cond_all_str": cond_complete
                and all(
                    isinstance(conditions.get(stub_id), str)
                    for stub_id, _stub in cond_unique
                ),
            }
        )
    return cond_entries, cond_ids, cond_unique, act_ids, act_unique, infos


def _check_structure(
    rep: report.Report,
    index: int,
    model: dict[str, Any],
    model_id: str,
    analysis: _Analysis,
) -> None:
    """B38：桩非空、键集、条件值域与 merged_note、动作值域、条件元组查重。"""
    cond_raw = model.get("condition_stubs")
    act_raw = model.get("action_stubs")
    if isinstance(cond_raw, list) and len(cond_raw) == 0:
        rep.err(
            loader.FILE_MODEL,
            model_id,
            f"models[{index}].condition_stubs",
            vocab.RULE_TABLE_STRUCTURE,
            "condition_stubs 不能为空数组",
        )
    if isinstance(act_raw, list) and len(act_raw) == 0:
        rep.err(
            loader.FILE_MODEL,
            model_id,
            f"models[{index}].action_stubs",
            vocab.RULE_TABLE_STRUCTURE,
            "action_stubs 不能为空数组",
        )
    if analysis is None:
        return
    (
        cond_entries,
        cond_ids,
        cond_unique,
        act_ids,
        act_unique,
        infos,
    ) = analysis
    for info in infos:
        rule = info["rule"]
        rule_id = info["id"]
        base = f"models[{index}].rules[{info['index']}]"
        conditions = rule["conditions"]
        actions = rule["actions"]
        if not info["cond_complete"]:
            keys = set(conditions)
            missing = [
                stub_id for stub_id, _stub in cond_unique if stub_id not in keys
            ]
            extra = [key for key in conditions if key not in cond_ids]
            _report_key_mismatch(
                rep,
                model_id,
                f"{base}.conditions",
                "conditions",
                "condition_stubs",
                rule_id,
                missing,
                extra,
            )
        else:
            has_dash = False
            for stub_id, stub in cond_unique:
                value = conditions.get(stub_id)
                allowed = _stub_allowed_values(stub)
                allowed.add(vocab.TABLE_WILDCARD)
                if not isinstance(value, str) or value not in allowed:
                    rep.err(
                        loader.FILE_MODEL,
                        model_id,
                        f"{base}.conditions",
                        vocab.RULE_TABLE_STRUCTURE,
                        f'规则 {rule_id} 的条件 {stub_id} 取值'
                        f'「{_display_value(value)}」不在桩取值与 "-" 内',
                    )
                if value == vocab.TABLE_WILDCARD:
                    has_dash = True
            if has_dash and rule["merged_note"].strip() == "":
                rep.err(
                    loader.FILE_MODEL,
                    model_id,
                    f"{base}.merged_note",
                    vocab.RULE_TABLE_STRUCTURE,
                    f'规则 {rule_id} 的条件含 "-"，merged_note 不能为空',
                )
        if not info["act_complete"]:
            keys = set(actions)
            missing = [
                stub_id for stub_id, _stub in act_unique if stub_id not in keys
            ]
            extra = [key for key in actions if key not in act_ids]
            _report_key_mismatch(
                rep,
                model_id,
                f"{base}.actions",
                "actions",
                "action_stubs",
                rule_id,
                missing,
                extra,
            )
        else:
            feasible = rule["infeasible_reason"] == ""
            allowed_actions = (
                vocab.TABLE_ACTIONS_FEASIBLE
                if feasible
                else vocab.TABLE_ACTIONS_INFEASIBLE
            )
            for stub_id, _stub in act_unique:
                value = actions.get(stub_id)
                if isinstance(value, str) and value in allowed_actions:
                    continue
                shown = _display_value(value)
                if feasible:
                    message = (
                        f'可行规则 {rule_id} 的动作 {stub_id} 只能是 Y 或 N，'
                        f'禁止 "-"，实际是「{shown}」'
                    )
                else:
                    message = (
                        f'不可行规则 {rule_id} 的动作 {stub_id} 只能是 Y、N 或 "-"，'
                        f'实际是「{shown}」'
                    )
                rep.err(
                    loader.FILE_MODEL,
                    model_id,
                    f"{base}.actions",
                    vocab.RULE_TABLE_STRUCTURE,
                    message,
                )
    # 条件元组查重：键集完备且条件值全为字符串的规则参与，可行与不可行一起
    groups: dict[tuple[str, ...], list[str]] = {}
    for info in infos:
        if not info["cond_all_str"]:
            continue
        conditions = info["rule"]["conditions"]
        key = tuple(conditions[stub_id] for stub_id, _stub in cond_entries)
        groups.setdefault(key, []).append(info["id"])
    for rule_ids in groups.values():
        if len(rule_ids) > 1:
            rep.err(
                loader.FILE_MODEL,
                model_id,
                f"models[{index}].rules",
                vocab.RULE_TABLE_STRUCTURE,
                f"规则条件元组重复：{'、'.join(rule_ids)}",
            )


def _check_wildcard(
    rep: report.Report,
    index: int,
    model: dict[str, Any],
    model_id: str,
    analysis: _Analysis,
) -> None:
    """B39：不可行通配规则覆盖具体可行规则组合。"""
    if analysis is None:
        return
    cond_entries, _cond_ids, _cond_unique, _act_ids, _act_unique, infos = (
        analysis
    )
    stub_ids = [stub_id for stub_id, _stub in cond_entries]
    eligible = [
        info
        for info in infos
        if info["cond_complete"]
        and info["cond_all_str"]
        and info["act_complete"]
    ]
    for b_info in eligible:
        r_b = b_info["rule"]
        if r_b["infeasible_reason"] == "":
            continue
        for a_info in eligible:
            r_a = a_info["rule"]
            if r_a["infeasible_reason"] != "":
                continue
            cond_a = r_a["conditions"]
            cond_b = r_b["conditions"]
            if any(cond_a[stub_id] == vocab.TABLE_WILDCARD for stub_id in stub_ids):
                continue
            if all(
                cond_b[stub_id] in (vocab.TABLE_WILDCARD, cond_a[stub_id])
                for stub_id in stub_ids
            ):
                rep.err(
                    loader.FILE_MODEL,
                    model_id,
                    f"models[{index}].rules[{b_info['index']}].conditions",
                    vocab.RULE_TABLE_WILDCARD,
                    f"不可行通配规则 {b_info['id']} 覆盖了具体可行规则组合 "
                    f"{a_info['id']}",
                )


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


def _check_coverage(
    docs: loader.Docs,
    rep: report.Report,
    model: dict[str, Any],
    model_id: str,
) -> None:
    """B40：R_ok 与覆盖项双射、T 统计与覆盖率行。"""
    rules = model.get("rules")
    if not _rules_cover_usable(rules):
        return
    r_ok: list[str] = []
    r_ok_set: set[str] = set()
    r_bad: set[str] = set()
    for rule in rules:
        rule_id = rule["id"]
        if rule["infeasible_reason"] == "":
            if rule_id not in r_ok_set:
                r_ok_set.add(rule_id)
                r_ok.append(rule_id)
        else:
            r_bad.add(rule_id)
    rows = _shared.tcov_rows_for_model(docs, model_id)
    actual: dict[str, list[str]] = {}
    for row_index, tcov, elements in rows:
        tcov_id = _item_id(tcov)
        field = f"coverage_items[{row_index}].trace_refs"
        if tcov.get("infeasible_reason") != "":
            rep.err(
                loader.FILE_CASE,
                tcov_id,
                field,
                vocab.RULE_TABLE_COVERAGE,
                f'判定表模型 {model_id} 的 TCOV 必须可行'
                '（infeasible_reason 为 ""）',
            )
            continue
        if not _elements_usable(tcov, model_id):
            continue
        if len(elements) != 1:
            rep.err(
                loader.FILE_CASE,
                tcov_id,
                field,
                vocab.RULE_TABLE_COVERAGE,
                f"指向判定表模型 {model_id} 的 element_ids 长度必须为 1"
                "（写单个规则 id）",
            )
            continue
        rule_id = elements[0]
        if rule_id in r_bad:
            rep.err(
                loader.FILE_CASE,
                tcov_id,
                field,
                vocab.RULE_TABLE_COVERAGE,
                f"不可行规则 {rule_id} 不导出 TCOV，不得被 trace_refs 指向",
            )
            continue
        if rule_id in r_ok_set:
            actual.setdefault(rule_id, []).append(tcov_id)
    for rule_id, tcov_ids in actual.items():
        if len(tcov_ids) > 1:
            rep.err(
                loader.FILE_CASE,
                model_id,
                "coverage_items",
                vocab.RULE_TABLE_COVERAGE,
                f"规则 {rule_id} 被多条 TCOV 覆盖：{'、'.join(tcov_ids)}",
            )
    missing = [rule_id for rule_id in r_ok if rule_id not in actual]
    if missing:
        rep.err(
            loader.FILE_CASE,
            model_id,
            "coverage_items",
            vocab.RULE_TABLE_COVERAGE,
            f"模型 {model_id} 缺少可行规则的覆盖项：{'、'.join(missing)}",
        )
    total = len(r_ok)
    covered = _shared.coverage_count(rows, _shared.first_coverage_rows(docs))
    _shared.add_coverage(rep, model_id, _TABLE_FORM, "", total, covered)


def run(docs: loader.Docs, rep: report.Report) -> None:
    """按设计顺序执行 B38→B39→B40，按模型声明顺序处理判定表模型。"""
    for index, model in _model_objects(docs):
        model_id = _item_id(model)
        analysis = _analysis(model)
        _check_structure(rep, index, model, model_id, analysis)
        _check_wildcard(rep, index, model, model_id, analysis)
        _check_coverage(docs, rep, model, model_id)
