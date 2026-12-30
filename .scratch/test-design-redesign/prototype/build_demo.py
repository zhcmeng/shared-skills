"""搭沙盒并真实跑场景，产出 records.json 与 sample-output/ 样例。

在 prototype/ 下运行：python build_demo.py
"""
import copy
import json
import os
import shutil
import stat
import subprocess
import sys
from pathlib import Path

import proto


def rmtree(path: Path):
    def _onexc(func, p, exc):
        os.chmod(p, stat.S_IWRITE)
        func(p)
    if path.exists():
        shutil.rmtree(path, onexc=_onexc)

BASE_DIR = Path(__file__).resolve().parent
SANDBOX = BASE_DIR / "sandbox"
OUT = BASE_DIR / "sample-output"
REPO_ROOT = Path(__file__).resolve().parents[3]
CURRENT_CD = proto.FILES

ENV_FIXED = {
    "GIT_AUTHOR_DATE": "2026-12-30T10:00:00",
    "GIT_COMMITTER_DATE": "2026-12-30T10:00:00",
}


def base_docs():
    model = {
        "models": [
            {
                "id": "TM-1",
                "english_name": "login_state",
                "goal": "覆盖登录与口令错误的状态转换",
                "risk_level": "高",
                "strategy": {
                    "techniques": ["状态转移测试"],
                    "note": "按 N=1 转换覆盖选状态转换；口令长度边界另用边界值分析补充（TM-2）",
                },
                "model_body": (
                    "| 转换 | 起始状态 | 事件 | 结束状态 | 动作与输出 |\n"
                    "|---|---|---|---|---|\n"
                    "| T1 | 未登录 | 输入正确口令 | 已登录 | 建立会话并返回令牌 |\n"
                    "| T2 | 已登录 | 退出登录 | 未登录 | 清除会话 |\n"
                    "| T3 | 未登录 | 输入错误口令 | 未登录 | 返回口令错误提示 |\n\n"
                    "状态变量只有两个取值：未登录、已登录；不含锁定状态（本期用户不纳入锁定，见 DEC-1 的相邻决策）。"
                ),
            },
            {
                "id": "TM-2",
                "english_name": "password_length_boundaries",
                "goal": "覆盖口令长度的有效边界与越界值",
                "risk_level": "中",
                "strategy": {
                    "techniques": ["边界值分析"],
                    "note": "长度下限 8 取边界内点 8 与边界外点 7；理论极值另列覆盖项并在不可行时给原因",
                },
                "model_body": (
                    "- 最小有效长度 = 8：边界外点 7，边界内点 8\n"
                    "- 理论极值上界：2^63 字符（超出物理内存，记为不可行覆盖项）"
                ),
            },
        ],
        "model_trace": [
            {"basis": "需求 REQ-LOGIN-01", "tm_refs": ["TM-1"], "note": "登录状态转换规则出处"},
            {"basis": "需求 REQ-LOGIN-02", "tm_refs": ["TM-2"], "note": "口令最小长度 8 出处"},
        ],
    }

    case = {
        "coverage_items": [
            {"id": "TCOV-1", "english_name": "login_success", "description": "未登录输入正确口令转为已登录并返回令牌",
             "risk_level": "高", "technique": "状态转移测试", "variant": "N=1 转换覆盖",
             "tm_refs": ["TM-1"], "trace_note": "TM-1 的转换 T1", "infeasible_reason": ""},
            {"id": "TCOV-2", "english_name": "logout_success", "description": "已登录退出登录转为未登录并清除会话",
             "risk_level": "高", "technique": "状态转移测试", "variant": "N=1 转换覆盖",
             "tm_refs": ["TM-1"], "trace_note": "转换 T2", "infeasible_reason": ""},
            {"id": "TCOV-3", "english_name": "wrong_password_rejected", "description": "未登录输入错误口令保持未登录并提示口令错误",
             "risk_level": "高", "technique": "状态转移测试", "variant": "N=1 转换覆盖",
             "tm_refs": ["TM-1"], "trace_note": "转换 T3", "infeasible_reason": ""},
            {"id": "TCOV-4", "english_name": "password_length_huge", "description": "口令长度为 2^63 字符时的处理",
             "risk_level": "低", "technique": "边界值分析", "variant": "",
             "tm_refs": ["TM-2"], "trace_note": "理论极值 2^63 字符",
             "infeasible_reason": "需约 9.2×10^18 字节内存，远超任何可执行测试环境的物理内存上限，无法构造该输入"},
            {"id": "TCOV-5", "english_name": "password_length_7", "description": "7 位口令低于下限 8 被拒绝设置",
             "risk_level": "中", "technique": "边界值分析", "variant": "",
             "tm_refs": ["TM-2"], "trace_note": "最小值 8 的边界外点 7", "infeasible_reason": ""},
            {"id": "TCOV-6", "english_name": "password_length_8", "description": "8 位口令达到下限 8 被接受并可登录",
             "risk_level": "中", "technique": "边界值分析", "variant": "",
             "tm_refs": ["TM-2"], "trace_note": "最小值 8 的边界内点 8", "infeasible_reason": ""},
        ],
        "cases": [
            {"id": "TC-1", "english_name": "login_success_sets_session", "goal": "验证正确口令登录建立会话",
             "risk_level": "高", "preconditions": "测试服务可用（ENV-1）",
             "input": "账号 user1 与正确口令 DATA-1", "expected": "返回非空会话令牌，会话状态为已登录",
             "assertion_layer": "落在输出上", "data_refs": ["DATA-1"], "env_refs": ["ENV-1"], "pre_tc_refs": []},
            {"id": "TC-2", "english_name": "logout_clears_session", "goal": "验证退出登录清除会话",
             "risk_level": "高", "preconditions": "已按 TC-1 登录成功且会话有效",
             "input": "调用退出登录接口", "expected": "原会话令牌失效，账号状态为未登录",
             "assertion_layer": "落在输出上", "data_refs": [], "env_refs": [], "pre_tc_refs": ["TC-1"]},
            {"id": "TC-3", "english_name": "wrong_password_keeps_logged_out", "goal": "验证错误口令不建立会话",
             "risk_level": "高", "preconditions": "测试服务可用（ENV-1）",
             "input": "账号 user1 与错误口令 DATA-2", "expected": "返回口令错误提示，账号状态保持未登录",
             "assertion_layer": "落在输出上", "data_refs": ["DATA-2"], "env_refs": ["ENV-1"], "pre_tc_refs": []},
            {"id": "TC-4", "english_name": "password_7_rejected", "goal": "验证 7 位口令被拒绝",
             "risk_level": "中", "preconditions": "测试服务可用（ENV-1）",
             "input": "使用 DATA-3 的第 1 组 7 位口令注册", "expected": "返回口令至少 8 位的错误提示，注册未生效",
             "assertion_layer": "落在输出上", "data_refs": ["DATA-3"], "env_refs": ["ENV-1"], "pre_tc_refs": []},
            {"id": "TC-5", "english_name": "password_8_accepted_flow", "goal": "验证 8 位口令通过注册并登录的过程符合预期",
             "risk_level": "中", "preconditions": "干净浏览器配置就绪（ENV-2）",
             "input": "在注册页使用 DATA-3 的第 2 组 8 位口令注册并随即登录", "expected": "页面提示注册成功并进入已登录首页，期间无报错提示",
             "assertion_layer": "要读执行过程", "data_refs": ["DATA-3"], "env_refs": ["ENV-2"], "pre_tc_refs": []},
        ],
        "common_preconditions": "账号 user1 在每条用例开始前重置为初始状态（未登录、口令为 DATA-1 对应的正确口令）。",
        "coverage_map": [
            {"tcov": "TCOV-1", "status": "covered", "tc_refs": ["TC-1"]},
            {"tcov": "TCOV-2", "status": "covered", "tc_refs": ["TC-2"]},
            {"tcov": "TCOV-3", "status": "covered", "tc_refs": ["TC-3"]},
            {"tcov": "TCOV-4", "status": "infeasible", "tc_refs": []},
            {"tcov": "TCOV-5", "status": "covered", "tc_refs": ["TC-4"]},
            {"tcov": "TCOV-6", "status": "covered", "tc_refs": ["TC-5"]},
        ],
    }

    proc = {
        "procedures": [
            {"id": "TP-1", "english_name": "run_output_judged_cases", "goal": "跑可由脚本判结果的登录与口令边界用例",
             "risk_level": "中", "executor": "脚本", "change_scope": "只读",
             "startup": "确认测试服务可用（ENV-1）",
             "ordered_tc_refs": ["TC-1", "TC-2", "TC-3", "TC-4"],
             "relation": "先执行本批，再交给 TP-2", "stop_condition": "任一命令退出码非零即停止",
             "env_refs": ["ENV-1"], "data_refs": [], "tp_refs": ["TP-2"]},
            {"id": "TP-2", "english_name": "run_process_judged_case", "goal": "跑需要观察页面操作过程才能判定的用例",
             "risk_level": "中", "executor": "子代理", "change_scope": "只读",
             "startup": "准备干净浏览器配置（ENV-2）",
             "ordered_tc_refs": ["TC-5"],
             "relation": "在 TP-1 完成之后执行", "stop_condition": "TC-5 给出判定后结束",
             "env_refs": ["ENV-2"], "data_refs": [], "tp_refs": ["TP-1"]},
        ],
        "batches": [
            {"batch": "脚本批", "tp_ref": "TP-1", "target": "tests/test_login_flow.py", "note": "落成 unittest 测试函数"},
            {"batch": "评测批", "tp_ref": "TP-2", "target": "cases/ 下以派生用例目录名命名的目录", "note": "落成评测用例配置"},
        ],
    }

    data = {
        "data_items": [
            {"id": "DATA-1", "english_name": "valid_password", "description": "user1 的正确口令（8 位字母数字组合）",
             "reset_requirement": "每条用例前确认未被修改", "body_text": ""},
            {"id": "DATA-2", "english_name": "wrong_password", "description": "user1 的错误口令（与正确口令仅末位不同）",
             "reset_requirement": "无需重置", "body_text": ""},
            {"id": "DATA-3", "english_name": "boundary_passwords", "description": "边界口令组合，正文见下面",
             "reset_requirement": "无需重置", "body_text": "第 1 组（7 位）：Passw0r\n第 2 组（8 位）：Passw0rd"},
        ],
    }

    env = {
        "environment_items": [
            {"id": "ENV-1", "english_name": "python_service_runtime", "item_name": "Python 测试服务运行环境",
             "description": "已安装 Python 3.13，本地测试服务在默认端口运行"},
            {"id": "ENV-2", "english_name": "clean_browser_profile", "item_name": "干净浏览器配置",
             "description": "不带历史 Cookie 与本地存储的浏览器用户目录"},
        ],
    }

    dec = {
        "user_decisions": [
            {"id": "DEC-1", "step": "第 0 步", "decision": "本期只测登录与口令长度边界，不纳入找回密码",
             "alternatives": "把找回密码一起纳入", "rationale": "用户明确限定本期范围只交付登录", "source": "用户给的"},
        ],
        "model_decisions": [
            {"id": "DEC-2", "step": "第 2 步", "decision": "登录状态模型用状态转移测试、取 N=1 转换覆盖",
             "alternatives": "改用场景法不写状态表", "rationale": "状态少、转换明确，状态表能直接导出 TCOV", "source": "从测试项推的"},
            {"id": "DEC-3", "step": "第 3 步", "decision": "口令长度边界取 7、8，并把 2^63 列为不可行覆盖项",
             "alternatives": "只写 7 和 8 不列 2^63", "rationale": "理论极值不可构造，列出并写明不可行原因便于交代取舍", "source": "技能定的"},
            {"id": "DEC-4", "step": "第 5 步", "decision": "TC-1 至 TC-4 排进脚本批 TP-1",
             "alternatives": "全部排进同一个子代理批", "rationale": "这四条判据都落在输出上，脚本可直接判定", "source": "从测试项推的"},
            {"id": "DEC-5", "step": "第 5 步", "decision": "TC-5 单独排进子代理执行的 TP-2",
             "alternatives": "改写预期强行并入 TP-1", "rationale": "判据要看页面操作过程，按执行器与判据层配对原则单列", "source": "从测试项推的"},
        ],
    }

    return {"model": model, "case": case, "proc": proc, "data": data, "env": env, "dec": dec}


def write_docs(root: Path, docs):
    root.mkdir(parents=True, exist_ok=True)
    for k, fn in proto.FILES.items():
        (root / fn).write_text(json.dumps(docs[k], ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def run_cmd(argv, cwd=BASE_DIR):
    p = subprocess.run(argv, cwd=str(cwd), capture_output=True, text=True,
                       encoding="utf-8", errors="replace")
    out = p.stdout or ""
    if p.stderr:
        out += ("\n[stderr]\n" + p.stderr)
    shown = []
    for a in argv:
        s = str(a)
        if s == sys.executable:
            shown.append("python")
        elif s == str(BASE_DIR / "proto.py"):
            shown.append("proto.py")
        elif s.startswith(str(REPO_ROOT)):
            shown.append(s.replace(str(REPO_ROOT), "<仓库>").replace("\\", "/"))
        elif str(BASE_DIR) in s:
            shown.append(s.replace(str(BASE_DIR) + "\\", "").replace(str(BASE_DIR) + "/", "").replace("\\", "/"))
        else:
            shown.append(s)
    return {"cmd": " ".join(shown), "exit": p.returncode, "out": out.rstrip("\n")}


def git(d, *args, check=True):
    p = subprocess.run(["git", "-C", str(d)] + list(args), capture_output=True,
                       text=True, encoding="utf-8", errors="replace", env={**__import__("os").environ, **ENV_FIXED})
    if check and p.returncode != 0:
        raise RuntimeError("git %s failed: %s" % (" ".join(args), p.stderr))
    return p.stdout.strip()


def commit_all(d, msg):
    git(d, "add", "-A")
    git(d, "-c", "commit.gpgsign=false", "commit", "-q", "--allow-empty", "-m", msg)
    return git(d, "rev-parse", "HEAD")


def reset_git(d):
    git(d, "checkout", "--", ".")
    git(d, "clean", "-fdq")


def find_item(docs, doc_key, list_key, item_id):
    for it in docs[doc_key][list_key]:
        if it["id"] == item_id:
            return it
    raise KeyError(item_id)


def find_map(docs, tcov_id):
    for r in docs["case"]["coverage_map"]:
        if r["tcov"] == tcov_id:
            return r
    raise KeyError(tcov_id)


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    for d in (SANDBOX, OUT):
        rmtree(d)
    SANDBOX.mkdir(parents=True)
    OUT.mkdir(parents=True)

    docs = base_docs()
    base_dir = SANDBOX / "base-json"
    write_docs(base_dir, docs)
    for k, fn in proto.FILES.items():
        (OUT / fn).write_text((base_dir / fn).read_text(encoding="utf-8"), encoding="utf-8")

    (SANDBOX / "criteria-demo.md").write_text(
        "（原型演示用判据占位文本；正式判据措辞归票 08/09 定，这里只验证内嵌与携带方式。）\n"
        "1. 预期结果与依据/源码一致，不把未规定的值当硬判据。\n"
        "2. TC 的预期能判它声称覆盖的 TCOV。\n"
        "3. 判据落在可观察行为上，用户原话输入指代唯一。\n"
        "4. 无无关动作，保留须有 DEC 理由。\n"
        "5. TC、TCOV、DEC、策略摘要口径一致，不可行理由成立且剔除已记 DEC。\n",
        encoding="utf-8",
    )
    criteria_rel = "sandbox/criteria-demo.md"

    groups = []

    def group(gid, title, desc=""):
        g = {"id": gid, "title": title, "desc": desc, "scenarios": []}
        groups.append(g)
        return g

    def add_scen(g, sid, title, desc, commands, note="", extra=None):
        s = {"id": sid, "title": title, "desc": desc, "commands": commands, "note": note, "extra": extra or {}}
        g["scenarios"].append(s)
        return s

    # ---------------- A 组：基线形态与派生 ----------------
    ga = group("A", "一、JSON 源长什么样（含「用例目录名」等派生值）",
               "产出目录里只有六个 .json，没有任何 .md。所有字段都是英文 snake_case 键，文字值仍是中文。")

    # ---------------- B 组：check 单入口（读 JSON） ----------------
    gb = group("B", "二、机械检查单入口 check（读六个 JSON 源）",
               "对应票 07 已定：check_docs.py 一个入口跑全部机械检查，一次报告、退出码 0/1/2、--rules 列全规则。以下全部是真实运行输出。范围对账（源码/测试全集）按票 04 另定，本原型未实现。")

    # B1 基线通过
    b1_out = run_cmd(["python", "proto.py", "check", "sandbox/base-json"])
    add_scen(gb, "B1", "基线通过：六个 JSON 合规、目录里没有 .md",
             "基线含 6 条覆盖项，其中 TCOV-4 为不可行（在边界值分析组里从 T 扣掉），其余 5 条都有用例覆盖。命令：ls 列目录 + check。",
             [{"cmd": "ls sandbox/base-json", "exit": 0, "out": "\n".join(sorted(p.name for p in base_dir.iterdir()))}, b1_out],
             note="要点：覆盖率按覆盖项自带的 technique + variant 字段分组，不解析策略摘要或描述栏里的文字；不可行项 TCOV-4 使边界值组 T 从 3 扣到 2。C=100% 只是显示值，判定是 N == T。")

    def run_mut(sid, title, desc, mutate, note="", extra_args=None, multi=None):
        d = SANDBOX / ("case-" + sid)
        write_docs(d, copy.deepcopy(docs))
        ddocs = proto.load_docs(d)
        mutate(ddocs)
        write_docs(d, ddocs)
        rel = "sandbox/case-" + sid
        cmds = multi if multi is not None else [run_cmd(["python", "proto.py", "check", rel] + (extra_args or []))]
        add_scen(gb, sid, title, desc, cmds, note=note)

    run_mut("B2", "覆盖率不达标：一条非不可行覆盖项没有用例", "把 TCOV-5 的对应行改成 status=uncovered、tc_refs=[]，跑 check。",
            lambda d: find_map(d, "TCOV-5").update({"status": "uncovered", "tc_refs": []}),
            note="要点：结构问题与覆盖缺口一次列全。TCOV-5 变成 uncovered 后，原本靠它引用的 TC-4 不再被任何 tc_refs 引用，所以同时报「孤儿用例」——说明对应表和覆盖项一起动才算改完。")

    run_mut("B3", "不可行结构①：标 infeasible 但原因字段空", "把 TCOV-4 的 infeasible_reason 清空（对应表 status 仍是 infeasible）。",
            lambda d: find_item(d, "case", "coverage_items", "TCOV-4").update({"infeasible_reason": ""}),
            note="票 07 Q8 已定：结构归脚本（原因非空）。此时 T 不扣该项而 N<T，所以同时报 COV-NOT-MET。")

    run_mut("B4", "不可行结构②：status 是 infeasible 却写了用例", "把 TCOV-5 的 status 改 infeasible，tc_refs 保留 [\"TC-4\"]，且覆盖项补了原因文本。",
            lambda d: (find_map(d, "TCOV-5").update({"status": "infeasible"}),
                       find_item(d, "case", "coverage_items", "TCOV-5").update({"infeasible_reason": "测试环境时间窗不够"})),
            note="不可行就不能同时挂着覆盖它的用例（现行规则「含不可行且不含 TC 编号」在 JSON 里变成 status 与 tc_refs 两个字段各自查，不会再靠字符串猜）。")

    run_mut("B5", "不可行结构③：覆盖项写了原因但对应表标 covered", "给 TCOV-6 填 infeasible_reason，但对应表保持 status=covered、tc_refs=[\"TC-5\"]。",
            lambda d: find_item(d, "case", "coverage_items", "TCOV-6").update({"infeasible_reason": "测试环境不稳定不想测"}),
            note="两处信息必须一致：一处说不可行、另一处说已被用例覆盖，机械检查直接拦下，不让两处说法悄悄分叉。")

    run_mut("B6", "引用闭合：data_refs 里写了不存在的 DATA-99", "把 TC-1 的 data_refs 改成 [\"DATA-1\", \"DATA-99\"]（正文不动）。",
            lambda d: find_item(d, "case", "cases", "TC-1").update({"data_refs": ["DATA-1", "DATA-99"]}),
            note="对照 B7：字段里写了编号但盘上没有 = REF-DANGLING；正文写了编号但字段没写 = REF-BODY（下一场景）。两类各管一头，不会漏。")

    run_mut("B7", "正文编号未写进引用字段（REF-BODY）", "把 TC-3 的 input 改为「账号 user1 与 DATA-2 或 DATA-99 口令」，data_refs 保持 [\"DATA-2\"]。",
            lambda d: find_item(d, "case", "cases", "TC-3").update({"input": "账号 user1 与 DATA-2 或 DATA-99 口令"}),
            note="为什么需要这条：增量复查若按「引用字段」建索引找被波及条目，模型在正文里写了 DATA-99 却没填 data_refs，索引就抓不到这条依赖。这条把「正文编号」和「引用字段」焊死。")

    run_mut("B8", "执行器与判据层不匹配（REF-EXEC-LAYER）", "把 TC-5（判据层「要读执行过程」）加进脚本规程 TP-1 的 ordered_tc_refs。",
            lambda d: find_item(d, "proc", "procedures", "TP-1")["ordered_tc_refs"].append("TC-5"),
            note="现行 check_docs.py 的 EXECUTOR_LAYER 就是查这件事；JSON 下直接比两个字段，不依赖表格列名。")

    run_mut("B9", "DEC 编号跳号与块归属错误（不依赖 --base）", "新增一条 DEC-9（跳过 6/7/8）放 model_decisions，并把 DEC-2 的 source 改为「用户给的」。",
            lambda d: (d["dec"]["model_decisions"].append({"id": "DEC-9", "step": "第 6 步", "decision": "补一条", "alternatives": "不补", "rationale": "测试跳号", "source": "技能定的"}),
                       find_item(d, "dec", "model_decisions", "DEC-2").update({"source": "用户给的"})),
            note="DEC 1 起连号与分块归属属结构检查，每次全量跑；「旧条文本有没有被改」才走 --base 的 git 比对。")

    # B10 非 DEC 空号 + issue 发号
    d_b10 = SANDBOX / "case-B10"
    write_docs(d_b10, copy.deepcopy(docs))
    b10_docs = proto.load_docs(d_b10)
    b10_docs["case"]["coverage_items"] = [t for t in b10_docs["case"]["coverage_items"] if t["id"] != "TCOV-5"]
    b10_docs["case"]["cases"] = [c for c in b10_docs["case"]["cases"] if c["id"] != "TC-4"]
    b10_docs["case"]["coverage_map"] = [r for r in b10_docs["case"]["coverage_map"] if r["tcov"] != "TCOV-5"]
    b10_docs["proc"]["procedures"][0]["ordered_tc_refs"] = ["TC-1", "TC-2", "TC-3"]
    write_docs(d_b10, b10_docs)
    add_scen(gb, "B10", "非 DEC 编号允许空号，发新号从最大号 +1（不回收空号）",
             "删掉 TCOV-5 与 TC-4 后跑 check，再用原型 issue 命令模拟发号。",
             [run_cmd(["python", "proto.py", "check", "sandbox/case-B10"]),
              run_cmd(["python", "proto.py", "issue", "sandbox/case-B10", "TCOV-"]),
              run_cmd(["python", "proto.py", "issue", "sandbox/case-B10", "DATA-", "--count", "2"])],
             note="对应现行「除 DEC- 外其余编号不回收空号」与「每跑一次都从盘上现数最大号」。原型 issue 直接数 JSON 里的最大号，不读 .md，也不会在改 JSON 后未重渲染时发重号。")

    r_rules = run_cmd(["python", "proto.py", "rules"])
    (OUT / "rules.txt").write_text(r_rules["out"] + "\n", encoding="utf-8")
    add_scen(gb, "B11", "--rules 输出全部机械检查规则（一次列全）",
             "对应票 07 Q7：--rules 一并列出全部规则，主流程可把它作为规则说明附进审查包。",
             [r_rules],
             note="下面默认折叠的是真实输出全文；在 sample-output/rules.txt 也存了一份。")

    # B12 输入错误（两条命令）
    d_b12a = SANDBOX / "case-B12a"
    write_docs(d_b12a, copy.deepcopy(docs))
    (d_b12a / proto.FILES["dec"]).unlink()
    d_b12b = SANDBOX / "case-B12b"
    write_docs(d_b12b, copy.deepcopy(docs))
    (d_b12b / proto.FILES["case"]).write_text("{ 这不是合法 JSON", encoding="utf-8")
    add_scen(gb, "B12", "输入或参数错：缺文件、JSON 语法坏 → 退出码 2",
             "区分「设计内容不符合（退 1）」与「输入本身读不了（退 2）」。",
             [run_cmd(["python", "proto.py", "check", "sandbox/case-B12a"]),
              run_cmd(["python", "proto.py", "check", "sandbox/case-B12b"])])

    # ---------------- C 组：DEC 与 git 版本链 ----------------
    gc = group("C", "三、DEC 只增不改：走 git 版本链（--base）",
               "场景目录 sandbox/design-out 是独立 git 仓库。版本链按票 07 Q6：BASE = 进入第 6 步时主控记的 HEAD（第 5 步末的提交，里面已有初稿六份 JSON）；第 6 步每轮送审前提交送审版本 REV-1、REV-2。")

    design = SANDBOX / "design-out"
    design.mkdir(parents=True)
    git(design, "init", "-q", "-b", "main")
    git(design, "config", "user.name", "proto")
    git(design, "config", "user.email", "proto@local")
    git(design, "config", "commit.gpgsign", "false")
    (design / "README.md").write_text("第 0 步开工占位（起点提交，还没有六份测评方案 JSON）。\n", encoding="utf-8")
    start_sha = commit_all(design, "第 0 步：开工起点")

    # BASE：初稿六份（TCOV-6 暂 uncovered，等第 6 步前补）
    base_docs_v0 = copy.deepcopy(docs)
    find_map(base_docs_v0, "TCOV-6")["status"] = "uncovered"
    find_map(base_docs_v0, "TCOV-6")["tc_refs"] = []
    write_docs(design, base_docs_v0)
    base_sha = commit_all(design, "第 5 步末：六份 JSON 初稿（进第 6 步时的 BASE）")

    # REV-1：首轮送审版本（补齐 TCOV-6 覆盖，修一处文字）
    write_docs(design, docs)
    rev1_sha = commit_all(design, "第 6 步：首轮送审版本 REV-1")

    sh_base = base_sha[:8]
    sh_rev1 = rev1_sha[:8]
    sh_start = start_sha[:8]

    def dec_case(sid, title, desc, mutate, note, base_rev=base_sha):
        reset_git(design)
        write_docs(design, proto.load_docs(design))  # 确保干净
        # 在工作区改（不提交，git show BASE:... 仍读 BASE 提交）
        cur = proto.load_docs(design)
        mutate(cur)
        write_docs(design, cur)
        rel = "sandbox/design-out"
        cmd = run_cmd(["python", "proto.py", "check", rel, "--base", base_rev])
        add_scen(gc, sid, title, desc, [cmd], note=note)
        reset_git(design)

    dec_case("C1", "新增 DEC 与改「用户决策」块：放行", "在 model_decisions 末尾新增 DEC-6（接在 DEC-5 后，连号不变），并修改 user_decisions 里 DEC-1 的依据文字。",
             lambda d: (d["dec"]["model_decisions"].append({"id": "DEC-6", "step": "第 6 步", "decision": "补测 8 位口令在页面端的提示", "alternatives": "不补", "rationale": "第 6 步核对时发现页面提示未验", "source": "从测试项推的"}),
                        find_item(d, "dec", "user_decisions", "DEC-1").update({"rationale": "用户 2026-12-30 在评审中再次确认本期范围只交付登录"})),
             note="只增不改只管 model_decisions 的旧条：新增编号放行；user_decisions 块完全不查文本变化（票 07 Q5 两块都保留，Q4 只增不改指模型决策块）。")

    dec_case("C2", "改旧模型决策内容：报 DEC-MOD（被改）", "把旧 DEC-3 的 rationale（依据）改成别的说法。",
             lambda d: find_item(d, "dec", "model_decisions", "DEC-3").update({"rationale": "图省事随便列三个值"}),
             note="比的是 git show BASE:./Decision Basis.json 里那五条旧 DEC 的五栏（step/decision/alternatives/rationale/source），不是工作区对 HEAD——所以中间有送审提交也不会失明。")

    dec_case("C3", "只给旧条加首尾空格：不算改", "给旧 DEC-2 的 decision 文本首尾各加两个空格。",
             lambda d: find_item(d, "dec", "model_decisions", "DEC-2").update({"decision": "  " + find_item(d, "dec", "model_decisions", "DEC-2")["decision"] + "  "}),
             note="票 07 已定：栏内去首尾空白后逐字比，其余逐字。避免缩进/换行格式调整被误报。")

    dec_case("C4", "删旧条：删尾条只报 DEC-DEL，删中间条同时断连号", "两次运行：①删最后一条 DEC-5；②删中间一条 DEC-3。",
             lambda d: None,
             note="这组对照说明为什么「1 起连号」代替不了 git 基线：删尾条后剩下的编号仍然从 1 连到 4，DEC-GAP 根本不报，只有 git 比对能抓出「被删」。")

    # C4 用多命令重跑，上面 dec_case 跑了一条空改——替换掉
    gc["scenarios"] = [s for s in gc["scenarios"] if s["id"] != "C4"]

    def dec_variant(sub_id, mutate):
        reset_git(design)
        cur = proto.load_docs(design)
        mutate(cur)
        write_docs(design, cur)
        return run_cmd(["python", "proto.py", "check", "sandbox/design-out", "--base", base_sha])

    c4_del_tail = dec_variant("tail", lambda d: d["dec"].__setitem__("model_decisions", [x for x in d["dec"]["model_decisions"] if x["id"] != "DEC-5"]))
    c4_del_mid = dec_variant("mid", lambda d: d["dec"].__setitem__("model_decisions", [x for x in d["dec"]["model_decisions"] if x["id"] != "DEC-3"]))
    reset_git(design)
    add_scen(gc, "C4", "删旧条：删尾条只报 DEC-DEL，删中间条同时断连号", "两次运行：①删最后一条 DEC-5；②删中间一条 DEC-3。",
             [c4_del_tail, c4_del_mid],
             note="删 DEC-5 后编号 1..4 仍然连号，DEC-GAP 不报，只有 --base 比对报出 DEC-DEL。说明「只增不改」必须由 git 基线查，不能靠连号顺带查。")

    dec_case("C5", "BASE 里没有该文件（首次产出）：跳过旧条比对并打印说明", "用起点空提交 START（里面只有 README，没有六个 JSON）作为 --base 跑 check。",
             lambda d: None,
             note="票 07 已定：BASE 中无该文件或不在 git 仓库 → 无基线，跳过 DEC 旧条比对并打印说明，结构检查照常。",
             base_rev=start_sha)

    reset_git(design)
    bad_base = run_cmd(["python", "proto.py", "check", "sandbox/design-out", "--base", "deadbeef1234"])
    add_scen(gc, "C6", "--base 传了不存在的提交：参数错退 2", "故意给 --base 一个解析不到的提交号。",
             [bad_base],
             note="对应票 07 退出码 2（输入或参数错），不会把「基线不存在」误当成「无历史可跳过」而漏查 DEC。")

    # ---------------- E 组：审查包（git 版本链，全量也用 git） ----------------
    ge = group("E", "四、审查包：按 git 版本链取，全量也用 git",
               "机制按票 07 Q6 与 2026-12-30 用户补充（全量也用 git）：主控记 BASE，每轮送审前本地提交送审版本，审查包用 BASE..HEAD / FIX_BASE..HEAD。全量审查也给 git 区间（起始..HEAD），条目范围取 HEAD 全部条目。所有内容用 git show 从提交读，不读工作区。波及半径里的「反向引用、同组存量、源码/依据变化触发」归票 03/10，本原型只实现一层向下直接引用 + 对应表行变化演示。")

    p1_path = Path("sample-output/packet-round1.md")
    e1_cmd = run_cmd(["python", "proto.py", "packet", "--repo", "sandbox/design-out", "--base", base_sha,
                      "--head", rev1_sha, "--mode", "full", "--criteria", criteria_rel,
                      "--out", "sample-output/packet-round1.md"])
    p1_text = (BASE_DIR / p1_path).read_text(encoding="utf-8")
    add_scen(ge, "E1", "首轮全量审查包：全量也给 git 区间（BASE..REV-1）",
             "区间 BASE..REV-1（BASE 与 REV-1 都是真实提交），--mode full 表示条目范围取 HEAD 全部条目。",
             [e1_cmd],
             note="区间里的 git log / diff --stat / git diff -U10 只统计六份 .json。B1 基线的规则里 range 覆盖是 JSON 字段，diff 直接落在行级 JSON 文本上。",
             extra={"full_file": "sample-output/packet-round1.md",
                    "sections_1_3": p1_text.split("## 4. 范围内条目全文")[0]})

    # REV-2：改 3 处（TC-2 expected、TCOV-3 description、coverage_map TCOV-2 加 TC-1）+ 新 DEC-6
    reset_git(design)
    r2_docs = proto.load_docs(design)
    find_item(r2_docs, "case", "cases", "TC-2")["expected"] = "原会话令牌失效，账号状态立即变为未登录"
    find_item(r2_docs, "case", "coverage_items", "TCOV-3")["description"] = "未登录输入错误口令（含空口令）保持未登录并提示口令错误"
    find_map(r2_docs, "TCOV-2")["tc_refs"] = ["TC-2", "TC-1"]
    r2_docs["dec"]["model_decisions"].append({"id": "DEC-6", "step": "第 6 步", "decision": "TCOV-2 的对应表同时挂上 TC-1 供交叉核对",
                                              "alternatives": "只挂 TC-2", "rationale": "TC-1 输入变化也会影响会话状态判断", "source": "从测试项推的"})
    write_docs(design, r2_docs)
    rev2_sha = commit_all(design, "第 6 步：回改后送审版本 REV-2")

    p2_path = Path("sample-output/packet-round2.md")
    e2_cmd = run_cmd(["python", "proto.py", "packet", "--repo", "sandbox/design-out", "--base", rev1_sha,
                      "--head", rev2_sha, "--mode", "incremental", "--criteria", criteria_rel,
                      "--out", "sample-output/packet-round2.md"])
    p2_text = (BASE_DIR / p2_path).read_text(encoding="utf-8")
    add_scen(ge, "E2", "复检增量审查包：FIX_BASE..HEAD（REV-1..REV-2）",
             "复检基线 FIX_BASE 取上一轮审查看到的 HEAD（REV-1）。本轮改 3 处：TC-2 预期、TCOV-3 描述、对应表 TCOV-2 行多挂 TC-1，另新增 DEC-6。",
             [e2_cmd],
             note="注意「直接引用旧条目」与「对应表行变化连带」两段（原型演示的补法候选）：改 TC-2 预期会自动带上它引用的编号；对应表行变化在纯条目 diff 里不算条目改动，原型演示把对应行涉及的 TCOV 与 TC 一并拉进来。正式波及规则归票 10。",
             extra={"full_file": "sample-output/packet-round2.md",
                    "sections_1_3": p2_text.split("## 4. 范围内条目全文")[0]})

    pf_path = Path("sample-output/packet-full.md")
    ef_cmd = run_cmd(["python", "proto.py", "packet", "--repo", "sandbox/design-out", "--base", start_sha,
                      "--head", rev2_sha, "--mode", "full", "--criteria", criteria_rel,
                      "--out", "sample-output/packet-full.md"])
    add_scen(ge, "E3", "全量重审：起始提交..HEAD（START..REV-2）+ HEAD 全部条目",
             "用户定「全量也一样用 GIT」：需要全量重审时，区间取起始提交 START 到当前 HEAD（git log / diff 仍给），条目范围取 HEAD 全部条目。",
             [ef_cmd],
             note="完整包见 sample-output/packet-full.md。即使工作区后续被改脏，下面 E5 验证包内容不随工作区变化。",
             extra={"full_file": "sample-output/packet-full.md"})

    e4_cmd = run_cmd(["python", "proto.py", "packet", "--repo", "sandbox/design-out", "--base", rev2_sha,
                      "--head", rev2_sha, "--mode", "incremental", "--criteria", criteria_rel])
    add_scen(ge, "E4", "区间内无变更：判空变更、不派子代理",
             "把 FIX_BASE 和 HEAD 给成同一个提交（例如已审版本之后没有新提交）。",
             [e4_cmd],
             note="原型给空变更约定的退出码是 10（0 已生成 / 10 空变更不派单 / 2 输入错），正式契约里的退出码与触发阈值归票 03 子问题 4 定。")

    tmp_packet = Path("sandbox/packet-dirty-test.md")
    check_script = Path("sandbox/check_packet_clean.py")
    (BASE_DIR / check_script).write_text(
        "import sys\nfrom pathlib import Path\n"
        "t = Path(sys.argv[1]).read_text(encoding='utf-8')\n"
        "mark = 'WORKTREE_DIRTY_MARK_不应进包'\n"
        "hit = mark in t\n"
        "print('包内是否含工作区脏标记', repr(mark), '：', hit)\n"
        "sys.exit(1 if hit else 0)\n", encoding="utf-8")

    reset_git(design)
    dirty = proto.load_docs(design)
    find_item(dirty, "case", "cases", "TC-1")["expected"] = "WORKTREE_DIRTY_MARK_不应进包"
    write_docs(design, dirty)
    dirty_gen = run_cmd(["python", "proto.py", "packet", "--repo", "sandbox/design-out", "--base", rev1_sha,
                         "--head", rev2_sha, "--mode", "incremental", "--criteria", criteria_rel, "--out", str(tmp_packet)])
    v = run_cmd(["python", str(check_script), str(tmp_packet)])
    reset_git(design)
    add_scen(ge, "E5", "工作区有未提交改动：审查包仍只反映送审提交（实测验证）",
             "在沙盒工作区把 TC-1 的预期改成标记串但不提交，生成包，再跑一个检查脚本看包里有没有这个标记（含标记则退 1）。",
             [
                 {"cmd": "# 操作步骤：在工作区把 TC-1.expected 改为 'WORKTREE_DIRTY_MARK_不应进包' 并保存（不 git commit）", "exit": 0, "out": "工作区已改脏，HEAD 仍停在 REV-2"},
                 dirty_gen, v,
             ],
             note="第三条检查脚本退出码 0、输出 False，表示包里不含工作区脏标记。原因：条目全文用 git show HEAD:文件 取，git log/diff 只比提交，所以脏工作区混不进送审内容。")

    # ---------------- F 组：skill-upper 改读 JSON 与落成对账 ----------------
    gf = group("F", "五、落成对账：skill-upper 改读 JSON 后怎么对",
               "skill-upper 已纳入本次需求（map Notes 前提 5）。原型演示两件事：①模型怎么从 JSON 拿信息（不再按六份 .md 读全文）；②脚本对账改读 JSON（原型 landing_reconcile 对应改读 JSON 的 check_landing.py + numbering.py reconcile）。")

    # 目录派生已在 A2；F 组构造成品目录
    art_ok = SANDBOX / "artifacts-ok"
    art_ok.mkdir(parents=True)
    case_ids = [c["id"] for c in docs["case"]["cases"]]
    tp_ids = [p["id"] for p in docs["proc"]["procedures"]]
    data_ids = [d["id"] for d in docs["data"]["data_items"]]
    env_ids = [e["id"] for e in docs["env"]["environment_items"]]
    tm_ids = [m["id"] for m in docs["model"]["models"]]
    cov_ok_ids = ["TCOV-1", "TCOV-2", "TCOV-3", "TCOV-5", "TCOV-6"]

    (art_ok / "test_login.py").write_text(
        "# 原型模拟成品测试文件：每条测试上方写一行 design_id 声明落点\n"
        + "\n".join("# design_id: %s\ndef test_%s(): pass\n" % (c["id"], c["english_name"]) for c in docs["case"]["cases"]),
        encoding="utf-8")

    names_lines, _ = proto.derive_case_names(docs)
    eval_lines = ["design_ids: " + ", ".join(tm_ids + cov_ok_ids)]
    for tp in tp_ids:
        eval_lines.append("design_ids: %s" % tp)
        for nm in names_lines[tp]:
            eval_lines.append("  - name: %s" % nm)
    eval_lines.append("data_bindings:")
    for d in data_ids:
        eval_lines.append("  - design_id: %s" % d)
    eval_lines.append("env_bindings:")
    for e in env_ids:
        eval_lines.append("  - design_id: %s" % e)
    (art_ok / "eval.yaml").write_text("\n".join(eval_lines) + "\n", encoding="utf-8")

    spec_text = (
        "# Implementation Specification.md（原型模拟第七份落地方案）\n\n"
        "| 编号类别 | 识别号与位置的对应 |\n|---|---|\n"
        "| 模型 | " + " ".join(tm_ids) + " |\n"
        "| 用例 | " + "、".join(case_ids) + " |\n"
        "| 规程 | " + "、".join(tp_ids) + " |\n"
        "| 数据 | " + "、".join(data_ids) + " |\n"
        "| 环境 | " + "、".join(env_ids) + " |\n\n"
        "覆盖项落点：" + "、".join(cov_ok_ids) + "。决策依据引用 DEC-1、DEC-2、DEC-3。\n"
    )
    (art_ok / "Implementation Specification.md").write_text(spec_text, encoding="utf-8")

    # A2 放 names 输出（放到 group A 里）
    ga_scen = add_scen(ga, "A2", "「用例目录名」等派生值：脚本算，不存 JSON",
                       "现行「各批落到哪」里的「用例目录名」由 numbering.py 按模板 tp{两位}-{位次}-TC-{用例号}-{英文名} 派生。原型用 JSON 里的 ordered_tc_refs 顺序与 english_name 直接派生，输出如下。",
                       [run_cmd(["python", "proto.py", "names", "sandbox/base-json"])],
                       note="批次与「落到哪」是模型定的，存 batches（batches 里只有 batch / tp_ref / target / note，不重复存执行器——执行器从 TP 条目取，用例目录名由上面派生）。")

    f2_cmd = run_cmd(["python", "proto.py", "reconcile", "sandbox/base-json", "--artifacts", "sandbox/artifacts-ok",
                      "--spec", "sandbox/artifacts-ok/Implementation Specification.md"])
    add_scen(gf, "F1", "落成对账通过：编号按 JSON 源定义核对，不可行 TCOV 豁免",
             "对账脚本直接读六个 JSON 源拿「已定义编号全集」和「不可行 TCOV 集合」（来自 coverage_map 的 status=infeasible），只从成品的落点声明行（design_id / design_ids）核对每个编号有没有落点，再核对第七份落地方案里引用的编号都存在。默认即 --mode declared。",
             [f2_cmd],
             note="对比现行 skill-upper 的 check_landing.py：它调 numbering.py reconcile 去解析 Test Case Specification.md 的 Markdown 对应表认「不可行」，并在成品全文用正则找编号。改读 JSON 后不可行直接取 status 字段；落点按声明行认（声明位具体是成品里的标记还是落地方案的对应表，归票 05 定）。脚本主动排除六份 JSON 源，防它们里的编号把核对喂饱。")

    # F2 删 TC-3 的落点声明，目录名里仍含 TC-3：两模式对照
    art_miss = SANDBOX / "artifacts-missing"
    shutil.copytree(art_ok, art_miss)
    (art_miss / "test_login.py").write_text(
        (art_miss / "test_login.py").read_text(encoding="utf-8").replace("# design_id: TC-3\n", ""), encoding="utf-8")
    f3_grep = run_cmd(["python", "proto.py", "reconcile", "sandbox/base-json", "--artifacts", "sandbox/artifacts-missing",
                       "--spec", "sandbox/artifacts-missing/Implementation Specification.md", "--mode", "grep"])
    f3_decl = run_cmd(["python", "proto.py", "reconcile", "sandbox/base-json", "--artifacts", "sandbox/artifacts-missing",
                       "--spec", "sandbox/artifacts-missing/Implementation Specification.md"])
    add_scen(gf, "F2", "漏落成 1 条（删掉 TC-3 的落点声明）：全文 grep 假通过 vs 声明位核对抓出",
             "把成品测试文件里 TC-3 的落点声明行删掉，其余不动。注意：eval.yaml 里派生的用例目录名 tp01-03-TC-3-... 还留着 TC-3 字样。同一目录分别用 grep 模式和 declared 模式跑。",
             [f3_grep, f3_decl],
             note="实测结果：grep 模式退出码是 0（判通过）——因为目录名里嵌了 TC-3，全文正则照样命中！declared 模式只认 design_id 声明行，退出码 1 报出 TC-3 未落成。这也是现行 numbering.py reconcile 全文正则方式的一个盲区（目录名内嵌编号会替漏掉的函数充数）。")

    # F3 落地方案引了不存在的 ENV-99
    art_anchor = SANDBOX / "artifacts-bad-anchor"
    shutil.copytree(art_ok, art_anchor)
    spec_bad = art_anchor / "Implementation Specification.md"
    spec_bad.write_text(spec_bad.read_text(encoding="utf-8") + "\n补记：额外环境见 ENV-99。\n", encoding="utf-8")
    f4_cmd = run_cmd(["python", "proto.py", "reconcile", "sandbox/base-json", "--artifacts", "sandbox/artifacts-bad-anchor",
                      "--spec", "sandbox/artifacts-bad-anchor/Implementation Specification.md"])
    add_scen(gf, "F3", "落地方案引用了六份里没有的 ENV-99：报 LAND-ANCHOR",
             "往第七份落地方案里加一行「额外环境见 ENV-99」，其余不动。",
             [f4_cmd],
             note="引锚核对仍读 Implementation Specification.md（它是 .md，由 skill-upper 写）；只有「六份测评方案」改读 JSON。")

    # F4 成品出现未定义编号
    art_back = SANDBOX / "artifacts-bad-back"
    shutil.copytree(art_ok, art_back)
    (art_back / "extra.yaml").write_text("design_id: DATA-99\n", encoding="utf-8")
    f5_cmd = run_cmd(["python", "proto.py", "reconcile", "sandbox/base-json", "--artifacts", "sandbox/artifacts-bad-back",
                      "--spec", "sandbox/artifacts-bad-back/Implementation Specification.md"])
    add_scen(gf, "F4", "落点声明里写了未定义编号 DATA-99：报 LAND-BACKWARD",
             "在成品目录多放一个 extra.yaml，里面写一行声明 design_id: DATA-99（DATA-99 在六个 JSON 源里没有定义）。",
             [f5_cmd],
             note="反向核对防止落成阶段自己发明编号或写错号。")

    # ---------------- D 组（放最后展示）：对照组——现行脚本直接面对纯 JSON 目录 ----------------
    gd = group("D", "附：对照组——如果不改现行脚本，直接拿六个 JSON 给它会发生什么（真实运行现行脚本）",
               "这一组跑的是仓库里现有的 plugin/skills/.../check_docs.py 和 numbering.py（原型没有改它们，它们只读 .md）。用来验证「哪些下游不改就一定会卡」。对照目录 sandbox/legacy-target 里放了六个 .json 和现行 numbering.json。")

    legacy_dir = SANDBOX / "legacy-target"
    write_docs(legacy_dir, copy.deepcopy(docs))
    shutil.copy(REPO_ROOT / "plugin/skills/test-case-design/numbering.json", legacy_dir / "numbering.json")
    cd_script = str(REPO_ROOT / "plugin/skills/test-case-design/scripts/check_docs.py")
    nb_script = str(REPO_ROOT / "plugin/skills/numbering-manager/scripts/numbering.py")
    nb_cfg = str(REPO_ROOT / "plugin/skills/test-case-design/numbering.json")

    d1 = run_cmd([sys.executable, cd_script, str(legacy_dir)])
    add_scen(gd, "D1", "现行 check_docs.py 对纯 JSON 目录",
             "跑现行 plugin/skills/test-case-design/scripts/check_docs.py <只含六个 JSON 的目录>。",
             [d1],
             note="现行脚本按 cd.DOCS 找六个固定 .md 文件名，报六份全缺。改法：让它直接读六个 .json（票 02 子问题 5），或写 JSON 结构检查替代 Markdown 表头解析。")

    d2 = run_cmd([sys.executable, nb_script, "check", str(legacy_dir), "--config", nb_cfg])
    d3 = run_cmd([sys.executable, nb_script, "issue", str(legacy_dir), "TC-", "--config", nb_cfg])
    add_scen(gd, "D2", "现行 numbering.py check 与 issue 对纯 JSON 目录",
             "先跑 check，再跑 issue TC-（模拟发一个新用例号）。",
             [d2, d3],
             note="重点看第二条的真实结果：issue TC- 退出码是 0，发出的号是 TC-1——而盘上 JSON 里明明已经定义了 TC-1 到 TC-5！现行 numbering.py 只读六份 .md，读不到就把最大号当 0，于是从 1 重新发号。结论：JSON 源下绝不能直接调现行发号命令，发号必须改读 JSON（原型 issue 已演示）。")

    d4 = run_cmd([sys.executable, nb_script, "reconcile", str(legacy_dir), str(legacy_dir / "README-placeholder.txt"), "--config", nb_cfg])
    # 给一个成品占位文件让 reconcile 过前置目录判断
    (legacy_dir / "artifact.txt").write_text("TC-1 TM-1\n", encoding="utf-8")
    d4 = run_cmd([sys.executable, nb_script, "reconcile", str(legacy_dir), str(legacy_dir / "artifact.txt"), "--config", nb_cfg])
    add_scen(gd, "D3", "现行 numbering.py reconcile（skill-upper 间接调用的对账）",
             "跑 reconcile <六份 JSON 所在目录> <成品文件>。",
             [d4],
             note="reconcile 也走六份 .md 定义处 + Markdown 对应表解析。skill-upper 纳入本次需求后，这条链改为直接读 JSON（如本原型 F 组的 landing_reconcile）。")

    records = {
        "base_files": sorted(p.name for p in base_dir.iterdir()),
        "sample_json": {k: (OUT / fn).read_text(encoding="utf-8") for k, fn in proto.FILES.items()},
        "groups": groups,
        "summary": {
            "scenario_count": sum(len(g["scenarios"]) for g in groups),
            "command_count": sum(len(s["commands"]) for g in groups for s in g["scenarios"]),
        },
    }
    (BASE_DIR / "records.json").write_text(json.dumps(records, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print("已跑场景 %d 个、命令 %d 条，结果写入 records.json" % (records["summary"]["scenario_count"], records["summary"]["command_count"]))
    # 打印每条命令退出码速览便于核对
    for g in groups:
        for s in g["scenarios"]:
            codes = [c["exit"] for c in s["commands"]]
            print("%s %-40s exits=%s" % (s["id"], s["title"][:38], codes))


if __name__ == "__main__":
    main()
