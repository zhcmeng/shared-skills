# 阶段 3 实施计划：high-level-design 产出文档形态

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** 让 high-level-design 技能产出的 `high-level-design.md` 九个内容栏目以表格给出、每个跨组件场景配一张 Mermaid 时序图，判据与模板把这一形态写成合格标准。

**Architecture:** 只改两份参考文件并新增一份范例。判据（`criteria.md`）是形态的权威来源，先改判据；模板（`high-level-design-template.md`）照判据的列名写表头、示例与图骨架；范例照模板与判据写一份完整文档，供用户核对形态；最后跑全量检查、抬版本号。改的是 Markdown 文本，没有可运行的代码，验证靠逐条核对与仓库检查脚本。

**Tech Stack:** Markdown、Mermaid `sequenceDiagram`、`bash checks/verify.sh`。

**Spec:** `.scratch/high-level-design-doc-format/stages/stage-design-3.md`（阶段 3 设计，已获用户批准）。它开头引用的全局设计文档 `.scratch/high-level-design-doc-format/architecture-design.md` 与 `.scratch/high-level-design-doc-format/high-level-design.md` 均为本层不适用、已冻结，执行时不需要改动。

## Global Constraints

以下各条逐字取自 Spec，每个任务的要求都隐含这一节。

- 不改 `plugin/skills/high-level-design/SKILL.md` 的流程说明。
- 不改十个栏目标题与顺序（Status 加九个内容栏目）。
- 不改 14 条判据的实质内容：判据问什么、什么算合格的事实标准不动，只补形态。判据 3、6 问的是参与场景的交接方，模块与外部系统都算；设计把外部交互方写明，是澄清参与范围，不是改变判据问什么；模块名规则只管模块。
- 不涉及测评：覆盖项、用例、夹具与跑测归阶段 4。
- 判据 13（层级分界）只查内容边界，不要求形态，总则里照 architecture-design 的写法把它排除在外。
- 改动碰 `plugin/skills/high-level-design/references/` 下两份文件；另新增一份核对用范例 `.scratch/high-level-design-doc-format/sample-high-level-design.md`；交付时改两个版本号文件。不碰 `SKILL.md`、不碰 `evals/`。
- 实施顺序：先改判据，再改模板，核对两者一致，产出范例，最后检查与交付。
- 模板每个内容栏目的表头与判据各条列名逐条一致；时序图骨架与判据 3 的图要求一致。
- 范例是完整文档，按判据 1–12、14 穷举（Spec 里的示例内容表只示形态）；判据 13 不核对。

仓库规则（来自 `CLAUDE.md` 与用户常驻规则）：

- 改文件用 Read / Edit / Write，不用脚本批量替换。
- 正文不用 emoji 这类非 BMP 字符。
- 版本号只在 `plugin/` 下有实际变动时抬，抬最后一位：`plugin/.claude-plugin/plugin.json` 与 `.claude-plugin/marketplace.json` 两处必须一致。
- 本计划不写 `git commit` 步骤；提交与推送等用户发话。

## Review Focus

Spec 隐含、而仓库检查脚本查不出来的五处，每处落到 owning task 的核对步骤里。

1. 判据 13 被顺手加上形态要求 → Task 1 步骤 6 核对判据 13 只有末尾一句「本条只查内容边界，不要求形态」。
2. 模板表头与判据列名不一致（同一栏目两处列名不同）→ Task 2 步骤 7 逐栏对照。
3. 模板示例格里混进规则说明（实施者照抄进产出）→ Task 2 步骤 7 核对示例格只放示例内容。
4. 模式代价表被写成独立栏目或落到文末 → Task 2 步骤 7 核对它紧跟在事务边界表之后。
5. 范例拿 Spec 的示例内容表当全文、没有按判据穷举 → Task 3 步骤 9 按判据 1–12、14 逐条核对。

---

### Task 1: 改判据 `criteria.md`

**Files:**
- Modify: `plugin/skills/high-level-design/references/criteria.md`

**Interfaces:**
- Consumes: Spec 的「判据的写法」一节——总则原文、判据 1–14 的改后「合格」文字。实施者读 Spec 原文照抄，不另拟文字。
- Produces: 各条判据的列名，供 Task 2 的模板表头逐条对齐：
  - 判据 1：场景、起点、终点
  - 判据 2：场景、触发方式、触发方与触发动作或事件、触发前提
  - 判据 3 步骤表：步、发起方、输入、输出、去向
  - 判据 5：数据或消息、来源、去向、落盘存储
  - 判据 6：参与者对、协议或通道、同步或异步、请求或消息名、发起方、应答方、用于哪一步
  - 判据 7：存储、存什么、写方、读方、表与字段、表之间关系
  - 判据 8：写操作、事务起止、一致性手段
  - 判据 9：场景、步、成功输出
  - 判据 10：步骤、失败后谁处理、已写数据怎么回滚或补偿、用户或调用方看到什么、超时动作、超时值与重试次数、出处
  - 判据 11：约束、应对手段或留给哪一层
  - 判据 12：约束内容、原因、来源
  - 判据 14：模式名、解决什么问题、代价、替代方案、什么时候该移除

- [ ] **Step 1: 读 Spec 与现网判据**

Read `.scratch/high-level-design-doc-format/stages/stage-design-3.md` 的「判据的写法」一节，以及 `plugin/skills/high-level-design/references/criteria.md` 全文。

Expected: 现网判据 14 条，「合格」里没有任何表格列名；Spec 该节给出总则一段与判据 1–14 的改后文字。

- [ ] **Step 2: 文件头加总则一段**

在 `criteria.md` 第 3 行（开头说明）之后、第 5 行（判据里出现的数字那一段）之前，插入 Spec 的总则原文：

> 除判据 13 外，每条判据的「合格」里写明的表格与图是合格标准的一部分；对应内容散写成段落，不算合格。

Expected: 总则一段位于文件头，文字与 Spec 一字不差。

- [ ] **Step 3: 改判据 1–4 的「合格」**

按 Spec「判据的写法」里判据 1、2、3、4 的改后文字，替换这四条现网的「合格」行。「要回答」行不动。

Expected: 判据 1、2 以「以表给出，列为……」开头；判据 3 含「每个场景配一张 Mermaid 时序图」与步骤表五列；判据 4 的「去向」列写「下一组件、外部交互方或存储」。

- [ ] **Step 4: 改判据 5–8 的「合格」**

按 Spec 改判据 5、6、7、8 的「合格」行。

Expected: 判据 6 列名首列是「参与者对」，并含「参与者对指两个参与方（组件或外部交互方）之间的通信」。

- [ ] **Step 5: 改判据 9–12 的「合格」**

按 Spec 改判据 9、10、11、12 的「合格」行。

Expected: 判据 9 含「末行的『步』列写『末行』」；判据 10 的第四列列名是「用户或调用方看到什么」。

- [ ] **Step 6: 改判据 13、14 的「合格」**

判据 13：现网「合格」原文末尾加一句「本条只查内容边界，不要求形态。」，其余一字不动。判据 14：按 Spec 改。

Expected: 判据 13 的「合格」里除末尾这一句外没有表格、列名、图的要求（Review Focus 1）。

- [ ] **Step 7: 核对判据与 Spec 一致**

Run: `grep -n "以表给出\|列为\|时序图\|本条只查内容边界" C:/Study/shared-skills/plugin/skills/high-level-design/references/criteria.md`

Expected: 判据 1、2、5–12 各有一处「以表给出，列为……」；判据 3 出现「时序图」；判据 13 只出现「本条只查内容边界」。逐条与 Spec 原文对读，文字一致。

- [ ] **Step 8: 扫非 BMP 字符**

Run: `grep -nP '[^\x00-\x{FFFF}]' C:/Study/shared-skills/plugin/skills/high-level-design/references/criteria.md`

Expected: 无输出。

---

### Task 2: 重写模板 `high-level-design-template.md`

**Files:**
- Modify: `plugin/skills/high-level-design/references/high-level-design-template.md`

**Interfaces:**
- Consumes: Task 1 产出的判据列名（见 Task 1 的 Produces）；Spec 的「模板的写法」一节、「示例内容」表、「时序图骨架」代码块、「不适用层的结论文档」一节。
- Produces: 模板的十个栏目（Status 加九个内容栏目）、各栏表头、示例行、数据流栏的时序图骨架、文末「模板说明：不适用层的结论文档」一节。Task 3 的范例照这份模板写。

- [ ] **Step 1: 读 Spec 相关节与现网模板**

Read Spec 的「产出文档的栏目形态」表、「时序图的画法」、「不适用层的结论文档」、「模板的写法」（含示例内容表与时序图骨架），以及现网模板全文。

Expected: 现网模板 33 行，每栏一句说明，第 3 行写「不规定表格列或时序图种」。

- [ ] **Step 2: 改开头一句**

把现网模板第 3 行整句替换为 Spec「模板的写法」第一条的原文（每个内容栏目的正文以表格给出；「数据流」栏的每个跨组件场景按下面的骨架配时序图；示例行是占位，换成实际内容时一并换掉；十个栏目标题与顺序不动）。

Expected: 第 3 行不再出现「不规定表格列或时序图种」。

- [ ] **Step 3: 写「场景清单」与「数据流」两栏**

「场景清单」：保留一句说明，接表头（场景、起点、终点）与 Spec 示例行。

「数据流」：保留一句说明，接三组表——触发条件表、步骤表、跨组件数据表，每组给表头与 Spec 的示例；步骤表之后给 Spec 的时序图骨架代码块（`mermaid` 围栏，`sequenceDiagram`）。

Expected: 步骤表五列是步、发起方、输入、输出、去向；示例四步，编号 1–4；时序图骨架三条消息，与步骤 1、2、4 对应（步骤 3 写存储，不画）。

- [ ] **Step 4: 写「通信协议与消息」「持久化」「事务边界」三栏**

每栏保留一句说明，接表头与 Spec 的示例行。「事务边界」栏的表之后紧跟一张五列模式代价表（判据 14 的列：模式名、解决什么问题、代价、替代方案、什么时候该移除），表前一句说明：某栏里出现模式名时，在该栏的表后附这张表，它不是独立栏目。

Expected: 通信协议表首列是「参与者对」；模式代价表紧跟事务边界表之后（Review Focus 4）。

- [ ] **Step 5: 写「成功流转」「失败与超时流转」「非功能约束的高层应对」「跨阶段数据约束」四栏**

每栏保留一句说明，接表头与 Spec 的示例行。成功流转示例两行：步骤行与末行（末行「步」列写「末行」，「成功输出」格写「最终产出：……」）。

Expected: 失败与超时流转表七列，列名与判据 10 一致。

- [ ] **Step 6: 加文末「模板说明：不适用层的结论文档（不写进产出文档）」一节**

按 Spec「不适用层的结论文档」一节给两个骨架：现状表（项、现状）与高层层职责判定表（高层层职责、判断、依据）。骨架整体放在三个反引号的围栏里，围栏内没有内层代码块。骨架前一句说明：本层不适用时正文只写「本层不适用」与依据，不套上面九个栏目；没有结构关系时不画图。

Expected: 围栏用三个反引号；骨架里只有两张表。

- [ ] **Step 7: 逐栏核对模板与判据一致**

按 Review Focus 2、3、4 逐项对照：

1. 九个内容栏目的表头与 Task 1 的判据列名逐条相同（同一栏目只在一处有列名，不另造同义词）。
2. 每个示例格里只有示例内容，没有「末行写……」「某栏出现模式名时……」这类规则说明——规则说明写在栏的说明句里。
3. 模式代价表紧跟在事务边界表之后，不是独立栏目。
4. Status 栏保持一句说明，没有表格。
5. 十个栏目标题与顺序与现网模板相同。

Expected: 五项全部成立。

- [ ] **Step 8: 扫非 BMP 字符**

Run: `grep -nP '[^\x00-\x{FFFF}]' C:/Study/shared-skills/plugin/skills/high-level-design/references/high-level-design-template.md`

Expected: 无输出。

---

### Task 3: 新增范例 `sample-high-level-design.md`

**Files:**
- Create: `.scratch/high-level-design-doc-format/sample-high-level-design.md`

**Interfaces:**
- Consumes: Task 2 产出的模板（栏目、表头、示例、时序图骨架）；Task 1 产出的判据（范例按判据 1–12、14 逐条自检）。
- Produces: 一份完整的 `high-level-design.md` 范例，供用户核对形态。不被后续任务引用。

- [ ] **Step 1: 写文档头与「场景清单」栏**

用模板的拣货系统写范例。`Status` 栏留空（范例没有状态上下文）。场景清单写两个跨组件场景：拣货任务下发、拣货结果回传，每个场景写起点与终点。

Expected: 场景清单表两行，两个场景都跨组件。

- [ ] **Step 2: 写「数据流」栏**

两个场景各写触发条件行、步骤表与一张 Mermaid 时序图（放在该场景步骤表上方），再写跨组件数据表。步骤表穷举该场景的每一步，含写存储的步骤；时序图只画成功路径的参与者交接，写存储的步骤不画。

Expected: 两张时序图；每张图的每条消息在步骤表里有对应步。

- [ ] **Step 3: 写「通信协议与消息」「持久化」「事务边界」三栏**

通信协议表穷举范例里每一种交互（含到手持终端、到条码校验服务的交互）；持久化表每类存储一行，表与字段、表之间关系写全；事务边界表每个写操作一行，事务起止指到步骤表的步号。出现模式名的栏目后附模式代价表。

Expected: 通信协议表的「用于哪一步」列每行都指得到步骤表里的步；事务边界的步号与步骤表一致。

- [ ] **Step 4: 写「成功流转」「失败与超时流转」「非功能约束的高层应对」「跨阶段数据约束」四栏**

成功流转每个场景每步一行，末行给最终产出并与场景清单的终点一致。失败与超时流转覆盖每个可能失败的步骤（写操作、跨组件调用、依赖外部系统），超时值与重试次数写出处。非功能应对逐条对应范例系统的约束。跨阶段数据约束只写数据与协议层面的约束。

Expected: 四栏的每一行都能在前面栏目里找到对应事实，不凭空出现。

- [ ] **Step 5: 按判据逐条自检**

用 Task 1 改后的 `criteria.md`，对范例逐条过判据 1–12、14：每条要么合格，要么写明为什么不适用。判据 13 不核对（Review Focus 5）。

Expected: 判据 1–12、14 逐条有结论；范例里没有「只给一行示例、其余省略」的情况。

- [ ] **Step 6: 扫非 BMP 字符**

Run: `grep -nP '[^\x00-\x{FFFF}]' C:/Study/shared-skills/.scratch/high-level-design-doc-format/sample-high-level-design.md`

Expected: 无输出。

---

### Task 4: 检查与交付

**Files:**
- Modify: `plugin/.claude-plugin/plugin.json`
- Modify: `.claude-plugin/marketplace.json`

**Interfaces:**
- Consumes: Task 1–3 的产物。
- Produces: 全量检查通过的仓库与一致的版本号。

- [ ] **Step 1: 跑全量检查**

Run: `bash C:/Study/shared-skills/checks/verify.sh`

Expected: 全部保留模块通过，退出码 0。

- [ ] **Step 2: 抬版本号两处**

`plugin/.claude-plugin/plugin.json` 的 `"version"` 与 `.claude-plugin/marketplace.json` 里 `plugins[0].version` 都从 `1.44.2` 改为 `1.44.3`。

Expected: 两处都是 `1.44.3`。

- [ ] **Step 3: 重跑全量检查**

Run: `bash C:/Study/shared-skills/checks/verify.sh`

Expected: 全部通过，退出码 0；版本一致性模块不报错。

---

## 自检记录

- Spec 覆盖：Spec 的「产出文档的栏目形态」（Task 1 列名、Task 2 表头）、「时序图的画法」（Task 1 判据 3、Task 2 骨架、Task 3 范例图）、「不适用层的结论文档」（Task 2 步骤 6）、「模板的写法」（Task 2 步骤 2–5）、「判据的写法」（Task 1 步骤 2–6）、「实施口径」（任务顺序与 Task 4）都有对应任务。
- 步骤粒度：每步是一个动作；改判据按 1–4、5–8、9–12、13–14 分四步，每步只替换四条「合格」行。
- 名称一致：判据列名在 Task 1 的 Produces 里列全，Task 2、Task 3 引用同一份。
- Review Focus：五条各落到 Task 1 步骤 6、Task 2 步骤 7、Task 3 步骤 5。
- 篇幅：计划只写实施者不能自己定的决定（文件、顺序、列名、核对口径、命令）；判据与模板的正文留在 Spec 里，计划不重复抄。
