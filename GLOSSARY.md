# shared-skills

跨工程共享的 Agent Skill 集合。本文件记本仓库里含义已定的领域术语。

## 术语

**测评方案**：
六份通用测试设计文档（测试模型规格说明、测试用例规格说明、测试规程规格说明、测试数据需求、测试环境需求、决策依据）的合称。它规定测什么、覆盖什么、按什么顺序测，不认任何具体工具与环境。`skill-upper` 里叫 the six general documents。
_Avoid_: 六份通用稿、六份设计文档、六份产出；也不指具体的工具组合（那叫落地方式）

**落地方案**：
把测评方案落到某个落地方式上的实施方案规格说明，即第七份文档（`Implementation Specification.md`）。它记落点、识别号与位置的对应、配置说明块与成品落点表，是测评方案交给落成的接口。`skill-upper` 里叫 implementation specification 或 seventh document。
_Avoid_: 第七份文档

**落地方式**：
承载落成的具体工具与环境组合，例如 claude code + skill-up。
_Avoid_: 测评方案（旧用法）、方案、方案名

**落成**：
按落地方案把测评方案写成盘上可执行配置的动作。`skill-upper` 里叫 landing。
_Avoid_: 落地

**测试设计**：
出测评方案（六份文档）的工作，归 `test-case-design`。
_Avoid_: 用它指跑评测

**跑测**：
按落成配置运行评测、看结果，归 `skill-upper`。
_Avoid_: 用它指测试设计

**测试项**：
被测的那个东西（需求、功能、技能、提示词、代码）；对象是技能时对应 `skill-upper` 的 skill under test 或 target Skill。
_Avoid_: 测试用例、被测对象

**被测**：
跑测试时执行测试项的那一侧；对象是技能时对应 `skill-upper` 的 agent under test。
_Avoid_: 用来指测试项

**测试模型**：
测评方案里建的模型，对应 `skill-upper` 的 test model。
_Avoid_: 测试条件

**测试覆盖项**：
从测试模型导出、要被测试用例覆盖的那一条，对应 `skill-upper` 的 coverage item。
_Avoid_: 覆盖点、覆盖目标

**测试规程**：
给测试用例排序、加启动与收尾动作的那一条，对应 `skill-upper` 的 test procedure。
_Avoid_: 测试脚本、测试流程

**测试数据项**：
编号 `DATA-…` 的条目，对应 `skill-upper` 的 test data item。

**测试环境项**：
编号 `ENV-…` 的条目，对应 `skill-upper` 的 environment item。

**测试用例**：
编号 `TC-…` 的条目，写前置条件、输入、预期结果与判据；对应 `skill-upper` 的 test case。
_Avoid_: 拿它指 case（评测用例）

**评测用例**：
`skill-upper` 落成后盘上的一条评测配置（`case.yaml` 一条、`cases/` 下一个文件），对应测评方案里某条规程排到的一条测试用例执行位次；同一测试用例被两条规程排到时落成两条评测用例。`skill-upper` 里叫 case。
_Avoid_: 把它当「测试用例」的同义词

**判据**：
测试用例的预期结果里能判「做到了／没做到」的每一条要求，对应 `skill-upper` 的 criteria（落成后写进 `judge.criteria` 或规则、脚本）。审查文档或测评方案好坏的规则不在这条里，那是 **判据文件** 里的条目。

**判据文件**：
交给独立核对者按条判定被审文档合格与否的审查规则文件（总则加编号条目，每条含「要回答」与「合格」），例如 `detailed-design` 的判据清单与测评方案独立复查的判据清单。
_Avoid_: 用例判据清单（测试用例预期结果里的判据见 **判据**）

**判官**：
判测试用例过不过的那一侧，对应 `skill-upper` 的 judge（rule_based、agent_judge、script）。

**回归用例**：
为防已修的问题再出现而留的评测用例，对应 `skill-upper` 的 regression case。

**编码规范类技能**：
项目自己已有的、讲代码该怎么写的技能（语言规范、编码风格规范等，一个或多个）。`coding-workflow` 需要语言判据时优先用编码规范类技能；一个都没有时才用 `shared-skills:language-idioms` 保底。
_Avoid_: 对方规范、地方开发规范、编码业务规范

**语言判据**：
目标语言里「怎么写不会出错、哪些是默认做法」的条目与判据，由编码规范类技能或 `shared-skills:language-idioms` 提供，引用时写来源与条目名。
_Avoid_: 语言惯例、语言规则
