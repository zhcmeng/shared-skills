# -*- coding: utf-8 -*-
"""把实跑结果重新组织成按步骤阅读的静态原型页（prototype.html + prototype.md）。

每步：做什么 → 谁动手 → 产物 → 产物内容 → 运行输出 → 下一步。
"""
from __future__ import annotations

import html
import json
import subprocess
from pathlib import Path

BASE = Path(__file__).resolve().parent
SB = BASE / "sandbox"
SPEC = SB / "design-out"
INIT = SB / "_initial-spec"
PROJ = SB / "proj"

SPEC_FILES = {
    "model": "Test Model Specification.json",
    "case": "Test Case Specification.json",
    "proc": "Test Procedure Specification.json",
    "data": "Test Data Requirements.json",
    "env": "Test Environment Requirements.json",
    "dec": "Decision Basis.json",
}


def jload(p) -> object:
    return json.loads(Path(p).read_text(encoding="utf-8"))


def jtext(obj) -> str:
    return json.dumps(obj, ensure_ascii=False, indent=2)


rec = {r["id"]: r for r in jload(BASE / "records.json")}
init_spec = {k: jload(INIT / v) for k, v in SPEC_FILES.items()}
final_spec = {k: jload(SPEC / v) for k, v in SPEC_FILES.items()}
scope_base = jload(SPEC / "scope-baseline.json")


def by_id(items, ident):
    return [x for x in items if x["id"] == ident][0]


tcov5 = by_id(final_spec["case"]["coverage_items"], "TCOV-5")
tc2_init = by_id(init_spec["case"]["test_cases"], "TC-2")
tc2_final = by_id(final_spec["case"]["test_cases"], "TC-2")
tc5 = by_id(final_spec["case"]["test_cases"], "TC-5")
tc6 = by_id(final_spec["case"]["test_cases"], "TC-6")
tc7 = by_id(final_spec["case"]["test_cases"], "TC-7")
tc8 = by_id(final_spec["case"]["test_cases"], "TC-8")
tp3 = by_id(final_spec["proc"]["procedures"], "TP-3")
dec4 = by_id(final_spec["dec"]["model_decisions"], "DEC-4")
dec5 = by_id(final_spec["dec"]["model_decisions"], "DEC-5")
util_excl = [e for e in final_spec["model"]["strategy_summary"]["scope_exclusions"] if e["path"] == "src/util_log.py"][0]
map_t3 = [r for r in final_spec["case"]["coverage_map"] if r["tcov"] == "TCOV-3"][0]
map_t5 = [r for r in final_spec["case"]["coverage_map"] if r["tcov"] == "TCOV-5"][0]
final_case_md = (SPEC / "Test Case Specification.md").read_text(encoding="utf-8")
git_log = subprocess.run(["git", "-C", str(PROJ), "log", "--oneline", "--stat", "-4"],
                         capture_output=True, text=True, encoding="utf-8").stdout.strip()
spec_git_log = subprocess.run(["git", "-C", str(SPEC), "log", "--oneline"],
                              capture_output=True, text=True, encoding="utf-8").stdout.strip()

SIM_RETURN = (
    "判据：1. 执行过程层用例的附带动作\n"
    "位置：TC-2 expected 第 2 条\n"
    "问题与依据：criteria_layer 为「要读执行过程」，预期里「终端打印 merge failed 提示」不是合并拒绝所必需的结果，被测不打印也能完成拒绝\n"
    "改法要点：删除该附带判据，或在 DEC 写明保留理由（本处建议直接删除）\n\n"
    "判据：6. 两类语义一致性\n"
    "位置：TC-4 与 TCOV-4\n"
    "问题与依据：TC-4 只写 validate_keys 返回值是 False，未指明 key 名称，疑似判不到 TCOV-4 缺 key 拒绝的要害\n"
    "改法要点：核对 TCOV-4 描述并在预期里点明 key 与返回值\n\n"
    "判据：6. 两类语义一致性\n"
    "位置：TCOV-5 与 TC-5\n"
    "问题与依据：TCOV-5 关联 src/report.py 汇总逻辑，当前只有非空行用例 TC-5，同文件空行输出 (empty) 分支无任何用例覆盖\n"
    "改法要点：为 TCOV-5 补一条空行输入用例并更新对应表"
)


def read_tf(name: str) -> str:
    return (PROJ / "tests" / name).read_text(encoding="utf-8")


def P(s):
    return ("p", s)


def H(s):
    return ("h", s)


def PRE(s):
    return ("pre", s)


def UL(items):
    return ("ul", items)


def TABLE(headers, rows):
    return ("table", headers, rows)


def SIM(s):
    return ("sim", s)


def NOTE(s):
    return ("note", s)


def build_steps() -> list[dict]:
    S: list[dict] = []
    n = 0

    def add(short, title, who, products, blocks):
        nonlocal n
        n += 1
        S.append({"num": n, "short": short, "title": title, "who": who, "products": products, "blocks": blocks})

    modes = scope_base["source_files_by_mode"]
    add("怎么读", "怎么读这份原型", "—", [],
        [
            P("这份原型按流程顺序排成连续步骤，从上往下读：每步先写「做什么」，再写「产物」，紧接着是这个产物在沙盒里的真实内容、"
              "这一步命令的真实输出与退出码，末尾给出下一步。"),
            UL([
                "全部数字、退出码、命令输出、文件内容由 .scratch/test-design-redesign/prototype/proto.py 与 build_demo.py 在沙盒里真实运行产生；"
                "只有两处子代理返回文本是模拟的（第 13 步的 3 个 4 行块、第 15 步的「判据核对通过」），页面标黄。",
                "方案产出目录 sandbox/design-out 是独立 git 仓库：第 0 步打一个空提交作为进入第 6 步前的 HEAD（BASE）；"
                "第 6 步每轮送审前本地提交送审版本（rev-1、rev-2）；审查包按 BASE..HEAD / FIX_BASE..HEAD 的提交列表、diff --stat、diff -U10 生成；"
                "DEC 只增不改用 check --base BASE 拿 git 里的旧文件比。",
                "每一步底部的「下一步」是页内锚点链接，也可用开头的目录跳转。",
            ]),
            H("已定前提（本轮对话 + 票 07 的结论）"),
            UL([
                "目的地：测评方案载体格式 + 第 6 步独立复查 + 测试范围对账 + 落成对账，一起重设计，决策定完再交接 coding-workflow。",
                "移除「用户直接改文档」规则：Decision Basis 的「用户决策块可直接改」删掉，方案全部由模型驱动修改；"
                "JSON 里的 user_decisions 是「模型按用户输入记录」；用户决策、模型决策两块都保留。",
                "机械判定分界线：不依赖读懂语义、能用固定规则对同一份文档每次得出同一结论的检查归脚本；收不进规则的留语义判据（票 07 Q1）。",
                "完成准则固定 100%，覆盖率整块归脚本：按技术算 T（扣不可行项）、N，判 N == T；C 只作显示；判据 7 与子代理的覆盖率结果段协议删掉（票 07 Q2/Q3）。",
                "一个入口：check 默认跑结构/编号 + 范围对账 + 覆盖率 + DEC 只增不改 + 不可行项结构，退出码 0 通过 / 1 有不符合项 / 2 输入或参数错；--rules 一并列出全部规则；不可行项理由是否成立留语义判据（票 07 Q7/Q8）。",
                "第 6 步版本链照 superpowers:subagent-driven-development 放 test-case-design 自身：主控记 BASE；每轮送审前把当前六份做本地提交（送审版本）；"
                "审查包用 BASE..HEAD（初次）与 FIX_BASE..HEAD（复检，FIX_BASE = 上一轮审查看到的 HEAD），全量用起始..HEAD；"
                "DEC 模型决策旧条只增不改（1 起连号保留），由 check --base BASE 拿 git show BASE:./Decision Basis.json 的旧条与当前比（票 07 Q4/Q5/Q6）。",
                "coding-workflow 配套改（已定未落盘）：SKILL.md:98 只规定每个阶段结束时做一次本地提交，删「阶段内不提交」；:147 阶段完成引用块记提交区间（起点..最后一笔）。",
            ]),
            H("目录（按顺序读）"),
            P("见页首目录；每一步都有编号锚点。"),
        ])

    # 1
    add("第 0 步：开工输入与范围基线", "流程第 0 步：开工输入 + 范围基线", "模型 + 脚本 scope_init",
        ["scope-baseline.json（常驻，脚本写一次、之后只读）", "方案目录的初始空提交（第 6 步记作 BASE）"],
        [
            H("做什么"),
            P("第 0 步仍向用户要两样：测试依据（requirements.md）与风险信息；产出目录没给就问。"
              "脚本动作有两处：一是把「被测范围全集」枚举出来写进 scope-baseline.json——后面范围对账的锚点；"
              "源码侧有三种候选口径，脚本把三种口径的清单都写进文件，主线选用 dir-all（完全不依赖 git）：源码目录全部 .py（不含 __init__.py）"
              "与测试目录全部 test_*.py（目录 glob，三口径共用）。二是方案目录 design-out 是独立 git 仓库，开工先打一个空提交，作为进入第 6 步前的 HEAD"
              "（第 9 步记作 BASE，供第 6 步的版本链与 DEC 旧条比对用）。"),
            H("产物内容：scope-baseline.json（真实文件全文）"),
            PRE(jtext(scope_base)),
            H("源码全集三口径对照（Q2 待拍板，都是本原型真实枚举结果）"),
            TABLE(["口径", "规则", "实跑结果", "依赖 git"], [
                ["dir-all（原型主线）", "src 目录全部 .py（不含 __init__.py）", "5 个：" + "、".join(modes["dir-all"]), "不依赖"],
                ["git-range", "git diff <起点>..HEAD --name-only -- src", "4 个：" + "、".join(modes["git-range"]),
                 "只读本地 git 历史，不需要任何提交"],
                ["basis", "测试依据点名的文件", "%d 个：%s" % (len(modes["basis"]), "、".join(modes["basis"])),
                 "不依赖；本原型里 src/report.py 不会被发现（重现漏测）"],
            ]),
            NOTE("推荐 dir-all + 测试目录全集：完全去 git、不会漏，本需求没改的老文件（legacy_helper.py）也要写非空排除理由，"
                 "理由成为可审清单（第 9 步会看到空理由被硬拦）。若被测源码目录很大、老文件极多，可选 git-range 只读区间 diff。"
                 "测试文件全集 = " + str(len(scope_base["test_files"])) + " 个：" + "、".join(scope_base["test_files"]) + "。"),
            H("沙盒 proj 的 git 历史（只给 git-range 口径提供对照数据）"),
            P("下面 4 个提交里夹带了 README、.scratch 计划、docs 说明文件；git-range 用 -- src 路径过滤，只看源码目录。"
              "选 dir-all 的话这一段都不需要。"),
            PRE(git_log),
        ])

    # 2
    add("第 1 步：技术选型", "流程第 1 步：技术选型（四个决定）", "模型",
        ["Test Model Specification.json → strategy_summary（常驻）"],
        [
            H("做什么"),
            P("按依据从七门技术里选技术与档位、定怎么组合、建什么模型、定风险等级，每个决定写清依据，全部落进 strategy_summary。"
              "完成准则固定 100%（票 07 Q2 已删「项目测试计划可低于 100%」分支），不再作为可配字段写进策略摘要；"
              "脚本按常量 100% 判 N == T，范围排除口径也在这里供范围对账读。"),
            H("产物内容：Test Model Specification.json → strategy_summary（初始版全文）"),
            PRE(jtext(init_spec["model"]["strategy_summary"])),
            UL([
                "techniques：决定覆盖率按哪门技术算（脚本 check 里算 T、N 用）。",
                "risk_level、basis_docs：风险等级与测试依据清单。",
                "完成准则固定 100%：不是字段，脚本按常量判 N == T；有档位的三门照旧选档。",
                "scope_exclusions：范围排除清单（kind=source/test，必须带非空 reason 才算豁免）。"
                "本原型故意把 src/util_log.py 的 reason 留空：第 9 步 check 的范围对账会拦它。",
                "JSON 键名用英文 snake_case、值写中文；字段名固定后脚本按键取值，不受全半角与写法变体影响。",
            ]),
        ])

    # 3
    add("第 2 步：TD1 建测试模型", "流程第 2 步：TD1 建测试模型", "模型",
        ["Test Model Specification.json → models（TM）"],
        [
            H("做什么"),
            P("按选定技术建测试模型，每个模型一个编号（TM-n）与英文名，后续 TCOV 与 DEC 都用编号引用它。"),
            H("产物内容：models（初始版全文）"),
            PRE(jtext(init_spec["model"]["models"])),
            NOTE("模型内部怎么描述由技术决定（判定表、状态图、列表、文字），JSON 里用字段承载；编号体系不变。"),
        ])

    # 4
    add("第 3 步：TD2 定覆盖项", "流程第 3 步：TD2 定测试覆盖项（TCOV）", "模型",
        ["Test Case Specification.json → coverage_items（TCOV）"],
        [
            H("做什么"),
            P("从模型导出测试覆盖项。每个 TCOV 带 technique（算覆盖率时按它归组）、model_refs（追溯到模型）与 source_files"
              "（它对应的源码文件——范围对账的源码侧依据）。判不可行的项 infeasible=true 且在 infeasible_reason 里写明原因："
              "脚本查结构（原因非空、对应表写 infeasible 且无 TC 编号、T 剔除不可行项），理由成不成立留语义判据。"),
            H("产物内容：coverage_items（初始版全文）"),
            PRE(jtext(init_spec["case"]["coverage_items"])),
            NOTE("旧方案里覆盖项只有模型追溯、没有源码文件关联；新增 source_files 字段是范围对账能硬查「源码文件有没有建覆盖项」的前提。"
                 "本原型初始漏了 src/report.py（没有以它为 source_files 的 TCOV），第 9 步 check 会报出来；"
                 "TCOV-6 是预置的不可行项（原因已写，对应表 infeasible、无 TC），不计入覆盖率分母 T。"),
        ])

    # 5
    add("第 4 步：TD3 导出用例", "流程第 4 步：TD3 导出测试用例（TC + 对应表）", "模型",
        ["Test Case Specification.json → test_cases、coverage_map（TC）"],
        [
            H("做什么"),
            P("每条用例写目标、输入、预期结果、判据落在哪一层，并把它覆盖的 TCOV 与引用的数据/环境项写成引用字段；"
              "「覆盖项 ↔ 用例」对应表逐 TCOV 列出覆盖它的用例编号。"),
            H("产物内容：test_cases（初始版全文）"),
            PRE(jtext(init_spec["case"]["test_cases"])),
            H("产物内容：coverage_map（初始版全文）"),
            PRE(jtext(init_spec["case"]["coverage_map"])),
            UL([
                "expected 拆成数组：每条判据一条，判据层（criteria_layer）只允许「落在输出上」「要读执行过程」两个值，机械检查会查。",
                "引用只从规定字段解析（tcov_refs / data_refs / env_refs）：脚本只认字段，正文里写「参见 TC-99」不会被误算成必须连带审的引用旧条目。",
                "TC-2 初始 expected 里埋了一句附带判据「终端打印 merge failed 提示」（判据 1 的典型问题），第 13 步首轮复查会指出它。",
                "coverage_map 初始把 TCOV-3 留空：第 9 步第一次 check 算覆盖率 3/4=75%、第 10 步补范围后 4/5=80%，都报缺口 TCOV-3；第 11 步补 TC-7 后达标。",
            ]),
        ])

    # 6
    add("第 5 步：TD4 编规程 + 数据/环境", "流程第 5 步：TD4 编测试规程 + 测试数据 + 测试环境", "模型",
        ["Test Procedure Specification.json、Test Data Requirements.json、Test Environment Requirements.json"],
        [
            H("做什么"),
            P("TP 给用例排序（tc_refs 有序引用）、写每条规程执行/改动哪些测试文件（test_files，测试文件全集对账的方案侧依据）、"
              "批次与运行器；识别测试数据项（DATA）与测试环境项（ENV）。"),
            H("产物内容：procedures（初始版全文）"),
            PRE(jtext(init_spec["proc"]["procedures"])),
            H("产物内容：data_items 与 env_items（初始版全文）"),
            PRE(jtext({"data_items": init_spec["data"]["data_items"], "env_items": init_spec["env"]["env_items"]})),
            NOTE("初始 TP 的 test_files 只列了 4 个旧测试文件（test_merge_core、test_validate、test_util、test_legacy_helper），"
                 "漏了本需求新增的 tests/test_report.py 与 tests/test_merge_conflict.py——第 9 步 check 的范围对账会抓出这两条。"),
        ])

    # 7
    add("决策依据与渲染 Markdown 视图", "第 5 步后：决策依据的写法与 Markdown 渲染视图", "模型 + 脚本 render",
        ["Decision Basis.json（常驻）；六个同名 .md 渲染视图（常驻）"],
        [
            H("做什么"),
            P("决策依据分两块：user_decisions（模型按用户输入记录）；model_decisions（只增不改，推翻旧条目用新条目加 "
              "supersedes 字段订正，旧条目原文保留）。同时脚本 render 把六份 JSON 渲染成同名 .md 视图"
              "（文件头标注「脚本生成，勿手改」），供人阅读、也兼容按旧文件名的 Markdown 读方案的下游（skill-upper 按六个英文文件名读全文）。"),
            H("产物内容：Decision Basis.json（初始版全文）"),
            PRE(jtext(init_spec["dec"])),
            H("产物内容：渲染出的 Test Model Specification.md（真实文件开头）"),
            PRE("\n".join((SPEC / "Test Model Specification.md").read_text(encoding="utf-8").splitlines()[:22]) + "\n..."),
            UL([
                "DEC 1 起连号由 check 查；模型决策块只增不改由 check --base BASE 查：用 git show BASE:./Decision Basis.json 的模型决策旧条与当前比，"
                "旧编号缺报 DEC-DEL-001、旧条内容变报 DEC-MOD-001（栏内去首尾空白后逐字比）；新增编号与用户决策块改动放行；"
                "BASE 中无该文件或目录不在 git 仓库时跳过并打印说明。",
                "旧规则「用户决策块可直接改」和相应说明、测试断言一起删除；「用户决策」「模型决策」两块与「用户给的」来源保留。",
                "渲染视图若按旧模板表头与栏目输出，只读 Markdown 的下游可以不动（设计阶段定映射）。",
            ]),
        ])

    # 8
    add("第 6 步（一）：记 BASE + 合并 check", "流程第 6 步（一）：记 BASE + 合并机械检查 check", "主控（记 BASE）+ 脚本 check",
        ["check 报告（stdout）；退出码"],
        [
            H("做什么"),
            P("进入第 6 步先由主控记 BASE = git rev-parse HEAD（design-out 此时 HEAD 是第 0 步打的空提交，尚无六份方案）。"
              "随后跑 check：一个入口默认跑全部机械检查——结构/编号（编号唯一、DEC 1 起连号、引用闭合、对应表一一对应、不可行项结构与原因、判据层取值）、"
              "范围对账（读 scope-baseline.json）、覆盖率判定（按技术算 T、N，完成准则固定 100% 判 N == T，达标时写 coverage_check）、"
              "DEC 只增不改（--base BASE 拿 git 旧文件比）。退出码 0 通过 / 1 有不符合项 / 2 输入或参数错。"),
            H("第一次跑：不通过（退出码 1）"),
            PRE(rec["S1"]["cmd"] + "\n\n退出码：" + str(rec["S1"]["rc"]) + "\n" + rec["S1"]["out"]),
            NOTE("这一轮同时给出范围对账 4 处、覆盖率 3/4=75% 未达标（缺口 TCOV-3）；DEC 旧条比对因 BASE 是空提交（首次产出）跳过并打印说明。"
                 "退出码非 0 不能提交送审版本。"),
            H("--rules：一个入口列出全部规则"),
            PRE(rec["R1"]["cmd"] + "\n\n退出码：" + str(rec["R1"]["rc"]) + "\n" + rec["R1"]["out"]),
            NOTE("规则码与 check 输出是同一份常量；退出码 0/1/2 的约定写在规则清单末尾。"),
        ])

    # 9
    add("第 6 步（二）：补范围重跑 check", "流程第 6 步（二）：回第 3–5 步补范围，重跑 check", "模型（改 JSON）+ 脚本（check）",
        ["Test Case Specification.json、Test Procedure Specification.json、Test Model Specification.json、Decision Basis.json（更新）"],
        [
            H("做什么"),
            P("按 check 报出的 4 处范围缺口回第 3–5 步补覆盖项、补规程落点、写明非空排除理由；顺带用 DEC-4 订正 DEC-3（只增不改）。"),
            H("回改的条目（真实 JSON）"),
            PRE(jtext({
                "TCOV-5（新增，关联 src/report.py）": tcov5,
                "TC-5（新增）": tc5,
                "TC-6（新增，补冲突测试落点）": tc6,
                "TP-3（新增，test_files 补 2 个新测试文件）": tp3,
                "scope_exclusions 的 util_log 项（补齐理由）": util_excl,
                "DEC-4（新增，订正 DEC-3）": dec4,
            })),
            H("第二次跑：范围对账通过；覆盖率 4/5=80% 未达标（退出码 1）"),
            PRE(rec["S2"]["cmd"] + "\n\n退出码：" + str(rec["S2"]["rc"]) + "\n" + rec["S2"]["out"]),
            NOTE("TCOV-6 已判不可行并写了原因，不计入分母 T，所以 T=5（TCOV-1～TCOV-5）、N=4、覆盖率 80%，缺口 TCOV-3。"
                 "check 退 1，仍不能提交送审版本。"),
        ])

    # 10
    add("第 6 步（三）：补 TC-7 通过并写表", "流程第 6 步（三）：补 TC-7，check 通过并写覆盖率表", "模型 + 脚本 check",
        ["Test Case Specification.json → coverage_check（脚本写）"],
        [
            H("做什么"),
            P("覆盖率整块归脚本：从 coverage_items 按 technique 数分母 T（剔除 infeasible）、从 coverage_map 数 N（tc_refs 非空），"
              "完成准则固定 100%，判 N == T；C＝N÷T 只作显示。未达标不写表、退 1 报缺口 TCOV 编号；达标才把结果写进 coverage_check 并退 0。"),
            H("回第 4 步补 TC-7 并更新对应表"),
            PRE(jtext({"TC-7（新增）": tc7, "coverage_map 的 TCOV-3 行（修改后）": map_t3})),
            H("第三次跑：通过并写表（退出码 0）"),
            PRE(rec["C1"]["cmd"] + "\n\n退出码：" + str(rec["C1"]["rc"]) + "\n" + rec["C1"]["out"]),
            H("写入 JSON 的 coverage_check"),
            PRE(rec["C1"]["artifacts"][0]["content"]),
            H("同一份结果渲染到 Test Case Specification.md 的「覆盖率自检」表"),
            PRE(rec["C1"]["artifacts"][1]["content"]),
            NOTE("判据 7 与子代理的覆盖率结果段、格式检查、补派名额全删：子代理不再读覆盖项清单/对应表/策略摘要去重算覆盖率。"
                 "覆盖率数字只证明「方案自己的覆盖项都被用例覆盖」，管不到「该建覆盖项的没建」——那归 check 里的范围对账。"),
        ])

    # 11
    add("第 6 步（四）：提交 rev-1 + 首轮审查包", "流程第 6 步（四）：提交送审版本 rev-1，生成首轮审查包（BASE..REV-1）", "主控 + 脚本 packet",
        ["送审版本 rev-1（本地提交）；packet-round1.md（临时）"],
        [
            H("做什么"),
            P("照 superpowers:subagent-driven-development 的做法：每轮送审前把当前六份做一次本地提交（送审版本 rev-1）；"
              "主控再用脚本按 BASE..REV-1 生成自包含审查包 packet.md。BASE 里没有六份方案 ⇒ 首轮全量模式。"
              "包的开头按 SDD 式审查包放区间提交列表（git log）、diff --stat、diff -U10；后面放审查判据全文（临时内嵌）、变更条目全文、"
              "直接引用旧条目全文、相关对应表片段、已算覆盖率、策略摘要、模板取值要点。审查包只按已提交的版本区间生成，工作区有未提交改动会拒绝。"),
            H("提交送审版本 rev-1"),
            PRE(rec["C2"]["cmd"] + "\n\n" + rec["C2"]["out"]),
            H("生成首轮审查包（运行输出）"),
            PRE(rec["C3"]["cmd"] + "\n\n退出码：" + str(rec["C3"]["rc"]) + "\n" + rec["C3"]["out"]),
            H("产物内容：packet-round1.md（开头到第 1 个变更条目，diff 正文省略；全文见 sandbox/packet-round1.md）"),
            PRE(rec["C3"]["artifacts"][0]["content"]),
            NOTE("对比现行：不再给六份文档路径 + 行号区间 + 旧 diff.txt（近 2000 行）+ prefilter.txt（800 行）+ 模板路径；"
                 "子代理只拿这一个包路径 + 源码目录。包内条目全文与引用旧条目是原型形态（票 03/11 可继续定）；区间与提交统计按票 07 Q6 的 git 版本链生成。"),
        ])

    # 12
    add("第 6 步（五）：派子代理与分拣", "流程第 6 步（五）：派 1 个只读子代理、返回与核实分拣", "模型（派单与分拣）+ 子代理（返回）",
        ["子代理返回的 4 行块（对话内）、分拣表（对话内）"],
        [
            H("怎么做"),
            P("用 Agent 工具派 1 个 shared-skills:criteria-checker（只读，工具硬锁 Read/Grep/Glob，无 Bash，omitClaudeMd）。"
              "派单 prompt 极短：给 packet-round1.md 绝对路径 + 测试项源码目录 + 一句「按包内判据返回」。"),
            H("子代理返回（模拟文本，原型不真调模型）"),
            SIM("下面 3 个 4 行块是模拟的子代理返回文本；其余数字、退出码、文件内容都是真实跑出来的。"),
            PRE(SIM_RETURN),
            H("主流程逐条核实与分拣"),
            TABLE(["块", "判据", "说了什么", "核实结论", "处置"], [
                ["1", "判据 1 附带动作", "TC-2 预期含「终端打印 merge failed 提示」", "属实：criteria_layer 是要读执行过程，打印提示不是拒绝所必需",
                 "改：删除该判据，记 DEC-5（见第 14 步）"],
                ["2", "判据 6 语义一致性", "TC-4 未指明 key 名称，疑似判不到 TCOV-4", "误报：TC-4 的 input 已写 key='id'，expected 为 validate_keys 返回 False，与 TCOV-4 描述一致",
                 "不改文档、不记 DEC，只在汇报里写明未采纳理由"],
                ["3", "判据 6 语义一致性", "TCOV-5 缺空行 (empty) 分支用例", "属实：src/report.py 的 if not lines 分支无任何用例覆盖",
                 "改：补 TC-8 并更新对应表（触及覆盖关系 → 复检）"],
            ]),
            NOTE("「误报不改、不记 DEC、只在汇报里写一句理由」的规则保持现行做法。"),
        ])

    # 13
    add("第 6 步（六）：回改、rev-2 与复检包", "流程第 6 步（六）：回改、重跑 check、提交 rev-2、生成复检包（FIX_BASE..HEAD）", "模型（改 JSON）+ 主控 + 脚本",
        ["送审版本 rev-2（本地提交）；packet-round2.md（临时）"],
        [
            H("回改的条目（真实 JSON）"),
            PRE(jtext({
                "TC-2（修改后，删掉附带判据）": tc2_final,
                "TC-8（新增，空行汇总）": tc8,
                "coverage_map 的 TCOV-5 行（修改后）": map_t5,
                "DEC-5（新增，记录删除附带判据）": dec5,
            })),
            P("第 2 块（误报）不改文档、不记 DEC，只在第 15 步的汇报里写明未采纳理由。"),
            H("重跑 check（--base BASE）并提交送审版本 rev-2"),
            PRE(rec["C4"]["cmd"] + "\n\n退出码：" + str(rec["C4"]["rc"]) + "\n" + rec["C4"]["out"]),
            H("生成复检包（FIX_BASE=REV-1..HEAD=REV-2）"),
            PRE(rec["C5"]["cmd"] + "\n\n退出码：" + str(rec["C5"]["rc"]) + "\n" + rec["C5"]["out"]),
            H("产物内容：packet-round2.md 全文（复检增量包，全部内容）"),
            PRE(rec["C5"]["artifacts"][0]["content"]),
            NOTE("复检基线 FIX_BASE = 上一轮审查看到的 HEAD（REV-1）。复检包区间 REV-1..REV-2，只含本轮回改的 3 条变更（TC-2、TC-8、DEC-5）"
                 "与 4 条直接引用旧条目（TCOV-2、TCOV-5、DATA-1、ENV-1）。触发规则：原型按「回改后提交 rev-2 就出增量复检包」；"
                 "现行「触及覆盖关系或改增 TC 超 10 条」阈值留不留，待票 03/10 定。"),
        ])

    # 14
    add("第 6 步（七）：复检返回、终检与汇报", "流程第 6 步（七）：复检返回、终检与汇报；零变更分支", "脚本 + 模型",
        ["最终 JSON 与渲染视图；第 6 步完成汇报"],
        [
            H("复检返回（模拟文本）"),
            SIM("模拟复检返回：一行「判据核对通过」。"),
            H("终检与汇报（真实输出）"),
            PRE(rec["C6"]["cmd"] + "\n\n退出码：" + str(rec["C6"]["rc"]) + "\n" + rec["C6"]["out"]),
            NOTE("最终 check 仍传 --base BASE（固定为进入第 6 步前的 HEAD，BASE 是空提交所以 DEC 旧条比对跳过）。"
                 "第 6 步在方案目录共做 2 次本地送审提交（rev-1、rev-2）；之后不改文档，不再重跑。"),
            H("零变更分支：条目改过又改回、工作区干净且无新提交，审查包判空变更"),
            P("把 TC-4 的 input 临时改成别的值写盘，再改回原值写盘；工作区相对 rev-2 干净，以 rev-2 为起点生成审查包："),
            PRE(rec["C10"]["cmd"] + "\n\n退出码：" + str(rec["C10"]["rc"]) + "\n" + rec["C10"]["out"]),
            H("产物内容：packet-round3.md 全文"),
            PRE(rec["C10"]["artifacts"][0]["content"]),
            NOTE("已审版本 rev-2 之后没有新提交，审查包判空变更，不派子代理。"),
        ])

    # 15
    add("第 6 步（八）：门禁负例", "流程第 6 步（八）：机械门禁与送审前置条件的负例（临时副本上演示，不改主线）", "脚本 + 模型",
        ["各负例的 stdout 与退出码"],
        [
            H("做什么"),
            P("在临时副本上分别演示四种失败：DEC 旧条被改（只增不改）、引用字段写不存在的编号、不可行项原因为空、工作区有未提交改动就生成审查包。"),
            H("负例 1：旧模型决策 DEC-2 的理由被改（--base REV-1）"),
            PRE(rec["C7"]["cmd"] + "\n\n退出码：" + str(rec["C7"]["rc"]) + "\n" + rec["C7"]["out"]),
            NOTE("BASE 固定取上一版（REV-1）；副本里把改过 DEC-2 的提交再提交一次也不移动 BASE，旧条被改仍被查出 DEC-MOD-001；"
                 "同批新增的 DEC-5、DEC-6 不报（只增不改允许新增与订正条目，历史靠 git 提交记录看）。"),
            H("负例 2：引用字段写了不存在的编号 DATA-99"),
            PRE(rec["C8"]["cmd"] + "\n\n退出码：" + str(rec["C8"]["rc"]) + "\n" + rec["C8"]["out"]),
            NOTE("引用只从规定字段解析；正文里写「参见 TC-99 的例子」不会被误算成必须连带审的引用旧条目。"),
            H("负例 3：不可行项写了 infeasible=true 但原因为空"),
            PRE(rec["C9"]["cmd"] + "\n\n退出码：" + str(rec["C9"]["rc"]) + "\n" + rec["C9"]["out"]),
            NOTE("机械只查不可行项结构；理由成不成立、剔除是否补记 DEC 留给语义判据（票 09 定措辞）。"),
            H("负例 4：改完文档没提交送审版本就生成审查包"),
            PRE(rec["C11"]["cmd"] + "\n\n退出码：" + str(rec["C11"]["rc"]) + "\n" + rec["C11"]["out"]),
            NOTE("审查包只按已提交的版本区间生成；工作区脏时先提交送审版本（rev-n），再生成包。"),
        ])

    # 16
    add("第 7 步：终检与渲染", "流程第 7 步：终检与渲染视图", "脚本 check / render",
        ["六份同名 .md 渲染视图（最终）"],
        [
            H("做什么"),
            P("终检 = check --base BASE 退 0（第 6 步最后一次结果沿用，其间不再改文档）；render 把六份 Markdown 视图刷新到最新。"
              "下面是最终渲染出的 Test Case Specification.md（脚本从 JSON 生成，文件头注释勿手改）。"),
            H("产物内容：Test Case Specification.md（全文）"),
            PRE(final_case_md),
        ])

    # 17
    add("落成对账", "测评阶段落成环节：落成对账（不在 test-case-design 内，归 coding-workflow）", "模型（landing-map、补测试）+ 脚本 landing-check",
        ["landing-map.json（常驻）", "测试文件更新"],
        [
            H("做什么"),
            P("landing-map.json 把方案里每条 TC 映射到测试文件::方法；landing-check 做三件事：① 每条 TC 有映射（LAND-001）；"
              "② AST 查映射的方法存在且有断言（LAND-002/003；看 assert 语句、self.assert* 调用、assertRaises）；"
              "③ 子进程 sys.settrace 跑全量 unittest，统计范围基线内未排除源文件的语句行覆盖，未命中行必须补测或写进 accepted_uncovered 并给理由"
              "（LAND-COV-001）；unittest 有失败报 LAND-TEST-001。"),
            H("初次映射（只映射 4 条 TC，TC-3 指到无断言方法 test_touch_only）"),
            PRE(rec["L1"]["artifacts"][0]["content"]),
            H("第一次跑：不通过（退出码 1，8 处）"),
            PRE(rec["L1"]["cmd"] + "\n\n退出码：" + str(rec["L1"]["rc"]) + "\n" + rec["L1"]["out"]),
            NOTE("LAND-002 拦下「挂在已有 unittest 上但没有断言」的方法（正对应本次诊断 17110 的承认）；"
                 "行覆盖再兜住函数内的分支（文件级范围对账管不到函数内）：report.py 的 (empty) 分支、validate.py 的 require_unique 整段、"
                 "merge_core.py 的 rows is None 分支。"),
            H("回改：补真实测试断言（最终测试文件全文）"),
            PRE(read_tf("test_merge_core.py")),
            PRE(read_tf("test_report.py")),
            PRE(read_tf("test_validate.py")),
            H("回改：最终 landing-map.json（全文）"),
            PRE(rec["L2"]["artifacts"][0]["content"]),
            H("第二次跑：通过（退出码 0）"),
            PRE(rec["L2"]["cmd"] + "\n\n退出码：" + str(rec["L2"]["rc"]) + "\n" + rec["L2"]["out"]),
        ])

    # 18
    add("收束：待拍板与对照", "收束：待拍板项、与现行方案对照、git 出现在哪", "—", [],
        [
            H("待拍板项"),
            TABLE(["项", "原型里的假设", "要定什么"], [
                ["Q2 源码全集口径", "dir-all（原型主线）；git-range 只读 / basis 点名作为对照", "选哪个口径"],
                ["JSON 键名", "英文 snake_case 字段名，值中文", "是否需要中文字段名"],
                ["Markdown 渲染视图", "保留，同名 .md 由脚本渲染、头注勿手改", "是否保留；渲染是否严格按旧模板表头（供 skill-upper 等下游）"],
                ["基础文件存放", "scope-baseline.json 放产出目录常驻，随送审提交进版本链", "是否放临时目录 / 是否随产出提交"],
                ["numbering.json 是否沿用", "原型未接（check 直接查连号/唯一）", "沿用（numbering-manager 改读 JSON）或由新检查取代"],
                ["复检触发", "回改后提交 rev-2 就出增量复检包（本轮 345 行）", "是否保留「触及覆盖关系或 >10 条」的阈值"],
                ["审查包内容", "SDD 式 commits/stat/diff -U10 + 自包含的判据与条目全文（首轮 1076 行，复检 345 行）", "自包含条目正文是否保留、首轮包要不要更小（票 03/11 定）"],
                ["行覆盖口径", "原型用 AST 语句行近似 + sys.settrace", "正式建议 coverage.py 或 trace 模块"],
            ]),
            H("与现行方案（1.46.19 第 6 步）对照"),
            TABLE(["维度", "现行方案", "本原型"], [
                ["载体", "六份手写 Markdown 表格 + 叙述", "六个 JSON 源（键英文、值中文）+ 脚本渲染同名 .md 视图"],
                ["增量范围", "固定 B0 的 git diff 截六份文档（多轮退化全量）", "SDD 式 git 版本链：主控记 BASE，每轮送审前提交送审版本，审查包按 BASE..HEAD / FIX_BASE..HEAD（FIX_BASE = 上一轮审查看到的 HEAD）"],
                ["子代理输入", "8 项路径 + 行号区间 + diff.txt（约 1900 行）+ prefilter.txt（约 800 行）", "单个自包含 packet.md，开头带 SDD 式提交列表、stat、diff -U10；复检包只含本轮回改条目与直接引用旧条目"],
                ["覆盖率", "子代理每轮读三块全量重算 + 结果段格式校验 + 补派名额 + 判据 7", "check 单入口脚本算 T、N，完成准则固定 100% 判 N == T，写表报缺口；判据 7 与结果段协议删除"],
                ["复检", "条件复检至多一次，固定 B0 基线下实际还是全量", "回改后提交 rev-2，复检包取 FIX_BASE..HEAD 的变更条目与引用旧条目（345 行 vs 首轮 1076 行）"],
                ["测试范围", "只有方案自己的 TCOV，覆盖率 100% 不保证代码/测试全覆盖", "范围对账并入 check 每次全量跑：源码文件 ↔ TCOV.source_files / 非空排除理由；测试文件 ↔ TP.test_files / 非空理由"],
                ["不可行项", "无判据核理由", "结构归脚本（原因非空、对应表 infeasible 无 TC、T 剔除）；理由成立留语义判据"],
                ["落成", "模型自建第 9 步，完成 = unittest 全绿", "落成对账：TC→方法映射与断言检查 + 全量跑测 + 源码行覆盖未命中清单"],
                ["入口", "「手上已经有一组用例」旁路入口（被绕过且绕过补模型/覆盖项）", "取消旁路，一条主流程；已有方案继承编号、增量修订"],
                ["用户直改", "Decision Basis 用户决策块用户可直接改", "移除；全部模型驱动修改；DEC 订正用 supersedes 字段；两块都保留"],
                ["DEC 只增不改", "规则写了但没有代码检查", "check --base BASE 用 git show BASE:./Decision Basis.json 比模型决策旧条；旧条被删/被改报错，新增与用户决策块改动放行"],
                ["git", "第 6 步要求普通提交、固定 B0、非 git 仓库不做第 6 步", "第 6 步照 SDD 式版本链在方案目录做送审本地提交（BASE、REV-n、FIX_BASE）；范围对账源码全集仍按票 04（dir-all 不依赖 git）"],
            ]),
            H("git 在本方案里出现在哪"),
            UL([
                "第 6 步版本链（票 07 Q6）：方案目录 sandbox/design-out 是独立 git 仓库；第 0 步打一个空提交作为进入第 6 步前的 HEAD（BASE）；"
                "每轮送审前主控把当前六份做一次本地提交（rev-1、rev-2）；审查包从 BASE..REV-1（首轮）与 REV-1..REV-2（复检）取提交列表、diff --stat、diff -U10；"
                "DEC 只增不改用 check --base BASE 拿 git show BASE:./Decision Basis.json 的旧模型决策与当前比（第 16 步负例演示旧条被改报 DEC-MOD-001）。",
                "方案目录的提交历史（第 6 步完成后，共 3 个提交：空 base、rev-1、rev-2）：",
                "源码全集口径仍是候选（票 04）：git-range 只读一次 git diff 起点..HEAD --name-only -- src，只读、不提交；主线 dir-all 不用它。",
                "落成对账的行覆盖证据用 sys.settrace + unittest 子进程，不用 git。",
            ]),
            PRE(spec_git_log),
            H("原型文件位置"),
            UL([
                "HTML 页：.scratch/test-design-redesign/prototype/prototype.html（本文件）",
                "Markdown 版：.scratch/test-design-redesign/prototype/prototype.md（同内容）",
                "原型脚本：.scratch/test-design-redesign/prototype/proto.py（check_docs 单入口含结构/范围对账/覆盖率/DEC、packet_run 按 git 版本链生成审查包、landing_check、render_all_markdown）与 build_demo.py（搭沙盒与跑 16 个场景）",
                "沙盒：.scratch/test-design-redesign/prototype/sandbox/design-out（方案产出目录，独立 git 仓库，含 base/rev-1/rev-2 提交）与 sandbox/proj（被测示例项目）",
                "场景记录原文：.scratch/test-design-redesign/prototype/records.json",
            ]),
        ])

    return S


def esc(t) -> str:
    return html.escape(str(t), quote=False)


def block_html(b) -> str:
    k = b[0]
    if k == "p":
        return "<p>" + esc(b[1]) + "</p>"
    if k == "h":
        return "<h4>" + esc(b[1]) + "</h4>"
    if k == "pre":
        return "<pre>" + esc(b[1]) + "</pre>"
    if k == "ul":
        return "<ul>" + "".join("<li>" + esc(x) + "</li>" for x in b[1]) + "</ul>"
    if k == "table":
        head = "".join("<th>" + esc(h) + "</th>" for h in b[1])
        body = "".join("<tr>" + "".join("<td>" + esc(c) + "</td>" for c in row) + "</tr>" for row in b[2])
        return "<table><tr>" + head + "</tr>" + body + "</table>"
    if k == "sim":
        return "<div class='sim'>" + esc(b[1]) + "</div>"
    if k == "note":
        return "<div class='note'>" + esc(b[1]) + "</div>"
    raise ValueError(k)


def block_md(b) -> str:
    k = b[0]
    if k == "p":
        return b[1] + "\n"
    if k == "h":
        return "#### " + b[1] + "\n"
    if k == "pre":
        return "```\n" + str(b[1]).rstrip() + "\n```\n"
    if k == "ul":
        return "\n".join("- " + x for x in b[1]) + "\n"
    if k == "table":
        def cell(x):
            return str(x).replace("|", "\\|").replace("\n", " ")

        head = "| " + " | ".join(cell(h) for h in b[1]) + " |"
        sep = "|" + "|".join("---" for _ in b[1]) + "|"
        rows = ["| " + " | ".join(cell(c) for c in row) + " |" for row in b[2]]
        return "\n".join([head, sep] + rows) + "\n"
    if k == "sim":
        return "> [模拟] " + b[1] + "\n"
    if k == "note":
        return "> 备注：" + b[1] + "\n"
    raise ValueError(k)


CSS = (
    "body{font-family:-apple-system,'Segoe UI','Microsoft YaHei',sans-serif;max-width:1180px;margin:0 auto;padding:24px 28px;line-height:1.65;color:#1f2328;}"
    "h1{font-size:25px;border-bottom:2px solid #333;padding-bottom:8px;}"
    "h2{font-size:20px;margin:6px 0 8px;}"
    "h4{font-size:14px;margin:16px 0 4px;color:#2c4a6b;}"
    "pre{background:#f6f8fa;border:1px solid #d0d7de;border-radius:4px;padding:10px 12px;overflow-x:auto;white-space:pre-wrap;word-break:break-word;font-size:12.5px;line-height:1.5;}"
    "code{background:#eff2f5;padding:1px 4px;border-radius:3px;font-size:90%;}"
    "table{border-collapse:collapse;width:100%;margin:8px 0;font-size:13.5px;}"
    "th,td{border:1px solid #c4c9ce;padding:6px 9px;vertical-align:top;text-align:left;}"
    "th{background:#eef1f4;}"
    ".step{border:1px solid #b8c2cc;border-radius:8px;padding:14px 20px 12px;margin:22px 0;background:#fff;}"
    ".num{display:inline-block;background:#2c4a6b;color:#fff;border-radius:4px;padding:1px 8px;font-size:12.5px;margin-right:6px;vertical-align:2px;}"
    ".meta{color:#555;font-size:13px;margin:3px 0;}"
    ".sim{background:#fff4ce;border:1px solid #e0c060;padding:6px 10px;border-radius:4px;font-size:13px;margin:6px 0;}"
    ".note{color:#333;font-size:13.5px;border-left:3px solid #8aa4be;padding:4px 10px;margin:8px 0;background:#f7fafc;}"
    ".next{margin-top:14px;padding-top:8px;border-top:1px dashed #c4c9ce;font-size:13.5px;}"
    "ul.toc{columns:2;font-size:13.5px;} ul.toc li{margin:1px 0;}"
    "a{color:#1f5fa8;text-decoration:none;} a:hover{text-decoration:underline;}"
)


def render_html(steps: list[dict]) -> str:
    P = ["<!DOCTYPE html><html lang='zh-CN'><head><meta charset='utf-8'><title>原型：按步骤看测评方案 JSON 源与第 6 步复查</title>",
         "<style>" + CSS + "</style></head><body>"]
    P.append("<h1>原型：按步骤看测评方案 JSON 源 + 第 6 步复查 + 范围对账 + 落成对账</h1>")
    P.append("<p>从上往下按编号读：每步先写做什么、谁动手、产物，再给产物真实内容和这一步的运行输出与退出码，末尾是「下一步」链接。"
             "全部数字、退出码、命令输出、文件内容由 <code>.scratch/test-design-redesign/prototype/proto.py</code> 与 <code>build_demo.py</code> 在沙盒里真实运行产生；"
             "只有两处子代理返回文本是模拟的（标黄）。方案目录 <code>sandbox/design-out</code> 是独立 git 仓库，第 6 步版本链的 BASE、送审版本提交与审查包区间都在它里面跑。</p>")
    P.append("<h4>目录</h4><ol class='toc'>")
    for s in steps:
        P.append(f"<li><a href='#step-{s['num']}'>{esc(s['title'])}</a></li>")
    P.append("</ol>")
    for i, s in enumerate(steps):
        P.append(f"<section class='step' id='step-{s['num']}'>")
        P.append(f"<h2><span class='num'>步骤 {s['num']}</span>{esc(s['title'])}</h2>")
        P.append(f"<p class='meta'><b>谁动手</b>：{esc(s['who'])}</p>")
        if s["products"]:
            P.append(f"<p class='meta'><b>产物</b>：{esc('、'.join(s['products']))}</p>")
        for b in s["blocks"]:
            P.append(block_html(b))
        if i + 1 < len(steps):
            nxt = steps[i + 1]
            P.append(f"<p class='next'><a href='#step-{nxt['num']}'>下一步：步骤 {nxt['num']}　{esc(nxt['title'])} →</a></p>")
        P.append("</section>")
    P.append("</body></html>")
    return "\n".join(P)


def render_md(steps: list[dict]) -> str:
    L = ["# 原型：按步骤看测评方案 JSON 源 + 第 6 步复查 + 范围对账 + 落成对账\n",
         "> 从上往下按编号读：每步先写做什么、谁动手、产物，再给产物真实内容和运行输出与退出码。全部数字、退出码、命令输出、文件内容由 "
         "`proto.py` 与 `build_demo.py` 在沙盒里真实运行产生；只有两处子代理返回文本为模拟（标 [模拟]）。"
         "方案目录 `sandbox/design-out` 是独立 git 仓库，第 6 步版本链的 BASE、送审版本提交与审查包区间都在它里面跑。\n",
         "## 目录\n"]
    for s in steps:
        L.append(f"{s['num']}. {s['title']}")
    L.append("")
    for s in steps:
        L.append(f"\n---\n\n## 步骤 {s['num']}　{s['title']}\n")
        L.append(f"- 谁动手：{s['who']}")
        if s["products"]:
            L.append(f"- 产物：{'、'.join(s['products'])}")
        L.append("")
        for b in s["blocks"]:
            L.append(block_md(b))
    return "\n".join(L).rstrip() + "\n"


steps = build_steps()
html_out = render_html(steps)
md_out = render_md(steps)
(BASE / "prototype.html").write_text(html_out, encoding="utf-8")
(BASE / "prototype.md").write_text(md_out, encoding="utf-8")
print("prototype.html", len(html_out), "bytes;", "prototype.md", len(md_out), "bytes;", len(steps), "steps")
