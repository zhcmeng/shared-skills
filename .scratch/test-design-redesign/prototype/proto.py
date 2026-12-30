"""新原型逻辑模块（throwaway，只回答票 02 的字段契约与无 .md 下的读写问题）。

形态：六个 JSON 源（旧六个英文名换 .json），不产 .md 视图。
所有检查直接读 JSON；审查包与 DEC 旧条比对直接读 git 提交里的 JSON（git show），不依赖工作区。
"""
import json
import re
import subprocess
import sys
from pathlib import Path

FILES = {
    "model": "Test Model Specification.json",
    "case": "Test Case Specification.json",
    "proc": "Test Procedure Specification.json",
    "data": "Test Data Requirements.json",
    "env": "Test Environment Requirements.json",
    "dec": "Decision Basis.json",
}

LAYERS = ("落在输出上", "要读执行过程")
EXECUTORS = ("脚本", "控制器", "子代理")
EXECUTOR_LAYER = {
    "脚本": ("落在输出上",),
    "控制器": ("要读执行过程",),
    "子代理": ("要读执行过程",),
}
CHANGE_SCOPES = ("只读", "会写")
DEC_SOURCES = ("技能定的", "从测试项推的", "用户给的")
USER_SRC = "用户给的"
MAP_STATUS = ("covered", "infeasible", "uncovered")
NAME_RE = re.compile(r"^[a-z][a-z0-9_]*$")
CASE_DIR_TEMPLATE = "tp{procedure:02d}-{position:02d}-TC-{case}-{name}"

DEC_COLS = ("step", "decision", "alternatives", "rationale", "source")
DEC_LABELS = {
    "step": "在哪一步",
    "decision": "决定",
    "alternatives": "考虑过的其他做法",
    "rationale": "依据",
    "source": "依据的来源",
}


class InputError(Exception):
    pass


def _num(id_str):
    m = re.search(r"(\d+)$", id_str)
    return int(m.group(1)) if m else 0


def _load_one(path: Path):
    if not path.is_file():
        raise InputError("缺 JSON 源文件：%s" % path.name)
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (json.JSONDecodeError, UnicodeDecodeError) as exc:
        raise InputError("JSON 解析失败：%s（%s）" % (path.name, exc))
    if not isinstance(data, dict):
        raise InputError("顶层必须是 JSON 对象：%s" % path.name)
    return data


def load_docs(root: Path):
    return {k: _load_one(root / fn) for k, fn in FILES.items()}


def _repo_top(d: Path):
    p = subprocess.run(
        ["git", "-C", str(d), "rev-parse", "--show-toplevel"],
        capture_output=True, text=True, encoding="utf-8", errors="replace",
    )
    return Path(p.stdout.strip()) if p.returncode == 0 else None


def _rel_to_repo(root: Path, filename: str):
    top = _repo_top(root)
    if top is None:
        return None, None
    rel = (root.resolve() / filename).relative_to(top.resolve()).as_posix()
    return top, rel


def _check_rev(root: Path, rev: str):
    top = _repo_top(root)
    if top is None:
        raise InputError("目录不在 git 仓库里，不能使用 --base：%s" % root)
    p = subprocess.run(
        ["git", "-C", str(top), "rev-parse", "--verify", "--quiet", "%s^{commit}" % rev],
        capture_output=True, text=True, encoding="utf-8", errors="replace",
    )
    if p.returncode != 0:
        raise InputError("基线提交不存在：%s" % rev)
    return top


def load_at_rev(root: Path, rev: str):
    top = _repo_top(root)
    if top is None:
        return None
    out = {}
    for k, fn in FILES.items():
        rel = (root.resolve() / fn).relative_to(top.resolve()).as_posix()
        p = subprocess.run(
            ["git", "-C", str(top), "show", "%s:%s" % (rev, rel)],
            capture_output=True, text=True, encoding="utf-8", errors="replace",
        )
        out[k] = json.loads(p.stdout) if p.returncode == 0 and p.stdout.strip() else None
    return out


# ---------------------------------------------------------------- 条目枚举

def entries_of(doc_key, data):
    if data is None:
        return []
    if doc_key == "model":
        return data.get("models", [])
    if doc_key == "case":
        return data.get("coverage_items", []) + data.get("cases", [])
    if doc_key == "proc":
        return data.get("procedures", [])
    if doc_key == "data":
        return data.get("data_items", [])
    if doc_key == "env":
        return data.get("environment_items", [])
    if doc_key == "dec":
        return data.get("user_decisions", []) + data.get("model_decisions", [])
    return []


def all_entries(docs):
    out = {}
    for k in FILES:
        for item in entries_of(k, docs.get(k)):
            if isinstance(item, dict) and "id" in item:
                out[item["id"]] = (k, item)
    return out


def refs_of_entry(eid, item):
    fields = ("tm_refs", "data_refs", "env_refs", "pre_tc_refs", "tp_refs", "ordered_tc_refs", "tc_refs")
    out = []
    for f in fields:
        val = item.get(f)
        if isinstance(val, list):
            out.extend(x for x in val if isinstance(x, str))
    return out


# ---------------------------------------------------------------- 覆盖率

def cov_summary(docs):
    cov_items = docs["case"].get("coverage_items", [])
    rows = docs["case"].get("coverage_map", [])
    row_by_tcov = {}
    for r in rows:
        row_by_tcov.setdefault(r.get("tcov"), r)
    groups = {}
    for c in cov_items:
        key = (c.get("technique", ""), c.get("variant", ""))
        g = groups.setdefault(key, {"raw": 0, "k": 0, "t": 0, "n": 0, "missing": []})
        g["raw"] += 1
        r = row_by_tcov.get(c["id"], {})
        reason = (c.get("infeasible_reason") or "").strip()
        if r.get("status") == "infeasible" or reason:
            g["k"] += 1
        else:
            g["t"] += 1
            if r.get("status") == "covered" and r.get("tc_refs"):
                g["n"] += 1
            else:
                g["missing"].append(c["id"])
    lines, unmet = [], []
    for (tech, variant), g in groups.items():
        label = "%s（%s）" % (tech, variant) if variant else tech
        t, n = g["t"], g["n"]
        c = round(100.0 * n / t, 1) if t else 100.0
        c_str = ("%g" % c)
        ok = n == t
        lines.append(
            "- %s：T=%d（覆盖项 %d，不可行剔除 %d），N=%d，C=%s%%（要求 100%%）→ %s"
            % (label, t, g["raw"], g["k"], n, c_str, "达标" if ok else "未达标")
        )
        if not ok:
            unmet.append((label, t, n, c_str, g["missing"]))
    return lines, unmet


# ---------------------------------------------------------------- 机械检查

def _need_text(obj, field, label, problems, code="STRUCT-MISSING"):
    v = obj.get(field)
    if not isinstance(v, str) or not v.strip():
        problems.append((code, "%s 缺非空文本字段 %s" % (label, field)))


def _check_names_in_text(text, pattern, ref_list, ref_field, label, problems):
    found = set(re.findall(pattern, text or ""))
    refs = set(ref_list or [])
    for miss in sorted(found - refs, key=_num):
        problems.append((
            "REF-BODY",
            "%s 正文写了 %s，但 %s 里没写（正文编号必须写进引用字段）" % (label, miss, ref_field),
        ))


def check_docs(root: Path, base=None):
    try:
        docs = load_docs(root)
    except InputError as e:
        return 2, "输入错误：%s\n退出码：2" % e

    if base is not None:
        try:
            _check_rev(root, base)
        except InputError as e:
            return 2, "输入错误：%s\n退出码：2" % e

    problems = []

    def err(code, msg):
        problems.append((code, msg))

    # 1. 必备字段与取值
    for m in docs["model"].get("models", []):
        label = m.get("id", "(无 id)")
        if not re.fullmatch(r"TM-\d+", label):
            err("ID-FORMAT", "模型 id 格式不对：%s" % label)
        if not NAME_RE.match(m.get("english_name", "")):
            err("STRUCT-NAME", "%s 的 english_name 不合形制（小写字母起头、只含小写字母/数字/下划线）：%r" % (label, m.get("english_name")))
        _need_text(m, "goal", label, problems)
        _need_text(m, "model_body", label, problems)
        st = m.get("strategy")
        if not isinstance(st, dict) or not st.get("techniques"):
            err("STRUCT-MISSING", "%s 的 strategy.techniques 必须非空" % label)

    for t in docs["case"].get("coverage_items", []):
        label = t.get("id", "(无 id)")
        if not re.fullmatch(r"TCOV-\d+", label):
            err("ID-FORMAT", "覆盖项 id 格式不对：%s" % label)
        if not NAME_RE.match(t.get("english_name", "")):
            err("STRUCT-NAME", "%s 的 english_name 不合形制：%r" % (label, t.get("english_name")))
        _need_text(t, "description", label, problems)
        _need_text(t, "technique", label, problems)
        if not t.get("tm_refs"):
            err("STRUCT-MISSING", "%s 的 tm_refs 不能为空（可追溯性）" % label)
        if not isinstance(t.get("infeasible_reason", ""), str):
            err("INFEAS-TYPE", "%s 的 infeasible_reason 必须是字符串（空串表示可行）" % label)

    for c in docs["case"].get("cases", []):
        label = c.get("id", "(无 id)")
        if not re.fullmatch(r"TC-\d+", label):
            err("ID-FORMAT", "用例 id 格式不对：%s" % label)
        if not NAME_RE.match(c.get("english_name", "")):
            err("STRUCT-NAME", "%s 的 english_name 不合形制：%r" % (label, c.get("english_name")))
        for f in ("goal", "input", "expected"):
            _need_text(c, f, label, problems)
        if c.get("assertion_layer") not in LAYERS:
            err("STRUCT-LAYER", "%s 的 assertion_layer 取值不对：%r（只认 %s）" % (label, c.get("assertion_layer"), "/".join(LAYERS)))

    for p in docs["proc"].get("procedures", []):
        label = p.get("id", "(无 id)")
        if not re.fullmatch(r"TP-\d+", label):
            err("ID-FORMAT", "规程 id 格式不对：%s" % label)
        if not NAME_RE.match(p.get("english_name", "")):
            err("STRUCT-NAME", "%s 的 english_name 不合形制：%r" % (label, p.get("english_name")))
        for f in ("goal", "startup", "relation", "stop_condition"):
            _need_text(p, f, label, problems)
        if not p.get("ordered_tc_refs"):
            err("STRUCT-MISSING", "%s 的 ordered_tc_refs 不能为空" % label)
        if p.get("executor") not in EXECUTORS:
            err("STRUCT-EXEC", "%s 的 executor 取值不对：%r" % (label, p.get("executor")))
        if p.get("change_scope") not in CHANGE_SCOPES:
            err("STRUCT-SCOPE", "%s 的 change_scope 取值不对：%r" % (label, p.get("change_scope")))

    for d in docs["data"].get("data_items", []):
        label = d.get("id", "(无 id)")
        if not re.fullmatch(r"DATA-\d+", label):
            err("ID-FORMAT", "数据项 id 格式不对：%s" % label)
        for f in ("english_name", "description", "reset_requirement"):
            _need_text(d, f, label, problems)

    for e in docs["env"].get("environment_items", []):
        label = e.get("id", "(无 id)")
        if not re.fullmatch(r"ENV-\d+", label):
            err("ID-FORMAT", "环境项 id 格式不对：%s" % label)
        for f in ("english_name", "item_name", "description"):
            _need_text(e, f, label, problems)

    ud = docs["dec"].get("user_decisions", [])
    md = docs["dec"].get("model_decisions", [])
    for d in ud + md:
        label = d.get("id", "(无 id)")
        if not re.fullmatch(r"DEC-\d+", label):
            err("ID-FORMAT", "DEC id 格式不对：%s" % label)
        if not re.fullmatch(r"第 [0-6] 步", d.get("step", "")):
            err("STRUCT-DEC-STEP", "%s 的 step 须为「第 0 步」～「第 6 步」：%r" % (label, d.get("step")))
        for f in ("decision", "alternatives", "rationale"):
            _need_text(d, f, label, problems)
        if d.get("source") not in DEC_SOURCES:
            err("DEC-SOURCE", "%s 的 source 不在三值内：%r" % (label, d.get("source")))
    for d in ud:
        if d.get("source") != USER_SRC:
            err("DEC-BLOCK", "%s 在 user_decisions 块但 source 不是「用户给的」" % d.get("id"))
    for d in md:
        if d.get("source") == USER_SRC:
            err("DEC-BLOCK", "%s 在 model_decisions 块但 source 是「用户给的」" % d.get("id"))

    # 2. 编号重复与 DEC 连号
    ent = all_entries(docs)
    seen = {}
    for k in FILES:
        for it in entries_of(k, docs.get(k)):
            seen.setdefault(it.get("id"), []).append(k)
    for id_str, where in sorted(seen.items()):
        if id_str and len(where) > 1:
            err("ID-DUP", "编号重复定义：%s（出现在 %s）" % (id_str, "、".join(where)))

    dec_nums = sorted(_num(d.get("id", "")) for d in ud + md)
    if dec_nums != list(range(1, len(dec_nums) + 1)):
        err("DEC-GAP", "DEC 编号不是从 1 起连号：现有 %s" % dec_nums)

    # 3. 引用闭合、对应表与不可行结构
    tm_ids = {m["id"] for m in docs["model"].get("models", [])}
    cov_ids = {t["id"] for t in docs["case"].get("coverage_items", [])}
    tc_ids = {c["id"] for c in docs["case"].get("cases", [])}
    tp_ids = {p["id"] for p in docs["proc"].get("procedures", [])}
    data_ids = {d["id"] for d in docs["data"].get("data_items", [])}
    env_ids = {e["id"] for e in docs["env"].get("environment_items", [])}

    cov_by_id = {t["id"]: t for t in docs["case"].get("coverage_items", [])}
    tc_by_id = {c["id"]: c for c in docs["case"].get("cases", [])}

    def chk_refs(refs, defined, label):
        for r in refs or []:
            if r not in defined:
                err("REF-DANGLING", "%s 引用了不存在的编号 %s" % (label, r))

    for m in docs["model"].get("models", []):
        chk_refs(m.get("tm_refs", []), tm_ids, m.get("id", "?"))
    for tr in docs["model"].get("model_trace", []):
        _need_text(tr, "basis", "model_trace 行", problems)
        if not tr.get("tm_refs"):
            err("STRUCT-MISSING", "model_trace 行 %r 的 tm_refs 不能为空" % tr.get("basis"))
        chk_refs(tr.get("tm_refs", []), tm_ids, "model_trace(%s)" % tr.get("basis"))

    rows = docs["case"].get("coverage_map", [])
    row_by_tcov = {}
    used_tc = set()
    for r in rows:
        tid = r.get("tcov")
        if tid not in cov_ids:
            err("COV-MAP-DANGLING", "对应表列了不存在的覆盖项 %s" % tid)
            continue
        if tid in row_by_tcov:
            err("COV-MAP-DUP", "对应表里覆盖项 %s 出现多行" % tid)
        row_by_tcov[tid] = r
        st = r.get("status")
        if st not in MAP_STATUS:
            err("INFEAS-STATUS", "%s 的 status 取值不对：%r（只认 %s）" % (tid, st, "/".join(MAP_STATUS)))
        refs = r.get("tc_refs") or []
        for t in refs:
            if t not in tc_ids:
                err("REF-DANGLING", "%s 的 tc_refs 引用了不存在的 %s" % (tid, t))
            used_tc.add(t)
        reason = (cov_by_id.get(tid, {}).get("infeasible_reason") or "").strip()
        if st == "infeasible" and refs:
            err("INFEAS-TC", "%s status 是 infeasible 但 tc_refs 写了用例：%s" % (tid, refs))
        if st == "infeasible" and not reason:
            err("INFEAS-REASON", "%s 标为不可行，但覆盖项的 infeasible_reason 为空" % tid)
        if st != "infeasible" and reason:
            err("INFEAS-MISMATCH", "%s 的 infeasible_reason 非空，但对应表 status 是 %s" % (tid, st))
        if st == "covered" and not refs:
            err("COV-EMPTY-REFS", "%s status 是 covered 但 tc_refs 为空" % tid)

    for cid in sorted(cov_ids - set(row_by_tcov), key=_num):
        err("COV-MAP-MISSING", "覆盖项 %s 没进对应表" % cid)
    for tc in sorted(tc_ids - used_tc, key=_num):
        err("COV-ORPHAN-TC", "孤儿用例 %s：没有被任何覆盖项的 tc_refs 引用" % tc)

    for c in docs["case"].get("cases", []):
        label = c["id"]
        chk_refs(c.get("data_refs"), data_ids, label)
        chk_refs(c.get("env_refs"), env_ids, label)
        chk_refs(c.get("pre_tc_refs"), tc_ids, label)
        if label in (c.get("pre_tc_refs") or []):
            err("REF-SELF", "%s 的前置条件引用了它自己" % label)
        _check_names_in_text(c.get("preconditions", "") + "\n" + c.get("input", ""),
                             r"DATA-\d+", c.get("data_refs"), "data_refs", label, problems)
        _check_names_in_text(c.get("preconditions", ""), r"ENV-\d+", c.get("env_refs"), "env_refs", label, problems)
        _check_names_in_text(c.get("preconditions", ""), r"TC-\d+", c.get("pre_tc_refs"), "pre_tc_refs", label, problems)

    ordered_in_tp = set()
    for p in docs["proc"].get("procedures", []):
        label = p["id"]
        chk_refs(p.get("env_refs"), env_ids, label)
        chk_refs(p.get("data_refs"), data_ids, label)
        chk_refs(p.get("tp_refs"), tp_ids, label)
        refs = p.get("ordered_tc_refs") or []
        for t in refs:
            if t in refs[:refs.index(t)]:
                err("REF-TP-DUP", "%s 的 ordered_tc_refs 重复列了 %s" % (label, t))
        chk_refs(refs, tc_ids, label)
        _check_names_in_text(p.get("startup", ""), r"DATA-\d+", p.get("data_refs"), "data_refs", label, problems)
        _check_names_in_text(p.get("startup", ""), r"ENV-\d+", p.get("env_refs"), "env_refs", label, problems)
        _check_names_in_text(p.get("relation", "") + "\n" + p.get("stop_condition", ""),
                             r"TP-\d+", p.get("tp_refs"), "tp_refs", label, problems)
        allowed = EXECUTOR_LAYER.get(p.get("executor"), ())
        for t in refs:
            ordered_in_tp.add(t)
            layer = tc_by_id.get(t, {}).get("assertion_layer")
            if layer and layer not in allowed:
                err("REF-EXEC-LAYER", "%s（执行器 %s）排了 %s，但它的判据层是「%s」" % (label, p.get("executor"), t, layer))

    for t in sorted(tc_ids - ordered_in_tp, key=_num):
        err("REF-TP-MISSING", "用例 %s 没有排进任何一条规程的 ordered_tc_refs" % t)

    batch_seen = set()
    for b in docs["proc"].get("batches", []):
        t = b.get("tp_ref")
        if t not in tp_ids:
            err("REF-DANGLING", "batches 引用了不存在的规程 %s" % t)
        if t in batch_seen:
            err("BATCH-DUP", "规程 %s 在 batches 里出现多行" % t)
        batch_seen.add(t)
        _need_text(b, "target", "batches(%s)" % t, problems)

    for t in cov_by_id.values():
        _check_names_in_text(t.get("trace_note", ""), r"TM-\d+", t.get("tm_refs"), "tm_refs", t["id"], problems)

    # 4. 覆盖率判定（固定 100%，判 N == T）
    cov_lines, unmet = cov_summary(docs)
    for label, t, n, c_str, missing in unmet:
        err("COV-NOT-MET", "%s：N/T=%d/%d（%s%%），要求 100%%，未覆盖：%s" % (label, n, t, c_str, "、".join(missing)))

    # 5. DEC 只增不改（走 git 版本链）
    dec_note = None
    if base is not None:
        old = load_at_rev(root, base)
        if old is None or old.get("dec") is None:
            dec_note = "DEC 旧条比对：跳过（BASE %s 里没有 %s，或目录不在 git 仓库）；DEC 结构/连号检查照常" % (base[:8], FILES["dec"])
        else:
            old_md = {d["id"]: d for d in old["dec"].get("model_decisions", [])}
            cur_md = {d["id"]: d for d in md}
            for did in sorted(old_md, key=_num):
                if did not in cur_md:
                    err("DEC-DEL", "旧模型决策 %s 被删（只增不改）" % did)
                    continue
                changed = [DEC_LABELS[k] for k in DEC_COLS if str(old_md[did].get(k, "")).strip() != str(cur_md[did].get(k, "")).strip()]
                if changed:
                    err("DEC-MOD", "旧模型决策 %s 被改：%s（改口径应新增订正条目）" % (did, "、".join(changed)))
            dec_note = "DEC 旧条比对：BASE=%s，比对 %d 条旧模型决策（user_decisions 不查，新增放行）" % (base[:8], len(old_md))

    lines = []
    lines.append("检查目录：%s（六个 JSON 源，无 .md 视图）" % root)
    if problems:
        lines.append("结果：有 %d 项不符合" % len(problems))
        for code, msg in problems:
            lines.append("- [%s] %s" % (code, msg))
    else:
        lines.append("结果：通过（0 项不符合）")
    lines.append("")
    lines.append("覆盖率（脚本算，完成准则固定 100%，判 N == T；T 已扣不可行项）：")
    lines.extend(cov_lines)
    if dec_note:
        lines.append("")
        lines.append(dec_note)
    code = 1 if problems else 0
    return code, "\n".join(lines)


def rules_text():
    return "\n".join([
        "机械检查规则（原型 proto.py，check 单入口；退出码 0 通过 / 1 有不符合项 / 2 输入或参数错）",
        "",
        "文件与顶层：产出目录直接读六个 .json 源文件（旧六个英文名换后缀），不要求任何 .md。",
        "  model：models[]（id, english_name, goal, risk_level, strategy{techniques,note}, model_body, 可选 tm_refs），model_trace[]（basis, tm_refs, note）",
        "  case：coverage_items[]（id, english_name, description, risk_level, technique, variant, tm_refs, trace_note, infeasible_reason），",
        "        cases[]（id, english_name, goal, risk_level, preconditions, input, expected, assertion_layer, data_refs, env_refs, pre_tc_refs），",
        "        common_preconditions，coverage_map[]（tcov, status, tc_refs）",
        "  proc：procedures[]（id, english_name, goal, risk_level, executor, change_scope, startup, ordered_tc_refs, relation, stop_condition, env_refs, data_refs, tp_refs），batches[]（batch, tp_ref, target, note）",
        "  data：data_items[]（id, english_name, description, reset_requirement, body_text）",
        "  env：environment_items[]（id, english_name, item_name, description）",
        "  dec：user_decisions[]、model_decisions[]（id, step, decision, alternatives, rationale, source）",
        "",
        "STRUCT-*：必备字段非空；english_name 匹配 ^[a-z][a-z0-9_]*$；assertion_layer ∈ {落在输出上, 要读执行过程}；",
        "  executor ∈ {脚本, 控制器, 子代理}；change_scope ∈ {只读, 会写}；DEC step 匹配 ^第 [0-6] 步$。",
        "ID-*：id 前缀与编号格式（TM-/TCOV-/TC-/TP-/DATA-/ENV-/DEC-）；任何编号不得重复定义。非 DEC 编号不回收空号（不查连号）。",
        "DEC-GAP：DEC 编号两块合起来必须从 1 起连号。",
        "DEC-BLOCK / DEC-SOURCE：user_decisions 只放 source=用户给的；model_decisions 不放用户给的；source ∈ {技能定的, 从测试项推的, 用户给的}。",
        "DEC-DEL / DEC-MOD（--base）：git show <base>:<Decision Basis.json> 的 model_decisions 旧条一个不能少；step/decision/alternatives/rationale/source 五栏去首尾空白后逐字相等；新增编号与 user_decisions 改动放行；BASE 无该文件或不在 git 仓库则跳过并说明。",
        "REF-DANGLING：tm_refs / data_refs / env_refs / pre_tc_refs / tp_refs / ordered_tc_refs / tc_refs 里的编号必须在盘上已定义。",
        "REF-BODY：正文出现的编号必须写进对应引用字段——用例 preconditions/input 里的 DATA-、preconditions 里的 ENV- 与 TC-，规程 startup 里的 DATA-/ENV-、relation/stop_condition 里的 TP-，覆盖项 trace_note 里的 TM-。",
        "REF-EXEC-LAYER：规程 executor 为脚本时其 ordered_tc_refs 的用例 assertion_layer 须为「落在输出上」；控制器/子代理须为「要读执行过程」。",
        "REF-TP-MISSING / REF-TP-DUP / REF-SELF：每条 TC 至少排进一条 TP 的 ordered_tc_refs；同一 TP 内不重复；前置条件不能引自己。",
        "INFEAS-*（不可行结构）：coverage_map.status ∈ {covered, infeasible, uncovered}；infeasible 必须 tc_refs 空且覆盖项 infeasible_reason 非空；infeasible_reason 非空则 status 必须是 infeasible；covered 必须 tc_refs 非空。",
        "COV-*：每个 TCOV 进对应表且不重复；对应表不列未定义 TCOV；每个 TC 至少被一条覆盖项的 tc_refs 引用（非孤儿）。",
        "覆盖率：按覆盖项 technique + variant 分组，T = 组内覆盖项数 − 不可行项数，N = 组内 status=covered 且 tc_refs 非空的条数，判 N == T（完成准则固定 100%，C 只作显示）。不可行理由是否成立不在机械检查里。",
        "BATCH-*：batches 的 tp_ref 已定义、同一 TP 只出现一次、target 非空；用例目录名由脚本按 " + CASE_DIR_TEMPLATE + " 派生，不进 JSON。",
        "不在机械检查内（留语义判据）：不可行理由是否成立、剔除是否补记 DEC、预期与依据/源码是否一致等（判据措辞归后续票）。",
        "未含在本原型：范围对账（源码/测试全集）的口径归票 04，本原型 check 未接 scope-baseline。",
    ])


# ---------------------------------------------------------------- 编号与派生

def issue_next(root: Path, prefix, count=1):
    docs = load_docs(root)
    nums = []
    for k in FILES:
        for it in entries_of(k, docs.get(k)):
            if str(it.get("id", "")).startswith(prefix):
                nums.append(_num(it["id"]))
    top = max(nums) if nums else 0
    return ["%s%d" % (prefix, top + i) for i in range(1, count + 1)]


def derive_case_names(docs):
    procs = sorted(docs["proc"].get("procedures", []), key=lambda p: _num(p["id"]))
    names = {}
    errors = []
    for p in procs:
        tp_num = _num(p["id"])
        refs = p.get("ordered_tc_refs") or []
        got = []
        if not refs:
            errors.append("%s 的 ordered_tc_refs 为空" % p["id"])
        tcs = {c["id"]: c for c in docs["case"].get("cases", [])}
        for pos, tref in enumerate(refs, 1):
            tc = tcs.get(tref)
            if tc is None:
                errors.append("%s 引用的 %s 未定义" % (p["id"], tref))
                continue
            name = tc.get("english_name") or ""
            if not name:
                errors.append("%s 的 english_name 为空（%s）" % (tref, p["id"]))
                continue
            drawn = CASE_DIR_TEMPLATE.format(
                procedure=tp_num, position=pos, case=_num(tref), name=name
            )
            got.append(drawn)
        names[p["id"]] = got
    return names, errors


# ---------------------------------------------------------------- 审查包（git 版本链）

def _git(repo: Path, args):
    p = subprocess.run(
        ["git", "-C", str(repo)] + args,
        capture_output=True, text=True, encoding="utf-8", errors="replace",
    )
    return p.returncode, p.stdout


def _map_rows(data):
    if not data:
        return {}
    return {r["tcov"]: r for r in data.get("coverage_map", [])}


def build_packet(root: Path, base: str, head: str, mode="incremental", criteria_text=""):
    _check_rev(root, base)
    _check_rev(root, head)
    top, rel_dir = _rel_to_repo(root, "")
    rel_paths = ["%s/%s" % (rel_dir, fn) if rel_dir else fn for fn in FILES.values()]
    rc, log_txt = _git(top, ["log", "--oneline", "%s..%s" % (base, head)])
    _, stat_txt = _git(top, ["diff", "--stat", "%s..%s" % (base, head), "--"] + rel_paths)
    _, diff_txt = _git(top, ["diff", "-U10", "%s..%s" % (base, head), "--"] + rel_paths)
    _, head_sha = _git(top, ["rev-parse", head])

    old = load_at_rev(root, base) or {k: None for k in FILES}
    new = load_at_rev(root, head)
    if new is None or any(v is None for v in new.values()):
        raise InputError("head 提交 %s 里没有完整的六个 JSON 源" % head)

    old_ent = {k: v for k, (_, v) in all_entries(old).items()}
    new_ent = {k: v for k, (_, v) in all_entries(new).items()}
    ent_doc = {eid: dk for eid, (dk, _) in all_entries(new).items()}
    ent_doc.update({eid: dk for eid, (dk, _) in all_entries(old).items()})

    changed_blocks = []
    block_specs = [
        ("model", "model_trace", "依据→模型对应表"),
        ("case", "common_preconditions", "公共前置条件"),
        ("case", "coverage_map", "覆盖项↔用例对应表"),
        ("proc", "batches", "批次/落点配置"),
    ]
    for dk, key, label in block_specs:
        if (old.get(dk) or {}).get(key, None) != (new.get(dk) or {}).get(key, None):
            changed_blocks.append((dk, key, label))

    added, changed, removed = [], [], []
    linked_cov = []  # 对应表行变化连带纳入（候选补法演示）
    sk = lambda s: (s.split("-")[0], _num(s))
    if mode == "full" or all(old.get(k) is None for k in FILES):
        added = sorted(new_ent.keys(), key=sk)
    else:
        for eid in sorted(set(old_ent) | set(new_ent), key=sk):
            if eid not in old_ent:
                added.append(eid)
            elif eid not in new_ent:
                removed.append(eid)
            elif old_ent[eid] != new_ent[eid]:
                changed.append(eid)

        old_rows, new_rows = _map_rows(old["case"]), _map_rows(new["case"])
        for tcov in sorted(set(old_rows) | set(new_rows), key=sk):
            if old_rows.get(tcov) != new_rows.get(tcov):
                linked_cov.append(tcov)
                for tref in (new_rows.get(tcov, {}).get("tc_refs") or old_rows.get(tcov, {}).get("tc_refs") or []):
                    if tref in new_ent and tref not in linked_cov:
                        linked_cov.append(tref)

    in_scope = set(added) | set(changed)
    linked_cov = [x for x in linked_cov if x not in in_scope]
    ref_old = []
    for eid in list(in_scope):
        for r in refs_of_entry(eid, new_ent[eid]):
            if r in new_ent and r not in in_scope and r not in ref_old:
                ref_old.append(r)
    ref_old.sort(key=sk)
    linked_cov = [x for x in linked_cov if x not in ref_old]

    cov_lines, _ = cov_summary(new)

    if mode == "incremental" and not (added or changed or removed or linked_cov or changed_blocks):
        return "", True, {
            "empty": True,
            "interval": "%s..%s" % (base[:8], head[:8]),
        }

    kind = "全量审查（按 HEAD 全部条目）" if mode == "full" or all(old.get(k) is None for k in FILES) else "增量复查"

    def fmt_entry(eid):
        obj = new_ent.get(eid)
        return "### %s\n```json\n%s\n```" % (eid, json.dumps(obj, ensure_ascii=False, indent=2)) if obj else "### %s（已删除，仅给编号）" % eid

    lines = [
        "# 审查包（%s）" % kind,
        "",
        "- 版本区间：`%s..%s`（HEAD = `%s`）" % (base, head, head_sha.strip()),
        "- 内容来源：条目全文、对应表行与覆盖率全部取自 `git show %s:...`（提交里的六个 JSON 源），不读工作区文件" % head[:8],
        "- 判据：已内嵌在本包第 7 节，子代理不用另找判据文件" ,
        "",
        "## 1. 区间提交（git log --oneline）",
        "```text",
        log_txt.strip() or "（区间内无新提交）",
        "```",
        "",
        "## 2. 变更统计（git diff --stat，六份 JSON）",
        "```text",
        stat_txt.strip() or "（六份 JSON 无行级差异）",
        "```",
        "",
        "## 3. 送审范围（条目清单与纳入原因）",
        "- 本次新增条目（%d）：%s" % (len(added), "、".join(added) or "无"),
        "- 本次改动条目（%d）：%s" % (len(changed), "、".join(changed) or "无"),
        "- 本次删除条目（%d，只给编号）：%s" % (len(removed), "、".join(removed) or "无"),
        "- 变更条目直接引用的未改条目（向下引用一层，%d）：%s" % (len(ref_old), "、".join(ref_old) or "无"),
        "- 对应表行变化连带纳入（候选补法演示，%d）：%s" % (len(linked_cov), "、".join(linked_cov) or "无"),
        "- 非条目块变更（%d）：%s" % (len(changed_blocks), "、".join(lbl for _, _, lbl in changed_blocks) or "无"),
    ]
    if kind.startswith("全量"):
        lines.append("- 全量模式：上述「新增条目」列即 HEAD 全部条目（%d 条）。" % len(added))

    scope_ids = added + changed if mode != "full" and not all(old.get(k) is None for k in FILES) else added
    lines += ["", "## 4. 范围内条目全文（取自 HEAD 提交）", ""]
    for eid in scope_ids:
        lines.append(fmt_entry(eid))
        lines.append("")
    extra = ref_old + linked_cov
    lines += ["## 5. 关联旧条目与对应表行全文（供对照，不作为本轮必改对象）", ""]
    for eid in extra:
        lines.append(fmt_entry(eid))
        lines.append("")
    if changed_blocks:
        lines.append("非条目块当前值（取自 HEAD 提交）：")
        for dk, key, label in changed_blocks:
            val = (new.get(dk) or {}).get(key)
            lines.append("### %s\n```json\n%s\n```" % (label, json.dumps(val, ensure_ascii=False, indent=2)))
    else:
        lines.append("非条目块无变更。")

    lines += [
        "",
        "## 6. 脚本算好的覆盖率（判 N == T，子代理不重算）",
    ] + cov_lines + [
        "",
        "## 7. 判据全文（内嵌）",
        "",
        criteria_text.strip(),
        "",
        "## 8. 区间 git diff（-U10，六份 JSON）",
        "```diff",
        diff_txt.rstrip() or "（无）",
        "```",
        "",
    ]
    text = "\n".join(lines)
    stats = {
        "empty": False,
        "kind": kind,
        "interval": "%s..%s" % (base[:8], head[:8]),
        "added": len(added),
        "changed": len(changed),
        "removed": len(removed),
        "ref_old": len(ref_old),
        "linked_cov": len(linked_cov),
        "chars": len(text),
        "lines": len(text.splitlines()),
    }
    return text, False, stats


# ---------------------------------------------------------------- 落成对账（skill-upper 读 JSON 版）

ID_RE = re.compile(r"(?<![A-Za-z])(?:TCOV|DATA|ENV|DEC|TM|TC|TP)-\d+(?![0-9])")


DECL_LINE = re.compile(r"^\s*(?:[-#]\s*)?design_ids?:\s*(.+)$", re.M)


def landing_reconcile(design_dir: Path, artifacts_dir: Path, spec_path: Path, mode="declared"):
    try:
        docs = load_docs(design_dir)
    except InputError as e:
        return 2, "输入错误：%s" % e
    if not artifacts_dir.is_dir() or not spec_path.is_file():
        return 2, "输入错误：成品目录或 Implementation Specification.md 不存在"

    defined = set(all_entries(docs).keys())
    infeasible = {
        r["tcov"] for r in docs["case"].get("coverage_map", []) if r.get("status") == "infeasible"
    }
    skip_names = set(FILES.values()) | {"numbering.json", "numbering.project.json"}

    blob_parts = []
    declared_texts = []
    for p in sorted(artifacts_dir.rglob("*")):
        if p.is_file() and p.name not in skip_names and p.suffix in (".yaml", ".yml", ".py", ".json", ".txt"):
            t = p.read_text(encoding="utf-8")
            blob_parts.append(t)
            for m in DECL_LINE.finditer(t):
                declared_texts.append(m.group(1))
    blob = "\n".join(blob_parts)
    declared_blob = "\n".join(declared_texts)
    spec_text = spec_path.read_text(encoding="utf-8")

    problems = []
    forward_series = ("TM-", "TCOV-", "TC-", "TP-", "DATA-", "ENV-")
    must_ids = sorted(
        [d for d in defined if d.startswith(forward_series) and d not in infeasible],
        key=lambda x: (x.split("-")[0], _num(x)),
    )
    target = declared_blob if mode == "declared" else blob
    for pid in must_ids:
        if not re.search(r"(?<![A-Za-z])" + re.escape(pid) + r"(?![0-9])", target):
            label = "成品落点声明（design_id 行）里找不到编号" if mode == "declared" else "成品全文里找不到编号"
            problems.append("[LAND-FORWARD] %s %s" % (label, pid))

    reverse_pool = set(ID_RE.findall(target)) if mode == "declared" else set(ID_RE.findall(blob))
    for bid in sorted(reverse_pool, key=lambda x: (x.split("-")[0], _num(x))):
        if bid not in defined:
            problems.append("[LAND-BACKWARD] 成品出现了未定义的编号 %s" % bid)

    anchor_ids = sorted(set(ID_RE.findall(spec_text)), key=lambda x: (x.split("-")[0], _num(x)))
    for aid in anchor_ids:
        if aid not in defined:
            problems.append("[LAND-ANCHOR] Implementation Specification.md 引用了六份里没有的编号 %s" % aid)

    mode_desc = ("declared：只认成品里的 design_id:/design_ids: 落点声明行（目录名、注释正文里的偶然编号不算数）"
                 if mode == "declared" else
                 "grep：全文正则找编号（旧 reconcile 式做法，目录名里的 TC-3 也算命中）")
    out = [
        "落成对账（skill-upper 改读 JSON 源版），模式：" + mode_desc,
        "- 定义编号全集（六个 JSON 源）：%d 个；其中不可行 TCOV（不要求在成品出现）：%s"
        % (len(defined), "、".join(sorted(infeasible, key=_num)) or "无"),
        "- 正向核对（成品须包含，不可行 TCOV 豁免）：%d 个编号" % len(must_ids),
        "- 反向核对（须已定义）：核对到 %d 个编号" % len(reverse_pool),
        "- 引锚核对（Implementation Specification.md 引用的编号须已定义）：%d 个编号" % len(anchor_ids),
        "- 已排除读取的派生文件：%s（防 reconcile 拿源文件喂饱正则）" % "、".join(sorted(FILES.values())),
    ]
    if problems:
        out.append("结果：有 %d 项不符合" % len(problems))
        out.extend("- " + p for p in problems)
        return 1, "\n".join(out)
    out.append("结果：通过（0 项不符合）")
    return 0, "\n".join(out)


# ---------------------------------------------------------------- CLI

def main(argv=None):
    sys.stdout.reconfigure(encoding="utf-8")
    argv = list(sys.argv[1:] if argv is None else argv)
    if not argv:
        print("用法见代码 docstring")
        return 2
    sub = argv[0]
    try:
        if sub == "check":
            d = Path(argv[1])
            base = None
            if "--base" in argv:
                base = argv[argv.index("--base") + 1]
            code, text = check_docs(d, base)
            print(text)
            return code
        if sub == "rules":
            print(rules_text())
            return 0
        if sub == "issue":
            prefix = argv[2]
            count = int(argv[argv.index("--count") + 1]) if "--count" in argv else 1
            print("、".join(issue_next(Path(argv[1]), prefix, count)))
            return 0
        if sub == "names":
            docs = load_docs(Path(argv[1]))
            names, errors = derive_case_names(docs)
            for tp, items in names.items():
                print("%s：%s" % (tp, "、".join(items)))
            if errors:
                for e in errors:
                    print("派生失败：%s" % e)
                return 1
            return 0
        if sub == "packet":
            repo = Path(argv[argv.index("--repo") + 1])
            base = argv[argv.index("--base") + 1]
            head = argv[argv.index("--head") + 1]
            mode = argv[argv.index("--mode") + 1] if "--mode" in argv else "incremental"
            out = Path(argv[argv.index("--out") + 1]) if "--out" in argv else None
            criteria = Path(argv[argv.index("--criteria") + 1]).read_text(encoding="utf-8") if "--criteria" in argv else ""
            text, empty, stats = build_packet(repo, base, head, mode, criteria)
            if empty:
                print("空变更：区间 %s 内没有条目或对应表变更，不派子代理" % stats["interval"])
                return 10
            if out:
                out.write_text(text, encoding="utf-8")
            print("审查包已生成（%s）" % stats["kind"])
            print("区间：%s" % stats["interval"])
            print("条目统计：新增 %d，改动 %d，删除 %d，直接引用旧条目 %d，对应表连带 %d"
                  % (stats["added"], stats["changed"], stats["removed"], stats["ref_old"], stats["linked_cov"]))
            print("包规模：%d 行 / %d 字符" % (stats["lines"], stats["chars"]))
            if out:
                print("包文件：%s" % out.as_posix())
            return 0
        if sub == "reconcile":
            design = Path(argv[1])
            artifacts = Path(argv[argv.index("--artifacts") + 1])
            spec = Path(argv[argv.index("--spec") + 1])
            mode = argv[argv.index("--mode") + 1] if "--mode" in argv else "declared"
            code, text = landing_reconcile(design, artifacts, spec, mode)
            print(text)
            return code
    except InputError as e:
        print("输入错误：%s" % e)
        return 2
    except (IndexError, ValueError) as e:
        print("参数错误：%s" % e)
        return 2
    print("不认识的子命令：%s" % sub)
    return 2


if __name__ == "__main__":
    sys.exit(main())
