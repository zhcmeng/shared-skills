"""文本编号悬空引用检查（B5；Decision Basis.json 整份豁免）。"""

import re

from .. import loader, report, vocab
from . import _shared

_FIVE_FILES = tuple(
    name for name in loader.SIX_FILES if name != loader.FILE_DECISION
)


def _defined_numbers(docs: loader.Docs, prefix: str) -> set[int]:
    """全部条目 id 中该前缀的编号数字集合；前导零按数字归一，不查形制。"""
    pattern = re.compile(r"^" + re.escape(prefix) + r"(\d+)$")
    numbers: set[int] = set()
    for entry in docs.all_entries:
        match = pattern.fullmatch(entry.id)
        if match is not None:
            number = _shared.parse_int(match.group(1))
            if number is not None:
                numbers.add(number)
    return numbers


def _ref_numbers(text: str, prefix: str) -> set[int]:
    """调用 loader.ref_numbers；数字串超过解释器位数上限时按非法跳过。"""
    try:
        return loader.ref_numbers(text, prefix)
    except ValueError:
        return set()


def run(docs: loader.Docs, rep: report.Report) -> None:
    """逐文件、逐字符串字段查七个内建前缀的悬空编号（B5）。"""
    defined_by_prefix = {
        prefix: _defined_numbers(docs, prefix)
        for prefix in vocab.BUILTIN_PREFIXES
    }
    for file_name, path, text, entry_id in loader.iter_string_fields(
        docs, _FIVE_FILES
    ):
        for prefix in vocab.BUILTIN_PREFIXES:
            missing = _ref_numbers(text, prefix) - defined_by_prefix[prefix]
            for number in sorted(missing):
                rep.err(
                    file_name,
                    entry_id,
                    path,
                    vocab.RULE_DANGLING_REF,
                    f"引用的编号 {prefix}{number} 在当前六个 JSON 中没有定义",
                )
