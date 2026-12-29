# 地图：coding-workflow 详细设计过大——主模块切阶段与详细设计范围收敛

## Destination

按方案 A 改完 `coding-workflow`、`detailed-design`、`high-level-design` 的规则文件并抬版本号到 1.46.20：开发阶段按「一个主模块 + 场景步骤段」拆，详细设计判据只覆盖本阶段新增或改动，配套补「单独验证与过渡态」口径、子文档冻结前主模块检查点、②档更新总文档子文档路径与步骤起止；改完通过 `checks/verify.sh`。

本图只定决策；全部票 resolved、`Not yet specified` 清空后，回 `shared-skills:coding-workflow` 需求环节写 `requirements.md` 与 `nonfunctional-requirements.md`，再按流程设计与实施。

## Notes

- **背景（2026-12-29 使用者反馈）**：实际使用方按 1.46.19 推导后，4.1 的详细设计仍 900 多行。原因是两端叠加：
  - 拆分规则端：阶段按「场景步骤段（步骤号起止）」切，而 `high-level-design` 判据 1 规定场景必须跨组件跨模块，沿步骤号切切不出单模块阶段；「只有一个改动结果时不拆」「同一改动结果内部必须串行的设计部分留在同一阶段」两句明文阻止再拆；「可独立验收」被理解成部署后整条链路端到端跑通，逼着 4.1 装下整条链路；阶段 2 总文档冻结时写死子文档路径与步骤起止，事后想拆就要退总文档重审。
  - 详细设计判据端：`detailed-design` 判据 3~11 按「本模块」全量穷举（判据 3 还要与 `architecture-design.md` 模块对外暴露面一致），没有未改动接口和跨阶段引用豁免；`criteria-checker` 严格按字面判缺漏，模型多写才安全。所以跨 3~4 个模块的一个阶段写 900 行是必然，拆开还要重述承接，总量不减反增。
- **建图前对话已定（2026-12-29）**：
  1. **方案选择**：用户选方案 A（推荐方案）。阶段按「一个主模块 + 场景步骤段」切：一个开发阶段以一个模块（主模块）的改动为主体，其它模块只作配合方（调用接口、消费字段）；两个及以上模块各自需单独设计、单独验证时拆；同一模块内部仍过大按处理入口或子职责拆 N.1、N.2，共用同一接口契约或同一张状态转换表的不拆。删除「只有一个改动结果时不拆」「同一改动结果内部必须串行的设计部分留在同一阶段」。`detailed-design` 判据只写本阶段新增或改动的接口、结构、状态、处理入口；前序阶段已定稿的只写引用位置，判据派单依据文档加上前序阶段设计文档。明确「单独验证」为模块级可验证，允许过渡态并写进本阶段设计文档 `non-goals`。
  2. **高层设计是否跟着切**：跟着切，不另造机制。`high-level-design` 从 `f4eb4af` 起已是「总文档 + 按开发阶段写场景步骤段子文档」；阶段切细后，`high-level-design/stage-N.md` 按同样的连续步骤段同步切细（如 4.1 写步骤 1~2、4.2 写 3~5、4.3 写 6~8）。沿步骤号边界切；一步内 a/b 子条分属两主模块且各自单独设计时，才按子条分属两份子文档；触发条件只写在场景起点子文档；后段承接前段写明哪份子文档哪几步输出什么数据；失败流转整块落对应步骤段（如桥接失败落含步骤 7 的子文档）。过渡态不是新步骤：写在阶段设计文档 `non-goals`，体现为流转规则时写在本段子文档对应步骤规则句，后续阶段按②档同步修改。
  3. **地图终点与改动范围（问题 1，用户回 OK）**：改 5 个文件——`plugin/skills/coding-workflow/SKILL.md`（第 4 节主模块拆分与四条核对、147 行补充、第 5 节子文档冻结前主模块检查点、各阶段通用规则第 2 条②档补一项、第 3 节流程图两行与第 143 行编号建议同步措辞）、`plugin/skills/detailed-design/references/criteria.md`（总则范围段与判据 1~13、15 口径）、`plugin/skills/detailed-design/SKILL.md`（第 34 行依据文档加前序阶段设计文档；第 8、12、14 行「功能切片」措辞同步）、`plugin/skills/high-level-design/SKILL.md`（派单依据加前序子文档）、`plugin/skills/high-level-design/references/criteria.md`（判据 1 合格句加 N.1、N.2 同步说明）；`plugin/.claude-plugin/plugin.json` 与 `.claude-plugin/marketplace.json` 抬版本号到 1.46.20（改原有内容抬最后一位，两处一致）。不改其它技能、模板与已有 `.scratch` 产物。
  4. **方案 A 的详细条文草稿**：2026-12-29 上一轮回答已给出各文件的改前/改后草稿（coding-workflow 7 处、criteria.md 11 处、detailed-design SKILL.md、high-level-design SKILL.md、3 条测评用例建议），写需求文档时以此为基础；未定项抽成本图的票 01~05。
- **流程与提问约定**：
  - 地图建在 `shared-skills:coding-workflow` 流程的 wayfinder 阶段内；提问**每次只问一个问题**、等回答再问下一个、每题给推荐答案（用户 2026-12-29 强调；`grilling` 一轮问完 frontier 时拆开逐题问）。一次会话只解决一个非 research 类型的票。
  - 语言与格式：思考和回答用中文；正文不用 emoji、不用非 BMP 字符与变体选择符 U+FE0F；行文平白直叙，不用比喻说法。git 提交信息不加任何 AI 署名（`Co-Authored-By` 等一律不写）；主工作目录保持 `main`。
- **新会话接手步骤**：
  1. 读本 `map.md` 恢复上下文；需要条文细节读对应票。
  2. 按 frontier 取编号最小的 `Status: open` 且 `Blocked by` 全 resolved 的票，先把 `Status` 改成 `claimed`，再把票里 `## Question` 与推荐答案向用户提出（每次只问这一个问题，等回答后再问下一票）。
  3. 用户回答后：票里追加 `## Answer`、改 `Status: resolved`，在本图 `Decisions so far` 加一行「标题链接：一句话结论」，并按答案把 `Not yet specified` 里已成形的条目落成新票或直接并入相关票。
  4. 全部票 resolved 且 `Not yet specified` 清空后，告知用户可回 `coding-workflow` 需求环节。

## Decisions so far

（暂无）

## Not yet specified

- `criteria-checker` 按新口径实际核对时暴露的措辞边界（总则范围句与判据 3/4/5/6/8/9/10 逐条限定的分工；「同 <前序设计文档位置>」的引用写法检查器会不会判缺漏）——要等条文定稿并实测后才能看清，视结果再决定是否补票。
- `high-level-design` 场景步骤段拆分出 N.1、N.2 后，总文档场景清单「子文档与步骤号起止」一格的写法示例；现定不改模板，若实测需要示例再议。

## Out of scope

- 在 wayfinder 地图内直接改技能正文或代码：本图只定决策，实施交回 `coding-workflow`。
- 改 `architecture-design`、`language-idioms`、`requirements-doc`、`nonfunctional-requirements`、`skill-judge`、`test-case-design` 等其它技能；改 `high-level-design` 模板与 `coding-workflow/references/plan.md` 骨架；改 `checks/verify.d/95-coding-workflow-skill.sh` 等静态检查脚本与 `criteria-checker-dispatch.md`（均不在问题 1 已确认的改动文件清单内）。
- 给详细设计增加行数阈值作为硬判据：使用方明确指出 900 多行不是规则判据；方案 A 按结构（主模块、本阶段改动的接口与状态）切，不用行数。
