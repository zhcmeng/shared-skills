"""结构化差异：六份 JSON 的快照读取、七系列深比较与 diff 子命令。"""

import json
import re
import subprocess
from pathlib import Path
from typing import Any, Optional, Sequence

from . import loader, report

_SERIES_ORDER = ("TM", "TCOV", "TC", "TP", "DATA", "ENV", "DEC")

# (系列键, 文件名, 依次合并的来源数组名)；DEC 依次合并 user_decisions、model_decisions。
_SERIES_SOURCES = (
    ("TM", loader.FILE_MODEL, ("models",)),
    ("TCOV", loader.FILE_CASE, ("coverage_items",)),
    ("TC", loader.FILE_CASE, ("cases",)),
    ("TP", loader.FILE_PROC, ("procedures",)),
    ("DATA", loader.FILE_DATA, ("data_items",)),
    ("ENV", loader.FILE_ENV, ("environment_items",)),
    ("DEC", loader.FILE_DECISION, ("user_decisions", "model_decisions")),
)

# 与 loader.load 相同的条目来源扫描顺序：(文件名, 来源数组名)。
_ENTRY_SOURCES = (
    (loader.FILE_MODEL, "models"),
    (loader.FILE_CASE, "coverage_items"),
    (loader.FILE_CASE, "cases"),
    (loader.FILE_PROC, "procedures"),
    (loader.FILE_DATA, "data_items"),
    (loader.FILE_ENV, "environment_items"),
    (loader.FILE_DECISION, "user_decisions"),
    (loader.FILE_DECISION, "model_decisions"),
)

_TRAILING_DIGITS_RE = re.compile(r"(\d+)$")


def _run_git(root: Path, args: Sequence[str]) -> subprocess.CompletedProcess:
    """在 root 下执行只读 git 命令；启动失败转 loader.InputError。"""
    try:
        return subprocess.run(
            ["git", "-C", str(root), *args],
            capture_output=True,
        )
    except OSError as exc:
        raise loader.InputError(f"运行 git 失败：{exc}")


def _stdout_text(proc: subprocess.CompletedProcess) -> str:
    raw = proc.stdout if isinstance(proc.stdout, (bytes, bytearray)) else b""
    return bytes(raw).decode("utf-8", errors="replace")


def _stderr_text(proc: subprocess.CompletedProcess) -> str:
    raw = proc.stderr if isinstance(proc.stderr, (bytes, bytearray)) else b""
    text = bytes(raw).decode("utf-8", errors="replace").strip()
    return text if text else f"退出码 {proc.returncode}"


def _parse_doc(name: str, raw: bytes) -> dict[str, Any]:
    """按 UTF-8 解码并解析一份文档；顶层必须是对象。"""
    try:
        text = raw.decode("utf-8")
    except UnicodeDecodeError:
        raise loader.InputError(f"读不了文件：{name}（读不到或不是 UTF-8）")
    try:
        value = json.loads(text)
    except json.JSONDecodeError as exc:
        raise loader.InputError(f"{name} 不是合法 JSON：{exc}")
    if not isinstance(value, dict):
        raise loader.InputError(f"{name} 顶层不是对象")
    return value


def _build_docs(
    root: Path,
    data: dict[str, Any],
    present: dict[str, bool],
) -> loader.Docs:
    """按 loader.load 同序扫描来源数组，建 loader.Docs 与 Entry 索引。"""
    all_entries: list[loader.Entry] = []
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
                    loader.Entry(
                        item["id"],
                        array_name,
                        file_name,
                        f"{array_name}[{index}]",
                        item,
                    )
                )
    return loader.Docs(root, data, present, all_entries)


def _snapshot_worktree(root: Path) -> tuple[dict[str, Any], dict[str, bool]]:
    data: dict[str, Any] = {}
    present: dict[str, bool] = {}
    for name in loader.SIX_FILES:
        path = root / name
        if not path.exists():
            data[name] = {}
            present[name] = False
            continue
        try:
            raw = path.read_bytes()
        except OSError:
            raise loader.InputError(f"读不了文件：{name}（读不到或不是 UTF-8）")
        data[name] = _parse_doc(name, raw)
        present[name] = True
    return data, present


def _snapshot_git(root: Path, rev: str) -> tuple[dict[str, Any], dict[str, bool]]:
    proc = _run_git(root, ["rev-parse", "--is-inside-work-tree"])
    if proc.returncode != 0 or _stdout_text(proc).strip() != "true":
        raise loader.InputError(f"产出目录不在 git 工作区内：{root}")

    proc = _run_git(root, ["rev-parse", "--show-prefix"])
    if proc.returncode != 0:
        raise loader.InputError(
            f"读取仓库内相对路径失败：{_stderr_text(proc)}"
        )
    prefix = _stdout_text(proc).rstrip("\r\n").replace("\\", "/")
    if prefix and not prefix.endswith("/"):
        prefix += "/"

    proc = _run_git(
        root, ["rev-parse", "--verify", "--quiet", f"{rev}^{{tree}}"]
    )
    tree = _stdout_text(proc).strip()
    if proc.returncode != 0 or not tree:
        raise loader.InputError(f"读不到提交或不是合法树：{rev}")

    proc = _run_git(
        root, ["ls-tree", "-r", "--name-only", "-z", "--full-name", tree]
    )
    if proc.returncode != 0:
        raise loader.InputError(
            f"读取提交 {rev} 的文件列表失败：{_stderr_text(proc)}"
        )
    listed = proc.stdout if isinstance(proc.stdout, (bytes, bytearray)) else b""
    paths = {
        part.decode("utf-8", errors="replace")
        for part in bytes(listed).split(b"\0")
        if part
    }

    data: dict[str, Any] = {}
    present: dict[str, bool] = {}
    for name in loader.SIX_FILES:
        rel = prefix + name
        if rel not in paths:
            data[name] = {}
            present[name] = False
            continue
        proc = _run_git(root, ["show", f"{tree}:{rel}"])
        if proc.returncode != 0:
            raise loader.InputError(
                f"读取提交 {rev} 的 {name} 失败：{_stderr_text(proc)}"
            )
        content = proc.stdout if isinstance(proc.stdout, (bytes, bytearray)) else b""
        data[name] = _parse_doc(name, bytes(content))
        present[name] = True
    return data, present


def snapshot(root: Path, rev: Optional[str]) -> loader.Docs:
    """读工作区（rev 为 None）或 git 版本 rev 的六份 JSON 快照。"""
    root = Path(root)
    if not root.is_dir():
        raise loader.InputError(f"读不到目录：{root}")
    if rev is None:
        data, present = _snapshot_worktree(root)
    else:
        data, present = _snapshot_git(root, rev)
    return _build_docs(root, data, present)


def _id_sort_key(entry_id: str) -> tuple[int, int, str]:
    """条目 id 排序键：末尾数字按数值升序，无数字的排后按字符串。"""
    match = _TRAILING_DIGITS_RE.search(entry_id)
    if match:
        return (0, int(match.group(1)), entry_id)
    return (1, 0, entry_id)


def _canonical(value: Any) -> str:
    return json.dumps(
        value, ensure_ascii=False, sort_keys=True, separators=(",", ":")
    )


def _deep_equal(a: Any, b: Any) -> bool:
    """按规范化 JSON 文本比较两值：数组顺序参与、对象键顺序不参与。"""
    return _canonical(a) == _canonical(b)


def _series_maps(docs: loader.Docs) -> dict[str, dict[str, Any]]:
    """七个系列各自的 id -> 条目原始对象映射；同 id 先出现者为准。"""
    maps: dict[str, dict[str, Any]] = {}
    for series_key, file_name, arrays in _SERIES_SOURCES:
        mapping: dict[str, Any] = {}
        container = docs.raw(file_name)
        if isinstance(container, dict):
            for array_name in arrays:
                items = container.get(array_name)
                if not isinstance(items, list):
                    continue
                for item in items:
                    if isinstance(item, dict) and isinstance(item.get("id"), str):
                        if item["id"] not in mapping:
                            mapping[item["id"]] = item
        maps[series_key] = mapping
    return maps


def _compare_series(
    old_maps: dict[str, dict[str, Any]],
    new_maps: dict[str, dict[str, Any]],
) -> tuple[dict[str, Any], list[str], dict[str, Any]]:
    """计算 series、changed_ids 与 changed_fields。"""
    series: dict[str, Any] = {}
    changed_ids: list[str] = []
    changed_fields: dict[str, Any] = {}
    for series_key in _SERIES_ORDER:
        old_map = old_maps[series_key]
        new_map = new_maps[series_key]
        old_ids = set(old_map)
        new_ids = set(new_map)
        added = sorted(new_ids - old_ids, key=_id_sort_key)
        deleted = sorted(old_ids - new_ids, key=_id_sort_key)
        changed = sorted(
            (
                entry_id
                for entry_id in old_ids & new_ids
                if not _deep_equal(old_map[entry_id], new_map[entry_id])
            ),
            key=_id_sort_key,
        )
        series[series_key] = {
            "added": added,
            "deleted": deleted,
            "changed": changed,
        }
        series_ids = sorted(
            set(added) | set(deleted) | set(changed), key=_id_sort_key
        )
        changed_ids.extend(series_ids)
        for entry_id in series_ids:
            old_raw = old_map.get(entry_id)
            new_raw = new_map.get(entry_id)
            if not isinstance(old_raw, dict):
                old_raw = {}
            if not isinstance(new_raw, dict):
                new_raw = {}
            field_diffs: dict[str, Any] = {}
            for field in sorted(set(old_raw) | set(new_raw)):
                in_old = field in old_raw
                in_new = field in new_raw
                if (
                    in_old
                    and in_new
                    and _deep_equal(old_raw[field], new_raw[field])
                ):
                    continue
                field_diffs[field] = {
                    "before": old_raw.get(field) if in_old else None,
                    "after": new_raw.get(field) if in_new else None,
                }
            changed_fields[entry_id] = field_diffs
    return series, changed_ids, changed_fields


def _coverage_rows(docs: loader.Docs) -> dict[str, list[str]]:
    """从 FILE_CASE 顶层 coverage_map[] 建 tcov -> tc_refs；同 tcov 先出现者为准。"""
    case = docs.raw(loader.FILE_CASE)
    if not isinstance(case, dict):
        return {}
    rows = case.get("coverage_map")
    if not isinstance(rows, list):
        return {}
    mapping: dict[str, list[str]] = {}
    for row in rows:
        if not isinstance(row, dict):
            continue
        tcov = row.get("tcov")
        if not isinstance(tcov, str) or tcov in mapping:
            continue
        refs = row.get("tc_refs")
        if isinstance(refs, list):
            mapping[tcov] = [item for item in refs if isinstance(item, str)]
        else:
            mapping[tcov] = []
    return mapping


def _compare_coverage(
    old_docs: loader.Docs,
    new_docs: loader.Docs,
    new_tc_ids: set[str],
) -> tuple[list[dict[str, Any]], list[str]]:
    """计算 coverage_map 变化行与 cov_changed_tcs。"""
    old_map = _coverage_rows(old_docs)
    new_map = _coverage_rows(new_docs)
    changed_rows: list[dict[str, Any]] = []
    cov_changed: set[str] = set()
    for tcov in sorted(set(old_map) | set(new_map), key=_id_sort_key):
        in_old = tcov in old_map
        in_new = tcov in new_map
        old_refs = old_map.get(tcov, [])
        new_refs = new_map.get(tcov, [])
        if in_old and in_new and set(old_refs) == set(new_refs):
            continue
        union: list[str] = []
        seen: set[str] = set()
        for ref in old_refs + new_refs:
            if ref not in seen:
                seen.add(ref)
                union.append(ref)
        changed_rows.append(
            {
                "tcov": tcov,
                "before": list(old_refs) if in_old else None,
                "after": list(new_refs) if in_new else None,
                "union": union,
            }
        )
        for ref in union:
            if ref in new_tc_ids:
                cov_changed.add(ref)
    return changed_rows, sorted(cov_changed, key=_id_sort_key)


def _top_string(docs: loader.Docs, key: str) -> str:
    case = docs.raw(loader.FILE_CASE)
    if isinstance(case, dict):
        value = case.get(key)
        if isinstance(value, str):
            return value
    return ""


def _model_trace(docs: loader.Docs) -> list[Any]:
    model = docs.raw(loader.FILE_MODEL)
    if isinstance(model, dict):
        trace = model.get("model_trace")
        if isinstance(trace, list):
            return trace
    return []


def _compare_top(
    old_docs: loader.Docs,
    new_docs: loader.Docs,
) -> tuple[bool, dict[str, str], dict[str, Any]]:
    """计算 common_preconditions 与 model_trace 的顶层比较结果。"""
    before_precond = _top_string(old_docs, "common_preconditions")
    after_precond = _top_string(new_docs, "common_preconditions")
    global_precond_changed = before_precond != after_precond
    common_preconditions = {"before": before_precond, "after": after_precond}

    old_trace = _model_trace(old_docs)
    new_trace = _model_trace(new_docs)
    trace_changed = not _deep_equal(old_trace, new_trace)
    tm_refs: set[str] = set()
    if trace_changed:
        for entry in old_trace + new_trace:
            if not isinstance(entry, dict):
                continue
            refs = entry.get("tm_refs")
            if isinstance(refs, list):
                for ref in refs:
                    if isinstance(ref, str):
                        tm_refs.add(ref)
    model_trace = {
        "changed": trace_changed,
        "changed_tm_refs": (
            sorted(tm_refs, key=_id_sort_key) if trace_changed else []
        ),
    }
    return global_precond_changed, common_preconditions, model_trace


def compute(
    root: Path, base: str, head: Optional[str] = None
) -> dict[str, Any]:
    """按固定键序比较 base 与 head（None/「工作区」读工作区）的六份 JSON。"""
    root = Path(root)
    old_docs = snapshot(root, base)
    head_rev = "工作区" if head in (None, "工作区") else head
    new_docs = snapshot(root, None if head_rev == "工作区" else head)

    old_maps = _series_maps(old_docs)
    new_maps = _series_maps(new_docs)
    series, changed_ids, changed_fields = _compare_series(old_maps, new_maps)
    changed_rows, cov_changed_tcs = _compare_coverage(
        old_docs, new_docs, set(new_maps["TC"])
    )
    (
        global_precond_changed,
        common_preconditions,
        model_trace,
    ) = _compare_top(old_docs, new_docs)

    changed_tm = sorted(
        set(series["TM"]["added"])
        | set(series["TM"]["deleted"])
        | set(series["TM"]["changed"])
        | set(model_trace["changed_tm_refs"]),
        key=_id_sort_key,
    )
    changed_tcov = sorted(
        set(series["TCOV"]["added"])
        | set(series["TCOV"]["deleted"])
        | set(series["TCOV"]["changed"])
        | {row["tcov"] for row in changed_rows},
        key=_id_sort_key,
    )
    return {
        "base_rev": base,
        "head_rev": head_rev,
        "empty_tree": not any(old_docs.present.values()),
        "series": series,
        "changed_ids": changed_ids,
        "changed_fields": changed_fields,
        "changed_TM": changed_tm,
        "changed_TCOV": changed_tcov,
        "cov_changed_tcs": cov_changed_tcs,
        "coverage_map": {"changed_rows": changed_rows},
        "global_precond_changed": global_precond_changed,
        "common_preconditions": common_preconditions,
        "model_trace": model_trace,
    }


def _is_blank(value: Any) -> bool:
    """空串或空路径（Path("") 等价于当前目录「.」）视为未提供。"""
    text = str(value).strip()
    return text == "" or text == "."


def cmd_diff(
    root: Path,
    base: str,
    head: Optional[str],
    out: Path,
) -> int:
    """校验参数、计算差异并原子写出 JSON；返回退出码。"""
    if base is None or str(base).strip() == "":
        report.emit("diff 输入错误：--base 不能为空。")
        return report.EXIT_USAGE
    if _is_blank(out):
        report.emit("diff 输入错误：--out 不能为空。")
        return report.EXIT_USAGE
    root = Path(root)
    out_path = Path(out)
    try:
        result = compute(root, base, head)
    except loader.InputError as exc:
        report.emit(f"diff 输入错误：{exc}")
        return report.EXIT_USAGE
    try:
        report.write_json(out_path, result)
    except OSError as exc:
        report.emit(f"写不了结构化差异：{out_path}（{exc}）")
        return report.EXIT_USAGE
    empty_text = "true" if result["empty_tree"] else "false"
    report.emit(
        f"已写出结构化差异：{out_path.resolve()}（changed_ids "
        f"{len(result['changed_ids'])}，base_rev={result['base_rev']}，"
        f"empty_tree={empty_text}）"
    )
    return report.EXIT_OK
