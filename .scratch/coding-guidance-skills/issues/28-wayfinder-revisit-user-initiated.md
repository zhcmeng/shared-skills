# 缺口回 wayfinder 补票由用户发起，回退分支画进图

Type: grilling
Status: resolved

## Question

第 2 节第 6 条要求“需要用户定夺的缺口回 wayfinder 补票”，但第 10 行与第 56 行规定模型不能自行调用 wayfinder。补票由谁发起、怎么走？

## Answer

### 决定（2026-12-15，用户：基于票 23）

补票由用户发起，模型只负责识别缺口并请用户发起。按票 23，回退分支画进第 1 节的图，正文只写图里没有的规则。

- 第 1 节的图末尾加一条回退边：任意节点发现需要用户定夺的缺口 → 请用户输入 `/mattpocock-skills:wayfinder` 补票 → 等待用户完成 → 回到发现缺口的节点。
- 第 2 节第 6 条把“回 wayfinder 补票”改成“请用户输入 `/mattpocock-skills:wayfinder` 补票并等待；模型不能自行调用该技能”。
- 第 10 行按票 23 改成指向第 1 节的图，保留入口规则“每个需求从 wayfinder 开始、模型不能自行调用”；补票的走法由第 2 节第 6 条与图承担。
- 没有地图时，用户再次发起 wayfinder，由 wayfinder 决定重新画地图还是直接处理；coding-workflow 不替它决定。

### 理由

- wayfinder 的补票属于它的“Work through the map”模式，是用户带地图调用该技能后做的事；模型不能自行调用该技能，也就不能自行补票。
- 票 23 已定顺序与分支只在图里画一次；只在正文写“回 wayfinder”会留下第二份流程叙述。

### 要改的位置

- `SKILL.md` 第 1 节的图：加回退边。
- `SKILL.md` 第 10 行：按票 23 改成指向图，保留入口规则。
- `SKILL.md` 第 2 节第 6 条：改成请用户发起 wayfinder 补票并等待。

## Comments