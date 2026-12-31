"""审核备料：prep-review 的校验、判据抽取、共享材料与 brief 生成。"""

import ast
import hashlib
import json
import os
import re
import tempfile
from dataclasses import dataclass
from decimal import Decimal, InvalidOperation
from pathlib import Path
from typing import Any, Optional, Sequence

from . import loader, report, vocab

REFERENCES_DIR = Path(__file__).resolve().parents[2] / "references"
CRITERIA_PATH = REFERENCES_DIR / "review-criteria.md"
DOC_TEMPLATE_PATH = REFERENCES_DIR / "文档模板.md"
COVERAGE_DOC_PATH = REFERENCES_DIR / "覆盖率与完成准则.md"
TECH_SELECTION_PATH = REFERENCES_DIR / "技术选型与组合.md"

# 票 08 第 3.2 节原文：测试项与源码工具硬边界、跨条目阅读的统一解释。
HARD_BOUNDARY_TEXT = (
    "只读六个 JSON、测试依据、brief 附件、派单给出的源码与报告路径"
    "（只用 `Read`/`Grep`/`Glob`）；禁止执行被测程序、禁止运行 python/node "
    "等临时脚本验证被测行为、禁止修改六个 JSON 与 git 状态、禁止派子代理；"
    "唯一允许写的文件是本派单指定的报告文件路径。"
)
CROSS_ITEM_TEXT = (
    "子代理**应审判定的对象**严格限 brief 的应审清单（组 6 为对键清单、"
    "复审为 `S` 清单）；但为判断清单内条目是否违规，**允许且应当阅读 brief "
    "附件中展开的关联条目事实（前置 TC、后继 TC、`TP` 全文、被引 "
    "`DATA`/`ENV`、其它 `DEC`、对照附表中的旧 TC）**，只是不得把清单外条目"
    "当作本组独立不符合对象另开不符合块（O.1 第②类与复审口径对照附表明确"
    "规定的归属方式除外）。附件已提供事实的，优先读附件，不必满 JSON 翻找。"
)

_GROUP_HEADING_RE = re.compile(
    "^" + re.escape(vocab.CRITERIA_GROUP_PREFIX) + r"([0-9]+)：(.*)$"
)
_MECH_ISSUE_FIELDS = ("file", "entry_id", "field", "rule", "level", "message")
_WHITESPACE_RE = re.compile(r"\s+")
_BACKTICK_RUN_RE = re.compile(r"`+")

# 高相关簇表与组 1～3 附件
_SENTENCE_SPLIT_RE = re.compile(r"[。；;\n①-⑩]|\d+[）)]")
_LITERAL_RES = tuple(
    re.compile(pattern) for pattern in vocab.LITERAL_PATTERNS
)
_CLUSTER_FLAG_RE = re.compile(r"(?:^|\s)--?[A-Za-z][\w-]*")
_CLUSTER_CMD_WORD_RE = re.compile(r"^[A-Za-z][A-Za-z0-9_.-]*$")
_CLUSTER_PREFIX_LEN = 16
_CLUSTER_EXIT_RES = (
    re.compile(r"退出码[为是]?\s*(\d+)"),
    re.compile(r"exit(?:\s+code)?\s*[=:]?\s*(\d+)"),
    re.compile(r"exit\s+(\d+)"),
)
_CLUSTER_CODE_RE = re.compile(r"\b[A-Z][A-Z0-9_]{2,}\b")
_TRANSCRIBE_WORDS = (
    "用户提出",
    "用户要求",
    "用户说",
    "测试者",
    "测试人员",
    "让其",
    "让被测",
    "先进入",
    "随后用户",
    "接着用户",
    "再让",
    "模拟用户",
)
_ANAPHORA_WORDS = (
    "这段",
    "这一段",
    "上面那段",
    "上面这段",
    "下面那段",
    "下面这段",
    "那段",
    "该段",
    "此段",
    "这段文字",
    "上述这段",
    "上面那份",
    "上面那份样本",
    "那份样本",
    "这篇",
    "那篇",
    "该文件",
    "上述文件",
    "上面提到的",
    "如前所述",
    "上述",
    "前文",
    "下文",
    "它",
)
_DATA_FIELDS = (
    "id",
    "english_name",
    "description",
    "body",
    "reset_requirement",
)
_ENV_FIELDS = ("id", "english_name", "item_name", "description")

# 组 4～6 附件
_DEC_ID_RE = re.compile("^" + re.escape(vocab.PREFIX_DEC) + r"(\d+)$")
_RISK_DEC_KEYWORDS = (
    "风险",
    "定级",
    "选档",
    "档位",
    "覆盖强度",
    "完全组合",
    "成对",
    "单一选择",
    "基本选择",
    "最小化",
    "最大化",
    "全状态",
    "全转移",
    "0-switch",
)
_SKIP_SOURCE_DIRS = frozenset(
    {
        ".git",
        "node_modules",
        ".venv",
        "venv",
        "site-packages",
        "dist",
        "build",
        "__pycache__",
    }
)
_JS_SUFFIXES = frozenset({".js", ".jsx", ".ts", ".tsx", ".mjs", ".cjs"})
_SHELL_SUFFIXES = frozenset({".sh", ".bash", ".zsh"})
_JS_LINE_RE = re.compile(r"process\.exit\s*\(|\bexit\s*\(|\breturn\b")
_STRING_LITERAL_RES = (
    re.compile(r'"([^"\n]{4,})"'),
    re.compile(r"'([^'\n]{4,})'"),
    re.compile(r"`([^`\n]{4,})`"),
)
_SHELL_EXIT_RE = re.compile(r"\bexit\s+(\d+)")
_SHELL_RETURN_RE = re.compile(r"\breturn\s+(\d+)")

# 组 7～8 附件
_G7_CHANGE_WORDS = (
    "写",
    "写入",
    "改写",
    "删",
    "删除",
    "清空",
    "修改",
    "改动",
    "覆盖",
    "移动",
    "重命名",
    "创建",
    "新建",
    "更新",
    "重置",
    "保存",
    "生成",
    "替换",
    "追加",
    "插入",
    "格式化",
    "恢复",
)
_G7_TOKEN_RE = re.compile(r"[A-Za-z0-9._]{4,}")


@dataclass(frozen=True)
class PrepReviewRequest:
    """prep-review 的全部输入路径。"""

    root: Path
    out_dir: Path
    basis: tuple[Path, ...]
    sources: tuple[Path, ...]
    user_summary: Optional[Path]
    mech_report: Path
    baseline_diff: Optional[Path]


@dataclass
class _Context:
    """六 JSON 的只读索引；各列表按声明顺序保存对象。"""

    docs: loader.Docs
    models: list[Any]
    tcovs: list[Any]
    cases: list[Any]
    procs: list[Any]
    data: list[Any]
    env: list[Any]
    user_decs: list[Any]
    model_decs: list[Any]
    decs: list[Any]
    coverage_map: list[Any]


@dataclass
class _Material:
    """一次 prep-review 的已校验输入与渲染所需材料。"""

    request: PrepReviewRequest
    ctx: _Context
    criteria: dict[str, str]
    basis_texts: dict[Path, str]
    user_summary_text: Optional[str]
    baseline: Optional[dict[str, Any]]
    warns: list[dict[str, Any]]


def _as_dict(value: Any) -> dict[str, Any]:
    return value if isinstance(value, dict) else {}


def _as_list(value: Any) -> list[Any]:
    return value if isinstance(value, list) else []


def _text(value: Any) -> str:
    return value if isinstance(value, str) else ""


def _str_list(value: Any) -> list[str]:
    return [item for item in _as_list(value) if isinstance(item, str)]


def _squash(text: str) -> str:
    """压缩连续空白为一个空格并去首尾。"""
    return _WHITESPACE_RE.sub(" ", text).strip()


def _has_infeasible_reason(value: Any) -> bool:
    """非空串即视为不可行理由（含纯空白）。

    机械检查 B14 要求可行时严格为空串；纯空白串 strip() == "" 但原串非空，
    这里按不可行处理。正常数据里不会出现纯空白理由，因此不影响正常数据。
    """
    text = _text(value)
    if text.strip() == "":
        return text != ""
    return True


def _num_text(value: Any) -> str:
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        return _text(value)
    try:
        return format(Decimal(str(value)), "f")
    except InvalidOperation:
        return str(value)


def _decimal_of(value: Any) -> Optional[Decimal]:
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        return None
    try:
        return Decimal(str(value))
    except InvalidOperation:
        return None


def _id_sort_key(identifier: str) -> tuple[int, int, str]:
    """按 BUILTIN_PREFIXES 前缀顺序、同前缀数字升序；无法解析按字符串兜底。"""
    for index, prefix in enumerate(vocab.BUILTIN_PREFIXES):
        if identifier.startswith(prefix):
            digits = identifier[len(prefix):]
            if digits.isdigit():
                return (index, int(digits), identifier)
            return (index, 1 << 60, identifier)
    return (len(vocab.BUILTIN_PREFIXES), 0, identifier)


def _sorted_ids(identifiers: list[str]) -> list[str]:
    return sorted(set(identifiers), key=_id_sort_key)


def _pair_sort_key(key: str) -> tuple[int, int, str]:
    tc_part, _sep, tcov_part = key.partition("|")
    return (_tail_number(tc_part), _tail_number(tcov_part), key)


def _tail_number(identifier: str) -> int:
    match = re.search(r"(\d+)$", identifier)
    return int(match.group(1)) if match else (1 << 60)


def _find_in_list(
    items: list[Any], identifier: str
) -> Optional[dict[str, Any]]:
    for item in items:
        if isinstance(item, dict) and item.get("id") == identifier:
            return item
    return None


def _find_model(ctx: _Context, tm_id: str) -> Optional[dict[str, Any]]:
    return _find_in_list(ctx.models, tm_id)


def _find_case(ctx: _Context, tc_id: str) -> Optional[dict[str, Any]]:
    return _find_in_list(ctx.cases, tc_id)


def _case_ids(ctx: _Context) -> list[str]:
    return [
        case["id"]
        for case in ctx.cases
        if isinstance(case.get("id"), str)
    ]


def _proc_ids(ctx: _Context) -> list[str]:
    return [proc["id"] for proc in ctx.procs if isinstance(proc.get("id"), str)]


def _model_ids(ctx: _Context) -> list[str]:
    return [
        model["id"]
        for model in ctx.models
        if isinstance(model.get("id"), str)
    ]


def _tcov_ids(ctx: _Context) -> list[str]:
    return [
        tcov["id"] for tcov in ctx.tcovs if isinstance(tcov.get("id"), str)
    ]


def _data_ids(ctx: _Context) -> list[str]:
    return [item["id"] for item in ctx.data if isinstance(item.get("id"), str)]


def _env_ids(ctx: _Context) -> list[str]:
    return [item["id"] for item in ctx.env if isinstance(item.get("id"), str)]


def _dec_ids(ctx: _Context) -> list[str]:
    return [item["id"] for item in ctx.decs if isinstance(item.get("id"), str)]


def _tc_to_tcovs(ctx: _Context) -> dict[str, list[str]]:
    """TC → 所覆盖 TCOV，按 coverage_map 声明顺序去重保序。"""
    result: dict[str, list[str]] = {}
    for row in ctx.coverage_map:
        row = _as_dict(row)
        tcov = row.get("tcov")
        if not isinstance(tcov, str):
            continue
        for tc_id in _str_list(row.get("tc_refs")):
            bucket = result.setdefault(tc_id, [])
            if tcov not in bucket:
                bucket.append(tcov)
    return result


def _tcov_to_tcs(ctx: _Context) -> dict[str, list[str]]:
    """TCOV → 覆盖它的 TC，按 coverage_map 声明顺序去重保序。"""
    result: dict[str, list[str]] = {}
    for row in ctx.coverage_map:
        row = _as_dict(row)
        tcov = row.get("tcov")
        if not isinstance(tcov, str):
            continue
        bucket = result.setdefault(tcov, [])
        for tc_id in _str_list(row.get("tc_refs")):
            if tc_id not in bucket:
                bucket.append(tc_id)
    return result


def _tc_host_tps(
    ctx: _Context,
) -> dict[str, list[tuple[str, str, int]]]:
    """TC → [(tp_id, executor, 位次)]，按 procedures 声明顺序与位次。"""
    result: dict[str, list[tuple[str, str, int]]] = {}
    for proc in ctx.procs:
        proc = _as_dict(proc)
        tp_id = _text(proc.get("id"))
        executor = _text(proc.get("executor"))
        for position, tc_id in enumerate(
            _str_list(proc.get("ordered_tc_refs")), start=1
        ):
            result.setdefault(tc_id, []).append((tp_id, executor, position))
    return result


def _pre_tc_closure(ctx: _Context, tc_id: str) -> list[str]:
    """pre_tc_refs 传递闭包：不含自身、防环，按编号数字升序。"""
    edges: dict[str, list[str]] = {}
    for case in ctx.cases:
        case_id = case.get("id")
        if isinstance(case_id, str):
            edges[case_id] = _str_list(case.get("pre_tc_refs"))
    visited: set[str] = set()
    queue: list[str] = []
    for ref in edges.get(tc_id, []):
        if ref != tc_id and ref not in visited:
            visited.add(ref)
            queue.append(ref)
    result: list[str] = []
    index = 0
    while index < len(queue):
        current = queue[index]
        index += 1
        result.append(current)
        for ref in edges.get(current, []):
            if ref != tc_id and ref not in visited:
                visited.add(ref)
                queue.append(ref)
    return sorted(result, key=_id_sort_key)


def _common_preconditions(ctx: _Context) -> str:
    case_doc = _as_dict(ctx.docs.raw(loader.FILE_CASE))
    return _text(case_doc.get("common_preconditions"))


def _build_context(docs: loader.Docs) -> _Context:
    """从已加载的六 JSON 建立只读索引；畸形值安全跳过。"""
    model_doc = _as_dict(docs.raw(loader.FILE_MODEL))
    case_doc = _as_dict(docs.raw(loader.FILE_CASE))
    proc_doc = _as_dict(docs.raw(loader.FILE_PROC))
    data_doc = _as_dict(docs.raw(loader.FILE_DATA))
    env_doc = _as_dict(docs.raw(loader.FILE_ENV))
    decision_doc = _as_dict(docs.raw(loader.FILE_DECISION))

    def objects(container: dict[str, Any], key: str) -> list[Any]:
        return [
            item for item in _as_list(container.get(key))
            if isinstance(item, dict)
        ]

    user_decs = objects(decision_doc, "user_decisions")
    model_decs = objects(decision_doc, "model_decisions")
    return _Context(
        docs=docs,
        models=objects(model_doc, "models"),
        tcovs=objects(case_doc, "coverage_items"),
        cases=objects(case_doc, "cases"),
        procs=objects(proc_doc, "procedures"),
        data=objects(data_doc, "data_items"),
        env=objects(env_doc, "environment_items"),
        user_decs=user_decs,
        model_decs=model_decs,
        decs=user_decs + model_decs,
        coverage_map=objects(case_doc, "coverage_map"),
    )


def _variant_of(model: Any) -> Optional[str]:
    """与 checks._shared.model_variant_of 同规则的模块内私有实现。"""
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


def _boundary_points(boundary: Any, cls: Any, method: str) -> list[str]:
    """用 Decimal(str(x)) 计算边界点值（二值/三值规则），返回字符串列表。"""
    boundary = _as_dict(boundary)
    cls = _as_dict(cls)
    low = _decimal_of(cls.get("min"))
    high = _decimal_of(cls.get("max"))
    step = _decimal_of(cls.get("step"))
    if low is None or high is None or step is None:
        return []
    side = boundary.get("side")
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


def _decision_chains(ctx: _Context) -> dict[str, dict[str, Any]]:
    """订正链与末端表：DEC 编号 → chain/tail/status/tail_entry。"""
    entries: dict[str, dict[str, Any]] = {}
    for dec in ctx.decs:
        dec = _as_dict(dec)
        dec_id = dec.get("id")
        if isinstance(dec_id, str) and dec_id not in entries:
            entries[dec_id] = dec
    edges: dict[str, tuple[int, str]] = {}
    for dec_id, dec in entries.items():
        match = _DEC_ID_RE.match(dec_id)
        if match is None:
            continue
        source_number = int(match.group(1))
        decision = _text(dec.get("decision"))
        target_match = vocab.DEC_CORRECTION_RE.match(decision)
        if target_match is None:
            target_match = vocab.DEC_REVOKE_RE.match(decision)
        if target_match is None:
            continue
        target = vocab.PREFIX_DEC + target_match.group(1)
        kept = edges.get(target)
        if kept is None or source_number > kept[0]:
            edges[target] = (source_number, dec_id)
    result: dict[str, dict[str, Any]] = {}
    for dec_id in sorted(entries, key=_id_sort_key):
        chain = [dec_id]
        visited = {dec_id}
        current = dec_id
        status = "有效末端"
        while True:
            next_edge = edges.get(current)
            if next_edge is None:
                break
            nxt = next_edge[1]
            if nxt in visited:
                status = "检测到环"
                break
            chain.append(nxt)
            visited.add(nxt)
            current = nxt
        tail = chain[-1]
        tail_entry = entries.get(tail)
        if status != "检测到环":
            decision = _text(_as_dict(tail_entry).get("decision"))
            if decision.startswith("撤销 " + vocab.PREFIX_DEC):
                status = "已撤销，不作为有效约定"
        result[dec_id] = {
            "chain": chain,
            "tail": tail,
            "status": status,
            "tail_entry": tail_entry,
        }
    return result


def _tcov_element_ids(tcov: Any, tm_id: str) -> list[str]:
    """TCOV 中 trace_refs 指向 tm_id 的 element_ids（去重保序）。"""
    result: list[str] = []
    for ref in _as_list(_as_dict(tcov).get("trace_refs")):
        ref = _as_dict(ref)
        if _text(ref.get("tm_ref")) != tm_id:
            continue
        for element_id in _str_list(ref.get("element_ids")):
            if element_id not in result:
                result.append(element_id)
    return result


def _combo_forbid_hit(tcov: Any, tm_id: str, forbid: Any) -> bool:
    """TCOV 是否命中组合模型的一条 forbid：元素含 forbid 全部键值对。"""
    tcov = _as_dict(tcov)
    has_ref = any(
        _text(_as_dict(ref).get("tm_ref")) == tm_id
        for ref in _as_list(tcov.get("trace_refs"))
    )
    if not has_ref:
        return False
    forbid_dict = _as_dict(forbid)
    if not forbid_dict:
        return False
    pairs: dict[str, str] = {}
    for element_id in _tcov_element_ids(tcov, tm_id):
        name, sep, value = element_id.partition("=")
        if sep:
            pairs[name] = value
    return all(
        pairs.get(name) == value for name, value in forbid_dict.items()
    )


def _ast_literal_value(node: ast.AST) -> tuple[bool, Any]:
    try:
        return True, ast.literal_eval(node)
    except (ValueError, TypeError, SyntaxError, MemoryError, RecursionError):
        return False, None


def _ast_const_text(
    node: ast.AST, constants: dict[str, Any]
) -> Optional[str]:
    ok, _value = _ast_literal_value(node)
    if ok:
        return ast.unparse(node)
    if isinstance(node, ast.Name) and node.id in constants:
        return f"{node.id}（={constants[node.id]!r}）"
    return None


def _exit_callee(func: ast.AST) -> Optional[str]:
    if (
        isinstance(func, ast.Attribute)
        and func.attr == "exit"
        and isinstance(func.value, ast.Name)
        and func.value.id == "sys"
    ):
        return "sys.exit"
    if isinstance(func, ast.Name) and func.id == "exit":
        return "exit"
    return None


def _index_python_file(path: Path, rel: str) -> list[str]:
    try:
        text = path.read_text(encoding="utf-8")
        tree = ast.parse(text)
    except (OSError, UnicodeDecodeError, SyntaxError, ValueError):
        return [f"（跳过无法解析的文件：{rel}）"]
    constants: dict[str, Any] = {}
    items: list[tuple[int, int, int, str]] = []
    sequence = 0
    for node in tree.body:
        targets: list[ast.Name] = []
        value_node: Optional[ast.AST] = None
        if isinstance(node, ast.Assign):
            targets = [t for t in node.targets if isinstance(t, ast.Name)]
            value_node = node.value
        elif isinstance(node, ast.AnnAssign):
            if isinstance(node.target, ast.Name):
                targets = [node.target]
            value_node = node.value
        if value_node is None or not targets:
            continue
        ok, value = _ast_literal_value(value_node)
        if not ok:
            continue
        for target in targets:
            constants[target.id] = value
        names = "、".join(target.id for target in targets)
        items.append(
            (
                node.lineno,
                node.col_offset,
                sequence,
                f"常量 {names} = {value!r}",
            )
        )
        sequence += 1
    for node in ast.walk(tree):
        lineno = getattr(node, "lineno", 0)
        col = getattr(node, "col_offset", 0)
        parts: list[str] = []
        if isinstance(node, ast.Call):
            callee = _exit_callee(node.func)
            if callee is not None:
                args = [
                    _ast_const_text(arg, constants) or ast.unparse(arg)
                    for arg in node.args
                ]
                args_text = "，".join(args) if args else "（无参数）"
                parts.append(f"{callee}({args_text})")
        elif isinstance(node, ast.Return) and node.value is not None:
            value_text = _ast_const_text(node.value, constants)
            if value_text is not None:
                parts.append(f"return {value_text}")
        elif isinstance(node, (ast.If, ast.While)):
            keyword = "if" if isinstance(node, ast.If) else "while"
            parts.append(f"{keyword} 条件：{ast.unparse(node.test)}")
        elif (
            isinstance(node, ast.Constant)
            and isinstance(node.value, str)
            and len(node.value) >= 4
        ):
            parts.append(f"字符串：{node.value}")
        for part in parts:
            items.append((lineno, col, sequence, part))
            sequence += 1
    items.sort(key=lambda item: (item[0], item[1], item[2]))
    return [f"{rel}:{lineno}：{part}" for lineno, _c, _s, part in items]


def _index_regex_file(path: Path, rel: str, is_js: bool) -> list[str]:
    try:
        text = path.read_text(encoding="utf-8")
    except (OSError, UnicodeDecodeError):
        return [f"（跳过无法解析的文件：{rel}）"]
    lines: list[str] = []
    for lineno, raw in enumerate(text.splitlines(), start=1):
        found: list[str] = []
        if is_js:
            if _JS_LINE_RE.search(raw):
                found.append(raw)
        else:
            for pattern in (_SHELL_EXIT_RE, _SHELL_RETURN_RE):
                for match in pattern.finditer(raw):
                    found.append(match.group(0).strip())
        for pattern in _STRING_LITERAL_RES:
            for match in pattern.finditer(raw):
                found.append(f"字符串：{match.group(1)}")
        for item in dict.fromkeys(found):
            lines.append(f"{rel}:{lineno}：{item}")
    return lines


def _index_source_file(path: Path, rel: str) -> list[str]:
    suffix = path.suffix.lower()
    if suffix == ".py":
        return _index_python_file(path, rel)
    if suffix in _JS_SUFFIXES:
        return _index_regex_file(path, rel, True)
    if suffix in _SHELL_SUFFIXES:
        return _index_regex_file(path, rel, False)
    return [f"（按扩展名跳过：{rel}）"]


def _source_rel(path: Path, root: Path) -> str:
    try:
        return path.relative_to(root).as_posix()
    except (ValueError, OSError):
        return path.name


def _source_files(source: Path) -> list[Path]:
    if source.is_file():
        return [source]
    if not source.is_dir():
        return []
    files: list[Path] = []
    for dirpath, dirnames, filenames in os.walk(source, followlinks=False):
        current = Path(dirpath)
        dirnames[:] = sorted(
            name
            for name in dirnames
            if name not in _SKIP_SOURCE_DIRS
            and not (current / name).is_symlink()
        )
        for name in filenames:
            candidate = current / name
            if not candidate.is_symlink():
                files.append(candidate)
    files.sort(key=lambda item: _source_rel(item, source))
    return files


def _source_index(sources: Sequence[Path], base: Path) -> list[str]:
    """组 4 源码静态索引：ast.parse 与正则，绝不执行源码。"""
    lines: list[str] = []
    for source in sources:
        source = Path(source)
        files = _source_files(source)
        root = source if source.is_dir() else source.parent
        for path in files:
            try:
                rel = path.relative_to(base).as_posix()
            except (ValueError, OSError):
                rel = _source_rel(path, root)
            lines.extend(_index_source_file(path, rel))
    return lines


def _tree_path(
    node: Any, target_id: str
) -> Optional[list[tuple[str, str]]]:
    node = _as_dict(node)
    node_id = node.get("id")
    if not isinstance(node_id, str):
        return None
    label = _text(node.get("label"))
    if node_id == target_id:
        return [(node_id, label)]
    for child in _as_list(node.get("children")):
        sub = _tree_path(child, target_id)
        if sub is not None:
            return [(node_id, label)] + sub
    return None


def _tree_counts(tree: Any) -> tuple[int, int]:
    """返回 (顶层分类数, 叶节点数)。"""
    tree = _as_dict(tree)
    children = _as_list(tree.get("children"))
    top = len(children)
    leaves = 0
    stack = list(children)
    while stack:
        node = stack.pop()
        if not isinstance(node, dict):
            continue
        sub = _as_list(node.get("children"))
        if sub:
            stack.extend(sub)
        else:
            leaves += 1
    return (top, leaves)


def _expand_element(model: Any, element_id: str) -> str:
    """按所属 model_form 与档位展开单个元素 id。"""
    model = _as_dict(model)
    form = model.get("model_form")
    if form == "状态转移":
        if _variant_of(model) == vocab.STATE_VARIANT_ALL:
            return f"状态「{element_id}」"
        transition = _find_in_list(
            _as_list(model.get("transitions")), element_id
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
        rule = _find_in_list(_as_list(model.get("rules")), element_id)
        if rule is None:
            return f"{element_id}（未找到规则）"
        condition_stubs = [
            stub for stub in _as_list(model.get("condition_stubs"))
            if isinstance(stub, dict)
        ]
        action_stubs = [
            stub for stub in _as_list(model.get("action_stubs"))
            if isinstance(stub, dict)
        ]
        conditions = _as_dict(rule.get("conditions"))
        actions = _as_dict(rule.get("actions"))
        condition_parts = []
        condition_tuple = []
        for stub in condition_stubs:
            stub_id = _text(stub.get("id"))
            stub_name = _text(stub.get("name"))
            value = conditions.get(stub_id)
            value_text = value if isinstance(value, str) else "（缺）"
            condition_parts.append(f"{stub_id}/{stub_name}={value_text}")
            condition_tuple.append(value_text)
        action_parts = []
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
        path = _tree_path(model.get("tree"), element_id)
        if path is None:
            return f"{element_id}（未找到节点）"
        return " > ".join(f"{nid}({label})" for nid, label in path)
    if form == "等价类":
        cls = _find_in_list(_as_list(model.get("classes")), element_id)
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
            _as_list(model.get("boundaries")), element_id
        )
        if boundary is None:
            return f"{element_id}（未找到边界）"
        class_id = _text(boundary.get("class_id"))
        cls = _find_in_list(_as_list(model.get("classes")), class_id)
        cls_dict = _as_dict(cls)
        method = _text(model.get("boundary_method"))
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
            _as_list(model.get("scenarios")), element_id
        )
        if scenario is None:
            return f"{element_id}（未找到场景）"
        actors: dict[str, str] = {}
        for actor in _as_list(model.get("actors")):
            if isinstance(actor, dict) and isinstance(actor.get("id"), str):
                actors[actor["id"]] = _text(actor.get("name"))
        steps: dict[str, dict[str, Any]] = {}
        for step in _as_list(model.get("steps")):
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
            + ("；".join(step_texts) if step_texts else vocab.EMPTY_LIST_MARK)
        )
    return f"{element_id}（未知形态）"


def _expand_elements(model: Any, element_ids: list[str]) -> str:
    form = _text(_as_dict(model).get("model_form"))
    expanded = [
        _expand_element(model, element_id) for element_id in element_ids
    ]
    if form == "状态转移" and _variant_of(model) != vocab.STATE_VARIANT_ALL:
        return " → ".join(expanded)
    return "、".join(expanded)


def _expand_tcov(ctx: _Context, tcov: Any) -> list[str]:
    """展开一条 TCOV：头行、infeasible_reason、trace_refs 与 target_value。"""
    tcov = _as_dict(tcov)
    tcov_id = _text(tcov.get("id"))
    lines = [
        f"{tcov_id}｜{_text(tcov.get('technique'))}｜"
        f"{_text(tcov.get('variant'))}｜{_text(tcov.get('description'))}"
    ]
    reason = _text(tcov.get("infeasible_reason"))
    if _has_infeasible_reason(tcov.get("infeasible_reason")):
        lines.append(f"infeasible_reason：{reason}")
    for ref in _as_list(tcov.get("trace_refs")):
        ref = _as_dict(ref)
        tm_ref = _text(ref.get("tm_ref"))
        element_ids = _str_list(ref.get("element_ids"))
        ids_text = (
            "、".join(element_ids) if element_ids else vocab.EMPTY_LIST_MARK
        )
        model = _find_model(ctx, tm_ref)
        if model is None:
            lines.append(f"trace_ref：{tm_ref}（缺失） → {ids_text}")
            continue
        expanded = _expand_elements(model, element_ids) or vocab.EMPTY_LIST_MARK
        lines.append(f"trace_ref：{tm_ref} → {ids_text}：{expanded}")
    target = tcov.get("target_value")
    if target is not None and not isinstance(target, bool):
        lines.append(f"target_value={_num_text(target)}")
    return lines


def _model_structure_summary(model: dict[str, Any], form: Any) -> str:
    if form == "状态转移":
        states = _str_list(model.get("states"))
        events = _str_list(model.get("events"))
        transitions = _as_list(model.get("transitions"))
        return (
            f"states=[{'、'.join(states)}]；events=[{'、'.join(events)}]；"
            f"transitions={len(transitions)} 条"
        )
    if form == "判定表":
        condition_stubs = _as_list(model.get("condition_stubs"))
        action_stubs = _as_list(model.get("action_stubs"))
        rules = _as_list(model.get("rules"))
        return (
            f"condition_stubs={len(condition_stubs)} 个；"
            f"action_stubs={len(action_stubs)} 个；rules={len(rules)} 条"
        )
    if form == "分类树":
        top, leaves = _tree_counts(model.get("tree"))
        return f"顶层分类={top} 个；叶={leaves} 个"
    if form == "等价类":
        return f"classes={len(_as_list(model.get('classes')))} 个"
    if form == "组合":
        parameter_parts = []
        for param in _as_list(model.get("parameters")):
            param = _as_dict(param)
            values = _str_list(param.get("values"))
            parameter_parts.append(
                f"{_text(param.get('name'))}=[{'、'.join(values)}]"
            )
        parameters_text = "；".join(parameter_parts) or vocab.EMPTY_LIST_MARK
        constraints = _as_list(model.get("constraints"))
        base_values = model.get("base_values")
        if isinstance(base_values, dict) and base_values:
            base_parts = [
                f"{key}={_text(value)}" for key, value in base_values.items()
            ]
            base_text = "、".join(base_parts)
        else:
            base_text = vocab.EMPTY_LIST_MARK
        return (
            f"strength={_text(model.get('strength')) or vocab.EMPTY_LIST_MARK}；"
            f"parameters={parameters_text}；constraints={len(constraints)} 条；"
            f"base_values={base_text}"
        )
    if form == "边界值":
        class_parts = []
        for cls in _as_list(model.get("classes")):
            cls = _as_dict(cls)
            class_parts.append(
                f"{_text(cls.get('name'))}"
                f"[{_num_text(cls.get('min'))}, {_num_text(cls.get('max'))}]"
                f" step={_num_text(cls.get('step'))}"
                f" param={_text(cls.get('param'))}"
            )
        classes_text = "；".join(class_parts) or vocab.EMPTY_LIST_MARK
        boundaries = _as_list(model.get("boundaries"))
        method_text = (
            _text(model.get("boundary_method")) or vocab.EMPTY_LIST_MARK
        )
        return (
            f"boundary_method={method_text}；"
            f"classes={classes_text}；boundaries={len(boundaries)} 个"
        )
    if form == "场景":
        return (
            f"actors={len(_as_list(model.get('actors')))} 个；"
            f"steps={len(_as_list(model.get('steps')))} 个；"
            f"scenarios={len(_as_list(model.get('scenarios')))} 个"
        )
    return vocab.EMPTY_LIST_MARK


def _model_summary_lines(model: Any) -> list[str]:
    model = _as_dict(model)
    tm_id = _text(model.get("id"))
    form = _text(model.get("model_form"))
    variant = _variant_of(model)
    if variant is None:
        variant_text = "无法判定"
    elif variant == "":
        variant_text = "无"
    else:
        variant_text = variant
    risk = model.get("risk_level")
    risk_text = risk if isinstance(risk, str) and risk != "" else "无"
    lines = [
        f"{tm_id}｜{form}｜档位 {variant_text}｜risk_level {risk_text}｜"
        f"goal {_text(model.get('goal'))}"
    ]
    strategy = _as_dict(model.get("strategy"))
    techniques = _str_list(strategy.get("techniques"))
    note = _text(strategy.get("note"))
    lines.append(
        f"strategy.techniques："
        f"{'、'.join(techniques) if techniques else vocab.EMPTY_LIST_MARK}；"
        f"strategy.note：{note if note else '（空）'}"
    )
    lines.append("结构摘要：" + _model_structure_summary(model, form))
    return lines


def _expand_models(ctx: _Context) -> list[str]:
    """模型摘要 + 全部 TCOV 展开，供共享材料与附件复用。"""
    lines: list[str] = []
    for model in ctx.models:
        lines.extend(_model_summary_lines(model))
    for tcov in ctx.tcovs:
        lines.extend(_expand_tcov(ctx, tcov))
    return lines


def _split_sections(text: str) -> list[tuple[str, str]]:
    """按 `## ` 二级标题整节切分，返回 (标题行, 含标题的整节原文)。"""
    sections: list[tuple[str, str]] = []
    heading: Optional[str] = None
    buffer: list[str] = []
    for line in text.splitlines(keepends=True):
        if line.startswith("## "):
            if heading is not None:
                sections.append((heading, "".join(buffer)))
            heading = line.rstrip("\r\n")
            buffer = [line]
        elif heading is not None:
            buffer.append(line)
    if heading is not None:
        sections.append((heading, "".join(buffer)))
    return sections


def _load_criteria(path: Path = CRITERIA_PATH) -> dict[str, str]:
    """按固定二级标题抽取总则、判据组 1～8 与整体审查判据原文。"""
    path = Path(path)
    try:
        text = path.read_text(encoding="utf-8")
    except (OSError, UnicodeDecodeError):
        raise loader.InputError(f"读不了判据文件：{path}")
    result: dict[str, str] = {}
    for heading, section in _split_sections(text):
        key: Optional[str] = None
        if heading == vocab.CRITERIA_TOTAL_HEADING:
            key = "总则"
        elif heading == vocab.CRITERIA_OVERALL_HEADING:
            key = "整体审查判据"
        elif heading.startswith(vocab.CRITERIA_GROUP_PREFIX):
            match = _GROUP_HEADING_RE.match(heading)
            if match is None:
                raise loader.InputError(f"判据组标题格式不对：{heading}")
            number = int(match.group(1))
            if not 1 <= number <= vocab.GROUP_COUNT:
                raise loader.InputError(
                    f"判据组编号超出 1～{vocab.GROUP_COUNT}：{heading}"
                )
            key = f"判据组 {number}"
        else:
            continue
        if key in result:
            raise loader.InputError(f"判据文件标题重复：{heading}")
        result[key] = section
    required = (
        ["总则"]
        + [f"判据组 {n}" for n in range(1, vocab.GROUP_COUNT + 1)]
        + ["整体审查判据"]
    )
    missing = [name for name in required if name not in result]
    if missing:
        raise loader.InputError("判据文件缺节：" + "、".join(missing))
    return result


def _abs_path(path: Path) -> str:
    try:
        return str(Path(path).resolve())
    except OSError:
        return str(path)


def _source_lines(request: PrepReviewRequest, label: str) -> list[str]:
    if not request.sources:
        return [
            f"- {label}：未提供源码路径，对照测试依据审，不因未查源码报不符合"
        ]
    lines = [f"- {label}："]
    for path in request.sources:
        lines.append(f"  - {_abs_path(path)}")
    return lines


def _user_summary_display(material: _Material) -> str:
    if material.request.user_summary is None:
        return "未提供用户输入摘要"
    return _abs_path(material.request.out_dir / vocab.USER_SUMMARY_MD)


def _code_block(text: str) -> str:
    runs = _BACKTICK_RUN_RE.findall(text)
    fence_len = max([3] + [len(run) + 1 for run in runs])
    fence = "`" * fence_len
    body = text.rstrip("\n")
    return f"{fence}text\n{body}\n{fence}"


def _escape_cell(text: str) -> str:
    return text.replace("|", "\\|")


def _cell_text(text: str) -> str:
    squashed = _squash(text)
    if squashed == "":
        return "（空）"
    return _escape_cell(squashed)


def _cell_list(items: list[str]) -> str:
    if not items:
        return vocab.EMPTY_LIST_MARK
    return _escape_cell("、".join(items))


def _list_text(items: list[str]) -> str:
    return "、".join(items) if items else vocab.EMPTY_LIST_MARK


def _value_text(value: str) -> str:
    return value if value != "" else "（空）"


def _raw_block(text: str) -> str:
    return _code_block(text) if text != "" else "（空）"


def _sentences(text: str) -> list[str]:
    """按句号、分号、换行、圈码与序号切分句，去空串并去首尾空白。"""
    if not text:
        return []
    return [
        part.strip()
        for part in _SENTENCE_SPLIT_RE.split(text)
        if part.strip()
    ]


def _clause_hits(text: str, words: Sequence[str]) -> list[tuple[str, str]]:
    """逐分句返回 (命中词, 分句原文)；同分句多命中按 words 顺序产出。"""
    hits: list[tuple[str, str]] = []
    for sentence in _sentences(text):
        for word in words:
            if word in sentence:
                hits.append((word, sentence))
    return hits


def _common_path_lines(
    material: _Material,
    json_label: str = "- 六个 JSON",
    shared_suffix: str = "",
) -> dict[str, list[str]]:
    """六 JSON、依据、源码、rules、shared、user-summary 的路径行。

    各调用方按自己的顺序拼接并追加专属路径。
    """
    request = material.request
    json_lines = [json_label + "："]
    for name in loader.SIX_FILES:
        json_lines.append(f"  - {name}：{_abs_path(request.root / name)}")
    basis_lines = ["- 测试依据文件："]
    for path in request.basis:
        basis_lines.append(f"  - {_abs_path(path)}")
    return {
        "json": json_lines,
        "basis": basis_lines,
        "sources": _source_lines(request, "源码路径"),
        "rules": [
            f"- {vocab.RULES_TXT}："
            f"{_abs_path(request.out_dir / vocab.RULES_TXT)}"
        ],
        "shared": [
            f"- {vocab.SHARED_MD}{shared_suffix}："
            f"{_abs_path(request.out_dir / vocab.SHARED_MD)}"
        ],
        "user_summary": [
            f"- {vocab.USER_SUMMARY_MD}：{_user_summary_display(material)}"
        ],
    }


def _shared_paths_lines(material: _Material) -> list[str]:
    paths = _common_path_lines(
        material, json_label="- 六个 JSON（按 loader.SIX_FILES 顺序）"
    )
    lines = ["## 材料绝对路径", ""]
    lines.extend(paths["json"])
    lines.extend(paths["basis"])
    lines.extend(paths["sources"])
    lines.extend(paths["rules"])
    lines.extend(paths["user_summary"])
    lines.extend(paths["shared"])
    return lines


def _boundary_lines() -> list[str]:
    return [
        "## 工具硬边界与阅读范围",
        "",
        "### 测试项与源码工具硬边界",
        "",
        HARD_BOUNDARY_TEXT,
        "",
        "### 跨条目阅读与限条目的统一解释",
        "",
        CROSS_ITEM_TEXT,
    ]


def _models_section_lines(ctx: _Context) -> list[str]:
    lines = ["## 模型摘要", ""]
    if not ctx.models:
        lines.append(vocab.EMPTY_LIST_MARK)
        return lines
    for index, model in enumerate(ctx.models):
        if index:
            lines.append("")
        lines.extend(_model_summary_lines(model))
    return lines


def _tcov_section_lines(material: _Material) -> list[str]:
    ctx = material.ctx
    lines = ["## TCOV 元素展开与反向映射", ""]
    if ctx.tcovs:
        for index, tcov in enumerate(ctx.tcovs):
            if index:
                lines.append("")
            lines.extend(_expand_tcov(ctx, tcov))
    else:
        lines.append(vocab.EMPTY_LIST_MARK)

    lines.extend(["", "### TC → 所覆盖 TCOV", ""])
    tc_to_tcovs = _tc_to_tcovs(ctx)
    if ctx.cases:
        for case in ctx.cases:
            tc_id = _text(case.get("id"))
            covered = tc_to_tcovs.get(tc_id, [])
            lines.append(
                f"{tc_id}："
                + ("、".join(covered) if covered else vocab.EMPTY_LIST_MARK)
            )
    else:
        lines.append(vocab.EMPTY_LIST_MARK)

    lines.extend(["", "### TCOV → 覆盖它的 TC", ""])
    tcov_to_tcs = _tcov_to_tcs(ctx)
    if ctx.tcovs:
        for tcov in ctx.tcovs:
            tcov_id = _text(tcov.get("id"))
            refs = tcov_to_tcs.get(tcov_id, [])
            lines.append(
                f"{tcov_id}："
                + ("、".join(refs) if refs else vocab.EMPTY_LIST_MARK)
            )
    else:
        lines.append(vocab.EMPTY_LIST_MARK)

    lines.extend(["", "### TC 宿主 TP 与位次", ""])
    host = _tc_host_tps(ctx)
    if ctx.cases:
        for case in ctx.cases:
            tc_id = _text(case.get("id"))
            entries = host.get(tc_id, [])
            if entries:
                parts = [
                    f"{tp_id}（executor：{executor}，位次：{pos}）"
                    for tp_id, executor, pos in entries
                ]
                lines.append(f"{tc_id}：{'；'.join(parts)}")
            else:
                lines.append(f"{tc_id}：无宿主 TP")
    else:
        lines.append(vocab.EMPTY_LIST_MARK)

    lines.extend(["", "### common_preconditions 原文", ""])
    common = _common_preconditions(ctx)
    if common.strip() == "":
        lines.append("（空）")
    else:
        lines.append(_code_block(common))

    lines.extend(["", "### pre_tc_refs 传递闭包摘要", ""])
    if ctx.cases:
        for case in ctx.cases:
            tc_id = _text(case.get("id"))
            direct = _str_list(case.get("pre_tc_refs"))
            closure = _pre_tc_closure(ctx, tc_id)
            direct_text = (
                "、".join(direct) if direct else vocab.EMPTY_LIST_MARK
            )
            closure_text = (
                "、".join(closure) if closure else vocab.EMPTY_LIST_MARK
            )
            lines.append(
                f"{tc_id}：直接前置={direct_text}；传递闭包={closure_text}"
            )
            for ref in closure:
                ref_case = _find_case(ctx, ref)
                if ref_case is None:
                    continue
                lines.append(
                    f"{ref}："
                    f"goal={_squash(_text(ref_case.get('goal')))}；"
                    f"preconditions="
                    f"{_squash(_text(ref_case.get('preconditions')))}；"
                    f"input={_squash(_text(ref_case.get('input')))}；"
                    f"expected={_squash(_text(ref_case.get('expected')))}"
                )
    else:
        lines.append(vocab.EMPTY_LIST_MARK)
    return lines


def _overview_section_lines(material: _Material) -> list[str]:
    ctx = material.ctx
    tc_to_tcovs = _tc_to_tcovs(ctx)
    lines = [
        "## 跨条目全量一行总览表",
        "",
        "| id | data_refs | pre_tc_refs | 所属 TCOV | "
        "input（压缩空白） | preconditions | expected |",
        "|:---|:---|:---|:---|:---|:---|:---|",
    ]
    for case in ctx.cases:
        tc_id = _text(case.get("id"))
        cells = [
            _cell_text(tc_id),
            _cell_list(_str_list(case.get("data_refs"))),
            _cell_list(_str_list(case.get("pre_tc_refs"))),
            _cell_list(tc_to_tcovs.get(tc_id, [])),
            _cell_text(_text(case.get("input"))),
            _cell_text(_text(case.get("preconditions"))),
            _cell_text(_text(case.get("expected"))),
        ]
        lines.append("| " + " | ".join(cells) + " |")
    if not ctx.cases:
        lines.extend(["", vocab.EMPTY_LIST_MARK])
    return lines


def _tc_codes(expected: str) -> set[str]:
    """expected 中退出码数字与大写错误码 token 的并集。"""
    codes: set[str] = set()
    for pattern in _CLUSTER_EXIT_RES:
        for match in pattern.finditer(expected):
            codes.add(match.group(1))
    for match in _CLUSTER_CODE_RE.finditer(expected):
        codes.add(match.group(0))
    return codes


def _clusters_by_category(
    ctx: _Context,
) -> list[tuple[str, list[tuple[str, list[str]]]]]:
    """按 a/b/c/d 类别生成 (类别, [(键说明, 成员 TC 列表)])，仅成员 ≥2。"""
    cases = [
        (case["id"], case)
        for case in ctx.cases
        if isinstance(case.get("id"), str)
    ]
    current = {tc_id for tc_id, _case in cases}

    flag_groups: dict[tuple[str, ...], list[str]] = {}
    cmd_groups: dict[str, list[str]] = {}
    prefix_groups: dict[str, list[str]] = {}
    for tc_id, case in cases:
        input_text = _text(case.get("input"))
        flags = tuple(
            sorted({
                match.strip()
                for match in _CLUSTER_FLAG_RE.findall(input_text)
            })
        )
        if flags:
            flag_groups.setdefault(flags, []).append(tc_id)
        squashed = _squash(input_text)
        command = ""
        for token in squashed.split(" "):
            if token and _CLUSTER_CMD_WORD_RE.fullmatch(token):
                command = token
                break
        if command:
            cmd_groups.setdefault(command, []).append(tc_id)
        if squashed:
            prefix_groups.setdefault(
                squashed[:_CLUSTER_PREFIX_LEN], []
            ).append(tc_id)

    a_blocks: list[tuple[str, list[str]]] = []
    for flags in sorted(flag_groups):
        members = flag_groups[flags]
        if len(members) >= 2:
            a_blocks.append(("旗标集合=" + " ".join(flags), members))
    for command in sorted(cmd_groups):
        members = cmd_groups[command]
        if len(members) >= 2:
            a_blocks.append((f"命令主词={command}", members))
    for prefix in sorted(prefix_groups):
        members = prefix_groups[prefix]
        if len(members) >= 2:
            a_blocks.append((f"input 前缀={prefix}", members))

    data_groups: dict[str, list[str]] = {}
    for tc_id, case in cases:
        seen: set[str] = set()
        for data_id in _str_list(case.get("data_refs")):
            if data_id in seen:
                continue
            seen.add(data_id)
            data_groups.setdefault(data_id, []).append(tc_id)
    b_blocks = [
        (f"data_refs={data_id}", data_groups[data_id])
        for data_id in sorted(data_groups, key=_id_sort_key)
        if len(data_groups[data_id]) >= 2
    ]

    tcov_to_tcs = _tcov_to_tcs(ctx)
    c_blocks: list[tuple[str, list[str]]] = []
    tcov_ids = set(_tcov_ids(ctx)) | set(tcov_to_tcs)
    for tcov_id in _sorted_ids(list(tcov_ids)):
        members = [
            tc_id
            for tc_id in tcov_to_tcs.get(tcov_id, [])
            if tc_id in current
        ]
        if len(members) >= 2:
            c_blocks.append((f"覆盖同一 TCOV={tcov_id}", members))

    tcov_by_id: dict[str, Any] = {}
    for tcov in ctx.tcovs:
        tcov_id = tcov.get("id")
        if isinstance(tcov_id, str):
            tcov_by_id[tcov_id] = tcov
    tc_to_tcovs = _tc_to_tcovs(ctx)
    d_groups: dict[tuple[str, str], list[str]] = {}
    for tc_id, case in cases:
        codes = _tc_codes(_text(case.get("expected")))
        tms: set[str] = set()
        for tcov_id in tc_to_tcovs.get(tc_id, []):
            tcov = _as_dict(tcov_by_id.get(tcov_id))
            for ref in _as_list(tcov.get("trace_refs")):
                tm_ref = _as_dict(ref).get("tm_ref")
                if isinstance(tm_ref, str):
                    tms.add(tm_ref)
        for code in codes:
            for tm_id in tms:
                d_groups.setdefault((code, tm_id), []).append(tc_id)
    d_blocks = [
        (f"代码或退出码={code}，TM={tm_id}", d_groups[(code, tm_id)])
        for code, tm_id in sorted(
            d_groups, key=lambda item: (item[0], _id_sort_key(item[1]))
        )
        if len(d_groups[(code, tm_id)]) >= 2
    ]
    return [
        ("a", a_blocks),
        ("b", b_blocks),
        ("c", c_blocks),
        ("d", d_blocks),
    ]


def _render_cluster_block(
    ctx: _Context, key: str, members: list[str]
) -> list[str]:
    lines = [f"### 簇 {key}", "", "成员：" + "、".join(members)]
    for tc_id in members:
        case = _as_dict(_find_case(ctx, tc_id))
        for field in ("input", "preconditions", "expected"):
            lines.append("")
            lines.append(f"{tc_id}｜{field}：")
            lines.append(_raw_block(_text(case.get(field))))
    data_ids: list[str] = []
    for tc_id in members:
        case = _as_dict(_find_case(ctx, tc_id))
        for data_id in _str_list(case.get("data_refs")):
            if data_id not in data_ids:
                data_ids.append(data_id)
    data_ids = sorted(data_ids, key=_id_sort_key)
    if data_ids:
        lines.append("")
        lines.append("data_refs 指向的 DATA.description 原文：")
        for data_id in data_ids:
            lines.append("")
            lines.append(f"{data_id}｜description：")
            item = _find_in_list(ctx.data, data_id)
            if item is None:
                lines.append("（未找到）")
                continue
            lines.append(_raw_block(_text(item.get("description"))))
    return lines


def _render_clusters(material: _Material) -> list[str]:
    """高相关簇表：a/b/c/d 四类，只输出成员数 ≥2 的簇。"""
    categories = _clusters_by_category(material.ctx)
    lines: list[str] = []
    for category, entries in categories:
        for index, (description, members) in enumerate(entries, start=1):
            if lines:
                lines.append("")
            lines.extend(
                _render_cluster_block(
                    material.ctx,
                    f"{category}{index}：{description}",
                    members,
                )
            )
    return lines if lines else [vocab.EMPTY_LIST_MARK]


def _render_shared(material: _Material) -> str:
    ctx = material.ctx
    blocks = [
        "# 审核共享对照材料",
        "\n".join(_shared_paths_lines(material)),
        "\n".join(_boundary_lines()),
        "\n".join(_models_section_lines(ctx)),
        "\n".join(_tcov_section_lines(material)),
        "\n".join(_overview_section_lines(material)),
        "\n".join(["## 高相关簇表", ""] + list(_render_clusters(material))),
    ]
    return "\n\n".join(block.rstrip("\n") for block in blocks) + "\n"


def _criteria_block(sections: list[str]) -> str:
    chunks = [
        section.strip("\n")
        for section in sections
        if section and section.strip("\n")
    ]
    body = "\n\n".join(chunks) if chunks else vocab.EMPTY_LIST_MARK
    return "## 判据原文\n\n" + body


def _keys_text(keys: list[str]) -> str:
    return "、".join(keys) if keys else vocab.EMPTY_LIST_MARK


def _pair_keys(ctx: _Context) -> list[str]:
    """组 6 应审对键：可行 TCOV 在 coverage_map 行的全部 tc_refs。"""
    tcov_by_id: dict[str, dict[str, Any]] = {}
    for tcov in ctx.tcovs:
        tcov_id = tcov.get("id")
        if isinstance(tcov_id, str):
            tcov_by_id[tcov_id] = tcov
    first_rows: dict[str, dict[str, Any]] = {}
    for row in ctx.coverage_map:
        tcov_id = row.get("tcov")
        if isinstance(tcov_id, str) and tcov_id not in first_rows:
            first_rows[tcov_id] = row
    pairs: set[str] = set()
    for tcov_id, tcov in tcov_by_id.items():
        if _has_infeasible_reason(tcov.get("infeasible_reason")):
            continue
        row = first_rows.get(tcov_id)
        if row is None:
            continue
        for tc_id in _str_list(row.get("tc_refs")):
            pairs.add(f"{tc_id}|{tcov_id}")
    return sorted(pairs, key=_pair_sort_key)


def _group_keys(ctx: _Context, group: int) -> list[str]:
    tc_ids = _sorted_ids(_case_ids(ctx))
    tp_ids = _sorted_ids(_proc_ids(ctx))
    tm_ids = _sorted_ids(_model_ids(ctx))
    if group in (1, 2, 4):
        return tc_ids
    if group == 3:
        return _sorted_ids(tc_ids + tp_ids)
    if group == 5:
        return _sorted_ids(tm_ids + _tcov_ids(ctx))
    if group == 6:
        return _pair_keys(ctx)
    if group == 7:
        return _sorted_ids(
            tc_ids + tp_ids + _data_ids(ctx) + _env_ids(ctx)
        )
    if group == 8:
        return _sorted_ids(_dec_ids(ctx))
    return []


def _model_has_infeasible(model: dict[str, Any]) -> bool:
    for rule in _as_list(model.get("rules")):
        if (
            isinstance(rule, dict)
            and _has_infeasible_reason(rule.get("infeasible_reason"))
        ):
            return True
    return len(_as_list(model.get("constraints"))) > 0


def _sublist_lines(ctx: _Context, group: int) -> list[str]:
    tc_ids = _sorted_ids(_case_ids(ctx))
    tp_ids = _sorted_ids(_proc_ids(ctx))
    tm_ids = _sorted_ids(_model_ids(ctx))
    data_ids = _sorted_ids(_data_ids(ctx))
    env_ids = _sorted_ids(_env_ids(ctx))
    dec_ids = _sorted_ids(_dec_ids(ctx))
    pairs = _pair_keys(ctx)

    def line(code: str, keys: list[str]) -> str:
        return f"- {code}：{_keys_text(keys)}"

    if group == 1:
        return [line("1.1", tc_ids), line("1.2", tc_ids)]
    if group == 2:
        process_ids = [
            case["id"]
            for case in ctx.cases
            if isinstance(case.get("id"), str)
            and case.get("assertion_layer") in vocab.ASSERTION_LAYERS
            and case.get("assertion_layer") != vocab.ASSERTION_OUTPUT
        ]
        return [line("2.1", _sorted_ids(process_ids)), line("2.2", tc_ids)]
    if group == 3:
        return [
            line("3.1", tc_ids),
            line("3.2", tc_ids),
            line("3.3", _sorted_ids(tc_ids + tp_ids)),
        ]
    if group == 4:
        return [line("4.1", tc_ids), line("4.2", tc_ids), line("4.3", tc_ids)]
    if group == 5:
        infeasible_tcovs = [
            tcov["id"]
            for tcov in ctx.tcovs
            if isinstance(tcov.get("id"), str)
            and _has_infeasible_reason(tcov.get("infeasible_reason"))
        ]
        special_models = [
            model["id"]
            for model in ctx.models
            if isinstance(model.get("id"), str)
            and _model_has_infeasible(model)
        ]
        risk_models = [
            model["id"]
            for model in ctx.models
            if isinstance(model.get("id"), str)
            and model.get("model_form") in vocab.RISK_FORMS
        ]
        return [
            line("5.1", tm_ids),
            line("5.2", _sorted_ids(infeasible_tcovs + special_models)),
            line("5.4", _sorted_ids(risk_models)),
            line("5.5", tm_ids),
        ]
    if group == 6:
        return [line("6.1", pairs), line("6.2", pairs)]
    if group == 7:
        return [
            line("7.1-a", _sorted_ids(tc_ids + tp_ids)),
            line("7.1-b", tp_ids),
            line("7.2-a", tp_ids),
            line("7.2-b", tp_ids),
            line("7.2-c", tc_ids),
            line("7.3-a", data_ids),
            line("7.3-b", env_ids),
            line("7.3-c", _sorted_ids(tc_ids + tp_ids)),
        ]
    if group == 8:
        return [line("8.1", dec_ids), line("8.2", dec_ids)]
    return [vocab.EMPTY_LIST_MARK]


def _brief_paths_block(material: _Material, group: int) -> str:
    request = material.request
    paths = _common_path_lines(material)
    lines = ["## 材料绝对路径与只读边界", ""]
    lines.extend(paths["json"])
    lines.extend(paths["basis"])
    lines.extend(paths["sources"])
    lines.extend(paths["rules"])
    lines.extend(paths["shared"])
    lines.extend(paths["user_summary"])
    brief_name = vocab.BRIEF_MD_TEMPLATE.format(group)
    lines.append(f"- 本 brief：{_abs_path(request.out_dir / brief_name)}")
    report_name = vocab.REPORT_MD_TEMPLATE.format(group)
    lines.append(
        f"- {report_name}（本子代理唯一可写文件）："
        f"{_abs_path(request.out_dir / report_name)}"
    )
    lines.append("")
    lines.append(HARD_BOUNDARY_TEXT)
    lines.append("")
    lines.append(CROSS_ITEM_TEXT)
    return "\n".join(lines)


def _field_lines(item: Any, fields: Sequence[str]) -> list[str]:
    item = _as_dict(item)
    return [
        f"- {field}：{_value_text(_text(item.get(field)))}"
        for field in fields
    ]


def _fixture_lines(
    ctx: _Context, data_ids: list[str], env_ids: list[str]
) -> list[str]:
    lines: list[str] = []
    for data_id in _sorted_ids(data_ids):
        item = _find_in_list(ctx.data, data_id)
        lines.append(f"{data_id}：")
        if item is None:
            lines.append("- （未找到）")
            continue
        lines.extend(_field_lines(item, _DATA_FIELDS))
    for env_id in _sorted_ids(env_ids):
        item = _find_in_list(ctx.env, env_id)
        lines.append(f"{env_id}：")
        if item is None:
            lines.append("- （未找到）")
            continue
        lines.extend(_field_lines(item, _ENV_FIELDS))
    return lines


def _literal_parts(text: str) -> tuple[list[str], str]:
    """返回引号/反引号内片段（去定界符）与外文本（删片段后压缩空白）。"""
    inners: list[str] = []
    outside = text
    for pattern in _LITERAL_RES:
        for match in pattern.finditer(text):
            inners.append(match.group(0)[1:-1])
        outside = pattern.sub("", outside)
    return inners, _squash(outside)


def _colon_line_counts(text: str) -> list[tuple[int, str, int]]:
    """每行含全角或半角冒号时，返回 (行号, 行原文, 其后非空行数)。"""
    raw_lines = text.splitlines()
    rows: list[tuple[int, str, int]] = []
    for index, line in enumerate(raw_lines):
        if "：" in line or ":" in line:
            count = sum(
                1
                for later in raw_lines[index + 1:]
                if later.strip() != ""
            )
            rows.append((index + 1, line, count))
    return rows


def _group1_attachment(material: _Material) -> list[str]:
    request = material.request
    ctx = material.ctx
    lines = ["### 依据路径", ""]
    for path in request.basis:
        lines.append(f"- {_abs_path(path)}")
    if not request.basis:
        lines.append(vocab.EMPTY_LIST_MARK)
    lines.append("以上依据路径是 1.2 交付方式判定的尺子。")
    lines.extend(["", "### TC 上下文", ""])
    tc_to_tcovs = _tc_to_tcovs(ctx)
    if ctx.cases:
        for case in ctx.cases:
            tc_id = _text(case.get("id"))
            lines.append(
                f"{tc_id}｜goal={_squash(_text(case.get('goal')))}｜"
                f"assertion_layer="
                f"{_squash(_text(case.get('assertion_layer')))}｜"
                f"data_refs={_list_text(_str_list(case.get('data_refs')))}｜"
                f"env_refs={_list_text(_str_list(case.get('env_refs')))}｜"
                f"覆盖 TCOV={_list_text(tc_to_tcovs.get(tc_id, []))}"
            )
    else:
        lines.append(vocab.EMPTY_LIST_MARK)
    lines.extend(["", "### TC ↔ TCOV ↔ 模型元素展开", ""])
    expansion = _expand_models(ctx)
    lines.extend(expansion if expansion else [vocab.EMPTY_LIST_MARK])
    lines.extend(["", "### 规则文件", ""])
    lines.append(f"- {_abs_path(request.out_dir / vocab.RULES_TXT)}")
    lines.append("机械项已由脚本检查，不查不报。")
    return lines


def _group2_attachment(material: _Material) -> list[str]:
    ctx = material.ctx
    host_map = _tc_host_tps(ctx)
    lines = ["### 逐条 TC 上下文卡", ""]
    if ctx.cases:
        for case in ctx.cases:
            tc_id = _text(case.get("id"))
            if lines[-1] != "":
                lines.append("")
            lines.append(f"{tc_id}：")
            for field in (
                "goal",
                "preconditions",
                "input",
                "expected",
                "assertion_layer",
            ):
                lines.append(
                    f"- {field}：{_value_text(_text(case.get(field)))}"
                )
            for field in ("data_refs", "env_refs", "pre_tc_refs"):
                lines.append(
                    f"- {field}：{_list_text(_str_list(case.get(field)))}"
                )
    else:
        lines.append(vocab.EMPTY_LIST_MARK)

    lines.extend(["", "### 公共前置与前置闭包", ""])
    lines.append(_raw_block(_common_preconditions(ctx)))
    if ctx.cases:
        for case in ctx.cases:
            tc_id = _text(case.get("id"))
            closure = _pre_tc_closure(ctx, tc_id)
            lines.append(
                f"{tc_id}：直接前置="
                f"{_list_text(_str_list(case.get('pre_tc_refs')))}；"
                f"传递闭包={_list_text(closure)}"
            )
            for ref in closure:
                ref_case = _find_case(ctx, ref)
                if ref_case is None:
                    continue
                ref_case = _as_dict(ref_case)
                lines.append(
                    f"{ref}：goal={_squash(_text(ref_case.get('goal')))}；"
                    f"preconditions="
                    f"{_squash(_text(ref_case.get('preconditions')))}；"
                    f"input={_squash(_text(ref_case.get('input')))}；"
                    f"expected={_squash(_text(ref_case.get('expected')))}"
                )
    else:
        lines.append(vocab.EMPTY_LIST_MARK)

    lines.extend(["", "### 关联 TP 上下文", ""])
    if ctx.cases:
        for case in ctx.cases:
            tc_id = _text(case.get("id"))
            host_rows = host_map.get(tc_id, [])
            if not host_rows:
                lines.append(f"{tc_id}：无宿主 TP")
                continue
            lines.append(f"{tc_id}：")
            for tp_id, executor, _pos in host_rows:
                proc = _as_dict(_find_in_list(ctx.procs, tp_id))
                lines.append(
                    f"- {tp_id}｜executor={executor}｜"
                    f"startup={_value_text(_text(proc.get('startup')))}｜"
                    f"stop_and_teardown="
                    f"{_value_text(_text(proc.get('stop_and_teardown')))}｜"
                    f"data_refs="
                    f"{_list_text(_str_list(proc.get('data_refs')))}｜"
                    f"env_refs={_list_text(_str_list(proc.get('env_refs')))}"
                )
    else:
        lines.append(vocab.EMPTY_LIST_MARK)

    data_ids: list[str] = []
    env_ids: list[str] = []
    for case in ctx.cases:
        tc_id = _text(case.get("id"))
        data_ids.extend(_str_list(case.get("data_refs")))
        env_ids.extend(_str_list(case.get("env_refs")))
        for tp_id, _executor, _pos in host_map.get(tc_id, []):
            proc = _as_dict(_find_in_list(ctx.procs, tp_id))
            data_ids.extend(_str_list(proc.get("data_refs")))
            env_ids.extend(_str_list(proc.get("env_refs")))
    lines.extend(["", "### 夹具原文", ""])
    fixtures = _fixture_lines(ctx, data_ids, env_ids)
    lines.extend(fixtures if fixtures else [vocab.EMPTY_LIST_MARK])

    lines.extend(["", "### TC → 提及它的 DEC 反向索引", ""])
    if ctx.cases:
        for case in ctx.cases:
            tc_id = _text(case.get("id"))
            number = _tail_number(tc_id)
            hits = [
                dec for dec in ctx.decs
                if any(
                    number in loader.ref_numbers(
                        _text(dec.get(field)), vocab.PREFIX_TC
                    )
                    for field in ("decision", "rationale", "alternatives")
                )
            ]
            if not hits:
                lines.append(f"{tc_id}：{vocab.EMPTY_LIST_MARK}")
                continue
            lines.append(f"{tc_id}：")
            for dec in hits:
                lines.append(
                    f"  - {_text(dec.get('id'))}｜"
                    f"{_squash(_text(dec.get('source')))}｜"
                    f"{_squash(_text(dec.get('step')))}｜"
                    f"{_squash(_text(dec.get('decision')))}｜"
                    f"{_squash(_text(dec.get('rationale')))}"
                )
    else:
        lines.append(vocab.EMPTY_LIST_MARK)
    return lines


def _group3_attachment(material: _Material) -> list[str]:
    ctx = material.ctx
    host_map = _tc_host_tps(ctx)
    lines = ["### 3.1 输入与转述候选", ""]
    if ctx.cases:
        for case in ctx.cases:
            tc_id = _text(case.get("id"))
            if lines[-1] != "":
                lines.append("")
            lines.append(f"{tc_id}：")
            lines.append("input：")
            lines.append(_raw_block(_text(case.get("input"))))
            lines.append("preconditions：")
            lines.append(_raw_block(_text(case.get("preconditions"))))
            lines.append("引用 DATA 全文：")
            data_ids = _str_list(case.get("data_refs"))
            if data_ids:
                lines.extend(_fixture_lines(ctx, data_ids, []))
            else:
                lines.append(vocab.EMPTY_LIST_MARK)
            lines.append("引用 ENV 全文：")
            env_ids = _str_list(case.get("env_refs"))
            if env_ids:
                lines.extend(_fixture_lines(ctx, [], env_ids))
            else:
                lines.append(vocab.EMPTY_LIST_MARK)
            host_rows = host_map.get(tc_id, [])
            if host_rows:
                for tp_id, executor, _pos in host_rows:
                    lines.append(f"宿主 TP：{tp_id}｜executor={executor}")
            else:
                lines.append("宿主 TP：无宿主 TP")
            lines.append(
                "附注：`executor` 是测试执行器，非被测是否靠模型跑的"
                "充要判据；被测形态看测试依据与测试项本身。"
            )
            for word, sentence in _clause_hits(
                _text(case.get("input")), _TRANSCRIBE_WORDS
            ):
                if any(
                    sentence.startswith(prefix)
                    for prefix in vocab.TRANSCRIBE_PREFIXES
                ):
                    continue
                lines.append(
                    f"{tc_id}｜候选词={word}｜分句={sentence}"
                )
    else:
        lines.append(vocab.EMPTY_LIST_MARK)
    lines.extend(
        [
            "",
            "候选提示非结论，由模型判断是否为转述。",
            "",
            "### 3.2 指代候选卡",
            "",
        ]
    )
    if ctx.cases:
        for case in ctx.cases:
            tc_id = _text(case.get("id"))
            if lines[-1] != "":
                lines.append("")
            lines.append(f"{tc_id}：")
            for label, field in (
                ("input", "input"),
                ("preconditions", "preconditions"),
            ):
                inners, outside = _literal_parts(_text(case.get(field)))
                lines.append(f"{label} 栏：")
                lines.append(
                    "  引号/反引号内片段："
                    + ("、".join(inners) if inners else vocab.EMPTY_LIST_MARK)
                )
                lines.append(
                    "  引号/反引号外文本：" + _value_text(outside)
                )
            lines.append("指代候选：")
            hits = [
                (field, word, sentence)
                for field in ("input", "preconditions")
                for word, sentence in _clause_hits(
                    _text(case.get(field)), _ANAPHORA_WORDS
                )
            ]
            if hits:
                for field, word, sentence in hits:
                    lines.append(
                        f"  {field}｜候选词={word}｜分句={sentence}"
                    )
            else:
                lines.append("  " + vocab.EMPTY_LIST_MARK)
            lines.append("冒号后行数：")
            colon_rows = _colon_line_counts(_text(case.get("input")))
            if colon_rows:
                for line_no, line_text, count in colon_rows:
                    lines.append(
                        f"  第 {line_no} 行｜行原文={_squash(line_text)}｜"
                        f"冒号后非空行数：{count}"
                    )
            else:
                lines.append("  " + vocab.EMPTY_LIST_MARK)
            lines.append("关联样本来源：")
            sample_ids = _str_list(case.get("data_refs"))
            if sample_ids:
                for data_id in _sorted_ids(sample_ids):
                    item = _as_dict(_find_in_list(ctx.data, data_id))
                    lines.append(
                        f"  {data_id}｜description="
                        f"{_value_text(_text(item.get('description')))}｜"
                        f"body={_value_text(_text(item.get('body')))}"
                    )
            else:
                lines.append("  DATA：" + vocab.EMPTY_LIST_MARK)
            lines.append("  input 分段：")
            segments = _sentences(_text(case.get("input")))
            if segments:
                for segment in segments:
                    lines.append(f"  - {segment}")
            else:
                lines.append("  " + vocab.EMPTY_LIST_MARK)
    else:
        lines.append(vocab.EMPTY_LIST_MARK)
    lines.extend(
        [
            "",
            "候选提示非结论，由模型判所指是否唯一。",
            "",
            "### 3.3 已挂 refs 对照卡",
            "",
        ]
    )
    if ctx.cases:
        for case in ctx.cases:
            tc_id = _text(case.get("id"))
            if lines[-1] != "":
                lines.append("")
            lines.append(f"{tc_id}：")
            lines.append("data_refs：")
            data_ids = _str_list(case.get("data_refs"))
            if data_ids:
                for data_id in _sorted_ids(data_ids):
                    item = _as_dict(_find_in_list(ctx.data, data_id))
                    lines.append(f"  {data_id}：")
                    for field in ("body", "description", "reset_requirement"):
                        lines.append(
                            f"  - {field}："
                            f"{_value_text(_text(item.get(field)))}"
                        )
            else:
                lines.append("  " + vocab.EMPTY_LIST_MARK)
            lines.append("env_refs：")
            env_ids = _str_list(case.get("env_refs"))
            if env_ids:
                for env_id in _sorted_ids(env_ids):
                    item = _as_dict(_find_in_list(ctx.env, env_id))
                    lines.append(f"  {env_id}：")
                    for field in ("item_name", "description"):
                        lines.append(
                            f"  - {field}："
                            f"{_value_text(_text(item.get(field)))}"
                        )
            else:
                lines.append("  " + vocab.EMPTY_LIST_MARK)
            lines.append("宿主 TP：")
            host_rows = host_map.get(tc_id, [])
            if host_rows:
                for tp_id, _executor, _pos in host_rows:
                    proc = _as_dict(_find_in_list(ctx.procs, tp_id))
                    lines.append(f"  {tp_id}：")
                    lines.append(
                        "  - data_refs："
                        f"{_list_text(_str_list(proc.get('data_refs')))}"
                    )
                    lines.append(
                        "  - env_refs："
                        f"{_list_text(_str_list(proc.get('env_refs')))}"
                    )
                    lines.append(
                        "  - startup："
                        f"{_value_text(_text(proc.get('startup')))}"
                    )
            else:
                lines.append("  无宿主 TP")
    else:
        lines.append(vocab.EMPTY_LIST_MARK)
    return lines


def _case_field_lines(case: Any) -> list[str]:
    case = _as_dict(case)
    lines = [
        f"- {field}：{_value_text(_text(case.get(field)))}"
        for field in (
            "id",
            "english_name",
            "goal",
            "preconditions",
            "input",
            "expected",
            "assertion_layer",
        )
    ]
    for field in ("data_refs", "env_refs", "pre_tc_refs"):
        lines.append(
            f"- {field}：{_list_text(_str_list(case.get(field)))}"
        )
    return lines


def _case_summary_line(tc_id: str, case: Any) -> str:
    case = _as_dict(case)
    return (
        f"{tc_id}｜input={_squash(_text(case.get('input')))}｜"
        f"preconditions={_squash(_text(case.get('preconditions')))}｜"
        f"expected={_squash(_text(case.get('expected')))}"
    )


def _dec_full_lines(dec: Any) -> list[str]:
    dec = _as_dict(dec)
    lines = [f"{_text(dec.get('id'))}："]
    for field in (
        "id",
        "step",
        "decision",
        "alternatives",
        "rationale",
        "source",
    ):
        lines.append(f"- {field}：{_value_text(_text(dec.get(field)))}")
    return lines


def _expected_literals(expected: str) -> list[tuple[str, str]]:
    """按 字面量 → 退出码 → 错误码 提取；同类按出现位置去重保序。"""
    result: list[tuple[str, str]] = []
    seen: set[tuple[str, str]] = set()

    def add(category: str, matches: list[tuple[int, str]]) -> None:
        for _position, value in sorted(matches, key=lambda item: item[0]):
            if value == "":
                continue
            key = (category, value)
            if key in seen:
                continue
            seen.add(key)
            result.append(key)

    add(
        "字面量",
        [
            (match.start(), match.group(0)[1:-1])
            for pattern in _LITERAL_RES
            for match in pattern.finditer(expected)
        ],
    )
    add(
        "退出码",
        [
            (match.start(), match.group(1))
            for pattern in _CLUSTER_EXIT_RES
            for match in pattern.finditer(expected)
        ],
    )
    add(
        "错误码",
        [
            (match.start(), match.group(0))
            for match in _CLUSTER_CODE_RE.finditer(expected)
        ],
    )
    return result


def _literal_positions(
    basis_texts: dict[Path, str], value: str
) -> tuple[int, list[str]]:
    count = 0
    positions: list[str] = []
    for path, text in basis_texts.items():
        count += text.count(value)
        for index, line in enumerate(text.splitlines(), start=1):
            if value in line:
                positions.append(f"{path.name}:{index}")
    return count, positions


def _group4_attachment(material: _Material) -> list[str]:
    request = material.request
    ctx = material.ctx
    host_map = _tc_host_tps(ctx)
    tc_to_tcovs = _tc_to_tcovs(ctx)
    tcov_by_id: dict[str, Any] = {}
    for tcov in ctx.tcovs:
        tcov_id = _as_dict(tcov).get("id")
        if isinstance(tcov_id, str):
            tcov_by_id[tcov_id] = tcov
    lines = ["### 逐条 TC 上下文", ""]
    if ctx.cases:
        for case in ctx.cases:
            case = _as_dict(case)
            tc_id = _text(case.get("id"))
            if lines[-1] != "":
                lines.append("")
            lines.append(f"{tc_id}：")
            lines.extend(_case_field_lines(case))
            lines.append(
                f"- common_preconditions："
                f"{_value_text(_common_preconditions(ctx))}"
            )
            closure = _pre_tc_closure(ctx, tc_id)
            if closure:
                lines.append("- pre_tc_refs 闭包 TC 摘要：")
                for ref in closure:
                    lines.append(
                        "  - "
                        + _case_summary_line(ref, _find_case(ctx, ref))
                    )
            else:
                lines.append(
                    f"- pre_tc_refs 闭包 TC 摘要：{vocab.EMPTY_LIST_MARK}"
                )
            host_rows = host_map.get(tc_id, [])
            if host_rows:
                for tp_id, executor, _pos in host_rows:
                    proc = _as_dict(_find_in_list(ctx.procs, tp_id))
                    lines.append(
                        f"- 宿主 TP：{tp_id}｜executor={executor}｜"
                        f"startup={_value_text(_text(proc.get('startup')))}"
                    )
                    preceding: list[str] = []
                    for other in _str_list(proc.get("ordered_tc_refs")):
                        if other == tc_id:
                            break
                        preceding.append(other)
                    if preceding:
                        lines.append("  - 同 TP 前序 TC 摘要：")
                        for other in preceding:
                            lines.append(
                                "    - "
                                + _case_summary_line(
                                    other, _find_case(ctx, other)
                                )
                            )
                    else:
                        lines.append(
                            f"  - 同 TP 前序 TC 摘要：{vocab.EMPTY_LIST_MARK}"
                        )
            else:
                lines.append("- 宿主 TP：无宿主 TP")
            lines.append("- 夹具全文：")
            fixture_lines = _fixture_lines(
                ctx,
                _str_list(case.get("data_refs")),
                _str_list(case.get("env_refs")),
            )
            if fixture_lines:
                lines.extend("  " + item for item in fixture_lines)
            else:
                lines.append("  " + vocab.EMPTY_LIST_MARK)
            lines.append("- TCOV 元素展开：")
            tcov_ids = tc_to_tcovs.get(tc_id, [])
            if tcov_ids:
                for tcov_id in tcov_ids:
                    tcov = tcov_by_id.get(tcov_id)
                    if tcov is None:
                        lines.append(f"  {tcov_id}（未找到）")
                        continue
                    for item in _expand_tcov(ctx, tcov):
                        lines.append("  " + item)
            else:
                lines.append("  " + vocab.EMPTY_LIST_MARK)
    else:
        lines.append(vocab.EMPTY_LIST_MARK)

    lines.extend(["", "### 预期结果字面值 ↔ 依据出现位置", ""])
    if ctx.cases:
        for case in ctx.cases:
            case = _as_dict(case)
            tc_id = _text(case.get("id"))
            entries = _expected_literals(_text(case.get("expected")))
            if not entries:
                lines.append(f"{tc_id}：{vocab.EMPTY_LIST_MARK}")
                continue
            for category, value in entries:
                count, positions = _literal_positions(
                    material.basis_texts, value
                )
                position_text = (
                    "、".join(positions)
                    if positions
                    else vocab.EMPTY_LIST_MARK
                )
                lines.append(
                    f"{tc_id}｜{category}｜值={value}｜"
                    f"出现次数={count}｜位置={position_text}"
                )
    else:
        lines.append(vocab.EMPTY_LIST_MARK)

    lines.extend(["", "### 源码静态索引", ""])
    if not request.sources:
        lines.append("（未提供源码路径，本附件不生成）")
    else:
        index_lines = _source_index(
            list(request.sources), Path(request.root)
        )
        lines.extend(
            index_lines if index_lines else [vocab.EMPTY_LIST_MARK]
        )

    lines.extend(["", "### DEC 关联摘录", ""])
    lines.append("user_decisions 全部条目：")
    if ctx.user_decs:
        for dec in ctx.user_decs:
            lines.extend(_dec_full_lines(dec))
    else:
        lines.append(vocab.EMPTY_LIST_MARK)
    if ctx.cases:
        for case in ctx.cases:
            tc_id = _text(_as_dict(case).get("id"))
            number = _tail_number(tc_id)
            hits = [
                dec
                for dec in ctx.model_decs
                if number
                in loader.ref_numbers(
                    _text(_as_dict(dec).get("decision")), vocab.PREFIX_TC
                )
                or number
                in loader.ref_numbers(
                    _text(_as_dict(dec).get("rationale")), vocab.PREFIX_TC
                )
            ]
            lines.append(f"{tc_id} 点名的 model_decisions：")
            if hits:
                for dec in hits:
                    lines.extend(_dec_full_lines(dec))
            else:
                lines.append(vocab.EMPTY_LIST_MARK)
    else:
        lines.append(vocab.EMPTY_LIST_MARK)
    return lines


def _is_risk_dec(dec: Any) -> bool:
    dec = _as_dict(dec)
    if _text(dec.get("step")) == "第 0 步":
        return True
    decision = _text(dec.get("decision"))
    if any(word in decision for word in _RISK_DEC_KEYWORDS):
        return True
    return vocab.N_SWITCH_TEXT_RE.search(decision) is not None


def _model_forms_of_tcov(ctx: _Context, tcov: Any) -> list[str]:
    forms: list[str] = []
    for ref in _as_list(_as_dict(tcov).get("trace_refs")):
        tm_ref = _text(_as_dict(ref).get("tm_ref"))
        form = _text(_as_dict(_find_model(ctx, tm_ref)).get("model_form"))
        if form and form not in forms:
            forms.append(form)
    return forms


def _group5_attachment(material: _Material) -> list[str]:
    request = material.request
    ctx = material.ctx
    lines = ["### 依据与完成准则", ""]
    lines.append("- 依据路径：")
    for path in request.basis:
        lines.append(f"  - {_abs_path(path)}")
    lines.extend(_source_lines(request, "源码路径"))
    lines.append("- 参考文档（只读）：")
    lines.append(f"  - 文档模板.md：{_abs_path(DOC_TEMPLATE_PATH)}")
    lines.append(
        f"  - 覆盖率与完成准则.md：{_abs_path(COVERAGE_DOC_PATH)}"
    )
    lines.append(
        f"  - 技术选型与组合.md：{_abs_path(TECH_SELECTION_PATH)}"
    )
    lines.append(
        "- 只读边界：以上依据与源码只读（只用 Read/Grep/Glob），"
        "禁止执行被测程序或运行临时脚本验证被测行为。"
    )
    lines.append(
        "- 完成准则：完成准则统一为所选档位全部可行覆盖项 100% 覆盖；"
        "有档位的三门先按风险等级（models[].risk_level，只用于选档）"
        "选定档位，再覆盖该档全部可行覆盖项。"
    )
    lines.append("- 第 0 步风险信息：")
    lines.append(
        f"  - {vocab.USER_SUMMARY_MD}：{_user_summary_display(material)}"
    )
    step0 = [
        _as_dict(dec)
        for dec in ctx.decs
        if _text(_as_dict(dec).get("step")) == "第 0 步"
    ]
    if step0:
        for dec in step0:
            lines.append(
                f"  - {_text(dec.get('id'))}｜"
                f"step={_squash(_text(dec.get('step')))}｜"
                f"source={_squash(_text(dec.get('source')))}｜"
                f"decision={_squash(_text(dec.get('decision')))}｜"
                f"rationale={_squash(_text(dec.get('rationale')))}｜"
                f"alternatives={_squash(_text(dec.get('alternatives')))}"
            )
    else:
        lines.append(f"  - {vocab.EMPTY_LIST_MARK}")

    lines.extend(["", "### 风险定级与选档 DEC（订正链末端）", ""])
    chains = _decision_chains(ctx)
    tail_entries: list[dict[str, Any]] = []
    for dec_id in sorted(chains, key=_id_sort_key):
        info = chains[dec_id]
        if info["tail"] != dec_id or info["status"] != "有效末端":
            continue
        tail_entry = info["tail_entry"]
        if _is_risk_dec(tail_entry):
            tail_entries.append(_as_dict(tail_entry))
    if tail_entries:
        for dec in tail_entries:
            lines.append(
                f"{_text(dec.get('id'))}｜"
                f"{_squash(_text(dec.get('step')))}｜"
                f"{_squash(_text(dec.get('source')))}｜"
                f"{_squash(_text(dec.get('decision')))}｜"
                f"{_squash(_text(dec.get('rationale')))}"
            )
    else:
        lines.append(vocab.EMPTY_LIST_MARK)
    lines.append("定级与选档理由核对用；DEC 纯文字与字段一致性归 8.1")

    lines.extend(["", "### 模型元素与 trace_refs 对照", ""])
    expansion = _expand_models(ctx)
    lines.extend(expansion if expansion else [vocab.EMPTY_LIST_MARK])

    lines.extend(["", "### TCOV 不可行清单", ""])
    if ctx.tcovs:
        for tcov in ctx.tcovs:
            tcov = _as_dict(tcov)
            forms = _model_forms_of_tcov(ctx, tcov)
            form_text = (
                "、".join(forms) if forms else vocab.EMPTY_LIST_MARK
            )
            lines.append(
                f"{_text(tcov.get('id'))}｜model_form={form_text}｜"
                f"description={_squash(_text(tcov.get('description')))}｜"
                f"infeasible_reason="
                f"{_value_text(_text(tcov.get('infeasible_reason')))}"
            )
    else:
        lines.append(vocab.EMPTY_LIST_MARK)
    lines.append("")
    lines.append("模型元素级非空理由：")
    element_reasons: list[str] = []
    for model in ctx.models:
        model = _as_dict(model)
        tm_id = _text(model.get("id"))
        for rule in _as_list(model.get("rules")):
            rule = _as_dict(rule)
            reason = _text(rule.get("infeasible_reason"))
            if _has_infeasible_reason(rule.get("infeasible_reason")):
                element_reasons.append(
                    f"{tm_id}｜rules[{_text(rule.get('id'))}]."
                    f"infeasible_reason={reason}"
                )
    lines.extend(
        element_reasons if element_reasons else [vocab.EMPTY_LIST_MARK]
    )

    lines.extend(["", "### forbid 命中与未命中不可行清单", ""])
    constraint_lines: list[str] = []
    hit_tcov_ids: set[str] = set()
    for model in ctx.models:
        model = _as_dict(model)
        if model.get("model_form") != "组合":
            continue
        tm_id = _text(model.get("id"))
        for constraint in _as_list(model.get("constraints")):
            constraint = _as_dict(constraint)
            forbid = _as_dict(constraint.get("forbid"))
            forbid_text = (
                "，".join(
                    f"{name}={_text(value)}"
                    for name, value in forbid.items()
                )
                if forbid
                else vocab.EMPTY_LIST_MARK
            )
            hits: list[str] = []
            for tcov in ctx.tcovs:
                tcov = _as_dict(tcov)
                if _combo_forbid_hit(tcov, tm_id, forbid):
                    tcov_id = _text(tcov.get("id"))
                    hits.append(tcov_id)
                    hit_tcov_ids.add(tcov_id)
            hits_sorted = _sorted_ids(hits)
            infeasible_hits = 0
            feasible_hits = 0
            for tcov_id in hits_sorted:
                tcov = _as_dict(_find_in_list(ctx.tcovs, tcov_id))
                if _has_infeasible_reason(tcov.get("infeasible_reason")):
                    infeasible_hits += 1
                else:
                    feasible_hits += 1
            constraint_lines.append(
                f"{tm_id}｜constraints[{_text(constraint.get('id'))}]｜"
                f"forbid={forbid_text}｜"
                f"reason={_squash(_text(constraint.get('reason')))}"
            )
            hits_text = (
                "、".join(hits_sorted)
                if hits_sorted
                else vocab.EMPTY_LIST_MARK
            )
            constraint_lines.append(
                f"命中 TCOV={hits_text}；"
                f"其中 infeasible_reason 非空={infeasible_hits}；"
                f"命中但可行={feasible_hits}"
            )
    lines.extend(
        constraint_lines if constraint_lines else [vocab.EMPTY_LIST_MARK]
    )
    lines.append("")
    lines.append("未命中任何 forbid 的不可行 TCOV 优先核对清单：")
    unmatched: list[str] = []
    for tcov in ctx.tcovs:
        tcov = _as_dict(tcov)
        tcov_id = _text(tcov.get("id"))
        if (
            not _has_infeasible_reason(tcov.get("infeasible_reason"))
            or tcov_id in hit_tcov_ids
        ):
            continue
        unmatched.append(tcov_id)
    if unmatched:
        for tcov_id in _sorted_ids(unmatched):
            tcov = _as_dict(_find_in_list(ctx.tcovs, tcov_id))
            lines.append(
                f"- {tcov_id}｜infeasible_reason="
                f"{_text(tcov.get('infeasible_reason'))}"
            )
    else:
        lines.append(vocab.EMPTY_LIST_MARK)

    lines.extend(["", "### 有档位模型选档对照表", ""])
    risk_models = [
        _as_dict(model)
        for model in ctx.models
        if _as_dict(model).get("model_form") in vocab.RISK_FORMS
    ]
    if risk_models:
        for model in risk_models:
            tm_id = _text(model.get("id"))
            variant = _variant_of(model)
            if variant is None:
                variant_text = "无法判定"
            elif variant == "":
                variant_text = "无"
            else:
                variant_text = variant
            feasible_count = 0
            seen_tcovs: set[str] = set()
            for tcov in ctx.tcovs:
                tcov = _as_dict(tcov)
                tcov_id = _text(tcov.get("id"))
                if tcov_id in seen_tcovs:
                    continue
                if _has_infeasible_reason(tcov.get("infeasible_reason")):
                    continue
                if any(
                    _text(_as_dict(ref).get("tm_ref")) == tm_id
                    for ref in _as_list(tcov.get("trace_refs"))
                ):
                    seen_tcovs.add(tcov_id)
                    feasible_count += 1
            lines.append(
                f"{tm_id}｜{_text(model.get('model_form'))}｜"
                f"risk_level="
                f"{_value_text(_text(model.get('risk_level')))}｜"
                f"model_variant_of={variant_text}｜"
                f"可行 TCOV 条数={feasible_count}"
            )
    else:
        lines.append(vocab.EMPTY_LIST_MARK)
    lines.append(f"全方案有档位模型数={len(risk_models)}")

    lines.extend(["", "### 全方案技术组合结构表", ""])
    techniques: list[str] = []
    for model in ctx.models:
        strategy = _as_dict(_as_dict(model).get("strategy"))
        for technique in _str_list(strategy.get("techniques")):
            if technique not in techniques:
                techniques.append(technique)
    techniques_text = (
        "、".join(techniques) if techniques else vocab.EMPTY_LIST_MARK
    )
    lines.append(
        f"strategy.techniques 并集（{len(techniques)} 种）："
        f"{techniques_text}"
    )
    distribution = []
    for form in vocab.MODEL_FORMS:
        count = sum(
            1
            for model in ctx.models
            if _as_dict(model).get("model_form") == form
        )
        distribution.append(f"{form}={count}")
    lines.append("model_form 分布：" + "、".join(distribution))
    if ctx.models:
        for model in ctx.models:
            model = _as_dict(model)
            strategy = _as_dict(model.get("strategy"))
            model_techniques = _str_list(strategy.get("techniques"))
            model_techniques_text = (
                "、".join(model_techniques)
                if model_techniques
                else vocab.EMPTY_LIST_MARK
            )
            note = _squash(_text(strategy.get("note"))) or "（空）"
            lines.append(
                f"{_text(model.get('id'))}｜"
                f"{_text(model.get('model_form'))}｜"
                f"techniques={model_techniques_text}｜"
                f"strategy.note={note}"
            )
    else:
        lines.append(vocab.EMPTY_LIST_MARK)
    connections: list[str] = []
    for tcov in ctx.tcovs:
        tcov = _as_dict(tcov)
        tm_refs: list[str] = []
        for ref in _as_list(tcov.get("trace_refs")):
            tm_ref = _text(_as_dict(ref).get("tm_ref"))
            if tm_ref and tm_ref not in tm_refs:
                tm_refs.append(tm_ref)
        if len(tm_refs) >= 2:
            connections.append(
                f"{_text(tcov.get('id'))}：" + " ↔ ".join(tm_refs)
            )
    lines.append("模型间连接：")
    lines.extend(
        connections if connections else ["（无跨模型 trace 连接）"]
    )
    return lines


def _tcov_ref_models(
    ctx: _Context, tcov: Any
) -> list[tuple[str, dict[str, Any], list[str]]]:
    result: list[tuple[str, dict[str, Any], list[str]]] = []
    for ref in _as_list(_as_dict(tcov).get("trace_refs")):
        ref = _as_dict(ref)
        tm_id = _text(ref.get("tm_ref"))
        model = _as_dict(_find_model(ctx, tm_id))
        result.append((tm_id, model, _str_list(ref.get("element_ids"))))
    return result


def _group6_scenario_lines(ctx: _Context, tcov: Any) -> list[str]:
    entries: list[str] = []
    scenario_found = False
    for _tm_id, model, element_ids in _tcov_ref_models(ctx, tcov):
        if model.get("model_form") != "场景":
            continue
        scenario_found = True
        for element_id in element_ids:
            entries.append(_expand_element(model, element_id))
    if entries:
        return ["- 场景步骤：" + "；".join(entries)]
    if scenario_found:
        return ["- 场景步骤：" + vocab.EMPTY_LIST_MARK]
    return ["- 场景步骤：不适用"]


def _group6_constraint_lines(ctx: _Context, tcov: Any) -> list[str]:
    entries: list[str] = []
    combo_found = False
    for tm_id, model, _element_ids in _tcov_ref_models(ctx, tcov):
        if model.get("model_form") != "组合":
            continue
        combo_found = True
        constraints = _as_list(model.get("constraints"))
        if not constraints:
            entries.append(f"- {tm_id}｜constraints={vocab.EMPTY_LIST_MARK}")
            continue
        for constraint in constraints:
            constraint = _as_dict(constraint)
            forbid = _as_dict(constraint.get("forbid"))
            forbid_text = (
                "，".join(
                    f"{name}={_text(value)}"
                    for name, value in forbid.items()
                )
                if forbid
                else vocab.EMPTY_LIST_MARK
            )
            hit = _combo_forbid_hit(tcov, tm_id, forbid)
            entries.append(
                f"- {tm_id}｜constraints[{_text(constraint.get('id'))}]｜"
                f"forbid={forbid_text}｜"
                f"{'命中' if hit else '未命中'}｜"
                f"reason={_squash(_text(constraint.get('reason')))}"
            )
    if not combo_found:
        return ["- constraints 命中情况：不适用"]
    return ["- constraints 命中情况："] + entries


def _group6_boundary_lines(ctx: _Context, tcov: Any) -> list[str]:
    parts: list[str] = []
    boundary_found = False
    for tm_id, model, _element_ids in _tcov_ref_models(ctx, tcov):
        if model.get("model_form") != "边界值":
            continue
        boundary_found = True
        method = _text(model.get("boundary_method"))
        grouped: dict[str, list[str]] = {}
        for boundary in _as_list(model.get("boundaries")):
            boundary = _as_dict(boundary)
            class_id = _text(boundary.get("class_id"))
            cls = _find_in_list(_as_list(model.get("classes")), class_id)
            if cls is None:
                continue
            cls = _as_dict(cls)
            param = _text(cls.get("param"))
            bucket = grouped.setdefault(param, [])
            for point in _boundary_points(boundary, cls, method):
                if point not in bucket:
                    bucket.append(point)
        if grouped:
            for param, points in grouped.items():
                point_text = (
                    ", ".join(points) if points else vocab.EMPTY_LIST_MARK
                )
                parts.append(f"{param}={point_text}")
        else:
            parts.append(f"{tm_id}={vocab.EMPTY_LIST_MARK}")
    if not boundary_found:
        return ["- 边界提示：不适用"]
    hint = "；".join(parts) if parts else vocab.EMPTY_LIST_MARK
    return [
        f"- Decimal 边界候选点提示集={hint}",
        "- 附注：只作提示，不作脚本硬判依据",
    ]


def _group6_attachment(material: _Material) -> list[str]:
    ctx = material.ctx
    host_map = _tc_host_tps(ctx)
    lines = ["### 逐对 (TC, TCOV) 合并对照", ""]
    pairs = _pair_keys(ctx)
    if not pairs:
        lines.append(vocab.EMPTY_LIST_MARK)
        return lines
    tcov_by_id: dict[str, Any] = {}
    for tcov in ctx.tcovs:
        tcov_id = _as_dict(tcov).get("id")
        if isinstance(tcov_id, str):
            tcov_by_id[tcov_id] = tcov
    for pair in pairs:
        if lines[-1] != "":
            lines.append("")
        tc_id, _sep, tcov_id = pair.partition("|")
        case = _as_dict(_find_case(ctx, tc_id))
        tcov = _as_dict(tcov_by_id.get(tcov_id))
        lines.append(f"#### {pair}")
        lines.append("TCOV 展开：")
        for item in _expand_tcov(ctx, tcov):
            lines.append("  " + item)
        lines.append(
            f"- description：{_value_text(_text(tcov.get('description')))}"
        )
        lines.append(
            f"- infeasible_reason："
            f"{_value_text(_text(tcov.get('infeasible_reason')))}"
        )
        lines.append(
            f"- variant：{_value_text(_text(tcov.get('variant')))}"
        )
        lines.append("TC 原文：")
        for field in (
            "goal",
            "preconditions",
            "input",
            "expected",
            "assertion_layer",
        ):
            lines.append(
                f"- {field}：{_value_text(_text(case.get(field)))}"
            )
        lines.append("引用 DATA/ENV 原文：")
        fixture_lines = _fixture_lines(
            ctx,
            _str_list(case.get("data_refs")),
            _str_list(case.get("env_refs")),
        )
        lines.extend(
            fixture_lines if fixture_lines else [vocab.EMPTY_LIST_MARK]
        )
        lines.append("前置摘要：")
        closure = _pre_tc_closure(ctx, tc_id)
        lines.append(
            f"- pre_tc_refs="
            f"{_list_text(_str_list(case.get('pre_tc_refs')))}；"
            f"传递闭包={_list_text(closure)}"
        )
        for ref in closure:
            lines.append(
                "  - " + _case_summary_line(ref, _find_case(ctx, ref))
            )
        host_rows = host_map.get(tc_id, [])
        if host_rows:
            for tp_id, executor, pos in host_rows:
                proc = _as_dict(_find_in_list(ctx.procs, tp_id))
                lines.append(
                    f"- 宿主 TP：{tp_id}｜executor={executor}｜"
                    f"位次={pos}｜startup="
                    f"{_value_text(_text(proc.get('startup')))}"
                )
        else:
            lines.append("- 宿主 TP：无宿主 TP")
        lines.extend(_group6_scenario_lines(ctx, tcov))
        lines.extend(_group6_constraint_lines(ctx, tcov))
        lines.extend(_group6_boundary_lines(ctx, tcov))
    return lines


def _ref_ids(numbers: Any, prefix: str) -> list[str]:
    """把编号数字集合转为带前缀的编号列表，按数字升序。"""
    return [prefix + str(number) for number in sorted(numbers)]


def _ref_ids_in_text(text: str, prefix: str) -> list[str]:
    return _ref_ids(loader.ref_numbers(text, prefix), prefix)


def _ref_numbers_from_ids(
    identifiers: Sequence[str], prefix: str
) -> set[int]:
    """从引用编号列表里取属于指定前缀的数字集合。"""
    numbers: set[int] = set()
    for identifier in identifiers:
        if identifier.startswith(prefix):
            tail = identifier[len(prefix):]
            if tail.isdigit():
                numbers.add(int(tail))
    return numbers


def _clauses_for_ref(text: str, prefix: str, number: int) -> list[str]:
    """按分句规则取含该编号（含区间展开）的原分句。"""
    return [
        sentence
        for sentence in _sentences(text)
        if number in loader.ref_numbers(sentence, prefix)
    ]


def _host_tps_text(
    host_map: dict[str, list[tuple[str, str, int]]], tc_id: str
) -> str:
    rows = host_map.get(tc_id, [])
    if not rows:
        return "无宿主 TP"
    return "；".join(
        f"{tp_id}（executor：{executor}，位次：{pos}）"
        for tp_id, executor, pos in rows
    )


def _group7_tp_tc_context_section(ctx: _Context) -> list[str]:
    lines = ["### g7-tp-tc-context", ""]
    host_map = _tc_host_tps(ctx)
    lines.append("TP：")
    if ctx.procs:
        for proc in ctx.procs:
            proc = _as_dict(proc)
            tp_id = _text(proc.get("id"))
            successors = [
                _text(_as_dict(other).get("id"))
                for other in ctx.procs
                if tp_id in _str_list(_as_dict(other).get("pre_tp_refs"))
            ]
            ordered = [
                f"{pos}:{tc_id}"
                for pos, tc_id in enumerate(
                    _str_list(proc.get("ordered_tc_refs")), start=1
                )
            ]
            lines.append(
                f"- {tp_id}｜goal={_text(proc.get('goal'))}｜"
                f"executor={_text(proc.get('executor'))}｜"
                f"change_scope={_text(proc.get('change_scope'))}｜"
                f"startup={_text(proc.get('startup'))}｜"
                f"stop_and_teardown={_text(proc.get('stop_and_teardown'))}｜"
                f"relation={_text(proc.get('relation'))}｜"
                f"pre_tp_refs={_list_text(_str_list(proc.get('pre_tp_refs')))}｜"
                f"direct_successors={_list_text(successors)}｜"
                f"data_refs={_list_text(_str_list(proc.get('data_refs')))}｜"
                f"env_refs={_list_text(_str_list(proc.get('env_refs')))}｜"
                f"ordered_tc_refs={_list_text(ordered)}"
            )
    else:
        lines.append(vocab.EMPTY_LIST_MARK)
    lines.append("")
    lines.append("TC：")
    if ctx.cases:
        for case in ctx.cases:
            case = _as_dict(case)
            tc_id = _text(case.get("id"))
            lines.append(
                f"- {tc_id}｜goal={_text(case.get('goal'))}｜"
                f"preconditions={_text(case.get('preconditions'))}｜"
                f"input={_text(case.get('input'))}｜"
                f"expected={_text(case.get('expected'))}｜"
                f"assertion_layer={_text(case.get('assertion_layer'))}｜"
                f"data_refs={_list_text(_str_list(case.get('data_refs')))}｜"
                f"env_refs={_list_text(_str_list(case.get('env_refs')))}｜"
                f"pre_tc_refs={_list_text(_str_list(case.get('pre_tc_refs')))}｜"
                f"host_tps={_host_tps_text(host_map, tc_id)}"
            )
    else:
        lines.append(vocab.EMPTY_LIST_MARK)
    return lines


def _group7_state_transition_lines(ctx: _Context) -> list[str]:
    result: list[str] = []
    tc_to_tcovs = _tc_to_tcovs(ctx)
    tcov_by_id: dict[str, Any] = {}
    for tcov in ctx.tcovs:
        tcov = _as_dict(tcov)
        tcov_id = tcov.get("id")
        if isinstance(tcov_id, str):
            tcov_by_id.setdefault(tcov_id, tcov)
    for case in ctx.cases:
        case = _as_dict(case)
        tc_id = _text(case.get("id"))
        for tcov_id in tc_to_tcovs.get(tc_id, []):
            tcov = tcov_by_id.get(tcov_id)
            if tcov is None:
                continue
            for ref in _as_list(tcov.get("trace_refs")):
                ref = _as_dict(ref)
                tm_id = _text(ref.get("tm_ref"))
                model = _find_model(ctx, tm_id)
                if (
                    model is None
                    or model.get("model_form") != "状态转移"
                ):
                    continue
                for element_id in _str_list(ref.get("element_ids")):
                    transition = _find_in_list(
                        _as_list(model.get("transitions")), element_id
                    )
                    if transition is None:
                        continue
                    transition = _as_dict(transition)
                    result.append(
                        f"- {tc_id}｜{tcov_id}｜{tm_id}｜{element_id}："
                        f"from={_text(transition.get('from'))}，"
                        f"event={_text(transition.get('event'))}，"
                        f"to={_text(transition.get('to'))}｜"
                        f"模型转换参考，非 TC 实际结束状态断言"
                    )
    return result if result else [vocab.EMPTY_LIST_MARK]


def _group7_pre_ref_candidates_section(ctx: _Context) -> list[str]:
    lines = ["### g7-pre-ref-candidates", ""]
    host_map = _tc_host_tps(ctx)
    common = _common_preconditions(ctx)
    lines.append("候选含否定/条件句，必须读原句判断")
    lines.append("")
    lines.append("TC 前置提到候选：")
    if ctx.cases:
        for case in ctx.cases:
            case = _as_dict(case)
            tc_id = _text(case.get("id"))
            known = set(_str_list(case.get("pre_tc_refs")))
            sources: list[tuple[str, str]] = [
                ("preconditions", _text(case.get("preconditions"))),
                ("common_preconditions", common),
            ]
            for tp_id, _executor, _pos in host_map.get(tc_id, []):
                proc = _as_dict(_find_in_list(ctx.procs, tp_id))
                sources.append(
                    (f"{tp_id}.startup", _text(proc.get("startup")))
                )
            entries: list[str] = []
            for source_label, text in sources:
                for number in sorted(
                    loader.ref_numbers(text, vocab.PREFIX_TC)
                ):
                    candidate = vocab.PREFIX_TC + str(number)
                    if candidate in known:
                        continue
                    clauses = _clauses_for_ref(
                        text, vocab.PREFIX_TC, number
                    )
                    clause_text = (
                        "；".join(clauses) if clauses else "（未定位分句）"
                    )
                    entries.append(
                        f"  - 候选 {candidate}｜来源={source_label}｜"
                        f"分句={clause_text}｜候选宿主 TP："
                        f"{_host_tps_text(host_map, candidate)}"
                    )
            lines.append(
                f"{tc_id}（宿主 TP：{_host_tps_text(host_map, tc_id)}）："
            )
            lines.extend(entries if entries else ["  - " + vocab.EMPTY_LIST_MARK])
    else:
        lines.append(vocab.EMPTY_LIST_MARK)
    lines.append("")
    lines.append("同 TP 相邻顺序对：")
    adjacent_lines: list[str] = []
    for proc in ctx.procs:
        proc = _as_dict(proc)
        tp_id = _text(proc.get("id"))
        ordered = _str_list(proc.get("ordered_tc_refs"))
        for index in range(len(ordered) - 1):
            first = ordered[index]
            second = ordered[index + 1]
            first_case = _as_dict(_find_case(ctx, first))
            second_case = _as_dict(_find_case(ctx, second))
            adjacent_lines.append(
                f"- {tp_id}｜相邻对：{first} → {second}｜"
                f"{first}.preconditions="
                f"{_value_text(_text(first_case.get('preconditions')))}｜"
                f"{second}.preconditions="
                f"{_value_text(_text(second_case.get('preconditions')))}"
            )
    lines.extend(
        adjacent_lines if adjacent_lines else [vocab.EMPTY_LIST_MARK]
    )
    lines.append("")
    lines.append("状态转移转换参考：")
    lines.extend(_group7_state_transition_lines(ctx))
    return lines


def _group7_tp_pair_matrix_section(ctx: _Context) -> list[str]:
    lines = ["### g7-tp-pair-matrix", ""]
    procs = [_as_dict(proc) for proc in ctx.procs]
    host_map = _tc_host_tps(ctx)
    cross_pairs: set[frozenset[str]] = set()
    for case in ctx.cases:
        case = _as_dict(case)
        tc_id = _text(case.get("id"))
        host_tps = [row[0] for row in host_map.get(tc_id, [])]
        for ref in _str_list(case.get("pre_tc_refs")):
            ref_hosts = [row[0] for row in host_map.get(ref, [])]
            for tp_a in host_tps:
                for tp_b in ref_hosts:
                    if tp_a != tp_b:
                        cross_pairs.add(frozenset((tp_a, tp_b)))
    rows: list[str] = []
    for index in range(len(procs)):
        for other_index in range(index + 1, len(procs)):
            first = procs[index]
            second = procs[other_index]
            first_id = _text(first.get("id"))
            second_id = _text(second.get("id"))
            if not first_id or not second_id:
                continue
            first_text = (
                _text(first.get("relation"))
                + "\n"
                + _text(first.get("startup"))
            )
            second_text = (
                _text(second.get("relation"))
                + "\n"
                + _text(second.get("startup"))
            )
            first_pre_tps = set(_str_list(first.get("pre_tp_refs")))
            second_pre_tps = set(_str_list(second.get("pre_tp_refs")))
            shared_data = _sorted_ids(
                list(
                    set(_str_list(first.get("data_refs")))
                    & set(_str_list(second.get("data_refs")))
                )
            )
            shared_env = _sorted_ids(
                list(
                    set(_str_list(first.get("env_refs")))
                    & set(_str_list(second.get("env_refs")))
                )
            )
            conditions: list[str] = []
            if (
                _tail_number(second_id)
                in loader.ref_numbers(first_text, vocab.PREFIX_TP)
                or _tail_number(first_id)
                in loader.ref_numbers(second_text, vocab.PREFIX_TP)
            ):
                conditions.append("①")
            if frozenset((first_id, second_id)) in cross_pairs:
                conditions.append("②")
            if (
                second_id in first_pre_tps
                or first_id in second_pre_tps
            ):
                conditions.append("③")
            if first_pre_tps & second_pre_tps:
                conditions.append("④")
            if shared_data or shared_env:
                conditions.append("⑤")
            if not conditions:
                continue
            rows.append(
                f"- {first_id} ↔ {second_id}｜"
                f"满足条件={'、'.join(conditions)}｜"
                f"{first_id}.relation="
                f"{_squash(_text(first.get('relation')))}｜"
                f"{second_id}.relation="
                f"{_squash(_text(second.get('relation')))}｜"
                f"{first_id}.pre_tp_refs="
                f"{_list_text(_str_list(first.get('pre_tp_refs')))}｜"
                f"{second_id}.pre_tp_refs="
                f"{_list_text(_str_list(second.get('pre_tp_refs')))}｜"
                f"{first_id}.change_scope="
                f"{_squash(_text(first.get('change_scope')))}｜"
                f"{second_id}.change_scope="
                f"{_squash(_text(second.get('change_scope')))}｜"
                f"{first_id}.startup="
                f"{_squash(_text(first.get('startup')))}｜"
                f"{second_id}.startup="
                f"{_squash(_text(second.get('startup')))}｜"
                f"共享 data_refs={_list_text(shared_data)}｜"
                f"共享 env_refs={_list_text(shared_env)}"
            )
    lines.extend(rows if rows else [vocab.EMPTY_LIST_MARK])
    return lines


def _group7_data_reset_pairs_section(ctx: _Context) -> list[str]:
    lines = ["### g7-data-reset-pairs", ""]
    procs = [_as_dict(proc) for proc in ctx.procs]
    cases = [_as_dict(case) for case in ctx.cases]
    data_items = [_as_dict(item) for item in ctx.data]
    if not data_items:
        lines.append(vocab.EMPTY_LIST_MARK)
        return lines
    host_map = _tc_host_tps(ctx)
    common = _common_preconditions(ctx)

    def text_only_tcs(data_id: str) -> list[str]:
        result: list[str] = []
        number = _tail_number(data_id)
        for case in cases:
            text = (
                _text(case.get("input"))
                + "\n"
                + _text(case.get("preconditions"))
            )
            if (
                number in loader.ref_numbers(text, vocab.PREFIX_DATA)
                and data_id not in _str_list(case.get("data_refs"))
            ):
                result.append(_text(case.get("id")))
        return result

    def text_only_tps(data_id: str) -> list[str]:
        result: list[str] = []
        number = _tail_number(data_id)
        for proc in procs:
            if (
                number
                in loader.ref_numbers(
                    _text(proc.get("startup")), vocab.PREFIX_DATA
                )
                and data_id not in _str_list(proc.get("data_refs"))
            ):
                result.append(_text(proc.get("id")))
        return result

    for data in data_items:
        data_id = _text(data.get("id"))
        direct = [
            _text(case.get("id"))
            for case in cases
            if data_id in _str_list(case.get("data_refs"))
        ]
        via_parts: list[str] = []
        for proc in procs:
            if data_id in _str_list(proc.get("data_refs")):
                via_parts.append(
                    f"{_text(proc.get('id'))}（"
                    f"{_list_text(_str_list(proc.get('ordered_tc_refs')))}）"
                )
        lines.append(
            f"{data_id}｜description={_text(data.get('description'))}｜"
            f"body={_value_text(_text(data.get('body')))}｜"
            f"reset_requirement={_text(data.get('reset_requirement'))}"
        )
        lines.append(f"  - direct TC：{_list_text(direct)}")
        lines.append(
            "  - via_tp："
            + ("；".join(via_parts) if via_parts else vocab.EMPTY_LIST_MARK)
        )
        lines.append(
            f"  - text_only TC：{_list_text(text_only_tcs(data_id))}"
        )
        lines.append(
            f"  - text_only TP：{_list_text(text_only_tps(data_id))}"
        )

    lines.append("")
    lines.append("按 TP 位次的复位相邻对照：")
    any_row = False
    for data in data_items:
        data_id = _text(data.get("id"))
        direct_tcs = {
            _text(case.get("id"))
            for case in cases
            if data_id in _str_list(case.get("data_refs"))
        }
        via_tp_ids = {
            _text(proc.get("id"))
            for proc in procs
            if data_id in _str_list(proc.get("data_refs"))
        }
        via_tcs: set[str] = set()
        for proc in procs:
            if _text(proc.get("id")) in via_tp_ids:
                via_tcs.update(_str_list(proc.get("ordered_tc_refs")))
        text_tcs = set(text_only_tcs(data_id))
        relevant = direct_tcs | via_tcs | text_tcs
        candidate_tp_ids = set(via_tp_ids)
        for tc_id in direct_tcs | text_tcs:
            for tp_id, _executor, _pos in host_map.get(tc_id, []):
                candidate_tp_ids.add(tp_id)
        reset_requirement = _text(data.get("reset_requirement"))
        for proc in procs:
            proc = _as_dict(proc)
            tp_id = _text(proc.get("id"))
            if tp_id not in candidate_tp_ids:
                continue
            ordered = _str_list(proc.get("ordered_tc_refs"))
            for zero_index, tc_id in enumerate(ordered):
                if tc_id not in relevant:
                    continue
                pos = zero_index + 1
                case = _as_dict(_find_case(ctx, tc_id))
                parts = [
                    f"- {data_id}｜{tp_id}｜位次={pos}｜{tc_id}",
                    f"description={_text(data.get('description'))}",
                    f"body={_value_text(_text(data.get('body')))}",
                    f"reset_requirement={reset_requirement}",
                    f"input={_text(case.get('input'))}",
                    f"preconditions="
                    f"{_value_text(_text(case.get('preconditions')))}",
                    f"expected={_text(case.get('expected'))}",
                ]
                if zero_index + 1 < len(ordered):
                    next_id = ordered[zero_index + 1]
                    next_case = _as_dict(_find_case(ctx, next_id))
                    parts.append(
                        f"紧邻下一条 TC：id={next_id}｜"
                        f"preconditions="
                        f"{_value_text(_text(next_case.get('preconditions')))}｜"
                        f"input={_text(next_case.get('input'))}"
                    )
                else:
                    parts.append("后继：TP 末位")
                    related: list[str] = []
                    for number in sorted(
                        loader.ref_numbers(
                            _text(proc.get("relation")), vocab.PREFIX_TP
                        )
                    ):
                        related_id = vocab.PREFIX_TP + str(number)
                        related_proc = _as_dict(
                            _find_in_list(ctx.procs, related_id)
                        )
                        related_ordered = _str_list(
                            related_proc.get("ordered_tc_refs")
                        )
                        if related_ordered:
                            related.append(
                                f"{related_id} 首条 {related_ordered[0]}"
                            )
                        else:
                            related.append(
                                f"{related_id} 首条 "
                                f"{vocab.EMPTY_LIST_MARK}"
                            )
                    parts.append(
                        "模型待判顺序："
                        + (
                            "；".join(related)
                            if related
                            else vocab.EMPTY_LIST_MARK
                        )
                    )
                parts.append(
                    f"common_preconditions={_value_text(common)}"
                )
                parts.append(
                    f"stop_and_teardown="
                    f"{_text(proc.get('stop_and_teardown'))}"
                )
                combined = (
                    _text(case.get("input"))
                    + "\n"
                    + _text(case.get("preconditions"))
                    + "\n"
                    + _text(case.get("expected"))
                )
                if reset_requirement.strip() == "不需要" and any(
                    word in combined for word in _G7_CHANGE_WORDS
                ):
                    parts.append("text_hint=true")
                lines.append("｜".join(parts))
                any_row = True
    if not any_row:
        lines.append(vocab.EMPTY_LIST_MARK)
    return lines


def _group7_ref_diff_owner_lines(
    owner_id: str,
    text: str,
    data_refs: Sequence[str],
    env_refs: Sequence[str],
) -> list[str]:
    m_data = loader.ref_numbers(text, vocab.PREFIX_DATA)
    r_data = _ref_numbers_from_ids(data_refs, vocab.PREFIX_DATA)
    m_env = loader.ref_numbers(text, vocab.PREFIX_ENV)
    r_env = _ref_numbers_from_ids(env_refs, vocab.PREFIX_ENV)
    lines = [
        f"- {owner_id}｜"
        f"M_DATA={_list_text(_ref_ids(m_data, vocab.PREFIX_DATA))}｜"
        f"R_DATA={_list_text(_ref_ids(r_data, vocab.PREFIX_DATA))}｜"
        f"M_DATA - R_DATA="
        f"{_list_text(_ref_ids(m_data - r_data, vocab.PREFIX_DATA))}｜"
        f"R_DATA - M_DATA="
        f"{_list_text(_ref_ids(r_data - m_data, vocab.PREFIX_DATA))}｜"
        f"M_ENV={_list_text(_ref_ids(m_env, vocab.PREFIX_ENV))}｜"
        f"R_ENV={_list_text(_ref_ids(r_env, vocab.PREFIX_ENV))}｜"
        f"M_ENV - R_ENV="
        f"{_list_text(_ref_ids(m_env - r_env, vocab.PREFIX_ENV))}｜"
        f"R_ENV - M_ENV="
        f"{_list_text(_ref_ids(r_env - m_env, vocab.PREFIX_ENV))}"
    ]
    for number in sorted(m_data - r_data):
        clauses = _clauses_for_ref(text, vocab.PREFIX_DATA, number)
        lines.append(
            f"  - M_DATA - R_DATA 原分句：{vocab.PREFIX_DATA}{number}｜"
            f"分句={('；'.join(clauses) if clauses else '（未定位分句）')}"
        )
    for number in sorted(m_env - r_env):
        clauses = _clauses_for_ref(text, vocab.PREFIX_ENV, number)
        lines.append(
            f"  - M_ENV - R_ENV 原分句：{vocab.PREFIX_ENV}{number}｜"
            f"分句={('；'.join(clauses) if clauses else '（未定位分句）')}"
        )
    return lines


def _group7_token_hits(ctx: _Context, text: str) -> list[str]:
    hits: list[str] = []
    for item in ctx.data:
        item = _as_dict(item)
        item_id = _text(item.get("id"))
        seen: set[str] = set()
        for token in _G7_TOKEN_RE.findall(_text(item.get("description"))):
            if token in seen:
                continue
            seen.add(token)
            if token in text:
                hits.append(f"{token} → {item_id}")
    for item in ctx.env:
        item = _as_dict(item)
        item_id = _text(item.get("id"))
        seen = set()
        for token in _G7_TOKEN_RE.findall(_text(item.get("item_name"))):
            if token in seen:
                continue
            seen.add(token)
            if token in text:
                hits.append(f"{token} → {item_id}")
    return hits


def _group7_data_env_ref_diff_section(
    material: _Material,
) -> list[str]:
    ctx = material.ctx
    lines = ["### g7-data-env-ref-diff", ""]
    tc_texts: list[tuple[str, str]] = []
    lines.append("TC：")
    if ctx.cases:
        for case in ctx.cases:
            case = _as_dict(case)
            tc_id = _text(case.get("id"))
            text = (
                _text(case.get("input"))
                + "\n"
                + _text(case.get("preconditions"))
            )
            tc_texts.append((tc_id, text))
            lines.extend(
                _group7_ref_diff_owner_lines(
                    tc_id,
                    text,
                    _str_list(case.get("data_refs")),
                    _str_list(case.get("env_refs")),
                )
            )
    else:
        lines.append(vocab.EMPTY_LIST_MARK)
    lines.append("")
    tp_texts: list[tuple[str, str]] = []
    lines.append("TP：")
    if ctx.procs:
        for proc in ctx.procs:
            proc = _as_dict(proc)
            tp_id = _text(proc.get("id"))
            text = _text(proc.get("startup"))
            tp_texts.append((tp_id, text))
            lines.extend(
                _group7_ref_diff_owner_lines(
                    tp_id,
                    text,
                    _str_list(proc.get("data_refs")),
                    _str_list(proc.get("env_refs")),
                )
            )
    else:
        lines.append(vocab.EMPTY_LIST_MARK)
    lines.append("")
    common = _common_preconditions(ctx)
    lines.append(
        "common_preconditions｜来源=common_preconditions｜"
        f"DATA 提及="
        f"{_list_text(_ref_ids_in_text(common, vocab.PREFIX_DATA))}｜"
        f"ENV 提及="
        f"{_list_text(_ref_ids_in_text(common, vocab.PREFIX_ENV))}｜"
        f"TC 提及="
        f"{_list_text(_ref_ids_in_text(common, vocab.PREFIX_TC))}"
    )

    lines.append("")
    lines.append("token 候选（文本未提任何 DATA/ENV 编号的 TC/TP）：")
    token_lines: list[str] = []
    for owner_id, text in tc_texts + tp_texts:
        if (
            loader.ref_numbers(text, vocab.PREFIX_DATA)
            or loader.ref_numbers(text, vocab.PREFIX_ENV)
        ):
            continue
        hits = _group7_token_hits(ctx, text)
        token_lines.append(
            f"- {owner_id}｜文本={_squash(text)}｜命中：{_list_text(hits)}"
        )
    lines.extend(token_lines if token_lines else [vocab.EMPTY_LIST_MARK])

    lines.append("")
    lines.append("反向引用清单：")
    reverse_lines: list[str] = []
    cases = [_as_dict(case) for case in ctx.cases]
    procs = [_as_dict(proc) for proc in ctx.procs]
    for data in ctx.data:
        data = _as_dict(data)
        data_id = _text(data.get("id"))
        number = _tail_number(data_id)
        ref_tcs = [
            _text(case.get("id"))
            for case in cases
            if data_id in _str_list(case.get("data_refs"))
        ]
        ref_tps = [
            _text(proc.get("id"))
            for proc in procs
            if data_id in _str_list(proc.get("data_refs"))
        ]
        text_tcs = [
            owner_id for owner_id, text in tc_texts
            if number in loader.ref_numbers(text, vocab.PREFIX_DATA)
        ]
        text_tps = [
            owner_id for owner_id, text in tp_texts
            if number in loader.ref_numbers(text, vocab.PREFIX_DATA)
        ]
        reverse_lines.append(
            f"- {data_id}｜TC refs 引用：{_list_text(ref_tcs)}｜"
            f"TP refs 引用：{_list_text(ref_tps)}｜"
            f"文本提及 TC：{_list_text(text_tcs)}｜"
            f"文本提及 TP：{_list_text(text_tps)}"
        )
    for env in ctx.env:
        env = _as_dict(env)
        env_id = _text(env.get("id"))
        number = _tail_number(env_id)
        ref_tcs = [
            _text(case.get("id"))
            for case in cases
            if env_id in _str_list(case.get("env_refs"))
        ]
        ref_tps = [
            _text(proc.get("id"))
            for proc in procs
            if env_id in _str_list(proc.get("env_refs"))
        ]
        text_tcs = [
            owner_id for owner_id, text in tc_texts
            if number in loader.ref_numbers(text, vocab.PREFIX_ENV)
        ]
        text_tps = [
            owner_id for owner_id, text in tp_texts
            if number in loader.ref_numbers(text, vocab.PREFIX_ENV)
        ]
        reverse_lines.append(
            f"- {env_id}｜TC refs 引用：{_list_text(ref_tcs)}｜"
            f"TP refs 引用：{_list_text(ref_tps)}｜"
            f"文本提及 TC：{_list_text(text_tcs)}｜"
            f"文本提及 TP：{_list_text(text_tps)}"
        )
    lines.extend(
        reverse_lines if reverse_lines else [vocab.EMPTY_LIST_MARK]
    )

    lines.append("")
    lines.append("机械 warn.txt 中未引用提示（单列附注）：")
    unused_warns = [
        issue
        for issue in material.warns
        if issue.get("rule") == vocab.RULE_UNUSED_DATA_ENV
    ]
    if unused_warns:
        for issue in unused_warns:
            lines.append(
                f"- [{issue.get('level', vocab.LEVEL_WARN)}] "
                f"{issue.get('rule', '')} {issue.get('file', '')} "
                f"{issue.get('entry_id') or '-'} "
                f"{issue.get('field') or '-'}：{issue.get('message', '')}"
            )
    else:
        lines.append(vocab.EMPTY_LIST_MARK)
    lines.append("仅提示，本身不产生不符合")
    return lines


def _group7_env_and_step0_section(ctx: _Context) -> list[str]:
    lines = ["### ENV 清单与第 0 步 DEC", ""]
    lines.append("ENV 清单（按 environment_items 声明顺序）：")
    if ctx.env:
        for env in ctx.env:
            env = _as_dict(env)
            lines.append(
                f"- {_text(env.get('id'))}｜"
                f"item_name={_text(env.get('item_name'))}｜"
                f"description={_text(env.get('description'))}"
            )
    else:
        lines.append(vocab.EMPTY_LIST_MARK)
    lines.append("")
    lines.append("第 0 步 DEC：")
    step0 = [
        _as_dict(dec)
        for dec in ctx.decs
        if _text(_as_dict(dec).get("step")) == "第 0 步"
    ]
    if step0:
        for dec in step0:
            lines.append(
                f"- {_text(dec.get('id'))}｜"
                f"step={_text(dec.get('step'))}｜"
                f"source={_text(dec.get('source'))}｜"
                f"decision={_text(dec.get('decision'))}｜"
                f"rationale={_text(dec.get('rationale'))}｜"
                f"alternatives={_text(dec.get('alternatives'))}"
            )
    else:
        lines.append(vocab.EMPTY_LIST_MARK)
    return lines


def _group7_attachment(material: _Material) -> list[str]:
    ctx = material.ctx
    sections = [
        _group7_tp_tc_context_section(ctx),
        _group7_pre_ref_candidates_section(ctx),
        _group7_tp_pair_matrix_section(ctx),
        _group7_data_reset_pairs_section(ctx),
        _group7_data_env_ref_diff_section(material),
        _group7_env_and_step0_section(ctx),
    ]
    lines: list[str] = []
    for section in sections:
        if lines:
            lines.append("")
        lines.extend(section)
    return lines


def _group8_chain_section(ctx: _Context) -> list[str]:
    lines = ["### 订正链末端对照表", ""]
    chains = _decision_chains(ctx)
    if not chains:
        lines.append(vocab.EMPTY_LIST_MARK)
        return lines
    for dec_id in sorted(chains, key=_id_sort_key):
        info = chains[dec_id]
        chain_text = " → ".join(info["chain"])
        status = _text(info["status"])
        tail = _text(info["tail"])
        tail_entry = _as_dict(info.get("tail_entry"))
        tail_decision = _squash(_text(tail_entry.get("decision")))
        lines.append(
            f"{dec_id}：链 {chain_text}；末端 {tail}（{status}）｜"
            f"末端 decision={_value_text(tail_decision)}"
        )
    return lines


def _group8_reverse_section(ctx: _Context) -> list[str]:
    lines = ["### DEC 文本互提反向索引", ""]
    entries: list[dict[str, Any]] = []
    seen: set[str] = set()
    for dec in ctx.decs:
        dec = _as_dict(dec)
        dec_id = dec.get("id")
        if isinstance(dec_id, str) and dec_id not in seen:
            seen.add(dec_id)
            entries.append(dec)
    if not entries:
        lines.append(vocab.EMPTY_LIST_MARK)
        return lines
    ordered = sorted(
        entries, key=lambda item: _id_sort_key(_text(item.get("id")))
    )
    for dec in ordered:
        dec_id = _text(dec.get("id"))
        match = _DEC_ID_RE.match(dec_id)
        if match is None:
            lines.append(f"{dec_id}：{vocab.EMPTY_LIST_MARK}")
            continue
        number = int(match.group(1))
        hits: list[dict[str, Any]] = []
        for other in ordered:
            other_id = _text(other.get("id"))
            other_match = _DEC_ID_RE.match(other_id)
            if other_match is None:
                continue
            if int(other_match.group(1)) <= number:
                continue
            texts = [
                _text(other.get(field))
                for field in ("decision", "alternatives", "rationale")
            ]
            if any(
                number in loader.ref_numbers(text, vocab.PREFIX_DEC)
                for text in texts
            ):
                hits.append(other)
        if not hits:
            lines.append(f"{dec_id}：{vocab.EMPTY_LIST_MARK}")
            continue
        lines.append(f"{dec_id}：")
        for other in hits:
            lines.append(
                f"- {dec_id} ← {_text(other.get('id'))}："
                f"{_squash(_text(other.get('decision')))}"
            )
    return lines


def _group8_baseline_section(material: _Material) -> list[str]:
    lines = ["### baseline_diff 与 DEC 变更清单", ""]
    baseline = material.baseline
    if baseline is None:
        lines.append(
            "未提供基线 diff（全量首轮或空树全量不因缺 diff 报不符合）"
        )
        lines.append(
            "本轮新增 model_decisions / 本轮修改 user_decisions 清单："
            "未提供（不因缺 diff 报不符合）"
        )
        return lines
    lines.append(
        f"- 基线 diff 绝对路径：{_abs_path(baseline.get('path'))}"
    )
    base_rev = baseline.get("base_rev")
    base_rev_text = "未标注" if base_rev is None else str(base_rev)
    lines.append(f"- base_rev={base_rev_text}")
    empty_tree = baseline.get("empty_tree")
    if empty_tree is None:
        empty_text = "未标注"
    elif empty_tree:
        empty_text = "true"
    else:
        empty_text = "false"
    lines.append(f"- empty_tree={empty_text}")
    lines.append(
        "仅为基线以来累计差异，非逐条 DEC 改法记录；"
        "8.1 不得因此要求每条历史 DEC 都能在 diff 中找到对应；"
        "本轮新增/修改 DEC 清单见该文件，subagent 可按需只读核对"
    )
    return lines


def _group8_user_summary_section(material: _Material) -> list[str]:
    return ["### 用户输入摘要", "", _user_summary_display(material)]


def _group8_attachment(material: _Material) -> list[str]:
    sections = [
        _group8_chain_section(material.ctx),
        _group8_reverse_section(material.ctx),
        _group8_baseline_section(material),
        _group8_user_summary_section(material),
    ]
    lines: list[str] = []
    for section in sections:
        if lines:
            lines.append("")
        lines.extend(section)
    return lines


def _attach_group(group: int, material: _Material) -> list[str]:
    """本组专属附件：组 1～8 全部按设计生成。"""
    if group == 1:
        return _group1_attachment(material)
    if group == 2:
        return _group2_attachment(material)
    if group == 3:
        return _group3_attachment(material)
    if group == 4:
        return _group4_attachment(material)
    if group == 5:
        return _group5_attachment(material)
    if group == 6:
        return _group6_attachment(material)
    if group == 7:
        return _group7_attachment(material)
    if group == 8:
        return _group8_attachment(material)
    return [vocab.EMPTY_LIST_MARK]


def _render_brief(material: _Material, group: int) -> str:
    criteria = material.criteria
    keys = _group_keys(material.ctx, group)
    key_lines = [vocab.BRIEF_KEYS_HEADING, ""]
    if keys:
        key_lines.extend(keys)
    else:
        key_lines.append(vocab.EMPTY_LIST_MARK)
    blocks = [
        f"# 判据组 {group} 审核 brief",
        _criteria_block(
            [criteria.get("总则", ""), criteria.get(f"判据组 {group}", "")]
        ),
        "\n".join(key_lines),
        "\n".join(
            ["## 各判据适用子清单", ""] + _sublist_lines(material.ctx, group)
        ),
        _brief_paths_block(material, group),
        "\n".join(
            ["## 本组专属附件", ""] + list(_attach_group(group, material))
        ),
    ]
    return "\n\n".join(block.rstrip("\n") for block in blocks) + "\n"


def _overall_paths_block(material: _Material) -> str:
    request = material.request
    paths = _common_path_lines(
        material,
        shared_suffix="（含「跨条目全量一行总览表」「高相关簇表」两节）",
    )
    lines = ["## 材料绝对路径与只读边界", ""]
    lines.extend(paths["json"])
    lines.extend(paths["basis"])
    lines.extend(paths["sources"])
    lines.extend(paths["rules"])
    lines.extend(paths["shared"])
    lines.append(
        f"- {vocab.TABLE_A_MD}：{_abs_path(request.out_dir / vocab.TABLE_A_MD)}"
    )
    for group in range(1, vocab.GROUP_COUNT + 1):
        report_name = vocab.REPORT_MD_TEMPLATE.format(group)
        lines.append(
            f"- {report_name}：{_abs_path(request.out_dir / report_name)}"
        )
    lines.extend(paths["user_summary"])
    lines.append(
        f"- {vocab.REPORT_OVERALL_MD}（唯一可写文件）："
        f"{_abs_path(request.out_dir / vocab.REPORT_OVERALL_MD)}"
    )
    lines.append("")
    lines.append(HARD_BOUNDARY_TEXT)
    lines.append("")
    lines.append(CROSS_ITEM_TEXT)
    return "\n".join(lines)


def _render_overall_brief(material: _Material) -> str:
    criteria = material.criteria
    notes = [
        "## 审查说明",
        "",
        f"- 整体审查不进 `reconcile` 对账，不写 `{vocab.CHECKED_HEADING}`；"
        "报告按固定不符合块格式写不符合项（供主控制核实），并写明核对过的"
        "聚合表行/对照簇范围（不作差集补派依据）。",
        f"- `{vocab.TABLE_A_MD}` 由 `aggregate-reports` 在本 brief 生成后、"
        "整体审查派单前写出；派单时该路径必须已存在。",
    ]
    blocks = [
        "# 整体审查 brief",
        _criteria_block(
            [criteria.get("总则", ""), criteria.get("整体审查判据", "")]
        ),
        _overall_paths_block(material),
        "\n".join(notes),
    ]
    return "\n\n".join(block.rstrip("\n") for block in blocks) + "\n"


def _render_warn(warns: list[dict[str, Any]]) -> str:
    lines = ["机械检查 warn 提示（仅提示，不产生不符合）"]
    if not warns:
        lines.append(vocab.EMPTY_LIST_MARK)
    for issue in warns:
        lines.append(
            f"[{issue.get('level', vocab.LEVEL_WARN)}] {issue.get('rule', '')} "
            f"{issue.get('file', '')} {issue.get('entry_id') or '-'} "
            f"{issue.get('field') or '-'}：{issue.get('message', '')}"
        )
    return "\n".join(lines) + "\n"


def _write_atomic(path: Path, text: str) -> None:
    """把 safe_text(text) 写同目录临时文件后 os.replace；失败清理临时文件。"""
    path = Path(path)
    content = report.safe_text(text)
    fd, tmp = tempfile.mkstemp(dir=path.parent, prefix=".tcd-", suffix=".tmp")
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
            handle.write(content)
        os.replace(tmp, path)
    except BaseException:
        try:
            os.unlink(tmp)
        except OSError:
            pass
        raise


def review_dir(prod_dir: Path) -> Path:
    """产出目录规范路径的短哈希对应的临时材料目录；不创建目录。"""
    normalized = os.path.normcase(os.path.realpath(os.fspath(prod_dir)))
    digest = hashlib.sha256(normalized.encode("utf-8")).hexdigest()
    return Path(tempfile.gettempdir()) / (
        vocab.REVIEW_DIR_PREFIX + digest[: vocab.REVIEW_DIR_HASH_LEN]
    )


def _fail(message: str) -> int:
    report.emit(message)
    return report.EXIT_USAGE


def _read_text_file(
    path: Path, label: str
) -> tuple[Optional[str], Optional[str]]:
    if not path.exists():
        return None, f"prep-review 输入错误：{label}不存在：{path}"
    if not path.is_file():
        return None, f"prep-review 输入错误：{label}不是文件：{path}"
    try:
        return path.read_text(encoding="utf-8"), None
    except (OSError, UnicodeDecodeError):
        return None, (
            f"prep-review 输入错误：读不了{label}（读不到或不是 UTF-8）：{path}"
        )


def _read_mech_report(
    path: Path,
) -> tuple[Optional[list[dict[str, Any]]], Optional[str]]:
    try:
        text = path.read_text(encoding="utf-8")
    except (OSError, UnicodeDecodeError):
        return None, f"读不了机械报告：{path}（读不到或不是 UTF-8）"
    try:
        data = json.loads(text)
    except json.JSONDecodeError as exc:
        return None, f"读不了机械报告：{path}（{exc}）"
    if not isinstance(data, dict):
        return None, f"读不了机械报告：{path}（不是 JSON 对象）"
    issues = data.get("issues")
    if not isinstance(issues, list):
        return None, f"读不了机械报告：{path}（缺少 issues 数组）"
    parsed: list[dict[str, Any]] = []
    for index, item in enumerate(issues):
        if not isinstance(item, dict):
            return None, f"读不了机械报告：{path}（issues[{index}] 不是对象）"
        record: dict[str, Any] = {}
        for field in _MECH_ISSUE_FIELDS:
            value = item.get(field)
            if not isinstance(value, str):
                return None, (
                    f"读不了机械报告：{path}"
                    f"（issues[{index}].{field} 不是字符串）"
                )
            record[field] = value
        if record["level"] not in (vocab.LEVEL_ERR, vocab.LEVEL_WARN):
            return None, (
                f"读不了机械报告：{path}"
                f"（issues[{index}].level 不是 err 或 warn）"
            )
        parsed.append(record)
    errors = [item for item in parsed if item["level"] == vocab.LEVEL_ERR]
    if errors:
        return None, (
            f"机械报告有 {len(errors)} 个错误，机械检查未退 0，未生成审核材料。"
        )
    return [item for item in parsed if item["level"] == vocab.LEVEL_WARN], None


def cmd_prep_review(request: PrepReviewRequest) -> int:
    """校验全部输入、渲染材料并写出；成功退 0，任何输入/环境错退 2。"""
    root = Path(request.root)
    out_dir = Path(request.out_dir)
    if not root.is_dir():
        return _fail(f"prep-review 输入错误：产出目录不存在或不是目录：{root}")
    try:
        root_resolved = root.resolve()
        out_resolved = out_dir.resolve()
    except OSError as exc:
        return _fail(f"prep-review 输入错误：读不到路径：{exc}")
    if (
        out_resolved == root_resolved
        or root_resolved in out_resolved.parents
    ):
        return _fail(
            f"prep-review 输入错误：--out 不能等于或位于产出目录内：{out_dir}"
        )
    if out_dir.exists():
        if not out_dir.is_dir():
            return _fail(
                f"prep-review 输入错误：--out 已存在但不是目录：{out_dir}"
            )
    else:
        try:
            out_dir.mkdir(parents=True, exist_ok=True)
        except OSError as exc:
            return _fail(
                f"prep-review 输入错误：创建 --out 目录失败：{out_dir}（{exc}）"
            )

    rules_path = out_dir / vocab.RULES_TXT
    if not rules_path.is_file():
        hint = review_dir(root)
        return _fail(
            f"prep-review 输入错误：缺规则文件 {vocab.RULES_TXT}：{rules_path}；"
            f"请先运行 check_docs.py --rules 写出规则文件到该路径"
            f"（建议临时材料目录：{hint}）"
        )

    if not request.basis:
        return _fail("prep-review 输入错误：--basis 至少需要一个依据文件。")
    basis_texts: dict[Path, str] = {}
    for basis_path in request.basis:
        path = Path(basis_path)
        text, error = _read_text_file(path, "依据文件")
        if error is not None:
            return _fail(error)
        basis_texts[path.resolve()] = text or ""

    for source in request.sources:
        path = Path(source)
        if not path.exists():
            return _fail(f"prep-review 输入错误：源码路径不存在：{path}")

    user_summary_text: Optional[str] = None
    if request.user_summary is not None:
        text, error = _read_text_file(
            Path(request.user_summary), "用户输入摘要"
        )
        if error is not None:
            return _fail(error)
        user_summary_text = text

    baseline: Optional[dict[str, Any]] = None
    if request.baseline_diff is not None:
        path = Path(request.baseline_diff)
        text, error = _read_text_file(path, "基线 diff")
        if error is not None:
            return _fail(error)
        try:
            data = json.loads(text or "")
        except json.JSONDecodeError as exc:
            return _fail(
                f"prep-review 输入错误：基线 diff 不是合法 JSON："
                f"{path}（{exc}）"
            )
        if not isinstance(data, dict):
            return _fail(
                f"prep-review 输入错误：基线 diff 不是 JSON 对象：{path}"
            )
        base_rev = data.get("base_rev")
        empty_tree = data.get("empty_tree")
        baseline = {
            "path": path.resolve(),
            "base_rev": base_rev if isinstance(base_rev, str) else None,
            "empty_tree": empty_tree if isinstance(empty_tree, bool) else None,
        }

    try:
        criteria = _load_criteria()
    except loader.InputError as exc:
        return _fail(f"判据文件不可用：{exc}")
    for reference in (DOC_TEMPLATE_PATH, COVERAGE_DOC_PATH, TECH_SELECTION_PATH):
        if not reference.is_file():
            return _fail(f"prep-review 输入错误：参考文档不存在：{reference}")

    warns, error = _read_mech_report(Path(request.mech_report))
    if error is not None:
        return _fail(error)

    try:
        docs = loader.load(root)
    except loader.InputError as exc:
        return _fail(f"prep-review 输入错误：{exc}")

    material = _Material(
        request=request,
        ctx=_build_context(docs),
        criteria=criteria,
        basis_texts=basis_texts,
        user_summary_text=user_summary_text,
        baseline=baseline,
        warns=warns or [],
    )

    warn_text = _render_warn(material.warns)
    shared_text = _render_shared(material)
    brief_texts = [
        _render_brief(material, group)
        for group in range(1, vocab.GROUP_COUNT + 1)
    ]
    overall_text = _render_overall_brief(material)

    targets: list[tuple[Path, str]] = [
        (out_dir / vocab.WARN_TXT, warn_text),
        (out_dir / vocab.SHARED_MD, shared_text),
    ]
    for group, text in enumerate(brief_texts, start=1):
        targets.append(
            (out_dir / vocab.BRIEF_MD_TEMPLATE.format(group), text)
        )
    targets.append((out_dir / vocab.OVERALL_BRIEF_MD, overall_text))
    if request.user_summary is not None:
        target = out_dir / vocab.USER_SUMMARY_MD
        try:
            same = Path(request.user_summary).resolve() == target.resolve()
        except OSError:
            same = False
        if not same:
            targets.append((target, user_summary_text or ""))

    for path, text in targets:
        try:
            _write_atomic(path, text)
        except OSError as exc:
            return _fail(f"写不了审核材料：{path}（{exc}）")

    brief_range = (
        f"{vocab.BRIEF_MD_TEMPLATE.format(1)} .. "
        f"{vocab.BRIEF_MD_TEMPLATE.format(vocab.GROUP_COUNT)}"
    )
    report.emit(
        f"已生成审核材料：{vocab.SHARED_MD}、{vocab.WARN_TXT}、"
        f"{brief_range}、{vocab.OVERALL_BRIEF_MD}（目录：{out_dir}）"
    )
    return report.EXIT_OK
