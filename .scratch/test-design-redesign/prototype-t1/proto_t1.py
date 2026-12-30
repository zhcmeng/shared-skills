"""T1 对比原型逻辑（throwaway）：方案 2（通用元素数组）、方案 3（按技术结构化 + 外部引用）、方案 4（两全混合分支）。

三个变体除「模型本体字段与模型内部机械校验」外，其余结构、检查与 git 版本链规则完全一致，
保证对比差异只来自 T1。所有检查直接读六个 JSON 源，无 .md 视图。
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
MODEL_FORMS = ("状态转移", "判定表", "分类树", "外部引用")
V4_FORMS = MODEL_FORMS + ("自定义",)
FORM_TECH = {"状态转移": "状态转移测试", "判定表": "判定表测试", "分类树": "分类树方法"}
VARIANT_NAMES = {
    "v2": "方案 2（通用 elements 数组）",
    "v3": "方案 3（按技术 model_form 结构 + 外部引用）",
    "v4": "方案 4（两全混合：技术结构 + 外部引用 + 自定义兜底）",
}
NAME_RE = re.compile(r"^[a-z][a-z0-9_]*$")

DEC_COLS = ("step", "decision", "alternatives", "rationale", "source")
DEC_LABELS = {
    "step": "在哪一步", "decision": "决定", "alternatives": "考虑过的其他做法",
    "rationale": "依据", "source": "依据的来源",
}


class InputError(Exception):
    pass


def _num(id_str):
    m = re.search(r"(\d+)$", str(id_str))
    return int(m.group(1)) if m else 0


def _sk(s):
    return (str(s).split("-")[0], _num(s))


def load_docs(root: Path):
    docs = {}
    for k, fn in FILES.items():
        p = root / fn
        if not p.is_file():
            raise InputError("缺 JSON 源文件：%s" % fn)
        try:
            v = json.loads(p.read_text(encoding="utf-8"))
        except (json.JSONDecodeError, UnicodeDecodeError) as exc:
            raise InputError("JSON 解析失败：%s（%s）" % (fn, exc))
        if not isinstance(v, dict):
            raise InputError("顶层必须是 JSON 对象：%s" % fn)
        docs[k] = v
    return docs


def _repo_top(d: Path):
    p = subprocess.run(["git", "-C", str(d), "rev-parse", "--show-toplevel"],
                       capture_output=True, text=True, encoding="utf-8", errors="replace")
    return Path(p.stdout.strip()) if p.returncode == 0 else None


def _check_rev(root: Path, rev: str):
    top = _repo_top(root)
    if top is None:
        raise InputError("目录不在 git 仓库里，不能使用 --base：%s" % root)
    p = subprocess.run(["git", "-C", str(top), "rev-parse", "--verify", "--quiet", "%s^{commit}" % rev],
                       capture_output=True, text=True, encoding="utf-8", errors="replace")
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
        p = subprocess.run(["git", "-C", str(top), "show", "%s:%s" % (rev, rel)],
                           capture_output=True, text=True, encoding="utf-8", errors="replace")
        out[k] = json.loads(p.stdout) if p.returncode == 0 and p.stdout.strip() else None
    return out


# ------------------------------------------------------------ 模型元素抽取

def tree_leaves(node, acc):
    if not isinstance(node, dict):
        return
    kids = node.get("children") or []
    if not kids:
        if "id" in node:
            acc.append(node)
        return
    for ch in kids:
        tree_leaves(ch, acc)


def is_free_elements(m, variant):
    """该模型是否走通用 elements[{id, detail}] 自由元素分支（v2 全部；v4 的 model_form=自定义）。"""
    return variant == "v2" or (variant == "v4" and m.get("model_form") == "自定义")


def model_elements(m, variant):
    """返回 {元素id: 元素对象}。两变体共用这一层做编号对账与导出对账。"""
    if is_free_elements(m, variant):
        return {e["id"]: e for e in m.get("elements", []) if isinstance(e, dict) and "id" in e}
    form = m.get("model_form")
    if form == "状态转移":
        return {t["id"]: t for t in m.get("transitions", []) if isinstance(t, dict) and "id" in t}
    if form == "判定表":
        return {r["id"]: r for r in m.get("rules", []) if isinstance(r, dict) and "id" in r}
    if form == "分类树":
        acc = []
        tree_leaves(m.get("tree") or {}, acc)
        return {x["id"]: x for x in acc}
    if form == "外部引用":
        return {e["id"]: e for e in m.get("elements_index", []) if isinstance(e, dict) and "id" in e}
    return {}


# ------------------------------------------------------------ 方案 3 独有：模型内部机械校验

def internal_model_errors(root: Path, m):
    out = []
    mid = m.get("id", "?")
    form = m.get("model_form")
    if form not in MODEL_FORMS:
        out.append(("MODEL-FORM", "%s 的 model_form 取值不对：%r" % (mid, form)))
        return out
    if m.get("source_kind") == "reference" and form != "外部引用":
        out.append(("MODEL-FORM", "%s source_kind 是 reference，model_form 应是「外部引用」" % mid))
    if m.get("source_kind") == "modeled" and form == "外部引用":
        out.append(("MODEL-FORM", "%s source_kind 是 modeled，model_form 不能是「外部引用」" % mid))

    if form == "状态转移":
        states = m.get("states") or []
        if not states or len(states) != len(set(states)):
            out.append(("MODEL-STATES", "%s 的 states 为空或有重复状态名：%s" % (mid, states)))
        sset = set(states)
        seen_te = set()
        for t in m.get("transitions", []):
            tid = t.get("id", "?")
            for f in ("from", "to"):
                if t.get(f) not in sset:
                    out.append(("MODEL-STATE-REF", "%s 转换 %s 的 %s 值「%s」不在 states 状态集合里" % (mid, tid, f, t.get(f))))
            if not str(t.get("event", "")).strip() or not str(t.get("action", "")).strip():
                out.append(("MODEL-TRANS-FIELD", "%s 转换 %s 的 event 或 action 为空" % (mid, tid)))
            key = (t.get("from"), t.get("event"), t.get("guard", ""))
            if key in seen_te:
                out.append(("MODEL-TRANS-DUP", "%s 转换 %s 的（from, event, guard）与前面的转换重复：%s" % (mid, tid, list(key))))
            seen_te.add(key)

    elif form == "判定表":
        conds = m.get("condition_stubs") or []
        acts = m.get("action_stubs") or []
        if not conds or not acts:
            out.append(("MODEL-COND", "%s 的 condition_stubs 或 action_stubs 为空" % mid))
        cids = [c.get("id") for c in conds]
        aids = [a.get("id") for a in acts]
        if len(cids) != len(set(cids)) or len(aids) != len(set(aids)):
            out.append(("MODEL-COND", "%s 的条件桩 id 或动作桩 id 有重复" % mid))
        domains = {}
        for c in conds:
            vals = c.get("values") or []
            if not vals:
                out.append(("MODEL-COND", "%s 条件桩 %s 的 values 为空" % (mid, c.get("id"))))
            domains[c.get("id")] = set(vals) | {"-"}
        seen_combo = {}
        for r in m.get("rules", []):
            rid = r.get("id", "?")
            rc = r.get("conditions") or {}
            ra = r.get("actions") or {}
            if set(rc.keys()) != set(cids):
                out.append(("MODEL-RULE-KEYS", "%s 规则 %s 的 conditions 键与条件桩不一致（多或缺）" % (mid, rid)))
            for cid, val in rc.items():
                if cid in domains and val not in domains[cid]:
                    out.append(("MODEL-COND-VAL", "%s 规则 %s 条件 %s 取值「%s」不在取值域 %s（含合并符 -）内"
                                % (mid, rid, cid, val, sorted(domains[cid]))))
            if set(ra.keys()) != set(aids):
                out.append(("MODEL-RULE-KEYS", "%s 规则 %s 的 actions 键与动作桩不一致（多或缺）" % (mid, rid)))
            allowed_a = ("Y", "N", "-") if r.get("is_infeasible_rule") else ("Y", "N")
            for aid, val in ra.items():
                if val not in allowed_a:
                    out.append(("MODEL-ACT-VAL", "%s 规则 %s 动作 %s 取值「%s」不合法（普通规则只能 Y/N；不可行规则可用 - 表示无动作）"
                                % (mid, rid, aid, val)))
            combo = tuple((cid, rc.get(cid)) for cid in sorted(rc.keys()))
            if combo in seen_combo:
                out.append(("MODEL-RULE-DUP", "%s 规则 %s 与规则 %s 的条件组合完全重复" % (mid, rid, seen_combo[combo])))
            else:
                seen_combo[combo] = rid
            if not str(r.get("infeasible_reason", "")).strip() and r.get("is_infeasible_rule"):
                out.append(("MODEL-INFEAS-REASON", "%s 规则 %s 标了 is_infeasible_rule 但 infeasible_reason 为空" % (mid, rid)))
        # 模板规定：不可行规则写明原因——原型以「该规则对应的覆盖项 status=infeasible 或规则自带原因」之外，
        # 另用显式字段 is_infeasible_rule 标不可行规则并强制原因非空（见上面检查）。

    elif form == "分类树":
        root_node = m.get("tree") or {}
        all_nodes = []
        def walk(n):
            if not isinstance(n, dict):
                return
            all_nodes.append(n)
            for ch in n.get("children") or []:
                walk(ch)
        walk(root_node)
        if not all_nodes:
            out.append(("MODEL-TREE-EMPTY", "%s 的 tree 为空" % mid))
            return out
        ids = [n.get("id") for n in all_nodes]
        if len(ids) != len(set(ids)) or any(not i for i in ids):
            out.append(("MODEL-TREE-ID", "%s 分类树里节点 id 为空或有重复" % mid))
        for n in all_nodes:
            if not str(n.get("label", "")).strip():
                out.append(("MODEL-TREE-ID", "%s 节点 %s 的 label 为空" % (mid, n.get("id"))))
            kids = n.get("children") or []
            labels = [k.get("label") for k in kids]
            if len(labels) != len(set(labels)):
                out.append(("MODEL-TREE-DUP", "%s 分类节点 %s 下出现了同名类别/子分类 label：%s" % (mid, n.get("id"), labels)))

    return out


# ------------------------------------------------------------ 覆盖率

def cov_summary(docs):
    cov_items = docs["case"].get("coverage_items", [])
    row_by_tcov = {}
    for r in docs["case"].get("coverage_map", []):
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
        c_str = "%g" % c
        ok = n == t
        lines.append("- %s：T=%d（覆盖项 %d，不可行剔除 %d），N=%d，C=%s%%（要求 100%%）→ %s"
                     % (label, t, g["raw"], g["k"], n, c_str, "达标" if ok else "未达标"))
        if not ok:
            unmet.append((label, t, n, c_str, g["missing"]))
    return lines, unmet


# ------------------------------------------------------------ 条目

def entries_of(doc_key, data):
    if data is None:
        return []
    return {
        "model": lambda: data.get("models", []),
        "case": lambda: data.get("coverage_items", []) + data.get("cases", []),
        "proc": lambda: data.get("procedures", []),
        "data": lambda: data.get("data_items", []),
        "env": lambda: data.get("environment_items", []),
        "dec": lambda: data.get("user_decisions", []) + data.get("model_decisions", []),
    }[doc_key]()


def all_entries(docs):
    out = {}
    for k in FILES:
        for item in entries_of(k, docs.get(k)):
            if isinstance(item, dict) and "id" in item:
                out[item["id"]] = (k, item)
    return out


def refs_of_entry(eid, item):
    out = []
    for f in ("tm_refs", "data_refs", "env_refs", "pre_tc_refs", "tp_refs", "ordered_tc_refs", "tc_refs"):
        val = item.get(f)
        if isinstance(val, list):
            out.extend(x for x in val if isinstance(x, str))
    for tr in item.get("trace_refs", []) or []:
        out.extend(tr.get("element_ids") or [])
        if tr.get("tm_ref"):
            out.append(tr["tm_ref"])
    return out


# ------------------------------------------------------------ check 主入口

def check_docs(root: Path, variant: str, base=None):
    try:
        docs = load_docs(root)
    except InputError as e:
        return 2, "输入错误：%s" % e
    if base is not None:
        try:
            _check_rev(root, base)
        except InputError as e:
            return 2, "输入错误：%s" % e

    problems = []
    custom_models = []

    def err(code, msg):
        problems.append((code, msg))

    def _need_text(obj, field, label):
        v = obj.get(field)
        if not isinstance(v, str) or not v.strip():
            err("STRUCT-MISSING", "%s 缺非空文本字段 %s" % (label, field))

    # 模型公共检查
    tm_ids = {m["id"] for m in docs["model"].get("models", [])}
    for m in docs["model"].get("models", []):
        label = m.get("id", "(无 id)")
        if not re.fullmatch(r"TM-\d+", label):
            err("ID-FORMAT", "模型 id 格式不对：%s" % label)
        if not NAME_RE.match(m.get("english_name", "")):
            err("STRUCT-NAME", "%s 的 english_name 不合形制" % label)
        _need_text(m, "goal", label)
        st = m.get("strategy")
        if not isinstance(st, dict) or not st.get("techniques"):
            err("STRUCT-MISSING", "%s 的 strategy.techniques 必须非空" % label)
        if m.get("source_kind") not in ("modeled", "reference"):
            err("MODEL-KIND", "%s 的 source_kind 须为 modeled 或 reference" % label)
        # 两变体都查 source_ref 存在性（引用型模型才必填）
        if m.get("source_kind") == "reference":
            _need_text(m, "source_ref", label)
            sr = m.get("source_ref") or ""
            if sr and not (root / sr).is_file():
                err("MODEL-REF-MISSING", "%s 的 source_ref 指向的文件不存在：%s（相对产出目录）" % (label, sr))

        # 模型本体按变体分路
        free_branch = is_free_elements(m, variant)
        if variant in ("v2", "v4") and not isinstance(m.get("notes", ""), str):
            err("STRUCT-MISSING", "%s 的 notes 须为字符串（可缺省或空串）" % label)
        if free_branch:
            els = m.get("elements")
            if not isinstance(els, list):
                err("STRUCT-MISSING", "%s 缺 elements 数组" % label)
            elif m.get("source_kind") == "modeled" and not els and not (m.get("notes") or "").strip():
                err("STRUCT-MISSING", "%s 的 elements 与 notes 同时为空" % label)
            for e in els or []:
                if isinstance(e, dict):
                    _need_text(e, "detail", "%s 元素 %s" % (label, e.get("id", "?")))
            if variant == "v4":
                if m.get("source_kind") != "modeled":
                    err("MODEL-FORM", "%s model_form=自定义 时 source_kind 应为 modeled；引用外部文件请用「外部引用」分支" % label)
                if not str(m.get("custom_form_reason", "")).strip():
                    err("MODEL-CUSTOM-REASON", "%s 使用 model_form=自定义 但没写非空 custom_form_reason（说明为什么标准技术结构与外部引用放不下）" % label)
                else:
                    custom_models.append("%s（%s）：%s" % (label, m.get("english_name", ""), m["custom_form_reason"].strip()))
        else:
            for code, msg in internal_model_errors(root, m):
                err(code, msg)
            if m.get("source_kind") == "reference":
                for e in m.get("elements_index", []) or []:
                    if isinstance(e, dict):
                        _need_text(e, "label", "%s 索引 %s" % (label, e.get("id", "?")))
            if variant == "v4" and m.get("model_form") in FORM_TECH:
                need_tech = FORM_TECH[m["model_form"]]
                techs = (m.get("strategy") or {}).get("techniques") or []
                if need_tech not in techs:
                    err("MODEL-TECH-MATCH", "%s model_form=%s 要求 strategy.techniques 含「%s」，实际为 %s"
                        % (label, m["model_form"], need_tech, techs))

        # 元素编号唯一
        el_map = model_elements(m, variant)
        raw_list = (m.get("elements", []) if free_branch else
                    m.get("transitions", []) if m.get("model_form") == "状态转移" else
                    m.get("rules", []) if m.get("model_form") == "判定表" else
                    m.get("elements_index", []) if m.get("model_form") == "外部引用" else
                    list(el_map.values()))
        seen_e = set()
        for it in raw_list:
            if not isinstance(it, dict):
                continue
            eid = it.get("id")
            if eid in seen_e:
                err("MODEL-EID-DUP", "%s 内元素编号重复：%s" % (label, eid))
            seen_e.add(eid)

    for tr in docs["model"].get("model_trace", []):
        _need_text(tr, "basis", "model_trace 行")
        if not tr.get("tm_refs"):
            err("STRUCT-MISSING", "model_trace 行 %r 的 tm_refs 不能为空" % tr.get("basis"))
        for r in tr.get("tm_refs", []):
            if r not in tm_ids:
                err("REF-DANGLING", "model_trace 引用了不存在的模型 %s" % r)

    # 覆盖项、用例、规程、数据、环境、DEC
    cov_items = docs["case"].get("coverage_items", [])
    cases = docs["case"].get("cases", [])
    cov_ids = {c["id"] for c in cov_items}
    tc_ids = {c["id"] for c in cases}
    cov_by_id = {c["id"]: c for c in cov_items}
    tc_by_id = {c["id"]: c for c in cases}
    data_ids = {d["id"] for d in docs["data"].get("data_items", [])}
    env_ids = {e["id"] for e in docs["env"].get("environment_items", [])}
    tp_ids = {p["id"] for p in docs["proc"].get("procedures", [])}

    used_elements = set()
    for c in cov_items:
        label = c["id"]
        _need_text(c, "description", label)
        _need_text(c, "technique", label)
        for tr in c.get("trace_refs") or []:
            tm = tr.get("tm_ref")
            if tm not in tm_ids:
                err("REF-DANGLING", "%s 的 trace_refs 引用了不存在的模型 %s" % (label, tm))
                continue
            m_obj = next((m for m in docs["model"]["models"] if m["id"] == tm), None)
            el_map = model_elements(m_obj, variant)
            for eid in tr.get("element_ids") or []:
                if eid not in el_map:
                    err("REF-ELEMENT-DANGLING", "%s 的 trace_refs 引用 %s 里不存在的模型元素「%s」" % (label, tm, eid))
                used_elements.add((tm, eid))
        if not c.get("trace_refs"):
            err("STRUCT-MISSING", "%s 的 trace_refs 为空（覆盖项必须可追溯到模型元素）" % label)

    # 模型 → 覆盖项 导出对账（两变体都有）
    excluded_notes = []
    for m in docs["model"].get("models", []):
        el_map = model_elements(m, variant)
        for eid, eobj in sorted(el_map.items(), key=lambda kv: _sk(kv[0])):
            why = str(eobj.get("excluded_reason", "")).strip()
            if (m["id"], eid) not in used_elements:
                if why:
                    excluded_notes.append("%s.%s（不导出理由：%s）" % (m["id"], eid, why))
                else:
                    err("MODEL-EXPORT-GAP", "模型元素 %s 的「%s」未被任何覆盖项的 trace_refs 引用，也没有非空 excluded_reason"
                        % (m["id"], eid))

    # 用例
    for c in cases:
        label = c["id"]
        if not NAME_RE.match(c.get("english_name", "")):
            err("STRUCT-NAME", "%s 的 english_name 不合形制" % label)
        for f in ("goal", "input", "expected"):
            _need_text(c, f, label)
        if c.get("assertion_layer") not in LAYERS:
            err("STRUCT-LAYER", "%s 的 assertion_layer 取值不对" % label)
        for fld, defset in (("data_refs", data_ids), ("env_refs", env_ids), ("pre_tc_refs", tc_ids)):
            for r in c.get(fld) or []:
                if r not in defset:
                    err("REF-DANGLING", "%s 的 %s 引用了不存在的 %s" % (label, fld, r))
        body = (c.get("preconditions") or "") + "\n" + (c.get("input") or "")
        for d in set(re.findall(r"DATA-\d+", body)) - set(c.get("data_refs") or []):
            err("REF-BODY", "%s 正文写了 %s，但 data_refs 里没写" % (label, d))
        for e in set(re.findall(r"ENV-\d+", c.get("preconditions") or "")) - set(c.get("env_refs") or []):
            err("REF-BODY", "%s 前置条件写了 %s，但 env_refs 里没写" % (label, e))
        for t in set(re.findall(r"TC-\d+", c.get("preconditions") or "")) - set(c.get("pre_tc_refs") or []):
            err("REF-BODY", "%s 前置条件写了 %s，但 pre_tc_refs 里没写" % (label, t))

    # 对应表与不可行结构
    rows = docs["case"].get("coverage_map", [])
    row_by_tcov, used_tc = {}, set()
    for r in rows:
        tid = r.get("tcov")
        if tid not in cov_ids:
            err("COV-MAP-DANGLING", "对应表列了不存在的覆盖项 %s" % tid)
            continue
        if tid in row_by_tcov:
            err("COV-MAP-DUP", "对应表里 %s 出现多行" % tid)
        row_by_tcov[tid] = r
        st, refs = r.get("status"), r.get("tc_refs") or []
        if st not in MAP_STATUS:
            err("INFEAS-STATUS", "%s 的 status 取值不对：%r" % (tid, st))
        for t in refs:
            if t not in tc_ids:
                err("REF-DANGLING", "%s 的 tc_refs 引用不存在的 %s" % (tid, t))
            used_tc.add(t)
        reason = (cov_by_id.get(tid, {}).get("infeasible_reason") or "").strip()
        if st == "infeasible" and refs:
            err("INFEAS-TC", "%s status=infeasible 但 tc_refs 非空" % tid)
        if st == "infeasible" and not reason:
            err("INFEAS-REASON", "%s 标为不可行但 infeasible_reason 为空" % tid)
        if st != "infeasible" and reason:
            err("INFEAS-MISMATCH", "%s infeasible_reason 非空但 status=%s" % (tid, st))
        if st == "covered" and not refs:
            err("COV-EMPTY-REFS", "%s status=covered 但 tc_refs 为空" % tid)
    for cid in sorted(cov_ids - set(row_by_tcov), key=_sk):
        err("COV-MAP-MISSING", "覆盖项 %s 没进对应表" % cid)
    for t in sorted(tc_ids - used_tc, key=_sk):
        err("COV-ORPHAN-TC", "孤儿用例 %s" % t)

    # 规程
    ordered_in_tp = set()
    for p in docs["proc"].get("procedures", []):
        label = p["id"]
        if p.get("executor") not in EXECUTORS or p.get("change_scope") not in CHANGE_SCOPES:
            err("STRUCT-EXEC", "%s 的 executor 或 change_scope 取值不对" % label)
        refs = p.get("ordered_tc_refs") or []
        if not refs:
            err("STRUCT-MISSING", "%s 的 ordered_tc_refs 为空" % label)
        for t in refs:
            if t not in tc_ids:
                err("REF-DANGLING", "%s 引用了不存在的 %s" % (label, t))
            ordered_in_tp.add(t)
            layer = tc_by_id.get(t, {}).get("assertion_layer")
            allowed = EXECUTOR_LAYER.get(p.get("executor"), ())
            if layer and layer not in allowed:
                err("REF-EXEC-LAYER", "%s（%s）排了 %s（%s）" % (label, p.get("executor"), t, layer))
        _need_text(p, "startup", label)
        _need_text(p, "stop_condition", label)
        for fld, defset in (("env_refs", env_ids), ("data_refs", data_ids), ("tp_refs", tp_ids)):
            for r in p.get(fld) or []:
                if r not in defset:
                    err("REF-DANGLING", "%s 的 %s 引用不存在的 %s" % (label, fld, r))
    for t in sorted(tc_ids - ordered_in_tp, key=_sk):
        err("REF-TP-MISSING", "用例 %s 没排进任何规程" % t)

    for d in docs["data"].get("data_items", []):
        for f in ("english_name", "description", "reset_requirement"):
            _need_text(d, f, d.get("id", "?"))
    for e in docs["env"].get("environment_items", []):
        for f in ("english_name", "item_name", "description"):
            _need_text(e, f, e.get("id", "?"))

    # DEC
    ud, md = docs["dec"].get("user_decisions", []), docs["dec"].get("model_decisions", [])
    for d in ud + md:
        _need_text(d, "step", d.get("id", "?"))
        if not re.fullmatch(r"第 [0-6] 步", d.get("step", "")):
            err("STRUCT-DEC-STEP", "%s 的 step 取值不对" % d.get("id"))
        for f in ("decision", "alternatives", "rationale"):
            _need_text(d, f, d.get("id", "?"))
        if d.get("source") not in DEC_SOURCES:
            err("DEC-SOURCE", "%s 的 source 不在三值内" % d.get("id"))
    for d in ud:
        if d.get("source") != USER_SRC:
            err("DEC-BLOCK", "%s 在 user_decisions 但来源不是用户给的" % d.get("id"))
    for d in md:
        if d.get("source") == USER_SRC:
            err("DEC-BLOCK", "%s 在 model_decisions 但来源是用户给的" % d.get("id"))

    seen = {}
    for k in FILES:
        for it in entries_of(k, docs.get(k)):
            seen.setdefault(it.get("id"), []).append(k)
    for id_str, where in sorted(seen.items()):
        if id_str and len(where) > 1:
            err("ID-DUP", "编号重复定义：%s" % id_str)
    dec_nums = sorted(_num(d.get("id", "")) for d in ud + md)
    if dec_nums != list(range(1, len(dec_nums) + 1)):
        err("DEC-GAP", "DEC 编号不是从 1 起连号：%s" % dec_nums)

    cov_lines, unmet = cov_summary(docs)
    for label, t, n, c_str, missing in unmet:
        err("COV-NOT-MET", "%s：N/T=%d/%d（%s%%），要求 100%%，未覆盖：%s" % (label, n, t, c_str, "、".join(missing)))

    dec_note = None
    if base is not None:
        old = load_at_rev(root, base)
        if old is None or old.get("dec") is None:
            dec_note = "DEC 旧条比对：跳过（BASE 中无该文件或不在 git 仓库）"
        else:
            old_md = {d["id"]: d for d in old["dec"].get("model_decisions", [])}
            cur_md = {d["id"]: d for d in md}
            for did in sorted(old_md, key=_sk):
                if did not in cur_md:
                    err("DEC-DEL", "旧模型决策 %s 被删" % did)
                else:
                    changed = [DEC_LABELS[k] for k in DEC_COLS if str(old_md[did].get(k, "")).strip() != str(cur_md[did].get(k, "")).strip()]
                    if changed:
                        err("DEC-MOD", "旧模型决策 %s 被改：%s" % (did, "、".join(changed)))
            dec_note = "DEC 旧条比对：BASE=%s，比对 %d 条旧模型决策" % (base[:8], len(old_md))

    vname = VARIANT_NAMES.get(variant, variant)
    lines = ["检查目录：%s | 变体：%s" % (root, vname)]
    if problems:
        lines.append("结果：有 %d 项不符合" % len(problems))
        lines.extend("- [%s] %s" % (c, m) for c, m in problems)
    else:
        lines.append("结果：通过（0 项不符合）")
    lines += ["", "覆盖率（脚本算，N == T）："] + cov_lines
    if excluded_notes:
        lines += ["", "模型元素显式豁免导出（只列事实，理由是否成立交语义判据）："] + ["- " + s for s in excluded_notes]
    if custom_models:
        lines += ["", "自定义形态模型清单（model_form=自定义；custom_form_reason 是否成立交第 6 步语义判据审）："] + ["- " + s for s in custom_models]
    if dec_note:
        lines += ["", dec_note]
    return (1 if problems else 0), "\n".join(lines)


# ------------------------------------------------------------ 审查包（含字段级变更明细）

def _short(v, limit=150):
    s = json.dumps(v, ensure_ascii=False) if not isinstance(v, str) else v
    return s if len(s) <= limit else s[:limit] + "…（截断）"


def diff_paths(old, new, path=""):
    out = []
    if isinstance(old, dict) and isinstance(new, dict):
        for k in sorted(set(old) | set(new)):
            p = "%s.%s" % (path, k) if path else str(k)
            if k not in old:
                out.append("%s：新增键，值 = %s" % (p, _short(new[k])))
            elif k not in new:
                out.append("%s：键被删（原值 = %s）" % (p, _short(old[k])))
            else:
                out.extend(diff_paths(old[k], new[k], p))
        return out
    if isinstance(old, list) and isinstance(new, list) and old and new and all(isinstance(x, dict) and "id" in x for x in old + new):
        om = {x["id"]: x for x in old}
        nm = {x["id"]: x for x in new}
        for eid in sorted(set(om) | set(nm), key=_sk):
            p = "%s[id=%s]" % (path, eid)
            if eid not in om:
                out.append("%s：新增元素 %s" % (p, _short(nm[eid], 100)))
            elif eid not in nm:
                out.append("%s：元素被删" % p)
            else:
                out.extend(diff_paths(om[eid], nm[eid], p))
        return out
    if old != new:
        out.append("%s：%s  →  %s" % (path or "(值)", _short(old), _short(new)))
    return out


def _map_rows(data):
    return {r["tcov"]: r for r in (data or {}).get("coverage_map", [])}


def build_packet(root: Path, variant: str, base: str, head: str, criteria_text=""):
    _check_rev(root, base)
    _check_rev(root, head)
    top = _repo_top(root)
    rel_dir = root.resolve().relative_to(top.resolve()).as_posix()
    rel_paths = ["%s/%s" % (rel_dir, fn) if rel_dir != "." else fn for fn in FILES.values()]
    _, log_txt = _git(top, ["log", "--oneline", "%s..%s" % (base, head)])
    _, stat_txt = _git(top, ["diff", "--stat", "%s..%s" % (base, head), "--"] + rel_paths)
    _, diff_txt = _git(top, ["diff", "-U10", "%s..%s" % (base, head), "--"] + rel_paths)

    old = load_at_rev(root, base) or {k: None for k in FILES}
    new = load_at_rev(root, head)
    old_ent = {eid: v for eid, (_, v) in all_entries(old).items()}
    new_ent = {eid: v for eid, (_, v) in all_entries(new).items()}

    added, changed, removed = [], [], []
    for eid in sorted(set(old_ent) | set(new_ent), key=_sk):
        if eid not in old_ent:
            added.append(eid)
        elif eid not in new_ent:
            removed.append(eid)
        elif old_ent[eid] != new_ent[eid]:
            changed.append(eid)

    in_scope = set(added) | set(changed)
    ref_old = []
    for eid in sorted(in_scope, key=_sk):
        for r in refs_of_entry(eid, new_ent[eid]):
            if r in new_ent and r not in in_scope and r not in ref_old:
                ref_old.append(r)
    ref_old.sort(key=_sk)

    # 元素级波及：从 diff_paths 的字段路径里抽出实际被改的元素 id（如 elements[id=T2].detail 或 transitions[id=T2].guard），
    # 只把 element_ids 与这些元素有交集的 TCOV 列为波及项。
    changed_elem_by_model = {}
    for eid in changed:
        if eid.startswith("TM-"):
            ids = set()
            for line in diff_paths(old_ent[eid], new_ent[eid], path=eid):
                m_id = re.search(r"\[id=([^\]]+)\]", line)
                if m_id:
                    ids.add(m_id.group(1))
            changed_elem_by_model[eid] = ids
    affected_tcov = []
    for eid, elem_ids in sorted(changed_elem_by_model.items(), key=lambda kv: _sk(kv[0])):
        for cid, cobj in sorted(new_ent.items(), key=lambda kv: _sk(kv[0])):
            if not cid.startswith("TCOV-") or cid in in_scope:
                continue
            for tr in cobj.get("trace_refs") or []:
                if tr.get("tm_ref") == eid:
                    hit = sorted(set(tr.get("element_ids") or []) & elem_ids, key=_sk)
                    if hit:
                        affected_tcov.append((cid, hit))

    cov_lines, _ = cov_summary(new)

    lines = [
        "# 审查包（%s）" % VARIANT_NAMES.get(variant, variant),
        "- 区间：`%s..%s`；条目内容取自 `git show HEAD:...`" % (base[:8], head[:8]),
        "",
        "## 1. 区间 git log、diff --stat 与 git diff",
        "```text",
        (log_txt.strip() or "（无）"),
        "",
        (stat_txt.strip() or "（无）"),
        "```",
        "",
        "```diff",
        (diff_txt.strip() or "（无文本差异）"),
        "```",
        "",
        "## 2. 送审范围",
        "- 新增条目（%d）：%s" % (len(added), "、".join(added) or "无"),
        "- 改动条目（%d）：%s" % (len(changed), "、".join(changed) or "无"),
        "- 删除条目（%d）：%s" % (len(removed), "、".join(removed) or "无"),
        "- 变更条目直接引用的旧条目（%d）：%s" % (len(ref_old), "、".join(ref_old) or "无"),
        "",
        "## 3. 改动模型内部的字段级变更明细（脚本递归比对新旧 JSON 算出）",
    ]
    any_detail = False
    for eid in changed:
        if eid.startswith("TM-"):
            ds = diff_paths(old_ent[eid], new_ent[eid], path=eid)
            if ds:
                any_detail = True
                lines.append("### %s 内部变化（共 %d 处）" % (eid, len(ds)))
                lines.extend("- " + d for d in ds[:30])
    if not any_detail:
        lines.append("（无模型内部变化，或变更不在 TM 条目上）")

    lines += ["", "## 4. 因模型改动波及的覆盖项（TCOV 文字未改，但其 element_ids 命中本次被改的元素）"]
    if affected_tcov:
        for cid, eids in affected_tcov:
            lines.append("- %s（本次被改且被它引用的元素：%s）" % (cid, "、".join(eids)))
    else:
        lines.append("（无）")

    # 范围内条目全文 + 引用型源码内容嵌入
    lines += ["", "## 5. 范围内条目全文"]
    for eid in sorted(in_scope, key=_sk):
        lines.append("### %s\n```json\n%s\n```" % (eid, json.dumps(new_ent[eid], ensure_ascii=False, indent=2)))
    src_blocks = []
    for m in new.get("model", {}).get("models", []):
        if m.get("source_kind") == "reference" and m.get("source_ref"):
            sr = m["source_ref"]
            git_rel = ("%s/%s" % (rel_dir, sr)) if rel_dir != "." else sr
            code, content = _git(top, ["show", "%s:%s" % (head, git_rel)])
            src_blocks.append((m["id"], sr, content if code == 0 else "（HEAD 提交里找不到 %s）" % git_rel))
    if src_blocks:
        lines += ["", "## 5b. 引用型模型的 source_ref 文件内容（主控脚本读文件嵌入，子代理无需另找）"]
        for mid, sr, content in src_blocks:
            lines.append("### %s 引用的 %s\n```python\n%s\n```" % (mid, sr, content))

    lines += ["", "## 6. 脚本算的覆盖率"] + cov_lines
    lines += ["", "## 7. 判据全文（内嵌）", "", criteria_text.strip(), ""]
    text = "\n".join(lines)
    return text, {
        "lines": len(text.splitlines()),
        "chars": len(text),
        "changed": len(changed),
        "ref_old": len(ref_old),
        "diff_section": diff_txt,
    }


def _git(repo: Path, args):
    p = subprocess.run(["git", "-C", str(repo)] + args,
                       capture_output=True, text=True, encoding="utf-8", errors="replace")
    return p.returncode, p.stdout


def rules_text(variant):
    common = [
        "公共检查（方案 2 与方案 3 都跑）：",
        "- 模型公共字段非空、english_name 形制、strategy.techniques 非空；source_kind ∈ {modeled, reference}。",
        "- reference 模型：source_ref 非空且指向的文件在产出目录相对路径下真实存在（MODEL-REF-MISSING）。",
        "- 元素编号在模型内唯一（MODEL-EID-DUP）；元素编号闭合（REF-ELEMENT-DANGLING：TCOV 的 trace_refs 引用的 element_ids 必须在该模型元素清单里）。",
        "- 模型→覆盖项导出对账（MODEL-EXPORT-GAP）：模型每个元素至少被一条 TCOV 的 trace_refs 指到，或者该元素对象带非空 excluded_reason（理由是否成立交语义判据）。",
        "- TCOV→TC 对应表：status ∈ covered/infeasible/uncovered；infeasible 必须 tc_refs 空且覆盖项 infeasible_reason 非空；covered 必须 tc_refs 非空；无孤儿 TC、无缺行 TCOV；覆盖率按 technique+variant 分组算 T（扣不可行）与 N，判 N==T。",
        "- 用例字段非空、assertion_layer 合法；data_refs/env_refs/pre_tc_refs 闭合；正文 DATA/ENV/TC 编号必须写进对应引用数组（REF-BODY）。",
        "- 规程执行器与用例判据层配对（REF-EXEC-LAYER）、每条 TC 排进规程（REF-TP-MISSING）、引用闭合。",
        "- DEC：两块来源与分块检查、编号 1 起连号（DEC-GAP）；--base 时 git show BASE 的 model_decisions 旧条只增不改（DEC-DEL / DEC-MOD）。",
        "- 退出码：0 通过 / 1 有不符合项 / 2 输入或参数错。范围对账（源码/测试全集）归票 04，本对比原型未实现。",
    ]
    if variant == "v2":
        return "\n".join(["方案 2：模型本体结构 = elements[{id, detail, excluded_reason?}] + notes（字符串）。", ""]
                         + ["方案 2 不做模型内部字段机械校验（detail 是自由文本，脚本不解析里面的状态名/条件值）。"] + common)
    if variant == "v4":
        return "\n".join([
            "方案 4（两全混合）：model_form ∈ {状态转移, 判定表, 分类树, 外部引用, 自定义}；每个模型只走其中一个分支，不在同一模型上混写两种本体字段。",
            "",
            "方案 4 相对下面方案 3 清单的增量规则：",
            "- 状态转移 / 判定表 / 分类树分支：跑与方案 3 完全相同的内部校验（见下），外加 MODEL-TECH-MATCH：这三个 model_form 要求 strategy.techniques 含对应技术（状态转移→状态转移测试、判定表→判定表测试、分类树→分类树方法）。",
            "- 自定义分支（model_form=自定义）：本体用 elements[{id, detail, excluded_reason?}]（detail 非空、id 模型内唯一、trace_refs 闭合、导出对账 MODEL-EXPORT-GAP 照跑）；要求 source_kind=modeled（MODEL-FORM）；强制 custom_form_reason 非空（否则 MODEL-CUSTOM-REASON），并在报告中单列「自定义形态模型清单」交语义判据审理由；detail 内部文字不做机械解析。",
            "- 模型级 notes（字符串，可缺省）：只放背景补充说明，不算模型元素、不参与导出对账、不重复本体字段事实（不重复这一点属写作约定，机械上只查字符串类型）。",
            "",
        ] + rules_text("v3").splitlines()[2:])
    return "\n".join(["方案 3：模型本体按 model_form 结构化，另有 model_form ∈ {状态转移, 判定表, 分类树, 外部引用}。", ""] + [
        "方案 3 额外跑的模型内部机械校验：",
        "- 状态转移：states 非空无重复（MODEL-STATES）；每条转换 from/to 必须在 states 里（MODEL-STATE-REF）；event、action 非空；同一 (from, event, guard) 不得出现在两条转换里（MODEL-TRANS-DUP）。",
        "- 判定表：条件桩/动作桩非空且 id 唯一、条件 values 非空（MODEL-COND）；规则 conditions/actions 的键集合与桩一一对应（MODEL-RULE-KEYS）；条件取值必须在该条件 values 或合并符 '-' 内（MODEL-COND-VAL）；普通规则动作只能 Y/N、不能用 '-'，不可行规则（is_infeasible_rule=true）动作可用 '-'（MODEL-ACT-VAL）；任意两条规则条件组合不得完全重复（MODEL-RULE-DUP）；is_infeasible_rule 为真时 infeasible_reason 非空（MODEL-INFEAS-REASON）。",
        "- 分类树：节点 id 全树唯一且 label 非空（MODEL-TREE-ID / MODEL-TREE-EMPTY）；任一分类节点下的直接子节点 label（类别值）不重复（MODEL-TREE-DUP）。",
        "- 外部引用：model_form 必须为「外部引用」、source_kind 为 reference，elements_index 每项 label 非空；引用一致性由第 6 步依据核对判据对照 source_ref 源码审。",
        "- 其余模型结构字段：用例/覆盖项等见公共检查；范围对账归票 04 未含。",
        "",
    ] + common)


def main(argv=None):
    sys.stdout.reconfigure(encoding="utf-8")
    argv = list(sys.argv[1:] if argv is None else argv)
    if not argv:
        return 2
    sub = argv[0]
    try:
        if sub == "check":
            variant = argv[argv.index("--variant") + 1]
            base = argv[argv.index("--base") + 1] if "--base" in argv else None
            code, text = check_docs(Path(argv[1]), variant, base)
            print(text)
            return code
        if sub == "rules":
            variant = argv[argv.index("--variant") + 1]
            print(rules_text(variant))
            return 0
        if sub == "packet":
            variant = argv[argv.index("--variant") + 1]
            root = Path(argv[argv.index("--repo") + 1])
            base = argv[argv.index("--base") + 1]
            head = argv[argv.index("--head") + 1]
            out = Path(argv[argv.index("--out") + 1]) if "--out" in argv else None
            criteria = Path(argv[argv.index("--criteria") + 1]).read_text(encoding="utf-8") if "--criteria" in argv else ""
            text, info = build_packet(root, variant, base, head, criteria)
            if out:
                out.parent.mkdir(parents=True, exist_ok=True)
                out.write_text(text, encoding="utf-8")
            print("已生成审查包（%s），%d 行 / %d 字符；改动条目 %d 个、直接引用旧条目 %d 个"
                  % (variant, info["lines"], info["chars"], info["changed"], info["ref_old"]))
            if out:
                print("包文件：%s" % out.as_posix())
            return 0
    except InputError as e:
        print("输入错误：%s" % e)
        return 2
    print("不认识的命令")
    return 2


if __name__ == "__main__":
    sys.exit(main())
