# -*- coding: utf-8 -*-
"""原型脚本：JSON 源测评方案的范围对账、机械检查、覆盖率计算、审查包打包、已审快照与落成对账。

只供原型演示使用，放在 .tmp 下，不改任何插件文件。
"""
from __future__ import annotations

import ast
import hashlib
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


def read_json(p: Path):
    return json.loads(p.read_text(encoding="utf-8"))


def write_json(p: Path, obj):
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(obj, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def load_spec(root: Path) -> dict:
    return {k: read_json(root / fname) for k, fname in SPEC_FILES.items()}


def save_spec_part(root: Path, key: str, obj) -> None:
    write_json(root / SPEC_FILES[key], obj)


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


def entry_hash(obj) -> str:
    blob = json.dumps(obj, ensure_ascii=False, sort_keys=True, separators=(",", ":"))
    return hashlib.sha256(blob.encode("utf-8")).hexdigest()[:16]


def current_hashes(spec: dict) -> dict:
    return {eid: entry_hash(e["obj"]) for eid, e in collect_entries(spec).items()}


def read_snapshot(root: Path):
    p = root / "review-snapshot.json"
    if not p.exists():
        return None
    return read_json(p)["hashes"]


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


def scope_check(root: Path) -> tuple[int, str]:
    spec = load_spec(root)
    base = read_json(root / "scope-baseline.json")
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
    write_json(root / "scope-report.json", report)
    lines = [
        f"源码全集口径：{base.get('source_mode', 'dir-all')}；源码全集 {report['baseline_source_files']} 个（已关联 {report['covered_source_files']} 个），"
        f"测试文件全集 {report['baseline_test_files']} 个（已落入规程 {report['covered_test_files']} 个）。"
    ]
    if errors:
        lines.extend(errors)
        lines.append(f"结果：不通过（{len(errors)} 处），回第 3–5 步补覆盖项、补规程落点或写明排除理由后再进第 6 步。")
        return 1, "\n".join(lines)
    lines.append("结果：通过（退出码 0）。")
    return 0, "\n".join(lines)


def check_docs(root: Path) -> tuple[int, str]:
    spec = load_spec(root)
    entries = collect_entries(spec)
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

    lines = [f"check：检查条目 {len(entries) - 1} 个（含策略摘要共 {len(entries)} 个对象）。"]
    if errors:
        lines.extend(errors)
        lines.append(f"结果：不通过（{len(errors)} 处），退出码 1。")
        return 1, "\n".join(lines)
    lines.append("结果：机械检查零错（退出码 0）。")
    return 0, "\n".join(lines)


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
    req_map = strategy.get("completion_criteria", {})
    map_by_tcov = {row["tcov"]: row for row in spec["case"]["coverage_map"]}
    out = []
    for t in techniques:
        items = [ci for ci in spec["case"]["coverage_items"] if ci["technique"] == t]
        denom = [ci["id"] for ci in items if not ci.get("infeasible")]
        T = len(denom)
        covered = [i for i in denom if map_by_tcov.get(i, {}).get("tc_refs")]
        N = len(covered)
        gaps = [i for i in denom if not map_by_tcov.get(i, {}).get("tc_refs")]
        if T == 0:
            raise ValueError(f"技术 {t} 的分母 T 为 0，无法计算覆盖率")
        ratio = round(float(Fraction(N * 100, T)), 1)
        c_str = str(int(ratio)) if float(ratio).is_integer() else f"{ratio:.1f}"
        req = req_map.get(t, 100)
        met = Fraction(N * 100, T) >= Fraction(str(req))
        req_str = f"{req:g}%" if isinstance(req, (int, float)) else str(req)
        out.append({
            "technique": t,
            "tcov_ids": fmt_ids(denom),
            "T": T,
            "N": N,
            "ratio": f"{c_str}%",
            "required": req_str,
            "met": met,
            "gaps": gaps,
            "result_line": f"{t}｜{fmt_ids(denom)}｜{T}｜{N}｜{c_str}%",
        })
    return out


def coverage_run(root: Path, write: bool) -> tuple[int, str]:
    spec = load_spec(root)
    try:
        rows = compute_coverage(spec)
    except ValueError as e:
        return 2, f"输入错误：{e}（退出码 2）"
    lines = [f"{r['result_line']}｜要求 {r['required']}｜{'达标' if r['met'] else '未达标'}" for r in rows]
    bad = [r for r in rows if not r["met"]]
    if bad:
        for r in bad:
            lines.append(f"未达标缺口（{r['technique']}，要求 {r['required']}）：{('、'.join(r['gaps']))}，回第 4 步补用例或按不可行处理并记 DEC。")
        if write:
            lines.append("覆盖率表未写入（保持空表），补完缺口后重跑。")
        lines.append("结果：覆盖率未全部达标（退出码 1）。")
        return 1, "\n".join(lines)
    if write:
        spec["case"]["coverage_check"] = [
            {
                "technique": r["technique"],
                "tcov_ids": r["tcov_ids"],
                "T": r["T"],
                "N": r["N"],
                "ratio_text": f"{r['N']}÷{r['T']}＝{r['ratio']}",
                "required": r["required"],
            }
            for r in rows
        ]
        save_spec_part(root, "case", spec["case"])
        lines.append("已把结果写入 Test Case Specification.json 的 coverage_check（主流程不手算）。")
    lines.append("结果：覆盖率全部达标（退出码 0）。")
    return 0, "\n".join(lines)


PACKET_NOTES = [
    "- criteria_layer 取值只有两种：`落在输出上`（判产物/回复内容）与 `要读执行过程`（判执行过程动作）。",
    "- 覆盖项 infeasible=true 表示已判不可行并须在描述里写明原因，对应表该行 status 写 infeasible 且 tc_refs 为空。",
    "- 覆盖率数值已由脚本独立算好并写入 coverage_check，本次复查不重算覆盖率。",
]


def render_entry_block(eid: str, e: dict) -> str:
    title = KIND_NAMES[e["prefix"]]
    body = json.dumps(e["obj"], ensure_ascii=False, indent=2)
    return f"### {eid}（{title}）\n\n```json\n{body}\n```\n"


def packet_run(root: Path, rules_text: str, out_path: Path) -> tuple[int, dict, str]:
    spec = load_spec(root)
    entries = collect_entries(spec)
    cur = current_hashes(spec)
    old = read_snapshot(root)
    first = old is None

    if first:
        mode = "首轮全量"
        changed_ids = [eid for eid in entries if eid != STRATEGY_KEY]
        deleted_ids: list[str] = []
        strategy_changed = True
    else:
        mode = "增量"
        changed_ids = [eid for eid in entries if eid != STRATEGY_KEY and old.get(eid) != cur[eid]]
        deleted_ids = [eid for eid in old if eid not in cur]
        strategy_changed = old.get(STRATEGY_KEY) != cur[STRATEGY_KEY]

    if not first and not changed_ids and not deleted_ids and not strategy_changed:
        out_path.write_text("# 独立复查审查包\n\n本次相对已审快照无未审变更条目（空变更）。主流程不派子代理。\n", encoding="utf-8")
        info = {"mode": mode, "empty": True, "changed": [], "ref_old": [], "deleted": [], "lines": 0, "chars": 0}
        return 0, info, "审查包结果：相对已审快照无未审变更（变更 0 条、删除 0 条、策略摘要未变）→ 不派子代理。"

    changed_set = set(changed_ids)
    ref_ids = sorted(
        {r for cid in changed_ids for r in entries[cid]["refs"] if r in entries and r not in changed_set and REF_RE.match(r)},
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
        "## 1. 范围说明",
        f"- 模式：{mode}",
        f"- 变更条目数：{len(changed_ids)}；删除条目数：{len(deleted_ids)}；直接引用旧条目数：{len(ref_ids)}；策略摘要变更：{'是' if strategy_changed else '否'}",
        f"- 变更条目编号：{('、'.join(changed_ids)) if changed_ids else '（无）'}",
        f"- 直接引用旧条目编号：{('、'.join(ref_ids)) if ref_ids else '（无）'}",
        f"- 删除条目编号：{('、'.join(sorted(deleted_ids, key=ref_key))) if deleted_ids else '（无）'}",
        "- 审查范围边界：只审第 3 节变更条目与第 4 节直接引用旧条目（新旧矛盾顺带发现直接冲突才报）；判据第 5 条依据核对需要查源码时，只查这些条目对应的行为，不自行扩大到整篇方案或其他模块；覆盖率已由脚本计算（见第 5 节），不重算。",
        "",
        "## 2. 审查判据（内嵌全文，临时材料）",
        rules_text.strip(),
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
    lines.extend([
        "",
        "已算覆盖率（脚本结果）：",
        "",
    ])
    for r in compute_coverage(spec):
        lines.append(f"- {r['result_line']}｜要求 {r['required']}｜{'达标' if r['met'] else '未达标'}")

    lines.extend(["", "## 6. 测试策略摘要（全局区段）", "", "```json",
                  json.dumps(spec["model"]["strategy_summary"], ensure_ascii=False, indent=2), "```", "",
                  "## 7. 模板取值要点（替代整读模板文件）", ""])
    lines.extend(PACKET_NOTES)
    text = "\n".join(lines) + "\n"
    out_path.write_text(text, encoding="utf-8")
    write_json(root / "packet-hashes.json", cur)
    info = {
        "mode": mode, "empty": False, "changed": changed_ids, "ref_old": ref_ids, "deleted": sorted(deleted_ids, key=ref_key),
        "lines": len(text.splitlines()), "chars": len(text),
    }
    msg = (f"已生成审查包：模式 {mode}，变更 {len(changed_ids)} 条、引用旧条目 {len(ref_ids)} 条、删除 {len(deleted_ids)} 条，"
           f"包共 {info['lines']} 行 / {info['chars']} 字符；已写 packet-hashes.json（送审版快照，收到有效返回后再确认）。")
    return 0, info, msg


def snapshot_apply(root: Path) -> tuple[int, str]:
    hp = root / "packet-hashes.json"
    if not hp.exists():
        return 2, "缺 packet-hashes.json：尚未生成待确认审查包（退出码 2）。"
    pack = read_json(hp)
    cur = current_hashes(load_spec(root))
    if pack != cur:
        diff = sorted({k for k in set(pack) | set(cur) if pack.get(k) != cur.get(k)})
        return 1, (f"快照未更新：审查包生成后文档又改过（涉及 {('、'.join(diff[:8]))}{' 等' if len(diff) > 8 else ''}）。"
                   f"这些改动还没送审，请先重跑 packet 并送审，不能把它们直接记成已审。")
    write_json(root / "review-snapshot.json", {"version": 1, "hashes": cur})
    return 0, f"已审快照已更新为送审版：{len(cur)} 个哈希项（含策略摘要）。"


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
                f"- 技术：{'、'.join(s['techniques'])}\n- 风险等级：{s['risk_level']}\n- 完成准则：{s.get('completion_criteria', {})}（未列按 100%）\n",
                "\n## 测试模型\n\n"]
    for tm in spec["model"]["models"]:
        model_md.append(f"### {tm['id']} {tm['name']}\n\n- 方法：{tm['technique']}\n- 说明：{tm['description']}\n\n")
    (root / "Test Model Specification.md").write_text("".join(model_md), encoding="utf-8")

    c = spec["case"]
    case_md = [head + "# 测试用例规格说明\n\n## 测试覆盖项清单\n\n| 编号 | 描述 | 方法 | 级别 | 不可行 |\n|---|---|---|---|---|\n"]
    for ci in c["coverage_items"]:
        case_md.append(f"| {ci['id']} | {ci['description']} | {ci['technique']} | {ci['level']} | {'是' if ci['infeasible'] else '否'} |\n")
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
    dec_md = [head + "# 决策依据\n\n## 用户决策（模型按用户输入记录，不由用户手改）\n"]
    for dec in spec["dec"]["user_decisions"]:
        dec_md.append(f"- {dec['id']}：{dec['decision']}（来源：{dec['source']}）")
    dec_md.append("\n## 模型决策（只增不改，推翻用新条目加 supersedes 字段）\n")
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
    root = Path(sys.argv[2]) if len(sys.argv) > 2 else Path(".")
    cmd = sys.argv[1]
    if cmd == "check":
        code, msg = check_docs(root)
        print(msg)
        sys.exit(code)
    if cmd == "scope-check":
        code, msg = scope_check(root)
        print(msg)
        sys.exit(code)
    if cmd == "coverage":
        code, msg = coverage_run(root, "--write" in sys.argv[3:])
        print(msg)
        sys.exit(code)
    if cmd == "snapshot-apply":
        code, msg = snapshot_apply(root)
        print(msg)
        sys.exit(code)
