# skill-up 与 test-case-design 的边界重划 阶段计划

## 目标

按 wayfinder 八张决策票与 `requirements.md` 的定案，把 `test-case-design` 收缩为只出六份测评方案的设计技能，把落地方案（第七份）、落成、跑测、按跑测结果改被测技能交回 `C:\Study\skill-up\skills\skill-upper\`；新建通用的编号管理技能 `numbering-manager`（配置驱动，承接发号、文档内编号检查、落成对账、模板派生名字）；把 `compat.env`、hook 与仓库内检查测试迁到新边界上；最后用改后的 `test-case-design` 做测评、用 `skill-judge` 做收尾审查并抬版本号。

## 前提

- 两份需求文档已就绪：[requirements.md](requirements.md)、[nonfunctional-requirements.md](nonfunctional-requirements.md)，Status 均为 `ready`。
- wayfinder 地图没有待定决策（`map.md` 的「Not yet specified」为暂无）；八张决策票全部 resolved：[入口分工](issues/01-entry-split.md)、[事实归属](issues/02-fact-ownership.md)、[落成接口](issues/03-landing-interface.md)、[辅助资产](issues/04-helper-assets.md)、[回灌边界](issues/05-feedback-to-design.md)、[术语](issues/06-terminology.md)、[README 分工](issues/07-readme-role-statements.md)、[独立子代理](issues/08-subagent-dispatch.md)。
- 仓库根 `GLOSSARY.md` 已建（18 条）；本需求内如措辞需改按 [术语票](issues/06-terminology.md) 与用户确认。
- `C:\Study\skill-up` 是 `skill-upper` 所在的 fork 仓库（当前 `main` 干净）；`skill-upper` 的安装副本在 `~/.claude/skills/skill-upper/`（现在没有 `compat.env`）。不改 `skill-up` CLI 的 Go 代码。
- 本仓库当前插件版本号 `1.45.21`（`plugin/.claude-plugin/plugin.json` 与 `.claude-plugin/marketplace.json` 一致）；交付前抬一次，本批新增技能，抬中间位到 `1.46.0`。
- 验证入口：`bash tests/run.sh <技能名>`、`bash checks/verify.sh`（或对应模块）。
- 现有 `evals/test-case-design/`（15 条用例、4 份 eval 配置）与 `C:\Study\skill-up\skills\skill-upper\evals/`（12 条用例）里多数用例测的是旧边界的行为（第七份、缺工具硬停、scaffold、直接增改用例、观察转回归、缺失参考报告），阶段 6 处理。
- 技能类需求：`numbering-manager` 按 `shared-skills:skill-judge` 的创建用法创建，草稿落盘后自查；开发完成后在收尾阶段统一按判据审查（用户 2026-12-21 定）。

## 阶段

### 阶段 1：架构设计（全局）（已完成）

> **已完成**。提交 `b508ccf`；`architecture-design.md` Status: `frozen`。

**类型**：架构设计

**目的**

本层适用。依据：本次改动改变模块划分（新增 `numbering-manager` 技能；`test-case-design` 去掉第七份与落成相关资产；`skill-upper` 接纳落地方案与相关资产）、依赖方向（`test-case-design` 的 `check_docs.py` 调用 `numbering-manager`；`skill-upper` 读 `test-case-design` 产出的六份测评方案并调用 `numbering-manager` 对账；`plugin/hooks/skill-up-check` 从读插件内 `test-case-design/compat.env` 改为读安装目录的 `skill-upper/compat.env`）、变化范围（两个仓库加本仓库的 hook、检查与测试）与技术约束（纯标准库 Python、只读、跨平台、`plugin/` 整目录分发）。系统边界、模块划分、依赖方向、变化范围与技术与部署约束都要在全局定下来。

**改哪些文件**

- `architecture-design.md`（新建，按 `shared-skills:architecture-design` 的模板与判据写）。
- 本阶段不产出 `stages/stage-design-1.md` 与对应实施计划。

**关键实现点**

- 系统边界与交互方：使用者、Claude Code 宿主、插件安装、`skill-upper` 安装副本、`skill-up` CLI（范围外）；写清哪些在系统内、哪些只是外部依赖。
- 模块清单与职责：`test-case-design`、`numbering-manager`、`skill-upper`，以及 hook、检查/测试与 `evals/` 的归属。
- 依赖方向：三处跨技能/跨仓库的调用方向与产物接口（六份测评方案、编号技能的命令行与 JSON 配置、`compat.env`）；不得有反向依赖。
- 变化范围与不变项：哪些文件会改、哪些不改（`reference/技术/` 七份领域内容、`skill-up` CLI、`skill-upper` 的观察捕获等原有无关功能）。
- 技术与部署约束：纯标准库 Python、只读脚本、退出码约定、`plugin/` 下不放测试材料、跨平台（Windows 与 POSIX）。
- 已有依据：八张决策票、`GLOSSARY.md`、`requirements.md` 的「输入与取值范围」与「改动项与改动边界」。

**完成判据**

- `architecture-design.md` 按模板写齐适用栏目；判据逐条回答。
- builder check 通过、用户批准，`Status` 为 `frozen`。

**结论来源**

[requirements.md](requirements.md)、[map.md](map.md) 与八张决策票、[GLOSSARY.md](../../GLOSSARY.md)。

---

### 阶段 2：高层设计（全局）（已完成）

> **已完成**。提交 `b508ccf`；`high-level-design.md` Status: `frozen`。

**类型**：高层设计

**目的**

本层不适用。依据：技能之间只通过盘上的 Markdown 文档（六份测评方案、落地方案）、配置文件与命令行约定交接，没有跨组件的运行时数据流、通信协议、持久化或事务边界；`compat.env` 只是 hook 读的一个本地文本文件。改动内容落在架构层的模块划分与依赖方向上，阶段 1 已覆盖。

**改哪些文件**

- `high-level-design.md`（新建，按 `shared-skills:high-level-design` 模板的「不适用模板」写结论：正文只写「本层不适用」与依据，用三列表格逐项写场景数据流、通信协议、持久化、事务边界四项）。
- 本阶段不产出 `stages/stage-design-2.md` 与对应实施计划。

**关键实现点**

- 不套适用模板的栏目，不派 builder check；`Status` 走 `draft` → 用户确认 → `frozen`。

**完成判据**

- 用户确认判断与依据，`high-level-design.md` 的 `Status` 为 `frozen`。

**结论来源**

同阶段 1。

---

### 阶段 3：开发：通用编号管理技能 `numbering-manager`（已完成）

> **已完成**。提交 `77b84ce..9b589fd`（7 个提交，已合入 main 并推送）；`tests/numbering-manager/test_numbering.py` 70/70 通过；独立审查 3 Important + 6 Minor 已修；工作区已清理。

**类型**：开发

**目的**

新建通用、配置驱动的编号管理技能 `plugin/skills/numbering-manager/`，承接取号（原 `issue_ids.py`）、文档内编号定义与引用检查、落成/成品对账（原 `check_landing.py` 的编号规则与能力）、按模板派生名字；供 `test-case-design` 的 `check_docs.py`、`skill-upper` 的落成流程与后续其他需要编号的地方调用。本阶段的设计定下编号技能的命令、配置格式与输出，阶段 4 的 `check_docs.py` 与 `skill-upper` 对账都按它来。

**改哪些文件**

- 新建 `plugin/skills/numbering-manager/SKILL.md`、`references/`、`scripts/`、`README.md`。
- 新建 `tests/numbering-manager/` 下的测试。
- 过程产物：`stages/stage-design-3.md`、`stages/stage-plan-3.md`。

**关键实现点**

- 编号系列配置（前缀、数字格式、定义处识别、检查规则、写法、派生模板）；JSON 配置文件，经 `--config <file>` 传入（用户已确认）。
- 子命令 `overview`（总览）、`issue`（发号）、`names`（按模板派生名字，对应原 `--case-dirs`）、`check`（文档内编号校验：重复、悬空、连号、形制）、`reconcile`（落成对账：文档 ↔ 成品双向、部分落成、引用锚点）；所有子命令支持 `--json`；退出码 0 正常、1 校验不通过、2 用法或输入错误、3 尚未落成（用户已确认）。
- 发号从盘上文档推号、不跳号、空号不回收、不另存台账；校验与对账沿用原脚本的既有规则与边界情况（前缀漏 `-` 的提示、三位位次、不可行覆盖项排除、非 UTF-8 文件跳过等），并把规则拆到配置里，不内建落地方案格式（读成品落点表归 `skill-upper`）。
- 只读、跨平台（Windows 与 POSIX）、纯标准库 Python；人读输出与 `--json` 机读输出。
- 按 `shared-skills:skill-judge` 的创建用法创建：description 写清做什么、何时用、反向边界（不用于非编号的文档检查）；`SKILL.md`、`references/` 不出现也不指向 `README`。
- 技能正式内容里不写死本机绝对路径；正文里的本地链接都要有效。

**完成判据**

- 新技能草稿落盘并通过按 skill-judge 判据的自查（归收尾阶段复查）。
- `tests/numbering-manager/` 对五项能力、`--json` 输出与四个退出码各有可重复的通过用例。
- `bash tests/run.sh numbering-manager` 通过；`check_links.py` 对 `plugin/skills/numbering-manager/` 无坏链。
- 阶段 4 的 `check_docs.py` 与 `skill-upper` 调用该技能的配置与命令已写进技能文档。

**结论来源**

[事实归属票](issues/02-fact-ownership.md) 第 5 条、[辅助资产票](issues/04-helper-assets.md) 第 3 条、用户对 Q2 与 Q3 的确认、`requirements.md`。

---

### 阶段 4：开发：两侧技能边界改造（`test-case-design` 收缩、`skill-upper` 接管）（已完成）

> **已完成**。提交 `0e9db08`（阶段 4 代码改动，因 65 的 watch 声明被拦延到阶段 5 一并提交）；独立评审 1 Important + 4 Minor 已修；`tests/run.sh` 全量通过。

**类型**：开发

**目的**

按 [入口分工](issues/01-entry-split.md)、[事实归属](issues/02-fact-ownership.md)、[落成接口](issues/03-landing-interface.md)、[辅助资产](issues/04-helper-assets.md)、[回灌边界](issues/05-feedback-to-design.md)、[术语](issues/06-terminology.md)、[README 分工](issues/07-readme-role-statements.md)、[独立子代理](issues/08-subagent-dispatch.md) 与用户对六份禁用词表的选择，把 `test-case-design` 收缩到只出六份测评方案，把落地方案、落成、跑测、按跑测结果改被测技能与迁出资产落到 `skill-upper`。两边是同一个接口的两侧，放在一个阶段里设计，保证文件名、节名、命令与约定两边对得上。

**改哪些文件**

- `plugin/skills/test-case-design/`：`SKILL.md`、`references/流程.md`、`references/覆盖率与完成准则.md`、`references/技术选型与组合.md`、`references/文档模板.md`、`references/文档示例.md`、`references/异常处理.md`、`scripts/check_docs.py`、`README.md`；新增 `numbering.json`（六份编号系列与派生模板，产出六份时写进产出目录）；删 `references/实施方案规格说明.md`、`references/评测方案/`（整目录）、`references/harness/`、`scripts/issue_ids.py`、`scripts/check_landing.py`、`compat.env`。`references/技术/` 七份领域内容不改。
- `C:\Study\skill-up\skills\skill-upper\`：`SKILL.md`、`references/landing.md` 与其它受影响的 references、`assets/`、`README.md`、`README.zh.md`；新增 `references/harness-claude-code.md`、迁入的方案说明（原 `references/评测方案/skill-up/方案说明.md`，改为本技能内部指向）、落地方案模板（原 `文档模板.md` 第十节与 `文档示例.md` 第七节的内容）、落地方案自检脚本（原 `check_docs.py` 第七份检查组）、`scripts/prepare-local.sh`、`scripts/check_landing.py`、`compat.env`、落成侧编号配置 `numbering.json`、方案相关的异常处理说明。
- 测试：`tests/test-case-design/test_check_docs.py`、`tests/test-case-design/test_example.py` 等；过程产物 `stages/stage-design-4.md`、`stages/stage-plan-4.md`。

**关键实现点**

- **`test-case-design` 只出六份测评方案**：description 与入口触发语按 01 票改（保留设计侧触发语，写明产出是六份测评方案文档，落成、跑测、按结果改技能用 `/skill-upper`）；主流程去掉第七份步骤与「用户点名出第七份」；异常处理只留通用的（方案/安装/`check_landing` 相关迁 `skill-upper`）；`文档模板.md` 删第十节、`文档示例.md` 删第七节、两句 harness 指引删掉；`README.md` 按 07 票清理。
- **六份禁用词表精简**（用户 2026-12-21 定）：`SKILL.md` 的「六份里不许出现的东西」表删去 `skill-up`、`eval.yaml`、`case.yaml`、`graders/` 四个落地方式词，改为一条不举具体工具名的通用规则；保留 `WSL2`、`Docker`、`本机 Windows`（`Decision Basis.md` 不查）与 `LEAKED`（`references/`、`GB/T`、`TD1`～`TD4`）；`check_docs.py` 的 `SCHEME_WORDS_MIN` 与相关解析、测试跟着改；不在 `skill-upper` 侧补兜底检查。
- **`check_docs.py`**：去掉第七份检查组；六份的契约检查保留，编号部分改调 `numbering-manager`（按阶段 3 定的 JSON 配置与子命令；用产出目录里的 `numbering.json`，缺配置报输入错误、不静默跳过编号检查；产出目录另有项目配置时自动追加为第二份）。`文档模板.md` 删第二节下的「落成约定」子节与第十节，`文档示例.md` 删第七节。
- **`test-case-design` 第 6 步自检**：写明用独立子代理（新上下文、不继承主会话上下文、不用 fork）逐条复查判据、输入指代、无关动作，返回问题清单，主流程回第 4、5 步改；「手上已经有一组用例」入口承接带证据修改。
- **`skill-upper` 接口**：`landing.md` 与 `SKILL.md` 点名 `shared-skills:test-case-design` 为六份测评方案产出者，按六个固定文件名读，产出目录由用户给或调用时指定，缺任何一份停下并提示先走 `test-case-design`；加「写落地方案」一步（读六份后、写配置前照迁入模板自己写）；落成后顺序为 `skill-up validate` → 落地方案自检 → 调 `numbering-manager` 对账（`skill-upper` 读成品落点表、传成品路径与落成状态，同时传产出目录的 `numbering.json` 与技能目录的落成侧 `numbering.json` 两份配置，结果写进落成结果）→ 回填成品落点表；不重跑 `check_docs`。迁入的落成约定（原文档模板第二节的子节）写进 `landing.md`：各类编号在成品里写在什么位置（`TM-` 写进分组说明、`TCOV-` 写进覆盖它的那条用例处、`TC-` 写进用例名字、`TP-` 写进分组说明、`DATA-` 写进取它的那处、`ENV-` 写进用到它的那处、`DEC-` 只在成品与产出有出入时写）、六类都要出现、一条覆盖项一个号、成品里的编号不重编、名字照英文名取、成品写出来后回填成品落点表并跑对账。
- **落成偏差**：落地方案模板的「说明」块单列「落成偏差」一节（一行一条：编号或字段、设计的写法、落成的做法、为什么偏、代价）；「跑不了原样」不算偏差；`landing.md` 的 Record deviations 指向它；设计缺陷回 `test-case-design`，不记作偏差。
- **跑测失败回灌**：`skill-upper` 写五类失败（被测技能缺陷、测评方案缺陷、落地方案或落成缺陷、执行与环境错误、不稳定）及去向；失败分析、设计缺陷回改、Step 8 改被测技能、落成、`test-case-design` 第 6 步自检五处用独立子代理，写明各自输入、边界与不走子代理的清单。
- **资产迁移**：`prepare-local.sh` 迁 `skill-upper/scripts/`，命令以 `skill-upper` 技能根为基准，`test-case-design/references/评测方案/` 整个目录消失；`harness` 说明迁 `references/harness-claude-code.md`（只留设计规则，机制事实指向 `runtime-behavior.md` 的 Skill installation／User invocation）；原方案说明迁入 `skill-upper` references 并改内部指向；原「事实与后果」总表与两侧同步约定不再需要。
- **版本声明**：`compat.env` 迁到 `skill-upper`（`skill_up_cli=0.17.0`，安装副本 `~/.claude/skills/skill-upper/compat.env`），`test-case-design/compat.env` 删除。
- **术语与 README**：接口名词以 `test-case-design` 的中文固定叫法为准，`skill-upper` 保留英文术语与工具字段名，交叉处注明中文对应；`landing.md` 等交叉处补中文叫法；`skill-upper` 的 `README.md` 与 `README.zh.md` 同步改（分工三句、点名对方、清掉 Scaffold／直接增改用例／观察转回归的承诺）；两侧 README 不写流程细节，技能正式内容不出现也不指向 `README`。

**完成判据**

- `test-case-design` 包内不再有迁走的文件，也不再出现 skill-up 相关的用法说明与指针（保留的检查只含具体环境名与来源泄露词）；`skill-upper` 的 `SKILL.md`、`landing.md` 写明边界、六个固定文件名与落地方案编写要求。
- `test-case-design` 产出带 `numbering.json`，缺配置时 `check_docs.py` 报输入错误；`skill-upper` 的落成侧 `numbering.json` 与 `scripts/check_landing.py` 就位，对账传两份配置。
- `bash tests/run.sh test-case-design` 通过（测试已按新边界改）；`check_links.py` 对两个包无坏链。
- `skill-up validate --skill C:\Study\skill-up\skills\skill-upper`（按工具实际用法）与 `skill-upper` 的落地方案自检通过。
- 两个 README 的分工段与文件结构跟改；`GLOSSARY.md` 的词与两侧文档用词一致。
- 用户确认表述与需求逐条一致。

**结论来源**

八张决策票、用户对 Q2／Q3／Q4 的确认、`requirements.md` 各条目。

---

### 阶段 5：开发：仓库配套（hook、检查与测试迁移）（已完成）

> **已完成**。提交 `6705c3d`（`fix(skill-up-check)`）、`3b48c38`（`test(skill-up-check)`，最终评审后补带引号声明的用例与反断言）、`0379d19`（`test(prepare-local)`）与 `docs(skill-boundary)` 提交两笔（阶段 5 文档与完成块补记）；`checks/verify.sh`、`tests/run.sh` 全量通过；65 夹具覆盖声明在安装的 `skill-upper/compat.env` 下的 deny/allow 与声明格式不对的 deny；安装副本已同步（zip 交用户操作后验收）；prepare-local 测试迁到 skill-up 仓库并跑通，本仓库已删该目录。

**类型**：开发

**目的**

把 `compat.env` 迁到 `skill-upper` 之后，改 `plugin/hooks/skill-up-check` 的读取位置与提示；把 `checks/verify.d/` 的夹具、断言与测试目录的归属改到新边界上；让仓库的检查链（65 版本检查、90 test-case-design 链）与 `tests/run.sh` 在改动后全部通过。

**改哪些文件**

- `plugin/hooks/skill-up-check`（读取 `$CLAUDE_CONFIG_DIR/skills/skill-upper/compat.env` 或 `$HOME/.claude/skills/skill-upper/compat.env`，注释与提示文案跟着改）。
- `checks/verify.d/65-skill-up-check.sh`（夹具改为在安装的 `skill-upper` 目录放/缺 `compat.env`，断言与 `watch` 声明跟着改）。
- `checks/verify.d/90-test-case-design.sh`（注释与 watch 声明里的旧脚本名等，若涉及）。
- `tests/test-case-design/`：`test_example.py` 的断言按新边界改（不再钉 `references/评测方案/` 与方案说明指向）；`test_check_landing.py`、`test_issue_ids.py` 随实现归 `tests/numbering-manager/`（对账测试归编号技能）；`test_check_docs.py` 跟着禁用词与编号调用改。
- `tests/prepare-local/`：引用迁后 `skill-upper/scripts/prepare-local.sh` 与方案说明的路径，迁移后同步改引用或随之迁走。
- `GLOSSARY.md`（如需补词）。
- 安装副本 `~/.claude/skills/skill-upper/`：从 `C:\Study\skill-up\skills\skill-upper\` 同步阶段 4 改完的技能文件（安装器排除 `evals/`），供阶段 5 的 hook 验收与阶段 6 的跑测使用。

**关键实现点**

- 同步安装副本：按 skill-up 安装器的复制口径（排除 `evals/`）把源码目录复制到 `~/.claude/skills/skill-upper/`，`compat.env` 随之就位；真实 hook 验收读这一份，阶段 6 跑测用的 `/skill-upper` 也是这一份，避免验收还在用旧技能。

- hook 只用 bash 内建命令、任何异常都静默退出、不阻塞会话的现有性质不变；读不到声明、声明格式不对、版本旧、技能目录缺时的 deny 行为与提示保持现有约定。
- `65-skill-up-check.sh` 覆盖：声明在 `CLAUDE_CONFIG_DIR` 与 `HOME` 两种定位下都能找到；两种都缺时给出明确提示；版本不符与缺声明照样 deny。
- `tests/run.sh` 扫 `tests/*/test_*.py`，新目录 `tests/numbering-manager/` 放编号技能的测试；`900` 链的「`plugin/` 下不放测试材料」检查照旧通过。
- `tests/prepare-local/` 的处理方式在阶段设计中定（改指向或迁到 skill-up 仓库）。

**完成判据**

- `bash checks/verify.d/65-skill-up-check.sh`（或 `bash checks/verify.sh` 对应模块）通过；`bash checks/verify.d/90-test-case-design.sh` 通过。
- `bash tests/run.sh test-case-design`、`bash tests/run.sh numbering-manager`、`bash tests/run.sh prepare-local`（若留本仓库）全部通过。
- 安装副本 `~/.claude/skills/skill-upper/` 与源码一致（不含 `evals/`），真实 hook 读得到 `compat.env`。
- `plugin/hooks/skill-up-check` 没有写死本机绝对路径。

**结论来源**

[辅助资产票](issues/04-helper-assets.md) 第 4 条、`requirements.md`「改动项与改动边界」「怎么算做完」。

---

### 阶段 6：测评：边界改造后的 test-case-design 测评

**类型**：测评

**目的**

用改后的 `shared-skills:test-case-design` 为 `test-case-design` 设计验收测评，再用 `/skill-upper` 落成并跑测：把 `evals/test-case-design/` 里测旧边界行为的用例（第七份、缺工具硬停、scaffold、直接增改用例、观察转回归、缺失参考报告等）按新边界重写或删除，并在真实运行中验证新边界成立（六份测评方案不含落地方式词、编号配置与编号校验走 `numbering-manager`、第 6 步三类复查由独立子代理做、触发语与入口）。用户 2026-12-21 定：本次需求不改动 `skill-upper` 的测评。

**改哪些文件**

- `evals/test-case-design/`（设计文档放 `evals/test-case-design/test-case-design/`，以及 `eval*.yaml`、`cases/`、`fixtures/`）。
- 不改 `C:\Study\skill-up\skills\skill-upper\evals/` 下的 cases、eval 配置、fixtures 与设计文档。
- 本阶段不产出 `stages/stage-design-6.md` 与实施计划（按 `coding-workflow` 的测评流程走）。

**关键实现点**

- 用改后的 `shared-skills:test-case-design` 走正式设计，产出六份测评方案；设计文档经用户确认。
- 由改后的 `/skill-upper` 读六份、写落地方案、落成、回填落点表、调编号技能对账、跑测；调试跑与三遍验收跑按 `run-discipline.md` 的纪律；跨技能接口只走对方公开的用法。阶段内每次改 `skill-upper` 源码后，按安装器口径同步到 `~/.claude/skills/skill-upper/`（排除 `evals/`），再继续跑测。
- 新增或重写的用例至少覆盖新边界的关键行为：`test-case-design` 的 description／触发语与新入口、不产出第七份、六份通用稿不含落地方式词；`test-case-design` 的编号配置与编号校验走 `numbering-manager`（缺编号配置报输入错误）；第 6 步的三类复查由独立子代理做。
- 编号技能本身的行为由阶段 3 的单元测试覆盖；测评阶段只验证它与 `test-case-design` 的调用关系。

**完成判据**

- 测评方案经用户确认；落成后 `skill-up validate`、落地方案自检、编号对账通过。
- 三遍验收跑按纪律通过（每遍全部用例 `PASS`）；若环境阻塞（凭据、引擎等），明确记录阻塞原因与未完成项，不宣称通过。
- `evals/test-case-design/` 里不再有测旧边界行为的用例；`skill-upper` 的 evals 未改动。

**结论来源**

[requirements.md](requirements.md)「怎么算做完」、用户对 Q4 的答复（靠后续 `test-case-design` 的测评验证）、[回灌边界票](issues/05-feedback-to-design.md)、用户 2026-12-21 的答复（不改动 `skill-upper` 的测评）。

---

### 阶段 7：收尾：skill-judge 审查与版本号

**类型**：其它

**目的**

用户 2026-12-21 定：开发完成后作为一个收尾阶段再按 `shared-skills:skill-judge` 的判据审查。对改动后的 `plugin/skills/test-case-design/`、`C:\Study\skill-up\skills\skill-upper/` 与新建的 `plugin/skills/numbering-manager/` 按判据做一次审查（含开发前现状问题清单里已列的问题），出问题清单（格式与严重等级按 skill-judge 报告规则，报告在对话里出、不落盘）；本次改动新引入的问题修掉并复查；其余问题交用户定。最后按仓库规则抬插件版本号。

**改哪些文件**

- 复查后的修复视审查结果改对应技能文件；改到 `skill-upper` 时按安装器口径同步到 `~/.claude/skills/skill-upper/`（排除 `evals/`）。
- `plugin/.claude-plugin/plugin.json`、`.claude-plugin/marketplace.json`（版本号 `1.45.21` → `1.46.0`，两处一致）。
- 不新建产物文件（问题清单在对话里出）。

**关键实现点**

- 按 skill-judge 的评估流程读三个技能包（含 `references/`、`assets/`、`scripts/`）并逐面检查；未整份读完的文件在结论里写明。
- 新引入的问题必须修掉，修完重新复查；现状遗留问题按用户对清单的选择处理，未选的记入 `requirements.md` 的「范围外」。
- 复查修复改到 `skill-upper` 后，再同步一次安装副本（排除 `evals/`）。
- 版本号抬中间位（本批新增技能），两处一致。

**完成判据**

- 三个技能包的审查报告已出；本次新引入的问题为 0 或已修并复查通过。
- 版本号两处一致并已抬到 `1.46.0`。
- 安装副本 `~/.claude/skills/skill-upper/` 与源码一致（含阶段 6 的修改，不含 `evals/`）。
- 用户确认。

**结论来源**

用户对 Q1 的答复、`CLAUDE.md` 的版本号规则、`requirements.md`「改动项与改动边界」的技能类需求审查一条。

---

## 依赖关系

```text
阶段 1 架构设计（全局）
   │
   v
阶段 2 高层设计（不适用）
   │
   v
阶段 3 开发：numbering-manager
   │
   v
阶段 4 开发：两侧技能边界改造（test-case-design 收缩、skill-upper 接管）
   │
   v
阶段 5 开发：仓库配套（hook、检查与测试迁移）
   │
   v
阶段 6 测评：边界改造后的技能测评
   │
   v
阶段 7 收尾：skill-judge 审查与版本号
```

- 阶段 4 的 `test-case-design` 与 `skill-upper` 两侧放在同一阶段：文件名、节名与调用约定要一起设计，分开会让设计依赖倒挂。其中对 `numbering-manager` 的命令调用依赖阶段 3 的设计结论。
- 阶段 5 依赖阶段 4 定下的 `compat.env` 落点、被迁文件的最终路径与测试归属。
- 阶段 6 依赖阶段 4 改好的 `test-case-design`（用它自身设计测评，并用 `/skill-upper` 落成跑测）。
- 阶段 7 依赖阶段 1–6 全部完成。

## 范围外

- `skill-up` CLI 的 Go 代码（`C:\Study\skill-up` 的 Go 源码）不改。
- `skill-upper` 的观察捕获与审查、迁移、安装等与 `test-case-design` 没有交集的功能不重新设计（只按边界改接口、触发语与 README）。
- 需求、功能、代码、脚本等非技能对象的测试落成方式（不经过 skill-up）。
- 12-09 已定且未被本次边界订正取代的分工不重开。
- 开发前的现状问题清单不单独挑选；按用户定，收尾阶段统一按 `skill-judge` 审查。
- `plugin/rules/` 与 `skill-judge`、`coding-workflow` 等其它技能不改。
- 其它技能的评测材料（`evals/architecture-design/` 等）不改；只动受本次边界影响的 `evals/test-case-design/`。
- `skill-upper` 的测评（`C:\Study\skill-up\skills\skill-upper\evals/` 的 cases、eval 配置、fixtures 与设计文档）不改动（用户 2026-12-21 定）。
