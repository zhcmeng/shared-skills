"""把 records.json 渲染成静态展示页 prototype.html 与 prototype.md。

在 prototype/ 下运行：python render_steps.py
页面无操作按钮、无输入框；只有个别超长输出的折叠查看（辅助阅读）。
"""
import html
import json
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent

FIELD_TABLES = [
    ("Test Model Specification.json", [
        ("models[].id", "块标题 TM-n", "字符串，TM-数字", "模型唯一标识符；对应标题文字里的编号"),
        ("models[].english_name", "英文名", "字符串", "形制 ^[a-z][a-z0-9_]*$"),
        ("models[].goal", "目标", "字符串", "自由文本"),
        ("models[].risk_level", "风险等级", "字符串", "高 / 中 / 低 等"),
        ("models[].strategy.techniques", "测试策略摘要·用了哪几门技术", "字符串数组", "结构化列表，例：[\"状态转移测试\"]"),
        ("models[].strategy.note", "测试策略摘要·怎么组合", "字符串", "组合方式说明；完成准则不再写这里（固定 100%）"),
        ("models[].model_body", "测试模型（自由格式本体）", "字符串（Markdown 文本）", "表、列表、自然语言、图的文字表达都放进这个字符串字段，换行是 \\n；渲染预览直接用文本"),
        ("model_trace[]（basis / tm_refs / note）", "文末「依据 → 模型」3 列表", "对象数组", "依据出处、TM 编号数组、说明；tm_refs 供脚本查引用闭合"),
    ]),
    ("Test Case Specification.json", [
        ("coverage_items[].id / english_name", "覆盖项表：唯一标识符 / 英文名", "字符串", "TCOV-n 与英文名"),
        ("coverage_items[].description", "覆盖项表：描述", "字符串", "自由文本"),
        ("coverage_items[].risk_level", "覆盖项表：风险等级", "字符串", "风险等级"),
        ("coverage_items[].technique / variant", "（原模板没有对应列，覆盖率自检按技术（档）分行）", "字符串 / 字符串", "原型假设：直接标在这条覆盖项属于哪门技术、哪个档（无档位 variant 写 \"\"），脚本按它分组算 T，不解析描述文字"),
        ("coverage_items[].tm_refs", "覆盖项表：可追溯性", "字符串数组", "关联的 TM 编号数组，供脚本建引用索引"),
        ("coverage_items[].trace_note", "覆盖项表：可追溯性里的补充说明", "字符串", "元素名说明（如「转换 T1」）；若写 TM-n 编号必须已在 tm_refs 里（REF-BODY 检查）"),
        ("coverage_items[].infeasible_reason", "描述/对应表里的「不可行+原因」", "字符串（空串=可行）", "票 07 Q8：不可行原因字段，非空即该覆盖项不可行"),
        ("cases[]（id, english_name, goal, risk_level, preconditions, input, expected, assertion_layer）", "用例表 8 栏", "各栏一个字符串字段", "assertion_layer 取值 落在输出上 / 要读执行过程；输入输出照常写中文"),
        ("cases[].data_refs / env_refs / pre_tc_refs", "前置条件与输入栏里引用的 DATA/ENV/TC 编号", "字符串数组", "原型假设：引用字段单独列，且正文里出现的编号必须写进对应引用字段（REF-BODY）"),
        ("common_preconditions", "用例表外「公共前置条件」段", "字符串", "整段文字一个字段"),
        ("coverage_map[].tcov / status / tc_refs", "「覆盖项 ↔ 用例」对应表 3 列", "字符串 / status 枚举 / 数组", "status ∈ covered / infeasible / uncovered；infeasible 时 tc_refs 必须空；「覆盖项描述」列不重复存（需要时按 tcov 查描述）"),
        ("（不落 JSON 字段）", "「覆盖率自检」6 列表", "由脚本每次算", "T（扣不可行）、N、C（只显示）、完成准则 100% 都由脚本算出；本原型不写回 JSON，只打印/放进审查包（候选 T3 待拍）"),
    ]),
    ("Test Procedure Specification.json", [
        ("procedures[].id / english_name / goal / risk_level", "TP 窄表：唯一标识符 / 英文名 / 目标 / 风险等级", "字符串", "逐字段平铺"),
        ("procedures[].executor / change_scope", "执行器 / 改动文件", "枚举字符串", "executor ∈ 脚本/控制器/子代理；change_scope ∈ 只读/会写"),
        ("procedures[].startup", "启动", "字符串", "正文可写 ENV-n/DATA-n（须同步写 env_refs/data_refs）"),
        ("procedures[].ordered_tc_refs", "有序执行测试用例", "字符串数组（有序）", "数组顺序即执行位次，目录名派生的位次直接取下标+1；不再靠剥括号正则"),
        ("procedures[].relation / stop_condition", "与其他规程的关系 / 停止与结束", "字符串", "自由文本"),
        ("procedures[].env_refs / data_refs / tp_refs", "块内引用的 ENV/DATA/TP 编号", "字符串数组", "引用字段，闭合与正文一致性由 check 查"),
        ("batches[]（batch / tp_ref / target / note）", "「各批落到哪」：批次 / 规程 / 落到哪 / 说明", "对象数组", "一行一 TP（tp_ref 单个字符串）；「执行器」列渲染/派生时从 TP 取，不重复存"),
        ("（不落 JSON 字段）", "「各批落到哪」的「用例目录名」列", "脚本派生", "按 tp{两位}-{位次两位}-TC-{用例号}-{英文名} 从 ordered_tc_refs 派生（场景 A2）"),
    ]),
    ("Test Data Requirements.json", [
        ("data_items[]（id, english_name, description, reset_requirement）", "数据表 4 列", "字符串", "id 形如 DATA-n；不再有多栏/少栏问题（键集合固定）"),
        ("data_items[].body_text", "表下「正文见下面」自由文本段", "字符串", "该条若是文字正文（接消息用的长文本），正文放这里，description 写「正文见下面」"),
    ]),
    ("Test Environment Requirements.json", [
        ("environment_items[]（id, english_name, item_name, description）", "环境表 4 列", "字符串", "item_name 对应旧「测试环境项」栏；键集合固定，多键可被 check 拦（本原型未加多键报错，待 T 清单说明）"),
    ]),
    ("Decision Basis.json", [
        ("user_decisions[] / model_decisions[]", "两块：## 用户决策 与 ## 模型决策", "两个数组", "分块从标题变成字段名；user_decisions 只放 source=用户给的（票 07 Q5）"),
        ("每条 6 键：id, step, decision, alternatives, rationale, source", "6 列：唯一标识符 / 在哪一步 / 决定 / 考虑过的其他做法 / 依据 / 依据的来源", "字符串", "DEC 编号两块合起来 1 起连号；DEC 旧条只增不改按 model_decisions 的 decision/alternatives/rationale/source/step 五栏比对（user_decisions 不查）"),
        ("（不设字段）", "块首说明句、「可直接改」说法", "不写", "票 07 / map Notes 前提 1：删除「用户直接改文档」；块首说明句属排版，本原型不产 .md 所以没有"),
    ]),
]

NOT_IN_JSON = [
    ("覆盖率 T、N、C 与达标结论", "脚本每次从 coverage_items + coverage_map 现算", "源文件只装设计内容；派生数字写回 JSON 会污染 git 送审 diff（候选 T3）"),
    ("各批落到哪里的「执行器」栏与「用例目录名」栏", "执行器从对应 TP 的 executor 取；用例目录名按规则派生", "避免同一事实写两处后不一致（现行 check_docs 就要专门查两栏执行器一致）"),
    ("对应表的「覆盖项描述」列", "按 tcov 到 coverage_items 查 description", "对应表只存 tcov、status、tc_refs"),
    ("标题层级、表头文字、两列/宽表排版", "不存在（不产 .md）", "模板文件改成「JSON 字段契约 + 示例 JSON」，不再有 Markdown 表头契约"),
]

READERS = [
    ("主流程模型（第 0–5 步）", "读六个 .json 写/改条目（驱动模型修改）", "六个 .json", "每步写完可用脚本发号/查号；不再逐段编辑 Markdown 表"),
    ("主流程模型（第 6 步）", "记 BASE、跑 check、提交送审版本、跑 packet 生成包、核实回改", "六个 .json、git 提交", "改 JSON 后跑 check 到退出码 0，再 git commit 送审版本"),
    ("机械检查入口（现 check_docs.py → 改读 JSON）", "六个 .json（不读 .md）；带 --base 时 git show 取 BASE 的 Decision Basis.json", "终端报告（退出码 0/1/2）", "一个入口跑字段/编号/引用/不可行结构/覆盖率/DEC 旧条；--rules 打印全规则"),
    ("编号发号与查号（现 numbering.py issue/check → 改读 JSON）", "六个 .json 里的 id 字段", "新编号字符串（由模型写进 JSON）", "非 DEC 最大号+1、不回收空号；DEC 按两块合计连号；names 从 ordered_tc_refs + english_name 派生目录名"),
    ("审查包生成（packet）", "git show BASE/HEAD 版本的六个 .json + git log/diff 区间", "审查包文件（Markdown 文本包）", "包里内嵌判据全文、范围内条目 JSON 全文、关联旧条目、脚本算的覆盖率；不依赖 .md，也不读工作区"),
    ("criteria-checker 子代理（只读）", "派单给它的审查包路径 + 源码/依据路径", "判据核对通过 / 4 行块", "它的工具仍硬锁 Read/Grep/Glob、不读 .md 也没有任何问题；判据具体改写归票 08/09"),
    ("skill-upper 落成模型（纳入本次需求）", "六个 .json（按六个固定 JSON 文件名读，不再找 .md）", "Implementation Specification.md（第七份，仍 .md）与 eval.yaml/cases 等", "skill-upper 的 SKILL.md、landing.md 把「六个固定英文名 .md」前置改成「六个 .json」，正文提示按 JSON 字段读"),
    ("skill-upper 对账脚本（check_landing.py 改读 JSON）", "六个 .json 的定义与不可行集合 + 成品落点声明 + Implementation Specification.md", "对账通过/失败清单与退出码", "不再调 numbering.py reconcile 去读 .md 表；不可行从 status=infeasible 直接取（F 组演示）"),
]

ASSUMPTIONS = [
    ("T1", "TM「测试模型」自由本体怎么存",
     "model_body 一个字符串字段存 Markdown 原文（状态表、列表、文字都可以放）",
     "A. 一个 model_body 字符串存 Markdown 原文（原型用）\nB. 按技术拆结构化字段（状态表给 transitions 数组、分类树给 tree 数组……）",
     "推荐 A", "现行模板明确允许「自然语言、形式化语言、表格、图形、引用」自由格式；统一 schema 要为每门技术造一套结构，限制表达且工作量大。代价：字符串里带 \\n，手改 JSON 时要保持合法转义——模型用读写工具改 JSON 并由 check 验证解析成功即可。"),
    ("T2", "「测试策略摘要」怎么存",
     "strategy 对象：techniques 数组 + note 组合说明文字",
     "A. strategy: {techniques: [...], note: \"...\"}（原型用）\nB. 整段自由文本 strategy_text",
     "推荐 A", "技术清单是下游/审查包常用信息，单列数组方便机器读；组合说明仍是自由文本。完成准则已固定 100%，不再放这里。"),
    ("T3", "覆盖率结果落点：写回 JSON 还是只由脚本算",
     "不写回 JSON，脚本每次现算，输出在 check 报告和审查包第 6 节",
     "A. 只算不写（原型用）\nB. 脚本写回 JSON 的 coverage_check 字段并随送审提交",
     "推荐 A", "T/N/C 是派生结果。选 B 的话每次改几条覆盖项，JSON diff 里就会多出一段覆盖率字段改动，审查包按 diff 取范围时也会把它当「变更」噪声。选 A 时第 6 步完成判据就是「check 退出码 0」，达标事实已经在通过记录与审查包里。"),
    ("T4", "覆盖项属于哪门技术哪个档：写在哪",
     "写在每条覆盖项上（technique + variant 字段），脚本按它分组算 T",
     "A. 覆盖项带 technique/variant 字段（原型用）\nB. 只在模型 strategy 里声明技术，T 的条数按「技术内编号（T1/PART-2）」解析描述栏",
     "推荐 A", "选 B 要解析描述栏里的「转换 T1」「PART-2」这类文字编号，跨技术格式各异、容易数错（正是票 07 把覆盖率移给脚本想要摆脱的解析脆弱性）。选 A 每行自带归属，分组计数是纯数据操作。"),
    ("T5", "引用字段：单独存引用数组吗",
     "单独存 tm_refs / data_refs / env_refs / pre_tc_refs / tp_refs 数组，并要求正文里的编号必须写进引用数组",
     "A. 引用数组 + 正文编号一致性机械检查（原型用，REF-BODY）\nB. 不存引用数组，只在自由文本里写编号，脚本用正则从正文抓",
     "推荐 A", "增量波及（谁引用了被改条目）必须靠结构化引用建索引；纯靠正则抓正文会把举例提及的编号也当成依赖。选 A 的代价是模型改正文加引用时要同步写数组——但 REF-BODY 检查会硬拦漏写，不会静默漏。正则从正文抓也会抓错示例编号。"),
    ("T6", "不可行怎么表达",
     "coverage_map 行用 status（covered / infeasible / uncovered）+ tc_refs 数组；覆盖项带 infeasible_reason 文本",
     "A. status 三值 + infeasible_reason（原型用，贴票 07 Q8 写的 status: infeasible）\nB. 只用覆盖项 infeasible 布尔 + 对应表 tc_refs 数组（不要 status）",
     "推荐 A", "票 07 Q8 的结论里已经写了「JSON 侧 status: infeasible 且 tc_refs 空」，选 A 与已拍板口径一致，对应表每行状态一眼可读。注意：不管选 A 还是 B，「不可行理由是否成立」都不归脚本。"),
    ("T7", "DEC 订正怎么写、字段叫什么",
     "字段 id/step/decision/alternatives/rationale/source；订正在 decision 文本里写「订正 DEC-n：…」，不另加 supersedes 字段",
     "A. 不加 supersedes，按现行在 decision 里写「订正 DEC-n」（原型用）\nB. 加可选 supersedes: [\"DEC-n\"] 字段并由 check 查被引编号存在",
     "推荐 A（若你想让脚本一眼追口径演化链，再选 B）", "票 07 只定了「改口径新增订正条目」，没定 supersedes 字段；现行 DEC-11 示例就是文字写「订正 DEC-11」。选 B 多一个字段，但能机械核对「订正的是哪条旧 DEC」并防止写错编号。"),
    ("T8", "TP 有序执行列表的元素形态",
     "ordered_tc_refs 是纯 TC 编号字符串数组 [\"TC-1\",\"TC-2\"]",
     "A. 纯编号数组（原型用）\nB. 对象数组 [{\"tc_ref\":\"TC-1\",\"note\":\"...步骤说明\"}]",
     "推荐 A", "顺序就是数组下标，派生目录名、查重、B8 未排用例检查都最直接。现行括号说明本来就在解析位次时剥掉；需要交代某一步怎么执行时写进 startup/stop_condition 或新增一个可选 exec_notes 文本字段，不让编号列表里混散文。"),
    ("T9", "发号、查号、派生 names 放哪做（读写方实现路径）",
     "在 test-case-design 自己的脚本里做（读 JSON），不改通用的 numbering.py",
     "A. 本技能脚本读 JSON 实现 issue/check/names；numbering.py 不动（推荐）\nB. 扩展 numbering.py 支持 JSON 格式配置（numbering.json 增加 format: json）",
     "推荐 A", "numbering.py 是 numbering-manager 的通用 Markdown 编号工具（测试夹具、别的配置都按 Markdown 契约写）；为它加 JSON 解析面要动 define/derive/headings/table_columns 一整套配置语义。test-case-design 实际用到的编号规则很少：最大号+1、不回收空号、DEC 连号与分块、一条目录名模板——放进 check_docs.py（或其同目录兄弟脚本）约几十行，规则跟本技能的 check 永远用同一份数据源，不会出现「发号读 .md、检查读 JSON」的时差。"),
    ("T10", "numbering.json 与产出目录里的文件清单",
     "产出目录只放六个 JSON 源（以及票 04/05 要定的范围基线等配置，若定下来）；不再要求放 numbering.json",
     "A. 产出目录不放 numbering.json（推荐，配合 T9 选 A）\nB. 仍放 numbering.json（documents 改成 .json 文件名），留作编号配置单源",
     "推荐 A", "选 A 后，evals 里「产出目录只有六份文档」类判据（tp04-01 等）改成检查六个 JSON + check 通过；skill-upper 的 check_landing.py:255 要求目录有 numbering.json 的前置检查同步删掉或改成查六个 JSON。若你想让编号模板可配置，选 B。"),
    ("T11", "skill-upper 与 numbering.py 在落成对账里的分工",
     "skill-upper 的 check_landing.py 改读 JSON 拿编号与不可行项（不再走 numbering.py reconcile 读 .md）；numbering.py 保持纯 Markdown 工具不动",
     "A. check_landing.py 直接读 JSON（或调 test-case-design 提供的 JSON 对账入口），不调 numbering.py reconcile（推荐）\nB. 改 numbering.py reconcile 读 JSON",
     "推荐 A（与 T9、T10 一致）", "reconcile 的正文正则扫描、引锚核对与 skill-upper 的 Implementation Specification.md 模板紧耦合（skill-upper 自带 numbering.json 里写着 anchors/infeasible 配置）。让 check_landing.py 改读 JSON 并明确「读哪些成品声明/表」（F 组演示了两种读法与假通过差别），比给通用 reconcile 加 JSON 分支更清楚。具体对账规则措辞归票 05/14 定，本票只定「改读 JSON、不再依赖六份 .md」。"),
    ("T12", "编号前缀正则散落硬编码的收敛（子问题 5 第 3 小点）",
     "在 check 的 JSON 检查代码里用一份前缀常量表，不再维护 numbering.json 配置里的第二份",
     "A. 收敛成代码里一份常量（推荐）\nB. 保留一份配置文件作唯一来源（若不选 T10-A，则选 B）",
     "推荐 A（与 T10 配合）", "前缀集合就七类（TM/TCOV/TC/TP/DATA/ENV/DEC），不是经常变的配置；放一份常量并由 --rules 打出来，比 JSON 配置与脚本正则两处同步更不容易漂。"),
]


def esc(s):
    return html.escape(str(s), quote=False)


def render_html(rec):
    out = []
    out.append("""<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>原型：六个 JSON 源（无 .md 视图）——字段契约与读写方式</title>
<style>
body { font-family: "Microsoft YaHei", "PingFang SC", sans-serif; color: #222; max-width: 1180px; margin: 0 auto; padding: 24px 28px 80px; line-height: 1.65; }
h1 { font-size: 25px; border-bottom: 3px solid #2b6cb0; padding-bottom: 10px; }
h2 { font-size: 20px; margin-top: 40px; border-left: 5px solid #2b6cb0; padding-left: 10px; background: #f3f7fc; padding-top: 6px; padding-bottom: 6px; }
h3 { font-size: 16.5px; margin-top: 24px; }
.card { border: 1px solid #d8e0ea; border-radius: 6px; padding: 14px 18px; margin: 14px 0; background: #fff; }
pre { background: #f7f9fb; border: 1px solid #e2e8f0; border-radius: 4px; padding: 10px 12px; overflow-x: auto; white-space: pre-wrap; word-break: break-word; font-size: 12.5px; line-height: 1.5; }
code { font-family: Consolas, "Courier New", monospace; font-size: 12.5px; background: #f2f4f7; padding: 1px 4px; border-radius: 3px; }
pre code { background: none; padding: 0; }
table { border-collapse: collapse; width: 100%; margin: 10px 0; font-size: 13px; }
th, td { border: 1px solid #d8e0ea; padding: 7px 9px; text-align: left; vertical-align: top; }
th { background: #eef3f9; }
.badge { display: inline-block; padding: 1px 8px; border-radius: 4px; font-size: 12px; font-weight: bold; color: #fff; margin-left: 8px; }
.b0 { background: #2f855a; } .b1 { background: #c53030; } .b2 { background: #dd6b20; } .b10 { background: #718096; }
.tag { display: inline-block; background: #ebf4ff; color: #2b6cb0; border-radius: 4px; padding: 1px 7px; font-size: 12px; margin-right: 6px; }
.note { background: #fffbeb; border-left: 4px solid #d69e2e; padding: 8px 12px; margin: 8px 0; font-size: 13.5px; }
.cmd { background: #2d3748; color: #f7fafc; }
.cmd code { color: #f7fafc; }
.toc a { margin-right: 14px; text-decoration: none; color: #2b6cb0; }
small.muted { color: #666; }
</style>
</head>
<body>""")
    out.append("<h1>原型：六个 JSON 源（不产 .md 视图）——字段契约与读写方式</h1>")

    out.append("""<div class="card">
<p><b>这个原型要回答什么问题</b>：在已定「六个 JSON 源作唯一真相、不常驻产 <code>.md</code>、也不做导出脚本」之后，<br>
① 六份 JSON 各自怎么摆字段（对应票 02 子问题 4）：自由格式的「测试模型」本体、策略摘要、引用、不可行、有序执行列表、批次、数据正文、DEC 两块各放哪个字段；<br>
② 没有 <code>.md</code> 后，机械检查单入口、编号发号与目录名派生、git 版本链审查包（全量与增量都走 git）、<code>skill-upper</code> 读什么与落成对账怎么工作（对应票 02 子问题 5 与 skill-upper 纳入范围后的交接）；<br>
③ 下面「候选取舍清单」里的 12 项（T1–T12）按哪一项拍。</p>
<p><b>边界声明</b>：原型是 throwaway 探索，只放在 <code>.scratch/test-design-redesign/prototype/</code>，<b>没有改 <code>plugin/</code>、没有改 <code>skill-upper</code> 源仓库</b>。<code>plugin/</code> 里的现行脚本只在「附：对照组」里被只读运行。正式契约以票 02 的 <code>## Answer</code> 为准。</p>
<p><b>真实运行说明</b>：本页所有命令、退出码、输出文字、目录文件列表、审查包行数与字符数、脏工作区标记检查，都由 <code>python build_demo.py</code> 真实执行子进程产出，写入 <code>records.json</code> 后渲染到本页，没有手写结果。本子集只做机械检查、版本链与对账，<b>不含子代理语义复查环节</b>，因此没有任何模拟的子代理回复；判据文件内容用占位文本（判据措辞归后续票）。</p>
<p><b>重跑方式</b>：在本目录（<code>.scratch/test-design-redesign/prototype/</code>）执行 <code>python build_demo.py &amp;&amp; python render_steps.py</code>，会重建沙盒并刷新本页。</p>
</div>""")

    out.append("""<div class="card toc"><b>快速跳转</b><br>
<a href="#fixed">已定前提</a>
<a href="#jsons">六份 JSON 全文与字段对照</a>
<a href="#notjson">哪些值不存 JSON</a>
<a href="#readers">读写方分工</a>
<a href="#tradeoffs">候选取舍清单 T1–T12</a>
<a href="#scenarios">场景穷举（真实运行）</a>
<a href="#sample">预生成样例文件</a>
</div>""")

    out.append("<h2 id=\"fixed\">一、本原型依据的已定前提（这些不再重新讨论）</h2><ul>")
    for t in [
        "<b>源与视图</b>（2026-12-30 用户：「按推荐定：六个 JSON 源，不常驻 .md，不需要导出。先出个原型」）：六个 JSON 文件名沿用旧六个英文名换 <code>.json</code> 后缀；不常驻产 <code>.md</code>，也不做导出 <code>.md</code> 的脚本。",
        "<b>skill-upper 纳入范围、不作限制</b>（2026-12-30 用户：「skill-upper也纳入本次需求一并处理，不作为限制条件」）：允许改 <code>C:/Study/skill-up/skills/skill-upper</code> 源仓库，让它改读 JSON；不再为兼容它保留六份 <code>.md</code>。本机安装副本（<code>.agents</code> 与 <code>.claude</code> 链接）不直接改。",
        "<b>整个 skill 按 git 做增量，全量也用 git</b>（2026-12-30 用户：「我的想法是整个skill按git做增量（全量也一样用GIT），按07中已有的决策」）：记已记入票 03 的 Comments（选 A），等票 03 解锁时写进它的 Answer。本原型把「全量也用 git 区间（起始..HEAD）」落到了审查包生成方式上。",
        "<b>票 07 已定</b>：完成准则固定 100%；脚本按技术（档）算 T（扣不可行）与 N、判 <code>N == T</code>，C 只作显示；判据 7 与子代理覆盖率结果段协议删除；DEC 两块保留、模型决策旧条只增不改、编号 1 起连号、检查用 <code>git show BASE:...</code>；不可行结构归脚本、理由留语义判据；机械检查进一个入口 <code>check_docs.py</code>，一次报告一个退出码（0 通过 / 1 有不符合项 / 2 输入或参数错），<code>--rules</code> 列全部规则。",
        "<b>范围对账归脚本但口径归票 04</b>：票 07 Q7 把范围对账并入 <code>check</code> 默认检查，但源码/测试全集口径还没定（票 04）。本原型的 <code>check</code> <b>没有实现范围对账</b>，只在 --rules 里写明这一点，避免把票 04 尚未拍的口径塞进原型当事实。",
        "<b>移除「用户直接改文档」</b>（map Notes 前提 1）：所有 JSON 由模型驱动修改；DEC「可直接改」说法不再存在。",
        "<b>不在地图阶段改 plugin/</b>：本原型脚本命名用 <code>proto.py</code> 等放在 <code>.scratch</code> 下，正式文件改名与落位交 coding-workflow 实施阶段。",
    ]:
        out.append("<li>%s</li>" % t)
    out.append("</ul>")

    # 二、六份 JSON
    out.append("<h2 id=\"jsons\">二、六份 JSON 全文与字段对照</h2>")
    out.append("<p>下面就是基线样例（也是 <code>sample-output/</code> 下的六个文件）的真实内容。产出目录里就这六个文件，没有任何 <code>.md</code>。</p>")
    fn_by_key = {
        "model": "Test Model Specification.json",
        "case": "Test Case Specification.json",
        "proc": "Test Procedure Specification.json",
        "data": "Test Data Requirements.json",
        "env": "Test Environment Requirements.json",
        "dec": "Decision Basis.json",
    }
    table_by_fn = {fn: rows for fn, rows in FIELD_TABLES}
    for k, fn in fn_by_key.items():
        out.append("<h3>%s</h3>" % esc(fn))
        out.append("<pre><code>%s</code></pre>" % esc(rec["sample_json"][k]))
        out.append("<table><tr><th>JSON 字段</th><th>对应旧文档哪一栏/块</th><th>类型</th><th>说明</th></tr>")
        for f, old, typ, note in table_by_fn[fn]:
            out.append("<tr><td><code>%s</code></td><td>%s</td><td>%s</td><td>%s</td></tr>" % (esc(f), esc(old), esc(typ), esc(note)))
        out.append("</table>")
    out.append("<p><small class=\"muted\">补充说明：上面标「原型假设」的字段（technique/variant、引用数组、status 三值等）是为了让脚本不靠中文表头解析也能跑而给出的候选设计，正是后面 T 清单请你拍的内容。另外「多出模板没有的键」是否也报错（现行 check_flat 对多列报错）：原型目前只查必备字段与取值，若要严格禁多键，加一条键集合白名单检查即可，建议加（归字段结构细则一起定）。</small></p>")

    # 三、不存 JSON 的
    out.append("<h2 id=\"notjson\">三、哪些值不存进 JSON（由脚本算/派生）</h2>")
    out.append("<table><tr><th>值</th><th>从哪来</th><th>为什么不存</th></tr>")
    for a, b, c in NOT_IN_JSON:
        out.append("<tr><td>%s</td><td>%s</td><td>%s</td></tr>" % (esc(a), esc(b), esc(c)))
    out.append("</table>")

    # 四、读写方分工
    out.append("<h2 id=\"readers\">四、没有 .md 之后，各读写方读什么、写什么</h2>")
    out.append("<table><tr><th>角色 / 工具</th><th>读什么</th><th>写什么/输出</th><th>说明</th></tr>")
    for r in READERS:
        out.append("<tr>" + "".join("<td>%s</td>" % esc(x) for x in r) + "</tr>")
    out.append("</table>")
    out.append("<p><small class=\"muted\">skill-upper 改成读 JSON 后，「读六个固定英文名」这条体验还在（只是后缀变 <code>.json</code>）：它的模型用户按字段名找栏位（如 <code>english_name</code>、<code>expected</code>），比读 Markdown 表更稳；它写的第七份 <code>Implementation Specification.md</code> 仍是 <code>.md</code>（落地方案不在本图改名范围，其模板自带表格，引锚核对 F 组仍在用）。</small></p>")

    # 五、取舍清单
    out.append("<h2 id=\"tradeoffs\">五、看完原型要拍板的候选取舍清单（T1–T12）</h2>")
    out.append("<p>这些是本票子问题 4、5 的具体决策点。原型里为了跑通先按「推荐」实现了大部分，下面把每个选项与代价摊开，等你按项拍（可以一次说「T1–T12 全按推荐」或指定某几项改）。</p>")
    out.append("<table><tr><th>编号</th><th>决策点</th><th>原型里怎么做的</th><th>候选选项</th><th>推荐</th><th>取舍与代价</th></tr>")
    for tid, name, cur, opts, recm, why in ASSUMPTIONS:
        opts_html = "<br>".join(esc(o) for o in opts.split("\n"))
        out.append("<tr><td><b>%s</b></td><td>%s</td><td>%s</td><td>%s</td><td>%s</td><td>%s</td></tr>"
                   % (tid, esc(name), esc(cur), opts_html, esc(recm), esc(why)))
    out.append("</table>")

    # 六、场景穷举
    out.append("<h2 id=\"scenarios\">六、场景穷举（全部为真实运行结果）</h2>")
    out.append("<p>共 %d 个场景、%d 条命令。每条命令下标的是实际退出码（0 绿 = 通过，1 红 = 有不符合项，2 橙 = 输入/参数错，10 灰 = 原型自定义的空变更码）。输出原样贴出，未删减（个别超长折叠项可展开）。</p>" % (rec["summary"]["scenario_count"], rec["summary"]["command_count"]))
    out.append("<div class=\"card\"><b>场景目录</b><ul>")
    for g in rec["groups"]:
        links = "、".join('<a href="#sc-%s">%s</a>' % (s["id"], s["id"]) for s in g["scenarios"])
        out.append("<li><a href=\"#grp-%s\">%s</a>：%s</li>" % (g["id"], esc(g["title"]), links))
    out.append("</ul></div>")

    for g in rec["groups"]:
        out.append('<h3 id="grp-%s" style="font-size:18px;border-bottom:2px solid #cbd5e0;padding-bottom:4px;">%s</h3>' % (g["id"], esc(g["title"])))
        if g.get("desc"):
            out.append("<p>%s</p>" % esc(g["desc"]))
        for s in g["scenarios"]:
            out.append('<div class="card" id="sc-%s">' % s["id"])
            out.append("<h3 style=\"margin-top:0;\">%s %s</h3>" % (esc(s["id"]), esc(s["title"])))
            out.append("<p>%s</p>" % esc(s["desc"]))
            for idx, c in enumerate(s["commands"]):
                bcls = "b0" if c["exit"] == 0 else ("b1" if c["exit"] == 1 else ("b2" if c["exit"] == 2 else "b10"))
                out.append('<div style="margin-top:8px;"><span class="badge %s">退出码 %d</span></div>' % (bcls, c["exit"]))
                out.append('<pre class="cmd"><code>$ %s</code></pre>' % esc(c["cmd"]))
                if s["id"] == "B11":
                    out.append("<details><summary>展开 --rules 完整输出（%d 字符，另存 sample-output/rules.txt）</summary><pre>%s</pre></details>" % (len(c["out"]), esc(c["out"])))
                else:
                    out.append("<pre>%s</pre>" % esc(c["out"]))
            if s.get("extra", {}).get("sections_1_3"):
                out.append("<p>包的第 1–3 节（完整包文件见 <code>%s</code>）：</p>" % esc(s["extra"]["full_file"]))
                out.append("<pre>%s</pre>" % esc(s["extra"]["sections_1_3"]))
            elif s.get("extra", {}).get("full_file"):
                out.append("<p>生成的完整包文件：<code>%s</code></p>" % esc(s["extra"]["full_file"]))
            if s.get("note"):
                out.append('<div class="note"><b>解读</b>：%s</div>' % esc(s["note"]))
            out.append("</div>")

    out.append("<h2 id=\"sample\">七、预生成样例与文件清单</h2>")
    out.append("<ul>")
    out.append("<li><code>prototype.html</code>（本文件）、<code>prototype.md</code>（同内容 Markdown 版）</li>")
    out.append("<li>生成脚本：<code>proto.py</code>（逻辑）、<code>build_demo.py</code>（搭沙盒与跑场景）、<code>render_steps.py</code>（渲染页面）</li>")
    out.append("<li><code>sample-output/</code>：基线六个 JSON 源（<code>Test Model Specification.json</code> 等六个）、<code>packet-round1.md</code>（首轮全量包）、<code>packet-round2.md</code>（复检增量包）、<code>packet-full.md</code>（全量重审包）、<code>rules.txt</code>（<code>--rules</code> 输出）</li>")
    out.append("<li><code>sandbox/</code>（重跑时重建，不入库）：<code>design-out/</code> 为独立 git 仓库，含 START（起点）、BASE（第 5 步末）、REV-1、REV-2 四次提交；其余为各场景的临时目录。</li>")
    out.append("</ul></body></html>")
    return "\n".join(out)


def md_escape_table(s):
    return str(s).replace("\n", "<br>").replace("|", "\\|")


def render_md(rec):
    out = []
    out.append("# 原型：六个 JSON 源（不产 .md 视图）——字段契约与读写方式\n")
    out.append("""**这个原型要回答什么问题**：在已定「六个 JSON 源作唯一真相、不常驻产 `.md`、也不做导出脚本」之后：
1. 六份 JSON 各自怎么摆字段（票 02 子问题 4）：自由格式的「测试模型」本体、策略摘要、引用、不可行、有序执行列表、批次、数据正文、DEC 两块各放哪个字段；
2. 没有 `.md` 后，机械检查单入口、编号发号与目录名派生、git 版本链审查包（全量与增量都走 git）、`skill-upper` 读什么与落成对账怎么工作（票 02 子问题 5 与 skill-upper 纳入范围后的交接）；
3. 候选取舍清单 T1–T12 按哪一项拍。

**边界声明**：原型是 throwaway 探索，只放在 `.scratch/test-design-redesign/prototype/`，没有改 `plugin/`、没有改 `skill-upper` 源仓库。`plugin/` 里的现行脚本只在对照组里被只读运行。正式契约以票 02 的 `## Answer` 为准。

**真实运行说明**：本文件所有命令、退出码、输出文字、目录列表、包规模都由 `python build_demo.py` 真实执行子进程产出，写入 `records.json` 后由 `python render_steps.py` 渲染。本子集只做机械检查、版本链与对账，不含子代理语义复查环节，没有任何模拟的子代理回复；判据文件用占位文本。

**重跑**：在 `prototype/` 目录执行 `python build_demo.py && python render_steps.py`。
""")

    out.append("## 一、本原型依据的已定前提\n")
    for t in [
        "源与视图（2026-12-30 用户：「按推荐定：六个 JSON 源，不常驻 .md，不需要导出。先出个原型」）：六个 JSON 文件名沿用旧六个英文名换 `.json` 后缀；不常驻产 `.md`，也不做导出 `.md` 的脚本。",
        "skill-upper 纳入范围、不作限制（2026-12-30 用户）：允许改 `C:/Study/skill-up/skills/skill-upper` 源仓库让它改读 JSON；本机安装副本（`.agents` 与 `.claude` 链接）不直接改。",
        "整个 skill 按 git 做增量，全量也用 git（2026-12-30 用户）：已记票 03 Comments（选 A），等票 03 解锁写 Answer。本原型把全量也用 git 区间落到了审查包上。",
        "票 07 已定：完成准则固定 100%，脚本算 T（扣不可行）与 N 判 `N == T`，C 只显示；删判据 7 与子代理覆盖率结果段；DEC 两块保留、模型决策只增不改、1 起连号、`git show BASE:...` 比；不可行结构归脚本、理由留语义判据；`check` 单入口退出码 0/1/2、`--rules` 全列。",
        "范围对账归脚本但口径归票 04：本原型 `check` 未实现范围对账，只在 `--rules` 里注明，不把票 04 未拍口径塞进原型当事实。",
        "移除「用户直接改文档」（map Notes 前提 1）：全部由模型驱动修改 JSON。",
    ]:
        out.append("- %s" % t)

    out.append("\n## 二、六份 JSON 全文与字段对照\n")
    fn_by_key = {
        "model": "Test Model Specification.json",
        "case": "Test Case Specification.json",
        "proc": "Test Procedure Specification.json",
        "data": "Test Data Requirements.json",
        "env": "Test Environment Requirements.json",
        "dec": "Decision Basis.json",
    }
    table_by_fn = {fn: rows for fn, rows in FIELD_TABLES}
    for k, fn in fn_by_key.items():
        out.append("### %s\n\n```json\n%s\n```\n" % (fn, rec["sample_json"][k].strip()))
        out.append("| JSON 字段 | 对应旧文档哪一栏/块 | 类型 | 说明 |\n|---|---|---|---|")
        for f, old, typ, note in table_by_fn[fn]:
            out.append("| `%s` | %s | %s | %s |" % tuple(md_escape_table(x) for x in (f, old, typ, note)))
        out.append("")
    out.append("补充：原型只查必备字段与取值，未加「多一个键就报错」的白名单；若要严格禁多键，建议加一条键集合白名单检查（归字段结构细则一起定）。\n")

    out.append("## 三、哪些值不存进 JSON\n\n| 值 | 从哪来 | 为什么不存 |\n|---|---|---|")
    for r in NOT_IN_JSON:
        out.append("| " + " | ".join(md_escape_table(x) for x in r) + " |")

    out.append("\n## 四、各读写方读什么、写什么\n\n| 角色 / 工具 | 读什么 | 写什么/输出 | 说明 |\n|---|---|---|---|")
    for r in READERS:
        out.append("| " + " | ".join(md_escape_table(x) for x in r) + " |")

    out.append("\n## 五、候选取舍清单（T1–T12）\n")
    for tid, name, cur, opts, recm, why in ASSUMPTIONS:
        out.append("### %s %s\n\n- 原型里怎么做：%s\n- 候选选项：\n%s\n- 推荐：%s\n- 取舍与代价：%s\n" % (
            tid, name, cur, "\n".join("  - " + o for o in opts.split("\n")), recm, why))

    out.append("## 六、场景穷举（全部为真实运行结果）\n")
    for g in rec["groups"]:
        out.append("### %s\n\n%s\n" % (g["title"], g.get("desc", "")))
        for s in g["scenarios"]:
            out.append("#### %s %s\n\n%s\n" % (s["id"], s["title"], s["desc"]))
            for c in s["commands"]:
                out.append("退出码 `%d`：\n\n```bash\n$ %s\n```\n\n输出：\n\n```text\n%s\n```\n" % (c["exit"], c["cmd"], c["out"]))
            if s.get("extra", {}).get("sections_1_3"):
                out.append("包第 1–3 节（完整包见 `%s`）：\n\n```text\n%s\n```\n" % (s["extra"]["full_file"], s["extra"]["sections_1_3"].strip()))
            elif s.get("extra", {}).get("full_file"):
                out.append("生成的完整包文件：`%s`\n" % s["extra"]["full_file"])
            if s.get("note"):
                out.append("**解读**：%s\n" % s["note"])

    out.append("## 七、文件清单\n")
    out.append("- `prototype.html`、`prototype.md`：展示页。\n- `proto.py`：逻辑模块；`build_demo.py`：场景脚本；`render_steps.py`：渲染脚本。\n- `sample-output/`：六个基线 JSON、`packet-round1.md`、`packet-round2.md`、`packet-full.md`、`rules.txt`。\n- `sandbox/`（重跑重建、不入库）：`design-out/` 是独立 git 仓库，含 START、BASE、REV-1、REV-2 提交。\n")
    return "\n".join(out)


def main():
    rec = json.loads((BASE_DIR / "records.json").read_text(encoding="utf-8"))
    (BASE_DIR / "prototype.html").write_text(render_html(rec), encoding="utf-8")
    (BASE_DIR / "prototype.md").write_text(render_md(rec), encoding="utf-8")
    print("已生成 prototype.html 与 prototype.md")


if __name__ == "__main__":
    main()
