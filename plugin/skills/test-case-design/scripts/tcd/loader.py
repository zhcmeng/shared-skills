"""六个固定 JSON 文件的读入、条目索引、编号引用解析与输入错误。"""

import functools
import json
import re
from pathlib import Path
from typing import Any, Iterator, Optional, Sequence

RANGE_SPAN_MAX = 10000

FILE_MODEL = "Test Model Specification.json"
FILE_CASE = "Test Case Specification.json"
FILE_PROC = "Test Procedure Specification.json"
FILE_DATA = "Test Data Requirements.json"
FILE_ENV = "Test Environment Requirements.json"
FILE_DECISION = "Decision Basis.json"
SIX_FILES = (
    FILE_MODEL,
    FILE_CASE,
    FILE_PROC,
    FILE_DATA,
    FILE_ENV,
    FILE_DECISION,
)

# 来源数组与结构化引用共用的数组名，只定义一次。
_ARRAY_COVERAGE_ITEMS = "coverage_items"
_ARRAY_CASES = "cases"
_ARRAY_PROCEDURES = "procedures"

# 条目来源数组按固定顺序扫描：(文件名, 来源数组名)。
_ENTRY_SOURCES = (
    (FILE_MODEL, "models"),
    (FILE_CASE, _ARRAY_COVERAGE_ITEMS),
    (FILE_CASE, _ARRAY_CASES),
    (FILE_PROC, _ARRAY_PROCEDURES),
    (FILE_DATA, "data_items"),
    (FILE_ENV, "environment_items"),
    (FILE_DECISION, "user_decisions"),
    (FILE_DECISION, "model_decisions"),
)

# 固定结构化引用位置：(文件名, 键路径, 末段是否为数组)。
_STRUCTURED_REF_PATHS = (
    (FILE_MODEL, ("model_trace", "tm_refs"), True),
    (FILE_CASE, (_ARRAY_COVERAGE_ITEMS, "trace_refs", "tm_ref"), False),
    (FILE_CASE, (_ARRAY_COVERAGE_ITEMS, "trace_refs", "element_ids"), True),
    (FILE_CASE, ("coverage_map", "tcov"), False),
    (FILE_CASE, ("coverage_map", "tc_refs"), True),
    (FILE_CASE, (_ARRAY_CASES, "data_refs"), True),
    (FILE_CASE, (_ARRAY_CASES, "env_refs"), True),
    (FILE_CASE, (_ARRAY_CASES, "pre_tc_refs"), True),
    (FILE_PROC, (_ARRAY_PROCEDURES, "ordered_tc_refs"), True),
    (FILE_PROC, (_ARRAY_PROCEDURES, "pre_tp_refs"), True),
    (FILE_PROC, (_ARRAY_PROCEDURES, "data_refs"), True),
    (FILE_PROC, (_ARRAY_PROCEDURES, "env_refs"), True),
)


class InputError(Exception):
    """用法、输入或环境错误；str(exc) 为直接可读的中文说明。"""


class Entry:
    """从来源数组扫描出的一个带字符串 id 的条目。"""

    def __init__(self, id: str, array: str, file: str, path: str, raw: Any) -> None:
        self.id = id
        self.array = array
        self.file = file
        self.path = path
        self.raw = raw


class Docs:
    """一次 load 的只读快照：六份数据、存在标记与条目索引。"""

    def __init__(
        self,
        root: Path,
        data: dict[str, Any],
        present: dict[str, bool],
        all_entries: list[Entry],
    ) -> None:
        self.root = root
        self.data = data
        self.present = present
        self.all_entries = all_entries

    def entries(self, prefix: str) -> list[Entry]:
        return [e for e in self.all_entries if e.id.startswith(prefix)]

    def entries_with_id(self, entry_id: str) -> list[Entry]:
        return [e for e in self.all_entries if e.id == entry_id]

    def entry(self, entry_id: str) -> Optional[Entry]:
        for e in self.all_entries:
            if e.id == entry_id:
                return e
        return None

    def raw(self, file_name: str) -> Any:
        return self.data.get(file_name, {})


def load(root: Path, allow_missing: bool = False) -> Docs:
    """按 SIX_FILES 顺序读六份 JSON，建立条目索引。

    root 不是目录、缺文件（allow_missing 为假时）、文件读不出或不是 UTF-8、
    JSON 解析失败均抛 InputError；顶层不是对象照常存入，不作输入错。
    """
    root = Path(root)
    if not root.is_dir():
        raise InputError(f"读不到目录：{root}")
    data: dict[str, Any] = {}
    present: dict[str, bool] = {}
    for name in SIX_FILES:
        path = root / name
        if not path.exists():
            if allow_missing:
                data[name] = {}
                present[name] = False
                continue
            raise InputError(f"缺文件：{name}")
        try:
            text = path.read_text(encoding="utf-8")
        except (OSError, UnicodeDecodeError):
            raise InputError(f"读不了文件：{name}（读不到或不是 UTF-8）")
        try:
            data[name] = json.loads(text)
        except json.JSONDecodeError as exc:
            raise InputError(f"{name} 不是合法 JSON：{exc}")
        present[name] = True

    all_entries: list[Entry] = []
    for file_name, array_name in _ENTRY_SOURCES:
        container = data.get(file_name)
        if not isinstance(container, dict):
            continue
        items = container.get(array_name)
        if not isinstance(items, list):
            continue
        for index, item in enumerate(items):
            if isinstance(item, dict) and isinstance(item.get("id"), str):
                all_entries.append(
                    Entry(
                        item["id"],
                        array_name,
                        file_name,
                        f"{array_name}[{index}]",
                        item,
                    )
                )
    return Docs(root, data, present, all_entries)


def iter_strings(value: Any) -> Iterator[str]:
    """递归产出全部字符串值（不计键名）；其它类型跳过。"""
    if isinstance(value, str):
        yield value
    elif isinstance(value, list):
        for item in value:
            yield from iter_strings(item)
    elif isinstance(value, dict):
        for item in value.values():
            yield from iter_strings(item)


def iter_string_fields(
    docs: Docs,
    files: Optional[Sequence[str]] = None,
    include_keys: bool = False,
) -> Iterator[tuple[str, str, str, str]]:
    """递归产出字符串字段（及可选键名）(file, path, text, entry_id)。

    entry_id 对八个条目数组元素取元素的字符串 id，并向整个子树传递；
    其它位置（含 model_trace、coverage_map、顶层）为空串。
    """
    names = SIX_FILES if files is None else files
    entry_arrays = set(_ENTRY_SOURCES)

    def walk(
        file_name: str,
        value: Any,
        path: str,
        entry_id: str,
        is_top: bool,
    ) -> Iterator[tuple[str, str, str, str]]:
        if isinstance(value, str):
            yield (file_name, path, value, entry_id)
        elif isinstance(value, list):
            for index, item in enumerate(value):
                yield from walk(
                    file_name,
                    item,
                    f"{path}[{index}]",
                    entry_id,
                    False,
                )
        elif isinstance(value, dict):
            for key, child in value.items():
                key_path = f"{path}.{key}" if path else key
                if include_keys:
                    key_mark = (
                        f"{path}.<{key}>" if path else f"<{key}>"
                    )
                    yield (file_name, key_mark, key, entry_id)
                if (
                    is_top
                    and (file_name, key) in entry_arrays
                    and isinstance(child, list)
                ):
                    for index, item in enumerate(child):
                        child_entry = ""
                        if (
                            isinstance(item, dict)
                            and isinstance(item.get("id"), str)
                        ):
                            child_entry = item["id"]
                        yield from walk(
                            file_name,
                            item,
                            f"{key_path}[{index}]",
                            child_entry,
                            False,
                        )
                else:
                    yield from walk(
                        file_name, child, key_path, entry_id, False
                    )

    for file_name in names:
        if file_name not in docs.data:
            continue
        yield from walk(file_name, docs.raw(file_name), "", "", True)


@functools.lru_cache(maxsize=None)
def _ref_patterns(prefix: str) -> tuple[re.Pattern, re.Pattern]:
    """按前缀编译单点与区间两个正则，供 ref_numbers 复用。

    前缀前不得紧邻 ASCII 字母、数字或下划线（中文前导如「见TC-12」可识别，
    DTC-50 不误中 TC-50、CODEC-12 不误中 DEC-12）；\\d+ 贪婪取完整数字串，
    保证 TC-5 不作为 TC-50 的子串被提取。
    """
    boundary = r"(?<![A-Za-z0-9_])"
    spelled = boundary + re.escape(prefix)
    single = re.compile(spelled + r"(\d+)")
    span = re.compile(
        spelled + r"(\d+)\s*(?:至|[～~])\s*" + spelled + r"(\d+)"
    )
    return single, span


def ref_numbers(text: str, prefix: str) -> set[int]:
    """文本中该前缀的编号数字集合；写成 a 至 b 的区间在限内展开。"""
    single, span = _ref_patterns(prefix)
    numbers = {int(m.group(1)) for m in single.finditer(text)}
    for m in span.finditer(text):
        a, b = int(m.group(1)), int(m.group(2))
        if a <= b and b - a <= RANGE_SPAN_MAX:
            numbers.update(range(a, b + 1))
    return numbers


def _walk_to_dict_items(value: Any, keys: tuple[str, ...]) -> Iterator[Any]:
    """沿 keys 逐段取 dict 键并展开一层 list，产出末端项。"""
    if not keys or not isinstance(value, dict):
        return
    head, rest = keys[0], keys[1:]
    if head not in value:
        return
    child = value[head]
    if not isinstance(child, list):
        return
    if not rest:
        yield from child
        return
    for item in child:
        yield from _walk_to_dict_items(item, rest)


def _structured_ref_strings(docs: Docs) -> Iterator[str]:
    """按固定结构化引用位置取出全部字符串值；形态不符的跳过。"""
    for file_name, keys, leaf_is_list in _STRUCTURED_REF_PATHS:
        for item in _walk_to_dict_items(docs.raw(file_name), keys[:-1]):
            if not isinstance(item, dict):
                continue
            leaf = item.get(keys[-1])
            if leaf_is_list:
                if isinstance(leaf, list):
                    for element in leaf:
                        if isinstance(element, str):
                            yield element
            elif isinstance(leaf, str):
                yield leaf


def json_reference_numbers(docs: Docs, prefix: str) -> set[int]:
    """条目 id 与固定结构化引用位置里严格匹配 prefix+数字 的编号集合。"""
    pattern = re.compile(r"^" + re.escape(prefix) + r"(\d+)$")
    numbers: set[int] = set()
    for entry in docs.entries(prefix):
        m = pattern.fullmatch(entry.id)
        if m:
            numbers.add(int(m.group(1)))
    for value in _structured_ref_strings(docs):
        m = pattern.fullmatch(value)
        if m:
            numbers.add(int(m.group(1)))
    return numbers


def decision_text_numbers(docs: Docs, prefix: str) -> set[int]:
    """Decision Basis.json 全部字符串值中该前缀的编号数字集合。"""
    raw = docs.raw(FILE_DECISION)
    if not isinstance(raw, dict):
        return set()
    numbers: set[int] = set()
    for text in iter_strings(raw):
        numbers |= ref_numbers(text, prefix)
    return numbers
