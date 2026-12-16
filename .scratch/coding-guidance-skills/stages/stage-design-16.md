# 阶段 16 设计：按票 18 到 29 修正 coding-workflow 的流程正文与引用方式

> 依赖的全局设计：[architecture-design.md](../architecture-design.md)（`frozen`）、[high-level-design.md](../high-level-design.md)（`frozen`，本层不适用）。
> 需求：[requirements.md](../requirements.md)（`ready`），阶段 16 的需求见其「阶段 16 的需求」。决策：[票 18](../issues/18-stage-1-2-no-brainstorming.md) 至 [票 29](../issues/29-skill-names-and-terms-unified.md)。

## intent and the why

`coding-workflow` 的正文与它引用的第三方技能、两份设计模板、校验脚本和评测之间有 12 处不一致（票 18 到 29）。最严重的三类：

1. 阶段 1、2 按旧写法要调用 `superpowers:brainstorming` 与 `superpowers:writing-plans`，产出 `stages/stage-design-1.md`、`stages/stage-design-2.md`，但详细设计文档的规则只适用于开发阶段；这两份产物没有定义，也与 `detailed-design` 的适用边界冲突（票 18）。
2. 正文多处重复第三方技能的内容（六类栏目、不适用表格、术语表、地图完成条件、writing-plans 的硬要求），正文与来源一旦有出入，模型照正文写出来的东西就是错的（票 24、25）。
3. 调用顺序在开头、图、第 1 节条目里各写一遍，改一处漏一处（票 23）。

用户已在票 18 到 29 逐条定完方案。本轮只把方案落进文件，不再重新讨论方案。

## goals, non-goals, anti-goals

**goals**

- 票 18 到 29 的每一项都落在 `SKILL.md`、`references/plan.md`、两份设计模板、校验脚本与评测里。
- 调用顺序只在第 1 节的图里写一次；开头与第 1 节条目只补图里没有的规则。
- 正文使用第三方技能的栏目、格式、产物或规则时，写明读哪一节或哪个文件，写前必读，不抄内容。
- 阶段 1、2 不再产出阶段设计文档与实施计划；测评阶段由 `shared-skills:test-case-design` 设计、`/skill-upper` 执行。
- 技能名一律带命名空间；地图、决策 ticket 各用一个叫法；`plan.md` 叫「阶段计划」。

**non-goals**

- 不改六门编码指导技能的判据文件（`references/criteria.md`），只改两份全局设计模板的结构。
- 不改 `mattpocock-skills`、`superpowers` 等第三方技能。
- 不改测评框架 `skill-up`、判官模型与运行环境。
- 不改票 01 到 17 的已决条目与 `map.md` 的 Decisions so far。
- coding-workflow 不涉及术语表，不写 `glossary.md`、`GLOSSARY.md` 或调用 `domain-modeling` 的规则。

**anti-goals**

- 在开头保留第二份顺序叙述，或让图与节点说明各说一套。
- 在正文抄第三方的六类栏目、不适用表格、地图完成条件或术语表规则；改了来源却漏改正文。
- 阶段 1、2 仍产出 `stage-design-1.md`、`stage-design-2.md`，或仍调用 `writing-plans`。
- 只改正文、不改校验脚本与评测，留下脚本报错或用例按旧叫法判定。

## constraints

**架构设计约束的承接（detailed-design 判据 2）**

| 架构设计里的约束 | 本设计的做法 |
|:---|:---|
| 流程正文放 `plugin/skills/coding-workflow/`，`disable-model-invocation: true` 的技能只由用户输入名字触发 | 只改正文与骨架；frontmatter 不动 |
| `plugin/` 下的东西都会随插件发给每个使用者 | 只改技能正文、骨架与模板；测试用例、设计稿留在仓库根的 `evals/`、`.scratch/`，不放进技能目录 |
| 两份插件描述的 `version` 两处一致 | 两处同抬最后一位：`1.45.14` 改为 `1.45.15` |
| 修改原有内容抬版本号最后一位 | 按此抬 |
| 第三方技能不改，按其原有约定调用 | 只改 coding-workflow 与两份自有模板，第三方技能的文件不动 |

本设计不改架构设计里的任何一条。

**非功能约束（detailed-design 判据 13）**

`nonfunctional-requirements.md` 的结论是本需求不涉及非功能约束，不适用。

**其它约束**

- 第 1 节的图是顺序的唯一来源。先改图，再按图改开头与第 1 节条目（票 23）。
- 引用第三方内容时，只写读哪一节或哪个文件，不写内容摘要（票 25）。
- 两份模板的维度表只保留一处；coding-workflow 不抄表格与维度（票 20）。
- 评测改动只改受影响的用例、夹具与测试设计文档，不改判据来源。

## approaches

**做法 A（采用）：逐票落成，先图后文，引用来源。**

按票 18 到 29 的顺序改：先改第 1 节的图，再按图改开头与第 1 节条目；第 2、3、4、5 节逐条改；然后改骨架、两份模板、校验脚本与评测；最后抬版本号。每处改动都能对应到一张票。正文不再保留第二份顺序叙述，第三方内容改为引用。

**做法 B（不采用）：只改正文，不改校验脚本与评测。**

正文改完后，`95-coding-workflow-skill.sh` 仍要求 `glossary.md` 出现在正文里，会因为票 21 的删除而报错；评测仍按旧六类栏目与旧产物名判定，会与票 24、26、29 冲突。正文、脚本、评测三处必须一起改。

**做法 C（不采用）：把第三方内容继续抄在正文里，只把措辞改得与来源一致。**

这仍然是第二份副本。来源一改，正文就过期；而且票 24、25 已经把方向定为「引用 + 写前读 + 评测核对」。继续抄写与已决方案相反。

**落点：仓库工作区。** 改 `plugin/skills/coding-workflow/`、两份设计模板、`checks/verify.d/` 与 `evals/coding-workflow-rules/`；不新开技能目录，不新增流程节点。

## the parts of the how they decided, as they decided them

### SKILL.md 开头与第 1 节

- 开头总述删掉顺序复述，改成「调用顺序见第 1 节的图」；保留入口规则「每个需求从 wayfinder 开始、模型不能自行调用」（票 23）。
- 开头「没有待定决策时 map、issues 建出来是空的也照常继续」改成「wayfinder 可能不建地图；本技能不要求空的 `map.md` 或 `issues/`，直接进入需求环节；有地图时读它确认没有待定项」（票 22）。
- 开头「是否建 ticket、是否建 `glossary.md`」整段删掉，只留「决策 ticket 由 `mattpocock-skills:wayfinder` 建，有需要定夺的决策才建」；术语表整句删除（票 21）。
- 第 1 节的图改成：阶段 1、2 适用时当前会话读模板与判据写全局设计文档 → builder check → 用户批准 → `Status: frozen`，不产出阶段设计文档与实施计划；开发阶段保持 `brainstorming` + `detailed-design` + `language-idioms` → builder check → 用户批准 → `stage-design-N.md` → `writing-plans` → 执行；测评阶段写 `test-case-design` → 用户确认 → `/skill-upper`；图末尾加缺口回退边（票 18、19、28）。
- 第 1 节第 1 到 4 条改成按图节点的补充说明：wayfinder 节点写入口与「可能不建地图」；需求环节节点指向第 2 节；`plan.md` 节点写拆分依据、阶段 1、2 的适用性判断与「适用时当前会话写、不调 brainstorming 与 writing-plans、不产出 stage-design-1/2 与对应实施计划」；开发阶段节点写技能组合、技术检查与「不涉及测评」；测评阶段写目录与文件名按 `test-case-design` 的产出表、执行由 `/skill-upper`（票 18、19、23）。
- 阶段 1、2 不通过 Skill 工具发起 `shared-skills:architecture-design` / `shared-skills:high-level-design`，由当前会话读模板与判据写；技术检查读 `superpowers:brainstorming` 的 `builder-check-prompt.md` 派子代理，不发起 brainstorming 技能。第 4 条「只读 SKILL.md 或 builder-check-prompt.md 不算发起技能」限定为开发阶段的 brainstorming 与 detailed-design 调用，避免与阶段 1、2 的检查路径冲突（票 18）。
- 第 1 节第 3 条保留 `plan.md` 的五个栏目、类型字段、编号建议；`plan.md` 改叫「阶段计划」（票 26）。

### SKILL.md 第 2 节

- 第 1 条删掉「它的硬要求是设计获批后调 `writing-plans`」这句转述，只留「需求环节没有设计文档」（票 25）。
- 第 6 条把「回 wayfinder 补票」改成「请用户输入 `/mattpocock-skills:wayfinder` 补一张决策 ticket 并等待，模型不能自行调用该技能」（票 28）。
- 第 7 条删掉三列表格与四个维度的写法，改成按 `shared-skills:nonfunctional-requirements` 模板的「模板说明：不适用时的写法」一节写，写前读该节（票 25）。

### SKILL.md 第 3 节

- 开头改成：开发阶段的设计文档按 `superpowers:brainstorming` 写，实施计划按 `superpowers:writing-plans` 写；阶段 1、2 的全局设计文档由当前会话按对应设计技能的模板写，不调用 `brainstorming`（票 18）。
- 详细设计段删掉六类中文栏目名，改成：写 `stages/stage-design-N.md` 前先读 `superpowers:brainstorming` 的 Written Design；一级栏目名、顺序与每栏内容照原文，栏目名用英文原文，正文中文；`detailed-design` 判据 1 进 `goals, non-goals, anti-goals`，判据 2、13 进 `constraints`，判据 3–12 进 `the parts of the how they decided, as they decided them`，判据 14、15 是全文要求（票 24）。
- 开发阶段一律按完整 Written Design 写并做 builder check，不适用 brainstorming 原文的「小改动短设计、不做 builder check」例外（票 06、24）。
- 技术检查改成：阶段 1、2 在 `Status: frozen` 之前检查，开发阶段在 `writing-plans` 之前检查；仍用 `brainstorming` 的 builder check 子代理，四门技能判据作为额外输入（票 18）。
- 「谁写文档谁维护状态」改成：需求文档归需求环节；阶段 1、2 的全局设计文档归当前会话；开发阶段设计文档归 `brainstorming`；不适用层结论文档归当前会话（票 18）。
- 不适用层处理：删掉「正文一段即可」与示例代码块；改成按两份模板的「不适用模板」一节写，写前读该节，不抄表格与维度（票 20）。
- 「不适用层不经 brainstorming、不派 builder check、不进 writing-plans、不执行」保留；删掉「三份技能的前置只检查 Status，冻结即满足」（票 27）。
- 实现阶段设计缺陷：`writing-plans` 的 `Spec` 字段限定为开发阶段的 `stages/stage-design-N.md`（票 18）。

### SKILL.md 第 4 节

- 删掉 `references/<language>.md` 与「条目名」的内部路径写法，改成按 `shared-skills:language-idioms` 的引用规则写条目名，引用前读该技能（票 25）。
- 落点保留：设计文档写在依赖该判据的决定处；实施计划写在 `Global Constraints` 对应那一行。

### SKILL.md 第 5 节产物

- 产物树：`map.md`、`issues/` 标「可能不存在」；删掉 `glossary.md`；删掉 `issues/` 下的 `NN-<英文短名>.md` 文件名细节，按 `docs/agents/issue-tracker.md` 的约定（票 25）；`plan.md` 叫「阶段计划」；`stage-design-N.md`、`stage-plan-N.md` 标开发阶段；产出者写全名（票 21、22、26、29）。
- 产物表：`map.md`、`issues/` 说明「可能不存在，按 `docs/agents/issue-tracker.md` 的约定」；删掉 `glossary.md` 行；`architecture-design.md`、`high-level-design.md` 的产出者改成「阶段 1、2 当前会话」；`plan.md` 的说明保留原文，不加「阶段计划」字样（票 26）；开发阶段产物标「开发阶段」；加一行测评设计文档说明——六份按其产出表、第七份按需、目录由用户指定、不固定在本树内（票 19、21、22）。
- 表下说明：「不放第三方技能的默认目录」；测评设计文档不在本树内；读写 `.scratch/` 前读 `docs/agents/issue-tracker.md`；目录名与决策 ticket 文件名用英文小写连字符（票 19、25、29）。

### references/plan.md

- 第 1 行标题改成 `# <effort 英文短名> 阶段计划`（票 26）。栏目与阶段字段不动。

### 两份设计模板

- `architecture-design-template.md`、`high-level-design-template.md` 各分成 `## 适用模板` 与 `## 不适用模板` 两个并列小节：现有栏目放进「适用模板」，原来的「模板说明：不适用层的结论文档（不写进产出文档）」标题去掉，内容放进「不适用模板」；维度表只保留一处。
- 现有栏目从 `##` 降为 `###`，产出文档里仍用 `##`；模板顶部说明写清这一点。
- `architecture-design/SKILL.md`、`high-level-design/SKILL.md` 的「产出」「下一步」保留单独使用时的默认行为，各加一句「宿主流程另有规定时按宿主流程」（票 18）。

### 校验脚本

- `checks/verify.d/95-coding-workflow-skill.sh` 的产物文件名必检列表删掉 `glossary.md`（票 21）。其余检查项保留。

### 阶段 16.2 的评测（不在阶段 16 改）

- 阶段 16 是开发阶段，不涉及测评：不改 `evals/` 下的测试设计文档、用例与夹具，不跑测（票 14、19）。
- 阶段 16.2 由 `shared-skills:test-case-design` 出六份设计文档，`/skill-upper` 落成与跑测；受影响用例与夹具按票 19、20、24、25 改成核对「读了来源 + 产出与来源一致」，票 18、26、29 涉及的调用顺序、产物名与叫法同步改。
- 新增或调整的用例覆盖：阶段 1、2 不调用 brainstorming 与 writing-plans；不适用层读模板「不适用模板」；详细设计栏目读 Written Design 且用英文原文；缺口回 wayfinder 由用户发起；两份设计技能的宿主覆盖句。

### 全文

- 技能名一律带命名空间，包括第 3 节实现阶段的两处 `superpowers:executing-plans`、`superpowers:subagent-driven-development`；地图、决策 ticket 的叫法统一（票 29）。

### 版本号

| 文件 | 原值 | 新值 |
|:---|:---|:---|
| `plugin/.claude-plugin/plugin.json` 的 `version` | `1.45.14` | `1.45.15` |
| `.claude-plugin/marketplace.json` 的 `plugins[0].version` | `1.45.14` | `1.45.15` |

## what's left to the builder

- 两份模板「适用模板」下栏目用 `###` 还是保持 `##`：本设计定为 `###`，产出文档里用 `##`；模板顶部说明要写清这一点，避免模型照抄 `###`。
- `95-coding-workflow-skill.sh` 的必检列表：删掉 `glossary.md` 后，确认正文里其余产物名仍全部出现；脚本注释里「产物文件名」的说法不变。
- 阶段 16.2 的评测用例编号、夹具目录名与判官提示：按 `shared-skills:test-case-design` 与 `/skill-upper` 的现有约定处理，设计不预列编号；只定核对口径「读了来源 + 产出与来源一致」。
- 阶段 16 完成后只跑 `bash checks/verify.sh --changed`，不跑 `skill-up`；版本号两处一致为 `1.45.15`。
- 阶段 16.2 的测评由 `test-case-design` 出文档、`/skill-upper` 执行；本设计不写测评用例。