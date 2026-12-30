"""搭建「方案 3 完备版」7 门全结构化样本与全部场景沙盒，真实跑 proto_full.py 产出 records.json。

在 prototype-7tech/ 下运行：python build_demo.py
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

SRC_CODE = '''"""限额与手续费参数表（被测项目已有的工作产品，TM-8 直接引用它当模型）。"""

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


def build_models():
    return [
        {
            "id": "TM-1", "english_name": "atm_session_state", "goal": "覆盖 ATM 会话的状态与转换",
            "risk_level": "高", "strategy": {"techniques": ["状态转移测试"], "note": "按转换覆盖导出"},
            "model_form": "状态转移",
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
            "id": "TM-2", "english_name": "card_and_limit_rules", "goal": "覆盖卡状态与单笔限额的条件动作规则",
            "risk_level": "高", "strategy": {"techniques": ["判定表测试"], "note": "可行规则一对一导出覆盖项；不可行规则只标在模型里"},
            "model_form": "判定表",
            "condition_stubs": [
                {"id": "C1", "name": "卡未挂失", "values": ["Y", "N"]},
                {"id": "C2", "name": "卡已挂失", "values": ["Y", "N"]},
                {"id": "C3", "name": "单笔金额未超限额", "values": ["Y", "N"]},
            ],
            "action_stubs": [{"id": "A1", "name": "允许出钞"}, {"id": "A2", "name": "拒绝交易并提示原因"}],
            "rules": [
                {"id": "R1", "conditions": {"C1": "Y", "C2": "N", "C3": "Y"}, "actions": {"A1": "Y", "A2": "N"},
                 "infeasible": False, "infeasible_reason": "", "merged_note": ""},
                {"id": "R2", "conditions": {"C1": "N", "C2": "Y", "C3": "-"}, "actions": {"A1": "N", "A2": "Y"},
                 "infeasible": False, "infeasible_reason": "",
                 "merged_note": "C3 写合并符「-」：卡已挂失时不论单笔金额是否超限额都拒绝，本条同时管 C3=Y 与 C3=N 两种组合"},
                {"id": "R3", "conditions": {"C1": "Y", "C2": "N", "C3": "N"}, "actions": {"A1": "N", "A2": "Y"},
                 "infeasible": False, "infeasible_reason": "", "merged_note": ""},
                {"id": "R4", "conditions": {"C1": "Y", "C2": "Y", "C3": "N"}, "actions": {"A1": "-", "A2": "-"},
                 "infeasible": True, "infeasible_reason": "同一张卡在同一时刻不可能既未挂失又已挂失，条件组合物理不可构造",
                 "merged_note": ""},
            ],
        },
        {
            "id": "TM-3", "english_name": "withdraw_input_tree", "goal": "按金额档与渠道划分取款输入分类",
            "risk_level": "中", "strategy": {"techniques": ["分类树方法"], "note": "覆盖项取类别组合引用叶子 id"},
            "model_form": "分类树",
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
            "id": "TM-4", "english_name": "withdraw_amount_eqclass", "goal": "划分取款金额的输入等价类",
            "risk_level": "高", "strategy": {"techniques": ["等价类划分"], "note": "每个等价类一对一导出一条覆盖项"},
            "model_form": "等价类",
            "classes": [
                {"id": "EC-1", "stage": "输入处理", "group": "取款金额", "kind": "有效", "condition": "0 < 金额 ≤ 50000"},
                {"id": "EC-2", "stage": "输入处理", "group": "取款金额", "kind": "无效", "condition": "金额 ≤ 0（零或负数）"},
                {"id": "EC-3", "stage": "输入处理", "group": "取款金额", "kind": "无效", "condition": "金额 > 50000（超单笔限额）"},
            ],
        },
        {
            "id": "TM-5", "english_name": "channel_card_combo", "goal": "覆盖渠道与卡种的取值组合",
            "risk_level": "中", "strategy": {"techniques": ["组合测试"], "note": "完全组合档位"},
            "model_form": "组合",
            "strength": "完全组合",
            "parameters": [
                {"id": "P1", "name": "渠道", "values": ["本行", "跨行"]},
                {"id": "P2", "name": "卡种", "values": ["借记卡", "信用卡"]},
            ],
            "constraints": [],
        },
        {
            "id": "TM-6", "english_name": "amount_boundary_model", "goal": "按二值边界识别单笔取款金额边界",
            "risk_level": "高", "strategy": {"techniques": ["边界值分析"], "note": "二值边界方法；不可行边界值留在覆盖项清单里从 T 扣除"},
            "model_form": "边界值",
            "boundary_method": "二值边界",
            "classes": [{"id": "R-AMT", "name": "单笔取款金额（元）", "min": 100, "max": 50000, "step": 100}],
            "boundaries": [
                {"id": "B-MIN", "class_id": "R-AMT", "side": "lower", "value": 100},
                {"id": "B-MAX", "class_id": "R-AMT", "side": "upper", "value": 50000},
            ],
        },
        {
            "id": "TM-7", "english_name": "withdraw_usecase_flow", "goal": "覆盖用户与 ATM 交互的主场景与备选场景",
            "risk_level": "高", "strategy": {"techniques": ["场景测试"], "note": "主场景与备选场景全覆盖"},
            "model_form": "场景",
            "actors": [{"id": "U", "name": "用户"}, {"id": "S", "name": "ATM 系统"}],
            "steps": [
                {"id": "U1", "actor": "U", "action": "插入银行卡"},
                {"id": "S1", "actor": "S", "action": "读取卡并提示输入密码"},
                {"id": "U2", "actor": "U", "action": "输入密码"},
                {"id": "S2", "actor": "S", "action": "验证密码通过并显示菜单"},
                {"id": "S3", "actor": "S", "action": "提示密码错误并退卡"},
                {"id": "U3", "actor": "U", "action": "输入取款金额并确认"},
                {"id": "S4", "actor": "S", "action": "扣款、出钞并退卡"},
            ],
            "scenarios": [
                {"id": "SC-1", "kind": "主场景", "title": "正常取款主流程", "step_ids": ["U1", "S1", "U2", "S2", "U3", "S4"]},
                {"id": "SC-2", "kind": "备选场景", "title": "密码错误退卡", "step_ids": ["U1", "S1", "U2", "S3"]},
            ],
        },
        {
            "id": "TM-8", "english_name": "daily_limit_boundary", "goal": "按二值边界识别日累计取款金额边界",
            "risk_level": "中", "strategy": {"techniques": ["边界值分析"], "note": "日累计限额上下限写进模型字段，源码出处记入 model_trace"},
            "model_form": "边界值",
            "boundary_method": "二值边界",
            "classes": [{"id": "R-DAY", "name": "日累计取款金额（元）", "min": 100, "max": 200000, "step": 100}],
            "boundaries": [
                {"id": "B-DAY-MIN", "class_id": "R-DAY", "side": "lower", "value": 100},
                {"id": "B-DAY-MAX", "class_id": "R-DAY", "side": "upper", "value": 200000},
            ],
        },
    ]


def build_base_docs():
    models = build_models()
    cov_items, cases, cmap = [], [], []

    def add_cov(tm_id, tech, desc, elem_ids, risk="中", layer="落在输出上", infeas_reason=""):
        n = len(cov_items) + 1
        cid = "TCOV-%d" % n
        en = "cov_%02d" % n
        cov_items.append({
            "id": cid, "english_name": en, "description": desc, "risk_level": risk,
            "technique": tech, "variant": "",
            "trace_refs": [{"tm_ref": tm_id, "element_ids": list(elem_ids)}], "infeasible_reason": infeas_reason,
        })
        if infeas_reason:
            cmap.append({"tcov": cid, "status": "infeasible", "tc_refs": []})
            return cid, None
        tnum = len(cases) + 1
        tid = "TC-%d" % tnum
        cases.append({
            "id": tid, "english_name": "case_%02d" % tnum, "goal": "验证：" + desc, "risk_level": risk,
            "preconditions": "ATM 测试环境就绪（ENV-1）",
            "input": "使用测试卡 DATA-1 执行：" + desc,
            "expected": "输出符合「" + desc + "」的业务规则",
            "assertion_layer": layer, "data_refs": ["DATA-1"], "env_refs": ["ENV-1"], "pre_tc_refs": [],
        })
        cmap.append({"tcov": cid, "status": "covered", "tc_refs": [tid]})
        return cid, tid

    # TM-1 状态转移 5 条
    t1_desc = {1: "待机插卡进入已插卡", 2: "已插卡密码正确进入已验证", 3: "已验证超时退卡回待机", 4: "已验证确认取款进入处理中", 5: "处理中出钞完成回待机"}
    for i in range(1, 6):
        add_cov("TM-1", "状态转移测试", "转换 T%d：%s" % (i, t1_desc[i]), ["T%d" % i])
    # TM-2 判定表 3 条可行规则一对一（R4 不可行规则不导出）
    for rid, d in (("R1", "规则 R1：未挂失且未超限额允许出钞"), ("R2", "规则 R2：已挂失合并列拒绝（覆盖金额未超与超限额）"), ("R3", "规则 R3：超单笔限额拒绝交易")):
        add_cov("TM-2", "判定表测试", d, [rid])
    # TM-3 分类树 4 条组合（5 个叶子全被引用）
    add_cov("TM-3", "分类树方法", "小额（<=1000）在本行 ATM 组合", ["L-AMT-S", "L-CH-SELF"], layer="要读执行过程")
    add_cov("TM-3", "分类树方法", "中额（1000-50000）在本行 ATM 组合", ["L-AMT-M", "L-CH-SELF"], layer="要读执行过程")
    add_cov("TM-3", "分类树方法", "超限金额档（>50000）单独类别覆盖", ["L-AMT-L"], layer="落在输出上")
    add_cov("TM-3", "分类树方法", "中额在跨行 ATM 组合", ["L-AMT-M", "L-CH-OTHER"], layer="要读执行过程")
    # TM-4 等价类 3 条一对一
    add_cov("TM-4", "等价类划分", "有效等价类 EC-1：0 < 金额 ≤ 50000", ["EC-1"])
    add_cov("TM-4", "等价类划分", "无效等价类 EC-2：金额 ≤ 0", ["EC-2"])
    add_cov("TM-4", "等价类划分", "无效等价类 EC-3：金额 > 50000", ["EC-3"])
    # TM-5 组合 4 条完全组合（element_ids 引 P-V 对 id）
    add_cov("TM-5", "组合测试", "组合：本行 + 借记卡", ["渠道=本行", "卡种=借记卡"])
    add_cov("TM-5", "组合测试", "组合：本行 + 信用卡", ["渠道=本行", "卡种=信用卡"])
    add_cov("TM-5", "组合测试", "组合：跨行 + 借记卡", ["渠道=跨行", "卡种=借记卡"])
    add_cov("TM-5", "组合测试", "组合：跨行 + 信用卡", ["渠道=跨行", "卡种=信用卡"])
    # TM-6 边界值 4 条：3 covered + 1 infeasible（T=3, N=3）
    add_cov("TM-6", "边界值分析", "下边界值 100 元可正常出钞", ["B-MIN"])
    add_cov("TM-6", "边界值分析", "下边界外一个步长值 0 元（物理不可构造）", ["B-MIN"],
            infeas_reason="二值下边界外增量为 100-100=0 元，ATM 最小出钞面额单位为 100 元，构造不出 0 元出钞动作")
    add_cov("TM-6", "边界值分析", "上边界值 50000 元可正常出钞", ["B-MAX"])
    add_cov("TM-6", "边界值分析", "上边界外一个步长值 50100 元拒绝交易", ["B-MAX"])
    # TM-7 场景 2 条
    add_cov("TM-7", "场景测试", "场景 SC-1（主场景）：正常取款主流程", ["SC-1"])
    add_cov("TM-7", "场景测试", "场景 SC-2（备选场景）：密码错误退卡", ["SC-2"], layer="要读执行过程")
    # TM-8 日累计限额边界 2 条（与 TM-6 同属边界值分析，按不同参数分建两个模型）
    add_cov("TM-8", "边界值分析", "日累计下边界值 100 元可正常计入累计", ["B-DAY-MIN"])
    add_cov("TM-8", "边界值分析", "日累计上边界值 200000 元可正常出钞", ["B-DAY-MAX"])

    case_doc = {
        "coverage_items": cov_items, "cases": cases,
        "common_preconditions": "ATM 模拟器处于干净初始状态，测试卡账户余额充足。",
        "coverage_map": cmap,
    }

    script_tcs = [c["id"] for c in cases if c["assertion_layer"] == "落在输出上"]
    proc_tcs = [c["id"] for c in cases if c["assertion_layer"] == "要读执行过程"]
    proc = {
        "procedures": [
            {"id": "TP-1", "english_name": "run_script_atm_cases", "goal": "跑可由脚本判结果的全部用例",
             "risk_level": "中", "executor": "脚本", "change_scope": "只读", "startup": "启动模拟器（ENV-1）",
             "ordered_tc_refs": script_tcs, "relation": "先于 TP-2", "stop_condition": "非零退出即停",
             "env_refs": ["ENV-1"], "data_refs": ["DATA-1"], "tp_refs": ["TP-2"]},
            {"id": "TP-2", "english_name": "run_process_atm_cases", "goal": "跑需读界面执行过程的用例",
             "risk_level": "中", "executor": "子代理", "change_scope": "只读", "startup": "准备干净环境（ENV-1）",
             "ordered_tc_refs": proc_tcs, "relation": "在 TP-1 后执行", "stop_condition": "全部判完结束",
             "env_refs": ["ENV-1"], "data_refs": [], "tp_refs": ["TP-1"]},
        ],
        "batches": [{"batch": "脚本批", "tp_ref": "TP-1", "target": "tests/", "note": "脚本判结果"},
                    {"batch": "过程批", "tp_ref": "TP-2", "target": "cases/", "note": "评测判过程"}],
    }
    data = {"data_items": [
        {"id": "DATA-1", "english_name": "test_card", "description": "未挂失测试卡", "reset_requirement": "用例间恢复余额"},
    ]}
    env = {"environment_items": [
        {"id": "ENV-1", "english_name": "atm_simulator", "item_name": "ATM 模拟器环境", "description": "Python 3.13 模拟器可运行"},
    ]}
    dec = {
        "user_decisions": [
            {"id": "DEC-1", "step": "第 0 步", "decision": "本期只测取款主流程与限额", "alternatives": "含转账与改密",
             "rationale": "用户限定本期范围", "source": "用户给的"},
        ],
        "model_decisions": [
            {"id": "DEC-2", "step": "第 2 步", "decision": "会话模型用状态转移", "alternatives": "纯场景串联",
             "rationale": "会话状态明确、转换数少可列全", "source": "从测试项推的"},
            {"id": "DEC-3", "step": "第 3 步", "decision": "判定表不可行规则 R4 只在模型标注，不导出覆盖项", "alternatives": "导出后再标不可行",
             "rationale": "覆盖率与完成准则规定判定表不可行规则不算覆盖项", "source": "技能定的"},
            {"id": "DEC-4", "step": "第 2 步", "decision": "限额上下限写进边界值模型字段，源码出处记入 model_trace", "alternatives": "模型只存参数名索引、数值留在源码里不抄进模型",
             "rationale": "覆盖项须追溯到模型内具体边界值，脚本按模型字段对账、审查模型按源码路径核对数值", "source": "从测试项推的"},
        ],
    }
    return {"model": {"models": models, "model_trace": [
        {"basis": "需求 REQ-ATM-01 会话流转", "tm_refs": ["TM-1"], "note": ""},
        {"basis": "需求 REQ-ATM-02 卡状态与限额规则", "tm_refs": ["TM-2", "TM-8"], "note": "TM-8 的日累计上下限 100/200000 元取自源码 limit_rules.py 中 DAILY_LIMIT=200000 等常量定义（供人阅读核对，脚本不据此自动拉范围）"},
        {"basis": "需求 REQ-ATM-03 金额、渠道与交互流程", "tm_refs": ["TM-3", "TM-4", "TM-5", "TM-6", "TM-7"], "note": ""},
    ]}, "case": case_doc, "proc": proc, "data": data, "env": env, "dec": dec}


def write_docs(root: Path, docs):
    root.mkdir(parents=True, exist_ok=True)
    (root / "src").mkdir(parents=True, exist_ok=True)
    (root / "src/limit_rules.py").write_text(SRC_CODE, encoding="utf-8")
    for k, fn in FILES.items():
        (root / fn).write_text(json.dumps(docs[k], ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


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
        elif s.endswith("proto_full.py"):
            shown.append("proto_full.py")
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


def row_of(docs, tcov_id):
    return next(r for r in docs["case"]["coverage_map"] if r["tcov"] == tcov_id)


def add_feasible_rule_and_cov(docs, m_id, rule_obj, cov_desc):
    """给判定表加一条可行规则并同步补一对一 TCOV/TC/对应表/TP，保持文档整体自洽。"""
    get_m(docs, m_id)["rules"].append(rule_obj)
    cov_items = docs["case"]["coverage_items"]
    cid = "TCOV-%d" % (len(cov_items) + 1)
    cov_items.append({
        "id": cid, "english_name": "cov_new_%s" % rule_obj["id"].lower(), "description": cov_desc,
        "risk_level": "高", "technique": "判定表测试", "variant": "",
        "trace_refs": [{"tm_ref": m_id, "element_ids": [rule_obj["id"]]}], "infeasible_reason": "",
    })
    cases = docs["case"]["cases"]
    tnum = max(int(c["id"].split("-")[1]) for c in cases) + 1
    tid = "TC-%d" % tnum
    cases.append({
        "id": tid, "english_name": "case_new_%s" % rule_obj["id"].lower(), "goal": cov_desc, "risk_level": "高",
        "preconditions": "环境就绪（ENV-1）", "input": "构造条件组合（DATA-1）", "expected": "拒绝交易并提示",
        "assertion_layer": "落在输出上", "data_refs": ["DATA-1"], "env_refs": ["ENV-1"], "pre_tc_refs": [],
    })
    docs["case"]["coverage_map"].append({"tcov": cid, "status": "covered", "tc_refs": [tid]})
    docs["proc"]["procedures"][0]["ordered_tc_refs"].append(tid)
    return cid, tid


def remove_case_everywhere(docs, tc_id):
    docs["case"]["cases"] = [c for c in docs["case"]["cases"] if c["id"] != tc_id]
    for r in docs["case"]["coverage_map"]:
        r["tc_refs"] = [t for t in r["tc_refs"] if t != tc_id]
    for p in docs["proc"]["procedures"]:
        p["ordered_tc_refs"] = [t for t in p["ordered_tc_refs"] if t != tc_id]


def tcov_of_model_with_elem(docs, mid, eid):
    for c in docs["case"]["coverage_items"]:
        for tr in c["trace_refs"]:
            if tr["tm_ref"] == mid and eid in tr["element_ids"]:
                return c
    raise KeyError((mid, eid))


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    rmtree(SANDBOX)
    rmtree(OUT)
    SANDBOX.mkdir(parents=True)
    OUT.mkdir(parents=True)

    base_docs = build_base_docs()
    base_dir = SANDBOX / "base"
    write_docs(base_dir, base_docs)
    for k, fn in FILES.items():
        shutil.copy(base_dir / fn, OUT / fn)
    shutil.copy(base_dir / "src/limit_rules.py", OUT / "limit_rules.py")

    (OUT / "rules.txt").write_text(run_cmd(["python", "proto_full.py", "rules"])["out"] + "\n", encoding="utf-8")
    (OUT / "semantic-criteria.md").write_text(run_cmd(["python", "proto_full.py", "semantic-criteria"])["out"] + "\n", encoding="utf-8")

    def run_case(sid, title, desc, mutate, expect_exit, expect_codes, note="", with_base=None):
        d = copy.deepcopy(base_docs)
        mutate(d)
        root = SANDBOX / "cases" / sid
        write_docs(root, d)
        rel = "sandbox/cases/%s" % sid
        argv = ["python", "proto_full.py", "check", rel]
        if with_base:
            argv += ["--base", with_base]
        r = run_cmd(argv)
        errs = [ln for ln in r["out"].splitlines() if ln.startswith("- [")]
        got_codes = {ln.split("]")[0][3:] for ln in errs}
        ok = (r["exit"] == expect_exit) and all(c in got_codes for c in (expect_codes or []))
        return {"id": sid, "title": title, "desc": desc, "r": r, "expect_exit": expect_exit, "expect_codes": expect_codes or [],
                "ok": ok, "note": note}

    groups = {"B": [], "C": [], "D": [], "E": []}

    # B 组：合规基线与导出豁免
    groups["B"].append(run_case(
        "B1", "合规基线：7 门全结构化共 8 个模型（边界值按单笔、日累计分建 TM-6、TM-8）、27 条覆盖项（含 1 条边界值不可行）",
        "不做任何修改直接跑 check。注意两处与覆盖率原文对齐：TM-2 判定表有 4 条规则，但不可行规则 R4 不导出为覆盖项（清单里判定表只有 3 条可行规则，T=3）；边界值技术组含 TM-6（4 条，其中 1 条 infeasible 留在清单里扣 T）与 TM-8（2 条）共 6 条覆盖项，扣掉 1 条不可行后 T=5、N=5。",
        lambda d: None, 0, [],
        note="退出码 0。脚本一次查完所有模型内部字段、值域、一对一基数、组合约束、引用闭合、导出对账、对应表与 N==T 覆盖率。"))

    def b2a(d):
        c = tcov_of_model_with_elem(d, "TM-1", "T3")
        c["trace_refs"][0]["element_ids"] = ["T1"]
    def b2b(d):
        b2a(d)
        t3 = next(t for t in get_m(d, "TM-1")["transitions"] if t["id"] == "T3")
        t3["excluded_reason"] = "超时退卡已由场景模型 SC-2 备选流程覆盖，此处状态转换不重复导出"
    b2 = run_case("B2a", "模型元素漏导出（无豁免理由）→ 脚本退 1", "让 TCOV 不再引用 T3（改引 T1），T3 也没有 excluded_reason。",
                  b2a, 1, ["MODEL-EXPORT-GAP"], note="机械对账直接拦下漏导出。")
    b2b_r = run_case("B2b", "给该元素补非空 excluded_reason → 脚本退 0，列豁免清单交 S2 审理由",
                     "在 B2a 基础上给 T3 元素加 excluded_reason（非空理由）。",
                     b2b, 0, [],
                     note="脚本只查理由非空、把豁免项原样打印出来，所以这里退 0。但请注意：本例写的这句豁免理由「超时退卡已由场景模型 SC-2 备选流程覆盖」其实是一条【假豁免】——往下看 TM-7 的 SC-2，它的标题是「密码错误退卡」，动作序列是插卡→提示输密→输密码→密码错误退卡，根本没有「超时」！这条理由我们故意/碰巧写成了假归属，正好用来证明：脚本只能管手续，模型（S2）不把这道关，超时退卡这条转换就被这句看似有依据的话漏掉了（见 E2 与豁免专项包）。")
    groups["B"] += [b2, b2b_r]

    # C 组：模型格式契约防线（形态白名单、顶层字段白名单、必需字段、技术名与形态对应）
    groups["C"].append(run_case(
        "C1", "model_form 填 7 种已登记形态之外的值 → 报 MODEL-FORM",
        "把 TM-1 的 model_form 改成「流程图」（不在 7 值白名单内）。",
        lambda d: get_m(d, "TM-1").update({"model_form": "流程图"}), 1, ["MODEL-FORM"],
        note="model_form 限 7 种已登记结构，写未登记名称直接退 1；由于该模型形态不被承认，引用 T1–T5 的覆盖项连带报 REF-ELEMENT-DANGLING。"))

    groups["C"].append(run_case(
        "C2", "模型顶层带契约未声明的字段（如自加备注键 remark）→ 字段白名单拦下",
        "给 TM-1 的模型对象加一个 schema 里没声明的键 remark，把业务备注写在里面。",
        lambda d: get_m(d, "TM-1").update({"remark": "日切对账时段 ATM 暂停对外服务，此时段不在本模型覆盖范围内"}),
        1, ["MODEL-UNKNOWN-FIELD"],
        note="脚本不维护「禁哪些字段名」的黑名单，而是按 model_form 查字段白名单：任何未在该形态声明过的顶层键都报 MODEL-UNKNOWN-FIELD，并在提示里列出允许字段。策略备注写 strategy.note，业务约束必须进结构化模型字段。"))

    groups["C"].append(run_case(
        "C3", "缺少该 model_form 的必需字段 → 报 MODEL-FIELD-MISSING",
        "删掉 TM-5（组合模型）顶层的 constraints 字段。",
        lambda d: get_m(d, "TM-5").pop("constraints"), 1, ["MODEL-FIELD-MISSING"],
        note="REQUIRED_KEYS_BY_FORM 规定每种 model_form 的必需键；缺 constraints 只触发对应的字段缺失检查，不牵连覆盖项引用。"))

    groups["C"].append(run_case(
        "C4", "strategy.techniques 含 7 门白名单外的技术名 → 报 MODEL-TECH-WL",
        "把 TM-5 的 strategy.techniques 改成 [\"自研经验法\"]，model_form 保持「组合」。",
        lambda d: get_m(d, "TM-5")["strategy"].update({"techniques": ["自研经验法"]}), 1, ["MODEL-TECH-WL"],
        note="strategy.techniques 限定 7 门枚举白名单，报 MODEL-TECH-WL（同时因 techniques 里不含「组合测试」连带触发 MODEL-TECH-MATCH）。新技术须先登记白名单、schema 与脚本检查规则再使用。"))

    groups["C"].append(run_case(
        "C5", "model_form 与 strategy.techniques 声明的技术不一致 → 报 MODEL-TECH-MATCH",
        "TM-2 的 model_form 为判定表，但把 strategy.techniques 改成 [\"状态转移测试\"]。",
        lambda d: get_m(d, "TM-2")["strategy"].update({"techniques": ["状态转移测试"]}), 1, ["MODEL-TECH-MATCH"],
        note="报 MODEL-TECH-MATCH。model_form 决定模型按哪套结构存储与校验，必须与声明选用的测试技术对应。"))

    groups["C"].append(run_case(
        "C6", "模型顶层混入其它 model_form 的结构字段 → 同样被本形态字段白名单拦下",
        "在 TM-1（model_form=状态转移）顶层加上判定表才有的 rules 数组（内容是合法规则结构）。",
        lambda d: get_m(d, "TM-1").update({"rules": [{"id": "RX", "conditions": {}, "actions": {}, "infeasible": False, "infeasible_reason": "", "merged_note": ""}]}),
        1, ["MODEL-UNKNOWN-FIELD"],
        note="rules 虽然是判定表形态的合法字段，但不在状态转移形态的字段白名单里，照样报 MODEL-UNKNOWN-FIELD——证明白名单是按每种 model_form 分别收口的，不是所有形态字段的大杂烩并集。"))

    # D 组：7 门内部机械错误逐门实跑（全部应退 1）
    def m_rule(d, rid):
        return next(r for r in get_m(d, "TM-2")["rules"] if r["id"] == rid)

    d_cases = [
        ("D1 状态转移：转换 to 写不存在的状态名", "把 T4 的 to 从「处理中」改成错别字「已登入」（states 里没有）。",
         lambda d: next(t for t in get_m(d, "TM-1")["transitions"] if t["id"] == "T4").update({"to": "已登入"}), ["MODEL-STATE-REF"],
         "转换 id 仍是 T4、引用闭合照过，脚本只精准报状态引用错误。"),
        ("D2 状态转移：同一 (from, event, guard) 两条冲突转换", "新增 T6（待机 --插卡--> 已验证）与 T1 冲突，并把 T6 加进 TCOV-1 引用避开导出缺口干扰。",
         lambda d: (get_m(d, "TM-1")["transitions"].append({"id": "T6", "from": "待机", "event": "插卡", "guard": "", "to": "已验证", "action": "直接放行"}),
                    get_c(d, "TCOV-1")["trace_refs"][0].update({"element_ids": ["T1", "T6"]})), ["MODEL-TRANS-DUP"],
         "状态转移允许一条 TCOV 引多个元素，只报三元组冲突。"),
        ("D3 判定表：条件取值越域（写 maybe）", "把 R1 的 C1 条件值从 Y 改成 maybe。",
         lambda d: m_rule(d, "R1")["conditions"].update({"C1": "maybe"}), ["MODEL-COND-VAL"], "一对一引用不受影响，只报取值域错误。"),
        ("D4 判定表：可行规则动作栏写合并符 -", "把可行规则 R1 的 A1 动作值改成「-」（普通规则只能 Y/N）。",
         lambda d: m_rule(d, "R1")["actions"].update({"A1": "-"}) , ["MODEL-ACT-VAL"],
         "对比基线里的不可行规则 R4 动作写「-」是合法通过的——动作取值域按 infeasible 字段机械区分。"),
        ("D5 判定表：不可行规则没写原因", "清空不可行规则 R4 的 infeasible_reason（R4 本来就不导出覆盖项，只改模型字段）。",
         lambda d: m_rule(d, "R4").update({"infeasible_reason": ""}), ["MODEL-INFEAS-REASON"], "对应判定表测试.md「不可行的规则要写明为什么凑不到一起」。"),
        ("D6 判定表：合并列没写它管哪几种组合", "清空 R2（条件 C3 为「-」）的 merged_note 字段。",
         lambda d: m_rule(d, "R2").update({"merged_note": ""}), ["MODEL-MERGED-NOTE"],
         "来自判定表测试.md:19「合并列……光看这一列看不出它管的是哪几种组合，要写明」——把这句写作要求变成机械必填检查。"),
        ("D7 判定表：把不可行规则 R4 当成覆盖项导出",
         "新建一条 TCOV 指向 R4（对应表 status=infeasible、infeasible_reason 照填，排除覆盖项自身格式问题）。",
         lambda d: (d["case"]["coverage_items"].append({
             "id": "TCOV-99", "english_name": "cov_infeas_rule", "description": "错误示范：把不可行规则 R4 导出为覆盖项",
             "risk_level": "高", "technique": "判定表测试", "variant": "",
             "trace_refs": [{"tm_ref": "TM-2", "element_ids": ["R4"]}], "infeasible_reason": "互斥条件不可构造"}),
             d["case"]["coverage_map"].append({"tcov": "TCOV-99", "status": "infeasible", "tc_refs": []})), ["MODEL-INFEAS-EXPORTED"],
         "即使覆盖项本身标了 infeasible 且字段合规，也拦下——因为按覆盖率与完成准则.md:25，判定表的不可行规则根本不进覆盖项清单，它进清单就会污染 T 与「清单条数」口径。"),
        ("D8 分类树：同一分类下出现重名类别",
         "金额档下加一个新编号 L-AMT-S2 但 label 也叫「小额（<=1000）」，并加进已有 TCOV 引用避开漏导出干扰。",
         lambda d: (get_m(d, "TM-3")["tree"]["children"][0]["children"].append({"id": "L-AMT-S2", "label": "小额（<=1000）", "children": []}),
                    tcov_of_model_with_elem(d, "TM-3", "L-AMT-S")["trace_refs"][0]["element_ids"].append("L-AMT-S2")), ["MODEL-TREE-DUP"],
         "脚本查同一父节点下子节点 label 不重复（对应「独立不重叠」中可机械判的部分；取值区间语义是否重叠仍由 S3 语义判）。"),
        ("D9 等价类：kind 写白名单外的值", "把 EC-1 的 kind 改成「可能有效」。",
         lambda d: get_m(d, "TM-4")["classes"][0].update({"kind": "可能有效"}), ["MODEL-EC-KIND"], "kind 只能是「有效」或「无效」。"),
        ("D10 等价类：一条覆盖项同时引两个等价类（破坏一对一）",
         "把 EC-1 的 TCOV 的 element_ids 改成 [\"EC-1\", \"EC-2\"]。",
         lambda d: tcov_of_model_with_elem(d, "TM-4", "EC-1")["trace_refs"][0].update({"element_ids": ["EC-1", "EC-2"]}),
         ["MODEL-COV-CARDINALITY"],
         "同时报两条基数错误（该 TCOV 引了 2 个等价类；EC-2 被 2 条覆盖项重复引用）。依据：等价类划分.md「每个等价类都识别为一个测试覆盖项，无覆盖档位」。"),
        ("D11 组合：一条组合里同一参数取两个值",
         "把组合 TCOV 的 element_ids 改成 [\"渠道=本行\", \"渠道=跨行\"]。",
         lambda d: get_c(d, "TCOV-16")["trace_refs"][0].update({"element_ids": ["渠道=本行", "渠道=跨行"]}),
         ["MODEL-COMB-DUP-PARAM"],
         "脚本从 P-V 对 id 解析出参数名，发现同一「渠道」取了两个值（其它 3 个 P-V 对仍被其它组合引用，无导出缺口干扰）。"),
        ("D12a 组合：命中模型禁止约束，但没标不可行",
         "给 TM-5 加约束 CON-1（forbid：渠道=跨行 且 卡种=信用卡，理由是跨行通道不受理信用卡取现），已有「跨行+信用卡」组合 TCOV 仍为 covered。",
         lambda d: get_m(d, "TM-5")["constraints"].append({"id": "CON-1", "forbid": {"渠道": "跨行", "卡种": "信用卡"}, "reason": "跨行通道暂不受理信用卡取现"}),
         ["MODEL-COMB-CONSTRAINT"],
         "这就是票 07 原则的典型落地：把约束结构化成 forbid 字典后，「哪条覆盖项撞上约束」由脚本查出来，不再需要模型逐条去读文字找。"),
    ]

    def d12b_mut(d):
        get_m(d, "TM-5")["constraints"].append({"id": "CON-1", "forbid": {"渠道": "跨行", "卡种": "信用卡"}, "reason": "跨行通道暂不受理信用卡取现"})
        target = next(c for c in d["case"]["coverage_items"]
                      if set(tr_e for tr in c["trace_refs"] for tr_e in tr["element_ids"]) == {"渠道=跨行", "卡种=信用卡"})
        tid_to_free = list(row_of(d, target["id"])["tc_refs"])
        target["infeasible_reason"] = "跨行通道暂不受理信用卡取现，该组合物理上无法执行"
        row = row_of(d, target["id"])
        row["status"] = "infeasible"
        row["tc_refs"] = []
        for t in tid_to_free:
            remove_case_everywhere(d, t)

    # 修正 D11 里组合 TCOV 的真实 id（按生成顺序第 16 条：TM1=5, TM2=3(6-8), TM3=4(9-12), TM4=3(13-15)，TM-5 从 TCOV-16 起）——上面用 get_c TCOV-16 是对的（第 1 条组合）。
    def d18a(d):
        get_m(d, "TM-5")["strength"] = "基本选择"
    def d18b(d):
        d18a(d)
        get_m(d, "TM-5")["base_values"] = {"渠道": "本行", "卡种": "借记卡"}

    d_extra_pairs = [
        ("D18a 组合：选「基本选择」档位却没配基本值", "把 TM-5 的 strength 改为「基本选择」，不写 base_values。",
         d18a, 1, ["MODEL-CT-BASE"], "基本选择档位要求每个参数都有基本值，脚本机械查 base_values。"),
        ("D18b 组合：选「基本选择」档位且配齐合法基本值 → 通过", "在 D18a 基础上补 base_values（渠道=本行、卡种=借记卡，均在参数 values 内）。",
         d18b, 0, [], "退出码 0：基本值合法，组合完全覆盖项的引用不受影响。"),
    ]
    for title, desc, fn, exp_exit, codes, note in d_extra_pairs:
        sid = title.split(" ")[0]
        groups["D"].append(run_case(sid, title, desc, fn, exp_exit, codes, note=note))

    for title, desc, fn, codes, note in d_cases:
        sid = title.split(" ")[0]
        groups["D"].append(run_case(sid, title, desc, fn, 1, codes, note=note))

    # D12b 追加到 D 组紧跟 D12a 后面
    d12b = run_case("D12b", "D12 第二步：命中约束的组合按不可行结构标记后 → 脚本放行且 T 扣除",
                    "在 D12a 基础上，把命中 CON-1 的组合 TCOV 标为 infeasible、填 infeasible_reason、对应表 status 改 infeasible 并清空 tc_refs，同时移除它独占的那条 TC（避免孤儿 TC）。",
                    d12b_mut, 0, [],
                    note="退出码 0。组合测试覆盖率变为 T=3（清单 4 条剔除 1 条不可行）、N=3 达标。而「这条约束理由本身是不是真的能成立」，脚本不判，交 S1 语义判据。")
    groups["D"].insert(12, d12b)  # 放在 D12a（索引 11）之后

    groups["D"] += [
        run_case("D13", "边界值：边界点的 value 不等于它所属区间的 min/max",
                 "把 B-MIN（下边界，所属区间 min=100）的 value 改成 120。",
                 lambda d: get_m(d, "TM-6")["boundaries"][0].update({"value": 120}), 1, ["MODEL-BV-VALUE"],
                 note="边界上的值必须等于所属有序区间的边界值（boundary 的数值标签机械核对）。"),
        run_case("D14", "边界值：boundary_method 写未定义方法",
                 "把 boundary_method 改成「四值边界」。",
                 lambda d: get_m(d, "TM-6").update({"boundary_method": "四值边界"}), 1, ["MODEL-BV-METHOD"],
                 note="按边界值分析.md，识别方法只有二值边界与三值边界两种（没有覆盖档位）。"),
        run_case("D15", "场景：模型里没有主场景",
                 "把唯一的 kind=主场景 的 SC-1 改成备选场景。",
                 lambda d: get_m(d, "TM-7")["scenarios"][0].update({"kind": "备选场景"}), 1, ["MODEL-SC-MAIN"],
                 note="场景测试.md 规定模型应包含主场景与备选场景，主场景必须存在可机械检查。"),
        run_case("D16", "场景：场景引用了动作库里不存在的 step id",
                 "给 SC-1 的 step_ids 追加不存在的动作编号 U99。",
                 lambda d: get_m(d, "TM-7")["scenarios"][0]["step_ids"].append("U99"), 1, ["MODEL-SC-STEP"],
                 note="脚本核对场景的动作序列与 steps 动作表闭合。"),
        run_case("D17", "边界值：区间 min 大于 max（下限大于上限）",
                 "把 TM-8 的日累计区间 min 改成 250000（大于 max=200000）。",
                 lambda d: get_m(d, "TM-8")["classes"][0].update({"min": 250000}), 1, ["MODEL-BV-RANGE"],
                 note="脚本机械核对区间 min<=max 与 step>0；下限高于上限的区间没有任何合法边界点，直接退 1。"),
    ]

    # E 组：模型兜底职责（脚本放行、判据与材料备好交模型）
    def e1(d):
        inc = next(c for c in d["case"]["coverage_items"] if c["infeasible_reason"])
        inc["infeasible_reason"] = "最近不想测这条，随便写个理由跳过"
    groups["E"].append(run_case(
        "E1", "语义兜底 1：不可行理由写得明显不成立但非空 → 脚本退 0（交 S1 审）",
        "找到基线里那条不可行覆盖项，把它的 infeasible_reason 改成一句非空但不成立的借口。",
        e1, 0, [],
        note="脚本退 0：status 与 tc_refs 联动正确、理由字段非空、T 照扣 1 条——机械部分全合规。理由真不真属于语义，由审查包第 7 节的 S1 判据交子代理判断。这也说明完备版没有「脚本乱猜语义」的毛病。"))

    def e2(d):
        c = tcov_of_model_with_elem(d, "TM-1", "T3")
        c["trace_refs"][0]["element_ids"] = ["T1"]
        t3 = next(t for t in get_m(d, "TM-1")["transitions"] if t["id"] == "T3")
        t3["excluded_reason"] = "不重要，这条不想写测试"
    groups["E"].append(run_case(
        "E2", "语义兜底 2：不导出豁免理由明显敷衍但非空 → 脚本退 0 并单列豁免清单（交 S2 审）",
        "让 T3 不被任何覆盖项引用，excluded_reason 写「不重要，这条不想写测试」。",
        e2, 0, [],
        note="脚本退 0 并在报告末尾把这条豁免与理由原文列出来——手续完全合法。接下来 E2 展示的 git 审查包就是模型把关时实际拿到的材料（第 4b 节）。"))

    # E3：只改被测源码、不改模型 JSON——脚本 check 不读源码判数值（放行），审查包按派单口径列出测试项源码路径供 S5 核对，但不自动拉未改模型进范围
    repo_e3 = SANDBOX / "git-e3"
    write_docs(repo_e3, copy.deepcopy(base_docs))
    git(repo_e3, "init", "-q", "-b", "main")
    git(repo_e3, "config", "user.name", "proto")
    git(repo_e3, "config", "user.email", "proto@local")
    git(repo_e3, "config", "commit.gpgsign", "false")
    e3_base = commit_all(repo_e3, "BASE：源码与模型一致（单笔限额 50000）").strip()
    (repo_e3 / "src/limit_rules.py").write_text(SRC_CODE.replace("SINGLE_LIMIT = 50000", "SINGLE_LIMIT = 80000"), encoding="utf-8")
    e3_head = commit_all(repo_e3, "REV-1：被测源码把单笔限额改为 80000（六份 JSON 未动）").strip()
    e3_pkt = OUT / "packet-source-change.md"
    e3_cmd = run_cmd(["python", "proto_full.py", "packet", "--repo", "sandbox/git-e3",
                      "--base", e3_base, "--head", e3_head,
                      "--src-dir", "src/limit_rules.py",
                      "--out", "sample-output/packet-source-change.md"])
    e3_check = run_cmd(["python", "proto_full.py", "check", "sandbox/git-e3"])
    e3_pkt_text = e3_pkt.read_text(encoding="utf-8")
    e3_sec5 = e3_pkt_text.split("## 5. 范围内条目全文")[1].split("## 5b.")[0]
    e3_info = {
        "check": e3_check, "cmd": e3_cmd, "base": e3_base, "head": e3_head,
        "src_code_head": (repo_e3 / "src/limit_rules.py").read_text(encoding="utf-8"),
        "sec2": e3_pkt_text.split("## 2. 送审范围")[1].split("## 3.")[0].strip(),
        "sec5_body": e3_sec5.strip(),
        "sec5b": e3_pkt_text.split("## 5b.")[1].split("## 6.")[0].strip(),
        "tm8_in_sec5": ("### TM-8\n" in e3_sec5),
        "tm6_in_sec5": ("### TM-6\n" in e3_sec5),
        "tm6_max": get_m(base_docs, "TM-6")["classes"][0]["max"],
        "packet_text": e3_pkt_text,
    }

    # F 组：git 版本链（增量 BASE..HEAD、复检 FIX_BASE..HEAD、全量 START..HEAD）与 DEC 只增不改
    repo_f = SANDBOX / "git-design"
    repo_f.mkdir(parents=True, exist_ok=True)
    git(repo_f, "init", "-q", "-b", "main")
    git(repo_f, "config", "user.name", "proto")
    git(repo_f, "config", "user.email", "proto@local")
    git(repo_f, "config", "commit.gpgsign", "false")
    ddir = repo_f / "design-out"
    (ddir / "src").mkdir(parents=True)
    (repo_f / "README.md").write_text("# 版本链沙盒\n", encoding="utf-8")
    start_sha = commit_all(repo_f, "START：需求起点（尚无测评方案 JSON）").strip()

    write_docs(ddir, copy.deepcopy(base_docs))
    base_sha = commit_all(repo_f, "BASE：第 5 步末初稿（8 模型 27 覆盖项）").strip()

    rev1_docs = copy.deepcopy(base_docs)
    next(t for t in get_m(rev1_docs, "TM-1")["transitions"] if t["id"] == "T2")["guard"] = "卡有效且未过期"
    add_feasible_rule_and_cov(
        rev1_docs, "TM-2",
        {"id": "R5", "conditions": {"C1": "N", "C2": "Y", "C3": "Y"}, "actions": {"A1": "N", "A2": "Y"},
         "infeasible": False, "infeasible_reason": "", "merged_note": ""},
        "规则 R5：卡已挂失且金额未超限额拒绝交易")
    write_docs(ddir, rev1_docs)
    rev1_sha = commit_all(repo_f, "REV-1：改 T2 guard 并新增判定表规则 R5").strip()

    rev2a_docs = copy.deepcopy(rev1_docs)
    rev2a_docs["dec"]["model_decisions"].append({
        "id": "DEC-5", "step": "第 5 步", "decision": "补充 R5 后维持判定表全覆盖", "alternatives": "不补 R5",
        "rationale": "R5 为独立可行规则组合", "source": "从测试项推的",
    })
    write_docs(ddir, rev2a_docs)
    rev2a_sha = commit_all(repo_f, "REV-2a：复检修订（新增 DEC-5，旧模型决策未动）").strip()

    f_checks = {
        "f1": run_cmd(["python", "proto_full.py", "check", "sandbox/git-design/design-out", "--base", start_sha]),
        "f2": run_cmd(["python", "proto_full.py", "check", "sandbox/git-design/design-out", "--base", rev1_sha]),
    }
    rev2b_docs = copy.deepcopy(rev2a_docs)
    next(d for d in rev2b_docs["dec"]["model_decisions"] if d["id"] == "DEC-2")["rationale"] = "偷偷改掉旧决策依据"
    next(d for d in rev2b_docs["dec"]["model_decisions"] if d["id"] == "DEC-3")["alternatives"] = "改掉考虑过的其他做法"
    write_docs(ddir, rev2b_docs)
    rev2b_sha = commit_all(repo_f, "REV-2b：违规改动（篡改 DEC-2、DEC-3 文字，编号仍连号）").strip()
    f_checks["f3_mod_base"] = run_cmd(["python", "proto_full.py", "check", "sandbox/git-design/design-out", "--base", rev1_sha])
    f_checks["f3_mod_nobase"] = run_cmd(["python", "proto_full.py", "check", "sandbox/git-design/design-out"])

    rev2c_docs = copy.deepcopy(rev2b_docs)
    rev2c_docs["dec"]["model_decisions"] = [d for d in rev2c_docs["dec"]["model_decisions"] if d["id"] != "DEC-4"]
    write_docs(ddir, rev2c_docs)
    rev2c_sha = commit_all(repo_f, "REV-2c：再删旧模型决策 DEC-4").strip()
    f_checks["f3_del_base"] = run_cmd(["python", "proto_full.py", "check", "sandbox/git-design/design-out", "--base", rev1_sha])

    # E2 对应的 git 审查包：在 REV-2a 之上提交一笔「新增假豁免」REV-3，展示脚本给模型备好的把关材料
    git(repo_f, "checkout", "-q", rev2a_sha)
    rev3_docs = copy.deepcopy(rev2a_docs)
    b2b(rev3_docs)
    write_docs(ddir, rev3_docs)
    rev3_sha = commit_all(repo_f, "REV-3：把 T3 改成豁免导出（含假归属理由）").strip()
    e2_check_git = run_cmd(["python", "proto_full.py", "check", "sandbox/git-design/design-out", "--base", rev2a_sha])
    e2_pkt_cmd = run_cmd(["python", "proto_full.py", "packet", "--repo", "sandbox/git-design/design-out",
                          "--base", rev2a_sha, "--head", rev3_sha, "--out", "sample-output/packet-exemption.md"])
    e2_pkt_txt = (OUT / "packet-exemption.md").read_text(encoding="utf-8")
    sec4b = e2_pkt_txt.split("## 4b. 导出豁免专项核对清单")[1].split("## 5.")[0]
    exemption_demo = {
        "base": rev2a_sha, "head": rev3_sha, "check": e2_check_git, "cmd": e2_pkt_cmd,
        "sec4b": ("## 4b. 导出豁免专项核对清单" + sec4b).strip(),
        "packet_text": e2_pkt_txt,
    }
    # 恢复工作区到 REV-2a 供后续三包与一致性保持
    git(repo_f, "checkout", "-q", rev2a_sha)

    packets = {}
    for tag, bsha, hsha in (("round1", base_sha, rev1_sha), ("round2", rev1_sha, rev2a_sha), ("full", start_sha, rev2a_sha)):
        out_file = OUT / ("packet-%s.md" % tag)
        rel_out = "sample-output/packet-%s.md" % tag
        cmd = run_cmd(["python", "proto_full.py", "packet", "--repo", "sandbox/git-design/design-out",
                       "--base", bsha, "--head", hsha, "--out", rel_out])
        txt = out_file.read_text(encoding="utf-8")
        packets[tag] = {
            "cmd": cmd, "base": bsha, "head": hsha, "text": txt,
            "sec2": txt.split("## 2. 送审范围")[1].split("## 3.")[0].strip(),
            "sec3": txt.split("## 3. 模型字段级变更明细")[1].split("## 4.")[0].strip(),
            "sec4": txt.split("## 4. 因模型元素改动而波及的未改覆盖项")[1].split("## 4b.")[0].strip(),
            "sec4b": ("## 4b. 导出豁免专项核对清单" + txt.split("## 4b. 导出豁免专项核对清单")[1].split("## 5.")[0]).strip(),
        }

    rules_txt = (OUT / "rules.txt").read_text(encoding="utf-8")
    sem_txt = (OUT / "semantic-criteria.md").read_text(encoding="utf-8")

    all_flat = groups["B"] + groups["C"] + groups["D"] + groups["E"]
    fails = [s["id"] for s in all_flat if not s["ok"]]
    if fails:
        print("警告：以下场景结果与预期不符 ->", fails)

    records = {
        "models_json": {m["id"]: json.dumps(m, ensure_ascii=False, indent=2) for m in base_docs["model"]["models"]},
        "cov_example": json.dumps(get_c(base_docs, "TCOV-6"), ensure_ascii=False, indent=2),
        "src_code": SRC_CODE,
        "b_group": groups["B"], "c_group": groups["C"], "d_group": groups["D"], "e_group": groups["E"],
        "f_checks": f_checks, "f_shas": {"start": start_sha, "base": base_sha, "rev1": rev1_sha, "rev2a": rev2a_sha, "rev2b": rev2b_sha, "rev2c": rev2c_sha},
        "packets": packets, "e3_info": e3_info, "exemption_demo": exemption_demo,
        "rules_text": rules_txt, "sem_text": sem_txt,
        "base_jsons": {k: (OUT / fn).read_text(encoding="utf-8") for k, fn in FILES.items()},
        "counts": {"b": len(groups["B"]), "c": len(groups["C"]), "d": len(groups["D"]), "e": len(groups["E"]),
                   "check_total": len(all_flat), "f_total": len(f_checks)},
        "all_ok": not fails,
    }
    (BASE_DIR / "records.json").write_text(json.dumps(records, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    print("check 场景（B/C/D/E）共 %d 个，全部符合预期：%s；另 F 组 git --base check 共 %d 次" % (len(all_flat), not fails, len(f_checks)))
    for g in ("B", "C", "D", "E"):
        print(g + " 组：")
        for s in groups[g]:
            codes = ",".join(sorted({ln.split(']')[0][3:] for ln in s['r']['out'].splitlines() if ln.startswith('- [')}))
            print("  %s exit=%d expect=%d ok=%s [%s]" % (s["id"], s["r"]["exit"], s["expect_exit"], s["ok"], codes[:120]))
    for k, r in f_checks.items():
        codes = ",".join(ln.split(']')[0][3:] for ln in r["out"].splitlines() if ln.startswith('- ['))
        print("  F %s exit=%d [%s]" % (k, r["exit"], codes))
    print("E3 packet:", e3_info["cmd"]["out"].splitlines()[0])
    for tag in ("round1", "round2", "full"):
        print("packet", tag, packets[tag]["cmd"]["out"].splitlines()[0])


if __name__ == "__main__":
    main()

