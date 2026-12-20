# 两侧 README 的职责声明要不要互写、写到什么份上

Type: grilling
Status: resolved
Blocked by: （无）

## Question

地图「Not yet specified」留下的问题：`test-case-design` 与 `skill-upper` 各自的 `README`（写给人看的说明）要不要把两侧的职责边界与交接写进去、写到什么份上。`SKILL.md` 的边界声明已由「两个技能的入口分工：正式测试设计与直接建评测用例怎么分界」定为两边写明，「设计文档交给落成的接口：怎么读、怎么回填、怎么对账」也已点名 `test-case-design`。现在两份 `README` 的现状：

- `test-case-design` 的 `README.md` 已写「跑某个技能已有的评测用例、或照跑出来的结果改那个技能，不在这里——那是 `/skill-upper` 的活」，还写着第七份「只在点名要的时候出」；
- `skill-upper` 的 `README.md` 与 `README.zh.md` 的「What it does」「When to use」仍把 Scaffold、add or strengthen eval cases、review observations 等列为自己的活，没提 `test-case-design`，也没写「正式测试设计用 `test-case-design`」「落地方案归本技能」。

要定：

1. 两侧 `README` 要不要写职责边界与交接，写到什么份上（只写一段分工，还是也写入口与交接流程）；
2. `README` 与 `SKILL.md` 的说法怎么保持一致、要不要互指；
3. `test-case-design` 的 `README` 里随边界订正过时的说法（第七份的归属与产出者、落成与跑测的表述）与 `skill-upper` 的 `README`／`README.zh.md` 里与新分工冲突的条目怎么改。

## Answer

用户 2026-12-20 定：

1. **两侧 README 各加一小段固定的「分工」叙述**：只写三句——本技能负责什么、对方技能负责什么、两边在哪里交接（设计侧交六份测评方案；执行侧读六份写落地方案、落成、跑测、按结果改被测技能）；不写流程步骤与规则，那些留在 `SKILL.md` 与 `references/`。
2. **README 与 `SKILL.md` 保持一致、互指**：`README` 只写给人看的概述与分工，规则与操作细节以 `SKILL.md` 为准，不在 `README` 里复制一套；`README` 里可写一句「操作细节见 `SKILL.md`」。两边 `README` 都点名对方技能（`shared-skills:test-case-design`、`/skill-upper`）；两边 `SKILL.md` 也已由前面的票定为各自点名对方。说法有冲突时改 `README`；`skill-upper` 的 `README.md` 与 `README.zh.md` 两份内容保持一致。**`SKILL.md`、`references/` 等技能正式内容不得出现或指向 `README`**（用户定）。
3. **旧说法怎么改**：
   - `test-case-design/README.md`：
     - 「调用时要给什么」「产出什么」「管到哪为止」删去第七份（落地方案）的产出与做法，改成「六份测评方案」；写清落地方案、落成、跑测、按结果改被测技能用 `/skill-upper`。
     - 「什么时候会触发」保留设计侧触发语，补一句边界（`/skill-upper` 的活不在本技能）。
     - 文件结构只列留下的文件：删 `实施方案规格说明.md`、`评测方案/`、`harness/` 目录与 `check_landing.py`、`issue_ids.py`；`check_docs.py` 的说明改为「六份测评方案的契约检查（编号部分调通用编号管理技能）」。
     - 「三个脚本的脾气」一节跟着改：只讲 `check_docs.py`（六份部分）与它调用的通用编号技能，删 `check_landing.py`、`issue_ids.py` 的叙述。
   - `skill-upper/README.md` 与 `README.zh.md`：
     - 「What it does／功能概述」「When to use／使用场景」删去「Scaffold `evals/eval.yaml` 与 `cases/*.yaml`」「add or strengthen eval cases」「把观察转成回归用例」这类直接建／改用例的承诺，改为「读六份测评方案、写落地方案、落成、跑测、按结果改被测技能；要正式测试设计（六份测评方案）用 `shared-skills:test-case-design`」。
     - 观察捕获与审查保留在 `skill-upper` 自己的功能里；「把批准的观察转成回归用例」改为「经 `test-case-design` 补进测评方案后再落成」。
     - 两份语言版本同步改。
