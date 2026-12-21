# skill-judge-reading-order 阶段计划

## 目标

在 skill-judge 的判据里增加一条阅读顺序规则：被审技能的正文与 `references/` 要按一般人理解的先后顺序组织，便于人阅读；判据并入组 7「跨面」的「结构」条目，不另起一条。

## 前提

- 需求两份文档已就绪：[requirements.md](requirements.md)、[nonfunctional-requirements.md](nonfunctional-requirements.md)，Status 都是 `ready`。
- wayfinder 没有待定决策，未建地图；Q1–Q7 的答案已写进 requirements.md。
- 只改 `plugin/skills/skill-judge/SKILL.md` 的「结构」条目；5 条旧问题未挑中，记入 requirements.md 的范围外。
- 插件版本号当前为 1.46.0，交付前抬最后一位到 1.46.1。

## 阶段

### 阶段 1：架构设计（不适用）（已完成）

> 完成记录：结论文档 [architecture-design.md](architecture-design.md) 正文只写「本层不适用」与依据，`Status: frozen`；用户已确认。提交 2e47358。

**类型**：架构设计

**目的**

本层不适用。依据：本次只改 skill-judge 正文里「结构」一条判据的措辞，不改变系统边界（技能集合与使用者的关系不变）、模块划分（不新增、不拆分技能与文件）、依赖方向（不新增调用或引用）、变化范围（限于 skill-judge 的 `SKILL.md` 一条）、技术与部署约束（不新增技术、不改交付方式）。

**改哪些文件**

`architecture-design.md`（新建，正文只写「本层不适用」与依据）。

**关键实现点**

不套技能模板栏目；正文一段结论加依据；Status 走 `draft` → 用户确认 → `frozen`；不派 builder check。

**完成判据**

用户确认判断与依据，`architecture-design.md` 的 Status 为 `frozen`。

**结论来源**

本计划提交时用户对阶段 1、2 是否适用的确认。

---

### 阶段 2：高层设计（不适用）（已完成）

> 完成记录：结论文档 [high-level-design.md](high-level-design.md) 正文只写「本层不适用」与依据，`Status: frozen`；用户已确认。提交 2e47358。

**类型**：高层设计

**目的**

本层不适用。依据：本次没有跨组件、跨模块的完整场景数据流，没有通信协议，没有持久化与事务边界；改动是一份技能文档里一条判据的措辞。

**改哪些文件**

`high-level-design.md`（新建，正文只写「本层不适用」与依据）。

**关键实现点**

同阶段 1。

**完成判据**

同阶段 1。

**结论来源**

同阶段 1。

---

### 阶段 3：写入阅读顺序判据（已完成）

> 完成记录：提交 5f94b7b；`plugin/skills/skill-judge/SKILL.md` 组 7「结构」条目并入阅读顺序判据，设计文档与改后表述已获用户确认；`check_links.py` 无坏链，`bash checks/verify.sh --changed` 通过。

**类型**：开发

**目的**

在 `plugin/skills/skill-judge/SKILL.md` 组 7「跨面」的「结构」条目里并入阅读顺序判据：写明原则、典型情形、判定门槛、严重等级与归属、适用文件；不改组 7 其它条目、设计建议表与其它面。

**改哪些文件**

- `plugin/skills/skill-judge/SKILL.md`（组 7 的「结构」条目，一条）
- `stages/stage-design-3.md`、`stages/stage-plan-3.md`（开发阶段的设计文档与实施计划）

**关键实现点**

- 阅读顺序判据：内容按读者理解它所用的顺序排列——先概念后步骤，总述先于细节，主线先于例外与边界，被引用的定义先于引用它的地方，同一主题的内容不拆散；读者不用回翻、也不用先知道后文就能读懂当前这段。
- 判定门槛：只把读者要回翻、或先知道后文才能读懂的排列算问题；只是不合审查者习惯的排列不算。
- 严重等级：顺序排得不好记低；顺序错乱导致模型照做会出错的，归面 3「关键步骤顺序错了」记高，不重复记这条。
- 适用范围：被审技能的 `SKILL.md` 与正文要求读的 `references/`；`README.md` 不算。
- 并入位置：组 7「跨面」的「结构」条目（`SKILL.md:202`），与「有没有『常见错误』这类该有的节」并列。
- 按开发流程：设计文档 → builder check → 用户批准 → `superpowers:writing-plans` → 执行。

**完成判据**

- 结构条目写明原则、五种典型情形、判定门槛、记低、面 3 归属、适用范围。
- 组 7 其它条目、「对好技能的五条设计建议」表与其它面未动。
- `python plugin/skills/skill-judge/scripts/check_links.py plugin/skills/skill-judge` 无坏链。
- 用户确认表述与需求文档逐条一致。

**结论来源**

[requirements.md](requirements.md) 的范围内各条；对话中 Q1–Q7 的确认。

---

### 阶段 4：交付前复查与版本号（已完成）

> 完成记录：提交 6dd7b23；按改后的 skill-judge 判据复查 `plugin/skills/skill-judge/`，本次新引入的问题为 0，5 条旧问题仍在 `requirements.md` 范围外；`plugin.json` 与 `marketplace.json` 版本号均为 1.46.1；复查报告经用户确认。

**类型**：其它

**目的**

按 `shared-skills:skill-judge` 的判据对改动后的 skill-judge 做交付前复查，修掉本次新引入的问题，然后抬插件版本号。

**改哪些文件**

- 有问题的：`plugin/skills/skill-judge/SKILL.md`
- 版本号：`plugin/.claude-plugin/plugin.json`、`.claude-plugin/marketplace.json`（1.46.0 → 1.46.1）

**关键实现点**

- 读 skill-judge 的判据，对 skill-judge 技能包逐面检查；问题清单在对话里出、不落盘。
- 本次改动新引入的问题必须修掉；其它旧问题只记录，记入 `requirements.md` 的范围外。
- 修完再复查，直到没有新引入的问题。
- 复查通过后抬版本号：只抬最后一位，两处一致。

**完成判据**

- 复查报告中本次新引入的问题为 0；其它旧问题已记入 `requirements.md` 的范围外。
- `plugin.json` 与 `marketplace.json` 的版本号一致，均为 1.46.1。
- 报告经用户确认。

**结论来源**

[requirements.md](requirements.md) 的「改动项与改动边界」与「怎么算做完」。

---

## 依赖关系

阶段 1、2 不适用，不产出设计；阶段 3 依赖阶段 1、2 的结论冻结；阶段 4 依赖阶段 3 完成。没有测评阶段：本需求没有要求测评。

## 范围外

见 [requirements.md](requirements.md) 的范围外：5 条未挑中的旧问题、`scripts/` 与 `README.md`、其它技能。
