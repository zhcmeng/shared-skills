# 测评阶段的产物落点、执行与流程图

Type: grilling
Status: resolved

## Question

测评阶段的六份设计文档放哪？“执行”由哪门技能做？流程图要不要把测评作为独立类型阶段列出？

## Answer

### 已定（2026-12-15，用户）

1. **设计文档落点**：沿用 `test-case-design` 的规则——目录由用户或调用时给出；没给时 `test-case-design` 先问。coding-workflow 不预设默认路径，也不在 `.scratch/<effort>/` 树里为它固定位置。六份文档的文件名与内容按 `test-case-design` 的产出表；调用该技能时读它的 `SKILL.md`，不在 coding-workflow 里重复文件名。第七份按需，也按该技能的规则。
2. **执行**：`/skill-upper` 落成与跑测。`test-case-design` 只出文档；用户确认设计文档后，由 `/skill-upper` 把设计稿变成能跑的评测配置并跑测。
3. **流程图**：把测评作为独立类型阶段列进调用顺序图，不只在图底写一句「测评（有测评时）」。图上标出类型「测评」、调用 `test-case-design`、用户确认、`/skill-upper` 执行；编号按 `plan.md` 的 N.2 约定（有对应开发阶段时），类型以 `plan.md` 的类型字段为准。

### 依据

- `test-case-design` 的 SKILL.md：产出六份（按需第七份）文档；不写可跑的测试代码、不执行；落成与跑测用 `/skill-upper`；目录由用户或调用时给出，没给就先问。
- 引用确定性：调用 `test-case-design` 时读它的 `SKILL.md` 产出表；评测检查读与产出。

### 要改的位置

- SKILL.md 图里的测评分支：标出类型「测评」，补上 `/skill-upper` 执行。
- 第 1 节第 4 条的「设计文档经用户确认后执行」：写明执行是 `/skill-upper`。
- 第 5 节产物树与产物表：加一条「测评设计文档（六份，文件名与内容见 `test-case-design` 的产出表；第七份按需）；目录由用户指定，不固定在本树内」；不列文件名。
- 评测与夹具：与测评阶段相关的用例按新的执行技能与流程图调整。

## Comments