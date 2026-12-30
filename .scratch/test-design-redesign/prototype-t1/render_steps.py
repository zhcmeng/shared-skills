"""把 records.json 渲染成静态 prototype.html 与 prototype.md（三方案对照：v2 / v3 / v4，无操作按钮，仅 details 辅助折叠）。

在 prototype-t1/ 下运行：python render_steps.py
"""
import html
import json
from pathlib import Path

BASE = Path(__file__).resolve().parent
R = json.loads((BASE / "records.json").read_text(encoding="utf-8"))

TECH_TABLE = [
    ("状态转移测试", "状态转移", "states[]；transitions[{id, from, event, guard, to, action}]",
     "from/to ∈ states；event/action 非空；同一 (from, event, guard) 不重复", "已接入并实跑（方案 3、方案 4 结构分支）"),
    ("判定表测试", "判定表", "condition_stubs[{id, name, values[]}]；action_stubs[{id, name}]；rules[{id, conditions{桩id:取值}, actions{桩id:Y/N/-}, is_infeasible_rule, infeasible_reason}]",
     "条件键集合=条件桩集合、取值 ∈ values ∪ {-}；动作取值普通规则只能 Y/N（不可行规则可用 -）；条件组合字典不重复；is_infeasible_rule=true 时 infeasible_reason 非空", "已接入并实跑（方案 3、方案 4 结构分支）"),
    ("分类树方法", "分类树", "tree（递归 {id, label, children[]}，叶子 children 为空）",
     "节点 id 非空且唯一、label 非空；同一父节点下子节点 label 不重复；覆盖项取叶子组合（trace_refs 一次写多个叶子 id）", "已接入并实跑（方案 3、方案 4 结构分支）"),
    ("外部引用（直接引用已有工作产品，如源代码）", "外部引用", "source_kind='reference' + source_ref='相对产出目录的文件路径'；elements_index[{id, label}]",
     "source_ref 文件存在；source_kind 与 model_form 匹配；索引 label 非空；外部文件内容与索引文字是否一致交第 6 步语义判据", "已接入并实跑（三方案都有 source_ref 检查）"),
    ("组合测试", "组合测试（设计草案，未接入）", "factors[{id, name, levels[]}]；constraints[]（约束文字）；combinations[{id, combo{因素id:水平}}]",
     "（选方案 3 或方案 4 需补齐）组合里的键集合=因素 id 集合、取值 ∈ 该因素 levels；组合行不重复；constraints 与不可行规则的关系交语义判据", "未接入运行，只列字段设计草案"),
    ("等价类划分", "等价类划分（设计草案，未接入）", "partitions[{input_id, input_name, classes[{id, label, kind('有效'|'无效'), condition_text}]}]",
     "（选方案 3 或方案 4 需补齐）每个 input_id 下类别 id 不重复、label 非空、kind ∈ {有效, 无效}；condition_text 非空；同一输入划分的有效性逻辑交语义判据", "未接入运行，只列字段设计草案"),
    ("边界值分析", "边界值分析（设计草案，未接入）", "boundaries[{input_id, input_name, min, max, points[{id, role('min-1'|'min'|'min+1'|'nominal'|'max-1'|'max'|'max+1'), value}]}]",
     "（选方案 3 或方案 4 需补齐）point role 取值在七值内、同一 input_id 下 role 不重复；数值可比较时核对 min-1 < min < min+1 等算术关系", "未接入运行，只列字段设计草案"),
    ("场景测试", "场景测试（设计草案，未接入）", "actors[]；scenario_steps[{id, step_no, actor, action, expected_event}]；flow_kind('基本流'|'备选流')",
     "（选方案 3 或方案 4 需补齐）step_no 在同一 flow_kind 内从 1 连号；actor 在 actors 内；action/expected_event 非空；跨系统混合片段可改走方案 4 的「自定义」分支", "未接入运行，只列字段设计草案（方案 4 还可用自定义分支表达此类）"),
]

CSS = """
body { font-family: "Microsoft YaHei", "Segoe UI", sans-serif; margin: 20px; color: #1f2328; line-height: 1.55; }
h1 { font-size: 22px; } h2 { font-size: 18px; margin-top: 32px; border-bottom: 2px solid #d0d7de; padding-bottom: 4px; }
h3 { font-size: 15px; margin-bottom: 6px; }
table { border-collapse: collapse; width: 100%; margin: 10px 0; font-size: 13px; }
th, td { border: 1px solid #d0d7de; padding: 6px 8px; vertical-align: top; text-align: left; }
th { background: #f6f8fa; }
.pair { display: grid; grid-template-columns: repeat(auto-fit, minmax(310px, 1fr)); gap: 12px; margin: 8px 0 16px; }
.col { border: 1px solid #d0d7de; border-radius: 6px; padding: 10px; background: #fff; min-width: 0; }
.col.v2 { border-top: 4px solid #bf8700; }
.col.v3 { border-top: 4px solid #1f6feb; }
.col.v4 { border-top: 4px solid #1a7f37; }
pre { background: #f6f8fa; padding: 8px; border-radius: 4px; overflow-x: auto; font-size: 12px; white-space: pre-wrap; word-break: break-word; margin: 4px 0 8px; }
.badge { display: inline-block; padding: 1px 8px; border-radius: 10px; font-size: 12px; font-weight: bold; margin-left: 6px; }
.b0 { background: #dafbe1; color: #116329; }
.b1 { background: #ffebe9; color: #a40e26; }
.note { background: #fff8c5; border-left: 4px solid #d4a72c; padding: 8px 12px; margin: 10px 0; font-size: 13px; }
.good { background: #dafbe1; border-left: 4px solid #1a7f37; padding: 8px 12px; margin: 10px 0; font-size: 13px; }
.meta { color: #57606a; font-size: 12px; }
code { background: #eff1f3; padding: 1px 4px; border-radius: 3px; font-size: 12px; }
"""


def e(s):
    return html.escape(str(s), quote=True)


def exit_badge(code):
    return '<span class="badge %s">退出码 %s</span>' % ("b0" if code == 0 else "b1", code)


def cmd_block(r):
    return '<div class="meta">命令：<code>%s</code> %s</div><pre>%s</pre>' % (e(r["cmd"]), exit_badge(r["exit"]), e(r["out"]))


def cols_html(items):
    body = "".join('<div class="col %s"><h3>%s</h3>%s</div>' % (cls, e(title), content) for cls, title, content in items)
    return '<div class="pair">%s</div>' % body


def pair_html(left_title, left_body, right_title, right_body, cls_l="v2", cls_r="v3"):
    return cols_html([(cls_l, left_title, left_body), (cls_r, right_title, right_body)])


def tri_runs(s):
    return cols_html([
        ("v2", "方案 2（通用 elements）", cmd_block(s["v2"])),
        ("v3", "方案 3（按技术结构）", cmd_block(s["v3"])),
        ("v4", "方案 4（混合分支）", cmd_block(s["v4"])),
    ])


def build_html():
    out = ["<!DOCTYPE html>", '<html lang="zh-CN"><head><meta charset="utf-8">',
           "<title>T1 模型本体对比：方案 2 vs 方案 3 vs 方案 4（两全混合）</title>", "<style>%s</style></head><body>" % CSS]
    out.append("<h1>T1 原型对比：测试模型（TM）本体怎么存——方案 2、方案 3，以及两全混合方案 4</h1>")
    out.append("<p>本页回答票 02 的 T1 子问题。所有数字、退出码、git diff 和审查包文本都由脚本真实跑出。"
               "重跑：在 <code>.scratch/test-design-redesign/prototype-t1/</code> 下执行 <code>python build_demo.py</code> 和 <code>python render_steps.py</code>。页面纯静态，没有按钮。</p>")
    out.append('<div class="good"><b>结论先说</b>：有接近两全的方案，但「两全」是指<b>不同模型各走合适的分支</b>，不是「同一段自由文字既随便写、又让脚本自动查出里面的逻辑错误」。'
               '方案 4 把方案 3 的结构化分支（拿到内部机械校验 + 单行字段 diff）与方案 2 的自由 <code>elements</code> 分支（留作有理由的自定义兜底）放在同一套格式里，'
               '本原型实测：标准模型上方案 4 与方案 3 一样把 C1–C7 七个内部错误全抓出来（全退 1）、git diff 只动改的那一行；遇到 7 门技术结构装不下的模型（TM-5 跨三方异步冲正片段）时，方案 4 用 <code>model_form="自定义"</code> 正常收（退 0）而方案 3 拒收（退 1）。'
               '代价与边界也如实跑了出来：自定义分支里的文字矛盾脚本照样查不到（F4 退 0），自定义片段的 diff 仍是整条文字替换（见 D2）。</div>')

    out.append('<div class="note"><b>三个方案完全相同的部分</b>：六个 JSON 源文件（沿用旧英文名改 <code>.json</code>，不产 .md）；模型公共字段（id、english_name、goal、risk_level、strategy、source_kind、source_ref）；'
               "覆盖项用 <code>trace_refs: [{tm_ref, element_ids}]</code> 指模型元素；元素不被引用时必须写非空 <code>excluded_reason</code>（脚本查非空并列豁免清单，理由交语义判据）；"
               "覆盖率 T（扣不可行）与 N 判 <code>N == T</code>；git 版本链审查包（<code>BASE..HEAD</code>，条目与引用源码内容取自 <code>git show HEAD:...</code>）。</div>")

    out.append("<table><tr><th>候选</th><th>模型本体字段</th><th>模型内部机械校验</th><th>遇到 7 门结构装不下的模型</th></tr>"
               "<tr><td><b>方案 2</b></td><td>统一 <code>elements[{id, detail, excluded_reason?}]</code> + <code>notes</code>；detail 是自由文字</td><td>不做（只查 detail 非空）</td><td>直接放进 elements 自由写（但没有理由字段约束为什么不用结构）</td></tr>"
               "<tr><td><b>方案 3</b></td><td>按 <code>model_form</code> 取技术结构（状态转移/判定表/分类树）或外部引用（<code>source_ref</code> + <code>elements_index</code>）</td><td>按结构逐字段查（C1–C7 全抓）</td><td>白名单只收 4 种 model_form，其它直接报 MODEL-FORM 拒收（见 F1）</td></tr>"
               "<tr><td><b>方案 4（两全混合）</b></td><td>model_form 多一个「自定义」取值：选前三种走方案 3 结构字段；选「外部引用」走 source_ref；选「自定义」走 elements[{id, detail}] 但必须带 <code>custom_form_reason</code>；三种都可选带模型级 <code>notes</code></td><td>结构分支全跑方案 3 校验，另加 MODEL-TECH-MATCH（model_form 与 strategy.techniques 对应）；自定义分支不解析 detail 文字，但强制 custom_form_reason 非空并在报告单列交语义审</td><td>用「自定义」分支正常表达，理由非空才给过，理由与自定义模型清单交第 6 步语义审查</td></tr></table>")

    # 0 速览
    out.append("<h2>0. 一页速览（全部来自下方实跑结果）</h2>")
    out.append("<table><tr><th>对比维度 / 场景</th><th>方案 2</th><th>方案 3</th><th>方案 4（两全混合）</th></tr>")
    for s in R["c_group"]:
        v3_first_err = next((ln for ln in s["v3"]["out"].splitlines() if ln.startswith("- [")), "")
        code = v3_first_err.split("]")[0][3:]
        out.append("<tr><td>%s：%s</td><td>退 %d（漏抓）</td><td>退 %d（%s）</td><td>退 %d（%s，与方案 3 相同）</td></tr>" % (
            e(s["id"]), e(s["title"]), s["v2"]["exit"], s["v3"]["exit"], e(code), s["v4"]["exit"], e(code)))
    g2, g3, g4 = R["git_info"]["v2"], R["git_info"]["v3"], R["git_info"]["v4"]
    out.append("<tr><td>只改 T2 守护条件的 git diff（D 组）</td><td>整行 detail 替换</td><td>只有 guard 一行变</td><td>只有 guard 一行变（与方案 3 相同）</td></tr>")
    out.append("<tr><td>混合模型 TM-5（自定义）能否存（F1）</td><td>能存（退 %d），但无理由清单要求</td><td>拒收（退 %d，MODEL-FORM）</td><td>能存（退 %d），强制理由并列清单交语义审</td></tr>" % (
        R["f_group"][0]["v2"]["exit"], R["f_group"][0]["v3"]["exit"], R["f_group"][0]["v4"]["exit"]))
    out.append("<tr><td>自定义模型没写理由 custom_form_reason（F2）</td><td>不管（退 %d）</td><td>本就拒收自定义（退 %d）</td><td>拦下（退 %d，MODEL-CUSTOM-REASON）</td></tr>" % (
        R["f_group"][1]["v2"]["exit"], R["f_group"][1]["v3"]["exit"], R["f_group"][1]["v4"]["exit"]))
    out.append("<tr><td>外部源码值变了、索引文字没改（C8）</td><td>抓不到（退 %d）</td><td>抓不到（退 %d）</td><td>抓不到（退 %d）</td></tr>" % (
        R["c8"]["v2"]["exit"], R["c8"]["v3"]["exit"], R["c8"]["v4"]["exit"]))
    out.append("<tr><td>自定义片段 detail 文字自相矛盾（F4）</td><td>抓不到（退 %d）</td><td>无自由文字分支（模型进不来）</td><td>同样抓不到（退 %d）——两全方案的真实边界</td></tr>" % (
        R["f_group"][3]["v2"]["exit"], R["f_group"][3]["v4"]["exit"]))
    out.append("</table>")

    # 1 方案 4 专节：设计规则 + F 组 + D2
    out.append("<h2>1. 方案 4（两全混合）的规则与专测场景（F 组、D2 组）</h2>")
    out.append("<h3>方案 4 的三条硬约束（防止「两全」退化成「随便写」）</h3>"
               "<ol>"
               "<li><b>每个模型只走一个分支</b>，由 <code>model_form</code> 决定：状态转移 / 判定表 / 分类树 / 外部引用 / 自定义 五选一。走结构分支时元素就是 transitions/rules/tree/elements_index，<b>不再另写一份重复的 detail 字符串</b>（避免双份真相）。结构分支额外校验 <code>MODEL-TECH-MATCH</code>：model_form 必须和 strategy.techniques 里选的技术对得上。</li>"
               "<li><b>自定义分支不是免费的</b>：必须写非空 <code>custom_form_reason</code>（为什么标准技术结构与外部引用放不下），否则 <code>check</code> 直接退 1；凡用了自定义的模型，脚本在报告里单列「自定义形态模型清单 + 理由」交第 6 步语义判据审（审「这理由是不是为了逃避结构化而编的」），同时照常做元素 id 唯一、trace_refs 闭合与导出对账。</li>"
               "<li><b>模型级 <code>notes</code> 只放背景补充</b>：不重复本体字段里已有的事实，不算模型元素、不要求被 TCOV 引用（这样备注不会被导出对账误伤）。</li>"
               "</ol>")
    out.append("<h3>自定义模型 TM-5 在方案 4 里的真实 JSON（同一份 TM-5 对象也原样放进了 F 组的方案 2 输入里）</h3>")
    out.append("<pre>%s</pre>" % e(R["tm5_v4_json"]))
    out.append("<h3>方案 4 里模型级 notes 示例（TM-1）</h3><pre>%s</pre>" % e(R["tm1_v4_notes"]))
    out.append("<p>F 组公平性说明：每个 F 场景中，三个方案读到的 <b>TM-5 对象、model_trace、覆盖项/用例/规程/数据/环境/DEC 五份 JSON 内容完全相同</b>；TM-1～TM-4 各用各的原生表示（方案 2 用 elements，方案 3/4 用结构字段），避免拿「对方缺某个格式键」这种无关报错干扰对比。</p>")

    for s in R["f_group"]:
        out.append("<h3>%s %s</h3><p>%s</p>" % (e(s["id"]), e(s["title"]), e(s["desc"])))
        out.append(tri_runs(s))
        if "v4_second" in s:
            tag2, r2 = s["v4_second"]
            out.append("<p>方案 4 第二次运行（补上 excluded_reason 后）：</p>" + cmd_block(r2))
        out.append('<div class="note">%s</div>' % e(s["note"]))

    gv = R["git_v4_info"]
    out.append("<h3>D2：方案 4 在同一个提交里同时改「结构字段」和「自定义 detail」，看真实 git diff 与审查包</h3>")
    out.append("<p>仓库 <code>sandbox/git-v4-mixed</code> 的初稿 BASE 同时含 TM-1（结构模型）和 TM-5（自定义模型）。同一笔提交 REV-1 改两处：TM-1 的 T2 guard 改为「卡有效且未过期」，TM-5 的 S2 detail 里「冲正超时未收到核心确认」改为「冲正超过 30 秒未收到核心确认」。这是真实 <code>git diff -U1</code> 输出：</p>")
    out.append("<pre>%s</pre>" % e(gv["diff"]))
    out.append("<p>审查包第 3 节与第 4 节真实内容（一个包里同时有两种粒度）：</p>")
    out.append(pair_html("第 3 节：字段级变更明细", "<pre>%s</pre>" % e(gv["sec3"]),
                         "第 4 节：被波及的覆盖项", "<pre>%s</pre>" % e(gv["sec4"]), cls_l="v4", cls_r="v4"))
    out.append("<details><summary>展开查看 D2 完整审查包（packet-v4-mixed.md）</summary><pre>%s</pre></details>" % e(gv["packet_text"]))
    out.append('<div class="note"><b>这张 diff 图把「两全」和「不能两全」同时摆清楚了</b>：结构分支（上面 TM-1）diff 干净到只改 guard 一行；自定义分支（下面 TM-5）仍是整条 detail 替换。方案 4 保证的是<b>能用标准结构的模型全部走结构分支、拿到全部机械保护；标准结构实在装不下的模型有合法去处</b>，而不是承诺自由文字也有字段级 diff。</div>')

    # A 组
    out.append("<h2>2. A 组：TM-1～TM-4 四个模型的 JSON 长相（方案 2 与方案 3；方案 4 的结构分支 JSON 与方案 3 相同）</h2>")
    out.append("<p>样本是同一个 ATM 取款例子。方案 2 的 JSON 由脚本从方案 3 的结构确定性转换生成，保证两边业务内容对应。方案 4 在这四个模型上的字段与方案 3 完全一致（另外允许带 notes，示例见第 1 节）。</p>")
    for mp in R["model_pairs"]:
        out.append("<h3>%s：%s</h3><p>%s</p>" % (e(mp["id"]), e(mp["title"]), e(mp["desc"])))
        out.append(pair_html("方案 2（elements + notes）", "<pre>%s</pre>" % e(mp["v2_json"]),
                             "方案 3 / 方案 4 结构分支", "<pre>%s</pre>" % e(mp["v3_json"]), cls_r="v4"))
    out.append("<h3>覆盖项怎么引用模型元素：trace_refs（三方案相同）</h3>")
    for ts in R["trace_samples"]:
        out.append("<p>%s</p><pre>%s</pre>" % (e(ts["label"]), e(ts["json"])))
    out.append("<h3>外部引用的源码文件：src/limit_rules.py</h3><pre>%s</pre>" % e(R["src_code"]))

    # B 组
    out.append("<h2>3. B 组：三方案共同具备的能力</h2>")
    for s in R["b_group"]:
        out.append("<h3>%s %s</h3><p>%s</p>" % (e(s["id"]), e(s["title"]), e(s["desc"])))
        if isinstance(s["v2"], dict):
            out.append(tri_runs(s))
        else:
            items = []
            for v, label in (("v2", "方案 2"), ("v3", "方案 3"), ("v4", "方案 4")):
                body = "".join("<p>第 %d 次运行：</p>%s" % (i + 1, cmd_block(r)) for i, r in enumerate(s[v]))
                items.append((v, label + "（两次运行）", body))
            out.append(cols_html(items))
        out.append('<div class="note">%s</div>' % e(s["note"]))

    # C 组
    out.append("<h2>4. C 组：模型内部业务错误（方案 2 抓不到；方案 3 与方案 4 都抓得到）</h2>")
    out.append('<div class="note">公平性说明：方案 2 改 detail 文字、方案 3 与方案 4 改对应结构字段，改的是同一个业务错误（例如 C1 两边 detail 或 to 都写成「已登入」）。方案 4 跑的是与方案 3 相同的修改函数，唯一区别是检查时用 --variant v4（结构分支规则相同，额外多一条 MODEL-TECH-MATCH 基线检查）。</div>')
    for s in R["c_group"]:
        out.append("<h3>%s %s</h3><p>%s</p>" % (e(s["id"]), e(s["title"]), e(s["desc"])))
        out.append(tri_runs(s))
        out.append('<div class="note">%s</div>' % e(s["note"]))
    s = R["c8"]
    out.append("<h3>%s %s</h3><p>%s</p>" % (e(s["id"]), e(s["title"]), e(s["desc"])))
    out.append(tri_runs(s))
    out.append('<div class="note">%s</div>' % e(s["note"]))

    # D 组（三栏）
    out.append("<h2>5. D 组：只改 T2 守护条件时，三方案的 git diff 与审查包第 3 节</h2>")
    items = []
    for v, label in (("v2", "方案 2"), ("v3", "方案 3"), ("v4", "方案 4（结构分支）")):
        g = R["git_info"][v]
        items.append((v, label, "<p>git diff：</p><pre>%s</pre><p>审查包第 3 节：</p><pre>%s</pre>" % (e(g["diff"]), e(g["sec3"]))))
    out.append(cols_html(items))
    out.append('<p class="meta">三个审查包规模（本次只改一个值，包大小差距主要来自模型全文字段名多少，不构成选型理由，列出只为如实交代）：'
               + "；".join("%s 为 %s 行 / %s 字符" % (v, R["git_info"][v]["pkt_lines"], R["git_info"][v]["pkt_chars"]) for v in ("v2", "v3", "v4"))
               + "。完整包文件在 sample-output/packet-v2.md、packet-v3.md、packet-v4.md。</p>")

    # 7 门技术速查
    out.append("<h2>6. 7 门技术与 model_form 对应（含未接入项的诚实标注）</h2>")
    out.append("<p>原型代码目前<b>实际接入并跑了 3 门技术结构 + 外部引用</b>的内部校验（状态转移、判定表、分类树、外部引用）。"
               "组合测试、等价类、边界值、场景 4 门给出了字段与校验草案，但未写进检查函数——选方案 3 或方案 4 都需要把这 4 门的结构与内部校验补进 <code>check_docs.py</code> 并补测试。"
               "注意区别：方案 3 在补齐前，这 4 门模型除了套进现有 4 种 model_form 就只能被拒收；方案 4 在补齐前至少还能用「自定义」分支带理由收纳。"
               "另提醒：状态转移若选 switch 路径覆盖，一条 TCOV 对应一条路径而非单条转换，trace_refs.element_ids 对路径覆盖时的指向口径留给后续覆盖率/模型子问题定。</p>")
    out.append("<table><tr><th>测试技术</th><th>model_form</th><th>结构化字段设计</th><th>内部机械校验</th><th>本原型状态</th></tr>")
    for row in TECH_TABLE:
        out.append("<tr>" + "".join("<td>%s</td>" % e(x) for x in row) + "</tr>")
    out.append("</table>")

    # E 组 rules
    out.append("<h2>7. E 组：三方案 --rules 全列对照</h2>")
    out.append(cols_html([
        ("v2", "方案 2 rules", "<pre>%s</pre>" % e(R["rules_v2"])),
        ("v3", "方案 3 rules", "<pre>%s</pre>" % e(R["rules_v3"])),
        ("v4", "方案 4 rules（最上为增量规则，下接方案 3 与公共清单）", "<pre>%s</pre>" % e(R["rules_v4"])),
    ]))

    # 完整 JSON
    out.append("<h2>8. 附：四套完整的六份 JSON 源文件（基线全文）</h2>")
    out.append("<p>文件落盘在 <code>sample-output/v2/</code>、<code>sample-output/v3/</code>、<code>sample-output/v4/</code>、<code>sample-output/v4-custom/</code>（最后一套含自定义模型 TM-5）。</p>")
    for tag in ("v2", "v3", "v4", "v4-custom"):
        for k, txt in R["docs_sample"][tag].items():
            out.append("<details><summary>%s：%s</summary><pre>%s</pre></details>" % (e(tag), e(k), e(txt)))

    # 拍板
    out.append("<h2>9. 请拍板：T1 三选一</h2>")
    out.append("<table><tr><th>选择</th><th>你得到什么（效果口径）</th><th>你接受什么</th></tr>"
               "<tr><td><b>方案 2</b></td><td>任何模型都写成 elements + detail 自由文字，结构最简单统一</td><td>脚本只查 id、引用与漏导出，不查模型内部逻辑矛盾；模型小改在 git diff 里整行替换；不设自定义理由要求</td></tr>"
               "<tr><td><b>方案 3</b></td><td>标准技术模型拿全部内部机械校验与单行 diff；外部源码走 source_ref</td><td>模型必须归入支持的结构形态（补齐后覆盖 7 门 + 外部引用），否则进不来</td></tr>"
               "<tr><td><b>方案 4（两全混合，推荐）</b></td><td>标准技术模型与方案 3 拿到一模一样的内部校验和单行 diff；装不下的模型走「自定义」分支，但要写 custom_form_reason 理由并被脚本单列出来交语义审，notes 放背景补充</td><td>承认自定义分支内部文字不做机械检查、自定义片段 diff 是整条替换；接受补齐其余 4 门结构字段与内部校验</td></tr></table>")
    out.append('<div class="note">配套项：无论选哪个，本原型使用的 <code>trace_refs: [{tm_ref, element_ids}]</code> 与元素 <code>excluded_reason</code> 都是模型→覆盖项对账的基础，选定时默认一起带上。</div>')

    out.append("</body></html>")
    (BASE / "prototype.html").write_text("\n".join(out), encoding="utf-8")


def build_md():
    L = ["# T1 原型对比：方案 2 vs 方案 3 vs 方案 4（两全混合）", "",
         "与 `prototype.html` 同源生成（HTML 版多栏并排显示）。所有结果由 `build_demo.py` 调用 `proto_t1.py` 真实跑出。", "",
         "## 一句话结论", "",
         "方案 4（两全混合）可以做到：标准技术模型走结构分支，拿到和方案 3 完全一样的内部机械校验与单行 git diff；标准结构装不下的模型走 `model_form='自定义'` 分支，用 `elements[{id, detail}]` 自由表达，但必须写非空 `custom_form_reason` 理由、由脚本单列交第 6 步语义审；模型级 `notes` 放背景补充不进导出对账。",
         "**不能两全的地方**：自定义分支的 detail 内部矛盾脚本同样查不到（F4 退 0），自定义片段的 diff 仍是整条替换（D2 实测）；外部源码值变了、索引文字没改，三个方案都查不到（C8）。", ""]

    L.append("## 速览表")
    L.append("| 场景 | 方案 2 | 方案 3 | 方案 4 |")
    L.append("|---|---|---|---|")
    for s in R["c_group"]:
        L.append("| %s %s | 退 %d | 退 %d | 退 %d |" % (s["id"], s["title"], s["v2"]["exit"], s["v3"]["exit"], s["v4"]["exit"]))
    for s in R["f_group"]:
        L.append("| %s %s | 退 %d | 退 %d | 退 %d |" % (s["id"], s["title"], s["v2"]["exit"], s["v3"]["exit"], s["v4"]["exit"]))
    L.append("| C8 外部源码值变了索引没改 | 退 %d | 退 %d | 退 %d |" % (R["c8"]["v2"]["exit"], R["c8"]["v3"]["exit"], R["c8"]["v4"]["exit"]))
    L.append("")

    def dump_runs(v2r, v3r, v4r):
        for tag, r in (("方案 2", v2r), ("方案 3", v3r), ("方案 4", v4r)):
            L.append("- %s：命令 `%s`，退出码 %d" % (tag, r["cmd"], r["exit"]))
            L.append("```text\n" + r["out"] + "\n```")

    L.append("## 1. F 组（自定义分支）与 D2 混合提交")
    L.append("TM-5 在方案 4 的 JSON：\n```json\n" + R["tm5_v4_json"] + "\n```")
    L.append("TM-1 的 notes 示例：\n```text\n" + R["tm1_v4_notes"] + "\n```")
    for s in R["f_group"]:
        L.append("\n### %s %s\n%s" % (s["id"], s["title"], s["desc"]))
        dump_runs(s["v2"], s["v3"], s["v4"])
        if "v4_second" in s:
            tag2, r2 = s["v4_second"]
            L.append("方案 4 第二次运行（%s）：退出码 %d\n```text\n%s\n```" % (tag2, r2["exit"], r2["out"]))
        L.append("> " + s["note"])

    gv = R["git_v4_info"]
    L += ["\n### D2 同一提交改结构字段 + 自定义 detail", "```diff", gv["diff"], "```",
          "\n第 3 节：", "```text", gv["sec3"], "```", "\n第 4 节：", "```text", gv["sec4"], "```"]

    L.append("\n## 2. TM-1～TM-4 JSON 长相（方案 2 vs 方案 3/4 结构分支）")
    for mp in R["model_pairs"]:
        L += ["\n### %s %s" % (mp["id"], mp["title"]), mp["desc"], "\n方案 2：", "```json", mp["v2_json"], "```",
              "\n方案 3 / 4 结构分支：", "```json", mp["v3_json"], "```"]

    L.append("\n## 3. B 组（共同能力）")
    for s in R["b_group"]:
        L.append("\n### %s %s\n%s" % (s["id"], s["title"], s["desc"]))
        if isinstance(s["v2"], dict):
            dump_runs(s["v2"], s["v3"], s["v4"])
        else:
            for v, tag in (("v2", "方案 2"), ("v3", "方案 3"), ("v4", "方案 4")):
                for r in s[v]:
                    L.append("- %s：退出码 %d\n```text\n%s\n```" % (tag, r["exit"], r["out"]))
        L.append("> " + s["note"])

    L.append("\n## 4. C 组（内部业务错误）")
    for s in R["c_group"]:
        L.append("\n### %s %s\n%s" % (s["id"], s["title"], s["desc"]))
        dump_runs(s["v2"], s["v3"], s["v4"])
        L.append("> " + s["note"])
    L.append("\n### %s %s\n%s" % (R["c8"]["id"], R["c8"]["title"], R["c8"]["desc"]))
    dump_runs(R["c8"]["v2"], R["c8"]["v3"], R["c8"]["v4"])

    L.append("\n## 5. D 组 git diff 与第 3 节")
    for v, tag in (("v2", "方案 2"), ("v3", "方案 3"), ("v4", "方案 4")):
        g = R["git_info"][v]
        L += ["\n%s：" % tag, "```diff", g["diff"], "```", "```text", g["sec3"], "```"]

    L.append("\n## 6. 7 门技术对应表")
    L.append("| 技术 | model_form | 字段设计 | 机械校验 | 本原型状态 |")
    L.append("|---|---|---|---|---|")
    for row in TECH_TABLE:
        L.append("|" + "|".join(x.replace("|", "/") for x in row) + "|")

    L.append("\n## 7. rules 全文")
    for v in ("v2", "v3", "v4"):
        L.append("\n%s rules：\n```text\n%s\n```" % (v, R["rules_" + v]))
    (BASE / "prototype.md").write_text("\n".join(L) + "\n", encoding="utf-8")


if __name__ == "__main__":
    build_html()
    build_md()
    print("已生成三方案对照 prototype.html 与 prototype.md")
