# 阶段 3 实施计划：入口改造与运行时钩子

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** 停用四个检查模块与运行时钩子接线，把保留的 9 个模块改为独立进程并并行调度，全量检查由 `bash checks/verify.sh` 一次跑完。

**Architecture:** 新建 `checks/module-env.sh` 提供路径变量、失败计数、临时设施与退出处理；9 个保留模块 `source` 它后独立执行；入口不再 source 模块，改为按任务组启动子进程、收集 `.fails`/`.exit` 结果文件与输出缓存后汇总。

**Tech Stack:** Bash（Git Bash on Windows）、node（解析 JSON）、git。

**Spec:** `stages/stage-design-3.md`（引用 `architecture-design.md` 与 `high-level-design.md`，两者已冻结）

## Global Constraints

- 平台是 Windows + Git Bash。保留现有 MSYS 路径处理、`cmd.exe` 分支与 `timeout 20`；不引入现有依赖之外的新依赖。
- 入口参数是既有契约：无参数、`--changed`、`--list`、一个子串，可组合。`--list` 输出含 `.sh` 的模块文件名、按文件名排序。
- `--changed` 保留四项行为：`VERIFY_CHANGED_FROM` 非空即读（读取失败按空清单）、三条 git 命令都带 `-c core.quotePath=false`、`ls-files` 带 `--exclude-standard`、改动碰到 `checks/` 跑全套。
- `plugin/hooks/hooks.json` 是 JSON，不支持注释；停用接线用删除实现，不写注释。
- 结果文件协议：`<模块文件名>.fails` 一行 `fails=<十进制非负整数>`；`<模块文件名>.exit` 一行十进制整数（最终退出状态，信号时为 128+信号号）。字段名 `fails` 不改。
- 停用名单固定四项：`20-statusline-sync.sh`、`30-statusline-smoke.sh`、`40-notify.sh`、`50-notify-render.sh`。文件原样保留，不改造为可独立执行。
- 模块单独执行时不得依赖入口设置的变量；`VERIFY_RESULT_DIR` 未设置时不写结果文件。
- `--list` 在创建任何临时设施之前退出，不创建临时目录。
- 入口输出按模块文件名排序打印；每个模块先 `.out` 再 `.err`。
- `language-idioms` 当前没有 bash 参考文件，本阶段不引用语言判据。
- 提交信息只写做了什么、为什么做，不加 `Co-Authored-By` 等署名行。

## Review Focus

- 从非仓库根目录启动入口（`cd /tmp && bash /path/to/checks/verify.sh`）：模块能跑、缓存写在运行目录、不往调用者当前目录写文件。
- 模块单独执行且未设 `VERIFY_RESULT_DIR`：不写结果文件，替身 HOME 自建自清，退出码正确。
- 并行模块崩溃、被杀或根本没启动：该模块按 1 项兜底，其余模块照常汇总，入口非零退出。
- `--list`、`--changed`、子串及其组合：空结果的四种情形输出与退出码符合设计 §4，且 `--list` 与子串组合时输出不夹带提示。
- 停用模块：全量、`--changed`、子串、`--list`、watch 校验都不出现这四项，单独执行它们的失败不影响入口。

---

### Task 1: 新建 `checks/module-env.sh`

**Files:**
- Create: `checks/module-env.sh`
- Test: `.tmp/verify-speedup/test-module-env.sh`（一次性脚本，任务结束删除）

**Interfaces:**
- Produces: `init_env`、`fail`、`scratch_dir`、`scratch_file` 四个函数；`REPO_ROOT`、`SCRIPT_DIR`、`PLUGIN_DIR`、`HOOKS_DIR`、`RULES_FILE`、`rules_src`、`RUN_HOOK_CMD_WIN`、`test_home` 八个变量。`source` 时执行 `set -uo pipefail`。
- Consumes: 无。

- [ ] **Step 1: 写失败测试**

创建 `.tmp/verify-speedup/test-module-env.sh`，用 `set -euo pipefail`，对实现逐条断言（每条用独立子进程，避免 trap 互相干扰）：

1. 有失败：`VERIFY_RESULT_DIR="$d" bash -c 'source checks/module-env.sh; init_env; fail "x"; exit 0'`。期望进程退出 1，`$d/<脚本名>.fails` 内容为 `fails=1`，`$d/<脚本名>.exit` 内容为 `1`。
2. 无失败：同样但不调 `fail`。期望退出 0，`.fails` 为 `fails=0`，`.exit` 为 `0`。
3. 原退出码非零且无失败：`... init_env; exit 3`。期望退出 3，`.exit` 为 `3`。
4. 未设 `VERIFY_RESULT_DIR`：不产生 `.fails`、`.exit`。
5. `VERIFY_TEST_HOME="$d/home"`：`test_home` 等于该值，进程退出后目录仍存在（`module-env.sh` 不删它）。
6. 未设 `VERIFY_TEST_HOME`：`test_home` 非空且退出后目录已删除。
7. `scratch_dir` 返回已存在目录，`scratch_file` 返回已存在文件，进程退出后两者都被删除。
8. 信号：子进程 `init_env; kill -TERM $$`。期望退出 143，`.exit` 为 `143`。
9. 变量：子进程 `init_env; printf '%s\n' "$REPO_ROOT" "$SCRIPT_DIR" "$PLUGIN_DIR" "$HOOKS_DIR" "$RULES_FILE" "$rules_src" "$RUN_HOOK_CMD_WIN"`，路径都真实存在（最后一个按仓库根解析存在）。

- [ ] **Step 2: 跑测试，确认失败**

Run: `bash .tmp/verify-speedup/test-module-env.sh`
Expected: FAIL，`checks/module-env.sh` 不存在或函数未定义。

- [ ] **Step 3: 实现 `checks/module-env.sh`**

按设计 §3、§4、§10「检查模块」实现，要点：

- `SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"`，其余路径变量由它派生；`RUN_HOOK_CMD_WIN='plugin\hooks\run-hook.cmd'`。
- 私有的临时设施登记表用 `mktemp` 文件；`scratch_dir`、`scratch_file` 创建失败时 stderr 输出 `FAIL: 无法创建临时文件` 并 `return 1`（注意：返回 1 而不是 `exit`，因为它常在 `$( )` 里调用）。
- `init_env`：检查 `mktemp`（缺则 `FAIL: 需要 mktemp` 退出 1）；建登记表；`VERIFY_TEST_HOME` 非空时沿用并记 `own=0`，否则 `mktemp -d` 自建并记 `own=1`；`fails=0`；安装 `trap 'exit 129' HUP`、`trap 'exit 130' INT`、`trap 'exit 143' TERM`、`trap <退出函数> EXIT`。
- 退出函数：`code=$?`；`code` 非零取 `code`，否则 `fails>0` 取 1，否则 0；`VERIFY_RESULT_DIR` 非空时写 `${VERIFY_RESULT_DIR}/${0##*/}.fails`（`fails=<计数>`）与 `.exit`（最终码），写失败输出提示并忽略；清理自建替身 HOME 与登记过的临时项；`exit "$final"`。
- 只读入口也用到的路径变量，不调用 `init_env` 的用法要能工作（source 后变量即可用）。

- [ ] **Step 4: 跑测试，确认通过**

Run: `bash .tmp/verify-speedup/test-module-env.sh`
Expected: 全部断言通过，退出 0。

- [ ] **Step 5: 提交**

```bash
git add checks/module-env.sh
git commit -m "新增 checks/module-env.sh：检查模块的共享运行环境"
```

---

### Task 2: 9 个保留模块接入 `module-env.sh`

**Files:**
- Modify: `checks/verify.d/10-session-start.sh`
- Modify: `checks/verify.d/25-rules-sync.sh`
- Modify: `checks/verify.d/26-commands-sync.sh`
- Modify: `checks/verify.d/60-wiring.sh`
- Modify: `checks/verify.d/65-skill-up-check.sh`
- Modify: `checks/verify.d/70-version-consistency.sh`
- Modify: `checks/verify.d/75-include-manifest.sh`
- Modify: `checks/verify.d/80-module-picker.sh`
- Modify: `checks/verify.d/90-test-case-design.sh`

**Interfaces:**
- Consumes: Task 1 的 `init_env`、`fail`、`scratch_dir`、`scratch_file` 与 8 个变量。
- Produces: 每个模块可单独执行；退出码 0 表示失败数为 0，非零表示有失败或被信号终止；被入口调度时另写结果文件。

- [ ] **Step 1: 记录基线**

Run: `bash checks/verify.sh`
Expected: 退出 0、末行为「全部通过」。若失败，先停下修好再继续（基线必须健康）。

- [ ] **Step 2: 给 9 个模块加相同的接入代码**

在每个模块的 `# watch:` 行之后、第一条实质代码之前插入（`HERE` 若与模块内变量重名，改用 `_mod_dir`）：

```bash
_mod_dir="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
# shellcheck source=/dev/null
source "${_mod_dir}/../module-env.sh"
init_env
```

注意：`10`、`25` 的注释「test_home 由入口提供」「test_home 与 rules_src 由入口提供」本任务只改功能，注释留到 Task 6。

- [ ] **Step 3: 逐个单独执行，确认可用**

Run: `bash checks/verify.d/<模块>.sh`，9 个模块逐个执行（`10`、`25`、`26`、`60`、`65`、`70`、`75`、`80`、`90`）。
Expected: 每个模块退出 0，输出里没有 `FAIL:`。缺外部工具时按模块既有策略打印提示并跳过，仍退出 0。

- [ ] **Step 4: 确认不写结果文件**

Run: `bash checks/verify.d/70-version-consistency.sh; echo "exit=$?"`
Expected: `exit=0`，运行目录里没有 `.fails`、`.exit`（未设 `VERIFY_RESULT_DIR`）。

- [ ] **Step 5: 提交**

```bash
git add checks/verify.d/10-session-start.sh checks/verify.d/25-rules-sync.sh checks/verify.d/26-commands-sync.sh checks/verify.d/60-wiring.sh checks/verify.d/65-skill-up-check.sh checks/verify.d/70-version-consistency.sh checks/verify.d/75-include-manifest.sh checks/verify.d/80-module-picker.sh checks/verify.d/90-test-case-design.sh
git commit -m "检查模块改为 source module-env.sh 后独立执行"
```

---

### Task 3: 改造入口 `checks/verify.sh`

**Files:**
- Modify: `checks/verify.sh`

**Interfaces:**
- Consumes: Task 1 的路径变量（入口 `source module-env.sh`，不调用 `init_env`）；Task 2 的模块。
- Produces: 入口新行为——停用名单过滤、任务组后台作业、`.fails`/`.exit` 汇总、输出按文件名排序打印；退出码正常 0/1，中断按信号码。

- [ ] **Step 1: 记录 `--list` 与 `--changed --list` 基线**

Run: `bash checks/verify.sh --list`
Expected: 现在列出全部 13 个模块文件名，按文件名排序。记下输出。

Run: `printf 'README.md\n' > .tmp/verify-speedup/changed.txt && VERIFY_CHANGED_FROM=.tmp/verify-speedup/changed.txt bash checks/verify.sh --changed --list`
Expected: 现在输出为空且退出 0（README 不匹配任何 watch）。

- [ ] **Step 2: 实现入口**

按设计 §10「入口」19 步改写。保留现有代码中：git 变量清除、CR 提示、依赖检查（在参数解析之前）、参数解析、`mods_all` 列举、`watch_of`/`watch_hits`、`--changed` 挑选与 `run_all`、子串筛选、空结果处理。改动点：

1. 顶部改为 `source "$(cd "$(dirname "$0")" && pwd)/module-env.sh"` 取得路径变量；删除入口自己的 `_scratch_list`、`scratch_dir`、`scratch_file`、`_cleanup`、`test_home`、`statusline_src`、`fails` 定义。
2. 新增 `disabled_modules` 四项；`mods_all` 之后先过滤出保留模块，watch 校验、`--changed` 匹配、子串匹配、`--list` 都只针对保留模块。
3. `--list` 在创建 `run_dir` 之前退出（当前 `test_home` 在参数解析前创建，必须移到调度段）。
4. 调度段按设计 §10 步骤 11–18：`mktemp -d` + `cd ... && pwd` 规范化、`out_dir`、`export VERIFY_RESULT_DIR`、串行组 `test-home-serial`、并行启动与 `wait`、`{ ...; } > /dev/null 2>&1 &` 启动串行组、按文件名排序打印缓存、失败数汇总（`wait` 状态、`.exit`、`.fails` 三通道规则）。
5. EXIT/INT/TERM trap 按设计 §10 步骤 19 条件化：`group_pid` 非 0 才 kill/wait，`run_dir` 非空且存在才删除；`kill 0` 不得出现。
6. 后台启动模块的命令用绝对路径 `"$out_dir/..."` 重定向。

- [ ] **Step 3: 验证 `--list`**

Run: `bash checks/verify.sh --list`
Expected: 只列出 9 个保留模块（`10-session-start.sh`、`25-rules-sync.sh`、`26-commands-sync.sh`、`60-wiring.sh`、`65-skill-up-check.sh`、`70-version-consistency.sh`、`75-include-manifest.sh`、`80-module-picker.sh`、`90-test-case-design.sh`），按文件名排序，不含四项停用模块。

- [ ] **Step 4: 验证 `--changed` 与组合**

Run: `printf 'plugin/hooks/hooks.json\n' > .tmp/verify-speedup/changed.txt && VERIFY_CHANGED_FROM=.tmp/verify-speedup/changed.txt bash checks/verify.sh --changed --list`
Expected: 包含 `10-session-start.sh`、`60-wiring.sh`、`65-skill-up-check.sh`，不含停用模块。

Run: `printf 'README.md\n' > .tmp/verify-speedup/changed.txt && VERIFY_CHANGED_FROM=.tmp/verify-speedup/changed.txt bash checks/verify.sh --changed`
Expected: 打印「本次改动没有匹配到任何检查模块」，退出 0。

Run: `printf 'README.md\n' > .tmp/verify-speedup/changed.txt && VERIFY_CHANGED_FROM=.tmp/verify-speedup/changed.txt bash checks/verify.sh --changed --list`
Expected: 无输出，退出 0。

Run: `bash checks/verify.sh notify`
Expected: `FAIL: 没有模块匹配「notify」（可用的：...）`，退出 1，可用列表只含保留模块。

Run: `printf 'checks/verify.sh\n' > .tmp/verify-speedup/changed.txt && VERIFY_CHANGED_FROM=.tmp/verify-speedup/changed.txt bash checks/verify.sh --changed --list`
Expected: 改动碰到 `checks/`，列出全部 9 个保留模块。

Run: `bash checks/verify.sh --list 10`
Expected: 只输出 `10-session-start.sh`，退出 0（`--list` 与子串组合）。

Run: `bash checks/verify.sh --list zzz`
Expected: `FAIL: 没有模块匹配「zzz」（可用的：...）`，退出 1，不夹带「本次改动没有匹配到任何检查模块」。

- [ ] **Step 5: 验证全量**

Run: `bash checks/verify.sh`
Expected: 退出 0，末行「全部通过」；每个模块一段 `── <模块名>` 输出，按文件名排序；没有四项停用模块的段落。

失败隔离与兜底：临时造两个探针，确认失败不中断其他模块、结果文件缺失时按 1 项兜底：

```bash
printf '# watch: README.md\nsource "$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)/../module-env.sh"\ninit_env\nfail "探针失败"\n' > checks/verify.d/99-fail-probe.sh
printf '# watch: README.md\nexit 7\n' > checks/verify.d/98-crash-probe.sh
printf 'README.md\n' > .tmp/verify-speedup/changed.txt
VERIFY_CHANGED_FROM=.tmp/verify-speedup/changed.txt bash checks/verify.sh --changed
```

Expected: 打印 `── 98-crash-probe.sh`、`── 99-fail-probe.sh`（按文件名排序），`99` 段有 `FAIL: 探针失败`；末行 `2 项失败`，退出 1。验证后删除两个探针文件。

- [ ] **Step 6: 验证从其它目录启动**

Run: `cd /tmp && bash /c/Study/shared-skills/checks/verify.sh --list`
Expected: 与 Step 3 输出一致。

Run: `bash -x checks/verify.sh --list 2>&1 | grep -E 'mktemp|run_dir|VERIFY_RESULT_DIR'`
Expected: 无输出（`--list` 在创建临时设施之前退出）。

- [ ] **Step 7: 提交**

```bash
git add checks/verify.sh
git commit -m "入口改为独立进程并行调度并停用四个检查模块"
```

---

### Task 4: 停用运行时钩子接线

**Files:**
- Modify: `plugin/hooks/hooks.json`
- Modify: `plugin/hooks/session-start`
- Modify: `checks/verify.d/60-wiring.sh`
- Test: `checks/verify.d/10-session-start.sh`（不改文件，只用于回归）

**Interfaces:**
- Consumes: Task 3 的入口与独立模块执行。
- Produces: `hooks.json` 只剩 `SessionStart` 与 `PreToolUse` 的 `Bash`、`PowerShell` 两组 skill-up 接线；`session-start` 不再同步状态栏脚本；`60-wiring` 断言与新接线一致。

- [ ] **Step 1: 写失败测试**

修改 `60-wiring.sh` 的 node 断言，按设计 §10「60-wiring」第 2–5 步：只校验 `SessionStart` 存在、`PreToolUse` 中 `Bash`/`PowerShell` 各一条 `run-hook.cmd skill-up-check`、`if` 分别为 `Bash(*skill-up*)` 与 `PowerShell(*skill-up*)`、`async: false`、`shell: bash`；`skill-up-check` handler 总数 2；不再检查四条通知事件与 `AskUserQuestion` 匹配。

Run: `bash checks/verify.d/60-wiring.sh`
Expected: FAIL（hooks.json 仍挂通知接线时，新断言报多出 handler 或事件）。

- [ ] **Step 2: 改 `plugin/hooks/hooks.json`**

删除 `UserPromptSubmit`、`Stop`、`PostToolUse`、`Notification` 四段，删除 `PreToolUse` 中 `matcher` 为 `AskUserQuestion` 的那组，保留 `SessionStart` 与 `PreToolUse` 的 `Bash`、`PowerShell` 两组。改完用 `node -e 'JSON.parse(...)'` 解析通过。

- [ ] **Step 3: 改 `plugin/hooks/session-start`**

注释掉同步 `statusline.py` 与 `subagent-statusline.py` 的循环；保留规则同步与过期规则删除；文件头与第 12–24 行说明按设计 §10「session-start」第 3 步更新。

- [ ] **Step 4: 跑相关模块**

Run: `bash checks/verify.d/60-wiring.sh`
Expected: 退出 0，无 `FAIL:`。

Run: `bash checks/verify.d/10-session-start.sh`
Expected: 退出 0（只校验输出一致性，不校验状态栏同步）。

- [ ] **Step 5: 提交**

```bash
git add plugin/hooks/hooks.json plugin/hooks/session-start checks/verify.d/60-wiring.sh
git commit -m "停用状态栏同步与通知钩子接线"
```

---

### Task 5: `80-module-picker` 适配停用与复制

**Files:**
- Modify: `checks/verify.d/80-module-picker.sh`

**Interfaces:**
- Consumes: Task 3 的入口停用名单与挑选行为。
- Produces: 80 的断言与停用后的实际挑选结果一致；复制夹具时一并复制 `checks/module-env.sh`。

- [ ] **Step 1: 写失败测试**

按设计 §10「80-module-picker」改断言：

- 改 `plugin/hooks/notify`：不再挑中 `40-notify.sh`。
- 改 `plugin/hooks/notify.ps1`：不再挑中 `50-notify-render.sh`。
- 改 `plugin/statusline/statusline.py`：不再挑中 `20-statusline-sync.sh`、`30-statusline-smoke.sh`。
- 改 `plugin/hooks/session-start`：挑中 `10-session-start.sh`、`25-rules-sync.sh`，不再挑中 `20-statusline-sync.sh`。
- 被删掉的 `plugin/hooks/notify`：不再挑中 `40-notify.sh`。
- 改 `checks/verify.sh`：挑中 `10-session-start.sh`、`60-wiring.sh`、`80-module-picker.sh`，不再挑中 `40-notify.sh`。

Run: `bash checks/verify.d/80-module-picker.sh`
Expected: FAIL（旧断言仍期待停用模块）。

- [ ] **Step 2: 改复制夹具**

在 `cp "$entry" "${gits}/checks/verify.sh"` 旁一并 `cp "${SCRIPT_DIR}/module-env.sh" "${gits}/checks/module-env.sh"`；小仓库夹具的模块名与真 git 断言不变。

- [ ] **Step 3: 跑通**

Run: `bash checks/verify.d/80-module-picker.sh`
Expected: 退出 0，无 `FAIL:`。

- [ ] **Step 4: 提交**

```bash
git add checks/verify.d/80-module-picker.sh
git commit -m "80-module-picker 适配停用模块与 module-env 复制"
```

---

### Task 6: 文件头注释与文档同步

**Files:**
- Modify: `checks/verify.sh`（第 2–12 行注释）
- Modify: `checks/verify.d/10-session-start.sh`（第 7 行）
- Modify: `checks/verify.d/25-rules-sync.sh`（第 5、9、28 行）
- Modify: `checks/verify.d/26-commands-sync.sh`（第 5 行）
- Modify: `checks/verify.d/60-wiring.sh`（第 2 行）
- Modify: `checks/verify.d/65-skill-up-check.sh`（第 94 行）
- Modify: `checks/verify.d/70-version-consistency.sh`、`checks/verify.d/75-include-manifest.sh`（「fail 由入口提供」）
- Modify: `checks/verify.d/80-module-picker.sh`（第 45、49、54、58 行）
- Modify: `README.md`、`CLAUDE.md`、`.githooks/pre-commit`

**Interfaces:**
- Consumes: Tasks 2–5 的实际行为。
- Produces: 注释与文档不再描述「被入口 source」「按序加载」「状态栏同步」「通知接线」。

- [ ] **Step 1: 改脚本注释**

按设计 §10「文件头注释同步」六项逐条改：入口第 2–12 行；`10` 第 7 行；`25` 第 5、9、28 行（含以停用的 `20` 为参照的说法）；`26` 第 5 行；`65` 第 94 行（`$0` 是模块脚本）；`70`、`75` 的「fail 由入口提供」改为「由 `module-env.sh` 提供」；`60` 第 2 行；`80` 第 45、49、54、58 行断言旁注释。

- [ ] **Step 2: 改 README**

按设计 §10「文档同步」第 1 项逐条改：`README.md` 第 14、54–56、65、345、352、353 行与「维护」「状态栏」「通知」三节。

- [ ] **Step 3: 改 `CLAUDE.md` 与 `.githooks/pre-commit`**

`CLAUDE.md` 第 3 行状态栏同步说法、两处「全量约两分钟」、`verify.sh notify` 例子；`.githooks/pre-commit` 注释里的「全量约两分钟」。

- [ ] **Step 4: 检查残留**

Run: `grep -rn "约两分钟\|按序加载\|被 source\|statusline 脚本同步\|verify.sh notify" README.md CLAUDE.md .githooks/pre-commit checks/`
Expected: 没有描述旧行为的残留；提到的都是「已停用」说明。

- [ ] **Step 5: 跑全量**

Run: `bash checks/verify.sh`
Expected: 退出 0，末行「全部通过」。

- [ ] **Step 6: 提交**

```bash
git add README.md CLAUDE.md .githooks/pre-commit checks/verify.sh checks/verify.d/
git commit -m "同步检查脚本注释与文档到独立模块与停用状态"
```

---

### Task 7: 验收与版本号

**Files:**
- Modify: `plugin/.claude-plugin/plugin.json`
- Modify: `.claude-plugin/marketplace.json`

**Interfaces:**
- Consumes: Tasks 1–6 的全部改动。
- Produces: 全量、`--changed`、`--list`、提交前钩子与版本号一致性全部通过。

- [ ] **Step 1: 跑全量与组合**

Run: `bash checks/verify.sh`
Expected: 退出 0，末行「全部通过」。

Run: `bash checks/verify.sh --list`
Expected: 9 个保留模块，排序正确。

Run: `bash checks/verify.sh --changed`
Expected: 按当前工作区改动挑模块；因 `checks/` 有改动，应列出全部 9 个保留模块并跑完退出 0。

- [ ] **Step 2: 跑提交前钩子**

Run: `bash checks/verify.sh --changed`
Expected: 与钩子调用的行为一致，退出 0。

- [ ] **Step 3: 抬版本号**

`plugin/hooks/` 有实际改动，属对原有内容的修改，抬修订位（最后一位）。当前工作区两个清单都已是 `1.43.6`，本批内容沿用该号；若实施时发现远端另有新号，则在其基础上抬最后一位，两处保持一致。确认 `plugin/.claude-plugin/plugin.json` 与 `.claude-plugin/marketplace.json` 的 `version` 都是 `1.43.6`。

Run: `bash checks/verify.d/70-version-consistency.sh`
Expected: 退出 0；若只在提示里报「改了插件内容没抬版本」，按上一步抬完再跑。

- [ ] **Step 4: 提交**

```bash
git add plugin/.claude-plugin/plugin.json .claude-plugin/marketplace.json
git commit -m "抬插件版本号"
```

- [ ] **Step 5: 收尾**

删除 `.tmp/verify-speedup/` 下的测试脚本与临时文件。
