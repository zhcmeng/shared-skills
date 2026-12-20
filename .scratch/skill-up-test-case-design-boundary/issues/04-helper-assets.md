# 辅助脚本与平台说明放在哪一侧

Type: grilling
Status: resolved
Blocked by: 02

## Question

`test-case-design` 下面有三类跟落成／跑测沾边的辅助物：`references/评测方案/skill-up/prepare-local.sh`（跑测前把 `@USERPROFILE@` 换成本机路径、生成 `eval.local.yaml`）、`references/harness/claude-code/说明.md`（Claude Code 下输入栏与环境项怎么写）、`scripts/check_landing.py`（落成后的编号对账）。要定：

1. `prepare-local.sh` 归哪边：按 12-09「运行与配置知识迁进 skill-upper」，是否迁到 `skill-upper`，`test-case-design` 只保留占位符、本地配置不入库、第七份里怎么写落点这些设计约定并指向它；迁移时调用路径与文档引用怎么改；
2. `harness/claude-code/说明.md` 归哪边：它的「输入栏怎么写」「环境项怎么写」是设计规则，机制事实与 `skill-upper` 的 `runtime-behavior.md`「Skill installation」「User invocation」重复——是否留在 `test-case-design`、只把机制事实改为引用；
3. `check_landing.py`（以及 `check_docs.py`、`issue_ids.py`）分别归哪边、`skill-upper` 落成后该调用哪个；
4. 两边 `references/` 有没有其它也是「操作」却住在 `test-case-design` 的文件要一起归位。

## Comments

- 2026-12-20 边界订正（见「skill-up 的工具事实与 test-case-design 的设计知识归哪边」的 Answer）：`test-case-design` 只出测评方案（六份），落地方案（第七份）、落成、跑测、按结果改被测技能归 `skill-upper`。`prepare-local.sh`、`harness/claude-code/说明.md`、`check_landing.py` 随方案相关内容归 `skill-upper`；`check_docs.py` 对六份的检查留 `test-case-design`，对第七份的那组随落地方案归 `skill-upper`；取号（`issue_ids.py`）、编号定义与引用检查、落成编号对账归新建的通用编号管理技能。本票仍待细化：迁移后的引用与路径怎么改、还有没有其它操作类文件要一起归位。

## Answer

用户 2026-12-20 定（结合边界订正：`test-case-design` 只出测评方案（六份）；落地方案、落成、跑测、按结果改被测技能归 `skill-upper`；编号相关的取号、文档内编号定义与引用检查、落成编号对账归新的通用编号管理技能）：

1. **`prepare-local.sh`**：迁到 `skill-upper/scripts/prepare-local.sh`（新建 `scripts/`）。脚本用法行与所有文档里的命令改成以 `skill-upper` 技能根为基准：在技能根目录执行 `bash scripts/prepare-local.sh <eval.yaml> [<eval.yaml> ...]`，从别处调用写全路径 `<skill-upper 技能根>/scripts/prepare-local.sh`。`@USERPROFILE@` 占位符、本地配置不入库这些约定随 `方案说明` 与落地方案模板归 `skill-upper`；`test-case-design` 的 `references/评测方案/` 整个目录消失。
2. **`harness/claude-code/说明.md`**：整份迁到 `skill-upper/references/`（如 `references/harness-claude-code.md`）；文件里的 Claude Code 机制事实（`disable-model-invocation` 的拦法、消息开头的 `/技能名`、会话记录里的标记）改为指向 `runtime-behavior.md` 的「Skill installation」「User invocation」，只留设计规则（输入栏第一轮怎么写、环境项怎么写）。`test-case-design` 的 `文档模板.md` 输入栏与环境需求两句 harness 指引删掉，六份测评方案里不再出现 harness 字样；被测是 `disable-model-invocation: true` 的技能时第一轮输入以 `/技能名` 开头这类摆法，由 `skill-upper` 写落地方案时按 harness 说明写进说明块。
3. **三个脚本**：
   - `issue_ids.py` 归通用编号管理技能（取号）。
   - `check_docs.py` 拆开：六份测评方案的契约检查（栏目、禁用词、枚举、六类编号与对应表）留 `test-case-design`，编号部分改调通用编号技能；对第七份（落地方案）的结构检查（导语、方案节三块次序、对账表、成品落点）迁到 `skill-upper`，写成它自己的落地方案自检，落成前跑。
   - `check_landing.py`：编号对账的比对规则与能力（双向、部分落成、成品写法、跳过规则、不可行覆盖项排除、引用锚点）归通用编号技能；`skill-upper` 在落成后读取落地方案的「成品落点」表，把成品路径传给编号技能的对账命令，结果写进落成结果（读落地方案表的部分归 `skill-upper`，不在编号技能里内建落地方案格式）。
   - `skill-upper` 落成后的顺序：`skill-up validate` → 落地方案自检 → 编号技能对账；不调 `test-case-design` 的 `check_docs.py`（六份由 `test-case-design` 第 7 步自检，`skill-upper` 落成前只确认六份在、读得到）。
4. **其它要一起归位的东西**：
   - `references/异常处理.md` 拆开：通用的（出错先判归谁、不删用户文件、缺输入正常）留 `test-case-design`；与方案、落成有关的（`/skill-upper` 与 `skill-up` 的安装与硬停、`check_landing.py` 退 3 与非 UTF-8 不算错）迁到 `skill-upper` 的异常处理说明里。
   - `compat.env` 与 `plugin/hooks/skill-up-check`（用户定）：skill-up 版本声明的落点迁到 `skill-upper` 侧——声明放 `skill-upper`（`C:\Study\skill-up\skills\skill-upper/compat.env`，安装副本 `~/.claude/skills/skill-upper/compat.env`），`test-case-design/compat.env` 删除；`plugin/hooks/skill-up-check` 改为读安装的 `skill-upper` 技能目录里的声明（`$CLAUDE_CONFIG_DIR/skills/skill-upper/` 或 `$HOME/.claude/skills/skill-upper/`），`checks/verify.d/65-skill-up-check.sh` 的夹具与断言跟着改。具体实现到需求环节。
   - `tests/test-case-design/test_example.py` 里钉住 `references/评测方案/skill-up/` 与 `方案说明` 指向的断言，在需求环节跟着改。
   - `README` 里的旧说法留给「两侧 README 的职责声明要不要互写、写到什么份上」那张票。
