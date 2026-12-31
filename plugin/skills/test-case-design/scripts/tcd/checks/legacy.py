"""旧口径关键词扫描（B26：除 Decision Basis.json 外五份 JSON 的字符串值）。"""

from typing import Sequence

from .. import loader, report, vocab

_FIVE_FILES = tuple(
    name for name in loader.SIX_FILES if name != loader.FILE_DECISION
)


def run(
    docs: loader.Docs,
    keywords: Sequence[str],
    rep: report.Report,
) -> None:
    """按关键词逐字段区分大小写扫描；同一字段同一关键词只报首次命中。"""
    words = list(dict.fromkeys(keywords))
    if not words:
        return
    for file_name, path, text, entry_id in loader.iter_string_fields(
        docs, _FIVE_FILES
    ):
        for kw in words:
            index = text.find(kw)
            if index < 0:
                continue
            rep.err(
                file_name,
                entry_id,
                path,
                vocab.RULE_LEGACY_KEYWORD,
                _snippet_message(text, kw, index),
            )


def _snippet_message(text: str, kw: str, index: int) -> str:
    """构造命中消息：压平换行取关键词前后各至多 20 字符的片段。"""
    flat = text.replace("\r", " ").replace("\n", " ")
    flat_index = flat.find(kw)
    if flat_index < 0:
        # 关键词含换行：在压平文本里匹配不到，按原文前缀压平后的长度换算位置。
        prefix = text[:index].replace("\r", " ").replace("\n", " ")
        flat_index = len(prefix)
    start = max(0, flat_index - 20)
    end = min(len(flat), flat_index + len(kw) + 20)
    snippet = (
        ("…" if start > 0 else "")
        + flat[start:end]
        + ("…" if end < len(flat) else "")
    )
    return f"命中旧口径关键词「{kw}」：{snippet}"
