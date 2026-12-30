"""T1 模型结构契约原型检查器（throwaway）：7 门技术全结构化，按票 07 划清脚本与模型职责。

- 模型本体只允许 7 种 model_form；每种 model_form 在模型顶层执行字段白名单（公共字段 + 该形态结构字段），未声明字段一律拒收（MODEL-UNKNOWN-FIELD）。
- 机械检查全部由本脚本完成（退出码 0 通过 / 1 有不符合项 / 2 输入或参数错）。
- 语义判据（模型兜底）不放进 check，由 semantic_criteria_text() 给出全文并内嵌进审查包第 7 节。

用法：
  python proto_full.py check <目录> [--base <REV>]
  python proto_full.py rules
  python proto_full.py semantic-criteria
  python proto_full.py packet --repo <git仓库或子目录> --base <REV> --head <REV> [--src-dir <测试项源码路径>]... [--out <文件>]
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
EXECUTOR_LAYER = {"脚本": ("落在输出上",), "控制器": ("要读执行过程",), "子代理": ("要读执行过程",)}
EXECUTORS = ("脚本", "控制器", "子代理")
CHANGE_SCOPES = ("只读", "会写")
DEC_SOURCES = ("技能定的", "从测试项推的", "用户给的")
USER_SRC = "用户给的"
MAP_STATUS = ("covered", "infeasible", "uncovered")

SEVEN_TECHS = ("状态转移测试", "判定表测试", "分类树方法", "等价类划分", "组合测试", "边界值分析", "场景测试")
FORM_TECH = {
    "状态转移": "状态转移测试",
    "判定表": "判定表测试",
    "分类树": "分类树方法",
    "等价类": "等价类划分",
    "组合": "组合测试",
    "边界值": "边界值分析",
    "场景": "场景测试",
}
MODEL_FORMS = tuple(FORM_TECH.keys())
REQUIRED_KEYS_BY_FORM = {
    "状态转移": ("states", "transitions"),
    "判定表": ("condition_stubs", "action_stubs", "rules"),
    "分类树": ("tree",),
    "等价类": ("classes",),
    "组合": ("strength", "parameters", "constraints"),
    "边界值": ("boundary_method", "classes", "boundaries"),
    "场景": ("actors", "steps", "scenarios"),
}
MODEL_COMMON_KEYS = ("id", "english_name", "goal", "risk_level", "strategy", "model_form")
# 每种 model_form 在模型顶层允许出现的完整字段白名单（组合另含条件可选字段 base_values）
ALLOWED_MODEL_KEYS = {
    form: MODEL_COMMON_KEYS + req + (("base_values",) if form == "组合" else ())
    for form, req in REQUIRED_KEYS_BY_FORM.items()
}
NAME_RE = re.compile(r"^[a-z][a-z0-9_]*$")
DEC_COLS = ("step", "decision", "alternatives", "rationale", "source")
DEC_LABELS = {"step": "在哪一步", "decision": "决定", "alternatives": "考虑过的其他做法", "rationale": "依据", "source": "依据的来源"}


class InputError(Exception):
    pass


def _num(s):
    m = re.search(r"(\d+)$", str(s))
    return int(m.group(1)) if m else 0


def _sk(s):
    return (0, _num(s), str(s))


def load_docs(root: Path):
    out = {}
    for k, fn in FILES.items():
        fp = root / fn
        if not fp.is_file():
            raise InputError("缺文件：%s" % fp)
        try:
            data = json.loads(fp.read_text(encoding="utf-8"))
        except json.JSONDecodeError as e:
            raise InputError("%s 不是合法 JSON：%s" % (fn, e))
        if not isinstance(data, dict):
            raise InputError("%s 顶层须为 JSON 对象" % fn)
        out[k] = data
    return out


def _repo_top(d: Path):
    p = subprocess.run(["git", "-C", str(d), "rev-parse", "--show-toplevel"], capture_output=True, text=True, encoding="utf-8")
    if p.returncode != 0:
        raise InputError("%s 不在 git 仓库里" % d)
    return Path(p.stdout.strip())


def _check_rev(root: Path, rev: str):
    top = _repo_top(root)
    p = subprocess.run(["git", "-C", str(top), "rev-parse", "--verify", rev + "^{commit}"], capture_output=True, text=True)
    if p.returncode != 0:
        raise InputError("git 版本不存在：%s" % rev)


def load_at_rev(root: Path, rev: str):
    top = _repo_top(root)
    rel_dir = root.resolve().relative_to(top.resolve()).as_posix()
    out = {}
    for k, fn in FILES.items():
        rp = ("%s/%s" % (rel_dir, fn)) if rel_dir != "." else fn
        p = subprocess.run(["git", "-C", str(top), "show", "%s:%s" % (rev, rp)], capture_output=True)
        if p.returncode != 0:
            out[k] = None
        else:
            out[k] = json.loads(p.stdout.decode("utf-8"))
    return out


# ------------------------------------------------------------ 树与模型元素抽取

def tree_walk(n, acc):
    if not isinstance(n, dict):
        return
    acc.append(n)
    for ch in n.get("children") or []:
        tree_walk(ch, acc)


def tree_leaves(node):
    if not isinstance(node, dict):
        return []
    kids = node.get("children") or []
    if not kids:
        return [node] if node.get("id") else []
    out = []
    for ch in kids:
        out.extend(tree_leaves(ch))
    return out


def pv_pairs(m):
    """组合模型的全部 P-V 对：元素 id 为「参数名=取值」。"""
    out = {}
    for p in m.get("parameters") or []:
        pname = p.get("name", "")
        for v in p.get("values") or []:
            pid = "%s=%s" % (pname, v)
            out[pid] = {"id": pid, "param": pname, "value": v}
    return out


def model_elements(m):
    """可导出为覆盖项的模型元素 {id: obj}。"""
    form = m.get("model_form")
    if form == "状态转移":
        return {t["id"]: t for t in m.get("transitions") or [] if isinstance(t, dict) and "id" in t}
    if form == "判定表":
        return {r["id"]: r for r in m.get("rules") or [] if isinstance(r, dict) and "id" in r and not r.get("infeasible")}
    if form == "分类树":
        return {x["id"]: x for x in tree_leaves(m.get("tree"))}
    if form == "等价类":
        return {c["id"]: c for c in m.get("classes") or [] if isinstance(c, dict) and "id" in c}
    if form == "组合":
        return pv_pairs(m)
    if form == "边界值":
        return {b["id"]: b for b in m.get("boundaries") or [] if isinstance(b, dict) and "id" in b}
    if form == "场景":
        return {s["id"]: s for s in m.get("scenarios") or [] if isinstance(s, dict) and "id" in s}
    return {}


def model_all_raw_ids(m):
    """模型里所有带 id 的子对象 id（含判定表不可行规则、树中间节点等），用于区分「不可行规则被导出」与「纯悬空」。"""
    form = m.get("model_form")
    ids = set(model_elements(m).keys())
    if form == "判定表":
        ids.update(r.get("id") for r in m.get("rules") or [] if isinstance(r, dict) and r.get("id"))
    elif form == "分类树":
        acc = []
        tree_walk(m.get("tree"), acc)
        ids.update(n.get("id") for n in acc if n.get("id"))
    return ids


# ------------------------------------------------------------ 7 门模型的内部机械校验

def _is_num(v):
    return isinstance(v, (int, float)) and not isinstance(v, bool)


def internal_model_errors(m):
    out = []
    mid = m.get("id", "?")
    form = m.get("model_form")

    def add(code, msg):
        out.append((code, "%s %s" % (mid, msg)))

    for req in REQUIRED_KEYS_BY_FORM.get(form, ()):
        if req not in m:
            add("MODEL-FIELD-MISSING", "model_form=%s 缺必需字段 %s" % (form, req))
    if any(k not in m for k in REQUIRED_KEYS_BY_FORM.get(form, ())):
        return out

    if form == "状态转移":
        states = m.get("states")
        trans = m.get("transitions")
        if not isinstance(states, list) or not states or len(states) != len(set(states)) or not all(isinstance(s, str) for s in states):
            add("MODEL-STATES", "states 必须为非空不重复字符串数组：%r" % states)
            states = []
        sset = set(states)
        if not isinstance(trans, list) or not trans:
            add("MODEL-TRANS-EMPTY", "transitions 必须为非空数组")
            trans = []
        seen = set()
        for t in trans:
            if not isinstance(t, dict):
                add("MODEL-TRANS-FIELD", "transitions 元素须为对象")
                continue
            tid = t.get("id", "?")
            for f in ("from", "to"):
                if t.get(f) not in sset:
                    add("MODEL-STATE-REF", "转换 %s 的 %s 值「%s」不在 states 状态集合里" % (tid, f, t.get(f)))
            if not str(t.get("event", "")).strip() or not str(t.get("action", "")).strip():
                add("MODEL-TRANS-FIELD", "转换 %s 的 event 或 action 为空" % tid)
            key = (t.get("from"), t.get("event"), t.get("guard", ""))
            if key in seen:
                add("MODEL-TRANS-DUP", "转换 %s 的（from, event, guard）与前面的转换重复：%s" % (tid, list(key)))
            seen.add(key)

    elif form == "判定表":
        conds, acts, rules = m.get("condition_stubs"), m.get("action_stubs"), m.get("rules")
        conds = conds if isinstance(conds, list) else []
        acts = acts if isinstance(acts, list) else []
        rules = rules if isinstance(rules, list) else []
        if not conds or not acts:
            add("MODEL-COND", "condition_stubs 或 action_stubs 为空")
        cids = [c.get("id") for c in conds if isinstance(c, dict)]
        aids = [a.get("id") for a in acts if isinstance(a, dict)]
        if len(cids) != len(set(cids)) or len(aids) != len(set(aids)) or len(cids) != len(conds) or len(aids) != len(acts):
            add("MODEL-COND", "条件桩或动作桩 id 为空或有重复")
        domains = {}
        for c in conds:
            if not isinstance(c, dict):
                continue
            vals = c.get("values") or []
            if not vals:
                add("MODEL-COND", "条件桩 %s 的 values 为空" % c.get("id"))
            domains[c.get("id")] = set(vals) | {"-"}
        if not rules:
            add("MODEL-RULE-EMPTY", "rules 不能为空")
        seen_combo = {}
        for r in rules:
            if not isinstance(r, dict):
                add("MODEL-RULE-KEYS", "rules 元素须为对象")
                continue
            rid = r.get("id", "?")
            rc = r.get("conditions") or {}
            ra = r.get("actions") or {}
            if not isinstance(rc, dict) or not isinstance(ra, dict):
                add("MODEL-RULE-KEYS", "规则 %s 的 conditions/actions 须为对象" % rid)
                continue
            if set(rc.keys()) != set(cids):
                add("MODEL-RULE-KEYS", "规则 %s 的 conditions 键与条件桩不一致（多或缺）" % rid)
            for cid, val in rc.items():
                if cid in domains and val not in domains[cid]:
                    add("MODEL-COND-VAL", "规则 %s 条件 %s 取值「%s」不在取值域 %s（含合并符 -）内" % (rid, cid, val, sorted(domains[cid])))
            if set(ra.keys()) != set(aids):
                add("MODEL-RULE-KEYS", "规则 %s 的 actions 键与动作桩不一致（多或缺）" % rid)
            infeas = r.get("infeasible")
            if not isinstance(infeas, bool):
                add("MODEL-INFEAS-FLAG", "规则 %s 的 infeasible 须为布尔值（true=不可行规则、导出时写 *）" % rid)
            allowed_a = ("Y", "N", "-") if infeas else ("Y", "N")
            for aid, val in ra.items():
                if val not in allowed_a:
                    add("MODEL-ACT-VAL", "规则 %s 动作 %s 取值「%s」不合法（可行规则只能 Y/N；不可行规则可写 -）" % (rid, aid, val))
            combo = tuple((cid, rc.get(cid)) for cid in sorted(rc.keys()))
            if combo in seen_combo:
                add("MODEL-RULE-DUP", "规则 %s 与规则 %s 的条件组合完全重复" % (rid, seen_combo[combo]))
            else:
                seen_combo[combo] = rid
            if infeas and not str(r.get("infeasible_reason", "")).strip():
                add("MODEL-INFEAS-REASON", "不可行规则 %s 的 infeasible_reason 为空（模板要求写明凑不到一起的原因）" % rid)
            if "-" in rc.values() and not str(r.get("merged_note", "")).strip():
                add("MODEL-MERGED-NOTE", "规则 %s 条件含合并符「-」，但 merged_note 为空（模板要求写明合并列同时管哪几种组合）" % rid)

    elif form == "分类树":
        root_node = m.get("tree")
        all_nodes = []
        tree_walk(root_node, all_nodes)
        if not all_nodes or not isinstance(root_node, dict) or "children" not in root_node:
            add("MODEL-TREE-EMPTY", "tree 为空或不是带 children 的根节点")
            return out
        ids = [n.get("id") for n in all_nodes]
        if len(ids) != len(set(ids)) or any(not i for i in ids):
            add("MODEL-TREE-ID", "分类树里节点 id 为空或有重复")
        for n in all_nodes:
            if not str(n.get("label", "")).strip():
                add("MODEL-TREE-ID", "节点 %s 的 label 为空" % n.get("id"))
            kids = n.get("children") or []
            labels = [k.get("label") for k in kids if isinstance(k, dict)]
            if len(labels) != len(set(labels)):
                add("MODEL-TREE-DUP", "分类节点 %s（%s）下出现同名类别/子分类：%s" % (n.get("id"), n.get("label"), labels))
        if not tree_leaves(root_node):
            add("MODEL-TREE-EMPTY", "分类树没有任何叶子类别")

    elif form == "等价类":
        classes = m.get("classes")
        classes = classes if isinstance(classes, list) else []
        if not classes:
            add("MODEL-EC-EMPTY", "classes 等价类数组不能为空")
        ids = [c.get("id") for c in classes if isinstance(c, dict)]
        if len(ids) != len(set(ids)) or len(ids) != len(classes) or any(not i for i in ids):
            add("MODEL-EC-ID", "等价类 id 为空或有重复")
        for c in classes:
            if not isinstance(c, dict):
                add("MODEL-EC-KIND", "classes 元素须为对象")
                continue
            if c.get("kind") not in ("有效", "无效"):
                add("MODEL-EC-KIND", "等价类 %s 的 kind 须为「有效」或「无效」，实际 %r" % (c.get("id"), c.get("kind")))
            if c.get("stage") not in ("输入处理", "内部处理", "输出处理"):
                add("MODEL-EC-STAGE", "等价类 %s 的 stage 须为 输入处理/内部处理/输出处理，实际 %r" % (c.get("id"), c.get("stage")))
            if not str(c.get("group", "")).strip() or not str(c.get("condition", "")).strip():
                add("MODEL-EC-COND", "等价类 %s 的 group 或 condition 为空" % c.get("id"))

    elif form == "组合":
        params = m.get("parameters")
        cons = m.get("constraints")
        params = params if isinstance(params, list) else []
        cons = cons if isinstance(cons, list) else []
        if m.get("strength") not in ("完全组合", "成对测试", "单一选择", "基本选择"):
            add("MODEL-CT-STRENGTH", "strength 取值不对：%r（须为 完全组合/成对测试/单一选择/基本选择）" % m.get("strength"))
        if not params:
            add("MODEL-CT-PARAM", "parameters 参数表不能为空")
        pids = [p.get("id") for p in params if isinstance(p, dict)]
        pnames = [p.get("name") for p in params if isinstance(p, dict)]
        if len(pids) != len(set(pids)) or len(pnames) != len(set(pnames)) or len(pids) != len(params):
            add("MODEL-CT-PARAM", "参数 id 或参数 name 有重复/缺失")
        vals_of = {}
        for p in params:
            if not isinstance(p, dict):
                continue
            vals = p.get("values")
            if not isinstance(vals, list) or not vals or len(vals) != len(set(vals)):
                add("MODEL-CT-PARAM", "参数 %s 的 values 为空或有重复" % p.get("name"))
                vals = []
            vals_of[p.get("name")] = set(vals)
        if m.get("strength") == "基本选择":
            base = m.get("base_values") or {}
            for p in params:
                if not isinstance(p, dict):
                    continue
                pv = base.get(p.get("name"))
                if pv not in vals_of.get(p.get("name"), set()):
                    add("MODEL-CT-BASE", "基本选择档位要求参数 %s 在 base_values 里配置合法基本值，实际 %r" % (p.get("name"), pv))
        con_ids = []
        for c in cons:
            if not isinstance(c, dict):
                add("MODEL-CT-CON", "constraints 元素须为对象")
                continue
            con_ids.append(c.get("id"))
            forbid = c.get("forbid") or {}
            if not str(c.get("id", "")).strip() or not isinstance(forbid, dict) or not forbid:
                add("MODEL-CT-CON", "约束 id 或 forbid 为空")
                continue
            for k, v in forbid.items():
                if k not in vals_of or v not in vals_of[k]:
                    add("MODEL-CT-CON", "约束 %s 的 forbid 项 %s=%s 不在参数取值表里" % (c.get("id"), k, v))
            if not str(c.get("reason", "")).strip():
                add("MODEL-CT-CON", "约束 %s 的 reason 为空" % c.get("id"))
        if len(con_ids) != len(set(con_ids)):
            add("MODEL-CT-CON", "约束 id 有重复")

    elif form == "边界值":
        method = m.get("boundary_method")
        classes, bnds = m.get("classes"), m.get("boundaries")
        classes = classes if isinstance(classes, list) else []
        bnds = bnds if isinstance(bnds, list) else []
        if method not in ("二值边界", "三值边界"):
            add("MODEL-BV-METHOD", "boundary_method 须为「二值边界」或「三值边界」，实际 %r" % method)
        if not classes:
            add("MODEL-BV-RANGE", "classes 等价类区间不能为空")
        by_cid = {}
        for c in classes:
            if not isinstance(c, dict):
                add("MODEL-BV-RANGE", "classes 元素须为对象")
                continue
            cid = c.get("id")
            if not cid or cid in by_cid:
                add("MODEL-BV-RANGE", "区间 id 为空或重复：%r" % cid)
            by_cid[cid] = c
            mn, mx, st = c.get("min"), c.get("max"), c.get("step")
            if not (_is_num(mn) and _is_num(mx) and _is_num(st)) or mn > mx or st <= 0:
                add("MODEL-BV-RANGE", "区间 %s 的 min/max/step 不合法（须数值、min<=max、step>0）：%r/%r/%r" % (cid, mn, mx, st))
        bids = [b.get("id") for b in bnds if isinstance(b, dict)]
        if not bnds or len(bids) != len(set(bids)) or len(bids) != len(bnds):
            add("MODEL-BV-ID", "boundaries 为空或边界 id 为空/重复")
        for b in bnds:
            if not isinstance(b, dict):
                add("MODEL-BV-ID", "boundaries 元素须为对象")
                continue
            bid = b.get("id")
            c = by_cid.get(b.get("class_id"))
            if c is None:
                add("MODEL-BV-REF", "边界 %s 的 class_id「%s」不在 classes 区间里" % (bid, b.get("class_id")))
            else:
                if b.get("side") not in ("lower", "upper"):
                    add("MODEL-BV-SIDE", "边界 %s 的 side 须为 lower 或 upper" % bid)
                expected = c.get("min") if b.get("side") == "lower" else c.get("max")
                if not _is_num(b.get("value")) or b.get("value") != expected:
                    add("MODEL-BV-VALUE", "边界 %s 的 value=%r 与它所属区间 %s 的 %s 值（%r）不一致"
                        % (bid, b.get("value"), c.get("id"), "min" if b.get("side") == "lower" else "max", expected))

    elif form == "场景":
        actors, steps, scs = m.get("actors"), m.get("steps"), m.get("scenarios")
        actors = actors if isinstance(actors, list) else []
        steps = steps if isinstance(steps, list) else []
        scs = scs if isinstance(scs, list) else []
        aids = [a.get("id") for a in actors if isinstance(a, dict)]
        if not actors or len(aids) != len(set(aids)) or len(aids) != len(actors):
            add("MODEL-SC-ACTOR", "actors 为空或 actor id 为空/重复")
        aset = set(aids)
        sids = []
        for s in steps:
            if not isinstance(s, dict):
                add("MODEL-SC-STEP", "steps 元素须为对象")
                continue
            sids.append(s.get("id"))
            if s.get("actor") not in aset:
                add("MODEL-SC-ACTOR", "动作 %s 的 actor「%s」不在 actors 里" % (s.get("id"), s.get("actor")))
            if not str(s.get("action", "")).strip():
                add("MODEL-SC-STEP", "动作 %s 的 action 为空" % s.get("id"))
        if not steps or len(sids) != len(set(sids)) or any(not i for i in sids):
            add("MODEL-SC-STEP", "steps 为空、step id 重复或为空")
        sset = set(sids)
        scids = [x.get("id") for x in scs if isinstance(x, dict)]
        if not scs or len(scids) != len(set(scids)) or any(not i for i in scids):
            add("MODEL-SC-ID", "scenarios 为空或场景 id 为空/重复")
        kinds = [x.get("kind") for x in scs if isinstance(x, dict)]
        if kinds and "主场景" not in kinds:
            add("MODEL-SC-MAIN", "场景模型至少要有一个 kind=「主场景」的场景（当前全为 %s）" % set(kinds))
        for x in scs:
            if not isinstance(x, dict):
                continue
            if x.get("kind") not in ("主场景", "备选场景"):
                add("MODEL-SC-MAIN", "场景 %s 的 kind 须为主场景或备选场景，实际 %r" % (x.get("id"), x.get("kind")))
            if not str(x.get("title", "")).strip():
                add("MODEL-SC-STEP", "场景 %s 的 title 为空" % x.get("id"))
            refs = x.get("step_ids") or []
            if not isinstance(refs, list) or not refs:
                add("MODEL-SC-STEP", "场景 %s 的 step_ids 为空" % x.get("id"))
                continue
            for sid in refs:
                if sid not in sset:
                    add("MODEL-SC-STEP", "场景 %s 引用了 steps 里不存在的动作 id「%s」" % (x.get("id"), sid))

    return out


# ------------------------------------------------------------ 覆盖率

def cov_summary(docs):
    cov_items = docs["case"].get("coverage_items", [])
    row_by_tcov = {r.get("tcov"): r for r in docs["case"].get("coverage_map", [])}
    order, groups = [], {}
    for c in cov_items:
        tech = c.get("technique", "")
        if tech not in groups:
            groups[tech] = {"raw": 0, "k": 0, "t": 0, "n": 0, "missing": []}
            order.append(tech)
        g = groups[tech]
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
    for tech in order:
        g = groups[tech]
        t, n = g["t"], g["n"]
        c = round(100.0 * n / t, 1) if t else 100.0
        c_str = "%g" % c
        ok = n == t
        lines.append("- %s：T=%d（清单 %d 条，不可行剔除 %d），N=%d，C=%s%%（要求 100%%）→ %s"
                     % (tech, t, g["raw"], g["k"], n, c_str, "达标" if ok else "未达标"))
        if not ok:
            unmet.append((tech, t, n, c_str, g["missing"]))
    return lines, unmet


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


def refs_of_entry(item):
    out = []
    for f in ("tm_refs", "data_refs", "env_refs", "pre_tc_refs", "tp_refs", "ordered_tc_refs", "tc_refs"):
        val = item.get(f)
        if isinstance(val, list):
            out.extend(x for x in val if isinstance(x, str))
    for tr in item.get("trace_refs", []) or []:
        if isinstance(tr, dict) and tr.get("tm_ref"):
            out.append(tr["tm_ref"])
    return out


# ------------------------------------------------------------ check 主入口（只跑机械规则）

def check_docs(root: Path, base=None):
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

    def err(code, msg):
        problems.append((code, msg))

    def _need_text(obj, field, label):
        v = obj.get(field) if isinstance(obj, dict) else None
        if not isinstance(v, str) or not v.strip():
            err("STRUCT-MISSING", "%s 缺非空文本字段 %s" % (label, field))

    # 模型层检查
    models = docs["model"].get("models") or []
    tm_ids = set()
    model_by_id = {}
    for m in models:
        label = m.get("id", "(无 id)") if isinstance(m, dict) else "(非对象)"
        if not isinstance(m, dict):
            err("STRUCT-MISSING", "models 数组元素须为对象")
            continue
        if not re.fullmatch(r"TM-\d+", label):
            err("ID-FORMAT", "模型 id 格式不对：%s" % label)
        tm_ids.add(label)
        model_by_id[label] = m
        if not NAME_RE.match(m.get("english_name", "")):
            err("STRUCT-NAME", "%s 的 english_name 不合形制" % label)
        _need_text(m, "goal", label)

        # 技术白名单与 model_form 强绑定（票 07：能格式化的必须格式化）
        st = m.get("strategy") or {}
        techs = st.get("techniques") if isinstance(st, dict) else None
        if not isinstance(techs, list) or not techs:
            err("STRUCT-MISSING", "%s 的 strategy.techniques 必须非空数组" % label)
            techs = []
        for t in techs:
            if t not in SEVEN_TECHS:
                err("MODEL-TECH-WL", "%s 的 strategy.techniques 含未登记技术「%s」（只收 7 门技术白名单：%s）" % (label, t, "、".join(SEVEN_TECHS)))

        form = m.get("model_form")
        if form not in MODEL_FORMS:
            err("MODEL-FORM", "%s 的 model_form「%s」不在已登记形态白名单内（允许 7 种：%s）" % (label, form, "、".join(MODEL_FORMS)))
            # model_form 不在白名单时无法确定字段集，跳过该模型的形态专属校验
            continue
        # 模型顶层字段白名单：只允许公共字段与该 model_form 声明的结构字段，未声明字段一律拒收
        for k in sorted(m.keys()):
            if k not in ALLOWED_MODEL_KEYS[form]:
                err("MODEL-UNKNOWN-FIELD", "%s（model_form=%s）含契约未声明字段「%s」；该形态允许的顶层字段为：%s"
                    % (label, form, k, "、".join(ALLOWED_MODEL_KEYS[form])))
        if FORM_TECH[form] not in techs:
            err("MODEL-TECH-MATCH", "%s model_form=%s 要求 strategy.techniques 含「%s」，实际为 %s" % (label, form, FORM_TECH[form], techs))

        for code, msg in internal_model_errors(m):
            err(code, msg)

        # 元素编号模型内唯一（按原始列表查重，防止重复 id 被字典吞掉）
        raw_lists = {
            "状态转移": m.get("transitions"), "判定表": m.get("rules"), "等价类": m.get("classes"),
            "边界值": m.get("boundaries"), "场景": m.get("scenarios"),
        }
        raw_list = raw_lists.get(form)
        if form == "组合" and isinstance(m.get("parameters"), list):
            raw_list = list(model_elements(m).values())
        elif form == "分类树":
            acc = []
            tree_walk(m.get("tree"), acc)
            raw_list = acc
        seen_e = set()
        for it in raw_list or []:
            if isinstance(it, dict):
                eid = it.get("id")
                if eid in seen_e:
                    err("MODEL-EID-DUP", "%s 内编号重复：%s" % (label, eid))
                seen_e.add(eid)

    for tr in docs["model"].get("model_trace", []) or []:
        if not isinstance(tr, dict):
            continue
        _need_text(tr, "basis", "model_trace 行")
        if not tr.get("tm_refs"):
            err("STRUCT-MISSING", "model_trace 行 %r 的 tm_refs 不能为空" % tr.get("basis"))
        for r in tr.get("tm_refs", []) or []:
            if r not in tm_ids:
                err("REF-DANGLING", "model_trace 引用了不存在的模型 %s" % r)

    # 覆盖项与模型对账
    cov_items = docs["case"].get("coverage_items", []) or []
    cases = docs["case"].get("cases", []) or []
    cov_by_id, tc_by_id = {}, {}
    cov_ids, tc_ids = set(), set()
    for c in cov_items:
        if isinstance(c, dict) and "id" in c:
            cov_ids.add(c["id"])
            cov_by_id.setdefault(c["id"], c)
    for c in cases:
        if isinstance(c, dict) and "id" in c:
            tc_ids.add(c["id"])
            tc_by_id.setdefault(c["id"], c)
    data_ids = {d["id"] for d in docs["data"].get("data_items", []) or [] if isinstance(d, dict) and "id" in d}
    env_ids = {e["id"] for e in docs["env"].get("environment_items", []) or [] if isinstance(e, dict) and "id" in e}
    tp_ids = {p["id"] for p in docs["proc"].get("procedures", []) or [] if isinstance(p, dict) and "id" in p}

    rows = docs["case"].get("coverage_map", []) or []
    row_by_tcov = {}
    for r in rows:
        if isinstance(r, dict) and r.get("tcov") not in row_by_tcov:
            row_by_tcov[r.get("tcov")] = r

    used_elements = set()
    ref_count = {}
    tco_model_valid_eids = {}  # (tcov_id, tm_id) -> 有效被引元素列表
    for c in cov_items:
        if not isinstance(c, dict) or "id" not in c:
            err("STRUCT-MISSING", "coverage_items 元素须为带 id 的对象")
            continue
        label = c["id"]
        _need_text(c, "description", label)
        tech = c.get("technique")
        if tech not in SEVEN_TECHS:
            err("COV-TECH-WL", "%s 的 technique「%s」不在 7 门白名单内" % (label, tech))
        if not c.get("trace_refs"):
            err("STRUCT-MISSING", "%s 的 trace_refs 为空（覆盖项必须可追溯到模型元素）" % label)
        for tr in c.get("trace_refs") or []:
            if not isinstance(tr, dict):
                err("REF-DANGLING", "%s 的 trace_refs 项须为对象" % label)
                continue
            tm = tr.get("tm_ref")
            if tm not in tm_ids or tm not in model_by_id:
                err("REF-DANGLING", "%s 的 trace_refs 引用了不存在的模型 %s" % (label, tm))
                continue
            m_obj = model_by_id[tm]
            mform = m_obj.get("model_form")
            if mform in FORM_TECH and tech in SEVEN_TECHS and FORM_TECH[mform] != tech:
                err("MODEL-COV-TECH", "%s 的 technique=%s，但它引用的模型 %s 是 %s（model_form=%s）" % (label, tech, tm, FORM_TECH[mform], mform))
            el_map = model_elements(m_obj)
            infeas_rule_ids = {r["id"] for r in (m_obj.get("rules") or []) if isinstance(r, dict) and r.get("infeasible")} if mform == "判定表" else set()
            valid_here = []
            eids = tr.get("element_ids")
            if not isinstance(eids, list) or not eids:
                err("STRUCT-MISSING", "%s 的 trace_refs（模型 %s）element_ids 必须为非空数组" % (label, tm))
                continue
            for eid in eids:
                if mform == "判定表" and eid in infeas_rule_ids:
                    err("MODEL-INFEAS-EXPORTED", "%s 把判定表不可行规则 %s 导出成了覆盖项（判定表不可行规则只标在模型里写原因，不导出为覆盖项）" % (label, eid))
                elif eid not in el_map:
                    err("REF-ELEMENT-DANGLING", "%s 的 trace_refs 引用 %s 里不存在的模型元素「%s」" % (label, tm, eid))
                else:
                    used_elements.add((tm, eid))
                    ref_count[(tm, eid)] = ref_count.get((tm, eid), 0) + 1
                    valid_here.append(eid)
            tco_model_valid_eids[(label, tm)] = valid_here

    # 模型 → 覆盖项 导出对账（通用 + 各技术专属机械规则）
    excluded_notes = []
    for m in models:
        if not isinstance(m, dict) or "id" not in m:
            continue
        tm = m["id"]
        el_map = model_elements(m)
        for eid, eobj in sorted(el_map.items(), key=lambda kv: _sk(kv[0])):
            why = str(eobj.get("excluded_reason", "")).strip() if isinstance(eobj, dict) else ""
            cnt = ref_count.get((tm, eid), 0)
            if cnt == 0:
                if why:
                    excluded_notes.append("%s.%s（不导出理由：%s）" % (tm, eid, why))
                else:
                    err("MODEL-EXPORT-GAP", "模型元素 %s.%s 未被任何覆盖项 trace_refs 引用，也没有非空 excluded_reason" % (tm, eid))
        form = m.get("model_form")
        if form in ("判定表", "等价类"):
            unit = "可行规则" if form == "判定表" else "等价类"
            for eid, eobj in el_map.items():
                cnt = ref_count.get((tm, eid), 0)
                why = str(eobj.get("excluded_reason", "")).strip() if isinstance(eobj, dict) else ""
                if cnt > 1:
                    err("MODEL-COV-CARDINALITY", "%s 的一对一规则：%s「%s」被 %d 条覆盖项引用（每条应恰好对应 1 条）" % (tm, unit, eid, cnt))
                if cnt == 0 and why:
                    err("MODEL-COV-CARDINALITY", "%s 的 %s「%s」不允许用 excluded_reason 豁免掉对应关系" % (tm, unit, eid))
            for c in cov_items:
                if not isinstance(c, dict):
                    continue
                for tr in c.get("trace_refs") or []:
                    if isinstance(tr, dict) and tr.get("tm_ref") == tm:
                        ve = tco_model_valid_eids.get((c.get("id"), tm), [])
                        if ve and len(ve) != 1:
                            err("MODEL-COV-CARDINALITY", "%s 引了模型 %s 的 %d 个%s %s（覆盖项与%s须一对一）" % (c.get("id"), tm, len(ve), unit, ve, unit))

    # 组合模型覆盖项约束机械检查（同一参数多值 / 命中禁止约束却未标不可行）
    for c in cov_items:
        if not isinstance(c, dict) or "id" not in c:
            continue
        label = c["id"]
        r = row_by_tcov.get(label, {})
        is_infeas_row = r.get("status") == "infeasible"
        has_reason = bool((c.get("infeasible_reason") or "").strip())
        for tr in c.get("trace_refs") or []:
            if not isinstance(tr, dict):
                continue
            m_obj = model_by_id.get(tr.get("tm_ref"))
            if not m_obj or m_obj.get("model_form") != "组合":
                continue
            pv = pv_pairs(m_obj)
            seen_param = {}
            chosen = {}
            for eid in tr.get("element_ids") or []:
                if eid not in pv:
                    continue
                pname, val = pv[eid]["param"], pv[eid]["value"]
                if pname in seen_param and seen_param[pname] != val:
                    err("MODEL-COMB-DUP-PARAM", "%s 的一个组合里同一参数「%s」取了两个值：%s 和 %s" % (label, pname, seen_param[pname], val))
                seen_param[pname] = val
                chosen[pname] = val
            for con in m_obj.get("constraints") or []:
                if not isinstance(con, dict):
                    continue
                forbid = con.get("forbid") or {}
                if forbid and all(chosen.get(k) == v for k, v in forbid.items()):
                    if not (is_infeas_row and has_reason):
                        err("MODEL-COMB-CONSTRAINT", "%s 的取值组合命中模型 %s 的禁止约束 %s（forbid=%s，%s），但未按不可行覆盖项标记并写原因"
                            % (label, m_obj.get("id"), con.get("id"), forbid, con.get("reason", "")))

    # 用例机械检查
    for c in cases:
        if not isinstance(c, dict) or "id" not in c:
            err("STRUCT-MISSING", "cases 元素须为带 id 的对象")
            continue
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

    # 对应表与不可行结构（票 07）
    used_tc = set()
    seen_row_tcov = set()
    for r in rows:
        if not isinstance(r, dict):
            err("COV-MAP-DANGLING", "对应表行须为对象")
            continue
        tid = r.get("tcov")
        if tid not in cov_ids:
            err("COV-MAP-DANGLING", "对应表列了不存在的覆盖项 %s" % tid)
            continue
        if tid in seen_row_tcov:
            err("COV-MAP-DUP", "对应表里 %s 出现多行" % tid)
        seen_row_tcov.add(tid)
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
    for cid in sorted(cov_ids - seen_row_tcov, key=_sk):
        err("COV-MAP-MISSING", "覆盖项 %s 没进对应表" % cid)
    for t in sorted(tc_ids - used_tc, key=_sk):
        err("COV-ORPHAN-TC", "孤儿用例 %s（没有任何对应表行引用它）" % t)

    # 规程
    ordered_in_tp = set()
    for p in docs["proc"].get("procedures", []) or []:
        if not isinstance(p, dict):
            continue
        label = p.get("id", "?")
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

    for d in docs["data"].get("data_items", []) or []:
        for f in ("english_name", "description", "reset_requirement"):
            _need_text(d, f, d.get("id", "?"))
    for e in docs["env"].get("environment_items", []) or []:
        for f in ("english_name", "item_name", "description"):
            _need_text(e, f, e.get("id", "?"))

    # DEC
    ud, md = docs["dec"].get("user_decisions", []) or [], docs["dec"].get("model_decisions", []) or []
    for d in ud + md:
        if not isinstance(d, dict):
            continue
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
            if isinstance(it, dict) and "id" in it:
                seen.setdefault(it["id"], []).append(k)
    for id_str, where in sorted(seen.items()):
        if id_str and len(where) > 1:
            err("ID-DUP", "编号重复定义：%s" % id_str)
    dec_nums = sorted(_num(d.get("id", "")) for d in ud + md if isinstance(d, dict))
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
            old_md = {d["id"]: d for d in old["dec"].get("model_decisions", []) if isinstance(d, dict) and "id" in d}
            cur_md = {d["id"]: d for d in md if isinstance(d, dict) and "id" in d}
            for did in sorted(old_md, key=_sk):
                if did not in cur_md:
                    err("DEC-DEL", "旧模型决策 %s 被删（旧条只增不改）" % did)
                else:
                    changed = [DEC_LABELS[k] for k in DEC_COLS if str(old_md[did].get(k, "")).strip() != str(cur_md[did].get(k, "")).strip()]
                    if changed:
                        err("DEC-MOD", "旧模型决策 %s 被改：%s（旧条只增不改，如需更正请追加新 DEC）" % (did, "、".join(changed)))
            dec_note = "DEC 旧条比对：BASE=%s，用 git show BASE 比对了 %d 条旧模型决策的五栏" % (base[:8], len(old_md))

    lines = ["检查目录：%s | 模型结构契约（7 门技术结构化）" % root.as_posix()]
    if problems:
        lines.append("结果：有 %d 项不符合" % len(problems))
        lines.extend("- [%s] %s" % (c, m) for c, m in problems)
    else:
        lines.append("结果：通过（0 项不符合）")
    lines += ["", "覆盖率（脚本算，N == T）："] + cov_lines
    if excluded_notes:
        lines += ["", "模型元素显式豁免导出（脚本只查非空并列清单；理由是否成立属语义判据 S2）："] + ["- " + s for s in excluded_notes]
    if dec_note:
        lines += ["", dec_note]
    return (1 if problems else 0), "\n".join(lines)


# ------------------------------------------------------------ 审查包（git 版本链）

def _short(v, limit=120):
    s = v if isinstance(v, str) else json.dumps(v, ensure_ascii=False)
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
        om, nm = {x["id"]: x for x in old}, {x["id"]: x for x in new}
        for eid in sorted(set(om) | set(nm), key=_sk):
            p = "%s[id=%s]" % (path, eid)
            if eid not in om:
                out.append("%s：新增元素（内容见第 5 节全文）：id = %s" % (p, eid))
            elif eid not in nm:
                out.append("%s：元素被删（原 id = %s）" % (p, eid))
            else:
                out.extend(diff_paths(om[eid], nm[eid], p))
        return out
    if old != new:
        out.append("%s：%s  →  %s" % (path or "(值)", _short(old), _short(new)))
    return out


def _git(repo: Path, args):
    p = subprocess.run(["git", "-C", str(repo)] + args, capture_output=True, text=True, encoding="utf-8", errors="replace")
    return p.returncode, p.stdout


def build_packet(root: Path, base: str, head: str, src_dirs=None):
    src_dirs = list(src_dirs or [])
    _check_rev(root, base)
    _check_rev(root, head)
    top = _repo_top(root)
    rel_dir = root.resolve().relative_to(top.resolve()).as_posix()
    rel_paths = [("%s/%s" % (rel_dir, fn)) if rel_dir != "." else fn for fn in FILES.values()]
    _, log_txt = _git(top, ["log", "--oneline", "%s..%s" % (base, head)])
    _, stat_txt = _git(top, ["diff", "--stat", "%s..%s" % (base, head), "--"] + rel_paths)
    _, diff_txt = _git(top, ["diff", "-U3", "%s..%s" % (base, head), "--"] + rel_paths)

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
    # 送审范围按六份 JSON 在 BASE..HEAD 内的变更计算；测试依据或源码变更的连带范围规则由派单范围说明给出。

    _, all_changed_files = _git(top, ["diff", "--name-only", "%s..%s" % (base, head)])
    ref_old = []
    for eid in sorted(in_scope, key=_sk):
        for r in refs_of_entry(new_ent[eid]):
            if r in new_ent and r not in in_scope and r not in ref_old:
                ref_old.append(r)
    ref_old.sort(key=_sk)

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
        if not elem_ids:
            continue
        for cid, cobj in sorted(new_ent.items(), key=lambda kv: _sk(kv[0])):
            if not cid.startswith("TCOV-") or cid in in_scope:
                continue
            for tr in cobj.get("trace_refs") or []:
                if tr.get("tm_ref") == eid:
                    hit = sorted(set(tr.get("element_ids") or []) & elem_ids, key=_sk)
                    if hit:
                        affected_tcov.append((cid, hit))

    cov_lines, _ = cov_summary(new)
    model_forms = {m["id"]: m.get("model_form") for m in (new.get("model", {}).get("models") or []) if isinstance(m, dict) and "id" in m}

    lines = [
        "# 审查包（git 版本链区间）",
        "- 区间：`%s..%s`；条目内容取自 `git show <REV>:...`，不看未提交工作区改动。" % (base[:8], head[:8]),
        "",
        "## 1. 区间 git log、diff --stat 与 git diff",
        "```text",
        (log_txt.strip() or "（无提交）"),
        "",
        (stat_txt.strip() or "（无文件变化）"),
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
        "- 变更条目直接引用的未改旧条目（%d）：%s" % (len(ref_old), "、".join(ref_old) or "无"),
        "- 因测试依据或源码变更而连带拉入的未改模型：无（送审范围按六份 JSON 在 BASE..HEAD 内的差异计算；依据/源码变更的连带规则由派单范围说明给出）",
        "- 本区间仓库全部变更文件：%s" % (", ".join(all_changed_files.split()) or "无"),
        "",
        "## 3. 模型字段级变更明细（脚本递归比对新旧 JSON）",
    ]
    any_detail = False
    for eid in changed:
        if eid.startswith("TM-"):
            ds = diff_paths(old_ent[eid], new_ent[eid], path=eid)
            if ds:
                any_detail = True
                lines.append("### %s（model_form=%s，共 %d 处）" % (eid, model_forms.get(eid), len(ds)))
                lines.extend("- " + d for d in ds[:40])
    if not any_detail:
        lines.append("（本次区间无模型本体变化）")

    lines += ["", "## 4. 因模型元素改动而波及的未改覆盖项（element_ids 命中本次被改元素 id）"]
    if affected_tcov:
        for cid, eids in affected_tcov:
            lines.append("- %s（本次被改且被它引用的元素：%s）" % (cid, "、".join(eids)))
    else:
        lines.append("（无）")

    # 4b. 导出豁免专项核对清单（脚本按 git 基准比对机械算出新增/改理由豁免，供 S2 把关）
    def collect_ex(docs_):
        ex = {}
        for m in ((docs_.get("model") or {}).get("models") or []):
            if not isinstance(m, dict) or "id" not in m:
                continue
            for eid, eobj in model_elements(m).items():
                why = str(eobj.get("excluded_reason", "")).strip() if isinstance(eobj, dict) else ""
                if why:
                    ex["%s.%s" % (m["id"], eid)] = (m["id"], eid, why, eobj)
        return ex

    old_ex = collect_ex(old)
    new_ex = collect_ex(new)
    added_ex = sorted(set(new_ex) - set(old_ex), key=_sk)
    changed_ex = sorted(k for k in set(old_ex) & set(new_ex) if old_ex[k][2] != new_ex[k][2])
    cleared_ex = sorted(set(old_ex) - set(new_ex), key=_sk)

    lines += ["", "## 4b. 导出豁免专项核对清单（脚本按 %s..%s 基准比对生成，供语义判据 S2 逐项把关）" % (base[:8], head[:8])]
    lines.append("当前仍生效的豁免总数 %d；其中本次区间新增豁免 %d 项、豁免理由被修改 %d 项、取消豁免 %d 项。" % (
        len(new_ex), len(added_ex), len(changed_ex), len(cleared_ex)))
    lines.append("")
    lines.append("### 本次区间新增豁免（必须逐项审）")
    if added_ex:
        for k in added_ex:
            tm_id, eid, why, eobj = new_ex[k]
            lines.append("- %s：豁免理由原文 = 「%s」" % (k, why))
            lines.append("  元素内容 = `%s`" % json.dumps({kk: vv for kk, vv in eobj.items() if kk != "excluded_reason"}, ensure_ascii=False))
    else:
        lines.append("- （本次区间无新增豁免）")
    lines.append("")
    lines.append("### 本次区间豁免理由被修改（旧理由不能默认继承，必须重审）")
    if changed_ex:
        for k in changed_ex:
            lines.append("- %s：旧理由「%s」 → 新理由「%s」" % (k, old_ex[k][2], new_ex[k][2]))
    else:
        lines.append("- （本次区间无豁免理由修改）")
    if cleared_ex:
        lines += ["", "### 本次区间取消豁免（供知会，通常因已补上覆盖）：" + "、".join(cleared_ex)]
    lines += ["", "### 全量覆盖项追溯索引（供交叉核对「该元素是否已被别处覆盖」：看 description、technique 与 element_ids 是否真对应）"]
    cov_rows = {r.get("tcov"): r for r in (new.get("case", {}).get("coverage_map") or []) if isinstance(r, dict)}
    for c in sorted(new.get("case", {}).get("coverage_items") or [], key=lambda x: _sk(x.get("id", ""))):
        trs = ["%s:%s" % (tr.get("tm_ref"), "/".join(tr.get("element_ids") or [])) for tr in (c.get("trace_refs") or [])]
        st = (cov_rows.get(c.get("id")) or {}).get("status", "?")
        lines.append("- %s（%s，%s）：%s  ← trace_refs: %s" % (c.get("id"), c.get("technique"), st, c.get("description"), "; ".join(trs)))

    lines += ["", "## 5. 范围内条目全文"]
    for eid in sorted(in_scope, key=_sk):
        lines.append("### %s\n```json\n%s\n```" % (eid, json.dumps(new_ent[eid], ensure_ascii=False, indent=2)))

    lines += ["", "## 5b. 测试项源码路径（派单「核对资料目录」，供语义判据 S5 按路径自行读取核对）"]
    if src_dirs:
        lines.append("- 子代理按下列路径用 Read/Grep 核对源码中的数值与条件是否与模型一致；本包不内嵌源码全文，也不按这些路径自动拉未改模型进送审范围：")
        for sd in src_dirs:
            lines.append("- %s" % sd)
    else:
        lines.append("- （本次未传 --src-dir，即未提供测试项源码路径；按现行技能口径未提供时不强制查源码，只对照测试依据文档核对）")

    lines += ["", "## 6. 脚本算的覆盖率（机械结果，子代理不重算，只核对不可行理由）"] + cov_lines
    lines += ["", "## 7. 语义判据全文（模型兜底职责——脚本不判这些，子代理按下列判据审）", "", semantic_criteria_text().strip(), ""]
    text = "\n".join(lines)
    return text, {"lines": len(text.splitlines()), "chars": len(text), "changed": len(changed), "added": len(added),
                  "ref_old": len(ref_old), "src_dirs": src_dirs,
                  "ex_added": len(added_ex), "ex_changed": len(changed_ex)}


# ------------------------------------------------------------ 机械规则清单 与 语义判据全文

def semantic_criteria_text():
    return """【脚本不管、交第 6 步复查子代理按语义判据审的清单（模型兜底职责）】
以下条目收不进固定规则（需要读懂业务语义或源码含义），脚本 check 一律不判、不报错；check 负责把审查所需材料（条目全文、引用关系、覆盖率数字、测试项源码路径清单）备齐：
- S1（不可行理由是否成立）：对覆盖项清单里每条 status=infeasible 的覆盖项，核对其 infeasible_reason 是否真能证明该覆盖项无法执行或无法被覆盖（如边界值不可行点、组合约束冲突是否物理成立）；抽查标了不可行剔除是否按项目口径在 DEC 补记。注意：脚本已查过「status 与 tc_refs/infeasible_reason 字段联动」和「T 扣除」，子代理不重查字段格式，只判理由真伪。
- S2（导出豁免理由是否成立——脚本查手续，模型查真伪）：check 只保证了「没引用的元素必须有非空 excluded_reason、豁免清单已打印、判定表可行规则与等价类不准用豁免跳过一对一」。你要按审查包第 4b 节逐项把关：① 理由类型正不正当——正当豁免是「该测试点已被另一条覆盖项/场景真实覆盖，不必重复导出」或「不在本期测试范围内且有明确依据」；「不重要」「不好构造」「懒得写用例」都不算正当理由；② 交叉核对「别处已覆盖」是否属实——若理由声称已被某个场景或覆盖项覆盖，必须去第 4b 节附的全量覆盖项索引（必要时查对应条目全文）核对那条覆盖项真的包含了这个元素的行为与预期（例如豁免理由说「超时退卡已由 SC-2 覆盖」，就要核对 SC-2 里有没有超时事件，不能只看字面像不像）；③ 豁免后风险有没有漏测——确认被豁免元素对应的业务风险在剩余覆盖项与用例里仍有人管，没有借豁免把整块应测需求删掉。审查范围：第 4b 节已按 git 区间列出「本次新增豁免」和「本次修改了理由的豁免」（首轮 START..HEAD 会自然覆盖全部豁免，复检 FIX_BASE..HEAD 只审本轮新增或改理由的，上一轮已审过的旧豁免不重复审）。
- S3（建模语义是否抓准需求与风险）：模型是否准确反映测试依据——状态集合与转移是否漏了关键业务路径、判定表条件桩/动作桩是否漏了关键原因与结果、分类树的分类是否互斥且穷尽风险维度、等价类划分条件是否合理、组合参数取值是否有代表性、边界区间是否对准规格、场景主/备选流是否覆盖真实业务交互。脚本已查完所有字段自洽与值域，子代理只判断「建出来的模型对不对、全不全」。
- S4（预期与依据一致、用例能判覆盖项）：每条 TC 的预期结果与测试依据是否一致；把这条 TC 放在对应 TCOV 上执行，预期能否真的判出该 TCOV 通过或失败。
- S5（模型数值/口径与测试依据及测试项源码一致）：对照测试依据文档与本包第 5b 节列出的「测试项源码路径」（按路径自行 Read/Grep；若未提供源码路径则只对照测试依据文档核对），核对模型里写明的边界上下限、条件取值、限额数值与源码实际定义是否一致（例如源码中 SINGLE_LIMIT 已改为 80000，而模型边界 max 仍写 50000，即判不符）。脚本 check 不读取源码判数值对错；本条只判数值与口径是否一致，「只改源码未改 JSON 时把哪些模型拉进审查范围」由派单范围决定（连带规则归票 03/04 定）。
- S6（覆盖项→模型追溯关系在业务上成立）：每条覆盖项的 trace_refs（tm_ref + element_ids）指到的模型元素，在业务含义上是否真的是这条覆盖项所测的那个转换/规则/类别/等价类/边界/场景；判定表合并列 merged_note 写的「管哪几种组合」在业务上是否准确（脚本已查非空）。"""


def rules_text():
    lines = [
        "check_docs.py（原型为 proto_full.py）机械检查全清单——以下全部是固定规则，不依赖读懂语义，同一份 JSON 每次跑结果一致：",
        "",
        "A. 文件与输入",
        "- 六份固定英文名的 .json 源文件全部存在、顶层是 JSON 对象、语法合法（否则退出码 2）。",
        "",
        "B. 模型格式化与字段白名单（票 07：能脚本检查的一律格式化）",
        "- model_form 必须在 7 值白名单内：状态转移、判定表、分类树、等价类、组合、边界值、场景（MODEL-FORM）。",
        "- strategy.techniques 非空且每项都在 7 门技术白名单内（MODEL-TECH-WL）。",
        "- 模型顶层按 model_form 执行字段白名单：仅允许公共字段（id、english_name、goal、risk_level、strategy、model_form）加该形态声明的结构字段（组合另含条件可选字段 base_values）；出现任何未声明字段一律报 MODEL-UNKNOWN-FIELD。",
        "- 每个模型的 model_form 对应的技术必须在 strategy.techniques 里（MODEL-TECH-MATCH）。",
        "- 各 model_form 必需字段齐全（MODEL-FIELD-MISSING）、模型内子项编号不重复（MODEL-EID-DUP / 各门专属 ID 码）。",
        "",
        "C. 7 门模型内部机械校验（全部真实执行）",
        "- 状态转移：states 非空无重复（MODEL-STATES）；transitions 非空；from/to ∈ states（MODEL-STATE-REF）；event/action 非空（MODEL-TRANS-FIELD）；(from, event, guard) 不重复（MODEL-TRANS-DUP）。",
        "- 判定表：条件桩/动作桩非空、id 唯一、条件 values 非空（MODEL-COND）；规则 conditions/actions 键集合与桩完全一致（MODEL-RULE-KEYS）；条件取值 ∈ values ∪ {-}（MODEL-COND-VAL）；infeasible 为布尔（MODEL-INFEAS-FLAG）；可行规则动作只能 Y/N，不可行规则动作可 Y/N/-（MODEL-ACT-VAL）；条件组合字典不完全重复（MODEL-RULE-DUP）；不可行规则 infeasible_reason 非空（MODEL-INFEAS-REASON）；条件含合并符「-」时 merged_note 非空（MODEL-MERGED-NOTE，来自判定表测试.md:19）。",
        "- 分类树：根节点含 children、至少一个叶子（MODEL-TREE-EMPTY）；节点 id 全树非空唯一、label 非空（MODEL-TREE-ID）；同一父节点下子节点 label 不重复（MODEL-TREE-DUP）。",
        "- 等价类：classes 非空、id 非空唯一（MODEL-EC-EMPTY / MODEL-EC-ID）；kind ∈ {有效, 无效}（MODEL-EC-KIND）；stage ∈ {输入处理, 内部处理, 输出处理}（MODEL-EC-STAGE）；group/condition 非空（MODEL-EC-COND）。",
        "- 组合：strength ∈ {完全组合, 成对测试, 单一选择, 基本选择}（MODEL-CT-STRENGTH）；parameters 非空、id 与 name 唯一、values 非空无重复（MODEL-CT-PARAM）；基本选择档位 base_values 为每个参数配齐合法基本值（MODEL-CT-BASE）；constraints 每项 id 非空唯一、forbid 非空且键值都在参数表里、reason 非空（MODEL-CT-CON）。",
        "- 边界值：boundary_method ∈ {二值边界, 三值边界}（MODEL-BV-METHOD）；classes 区间 id 唯一、min<=max 且 step>0（MODEL-BV-RANGE）；boundaries 非空、id 唯一（MODEL-BV-ID）；boundary.class_id ∈ classes（MODEL-BV-REF）、side ∈ {lower, upper}（MODEL-BV-SIDE）、boundary.value 等于对应区间 min 或 max（MODEL-BV-VALUE）。",
        "- 场景：actors 非空 id 唯一；steps 非空、id 唯一、actor ∈ actors（MODEL-SC-ACTOR）、action 非空（MODEL-SC-STEP）；scenarios 非空 id 唯一（MODEL-SC-ID）、kind ∈ {主场景, 备选场景} 且至少一个主场景（MODEL-SC-MAIN）、title 与 step_ids 非空且 step_ids 全在 steps 里（MODEL-SC-STEP）。",
        "",
        "D. 模型 ↔ 覆盖项机械对账",
        "- 覆盖项 technique ∈ 7 门白名单（COV-TECH-WL）；trace_refs 非空、tm_ref 存在（REF-DANGLING）、element_ids 为非空数组且每个 id 在该模型可导出元素里（REF-ELEMENT-DANGLING）。",
        "- 判定表不可行规则禁止导出为覆盖项（MODEL-INFEAS-EXPORTED，依据 覆盖率与完成准则.md:25 与判定表测试.md）。",
        "- 覆盖项 technique 与所引模型 model_form 对应的技术一致（MODEL-COV-TECH）。",
        "- 导出对账（MODEL-EXPORT-GAP）：每个可导出模型元素至少被一条 TCOV 引用，或有非空 excluded_reason（脚本只查非空并在报告末尾列豁免清单；理由交 S2，审查包第 4b 节按 git 区间单列新增/改理由豁免与全量覆盖项索引供模型把关）。",
        "- 一对一基数规则（MODEL-COV-CARDINALITY）：判定表可行规则与等价类的覆盖项须一对一（一条 TCOV 对这类模型只引 1 个元素、同一元素不被多条 TCOV 重复引用、不允许用 excluded_reason 豁免一对一）。",
        "- 组合覆盖项（MODEL-COMB-DUP-PARAM / MODEL-COMB-CONSTRAINT）：一条组合 TCOV 里同一参数不得取两个值；若组合命中模型 constraints 的 forbid 禁止组合，则该 TCOV 必须 status=infeasible 且 infeasible_reason 非空（否则退 1；理由成不成交 S1）。",
        "- model_trace（现行「依据 → 模型」表）：basis 非空、tm_refs 非空且引用的模型存在；脚本不按它自动拉模型进送审范围。",
        "- 审查包材料（packet 命令）：--src-dir 指定的测试项源码路径写入第 5b 节供 S5 按路径读取核对，不内嵌源码全文；依据/源码变更的连带范围由派单范围说明决定。",
        "",
        "E. 其余五份与版本链（沿用已定票 07 口径）",
        "- 编号与命名：条目 id 全局唯一（ID-DUP）、TM/DEC 等形制、english_name 为 ^[a-z][a-z0-9_]*$（STRUCT-NAME）。",
        "- 用例字段与引用：goal/input/expected 非空、assertion_layer ∈ {落在输出上, 要读执行过程}（STRUCT-LAYER）；data_refs/env_refs/pre_tc_refs 闭合；正文 DATA/ENV/TC 编号写进对应引用数组（REF-BODY）。",
        "- 对应表与不可行结构（INFEAS-* / COV-*）：status ∈ covered/infeasible/uncovered；infeasible 必须 tc_refs 空且覆盖项 infeasible_reason 非空；covered 必须 tc_refs 非空；无孤儿 TC、无缺行/多行对应表。",
        "- 覆盖率（脚本算）：按 TCOV technique 分组，T=该组非不可行覆盖项条数（剔除 status=infeasible 或有 infeasible_reason 的），N=covered 且 tc_refs 非空的条数，判 N==T（COV-NOT-MET）。",
        "- 规程与执行器：executor/change_scope 合法、执行器与 TC assertion_layer 配对（REF-EXEC-LAYER）、每条 TC 排进某规程（REF-TP-MISSING）、规程引用闭合。",
        "- DEC：user_decisions/model_decisions 来源与分块一致、step 形如「第 0 步」～「第 6 步」、五栏非空、编号 1 起连号（DEC-GAP 等）。",
        "- --base <REV>（git 版本链）：脚本用 git show BASE:... 读基线 Decision Basis.json，机械比对旧模型决策 model_decisions 的 id 与五栏（step/decision/alternatives/rationale/source，去首尾空白逐字比），被删报 DEC-DEL、被改报 DEC-MOD；BASE 无该文件或不在 git 仓库时跳过并在输出打印说明。",
        "- 退出码：0 通过 / 1 有不符合项 / 2 输入或参数错。范围对账（源码/测试全集）归票 04，本 T1 原型未展开。",
    ]
    return "\n".join(lines)


def main(argv=None):
    sys.stdout.reconfigure(encoding="utf-8")
    argv = list(sys.argv[1:] if argv is None else argv)
    if not argv:
        return 2
    sub = argv[0]
    try:
        if sub == "check":
            base = argv[argv.index("--base") + 1] if "--base" in argv else None
            code, text = check_docs(Path(argv[1]), base)
            print(text)
            return code
        if sub == "rules":
            print(rules_text())
            return 0
        if sub == "semantic-criteria":
            print(semantic_criteria_text())
            return 0
        if sub == "packet":
            repo = Path(argv[argv.index("--repo") + 1])
            base = argv[argv.index("--base") + 1]
            head = argv[argv.index("--head") + 1]
            out = Path(argv[argv.index("--out") + 1]) if "--out" in argv else None
            src_dirs = [argv[i + 1] for i, a in enumerate(argv[:-1]) if a == "--src-dir"]
            text, info = build_packet(repo, base, head, src_dirs=src_dirs)
            if out:
                out.parent.mkdir(parents=True, exist_ok=True)
                out.write_text(text, encoding="utf-8")
            print("已生成审查包：%d 行 / %d 字符；新增条目 %d、改动条目 %d、直接引用旧条目 %d；豁免新增/改理由 = %d/%d；测试项源码路径（第 5b 节列出）= %s"
                  % (info["lines"], info["chars"], info["added"], info["changed"], info["ref_old"],
                     info["ex_added"], info["ex_changed"], "、".join(info["src_dirs"]) or "未传"))
            if out:
                print("包文件：%s" % out.as_posix())
            return 0
    except InputError as e:
        print("输入错误：%s" % e)
        return 2
    print("不认识的命令：%s" % sub)
    return 2


if __name__ == "__main__":
    sys.exit(main())
