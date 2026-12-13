# 按确认的范例定稿模板与判据

Type: task
Status: resolved
Blocked by: 01

## Question

照「原型：按新形态重写一份存量架构设计文档」经用户确认的范例，改两份文件：

- `plugin/skills/architecture-design/references/architecture-design-template.md`：每个栏目给出表头、一行示例；图与目录树给出可复制的骨架（Mermaid 代码块、目录树文本块）。
- `plugin/skills/architecture-design/references/criteria.md`：14 条判据的「合格」补上形态要求——哪些内容必须以表格给出，哪几栏必须以图或目录树给出，哪些理由必须写在表里而不是另起段落。

约束：十个栏目标题与顺序不动；判据的实质内容不减，只在「合格」里补形态；模板与判据之间不能互相矛盾。

## Answer

- `plugin/skills/architecture-design/references/architecture-design-template.md` 重写：九个内容栏目各给表头与一行示例；系统边界给 Mermaid 上下文图骨架，模块清单给模块目录树骨架，依赖方向给依赖图骨架，技术选型与部署形态给部署目录树骨架；末尾加「模板说明：不适用层的结论文档（不写进产出文档）」一节。
- `plugin/skills/architecture-design/references/criteria.md` 重写：总则加一句形态要求是合格标准的一部分（判据 13 除外）；判据 1、2、3、4、5、6、7、8、9、10、11、12、14 的「合格」逐条补上表、图、目录树的形态与列名；判据 13 只查内容边界，不要求形态。
- 模板与判据逐条对照过：每张表、图、目录树的落点一致；十个栏目标题与顺序未动；`SKILL.md` 未动。
