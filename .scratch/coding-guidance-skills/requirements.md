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
