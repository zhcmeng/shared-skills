# 阶段 3 设计：评测技能路径可移植

## 依据

- [requirements.md](../requirements.md)：Status `ready`。
- [nonfunctional-requirements.md](../nonfunctional-requirements.md)：Status `ready`，本需求不涉及非功能约束。
- [architecture-design.md](../architecture-design.md)：Status `frozen`，本层不适用。
- [high-level-design.md](../high-level-design.md)：Status `frozen`，本层不适用。
- 方案选择与验收方式已在设计对话中定下：准备脚本用 bash；验收新增独立测评阶段（`plan.md` 阶段 4）。
- `plugin/skills/test-case-design/references/评测方案/skill-up/方案说明.md` 的修改已纳入本次范围（用户核对 `requirements.md` 后确认）：不把「随材料带副本」当默认做法，改为占位符 + 本机插件缓存。

## 意图

把 `evals/coding-workflow-rules/eval.yaml` 里四条第三方技能路径从本机用户目录中解耦。做法由需求定下：配置写占位符 `@USERPROFILE@`，准备脚本按当前用户目录替换后生成同目录的 `eval.local.yaml`；`eval.yaml` 不改写，跑完无需恢复；`eval.local.yaml` 不入库。

改动由四部分组成：

1. 新增 `references/评测方案/skill-up/prepare-local.sh`（当时是仓库开发工具，阶段 5.1 已迁入技能目录随插件分发）。
2. 改 `evals/coding-workflow-rules/eval.yaml` 的路径写法和注释。
3. 改两份实施方案文档的跑法与命令示例。
4. 改 test-case-design 技能里 skill-up 方案说明的规则：第三方技能从本机插件缓存取，不再推荐随材料带副本。

## 目标与非目标

目标：

- `eval.yaml` 四条第三方技能路径不含具体用户名。
- 任意用户、任意检出位置执行准备脚本后生成可用的 `eval.local.yaml`，四条路径指向当前用户下的插件缓存。
- 技能路径缺失时脚本报错退出，不生成可用的本地配置。
- 方案说明与批次做法一致：第三方技能用占位符从本机取，不复制副本。

非目标（需求范围外）：

- 不改 skill-up 的程序或配置解析规则。
- 不改评测的用例、判据、夹具与测试设计文档的内容。
- 不把第三方技能复制进仓库。
- 不改变夹具的规则拼合文本与同步方式。

反目标（技术上能跑也算失败的情形）：

- `eval.local.yaml` 出现在 `git status` 里。
- `eval.yaml` 在跑测后被改写，或恢复要靠第二次命令。
- 技能路径不存在时脚本仍生成 `eval.local.yaml`，把错误推迟到跑测阶段。

## 方案选择

准备脚本有两种做法，用户选定 A。

| 方案 | 做法 | 取舍 |
|:---|:---|:---|
| A（选用） | bash 脚本 `references/评测方案/skill-up/prepare-local.sh` | Git Bash、Linux、macOS 都自带 bash 与 sed，零额外依赖；与仓库 `checks/` 脚本同一套工具。按行处理固定格式的 `eval.yaml`，不引 YAML 解析器。 |
| B | Python 脚本 `evals/prepare_local.py` | 文本与路径处理更稳，可复用 `tests/` 的 Python 测试；目标机器要多装 Python 3，缺 Python 时脚本跑不了。 |

选 A 的理由：脚本的输入是仓库内固定格式的 `eval.yaml`，按行识别 `path:` 已够用；「拿到仓库的任意副本、任意机器直接跑」这个目标下，少一个运行时依赖比多一层解析能力更重要。

## 详细设计判据逐条回答

### 1. 设计范围

本设计覆盖四个对象：

- 准备脚本 `references/评测方案/skill-up/prepare-local.sh`：在跑测前把 `eval.yaml` 里的用户目录占位符替换成当前用户路径，产出同目录的本地配置。
- `evals/coding-workflow-rules/eval.yaml`：四条第三方技能路径的写法与相关注释。
- 两份实施方案文档：`evals/coding-workflow-rules/test-case-design/Implementation Specification.md` 与 `evals/plain-language/test-case-design/Implementation Specification.md` 的跑测命令与说明。
- `plugin/skills/test-case-design/references/评测方案/skill-up/方案说明.md`：第三方技能路径的取法与核对句。

对应高层设计：`high-level-design.md` 已冻结为「本层不适用」，没有场景名或步骤编号可引用；本设计直接承接 `requirements.md` 的范围与验收口径，输入与输出就是上表四个对象涉及的文件。

### 2. 上层约束的承接

- 架构层：`architecture-design.md` 冻结为不适用，没有模块边界、依赖方向、技术选型与部署形态约束需要承接。阶段 3 新增的 `references/评测方案/skill-up/prepare-local.sh` 当时在 `evals/` 下，属于仓库开发工具，不进 `plugin/`，不改变插件形态；阶段 5.1 已将它迁入 `plugin/skills/test-case-design/references/评测方案/skill-up/`，随插件分发。
- 高层层：`high-level-design.md` 冻结为不适用，没有跨组件数据流、通信协议、持久化与事务边界约束需要承接。
- 本设计不修改任何全局设计内容，无需回上层。

### 3. 公开接口清单

脚本对外只有一个接口，是命令行入口。调用命令在 test-case-design 技能根目录执行。

| 接口 | 调用方式 | 参数 | 返回值 |
|:---|:---|:---|:---|
| `references/评测方案/skill-up/prepare-local.sh` | `bash references/评测方案/skill-up/prepare-local.sh <eval-yaml> [<eval-yaml> ...]` | `<eval-yaml>`：字符串，必填，1 个或多个；指向要处理的 `eval.yaml`，可写相对调用目录的路径或绝对路径 | 进程退出码；生成每个输入同目录的 `<配置名>.local.yaml`；stdout 与 stderr 文本 |

- 输出文件名：输入文件名去掉末尾的 `.yaml` 或 `.yml`，再接 `.local.yaml`。`eval.yaml` 生成 `eval.local.yaml`，`eval-no-skill.yaml` 生成 `eval-no-skill.local.yaml`。同一次调用里若两个输入算出同一个目标路径，视为参数错误；不同目录的输入不算重名。

- 环境变量：读取 `USERPROFILE`（优先）与 `HOME`。
- 不提供函数、类型、常量等可被其他脚本调用的接口；脚本不加载到其他进程里。
- 架构设计不适用，没有模块对外暴露面需要对齐。

### 4. 输入输出契约

输入：

| 输入 | 类型与格式 | 必填 | 取值与缺省 |
|:---|:---|:---|:---|
| 位置参数 `<eval-yaml>` | 字符串路径 | 必填，1 个或多个 | 必须存在、是普通文件、可读；内容按 UTF-8 文本处理 |
| `USERPROFILE` | 字符串 | 可选 | 非空且指向存在的目录时优先使用 |
| `HOME` | 字符串 | 可选 | `USERPROFILE` 不可用时使用；两者都不可用则报错 |

输出：

- 每个输入文件同目录的 `<配置名>.local.yaml`（命名规则见判据 3）：输入文件的逐字节副本，只把字面 `@USERPROFILE@` 全部替换为规范化后的用户目录。文件里其他内容、换行符与编码不变。
- 用户目录规范化规则：反斜杠换成正斜杠；MSYS 盘符形式 `/c/...` 换成 `C:/...`；去掉末尾斜杠。规范化结果必须是绝对路径。
- 支持两种 `path:` 写法：双引号包裹的值，以及不带引号的值（取到行尾，行尾 ` #` 之后按注释忽略）。处理所有含占位符的 `path:` 行，不按所属段筛选：`path:` 本身就是技能路径字段，`skills` 与 `judge.skills` 下的都要处理。
- 只认 `@USERPROFILE@` 一个占位符；其他形如 `@...@` 的文本原样保留。
- stdout：每成功生成一份打印一行 `已生成 <路径>`；输入文件不含占位符时，先打印一行提示，仍生成内容相同的副本。
- stderr：只放错误信息，格式 `prepare-local: <说明>`。
- 退出码：`0` 成功；`1` 处理失败；`2` 用法或参数错误。

### 5. 错误表达

退出码与对应情况：

| 退出码 | 情况 |
|:---|:---|
| `2` | 没有位置参数；某个参数指向的路径不存在、不是普通文件或不可读；同一次调用里两个输入算出同一个目标路径 |
| `1` | `USERPROFILE` 与 `HOME` 都取不到可用目录；某个含占位符的 `path:` 替换后不是目录或其中没有 `SKILL.md`；规范化的用户目录不是绝对路径；写临时文件或改名失败；替换后仍残留 `@USERPROFILE@` |
| `0` | 全部输入处理成功 |

- 路径缺失时一次列全所有缺失项，不只报第一个。
- 每种情况都在 stderr 说明是哪份输入文件、哪个路径、什么原因；stdout 不放错误。

### 6. 并发安全

- 否。同一份 `eval.yaml` 被两个进程同时处理时，会争用同一个目标文件与临时文件，脚本不加锁。
- 调用方串行：跑测前执行一次；跑测期间不重复执行。不同目录的 `eval.yaml` 目标文件不同，但本设计不承诺并发安全。

### 7. 接口宽度

- 公开符号 1 个（脚本入口本身）。
- 公开接口的参数是 1 个可变长度的位置参数，参数个数不随功能增长。
- 公开签名没有万能类型。

合格，不需要拆分。

### 8. 数据结构

- 没有出现在公开接口签名里的结构，也没有承载模块状态的结构。
- `eval.local.yaml` 是文本文件，沿用 `eval.yaml` 的 YAML 结构，不新增字段。序列化规则：保持输入文件字节，只做字面替换；不解析 YAML 语义，不做字段名风格转换，不处理未知字段与版本兼容（这些由 skill-up 的配置加载负责）。
- 临时文件：与目标同目录，名称为 `<目标名>.tmp.<进程号>`；成功时改名为目标，失败时删除。它不跨进程、不跨会话。
- 脚本内部中间数据只是 bash 变量：用户目录字符串、文件内容、待校验路径列表。不落盘，不出现在接口里。

### 9. 状态与转换

脚本没有需要记住的内存状态，文件状态由文件系统持有，不跨进程保留。

目标文件（`<配置名>.local.yaml`）的状态：

| 当前状态 | 事件 | 迁移后状态 |
|:---|:---|:---|
| 目标文件不存在 | 单份或多份处理全部成功 | 文件被创建 |
| 目标文件已存在 | 单份或多份处理全部成功 | 文件被覆盖为本次结果 |
| 任一状态 | 校验阶段失败（参数、用户目录、技能路径） | 所有目标保持原样：不创建、不覆盖、不删除 |
| 任一状态 | 临时文件写入阶段失败 | 所有目标保持原样；临时文件被删除 |
| 任一状态 | 改名阶段失败 | 已改名的目标为新内容；未改名的目标保持原样；其余临时文件被删除 |

- `eval.yaml` 在任何情况下都不写。
- 不删除未改名的旧本地配置：处理失败时，未改名的目标保持旧内容，stderr 的报错说明本次没有更新它；已改名的目标以 stderr 的报告为准。
- 状态是否落盘、落盘后怎么恢复属于高层设计；本层不涉及。

### 10. 算法与判断顺序

按以下顺序执行：

1. 解析位置参数。个数为 0 时打印用法到 stderr，退出 `2`。
2. 逐个检查参数：存在、是普通文件、可读；按判据 3 的规则算出每个输出的目标路径，出现同一目标路径即报错退出 `2`。这一步不写任何文件。
3. 解析用户目录：`USERPROFILE` 非空且是存在的目录则取它，否则取 `HOME`；两者都不可用则退出 `1`。按判据 4 的规则规范化。
4. 逐份读入输入文件。对每一行，若匹配 `^[[:space:]]*(-[[:space:]]+)?path:` 且值含 `@USERPROFILE@`，提取值并替换占位符，得到待校验的绝对路径。不按所属段筛选：`path:` 本身就是技能路径字段，`skills` 与 `judge.skills` 下的都要处理。
5. 对待校验路径逐个检查：是目录，且其中 `SKILL.md` 是普通文件。收集全部缺失项，有缺失则一次列全并退出 `1`。这一步不写任何文件。
6. 生成每份输出的内容：全文替换 `@USERPROFILE@`。
7. 逐份写临时文件。所有临时文件写成功后，逐份改名覆盖目标。写临时文件失败：删除所有临时文件，退出 `1`，目标全部保持原样。改名阶段失败：删除剩余临时文件，报告哪几份已更新、哪几份没有，退出 `1`；已改名的前几份保留，它们的内容是正确的。
8. 每成功一份打印一行 `已生成 <路径>`，退出 `0`。

循环终止：参数列表与文件行数都是有限的，逐项遍历一次；没有重试与递归。

### 11. 错误处理

按来源分类：

| 来源 | 怎么发现 | 怎么处理 | 状态停在哪 |
|:---|:---|:---|:---|
| 输入不合法：参数缺失、文件不存在或不可读、目标路径重复 | 步骤 1、2 的显式检查 | 报错，退出 `2` | 不写任何文件 |
| 依赖失败：用户目录取不到，或规范化后不是绝对路径 | 步骤 3 | 报错，退出 `1` | 不写任何文件 |
| 依赖失败：技能路径缺失或没有 `SKILL.md` | 步骤 5 | 一次列全缺失项，报错，退出 `1` | 不写任何文件 |
| 依赖失败：临时文件写入失败 | 写入返回码 | 删除临时文件，报错，退出 `1` | 所有目标保持原样 |
| 依赖失败：改名失败 | 改名返回码 | 删除剩余临时文件，报告已更新与未更新的目标，退出 `1` | 已改名的目标为新内容；其余保持原样 |
| 内部不变量破坏：替换后仍含占位符 | 步骤 6 后检查 | 报错，退出 `1` | 不写任何文件 |
| 超时 | 不涉及 | — | — |

- 非功能约束文档没有适用条目，重试次数、退避间隔与超时数字不设定，也不做重试。
- 半成品清理：临时文件在退出前删除；目标文件只在成功的改名后出现或更新。出错后的状态与判据 9 一致。

### 12. 模块内部抽象

- 无跨模块抽象：没有接口、回调、类型参数、预留扩展点或配置项。
- 脚本内部允许局部函数（例如报错与用法说明），但只在脚本内使用。实现约束：一个局部函数有 2 个及以上调用点才保留，只有 1 个调用点的直接内联。

### 13. 非功能约束的详细层应对

`nonfunctional-requirements.md` 写明本需求不涉及非功能约束，没有适用条目。本层没有要满足的数字，也没有留给其他层的条目。

### 14. 只写意图，模式写代价

- 设计里不使用模式名。
- 「先写临时文件再改名」按做法写明：目的是让失败时目标不出现半成品；代价是需要目标目录可写，失败时可能短暂留下临时文件（退出前删除）；替代做法是直接写目标，代价是失败时目标可能被截断，因此不采用。

### 15. 层级分界

- 不写函数体与测试代码；只写判断顺序、输入输出契约与错误表达。
- 不补需求；发现需求缺口时回需求环节。
- 不改模块边界、依赖方向、跨组件数据流、通信协议与数据结构；两份全局设计都判为不适用。
- 不改架构与高层设计；不引用语言规则。`language-idioms` 当前覆盖 Erlang 与 Python，没有 bash 条目，因此本设计不引用条目名。

## 配置与文档的具体改法

### `evals/coding-workflow-rules/eval.yaml`

四条第三方技能路径改成占位符形式：

```yaml
    path: "@USERPROFILE@/.claude/plugins/cache/mattpocock/mattpocock-skills/1.3.2/skills/engineering/wayfinder"
    path: "@USERPROFILE@/.claude/plugins/cache/superpowers-dev/superpowers/7.0.2/skills/brainstorming"
    path: "@USERPROFILE@/.claude/plugins/cache/superpowers-dev/superpowers/7.0.2/skills/writing-plans"
    path: "@USERPROFILE@/.claude/plugins/cache/superpowers-dev/superpowers/7.0.2/skills/executing-plans"
```

第 14 行的注释改成说明占位符与准备脚本；其他已定内容（六门技能路径、用例列表、判官与报告配置）不动。

### `evals/coding-workflow-rules/.gitignore`

追加一行 `*.local.yaml`，挡住 `eval.local.yaml` 与同目录其他配置派生出的本地文件。

### `evals/coding-workflow-rules/test-case-design/Implementation Specification.md`

- 1.3 节「命令行」改为两步：先执行 `bash references/评测方案/skill-up/prepare-local.sh ../../../evals/coding-workflow-rules/eval.yaml`，再用 `$PWD/evals/coding-workflow-rules/eval.local.yaml` 跑测。
- 说明：`eval.yaml` 保持占位符，不手改；每次跑测前重新执行准备脚本；三遍样本与报告落点不变。
- 第 47 行「路径按哪一层算」段落补充例外：第三方技能路径是占位符替换后的绝对路径，不按 eval root 算；其余相对路径仍按原文。
- ENV-5 对账行补充占位符与准备脚本的说明。
- 其余提到第三方技能路径的地方逐处核对，保持与新写法一致。

### `evals/plain-language/test-case-design/Implementation Specification.md`

- 1.3 节的 PowerShell 命令改成不写死用户名与检出位置：`skill-up` 用 `"$HOME/.local/bin/skill-up.exe"`，配置与输出路径用 `"$PWD/evals/plain-language/..."`。
- 第 149 行提到的运行二配置路径同样改用 `$PWD`。
- 开头「路径写全，在哪儿跑都是同一句」改成「在仓库根执行，路径不用手改」。
- 第 71 行的 `chmod` 命令写死了检出位置，但不是跑测命令、也不含用户名，属于需求范围外，不改。

### `plugin/skills/test-case-design/references/评测方案/skill-up/方案说明.md`

- 第 16 行的事实列与后果列同步改写：第三方技能从本机已安装的插件缓存取；`skills[].path` 用用户目录占位符 `@USERPROFILE@`，跑测前由使用方提供的准备脚本生成同目录的 `<配置名>.local.yaml`（如 `eval.local.yaml`），用生成的配置跑测，本地配置不入库。删掉「跨机器只能靠随材料带的副本」「第三方技能随评测材料带副本」的说法；写明副本不随插件版本更新，容易跑成旧测试。
- 第 20 行改为：说明块写清本批 eval root 是哪一层、规则文本等固定素材怎么随材料走、第三方技能用哪些占位符与准备脚本从本机取、生成的本地配置叫什么与怎么不入库。
- 第 21 行改为：扫一遍要提交的 `eval.yaml`，出现具体用户名或绝对路径就改；第三方技能用 `@USERPROFILE@` 占位；生成本地配置后确认 `git status` 里没有它。

### 版本号

方案说明在 `plugin/skills/` 下，属于插件内容。交付前把 `plugin/.claude-plugin/plugin.json` 与 `.claude-plugin/marketplace.json` 的版本号一起抬最后一位。

## 验证

阶段 3 完成后做以下自检，实际跑测与换位置验收由阶段 4 的测评覆盖：

1. `bash references/评测方案/skill-up/prepare-local.sh ../../../evals/coding-workflow-rules/eval.yaml` 退出 `0`，生成同目录的 `eval.local.yaml`。
2. `skill-up validate evals/coding-workflow-rules/eval.local.yaml` 通过。
3. 生成文件里四条路径以当前用户目录开头，且对应目录都有 `SKILL.md`。
4. `git status --short` 里不出现 `eval.local.yaml`。
5. 回退场景：`USERPROFILE` 临时指向不存在的目录、`HOME` 可用时运行脚本，退出 `0`，生成文件里的路径来自 `HOME`。
6. 失败场景：`USERPROFILE` 与 `HOME` 都不可用时运行脚本，退出 `1`，已有的 `eval.local.yaml` 内容不变。
7. 同目录多配置：对 `evals/plain-language/eval.yaml` 与 `eval-no-skill.yaml` 各执行一次，生成 `eval.local.yaml` 与 `eval-no-skill.local.yaml`，互不覆盖；验证后删除这两份生成物（该目录没有本地配置的忽略规则）。
8. 新检出位置：把仓库复制到 `.tmp/` 下的新目录（排除 `.tmp` 自身），在那边重复第 1、2 步并通过。
9. 方案说明核对：全文不再出现「第三方技能随评测材料带副本」作为做法；占位符与准备脚本的说明完整。
10. `bash checks/verify.sh` 的相关模块通过；它会用 `skill-up validate` 扫到生成的 `eval.local.yaml`。

## 留给实现者的

- 脚本实现细节：sed 替换串要转义 `\`、`&` 与所选分隔符；`path:` 值提取支持双引号与无引号两种写法；输出文件名按判据 3 派生；临时文件名带进程号；`set -u` 下注意未设置变量的引用。
- 实现顺序：先写脚本，再改配置与两份文档；每步跑对应自检。
- 复制的仓库副本验证完后删除。
