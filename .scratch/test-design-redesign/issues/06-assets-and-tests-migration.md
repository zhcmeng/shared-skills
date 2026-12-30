# 存量资产、脚本单测与测评资产的同步范围

Type: grilling
Status: open
Blocked by: 05

## Question

定这次重设计要连哪些既有测试、存量测评方案与下游测试一起改、改到什么边界，以及存量旧格式六份 `.md` 怎么处理。上一轮 `test-design-review` 把 `tests/`、`evals/` 与测评划到范围外，结果新规则落地后旧断言仍在旧行为上（本次又实测一轮才暴露问题）；本次必须把这块边界显式定清。

要定的子问题：

1. **脚本单测 `tests/`**（盘点第 3、4 节，`tests/test-case-design/test_check_docs.py` 与 `tests/numbering-manager/` 相关测试）：
   - 本次是否随开发同步改/新增单测（推荐：是，TDD 覆盖新脚本 `check_docs` 单入口（结构/范围对账/覆盖率/DEC git 基线/不可行结构）、`packet` 按 git 版本链生成、JSON 解析与落成对账），不再划范围外。
   - `numbering.py` 若改动，`numbering-manager` 的测试同步范围；旧版 `check_docs.py` 若保留给渲染视图用，旧测试是否仍可运行（取决于票 02 选择「检查读 JSON」还是「检查读渲染 `.md`」）。
   - 「用户直接改文档」相关断言（盘点给出 `tests/test-case-design/test_check_docs.py:132-145,407-409,416-423,628-629,1002-1007`）按 map 既定前提移除规则同步改写或删除。
2. **存量测评方案（`evals/` 下共 96 份六份 `.md`，其中 `evals/test-case-design/` 5 套夹具 30 份，其余 11 套含它自身 66 份）**：
   - 新旧格式兼容策略：旧格式目录在新技能下被增量更新时，是要求先跑一次「Markdown → JSON 迁移」命令、还是新技能能自动迁移；迁移后 `.md` 是保留原样作为渲染源产物还是直接重渲染覆盖（若原 `.md` 由人手改过未走旧流程，迁移脚本怎么读：按旧 `check_docs.py` 的解析器抽取成 JSON，解析失败项怎么列清单交人工/模型处理）。
   - 「迁移脚本」本身是否属于本需求交付物（放 `test-case-design/scripts/` 下入库分发给使用者，使用者手上的旧六份方案也要迁移）；若交付，迁移脚本须自包含、只读输入、写新文件前备份或不覆盖未确认文件、列迁移报告。
   - 本仓库 96 份存量 `.md` 夹具/evals 资产是否在本批迁移（还是只迁移 `evals/test-case-design/` 必需的夹具，其它技能目录下的夹具暂不动——盘点显示其余 10 门技能的 `test-case-design/` 目录下也有六份方案，它们若被各自 eval 或流程读取，不动它们是否安全）。
3. **测评资产 `evals/test-case-design/` 的用例**（盘点第 2、4 节）：
   - 15 条 `agent_judge` 用例：13 条断言「六份齐全且通过 `check_docs.py`」、1 条（`tp01-01`）逐字断言六个英文文件名；断言文件名与 `check_docs.py` 命令的判据要不要改（若 `.md` 视图保留且 `check_docs` 仍可用则大部分可保留）。
   - 「只有六份文档」类判据（如 `tp04-01`）会不会误判 JSON 源文件与 `.json` 状态文件：产物目录允许的常驻文件清单要在方案里写明（或把 `scope-baseline.json` 放 `.tcd/` 子目录与六份文件分开），判据同步改。
   - 直接锁定旧第 6 步的覆盖项（上一轮 map 的 `context/eval-assets.md` 记录过 `TCOV-11`、`TCOV-37`～`TCOV-43`、`TCOV-92` 与 `DEC-3/4/11/17/20` 等旧承诺，需重新核对当前编号）与锁定旧「用户决策块」/「DEC 旧条目未改」的用例（`tp01-01:46`、`tp02-03:38`）怎么改写。
   - 这部分改动放在 coding-workflow 的测评阶段做（按流程新建或随实现更新测评六份/落成跑测，走 `/skill-upper` 跑测），还是本需求设测试资产迁移阶段——写进给后续 `plan.md` 的输入，不在本图直接排阶段，只定「哪些必须改、哪个阶段做」。
4. **`skill-upper` 与 `numbering.py` 的交互回归**：若保留同名 `.md` 且 `numbering.py` 读渲染视图，需验证 `skill-upper` 的 `check_landing.py`（调 `numbering.py reconcile`）在重渲染视图上的行为；验收这一项写成后续验证要求（不落本图改代码）。
5. **交付前审查与版本**：交 coding-workflow 时的建议（`skill-judge` 目标：`test-case-design` 技能包、`numbering-manager` 若改动、`coding-workflow` 若改动；`plugin/.claude-plugin/plugin.json` 与 `.claude-plugin/marketplace.json` 版本号怎么抬——新增子命令/脚本算新增功能抬中间位还是修改抬最后一位，按仓库 `CLAUDE.md` 规则给推荐；本项只给建议，最终由后续需求环节与用户定）。

处理时必读：`../context/format-and-downstream-notes.md` 第 2–4 节、旧图 `/C:/Study/shared-skills/.scratch/test-design-review/context/eval-assets.md`（相对本票目录 `../../test-design-review/context/eval-assets.md`）、`plugin/skills/numbering-manager/scripts/numbering.py` 的 `reconcile` 部分。

## Comments

### 2026-12-29 票 07 结论（已并入本票改动清单）

- 子问题 1：新脚本的单测覆盖 `check_docs` 单入口（含范围对账、覆盖率 `N == T` 判定的固定 100% 口径、不可行项结构、DEC 只增不改 git 基线）与 `packet` 的 git 版本链区间（`BASE..HEAD` / `FIX_BASE..HEAD`）。
- 子问题 3：`tp01-03-TC-13-test_plan_precedence_subset.yaml`、夹具 `data-5-discount-with-plan` 与 `evals/test-case-design/test-case-design/` 六份里 TCOV-12/23/47/72 等「测试计划优先/50%」条目随固定 100% 删改（清单见票 07 `## Comments`）。
- 「只有六份文档」类判据的常驻文件清单：常驻的只有 `scope-baseline.json`（`landing-map.json` 在落成阶段产生）；方案目录按第 6 步版本链做本地送审提交（`rev-n`）。
- 锁定旧「用户决策块」的用例：Q5 保留两块与 `用户给的` 来源，只删「可直接改」写法（map Notes 前提 1）；锁定「DEC 旧条目未改」的用例保留（Q4 保留只增不改，检查改走 `check --base` 的 git 基线）。
- `coding-workflow` 已定要改两处：`SKILL.md:98`（只留阶段结束一次提交，删阶段内不提交）、`:147`（引用块记区间），列入本票。

### 2026-12-30 skill-upper 纳入范围（同步清单要扩）

- 用户定（见 `map.md` Notes 前提 5）：「skill-upper也纳入本次需求一并处理，不作为限制条件」；允许改 `skill-upper` 源仓库 `C:/Study/skill-up/skills/skill-upper`（`SKILL.md`、`references/landing.md`、`numbering.json`、`scripts/check_landing.py` 等）。
- 对本票「改哪些文件」的影响：同步范围不再只是本仓库——要加上 `skill-upper` 源仓库的测试（`skill-upper` 自带脚本测试 / `evals` 里若有的，到本票处理时盘点）与 `C:/Study/skill-up` 的版本/测试命令（跨仓库验证方式：不 push，本地验证；本机生效靠把源改动同步到 `.agents/skills/skill-upper` 的方式在实施阶段定）。本仓库 `coding-workflow` 与根 `GLOSSARY.md` 里「六份」交接物表述、`numbering.py` 与 `numbering.json` 若改 JSON 输入面带来的单测改动，也归入同步清单。
