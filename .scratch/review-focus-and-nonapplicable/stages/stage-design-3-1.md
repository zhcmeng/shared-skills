# 实施子阶段 3-1 设计：四门技能写文档后列出最多 3 个章节标题

> 所在目录：`.scratch/review-focus-and-nonapplicable/stages/`（下文 `../` 指 `.scratch/review-focus-and-nonapplicable/`）。
> 依赖的全局设计：`../architecture-design.md`（本层不适用，`Status: frozen`）、`../high-level-design.md`（本层不适用，`Status: frozen`，故无高层子文档）。
> 需求：`../requirements.md`（`Status: ready`，引用 `## 范围内` 的「写文档后的章节提示」「章节的取值范围」「章节的挑选标准」「提示的适用场合」「落点」各条，`## 改动项与改动边界` 的 `requirements-doc`、`nonfunctional-requirements`、`architecture-design`、`high-level-design` 四行）；非功能：`../nonfunctional-requirements.md`（`Status: ready`，整份不适用）。

## Intent and the why

文档成品信息量太多，用户要么不看、要么不知道看什么；用户只审 3 项时该看哪几节，由写完文档的一方给出。四门技能（`requirements-doc`、`nonfunctional-requirements`、`architecture-design`、`high-level-design`）写完文档后，在交用户核对（或批准）的对话回复里列出最多 3 个章节标题：挑用户读完就能决定这份文档是否通过的章节（决策票 `.scratch/review-focus-and-nonapplicable/issues/01-review-focus-sections.md` 的 `## Answer`、`../requirements.md`「范围内」各条）。本子阶段把这条规则加进四份 `SKILL.md` 的「怎么用」节末尾（方案 A）。

## Goals, non-goals, anti-goals

**Goals**

- 四份 `SKILL.md` 的「怎么用」节末尾各加一段规则：写完文档后，在交用户核对（或批准）的对话回复里列出最多 3 个章节标题；挑用户读完就能决定这份文档是否通过的章节；项是文档里带标题的章节（含子小节）；只在一两节里有实质内容就给 1–2 节，不凑数；只有复述、格式的章节不给；不加「如果只审 3 项」这句说明，不加理由与位置；提示只在对话里，不写进文档。`nonfunctional-requirements`、`architecture-design`、`high-level-design` 三份另写「不适用时写的结论文档不给」（`requirements-doc` 没有不适用结论文档，不写这句）。

**设计范围**（判据 1）

- 本份设计涉及的模块：`requirements-doc`、`nonfunctional-requirements`、`architecture-design`、`high-level-design` 四份 `SKILL.md` 的「怎么用」节。改动范围对应 `../requirements.md` 的 `## 范围内` 的「写文档后的章节提示」「章节的取值范围」「章节的挑选标准」「提示的适用场合」「落点」各条，以及 `## 改动项与改动边界` 的四份 `SKILL.md` 行。
- 高层设计不适用且已冻结在总文档 `../high-level-design.md`（`## 适用性` 写明本层不适用，`Status: frozen`），无场景步骤编号。按 `../requirements.md` 的 `## 输入与取值范围`，本需求没有输入（没有运行时输入）；改动对象是四份 `SKILL.md` 的规则文本，输出是改后的四份 `SKILL.md`，与 `../requirements.md` 上述各条描述一致。

**Non-goals**

- 不改四门技能的判据与模板（`references/`），不改 `SKILL.md` 的其它小节。
- 不加文档栏目、不把提示写进文档；不加「如果只审 3 项」这句说明，不加理由与位置。
- 不改 `coding-workflow`、`detailed-design` 与其它文件（`evals/`、`GLOSSARY.md`、`checks/`）。
- 不适用时写的结论文档不给章节提示。

**Anti-goals**

- 给每份文档凑满 3 节（把只有复述、格式的章节列进来）。
- 在提示里写「如果只审 3 项」、理由或位置。
- 把规则写进判据、模板或文档栏目，而不是 `SKILL.md` 的「怎么用」。

## Constraints

- **上层约束的承接**（判据 2）：`../architecture-design.md` 与 `../high-level-design.md` 均为 `Status: frozen` 的「本层不适用」结论文档（`## 适用性`），无模块边界、依赖方向、跨组件数据流、通信协议、数据库结构、事务边界与部署形态约束需要承接，也不改这两份文档。
- **非功能约束的详细层应对**（判据 13）：`../nonfunctional-requirements.md` 为 `Status: ready` 的整份不适用结论文档，七类约束均无适用条目，本层无适用约束要落地。
- 判据 14（只写意图，模式写代价）：本设计不引入设计模式名或设计手法名。
- 判据 15（层级分界）：不补需求、不改全局设计结论、不写代码函数体与测试代码。
- 语言判据：本阶段补充技能清单（`mattpocock-skills:writing-for-agents`、`superpowers:writing-skills`）不含编码规范类技能，不指定外部语言判据来源；本设计只改 Markdown 规则文本，不涉及编程语言代码写法，不引用语言判据。
- 行号：下文标注的行号均指改动前文件行号，已按现文核对（`requirements-doc` 第 20 行后、`nonfunctional-requirements` 第 25 行后、`architecture-design` 第 34 行后、`high-level-design` 第 34 行后）；插入以给出的原文段落核对。

## Approaches

规则放在哪里的三选一，已在对话中由用户选定方案 A。

- **方案 A（已选）：各 `SKILL.md` 的「怎么用」节末尾各加一段规则（不新增二级标题）。** 四份位置一致、措辞统一；规则是写文档这一步的收尾动作。代价：夹在「怎么用」长节末尾，不如独立小节醒目。
- **方案 B（不取）：四份各新增二级小节。** 不取理由：四份技能各多一个标题，原有小节顺序被插入一段。
- **方案 C（不取）：按各技能结构分别放。** 不取理由：四份位置与措辞不统一，以后对照维护更难。

## The parts of the how they decided, as they decided them

**接口**

不适用。本份设计改的是 Markdown 规则文本，不新增或改动代码公开函数与跨模块调用接口；判据 3–7 无适用对象。

**数据结构与状态**

不适用。本份设计不新增或改动代码数据结构与运行时状态机（判据 8、9 无适用对象）。

**处理逻辑与错误**

写完文档后要做的判断（给使用四门技能的主持方用）：

1. 写完文档后，在交用户核对（或批准）的对话回复里，挑出用户读完就能决定这份文档是否通过的章节，最多 3 个；只在一两节里有实质内容就给 1–2 节，不凑数；只有复述、格式的章节不给。
2. 列出这些章节的标题：项是文档里带标题的章节（含子小节）；不加「如果只审 3 项」这句说明，不加理由与位置。
3. 不适用时写的结论文档不给；提示只在对话里，不写进文档。

本规则文本无循环；判据 11：规则文本无运行时错误代码，不涉及错误处理。

**抽象**

不适用。本份设计不声明代码接口、回调、类型参数或配置项等抽象（判据 12 无适用对象）。

### 逐处改动 A：`plugin/skills/requirements-doc/SKILL.md` 第 20 行后新增一段

插入位置：第 20 行 ``- `Status` 栏写文档当前的状态：所在流程规定了状态怎么写就照流程填；没有状态上下文就留空，不猜，也不写「需求里没有给」。`` 之后、第 22 行 `## 与其它技能的分界` 之前（空一行）。

新增段落（原文）：

```text
写完文档后，在交用户核对（或批准）的对话回复里列出最多 3 个章节标题：挑用户读完就能决定这份文档是否通过的章节；项是文档里带标题的章节（含子小节）；只在一两节里有实质内容就给 1–2 节，不凑数；只有复述、格式的章节不给。不加「如果只审 3 项」这句说明，不加理由与位置；提示只在对话里，不写进文档。
```

### 逐处改动 B：`plugin/skills/nonfunctional-requirements/SKILL.md` 第 25 行后新增一段

插入位置：第 25 行 `   已确认某项不设上限时，保留该口径，写成明确的禁止句「不得设置吞吐上限」；不发明有限数值。` 之后、第 27 行 `## 约束句的写法` 之前（空一行）。

新增段落（原文）：

```text
写完文档后，在交用户核对（或批准）的对话回复里列出最多 3 个章节标题：挑用户读完就能决定这份文档是否通过的章节；项是文档里带标题的章节（含子小节）；只在一两节里有实质内容就给 1–2 节，不凑数；只有复述、格式的章节不给。不适用时写的结论文档不给。不加「如果只审 3 项」这句说明，不加理由与位置；提示只在对话里，不写进文档。
```

### 逐处改动 C：`plugin/skills/architecture-design/SKILL.md` 第 34 行后新增一段

插入位置：第 34 行 ``派 `criteria-checker` 核对判据：被审文档 `architecture-design.md`，判据文件 `references/criteria.md`，依据文档 `requirements.md`、`nonfunctional-requirements.md`。派单方式、不符合项的分拣与判据导出照 `shared-skills:coding-workflow` 的「各阶段通用规则」第 1 条。`` 之后、第 36 行 `## 判据与模板路径` 之前（空一行）。

新增段落（原文）：同逐处改动 B。

### 逐处改动 D：`plugin/skills/high-level-design/SKILL.md` 第 34 行后新增一段

插入位置：第 34 行 ``派 `criteria-checker` 核对判据：被审文档为总文档 `high-level-design.md` 或场景步骤段子文档 `high-level-design/stage-N.md`，判据文件 `references/criteria.md`，适用文档规则照 `references/criteria.md` 总则；依据文档：总文档给 `requirements.md`、`nonfunctional-requirements.md`、`architecture-design.md`，场景子文档给被审子文档、总文档 `high-level-design.md`、`requirements.md`、`nonfunctional-requirements.md`、`architecture-design.md`。派单方式、不符合项的分拣与判据导出照 `shared-skills:coding-workflow` 的「各阶段通用规则」第 1 条。`` 之后、第 36 行 `## 判据与模板路径` 之前（空一行）。

新增段落（原文）：同逐处改动 B。

## What's left to the builder

- 按 A–D 在四份 `SKILL.md` 的指定位置插入所在段；插入后用 `git diff` 确认每份只多了这一段，其余行无 diff。
- 开发自带验证：四份 `SKILL.md` 新增段与 `../requirements.md`「怎么算做完」的「章节提示规则」对照（写明挑选标准、适用场合、不加「如果只审 3 项」与理由、位置，提示只在对话里）；`bash checks/verify.sh` 相关检查通过，无关的既有失败记录输出、不改动。
