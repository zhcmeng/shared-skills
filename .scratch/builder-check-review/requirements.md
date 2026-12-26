# 需求：设计审核与 builder check 技术检查改进

## Status

ready

2026-12-26 用户核对通过，状态改为 `ready`；同日回答 `skill-judge`：不进行。

## 范围内

| 项 | 内容 |
|:---|:---|
| 新增 `criteria-checker` agent | 新增插件自定义 agent `plugin/agents/criteria-checker.md`：frontmatter `name: criteria-checker`、`description`（按传入判据文件逐条核对判据符合性，不做 builder 式实施计划提问）、`tools: Read, Grep, Glob`、`model: sonnet`、`omitClaudeMd: true`。正文写 4 项输入参数（被审文档绝对路径、判据文件绝对路径、对照依据文档清单、代码根目录可选）、输入缺失处理、通用核对规则（按传入判据文件逐条核、不外加检查项、层级/范围边界条款两用、不适用按总则核、不写死架构/高层、条数、编号与 Erlang 条目名/条数）、判据形制分支路由、返回格式契约、复检限定。 |
| 判据形制分支路由 | agent 正文先识别判据文件形制再走分支：分支 A 带档位分组（如 `language-idioms/references/*.md`）——第一档 A 违反即不符合；第一档 B / 第二档有对应理由（实测依据 / 充分理由）即合格、无理由才报；第三档仅建议、未采用不算问题、自称遵循却写反才报；纯代码语法 / API 级条目对非代码设计文档快速判不适用、不列入输出；不标严重度、档位依据写进「问题与依据」；不写死条目名与条数，运行时读传入文件的档位分组与例外表述。分支 B 无档条目形制（如三份设计 `criteria.md`）——按总则与「要回答 / 合格」逐条判，不适用按总则表格核对，不外加条目。两分支共用边界条款两用规则。形制之外（如问题清单）——如实回一行「判据文件格式不支持核对」并停下。 |
| 返回格式契约 | 有不符合项只输出 4 行块 / 条（`判据：<编号与条目名>` / `位置：<小节标题或行号>` / `问题与依据：<一两句话>` / `改法要点：<一句话>`），条间空行，不加开头结尾总结，不设严重度字段；`language-idioms` 条目写 `判据：language-idioms <条目名>`。全部合格只回一行 `判据核对通过`。禁令：不写核对过程、不复述判据原文、不大段摘抄原文、不逐条给合格判据写理由、不加合格总结、不列 `language-idioms` 判不适用的条目。复检同格式，只列未满足项，不重复列已改好的条目。 |
| `coding-workflow` 阶段 1、2 改用 `criteria-checker` | 第 165 行「技术检查」按阶段写执行者：阶段 1、2 派 `criteria-checker`（`subagent_type: "shared-skills:criteria-checker"`，不传 `model` 参数，用户当次明确指定才覆盖）按本层 `criteria.md` 核对，传 4 项路径参数；目标语言在 `language-idioms/references/` 有对应判据文件时随本层 `criteria.md` 一并传入全量核，无对应不传不核。流程图第 59、67 行节点 `builder check` 改为 `criteria-checker`；第 167 行「不派 builder check」改为「不派 `criteria-checker` 或 builder check」；括号改为「不新增流程节点，不新增审查 skill：阶段 1、2 技术检查用 `criteria-checker`，开发阶段用 brainstorming builder check」。`frozen` 双条件、不适用豁免、用户批准环节不动。 |
| 阶段 1/2 分拣与复检 | 主模型逐条核实不盲改：违反判据的按「改法要点」或等价改法定点改；误报或越层的不改，向用户交代时写明不采纳及依据；能按判据和依据定的本轮定掉；不新建审查报告文件、不建 `reviews/` 目录。每轮改完用 `SendMessage` 唤醒同一个 `criteria-checker` 复检（告知本轮改动处），可反复进行、不限制次数，直到回 `判据核对通过`；复检只重读改动处与直接牵动处。`判据核对通过` 是技术检查通过的判定依据。 |
| 两门设计技能（阶段 1/2） | `architecture-design` 与 `high-level-design` 的 `SKILL.md`：第 26、36 行「经 builder check」改为「经 `criteria-checker` 检查」；第 39 行改为 `criteria-checker` 按路径读 `references/criteria.md` 核对 + 保留「若需把判据交给 builder check 或外部检查作额外输入，按条目名整条原样给出、不改格式、不删减」；删去「自带判据是能不能照着做」旧解释。 |
| 阶段 3 builder check 照 `superpowers:brainstorming` 原文 | `coding-workflow` 第 165 行涉及 builder check 的部分只引用 `superpowers:brainstorming` 原文，不复制其模板、不改写、不复述、不另加约束（不塞判据、不另加材料包或工具白名单、不限制 Bash、不另定返回格式、不改 `model` 参数、不写 model 约定）；删去冲突或重述句（「问题按意见的意图修：修完的标准是缺陷不再存在、判据要求的性质成立；意见要定的事项本轮定掉；修完逐条重问意见、逐处核对改动牵动的地方」）；三堆分拣与呈交照原文（一次派发、一轮问题，无复检；通过以用户批准为准）；保留 coding-workflow 自有部分（不另存审查报告、不建 `reviews/` 目录）。第 188 行删去「开发阶段一律按完整 Written Design 写并做 builder check，不适用原文的小改动短设计、不做 builder check 例外」排除句，恢复照 `brainstorming` 原文的规模分档（只引用原文，不重抄三档定义、升档句与可否决句）；保留判据栏目落位要求、「写前读 The Written Design 一节」、「阶段 1、2 的全局设计文档不套这个结构」。开发第 8 条实现中发现设计缺陷照原文重走 builder check 与用户批准（保留并引用原文）；七项判据仍只用于 `Ruling:` 与停止条件判断。 |
| 删除「只取问题清单（设计类决策票）」入口 | `architecture-design`、`high-level-design`、`detailed-design` 三份 `SKILL.md` 各删 5 处：第 3 行 description 触发语、第 8 行「何时用」里的触发语、第 16 行前置例外句、第 22 行「只取问题清单时不产出文档。」、第 37 行入口条目；设计技能只保留「完整设计（含照已有草稿按判据检查）」入口。 |
| 阶段 3 判据核对交 `criteria-checker` | 阶段 3 技术检查 = `superpowers:brainstorming` 的 builder check（照原文）+ `criteria-checker` 核对 15 条详细层判据：传 `stages/stage-design-N.md`、`plugin/skills/detailed-design/references/criteria.md`、依据文档（`architecture-design.md`、`high-level-design.md`、`nonfunctional-requirements.md`、`requirements.md`）、代码根目录；目标语言有对应 `language-idioms` 判据文件时一并传入。`detailed-design/SKILL.md` 第 26、36、39 行「判据整条交给 builder check」改为交 `criteria-checker` 按路径读取，保留判据原格式导出说明。 |
| `language-idioms` 判据核对方式 | 目标语言在 `language-idioms/references/` 有对应判据文件（如 Erlang → `erlang.md`）时必须随本层 `criteria.md` 一并传入，由 `criteria-checker` 全量独立逐条核；无对应文件不传不核。`erlang.md` 原文不改；不新增其它语言判据文件。 |
| 分发与版本 | `.claude/skills/package-offline-kit/include.json` 加 `plugin/agents/criteria-checker.md`（随离线包分发）；`plugin/.claude-plugin/plugin.json` 与 `.claude-plugin/marketplace.json` 版本号一起抬最后一位（1.46.7 → 1.46.8），两处一致。 |

## 范围外

| 项 | 内容 |
|:---|:---|
| 测评 | 本次不动测评：不改 `evals/` 下任何测试项 yaml、配置、`numbering.json` 与六份测评方案；不为 `criteria-checker` 建测评方案或测试项；不跑测、不改测；不修存量过期判据原文。已知与新规则冲突的测试项保持原样：`evals/coding-workflow-rules/cases/tp04-01-TC-23-architecture_applicable_approved.yaml`、`tp04-02-TC-24-high_level_applicable_approved.yaml`、`evals/architecture-design/cases/tp04-01-TC-8-question_list_only.yaml`、`evals/high-level-design/cases/tp04-01-TC-8-question_list_only.yaml`、`evals/detailed-design/cases/tp04-01-TC-9-list_questions_without_prerequisite.yaml`、`evals/detailed-design/cases/tp05-02-TC-11-hand_full_criteria_to_builder_check.yaml`。 |
| 第三方 skill | 不改第三方 `superpowers` 与 `mattpocock-skills` 技能（插件缓存与上游源码）；不重复、不覆盖、不修改其规则，自有技能只引用。 |
| `language-idioms` 文件 | 不改 `language-idioms/SKILL.md` 与 `references/erlang.md` 原文（其第 56、64、178 行按需读原文不动）；不新增语言判据文件。 |
| 其它 | 不写 `model` 参数规则（阶段 3 builder check 继续省略 `model`）；不改 `effort`；不改 `coding-workflow` 其它流程与阶段、`coding-workflow/references/plan.md`、`docs/`、`checks/`、`GLOSSARY.md` 与其它技能；不做落地后的新旧规则对照试跑。 |
| `skill-judge` | 用户明确不进行：不按 `shared-skills:skill-judge` 的判据核对现状、不出问题清单、不挑选旧问题，交付前不做复查。 |

## 触发条件

| 情形 | 说明 |
|:---|:---|
| 阶段 1、2 设计适用时走到技术检查 | 设计文档经 `domain-modeling` 后、用户批准前：派 `criteria-checker` 核对本层判据；改到回 `判据核对通过` 后交用户批准；批准后 `Status: frozen`。 |
| 阶段 3 开发详细设计走到技术检查 | 设计文档经 `domain-modeling` 后、`superpowers:writing-plans` 前：`superpowers:brainstorming` 的 builder check（照原文）+ `criteria-checker` 核对 15 条详细层判据；用户批准后进入 `writing-plans`。 |
| 实现中发现设计缺陷 | 停下改详细设计，照 `brainstorming` 原文重走 builder check 与用户批准，再更新实施计划、继续；缺陷涉及架构或高层全局设计时回对应阶段按阶段 1/2 规则改。 |
| 阶段 1、2 判不适用 | 照原文不要求技术检查，不派 `criteria-checker` 或 builder check。 |

## 核心流程

```mermaid
flowchart TD
  触发["按 coding-workflow 做阶段 1、2 或阶段 3 的完整设计"] --> 检查{"技术检查阶段"}
  检查 -->|"阶段 1、2 适用"| A["派 criteria-checker 按本层 criteria.md（及对应语言判据）核对"]
  A --> 结果{"全部符合？"}
  结果 -->|"是：回 判据核对通过"| 批准["用户批准，阶段 1、2 标 Status: frozen"]
  结果 -->|"否：按 4 行块列不符合项"| 修改["主模型逐条核实修改，用 SendMessage 唤醒同一个 criteria-checker 复检"]
  修改 --> 结果
  检查 -->|"阶段 3 详细设计"| B["superpowers:brainstorming 的 builder check（照原文）"]
  B --> C["criteria-checker 核对 15 条详细层判据（及对应语言判据）"]
  C --> 结果3{"判据全部符合？"}
  结果3 -->|"是：回 判据核对通过"| 批准3["按 brainstorming 原文交用户，用户批准后进入 superpowers:writing-plans"]
  结果3 -->|"否：按 4 行块列不符合项"| 修改3["主模型逐条核实修改，复检直到回 判据核对通过"]
  修改3 --> 结果3
```

## 输入与取值范围

| 项 | 边界 |
|:---|:---|
| 需求来源 | 以 `.scratch/builder-check-review/map.md` 与 6 张票（`issues/01`–`06`）的 `## Answer` 为唯一来源；`.scratch/builder-check-review/context/criteria-checker-verify.json` 为机制实测证据。 |
| 现有文件 | 待改：`plugin/skills/coding-workflow/SKILL.md`、`plugin/skills/architecture-design/SKILL.md`、`plugin/skills/high-level-design/SKILL.md`、`plugin/skills/detailed-design/SKILL.md`、`.claude/skills/package-offline-kit/include.json`、`plugin/.claude-plugin/plugin.json`、`.claude-plugin/marketplace.json`；新增 `plugin/agents/criteria-checker.md`。 |
| `criteria-checker` 接收的路径 | 被审文档绝对路径、判据文件绝对路径（本层 `criteria.md`，有语言判据时一并给）、依据文档清单、代码根目录（可选，给了才查代码事实）。 |

## 改动项与改动边界

| 项 | 边界 |
|:---|:---|
| 技能类需求判断 | 是技能类需求：改动 `plugin/skills/` 下技能包内影响模型使用的 `SKILL.md`，并新增插件 agent。`skill-judge`：不进行（用户 2026-12-26 回答）——不读判据、不出问题清单、不做交付前复查。 |
| 测评 | 不进行：用户明确指令「本次修改不要动测评」；不设测评阶段，不建测评方案与测试项、不跑测。 |
| 改动文件范围 | 只改上列文件（+ 新增 `plugin/agents/criteria-checker.md`），其余文件不动。 |
| 内容边界 | 全部按 6 张票的 `## Answer`：判定规则与返回格式落 `criteria-checker.md` 正文，触发、传参、分拣、复检动作落 `coding-workflow` 与设计技能正文；不在自有技能里重复、覆盖、修改第三方 skill 的规则；不写死 Erlang 条目与条数。 |
| 版本号 | `plugin/.claude-plugin/plugin.json` 与 `.claude-plugin/marketplace.json` 两处一致并抬最后一位（1.46.7 → 1.46.8）。 |

## 正常结果

| 情形 | 结果 |
|:---|:---|
| 阶段 1/2 设计适用 | `coding-workflow` 与两门设计技能派 `criteria-checker` 核对本层 `criteria.md` 与对应语言判据；全部合格回一行 `判据核对通过`；有不符合项按 4 行块列出；改到通过后用户批准，`Status: frozen`。 |
| 阶段 3 详细设计 | builder check 照 `superpowers:brainstorming` 原文执行；15 条详细层判据由 `criteria-checker` 核对；用户批准后进入 `superpowers:writing-plans`。 |
| 判据文件形制 | 三份 `criteria.md` 走分支 B；`language-idioms/references/erlang.md` 走分支 A；判据文件形制之外时回一行「判据文件格式不支持核对」。 |
| 仓库校验 | `bash checks/verify.sh` 通过；`include.json` 含新 agent 路径；两处版本号一致。 |

## 异常结果

| 情形 | 结果 |
|:---|:---|
| `criteria-checker` 缺必需输入 | 回一行缺失并停止，不猜判。 |
| 判据文件形制不支持 | 回一行「判据文件格式不支持核对」并停下。 |
| 判据核对有不符合项 | `criteria-checker` 按 4 行块列出；主模型核实后修改并复检，直到回 `判据核对通过`。 |
| 复检仍报的条目经核实属误报或越层 | 不改，向用户交代时写明不采纳及依据，不因该条无限复检。 |
| 检查中要求跳过检查或批准 | 按原文不能照做（`coding-workflow` 既有条款）。 |

## 怎么算做完

| 项 | 验收条件 |
|:---|:---|
| 文件改动 | 按范围内各项改好：`plugin/agents/criteria-checker.md` 新增；`coding-workflow`、`architecture-design`、`high-level-design`、`detailed-design` 的 `SKILL.md` 按 6 张票 Answer 改动；`include.json` 已加路径；`plugin.json` 与 `marketplace.json` 版本升到 1.46.8。 |
| 未越界 | `evals/`、`language-idioms` 原文、第三方插件缓存、其它未列文件均未改动；未写 model 约定；未重复或改写 `brainstorming` 规则。 |
| 仓库校验 | `bash checks/verify.sh` 通过。 |
| 版本一致 | `plugin/.claude-plugin/plugin.json` 与 `.claude-plugin/marketplace.json` 版本号一致。 |
| 不做测评 | 未建测评阶段，未跑测、未改 `evals/`。 |
| 交付前复查 | 用户明确不进行 `skill-judge`，不做交付前复查。 |
