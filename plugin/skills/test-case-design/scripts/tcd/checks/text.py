"""文本词表与字符机械检查（规则 B14、B16–B19、B21–B25）。"""

import re
from typing import Any

from .. import loader, report, vocab
from . import _shared


def run(docs: loader.Docs, rep: report.Report) -> None:
    """依次执行 B14/B21、B16、B17、B18、B22、B23、B24、B25、B19。"""
    _check_infeasible_reason(docs, rep)
    _check_input_placeholders(docs, rep)
    _check_fuzzy_words(docs, rep)
    _check_transcribe_prefixes(docs, rep)
    _check_strategy_note(docs, rep)
    _check_data_description(docs, rep)
    _check_data_body_inline(docs, rep)
    _check_words(docs, rep)
    _check_chars(docs, rep)


def _entry_id(item: dict) -> str:
    """条目对象的字符串 id；缺失或非字符串取空串。"""
    value = item.get("id")
    return value if isinstance(value, str) else ""


def _list_field(docs: loader.Docs, file_name: str, key: str) -> list:
    """取文件顶层对象的列表字段；形态不符返回空列表。"""
    raw = docs.raw(file_name)
    if not isinstance(raw, dict):
        return []
    items = raw.get(key)
    return items if isinstance(items, list) else []


def _cases(docs: loader.Docs) -> list:
    return _list_field(docs, loader.FILE_CASE, "cases")


def _report_infeasible(
    rep: report.Report,
    file_name: str,
    entry_id: str,
    field: str,
    value: Any,
) -> None:
    if not isinstance(value, str):
        return
    problem = _shared.infeasible_problem(value)
    if problem is None:
        return
    rule, message = problem
    rep.err(file_name, entry_id, field, rule, message)


def _check_infeasible_reason(
    docs: loader.Docs, rep: report.Report
) -> None:
    """B14/B21：TCOV 与判定表模型 rules 的 infeasible_reason 统一判定。"""
    for index, item in enumerate(
        _list_field(docs, loader.FILE_CASE, "coverage_items")
    ):
        if not isinstance(item, dict):
            continue
        _report_infeasible(
            rep,
            loader.FILE_CASE,
            _entry_id(item),
            f"coverage_items[{index}].infeasible_reason",
            item.get("infeasible_reason"),
        )
    for index, model in enumerate(
        _list_field(docs, loader.FILE_MODEL, "models")
    ):
        if not isinstance(model, dict):
            continue
        if model.get("model_form") != "判定表":
            continue
        rules = model.get("rules")
        if not isinstance(rules, list):
            continue
        model_id = _entry_id(model)
        for rule_index, rule in enumerate(rules):
            if not isinstance(rule, dict):
                continue
            _report_infeasible(
                rep,
                loader.FILE_MODEL,
                model_id,
                f"models[{index}].rules[{rule_index}].infeasible_reason",
                rule.get("infeasible_reason"),
            )


def _check_input_placeholders(
    docs: loader.Docs, rep: report.Report
) -> None:
    """B16：cases[].input 整格只写占位词（大小写不敏感，去末尾一个句号）。"""
    placeholders = {p.casefold() for p in vocab.INPUT_PLACEHOLDERS}
    for index, case in enumerate(_cases(docs)):
        if not isinstance(case, dict):
            continue
        value = case.get("input")
        if not isinstance(value, str):
            continue
        normalized = value.strip()
        if normalized.endswith(("。", ".")):
            normalized = normalized[:-1].strip()
        if normalized.casefold() not in placeholders:
            continue
        rep.err(
            loader.FILE_CASE,
            _entry_id(case),
            f"cases[{index}].input",
            vocab.RULE_INPUT_PLACEHOLDER,
            f"input 整格只写了占位词「{normalized}」，"
            "要写能摆出这次输入的操作",
        )


def _check_fuzzy_words(
    docs: loader.Docs, rep: report.Report
) -> None:
    """B17：expected 剥离成对同行字面量后查模糊词。"""
    for index, case in enumerate(_cases(docs)):
        if not isinstance(case, dict):
            continue
        expected = case.get("expected")
        if not isinstance(expected, str):
            continue
        stripped = expected
        for pattern in vocab.LITERAL_PATTERNS:
            stripped = re.sub(pattern, " ", stripped)
        entry_id = _entry_id(case)
        field = f"cases[{index}].expected"
        for word in vocab.FUZZY_WORDS:
            if word not in stripped:
                continue
            rep.err(
                loader.FILE_CASE,
                entry_id,
                field,
                vocab.RULE_FUZZY_WORD,
                f"expected 里有模糊说法「{word}」，"
                "要改写成能判「做到了／没做到」的判据",
            )


def _check_transcribe_prefixes(
    docs: loader.Docs, rep: report.Report
) -> None:
    """B18：cases[].input 开头固定转述句式。"""
    for index, case in enumerate(_cases(docs)):
        if not isinstance(case, dict):
            continue
        value = case.get("input")
        if not isinstance(value, str):
            continue
        head = value.lstrip()
        for prefix in vocab.TRANSCRIBE_PREFIXES:
            if not head.startswith(prefix):
                continue
            rep.err(
                loader.FILE_CASE,
                _entry_id(case),
                f"cases[{index}].input",
                vocab.RULE_TRANSCRIBE,
                f"input 以固定转述句式「{prefix}」开头，"
                "要写被测那边会原样说出的输入",
            )
            break


def _check_strategy_note(
    docs: loader.Docs, rep: report.Report
) -> None:
    """B22：strategy.note 删掉技术名后只剩填充词与标点。"""
    for index, model in enumerate(
        _list_field(docs, loader.FILE_MODEL, "models")
    ):
        if not isinstance(model, dict):
            continue
        strategy = model.get("strategy")
        if not isinstance(strategy, dict):
            continue
        note = strategy.get("note")
        if not isinstance(note, str) or note.strip() == "":
            continue
        techniques = strategy.get("techniques")
        extra = (
            [item for item in techniques if isinstance(item, str)]
            if isinstance(techniques, list)
            else []
        )
        names = list(dict.fromkeys(list(vocab.TECHNIQUES) + extra))
        names.sort(key=len, reverse=True)
        rest = note
        for name in names:
            rest = rest.replace(name, "")
        parts = re.split(r"[\W_]+", rest)
        if not all(part in vocab.NOTE_FILLERS for part in parts):
            continue
        rep.err(
            loader.FILE_MODEL,
            _entry_id(model),
            f"models[{index}].strategy.note",
            vocab.RULE_STRATEGY_NOTE,
            "strategy.note 只拼接了技术名，没写怎么组合与完成准则",
        )


def _check_data_description(
    docs: loader.Docs, rep: report.Report
) -> None:
    """B23：DATA.description 只写空壳指代词。"""
    for index, item in enumerate(
        _list_field(docs, loader.FILE_DATA, "data_items")
    ):
        if not isinstance(item, dict):
            continue
        description = item.get("description")
        if not isinstance(description, str):
            continue
        value = description.strip()
        if value not in vocab.DATA_DESCRIPTION_SHELL:
            continue
        rep.err(
            loader.FILE_DATA,
            _entry_id(item),
            f"data_items[{index}].description",
            vocab.RULE_DATA_DESC,
            f"DATA.description 只写了「{value}」，要在这一栏写规格说明",
        )


def _check_data_body_inline(
    docs: loader.Docs, rep: report.Report
) -> None:
    """B24：用例 input 或 preconditions 整份内联某 DATA 的 body。"""
    cases = _cases(docs)
    for item in _list_field(docs, loader.FILE_DATA, "data_items"):
        if not isinstance(item, dict):
            continue
        body = item.get("body")
        data_id = item.get("id")
        if not isinstance(body, str) or not isinstance(data_id, str):
            continue
        inline = _shared.norm_text(body)
        if inline == "" or len(inline) < vocab.BODY_INLINE_MIN_LEN:
            continue
        for case_index, case in enumerate(cases):
            if not isinstance(case, dict):
                continue
            case_id = case.get("id")
            if not isinstance(case_id, str):
                continue
            refs = case.get("data_refs")
            attached = isinstance(refs, list) and data_id in refs
            for field in ("input", "preconditions"):
                text = case.get(field)
                if not isinstance(text, str):
                    continue
                if inline not in _shared.norm_text(text):
                    continue
                if attached:
                    message = (
                        f"用例 {case_id} 的 {field} 已挂 {data_id}，"
                        "却把它的 body 整份内联重述，要按编号指代"
                    )
                else:
                    message = (
                        f"用例 {case_id} 的 {field} 内联了已定义 "
                        f"{data_id} 的 body 内容，却没有挂 data_refs"
                    )
                rep.err(
                    loader.FILE_CASE,
                    case_id,
                    f"cases[{case_index}].{field}",
                    vocab.RULE_DATA_BODY,
                    message,
                )


def _check_words(docs: loader.Docs, rep: report.Report) -> None:
    """B25：禁用词、泄露词与具体环境名（环境名仅 Decision Basis.json 豁免）。"""
    for file_name in loader.SIX_FILES:
        words = list(vocab.BANNED_WORDS) + list(vocab.LEAKED_WORDS)
        if file_name != loader.FILE_DECISION:
            words += list(vocab.ENV_WORDS)
        for got_file, path, text, entry_id in loader.iter_string_fields(
            docs, [file_name]
        ):
            for word in words:
                if word not in text:
                    continue
                rep.err(
                    got_file,
                    entry_id,
                    path,
                    vocab.RULE_WORDS,
                    f"出现不该出现的词「{word}」",
                )


def _check_chars(docs: loader.Docs, rep: report.Report) -> None:
    """B19：全部字符串值与键名里的非 BMP 字符和 U+FE0F。"""
    for file_name, path, text, entry_id in loader.iter_string_fields(
        docs, None, include_keys=True
    ):
        seen: list[str] = []
        for char in text:
            if (
                ord(char) > 0xFFFF or ord(char) == 0xFE0F
            ) and char not in seen:
                seen.append(char)
        if not seen:
            continue
        marks = "、".join(f"U+{ord(char):04X}" for char in seen)
        rep.err(
            file_name,
            entry_id,
            path,
            vocab.RULE_CHARS,
            f"含非 BMP 字符或 U+FE0F 变体选择符（码点：{marks}），"
            "要删掉或换成 BMP 内的符号",
        )
