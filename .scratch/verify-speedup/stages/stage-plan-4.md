# 阶段 4 实施计划：统一按需与 65 内部并行重构

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:executing-plans (or superpowers:subagent-driven-development) to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** 让 `bash checks/verify.sh` 无参数与 `--changed` 一样按本次改动挑模块，去掉「`checks/` 下改动跑全套」的兜底，并把 `65-skill-up-check` 的断言改成三组并行执行。

**Architecture:** 先改 `80-module-picker` 的断言（它就是入口挑模块行为的测试），再改入口 `checks/verify.sh`；然后给全部保留模块补 watch 行；`65` 内部把整段跑脚本的断言分到三个并行子 shell，主 shell 汇总失败数；最后同步文档。

**Tech Stack:** bash（Git Bash，Windows），脚本开头 `set -uo pipefail`；`checks/module-env.sh` 提供 `init_env`、`fail`、`scratch_dir`、`scratch_file`。

**Spec:** `.scratch/verify-speedup/stages/stage-design-4.md`（它开头引用了依赖的 `architecture-design.md` 与 `high-level-design.md`）

## Global Constraints

- 不改 `checks/module-env.sh` 的接口，不改结果文件协议（`VERIFY_RESULT_DIR` 下 `.fails` 是 `fails=<数字>` 一行，`.exit` 是单行整数），不改 `10`+`25` 串行组。
- 入口参数里不变的部分：`--list` 每行一个含 `.sh` 的文件名、按文件名排序；子串在全部保留模块里筛；`VERIFY_CHANGED_FROM`；`core.quotePath=false`；`--exclude-standard`。
- 提交前钩子仍调用 `bash checks/verify.sh --changed`，不改钩子行为。
- 不设超时、不设并发上限、不重试；`65` 里真调 `cmd.exe` 处的 `timeout 20` 保持原样。
- `65` 的断言名称与判定标准一条不减。
- 不抬插件版本号：本轮只改 `checks/` 与仓库根文档，`plugin/` 无实际变动。
- 提交只带本任务改的路径：`git add -- <路径>` 后 `git commit -- <路径>`；工作区里别的会话的改动不碰。提交被钩子拦住时停下问，不加 `--no-verify`。
- 临时文件放仓库根 `.tmp/verify-speedup/`。
- 语言判据：`shared-skills:language-idioms` 没有 bash 的参考文件，本计划不引用语言判据条目。

## Review Focus

1. 干净工作区直接敲 `bash checks/verify.sh`（最常见）：应打印「本次改动没有匹配到任何检查模块」并退出 0 —— 任务 1 的空清单断言覆盖。
2. `checks/` 下与模块无关的文件（如 `checks/notes.txt`）被改：不能因此跑全套 —— 任务 1 新增断言。
3. 子串与按改动同用且无匹配（`--changed 不存在的词`）：退出 0；子串单独无匹配：退出 1 —— 任务 1 新增断言。
4. `VERIFY_CHANGED_FROM` 指向不存在的文件：按空清单、退出 0、不报错 —— 任务 1 新增断言。
5. `65` 的某个 worker 崩溃（没写出失败数文件）：该组按 1 项失败计，模块非零退出 —— 任务 3 的注入验证。

---

### Task 1: 入口统一按需

**Files:**
- Modify: `checks/verify.d/80-module-picker.sh`（先改断言）
- Modify: `checks/verify.sh`
- Spec: `stage-design-4.md` 第 4 节（参数组合表）、第 10 节「入口」

**Interfaces:**
- Consumes: `module-env.sh` 的 `scratch_file`（`80` 现有的 `pick` 用它写改动清单）
- Produces: 入口的行为——无参数与 `--changed` 等价；`--list` 单独等价 `--list --changed`；`checks/` 下的改动不再触发全套。任务 2 依赖这个行为：没有兜底之后，挑中谁完全由各模块的 watch 决定。

- [ ] **Step 1: 写失败断言（改 `checks/verify.d/80-module-picker.sh`）**

  - 新增 `pick_plain`：与 `pick` 相同，只把 `bash "$entry" --changed --list` 换成 `bash "$entry" --list`。
  - 新增对拍断言：对改动清单 `plugin/hooks/session-start`、`README.md`、`checks/verify.sh`、空清单，各取一次 `pick` 与 `pick_plain`，两者输出必须逐字相等；不等时 `fail "无参数与 --changed 挑的模块不一致（清单：<清单>）：--changed 挑了 <a>，--list 挑了 <b>"`。
  - 改「改入口自己」两条：`expect_pick "改入口自己" "checks/verify.sh" "80-module-picker.sh"`；`expect_not_pick "改入口自己" "checks/verify.sh" "10-session-start.sh" "60-wiring.sh" "40-notify.sh"`。删掉原来「夹具自己被动过：跑全套」那段注释。
  - 新增 `expect_not_pick "改 checks 下无关文件" "checks/notes.txt" "80-module-picker.sh" "10-session-start.sh" "60-wiring.sh"`。
  - 新增退出码断言（直接调入口，取 `out="$(VERIFY_CHANGED_FROM=<空清单文件> bash "$entry" <参数…> 2>/dev/null)"; rc=$?`）：`--changed 没有这个词` → rc 0；`没有这个词` → rc 1；`--list 没有这个词` → rc 1 且 out 为空。
  - 新增：`VERIFY_CHANGED_FROM=<不存在的文件> bash "$entry" --changed --list` → out 为空、rc 0。
  - 头注释第 9–10 行留到任务 2 一起改，本任务只改断言。

- [ ] **Step 2: 跑 `bash checks/verify.d/80-module-picker.sh`，确认失败**

  Expected: 退出码非 0；stderr 里有「改入口自己：不该挑 10-session-start.sh 却挑了」「改 checks 下无关文件：不该挑 …」「无参数与 --changed 挑的模块不一致」三类 FAIL；退出码断言与 `VERIFY_CHANGED_FROM` 不存在那条不报 FAIL。

- [ ] **Step 3: 改 `checks/verify.sh`**

  - 头注释第 5–8 行：无参数改为「只跑本次改动影响到的模块」；`--list` 单独使用改为「只列出本次改动会跑哪些模块，不真跑」；子串一行不变。
  - 参数解析后加 `use_changed=1`（`by_changed=1` 或 `filter` 为空时），否则 0。
  - 把 `if [ "$by_changed" -eq 1 ]` 改成 `if [ "$use_changed" -eq 1 ]`；删掉 `run_all` 那一段与循环里的 `if [ "$run_all" -ne 1 ]` 判断，循环体只留「读 watch → 命中 → `picked+=`」。
  - 空结果分支的 `if [ "$by_changed" -eq 1 ]` 改成 `if [ "$use_changed" -eq 1 ]`。
  - 其余（Git 三条查询、`--list` 打印、调度、汇总）不动。

- [ ] **Step 4: 跑 `bash checks/verify.d/80-module-picker.sh`，确认通过**

  Expected: 退出码 0，无 FAIL 行。

- [ ] **Step 5: 手工验三种调用（都带 `--list`，不真跑模块）**

  ```bash
  mkdir -p .tmp/verify-speedup && printf 'README.md\n' > .tmp/verify-speedup/list-readme.txt
  VERIFY_CHANGED_FROM=.tmp/verify-speedup/list-readme.txt bash checks/verify.sh --list
  VERIFY_CHANGED_FROM=.tmp/verify-speedup/list-readme.txt bash checks/verify.sh --changed --list
  bash checks/verify.sh 没有这个词
  ```

  Expected: 前两条无输出、退出 0；第三条打印 `FAIL: 没有模块匹配「没有这个词」（可用的：…）`、退出 1。

- [ ] **Step 6: 提交**

  ```bash
  git add -- checks/verify.sh checks/verify.d/80-module-picker.sh
  git commit -m "feat(verify): 无参数与 --changed 统一按改动挑模块" -- checks/verify.sh checks/verify.d/80-module-picker.sh
  ```

### Task 2: 补齐 watch 行、收窄 80

**Files:**
- Modify: `checks/verify.d/80-module-picker.sh`（先加断言，再改自己的 watch 与头注释）
- Modify: 其余保留模块的 `# watch:` 行
- Spec: `stage-design-4.md` 第 4 节（watch 表）、第 10 节「模块 watch 行」「80-module-picker」

**Interfaces:**
- Consumes: 任务 1 的入口行为（没有全局兜底）
- Produces: 全部保留模块都 watch `checks/module-env.sh` 与自身实现；`80` 只 watch 入口、`module-env.sh` 与自己。

- [ ] **Step 1: 列出执行时的保留模块，与设计对一遍**

  `ls checks/verify.d/`，去掉 `20-`、`30-`、`40-`、`50-` 四个停用模块，与设计的 9 个（`10`、`25`、`26`、`60`、`65`、`70`、`75`、`80`、`90`）比较。不一致时记 Ruling：多出来的模块按同样规则补 watch 行；少掉的模块不动；`80` 的断言按保留模块名单动态核对，不用改。

- [ ] **Step 2: 写失败断言（`checks/verify.d/80-module-picker.sh`）**

  - 「改 module-env.sh」：取一次 `pick "checks/module-env.sh"` 的输出，`checks/verify.d/` 下每个保留模块的文件名都要在里面，4 个停用模块的文件名都不在。
  - 「改 70 的脚本」：`expect_pick "改 70 的脚本" "checks/verify.d/70-version-consistency.sh" "70-version-consistency.sh"`；`expect_not_pick "改 70 的脚本" "checks/verify.d/70-version-consistency.sh" "80-module-picker.sh" "65-skill-up-check.sh"`。

- [ ] **Step 3: 跑 `bash checks/verify.d/80-module-picker.sh`，确认失败**

  Expected: 退出码非 0；有「改 module-env.sh：没挑中 10-session-start.sh」与「改 70 的脚本：不该挑 80-module-picker.sh 却挑了」。

- [ ] **Step 4: 改 watch 行**

  - `80` 的整行换成 `# watch: checks/verify.sh checks/module-env.sh checks/verify.d/80-module-picker.sh`；头注释第 9–10 行改成说明「本模块 watch 入口、`module-env.sh` 与自身实现：改入口或改本模块都会挑中它，改其它模块不会连带挑中它」。
  - 其余保留模块：在现有 `# watch:` 行末追加 ` checks/verify.d/<模块文件名> checks/module-env.sh`；`65` 再追加 ` plugin/hooks/run-hook.cmd`。

- [ ] **Step 5: 跑 `bash checks/verify.d/80-module-picker.sh`，确认通过**

  Expected: 退出码 0。

- [ ] **Step 6: 手工验三条**

  ```bash
  printf 'checks/verify.d/70-version-consistency.sh\n' > .tmp/verify-speedup/list-70.txt
  printf 'checks/module-env.sh\n' > .tmp/verify-speedup/list-env.txt
  printf 'checks/verify.sh\n' > .tmp/verify-speedup/list-entry.txt
  VERIFY_CHANGED_FROM=.tmp/verify-speedup/list-70.txt bash checks/verify.sh --changed --list
  VERIFY_CHANGED_FROM=.tmp/verify-speedup/list-env.txt bash checks/verify.sh --changed --list
  VERIFY_CHANGED_FROM=.tmp/verify-speedup/list-entry.txt bash checks/verify.sh --changed --list
  ```

  Expected: 第一条只有 `70-version-consistency.sh`；第二条是全部保留模块；第三条只有 `80-module-picker.sh`。

- [ ] **Step 7: 提交**

  ```bash
  git add -- checks/verify.d/
  git commit -m "feat(verify): 补齐各模块 watch 声明并收窄 80" -- checks/verify.d/
  ```

### Task 3: 65 内部并行

**Files:**
- Modify: `checks/verify.d/65-skill-up-check.sh`
- Spec: `stage-design-4.md` 第 6、8、10、11 节

**Interfaces:**
- Consumes: `module-env.sh` 的 `fail`；模块内现有的 `fixture`、`_capture`、`run_check`、`run_wrapped`、`assert_out`
- Produces: 只改断言的执行容器。对外的输出与失败计数不变，`module-env.sh` 的退出处理照旧写结果文件。

- [ ] **Step 1: 留底**

  ```bash
  mkdir -p .tmp/verify-speedup
  grep -o 'name="[^"]*"' checks/verify.d/65-skill-up-check.sh > .tmp/verify-speedup/65-names-before.txt
  time bash checks/verify.d/65-skill-up-check.sh
  ```

  Expected: 退出码 0；记下耗时。

- [ ] **Step 2: 改结构**

  - 主 shell：`fx_base="$fx"`，定义 `worker_a`、`worker_b`、`worker_c`。分组按设计第 10 节：worker A 是放行与切词 31 条，worker B 是版本核对 24 条，worker C 是特殊夹具与包装 4 条。每个函数里 `fx="$fx_base/<组名>"`、`mkdir -p "$fx"`、`fails=0`，跑完把 `fails` 写进 `$fx_base/<组名>.fails`。
  - 主 shell 用一个循环 `( worker_x ) &` 启动三个并记下 PID，然后跑现有的串行块（`compat.env` 格式、认命令单测、已知边界、`main-尾部空参数不丢`、`config_dir`、`json_unescape`，用顶层 `$fx`），最后 `wait` 三个 PID，读三份失败数文件累加到 `fails`；文件缺失或内容不是整数时 `fail "<组名> 未正常结束"`。
  - worker 内不调用 `scratch_dir`、`scratch_file`。

- [ ] **Step 3: 验断言没少**

  `grep -o 'name="[^"]*"' checks/verify.d/65-skill-up-check.sh | diff - .tmp/verify-speedup/65-names-before.txt`

  Expected: 无输出。

- [ ] **Step 4: 跑 `time bash checks/verify.d/65-skill-up-check.sh`**

  Expected: 退出码 0，无 FAIL 行；耗时低于 Step 1 记下的数。

- [ ] **Step 5: 注入失败，验汇总**

  - 在 `worker_b` 末尾加一行 `fail "注入的失败"`，然后：

    ```bash
    mkdir -p .tmp/verify-speedup/rd
    VERIFY_RESULT_DIR=.tmp/verify-speedup/rd bash checks/verify.d/65-skill-up-check.sh
    cat .tmp/verify-speedup/rd/65-skill-up-check.sh.fails
    ```

    Expected: 退出码 1；stderr 有 `FAIL: 注入的失败`；结果文件是 `fails=1`。删掉注入的那行。

  - 在 `worker_c` 开头加一行 `exit 1`（不写失败数文件），同样跑一遍。

    Expected: 退出码 1；stderr 有 `FAIL: c 未正常结束`；结果文件是 `fails=1`。删掉注入的那行。

  - 删完注入后再跑一次 `bash checks/verify.d/65-skill-up-check.sh`。

    Expected: 退出码 0。

- [ ] **Step 6: 提交**

  ```bash
  git add -- checks/verify.d/65-skill-up-check.sh
  git commit -m "perf(verify): 65 的断言改为三组并行执行" -- checks/verify.d/65-skill-up-check.sh
  ```

### Task 4: 文档同步

**Files:**
- Modify: `README.md`、`CLAUDE.md`、`.githooks/pre-commit`（按执行时实际存在的句子）
- Spec: `stage-design-4.md` 第 10 节「文档同步」

**Interfaces:**
- Consumes: 任务 1–3 落定的入口行为
- Produces: 无代码接口。

- [ ] **Step 1: 定位要改的句子**

  `grep -n 'verify\.sh\|全量' README.md CLAUDE.md .githooks/pre-commit`

  设计按已提交的 main 写的目标是三处：README 的「校验脚本」一段（无参数跑全部保留的模块）；README 与 CLAUDE.md 里「不跑全量……全量与技能测试按需手动跑」；`.githooks/pre-commit` 第 5 行。执行时这些句子不在了（被别的会话删掉或搬走）：记 Ruling——搬到哪个文件就在那个文件里改；全仓库都找不到对无参数行为的描述时不新增描述，只在 `.scratch/verify-speedup/plan.md` 的阶段 4 记一句。

- [ ] **Step 2: 改**

  - 描述无参数行为的地方改成：「`bash checks/verify.sh`（无参数或带 `--changed`）只跑本次改动影响到的模块；`bash checks/verify.sh --list` 只列出会跑哪些模块、不真跑，单独使用等价于 `--list --changed`；`bash checks/verify.sh <子串>` 只跑文件名含该词的模块」。
  - 「不跑全量、也不跑 `tests/run.sh`——全量与技能测试按需手动跑」改成「不跑 `tests/run.sh`——技能测试按需手动跑」。

- [ ] **Step 3: 验**

  `grep -n '跑全部\|不挑、跑全部\|全量与技能测试' README.md CLAUDE.md .githooks/pre-commit`

  Expected: 无输出。

- [ ] **Step 4: 提交**

  ```bash
  git add -- README.md CLAUDE.md .githooks/pre-commit
  git commit -m "docs(verify): 同步入口无参数行为的描述" -- README.md CLAUDE.md .githooks/pre-commit
  ```

---

## 收尾

- [ ] 跑 `bash checks/verify.sh --changed`（改动都在工作区里）。Expected: 退出 0，打印「全部通过」。
- [ ] 按 `superpowers:executing-plans` 做最终评审：整支评审 → 修 Critical 与 Important（每个修复先写失败测试）→ minor 记进 ledger 并修掉。
- [ ] 合并与推送按用户决定；`plugin/` 无实际变动，不抬版本号。
