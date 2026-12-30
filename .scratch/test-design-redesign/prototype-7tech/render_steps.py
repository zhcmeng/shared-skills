"""把 records.json 渲染成静态 prototype.html 与 prototype.md（7 门技术全结构化模型契约原型）。

在 prototype-7tech/ 下运行：python render_steps.py
"""
import html
import json
import re
from pathlib import Path

import field_dict

BASE = Path(__file__).resolve().parent
R = json.loads((BASE / "records.json").read_text(encoding="utf-8"))


def load_field_verify():
    """从真实沙盒 JSON 读基线六份 + 含选填/约束字段的场景模型 JSON，跑零遗漏校验。"""
    files = field_dict and {
        "model": "Test Model Specification.json",
        "case": "Test Case Specification.json",
        "proc": "Test Procedure Specification.json",
        "data": "Test Data Requirements.json",
        "env": "Test Environment Requirements.json",
        "dec": "Decision Basis.json",
    }
    sb = BASE / "sandbox/base"
    docs = {k: json.loads((sb / fn).read_text(encoding="utf-8")) for k, fn in files.items()}
    mfn = files["model"]
    extra = [json.loads((BASE / "sandbox/cases" / sid / mfn).read_text(encoding="utf-8")) for sid in ("B2b", "D12a", "D18b")]
    counts = field_dict.verify(docs, extra)
    return counts


FD_COUNTS = load_field_verify()


CSS = """
body { font-family: "Microsoft YaHei", "Segoe UI", sans-serif; margin: 20px; color: #1f2328; line-height: 1.55; }
h1 { font-size: 22px; } h2 { font-size: 18px; margin-top: 30px; border-bottom: 2px solid #d0d7de; padding-bottom: 4px; }
h3 { font-size: 15px; margin-bottom: 6px; }
table { border-collapse: collapse; width: 100%; margin: 10px 0; font-size: 13px; }
th, td { border: 1px solid #d0d7de; padding: 6px 8px; vertical-align: top; text-align: left; }
th { background: #f6f8fa; }
pre { background: #f6f8fa; padding: 8px; border-radius: 4px; overflow-x: auto; font-size: 12px; white-space: pre-wrap; word-break: break-word; margin: 4px 0 8px; }
.badge { display: inline-block; padding: 1px 8px; border-radius: 10px; font-size: 12px; font-weight: bold; margin-left: 6px; }
.b0 { background: #dafbe1; color: #116329; }
.b1 { background: #ffebe9; color: #a40e26; }
.note { background: #fff8c5; border-left: 4px solid #d4a72c; padding: 8px 12px; margin: 10px 0; font-size: 13px; }
.good { background: #dafbe1; border-left: 4px solid #1a7f37; padding: 8px 12px; margin: 10px 0; font-size: 13px; }
.meta { color: #57606a; font-size: 12px; }
code { background: #eff1f3; padding: 1px 4px; border-radius: 3px; font-size: 12px; }
"""

TECH_SPEC = [
    ("状态转移测试", "状态转移", "states[]；transitions[{id, from, event, guard, to, action, excluded_reason?}]",
     "states 非空无重复；from/to ∈ states；event/action 非空；同一 (from, event, guard) 不重复",
     "transitions 里的转换；每个转换至少被一条覆盖项引用或有 excluded_reason",
     "D1、D2（另 B1 基线通过）"),
    ("判定表测试", "判定表", "condition_stubs[{id,name,values}]；action_stubs[{id,name}]；rules[{id, conditions{桩id:Y/N/-}, actions{桩id:Y/N}, infeasible, infeasible_reason, merged_note}]",
     "桩 id 唯一 values 非空；条件/动作键集合与桩一致；条件值 ∈ values∪{-}；infeasible 布尔；可行规则动作只能 Y/N、不可行规则可 Y/N/-；条件组合字典不重复；不可行规则原因非空；含「-」合并列时 merged_note 非空",
     "仅可行规则可导出（不可行规则禁止导出为 TCOV：MODEL-INFEAS-EXPORTED）；可行规则与覆盖项一对一",
     "D3、D4、D5、D6、D7（另 B1 基线含合并列 R2 与不可行规则 R4）"),
    ("分类树方法", "分类树", "tree（递归 {id, label, children[]}，叶节点 children 为空）",
     "树非空有叶子；节点 id 全树唯一非空、label 非空；同一父节点下子节点 label 不重复",
     "叶子类别（类别本身）；组合覆盖项在 trace_refs 一次写多个叶子 id；通用导出对账",
     "D8（另 B1 4 条组合覆盖 5 个叶子）"),
    ("等价类划分", "等价类", "classes[{id, stage, group, kind, condition, excluded_reason?}]（stage ∈ 输入/内部/输出处理；kind ∈ 有效/无效）",
     "classes 非空 id 唯一；kind ∈ {有效, 无效}；stage ∈ {输入处理, 内部处理, 输出处理}；group/condition 非空",
     "每个等价类元素；等价类与覆盖项一对一（不允许用 excluded_reason 豁免一对一）",
     "D9、D10（另 B1 基线通过）"),
    ("组合测试", "组合", "strength（四档）；parameters[{id, name, values[]}]；base_values{参数名:基本值}（基本选择档位必填）；constraints[{id, forbid{参数名:取值}, reason}]",
     "strength 四值；参数 id 与 name 唯一、values 非空无重复；基本选择档位 base_values 配齐合法值；约束 id 唯一、forbid 键值都在参数表、reason 非空",
     "可导出元素由脚本展开为全部 P-V 对（id 形如「渠道=本行」）；一条 TCOV 的 element_ids 即一个组合的 P-V 对列表。机械查：同一参数不取两值、命中 forbid 禁止组合必须标 infeasible+原因；每个 P-V 对被引用",
     "D11、D12a、D12b（另 B1 4 条完全组合）"),
    ("边界值分析", "边界值", "boundary_method（二值边界/三值边界）；classes[{id, name, min, max, step}]；boundaries[{id, class_id, side, value}]",
     "方法 ∈ 二值/三值；区间 min<=max、step>0；boundaries id 唯一；class_id 在区间里；side ∈ lower/upper；value 等于区间 min 或 max",
     "boundaries 边界元素；不可行的边界值覆盖项留在覆盖项清单里 status=infeasible + 原因，脚本从 T 扣掉",
     "D13、D14、D17、E1（另 B1 含 TM-6、TM-8 共 6 条边界覆盖项，1 条不可行扣 T，T=5）"),
    ("场景测试", "场景", "actors[{id, name}]；steps[{id, actor, action}]；scenarios[{id, kind, title, step_ids[]}]（kind ∈ 主场景/备选场景）",
     "actors/steps/scenarios 非空 id 唯一；step.actor ∈ actors、action 非空；场景 kind 二值且至少一个主场景；title、step_ids 非空且引用的动作 id 都存在",
     "scenarios 场景（主场景与备选场景）；每个场景至少被一条 TCOV 引用",
     "D15、D16（另 B1 主/备场景各 1）"),
]


def e(s):
    return html.escape(str(s), quote=True)


def cmd_block(r):
    badge = '<span class="badge %s">退出码 %s</span>' % ("b0" if r["exit"] == 0 else "b1", r["exit"])
    return '<div class="meta">命令：<code>%s</code> %s</div><pre>%s</pre>' % (e(r["cmd"]), badge, e(r["out"]))


def case_block(s):
    return cmd_block(s["r"]) + '<div class="note">%s</div>' % e(s["note"])


def sorted_d():
    return sorted(R["d_group"], key=lambda x: (int(re.search(r"\d+", x["id"]).group()), x["id"]))


FILE_CN = {
    "model": "Test Model Specification.json（测试模型）",
    "case": "Test Case Specification.json（测试用例：覆盖项 / 用例 / 对应表）",
    "proc": "Test Procedure Specification.json（测试规程与批次）",
    "data": "Test Data Requirements.json（测试数据要求）",
    "env": "Test Environment Requirements.json（测试环境要求）",
    "dec": "Decision Basis.json（决策依据）",
}


def field_dict_html():
    out = ['<h2 id="fields">JSON 字段含义字典（先看这里，再对照后面的 JSON 实例）</h2>']
    total = sum(FD_COUNTS.values())
    out.append('<div class="good"><b>怎么保证一个字段都没漏</b>：本节不是手写挑着列的——脚本递归扫描了基线六份 JSON，'
               '并额外合并扫描了 B2b（含 excluded_reason）、D12a（含非空 constraints）、D18b（含 base_values）三个真实场景里的模型 JSON，'
               '把动态键归一（例如 conditions 下的 C1/C2/C3 归成 <code>conditions.{条件桩id}</code>，分类树多层递归折叠成一条节点结构说明）后得到 '
               '<b>%d 条字段路径</b>（各文件条数：%s），再用断言强制要求「字典里的字段路径集合与扫描结果完全相等、不重复、不虚构」，不等脚本直接报错退出。'
               '全部 5 列：字段路径、类型、中文含义、取值与必填规则、谁用/怎么用。</div>'
               % (total, "；".join("%s %d 条" % (k, v) for k, v in FD_COUNTS.items())))
    out.append("<h3>易混字段与同名键先分清（%d 组）</h3>" % len(field_dict.CONFUSING))
    out.append("<table><tr><th style='width:24%'>字段组合</th><th>区别与使用边界</th></tr>")
    for k, v in field_dict.CONFUSING:
        out.append("<tr><td><code>%s</code></td><td>%s</td></tr>" % (e(k), e(v)))
    out.append("</table>")
    secs = field_dict.all_sections()
    for fk in ("model", "case", "proc", "data", "env", "dec"):
        out.append("<h3>%s</h3>" % e(FILE_CN[fk]))
        for title, rows in secs[fk]:
            out.append("<h4 style='margin:8px 0 4px'>%s</h4>" % e(title))
            out.append("<table><tr><th style='width:22%'>字段路径</th><th style='width:9%'>类型</th>"
                       "<th style='width:26%'>含义</th><th style='width:23%'>取值 / 必填规则</th><th style='width:20%'>谁用、怎么用</th></tr>")
            for p, typ, mean, rule, who in rows:
                out.append("<tr><td><code>%s</code></td><td>%s</td><td>%s</td><td>%s</td><td>%s</td></tr>"
                           % (e(p), e(typ), e(mean), e(rule), e(who)))
            out.append("</table>")
    return "\n".join(out)


def field_dict_md():
    L = ["\n## JSON 字段含义字典（先看这里，再对照后面的 JSON 实例）", "",
         "由脚本递归扫描基线六份 JSON + B2b/D12a/D18b 三个真实场景的模型 JSON（含 excluded_reason、非空 constraints、base_values），动态键归一后共 %d 条字段路径，断言字典与扫描集合 0 遗漏、0 重复、0 虚构。" % sum(FD_COUNTS.values()), "",
         "### 易混字段与同名键（%d 组）" % len(field_dict.CONFUSING), ""]
    for k, v in field_dict.CONFUSING:
        L.append("- **%s**：%s" % (k, v))
    secs = field_dict.all_sections()
    for fk in ("model", "case", "proc", "data", "env", "dec"):
        L.append("\n### %s" % FILE_CN[fk])
        for title, rows in secs[fk]:
            L.append("\n**%s**\n" % title)
            L.append("| 字段路径 | 类型 | 含义 | 取值 / 必填规则 | 谁用、怎么用 |")
            L.append("|---|---|---|---|---|")
            for p, typ, mean, rule, who in rows:
                L.append("| " + " | ".join(x.replace("|", "/") for x in (p, typ, mean, rule, who)) + " |")
    return "\n".join(L)



def summary_table(items):
    out = ["<table><tr><th>编号</th><th>场景</th><th>期望退出码</th><th>实跑退出码</th><th>报出的错误码</th><th>核对</th></tr>"]
    for s in items:
        codes = sorted({ln.split("]")[0][3:] for ln in s["r"]["out"].splitlines() if ln.startswith("- [")})
        out.append("<tr><td>%s</td><td>%s</td><td>%d</td><td>%d</td><td>%s</td><td>%s</td></tr>" % (
            e(s["id"]), e(s["title"]), s["expect_exit"], s["r"]["exit"], e("、".join(codes) or "（无）"),
            "符合" if s["ok"] else "<b>不符</b>"))
    out.append("</table>")
    return "\n".join(out)


def build_html():
    out = ["<!DOCTYPE html>", '<html lang="zh-CN"><head><meta charset="utf-8">',
           "<title>T1 原型：7 门全结构化模型契约（按票 07 划分脚本与模型职责）</title>",
           "<style>%s</style></head><body>" % CSS]
    out.append("<h1>T1 原型：7 门全结构化模型契约（按票 07 划清脚本与模型职责）</h1>")
    out.append("<p>这是一套独立原型，目录 <code>.scratch/test-design-redesign/prototype-7tech/</code>。本页展示的 schema、字段含义、检查规则与测试场景都只描述<b>模型契约本身</b>；"
               "所有退出码、错误信息、git diff 和审查包都是脚本真实跑出来的。重跑：在该目录下执行 <code>python build_demo.py</code> 和 <code>python render_steps.py</code>。页面纯静态，没有操作按钮。</p>")

    ct = R["counts"]
    out.append('<div class="good"><b>这套原型展示什么</b>：模型本体的 JSON 契约——<code>model_form</code> 限 7 种测试技术结构，每种 <code>model_form</code> 有明确的<b>顶层字段白名单</b>与结构字段定义（第 2、3、4 节），'
               '脚本能按固定规则判的检查全部交给脚本（退出码 1 拒收），需要读懂业务语义或源码含义的判断留给第 6 步审查子代理按语义判据把关（内嵌审查包第 7 节）。'
               '本页实跑结果：%d 个目录级 check 场景（B 组 %d、C 组 %d、D 组 %d、E1/E2 共 %d）全部符合预期；此外 E3（只改源码不改 JSON 的 git 场景）单独实跑了 check 与审查包，'
               'F 组 git 基准比对 check %d 次，git 版本链、DEC 旧条比对与豁免审查包也全部实跑通过。</div>'
               % (ct["check_total"], ct["b"], ct["c"], ct["d"], ct["e"], ct["f_total"]))

    # 0 职责对照
    out.append("<h2>0. 脚本职责 vs 模型兜底职责（按票 07 分界线，两者零重叠）</h2>")
    out.append("<p>票 07 分界线原文：「不依赖读懂语义、能用固定规则对同一份文档每次得出同一结论的检查都归脚本；收不进规则的（如不可行理由是否成立、预期与依据是否一致）留语义判据。中间态不落成文档里的显式字段」。</p>")
    out.append("<table><tr><th style='width:50%'>归脚本（本原型 proto_full.py check 实跑）</th><th style='width:50%'>归模型兜底（第 6 步子代理按审查包第 7 节判据审）</th></tr>")
    pairs = [
        ("model_form 必须是 7 种已登记结构之一（7 门白名单）；strategy.techniques 限定 7 门白名单",
         "S3 建模语义：选这门技术对不对、状态/条件/参数/场景划分有没有抓准需求和风险（脚本不判建模好坏）"),
        ("模型顶层按 model_form 查字段白名单（仅公共字段与该形态结构字段），出现任何未声明字段报 MODEL-UNKNOWN-FIELD；model_form 与 strategy.techniques 对应",
         "（字段是否齐全合法全由左侧脚本白名单判，模型兜底判据不重复查字段）"),
        ("7 门模型内部结构、值域、引用闭合：状态在不在集合、条件取值域、合并列说明非空、不可行规则原因非空、类别重名、等价类 kind/stage、区间 min/max 与边界值一致、场景主场景存在与动作序列闭合",
         "（同上：这些都不留给模型查，第 6 步语义判据里也不重复写这些机械项，避免子代理把精力花在查格式上）"),
        ("模型 ↔ 覆盖项对账：id 闭合、判定表不可行规则禁导出、一对一基数（判定表可行规则/等价类）、组合约束 forbid 命中必须标不可行、漏导出必须有非空 excluded_reason",
         "S1 不可行理由是否成立（脚本只查非空与字段联动、算 T 扣除）；S2 导出豁免把关三问（理由类型正不正当 + 交叉核对「别处已覆盖」是否属实 + 风险有没有漏测；脚本查非空与一对一禁豁免，并按 git 区间列出新增/改理由豁免与全量覆盖项索引）；S6 引用的模型元素在业务上是否真是这条覆盖项测的那个（含描述与引用元素一致）"),
        ("覆盖率机械算：按 technique 分组算 T（扣不可行）与 N，判 N==T；TC 预期字段非空、正文编号与引用数组一致、规程执行器层配对",
         "S4 预期结果与测试依据是否一致、这条 TC 的预期能否真的判出它覆盖的 TCOV 对错（脚本只查字段非空与编号，不判预期内容对不对）"),
        ("审查包第 5b 节原样列出派单传入的测试项源码路径（--src-dir）供模型读取，不内嵌源码全文；送审范围按六份 JSON 在区间内的差异计算",
         "S5 按第 5b 节列出的测试项源码路径（结合测试依据文档）自行 Read/Grep 源码，核对模型里的边界上下限、条件数值与源码实际定义一致（如源码 SINGLE_LIMIT 改成 80000 而模型上限仍写 50000 即不符）；只改源码未改 JSON 时连带审哪些模型由派单范围决定，规则归票 03/04"),
        ("--base 用 git show BASE 比对旧模型决策五栏（被改报 DEC-MOD、被删报 DEC-DEL）与 DEC 连号",
         "票 07 第 5 条「不可行剔除是否补记 DEC」由 S1 提醒子代理核对（DEC 该不该记是业务判断，DEC 旧条不能被篡改是脚本判）"),
    ]
    for l, r in pairs:
        out.append("<tr><td>%s</td><td>%s</td></tr>" % (e(l), e(r)))
    out.append("</table>")

    out.append("<h3>内嵌进审查包第 7 节的「语义判据全文」（模型兜底实际要执行的判据，脚本不碰）</h3>")
    out.append("<pre>%s</pre>" % e(R["sem_text"]))

    # 1 7 门规格表
    out.append(field_dict_html())
    out.append("<h2>1. 7 门技术：结构、机械校验与覆盖项规则（全部已接入代码并实跑）</h2>")
    out.append("<p>字段设计依据为 <code>plugin/skills/test-case-design/references/技术/</code> 下 7 份技术文件与 <code>覆盖率与完成准则.md</code>（不是自造结构）。"
               "特别注意两处按原文纠正了前两版原型的写法：① 判定表不可行规则标在模型里写原因、<b>不导出为覆盖项</b>（判定表测试.md 与覆盖率与完成准则.md:25）；"
               "② 判定表合并列与不可行规则要写明说明（判定表测试.md:19–21，合并列用 merged_note 字段、不可行规则用 infeasible=true + infeasible_reason），不可行覆盖项留在清单里扣 T 的是边界值这类。</p>")
    out.append("<table><tr><th>技术 / model_form</th><th>结构化字段</th><th>脚本内部机械校验</th><th>可导出元素与覆盖项对账规则</th><th>实跑场景</th></tr>")
    for row in TECH_SPEC:
        cells = "<td><b>%s</b><br>model_form=%s</td>" % (e(row[0]), e(row[1])) + "".join("<td>%s</td>" % e(x) for x in row[2:])
        out.append("<tr>%s</tr>" % cells)
    out.append("</table>")
    out.append('<div class="note"><b>诚实交代：本原型做了哪些、没做哪些（不藏在脚注里）</b><ul>'
               '<li>7 门模型本体的字段与内部机械校验、以及上表第 4 列写的覆盖项对账规则，<b>全部写了代码并跑了正反例</b>（见 D 组与 B 组）。</li>'
               '<li><b>未做全空间枚举的规则</b>：组合测试「成对测试/单一选择」档位要求的「所有合法 P-V 对组合是否都被选作覆盖项」（全枚举 TCOV 充分性）本次未写进对账（只做了约束 forbid 命中与同参数多值检查）；状态转移的「全状态 / 全转移 / N-switch 路径」档位下覆盖项该引用状态还是路径序列、无效转移怎么列，属于 T4（覆盖档位与 T 口径）的范围，本原型状态转移按转换引用演示。<b>这两项后续若定进契约，同样属于「能脚本检查的一律格式化」交给脚本做的范畴</b>，不留给模型数。</li>'
               '<li>将来出现 7 门之外的新技术：按票 07 原则先扩「技术白名单 + JSON schema + 脚本检查规则」再使用（原型 C4 已验证 7 门外的技术名直接被脚本拒收），不先写自由文本让模型兜底。</li></ul></div>')

    # 2 A 组模型 JSON
    out.append("<h2>2. A 组：8 个模型在 JSON 里的真实长相（Test Model Specification.json 的 models 数组各项）</h2>")
    titles = {
        "TM-1": "状态转移（model_form=状态转移）",
        "TM-2": "判定表（含合并列 R2、不可行规则 R4——R4 不导出覆盖项）",
        "TM-3": "分类树（两层分类与叶子类别）",
        "TM-4": "等价类（stage / kind / condition）",
        "TM-5": "组合（参数取值表 parameters + 约束 constraints）",
        "TM-6": "边界值（区间 classes + 边界 boundaries + 二值方法）",
        "TM-7": "场景（actors / steps / scenarios 动作序列）",
        "TM-8": "边界值（日累计取款限额区间与上下边界——与 TM-6 同属边界值技术、按参数分建的第 2 个模型）",
    }
    for mid in sorted(R["models_json"], key=lambda x: int(x.split("-")[1])):
        out.append("<h3>%s：%s</h3><pre>%s</pre>" % (e(mid), e(titles[mid]), e(R["models_json"][mid])))
    out.append("<h3>覆盖项 trace_refs 示例（以判定表 R1 的覆盖项 TCOV-6 为例）</h3><pre>%s</pre>" % e(R["cov_example"]))
    out.append("<h3>演示用被测源码 src/limit_rules.py（模型边界的来源；审查时由派单给路径供 S5 核对）</h3><pre>%s</pre>" % e(R["src_code"]))

    # B 组
    out.append("<h2>3. B 组：合规基线与导出豁免</h2>")
    out.append(summary_table(R["b_group"]))
    for s in R["b_group"]:
        out.append("<h3>%s %s</h3><p>%s</p>%s" % (e(s["id"]), e(s["title"]), e(s["desc"]), case_block(s)))

    # C 组
    out.append("<h2>4. C 组：模型格式契约检查（形态白名单、字段白名单、必需字段、技术对应）</h2>")
    out.append("<p>这组验证脚本对模型对象本身的格式把关：模型形态必须在 7 值内；模型顶层只允许该形态声明的字段（未声明字段一律报 MODEL-UNKNOWN-FIELD）；必需字段齐全；技术名在 7 门白名单且与模型形态对应。</p>")
    out.append(summary_table(R["c_group"]))
    for s in R["c_group"]:
        out.append("<h3>%s %s</h3><p>%s</p>%s" % (e(s["id"]), e(s["title"]), e(s["desc"]), case_block(s)))

    # D 组
    out.append("<h2>5. D 组：7 门内部机械错误逐门实跑（应全部退 1 抓出）</h2>")
    out.append(summary_table(sorted_d()))
    for s in sorted_d():
        out.append("<h3>%s %s</h3><p>%s</p>%s" % (e(s["id"]), e(s["title"]), e(s["desc"]), case_block(s)))

    # E 组
    out.append("<h2>6. E 组：模型兜底边界实跑——脚本不乱判语义，但把材料备齐</h2>")
    out.append(summary_table(R["e_group"]))
    for s in R["e_group"]:
        out.append("<h3>%s %s</h3><p>%s</p>%s" % (e(s["id"]), e(s["title"]), e(s["desc"]), case_block(s)))

    ex = R["exemption_demo"]
    out.append("<h3>豁免把关实操演示（git 提交 REV-3：新加一条豁免，脚本放行，模型在审查包第 4b 节把关）</h3>")
    out.append("<p>在 REV-2a（%s）之上提交 REV-3（%s）：把引用 T3 的 TCOV-3 的 <code>element_ids</code> 从 <code>[\"T3\"]</code> 改成 <code>[\"T1\"]</code>，并给模型 T3 写上 B2b 那句豁免理由「超时退卡已由场景模型 SC-2 备选流程覆盖」。</p>" % (e(ex["base"][:8]), e(ex["head"][:8])))
    out.append("<p><b>第一步：脚本 check（带 --base）照样退 0</b>——因为 T3 有非空理由、覆盖项对应表也没少行、TCOV-3 引的 T1 真实存在。脚本该查的手续全合格了：</p>" + cmd_block(ex["check"]))
    out.append("<p><b>第二步：主控生成区间审查包，脚本自动备好把关清单（第 4b 节）</b></p>" + cmd_block(ex["cmd"]))
    out.append("<p>下面是审查包第 4b 节<b>真实全文</b>。对照它，模型（S2 判据）一眼能抓出三处问题（脚本全都抓不出）：</p>")
    out.append("<ol>"
               "<li><b>豁免理由是假的</b>：理由声称「SC-2 覆盖了超时退卡」，但下面索引表里 <code>TCOV-25</code> 写着 <code>场景 SC-2（备选场景）：密码错误退卡</code>——SC-2 测的是密码错误，根本不包含超时事件。</li>"
               "<li><b>豁免后无人再测 T3</b>：索引表里已没有任何一条覆盖项引用 <code>TM-1:T3</code>（唯一原本测它的 <code>TCOV-3</code> 也被改去引 T1 了），「已验证超时退卡回待机」这个行为在整套方案里彻底漏测。</li>"
               "<li><b>顺带抓出 TCOV-3 文不对题</b>：索引表里 <code>TCOV-3</code> 的描述还写着「转换 T3：已验证超时退卡回待机」，但 <code>trace_refs</code> 却指向 <code>TM-1:T1</code>——描述与引用元素不一致（这属于 S6 追溯业务一致性判据审的范围）。</li></ol>")
    out.append("<pre>%s</pre>" % e(ex["sec4b"]))
    out.append("<details><summary>展开查看这份豁免审查包完整内容（packet-exemption.md）</summary><pre>%s</pre></details>" % e(ex["packet_text"]))

    e3 = R["e3_info"]
    out.append("<h3>E3 只改被测源码、不改模型 JSON：脚本 check 放行（不读源码判数值），审查包列出源码路径但不自动拉未改模型</h3>")
    out.append("<p>git 提交：BASE（<code>%s</code>，源码 SINGLE_LIMIT=50000）→ REV-1（<code>%s</code>，只改 src/limit_rules.py 把 SINGLE_LIMIT 改成 80000，六份 JSON 一个字未动，模型 TM-6 的区间上限仍写 %s）。</p>"
               % (e3["base"][:8], e3["head"][:8], e(e3["tm6_max"])))
    out.append("<p><b>第一步：直接跑 check</b>——脚本只查 JSON 自洽，不读源码判数值，所以 JSON 内部自洽就退 0：</p>" + cmd_block(e3["check"]))
    out.append("<p><b>第二步：生成 BASE..REV-1 审查包</b>（传入 <code>--src-dir src/limit_rules.py</code> 模拟派单的「测试项源码路径」）：</p>" + cmd_block(e3["cmd"]))
    out.append("<p>审查包第 2 节「送审范围」真实内容——注意新增、改动都是 0，<b>没有任何模型被自动拉进来</b>（第 5 节里是否含 TM-6：%s）：</p><pre>%s</pre>"
               % ("含" if e3["tm6_in_sec5"] else "不含（未自动拉入）", e(e3["sec2"])))
    out.append("<h3>审查包第 5b 节（测试项源码路径）与 HEAD 源码真实内容（供审查模型按路径核对 S5）</h3>")
    out.append("<pre>## 5b.%s</pre><pre>%s</pre>" % (e(e3["sec5b"]), e(e3["src_code_head"])))
    out.append('<div class="note"><b>这正好如实展示了当前契约的边界</b>：模型 JSON 只存 7 门结构字段、不存来源文件路径，所以「只改了源码、没改 JSON」时脚本不会自动把 TM-6 拉进送审范围（上面第 5 节确实没带 TM-6）。'
               '源码路径已经由派单给到子代理（第 5b 节），S5 有能力核对「源码 80000 vs 模型 %s」；但 TM-6 会不会被列进本轮审查范围，取决于「依据/源码变更时连带审哪些模型」的规则——这正是留给票 03/04 定的事，原型不在这里私自定义。</div>' % e(e3["tm6_max"]))
    out.append("<details><summary>展开查看 E3 完整审查包（packet-source-change.md）</summary><pre>%s</pre></details>" % e(e3["packet_text"]))

    # F 组 git 版本链
    f = R["f_checks"]
    shas = R["f_shas"]
    out.append("<h2>7. F 组：git 版本链——增量、复检、全量与 DEC 旧条只增不改</h2>")
    out.append("<p>沙盒 git 仓库提交链（六份 JSON 在仓库的 <code>design-out/</code> 子目录下）：</p>"
               "<ol>"
               "<li><code>START</code>（%s）：只有 README 的需求起点（测试全量审查的起点）。</li>"
               "<li><code>BASE</code>（%s）：第 5 步末初稿（本原型基线六份 JSON，check 通过）。</li>"
               "<li><code>REV-1</code>（%s）：改 T2 guard 为「卡有效且未过期」，并新增判定表规则 R5 及其一对一覆盖项、用例与 TP 排入（第 6 步第 1 轮送审点）。</li>"
               "<li><code>REV-2a</code>（%s）：复检修订——只新增 DEC-5，不改旧模型决策（复检送审点）。</li>"
               "<li><code>REV-2b</code>（%s）：违规改动——篡改旧 DEC-2、DEC-3 的文字（编号保持连号）。</li>"
               "<li><code>REV-2c</code>（%s）：进一步删掉旧 DEC-4。</li>"
               "</ol>" % tuple(e(shas[k][:8]) for k in ("start", "base", "rev1", "rev2a", "rev2b", "rev2c")))

    out.append("<h3>7.1 脚本基准比对（--base）实测</h3>")
    out.append("<table><tr><th>场景</th><th>退出码</th><th>说明</th></tr>")
    f_rows = [
        ("f1", "在 REV-2a 上 check --base START（START 里还没有六份 JSON）", "BASE 中无 Decision Basis.json → 按票 07 跳过旧条比对并打印说明，其余检查照跑，退 0。"),
        ("f2", "在 REV-2a 上 check --base REV-1（复检：只新增 DEC-5）", "git show REV-1 取出 3 条旧模型决策逐条比对五栏，都没动 → 通过（DEC 新增允许），退 0。"),
        ("f3_mod_base", "在 REV-2b 上 check --base REV-1（篡改了 DEC-2、DEC-3 文字）", "脚本从 git 基准比出两条旧 DEC 被改（报 DEC-MOD），退 1。"),
        ("f3_mod_nobase", "同一目录（REV-2b）不带 --base 跑 check", "当前文件自洽、编号连号、旧条比对因没给基线未启用 → 退 0。证明「旧条只增不改」是靠 git 版本链基准实现的。"),
        ("f3_del_base", "在 REV-2c 上 check --base REV-1（删了旧 DEC-4）", "报 DEC-DEL（旧条被删）；同时删了中间编号触发 DEC-GAP 连号检查（两条机械规则同时生效），退 1。"),
    ]
    for k, label, note in f_rows:
        out.append("<tr><td>%s</td><td>退出码 %d</td><td>%s</td></tr>" % (e(label), f[k]["exit"], e(note)))
    out.append("</table>")
    for k in ("f1", "f2", "f3_mod_base", "f3_mod_nobase", "f3_del_base"):
        out.append("<details><summary>展开查看命令与完整输出：%s</summary>%s</details>" % (e(f_rows[[x[0] for x in f_rows].index(k)][1]), cmd_block(f[k])))

    out.append("<h3>7.2 三个区间的审查包（增量 / 复检 / 全量）</h3>")
    out.append("<table><tr><th>包</th><th>git 区间</th><th>用途</th><th>规模（真实）</th></tr>")
    pk_meta = [
        ("round1", "BASE..REV-1", "首轮送审：第 5 步末初稿之后的改动", "增量包"),
        ("round2", "REV-1..REV-2a", "复检送审：FIX_BASE=上一轮审查看到的 HEAD 之后的改动", "复检增量包"),
        ("full", "START..REV-2a", "全量审查：从需求起点到当前 HEAD 的 git 区间（整个 skill 全量也走 git 区间）", "全量包"),
    ]
    for tag, rng, purpose, label in pk_meta:
        p = R["packets"][tag]
        first_line = p["cmd"]["out"].splitlines()[0]
        out.append("<tr><td>%s</td><td><code>%s</code></td><td>%s</td><td>%s</td></tr>" % (label, e(rng), e(purpose), e(first_line)))
    out.append("</table>")
    for tag, label in (("round1", "首轮增量包"), ("round2", "复检增量包"), ("full", "全量包")):
        p = R["packets"][tag]
        out.append("<h4 style='margin-bottom:4px'>%s（区间 %s..%s）——第 2、3、4 节摘录</h4>" % (e(label), p["base"][:8], p["head"][:8]))
        out.append(cmd_block(p["cmd"]))
        out.append("<pre>## 2. 送审范围\n%s\n\n## 3. 模型字段级变更明细%s\n\n## 4. 因模型元素改动而波及的未改覆盖项\n%s</pre>" % (e(p["sec2"]), e(p["sec3"]), e(p["sec4"])))
        out.append("<details><summary>展开查看 %s 完整审查包</summary><pre>%s</pre></details>" % (e(label), e(p["text"])))

    out.append('<div class="note"><b>实跑观察到的一个下游口径问题（如实交代，不在 T1 里私自定义）</b>：首轮增量包 <code>BASE..REV-1</code> 第 2 节里「变更条目直接引用的未改旧条目」有 25 个。'
               '原因是新增规则 R5 带了一条新 TC，导致排该 TC 的规程 <code>TP-1</code> 成为「改动条目」；而当前对「直接引用」的算法把 TP-1 的 <code>ordered_tc_refs</code> 里所有旧 TC 编号都算成了被引用旧条目。'
               '这是审查范围裁剪规则（执行顺序列表里的引用算不算「需要一并送审理解的依赖」）的问题，归审查流程相关票（票 03/05）定，本原型没有手工掩盖这个输出，原样展示。</div>')

    # G rules 全文
    out.append("<h2>8. G 组：脚本 --rules 机械规则全清单（全文）</h2>")
    out.append("<p>把这份清单和第 0 节的 S1–S6 判据放在一起看，就是「脚本管格式与规则自洽、模型管语义成立」的完整职责表。</p>")
    out.append("<pre>%s</pre>" % e(R["rules_text"]))

    # 基线六份 JSON 折叠
    out.append("<h2>9. 附：基线六份 JSON 源文件全文（sample-output/ 下也已落盘）</h2>")
    for k, txt in R["base_jsons"].items():
        out.append("<details><summary>%s</summary><pre>%s</pre></details>" % (e(k), e(txt)))

    out.append("<h2>10. 拍板进度与待拍项</h2>")
    out.append('<div class="good"><b>已拍定（用户拍板，已落进本原型重跑）</b>：<br>'
               '1）模型本体按 7 门技术结构存储：<code>model_form</code> 限 7 值白名单（状态转移、判定表、分类树、等价类、组合、边界值、场景），并与 <code>strategy.techniques</code>（7 门技术白名单）对应；<br>'
               '2）模型顶层按 <code>model_form</code> 执行<b>字段白名单</b>：只允许公共字段（id、english_name、goal、risk_level、strategy、model_form）加该形态声明的结构字段（组合另含可选 base_values），任何未声明字段一律报 <code>MODEL-UNKNOWN-FIELD</code> 退 1（C2、C6 实跑），不设历史字段黑名单；<br>'
               '3）模型 JSON 不存来源文件路径字段；「依据 → 模型」追溯沿用现行模板原有的 <code>model_trace</code> 表；模型数值与源码的一致性核对走派单已有的「测试项源码路径」（审查包第 5b 节列出路径供 S5 自行读取），「只改源码/依据未改 JSON 时连带审哪些模型」归票 03/04 定。</div>')
    out.append('<div class="note"><b>仍待拍（请确认）</b>：<br>'
               'A. T1 模型本体主体：第 3 节所列 7 门结构字段与内部机械校验规则全部进 check_docs.py；模型 → 覆盖项追溯与对账沿用 <code>trace_refs</code>（及判定表不可行规则不导出、可行规则与等价类一对一、组合约束 forbid 机械判定）；<br>'
               'B. 模型元素不导出与豁免把关：<code>excluded_reason</code> 挂在不被引用的可导出元素上记豁免理由（脚本查非空与一对一禁豁免，审查包第 4b 节按 git 区间列新增/改理由豁免清单与全量覆盖项索引），模型按 S2 三问把关理由是否成立。<br>'
               '（以上确认后，S1–S6 具体判据编号与措辞交票 08/09 校订；状态转移路径档引用方式与组合各档位全空间充分性留后续子问题定，同样归脚本机械检查。）</div>')

    out.append("</body></html>")
    doc = "\n".join(out)
    n = [0]

    def _fix_h2(m):
        n[0] += 1
        t = re.sub(r"^\d+\.\s*", "", m.group(2))
        id_attr = ' id="%s"' % m.group(1) if m.group(1) else ""
        return "<h2%s>%d. %s</h2>" % (id_attr, n[0], t)

    doc = re.sub(r'<h2(?: id="([^"]*)")?>(.*?)</h2>', _fix_h2, doc)
    (BASE / "prototype.html").write_text(doc, encoding="utf-8")


def build_md():
    L = ["# T1 原型：7 门全结构化模型契约（按票 07 划清脚本与模型职责）", "",
         "与 `prototype.html` 同源（HTML 版排版更适合阅读）。所有退出码、报错、git diff、审查包均由 `build_demo.py` 调 `proto_full.py` 真实跑出。",
         "重跑：在本目录执行 `python build_demo.py && python render_steps.py`。", "",
         "## 0. 职责划分总览", "",
         "- **脚本（check）**：6 份 JSON 存在与语法；model_form 7 值白名单与 7 门 techniques 白名单及对应；模型顶层按 model_form 执行字段白名单（未声明字段报 MODEL-UNKNOWN-FIELD）；必需字段齐全；7 门各自结构/值域/内部规则机械校验；trace_refs 闭合与导出对账（判定表不可行规则禁导出、可行规则/等价类一对一、组合 forbid 约束）；覆盖率算 T 扣不可行判 N==T；对应表与不可行字段结构；DEC 连号与 `--base` 旧条五栏比对。",
         "- **模型兜底（语义判据 S1–S6，内嵌审查包第 7 节）**：S1 不可行理由是否成立；S2 不导出豁免理由是否成立（三问，配合审查包第 4b 节）；S3 建模是否抓准需求与风险；S4 预期与依据一致且能判覆盖项；S5 模型数值/口径与测试依据及测试项源码一致（按审查包第 5b 节列出的测试项源码路径自行读取核对）；S6 trace_refs 业务对应与 merged_note 说明是否准确。",
         "", "```text", R["sem_text"], "```"]
    L.append(field_dict_md())
    L += ["", "## 1. 7 门结构规格与实跑状态（全部已接入并实跑）"]
    L.append("| 技术 | model_form | 字段 | 机械校验 | 覆盖项规则 | 实跑 |")
    L.append("|---|---|---|---|---|---|")
    for row in TECH_SPEC:
        L.append("|" + "|".join(x.replace("|", "/") for x in row) + "|")

    L.append("\n未做全空间枚举与后续 T4 边界说明（同 HTML 第 1 节黄框）：组合成对/单一选择档的全空间覆盖项充分性、状态转移全状态/全转移/N-switch 档引用方式留后续子问题，若定进契约同样归脚本做；7 门之外新技术先扩白名单+schema+脚本规则再进文档（C4 已验证拦截）。")

    L.append("\n## 2. 8 个模型的真实 JSON")
    for mid in sorted(R["models_json"], key=lambda x: int(x.split("-")[1])):
        L += ["\n### " + mid, "```json", R["models_json"][mid], "```"]

    def md_group(title, items):
        L.append("\n## " + title)
        for s in items:
            L.append("\n### %s %s\n%s" % (s["id"], s["title"], s["desc"]))
            L.append("- 命令：`%s`，期望退出码 %d，实跑 %d\n```text\n%s\n```" % (s["r"]["cmd"], s["expect_exit"], s["r"]["exit"], s["r"]["out"]))
            L.append("> " + s["note"])

    md_group("3. B 组：基线与豁免", R["b_group"])
    md_group("4. C 组：模型格式契约检查（形态、字段白名单、必需字段、技术对应）", R["c_group"])
    md_group("5. D 组：7 门内部错误逐门实跑", sorted_d())
    md_group("6. E 组：模型兜底边界（脚本放行语义项）", R["e_group"])

    ex = R["exemption_demo"]
    L.append("\n### 豁免把关实操演示（REV-2a..REV-3：脚本 check 放行，审查包第 4b 节交模型把关）")
    L.append("check 输出（退 %d，手续全过）：\n```text\n%s\n```" % (ex["check"]["exit"], ex["check"]["out"]))
    L.append("模型 S2 据下表能抓出三处脚本抓不到的问题：① 豁免理由说 SC-2 覆盖超时，但 TCOV-25 显示 SC-2 是密码错误退卡；② 已无任何覆盖项引用 TM-1:T3，超时退卡彻底漏测；③ TCOV-3 描述还写 T3、trace_refs 却指 TM-1:T1（文不对题）。")
    L.append("审查包第 4b 节真实全文：\n```text\n%s\n```" % ex["sec4b"])

    e3 = R["e3_info"]
    L.append("\n### E3 只改源码未改 JSON：check 放行（不读源码判数值），审查包列源码路径但不自动拉未改模型")
    L.append("check 输出（退 %d）：\n```text\n%s\n```" % (e3["check"]["exit"], e3["check"]["out"]))
    L.append("审查包命令：\n```text\n%s\n```\n第 2 节：\n```text\n%s\n```" % (e3["cmd"]["out"], e3["sec2"]))
    L.append("第 5 节是否含未改模型 TM-6：%s；TM-8：%s" % ("含" if e3["tm6_in_sec5"] else "不含（未自动拉入）", "含" if e3["tm8_in_sec5"] else "不含（未自动拉入）"))
    L.append("第 5b 节（测试项源码路径）：\n```text\n%s\n```" % e3["sec5b"])
    L.append("HEAD 源码内容（源码 SINGLE_LIMIT 已为 80000，模型 TM-6 上限仍为 %s）：\n```python\n%s\n```" % (e3["tm6_max"], e3["src_code_head"]))
    L.append("\n### 拍板进度\n- 已拍：model_form 限 7 门；模型顶层按 model_form 做字段白名单（未声明字段报 MODEL-UNKNOWN-FIELD）；模型不存来源路径字段，model_trace 保留为现行「依据 → 模型」表；源码核对用派单测试项源码路径（第 5b 节列路径）；只改源码未改 JSON 的连带范围归票 03/04。\n- 待拍：T1 主体其余确认（7 门 schema 与内部机械规则、trace_refs 追溯对账）与导出豁免把关约定（excluded_reason + 审查包第 4b 节 + S2 三问）。")

    L.append("\n## 7. F 组：git 版本链与 DEC 基准比对")
    for k, r in R["f_checks"].items():
        L.append("- %s：退出码 %d，命令 `%s`\n```text\n%s\n```" % (k, r["exit"], r["cmd"], r["out"]))
    for tag, label in (("round1", "首轮增量包 BASE..REV-1"), ("round2", "复检包 REV-1..REV-2a"), ("full", "全量包 START..REV-2a")):
        p = R["packets"][tag]
        L.append("\n### %s\n%s\n```text\n## 2. 送审范围\n%s\n## 3.\n%s\n## 4.\n%s\n```" % (label, p["cmd"]["out"], p["sec2"], p["sec3"], p["sec4"]))

    L.append("\n## 8. rules 全文\n```text\n" + R["rules_text"] + "\n```")
    (BASE / "prototype.md").write_text("\n".join(L) + "\n", encoding="utf-8")


if __name__ == "__main__":
    build_html()
    build_md()
    print("已生成 prototype.html 与 prototype.md")
