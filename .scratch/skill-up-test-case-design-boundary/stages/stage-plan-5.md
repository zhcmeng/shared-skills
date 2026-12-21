# 阶段 5：仓库配套（hook、检查与测试迁移）Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** 把 `skill-up-check` hook 的声明读取位置改到安装的 `skill-upper/compat.env` 并补上声明格式校验，让 `65-skill-up-check.sh`、`90-test-case-design.sh` 与提交前的检查链恢复通过；把 `tests/prepare-local/` 的测试随 `prepare-local.sh` 迁到 skill-up 仓库的 `skills/skill-upper/evals/` 并在那里跑通；把 skill-upper 打包成 zip 交用户同步到安装副本，用户告知结果后验收。

**Architecture:** 本仓库里改一处 hook 与两个检查模块；`skill-upper` 按 skill-up 安装器口径（排除 `evals/`）打成 zip 交用户自己覆盖安装副本、用户告知后验收；准备脚本的测试迁入 skill-up 仓库已有脚本测试目录，接入 `make test-plugin`，本仓库不再留该目录。提交分三笔（阶段 4 遗留的技能改动、阶段 5 的 hook/检查、阶段 5 的测试删除），最后单独提交 `.scratch` 文档。

**Tech Stack:** bash（hook、65/90 检查脚本；hook 只用 bash 内建、bash 3.2 兼容写法）、Python 3 标准库（测试迁移）、GNU `diff`、skill-up 仓库的 `Makefile`、git。

**Spec:** [stage-design-5.md](stage-design-5.md)；它开头引用的 [architecture-design.md](../architecture-design.md)、[high-level-design.md](../high-level-design.md)、[requirements.md](../requirements.md) 与仓库根 `GLOSSARY.md` 一并读。

## Global Constraints

- 本仓库留在 `main` 分支工作，不 `git switch` / `git checkout` 切分支；`C:\Study\skill-up` 的改动（`skills/skill-upper/evals/` 下四个测试文件、`Makefile`）**只改工作区，不提交不推送**；本仓库只提交任务里列出的路径，提交用 `git commit -m "..." -- <路径>`。
- 提交信息用中文，不加任何 AI 署名行（`Co-Authored-By:`、「Generated with Claude Code」这类一律不写）；不使用 `--no-verify`。
- 修改文件用 Read/Edit/Write；删除文件用 `rm`；命令里的路径写全（绝对路径）；临时产物放 `C:/Study/shared-skills/.tmp/` 下，做完删掉。
- hook 只用 bash 内建命令，不依赖外部命令；任何异常静默退出、不阻塞会话，stderr 始终为空；末尾 `main "$@" || true`、`main` 用 `return` 不用 `exit`；不用关联数组、`mapfile`、`${var,,}`，正则放变量里再比（bash 3.2 兼容）。
- `compat.env` 声明值必须是 `数字.数字.数字`（`^[0-9]+\.[0-9]+\.[0-9]+$`，无 `v` 前缀）；`#` 注释与空行跳过，去行尾 CR 与外层成对引号；去掉引号后为空按读不到；遇到第一条 `skill_up_cli=` 就判定，不再看后面的行。
- `skill_dir` 取值：`$CLAUDE_CONFIG_DIR/skills/skill-upper`（`CLAUDE_CONFIG_DIR` 非空），否则 `$HOME/.claude/skills/skill-upper`（`HOME` 非空），都空退字面 `~/.claude/skills/skill-upper`。
- hook 文案里的 `test-case-design` 全部换成 `skill-upper`；不再出现插件内 `skills/test-case-design/compat.env` 的指路。
- 技能目录缺时只报「技能目录缺」一条（含安装命令），不叠加「读不到声明」；技能目录在、声明读不到与声明格式不对各报一条，且都在命令问题之后记（与原实现的记录顺序一致）。
- `65-skill-up-check.sh` 的断言不依赖开发机上装没装 `skill-upper`、装的是哪一版；夹具全在临时目录。不写本机绝对路径进 hook 功能代码。
- 迁移后的测试不依赖 shared-skills 仓库的任何文件（不读它的 `evals/`、版本号、`checks/verify.sh`、`git ls-files`）；按平台分支（Windows 与 POSIX）；找不到 `skill-up` 命令时只跳过 `validate` 相关断言并打印跳过原因，不算失败。
- 安装副本同步由用户自己做：我方只把 `C:/Study/skill-up/skills/skill-upper/` 除 `evals/` 外的文件打成 zip（顶层 `skill-upper/`，放 `C:/Study/shared-skills/.tmp/skill-upper-pack/`），不自己解压、不改 `~/.claude/skills/skill-upper` 与 `~/.agents/skills/` 下的文件；验收在用户告知操作结果后进行，核对内容一致、无 `evals/`、`compat.env` 就位，并如实记录链接状态。
- 不抬插件版本号（阶段 7）；不改 `plugin/hooks/hooks.json`、`checks/verify.sh`、`checks/module-env.sh`、其它 `verify.d/` 模块、`evals/`、`plugin/skills/`、`plugin/skills/numbering-manager/`、`GLOSSARY.md`。
- 落定事实照 Spec：不自行加需求；`requirements.md`「测试与检查」已按用户批准更新（见 Spec constraints 的「要回需求环节改的一处」）。

## Review Focus

1. **技能目录缺与缺声明的组合**：技能目录缺时只报「技能目录缺」一条，不叠加「读不到声明」；命令缺且声明读到时用带 `SKILL_UP_VERSION=<声明>` 的安装命令，命令缺且声明读不到时用不带版本的安装命令，不出现 `SKILL_UP_VERSION= curl` 空版本。Task 1 的「技能目录缺」「缺命令且声明缺」用例覆盖。
2. **`CLAUDE_CONFIG_DIR` 优先、不退回 HOME**：设了 `CLAUDE_CONFIG_DIR` 后只读其下 `skills/skill-upper`；其下没有 `skill-upper` 时即便 HOME 下有，也按该路径报安装提示；其下有声明时取值以它为准（HOME 下另放一份不同的声明作对照）。Task 1 新增的三条 `CLAUDE_CONFIG_DIR` 用例覆盖。
3. **声明格式不对的 deny**：`skill_up_cli=abc`、`0.16`、`v0.16.0` 被拦且文案点名 `compat.env` 与 `数字.数字.数字`，不嵌原始值；带引号与带 CR 的合法值照旧放行。Task 1 新增的三条格式用例与「声明带 CR-拦住」覆盖。
4. **迁到 Linux CI 的测试**：绝对路径断言、反斜杠与 MSYS 写法用例按平台分支，POSIX 分支不拿 `root_norm[0]` 拼盘符；`skill-up` 命令缺时 `validate` 不跑、测试仍过；不读 shared-skills 的 `evals/` 与仓库文件。Task 2 的 `assert_absolute_skill_paths`、TC-31、TC-43、TC-21／25／26、TC-55／56／57 与 `skill_up()` 覆盖。
5. **安装副本的覆盖与残留文件**：zip 恰好含源码除 `evals/` 外的全部文件、不含 `evals/`；用户解压覆盖后副本与源码除 `evals/` 外一致、没有源码没有的旧文件，`compat.env` 有 `skill_up_cli=0.17.0`，`~/.claude/skills/skill-upper` 的链接状态如实记录。Task 3 Step 1 的 zip 条目清单与 Step 3 的 `diff -rq -x evals`、`test -d .../evals`、`grep`、`test -L`／`readlink` 覆盖。

---

## File Structure

本仓库（`C:\Study\shared-skills`）：

- `plugin/hooks/skill-up-check`：声明读取改到安装的 `skill-upper` 目录、格式校验、删插件根计算与多份声明分支、文案改 `skill-upper`（Task 1）。
- `checks/verify.d/65-skill-up-check.sh`：夹具、断言、新增用例、watch 声明（Task 1）。
- `checks/verify.d/90-test-case-design.sh`：文件头注释去旧测试名与七份说法（Task 1）。
- `tests/prepare-local/`：四个 `.py` 与 `__pycache__` 删除（Task 2）。
- `.scratch/skill-up-test-case-design-boundary/`：`requirements.md`（已改）、`architecture-design.md`、`plan.md`、`stages/stage-design-4.md`、`stages/stage-plan-4.md`、`stages/stage-design-5.md`、`stages/stage-plan-5.md`（Task 4 提交）。

skill-up 仓库（`C:\Study\skill-up`，只改工作区）：

- `skills/skill-upper/evals/prepare_local_support.py`、`test_prepare_local.py`、`test_tp5_prepare_script.py`、`test_tp6_end_to_end.py`：从本仓库 `tests/prepare-local/` 迁入并改写（Task 2）。
- `Makefile`：`test-plugin` 加运行三份测试的三行（Task 2）。

安装副本（仓库外）：

- `~/.claude/skills/skill-upper/`（符号链接，实目录 `~/.agents/skills/skill-upper/`）：打包成 `.tmp/skill-upper-pack/skill-upper.zip`（除 `evals/` 外全部文件）交用户自己覆盖，用户告知后验收（Task 3）。

---

### Task 1: hook 读安装的 `skill-upper/compat.env`，65 与 90 跟改

**Files:**
- Modify: `C:/Study/shared-skills/plugin/hooks/skill-up-check`
- Modify: `C:/Study/shared-skills/checks/verify.d/65-skill-up-check.sh`
- Modify: `C:/Study/shared-skills/checks/verify.d/90-test-case-design.sh`
- Test: `C:/Study/shared-skills/checks/verify.d/65-skill-up-check.sh`（它自身即测试脚本）

**Interfaces:**
- Consumes: `<skill_dir>/compat.env`（安装的 `skill-upper` 目录里的一行 `skill_up_cli=数字.数字.数字`）；Claude Code PreToolUse stdin JSON；环境变量 `CLAUDE_CONFIG_DIR`、`HOME`、`PATH`。
- Produces: `declared_version <技能目录>` 返回 0（stdout 是值）／1（文件缺、无键或值空）／2（格式不对）；`msg_bad_declaration <技能目录>`（新增）；`msg_no_declaration <技能目录>`（带路径参数）；hook 输出形状与退出码 0 不变；65 夹具约定 `fixture <声明原值|缺> <技能目录: 在|缺>`（声明写到 `$fx/home/.claude/skills/skill-upper/compat.env`）。

- [ ] **Step 1: 先改 65 的夹具、断言与新增用例（测试先行）**

Read `C:/Study/shared-skills/checks/verify.d/65-skill-up-check.sh`，按下表改：

1. 第 1–3 行说明注释在第二行后插入一行：`# 声明写在假 HOME 的 .claude/skills/skill-upper/compat.env；CLAUDE_CONFIG_DIR 的用例另放一份。`
2. 第 4 行 watch 声明改为：
   ```
   # watch: plugin/hooks/skill-up-check plugin/hooks/hooks.json plugin/hooks/run-hook.cmd checks/verify.d/65-skill-up-check.sh checks/module-env.sh
   ```
3. `fixture()` 改为：
   - 清理行加入 `"${fx:?}/config"`（`rm -rf "${fx:?}/plugin" "${fx:?}/bin" "${fx:?}/empty" "${fx:?}/home" "${fx:?}/config"`）。
   - `mkdir -p "$fx/plugin/hooks" "$fx/bin" "$fx/empty" "$fx/home/.claude/skills"`（去掉 `$fx/plugin/skills/test-case-design`）。
   - 原两行 `[ "$2" = "在" ] && mkdir -p ...` 与 `[ "$1" != "缺" ] && printf ... > "$fx/plugin/skills/test-case-design/compat.env"` 换成：
     ```sh
     if [ "$2" = "在" ]; then
         mkdir -p "$fx/home/.claude/skills/skill-upper"
         [ "$1" != "缺" ] && printf 'skill_up_cli=%s\n' "$1" > "$fx/home/.claude/skills/skill-upper/compat.env"
     fi
     ```
   - 其余（假 `skill-up` 生成、`chmod`、`return 0`）不动。
4. 删第 94–95 行的仓库内 `compat.env` 格式 grep 两行（`grep -qE '^skill_up_cli=...' "${PLUGIN_DIR}/skills/test-case-design/compat.env"` 与下一行 `|| fail ...`）。
5. 删 source 副本后的三行注释「# source 之后 $0 还是本模块脚本，脚本自己算出来的 PLUGIN_ROOT 落在 checks/ 上，不是插件根。」及 `unset PLUGIN_ROOT`；保留 `fixture 0.16.0 在`、`. "$fx/plugin/hooks/skill-up-check" </dev/null`。
6. 删「多份声明-拦住」整段（原第 267–274 行：注释、`name="多份声明-拦住"`、`fixture 0.16.0 在`、`mkdir -p "$fx/plugin/skills/a-skill"`、`printf ... a-skill/compat.env`、`run_check ...`、`assert_out deny 读不到 a-skill/compat.env test-case-design/compat.env`）。在该位置换成三条格式不对用例：
   ```sh
   # 声明格式不对：值不是三段数字，按「声明格式不对」拦，文案点名 compat.env 与合法形式。
   name="声明格式不对-字母";       fixture abc 在;      run_check "$(ev 'skill-up run x')" "$fx/bin" FAKE_SKILL_UP_OUT='skill-up version 0.16.0'; assert_out deny compat.env 数字.数字.数字
   name="声明格式不对-两段";       fixture 0.16 在;     run_check "$(ev 'skill-up run x')" "$fx/bin" FAKE_SKILL_UP_OUT='skill-up version 0.16.0'; assert_out deny compat.env 数字.数字.数字
   name="声明格式不对-带 v 前缀";  fixture v0.16.0 在;  run_check "$(ev 'skill-up run x')" "$fx/bin" FAKE_SKILL_UP_OUT='skill-up version 0.16.0'; assert_out deny compat.env 数字.数字.数字
   ```
7. 三处直接写声明的用例（带 CR 行尾、声明为空、声明只有引号）把目标路径 `"$fx/plugin/skills/test-case-design/compat.env"` 改成 `"$fx/home/.claude/skills/skill-upper/compat.env"`（这三处前面都已 `fixture ... 在`，目录在；把 `printf ... > "$fx/plugin/..."` 换成该路径即可）。
8. 「技能目录缺」用例（`name="技能目录缺"; fixture 0.16.0 缺; ...`）在 `assert_out deny skill-upper codeload.github.com/alibaba/skill-up` 后加：
   ```sh
   case "$out" in
       *读不到*) fail "$name：技能目录缺时不该再报读不到声明" ;;
   esac
   ```
9. 「旧且技能目录缺」用例的断言改为：`assert_out deny skill-upper codeload.github.com/alibaba/skill-up`（目录缺时不读声明，不提 0.14.0）。
10. 在 `worker_c` 的「配置目录为空-拦住」段之后加入三条 `CLAUDE_CONFIG_DIR` 用例（每段先 `fixture` 再写 `$fx/config/skills/skill-upper/compat.env`）：
    ```sh
    # 声明在 CLAUDE_CONFIG_DIR 下：优先于 HOME 下的声明（HOME 下放 0.15.0 作对照）。
    name="CLAUDE_CONFIG_DIR-放行"
    fixture 0.15.0 在
    mkdir -p "$fx/config/skills/skill-upper"
    printf 'skill_up_cli=0.16.0\n' > "$fx/config/skills/skill-upper/compat.env"
    run_check "$(ev 'skill-up run x')" "$fx/bin" FAKE_SKILL_UP_OUT='skill-up version 0.16.0' "CLAUDE_CONFIG_DIR=$fx/config"
    assert_out empty

    name="CLAUDE_CONFIG_DIR-版本旧"
    fixture 0.15.0 在
    mkdir -p "$fx/config/skills/skill-upper"
    printf 'skill_up_cli=0.16.0\n' > "$fx/config/skills/skill-upper/compat.env"
    run_check "$(ev 'skill-up run x')" "$fx/bin" FAKE_SKILL_UP_OUT='skill-up version 0.14.0' "CLAUDE_CONFIG_DIR=$fx/config"
    assert_out deny 0.14.0 0.16.0

    # CLAUDE_CONFIG_DIR 下没有 skill-upper：报那里的安装提示，不退回 HOME 下那份。
    name="CLAUDE_CONFIG_DIR-技能目录缺"
    fixture 0.16.0 在
    run_check "$(ev 'skill-up run x')" "$fx/bin" FAKE_SKILL_UP_OUT='skill-up version 0.16.0' "CLAUDE_CONFIG_DIR=$fx/config"
    assert_out deny "$fx/config/skills/skill-upper" skill-upper
    ```
11. 其余用例与 `assert_out`、`run_check`、`run_wrapped`、worker 汇总逻辑不动。

- [ ] **Step 2: 跑 65，确认改后的测试先失败**

Run: `bash C:/Study/shared-skills/checks/verify.d/65-skill-up-check.sh`
Expected: 退出码 1，输出含多条 `FAIL:`（旧 hook 从插件目录读不到声明，期望放行／警告／旧版本文案的用例失败，例如 `相等-静默`、`CLAUDE_CONFIG_DIR-放行`、`声明格式不对-字母`）；`放行-无关命令` 这类不触发版本检查的用例仍通过。

- [ ] **Step 3: 改 `plugin/hooks/skill-up-check`**

Read `C:/Study/shared-skills/plugin/hooks/skill-up-check`，按下列改：

1. 第 2–3 行头部注释改为：
   ```
   # PreToolUse hook：模型调用 skill-up 之前，核对本机 skill-up 的版本与安装的 skill-upper
   # 声明的配套版本（见 <配置目录>/skills/skill-upper/compat.env）。
   ```
2. 删第 12–24 行（「# 插件根：脚本住在 hooks/ 下……」注释块与 `SCRIPT_DIR`、`PLUGIN_ROOT` 计算的四行）；保留第 9–10 行的 bash 3.2 注释与空行，下接 `# 配置目录：` 段。
3. 删 `compat_env_list` 整个函数（原第 285–296 行及上面的说明注释）。
4. 改写 `declared_version`（原第 298–331 行）为 `declared_version <技能目录>`，返回与顺序按 Spec 判据 10 A：
   - `<技能目录>/compat.env` 不是普通文件 → 返回 1；
   - 逐行读（`while IFS= read -r line || [ -n "$line" ]`），`line="${line%$'\r'}"`，跳过 `#` 开头与空行；
   - 遇到第一条 `skill_up_cli=*` 行：去掉值外层成对的单引号或双引号；空 → 返回 1；不匹配 `re='^[0-9]+\.[0-9]+\.[0-9]+$'`（`[[ $val =~ $re ]]`）→ 返回 2；匹配则 `printf '%s' "$val"` 并返回 0；
   - 读完没有该键 → 返回 1。
   - 函数内不再遍历多份声明、不再有返回 2 表示多份的注释。
5. 文案函数：
   - `msg_missing_cmd`：`test-case-design 按 %s 写` → `skill-upper 按 %s 写`（其余不动）。
   - `msg_missing_cmd_undeclared`：第三行改为 `'另外读不到 skill-upper 声明的配套版本，装哪个版本请照 skill-upper 里写的配套版本。'`；其余行不动。
   - `msg_no_declaration` 改为带参数：
     ```sh
     msg_no_declaration() {
         printf '读不到 skill-upper 的配套版本声明（%s/compat.env 缺可用的 skill_up_cli），没法确认本机版本，这次没跑。\n装好或更新 skill-upper 后再跑。\n' "$1"
     }
     ```
   - 新增 `msg_bad_declaration`：
     ```sh
     msg_bad_declaration() {
         printf '%s/compat.env 里的 skill_up_cli 不是「数字.数字.数字」形式（如 0.17.0），没法确认本机版本，这次没跑。\n照 skill-upper 自带的 compat.env 改对后再跑。\n' "$1"
     }
     ```
   - `msg_outdated`：`test-case-design 按 %s 写` → `skill-upper 按 %s 写`。
   - `msg_newer`：`test-case-design 按 %s 写` → `skill-upper 按 %s 写`。
   - `msg_missing_skill`、`msg_bad_version` 不动。
6. `main` 中按 Spec 判据 10 A 第 4–9 步改（保留原记录顺序：目录缺 → 命令 → 声明问题 → 版本比较）：
   - 声明读取前加 `local skill_dir_ok=1`（与既有 `local` 声明一起写；不用 `local -a`）。
   - `[ -d "$skill_dir" ]` 为假时置 `skill_dir_ok=0` 并 `problems+=("$(msg_missing_skill "$skill_dir")")`。
   - 只在 `skill_dir_ok` 为 1 时读声明：`declared="$(declared_version "$skill_dir")" || decl_rc=$?`，`[ "$decl_rc" -eq 0 ] && have_declared=1`；否则不调 `declared_version`。
   - 命令检查（`command -v skill-up` 与 `msg_missing_cmd`／`msg_missing_cmd_undeclared`、`skill_up_raw`、`parse_version`、`msg_bad_version`）不变。
   - 命令检查之后：`if [ "$skill_dir_ok" -eq 1 ] && [ "$have_declared" -ne 1 ]; then` 若 `[ "$decl_rc" -eq 2 ]` 则 `problems+=("$(msg_bad_declaration "$skill_dir")")`，否则 `problems+=("$(msg_no_declaration "$skill_dir")")`；`fi`。
   - 删原 `[ "$have_declared" -eq 1 ] || problems+=("$(msg_no_declaration)")` 与 `[ "$decl_rc" -ne 2 ] || problems+=("找到多份声明文件……")` 两行。
   - 版本比较条件（`[ -n "$ver" ] && [ "$have_declared" -eq 1 ]`）、问题合并、`emit_deny`／`emit_warn`、`return 0` 不变。

- [ ] **Step 4: 跑 65，确认通过**

Run: `bash C:/Study/shared-skills/checks/verify.d/65-skill-up-check.sh`
Expected: 退出码 0，无 `FAIL:` 行。

- [ ] **Step 5: 改 90 的文件头注释**

Read `C:/Study/shared-skills/checks/verify.d/90-test-case-design.sh` 第 8–12 行，把：
```
# **不查 evals/ 下的产出**：仓库里不留存量产出（2026-10-02 起，老的几套已删）。
# 留着那段的话，一份产出都扫不到时它会以「这条链子没有可检查的东西」失败——
# 而那不是错，是仓库里本来就没有。真产出上跑两个检查器这一面由技能自己的测试
# 盖着：test_example 把范本拆成七份喂 check_docs，test_check_landing 在临时目录上
# 造整套产出跑真命令行。
```
换成：
```
# **不查 evals/ 下的产出**：仓库里不留存量产出（2026-10-02 起，老的几套已删）。
# 留着那段的话，一份产出都扫不到时它会以「这条链子没有可检查的东西」失败——
# 而那不是错，是仓库里本来就没有。真产出上跑检查器这一面由技能自己的测试
# 盖着：test_example 用六份范本跑 check_docs；落地方案自检与编号校验在编号技能
# 与 test_check_docs 里。
```
其余行（watch 声明、测试循环、`evals/` 段、插件目录卫生检查、产出与配置配对检查）不动。

- [ ] **Step 6: 跑 90 与提交前钩子的检查链**

Run: `bash C:/Study/shared-skills/checks/verify.d/90-test-case-design.sh`
Expected: 退出码 0，无 `FAIL:` 行。

Run: `bash C:/Study/shared-skills/checks/verify.sh .sh`
Expected: 退出码 0，输出无 `FAIL`。

- [ ] **Step 7: 提交阶段 4 遗留的技能改动**

阶段 4 的改动一直在暂存区（`plugin/skills/test-case-design` 与 `tests/test-case-design`）。按路径提交这两处，不带 `.scratch` 与本阶段其它路径：

```bash
git -C C:/Study/shared-skills add -A plugin/skills/test-case-design tests/test-case-design
git -C C:/Study/shared-skills commit -m "refactor(test-case-design): 收缩为只出六份测评方案，资产与落成说明迁往 skill-upper" -m "删第七份与落成、跑测相关说明和脚本；新增 numbering.json，编号检查改调 numbering-manager；check_landing、issue_ids、compat.env 与相关测试删去，能力归编号技能与 skill-upper。" -- plugin/skills/test-case-design tests/test-case-design
```
Expected: 提交成功（pre-commit 钩子跑检查并通过），不受 `--no-verify` 影响；若钩子报 FAIL，停下查原因，不绕过。

- [ ] **Step 8: 提交 hook 与检查脚本改动**

```bash
git -C C:/Study/shared-skills add plugin/hooks/skill-up-check checks/verify.d/65-skill-up-check.sh checks/verify.d/90-test-case-design.sh
git -C C:/Study/shared-skills commit -m "fix(skill-up-check): 从安装的 skill-upper 读版本声明并校验格式" -m "hook 改为读配置目录下 skills/skill-upper/compat.env，新增声明格式不对的 deny；文案改指 skill-upper；65 夹具与用例、90 注释同步改。" -- plugin/hooks/skill-up-check checks/verify.d/65-skill-up-check.sh checks/verify.d/90-test-case-design.sh
```
Expected: 提交成功。

---

### Task 2: 迁移 `tests/prepare-local/` 到 skill-up 仓库 `skills/skill-upper/evals/`

**Files:**
- Create: `C:/Study/skill-up/skills/skill-upper/evals/prepare_local_support.py`、`test_prepare_local.py`、`test_tp5_prepare_script.py`、`test_tp6_end_to_end.py`
- Modify: `C:/Study/skill-up/Makefile`
- Delete: `C:/Study/shared-skills/tests/prepare-local/`（四个 `.py` 与 `__pycache__`）

**Interfaces:**
- Consumes: `C:/Study/skill-up/skills/skill-upper/scripts/prepare-local.sh`（用法 `bash scripts/prepare-local.sh <eval.yaml> [<eval.yaml> ...]`，从技能根运行）；`C:/Study/skill-up/skills/skill-upper/references/skill-up-design.md`（含 `from the skill root`、`<config name>.local.yaml`、`same directory`、`not committed` 字样）；`skill-up` CLI 的 `validate` 命令（可选，缺时跳过 validate 相关断言）。
- Produces: 三个测试入口（`python <文件>`，退出码 0 全过／1 有失败，输出 `[通过]`／`[失败]` 行与 `全部通过（N 例）`）；`Makefile` `test-plugin` 里三行运行命令。

- [ ] **Step 1: 把四个文件复制到 skill-up 仓库**

```bash
cp C:/Study/shared-skills/tests/prepare-local/prepare_local_support.py C:/Study/shared-skills/tests/prepare-local/test_prepare_local.py C:/Study/shared-skills/tests/prepare-local/test_tp5_prepare_script.py C:/Study/shared-skills/tests/prepare-local/test_tp6_end_to_end.py C:/Study/skill-up/skills/skill-upper/evals/
```
Run: `ls C:/Study/skill-up/skills/skill-upper/evals/`
Expected: 列出 `prepare_local_support.py`、`test_prepare_local.py`、`test_tp5_prepare_script.py`、`test_tp6_end_to_end.py`（与原有 `test_regression_scripts.py`、`eval.yaml` 等并列）。

- [ ] **Step 2: 改 `test_prepare_local.py` 的路径常量与工具函数**

Read `C:/Study/skill-up/skills/skill-upper/evals/test_prepare_local.py`，改：

1. 顶部常量（原 `REPO = Path(__file__).resolve().parents[2]`、`SKILL_ROOT = REPO / "plugin" / "skills" / "test-case-design"`、`EXPLANATION = SKILL_ROOT / "references" / "评测方案" / "skill-up" / "方案说明.md"`）改为：
   ```python
   REPO = Path(__file__).resolve().parents[3]
   SKILL_ROOT = Path(__file__).resolve().parents[1]
   EXPLANATION = SKILL_ROOT / "references" / "skill-up-design.md"
   ```
   （文件在 `skills/skill-upper/evals/`：parents[0] 是 evals、[1] 是 skill-upper、[2] 是 skills、[3] 是 skill-up 仓库根。）
2. `skill_up()` 的 `extra` 列表最前加两条：`str(REPO / "bin" / "skill-up.exe")`、`str(REPO / "bin" / "skill-up")`（定位顺序：仓库内 `bin/skill-up` → `PATH`（`_find_tool` 先查 `shutil.which`）→ 用户目录 `~/.local/bin/skill-up(.exe)`）。实现保持用 `_find_tool`，找不到时仍抛 `RuntimeError`。
3. 删 `copy_worktree` 与 `disabled_modules` 两个函数（不再有使用者）。
4. `usage_relpath()`、`norm_path()`、`env_with()`、`run_cmd()`、`call_script()`、`real_temp_base()`、`scratch()`、`write_*`、`assert_skill_paths` 保持不动。
5. 在 `write_data9` 附近加一份最小合法评测配置的夹具（供 TC-21/25/26 与 tp6 用；已用 `skill-up validate` 实测通过）：
   ```python
   PLACEHOLDER_EVAL = (
       "schema_version: v1alpha1\n\n"
       "environment:\n  type: none\n\n"
       "skills:\n"
       "  - source: local_path\n    path: \"@USERPROFILE@/skills/alpha\"\n"
       "  - source: local_path\n    path: \"@USERPROFILE@/skills/beta\"\n"
       "  - source: local_path\n    path: \"@USERPROFILE@/skills/gamma\"\n"
       "  - source: local_path\n    path: \"@USERPROFILE@/skills/delta\"\n\n"
       "engine:\n  name: claude_code\n  model:\n    provider: anthropic\n    name: sonnet\n\n"
       "cases:\n  files:\n    - evals/cases/smoke.yaml\n"
   )
   SMOKE_CASE = "id: smoke\ntitle: smoke\ninput:\n  prompt: hi\n"


   def write_placeholder_eval(directory):
       """在 directory 下铺一份能通过 skill-up validate 的配置与四个技能目录，返回 (eval.yaml, 用户根)。"""
       directory = Path(directory)
       write_text(directory / "evals" / "eval.yaml", PLACEHOLDER_EVAL)
       write_text(directory / "evals" / "cases" / "smoke.yaml", SMOKE_CASE)
       root = directory / "root"
       write_data9(root)
       return directory / "evals" / "eval.yaml", root
   ```

- [ ] **Step 3: 改 `prepare_local_support.py` 的绝对路径断言**

Read `C:/Study/skill-up/skills/skill-upper/evals/prepare_local_support.py`，改 `assert_absolute_skill_paths(data, root_norm)`：

```python
def assert_absolute_skill_paths(data, root_norm):
    paths = expected_skill_paths(root_norm)
    absolute = r"^[A-Za-z]:/" if os.name == "nt" else r"^/"
    for path in paths:
        assert path in data, "缺少替换后的技能路径 %s" % path
        assert re.match(absolute, path), "技能路径不是绝对路径：%s" % path
        assert "//" not in path, "技能路径里有重复斜杠：%s" % path
        assert not path.endswith("/"), "技能路径不该以斜杠结尾：%s" % path
```
删第 32 行 `copy_worktree = base.copy_worktree` 的导出；在 `import test_prepare_local as base` 之后加四行转出：`write_placeholder_eval = base.write_placeholder_eval`、`PLACEHOLDER_EVAL = base.PLACEHOLDER_EVAL`、`SMOKE_CASE = base.SMOKE_CASE`、`assert_skill_paths = base.assert_skill_paths`。其余（`DATA22` 等数据、`write_data23`、`expected_skill_paths`、`copy_data23`、`run_suite`）不动。

- [ ] **Step 4: 改 `test_prepare_local.py` 的用例**

在 `C:/Study/skill-up/skills/skill-upper/evals/test_prepare_local.py` 中：

1. 删三个函数与它们在 `TESTS` 里的条目：`version_numbers_consistent`（TC-18）、`placeholder_config_validates`（TC-19）、`full_repo_verify_passes`（TC-20）。（`placeholder_config_validates` 用 shared-skills 的 `evals/coding-workflow-rules/eval.yaml`；`version_numbers_consistent` 读 shared-skills 的 `plugin.json`／`marketplace.json`；`full_repo_verify_passes` 跑 shared-skills 的 `checks/verify.sh`——它们不是 `prepare-local.sh` 的行为。）
2. `script_location_usage_hint`（TC-15）：删掉 `git_rel`、`git ls-files -s`、`lines[0].startswith("100644 ")` 这四行断言；其余断言保留（文件存在、可读、无参数退出 2、stdout 空、stderr 首行以 `用法: bash ` 开头、首词等于 `usage_relpath()` 的返回、参数写法是一条或多条）。
3. `explanation_doc_new_usage`（TC-17）整段改为对新文档的断言：
   ```python
   def explanation_doc_new_usage():
       """TC-17：覆盖 TCOV-98、TCOV-99、TCOV-100、TCOV-101。"""
       rel = usage_relpath()
       text = EXPLANATION.read_text(encoding="utf-8")
       assert rel == "scripts/prepare-local.sh", rel
       assert (SKILL_ROOT / rel).is_file(), "文档写的相对路径在技能根下找不到脚本"
       assert "bash " + rel + " <eval.yaml>" in text, "文档没写以技能根为基准的命令"
       assert "skill root" in text, "文档没写从技能根运行"
       assert "<config name>.local.yaml" in text, "文档没写生成物文件名"
       assert "same directory" in text, "文档没写生成物在同目录"
       assert "not committed" in text, "文档没写本地配置不提交"
   ```
4. `user_dir_spelling_normalized`（TC-31）：按平台分支：
   ```python
   def user_dir_spelling_normalized():
       """TC-31：覆盖 TCOV-120。"""
       rel = usage_relpath()
       with scratch() as tmp:
           root = tmp / "root"
           write_data9(root)
           cfg = tmp / "sample.yaml"
           write_text(cfg, DATA10)
           root_norm = norm_path(root)
           if os.name == "nt":
               values = (root_norm.replace("/", "\\") + "\\", "/" + root_norm[0].lower() + root_norm[2:] + "/")
           else:
               values = (root_norm + "/", root_norm)
           local = tmp / "sample.local.yaml"
           for val in values:
               if local.exists():
                   local.unlink()
               env = env_with(USERPROFILE=val)
               rc, out, err = call_script(rel, [norm_path(cfg)], env=env)
               assert rc == 0, "USERPROFILE=%r 退出码 %s：%s %s" % (val, rc, out, err)
               assert local.is_file(), "USERPROFILE=%r 没有生成本地配置" % val
               text = assert_no_placeholder(local)
               assert_skill_paths(text, root_norm)
   ```
5. 重写 TC-21、TC-22、TC-23、TC-25、TC-26 为自建夹具（不复制仓库、不读 shared-skills 的 `evals/`）；用 Step 2 的 `write_placeholder_eval(tmp)` 得到 `(cfg, root)`，期望路径用本文件的 `assert_skill_paths(text, norm_path(root))`（DATA9 的 `root/skills/<name>` 四条）：
   - `root_invocation_generate_validate`（TC-21）：
     ```python
     def root_invocation_generate_validate():
         """TC-21：覆盖 TCOV-103、TCOV-107、TCOV-142。"""
         rel = usage_relpath()
         with scratch() as tmp:
             cfg, root = write_placeholder_eval(tmp)
             local = cfg.with_name("eval.local.yaml")
             before = cfg.read_bytes()
             env = env_with(USERPROFILE=norm_path(root))
             rel_arg = os.path.relpath(str(cfg), str(SKILL_ROOT)).replace("\\", "/")
             for arg in (rel_arg, norm_path(cfg)):
                 if local.exists():
                     local.unlink()
                 rc, out, err = call_script(rel, [arg], env=env)
                 assert rc == 0, "参数 %r 退出码 %s：%s %s" % (arg, rc, out, err)
                 assert ("已生成 " + norm_path(cfg.parent) + "/eval.local.yaml") in out.splitlines(), out
                 assert local.is_file(), "本地配置没有生成"
                 text = assert_no_placeholder(local)
                 assert_skill_paths(text, norm_path(root))
                 assert cfg.read_bytes() == before, "原评测配置被改动了"
             try:
                 cli = skill_up()
             except RuntimeError:
                 print("跳过：没找到 skill-up 命令，不跑 validate")
                 return
             rc, out, err = run_cmd([cli, "validate", norm_path(local)], cwd=SKILL_ROOT)
             assert rc == 0, (out, err)
             assert "valid" in out, "校验输出里没有 valid：%r %r" % (out, err)
     ```
     `rel_arg` 是相对 `SKILL_ROOT`（技能根）的路径（`call_script` 的默认 `cwd=SKILL_ROOT`）；本机 `tmp` 与仓库同在 `C:`、Linux 同在 `/` 下，`relpath` 不跨盘。
   - `root_invocation_unconverted_param`（TC-22）：保留原函数，删 `copy_worktree(copy)` 与 `copy_skill`；参数列表仍为 `("evals/coding-workflow-rules/eval.yaml", "../../evals/coding-workflow-rules/eval.yaml")`，在 `cwd=SKILL_ROOT` 下调用（这两个路径在 skill-up 仓库的技能根下都不是普通文件），断言与原来相同（rc 2、`prepare-local: ` 前缀、`不是普通文件`、err 含 arg、临时目录不出现 `.local.yaml`）。
   - `repo_root_verbatim_command_not_found`（TC-23）：不复制仓库；在临时目录建 `cfg, _root = write_placeholder_eval(tmp)`；`run_cmd([bash(), rel, norm_path(cfg)], cwd=REPO)`（`rel` 为 `scripts/prepare-local.sh`，在仓库根找不到），断言与原相同（rc 非 0、err 非空、含 rel、像是找不到文件、不出现 `.local.yaml`）。
   - `new_checkout_location_generate_validate`（TC-25）：`new_checkout = tmp / "new checkout"`；`cfg, root = write_placeholder_eval(new_checkout)`；`local = cfg.with_name("eval.local.yaml")`；`before = cfg.read_bytes()`；用相对技能根的路径参数 `os.path.relpath(str(cfg), str(SKILL_ROOT)).replace("\\", "/")` 调用 `call_script(rel, [arg], env=env_with(USERPROFILE=norm_path(root)))`；断言 rc 0、`local.is_file()`、`local.parent == cfg.parent`、`assert_no_placeholder(local)`、`assert_skill_paths(text, norm_path(root))`、`cfg.read_bytes() == before`、`norm_path(local).startswith(norm_path(new_checkout) + "/")`；`validate` 按 TC-21 的「找不到 `skill-up` 就跳过」处理。
   - `local_config_ignored_source_unchanged`（TC-26）：自建临时 git 仓库：`repo = tmp / "repo"`；`eval_dir = repo / "evals"`；向 `eval_dir / ".gitignore"` 写 `"*.local.yaml\n*.local.yaml.tmp.*\n"`；`cfg = eval_dir / "eval.yaml"` 写 `PLACEHOLDER_EVAL`；`eval_dir / "cases" / "smoke.yaml"` 写 `SMOKE_CASE`；`before = cfg.read_bytes()`；`root = repo / "root"` + `write_data9(root)`；`git init -q`、`git add -A`、`git commit -q -m baseline`（局部 `user.name`/`user.email`，照原测试写法）；用 `call_script(rel, [norm_path(cfg)], env=env_with(USERPROFILE=norm_path(root)))` 跑；断言 `git status --short` 不含 `eval.local.yaml`、`git check-ignore -v -- evals/eval.local.yaml` 退出 0 且输出含 `*.local.yaml`、`git show HEAD:evals/eval.yaml` 的字节等于 `before`。
6. `TESTS` 列表删掉 `("TC-18", ...)`、`("TC-19", ...)`、`("TC-20", ...)` 三行，其余保持（`test_prepare_local.py` 共 26 例）。
7. 文件头 docstring 保留用例来源编号，把「阶段 4 脚本批」「仓库工作树只读」等与 shared-skills 仓库相关的说法改成对 skill-up 仓库技能目录的说明（说明被测脚本是 `scripts/prepare-local.sh`、文档是 `references/skill-up-design.md`）。

- [ ] **Step 5: 改 `test_tp5_prepare_script.py` 的 Windows 专属用例**

Read `C:/Study/skill-up/skills/skill-upper/evals/test_tp5_prepare_script.py`：

1. `normalize_user_dir_spellings`（TC-43）：Windows 分支保留原写法（反斜杠、MSYS 小写盘符、大写盘符断言）；POSIX 分支（`os.name != "nt"`）只测：`USERPROFILE = root_norm + "/"` 与 `USERPROFILE = root_norm` 两种值都能生成、`assert_absolute_skill_paths` 通过、生成物里路径为 `root_norm + ...`（尾斜杠被去掉）。用 `if os.name == "nt": ... else: ...` 包住原 Windows 段并写 POSIX 段。
2. 其余函数（`generate_all_configs_on_valid_input` 等）不改；它们用的 `assert_absolute_skill_paths` 已在 Step 3 跨平台。

- [ ] **Step 6: 重写 `test_tp6_end_to_end.py` 的三个用例**

在 `C:/Study/skill-up/skills/skill-upper/evals/test_tp6_end_to_end.py` 中：

1. imports：删 `DATA22`、`copy_worktree`、`write_data23`、`import re`；补 `assert_skill_paths`、`write_placeholder_eval`（从 `prepare_local_support` 导入，后者在 Step 3 转出）；其余（`REPO`、`SKILL_ROOT`、`assert_no_placeholder`、`call_script`、`env_with`、`git`、`norm_path`、`run_cmd`、`run_suite`、`scratch`、`skill_up`、`usage_relpath`、`write_text`）保留。删辅助函数 `_placeholder_path_lines`（重写后不再用）。
2. `main_flow_generate_then_validate`（TC-55）整段重写为自建夹具：
   ```python
   def main_flow_generate_then_validate():
       """TC-55；TCOV-60；TM-7 主场景；ENV-8、ENV-9、ENV-10。"""
       rel = usage_relpath()
       with scratch() as tmp:
           cfg, root = write_placeholder_eval(tmp)
           local = cfg.with_name("eval.local.yaml")
           before = cfg.read_bytes()
           env = env_with(USERPROFILE=norm_path(root))
           rc, out, err = call_script(rel, [norm_path(cfg)], env=env)
           assert rc == 0, "在技能根目录执行准备脚本退出码 %s：%s %s" % (rc, out, err)
           assert local.is_file(), "没有在配置同目录生成本地配置"
           text = assert_no_placeholder(local)
           assert_skill_paths(text, norm_path(root))
           assert cfg.read_bytes() == before, "评测配置文件被改写了"
           try:
               cli = skill_up()
           except RuntimeError:
               print("跳过：没找到 skill-up 命令，不跑 validate")
               return
           rc, out, err = run_cmd([cli, "validate", norm_path(local)], cwd=REPO)
           assert rc == 0, "校验本地配置退出码 %s：%s %s" % (rc, out, err)
           assert "valid" in out, "校验输出里没有表明配置有效：%r %r" % (out, err)
   ```
   不再碰仓库里的 `eval.local.yaml`，不再 `finally` 恢复；`call_script` 默认 `cwd=SKILL_ROOT`。
3. `new_checkout_location`（TC-56）整段重写：
   ```python
   def new_checkout_location():
       """TC-56；TCOV-61；TM-7 备选场景 1；ENV-8、ENV-9、ENV-10、ENV-11。"""
       rel = usage_relpath()
       with scratch() as tmp:
           new_checkout = tmp / "new checkout"
           cfg, root = write_placeholder_eval(new_checkout)
           local = cfg.with_name("eval.local.yaml")
           before = cfg.read_bytes()
           arg = os.path.relpath(str(cfg), str(SKILL_ROOT)).replace("\\", "/")
           rc, out, err = call_script(rel, [arg], env=env_with(USERPROFILE=norm_path(root)))
           assert rc == 0, "新检出位置执行准备脚本退出码 %s：%s %s" % (rc, out, err)
           assert local.is_file(), "新检出位置没有生成本地配置"
           assert local.parent == cfg.parent, "本地配置没有落在新位置的评测材料目录"
           text = assert_no_placeholder(local)
           assert_skill_paths(text, norm_path(root))
           assert cfg.read_bytes() == before, "新位置的原评测配置被改写了"
           assert norm_path(local).startswith(norm_path(new_checkout) + "/"), (
               "本地配置不在新检出位置下"
           )
           try:
               cli = skill_up()
           except RuntimeError:
               print("跳过：没找到 skill-up 命令，不跑 validate")
               return
           rc, out, err = run_cmd([cli, "validate", norm_path(local)], cwd=REPO)
           assert rc == 0, "新位置本地配置校验退出码 %s：%s %s" % (rc, out, err)
           assert "valid" in out, "新位置校验输出里没有 valid：%r %r" % (out, err)
   ```
4. `local_config_not_in_version_control`（TC-57）整段重写为自建临时 git 仓库：
   ```python
   def local_config_not_in_version_control():
       """TC-57；TCOV-62；TM-7 备选场景 2；DATA-23；ENV-8。"""
       rel = usage_relpath()
       with scratch() as tmp:
           repo = tmp / "repo"
           eval_dir = repo / "evals"
           write_text(eval_dir / ".gitignore", "*.local.yaml\n*.local.yaml.tmp.*\n")
           cfg, root = write_placeholder_eval(repo)
           before = cfg.read_bytes()

           rc, out, err = run_cmd([git(), "-C", str(repo), "init", "-q"])
           assert rc == 0, (out, err)
           rc, out, err = run_cmd([git(), "-C", str(repo), "add", "-A"])
           assert rc == 0, (out, err)
           rc, out, err = run_cmd(
               [
                   git(), "-C", str(repo),
                   "-c", "user.name=prepare-local-test",
                   "-c", "user.email=test@example.invalid",
                   "commit", "-q", "-m", "baseline",
               ]
           )
           assert rc == 0, "基线提交失败：%s %s" % (out, err)

           rc, out, err = call_script(
               rel, [norm_path(cfg)], env=env_with(USERPROFILE=norm_path(root))
           )
           assert rc == 0, "准备脚本退出码 %s：%s %s" % (rc, out, err)
           local = eval_dir / "eval.local.yaml"
           assert local.is_file(), "没有生成 eval.local.yaml"
           assert_skill_paths(assert_no_placeholder(local), norm_path(root))

           rc, out, err = run_cmd([git(), "-C", str(repo), "status", "--short"])
           assert rc == 0, (out, err)
           assert "eval.local.yaml" not in out, (
               "git status --short 里出现了生成的本地配置：%r" % out
           )

           rc, out, err = run_cmd(
               [git(), "-C", str(repo), "check-ignore", "-v", "--", "evals/eval.local.yaml"]
           )
           assert rc == 0, "git check-ignore 退出码 %s：%s %s" % (rc, out, err)
           assert "*.local.yaml" in out, "check-ignore 输出里没有 .gitignore 规则：%r" % out

           rc, out, err = run_cmd([git(), "-C", str(repo), "show", "HEAD:evals/eval.yaml"])
           assert rc == 0, (out, err)
           assert out.encode("utf-8") == before, "源配置与基线提交不一致"
   ```
5. 文件 docstring 改去「阶段 4 脚本批」与对 shared-skills 仓库的依赖描述，说明被测脚本 `scripts/prepare-local.sh` 与文档 `references/skill-up-design.md` 在 skill-upper 技能目录内，三条用例各用自建临时目录。

- [ ] **Step 7: 跑三份迁移后的测试**

Run: `python -X utf8 C:/Study/skill-up/skills/skill-upper/evals/test_prepare_local.py`
Expected: 退出码 0，`全部通过（26 例）`。

Run: `python -X utf8 C:/Study/skill-up/skills/skill-upper/evals/test_tp5_prepare_script.py`
Expected: 退出码 0，`全部通过（18 例）`。

Run: `python -X utf8 C:/Study/skill-up/skills/skill-upper/evals/test_tp6_end_to_end.py`
Expected: 退出码 0，`全部通过（3 例）`（若本机无 `skill-up` 命令，validate 相关处打印跳过、用例仍通过）。

- [ ] **Step 8: 接入 skill-up 仓库的 `test-plugin` 并验证**

Read `C:/Study/skill-up/Makefile` 的 `test-plugin` 目标（原为三行：目标行、unittest discover、test_regression_scripts.py），在 `python3 skills/skill-upper/evals/test_regression_scripts.py` 后加三行同缩进（制表符）命令：
```
	python3 skills/skill-upper/evals/test_prepare_local.py
	python3 skills/skill-upper/evals/test_tp5_prepare_script.py
	python3 skills/skill-upper/evals/test_tp6_end_to_end.py
```

Run: `make -C C:/Study/skill-up test-plugin`
Expected: 退出码 0，三份迁移测试与原有 `test_regression_scripts.py`、codex 插件测试都通过。

- [ ] **Step 9: 删除本仓库的 `tests/prepare-local/` 并跑本仓库测试**

```bash
rm -rf C:/Study/shared-skills/tests/prepare-local
```
Run: `test ! -e C:/Study/shared-skills/tests/prepare-local && echo ok`
Expected: `ok`。

Run: `bash C:/Study/shared-skills/tests/run.sh`
Expected: 退出码 0，各门列出的 `test_*.py` 全为「通过」，末行 `全部通过`（不再有 `prepare-local` 一门；共 3 处移除后剩下的那些文件）。

- [ ] **Step 10: 提交本仓库的删除**

```bash
git -C C:/Study/shared-skills add -A tests/prepare-local
git -C C:/Study/shared-skills commit -m "test(prepare-local): 准备脚本测试随脚本迁往 skill-up 仓库" -m "四个测试文件改指 skills/skill-upper 下的脚本与文档，改自建夹具与跨平台断言，并入 skill-up 的 make test-plugin；本仓库不再保留该目录。" -- tests/prepare-local
```
Expected: 提交成功。

Run: `git -C C:/Study/skill-up status --short`
Expected: 列出 `Makefile` 的修改与 `skills/skill-upper/evals/` 下四个新文件（连同阶段 4 未提交的技能改动）；不提交、不推送。

---

### Task 3: 打包 `skill-upper` 为 zip 交用户同步安装副本，用户告知后验收

**Files:**
- Create（仓库外，临时产物）: `C:/Study/shared-skills/.tmp/skill-upper-pack/skill-upper.zip`（顶层目录 `skill-upper/`，内容为 `C:/Study/skill-up/skills/skill-upper/` 除 `evals/` 与 `__pycache__/` 外的全部文件；验收通过后删除该临时目录）
- 用户操作（不在本会话执行）: 解压 zip 覆盖安装副本 `~/.claude/skills/skill-upper/`（符号链接，实目录 `~/.agents/skills/skill-upper/`）

**Interfaces:**
- Consumes: `C:/Study/skill-up/skills/skill-upper/`（`SKILL.md`、`README.md`、`README.zh.md`、`compat.env`、`numbering.json`、`assets/`、`references/`、`scripts/`）；安装副本路径 `~/.claude/skills/skill-upper`。
- Produces: zip 交给用户；用户告知操作结果后，验收安装副本与源码除 `evals/` 外逐文件一致、没有源码没有的旧文件、不含 `evals/`、`compat.env` 提供 `skill_up_cli=0.17.0`；`~/.claude/skills/skill-upper` 的链接状态如实记录。

- [ ] **Step 1: 打包 zip**

```bash
mkdir -p C:/Study/shared-skills/.tmp/skill-upper-pack
python - <<'EOF'
import zipfile
from pathlib import Path

src = Path("C:/Study/skill-up/skills/skill-upper")
out = Path("C:/Study/shared-skills/.tmp/skill-upper-pack/skill-upper.zip")
skip = {"evals", "__pycache__"}
with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as z:
    for p in sorted(src.rglob("*")):
        rel = p.relative_to(src)
        if p.is_dir() or any(part in skip for part in rel.parts) or p.suffix == ".pyc":
            continue
        z.write(p, "skill-upper/" + rel.as_posix())
print(out)
EOF
```
Run: `python -c "import zipfile; print('\n'.join(zipfile.ZipFile('C:/Study/shared-skills/.tmp/skill-upper-pack/skill-upper.zip').namelist()))"`
Expected: 列出 `skill-upper/` 下所有文件（含 `skill-upper/SKILL.md`、`skill-upper/compat.env`、`skill-upper/scripts/prepare-local.sh` 等）；没有 `skill-upper/evals/` 开头的条目。

- [ ] **Step 2: 把 zip 路径告诉用户，停下等用户操作完成并告知结果**

向用户报告 zip 路径 `C:/Study/shared-skills/.tmp/skill-upper-pack/skill-upper.zip`，说明 zip 顶层是 `skill-upper/`、不含 `evals/`；用户自行解压覆盖安装副本后告知。本会话不执行解压、不改安装副本。

- [ ] **Step 3: 用户告知后验收**

Run: `diff -rq -x evals C:/Study/skill-up/skills/skill-upper "$HOME/.claude/skills/skill-upper"`
Expected: 无输出、退出码 0。（若输出 `Only in ...` 列出源码没有的多余文件，列出给用户核对后删掉那个文件，重跑直到无输出；若输出 `Only in C:/Study/skill-up/...` 说明缺少文件，告知用户。）

Run: `test -d "$HOME/.claude/skills/skill-upper/evals" && echo "有 evals" || echo "无 evals"`
Expected: `无 evals`。

Run: `grep -nx 'skill_up_cli=0\.17\.0' "$HOME/.claude/skills/skill-upper/compat.env"`
Expected: 输出 `1:skill_up_cli=0.17.0`，退出码 0。

Run: `test -f "$HOME/.claude/skills/skill-upper/numbering.json" && test -f "$HOME/.claude/skills/skill-upper/scripts/prepare-local.sh" && test -f "$HOME/.claude/skills/skill-upper/scripts/check_landing.py" && test -f "$HOME/.claude/skills/skill-upper/scripts/check_landing_spec.py" && test -f "$HOME/.claude/skills/skill-upper/assets/implementation-spec-template.md" && test -f "$HOME/.claude/skills/skill-upper/references/skill-up-design.md" && test -f "$HOME/.claude/skills/skill-upper/references/landing-exceptions.md" && test -f "$HOME/.claude/skills/skill-upper/references/harness-claude-code.md" && echo ok`
Expected: `ok`。

Run: `test -L "$HOME/.claude/skills/skill-upper" && readlink "$HOME/.claude/skills/skill-upper" || echo "不是链接"`
Expected: 如实记录结果（原为指向 `~/.agents/skills/skill-upper` 的链接）；若变为非链接，在最终报告里写明用户操作后的实际形态。

Run: `rm -rf C:/Study/shared-skills/.tmp/skill-upper-pack`
Expected: 验收通过后删除 zip 临时目录。

---

### Task 4: 最终验收、更新 `plan.md` 与提交文档

**Files:**
- Modify: `C:/Study/shared-skills/.scratch/skill-up-test-case-design-boundary/plan.md`（阶段 4、5 标已完成并加完成块）
- Commit: `.scratch/skill-up-test-case-design-boundary/` 下的 `.md` 文件（含 `requirements.md`、`architecture-design.md`、`plan.md`、`stages/stage-design-4.md`、`stages/stage-plan-4.md`、`stages/stage-design-5.md`、`stages/stage-plan-5.md`）

**Interfaces:**
- Consumes: Task 1–3 的提交与结果；`git log` 里的提交哈希。
- Produces: `plan.md` 的阶段 4、5 完成标记与引用块；`.scratch` 文档提交；工作区干净。

- [ ] **Step 1: 全量验收**

Run: `bash C:/Study/shared-skills/tests/run.sh`
Expected: 退出码 0，末行 `全部通过`。

Run: `bash C:/Study/shared-skills/tests/run.sh test-case-design`
Expected: `全部通过`。

Run: `bash C:/Study/shared-skills/tests/run.sh numbering-manager`
Expected: `全部通过`。

Run: `bash C:/Study/shared-skills/checks/verify.sh .sh`
Expected: 退出码 0，输出无 `FAIL`。

Run: `bash C:/Study/shared-skills/checks/verify.d/65-skill-up-check.sh`
Expected: 退出码 0，无 `FAIL:`。

Run: `bash C:/Study/shared-skills/checks/verify.d/90-test-case-design.sh`
Expected: 退出码 0，无 `FAIL:`。

Run: `python -X utf8 C:/Study/shared-skills/plugin/skills/skill-judge/scripts/check_links.py C:/Study/shared-skills/plugin/skills/test-case-design`
Expected: 退出码 0，无坏链。

Run: `python -X utf8 C:/Study/shared-skills/plugin/skills/skill-judge/scripts/check_links.py C:/Study/skill-up/skills/skill-upper`
Expected: 退出码 0，无坏链。

Run: `skill-up validate --skill C:/Study/skill-up/skills/skill-upper`
Expected: 退出码 0，`✓ skill content check passed`。

Run: `grep -nE 'C:/Study|/c/Users|/Users/Administrator|Administrator/\.claude' C:/Study/shared-skills/plugin/hooks/skill-up-check`
Expected: 无输出（退出码 1；hook 功能代码里没有本机绝对路径）。

Run: `grep -c '^\*\*' C:/Study/shared-skills/GLOSSARY.md`
Expected: `18`。

Run: `diff -rq -x evals C:/Study/skill-up/skills/skill-upper "$HOME/.claude/skills/skill-upper"`
Expected: 无输出，退出码 0。

- [ ] **Step 2: 更新 `plan.md` 的阶段 4、5 完成标记**

Read `C:/Study/shared-skills/.scratch/skill-up-test-case-design-boundary/plan.md` 的阶段 4、阶段 5 小节：

1. 阶段 4 标题行改为：
   ```
   ### 阶段 4：开发：两侧技能边界改造（`test-case-design` 收缩、`skill-upper` 接管）（已完成）
   ```
   在标题下、`**类型**：开发` 前插入引用块（`<sha>` 用 `git -C C:/Study/shared-skills log --format=%h --grep="refactor(test-case-design)" -1` 取得的短哈希）：
   ```
   > **已完成**。提交 `<sha>`（阶段 4 代码改动，因 65 的 watch 声明被拦延到阶段 5 一并提交）；独立评审 1 Important + 4 Minor 已修；`tests/run.sh` 全量通过。
   ```
2. 阶段 5 标题行改为：
   ```
   ### 阶段 5：开发：仓库配套（hook、检查与测试迁移）（已完成）
   ```
   在标题下、`**类型**：开发` 前插入引用块（`<hook sha>`、`<test sha>` 用 `git -C C:/Study/shared-skills log --oneline -3` 中 `fix(skill-up-check)`、`test(prepare-local)` 两笔的短哈希；文档提交写「`docs(skill-boundary)` 提交（本笔）」，不写自身哈希）：
   ```
   > **已完成**。提交 `<hook sha>`（`fix(skill-up-check)`）、`<test sha>`（`test(prepare-local)`）与 `docs(skill-boundary)` 提交（本笔）；`checks/verify.sh`、`tests/run.sh` 全量通过；65 夹具覆盖声明在安装的 `skill-upper/compat.env` 下的 deny/allow 与声明格式不对的 deny；安装副本已同步（zip 交用户操作后验收）；prepare-local 测试迁到 skill-up 仓库并跑通，本仓库已删该目录。
   ```
3. 其它阶段与「依赖关系」「范围外」不动。

- [ ] **Step 3: 提交 `.scratch` 文档**

先看状态：
```bash
git -C C:/Study/shared-skills status --short .scratch
```
把该命令列出的本次未提交 `.scratch` 文件（预期为 `requirements.md`、`architecture-design.md`、`plan.md`、`stages/stage-design-4.md`、`stages/stage-plan-4.md`、`stages/stage-design-5.md`、`stages/stage-plan-5.md`；若有别的本次文件一并列出）加入并提交：

```bash
git -C C:/Study/shared-skills add -A .scratch/skill-up-test-case-design-boundary
git -C C:/Study/shared-skills commit -m "docs(skill-boundary): 阶段 4–5 设计、实施计划与需求验收条件" -- .scratch/skill-up-test-case-design-boundary
```
Expected: 提交成功（pre-commit 钩子通过）；提交后不再改 `plan.md`、不 amend——阶段 5 引用块已用「`docs(skill-boundary)` 提交（本笔）」代替自身哈希。

- [ ] **Step 4: 最终状态核对**

Run: `git -C C:/Study/shared-skills status --short`
Expected: 空输出（工作区干净）。

Run: `git -C C:/Study/shared-skills log --oneline -5`
Expected: 最近五条为本阶段四笔提交（`docs(skill-boundary)`、`test(prepare-local)`、`fix(skill-up-check)`、`refactor(test-case-design)` 及之前的 `69c397f`）。

Run: `git -C C:/Study/skill-up status --short`
Expected: 只列出 `Makefile`、`skills/skill-upper/` 下的阶段 4/5 改动（含 `evals/` 四个新文件）；不提交、不推送。

逐条对照 Spec「what's left to the builder」六条，确认都有结果；不抬版本号（阶段 7）。

---

## 自检记录

- **Spec 覆盖**：Spec 处理逻辑 A（hook 读取与格式校验、文案、判断顺序）→ Task 1 Step 3；B（65 夹具、watch、增删用例）→ Task 1 Step 1/2/4；C（90 注释）→ Task 1 Step 5；D（测试迁移、跨平台、自建夹具、`skill_up` 跳过、Makefile 接入）→ Task 2 Step 1–10；E（打包 zip 交用户覆盖、用户告知后验收）→ Task 3 Step 1–3；constraints「要回需求环节改的一处」→ 已在写计划前按用户批准更新 `requirements.md`；what's left 各条 → Task 4 Step 1–4（含 hook 绝对路径 grep、GLOSSARY 18 条、安装副本、提交）。
- **步骤扫描**：每个任务都有可执行的测试或验证步骤与 Expected；Task 1 先改 65 的断言并看它失败再改 hook（TDD）；迁移任务的代码步骤只给函数/用例的签字、断言与固定文案，不抄整份文件；没有「待定」「视情况」的步骤。
- **类型一致**：`declared_version <技能目录>` 的 0/1/2 返回码、`msg_no_declaration <技能目录>`、`msg_bad_declaration <技能目录>` 在 Task 1 的 65 断言、hook 实现与 Spec 判据 10 A 一致；迁移测试里 `REPO = parents[3]`、`SKILL_ROOT = parents[1]`、`EXPLANATION = SKILL_ROOT / "references" / "skill-up-design.md"`、`assert_absolute_skill_paths(data, root_norm)` 的签名与 Task 2 各步一致；新夹具 `write_placeholder_eval(directory)` 返回 `(directory / "evals" / "eval.yaml", directory / "root")`，配 `PLACEHOLDER_EVAL`、`SMOKE_CASE`、`write_data9(root)`、`assert_skill_paths(text, root_norm)` 在 Step 2 定义、Step 3 由 `prepare_local_support` 转出（`write_placeholder_eval`、`assert_skill_paths`），Step 4 的三个用例与 Step 6 的三例都按这一定义调用；`skill_up()`、`run_cmd`、`call_script`、`env_with`、`norm_path`、`usage_relpath`、`scratch`、`write_text` 沿用 `prepare_local_support.py` 现有定义。
- **Review Focus 落点**：第 1 条 → Task 1 Step 1 第 8 条（技能目录缺不报读不到）与保留的「缺命令且声明缺」用例；第 2 条 → Task 1 Step 1 第 10 条三条 `CLAUDE_CONFIG_DIR` 用例；第 3 条 → Task 1 Step 1 第 6 条三条格式用例与「声明带 CR-拦住」；第 4 条 → Task 2 Step 3（`assert_absolute_skill_paths`）、Step 4（TC-21/25/26 与跳过规则）、Step 5（TC-43）、Step 6（TC-55/56/57）；第 5 条 → Task 3 Step 1（zip 条目无 `evals/`）、Step 3（`diff -rq -x evals`、`test -d .../evals`、`grep compat.env`、`test -L`／`readlink`）。
- **比例**：计划与设计文档篇幅相当；代码块只给需逐字对齐的夹具、断言片段与文案，不含 hook 实现体。
