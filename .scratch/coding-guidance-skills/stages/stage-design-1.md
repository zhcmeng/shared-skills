# 阶段 1 设计：requirements-doc

## 意图

需求环节要把纯需求落成一份文档，但「纯需求文档长什么样」此前没有固定结构。`to-spec` 的产物含 `Implementation Decisions` 与 `Testing Decisions`，不是纯需求，已移出流程。这门技能只提供纯需求文档的模板，让宿主按固定栏目整理。

## 目标

提供 `requirements.md` 的模板，八个栏目：`Status`、范围内、范围外、触发条件、输入边界、正常结果、异常结果、验收口径。

## 不做

- 不提供问题清单、不发起提问、不判定需求是否完整、不写文件。
- 不给填写示例、不写状态取值（取值由票 07 定）。
- 不管非功能约束：那归 `nonfunctional-requirements`。

## 约束

- 技能是上下文提供者，不接管流程：宿主读取模板并写文档。
- frontmatter 的 description 只写何时调用，与 `language-idioms` 的定法一致。
- 模板里只出现栏目标题和「这一栏写什么」，不出现具体问题——具体问题归 `nonfunctional-requirements` 的清单。

## 考虑过的做法

**触发语写多细**

- 写全（栏目加触发词列表）：`requirement-clarification` 的 description 就是这么写的，实测能正确触发。
- 只写何时调用：票 04 对 `language-idioms` 已定这一条，措辞越短越不容易在加载时占位置。

选了只写何时调用：`当需求要整理成纯需求文档时使用。`

**要不要给人看的 `README.md`**

- 建：`requirement-clarification` 有一份，说明触发时机、怎么用、不做什么、文件结构。
- 不建：仓库 18 门技能里 12 门没有；这门内容少，`SKILL.md` 四部分已说清。

选了不建。

## 已定的做法

**`plugin/skills/requirements-doc/SKILL.md`**

frontmatter：`name: requirements-doc`，description 写 `当需求要整理成纯需求文档时使用。`

正文四部分：

1. 这门技能做什么：提供 `requirements.md` 的模板；不提供问题清单、不发起提问、不判定需求是否完整、不写文件。
2. 怎么用：读取 `references/requirements-template.md`，按它的八个栏目整理纯需求文档。
3. 模板路径：`references/requirements-template.md`。
4. 与其它技能的分界：非功能约束的问题清单与文档模板归 `nonfunctional-requirements`；本技能只管纯需求文档的结构。

**`plugin/skills/requirements-doc/references/requirements-template.md`**

八个栏目，每栏一句话写「这一栏写什么」。

## 留给实施者

- 每栏那一句话的具体措辞。
- `SKILL.md` 正文的段落排版。
- 测试方案与跑测按 `plan.md` 阶段 1 的关键实现点第 5、6 条做，产出放 `evals/requirements-doc/`。
