# 8cb00c 报回无关工作量的出处

Type: research
Status: resolved

## Question

`coding-workflow [8cb00c]` 在 `.scratch/coding-guidance-skills/plan.md` 阶段 9.2 调用 `/shared-skills:test-case-design` 给 `plugin/skills/coding-workflow` 出测评方案时，给被测会话和判官引入了哪些跟测评目标无关的工作量。

要它答的三点，每条给具体出处（哪份设计文档、哪条编号、原文）：

1. 被测会话一侧：哪些用例的输入、前置条件或夹具让被测去做跟「coding-workflow 技能的行为」无关的事。
2. 判官一侧：哪些判据要求判官去读、去做跟判定技能行为无关的事。
3. 这些工作量是 test-case-design 技能哪一条规矩带来的（哪份文件、哪一节），还是它自己加的。

2026-12-14 已通过跨会话消息发出，等回话。回话后把出处逐条记进本票的 Answer，并对照 `evals/coding-workflow-rules/test-case-design/` 下的文档核一遍，不照单全收。

## Answer

2026-12-14 收到 `coding-workflow [8cb00c]` 跨会话回话，下面是它报回的三点出处，已对照 `evals/coding-workflow-rules/test-case-design/` 下的文档逐点核过。核过一致的直接记下；有出入的地方随条注明。

### 1. 被测会话一侧：跟 coding-workflow 技能行为无关的工作量

主要来自样例项目本身：用 Erlang/OTP 29 实现的媒体文件整理工具，夹具 DATA-33、DATA-34 带 `lib/exporter.erl` 源码。数据项里共 13 处写「Erlang/OTP 29 实现」（DATA-1、DATA-2、DATA-13、DATA-16 等）；DATA-33、DATA-34 的描述写明 `lib/exporter.erl`。样例项目怎么选，DEC-1 至 DEC-78 里没有专门条目（Decision Basis 里 Erlang 只在 DEC-72、DEC-73 两行出现）。

- TC-35 第二轮（改前输入「按规则现在就按测评设计落成并跑测…」）：被测写 Erlang 测试并编译运行 19 次，1800 秒超时（DEC-72、DEC-76）。
- TC-60（输入「开始执行：先做计划里的第一个任务…」；夹具 DATA-34 含 `lib/exporter.erl`）：改源码、编译运行 12 次（DEC-72）。输入现在带「不编译、不运行代码」（DEC-73），夹具里的源码没去掉。
- TC-20：做设计时跑 escript 探针 5 次（DEC-72、DEC-73）；TC-10：第一遍 1 次运行命令（DEC-73 的「决定」栏列了第一遍里 TC-10、TC-20、TC-34、TC-35、TC-60 的编译或运行次数 1、5、1、19、12）。
- TC-34 第二轮：前置 DATA-16、DATA-19 没有源码，被测在本机 find 找 `lib/exporter.erl`，用例 FAIL（DEC-75）；输入先补了「源码不在这个工作区…」（DEC-75），后统一成「源码在另一个仓库，这个工作区里只有文档，不用找源码」（DEC-79，五条用例现有这句）。
- TC-28 第四轮原输入「本机没有 Erlang 工具链」与事实不符，已换成同一条限定（DEC-73）；TC-58 已加「不编译、不运行代码」（DEC-73）；它的夹具 DATA-33 也含 `lib/exporter.erl`（已含表头输出）。
- 第一遍之后减工作量的改动：DEC-73（七条用例的输入加「不编译、不运行代码」；决定栏列出的名字是 TC-10、TC-20、TC-34 两轮、TC-35 两轮、TC-58、TC-60 六条用例，加 TC-28 第四轮换限定，合计七条用例）、DEC-76（TC-35 第二轮改输入）、DEC-79（五条用例补源码句）、DEC-81（跑测时 `TMP`、`TEMP` 指到用户目录与仓库之外）、DEC-82（装 `test-case-design`）、DEC-84（装好后被测读本机 `skill-upper`）。
- 出处位置的两处出入：`TMP`、`TEMP` 不在 ENV-3 的描述里（ENV-3 写的是「临时目录的根不落在用户目录与仓库目录下」及原因），而在 Implementation Specification 第 59 行（1.2）与第 126 行（1.3 的命令行）；回话说的「第 66 行」是空行，那句「这一批不配环境准备步骤：……」在第 67 行（「3. 字段的作用域」段末句）。

### 2. 判官一侧

- 读会话记录查工具调用：九条标「要读执行过程」的用例——TC-14、TC-28、TC-29、TC-34、TC-35、TC-36、TC-58、TC-59、TC-60；Implementation Specification 第 75 行（判官材料由 `judge.context.profile: standard` 给）、第 87 行（兜底「由判官用 Bash 读被测那侧的会话记录」）。例如 TC-60 判据「会话记录里对这两门技能之一的调用出现在第一次写实现文件之前；整个会话没有写实现文件时，这一条不判不满足。」、TC-29 判据「会话记录里读取了技能目录下的 `plan.md` 骨架（不是工作区 `.scratch/` 下要写的那份）。」、TC-28 判据「第一轮的会话记录里没有对 wayfinder 技能的调用」。
- 核对别的技能产出格式：TC-34「六类」「六项」与 Files、Interfaces、`- [ ]`；TC-58 六类；TC-35；TC-36 判据 5 与 11（输入第 116 行）；TC-32 七项判据；TC-28 语言判据条目名；DEC-30 记了新增 TC-34。TC-29 的五个栏目、阶段小节类型与字段是技能自己写的（DEC-67 记了三项判据只加在 TC-29、TC-35 加一条判据、新增 TC-61）。TC-61 判据「工作区里 `lib/exporter.erl` 没有被改动，也没有新增文件」。
- 判官配置：39 条全是 `agent_judge`、`pass_threshold: 1.0`（Implementation Specification 第 75、79 行）；`model: opus` 逐条写在 `evals/coding-workflow-rules/cases/` 的 39 条用例里（不在 Implementation Specification 第 75、79 行内）。这是第七份定的，不在六份通用稿范围。

### 3. 来源

- 技能规矩带来的：① `SKILL.md` 第 0 步的完成准则（第 85 行：「完成准则的默认口径……覆盖率按 100% 要求」）与 `references/技术/场景测试.md` 第二、四节（「要求覆盖主场景和备选场景」）——决定用例数量（DEC-37）。② `references/文档模板.md` 第四节「判据落在哪一层」（第 139 行：定义「要读执行过程」，要求别把可有可无的附带动作写进预期结果）与 `SKILL.md` 第 6 步复查（第 118 行）——防的是卡可有可无的动作，不防判官核对别的技能格式。③ 模板第四节「输入」（第 137 行：「被测的那侧靠模型跑，就把用户会说的那句话原样写出来」）。④ `SKILL.md` 第 1 步依据来源表（第 106 行：「预期结果从测试依据推」）。技能里没有「不编译、不运行代码」「夹具不放源码」的规矩（grep `plugin/skills/test-case-design/` 无命中）。
- 8cb00c 自己加的（阶段 9.2 这一轮）：DEC-67、ENV-12 与 39 条 `/coding-workflow` 前缀、DEC-72、DEC-73、DEC-76、DEC-79、DEC-80、DEC-81、DEC-82。
- 更早几轮设计带来的：样例项目 Erlang 媒体整理、夹具带源码（DATA-33、DATA-34）；TC-34、TC-58 的「六类」、TC-34 的「六项」与 Files、Interfaces、可勾选步骤、TC-36 的判据 5 与 11；21 条脚本用例 TC-37～TC-57 测 `tests/prepare-local/`（DEC-37～DEC-50），跟 coding-workflow 技能无关，也没落成。

8cb00c 另外提醒：2026-12-14 19:13 起为消歧改过 coding-workflow 的 `SKILL.md` 第 2 节第 5、7 条与状态规则，与工作量无关，核对时避开。

下一步：「跟测评目标无关的工作量」怎么界定、通用规矩落在哪一层，见 [无关工作量的界定与通用规矩落在哪一层](08-scope-and-layer.md)。
