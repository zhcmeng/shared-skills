# 阶段 4 详细设计：统一按需与 65 内部并行重构

依赖的全局设计：`.scratch/verify-speedup/architecture-design.md`、`.scratch/verify-speedup/high-level-design.md`（本文引用其中的场景与步骤号）。

## 1. 设计范围

本设计覆盖：

- `checks/verify.sh` 的挑模块逻辑：无参数与 `--changed` 合并成同一条按改动挑选路径；删除「`checks/` 下改动跑全套」；`--list` 单独使用按改动列出；空结果的输出与退出码。对应高层设计「按改动检查」第 2–4 步，与「只列不跑」第 1–2 步。
- 9 个保留检查模块的 `# watch:` 声明行，其中 `80-module-picker` 收窄为入口、`module-env.sh` 与自身实现。这 9 行就是高层设计「按改动检查」第 4 步（入口 → `modules`/`watch_paths`/`groups`）要读的那批声明。
- `80-module-picker` 的夹具断言：适配按需挑选后的行为。它是模块内部的测试，验的正是「按改动检查」第 4 步的挑选结果；高层设计不为模块内部的测试单列场景，所以这里只引用第 4 步。
- `65-skill-up-check` 的断言执行方式：整段跑脚本的断言改为并行子 shell、各用独立临时目录、失败数写文件后汇总；断言内容与判定标准一条不减。它是模块进程内部的执行方式：高层设计里这个模块整体只是被调度的一步，没有更细的步骤号可引；本设计不改变它对外的任何输出。
- 文档同步：`README.md`、项目 `CLAUDE.md`、`checks/verify.sh` 的用法头注释、`.githooks/pre-commit` 的注释、`nonfunctional-requirements.md` 的「性能上限」两条。这些写的是入口的用法与约束，不对应运行时场景，所以不引用场景步骤号。

不涉及：`module-env.sh` 的接口与退出处理、结果文件协议、`10`+`25` 串行组、其它模块的检查内容。

## 2. 上层约束的承接

| 上层约束 | 本设计的做法 |
|:---|:---|
| 挑模块只按改动与各模块 watch，不设全局兜底（架构原则） | 删除入口的 `run_all` 判定；`checks/` 下的改动只挑中 watch 了相应路径的模块 |
| `80-module-picker` 的 watch 收窄为 `checks/verify.sh checks/module-env.sh checks/verify.d/80-module-picker.sh`（架构原则） | 改 `80` 的 `# watch:` 行；头注释里删掉依赖旧兜底规则的那两行说明 |
| 每个保留模块必须能独立执行；公共设施只在 `module-env.sh`（架构原则） | `65` 的 worker 只调用 `fail` 与模块内已有的 `fixture`、`run_check`、`run_wrapped`、`assert_out`；临时目录由主 shell 调一次 `scratch_dir` 取得，worker 在它下面按组 `mkdir`，不调用 `scratch_dir`/`scratch_file` |
| 结果文件协议不变：`VERIFY_RESULT_DIR` 下 `.fails`/`.exit` 由 `module-env.sh` 写（架构原则、高层跨阶段约束） | `65` worker 的失败数文件放在模块自己的 scratch 目录，不写入 `VERIFY_RESULT_DIR`，协议不变 |
| 入口输出按模块编号顺序打印（高层跨阶段约束） | 入口汇总打印逻辑不变；`65` worker 的输出交错属于模块内部输出 |
| 无参数与 `--changed` 等价；`--list` 单独等价于 `--list --changed`；子串筛选在未停用模块里挑（高层场景与跨阶段约束） | 入口以「显式 `--changed` 或没有子串」判定是否走按改动挑选，见第 10 节 |
| 入口参数中不变的部分：`--list` 输出格式与排序、子串筛选、无匹配退出码（架构外部约束） | `--list` 仍每行一个含 `.sh` 的文件名、按文件名排序；子串与退出码规则不变 |
| `80` 在临时仓库里运行入口副本，入口新增依赖文件时复制清单一并复制（架构原则） | 入口依赖不变（仍只有 `module-env.sh`），复制清单不改 |

本设计不改任何一条全局约束；没有需要回全局设计修改的地方。

## 3. 公开接口清单

`checks/verify.sh` 的命令行接口不变（不新增、不删除参数），只改语义：

| 接口 | 调用方式 | 变化 |
|:---|:---|:---|
| 入口 | `bash checks/verify.sh` | 语义变化：从「跑全部保留模块」改为「按改动挑选」 |
| 入口 | `bash checks/verify.sh --changed` | 不变 |
| 入口 | `bash checks/verify.sh --list` | 语义变化：单独使用时从「列出全部保留模块」改为「按改动列出」 |
| 入口 | `bash checks/verify.sh <子串>` | 不变：在全部未停用模块里按文件名筛选 |
| 入口 | `bash checks/verify.sh --changed <子串>`、`--list <子串>` | 不变 |

检查模块的对外暴露面（可执行脚本）不变。`65`、`80` 的内部函数不对外，不列入。

## 4. 输入输出契约

### 入口参数组合

| 输入 | 是否走按改动挑选 | `mods` 为空时 | `mods` 非空且带 `--list` 时 |
|:---|:---|:---|:---|
| 无参数 | 是 | 打印「本次改动没有匹配到任何检查模块」，退出 0 | — |
| `--changed` | 是 | 同上 | 打印挑中的模块 |
| `--list` | 是（等价 `--list --changed`） | 不打印，退出 0 | 打印挑中的模块 |
| `--changed --list` | 是 | 不打印，退出 0 | 打印挑中的模块 |
| `<子串>` | 否 | `FAIL: 没有模块匹配「<子串>」`，退出 1 | — |
| `--list <子串>` | 否 | 同上，退出 1 | 打印挑中的模块 |
| `--changed <子串>` | 是（再按子串过滤） | 打印提示，退出 0 | 打印挑中的模块 |
| `--changed --list <子串>` | 是 | 不打印，退出 0 | 打印挑中的模块 |

`--list` 的打印规则只有一条：`mods` 非空就按文件名排序逐行打印，`mods` 为空就不打印；区别只在空结果的退出码（按改动路径退出 0，子串路径退出 1）。

`VERIFY_CHANGED_FROM`：文件内容每行一个仓库相对路径；空文件表示无改动；文件读不到按空清单处理（既有行为不变）。

### `# watch:` 行

格式不变：`# watch: <路径>...`，以 `/` 结尾按目录前缀匹配，否则按整条路径相等匹配。9 个保留模块的新内容：

| 模块 | watch |
|:---|:---|
| `10-session-start.sh` | `plugin/hooks/session-start plugin/hooks/run-hook.cmd plugin/hooks/hooks.json plugin/skills/plain-language/rules.md checks/verify.d/10-session-start.sh checks/module-env.sh` |
| `25-rules-sync.sh` | `plugin/hooks/session-start plugin/rules/ .claude/rules/ checks/verify.d/25-rules-sync.sh checks/module-env.sh` |
| `26-commands-sync.sh` | `plugin/commands/ .claude/commands/ checks/verify.d/26-commands-sync.sh checks/module-env.sh` |
| `60-wiring.sh` | `plugin/hooks/hooks.json checks/verify.d/60-wiring.sh checks/module-env.sh` |
| `65-skill-up-check.sh` | `plugin/hooks/skill-up-check plugin/hooks/hooks.json plugin/skills/test-case-design/compat.env checks/verify.d/65-skill-up-check.sh checks/module-env.sh plugin/hooks/run-hook.cmd` |
| `70-version-consistency.sh` | `plugin/ .claude-plugin/marketplace.json checks/verify.d/70-version-consistency.sh checks/module-env.sh` |
| `75-include-manifest.sh` | `plugin/rules/ plugin/skills/ plugin/commands/ .claude/skills/package-offline-kit/include.json checks/verify.d/75-include-manifest.sh checks/module-env.sh` |
| `80-module-picker.sh` | `checks/verify.sh checks/module-env.sh checks/verify.d/80-module-picker.sh` |
| `90-test-case-design.sh` | `evals/ plugin/skills/ tests/test-case-design/ checks/verify.d/90-test-case-design.sh checks/module-env.sh` |

改 `checks/module-env.sh` 会挑中全部 9 个模块（每个都 watch 它）；改某一个模块的脚本只挑中它自己（除 `80` 外，其它模块的 watch 不互相包含）。

## 5. 错误表达

| 情况 | 表达 |
|:---|:---|
| 不认识的参数 | `FAIL: 不认识的参数「<arg>」`，退出 1（不变） |
| 多个子串 | `FAIL: 只接受一个筛选子串，多给了「<arg>」`，退出 1（不变） |
| 子串无匹配 | `FAIL: 没有模块匹配「<子串>」（可用的：…）`，退出 1（不变） |
| 按改动无匹配 | 打印「本次改动没有匹配到任何检查模块」，退出 0（`--list` 时不打印） |
| `65` worker 崩溃或未写出失败数文件 | 主 shell 输出 `FAIL: <组名> 未正常结束`，该组按 1 项失败计 |

## 6. 并发安全

- `verify.sh` 一次运行内单线程调度，本身不可并发调用（写同一运行目录的前提不成立）；不变。
- `80-module-picker` 的 `pick` 调用串行执行；不变。
- `65-skill-up-check` 的 worker 并行：主 shell 启动 worker 前，把顶层夹具目录存进 `fx_base`。每个 worker 把 `fx` 设为 `$fx_base/<组名>` 并 `mkdir -p`，只在自己的组目录里建夹具、写 `stderr.txt`/`rc.txt`，结束时只写 `$fx_base/<组名>.fails`。worker 不调用 `scratch_dir`/`scratch_file`，因此不碰 `module-env.sh` 的临时设施登记表（那张表是模块级共享的）。worker 之间不共享可变状态，不需要加锁，也不需要复制；主 shell 只读各组的失败数文件。清理由 `module-env.sh` 的退出处理负责：它删掉主 shell 登记的顶层目录，组目录随之删除。

## 7. 接口宽度

入口的命令行参数 3 个（`--changed`、`--list`、子串），不新增公开符号；`65`、`80` 内部新增的函数不计入公开符号。无万能类型。

## 8. 数据结构

`65` worker 的失败数文件：`$fx_base/<组名>.fails`，内容为单行十进制整数（无 `fails=` 前缀；不是结果文件协议的一部分）。`fx_base` 是主 shell 调 `scratch_dir` 取得的顶层夹具目录（就是现有的 `fx` 变量），启动 worker 前另存一份；worker 内的 `fx` 指向 `$fx_base/<组名>`。

worker 目录 `$fx_base/<组名>/` 下沿用现有 `fixture` 的布局：`plugin/`、`bin/`、`empty/`、`home/`，以及 `_capture` 用的 `stderr.txt`、`rc.txt`。主 shell 自己的串行块继续用顶层 `$fx`。每组目录只在运行期间存在，随顶层目录一起被 `scratch_dir` 的清理删除。

`80` 的 `pick_plain` 与 `pick` 共用 `scratch_file` 写改动清单；无新结构。

## 9. 状态与转换

无状态。入口一次运行、`65` worker 生命周期都在单次模块执行内。

## 10. 算法与判断顺序

### 入口

1. 解析参数（不变）：`by_changed`、`list_only`、`filter`。
2. 取全部模块文件、滤掉停用模块（不变）。
3. 校验保留模块的 `watch` 声明（不变）。
4. 判定挑选路径：`use_changed=1` 当且仅当 `by_changed=1` 或 `filter` 为空；否则 `use_changed=0`。
5. `use_changed=1` 时：
   1. 读改动清单：`VERIFY_CHANGED_FROM` 非空读文件，否则并集三条 git 查询（不变）。
   2. 对每个保留模块：读 `watch`，任一声明路径命中任一改动文件则挑中。不再有 `checks/` 前缀判全量的步骤。循环次数有上限：保留模块 9 个、每个模块的声明路径条数固定、改动清单的行数等于本次改动的文件数；改动清单为空时内层循环不执行，挑中 0 个。
6. `use_changed=0` 时：`mods` 保持全部保留模块。
7. `filter` 非空时按子串过滤 `mods`（不变）。
8. `mods` 为空时：`use_changed=1` → 打印提示（`--list` 时不打印），退出 0；`use_changed=0` → `FAIL: 没有模块匹配…`，退出 1。
9. `--list` → 按文件名排序打印，退出 0（不变）。
10. 调度、等待、汇总（不变）。

### 模块 watch 行

按第 4 节的表逐行替换；`80` 头注释删掉「本模块自己盯 `checks/`，而入口的规矩是『改动碰到 `checks/` 就跑全套』，所以夹具一被动到这模块就会跑到」两行，改为说明「本模块 watch 入口、`module-env.sh` 与自身实现：改入口或改本模块都会挑中它；改其它模块不会连带挑中它」。

### `80-module-picker`

新增/修改的断言：

1. `pick` 保持 `--changed --list`；新增 `pick_plain`：同一份改动清单，调 `bash "$entry" --list`（不带 `--changed`）。对每一组对拍两者的输出完全相等，证明无参数与 `--changed` 等价、`--list` 单独按改动。
2. 改入口自己：只挑中 `80-module-picker.sh`；不挑中 `10-session-start.sh`、`60-wiring.sh`。
3. 改某个模块的脚本：`checks/verify.d/70-version-consistency.sh` 只挑中 `70-version-consistency.sh`，不挑中 `80-module-picker.sh`。
4. 改 `checks/module-env.sh`：挑中全部 9 个保留模块。
5. 保留既有断言：停用模块不被挑中、改 session-start 挑中 10 与 25、README/docs 不挑中、空清单不挑中、删除文件仍挑中、真 git 的三条路径与 GIT_DIR 环境变量。
6. 真 git 部分不变（仍用 `--changed --list`）。

### `65-skill-up-check`

断言分四块执行，条数按现有脚本逐条搬，不增不减：

- 主 shell 串行（快，纯函数与源码检查）：`compat.env` 格式 1 条、认命令单测 21 条、已知边界 6 条、`main-尾部空参数不丢` 1 条、`config_dir` 3 条、`json_unescape` 4 条。
- worker A（放行与切词，31 条）：放行路径 8 条、多子命令 8 条、注释组 3 条、裸调用 3 条、命令替换 3 条、井号组 6 条。
- worker B（版本核对，24 条）：相等 7 条、声明带 CR、多份声明、声明为空 2 条、旧 2 条、新、缺命令、缺命令且声明缺、版本认不出、版本命令失败、声明缺、技能目录缺 2 条、截断、stderr、ANSI。
- worker C（特殊夹具与包装，4 条）：路径含 `&`、配置目录为空、输出形状、`run-hook.cmd` 包装与 `cmd.exe` 批处理分支（最慢的一条在这组）。

worker 结构：

1. 主 shell 把顶层夹具目录另存为 `fx_base`，定义 worker 函数 `worker_a`、`worker_b`、`worker_c`；函数里把 `fx` 设为 `$fx_base/<组名>` 并 `mkdir -p`，`fails=0` 后用现有的 `fixture`、`run_check`、`run_wrapped`、`assert_out` 跑该组断言，结束时把 `fails` 写成 `$fx_base/<组名>.fails`。
2. 主 shell 先用一个循环启动三个 worker 子 shell 并记下 PID，随后跑自己的串行块（用顶层 `$fx`，与各组目录不重叠），最后 `wait` 三个 PID，读三份失败数文件，把数值累加到模块的 `fails`。启动与汇总就是这一段循环，不另抽函数。
3. 某组失败数文件缺失或内容不是整数时，`fail "<组名> 未正常结束"`（计入 1 项）。
4. worker 内 `fixture` 的重建只清自己组目录下的 `plugin`、`bin`、`empty`、`home`：现有函数不变，只是 `fx` 指向组目录。
5. `bash_bin`、`HOOKS_DIR`、`PLUGIN_DIR` 等变量在子 shell 里继承；worker 内不改父 shell 的变量。worker 在主 shell 的串行块之前启动，所以不会继承串行块 source 进来的 `skill_up_args` 等函数，它们也用不到。
6. 断言名称、判定标准、`assert_out` 的期望与现在逐条一致；只改执行容器与失败数汇总方式。

### 文档同步

改动后这几处会变成假话，一并改掉：

- `checks/verify.sh` 头注释第 5–8 行的用法说明：无参数改为按改动挑选；`--list` 单独使用改为按改动列出。
- `README.md` 第 353–356 行：把无参数「跑全部保留的模块」改为「按本次改动挑中的模块」，`--list` 单独使用改为按改动列出。
- `README.md` 第 370 行、`CLAUDE.md` 第 7 行、`.githooks/pre-commit` 第 5 行：「不跑全量、也不跑 `tests/run.sh`——全量与技能测试按需手动跑」改为「不跑 `tests/run.sh`——技能测试按需手动跑」：入口不再有全量这一种跑法。
- `nonfunctional-requirements.md` 的「性能上限」两条：措辞跟着第二轮改（见第 13 节），不新增也不放宽约束。

`README.md` 里「改完跑 `bash checks/verify.sh` 确认……」那几处（改规则、改通知判定等）不用改：改完相关文件后无参数会挑中对应的模块，句子仍然成立。

## 11. 错误处理

| 错误来源 | 发现方式 | 处理 | 处理后状态 |
|:---|:---|:---|:---|
| 输入不合法（未知参数、多个子串） | 参数解析 | 打印 `FAIL`，退出 1 | 进程结束 |
| 入口依赖缺失（`node`、`mktemp`、`cmp`） | 入口启动时的依赖检查 | 打印 `FAIL: 需要 <工具>`，退出 1（既有行为，本设计不改） | 进程结束 |
| `checks/module-env.sh` 缺失或不可读 | 入口 source 之前检查 | 打印 `FAIL`，退出 1（既有行为） | 进程结束 |
| 模块的 watch 声明缺失，或声明的路径不存在 | 入口的 watch 校验 | 打印 `FAIL`，退出 1（既有行为；本设计改的是声明内容，不改校验） | 进程结束 |
| Git 查询失败 | 三条 git 查询的报错被丢弃、输出为空 | 改动清单按空处理：按改动无匹配，打印提示并退出 0（高层设计「失败流转」已定，本设计不改） | 进程结束 |
| `VERIFY_CHANGED_FROM` 指定的文件读不到 | `cat` 失败 | 改动清单按空处理（既有行为） | 进程结束 |
| 子串无匹配 | 挑选后 `mods` 为空且未走按改动路径 | 打印 `FAIL`，退出 1 | 进程结束 |
| 按改动无匹配 | 挑选后 `mods` 为空 | 打印提示，退出 0（`--list` 不打印） | 进程结束 |
| `65` worker 崩溃 | 主 shell 读失败数文件失败或内容非法 | `fail` 计 1 项，模块内 `fails` 增加 | worker 已结束，其余 worker 继续 |
| `65` 被中断 | 入口 `kill` 模块进程 | 不额外处理：worker 可能残留，沿用架构设计「入口被中断后模块的孙进程可能残留」的既有结论 | 模块进程结束 |

`65` 的 worker 失败数文件与 fixture 目录都由 `scratch_dir` 管理，退出时随 `module-env.sh` 的清理删除；worker 崩溃留下的目录同样被清掉。

## 12. 模块内部抽象

| 抽象 | 使用者 | 数量 | 说明 |
|:---|:---|:---|:---|
| `pick_plain`（`80`） | `80` 的对拍断言，每个对拍点一次 | 2 个及以上 | 与 `pick` 只差一个 `--changed` 参数；抽成函数免得每个对拍点各拼一遍命令 |
| `worker_a`/`worker_b`/`worker_c`（`65`） | 主 shell 的启动循环，各一次 | 各 1 | 每组一个函数，函数体就是该组断言。降低的复杂度：启动一个组只要 `( worker_x ) &` 一行，组与组的边界在文件里看得见；不包函数就得把整组断言塞进子 shell 的括号里。不预留组间复用 |

## 13. 非功能约束的详细层应对

| 约束 | 本层做法 |
|:---|:---|
| 性能上限：入口运行（无参数、`--changed`、子串筛选）不设耗时上限 | 不给入口或 `65` 的 worker 设任何超时 |
| 性能上限：`--list` 不设耗时上限 | `--list` 仍只打印，不创建临时设施 |
| 并发度不设上限 | `65` 的三个 worker 同时启动，不限并发 |
| 不设统一超时 | `65` 不给 worker 包超时；`timeout 20` 只在 cmd.exe 调用处保留 |
| 失败不重试、汇总后非零 | `65` 汇总 worker 失败数到模块的 `fails`，模块退出码仍由 `module-env.sh` 按失败数给出 |
| `10` 与 `25` 串行、共用替身 HOME | 不涉及本设计的改动 |

`nonfunctional-requirements.md` 的「性能上限」两条原文写的是「全量检查（`bash checks/verify.sh` 无参数）」与「除全量检查外的操作（`--changed`、`--list`、子串筛选）」。第二轮取消了全量入口，无参数不再是一种独立的跑法，这两条的措辞按上表改成「入口运行」与「`--list`」；约束本身不放宽，架构设计里已经是这个口径。其余栏目（数据规模、资源边界）写明本需求不涉及。

## 14. 模式名

无。

## 15. 层级分界

本设计不抄完整场景，引用高层设计的场景与步骤号；不改模块边界、依赖方向、跨组件数据流、通信协议与持久化格式；不写函数体与测试代码；没有发现需求缺口。
