# 实施子阶段 3-1 设计：wayfinder 阶段只管需求

> 所在目录：`.scratch/coding-workflow-wayfinder-boundary/stages/`（下文 `../` 指 `.scratch/coding-workflow-wayfinder-boundary/`）。
> 依赖的全局设计：`../architecture-design.md`（本层不适用，`Status: frozen`）、`../high-level-design.md`（本层不适用，`Status: frozen`，故无高层子文档）。
> 需求：`../requirements.md`（`Status: ready`，引用 `## 范围内` 的「wayfinder 阶段的界线」「界线判据」「界线适用的入口」「回退规则的限定」「地图完成条件」「各处表述一致」「版本号」各条）；非功能：`../nonfunctional-requirements.md`（`Status: ready`，整份不适用）。

## Intent and the why

现行 `coding-workflow` 沿用 `mattpocock-skills:wayfinder` 原文的完成条件（「没有待定项」＝没有待定的决策），并在总则与需求环节第 6 条把「需要用户定夺的缺口」一律送回 wayfinder 补票；wayfinder 原文与 grilling 也不区分需求层与实现层，实现细节会被提前到 wayfinder 阶段定。实际存量里票数多的需求，票大多落在规则、格式与实现细节，而且定得过早、后面又被推翻。用户确认把界线改为「wayfinder 只管需求（方向、范围、规格）」：wayfinder 阶段只定需求层决策，写法、组织、落地层的方案留给后续设计阶段；地图完成条件按需求层判；回退规则只把需求缺口送回 wayfinder。本子阶段把这组规则写进 `plugin/skills/coding-workflow/SKILL.md`，并抬版本号。

## Goals, non-goals, anti-goals

**Goals**

- `plugin/skills/coding-workflow/SKILL.md`：在 `mattpocock-skills:wayfinder` 一节写明界线（界线本体、判据与括号类目、适用入口、地图完成条件按需求层判、实现层取舍不回 wayfinder 的说明）；第 3 节流程图、第 4 节总则、第 4 节需求环节第 6 条的表述与界线对齐。
- 版本号 `1.46.26` → `1.46.27`（`plugin/.claude-plugin/plugin.json` 与 `.claude-plugin/marketplace.json` 两处）。

**设计范围**（判据 1）

- 本份设计涉及的模块：`coding-workflow`（`plugin/skills/coding-workflow/SKILL.md`）。改的是该文件中 wayfinder 界线与相关表述的规则文本；处理范围对应 `../requirements.md` 的 `## 范围内` 的「wayfinder 阶段的界线」「界线判据」「界线适用的入口」「回退规则的限定」「地图完成条件」「各处表述一致」「版本号」各条，以及 `../requirements.md` 的 `## 改动项与改动边界` 中 `plugin/skills/coding-workflow/SKILL.md`、版本号文件两行。
- 高层设计不适用且已冻结在总文档 `../high-level-design.md`（`## 适用性` 写明本层不适用，`Status: frozen`），无场景步骤编号。按 `../requirements.md` 的 `## 输入与取值范围`，本需求没有输入（没有运行时输入）；改动对象是 `SKILL.md` 的规则文本，输出是改后的规则文本与两处版本号，与 `../requirements.md` 上述各条描述一致。

**Non-goals**

- 不改 `mattpocock-skills:wayfinder`、`mattpocock-skills:grilling` 两个第三方技能本身。
- 不改 `plugin/skills/coding-workflow/references/` 下的模板（含 `references/plan.md`）与其他流程节点。
- 不改 `GLOSSARY.md`、`evals/`、`checks/`、其它技能与判据。

**Anti-goals**

- 留下与新界线冲突的旧表述（需要用户定夺的「缺口」不限定需求层、地图完成条件仍按「没有待定项」）。
- 把实现层（写法、组织、落地）的取舍写回 wayfinder 阶段。
- 改动 `coding-workflow` 其它流程节点的规则。

## Constraints

- **上层约束的承接**（判据 2）：`../architecture-design.md` 与 `../high-level-design.md` 均为 `Status: frozen` 的「本层不适用」结论文档（`## 适用性`），无模块边界、依赖方向、跨组件数据流、通信协议、数据库结构、事务边界与部署形态约束需要承接，也不改这两份文档。仓库级约束（`CLAUDE.md`）：本次改 `plugin/` 下原有技能内容，交付前把版本号最后一位抬一次（`1.46.26` → `1.46.27`），`plugin/.claude-plugin/plugin.json` 与 `.claude-plugin/marketplace.json` 两处保持一致。
- **非功能约束的详细层应对**（判据 13）：`../nonfunctional-requirements.md` 为 `Status: ready` 的整份不适用结论文档，七类约束均无适用条目，本层无适用约束要落地。
- 判据 14（只写意图，模式写代价）：本设计不引入设计模式名或设计手法名。
- 判据 15（层级分界）：不补需求、不改全局设计结论、不写代码函数体与测试代码。
- 语言判据：本设计只改 Markdown 规则文本，不涉及编程语言代码写法，无适用的语言判据条目，不引用。
- 行号：下文标注的行号均指改动前（`1.46.26`）文件行号，已按现文逐行核对（`SKILL.md` 第 30、31、72、80、89 行）；整行替换以该行原文核对，子串替换以给出的精确子串核对。

## Approaches

- **方案 A（已选）：在 wayfinder 一节写界线本体，其余三处做最小文字对齐。** 界线本体（一句判断标准、括号类目、适用入口、地图完成条件、实现层取舍的去向）集中写在 `mattpocock-skills:wayfinder` 一节；第 3 节流程图、总则、需求环节第 6 条只改与界线冲突的措辞，不重复写界线。
- **方案 B（不取）：在四处各写一遍界线判据。** 不取理由：同一界线在四处重复，改一处就要同步四处；`../requirements.md` 的 `## 范围内`「各处表述一致」要求的是口径一致，不是重复。
- **方案 C（不取）：只改 wayfinder 一节，其余三处不动。** 不取理由：流程图「没有待定项」、总则与需求环节第 6 条「需要用户定夺的缺口」会与新界线冲突；`../requirements.md` 的 `## 范围内`「地图完成条件」「回退规则的限定」「各处表述一致」各条要求同步。

## The parts of the how they decided, as they decided them

**接口**

不适用。本份设计改的是 Markdown 规则文本，不新增或改动代码公开函数与跨模块调用接口；判据 3–7 无适用对象。

**数据结构与状态**

不适用。本份设计不新增或改动代码数据结构与运行时状态机；`Status` 取值与含义的文字属于规则文本修改对象，不是代码数据结构。

**处理逻辑与错误**

规则文本改后的判断顺序：

1. 一条决策出现（wayfinder 阶段的提问或决策票）：按「定下来会改变对外可观察的行为或产物吗」判断；会＝需求层（方向、范围、规格），按 wayfinder 规则提问、建决策票、收进地图；不会＝实现层（写法、组织、落地），不在 wayfinder 定，留给当前设计阶段按自己的流程交用户选。
2. 地图完成条件：需求层的决策都已定、没有待定的需求项，就可以进入需求环节；实现层待定项不进 wayfinder，不纳入完成条件。
3. 设计或实现阶段发现需要用户定夺的需求缺口：请用户输入 `/mattpocock-skills:wayfinder` 补一张决策 ticket；实现层取舍不回 wayfinder。

本规则文本无循环，判断按上述顺序各执行一次（判据 10 的终止条件与次数上限无循环适用）。判据 11：规则文本无运行时错误代码，`criteria-checker` 的输入失败（缺路径等）按现有机制处理，本次不改。

**抽象**

不适用。本份设计不声明代码接口、回调、类型参数或配置项等抽象（判据 12 无适用对象）。

### 逐处改动 A：`plugin/skills/coding-workflow/SKILL.md`

以下每处给出替换范围与替换后的完整文字；未列出的行保持原样。

#### A1. 第 30 行（整行替换）

替换范围：

```text
   │  有地图时按 `mattpocock-skills:wayfinder` 的地图完成条件确认没有待定项；
```

替换后：

```text
   │  有地图时按 `mattpocock-skills:wayfinder` 的地图完成条件确认没有待定的需求项；
```

#### A2. 第 31 行（整行替换）

替换范围：

```text
   │  没有待定决策时可能不建地图
```

替换后：

```text
   │  没有待定的需求决策时可能不建地图
```

#### A3. 第 72 行（子串替换）

替换范围：

```text
任意节点发现需要用户定夺的缺口
```

替换后：

```text
任意节点发现需要用户定夺的需求缺口
```

#### A4. 第 80 行（整行替换）

替换后：

```text
每个需求都先跑，由用户输入 `/mattpocock-skills:wayfinder` 发起，模型不能代替用户输入或自行调用。wayfinder 阶段只管需求（方向、范围、规格）：本流程中凡走 wayfinder 的地方都只管需求，不区分首次发起与后续回退补票；哪些地方用 wayfinder 按原有规则。界线按这条判：定下来会改变对外可观察的行为或产物的（职责边界、覆盖范围、触发条件、产物形态、流程规则），属于需求层，在 wayfinder 阶段定；只是写法、组织、落地方式变的（措辞、章节排布、引用还是复述、副本同步、检查工具、评测用例），留到后续设计阶段。先确认当前需求是否已经跑过 `mattpocock-skills:wayfinder`：没有，就要求用户输入 `/mattpocock-skills:wayfinder` 并等待；已经跑过，有地图时读它，按 `mattpocock-skills:wayfinder` 的地图完成条件确认没有待定的需求项（方向、范围、规格层的决策都已定即可；实现层的待定项不进 wayfinder，不纳入完成条件，留到后续设计阶段），再从需求环节继续。没有待定的需求决策时可能不建地图或决策 ticket，照常进入下一步；本技能不要求空的 `map.md` 或 `issues/`，直接进入需求环节。决策 ticket 由 `mattpocock-skills:wayfinder` 建，有需要定夺的需求决策才建。实现层的取舍不回 wayfinder，留给当前设计阶段按自己的流程（阶段 1、2 走各自的设计技能；开发阶段按 `superpowers:brainstorming` 的 lay out the approaches）交用户选。本流程中 wayfinder 阶段向用户提问，每次只问一个问题，等用户回答后再问下一个，每题按 `mattpocock-skills:grilling` 的要求给推荐答案；`mattpocock-skills:grilling` 要求一轮问完 frontier 时，在本流程里拆开逐个问。用户一次回答了后面几个问题的，记下已答部分，从还没回答的问题接着问，不重复问已答的。
```

#### A5. 第 89 行（子串替换）

替换范围：

```text
需要用户定夺的缺口（多方案取舍、影响范围边界）
```

替换后：

```text
需要用户定夺的需求缺口（多方案取舍、影响范围边界）
```

### 逐处改动 B：版本号两处

- `plugin/.claude-plugin/plugin.json` 第 4 行：`"version": "1.46.26"` → `"version": "1.46.27"`。
- `.claude-plugin/marketplace.json` 第 9 行：`"version": "1.46.26"` → `"version": "1.46.27"`。

## What's left to the builder

- 实施时按 A1–A5、B 逐处替换；替换后在 `plugin/skills/coding-workflow/SKILL.md` 确认：`按 \`mattpocock-skills:wayfinder\` 的地图完成条件确认没有待定的需求项` 出现 2 次（第 30 行流程图与 wayfinder 一节）；`需要用户定夺的缺口` 不再出现；`任意节点发现需要用户定夺的需求缺口` 与 `需要用户定夺的需求缺口（多方案取舍、影响范围边界）` 出现；界线判据与括号类目、`实现层的取舍不回 wayfinder` 出现在 wayfinder 一节。
- 抬两处版本号，`bash checks/verify.sh` 中与本次改动相关的检查通过；无关的既有测试失败记录输出、不改动它。
- 开发自带验证：规则文本核对、其余文件无 diff、两处版本号均为 `1.46.27`。
