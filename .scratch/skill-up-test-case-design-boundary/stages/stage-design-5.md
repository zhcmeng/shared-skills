# 阶段 5 设计：仓库配套（hook、检查与测试迁移）

依赖的全局设计：[architecture-design.md](../architecture-design.md)、[high-level-design.md](../high-level-design.md)。

## intent and the why

阶段 4 把 `compat.env`、`prepare-local.sh` 与相关测试的归属改到新边界上，但按阶段划分没有动本仓库的 hook、检查脚本与测试目录，也没有同步安装副本。本阶段收尾这些配套：

- `plugin/hooks/skill-up-check` 改为从安装的 `skill-upper` 技能目录读 `compat.env`（`$CLAUDE_CONFIG_DIR/skills/skill-upper/compat.env` 或 `$HOME/.claude/skills/skill-upper/compat.env`），不再从插件目录的 `skills/*/compat.env` 读；文案里的 `test-case-design` 改成 `skill-upper`、安装位置。
- `checks/verify.d/65-skill-up-check.sh` 的夹具、断言、watch 声明跟到新位置；`checks/verify.d/90-test-case-design.sh` 的注释去掉已删测试与七份的说法。
- `tests/prepare-local/` 测试的脚本 `prepare-local.sh` 已迁到 `C:\Study\skill-up\skills\skill-upper\scripts\`，测试随被测脚本迁到 skill-up 仓库 `skills/skill-upper/evals/`，本仓库不再留。
- 按 skill-up 安装器口径（排除 `evals/`）把 `C:\Study\skill-up\skills\skill-upper\` 同步到安装副本 `~/.claude/skills/skill-upper/`，供 hook 验收与阶段 6 跑测使用。

阶段 4 的裁定是 shared-skills 暂存的改动与 65 的钩子修复一并提交：65 的 watch 声明里还列着已删除的 `plugin/skills/test-case-design/compat.env`，`checks/verify.sh` 跑任何检查前先校验 watch 路径存在性，因此阶段 4 的提交被拦下。本阶段修好 65 之后，提交前的检查链才能通过。

## goals, non-goals, anti-goals

**判据 1（设计范围）**：这次设计的是本仓库「开发期验证材料」模块的仓库配套改动、`skill-up-check` hook 的声明读取位置改动、以及安装副本同步，对应需求「skill-up 版本声明与 hook」与「怎么算做完 · 测试与检查」两条。高层设计不适用，没有场景编号与步骤可引；本阶段改动的是检查、测试与 hook 的读文件路径，不是三份文档里的进程间数据流或事务。

- `plugin/hooks/skill-up-check`（hook 的读声明位置、文案、去掉不再需要的插件根计算与多份声明分支）。
- `checks/verify.d/65-skill-up-check.sh`（夹具、断言、watch 声明）。
- `checks/verify.d/90-test-case-design.sh`（注释里旧测试名与七份说法）。
- `tests/prepare-local/`：4 个文件（`prepare_local_support.py`、`test_prepare_local.py`、`test_tp5_prepare_script.py`、`test_tp6_end_to_end.py`）迁到 `C:\Study\skill-up\skills\skill-upper\evals\`；本仓库删除该目录。skill-up 仓库 `Makefile` 的 `test-plugin` 加运行迁移后测试的命令。
- 安装副本 `~/.claude/skills/skill-upper/`：从 `C:\Study\skill-up\skills\skill-upper\` 同步，排除 `evals/`。
- `tests/test-case-design/` 与 `tests/numbering-manager/`：阶段 4 已改完旧测试（`test_example.py` 不钉 `references/评测方案/`；`test_check_docs.py` 跟着禁用词与编号调用改；`test_issue_ids.py`、`test_check_landing.py` 删除，编号能力由 `tests/numbering-manager/test_numbering.py` 的 70 条用例覆盖）。本阶段只复跑确认，不改这两个目录；发现缺口按阶段 4 设计补，不在本设计里重新设计它们。
- `GLOSSARY.md`：需求要求的 18 条术语已在仓库根（阶段 4 已核对一致），本阶段不改。

**目标**：

- hook 只读安装的 `skill-upper/compat.env`；`CLAUDE_CONFIG_DIR` 与 `HOME` 两种定位都能找到声明；两种都缺时给出明确路径提示；声明缺、声明格式不对、版本旧、技能目录缺照样 deny；版本新给警告；异常一律静默退出。
- 65 覆盖上述行为；watch 声明只列仍存在的路径；`bash checks/verify.d/65-skill-up-check.sh` 与 `90-test-case-design.sh` 通过。
- `tests/prepare-local` 的脚本行为与端到端覆盖随 `prepare-local.sh` 落在 skill-up 仓库并在其测试链里运行；本仓库 `tests/run.sh` 全量通过。
- 安装副本与源码除 `evals/` 外一致，含 `compat.env`、`numbering.json`、`scripts/`、`assets/`、`references/` 的新文件。

**非目标**：

- 不改两个技能包的内容、编号技能、`plugin/hooks/hooks.json`、`checks/verify.sh`、`checks/module-env.sh`、其它 `verify.d/` 模块；阶段 4 已改了技能正文，本阶段不再改。
- 不改 `evals/`（阶段 6 改受边界影响的两套 evals）；`evals/coding-workflow-rules/eval.yaml` 注释里残留的旧 `prepare-local.sh` 路径不在本阶段范围，留给阶段 6 或用户决定。
- 不抬插件版本号（阶段 7）。
- 不改 `skill-up` CLI 的 Go 代码；不装、不重装 `skill-upper`（安装副本是复制同步，不是跑 `skill-up` 安装）。
- 不修改 `C:\Study\skill-up` 仓库的提交状态：迁入的测试与 `Makefile` 一行改动留在工作区，不提交、不推送（与阶段 4 的约定一致）。
- 不改 skill-upper 的公开接口、脚本与文档内容（迁测试只读它的 `scripts/prepare-local.sh`、`references/skill-up-design.md`、`evals/`）。

**反目标**：

- hook 仍从插件目录读 `skills/*/compat.env`，或在文案里把声明说成 `test-case-design` 的。
- hook 在异常、缺少输入或声明读不到时往 stderr 写东西、退出非 0、输出不是合法 JSON。
- 65 的断言依赖开发机上装没装 skill-upper、装的是哪一版；夹具写到真实用户目录。
- 把 `tests/prepare-local/` 留在本仓库指向 `C:\Study\skill-up` 的目录：跨仓库依赖，本仓库单独检出不成立。
- 迁移后的测试依赖 shared-skills 的版本号、`checks/verify.sh`、`evals/coding-workflow-rules/eval.yaml` 或旧中文《方案说明》的措辞。
- 安装副本带 `evals/`、带源码已删除的文件、与源码有差异。

## constraints

**判据 2（上层约束的承接）**：

| 架构约束 | 本设计的做法 |
|:---|:---|
| `compat.env` 的声明格式与落点由 `skill-up-check` 侧约定，`skill-upper` 按约定提供文件（`~/.claude/skills/skill-upper/compat.env` 或 `$CLAUDE_CONFIG_DIR/skills/skill-upper/compat.env`） | hook 读 `<config_dir>/skills/skill-upper/compat.env`；`config_dir` 取 `$CLAUDE_CONFIG_DIR`（非空）或 `$HOME/.claude`（非空），两者都空退字面 `~/.claude`；声明是一行 `skill_up_cli=数字.数字.数字`，跳过 `#` 注释与空行，去行尾 CR 与外层引号；值不是三段数字时按「声明格式不对」deny（对应需求异常结果的「声明格式不对」）；不改 `skill-upper/compat.env` 的内容 |
| 技能安装目录不在插件目录里；部署形态 `plugin/` 整目录分发，`skill-upper` 安装在用户目录，安装器排除 `evals/` | hook 不再读任何插件内文件，去掉 `PLUGIN_ROOT` 计算；安装副本按同一口径（除根下 `evals/` 外的全部文件）从源码复制 |
| `plugin/` 整目录分发、不放测试材料 | 除 hook 自身外不在 `plugin/` 下加任何文件；测试放本仓库 `tests/` 或 skill-up 仓库的 `skills/skill-upper/evals/`（安装器排除，不分发） |
| 开发期验证材料只按被验证技能公开的约定写断言，不为测试在技能上加接口 | 迁移后的测试只读 `skills/skill-upper/scripts/prepare-local.sh`、`references/skill-up-design.md`、`evals/`；不要求 skill-upper 加测试专用文件或开关 |
| 开发期验证材料依赖 `skill-upper`、`skill-up-check` 但改不了接口 | 本阶段改的是开发期验证材料与 `skill-up-check` 自身（同属本仓库），不要求 `skill-upper` 内容跟着改，也不改 `skill-upper` |
| hook 由 Claude Code 在 PreToolUse 触发，输出必须是 JSON，异常时不能阻塞会话；hook 只用 bash 内建命令 | 保持现有写法：只用 bash 内建、不用外部命令、结尾 `main "$@" \|\| true`、`main` 内 `return` 不用 `exit`、bash 3.2 兼容写法；新代码不引入数组关联、`mapfile`、`${var,,}` 等 |
| 技能之间不读对方的内部实现 | 本仓库不再测试另一个仓库里的脚本；测试随脚本迁走 |
| 脚本跨平台（Windows 与 POSIX）、纯标准库 Python | 迁移后的测试保持纯标准库 Python，bash 经 `bash()` 定位 Git Bash，`git` 经 `git()` 定位 |
| 引用 `shared-skills:language-idioms` 的语言判据 | 当前 `language-idioms` 只挂 Erlang（`references/erlang.md`），本次是 bash 与 Python 测试迁移，没有可引用的条目；按 bash 与既有 Python 测试的写法写 |

本设计不改动架构设计里的任何约束，也不回阶段 1 改文档；`architecture-design.md` 的 Status 保持 `frozen`。

**要回需求环节改的一处**：`requirements.md`「怎么算做完 · 测试与检查」写着 `bash tests/run.sh prepare-local` 全部通过；`plan.md` 阶段 5 的完成判据带「（若留本仓库）」，需求「改动项与改动边界」也允许 `tests/prepare-local/` 随之迁走。设计按迁走处理（见 approaches 第 1 条），本仓库 `tests/run.sh` 不再有 `prepare-local` 这一门，那条验收条件照原样写会失败。需更新 `requirements.md` 该条为：本仓库 `bash tests/run.sh test-case-design`、`bash tests/run.sh numbering-manager` 与全量 `bash tests/run.sh` 通过；迁到 skill-up 仓库的 prepare-local 测试在其 `make test-plugin` 里通过。按流程把 `requirements.md` 退回 `needs-info`，更新后交用户核对再恢复 `ready`；核对前不写实施计划。

**判据 13（非功能约束的详细层应对）**：`nonfunctional-requirements.md` 写明本需求不涉及非功能约束，没有逐条可对应的约束，本层无应对项。

## approaches

这一层需求与阶段计划没有指定，下面四处是本设计定的做法：

1. **`tests/prepare-local/` 的去向（采用 A）**
   - A. 随 `prepare-local.sh` 迁到 `C:\Study\skill-up\skills\skill-upper\evals\`，并在 skill-up 仓库 `Makefile` 的 `test-plugin` 加运行命令（采用）：被测脚本在 skill-up 仓库，测试与脚本同仓库；`skills/skill-upper/evals/` 已是 skill-upper 自己的脚本测试落点（`test_regression_scripts.py` 在那里，由 `make test-plugin` 运行），安装器排除 `evals/`，不会随技能装给使用者；skill-up 的 CI 跑 `make test-plugin`，测试会持续运行。代价：改了另一仓库的 `Makefile` 一行与测试文件；本仓库不再有 `bash tests/run.sh prepare-local` 这个入口。
   - B. 留本仓库，测试指向 `C:\Study\skill-up\skills\skill-upper`：本仓库测试依赖另一仓库的目录位置；本仓库单独检出、别的机器没有那份克隆时必然失败。不采用。
   - C. 删除测试：`prepare-local.sh` 的 35 条行为用例与端到端用例失去覆盖，需求写的「同步改引用或随之迁走」不满足。不采用。
2. **hook 读不到声明、声明格式不对与技能目录缺的提示组合（采用 A）**
   - A. 技能目录缺时只报「技能目录缺」一条（含安装命令）；技能目录在、`compat.env` 缺、没有 `skill_up_cli` 行或值空时只报「读不到声明」一条（含 `<skill_dir>/compat.env` 路径）；技能目录在、值不是三段数字时只报「声明格式不对」一条；三者不同时报（采用）。安装命令已给出恢复路径，不把同一个原因写成两条；需求异常结果把「读不到声明」「声明格式不对」「技能目录缺」列为三种情形，各对应一条提示。
   - B. 两个问题都报：技能目录缺时必然也读不到声明，同一次 deny 里出现两条同一原因的话，文案变长且让人以为有两处坏了。
   - C. 技能目录缺时不报声明问题，命令也缺时沿用旧的「读不到 test-case-design 声明」提示：旧提示指向已经不存的位置，与本次迁移矛盾。
3. **65 脚本的夹具与断言（采用 A）**
   - A. 夹具把声明写进临时 `HOME/.claude/skills/skill-upper/compat.env`；另设 `CLAUDE_CONFIG_DIR` 定位夹具（写 `$fx/config/skills/skill-upper/compat.env`）；删掉「多份声明」用例与仓库内 `compat.env` 格式检查，把格式检查改到夹具用例上（`skill_up_cli=abc`、`skill_up_cli=0.16` 要被 deny，见「处理逻辑与错误」B）（采用）。新模型下声明只在安装的 skill-upper 目录里一份；本仓库不再有声明文件可查格式，格式由 hook 自己判、65 的夹具覆盖它。
   - B. 保留扫描插件 `skills/*/compat.env` 的用例并让 hook 兼容旧位置：旧位置已不存在，兼容分支没有调用方，违反「没有使用方的分支删除」。
4. **安装副本同步方式（采用 A）**
   - A. 把源码目录除 `evals/` 外的全部文件复制到 `~/.claude/skills/skill-upper/`，覆盖已有文件、补新增文件，复制后删目标下可能存在的 `evals/`，再用 `diff -rq` 对比源码（排除 `evals/`）与目标确认一致，并确认目标没有源码没有的旧文件（采用）。与 `ListSkillFiles` 的排除口径一致（技能根下名为 `evals` 的目录整个跳过）。`~/.claude/skills/skill-upper` 是指向 `~/.agents/skills/skill-upper` 的符号链接（`~/.claude/skills` 下的技能大多是指向 `~/.agents/skills` 的链接；`.agents/.skill-lock.json` 没有登记 skill-upper，是手工放的目录）：照 `~/.claude/skills/skill-upper/` 写入会顺着链接写入实目录，链接保持不动——保留现有链接布局，不删链接、不改建成真实目录，`.agents/skills/skill-upper` 与 `.claude/skills/skill-upper` 同指一份内容。**按用户在执行计划确认时的指示改定执行方式**：同步不由本会话执行——把源码目录除 `evals/` 外的文件打成 zip（顶层目录 `skill-upper/`，不含 `evals/`），交用户自行解压覆盖安装副本；用户告知结果后按前面的验收项核对。链接状态以用户操作后的实际为准，如实记录。
   - B. 用 `skill-up` 命令安装：那是评测工作区的技能安装路径，不是用户技能目录的安装入口；本机目标目录是给 hook 与阶段 6 的 `/skill-upper` 用的，复制同步与安装器口径一致即可。
   - C. 只按 `diff` 结果逐文件复制变化项：新增目录（`scripts/`）与删除项要逐个记，漏一个就出现「源码改了、副本还是旧的」而不报错。

## the parts of the how they decided, as they decided them

### 接口

**判据 3（公开接口清单）**：本阶段不新增或改变任何模块的对外暴露面（`architecture-design.md` 的模块表不变）：`skill-up-check` 的对外暴露面仍是 PreToolUse hook 入口，开发期验证材料的对外暴露面仍是 `tests/run.sh` 与 `checks/verify.sh`。被改的接口与入口如下：

| 入口 | 签名 | 作用 |
|:---|:---|:---|
| `plugin/hooks/skill-up-check`（hook 入口，不变） | 无参数；stdin 收 Claude Code 的 PreToolUse JSON；环境读 `CLAUDE_CONFIG_DIR`、`HOME`、`PATH` | 模型调用 `skill-up` 前核对本机版本与安装的 `skill-upper/compat.env` 的 `skill_up_cli` |
| `checks/verify.d/65-skill-up-check.sh`（检查模块，不变） | 无参数；由 `checks/verify.sh` 按模块调用 | 验证 hook 的命令识别与版本核对行为 |
| `tests/prepare-local/test_prepare_local.py`、`test_tp5_prepare_script.py`、`test_tp6_end_to_end.py`（测试入口，迁到 `skills/skill-upper/evals/`） | 可选的位置参数：用例编号或函数名，空则全跑；退出码 0 全过、1 有用例失败 | 准备脚本的使用面、条件组合与端到端行为 |
| `tests/run.sh`（不变） | `bash tests/run.sh [技能名]` | 扫 `tests/*/test_*.py` 跑测试；`prepare-local` 目录迁走后不再有这一门 |

`skill-up-check` 内部被 65 直接调用的函数（source 副本后单测，不是对外接口）：`skill_up_args`、`skill_up_query_only`、`config_dir`、`json_unescape`、`skill_up_raw`、`parse_version`、`version_cmp`、`json_escape`、`emit_deny`、`emit_warn`、`declared_version`、各 `msg_*` 文案函数（其中新增 `msg_bad_declaration`）。其中 `declared_version` 的参数由「插件根」改为「技能目录」，返回 0 合法值、1 读不到（文件缺／无键／值空）、2 格式不对（见「处理逻辑与错误」）；`compat_env_list` 删除。

数据文件接口（不变）：`skill-upper/compat.env`，格式 `skill_up_cli=<数字>.<数字>.<数字>`，由 `skill-upper` 提供，hook 读；本阶段不改该文件内容（值仍是 `skill_up_cli=0.17.0`）。

**判据 4（输入输出契约）**：

| 入口 | 输入 | 输出与退出码 |
|:---|:---|:---|
| `skill-up-check` | stdin：PreToolUse JSON（`tool_input.command` 是命令字符串）。空输入、非 JSON、无 `command` 字段、命令里没有以 `skill-up` 为命令名的子命令、全部子命令都是纯查询（`--version`／`-v`／`--help`／`-h`、裸 `skill-up`）时静默放行。环境：`CLAUDE_CONFIG_DIR` 非空则用它，否则 `HOME` 非空用 `$HOME/.claude`，两者都空退字面 `~/.claude`；`skill_dir` 为 `<config_dir>/skills/skill-upper` 或字面 `~/.claude/skills/skill-upper`；`PATH` 里找 `skill-up`；读 `<skill_dir>/compat.env`。 | 退出码总是 0。stdout：放行且无警告时为空；deny 时是 `hookSpecificOutput`（`hookEventName` 为 `PreToolUse`、`permissionDecision` 为 `deny`、`permissionDecisionReason`）加 `systemMessage` 的 JSON，两句文本相同，问题之间换行；版本比声明新时不给 `permissionDecision`，给 `additionalContext` 与相同的 `systemMessage`。stderr 为空。 |
| `65-skill-up-check.sh` | 临时目录夹具：假插件副本（`hooks/skill-up-check`、`run-hook.cmd`）、假 `skill-up`（由环境变量控制输出与退出码）、假 `HOME`（其下 `.claude/skills/skill-upper/compat.env` 按用例写）、按用例设的 `CLAUDE_CONFIG_DIR`、空 PATH 目录 | 每用例断言退出码 0、stderr 空、stdout 是期望形状的 JSON 且含期望子串；失败打 `FAIL: <用例名>`；退出码 0 全过、1 有失败 |
| 迁移后的 prepare-local 测试 | 同原测试：可选过滤参数 | 同原测试：`[通过] TC-xx name`／`[失败]` 行、`全部通过（N 例）`；退出码 0／1 |

**判据 5（错误表达）**：hook 的出错一律走 deny 文案（给模型与给用户同一句），不往 stderr 写、不退出非 0。各类出错对应的文案与必须出现的内容：

| 情形 | deny 文案里的要求 |
|:---|:---|
| 技能目录缺 | 说出 `<skill_dir>/` 的路径、缺了 `skill-upper` 的后果与安装命令；安装命令仍从 `codeload.github.com/alibaba/skill-up` 取 `skills/skill-upper` 拷到 `<skill_dir>`，含 `mkdir -p "<skill_dir>/.."`；路径由 `%s` 填入，不用 `${t//<DIR>/$dir}`（`&` 会被当匹配文本） |
| 技能目录在、`compat.env` 缺／没有 `skill_up_cli=` 行／去掉引号后为空 | 「读不到声明」：文案带 `<skill_dir>/compat.env` 与 `skill_up_cli`，说读不到可用的声明、没法确认本机版本、这次没跑，并提示装好或更新 `skill-upper` 后再跑 |
| 技能目录在、`skill_up_cli` 有值但不是 `数字.数字.数字` | 「声明格式不对」：文案带 `<skill_dir>/compat.env`，说 `skill_up_cli` 的值必须是 `数字.数字.数字`（如 `0.17.0`），这次没跑；不把原始值写进文案 |
| 找不到 `skill-up` 命令，声明读到了 | 说出没找到命令、声明版本号与安装命令（`SKILL_UP_VERSION=<声明> curl ... install.sh \| bash`） |
| 找不到 `skill-up` 命令，声明没读到 | 不说空版本的安装命令；说没找到命令、读不到 `skill-upper` 声明的配套版本、给不带版本的安装命令并让人照 `skill-upper` 写的配套版本装 |
| `skill-up --version` 失败或输出里认不出版本号 | 说认不出版本号并附原始输出前 200 个字符；理由里不出现第 201 个字符起的内容 |
| 本机版本比声明旧 | 说出本机版本与声明版本，给出带 `SKILL_UP_VERSION=<声明>` 的升级命令 |
| 本机版本比声明新 | 不给 deny；警告说出两个版本、这次照跑、文档里涉及运行时行为的结论可能对不上 |
| stdin 不是 JSON、无 `command`、不是 `skill-up` 调用、纯查询 | 不输出、退出 0（不是错误） |

多条形如同时缺命令又缺声明时，问题按上面判断顺序累积，一次 deny 把每条各占一行列出。`65` 与迁移后的测试出错时用断言消息或 `FAIL:` 行说明用例名与期望，退出码 1；不抛未处理异常堆栈（测试框架捕获后打印最后几行再继续）。

**判据 6（并发安全）**：hook 只读 stdin、环境变量与一个声明文件，不写盘、不保存跨调用状态，可被多个调用方同时调用：是。65 的 worker 各组用独立临时子目录与失败数文件，互不共享。迁移后的 prepare-local 测试每条用例自建独立临时目录、跑完删除，测试之间不共享可变状态：是。没有要加锁或复制的共享可变状态。

**判据 7（接口宽度）**：公开接口与阶段 4 相同：hook 入口 1 个，检查与测试入口按名字计 5 个（`tests/run.sh`、`checks/verify.sh`、迁移后的 3 个测试脚本），不超过 20 个；没有 Python 公开库函数、公开类型与公开常量。hook 无参数；测试脚本最多 1 个可变长过滤参数；`tests/run.sh` 1 个可选技能名参数；`checks/verify.sh` 现有参数不变。公开签名里没有万能类型。

### 数据结构与状态

**判据 8（数据结构）**：本阶段没有新的跨进程或存盘结构，只沿用两种已有格式：

- `compat.env`：文本文件，一行 `skill_up_cli=值`（可带 `#` 注释与空行）；行尾 `\r` 去掉；值外层成对的单引号或双引号去掉；去掉引号后是空串视为读不到；值必须是 `数字.数字.数字`（`^[0-9]+\.[0-9]+\.[0-9]+$`，不带 `v` 前缀），否则按「声明格式不对」；同一个文件里有多行 `skill_up_cli=` 时沿用原 `declared_version` 的读法：遇到第一条就判定（合法返回 0，空或格式不对返回失败），不再看后面的行。位置是安装目录 `skills/skill-upper/compat.env` 这一处，不再扫描插件目录里多份。
- hook 的 stdin JSON 与 stdout JSON：沿用 Claude Code PreToolUse 的形状，字段不改。

**判据 9（状态与转换）**：无。hook 每次调用现读现算，不保存状态；测试脚本的状态只有每条用例自己的临时目录，跑完删除，不跨用例保留。没有需要状态机的迁移。

### 处理逻辑与错误

**判据 10（算法与判断顺序）**：

**A. `skill-up-check` 的读取与判断顺序（按 `main` 的实际顺序，保留原实现的记录顺序）：**

1. 读 stdin 全部内容；用 `json_get_string` 取 `command`，取不到静默退出；`json_unescape` 还原。
2. `skill_up_args` 切子命令并找第一个以 `skill-up` 为命令名的子命令；找不到静默退出。
3. `skill_up_query_only`：命令里每个 `skill-up` 子命令都是纯查询则放行；否则继续。
4. 算 `skill_dir`：`config_dir` 非空时 `$config_dir/skills/skill-upper`，否则字面 `~/.claude/skills/skill-upper`。
5. 判断技能目录：`[ -d "$skill_dir" ]` 为假时记一条「技能目录缺」，不读声明；为真时调 `declared_version "$skill_dir"`，记下返回码与值，此时不记问题。
6. 查命令：`command -v skill-up` 找不到时，按声明返回码是否为 0 选 `msg_missing_cmd <声明>` 或 `msg_missing_cmd_undeclared`；找得到时跑 `skill_up_raw` 取输出，`parse_version` 认版本，认不出记 `msg_bad_version`。
7. 技能目录在、但声明返回码不是 0 时记声明问题（和原实现在同一位置：在命令问题之后）：返回 1 记 `msg_no_declaration <skill_dir>`；返回 2 记 `msg_bad_declaration <skill_dir>`。技能目录缺时不记声明问题。
8. 有版本且声明返回码为 0 时 `version_cmp`：本机旧记 `msg_outdated`；本机新置 `newer=1`。
9. 问题非空：按记下的顺序每个问题一行，拼成一份理由，`emit_deny`；否则 `newer=1` 时 `emit_warn`；返回 0。

顺序与现状一致（目录缺 → 命令 → 声明问题 → 版本比较；问题不短路、一次全列）。本阶段只改步骤 4–5 的声明来源与格式校验，以及文案里把 `test-case-design` 换成 `skill-upper`、把插件内 `skills/test-case-design/compat.env` 换成 `<skill_dir>/compat.env`；删掉原实现里的「多于一份声明」检查（`decl_rc` 为 2 的分支与 `compat_env_list`），返回码 2 改用为「声明格式不对」。

`declared_version <技能目录>` 的顺序与返回码：(1) `<技能目录>/compat.env` 不是普通文件则返回 1；(2) 逐行读，去掉行尾 `\r`（末尾没有换行的最后一行照样算），跳过 `#` 开头与空行；(3) 遇到第一条 `skill_up_cli=` 行就判定：去掉值外层成对的单引号或双引号；去掉后为空返回 1；不匹配 `^[0-9]+\.[0-9]+\.[0-9]+$` 返回 2；匹配则打印值并返回 0；不再看后面的行；(4) 读完没有该键返回 1。循环终止于文件读完；本地小文件，不设次数上限；正则放变量里再比（bash 3.2 兼容），与 `parse_version` 同一写法。

`msg_missing_cmd_undeclared` 与 `msg_no_declaration` 的文案把 `test-case-design` 改成 `skill-upper`，不再提「插件可能没装完整」。`msg_no_declaration <skill_dir>` 用 `%s` 带出 `<skill_dir>/compat.env` 与 `skill_up_cli`，说读不到可用的声明、没法确认本机版本、这次没跑，提示装好或更新 `skill-upper` 后再跑。`msg_bad_declaration <skill_dir>` 带出 `<skill_dir>/compat.env`，说 `skill_up_cli` 的值必须是 `数字.数字.数字`（如 `0.17.0`），这次没跑，不把原始值写进文案。`msg_missing_cmd <声明>`、`msg_outdated`、`msg_newer` 的文案把 `test-case-design` 改成 `skill-upper`。`msg_missing_skill` 的安装命令与文案不变。顶部注释里「读安装的 skill-upper 目录里的 compat.env」与「不再算插件根」同步改；顶部算 `SCRIPT_DIR`/`PLUGIN_ROOT` 的两行删除（没有使用者）。

**B. `checks/verify.d/65-skill-up-check.sh` 的改动：**

- watch 声明改为：`plugin/hooks/skill-up-check plugin/hooks/hooks.json plugin/hooks/run-hook.cmd checks/verify.d/65-skill-up-check.sh checks/module-env.sh`（去掉已删的 `plugin/skills/test-case-design/compat.env`）。
- 夹具 `fixture <声明版本|缺> <技能目录: 在|缺>`：清理 `$fx/plugin`、`$fx/bin`、`$fx/empty`、`$fx/home`、`$fx/config`；建 `$fx/plugin/hooks`、`$fx/bin`、`$fx/empty`、`$fx/home/.claude/skills`，拷 `skill-up-check` 与 `run-hook.cmd`；技能目录「在」时建 `$fx/home/.claude/skills/skill-upper`，且声明参数不是「缺」时把 `skill_up_cli=<值>` 原样写进 `$fx/home/.claude/skills/skill-upper/compat.env`（参数可以是任何文本，用于格式不对的用例）；技能目录「缺」时不建目录也不写声明。
- 删掉仓库内声明文件的格式检查（原第 94–95 行，指向已删的 `plugin/skills/test-case-design/compat.env`）。
- 删掉「多份声明-拦住」用例（`a-skill` 那份夹具），删掉 source 副本后的 `unset PLUGIN_ROOT`（hook 不再定义 `PLUGIN_ROOT`）。
- 直接写声明文件的用例（带 CR 行尾、声明为空、声明只有引号）写到 `$fx/home/.claude/skills/skill-upper/compat.env`（先 `mkdir -p` 该目录）。
- 新增声明格式不对的用例：`fixture abc 在`、`fixture 0.16 在`、`fixture v0.16.0 在` 各跑一次（假命令报 0.16.0）→ deny 含 `<skill_dir>/compat.env` 与 `数字.数字.数字`；`fixture 0.16.0 在` 仍正常核对。
- 「旧且技能目录缺」改为断言 deny 含 `skill-upper` 与 `codeload.github.com/alibaba/skill-up`（目录缺时不读声明，不提 0.14.0）。
- 新增 `CLAUDE_CONFIG_DIR` 定位的用例：
  - 在 `$fx/config/skills/skill-upper/compat.env` 写 `skill_up_cli=0.16.0`（同时 HOME 下有另一份旧声明，用于证明取值走 `CLAUDE_CONFIG_DIR`），`run_check` 传 `CLAUDE_CONFIG_DIR=$fx/config`，假命令报 0.16.0 → 放行（空输出）；
  - 同一配置下假命令报 0.14.0 → deny 含 `0.14.0`、`0.16.0`；
  - `CLAUDE_CONFIG_DIR=$fx/config` 下不建 `skill-upper` 目录、HOME 下建了 → deny 含 `skill-upper` 的安装提示（不退回 HOME）。
- 保留：放行类、多子命令与开关位置、注释规则、裸调用、命令替换、版本相等/旧/新、缺命令（声明读到/没读到两种）、版本认不出/版本命令失败、原始输出截断、stderr 版本、ANSI 颜色码、路径含 `&`、配置目录都空退字面 `~/.claude/skills/skill-upper`、输出形状、`run-hook.cmd` 与 `cmd.exe` 分支一致。
- 文件头注释更新：夹具说明改成「假 HOME 下 `.claude/skills/skill-upper/compat.env` 放声明；`CLAUDE_CONFIG_DIR` 用例另有夹具」。

**C. `checks/verify.d/90-test-case-design.sh` 的改动：**

只改文件头注释第 8–12 行里过时的例子：不再写「test_example 把范本拆成七份喂 check_docs，test_check_landing 在临时目录上造整套产出跑真命令行」，改成现在的样子（test_example 用六份范本跑 check_docs；落地方案与编号对账的检查在编号技能和 `test_check_docs` 里）。watch 声明、测试循环、`evals/` 段、插件目录卫生检查、产出与批次配置配对检查都不动。

**D. `tests/prepare-local/` 迁到 `C:\Study\skill-up\skills\skill-upper\evals\`：**

四个文件同目录保留原名（`prepare_local_support.py`、`test_prepare_local.py`、`test_tp5_prepare_script.py`、`test_tp6_end_to_end.py`），入口保持 `python <文件>`；改动如下：

1. 路径常量：`SKILL_ROOT` 改为测试文件所在目录的上一级（`skills/skill-upper`）；`REPO` 改为 `SKILL_ROOT` 往上两级（skill-up 仓库根）；`EXPLANATION` 改为 `SKILL_ROOT / "references" / "skill-up-design.md"`。`usage_relpath()` 从该文件的 `bash scripts/prepare-local.sh <eval.yaml> [<eval.yaml> ...]` 行解析出 `scripts/prepare-local.sh`；保留正则。
2. 跨平台：skill-up 的 CI 在 Linux 上跑 `make test-plugin`，旧测试的 Windows 专属断言要按平台分开。
   - 绝对路径断言（`assert_absolute_skill_paths`）：Windows（`os.name == "nt"`）要求路径匹配 `^[A-Za-z]:/`；POSIX 要求以 `/` 开头；两种平台都要求规范化后的形式（无 `//` 重复、除根目录外无尾斜杠）。`expected_skill_paths` 用同一份 `norm_path` 生成期望值。
   - 反斜杠写法、MSYS 小写盘符形式与大写盘符补齐（TC-31、TC-43）只在 Windows 上断言；POSIX 上这几条改测 POSIX 适用的写法：尾斜杠被去掉、`/` 开头的绝对路径原样保留。
   - 回退 `HOME`、两者都不可用退出 1（TC-30、TC-44）与其余用例保持跨平台，不在平台分支里。
3. 使用面用例（TC-15）：保留「文件存在、可读、无参数退出 2、stdout 空、stderr 用法行以 `用法: bash ` 开头、首词等于从文档解析出的相对路径、参数写法是一份或多份」；删掉 `git ls-files -s` 与 `100644` 这条依赖仓库提交状态的断言（skill-up 仓库的工作区改动当前未提交；入库由 skill-up 自己的提交与 CI 管）。
4. 文档用例（TC-17）改成对新文档的断言：`references/skill-up-design.md` 里写出以技能根为基准的 `bash scripts/prepare-local.sh <eval.yaml> [<eval.yaml> ...]`（文档行含 `skill root`）、`<config name>.local.yaml` 生成在同目录（含 `same directory`）、本地配置不提交（含 `not committed`）、脚本相对路径 `scripts/prepare-local.sh` 出现。旧的中文断言（「技能根目录」「本技能内」「使用方提供」「同目录」「不入库」）删除。
5. 删掉三条 shared-skills 仓库自己的检查：`version_numbers_consistent`（TC-18）、`placeholder_config_validates`（TC-19，用 shared-skills 的 `evals/coding-workflow-rules/eval.yaml`）、`full_repo_verify_passes`（TC-20）；它们在本仓库已有对应检查（`70-version-consistency.sh`、`90-test-case-design.sh`、`checks/verify.sh`），不是 `prepare-local.sh` 的行为。
6. 端到端与调用目录用例（TC-21、TC-22、TC-23、TC-25、TC-26、TC-55、TC-56、TC-57）改为自建夹具，不再读 shared-skills 的 `evals/coding-workflow-rules/`、不再整仓复制：
   - 夹具：临时用户目录下 `skills/{alpha,beta,gamma,delta}/SKILL.md`，以及一份测试自己写的合法 `eval.yaml`（`schema_version: v1alpha1`、`environment`、`skills` 四条 `path: "@USERPROFILE@/skills/<name>"`、最小 `engine` 与 `cases`，以 `skill-up validate` 能通过为准；不依赖另一仓库的文件）。
   - TC-21／TC-25：在临时副本或临时目录里从技能根用文档里的相对路径调用，生成 `.local.local.yaml` 且 `validate` 通过、原文件未改；找不到 `skill-up` 命令时跳过 `validate` 并打印跳过原因（见第 7 条）。
   - TC-22：从技能根传一个按技能根解析不到普通文件的相对路径，脚本按「不是普通文件」退出 2；用测试自建的路径，不复制仓库。
   - TC-23：从仓库根照抄 `bash scripts/prepare-local.sh <配置>` 调用时找不到脚本（文档写的是从技能根运行），在仓库根 cwd 复现，不复制工作树。
   - TC-26／TC-57：在测试自建的临时 git 仓库里写 `.gitignore`（含 `*.local.yaml` 与 `*.local.yaml.tmp.*`），验证生成的本地配置被忽略、源文件未变；不依赖 skill-up 仓库的 `.gitignore`。
   - 原来的 `copy_worktree`、`disabled_modules`、`REPO` 的仓库文件读取随之删除（没有使用者）。
7. `skill_up()` 定位顺序：仓库内 `bin/skill-up`（skill-up 仓库 `Makefile build` 的产物）→ `PATH` 上的 `skill-up` → 用户目录 `~/.local/bin/skill-up(.exe)`；都没有时抛错；需要它的用例捕获这个错并打印「跳过：没找到 skill-up 命令」后返回成功（CI 的 `make test-plugin` 不构建 CLI；跳过不改写其它用例）。
8. 不依赖 shared-skills 仓库的任何文件；四个文件的 docstring 保留旧用例编号作为来源说明，但不再声称属于本仓库的测试目录。
9. `C:\Study\skill-up\Makefile` 的 `test-plugin` 在 `python3 skills/skill-upper/evals/test_regression_scripts.py` 之后加运行命令（用 `python3` 与现有行一致）：`python3 skills/skill-upper/evals/test_prepare_local.py`、`python3 skills/skill-upper/evals/test_tp5_prepare_script.py`、`python3 skills/skill-upper/evals/test_tp6_end_to_end.py`。三个文件不依赖交叉目录，单独运行与在 Makefile 里运行结果相同。

**E. 安装副本同步：**把 `C:\Study\skill-up\skills\skill-upper\` 下除 `evals/` 外的全部文件（`SKILL.md`、`README.md`、`README.zh.md`、`compat.env`、`numbering.json`、`assets/`、`references/`、`scripts/`）复制到 `~/.claude/skills/skill-upper/`，覆盖旧文件、创建新目录；若目标下存在 `evals/` 删除它。`~/.claude/skills/skill-upper` 是指向 `~/.agents/skills/skill-upper` 的符号链接（见 approaches 第 4 条）：沿链接写入实目录，链接保持不动，不删链接、不把 `.claude/skills/skill-upper` 改建成真实目录，也不动 `~/.agents/skills` 下的其它技能。验证三样：`diff -rq` 对比源码与 `~/.claude/skills/skill-upper`（两边排除 `evals/`）无输出、目标里没有源码没有的文件；`~/.claude/skills/skill-upper` 仍是链接、指向 `~/.agents/skills/skill-upper`；`~/.claude/skills/skill-upper/compat.env` 有一行匹配 `^skill_up_cli=[0-9]+\.[0-9]+\.[0-9]+$`（值为 `0.17.0`）。复制不改文件内容与换行，保留可执行位（`scripts/prepare-local.sh`）。

**判据 11（错误处理）**：

| 错误来源 | 类别 | 怎么发现 | 怎么处理 |
|:---|:---|:---|:---|
| stdin 为空、不是 JSON、没有 `command`、不是 `skill-up` 调用、纯查询 | 输入不合法（不是错） | `json_get_string` 或 `skill_up_args` 返回非 0、`skill_up_query_only` 为真 | 静默退出 0；不写盘 |
| 技能目录缺 | 依赖失败 | `[ -d "$skill_dir" ]` 为假 | 记问题，在 deny 文案里给安装命令；不读声明；本次调用被拦 |
| 声明缺／无键／值空 | 依赖失败 | `declared_version` 返回 1 | 记「读不到声明」；本次调用被拦 |
| 声明格式不对（值不是三段数字） | 依赖失败 | `declared_version` 返回 2 | 记「声明格式不对」；本次调用被拦 |
| `skill-up` 命令不在、`--version` 失败、版本认不出 | 依赖失败 | `command -v`、`skill_up_raw`、`parse_version` 的返回 | 记对应问题；本次调用被拦；原始输出截到 200 字符 |
| 版本比较 | 不变量 | `version_cmp` 返回 `-1`／`1` | 旧：记问题并拦；新：警告不拦 |
| 超时 | 不适用 | hook 不访问网络、只跑本机 `skill-up --version` | 不设超时（与原实现一致） |
| 内部不变量被破坏（如 `$fx` 为空时清理） | 内部 | 65 的 fixture 用 `${fx:?}` 防止空路径清理 | 当场失败，不删错目录 |
| 65 的 worker 没正常结束 | 内部 | 失败数文件缺失或不是数字 | 主 shell 记 `fail`，退出码 1 |
| 迁移测试的断言失败／找不到工具 | 测试 | 断言消息或工具定位函数抛错 | 打印 `[失败]` 与最后几行调用栈，继续跑下一条，退出码 1；`skill-up` 命令缺时按上面跳过规则处理 |
| 安装副本同步不一致 | 操作检查 | `diff -rq` 有输出 | 修正复制，重新对比直到无输出 |

出错后状态：hook 只读，不写盘、不改文件，退出即结束。测试的临时目录在 `finally`／清理函数里删除。65 的临时目录由 `checks/module-env.sh` 的退出处理清理。安装副本复制失败时重做复制即可，不涉及需要回滚的中间状态。

### 抽象

**判据 12（模块内部抽象）**：hook 内的函数各自的使用者与处置：

| 函数组 | 使用者 | 数量 | 处置 |
|:---|:---|:---|:---|
| `skill_up_args`、`skill_up_query_only`、`config_dir`、`json_unescape`、`skill_up_raw`、`parse_version`、`version_cmp`、`json_escape`、`emit_deny`、`emit_warn`、各 `msg_*` | `main`（或 `sub_args`／`collect_subs`），且 65 直接单测其中一部分 | 2（`main` 与 65） | 保留 |
| `declared_version` | `main` | 1 | 改动后参数是技能目录、只读 `<技能目录>/compat.env` 并校验值格式；一个文件的读法，比把读文件写进 `main` 后的分支直接、也更便于将来单测；保留 |
| `compat_env_list`、`PLUGIN_ROOT`、`SCRIPT_DIR` | 0 | 0 | 删除 |
| `decl_rc` 为 2 的多份声明分支（原用 `compat_env_list` 列文件名） | 0 | 0 | 删除；返回码 2 改用为「声明格式不对」 |
| `json_get_string`、`json_unescape`、`backslash_escapes`、`sub_args`、`collect_subs` | `skill_up_args`／`skill_up_query_only`／`main` 与 65 | 多处 | 保留，不改 |

迁移测试里的 `prepare_local_support.py` 是三个测试文件共用的夹具与断言模块，被 3 个使用者引用，保留；`usage_relpath` 被三处使用，保留；`copy_worktree`、`disabled_modules` 迁后不使用，删除；`skill_up` 被端到端用例使用，保留并加跳过规则。没有预留扩展点，没有无使用方的配置项。

**判据 14（只写意图，模式写代价）**：本文没有把模式名或设计手法名当要求；四处做法（approaches）给的是具体做法、代价与不采用的方案。

**判据 15（层级分界）**：本文不写完整业务流程、通信协议、数据库结构，不写函数体与测试代码，不补需求，不引用 `language-idioms` 的条目（没有适用条目，已在 constraints 写明）；要改的文案句子在「处理逻辑与错误」里给出要求和必须出现的内容，具体字符串落在「what's left to the builder」。

## what's left to the builder

- 先按 constraints 的「要回需求环节改的一处」把 `requirements.md` 退回 `needs-info`、更新「怎么算做完 · 测试与检查」里 `bash tests/run.sh prepare-local` 那一条，经用户核对后恢复 `ready`；核对前不写实施计划。
- 按 A 改 `plugin/hooks/skill-up-check` 与 `checks/verify.d/65-skill-up-check.sh`、`checks/verify.d/90-test-case-design.sh`；`bash checks/verify.d/65-skill-up-check.sh`、`bash checks/verify.d/90-test-case-design.sh` 通过。65 的夹具覆盖声明格式不对（`abc`、`0.16`、`v0.16.0`）。hook 里不写本机绝对路径（`grep` 核对）；hook 保持 bash 内建、静默退出、bash 3.2 兼容的写法。
- 运行 `bash checks/verify.sh .sh`（及其它受影响模块）与 `bash tests/run.sh`，确认 watch 路径校验与全量检查通过。
- 按 D 在 `C:\Study\skill-up\skills\skill-upper\evals\` 建四个测试文件并改 `C:\Study\skill-up\Makefile` 的 `test-plugin`，在 skill-up 仓库里用本机 Python 逐个跑通（Windows 分支），确认 POSIX 分支按平台条件走、不依赖 Windows 专属调用；删除本仓库 `tests/prepare-local/`（含 `__pycache__`）；本仓库 `bash tests/run.sh` 全量通过（`prepare-local` 不再是一门）。改 `C:\Study\skill-up` 的改动留在工作区，不提交、不推送。
- 按 E 把 `C:\Study\skill-up\skills\skill-upper\` 除 `evals/` 外的文件打成 zip（顶层 `skill-upper/`，排除 `__pycache__`）交用户自己解压覆盖安装副本；用户告知结果后用 `diff -rq -x evals` 确认除 `evals/` 外一致、目标没有源码没有的旧文件、副本不含 `evals/`，确认 `compat.env` 有 `skill_up_cli=0.17.0`，以及 `numbering.json`、`scripts/`（三个脚本）、`assets/`（两个模板文件）与新的 `references/` 文件都在副本里；`~/.claude/skills/skill-upper` 的链接状态如实记录。
- 确认 `GLOSSARY.md` 的 18 条不变；确认 `tests/test-case-design`、`tests/numbering-manager` 仍全部通过；不抬版本号（阶段 7）。
- 预提交钩子的检查链（`checks/verify.sh`）通过后提交 shared-skills 的改动，包括阶段 4 暂存的改动与本阶段改动（提交信息中文、不加署名行；具体拆成几笔提交在实施计划里定）。
