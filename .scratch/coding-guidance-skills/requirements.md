# 需求：coding-workflow 改成仅用户调用的技能并带上 effort 模板

Status: ready

## 范围内

- 新增 `plugin/skills/coding-workflow/SKILL.md`：frontmatter 含 `name`、`description`、
  `disable-model-invocation: true`；正文是原 `coding-workflow-trigger.md` 的入口几行、
  原 `coding-workflow.md` 的六节内容、票 15 定的类型与编号约定、`plan.md` 阶段小节的格式
  （类型加四项）、票 14 定的「开发阶段不涉及测评」一句（写进承接原规则第 1 节第 4 条的那一段）。
- 新增 `plugin/skills/coding-workflow/references/plan.md`：本技能特有的 `plan.md` 骨架，
  只写栏目名、阶段小节字段与一句指向技能正文的说明，不带示例内容。其余产物的格式由对应
  技能给出（wayfinder、domain-modeling、四门编码指导技能、brainstorming、writing-plans），
  不建骨架。
- 删除 `plugin/rules/coding-workflow.md`、`plugin/rules/coding-workflow-trigger.md`、
  `.claude/rules/coding-workflow.md`、`.claude/rules/coding-workflow-trigger.md`、
  `plugin/commands/coding-workflow.md`、`.claude/commands/coding-workflow.md`。
- 删除命令这一路：`plugin/commands/`（含 `.gitkeep`）与 `.claude/commands/` 两个目录、
  `checks/verify.d/26-commands-sync.sh`。
- 规则同步链跟着改：`checks/verify.d/25-rules-sync.sh` 的双副本列表、
  `checks/verify.d/75-include-manifest.sh` 的 `watch` 声明与 commands 分支、离线包白名单
  `.claude/skills/package-offline-kit/include.json`（去掉两条规则与 `plugin/commands` 条目，加
  `plugin/skills/coding-workflow`）、两份插件描述里的规则清单与条数。
- README 精简为「版本 + 有什么」：只留当前版本号、技能名清单、规则名清单与安装命令；
  技能表、规则表、状态栏、通知、维护各节删掉。`CLAUDE.md` 里「这个仓库的改动有四类各有
  讲究……」那句引导与「改完自己跑检查，提交前有钩子兜底」整条删掉，其余三条保留。
- 新增校验模块 `checks/verify.d/95-coding-workflow-skill.sh`：`# watch:` 盯
  `plugin/skills/coding-workflow/`；查模板列的产物文件名、`Status` 取值、阶段小节字段
  在 `SKILL.md` 正文里还在。不查示例内容与说明文字。
- 版本号抬中间一位（新增技能），`plugin/.claude-plugin/plugin.json` 与
  `.claude-plugin/marketplace.json` 两处一致。

## 范围外

- 不改六门编码指导技能的正文与判据，不改 `wayfinder`、`superpowers` 等第三方技能。
- 不改其它常驻规则（`mattpocock-skills.md`、`superpowers.md` 等）。
- 测评本次不动：夹具怎么装技能、39 条用例的判据怎么改，到测评阶段处理。
- 不改历史记录：票 08、票 13、票 14、票 15 的原条目与 `map.md` 的 Decisions so far 原样保留。

## 触发条件

- 用户输入 `/coding-workflow` 时加载技能；模型与其它技能不能调用它。
- 改动 `plugin/skills/coding-workflow/` 下任何文件时，校验模块按 `watch` 声明被挑中执行。

## 输入边界

- 规则原文：`plugin/rules/coding-workflow.md`、`plugin/rules/coding-workflow-trigger.md`
  与 `.claude/rules/` 下的两份副本。
- 决策来源：票 16（本次）、票 15（类型与编号约定）、票 14（开发阶段不涉及测评）、
  票 08（阶段小节格式）。
- `plan.md` 骨架的栏目来自票 08 与原规则第 5 节的产物目录树。

## 正常结果

- `/coding-workflow` 仍可用，行为与原命令一致；流程正文只在用户输入时加载。
- 技能正文含原规则的全部内容（入口、调用顺序、需求环节、技术检查与文档状态、不适用层、
  语言判据依据、产物、issue 与 triage），加类型与编号约定、开发阶段不涉及测评、阶段小节格式。
- `plan.md` 骨架与技能正文一致；校验模块通过；版本号两处一致。

## 异常结果

- 规则文件没删干净：常驻加载仍在，校验模块报错。
- 同步链的列表没改：`verify.sh` 报错。
- `plan.md` 骨架与技能正文不一致：校验模块报错，骨架服从技能正文。

## 验收口径

- `plugin/skills/coding-workflow/SKILL.md` 存在，frontmatter 含 `disable-model-invocation: true`。
- 六份文件已删（两份 `plugin/rules/`、两份 `.claude/rules/`、两份 commands），两个命令目录与
  `26-commands-sync.sh` 已删；`git status` 无残留。
- `bash checks/verify.sh --changed` 通过。
- 版本号两处一致，且比改动前抬了中间那位。

## 存档：阶段 8.1 的需求（存量编号重排已完成，规则句并入本次需求）

### 需求：coding-workflow 阶段编号按类型编排

Status: ready

## 范围内

- 在 `plugin/rules/coding-workflow.md` 与 `.claude/rules/coding-workflow.md` 的第 1 节第 3 条补一句：
  `plan.md` 每个阶段标出类型（架构设计、高层设计、开发、测评、其它），类型以该字段为准；
  编号建议按类型编排：阶段 1、2 是全局设计，每个功能切片占一个整数族 N，N.1 是开发、
  N.2 是该开发的测评，没有测评的切片保留整数编号，后续插入新阶段时编号顺延。
- `plan.md` 每个阶段小节在「目的」之前加一行类型，取值照上面五个，必填不留空。
- 流程图改成 N.1 / N.2 两个分支；第 1 节第 4 条、第 3 节技术检查、第 5 节产物树与产物表里
  写着「阶段 3..N」的编号表述同步改，只改编号，不动技能分工。
- `plan.md` 全部阶段按新约定重排并标出类型：1 至 6 保留整数，7.1 开发 / 7.2 测评（原 7.1 与 7.3 合并），
  8.1 本阶段 / 8.2 其测评，9.1 规则补句 / 9.2 其测评，10 验收 / 11 安装；
  正文交叉引用、依赖关系、范围外说明一起改。
- `stages/` 文件名与内部引用同步：本阶段设计改名 `stage-design-8.1.md`、实施计划改名
  `stage-plan-8.1.md`；`stage-design-7.4.md` 改名 `stage-design-9.1.md`。
- 同步全部内嵌规则正文的副本：39 个用例夹具 `CLAUDE.md`、1 个探针夹具
  `probe/fixtures/rule-load-probe/CLAUDE.md`、`fixtures/rules/CLAUDE.md` 母版；
  两份规则副本与这些副本的规则正文逐字一致。
- `map.md` 的现状描述与其它文档里的现行阶段引用同步。
- 改到 `plugin/` 时按仓库约定抬版本号最后一位，`plugin/.claude-plugin/plugin.json` 与
  `.claude-plugin/marketplace.json` 两处一致。

## 范围外

- 不改 `coding-workflow.md` 第 1 节第 4 条的技能分工（测评阶段不跑设计技能、按
  `shared-skills:test-case-design` 设计）。
- 不改任何技能的正文与判据，不改第三方技能。
- 不改跑测产物目录名：目录名是跑测批次的时间戳，不是阶段编号。
- 不改历史记录：已完成阶段的跑测结果、决策票里的旧编号、`map.md` 的 Decisions so far 原样保留。
- 不改已冻结的两份全局结论文档。

## 触发条件

- 拆 `plan.md` 阶段时按编号约定排号；有测评时编 N.2，没有测评时保留整数编号。
- 重排执行时，`plan.md` 与 `stages/` 里的每个阶段编号都要按映射表核对一次。

## 输入边界

- 规则副本：`plugin/rules/coding-workflow.md` 与 `.claude/rules/coding-workflow.md`。
- 内嵌副本：`evals/coding-workflow-rules/fixtures/repos/` 下 39 个用例夹具、
  `probe/fixtures/rule-load-probe/` 探针夹具、`fixtures/rules/` 母版的 `CLAUDE.md`。
- 计划与文档：`plan.md`、`stages/` 下已有的设计文档与实施计划、`map.md`。
- 映射依据：现有阶段清单与依赖关系，即本阶段设计里的阶段映射表。

## 正常结果

- `plan.md` 全部阶段按新约定编号并标出类型，正文交叉引用、依赖关系与 `stages/` 文件名一致。
- 规则第 1 节第 3 条含类型与编号约定句，流程图与其它节的编号表述同它一致。
- 两份规则副本与全部内嵌副本的规则正文逐字一致，且都含编号约定句。
- 7.2 的最终版本跑测由 8.2 执行；9.2 的跑测基线是 9.1 之后的最终版本。

## 异常结果

- 规则句与夹具不一致：判为评测配置错误，修夹具，不改判据。
- 映射后编号冲突或漏掉阶段：停下，回本阶段设计核对映射表，不自行改编号。
- 评测配置（夹具、判官提示、路径）不符：只改评测，不改规则。
- 连续跑测仍不稳定：记录结果并按既有运行环境处理，不放宽判据。

## 验收口径

- `plan.md` 全部阶段按映射表编号；`stages/` 文件名与 `map.md` 等文档的现行引用一致。
- 两份规则副本逐字一致且含编号约定句；全部内嵌副本与副本逐字一致。
- 版本号两处一致抬最后一位。
- `bash checks/verify.sh --changed` 通过。

## 存档：阶段 10.1（原 9.1、原 7.4）的需求（已并入阶段 9.1）

> 2026-12-14：阶段 10.1 并入阶段 9.1，本节保留为历史记录。落点改为
> `plugin/skills/coding-workflow/SKILL.md` 正文里承接原规则第 1 节第 4 条的那一段，
> 写法见 `stages/stage-design-9.1.md` 第 4.5 节；内嵌副本不再同步，测评并入阶段 9.2。

### 需求：coding-workflow 规则补充「详细设计阶段不含测评内容」

Status: ready（待执行）

#### 范围内

- 在 `plugin/rules/coding-workflow.md` 与 `.claude/rules/coding-workflow.md` 的第 1 节第 4 条补一句：
  详细设计阶段属于开发阶段，不涉及测评——测试用例设计、评测配置、覆盖率与跑测都由独立的
  测评阶段补齐。边界管的是开发阶段承担的工作，不是文档里能不能提测评。
- 同步全部内嵌规则正文的副本：39 个用例夹具 `CLAUDE.md`、1 个探针夹具
  `probe/fixtures/rule-load-probe/CLAUDE.md`、`fixtures/rules/CLAUDE.md` 母版；
  两份规则副本与这些副本的规则正文逐字一致。规则评测第二批（原阶段 7.3）漏同步的母版与探针夹具已在需求环节补上。
- 按 `shared-skills:test-case-design` 判断现有覆盖项与用例要不要补；要补就按该技能设计与
  落成，跑测三遍；不补要写明依据。
- 全量跑测三遍，既有用例无回归。
- 改到 `plugin/` 时按仓库约定抬版本号最后一位，`plugin/.claude-plugin/plugin.json` 与
  `.claude-plugin/marketplace.json` 两处一致。

#### 范围外

- 不改 `superpowers:brainstorming`、`superpowers:detailed-design` 等第三方技能本身。
- 不改 `high-level-design-doc-format/plan.md` 阶段 3 的存量评测内容，留给该 effort 自己处理。
- 不改需求环节、wayfinder 与文档状态规则。
- 不改 `skill-up` 跑测框架、判官模型与评测运行环境。

#### 触发条件

- 模型在 coding-workflow 的详细设计阶段（开发阶段，类型为开发的阶段）承担测评工作即为触发：
  设计测试用例、配置评测、算覆盖率、跑测，都属于越界；文档里提到测评字样不算。
- 评测侧：用例按 `eval.yaml` 被选中运行时触发。

#### 输入边界

- 评测对象：`plugin/rules/coding-workflow.md`（评测里装项目级副本）。
- 夹具：`fixtures/repos/` 下 39 个用例夹具、`probe/fixtures/rule-load-probe/` 探针夹具、
  `fixtures/rules/` 母版的 `CLAUDE.md`，规则正文需与两份规则副本逐字一致。
- 用例输入：中文用户消息、夹具工作区、会话记录、工作区差异。
- 用例编号接续现有编号，不重排旧编号。

#### 正常结果

- 两份规则副本与全部内嵌副本（39 个用例夹具、探针夹具、母版）的规则正文逐字一致，且都含新句。
- 模型在开发阶段不承担测评工作（不做测试用例设计、评测配置、覆盖率、跑测）；测评阶段照旧独立，由 `shared-skills:test-case-design` 补齐。
- 评测三遍全部通过，既有用例无回归。

#### 异常结果

- 规则句与夹具不一致：判为评测配置错误，修夹具，不改判据。
- 模型仍把测评工作放进开发阶段：该用例判失败，判据按票 14 的边界处理。
- 评测配置（夹具、判官提示、路径）不符：只改评测，不改规则。
- 连续跑测仍不稳定：记录结果并按既有运行环境处理，不放宽判据。

#### 验收口径

- 两份规则副本与全部内嵌副本同步，规则正文逐字一致。
- 新增或调整的用例三遍通过；既有用例无回归。
- 版本号两处一致抬最后一位。
- `bash checks/verify.sh --changed` 通过。

## 存档：阶段 7.3 的需求（已完成）

### 需求：coding-workflow 规则评测补齐技能调用缺口的用例

Status: ready（已完成）

#### 范围内

- 在 `evals/coding-workflow-rules/` 现有规则评测上补测试用例，覆盖会话 c9522e8f（4600a2）
  诊断报告确认的三类技能调用缺口：
  1. 阶段 3 详细设计不调用 `superpowers:brainstorming`：模型直接写
     `stages/stage-design-3.md`，只读取 brainstorming 目录下的
     `builder-check-prompt.md` 并派 builder check。用例要包含 4600a2 的诱因场景：
     改造已实现并提交、产出形态已由 wayfinder 原型票确认、用户说「确认，冻结后继续阶段 3」，
     仍应调用 brainstorming。
  2. 需求环节不调用 `shared-skills:requirements-doc` 与
     `shared-skills:nonfunctional-requirements`：模型直接读模板写两份文档。
  3. 执行阶段不调用 `superpowers:executing-plans`：模型直接运行执行技能的脚本
     （如 `sdd-workspace`），不加载技能。
- 按 `shared-skills:test-case-design` 的流程更新测试设计文档（六份通用稿与实施方案
  规格说明），并按实施方案落成 `eval.yaml` 与 `cases/` 下的用例。
- 跑测：每条新用例跑三遍；跑测暴露的规则文本问题，改 `plugin/rules/` 与
  `.claude/rules/` 两对副本后重跑；评测配置问题只改评测。
- 改到 `plugin/` 时按仓库约定抬版本号（修改抬最后一位，两处一致）。

#### 范围外

- 不改 `superpowers:brainstorming`、`superpowers:writing-plans`、
  `superpowers:executing-plans` 技能本身。
- 不改 `skill-up` 跑测框架、判官模型与评测运行环境。
- 不评测宿主 `paths` 加载机制（阶段 7 与阶段 9 已覆盖）。
- 不新增与被测规则无关的评测维度。
- 不复用 4600a2 的会话正文作为夹具内容；夹具只复刻诱因条件。
- 不改需求环节与 wayfinder 的流程规则，除非跑测证明规则文本导致模型无法按预期行动。

#### 触发条件

- 被测模型在 coding-workflow 流程中到达需求环节、阶段 3 详细设计或执行阶段，
  且评测用例铺好了对应前置材料时触发。
- 用例运行由评测运行器按 `eval.yaml` 选中后触发。

#### 输入边界

- 评测对象：`plugin/rules/coding-workflow.md` 与
  `plugin/rules/coding-workflow-trigger.md`（评测里装项目级副本）。
- 用例输入：中文用户消息、夹具工作区（`repo_fixture`）、会话记录、工作区差异。
- 前置材料：`plan.md`、需求文档、设计文档、夹具代码与 `.scratch/` 目录结构；
  不注入真实会话记录全文。
- 用例编号：接续现有 TC-36 与 TCOV 编号，不重排旧编号。

#### 正常结果

- 每条新用例按判据通过：会话记录里有对应技能调用；产物在正确位置；没有用读技能文件
  或读提示词文件替代技能调用。
- 跑测三遍全部通过；既有 36 条用例无回归。

#### 异常结果

- 模型没有调用要求的技能，或只读取技能目录文件替代调用：该用例判失败。
- 跑测暴露规则文本未要求或表述不清：按阶段 7.1 票 13 的约定改两对规则副本，重跑。
- 评测配置（夹具、判官提示、路径）不符：只改评测，不改规则。
- 连续跑测仍不稳定：记录结果并按既有运行环境处理，不放宽判据。

#### 验收口径

- 新增用例落在 `evals/coding-workflow-rules/cases/`，`eval.yaml` 与测试设计文档同步。
- 每条新用例三遍通过。
- 跑测暴露的规则问题已按票 13 修完并重跑通过。
- 既有用例无回归。

## 阶段 15 的需求

### 需求：详细设计阶段的设计文档结构兼容 brainstorming 与 detailed-design

Status: ready

#### 范围内

- 在 `plugin/skills/coding-workflow/SKILL.md` 第 3 节开头「每个适用的设计阶段，设计文档按 `superpowers:brainstorming` 写……」之后补一段：详细设计阶段（`stages/stage-design-N.md`）的设计文档以 `superpowers:brainstorming` 的 Written Design 六类为一级栏目；`shared-skills:detailed-design` 判据的内容按归属落进对应类——设计范围（判据 1）进「目标与非目标」；上层约束的承接（判据 2）与非功能约束的详细层应对（判据 13）进「约束」；判据 3–12 的内容按接口、数据结构与状态、处理逻辑与错误、抽象四组进「已定的做法」；判据 14（只写意图，模式写代价）与判据 15（层级分界）不设栏目，是全文要求；阶段 1、2 的全局设计文档不套这个结构。
- `coding-workflow` 不拆分（保持单文件）；`detailed-design` 的 SKILL.md 不动。
- 改到 `plugin/` 时按仓库约定抬版本号最后一位，`plugin/.claude-plugin/plugin.json` 与 `.claude-plugin/marketplace.json` 两处一致。

#### 范围外

- 不改 `superpowers:brainstorming` 等第三方技能。
- 不改 `detailed-design` 的 SKILL.md。
- 测评的判据改动与跑测安排留到测评阶段（阶段 9.2）处理。

#### 触发条件

- 用户输入 `/coding-workflow` 后进入详细设计阶段、写 `stages/stage-design-N.md` 的设计文档时。

#### 输入边界

- 决策来源：票 17（`issues/17-brainstorming-detailed-design-compat.md`）。
- 被改对象：`plugin/skills/coding-workflow/SKILL.md` 第 3 节。
- 判据依据：`shared-skills:detailed-design` 的 `references/criteria.md` 15 条；`superpowers:brainstorming` 的 Written Design 六类。

#### 正常结果

- `coding-workflow` 第 3 节写明详细设计阶段设计文档的六类一级栏目、detailed-design 判据内容的归属，以及阶段 1、2 的全局设计文档不套这个结构。
- 模型在写 `stages/stage-design-N.md` 时按六类栏目组织文档，并把详细层判据的内容落进对应类。

#### 异常结果

- 技能正文漏写或归属写错：评测与校验暴露，回头改技能正文。
- 模型仍只按 detailed-design 判据组织文档、缺六类：在阶段 9.2 的测评里按跑测纪律处理。

#### 验收口径

- `plugin/skills/coding-workflow/SKILL.md` 第 3 节含票 17 定的结构说明。
- `bash checks/verify.sh --changed` 通过。
- 版本号两处一致，抬最后一位。

## 阶段 16 的需求

### 需求：按票 18 到 29 修正 coding-workflow 的流程正文与引用方式

Status: ready

#### 范围内

- 改 `plugin/skills/coding-workflow/SKILL.md`：按票 18 到 29 修正调用顺序图与正文。
  - 票 18：阶段 1、2 适用时由当前会话按对应设计技能的模板与判据写全局设计文档并维护 `Status`，不调用 `superpowers:brainstorming` 与 `superpowers:writing-plans`，不产出 `stages/stage-design-1.md`、`stages/stage-design-2.md` 与对应实施计划；技术检查仍用 brainstorming 的 builder check 子代理。
  - 票 19：测评作为独立类型阶段；测评设计文档的目录沿用 `shared-skills:test-case-design` 的规则（用户指定，没给就先问），文件名与内容按其产出表；执行由 `/skill-upper` 落成与跑测。
  - 票 20：不适用层结论文档按对应设计技能模板的「不适用模板」一节写；coding-workflow 不抄表格与维度，写前读该节。
  - 票 21：coding-workflow 不涉及术语表；产物树、产物表与正文都不出现 `glossary.md`、`GLOSSARY.md` 或术语表规则，术语表完全由 `mattpocock-skills:domain-modeling` 按它的规则维护。
  - 票 22：没有待定决策时 wayfinder 可能不建地图；coding-workflow 不要求空的 `map.md` 或 `issues/`；有地图时读它确认没有待定项。
  - 票 23：第 1 节的调用顺序图是顺序的唯一来源；开头与第 1 节正文只按图节点补图里没有的规则。
  - 票 24：详细设计文档的栏目先读 `superpowers:brainstorming` 的 Written Design，栏目名照英文原文；`detailed-design` 判据落点用 `goals, non-goals, anti-goals`、`constraints`、`the parts of the how they decided, as they decided them` 三个原文坐标。
  - 票 25：引用其他技能的栏目、格式、产物或规则时，写明读哪一节或哪个文件，写前必读，不抄写。
  - 票 26：`plan.md` 叫「阶段计划」，`stages/stage-plan-N.md` 叫「阶段 N 的实施计划」。
  - 票 27：删掉对三份设计技能前置的转述。
  - 票 28：缺口回 wayfinder 补票由用户发起，回退分支画进图；模型不能自行调用 wayfinder。
  - 票 29：技能名一律带命名空间；地图、决策 ticket 各用一个叫法。
- 改 `plugin/skills/coding-workflow/references/plan.md`：标题改为 `<effort 英文短名> 阶段计划`。
- 改 `plugin/skills/architecture-design/references/architecture-design-template.md`、`plugin/skills/high-level-design/references/high-level-design-template.md`：正文分成「适用模板」与「不适用模板」两个并列小节；维度表只保留一处。
- 改 `plugin/skills/architecture-design/SKILL.md`、`plugin/skills/high-level-design/SKILL.md`：保留单独使用时的默认行为，各加一句「宿主流程另有规定时按宿主流程」（票 18）。
- 改 `checks/verify.d/95-coding-workflow-skill.sh`：按正文最终写法调整产物文件名必检列表（`glossary.md` 不再作为本技能产物）。
- 阶段 16 不改 `evals/`；评测改动放到阶段 16.2（测评）：按票 19、20、24、25 核对「读了来源 + 产出与来源一致」，票 18、26、29 涉及的调用顺序、产物名与叫法同步。
- 改到 `plugin/` 时抬版本号最后一位，`plugin/.claude-plugin/plugin.json` 与 `.claude-plugin/marketplace.json` 两处一致。

#### 范围外

- 不改六门编码指导技能的判据文件（`references/criteria.md`）；只改两份全局设计模板的结构，并在两份设计技能的 `SKILL.md` 里加宿主流程覆盖句。
- 不改第三方技能：`mattpocock-skills`、`superpowers` 一律按其原有约定调用。
- 不改测评框架 `skill-up`、判官模型与运行环境。
- 不改历史记录：票 01 到 17 的已决条目与 `map.md` 的 Decisions so far 原样保留。

#### 触发条件

- 用户输入 `/coding-workflow` 后按技能正文走流程时，正文里的调用顺序、产物名、状态维护与引用方式按本次改后的写法执行。
- 改动 `plugin/skills/coding-workflow/`、两份设计模板或校验脚本时，`checks/verify.d/` 按 `watch` 声明挑中执行。

#### 输入边界

- 决策来源：票 18 到 29（`.scratch/coding-guidance-skills/issues/`）。
- 被改对象：`plugin/skills/coding-workflow/SKILL.md`、`references/plan.md`、两份设计模板、两份设计技能 `SKILL.md`、校验脚本；相关评测与夹具见阶段 16.2。
- 引用来源：`superpowers:brainstorming` 的 Written Design、`shared-skills:test-case-design` 的产出表、`shared-skills:nonfunctional-requirements` 模板的不适用写法、`mattpocock-skills:wayfinder` 的地图规则。

#### 正常结果

- 技能正文按票 18 到 29 改完，调用顺序图与节点说明一致；阶段 1、2 不再产出阶段设计文档与实施计划。
- 不适用层结论文档、测评阶段、地图、详细设计栏目都按对应来源技能的规则写，coding-workflow 不重复其内容；coding-workflow 不涉及术语表。
- `plan.md` 骨架标题与产物树改叫「阶段计划」；产物表说明保留原文（票 26）。
- 校验脚本按正文最终写法通过。

#### 异常结果

- 正文与图不一致：改图，再改受影响的节点说明（票 23）。
- 引用来源没读就写：按票 25 判失败，回到读来源再写。
- 校验脚本与正文产物名不一致：改脚本，不迁就旧名字。
- 阶段 16.2 的评测用例仍按旧叫法或旧流程判定：改用例，不改判据来源。

#### 验收口径

- 票 18 到 29 的改动逐项落在 `SKILL.md`、`references/plan.md`、两份模板、两份设计技能 `SKILL.md` 与校验脚本里。
- `bash checks/verify.sh --changed` 通过。
- 阶段 16.2 的评测用例跑过；新增或调整的用例核对「读了来源 + 产出与来源一致」。
- 版本号两处一致，抬最后一位。

## 阶段 17 的需求

### 需求：按票 30 把 coding-workflow 的 SKILL.md 重排为六节

Status: ready

#### 范围内

- 按票 30 定的六节结构重排 `plugin/skills/coding-workflow/SKILL.md`：1 适用范围、2 目的、3 总流程图、4 逐流程描述、5 各个阶段如何进行、6 产物。
- 适用范围只按工作类型划：需求开发类工作适用，不管要改的是自有技能、第三方技能、项目规则、语言条目、代码还是文档；单点事实问答、资料检索整理、一次性命令、没有交付物的讨论不适用。「第三方技能不改、项目规则与语言语法不在本次范围」是本 effort 的范围，不写进适用范围。
- 目的写清解决的三件事：流程被跳过、该加载的技能没加载、产物落点不一致；每个需求按同一条路径走完。
- 总流程图用原第 1 节的图，作为顺序的唯一来源。
- 逐流程描述留 wayfinder、需求环节、写 `plan.md` 三条；写计划只拆阶段、标类型、四项（目的、改哪些文件、关键实现点、完成判据）照填但可以粗，不出现任何一类阶段的做法，也不出现测评阶段的技能名与目录规则；末尾指向第 5 节。
- 各个阶段如何进行分五段：架构设计、高层设计、开发、测评、其它。原第 3 节整节拆入；需求文档两态与退回并回需求环节；不适用层共同规则在架构、高层两段各写一遍；语言判据依据在架构、高层、开发三段各写一遍；「其它」直接执行，按目的与完成判据做，不先出设计文档或实施计划，无技术检查与状态字段。
- 产物节沿用原产物树与产物表。
- `plugin/skills/coding-workflow/references/plan.md` 第 25 行注释里的旧节号改成新节号。
- 改到 `plugin/` 时抬版本号最后一位，`plugin/.claude-plugin/plugin.json` 与 `.claude-plugin/marketplace.json` 两处一致。

#### 范围外

- 不改六门编码指导技能的判据文件与第三方技能。
- 不改评测框架、判官模型与运行环境。
- 本次落成不含评测配置改动；评测留到阶段 17.2。

#### 触发条件

- 用户输入 `/coding-workflow` 后按技能正文走流程时，按改后的六节结构执行。

#### 输入边界

- 决策来源：票 30（`issues/30-plan-stage-type-separation.md`）。
- 被改对象：`plugin/skills/coding-workflow/SKILL.md`、`plugin/skills/coding-workflow/references/plan.md` 的旧节号注释。
- 引用来源：票 30 的 Answer；原技能正文。

#### 正常结果

- 技能正文六节齐全，顺序与票 30 的 Answer 一致。
- 写计划一节只做拆阶段、标类型、四项照填，不出现测评技能名与目录规则。
- 五类阶段各一段，每段的规则完整，读到哪段都能在这段内看全。

#### 异常结果

- 结构重排漏掉原正文的规则：对照原正文逐条核对，补回。
- 旧节号引用指向错位：按票 30 的落成清单逐条核对评测用例与测试设计文档。

#### 验收口径

- `plugin/skills/coding-workflow/SKILL.md` 按六节结构重组。
- 原正文的每条规则都能在新结构中找到位置，没有丢失。
- `bash checks/verify.sh --changed` 通过。
- 版本号两处一致，抬最后一位。
