# 文件目录树放哪份文档、怎么落

Type: grilling
Status: resolved
Blocked by: 01

## Question

1. 「文件目录树」指什么：实现时新建或修改的代码文件及目录布局，还是整个仓库或系统的目录结构总览？
2. 放详细设计还是实施计划？
3. 在 `detailed-design` 判据里怎么落？

## Answer

- **指什么**：实现时新建或修改的代码文件及目录布局，每个文件负责什么。
- **放哪**：详细设计文档 `stages/stage-design-N.md`，不放实施计划 `stage-plan-N.md`——先看设计再出计划。
- **判据怎么写**：`detailed-design` 新增判据 16「文件结构」——要回答「本模块的实现落在哪些文件上，每个文件负责什么」；合格「以文件目录树给出要创建或修改的文件，每个文件后写一句它负责的事；文件按职责划分，不按技术层划分；目录树列到文件名」。写进 `stages/stage-design-N.md` 的 `the parts of the how they decided, as they decided them` 栏下新增的「文件结构」一组；`coding-workflow` 第 5 节开发第 2 条的分组同步补这一组。详细层判据从 15 条变 16 条，`detailed-design/SKILL.md` 里提到条数的地方要同步改。
