# -*- coding: utf-8 -*-
"""原型脚本：JSON 源测评方案的机械检查（check 单入口）、按 git 版本链生成审查包、落成对账与 Markdown 视图渲染。

按票 07 的结论实现：
- 完成准则固定 100%，覆盖率由脚本算 T、N 并判 N == T；
- 机械检查一个入口 check_docs(root, base)：结构/编号 + 范围对账 + 覆盖率 + DEC 只增不改 + 不可行项结构；
- 第 6 步版本链照 superpowers:subagent-driven-development：主控记 BASE、每轮送审前本地提交送审版本，
  审查包按 BASE..HEAD（首轮）或 FIX_BASE..HEAD（复检）的提交列表、diff --stat、diff -U10 生成；
- DEC 只增不改用 git show BASE:./Decision Basis.json 的模型决策旧条与当前比。

只供原型演示使用，放在 .scratch 下，不改任何插件文件。
"""
from __future__ import annotations

import ast
import json
import re
import subprocess
import sys
from fractions import Fraction
from pathlib import Path

SPEC_FILES = {
    "model": "Test Model Specification.json",
    "case": "Test Case Specification.json",
    "proc": "Test Procedure Specification.json",
    "data": "Test Data Requirements.json",
    "env": "Test Environment Requirements.json",
    "dec": "Decision Basis.json",
}

EMPTY_SPEC = {
    "model": {"schema_version": 1, "strategy_summary": {"techniques": [], "risk_level": "",
                                                       "scope_exclusions": [], "basis_docs": []},
              "models": []},
    "case": {"schema_version": 1, "coverage_items": [], "test_cases": [], "coverage_map": [],
             "coverage_check": []},
    "proc": {"schema_version": 1, "procedures": []},
    "data": {"schema_version": 1, "data_items": []},
    "env": {"schema_version": 1, "env_items": []},
    "dec": {"schema_version": 1, "user_decisions": [], "model_decisions": []},
}

KIND_NAMES = {
    "TM": "测试模型",
    "TCOV": "测试覆盖项",
    "TC": "测试用例",
    "TP": "测试规程",
    "DATA": "测试数据项",
    "ENV": "测试环境项",
    "DEC": "决策依据条目",
    "STRATEGY": "测试策略摘要（全局区段）",
}

REF_RE = re.compile(r"^(TM|TCOV|TC|TP|DATA|ENV|DEC)-(\d+)$")
PREFIX_ORDER = {"TM": 0, "TCOV": 1, "TC": 2, "TP": 3, "DATA": 4, "ENV": 5, "DEC": 6}
LAYERS = ("落在输出上", "要读执行过程")
STRATEGY_KEY = "策略摘要"
COMPLETION_CRITERIA = "100%"

RULES = [
    ("CHK-DUP", "编号重复"),
    ("CHK-DEC-SEQ", "决策依据编号从 1 起连号"),
    ("CHK-REF", "字段引用闭合（只认引用字段）"),
    ("CHK-MAP", "覆盖项与对应表一一对应，对应表引用的用例存在"),
    ("CHK-INF", "不可行项：覆盖项写明不可行原因，对应表 status=infeasible 且 tc_refs 为空，T 剔除不可行项"),
    ("CHK-LAYER", "criteria_layer 只允许 落在输出上 / 要读执行过程"),
    ("CHK-COV", "已写入的覆盖率自检表数值合法"),
    ("COV-001", "覆盖率按技术算 T（扣不可行项）、N；完成准则固定 100%，判定 N == T，缺口报 TCOV 编号"),
    ("SCOPE-EXC-001", "范围排除项 kind 合法且 reason 非空"),
    ("SCOPE-SRC-001", "源码全集内文件必须有 TCOV.source_files 落点或带非空理由的排除项"),
    ("SCOPE-TST-001", "测试文件全集内文件必须落入某 TP.test_files 或带非空理由的排除项"),
    ("DEC-DEL-001", "BASE 里的模型决策旧条目被删（只增不改）"),
    ("DEC-MOD-001", "BASE 里的模型决策旧条目内容被改（只增不改）"),
]


def read_json(p: Path):
    return json.loads(p.read_text(encoding="utf-8"))


def write_json(p: Path, obj):
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(obj, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def load_spec(root: Path) -> dict:
    return {k: read_json(root / fname) for k, fname in SPEC_FILES.items()}


def save_spec_part(root: Path, key: str, obj) -> None:
    write_json(root / SPEC_FILES[key], obj)


def git_run(root: Path, *args: str) -> subprocess.CompletedProcess:
    return subprocess.run(
        ["git", "-C", str(root), *args],
        capture_output=True, text=True, encoding="utf-8",
    )


def git_ok(root: Path, *args: str) -> str:
    p = git_run(root, *args)
    if p.returncode != 0:
        raise RuntimeError(p.stderr.strip() or p.stdout.strip())
    return p.stdout.strip()


def ref_key(rid: str):
    m = REF_RE.match(rid)
    if not m:
        return (99, 0, rid)
    return (PREFIX_ORDER[m.group(1)], int(m.group(2)), rid)


def collect_entries(spec: dict) -> dict:
    entries = {}

    def add(eid, prefix, obj, refs):
        entries[eid] = {"id": eid, "prefix": prefix, "obj": obj, "refs": sorted(set(refs), key=ref_key)}

    for m in spec["model"]["models"]:
        add(m["id"], "TM", m, m.get("model_refs", []))
    for ci in spec["case"]["coverage_items"]:
        add(ci["id"], "TCOV", ci, ci.get("model_refs", []))
    for tc in spec["case"]["test_cases"]:
        refs = list(tc.get("tcov_refs", [])) + list(tc.get("data_refs", [])) + list(tc.get("env_refs", []))
        add(tc["id"], "TC", tc, refs)
    for tp in spec["proc"]["procedures"]:
        refs = list(tp.get("tc_refs", [])) + list(tp.get("data_refs", [])) + list(tp.get("env_refs", []))
        add(tp["id"], "TP", tp, refs)
    for d in spec["data"]["data_items"]:
        add(d["id"], "DATA", d, [])
    for e in spec["env"]["env_items"]:
        add(e["id"], "ENV", e, [])
    for dec in spec["dec"]["user_decisions"] + spec["dec"]["model_decisions"]:
        refs = list(dec.get("item_refs", []))
        if dec.get("supersedes"):
            refs.append(dec["supersedes"])
        add(dec["id"], "DEC", dec, refs)
    add(STRATEGY_KEY, "STRATEGY", spec["model"]["strategy_summary"], [])
    return entries


def valid_exclusions(strategy: dict):
    ok_src, ok_test, empty_paths, errors = set(), set(), set(), []
    for ex in strategy.get("scope_exclusions", []):
        kind = ex.get("kind")
        path = ex.get("path", "")
        reason = (ex.get("reason") or "").strip()
        if reason == "":
            empty_paths.add(path)
            errors.append(f"SCOPE-EXC-001 排除项 {path}（{kind}）的排除理由为空，不能豁免范围对账")
            continue
        if kind == "source":
            ok_src.add(path)
        elif kind == "test":
            ok_test.add(path)
        else:
            errors.append(f"SCOPE-EXC-001 排除项 {path} 的 kind 取值无效：{kind}（只允许 source 或 test）")
    return ok_src, ok_test, empty_paths, errors


def scope_errors(spec: dict, base: dict):
    ok_src, ok_test, empty_paths, errors = valid_exclusions(spec["model"]["strategy_summary"])

    covered_src = set()
    for ci in spec["case"]["coverage_items"]:
        covered_src.update(ci.get("source_files", []))
    covered_test = set()
    for tp in spec["proc"]["procedures"]:
        covered_test.update(tp.get("test_files", []))

    for s in base["source_files"]:
        if s not in covered_src and s not in ok_src and s not in empty_paths:
            errors.append(
                f"SCOPE-SRC-001 源码文件 {s} 在范围基线内，但未出现在任何覆盖项的 source_files 中，也未在范围排除里写明理由"
            )
    for t in base["test_files"]:
        if t not in covered_test and t not in ok_test and t not in empty_paths:
            errors.append(
                f"SCOPE-TST-001 测试文件 {t} 在范围基线内，但没有任何测试规程的 test_files 包含它，也未在范围排除里写明理由"
            )

    report = {
        "baseline_source_files": len(base["source_files"]),
        "baseline_test_files": len(base["test_files"]),
        "covered_source_files": len([s for s in base["source_files"] if s in covered_src]),
        "covered_test_files": len([t for t in base["test_files"] if t in covered_test]),
        "errors": errors,
    }
    return errors, report


def structure_errors(spec: dict, entries: dict) -> list[str]:
    errors: list[str] = []

    seen = {}
    for eid in entries:
        if eid != STRATEGY_KEY:
            seen[eid] = seen.get(eid, 0) + 1
    for eid, n in seen.items():
        if n > 1:
            errors.append(f"CHK-DUP 编号重复：{eid}")

    dec_nums = sorted(int(eid.split("-")[1]) for eid in entries if eid.startswith("DEC-"))
    if dec_nums and dec_nums != list(range(1, len(dec_nums) + 1)):
        errors.append(f"CHK-DEC-SEQ 决策依据编号须 1 起连号，当前为 {dec_nums}")

    for eid, e in entries.items():
        for r in e["refs"]:
            if REF_RE.match(r) and r not in entries:
                errors.append(f"CHK-REF {eid} 引用了未定义的条目 {r}（字段引用闭合检查）")

    tcov_ids = {ci["id"] for ci in spec["case"]["coverage_items"]}
    tc_ids = {tc["id"] for tc in spec["case"]["test_cases"]}
    map_rows = spec["case"]["coverage_map"]
    map_counts = {}
    for row in map_rows:
        map_counts[row["tcov"]] = map_counts.get(row["tcov"], 0) + 1
        if row["tcov"] not in tcov_ids:
            errors.append(f"CHK-MAP 对应表覆盖项编号未定义：{row['tcov']}")
        for tid in row.get("tc_refs", []):
            if tid not in tc_ids:
                errors.append(f"CHK-MAP 对应表引用了未定义的测试用例：{row['tcov']} -> {tid}")
    for tid in tcov_ids:
        if map_counts.get(tid, 0) != 1:
            errors.append(f"CHK-MAP 覆盖项 {tid} 在对应表中应恰有 1 行，实际 {map_counts.get(tid, 0)} 行")

    tcov_by_id = {ci["id"]: ci for ci in spec["case"]["coverage_items"]}
    for ci in spec["case"]["coverage_items"]:
        if ci.get("infeasible") and not (ci.get("infeasible_reason") or "").strip():
            errors.append(f"CHK-INF 覆盖项 {ci['id']} 判了不可行，但 infeasible_reason 为空（须写明不可行原因）")
    for row in map_rows:
        ci = tcov_by_id.get(row["tcov"])
        if ci and ci.get("infeasible"):
            if row.get("status") != "infeasible" or row.get("tc_refs"):
                errors.append(f"CHK-INF 覆盖项 {row['tcov']} 已判不可行，对应表应写 infeasible 且不留用例")

    for tc in spec["case"]["test_cases"]:
        if tc.get("criteria_layer") not in LAYERS:
            errors.append(f"CHK-LAYER {tc['id']} 的 criteria_layer 取值非法：{tc.get('criteria_layer')}")

    for row in spec["case"].get("coverage_check", []):
        t, n = row.get("T"), row.get("N")
        if not (isinstance(t, int) and isinstance(n, int) and 0 <= n <= t and t >= 1):
            errors.append(f"CHK-COV 覆盖率自检表数值非法：{row}")

    return errors


def _strip_value(obj):
    if isinstance(obj, str):
        return obj.strip()
    if isinstance(obj, list):
        return [_strip_value(x) for x in obj]
    if isinstance(obj, dict):
        return {k: _strip_value(v) for k, v in obj.items()}
    return obj


def _dec_rel_path(root: Path) -> tuple[str | None, str]:
    top = git_run(root, "rev-parse", "--show-toplevel")
    if top.returncode != 0:
        return None, "产出目录不在 git 仓库内"
    top_abs = Path(top.stdout.strip()).resolve()
    rel = (root.resolve() / SPEC_FILES["dec"]).resolve().relative_to(top_abs).as_posix()
    return rel, ""


def dec_base_check(root: Path, spec: dict, base: str | None) -> tuple[list[str], str]:
    """DEC 只增不改：拿 git show BASE:./Decision Basis.json 的模型决策旧条与当前比。"""
    if not base:
        return [], "DEC 旧条比对：未提供 --base，跳过（结构检查照旧）。"
    rel, why = _dec_rel_path(root)
    if rel is None:
        return [], f"DEC 旧条比对：{why}，无基线，跳过（结构检查照旧）。"
    show = git_run(root, "show", f"{base}:{rel}")
    if show.returncode != 0:
        return [], f"DEC 旧条比对：BASE {base[:8]} 中取不到 {SPEC_FILES['dec']}（首次产出或无基线），跳过（结构检查照旧）。"
    try:
        old = json.loads(show.stdout)
    except json.JSONDecodeError as e:
        return [f"DEC-BASE-001 BASE {base[:8]} 里的 {SPEC_FILES['dec']} 无法解析：{e}"], ""
    old_models = {d["id"]: d for d in old.get("model_decisions", []) if isinstance(d, dict) and "id" in d}
    cur_models = {d["id"]: d for d in spec["dec"]["model_decisions"]}
    errors: list[str] = []
    deleted = 0
    modified = 0
    for did in sorted(old_models, key=ref_key):
        o = old_models[did]
        if did not in cur_models:
            deleted += 1
            errors.append(f"DEC-DEL-001 模型决策 {did} 在 BASE({base[:8]}) 里存在、当前被删（只增不改：旧条目不能删）")
            continue
        c = cur_models[did]
        keys = sorted(set(o) | set(c))
        diff_keys = [k for k in keys if _strip_value(o.get(k)) != _strip_value(c.get(k))]
        if diff_keys:
            modified += 1
            errors.append(
                f"DEC-MOD-001 模型决策 {did} 的旧条内容被改（只增不改）：涉及字段 {'、'.join(diff_keys)}；"
                f"改口径请新增一条 DEC 并用 supersedes 指向旧条"
            )
    msg = (f"DEC 旧条比对（BASE {base[:8]}）：模型决策旧条 {len(old_models)} 条，被删 {deleted} 条、被改 {modified} 条；"
           f"新增条目与用户决策块改动放行。")
    return errors, msg


def fmt_ids(ids: list[str]) -> str:
    if not ids:
        return "（无）"
    nums = sorted(int(i.split("-")[1]) for i in ids)
    pref = ids[0].split("-")[0]
    parts = []
    start = prev = nums[0]
    for n in nums[1:] + [None]:
        if n is not None and n == prev + 1:
            prev = n
            continue
        parts.append(f"{pref}-{start}" if start == prev else f"{pref}-{start}～{pref}-{prev}")
        if n is not None:
            start = prev = n
    return "、".join(parts)


def compute_coverage(spec: dict) -> list[dict]:
    strategy = spec["model"]["strategy_summary"]
    techniques = strategy["techniques"]
    map_by_tcov = {row["tcov"]: row for row in spec["case"]["coverage_map"]}
    out = []
    for t in techniques:
        items = [ci for ci in spec["case"]["coverage_items"] if ci["technique"] == t]
        denom = [ci["id"] for ci in items if not ci.get("infeasible")]
        T = len(denom)
        if T == 0:
            raise ValueError(f"技术 {t} 的分母 T 为 0，无法计算覆盖率")
        covered = [i for i in denom if map_by_tcov.get(i, {}).get("tc_refs")]
        N = len(covered)
        gaps = [i for i in denom if not map_by_tcov.get(i, {}).get("tc_refs")]
        ratio = round(float(Fraction(N * 100, T)), 1)
        c_str = str(int(ratio)) if float(ratio).is_integer() else f"{ratio:.1f}"
        met = (N == T)
        out.append({
            "technique": t,
            "tcov_ids": fmt_ids(denom),
            "T": T,
            "N": N,
            "ratio": f"{c_str}%",
            "required": COMPLETION_CRITERIA,
            "met": met,
            "gaps": gaps,
            "result_line": f"{t}｜{fmt_ids(denom)}｜{T}｜{N}｜{c_str}%",
        })
    return out


def check_docs(root: Path, base: str | None = None) -> tuple[int, str]:
    """一个入口：结构/编号 + 范围对账 + 覆盖率判定 + DEC 只增不改 + 不可行项结构。"""
    try:
        spec = load_spec(root)
    except FileNotFoundError as e:
        return 2, f"输入错误：缺少方案文件 {e.filename or ''}（退出码 2）"
    except json.JSONDecodeError as e:
        return 2, f"输入错误：JSON 解析失败：{e}（退出码 2）"
    base_path = root / "scope-baseline.json"
    if not base_path.exists():
        return 2, "输入错误：缺少 scope-baseline.json（退出码 2）"
    try:
        base_doc = read_json(base_path)
    except json.JSONDecodeError as e:
        return 2, f"输入错误：scope-baseline.json 解析失败：{e}（退出码 2）"

    entries = collect_entries(spec)
    struct_errs = structure_errors(spec, entries)
    scope_errs, report = scope_errors(spec, base_doc)
    try:
        cov_rows = compute_coverage(spec)
    except ValueError as e:
        return 2, f"输入错误：{e}（退出码 2）"
    cov_errs: list[str] = []
    cov_lines: list[str] = []
    for r in cov_rows:
        cov_lines.append(f"{r['result_line']}｜要求 {COMPLETION_CRITERIA}（固定）｜{'达标' if r['met'] else '未达标'}")
        if not r["met"]:
            gaps = "、".join(r["gaps"])
            msg = f"COV-001 技术 {r['technique']} 覆盖率未达标（N != T，缺口 {gaps}），回第 4 步补用例或按不可行处理并记 DEC"
            cov_errs.append(msg)
            cov_lines.append("  " + msg)
    if not cov_errs:
        new_rows = [
            {
                "technique": r["technique"],
                "tcov_ids": r["tcov_ids"],
                "T": r["T"],
                "N": r["N"],
                "ratio_text": f"{r['N']}÷{r['T']}＝{r['ratio']}",
                "required": COMPLETION_CRITERIA,
            }
            for r in cov_rows
        ]
        if spec["case"].get("coverage_check") != new_rows:
            spec["case"]["coverage_check"] = new_rows
            save_spec_part(root, "case", spec["case"])
        cov_lines.append("覆盖率全部达标（N == T，完成准则固定 100%）；已写入 Test Case Specification.json 的 coverage_check。")
    else:
        cov_lines.append("覆盖率表未写入（保持空表），补完缺口后重跑 check。")

    dec_errs, dec_msg = dec_base_check(root, spec, base)

    lines = [f"check：检查条目 {len(entries) - 1} 个（含策略摘要共 {len(entries)} 个对象）。", ""]
    lines.append("【结构检查】")
    lines.extend(struct_errs or ["通过（编号唯一、DEC 1 起连号、引用闭合、对应表一一对应、不可行项结构与原因、判据层取值合法）。"])
    lines.append("")
    lines.append("【范围对账】")
    lines.append(
        f"源码全集口径：{base_doc.get('source_mode', 'dir-all')}；源码全集 {report['baseline_source_files']} 个"
        f"（已关联 {report['covered_source_files']} 个），测试文件全集 {report['baseline_test_files']} 个"
        f"（已落入规程 {report['covered_test_files']} 个）。"
    )
    lines.extend(scope_errs or ["通过。"])
    lines.append("")
    lines.append("【覆盖率】（完成准则固定 100%）")
    lines.extend(cov_lines)
    lines.append("")
    lines.append("【DEC 只增不改】")
    if dec_errs:
        lines.append(dec_msg)
        lines.extend(dec_errs)
    else:
        lines.append(dec_msg)
    lines.append("")
    total = len(struct_errs) + len(scope_errs) + len(cov_errs) + len(dec_errs)
    if total:
        lines.append(f"结果：不通过（{total} 处），退出码 1。")
        return 1, "\n".join(lines)
    lines.append("结果：通过（退出码 0）。")
    return 0, "\n".join(lines)


def rules_text() -> str:
    lines = ["check_docs.py 默认检查的全部规则："]
    for code, desc in RULES:
        lines.append(f"  {code}：{desc}")
    lines.append("退出码：0 通过 / 1 有不符合项 / 2 输入或参数错。")
    return "\n".join(lines)


def _old_spec_from_git(root: Path, base: str) -> tuple[dict, int]:
    """从 base 提交取出六份 JSON 源；缺的文件按空结构处理。返回 (旧 spec, 取到的文件数)。"""
    old = {}
    found = 0
    prefix = ""
    top = git_run(root, "rev-parse", "--show-toplevel")
    if top.returncode == 0:
        try:
            rel_root = root.resolve().relative_to(Path(top.stdout.strip()).resolve()).as_posix()
            if rel_root != ".":
                prefix = rel_root + "/"
        except ValueError:
            prefix = ""
    for k, fname in SPEC_FILES.items():
        p = git_run(root, "show", f"{base}:{prefix}{fname}")
        if p.returncode == 0:
            old[k] = json.loads(p.stdout)
            found += 1
        else:
            old[k] = EMPTY_SPEC[k]
    return old, found


PACKET_NOTES = [
    "- criteria_layer 取值只有两种：`落在输出上`（判产物/回复内容）与 `要读执行过程`（判执行过程动作）。",
    "- 覆盖项 infeasible=true 表示已判不可行并须在 infeasible_reason 写明原因，对应表该行 status 写 infeasible 且 tc_refs 为空；T 已剔除不可行项。",
    "- 覆盖率由脚本按 N == T（完成准则固定 100%）判好并写入 coverage_check，本次复查不重算覆盖率。",
    "- DEC 模型决策块旧条目只增不改由 check --base 用 git 基线检查，本次复查不重核旧 DEC 原文。",
]


def render_entry_block(eid: str, e: dict) -> str:
    title = KIND_NAMES[e["prefix"]]
    body = json.dumps(e["obj"], ensure_ascii=False, indent=2)
    return f"### {eid}（{title}）\n\n```json\n{body}\n```\n"


def _git_field(root: Path, args: list[str]) -> str:
    p = git_run(root, *args)
    out = (p.stdout or "").strip()
    return out if out else "（无）"


def packet_run(root: Path, rules_text_in: str, out_path: Path, base: str) -> tuple[int, dict, str]:
    """按 git 版本链生成审查包：BASE..HEAD（首轮）或 FIX_BASE..HEAD（复检）的提交列表、stat、diff -U10，
    外加自包含的判据全文、变更条目正文、直接引用旧条目、对应表片段、已算覆盖率、策略摘要、模板要点。"""
    if not base:
        return 2, {}, "缺 base：审查包必须给版本区间起点（BASE 或 FIX_BASE）（退出码 2）。"
    if git_run(root, "rev-parse", "--show-toplevel").returncode != 0:
        return 2, {}, "输入错误：产出目录不在 git 仓库内（退出码 2）。"
    if git_run(root, "rev-parse", "--verify", f"{base}^{{commit}}").returncode != 0:
        return 2, {}, f"输入错误：取不到基线提交 {base}（退出码 2）。"
    head = git_ok(root, "rev-parse", "HEAD")
    pathspec = list(SPEC_FILES.values())
    dirty = git_run(root, "status", "--porcelain", "--", *pathspec).stdout.strip()
    if dirty:
        dirty_files = [ln[3:].strip().strip('"') for ln in dirty.splitlines()]
        return 1, {}, (f"工作区有未提交改动（{'、'.join(dirty_files)}）。本轮送审前先提交送审版本（git commit），"
                       f"审查包只按已提交的版本区间生成。")

    spec = load_spec(root)
    entries = collect_entries(spec)
    old_spec, found = _old_spec_from_git(root, base)
    first = (found == 0)

    if first:
        mode = "首轮全量"
        changed_ids = sorted([eid for eid in entries if eid != STRATEGY_KEY], key=ref_key)
        deleted_ids: list[str] = []
        strategy_changed = True
    else:
        mode = "增量"
        old_entries = collect_entries(old_spec)
        changed_ids = sorted([
            eid for eid in entries
            if eid != STRATEGY_KEY and (eid not in old_entries or old_entries[eid]["obj"] != entries[eid]["obj"])
        ], key=ref_key)
        deleted_ids = [eid for eid in old_entries if eid != STRATEGY_KEY and eid not in entries]
        strategy_changed = old_entries[STRATEGY_KEY]["obj"] != entries[STRATEGY_KEY]["obj"]

    commits = _git_field(root, ["log", "--oneline", f"{base}..{head}"])
    stat = _git_field(root, ["diff", "--stat", f"{base}..{head}", "--", *pathspec])
    diff_text = _git_field(root, ["diff", "-U10", f"{base}..{head}", "--", *pathspec])

    if not first and not changed_ids and not deleted_ids and not strategy_changed:
        text = (f"# 独立复查审查包\n\n版本区间 {base[:8]}..{head[:8]} 内六份 JSON 源无变更（空变更）。"
                f"主流程不派子代理。\n")
        out_path.write_text(text, encoding="utf-8")
        info = {"mode": mode, "empty": True, "changed": [], "ref_old": [], "deleted": [],
                "lines": len(text.splitlines()), "chars": len(text), "base": base, "head": head}
        return 0, info, f"审查包结果：{base[:8]}..{head[:8]} 六份 JSON 源无变更 → 不派子代理。"

    changed_set = set(changed_ids)
    ref_ids = sorted(
        {r for cid in changed_ids for r in entries[cid]["refs"]
         if r in entries and r not in changed_set and REF_RE.match(r)},
        key=ref_key,
    )

    tcov_focus = set()
    for eid in changed_ids + ref_ids:
        e = entries[eid]
        if e["prefix"] == "TCOV":
            tcov_focus.add(eid)
        if e["prefix"] == "TC":
            tcov_focus.update(e["obj"].get("tcov_refs", []))
    map_rows = [r for r in spec["case"]["coverage_map"] if r["tcov"] in tcov_focus]

    lines = [
        "# 独立复查审查包",
        "",
        "## 1. 版本区间与提交统计（SDD 式审查包）",
        f"- 区间：`{base[:8]}..{head[:8]}`（模式：{mode}；BASE/FIX_BASE = {base[:8]}，HEAD = {head[:8]}）",
        f"- 变更条目数：{len(changed_ids)}；删除条目数：{len(deleted_ids)}；直接引用旧条目数：{len(ref_ids)}；策略摘要变更：{'是' if strategy_changed else '否'}",
        f"- 变更条目编号：{('、'.join(changed_ids)) if changed_ids else '（无）'}",
        f"- 直接引用旧条目编号：{('、'.join(ref_ids)) if ref_ids else '（无）'}",
        f"- 删除条目编号：{('、'.join(sorted(deleted_ids, key=ref_key))) if deleted_ids else '（无）'}",
        "- 审查范围边界：只审第 3 节变更条目与第 4 节直接引用旧条目（新旧矛盾顺带发现直接冲突才报）；判据第 5 条依据核对需要查源码时，只查这些条目对应的行为，不自行扩大到整篇方案或其他模块；覆盖率已由脚本计算（见第 5 节），不重算。",
        "",
        "### 1.1 区间提交列表（git log --oneline）",
        "```",
        commits,
        "```",
        "",
        "### 1.2 变更统计（git diff --stat，六份 JSON 源）",
        "```",
        stat,
        "```",
        "",
        "### 1.3 原始差异（git diff -U10，六份 JSON 源）",
        "```diff",
        diff_text,
        "```",
        "",
        "## 2. 审查判据（内嵌全文，临时材料）",
        rules_text_in.strip(),
        "",
        "## 3. 变更条目正文",
    ]
    lines.extend([render_entry_block(eid, entries[eid]) for eid in changed_ids] or ["（无变更条目）"])
    lines.append("## 4. 直接引用旧条目正文")
    lines.extend([render_entry_block(eid, entries[eid]) for eid in ref_ids] or ["（无）"])
    lines.extend([
        "## 5. 相关对应表片段与已算覆盖率",
        "",
        "| 覆盖项 | 覆盖它的测试用例 | 状态 |",
        "|---|---|---|",
    ])
    for r in map_rows:
        lines.append(f"| {r['tcov']} | {('、'.join(r['tc_refs'])) if r['tc_refs'] else '（空）'} | {r.get('status', 'covered')} |")
    if not map_rows:
        lines.append("| （本次范围内无相关覆盖项） | - | - |")
    lines.extend(["", "已算覆盖率（脚本结果）：", ""])
    for r in compute_coverage(spec):
        lines.append(f"- {r['result_line']}｜要求 {COMPLETION_CRITERIA}（固定）｜{'达标' if r['met'] else '未达标'}")

    lines.extend(["", "## 6. 测试策略摘要（全局区段）", "", "```json",
                  json.dumps(spec["model"]["strategy_summary"], ensure_ascii=False, indent=2), "```", "",
                  "## 7. 模板取值要点（替代整读模板文件）", ""])
    lines.extend(PACKET_NOTES)
    text = "\n".join(lines) + "\n"
    out_path.write_text(text, encoding="utf-8")
    info = {
        "mode": mode, "empty": False, "changed": changed_ids, "ref_old": ref_ids,
        "deleted": sorted(deleted_ids, key=ref_key), "lines": len(text.splitlines()), "chars": len(text),
        "base": base, "head": head,
    }
    msg = (f"已生成审查包（版本区间 {base[:8]}..{head[:8]}，模式 {mode}）：变更 {len(changed_ids)} 条、"
           f"引用旧条目 {len(ref_ids)} 条、删除 {len(deleted_ids)} 条，包共 {info['lines']} 行 / {info['chars']} 字符。")
    return 0, info, msg


def exec_lines_of_source(path: Path) -> set[int]:
    tree = ast.parse(path.read_text(encoding="utf-8"))
    lines = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.stmt):
            lines.add(node.lineno)
    return lines


def func_assert_count(path: Path, func_name: str) -> tuple[bool, int]:
    tree = ast.parse(path.read_text(encoding="utf-8"))
    for node in ast.walk(tree):
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)) and node.name == func_name:
            cnt = 0
            for sub in ast.walk(node):
                if isinstance(sub, ast.Assert):
                    cnt += 1
                elif isinstance(sub, ast.Call):
                    fn = sub.func
                    name = fn.attr if isinstance(fn, ast.Attribute) else (fn.id if isinstance(fn, ast.Name) else "")
                    if name.startswith("assert") or name in ("fail", "raises"):
                        cnt += 1
            return True, cnt
    return False, 0


def landing_check(root: Path, project: Path, runner: Path) -> tuple[int, str]:
    spec = load_spec(root)
    base = read_json(root / "scope-baseline.json")
    lm = read_json(root / "landing-map.json")
    ok_src, _, _, ex_errors = valid_exclusions(spec["model"]["strategy_summary"])
    errors = list(ex_errors)

    tc_ids = [tc["id"] for tc in spec["case"]["test_cases"] if tc.get("map_landing", True)]
    mapped_tc = {m["tc"] for m in lm["map"]}
    for tc in tc_ids:
        if tc not in mapped_tc:
            errors.append(f"LAND-001 测试用例 {tc} 未在 landing-map.json 中映射到任何测试方法（不接受按模块估算已覆盖）")

    seen_method = set()
    for m in lm["map"]:
        key = (m["file"], m["func"])
        if key in seen_method:
            continue
        seen_method.add(key)
        fp = project / m["file"]
        if not fp.exists():
            errors.append(f"LAND-003 映射的测试文件不存在：{m['file']}")
            continue
        found, cnt = func_assert_count(fp, m["func"])
        if not found:
            errors.append(f"LAND-003 映射的测试方法不存在：{m['file']}::{m['func']}")
        elif cnt == 0:
            errors.append(f"LAND-002 映射的测试方法没有任何断言：{m['file']}::{m['func']}（TC {m['tc']}）")

    raw_file = root / "coverage-hits.json"
    proc = subprocess.run([sys.executable, str(runner), str(project), str(raw_file)], capture_output=True, text=True)
    lines = [f"测试与行覆盖子进程退出码：{proc.returncode}"]
    if proc.returncode != 0:
        lines.append(proc.stdout[-1500:] + proc.stderr[-1500:])
        return 1, "\n".join(lines + ["结果：跑测本身未通过，落成对账不通过。"])
    data = read_json(raw_file)
    raw_file.unlink()
    lines.append(f"全量 unittest：运行 {data['tests']} 项，失败 {data['failures']}，错误 {data['errors']}。")
    if data["failures"] or data["errors"]:
        errors.append("LAND-TEST-001 全量 unittest 未全部通过")

    accepted = {}
    for a in lm.get("accepted_uncovered", []):
        if (a.get("reason") or "").strip():
            accepted.setdefault(a["file"], set()).update(a["lines"])

    target_files = [s for s in base["source_files"] if s not in ok_src]
    cov_lines = []
    for rel in target_files:
        fp = project / rel
        if not fp.exists():
            continue
        exec_l = exec_lines_of_source(fp)
        hit_l = set(data["hits"].get(rel, []))
        missing = sorted(exec_l - hit_l)
        real_missing = [n for n in missing if n not in accepted.get(rel, set())]
        cov_lines.append(f"  - {rel}：命中 {len(exec_l) - len(missing)}/{len(exec_l)} 行，未命中 {missing if missing else '无'}")
        if real_missing:
            errors.append(f"LAND-COV-001 {rel} 有 {len(real_missing)} 行未执行且未写明不可行理由，行号 {real_missing}")

    lines.append(f"源码行覆盖（范围基线内、未排除的 {len(target_files)} 个文件，AST 语句行口径）：")
    lines.extend(cov_lines)
    if errors:
        lines.extend(errors)
        lines.append(f"结果：落成对账不通过（{len(errors)} 处），退出码 1。")
        return 1, "\n".join(lines)
    lines.append("结果：落成对账通过（映射齐、每处方法有断言、全量通过、源码行覆盖达标或有理由），退出码 0。")
    return 0, "\n".join(lines)


def render_all_markdown(root: Path) -> None:
    spec = load_spec(root)
    head = "<!-- 由脚本从同名 .json 源渲染，勿手改 -->\n\n"
    s = spec["model"]["strategy_summary"]
    model_md = [head + "# 测试模型规格说明\n\n## 测试策略摘要\n\n",
                f"- 技术：{'、'.join(s['techniques'])}\n- 风险等级：{s['risk_level']}\n"
                f"- 完成准则：覆盖率固定要求 100%（不随项目测试计划变）\n",
                "\n## 测试模型\n\n"]
    for tm in spec["model"]["models"]:
        model_md.append(f"### {tm['id']} {tm['name']}\n\n- 方法：{tm['technique']}\n- 说明：{tm['description']}\n\n")
    (root / "Test Model Specification.md").write_text("".join(model_md), encoding="utf-8")

    c = spec["case"]
    case_md = [head + "# 测试用例规格说明\n\n## 测试覆盖项清单\n\n| 编号 | 描述 | 方法 | 级别 | 不可行 | 不可行原因 |\n|---|---|---|---|---|---|\n"]
    for ci in c["coverage_items"]:
        case_md.append(
            f"| {ci['id']} | {ci['description']} | {ci['technique']} | {ci['level']} | "
            f"{'是' if ci['infeasible'] else '否'} | {ci.get('infeasible_reason', '') or '—'} |\n"
        )
    case_md.append("\n## 测试用例\n\n| 编号 | 目标 | 输入 | 预期结果 | 判据落在哪一层 | 追溯覆盖项 |\n|---|---|---|---|---|---|\n")
    for tc in c["test_cases"]:
        case_md.append(f"| {tc['id']} | {tc['title']} | {tc['input']} | {'；'.join(tc['expected'])} | {tc['criteria_layer']} | {'、'.join(tc['tcov_refs'])} |\n")
    case_md.append("\n## 覆盖项 ↔ 用例对应表\n\n| 覆盖项编号 | 覆盖它的用例编号 | 状态 |\n|---|---|---|\n")
    for r in c["coverage_map"]:
        case_md.append(f"| {r['tcov']} | {('、'.join(r['tc_refs'])) if r['tc_refs'] else '（空）'} | {r.get('status', 'covered')} |\n")
    case_md.append("\n## 覆盖率自检\n\n| 技术 | 覆盖项编号 | T | N | 覆盖率 | 完成准则要求 |\n|---|---|---|---|---|---|\n")
    for r in c.get("coverage_check", []):
        case_md.append(f"| {r['technique']} | {r['tcov_ids']} | {r['T']} | {r['N']} | {r['ratio_text']} | {r['required']} |\n")
    (root / "Test Case Specification.md").write_text("".join(case_md), encoding="utf-8")

    p = spec["proc"]
    proc_md = [head + "# 测试规程规格说明\n\n| 编号 | 名称 | 有序测试用例 | test_files（执行落点） | 批次 |\n|---|---|---|---|---|\n"]
    for tp in p["procedures"]:
        proc_md.append(f"| {tp['id']} | {tp['name']} | {' → '.join(tp['tc_refs'])} | {'、'.join(tp.get('test_files', []))} | {tp['batch']} |\n")
    (root / "Test Procedure Specification.md").write_text("".join(proc_md), encoding="utf-8")

    data_md = head + "# 测试数据需求\n\n" + "\n".join(f"- {d['id']}：{d['description']}" for d in spec["data"]["data_items"]) + "\n"
    env_md = head + "# 测试环境需求\n\n" + "\n".join(f"- {e['id']}：{e['description']}" for e in spec["env"]["env_items"]) + "\n"
    dec_md = [head + "# 决策依据\n\n## 用户决策（模型按用户输入记录）\n"]
    for dec in spec["dec"]["user_decisions"]:
        dec_md.append(f"- {dec['id']}：{dec['decision']}（来源：{dec['source']}）")
    dec_md.append("\n## 模型决策（只增不改，订正用新条目加 supersedes 字段指向旧条）\n")
    for dec in spec["dec"]["model_decisions"]:
        sup = f"，订正 {dec['supersedes']}" if dec.get("supersedes") else ""
        dec_md.append(f"- {dec['id']}：{dec['decision']}（备选：{'；'.join(dec['alternatives'])}；理由：{dec['reason']}{sup}）")
    (root / "Test Data Requirements.md").write_text(data_md, encoding="utf-8")
    (root / "Test Environment Requirements.md").write_text(env_md, encoding="utf-8")
    (root / "Decision Basis.md").write_text("\n".join(dec_md) + "\n", encoding="utf-8")


def scope_init(root: Path, project: Path, mode: str = "dir-all", scope_start: str | None = None,
               source_dir: str = "src", test_dir: str = "tests", basis_extra: list[str] | None = None) -> dict:
    dir_all = sorted(
        str(p.relative_to(project)).replace("\\", "/")
        for p in (project / source_dir).rglob("*.py") if p.name != "__init__.py"
    )
    changed_git: list[str] = []
    if scope_start:
        proc = subprocess.run(
            ["git", "-C", str(project), "diff", "--name-only", f"{scope_start}..HEAD", "--", source_dir],
            capture_output=True, text=True, check=True,
        )
        changed_git = sorted({ln.strip() for ln in proc.stdout.splitlines() if ln.strip().endswith(".py")})
    basis = sorted(set(basis_extra or []))
    by_mode = {"dir-all": dir_all, "git-range": changed_git, "basis": basis}
    tests = sorted(str(p.relative_to(project)).replace("\\", "/") for p in (project / test_dir).glob("test_*.py"))
    base = {
        "version": 1,
        "source_mode": mode,
        "scope_start_commit": scope_start,
        "source_files": by_mode[mode],
        "source_files_by_mode": by_mode,
        "test_files": tests,
    }
    write_json(root / "scope-baseline.json", base)
    return base


if __name__ == "__main__":
    args = sys.argv[1:]
    if not args:
        print("用法：proto.py check <产出目录> [--base <BASE>] [--rules]（退出码 2）")
        sys.exit(2)
    if args[0] != "check":
        print(f"未知子命令：{args[0]}（只支持 check）（退出码 2）")
        sys.exit(2)
    want_rules = "--rules" in args
    base_arg = None
    rest: list[str] = []
    i = 1
    while i < len(args):
        if args[i] == "--rules":
            i += 1
        elif args[i] == "--base":
            if i + 1 >= len(args):
                print("参数错误：--base 缺值（退出码 2）")
                sys.exit(2)
            base_arg = args[i + 1]
            i += 2
        else:
            rest.append(args[i])
            i += 1
    if want_rules:
        print(rules_text())
        sys.exit(0)
    root = Path(rest[0]) if rest else Path(".")
    code, msg = check_docs(root, base_arg)
    print(msg)
    sys.exit(code)
