"""搭 T1 双方案对比沙盒并真实跑场景，产出 records.json 与 sample-output/。

在 prototype-t1/ 下运行：python build_demo.py
"""
import copy
import json
import os
import re
import shutil
import stat
import subprocess
import sys
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
SANDBOX = BASE_DIR / "sandbox"
OUT = BASE_DIR / "sample-output"

FILES = {
    "model": "Test Model Specification.json",
    "case": "Test Case Specification.json",
    "proc": "Test Procedure Specification.json",
    "data": "Test Data Requirements.json",
    "env": "Test Environment Requirements.json",
    "dec": "Decision Basis.json",
}

SRC_CODE = '''"""限额与手续费参数表（被测项目已有的工作产品，TM-4 直接引用它当模型）。"""

SINGLE_LIMIT = 50000        # 单笔限额（元）
DAILY_LIMIT = 200000        # 单卡日累计限额（元）
FEE_RATE = 0.005            # 跨行手续费率
'''


def rmtree(path: Path):
    def _onexc(func, p, exc):
        os.chmod(p, stat.S_IWRITE)
        func(p)
    if path.exists():
        shutil.rmtree(path, onexc=_onexc)


def base_docs_v3():
    model = {
        "models": [
            {
                "id": "TM-1", "english_name": "atm_session_state", "goal": "覆盖 ATM 会话的状态转换",
                "risk_level": "高", "strategy": {"techniques": ["状态转移测试"], "note": "按 N=1 转换覆盖；取款收费规则另由判定表补"},
                "source_kind": "modeled", "source_ref": "", "model_form": "状态转移",
                "states": ["待机", "已插卡", "已验证", "处理中"],
                "transitions": [
                    {"id": "T1", "from": "待机", "event": "插卡", "guard": "", "to": "已插卡", "action": "读取卡信息"},
                    {"id": "T2", "from": "已插卡", "event": "输入密码", "guard": "卡有效", "to": "已验证", "action": "显示菜单"},
                    {"id": "T3", "from": "已验证", "event": "超时", "guard": "超过 60 秒未操作", "to": "待机", "action": "退卡并提示超时"},
                    {"id": "T4", "from": "已验证", "event": "确认取款", "guard": "金额不超过可用余额", "to": "处理中", "action": "扣款并吐钞"},
                    {"id": "T5", "from": "处理中", "event": "出钞完成", "guard": "", "to": "待机", "action": "退卡"},
                ],
            },
            {
                "id": "TM-2", "english_name": "card_and_limit_rules", "goal": "覆盖卡挂失状态与单笔限额组合的收费与拒绝规则",
                "risk_level": "高", "strategy": {"techniques": ["判定表测试"], "note": "按规则覆盖"},
                "source_kind": "modeled", "source_ref": "", "model_form": "判定表",
                "condition_stubs": [
                    {"id": "C1", "name": "卡未挂失", "values": ["Y", "N"]},
                    {"id": "C2", "name": "卡已挂失", "values": ["Y", "N"]},
                    {"id": "C3", "name": "单笔金额未超限额", "values": ["Y", "N"]},
                ],
                "action_stubs": [
                    {"id": "A1", "name": "允许出钞"},
                    {"id": "A2", "name": "拒绝交易并提示原因"},
                ],
                "rules": [
                    {"id": "R1", "conditions": {"C1": "Y", "C2": "N", "C3": "Y"}, "actions": {"A1": "Y", "A2": "N"},
                     "infeasible_reason": "", "is_infeasible_rule": False},
                    {"id": "R2", "conditions": {"C1": "N", "C2": "Y", "C3": "-"}, "actions": {"A1": "N", "A2": "Y"},
                     "infeasible_reason": "", "is_infeasible_rule": False},
                    {"id": "R3", "conditions": {"C1": "Y", "C2": "N", "C3": "N"}, "actions": {"A1": "N", "A2": "Y"},
                     "infeasible_reason": "", "is_infeasible_rule": False},
                    {"id": "R4", "conditions": {"C1": "Y", "C2": "Y", "C3": "-"}, "actions": {"A1": "-", "A2": "-"},
                     "infeasible_reason": "同一张卡不可能在同一时刻既未挂失又已挂失，该条件组合物理不可构造",
                     "is_infeasible_rule": True},
                ],
            },
            {
                "id": "TM-3", "english_name": "withdraw_input_tree", "goal": "按金额档与渠道划分取款请求输入分类",
                "risk_level": "中", "strategy": {"techniques": ["分类树方法"], "note": "覆盖项取类别组合"},
                "source_kind": "modeled", "source_ref": "", "model_form": "分类树",
                "tree": {
                    "id": "ROOT", "label": "取款请求输入", "children": [
                        {"id": "CAT-AMT", "label": "金额档", "children": [
                            {"id": "L-AMT-S", "label": "小额（<=1000）", "children": []},
                            {"id": "L-AMT-M", "label": "中额（1000-50000）", "children": []},
                            {"id": "L-AMT-L", "label": "超限（>50000）", "children": []},
                        ]},
                        {"id": "CAT-CH", "label": "渠道", "children": [
                            {"id": "L-CH-SELF", "label": "本行 ATM", "children": []},
                            {"id": "L-CH-OTHER", "label": "跨行 ATM", "children": []},
                        ]},
                    ],
                },
            },
            {
                "id": "TM-4", "english_name": "limit_parameters_ref", "goal": "覆盖限额与费率参数取值边界",
                "risk_level": "中", "strategy": {"techniques": ["边界值分析"], "note": "直接引用已有的限额参数表作为模型"},
                "source_kind": "reference", "source_ref": "src/limit_rules.py", "model_form": "外部引用",
                "elements_index": [
                    {"id": "PARAM-1", "label": "SINGLE_LIMIT（单笔限额，当前 50000）"},
                    {"id": "PARAM-2", "label": "DAILY_LIMIT（日累计限额，当前 200000）"},
                    {"id": "PARAM-3", "label": "FEE_RATE（跨行手续费率，当前 0.005）"},
                ],
            },
        ],
        "model_trace": [
            {"basis": "需求 REQ-ATM-01 会话状态流转", "tm_refs": ["TM-1"], "note": ""},
            {"basis": "需求 REQ-ATM-02 挂失与限额规则", "tm_refs": ["TM-2"], "note": ""},
            {"basis": "需求 REQ-ATM-03 金额与渠道输入域", "tm_refs": ["TM-3"], "note": ""},
            {"basis": "工作产品 src/limit_rules.py 参数定义", "tm_refs": ["TM-4"], "note": ""},
        ],
    }

    def tcov(i, name, desc, tech, var, tm, elems, infeas=""):
        return {
            "id": "TCOV-%d" % i, "english_name": name, "description": desc, "risk_level": "中",
            "technique": tech, "variant": var,
            "trace_refs": [{"tm_ref": tm, "element_ids": elems}], "infeasible_reason": infeas,
        }

    cov = [
        tcov(1, "insert_card", "待机插卡进入已插卡", "状态转移测试", "N=1 转换覆盖", "TM-1", ["T1"]),
        tcov(2, "verify_password", "已插卡密码正确进入已验证", "状态转移测试", "N=1 转换覆盖", "TM-1", ["T2"]),
        tcov(3, "timeout_eject", "已验证超时退卡回待机", "状态转移测试", "N=1 转换覆盖", "TM-1", ["T3"]),
        tcov(4, "confirm_withdraw", "已验证确认取款进入处理中", "状态转移测试", "N=1 转换覆盖", "TM-1", ["T4"]),
        tcov(5, "cash_out_done", "处理中出钞完成回待机", "状态转移测试", "N=1 转换覆盖", "TM-1", ["T5"]),
        tcov(6, "rule_r1_ok", "规则 R1：卡正常且未超限额允许出钞", "判定表测试", "规则覆盖", "TM-2", ["R1"]),
        tcov(7, "rule_r2_stolen", "规则 R2：已挂失拒绝交易", "判定表测试", "规则覆盖", "TM-2", ["R2"]),
        tcov(8, "rule_r3_overlimit", "规则 R3：超单笔限额拒绝交易", "判定表测试", "规则覆盖", "TM-2", ["R3"]),
        tcov(9, "rule_r4_impossible", "规则 R4：既未挂失又已挂失（不可行规则）", "判定表测试", "规则覆盖", "TM-2", ["R4"],
             infeas="同一张卡同一时刻挂失状态互斥，物理上构造不出既未挂失又已挂失的输入"),
        tcov(10, "small_self", "小额在本行 ATM 取款", "分类树方法", "两分类组合覆盖", "TM-3", ["L-AMT-S", "L-CH-SELF"]),
        tcov(11, "mid_self", "中额在本行 ATM 取款", "分类树方法", "两分类组合覆盖", "TM-3", ["L-AMT-M", "L-CH-SELF"]),
        tcov(12, "overlimit_tree", "超限金额档在 ATM 取款被拒", "分类树方法", "两分类组合覆盖", "TM-3", ["L-AMT-L"]),
        tcov(13, "mid_other", "中额在跨行 ATM 取款", "分类树方法", "两分类组合覆盖", "TM-3", ["L-AMT-M", "L-CH-OTHER"]),
        tcov(14, "limit_edges", "单笔与日累计限额参数边界", "边界值分析", "", "TM-4", ["PARAM-1", "PARAM-2"]),
        tcov(15, "fee_rate_edge", "跨行手续费率参数取值", "边界值分析", "", "TM-4", ["PARAM-3"]),
    ]

    def case(i, name, goal, inp, exp, layer):
        return {
            "id": "TC-%d" % i, "english_name": name, "goal": goal, "risk_level": "中",
            "preconditions": "测试环境就绪（ENV-1）", "input": inp, "expected": exp,
            "assertion_layer": layer, "data_refs": ["DATA-1"], "env_refs": ["ENV-1"], "pre_tc_refs": [],
        }

    cases = [
        case(1, "tc_insert_card", "验证插卡进入已插卡", "插入有效银行卡（DATA-1）", "屏幕进入密码输入页，读卡成功", "落在输出上"),
        {**case(2, "tc_verify_pwd", "验证密码正确进入已验证", "输入正确密码 DATA-2", "屏幕显示主菜单，会话进入已验证", "落在输出上"), "data_refs": ["DATA-1", "DATA-2"]},
        case(3, "tc_timeout", "验证超时退卡", "进入已验证后静置超过 60 秒", "ATM 退卡并提示超时，会话回待机", "落在输出上"),
        case(4, "tc_confirm", "验证确认取款进入处理中", "输入合规金额并确认", "屏幕显示处理中，进入扣款流程", "落在输出上"),
        case(5, "tc_done", "验证出钞完成退卡", "处理中模拟出钞完成信号", "现金吐出、卡片退回、会话回待机", "落在输出上"),
        case(6, "tc_rule_r1", "验证规则 R1 出钞", "正常未挂失卡、金额未超单笔限额", "允许出钞且不拒绝", "落在输出上"),
        case(7, "tc_rule_r2", "验证规则 R2 拒绝挂失卡", "已挂失卡发起取款", "拒绝交易并提示卡片状态异常", "落在输出上"),
        case(8, "tc_rule_r3", "验证规则 R3 拒绝超额", "未挂失卡、金额超单笔限额", "拒绝交易并提示超过单笔限额", "落在输出上"),
        case(9, "tc_small_self_flow", "小额本行渠道界面流程", "小额金额在本行 ATM 界面完整操作", "页面金额确认与回执文案符合小额流程", "要读执行过程"),
        case(10, "tc_mid_self_flow", "中额本行渠道界面流程", "中额金额在本行 ATM 界面完整操作", "页面确认与回执流程符合中额规则", "要读执行过程"),
        case(11, "tc_overlimit_flow", "超限界面提示流程", "超限金额在界面提交", "界面弹出超限提示且不进入出钞动画", "要读执行过程"),
        case(12, "tc_mid_other_flow", "中额跨行渠道界面流程", "中额金额在跨行界面操作", "页面显示跨行手续费确认提示", "要读执行过程"),
        case(13, "tc_param_limit", "限额参数边界校验", "按 PARAM-1 与 PARAM-2 边界值输入", "参数返回值与 src/limit_rules.py 一致", "落在输出上"),
        case(14, "tc_param_fee", "手续费率参数取值校验", "按 PARAM-3 触发跨行手续费计算", "手续费按 FEE_RATE 计算结果一致", "落在输出上"),
    ]

    cmap = []
    for i in range(1, 16):
        tcov_id = "TCOV-%d" % i
        if tcov_id == "TCOV-9":
            cmap.append({"tcov": tcov_id, "status": "infeasible", "tc_refs": []})
        else:
            # 映射：TCOV-10..13 -> TC-9..12；TCOV-14..15 -> TC-13..14
            mapping = {10: 9, 11: 10, 12: 11, 13: 12, 14: 13, 15: 14}
            tnum = mapping.get(i, i)
            cmap.append({"tcov": tcov_id, "status": "covered", "tc_refs": ["TC-%d" % tnum]})

    case_doc = {"coverage_items": cov, "cases": cases,
                "common_preconditions": "ATM 模拟器处于干净初始状态，测试卡余额充足。", "coverage_map": cmap}

    proc = {
        "procedures": [
            {"id": "TP-1", "english_name": "run_script_atm_cases", "goal": "跑可由脚本判结果的用例",
             "risk_level": "中", "executor": "脚本", "change_scope": "只读", "startup": "启动模拟器（ENV-1）",
             "ordered_tc_refs": ["TC-1", "TC-2", "TC-3", "TC-4", "TC-5", "TC-6", "TC-7", "TC-8", "TC-13", "TC-14"],
             "relation": "先于 TP-2", "stop_condition": "非零退出即停", "env_refs": ["ENV-1"], "data_refs": ["DATA-1"], "tp_refs": ["TP-2"]},
            {"id": "TP-2", "english_name": "run_process_atm_cases", "goal": "跑需读界面过程的用例",
             "risk_level": "中", "executor": "子代理", "change_scope": "只读", "startup": "准备干净环境（ENV-1）",
             "ordered_tc_refs": ["TC-9", "TC-10", "TC-11", "TC-12"],
             "relation": "在 TP-1 后执行", "stop_condition": "四条判完结束", "env_refs": ["ENV-1"], "data_refs": [], "tp_refs": ["TP-1"]},
        ],
        "batches": [
            {"batch": "脚本批", "tp_ref": "TP-1", "target": "tests/", "note": "unittest"},
            {"batch": "评测批", "tp_ref": "TP-2", "target": "cases/", "note": "评测用例"},
        ],
    }
    data = {"data_items": [
        {"id": "DATA-1", "english_name": "test_card", "description": "未挂失测试卡（DATA-1）", "reset_requirement": "用例间恢复", "body_text": ""},
        {"id": "DATA-2", "english_name": "pin_code", "description": "测试卡密码", "reset_requirement": "无需", "body_text": ""},
    ]}
    # 正文 DATA-1/DATA-2 必须与 data_refs 对齐：TC-1 input 提到 DATA-1、TC-2 input 提到 DATA-2，其他 TC 的 input 没写 DATA- 但 data_refs 有 DATA-1（允许多写，REF-BODY 只查正文有字段无）
    env = {"environment_items": [
        {"id": "ENV-1", "english_name": "atm_simulator", "item_name": "ATM 模拟器环境", "description": "Python 3.13 模拟器可运行"},
    ]}
    dec = {
        "user_decisions": [
            {"id": "DEC-1", "step": "第 0 步", "decision": "本期只测取款主流程与限额", "alternatives": "含转账", "rationale": "用户限定本期范围", "source": "用户给的"},
        ],
        "model_decisions": [
            {"id": "DEC-2", "step": "第 2 步", "decision": "会话模型用状态转移 N=1", "alternatives": "0-switch", "rationale": "转换少可列全", "source": "从测试项推的"},
            {"id": "DEC-3", "step": "第 3 步", "decision": "判定表 R4 标为不可行规则", "alternatives": "不列 R4", "rationale": "条件桩互斥列出便于说明", "source": "技能定的"},
            {"id": "DEC-4", "step": "第 5 步", "decision": "限额参数模型直接引用 limit_rules.py", "alternatives": "抄录参数进文档", "rationale": "避免副本与代码不一致", "source": "从测试项推的"},
        ],
    }
    return {"model": model, "case": case_doc, "proc": proc, "data": data, "env": env, "dec": dec}


# ------------------------------------------------------------ v3 -> v2 模型转换（保证内容同源）

def to_v2_model(m):
    out = {k: copy.deepcopy(v) for k, v in m.items()
           if k not in ("model_form", "states", "transitions", "condition_stubs", "action_stubs", "rules", "tree", "elements_index")}
    els, notes = [], ""
    if m.get("model_form") == "状态转移":
        notes = "状态集合：" + "、".join(m["states"])
        for t in m["transitions"]:
            d = "起始状态：%s；事件：%s" % (t["from"], t["event"])
            if t.get("guard"):
                d += "；事件守护：%s" % t["guard"]
            d += "；结束状态：%s；动作与输出：%s" % (t["to"], t["action"])
            e = {"id": t["id"], "detail": d}
            if t.get("excluded_reason"):
                e["excluded_reason"] = t["excluded_reason"]
            els.append(e)
    elif m.get("model_form") == "判定表":
        cmap_names = {c["id"]: c["name"] for c in m["condition_stubs"]}
        amap_names = {a["id"]: a["name"] for a in m["action_stubs"]}
        notes = "条件取值域：" + "；".join("%s（%s）∈ %s" % (c["id"], c["name"], c["values"]) for c in m["condition_stubs"])
        for r in m["rules"]:
            cond = "，".join("%s（%s）=%s" % (k, cmap_names[k], v) for k, v in r["conditions"].items())
            act = "，".join("%s（%s）=%s" % (k, amap_names[k], v) for k, v in r["actions"].items())
            prefix = "（不可行规则）" if r.get("is_infeasible_rule") else ""
            d = "%s条件：%s；动作：%s" % (prefix, cond, act)
            if r.get("infeasible_reason"):
                d += "；不可行原因：%s" % r["infeasible_reason"]
            els.append({"id": r["id"], "detail": d})
    elif m.get("model_form") == "分类树":
        notes = "分类树为两层结构，测试覆盖项取类别组合（trace_refs 一次引用多个叶子 id）"

        def walk(node, cat_path):
            kids = node.get("children") or []
            if not kids:
                els.append({"id": node["id"], "detail": "分类路径：%s；类别：%s" % (cat_path, node["label"])})
            else:
                for k in kids:
                    walk(k, (cat_path + " / " if cat_path else "") + node["label"])

        for top in m["tree"]["children"]:
            for sub in top["children"]:
                walk(sub, top["label"])
    elif m.get("model_form") == "外部引用":
        notes = "模型本体直接引用外部工作产品 %s，本体不在此重复抄录；下面只列供追溯引用的元素索引。" % m["source_ref"]
        for e in m["elements_index"]:
            els.append({"id": e["id"], "detail": e["label"] + "（来自 " + m["source_ref"] + "）"})
    out["elements"] = els
    out["notes"] = notes
    return out


def base_docs_v2(v3):
    out = copy.deepcopy(v3)
    out["model"] = {
        "models": [to_v2_model(m) for m in v3["model"]["models"]],
        "model_trace": copy.deepcopy(v3["model"]["model_trace"]),
    }
    return out


def write_docs(root: Path, docs):
    root.mkdir(parents=True, exist_ok=True)
    (root / "src").mkdir(parents=True, exist_ok=True)
    (root / "src/limit_rules.py").write_text(SRC_CODE, encoding="utf-8")
    for k, fn in FILES.items():
        (root / fn).write_text(json.dumps(docs[k], ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def load_dir_docs(root: Path):
    return {k: json.loads((root / fn).read_text(encoding="utf-8")) for k, fn in FILES.items()}


def run_cmd(argv, cwd=BASE_DIR):
    p = subprocess.run(argv, cwd=str(cwd), capture_output=True, text=True, encoding="utf-8", errors="replace")
    out = p.stdout or ""
    if p.stderr:
        out += "\n[stderr]\n" + p.stderr
    shown = []
    for a in argv:
        s = str(a)
        if s == sys.executable:
            shown.append("python")
        elif s.endswith("proto_t1.py"):
            shown.append("proto_t1.py")
        elif str(BASE_DIR) in s:
            shown.append(s.replace(str(BASE_DIR) + "\\", "").replace(str(BASE_DIR) + "/", "").replace("\\", "/"))
        else:
            shown.append(s.replace("\\", "/"))
    return {"cmd": " ".join(shown), "exit": p.returncode, "out": out.rstrip("\n")}


def git(d, *args):
    env = dict(os.environ, GIT_AUTHOR_DATE="2026-12-30T12:00:00", GIT_COMMITTER_DATE="2026-12-30T12:00:00")
    p = subprocess.run(["git", "-C", str(d)] + list(args), capture_output=True, text=True, encoding="utf-8", errors="replace", env=env)
    if p.returncode != 0:
        raise RuntimeError("git %s: %s" % (" ".join(args), p.stderr))
    return p.stdout


def commit_all(d, msg):
    git(d, "add", "-A")
    git(d, "-c", "commit.gpgsign=false", "commit", "-q", "-m", msg)
    return git(d, "rev-parse", "HEAD").strip()


def get_m(docs, mid):
    return next(m for m in docs["model"]["models"] if m["id"] == mid)


def get_c(docs, cid):
    return next(c for c in docs["case"]["coverage_items"] if c["id"] == cid)


def run_pair(sid, title, desc, m_v3, m_v2, note="", pair_compare=True):
    """m_v3(docs) 改结构化模型（v3 与 v4 的结构分支字段相同），m_v2(docs) 改方案 2 文档。三套各自跑 check。"""
    results = {}
    for variant, fn, base_name in (("v2", m_v2, "v2-base"), ("v3", m_v3, "v3-base"), ("v4", m_v3, "v4-base")):
        src_base = SANDBOX / base_name
        d = SANDBOX / "cases" / sid / variant
        if d.exists():
            shutil.rmtree(d)
        shutil.copytree(src_base, d)
        docs = load_dir_docs(d)
        fn(docs)
        for k, fnm in FILES.items():
            (d / fnm).write_text(json.dumps(docs[k], ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        rel = "sandbox/cases/%s/%s" % (sid, variant)
        results[variant] = run_cmd(["python", "proto_t1.py", "check", rel, "--variant", variant])
    return {"id": sid, "title": title, "desc": desc, "v2": results["v2"], "v3": results["v3"], "v4": results["v4"], "note": note}


def docs_v4_base_of(docs_v3):
    d = copy.deepcopy(docs_v3)
    for m in d["model"]["models"]:
        m["notes"] = ""
    get_m(d, "TM-1")["notes"] = "补充背景：本状态机只覆盖联机交易时段的会话；日切对账时段 ATM 暂停对外服务，不属于这里的会话状态转换（背景说明，不导出为覆盖项）。"
    return d


def build_custom_tm5_docs(base_docs):
    d = copy.deepcopy(base_docs)
    d["model"]["models"].append({
        "id": "TM-5", "english_name": "cross_channel_recovery", "goal": "覆盖跨渠道超时冲正与补偿的三个场景片段",
        "risk_level": "高", "strategy": {"techniques": ["场景测试"], "note": "三方异步交互场景片段"},
        "source_kind": "modeled", "source_ref": "", "model_form": "自定义",
        "custom_form_reason": "交互跨 ATM、收银前置与银行核心三方异步消息，含重试窗口与次日对账补偿，用单一状态集合或条件桩列不全，用带编号场景片段表达",
        "elements": [
            {"id": "S1", "detail": "正常联机恢复：ATM 发起超时冲正，收到核心冲正成功确认后，向客户提示未扣款"},
            {"id": "S2", "detail": "异常联机恢复：冲正超时未收到核心确认，生成差错单并打印提示凭条"},
            {"id": "S3", "detail": "次日对账补偿：上一日差错单在核心对账文件到达后自动核对平账"},
        ],
        "notes": "三方报文字段格式见项目接口规范（此处只列三个场景片段元素，不重复抄报文字段）。",
    })
    new_cov = [
        ("TCOV-16", "recover_ok", "场景片段 S1：超时冲正成功提示未扣款", ["S1"]),
        ("TCOV-17", "recover_timeout_voucher", "场景片段 S2：冲正超时生成差错单与凭条", ["S2"]),
        ("TCOV-18", "reconcile_next_day", "场景片段 S3：次日对账补偿平账", ["S3"]),
    ]
    for cid, name, desc, elems in new_cov:
        d["case"]["coverage_items"].append({
            "id": cid, "english_name": name, "description": desc, "risk_level": "高",
            "technique": "场景测试", "variant": "基本流与异常流片段",
            "trace_refs": [{"tm_ref": "TM-5", "element_ids": elems}], "infeasible_reason": "",
        })
    extra_cases = [
        ("TC-15", "tc_recover_ok", "验证冲正成功提示未扣款", "模拟核心在超时前返回冲正成功确认", "界面提示交易未完成未扣款，流水无扣账", "落在输出上"),
        ("TC-16", "tc_recover_voucher", "验证冲正超时生成凭条", "模拟核心在冲正窗口内不返回确认", "打印提示凭条并生成差错单记录", "落在输出上"),
        ("TC-17", "tc_reconcile", "验证次日对账补偿平账", "导入前一日含差错单的模拟对账文件", "差错单状态变为已平账且客户账户无差额", "落在输出上"),
    ]
    for i, (cid, name, goal, inp, exp, layer) in enumerate(extra_cases):
        d["case"]["cases"].append({
            "id": cid, "english_name": name, "goal": goal, "risk_level": "高",
            "preconditions": "测试环境就绪（ENV-1）", "input": inp, "expected": exp,
            "assertion_layer": layer, "data_refs": ["DATA-1"], "env_refs": ["ENV-1"], "pre_tc_refs": [],
        })
        d["case"]["coverage_map"].append({"tcov": "TCOV-%d" % (16 + i), "status": "covered", "tc_refs": [cid]})
    d["proc"]["procedures"][0]["ordered_tc_refs"].extend(["TC-15", "TC-16", "TC-17"])
    d["model"]["model_trace"].append({"basis": "跨渠道冲正与对账接口规范第 4 章", "tm_refs": ["TM-5"], "note": ""})
    return d


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    rmtree(SANDBOX)
    rmtree(OUT)
    SANDBOX.mkdir(parents=True)
    OUT.mkdir(parents=True)

    docs_v3 = base_docs_v3()
    docs_v2 = base_docs_v2(docs_v3)
    docs_v4 = docs_v4_base_of(docs_v3)
    docs_v4_custom = build_custom_tm5_docs(docs_v4)

    d_v2 = SANDBOX / "v2-base"
    d_v3 = SANDBOX / "v3-base"
    d_v4 = SANDBOX / "v4-base"
    d_v4c = SANDBOX / "v4-custom-base"
    write_docs(d_v2, docs_v2)
    write_docs(d_v3, docs_v3)
    write_docs(d_v4, docs_v4)
    write_docs(d_v4c, docs_v4_custom)
    for tag, dd in (("v2", d_v2), ("v3", d_v3), ("v4", d_v4), ("v4-custom", d_v4c)):
        sub = OUT / tag
        sub.mkdir(parents=True)
        for k, fn in FILES.items():
            shutil.copy(dd / fn, sub / fn)
        shutil.copy(dd / "src/limit_rules.py", sub / "limit_rules.py")

    (SANDBOX / "criteria.md").write_text(
        "1. 模型引用已有工作产品时，核对 source_ref 文件中的定义与方案的索引说明是否一致。\n"
        "2. 预期结果与依据一致；TC 的预期能判它声称覆盖的 TCOV。\n"
        "3. 不可行豁免与元素不导出理由（excluded_reason）成立。\n"
        "4. model_form=自定义 的模型，其 custom_form_reason 理由成立（确实不能用标准技术结构或外部引用表达，而非为省事逃避结构化校验）。\n"
        "5. 自定义模型 elements[].detail 与 notes 中的描述内部无自相矛盾。\n", encoding="utf-8")

    # 模型片段对照（从真实 JSON 抽取单模型对象）
    model_pairs = []
    titles = {
        "TM-1": ("状态转移模型（新建）", "方案 3 存 states + transitions；方案 2 每个转换存进 elements[].detail 字符串，状态集合写在 notes 文本里。"),
        "TM-2": ("判定表模型（新建，含合并列与不可行规则）", "注意 R3 条件 C3='-'（合并列）、R4 是不可行规则（is_infeasible_rule=true，动作写 '-'，有 infeasible_reason）。"),
        "TM-3": ("分类树模型（新建，树形结构）", "方案 3 用嵌套 tree 保留父子层级；方案 2 把叶子摊平成 elements 数组、分类路径写进 detail 文字。覆盖项的组合引用（一次指多个叶子 id）两种方案都用 trace_refs.element_ids 表达。"),
        "TM-4": ("外部引用模型（引用已有源码工作产品）", "两方案都用 source_ref 指向 src/limit_rules.py（脚本查文件存在），差别在元素索引字段名与标签字段。"),
    }
    for i, mid in enumerate(["TM-1", "TM-2", "TM-3", "TM-4"]):
        mv3 = get_m(docs_v3, mid)
        mv2 = get_m(docs_v2, mid)
        model_pairs.append({
            "id": mid, "title": titles[mid][0], "desc": titles[mid][1],
            "v2_json": json.dumps(mv2, ensure_ascii=False, indent=2),
            "v3_json": json.dumps(mv3, ensure_ascii=False, indent=2),
        })

    # TCOV 片段对照（trace_refs 引用示例：单元素与类别组合）
    trace_samples = [
        {"label": "单元素引用（TCOV-1 引用 TM-1 的 T1）", "json": json.dumps(get_c(docs_v3, "TCOV-1")["trace_refs"], ensure_ascii=False)},
        {"label": "类别组合引用（TCOV-10 同时引用两个分类下的叶子）", "json": json.dumps(get_c(docs_v3, "TCOV-10")["trace_refs"], ensure_ascii=False)},
    ]

    groups = []

    # B 组：两方案共同能力（都要过/都要抓）
    gb = []

    def both_base():
        r2 = run_cmd(["python", "proto_t1.py", "check", "sandbox/v2-base", "--variant", "v2"])
        r3 = run_cmd(["python", "proto_t1.py", "check", "sandbox/v3-base", "--variant", "v3"])
        r4 = run_cmd(["python", "proto_t1.py", "check", "sandbox/v4-base", "--variant", "v4"])
        return {
            "id": "B1", "title": "三方案各自的合规基线（TM-1～TM-4 同一业务内容）",
            "desc": "同一份业务设计写成三套基线 JSON：方案 2 用 elements+detail；方案 3 用技术结构；方案 4 的结构分支与方案 3 完全相同，另给 TM-1 多写了一段 notes 背景补充。15 条 TCOV（含 1 条不可行）、14 条 TC。",
            "v2": r2, "v3": r3, "v4": r4, "note": "三边都退 0。方案 4 的 notes 不参与导出对账（TM-1 的转换仍只看 transitions），业务对账与方案 3 完全一致。",
        }

    gb.append(both_base())
    gb.append(run_pair(
        "B2", "模型→覆盖项导出对账：模型元素没人引用（三方案共有）",
        "把 TCOV-3 原本引用 T3 的 trace_refs 改为引用 T2（T3 不再被任何覆盖项引用，也没有 excluded_reason）。",
        lambda d: get_c(d, "TCOV-3")["trace_refs"][0].update({"element_ids": ["T2"]}),
        lambda d: get_c(d, "TCOV-3")["trace_refs"][0].update({"element_ids": ["T2"]}),
        note="三方案都报 MODEL-EXPORT-GAP 退 1。说明「模型导出覆盖项漏了某个转换」这种缺口，方案 2 的通用 elements 也能机械对账——方案 4 在自定义分支同样保留了它。"))

    gb.append(run_pair(
        "B3", "元素引用悬空：TCOV 引了模型里没有的元素 T99（三方案共有）",
        "把 TCOV-1 的 element_ids 改为 [\"T99\"]。",
        lambda d: get_c(d, "TCOV-1")["trace_refs"][0].update({"element_ids": ["T99"]}),
        lambda d: get_c(d, "TCOV-1")["trace_refs"][0].update({"element_ids": ["T99"]}),
        note="三方案都报 REF-ELEMENT-DANGLING 退 1。"))

    # B4 分两步：先没理由报错，再加理由通过（三方案各两条命令）
    b4 = {"id": "B4", "title": "模型元素显式不导出豁免：excluded_reason（三方案共有）",
          "desc": "先让 PARAM-2 不再被任何覆盖项引用（第一次跑），再给它写上 excluded_reason（第二次跑）。",
          "note": "三方案都遵守同一规则：不导出的元素必须给非空理由；脚本只查理由字段非空并把豁免项打印出来，「理由成不成立」留给第 6 步语义判据审。"}
    for variant in ("v2", "v3", "v4"):
        src_base = SANDBOX / ("%s-base" % variant)
        d1 = SANDBOX / "cases/B4a" / variant
        d2 = SANDBOX / "cases/B4b" / variant
        for d in (d1, d2):
            shutil.copytree(src_base, d)
        docs_a = load_dir_docs(d1)
        get_c(docs_a, "TCOV-14")["trace_refs"][0]["element_ids"] = ["PARAM-1"]
        for k, fn in FILES.items():
            (d1 / fn).write_text(json.dumps(docs_a[k], ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        docs_b = load_dir_docs(d2)
        get_c(docs_b, "TCOV-14")["trace_refs"][0]["element_ids"] = ["PARAM-1"]
        m4 = get_m(docs_b, "TM-4")
        # 给 PARAM-2 加 excluded_reason
        key = "elements" if variant == "v2" else "elements_index"
        for e in m4[key]:
            if e["id"] == "PARAM-2":
                e["excluded_reason"] = "日累计限额由银行账务核心全局兜底控制，本 ATM 功能层不单独构造测试"
        for k, fn in FILES.items():
            (d2 / fn).write_text(json.dumps(docs_b[k], ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        b4[variant] = [
            run_cmd(["python", "proto_t1.py", "check", "sandbox/cases/B4a/%s" % variant, "--variant", variant]),
            run_cmd(["python", "proto_t1.py", "check", "sandbox/cases/B4b/%s" % variant, "--variant", variant]),
        ]
    gb.append(b4)

    # C 组：核心对比——模型内部错误，方案 2 能否抓到 vs 方案 3 能否抓到
    gc = []
    gc.append(run_pair(
        "C1", "状态名写错：转换的 to 写成「已登入」（states 里没有）",
        "业务错误：T4 的目标状态写成了错别字「已登入」，而声明的状态集合里只有「待机/已插卡/已验证/处理中」。方案 3 改 to 字段；方案 2 把 detail 文字里同样的「处理中」改成「已登入」。",
        lambda d: next(t for t in get_m(d, "TM-1")["transitions"] if t["id"] == "T4").update({"to": "已登入"}),
        lambda d: next(e for e in get_m(d, "TM-1")["elements"] if e["id"] == "T4").update(
            {"detail": next(e for e in get_m(d, "TM-1")["elements"] if e["id"] == "T4")["detail"].replace("结束状态：处理中", "结束状态：已登入")}),
        note="方案 2：把错别字留在 detail 字符串里，脚本不解析里面的状态名 → 退出码 0（漏抓）。方案 3：to 不在 states 里 → 退出码 1，报 MODEL-STATE-REF。"))

    def add_t6(docs, variant):
        m1 = get_m(docs, "TM-1")
        if variant == "v3":
            m1["transitions"].append({"id": "T6", "from": "待机", "event": "插卡", "guard": "", "to": "已验证", "action": "直接放行"})
        else:
            m1["elements"].append({"id": "T6", "detail": "起始状态：待机；事件：插卡；结束状态：已验证；动作与输出：直接放行"})
        get_c(docs, "TCOV-1")["trace_refs"][0]["element_ids"] = ["T1", "T6"]

    gc.append(run_pair(
        "C2", "状态转换冲突：同一 (from, event, guard) 出现两条不同转换",
        "业务错误：新加了转换 T6「待机 --插卡--> 已验证（直接放行）」，但 T1 已经是「待机 --插卡--> 已插卡」，同样输入和状态下有两个互斥出口。T6 已加进 TCOV-1 引用以避开导出缺口干扰。",
        lambda d: add_t6(d, "v3"), lambda d: add_t6(d, "v2"),
        note="方案 2 看到 T6 已被覆盖项引用、id 不重复，放行（退 0）。方案 3 按 (from, event, guard) 判重，报 MODEL-TRANS-DUP（退 1）。"))

    def c3_v3(d):
        next(r for r in get_m(d, "TM-2")["rules"] if r["id"] == "R1")["conditions"]["C1"] = "maybe"
    def c3_v2(d):
        e = next(e for e in get_m(d, "TM-2")["elements"] if e["id"] == "R1")
        e["detail"] = e["detail"].replace("C1（卡未挂失）=Y", "C1（卡未挂失）=maybe")
    gc.append(run_pair("C3", "判定表条件取值非法：写成取值域外的「maybe」",
                       "业务错误：R1 的 C1（卡未挂失，取值域 Y/N）写成了 maybe。",
                       c3_v3, c3_v2,
                       note="方案 2 只把 detail 当文字放行（退 0）；方案 3 对照 condition_stubs 的 values 判取值域，报 MODEL-COND-VAL（退 1）。"))

    def c4_v3(d):
        rules = get_m(d, "TM-2")["rules"]
        next(r for r in rules if r["id"] == "R3")["conditions"] = copy.deepcopy(next(r for r in rules if r["id"] == "R1")["conditions"])
    def c4_v2(d):
        els = get_m(d, "TM-2")["elements"]
        d1 = next(e for e in els if e["id"] == "R1")["detail"]
        cond_part = d1.split("；动作：")[0].split("条件：")[1]
        e3 = next(e for e in els if e["id"] == "R3")
        head, rest = e3["detail"].split("条件：")[1].split("；动作：")
        e3["detail"] = e3["detail"].replace("条件：" + head, "条件：" + cond_part)
    gc.append(run_pair("C4", "判定表两条规则条件组合完全重复",
                       "业务错误：把 R3 的条件改成与 R1 一模一样（动作仍是 R3 的），等于同一输入组合有两条不同结论的规则。",
                       c4_v3, c4_v2,
                       note="方案 2 退 0；方案 3 比较所有规则的 conditions 字典，发现 R3 与 R1 组合键完全相等，报 MODEL-RULE-DUP（退 1）。（若只是部分重叠因 '-' 引起，属语义判据范围，机械规则不硬判。）"))

    def c5_v3(d):
        next(r for r in get_m(d, "TM-2")["rules"] if r["id"] == "R1")["actions"]["A1"] = "-"
    def c5_v2(d):
        e = next(e for e in get_m(d, "TM-2")["elements"] if e["id"] == "R1")
        e["detail"] = e["detail"].replace("A1（允许出钞）=Y", "A1（允许出钞）=-")
    gc.append(run_pair("C5", "普通规则的动作栏写了合并符「-」",
                       "业务错误：动作「允许出钞」只能 Y 或 N，不能写合并用的横杠（只有不可行规则允许动作写 - 表示无动作）。",
                       c5_v3, c5_v2,
                       note="方案 2 退 0；方案 3 报 MODEL-ACT-VAL（退 1）。注意基线里不可行规则 R4 的动作是 '-'，在方案 3 里合法通过——规则按 is_infeasible_rule 区分，没有一刀切。"))

    def c6_v3(d):
        next(r for r in get_m(d, "TM-2")["rules"] if r["id"] == "R4")["infeasible_reason"] = ""
    def c6_v2(d):
        e = next(e for e in get_m(d, "TM-2")["elements"] if e["id"] == "R4")
        e["detail"] = e["detail"].split("；不可行原因：")[0]
    gc.append(run_pair("C6", "模型里标了不可行规则，却没写不可行原因",
                       "业务错误：清掉 R4 规则上的不可行原因（覆盖项 TCOV-9 的 infeasible_reason 保留不动，以排除覆盖项层检查的干扰）。模板明确要求「不可行的规则写明为什么不可行」。",
                       c6_v3, c6_v2,
                       note="方案 2：覆盖项的 infeasible_reason 非空，所以覆盖项不可行检查照过；模型文本里有没有原因脚本不解析 → 退 0（漏抓）。方案 3：模型规则上标了 is_infeasible_rule 就必须有原因 → 报 MODEL-INFEAS-REASON（退 1）。"))

    def c7_v3(d):
        get_m(d, "TM-3")["tree"]["children"][0]["children"].append({"id": "L-AMT-S2", "label": "小额（<=1000）", "children": []})
        get_c(d, "TCOV-10")["trace_refs"][0]["element_ids"] = ["L-AMT-S", "L-AMT-S2", "L-CH-SELF"]
    def c7_v2(d):
        get_m(d, "TM-3")["elements"].append({"id": "L-AMT-S2", "detail": "分类路径：金额档；类别：小额（<=1000）"})
        get_c(d, "TCOV-10")["trace_refs"][0]["element_ids"] = ["L-AMT-S", "L-AMT-S2", "L-CH-SELF"]
    gc.append(run_pair("C7", "分类树同一分类下出现重名类别（违反类别互不相同）",
                       "业务错误：在「金额档」分类下又加了一个也叫「小额（<=1000）」的类别（新编号 L-AMT-S2，已加进 TCOV-10 引用避免导出缺口干扰）。技术文件要求同一分类的类别互不重叠。",
                       c7_v3, c7_v2,
                       note="方案 2 看到元素 id 不重复就放行（退 0）；方案 3 校验树里每个分类节点的直接子节点 label 不重复，报 MODEL-TREE-DUP（退 1）。"))

    # C8：三方案都抓不住的（诚实边界）
    c8 = {"id": "C8", "title": "引用型模型的外部文件内容变了、索引说明没跟上（三方案都查不到——诚实边界）",
          "desc": "把 src/limit_rules.py 里的 SINGLE_LIMIT 从 50000 改成 80000，但 JSON 里 TM-4 的元素标签仍写「当前 50000」。三方案分别对改后目录跑 check（这次只改源码、不改 JSON）。",
          "note": "三方案都退 0——因为脚本只查 source_ref 文件存在，不核对源码常量值与索引文字描述是否一致。这就是「依据/源码内容变化」要靠第 6 步依据核对判据（子代理读源码比对方案）来抓的典型例子，方案 3 和方案 4 都不是万能的。",
          "v2": None, "v3": None, "v4": None}
    for variant in ("v2", "v3", "v4"):
        dd = SANDBOX / "cases/C8" / variant
        shutil.copytree(SANDBOX / ("%s-base" % variant), dd)
        (dd / "src/limit_rules.py").write_text(SRC_CODE.replace("SINGLE_LIMIT = 50000", "SINGLE_LIMIT = 80000"), encoding="utf-8")
        c8[variant] = run_cmd(["python", "proto_t1.py", "check", "sandbox/cases/C8/%s" % variant, "--variant", variant])

    # F 组：方案 4 独有的「自定义」分支——三个方案吃字节完全相同的六份 JSON
    base_custom_for_f = copy.deepcopy(docs_v4_custom)
    f_group = []

    def run_f(sid, title, desc, fn, note, only_v4_second=None):
        def build_for(variant):
            d = copy.deepcopy(base_custom_for_f)
            if variant == "v2":
                # TM-1～TM-4 换成方案 2 原生 elements 表示，TM-5 与五份非模型文件与 v4 完全相同
                m2 = copy.deepcopy(docs_v2["model"])
                m2["models"].append(copy.deepcopy(get_m(base_custom_for_f, "TM-5")))
                m2["model_trace"] = copy.deepcopy(base_custom_for_f["model"]["model_trace"])
                d["model"] = m2
            fn(d)
            return d

        runs = {}
        for variant in ("v2", "v3", "v4"):
            root = SANDBOX / "fcases" / sid / variant
            write_docs(root, build_for(variant))
            rel = "sandbox/fcases/%s/%s" % (sid, variant)
            runs[variant] = run_cmd(["python", "proto_t1.py", "check", rel, "--variant", variant])
        item = {"id": sid, "title": title, "desc": desc, "v2": runs["v2"], "v3": runs["v3"], "v4": runs["v4"], "note": note}
        if only_v4_second is not None:
            tag2, fn2 = only_v4_second
            d2 = copy.deepcopy(base_custom_for_f)
            fn2(d2)
            root2 = SANDBOX / "fcases" / tag2 / "v4"
            write_docs(root2, d2)
            item["v4_second"] = (tag2, run_cmd(["python", "proto_t1.py", "check", "sandbox/fcases/%s/v4" % tag2, "--variant", "v4"]))
        f_group.append(item)

    run_f("F1", "非 7 门单结构的混合模型 TM-5：按 model_form=自定义 存放（同一份文件三方案各跑）",
          "TM-5 是跨 ATM、收银前置、银行核心的超时冲正与次日对账场景片段（elements: S1/S2/S3），带 model_form='自定义'、custom_form_reason 理由与 notes，另配 TCOV-16～18 与 TC-15～17。三个变体读取的是内容逐字节相同的六个 JSON 文件。",
          lambda d: None,
          note="方案 4 退 0，并在报告末尾单列「自定义形态模型清单」把 custom_form_reason 交语义审查。方案 2 也退 0（v2 本就不看 model_form，只取 elements），但报告里不会有理由清单与专门审阅提示。方案 3 退 1：它的 model_form 白名单没有「自定义」（报 MODEL-FORM），且它按白名单抽取元素时拿不到 TM-5 的元素，连带把引用 S1/S2/S3 的三条 TCOV 报成 REF-ELEMENT-DANGLING。这说明方案 3 遇到这种模型要么拒收、要么削足适履硬塞进 7 门某一种结构。")

    run_f("F2", "自定义分支防止滥用：清空 custom_form_reason 理由",
          "把 TM-5 的 custom_form_reason 改成空字符串 \"\"（其它内容不动），三个变体仍读字节完全相同的六个 JSON。",
          lambda d: get_m(d, "TM-5").update({"custom_form_reason": ""}),
          note="方案 4 报 MODEL-CUSTOM-REASON 退 1——用自定义分支可以，但必须写明为什么标准结构与外部引用放不下，且该理由会被列出来交第 6 步语义判据核对（防止图省事把状态转移也写成自定义逃避内部校验）。方案 2 没有这个字段概念，照样退 0。")

    run_f("F3", "自定义分支的导出对账不丢：S2 元素漏导出 → 补 excluded_reason 豁免后通过",
          "第一次（F3a）：把 TCOV-17 原本引用 S2 的 element_ids 改成引用 S3，让 S2 不被任何覆盖项引用、也没有豁免理由，三方案各跑一次。第二次（F3b，仅展示 v4）：在 F3a 基础上给 S2 元素补非空 excluded_reason，只跑方案 4。",
          lambda d: next(c for c in d["case"]["coverage_items"] if c["id"] == "TCOV-17")["trace_refs"][0].update({"element_ids": ["S3"]}),
          note="方案 4 在自定义分支照样执行 MODEL-EXPORT-GAP 对账（F3a 退 1），也照样支持 excluded_reason 豁免（F3b 退 0 并打印豁免清单）。方案 2 的 F3a 同样报 MODEL-EXPORT-GAP 退 1（输入文件相同）；方案 3 因不认「自定义」继续退 1。",
          only_v4_second=("F3b", lambda d: (
              next(c for c in d["case"]["coverage_items"] if c["id"] == "TCOV-17")["trace_refs"][0].update({"element_ids": ["S3"]}),
              next(e for e in get_m(d, "TM-5")["elements"] if e["id"] == "S2").update(
                  {"excluded_reason": "S2 只验证凭条纸面打印格式，已由 TC-16 覆盖；此处演示给未导出片段写豁免理由"})
          )))

    run_f("F4", "诚实边界：自定义分支 detail 文字内部自相矛盾（方案 4 与方案 2 一样抓不到）",
          "把 TM-5 的 S2 detail 改成一句自相矛盾的话：「异常联机恢复：不生成差错单、不打印任何凭条，同时要求柜员凭该笔差错单号办理次日对账平账」。",
          lambda d: next(e for e in get_m(d, "TM-5")["elements"] if e["id"] == "S2").update(
              {"detail": "异常联机恢复：不生成差错单、不打印任何凭条，同时要求柜员凭该笔差错单号办理次日对账平账"}),
          note="方案 4 与方案 2 一样退 0——这是「两全」的真实边界：一旦走自由文字分支，脚本就不解析文字内部的矛盾，只能靠第 6 步语义判据审（上面 criteria 第 5 条就是给它配的判据）。要内部矛盾也被机械拦截，元素就得按对应技术的结构化字段写。")

    # D2 组：方案 4 在同一个提交里同时改结构模型字段与自定义 detail
    repo4m = SANDBOX / "git-v4-mixed"
    write_docs(repo4m, copy.deepcopy(docs_v4_custom))
    git(repo4m, "init", "-q", "-b", "main")
    git(repo4m, "config", "user.name", "proto")
    git(repo4m, "config", "user.email", "proto@local")
    git(repo4m, "config", "commit.gpgsign", "false")
    b4m = commit_all(repo4m, "BASE：含 TM-5 自定义模型的第 5 步末初稿").strip()
    dm = json.loads((repo4m / FILES["model"]).read_text(encoding="utf-8"))
    next(t for t in next(m for m in dm["models"] if m["id"] == "TM-1")["transitions"] if t["id"] == "T2")["guard"] = "卡有效且未过期"
    s2e = next(e for e in next(m for m in dm["models"] if m["id"] == "TM-5")["elements"] if e["id"] == "S2")
    s2e["detail"] = s2e["detail"].replace("冲正超时未收到核心确认", "冲正超过 30 秒未收到核心确认")
    (repo4m / FILES["model"]).write_text(json.dumps(dm, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    r4m = commit_all(repo4m, "REV-1：改 T2 guard，同时把自定义 S2 超时阈值写为 30 秒").strip()
    diff4m = git(repo4m, "diff", "-U1", "%s..%s" % (b4m, r4m), "--", FILES["model"])
    pkt4m_path = OUT / "packet-v4-mixed.md"
    cmd4m = run_cmd(["python", "proto_t1.py", "packet", "--repo", "sandbox/git-v4-mixed",
                     "--base", b4m, "--head", r4m, "--variant", "v4",
                     "--criteria", "sandbox/criteria.md", "--out", "sample-output/packet-v4-mixed.md"])
    pkt4m_text = pkt4m_path.read_text(encoding="utf-8")
    git_v4_info = {
        "base": b4m, "rev": r4m, "diff": diff4m.strip(), "cmd": cmd4m,
        "sec3": pkt4m_text.split("## 3. 改动模型内部的字段级变更明细")[1].split("## 4.")[0].strip(),
        "sec4": pkt4m_text.split("## 4. 因模型改动波及的覆盖项")[1].split("## 5.")[0].strip(),
        "packet_text": pkt4m_text,
    }

    # D 组：git 版本链下同一处改动（改 T2 的 guard）的 diff 与审查包对比
    gd = []
    git_info = {}
    for variant, base_docs in (("v2", docs_v2), ("v3", docs_v3), ("v4", docs_v4)):
        repo = SANDBOX / ("git-" + variant if variant != "v4" else "git-v4-t2")
        write_docs(repo, copy.deepcopy(base_docs))
        git(repo, "init", "-q", "-b", "main")
        git(repo, "config", "user.name", "proto")
        git(repo, "config", "user.email", "proto@local")
        git(repo, "config", "commit.gpgsign", "false")
        base_sha = commit_all(repo, "BASE：第 5 步末初稿").strip()
        d = json.loads((repo / FILES["model"]).read_text(encoding="utf-8"))
        m1 = next(m for m in d["models"] if m["id"] == "TM-1")
        if variant in ("v3", "v4"):
            next(t for t in m1["transitions"] if t["id"] == "T2")["guard"] = "卡有效且未过期"
        else:
            e = next(e for e in m1["elements"] if e["id"] == "T2")
            e["detail"] = e["detail"].replace("事件守护：卡有效", "事件守护：卡有效且未过期")
        (repo / FILES["model"]).write_text(json.dumps(d, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        rev_sha = commit_all(repo, "REV-1：修改 T2 的事件守护条件").strip()
        diff_out = git(repo, "diff", "-U2", "%s..%s" % (base_sha, rev_sha), "--", FILES["model"])
        pkt_path = OUT / ("packet-%s.md" % variant)
        cmd = run_cmd(["python", "proto_t1.py", "packet", "--repo", str(repo.relative_to(BASE_DIR)).replace("\\", "/"),
                       "--base", base_sha, "--head", rev_sha, "--variant", variant,
                       "--criteria", "sandbox/criteria.md", "--out", str(pkt_path.relative_to(BASE_DIR)).replace("\\", "/")])
        pkt_text = pkt_path.read_text(encoding="utf-8")
        sec3 = pkt_text.split("## 3. 改动模型内部的字段级变更明细")[1].split("## 4.")[0]
        sec4 = pkt_text.split("## 4. 因模型改动波及的覆盖项")[1].split("## 5.")[0]
        first_line = cmd["out"].splitlines()[0]
        m_cnt = re.search(r"（%s），(\d+) 行 / (\d+) 字符" % variant, first_line)
        git_info[variant] = {"base": base_sha, "rev": rev_sha, "diff": diff_out.strip(), "cmd": cmd, "sec3": sec3.strip(), "sec4": sec4.strip(),
                             "packet_text": pkt_text, "pkt_lines": m_cnt.group(1), "pkt_chars": m_cnt.group(2)}

    # E 组 rules
    r2_rules = run_cmd(["python", "proto_t1.py", "rules", "--variant", "v2"])
    r3_rules = run_cmd(["python", "proto_t1.py", "rules", "--variant", "v3"])
    r4_rules = run_cmd(["python", "proto_t1.py", "rules", "--variant", "v4"])
    (OUT / "rules-v2.txt").write_text(r2_rules["out"] + "\n", encoding="utf-8")
    (OUT / "rules-v3.txt").write_text(r3_rules["out"] + "\n", encoding="utf-8")
    (OUT / "rules-v4.txt").write_text(r4_rules["out"] + "\n", encoding="utf-8")

    # 统计 C 组三方案退出码速览（供页面摘要表）
    c_summary = []
    for s in gc:
        c_summary.append({
            "id": s["id"], "title": s["title"],
            "v2_exit": s["v2"]["exit"], "v3_exit": s["v3"]["exit"], "v4_exit": s["v4"]["exit"],
            "v2_summary": s["v2"]["out"].splitlines()[1] if len(s["v2"]["out"].splitlines()) > 1 else "",
            "v3_summary": s["v3"]["out"].splitlines()[1] if len(s["v3"]["out"].splitlines()) > 1 else "",
        })

    records = {
        "src_code": SRC_CODE,
        "model_pairs": model_pairs,
        "tm5_v4_json": json.dumps(get_m(docs_v4_custom, "TM-5"), ensure_ascii=False, indent=2),
        "tm1_v4_notes": get_m(docs_v4, "TM-1")["notes"],
        "trace_samples": trace_samples,
        "b_group": gb,
        "c_group": gc,
        "c_summary": c_summary,
        "c8": c8,
        "f_group": f_group,
        "git_info": git_info,
        "git_v4_info": git_v4_info,
        "rules_v2": r2_rules["out"],
        "rules_v3": r3_rules["out"],
        "rules_v4": r4_rules["out"],
        "docs_sample": {
            "v2": {k: (OUT / "v2" / fn).read_text(encoding="utf-8") for k, fn in FILES.items()},
            "v3": {k: (OUT / "v3" / fn).read_text(encoding="utf-8") for k, fn in FILES.items()},
            "v4": {k: (OUT / "v4" / fn).read_text(encoding="utf-8") for k, fn in FILES.items()},
            "v4-custom": {k: (OUT / "v4-custom" / fn).read_text(encoding="utf-8") for k, fn in FILES.items()},
        },
    }
    (BASE_DIR / "records.json").write_text(json.dumps(records, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print("C 组对比速览：")
    for row in c_summary:
        print("  %s v2=%s v3=%s v4=%s | %s" % (row["id"], row["v2_exit"], row["v3_exit"], row["v4_exit"], row["title"]))
    print("B 组：")
    for s in gb:
        def fmt(k):
            v = s[k]
            return v["exit"] if isinstance(v, dict) else [x["exit"] for x in v]
        print("  %s v2=%s v3=%s v4=%s" % (s["id"], fmt("v2"), fmt("v3"), fmt("v4")))
    print("C8：v2=%s v3=%s v4=%s" % (c8["v2"]["exit"], c8["v3"]["exit"], c8["v4"]["exit"]))
    print("F 组：")
    for s in f_group:
        print("  %s v2=%s v3=%s v4=%s%s" % (
            s["id"], s["v2"]["exit"], s["v3"]["exit"], s["v4"]["exit"],
            " 二次v4=%s" % s["v4_second"][1]["exit"] if "v4_second" in s else ""))
    for variant in ("v2", "v3", "v4"):
        print("D 组包（%s）：%s" % (variant, git_info[variant]["cmd"]["out"].splitlines()[0]))


if __name__ == "__main__":
    main()
