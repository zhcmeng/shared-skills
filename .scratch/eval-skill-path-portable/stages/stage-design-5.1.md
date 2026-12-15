# 阶段 5.1 设计：准备脚本迁入技能

> 依赖的全局设计：[architecture-design.md](../architecture-design.md)（`frozen`，本层不适用）、[high-level-design.md](../high-level-design.md)（`frozen`，本层不适用）。
> 需求：[requirements.md](../requirements.md)（`ready`，引用清单纠正已核对通过）。决策：[票 02](../issues/02-migrate-prepare-local-into-skill.md)。

## 意图与为什么

`evals/prepare-local.sh` 现在放在仓库的 `evals/` 下，是仓库开发工具，只有拿到本仓库的人能用；装了 shared-skills 插件的其他用户拿不到它，而技能内 `references/评测方案/skill-up/方案说明.md` 已经写了「跑测前由使用方提供的准备脚本生成同目录的本地配置」，没交代脚本从哪来。用户 2026-12-15 在票 02 定：把它迁入 `plugin/skills/test-case-design/references/评测方案/skill-up/prepare-local.sh`（与 `方案说明.md` 同目录），随插件分发；删除原 `evals/prepare-local.sh`；所有引用全量改到新路径；调用命令按技能根目录相对路径写；不新增自动检查。脚本行为不变，只改位置与用法提示。

## 目标与非目标

**目标**

- 准备脚本移到 `plugin/skills/test-case-design/references/评测方案/skill-up/prepare-local.sh`，内容与原脚本一致，只改 `usage()` 里的一行路径文案。
- 删除 `evals/prepare-local.sh`。
- 全量改引用：`plugin/skills/test-case-design/references/评测方案/skill-up/方案说明.md`、`evals/coding-workflow-rules/eval.yaml`、`evals/coding-workflow-rules/test-case-design/Implementation Specification.md`、`Test Case Specification.md`、`Test Model Specification.md`，以及 `.scratch/eval-skill-path-portable/stages/stage-design-3.md`、`stage-plan-3.md`。
- 既有检查随动：`tests/test-case-design/test_example.py` 的 `VENDOR_FILES` 加上 `prepare-local.sh`。
- 按仓库规则抬插件版本号最后一位（两处一致）。

**非目标**

- 不改脚本的行为逻辑、错误前缀 `prepare-local:`、退出码与输出格式（`usage` 的路径文案除外）。
- 不改 `skill-upper`（源码在另一仓库）。
- 不改 `tests/prepare-local/` 这个测试代码目录名；`Decision Basis.md`、`Test Procedure Specification.md` 里的 `prepare-local` 字样只属于该目录名，不是旧脚本路径，不改。`Test Procedure Specification.md` 的 TP-6 目标与启动栏原写「在仓库根执行准备脚本」，与 TC-55、TC-56 的技能根目录口径矛盾，本次按技能根目录口径一并改（评审修复补入）。
- 不在本设计或实施阶段修改 `requirements.md`；其中引用清单误列 `Decision Basis.md` 一事已回需求环节处理（删去该文件名，状态退回 `needs-info` 待用户核对）。
- 不新增自动检查、不改 `checks/`。
- 不在两处保留两份脚本。

**反目标**

- 脚本里仍留着 `evals/prepare-local.sh` 的用法提示，或遗漏某处旧路径引用，让照着文档执行的人去跑一个已被删除的文件。
- 改了 `方案说明.md` 其它节，或改了脚本的行为。
- 把 `tests/prepare-local/` 目录名当成旧脚本路径顺手改掉。

**设计范围（detailed-design 判据 1）**

- 本设计覆盖「准备脚本与引用路径」这组文件：脚本本体与 `usage` 文案、技能内方案说明、仓库内引用路径的文件、既有 `test_example.py` 的目录文件清单检查、版本号字段。
- `high-level-design.md` 本层不适用，没有场景名或步骤编号可对应；本设计直接承接 `requirements.md` 的范围与验收口径。

## 约束

**架构设计约束的承接（detailed-design 判据 2）**

架构设计本层不适用，没有模块级约束。仓库已有规则同样约束本次改动：

| 仓库规则 | 本设计的做法 |
|:---|:---|
| `plugin/` 整个目录都会随插件分发给每个使用者 | 只放运行用的脚本与说明文字，不放测试用例、评测配置、设计稿 |
| 每门技能自包含；改哪门读它自己的 `SKILL.md` | 脚本放 `test-case-design` 的 `references/评测方案/skill-up/`，与 `方案说明.md` 同处；不改 `SKILL.md` |
| 读写 `plugin/` 的检查会把技能根下的 `evals`、`tests`、`cases`、`fixtures`、`test-case-design`、`eval.yaml` 判为混入的测试材料 | 新脚本在 `references/` 下，不在禁放名单内 |
| 改动 `plugin/` 两处版本号一起抬高，两处一致；修改原有内容抬最后一位 | 两处各抬最后一位 |
| 新增文件名用英文 | `prepare-local.sh` 沿用原名 |

本设计不改架构设计里的任何一条。

**非功能约束（detailed-design 判据 13）**

`nonfunctional-requirements.md` 的结论是本需求不涉及非功能约束，不适用。

**其它约束**

- 脚本保持 `100644` 提交，不依赖可执行位，统一用 `bash` 调用（票 02）。
- 调用命令统一按技能根目录相对路径写：`bash references/评测方案/skill-up/prepare-local.sh <eval.yaml> [<eval.yaml> ...]`。技能内（脚本 `usage`、`方案说明.md`）与仓库内文档（`eval.yaml` 注释、`test-case-design` 文档、`stage-design-3.md`、`stage-plan-3.md`）都用这一种写法；仓库内文档在出现调用命令处补一句「在 test-case-design 技能根目录执行」，命令里的输入路径按相对技能根目录写或写绝对路径。
- 本次不改脚本逻辑，不使用 `language-idioms` 的条目。

## 方案

**做法 A（采用）：整文件搬到新路径，改 `usage` 的路径文案；其余引用按路径字符串全量替换。** 位置与删除由票 02 定下，脚本逻辑不动，风险只在引用遗漏与既有检查。

**做法 B（不采用）：新位置放包装脚本转调旧路径。** 旧文件要删，且使用者机器上没有 `evals/`，包装脚本指向不存在的文件；两处保留两份还会漂移。

**调用写法统一写技能根相对路径**（见「其它约束」）：技能内与仓库内文档都写 `bash references/评测方案/skill-up/prepare-local.sh ...`，指向同一文件；仓库内文档在命令处注明在 test-case-design 技能根目录执行，调用者不必背两套路径。

## 已定的做法

### 脚本

- 把 `evals/prepare-local.sh` 全文移到 `plugin/skills/test-case-design/references/评测方案/skill-up/prepare-local.sh`，`100644` 提交，不加可执行位。
- 只改第 7 行 `usage()` 的文案：
  - 原：`  echo "用法: bash evals/prepare-local.sh <eval.yaml> [<eval.yaml> ...]" >&2`
  - 新：`  echo "用法: bash references/评测方案/skill-up/prepare-local.sh <eval.yaml> [<eval.yaml> ...]" >&2`
- 其余各行（错误前缀 `prepare-local:`、退出码、注释、函数）不动。

### `方案说明.md`

只改第 16 行表格第 6 条事实的「对设计的后果」列里一处：

- 原句（在该行第 6 列内）：
  `skills[].path` 用用户目录占位符 `@USERPROFILE@`，跑测前由使用方提供的准备脚本生成同目录的 `<配置名>.local.yaml`（如 `eval.local.yaml`），用生成的配置跑测，本地配置不入库；
- 改为：
  `skills[].path` 用用户目录占位符 `@USERPROFILE@`，跑测前由本技能内的准备脚本生成同目录的 `<配置名>.local.yaml`（如 `eval.local.yaml`），用生成的配置跑测，本地配置不入库；准备脚本在 `references/评测方案/skill-up/prepare-local.sh`，在技能根目录执行 `bash references/评测方案/skill-up/prepare-local.sh <eval.yaml> [<eval.yaml> ...]`；
- 同一行第 6 列后段的「跑测前用准备脚本生成 `eval.local.yaml`」、第 21、22 行核对句不改（未含路径，仍成立）。

### 仓库内引用（全量替换为技能根相对新路径）

把下列文件里作为脚本路径出现的 `evals/prepare-local.sh` 全文替换为 `references/评测方案/skill-up/prepare-local.sh`（相对 test-case-design 技能根目录，绝对位置 `plugin/skills/test-case-design/references/评测方案/skill-up/prepare-local.sh`）：命令示例、反引号路径、正文提到脚本处一并换。含调用命令的文件在命令处补一句「在 test-case-design 技能根目录执行」，命令里的输入路径按相对技能根目录写（技能根到仓库根是 `../../..`）或写绝对路径。各文件改法：

| 文件 | 旧路径出现处 | 改法 |
|:---|:---|:---|
| `evals/coding-workflow-rules/eval.yaml` | 第 15 行注释：`bash evals/prepare-local.sh <本文件>` | 路径换成新的；注释改为「在 test-case-design 技能根目录执行 `bash references/评测方案/skill-up/prepare-local.sh <本文件>`，……」，`<本文件>` 仍是给执行者填的占位 |
| `evals/coding-workflow-rules/test-case-design/Implementation Specification.md` | 第 42、59、123、139 行，共 4 处 | 42、59、123 行换路径，并在该处括注「在 test-case-design 技能根目录执行」。139 行命令块第一条改为 `bash references/评测方案/skill-up/prepare-local.sh ../../../evals/coding-workflow-rules/eval.yaml` 并注明在 test-case-design 技能根目录执行；第二条 `skill-up run` 注明在仓库根执行（路径仍是 `$PWD/evals/...`）；其后「在仓库根执行，路径不用手改」改为分别说明两条的执行目录 |
| `evals/coding-workflow-rules/test-case-design/Test Case Specification.md` | TC-37 至 TC-57 输入栏 20 行的 `bash evals/prepare-local.sh`；第 78 行说明段；第 135、136 行（TC-55、TC-56）的「仓库根执行」；第 67 行 TCOV-60 的「仓库根执行准备脚本」 | 20 行换路径；第 78 行说明段补一句「输入栏里的准备脚本命令在 test-case-design 技能根目录执行，数据项路径写绝对路径或相对技能根目录的路径」。TC-55 描述与环境项「在仓库根执行」改为「在 test-case-design 技能根目录执行」；TC-56「在新检出位置的根执行第一步」改为「在新检出位置的 test-case-design 技能根目录执行第一步」；第 67 行 TCOV-60 改为「test-case-design 技能根目录执行准备脚本」。TC-57 第二、三行的 `git status` 不需要换目录，不改 |
| `evals/coding-workflow-rules/test-case-design/Test Model Specification.md` | 第 299 行源码路径；第 269、271 行 TM-7 主场景与备选场景 1 的「在仓库根执行准备脚本」 | 第 299 行换路径（不是命令，不补执行位置说明）；269、271 行改为「在 test-case-design 技能根目录执行准备脚本」「在新检出位置的 test-case-design 技能根目录执行准备脚本」 |
| `evals/coding-workflow-rules/test-case-design/Test Procedure Specification.md` | 第 78 行 TP-6 目标、第 82 行启动栏 | 目标改为「准备脚本在 test-case-design 技能根目录、评测工具在仓库根各跑一次完整链路，本机仓库与新检出位置各一遍」；启动栏 TC-55 改为技能根目录执行、TC-56 改为在新检出位置的 test-case-design 技能根目录执行；其余内容与 `prepare-local` 目录名不改 |
| `.scratch/eval-skill-path-portable/stages/stage-design-3.md` | 7 处（含第 81 行接口表的调用方式、第 234、261 行命令） | 路径全换；在首次出现准备脚本命令处补一句「文中准备脚本命令在 test-case-design 技能根目录执行」；命令里相对仓库根的输入路径（如 `evals/coding-workflow-rules/eval.yaml`）改为相对技能根 `../../../evals/...` |
| `.scratch/eval-skill-path-portable/stages/stage-plan-3.md` | 24 处 | 路径全换；在文首说明处补一句「文中准备脚本命令在 test-case-design 技能根目录执行」；命令里相对仓库根的输入路径（`evals/...`、`.tmp/...`）加 `../../../` 前缀改为相对技能根；新检出位置的命令（第 323 行）按新检出位置内的 `plugin/skills/test-case-design` 技能根执行；命令块里 `cp`、`mkdir`、`grep`、`ls`、`rm`、`git` 等非准备脚本命令及其路径不改 |

不改的文件与字样：

- `Decision Basis.md` 以及上述文档里的 `tests/prepare-local/`：是测试代码目录名，不是脚本路径，不改。`requirements.md` 的引用清单已回需求环节删去误列的 `Decision Basis.md`。`Test Procedure Specification.md` 里的 `prepare-local` 目录名字样不改，TP-6 目标与启动栏按上表改为技能根目录口径。
- `evals/coding-workflow-rules/eval.local.yaml`：生成物、被 `.gitignore` 忽略；不手改，用新位置的脚本从已改注释的 `eval.yaml` 重新生成。
- 迁移记录本身：`.scratch/eval-skill-path-portable/` 的 `requirements.md`、`plan.md`、`map.md`、`issues/02-migrate-prepare-local-into-skill.md`、本设计文档与阶段 5.1 实施计划。这些记的是迁移动作，保留旧路径字样；验收 grep 时排除这几份。

### 既有检查随动：`tests/test-case-design/test_example.py`

- `VENDOR_FILES = ("方案说明.md",)` 改为 `VENDOR_FILES = ("方案说明.md", "prepare-local.sh")`（`VENDOR_DIR` 仍是 `references/评测方案/skill-up`；索引 0 仍取 `方案说明.md` 读 `runtime-behavior.md` 标记，不受影响）。
- 同步改该测试的注释与测试名：把「只剩本技能自己写的一份」改为涵盖方案说明与准备脚本（如「skill-up 目录只剩方案说明与准备脚本，事实指到 `/skill-upper`」）；失败文案「期望只有 %s」保持自动列出两项。
- 不新增其它测试或检查。

### 删除与版本号

- 删除 `evals/prepare-local.sh`。
- 版本号：实施时读 `plugin/.claude-plugin/plugin.json` 与 `.claude-plugin/marketplace.json` 的当前 `version`，各抬最后一位，两处一致；本设计时两处均为 `1.45.5`，对应 `1.45.6`。若实施前其他批次改过版本，以实施时的当前值为准再抬一位。

### 接口（detailed-design 判据 3–7）

- 判据 3 公开接口清单：对外只有一个接口，是命令行入口（脚本路径 `plugin/skills/test-case-design/references/评测方案/skill-up/prepare-local.sh`；在技能根目录的调用方式 `bash references/评测方案/skill-up/prepare-local.sh <配置文件路径> [<配置文件路径> ...]`）。

  | 接口 | 调用方式 | 参数 | 返回值 |
  |:---|:---|:---|:---|
  | 准备脚本命令行入口 | `bash references/评测方案/skill-up/prepare-local.sh <配置文件路径> [<配置文件路径> ...]` | 位置参数 `<配置文件路径>`：字符串，必填，1 个或多个；可写相对调用目录的路径或绝对路径 | 进程退出码（0、1、2，中断时 130）；每个输入同目录的 `<配置名>.local.yaml`；stdout 与 stderr 文本 |

  不提供函数、类型、常量等可被其他脚本调用的接口。`architecture-design.md` 本层不适用，无模块对外暴露面需要对齐。

- 判据 4 输入输出契约：沿用原脚本（本次只改 `usage` 文案，契约不变）。

  输入：

  | 输入 | 类型与格式 | 必填 | 取值与缺省 |
  |:---|:---|:---|:---|
  | 位置参数 `<配置文件路径>` | 字符串路径 | 必填，1 个或多个 | 必须存在、是普通文件、可读；不限后缀（`.yaml`、`.yml` 与无后缀文件都接受）；内容按 UTF-8 文本处理 |
  | `USERPROFILE` | 字符串 | 可选 | 非空且指向存在的目录时优先使用 |
  | `HOME` | 字符串 | 可选 | `USERPROFILE` 不可用时使用；两者都不可用则报错 |

  输出：

  - 每个输入文件同目录的 `<配置名>.local.yaml`：输入文件名去掉末尾的 `.yaml` 或 `.yml`（其他后缀或无后缀时保留原名），再接 `.local.yaml`；内容是输入的逐字节副本，只把字面 `@USERPROFILE@` 全部替换为规范化后的用户目录，其余内容、换行符与编码不变。
  - 用户目录规范化：反斜杠换成正斜杠；MSYS 盘符形式 `/c/...` 换成 `C:/...`；去掉末尾斜杠；结果必须是绝对路径。
  - stdout：每成功生成一份打印一行 `已生成 <路径>`；输入不含占位符时先打印一行提示，仍生成内容相同的副本。stderr：只放错误信息，格式 `prepare-local: <说明>`（无参数时是用法提示）。
  - 退出码见判据 5。
- 判据 5 错误表达：错误写 stderr；退出码与情况沿用原脚本：

  | 退出码 | 情况 |
  |:---|:---|
  | `2` | 没有位置参数（stderr 打用法提示）；参数指向的路径不是普通文件、不可读，或无法进入输入目录；输入本身是另一份输入的目标路径；两个输入指向同一目标路径；目标路径与输入文件相同 |
  | `1` | `USERPROFILE` 与 `HOME` 都取不到可用目录；用户目录或替换后的 `path:` 不是绝对路径；含占位符的 `path:` 替换后不是目录或缺少 `SKILL.md`（一次列全缺失项）；目标路径是目录；无法创建临时文件；写文件失败；替换后仍残留 `@USERPROFILE@`；改名失败（报告已更新与未更新） |
  | `0` | 全部输入处理成功 |
  | `130` | 收到 INT 或 TERM 中断 |

- 判据 6 并发安全：否。同一份配置文件被两个进程同时处理会争同一目标文件与临时文件，脚本不加锁；由调用方串行调用（跑测前执行一次）。
- 判据 7 接口宽度：没有新增公开符号，公开入口 1 个（脚本命令行入口）。公开接口是可变长度的位置参数（1 个或多个文件路径，另可经环境变量传用户目录），参数个数不随功能增长；命令行脚本接受任意多个文件路径是通用调用形制，不收成一个参数对象；没有万能类型。

### 数据结构与状态（detailed-design 判据 8–9）

- 判据 8 数据结构：不适用。本次不改脚本处理的数据结构；输入与输出沿用原脚本的文本替换与文件写入。
- 判据 9 状态与转换：无。脚本不持有状态，本次不新增状态。

### 处理逻辑与错误（detailed-design 判据 10–11）

- 判据 10 算法与判断顺序：不适用。沿用原脚本的判断顺序，本次只改一行输出文案。
- 判据 11 错误处理：不适用。沿用原脚本按来源分出的错误处理，本次不变。

### 抽象（detailed-design 判据 12）

- 判据 12 模块内部抽象：不适用。没有声明接口、回调、类型参数或配置项。

### 全文要求（detailed-design 判据 14、15）

- 判据 14：本文没有模式名或设计手法名。
- 判据 15：不抄高层设计（本层不适用）；不改模块边界、依赖方向、技术选型；不写语言规则；不补需求；不写函数体与测试代码。

## 留给实施者的

- 按「已定的做法」执行：移动脚本并改 `usage` 一行；删除旧文件；改 `方案说明.md` 第 16 行；按表改 6 个文件的旧路径与命令处的执行位置说明；改 `test_example.py` 的 `VENDOR_FILES` 与注释/测试名；抬两处版本号；用新位置脚本重新生成 `evals/coding-workflow-rules/eval.local.yaml`（确认仍被 `.gitignore` 忽略）。
- 验证（票 02 验收口径，不新增自动检查）：
  - `bash -n` 新脚本。
  - 在 `.tmp/` 临时目录验证原行为：占位符替换并生成同目录本地配置、CRLF 保持、缺技能路径报错且不写目标、非法参数退出 2、无参数退出 2。临时目录用完删掉。
  - 全仓 grep `evals/prepare-local.sh`：只剩迁移记录那几份文件；`tests/prepare-local/` 目录名未被误改。
  - `skill-up validate` 校验受影响配置（`evals/coding-workflow-rules/eval.yaml` 与重新生成的 `eval.local.yaml`）。
  - 全量 `bash checks/verify.sh` 通过；确认 `plugin.json` 与 `marketplace.json` 版本号一致。
- 执行步骤与验证命令由 `superpowers:writing-plans` 写进 `stages/stage-plan-5.1.md`。
