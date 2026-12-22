# requirements-doc-flow-diagram 阶段计划

## 目标

给 `requirements-doc` 技能的需求文档模板加入「核心流程」栏目（mermaid flowchart，只描述需求）与表格内容分行规则（每条要点一行、`<br>` 换行），同步 `SKILL.md` 的规则并修掉 skill-judge 的 3 条旧问题；交付前按 skill-judge 复查并抬版本号。不做测评。

## 前提

- 两份需求文档已就绪：[requirements.md](requirements.md)、[nonfunctional-requirements.md](nonfunctional-requirements.md)，Status 都是 `ready`。
- wayfinder 没有待定决策：两轮 grilling 后无未定项，不建 `map.md` 与 `issues/`。
- 技能类需求：修改已有技能 `plugin/skills/requirements-doc/`（`SKILL.md`、`references/requirements-template.md`）；已按 `shared-skills:skill-judge` 判据核对现状出问题清单 3 条（中 2 条、低 1 条），3 条都选入 `requirements.md` 的范围内。
- 只改 `plugin/skills/requirements-doc/` 与版本号文件；其他模板与技能、`evals/`、`checks/`、已有 `.scratch/` 文档不改（见 `requirements.md` 的范围外）。
- 插件版本号：当前 `plugin/.claude-plugin/plugin.json` 与 `.claude-plugin/marketplace.json` 都是 1.46.3；交付前抬到 1.46.4。
- 验证入口：`bash checks/verify.sh --changed`；`python plugin/skills/skill-judge/scripts/check_links.py plugin/skills/requirements-doc`。

## 阶段

### 阶段 1：架构设计（不适用）

**类型**：架构设计

**目的**

本层不适用。依据：本次只改 `plugin/skills/requirements-doc/` 的 Markdown 模板与 `SKILL.md` 文本；不改变系统边界（技能的调用者与产物落点不变）、模块划分（不新增、不拆分技能与文件）、依赖方向（不新增技能包之间的依赖）、变化范围（限于 `requirements-doc` 技能包内的模板与正文）、技术与部署约束（不新增技术、不改交付方式）。

**改哪些文件**

- `architecture-design.md`（新建，正文只写「本层不适用」与依据）。
- 本阶段不产出 `stages/stage-design-1.md` 与对应实施计划。

**关键实现点**

按 `shared-skills:architecture-design` 模板的「不适用模板」写，写前读该节；不套适用模板栏目，不派 builder check；`Status` 走 `draft` → 用户确认 → `frozen`。

**完成判据**

用户确认判断与依据，`architecture-design.md` 的 `Status` 为 `frozen`。

**结论来源**

本计划提交时用户对阶段 1、2 是否适用的确认。

---

### 阶段 2：高层设计（不适用）

**类型**：高层设计

**目的**

本层不适用。依据：本次没有跨组件、跨模块的完整场景数据流，没有通信协议，没有持久化与事务边界；改动是一份技能包的模板与正文文本。

**改哪些文件**

- `high-level-design.md`（新建，正文只写「本层不适用」与依据）。
- 本阶段不产出 `stages/stage-design-2.md` 与对应实施计划。

**关键实现点**

同阶段 1（按 `shared-skills:high-level-design` 模板的「不适用模板」写）。

**完成判据**

同阶段 1。

**结论来源**

同阶段 1。

---

### 阶段 3：模板加入「核心流程」栏目与表格分行规则（已完成）

> 完成记录：`plugin/skills/requirements-doc/references/requirements-template.md` 三处改动到位：顶部说明改十栏与表格分行规则，「触发条件」后插入「核心流程」栏与 mermaid flowchart 示例，「范围内」示例表格改写示范同项多行与 `<br>` 换行；`grep` 核对十个栏目顺序正确、`九个` 0 处；`check_links.py` 无坏链，`bash checks/verify.sh --changed` 全部通过；改动尚未提交（用户未要求提交）。

**类型**：开发

**目的**

把 `plugin/skills/requirements-doc/references/requirements-template.md` 改成十个栏目：新增「核心流程」栏目（mermaid flowchart，只描述需求），并把表格内容的写法改为每条要点一行、`<br>` 换行。

**改哪些文件**

- `plugin/skills/requirements-doc/references/requirements-template.md`
- `stages/stage-design-3.md`、`stages/stage-plan-3.md`（本阶段的设计文档与实施计划）

**关键实现点**

- 按开发阶段流程走：通过 Skill 工具发起 `superpowers:brainstorming`，配 `shared-skills:detailed-design`（按需读 `shared-skills:language-idioms`）；写 `stages/stage-design-3.md` → 通过 Skill 工具发起 `mattpocock-skills:domain-modeling` → builder check → 用户批准 → `superpowers:writing-plans` 写实施计划 → 计划确认 → 执行。
- 新增「核心流程」栏目，位置在「触发条件」之后、「输入与取值范围」之前；栏目写什么、mermaid flowchart 示例（沿用报表导出示例：触发 → 日期范围是否超过 90 天 → 正常结果下载四列 Excel 文件 / 异常结果提示「一次最多导出 90 天」并且不生成文件）。
- 图只描述需求：节点用需求方看得懂的业务语言，不出现模块、组件、接口、数据表、调用顺序、状态机这类实现概念；图做总览、表格做逐条细节，节点名与表格「情形」「项」一致；单一路径也画单线图，没有流程时该栏写「本需求没有流程」；其他栏目不配图。
- 表格规则：同一个「项」「情形」有多条要点时，每条要点占一行表格行，第一列每行写同一个项名；一条要点内部需要分段或分点时用 `<br>` 换行；要点内可用行内 Markdown（加粗、行内代码、链接）；示例表格按新格式改写。
- 不改其余栏目的标题与顺序；其他技能模板不改。

**完成判据**

- `stages/stage-design-3.md` 经 builder check 与用户批准；`stages/stage-plan-3.md` 经用户确认并执行。
- `requirements-template.md` 有十个栏目，新增的「核心流程」栏含 mermaid flowchart 示例，表格分行与 `<br>` 换行规则与示例到位；其余栏目结构不变。
- `python plugin/skills/skill-judge/scripts/check_links.py plugin/skills/requirements-doc` 无坏链；`bash checks/verify.sh --changed` 通过（版本号提示留待阶段 5）。
- 用户确认表述与需求文档一致。

**结论来源**

[requirements.md](requirements.md) 的「范围内」「改动项与改动边界」。

---

### 阶段 4：`SKILL.md` 同步规则并修掉三条旧问题（已完成）

> 完成记录：`plugin/skills/requirements-doc/SKILL.md` 五处改动到位：description 补反向边界；第 8、14、18 行去掉「九个」「八个」并改为按模板的栏目说；第 14 行规则改为核心流程栏用 mermaid 流程图、其余栏目按模板给的表头以表格给出；删「模板路径」一节；`grep` 核对全部通过；`check_links.py` 无坏链，`bash checks/verify.sh --changed` 全部通过；改动尚未提交（用户未要求提交）。

**类型**：开发

**目的**

让 `plugin/skills/requirements-doc/SKILL.md` 与阶段 3 的新模板一致（核心流程栏用图、其余栏目按表头用表；不写死栏目数量），并修掉 skill-judge 的 3 条旧问题（description 反向边界、栏目数写死两处、模板路径重复）。

**改哪些文件**

- `plugin/skills/requirements-doc/SKILL.md`
- `stages/stage-design-4.md`、`stages/stage-plan-4.md`

**关键实现点**

- 按开发阶段流程走（同阶段 3）。
- 「怎么用」的规则：「除 Status 外，每栏按模板给的表头以表格给出」改为「核心流程栏用 mermaid 流程图，其余栏目按模板给的表头以表格给出」。
- 旧问题 1：description 补反向边界（不整理非功能约束，非功能约束归 `nonfunctional-requirements`）。
- 旧问题 2：第 8 行「九个栏目」与第 14 行「按它的九个栏目」不写死数字，按模板的栏目说。
- 旧问题 3：删「模板路径」一节（第 24–26 行），模板路径只在「怎么用」里出现一次。
- 其余正文不动。

**完成判据**

- `stages/stage-design-4.md` 经 builder check 与用户批准；`stages/stage-plan-4.md` 经用户确认并执行。
- `SKILL.md` 的规则与新模板一致，不写死栏目数量，description 有反向边界，模板路径只出现一次；按 skill-judge 判据，3 条旧问题不再成立。
- `python plugin/skills/skill-judge/scripts/check_links.py plugin/skills/requirements-doc` 无坏链；`bash checks/verify.sh --changed` 通过（版本号提示留待阶段 5）。
- 用户确认表述与需求文档一致。

**结论来源**

[requirements.md](requirements.md) 的「范围内」；skill-judge 问题 1、2、3。

---

### 阶段 5：交付前复查与版本号（已完成）

> 完成记录：按 `shared-skills:skill-judge` 复查 `plugin/skills/requirements-doc/`：本次新引入 4 处问题（模板规则与示例的命名不一致、「mermaid flowchart」与「mermaid 流程图」混用、去掉「除 Status 外」后 Status 栏归属不明、`SKILL.md` 第 18 行用词重复）全部修掉，再复查没发现问题；旧问题 1、2、3 确认不再成立；`check_links.py` 无坏链；`plugin/.claude-plugin/plugin.json` 与 `.claude-plugin/marketplace.json` 版本号同为 1.46.4；`bash checks/verify.sh` 与 `--changed` 均通过；用户已确认复查报告。本阶段不建测评阶段、不跑测评；改动尚未提交（用户未要求提交）。

**类型**：其它

**目的**

按 `requirements.md` 的「怎么算做完」与技能类需求规则，在阶段 3、4 完成后、交付前按 `shared-skills:skill-judge` 判据复查 `requirements-doc` 技能包，修掉本次新引入的问题，并把插件版本号抬最后一位。

**改哪些文件**

- 复查发现新问题需要修时：`plugin/skills/requirements-doc/SKILL.md`、`plugin/skills/requirements-doc/references/requirements-template.md`
- 版本号：`plugin/.claude-plugin/plugin.json`、`.claude-plugin/marketplace.json`（1.46.3 → 1.46.4）

**关键实现点**

- 按 `shared-skills:skill-judge` 判据对 `plugin/skills/requirements-doc/` 逐面检查；问题清单在对话里出、不落盘。
- 本次改动新引入的问题必须修掉；3 条旧问题确认不再成立，仍有剩余则继续修；修完再复查。
- 复查通过后抬版本号：只抬最后一位，两处一致（1.46.4）；本次不建测评阶段、不跑测评。

**完成判据**

- 复查报告中本次新引入的问题为 0；3 条旧问题不再成立。
- `plugin.json` 与 `marketplace.json` 版本号一致，均为 1.46.4。
- `bash checks/verify.sh` 通过。
- 用户确认报告。

**结论来源**

[requirements.md](requirements.md) 的「改动项与改动边界」与「怎么算做完」。

---

## 依赖关系

阶段 1、2 不适用，不产出设计内容（只给结论文档冻结）；阶段 3 依赖阶段 1、2 的结论冻结；阶段 4 依赖阶段 3 完成（`SKILL.md` 的规则同步以新模板的栏目与写法为准）；阶段 5 依赖阶段 3、4 完成。

本计划没有测评阶段：`requirements.md` 的范围外写明不做测评、不改 `evals/`。

## 范围外

见 [requirements.md](requirements.md) 的范围外：不改 `nonfunctional-requirements`、`architecture-design`、`high-level-design`、`detailed-design`、`coding-workflow` 等技能的模板与正文；其他模板的表格格式不按新格式改；不改设计文档已有的图；不回溯改写已有 `.scratch/` 下的 `requirements.md`；不做测评、不改 `evals/`；不改 `checks/` 校验脚本。
