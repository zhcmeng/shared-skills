# architecture-design 产出文档表格化、图文并茂、用目录树

## Destination

改造 `plugin/skills/architecture-design`：产出文档 `architecture-design.md` 以表格为主，配 Mermaid 图与目录树；模板与判据改成能落成这个形态的写法，eval 能查形态。终点是改完、检查通过、版本号抬起。

## Notes

- 制图前已定的形态决策（来自用户答问）：
  - 模板与判据都改，`SKILL.md` 不动；eval 同步加形态检查。
  - 图与目录树：依赖图、系统上下文图用 Mermaid；模块结构、部署形态用目录树；其余栏目用表格。
  - 模板详细程度：每张表给出表头与一行示例；图与目录树给出可复制的骨架。
  - 9 个内容栏目全部表格化；图与目录树放哪几处，待「原型：按新形态重写一份存量架构设计文档」的范例经用户确认后定。
- 本 effort 覆盖执行：原型确认后直接改技能与 eval，票的终态是改完并验证。
- 仓库既有事实：没有 Mermaid 或目录树的强制约定；`md-export` 不渲染 Mermaid；`test-case-design` 有过「图里的标号看不见，所以改用表」的先例，形态选择要照顾纯文本阅读。
- 检查：改完跑 `bash checks/verify.sh`；交付前抬 `plugin/.claude-plugin/plugin.json` 与 `.claude-plugin/marketplace.json` 的版本号最后一位（修改原有内容）。
- 十个栏目标题与顺序是 eval 的静态检查项（`tp01-02` 的 `must_contain`），改造不得改栏目名。

## Decisions so far

- [原型：按新形态重写一份存量架构设计文档](issues/01-prototype-layout-demo.md)：9 栏全部表格化；图与目录树放四处（系统边界配交互方上下文图、模块清单配模块树、依赖方向配依赖表与依赖图、技术选型与部署形态配部署树）；模块树只列名，部署树括号带说明；不适用层结论文档用现状表、模块树、数据规模表、职责-判断-依据表，没有结构关系不画图。
- [按确认的范例定稿模板与判据](issues/02-template-and-criteria.md)：模板给出九栏表头、示例行与四处图/树骨架；判据总则加形态是合格标准的一部分（判据 13 除外），14 条逐条补列名与图/树要求；`SKILL.md` 未动。
- [同步 eval 的形态检查](issues/03-eval-sync.md)：新增 TCOV-60 挂在 TC-6；TCOV-46、TCOV-55、DATA-12 的判据原文同步；测试设计四份文档的计数与映射同步为 60 条覆盖项、49 个类。
- [自查与交付：跑检查、抬版本号](issues/04-self-check-and-release.md)：`checks/verify.sh` 全量通过；版本号 1.43.3 → 1.43.4，两处一致；插件目录无临时文件。

## Not yet specified

（无）

## Out of scope

- 改 `SKILL.md` 的流程说明——形态要求不进技能正文。
- 改其它技能的文档形态。
- 改 `architecture-design.md` 的十个栏目标题与顺序。
