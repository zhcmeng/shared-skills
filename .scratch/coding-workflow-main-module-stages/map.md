# 地图：coding-workflow 详细设计过大——高层不动、开发阶段内拆详细设计与实施

## Destination

按已拍板方向改完规则文件并抬版本号到 1.46.20（修改原有内容抬最后一位，`plugin/.claude-plugin/plugin.json` 与 `.claude-plugin/marketplace.json` 两处一致），改完通过 `bash checks/verify.sh`。

总体方向（细节以对应有效票 `Answer` 为准）：
1. **高层不动，每个开发阶段统一设实施子阶段（至少 1 个）**：总文档 `high-level-design.md` 与各开发阶段 `high-level-design/stage-N.md`（含 `stage-N.1.md` 等小数子文档）的模板、判据、生成、检查、批准、`frozen` 规则全部按现行执行；最初 `plan.md` 开发阶段编号与划分保持现行。高层子文档处理完成后、第一个子阶段发起 `brainstorming` 前，在 `plan.md` 外层开发阶段小节内写入实施子阶段小节（`#### 实施子阶段 N-1` 或 `4.1-1` 等横杠编号，最少 1 个）；外层开发阶段负责高层子文档，不直接写详细设计/计划；开发阶段间外部依赖不改。实施子阶段共用本开发阶段已冻结高层子文档只引用不改；每个子阶段各走一遍 `brainstorming` 开发内循环，只写本小阶段详细设计增量并精确引用定稿，各自按现行分档做技术检查与用户批准、各写实施计划并执行；产物统一为 `stage-design-<子编号>.md`（细则全部已定，见票 10 统一版）。
2. **详细设计判据与引用并入**：判据只查本份详细设计（本实施子阶段）改动写没写清、不查全模块总量、不发起模块拆分；只写本份新增或改动、前序定稿写精确引用，检查端把引用定稿并入核对（不判缺漏、查一致性）并照常按现行分档派检查，写计划与执行端顺引用读入定稿（票 01、票 08）。

已作废、不再作为依据的票：票 06（不新建子文档的复用豁免，作废留档）、票 09（子文档路径索引同步，作废关闭）、票 07 原「切 `plan.md` 开发阶段并连带建 `stage-N.md`」的适用方式（原文留档）。「按主模块切」更早已弃用。

本图只定决策；全部票 resolved、`Not yet specified` 清空后，回 `shared-skills:coding-workflow` 需求环节写 `requirements.md` 与 `nonfunctional-requirements.md`（核对最终改动文件清单，遵守 `Out of scope`），再按流程设计与实施。

## Notes

- **现场依据来源**：900 多行 4.1（`stage-design-4.1.md`）与两轮执行当事人反馈均来自另一台机器（本机无该项目文件）。`4.1` 在现行编号里已是开发子阶段，对应独立高层子文档 `stage-4.1.md`，说明「继续切开发阶段连带切子文档」救不了这份详细设计过大。两次反馈原文附在票 07、票 08 的 `Question` 作背景。
- **术语表**：根目录 `GLOSSARY.md` 已按票 02 写入「改动结果」「实施子阶段」「功能切片」三个词条（2026-12-30），未写入「主模块」。
- **流程与提问约定**：
  - 本图在 `shared-skills:coding-workflow` 流程的 wayfinder 阶段内；向用户提问**每次只问一个问题**、等回答再问下一个、每题给推荐答案（`grilling` 要求一轮问完 frontier 时拆开逐个问）。**一次会话只解决一个非 research 类型的票**（含把一张已全部答完、仅差收尾关闭的 `claimed` 票改为 `resolved`）；但已 resolved 票之间若因新拍板结论需要同步措辞，可在同轮一并修订对齐（不改开放票答案状态）。
  - 作废关闭的票（如票 09）写明「作废关闭、不产生规则改动」并改 `Status: resolved`，但不计入路线决策，不加进 `Decisions so far`。
  - **git 提交**：wayfinder 阶段内认领或解决票都不提交，wayfinder 阶段结束（全部票 resolved、`Not yet specified` 清空、准备回需求环节）再做一次本地 `git commit`，提交范围含本图 `map.md`、全部 `issues/`、本次拍板写入的 `GLOSSARY.md` 及需求产物；只做本地提交不推送，提交信息不加任何 AI 署名；主工作目录保持 `main`。
  - 语言与格式：思考和回答用中文；正文不用 emoji、不用非 BMP 字符与变体选择符 U+FE0F；行文平白直叙，不用比喻说法。
- **新会话接手步骤**：
  1. 读本 `map.md`；先读票 10、01、08 的 `Answer` 掌握当前有效方向，避免重提已作废的主模块方案、票 06 复用豁免、票 07 原开发阶段切分或已排除规则。
  2. 优先检查是否有 `Status: claimed` 的票：
     - 若该票已无未答待拍分项（票末尾写明全部拍定待收尾）：核对 `Answer` 完整后直接把 `Status` 改为 `resolved`、在本图 `Decisions so far` 加一行「标题链接：一句话结论」并同步受影响票；**这一收尾动作计为当次一次解票，当次不再关闭或解决其它票**。告知用户再次输入 `/mattpocock-skills:wayfinder` 可继续剩余 open 票（如需严格按每会话一票，可在新会话输入）。
     - 若该 `claimed` 票仍有未答分项：接着它第一个未答待拍分项继续问（不重问已确认项），不要另取新票。
     - 没有 `claimed` 票时：按 frontier 取编号最小的 `Status: open` 且 `Blocked by` 全 resolved 的票，先把 `Status` 改成 `claimed` 并保存，再向用户提问（每次只问这一票的一个分项，等回答）。
  3. 开放票分项拍板后先写进该票 `Answer`；整张票可关闭且未超当次会话限额时，写正式 `Answer`、改 `Status: resolved`，在本图 `Decisions so far` 加一行「标题链接：一句话结论」，并同步更新因该答案失效的其它票与地图说明。
  4. 全部票 resolved 且 `Not yet specified` 清空（为空时写「（无）」）后，做一次本地提交，告知用户可回 `coding-workflow` 需求环节。

## Decisions so far

- [术语「改动结果」「实施子阶段」与「功能切片」对齐（不引入主模块）](issues/02-term-change-result.md)：「改动结果」「功能切片」在 `coding-workflow/SKILL.md` 保持现行定义不动；`detailed-design/SKILL.md` 五处改为以实施子阶段为单位与统一产物名；`GLOSSARY.md` 已写入「改动结果」「实施子阶段」「功能切片」三个词条，不引入主模块。
- [开发阶段内部小阶段的拆分规则（详细设计与实施层）](issues/10-split-within-stage.md)：统一每个开发阶段下设至少 1 个实施子阶段（横杠编号如 `4-1`、`4.1-1`）；高层模板/判据/子文档与最初开发阶段划分及外部依赖全不动；高层子文档冻结后在 `plan.md` 外层开发阶段下写 `#### 实施子阶段` 小节，共用已冻结高层子文档只引用不改；按「独立写清设计/实现/验证的内聚改动」切，每子阶段走完整 brainstorming 内循环、写详细设计增量引用定稿、各检查批准写计划执行，产物统一 `stage-design-<子编号>.md`。
- [判据 7「接口宽度」与判据 12「模块内部抽象」按本阶段改动收敛的具体口径](issues/01-criteria-7-12-scope.md)：判据 7 去 20 上限只查本份详细设计新写/改签名函数参数与万能类型；判据 12 只管本份新引入/改动的对外抽象不登记私有函数；总则写明依据文档是对照非穷举清单，判据 3 改对应项不冲突、其余判据限本份改动项，判据 1 补高层不适用合格句，派单依据给本开发阶段共用的高层子文档与引用到的前序详细设计。
- [引用位置精度与检查、执行端并入定稿的规则](issues/08-reference-part-of-design.md)：引用写到文档 + 具体小节/条目；检查端把引用定稿并入核对（不判缺漏、查一致性）且派单依据带齐被引用文档；写计划与执行端顺引用读取并入执行。
- [是否进行测评并补测评用例](issues/03-evaluation.md)：不进行测评；不设测评阶段、不改 `evals/`，记入 `requirements.md` 与 `plan.md` 范围外（开发自带验证照做）。
- [是否进行 skill-judge](issues/04-skill-judge.md)：进行 skill-judge；目标为 `coding-workflow`、`detailed-design` 两个技能包，建一个 `skill-judge` 阶段排在全部开发阶段之后，修到复审无问题。
- [已有项目产物是否回溯改写](issues/05-existing-artifacts.md)：不回溯；已冻结旧项目产物保持有效不退回，新规则用于新需求及进行中需求后续新开工的开发阶段。

## Not yet specified

（无）

**地图状态（2026-12-30）**：全部 10 张票均已关闭（其中有效路线决策 7 张见上方 `Decisions so far`；票 06、07 原方案作废/停用留档、票 09 作废关闭，均不产生对应改动落点），`Not yet specified` 已清空。本图完成，回 `shared-skills:coding-workflow` 需求环节继续。

## Out of scope

- 在 wayfinder 地图内直接改技能正文或代码：本图只定决策，实施交回 `coding-workflow`（需求环节除外，需求环节写 `.scratch` 下需求产物）。
- 改 `architecture-design`、`language-idioms`、`requirements-doc`、`nonfunctional-requirements`、`skill-judge`、`test-case-design` 等其它技能；改 `high-level-design` 模板与判据（`high-level-design/` 下文件全部不改，高层生成与判断规则全部保持现行）；改 `coding-workflow/references/plan.md` 骨架；改 `checks/verify.d/95-coding-workflow-skill.sh` 等静态检查脚本与 `criteria-checker-dispatch.md`。
- 给详细设计或阶段/子阶段切分增加行数阈值作为硬判据：按结构与耦合边界切，不用行数或符号数量阈值。
- 修改「brainstorming 小档位免做检查」的规则（含让小改动档免 builder check 或免派 `criteria-checker`），也不在方案中强调；检查环节保持现行分档规则。用户 2026-12-30 明确。
