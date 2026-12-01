# 与 grilling、brainstorming、test-case-design 的触发边界

Type: grilling
Status: open

## Question

新技能要自动触发，但仓库和本会话里已有一批职责相近的技能：

- `grilling`：拷问一个计划、决定或想法
- `brainstorming`：任何创造性工作开工前的梳理
- `test-case-design`：从已有需求设计测试用例（开工只问缺的测试依据与风险信息）

要定：

- 用户说「帮我理需求」「这个需求有什么问题」「开工前把需求过一遍」时，谁先上？
- 与 grilling 的重叠怎么划：grilling 是对已有想法做压力测试，本技能是找出需求里缺的信息并逐个补齐。
- description 里的触发语怎么写，才能让模型在「提新功能」「整理需求」「写需求规格」时用本技能，而在「写测试用例」时不抢 `test-case-design` 的活？
