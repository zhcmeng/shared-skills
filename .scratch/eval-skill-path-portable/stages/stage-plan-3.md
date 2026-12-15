# 评测技能路径可移植（阶段 3）实施计划

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** 让 `evals/coding-workflow-rules/eval.yaml` 的四条第三方技能路径不再写死本机用户名与检出位置，改用占位符加准备脚本生成本地配置。

**Architecture:** 新增 bash 脚本 `references/评测方案/skill-up/prepare-local.sh`，把任意 `eval.yaml` 里的 `@USERPROFILE@` 替换成当前用户目录，生成同目录的 `<配置名>.local.yaml`。入库配置只写占位符，生成的本地配置不入库；跑测前执行一次脚本。

**Tech Stack:** bash 3.2+、sed、Git Bash（Windows 本机）。

**Spec:** `.scratch/eval-skill-path-portable/stages/stage-design-3.md`

## Global Constraints

- 需求与设计文档是唯一依据；范围外内容不动。
- 不改 skill-up 的程序或配置解析规则；不把第三方技能复制进仓库；不改评测用例、判据、夹具与测试设计文档的内容。
- 提交进仓库的 `eval.yaml` 不出现具体用户名与绝对路径；生成的 `<配置名>.local.yaml` 不入库。
- 脚本用 bash 编写，在 Git Bash、Linux、macOS 上都能跑；调用方式统一写成 `bash references/评测方案/skill-up/prepare-local.sh ...`。
- 本计划不包含 git 提交步骤；用户要求提交时另行执行。提交信息不加任何 AI 署名。
- `plugin/skills/` 下的改动属于插件内容；交付前把 `plugin/.claude-plugin/plugin.json` 与 `.claude-plugin/marketplace.json` 的版本号一起抬最后一位。
- 临时验证文件放仓库根的 `.tmp/` 下，验证完删除。
- 语言判据：`shared-skills:language-idioms` 没有 bash 条目，本计划不引用条目名。
- 文中准备脚本命令在 test-case-design 技能根目录执行；命令里相对仓库根的输入路径按 `../../../` 前缀换算（技能根到仓库根是 `../../..`）。

## Review Focus

- **用户目录含空格或 `&`、`|`：** 替换值直接进 sed 表达式会破坏替换结果或报错；必须转义 `\`、`&` 与分隔符。
- **`path:` 值不带引号或行尾带注释：** 提取规则要同时支持双引号值与无引号值，无引号值取到行尾、` #` 之后忽略。
- **同一次调用传同目录两个配置：** 输出名按输入派生；两个输入算出同一目标路径时拒绝执行。
- **`USERPROFILE` 无效但 `HOME` 有效：** 必须回退到 `HOME` 继续，而不是直接失败。
- **插件版本升级导致技能路径不存在：** 一次列全缺失路径并退出 1，不写任何目标文件。

---

### Task 1: 准备脚本的最小版本

**Files:**
- Create: `references/评测方案/skill-up/prepare-local.sh`
- Test: `.tmp/prepare-local-test/`（临时目录，任务结束删除）

**Interfaces:**
- Consumes: 无。
- Produces: 命令 `bash references/评测方案/skill-up/prepare-local.sh <eval-yaml>`；输出文件名为输入名去掉末尾 `.yaml`/`.yml` 后接 `.local.yaml`；用户目录解析顺序 `USERPROFILE` → `HOME`；用户目录规范化规则（反斜杠转正斜杠、`/c/...` 转 `C:/...`、去末尾斜杠）。

- [ ] **Step 1: 写失败检查（命令）**

在仓库根执行：

```bash
mkdir -p .tmp/prepare-local-test && cp evals/coding-workflow-rules/eval.yaml .tmp/prepare-local-test/eval.yaml
USERPROFILE='C:\Users\GameZ' HOME=/c/Users/GameZ bash references/评测方案/skill-up/prepare-local.sh ../../../.tmp/prepare-local-test/eval.yaml; echo "exit=$?"
```

预期：`bash: references/评测方案/skill-up/prepare-local.sh: No such file or directory`，`exit=127`。

- [ ] **Step 2: 实现脚本最小版本**

实现要求：

- 参数个数不是 1（本任务先只支持 1 个）时，stderr 打印用法，退出 2。
- 参数文件不存在或不是普通文件时，stderr 报错，退出 2。
- 用户目录：`USERPROFILE` 非空且是存在的目录则用；否则 `HOME` 非空且是存在的目录则用；都不行退出 1。规范化按设计判据 4。
- 读入文件全文，用 sed 做全局字面替换。替换值先转义 `\`、`&` 与分隔符（建议分隔符用 `|`，同时转义 `|`）。
- 输出路径按 Interfaces 的派生规则；写文件用 `printf '%s' "$content" > "$target"`。
- 成功时 stdout 打印 `已生成 <路径>`，退出 0。
- 输入不含 `@USERPROFILE@` 时，stdout 先打印 `提示：<路径> 没有占位符，生成内容相同的本地配置`，仍生成副本。

- [ ] **Step 3: 跑检查确认最小版本工作**

```bash
USERPROFILE='C:\Users\GameZ' HOME=/c/Users/GameZ bash references/评测方案/skill-up/prepare-local.sh ../../../.tmp/prepare-local-test/eval.yaml; echo "exit=$?"
grep -c 'C:/Users/GameZ/.claude/plugins/cache' .tmp/prepare-local-test/eval.local.yaml
```

预期：`已生成 .tmp/prepare-local-test/eval.local.yaml`，`exit=0`，第二条命令输出 `4`。

- [ ] **Step 4: 验证用户目录规范化与回退**

```bash
USERPROFILE='C:\Users\GameZ' HOME=/c/Users/GameZ bash references/评测方案/skill-up/prepare-local.sh ../../../.tmp/prepare-local-test/eval.yaml
grep -c '@USERPROFILE@' .tmp/prepare-local-test/eval.local.yaml; echo "grep_exit=$?"
USERPROFILE='/nonexistent' HOME='/c/Users/GameZ' bash references/评测方案/skill-up/prepare-local.sh ../../../.tmp/prepare-local-test/eval.yaml; echo "fallback_exit=$?"
```

预期：`grep_exit=1`（没有占位符残留）；回退运行成功，`fallback_exit=0`。

- [ ] **Step 5: 验证特殊字符不破坏替换**

```bash
mkdir -p '.tmp/prepare-local-test/user&dir/skill' && touch '.tmp/prepare-local-test/user&dir/skill/SKILL.md'
cp evals/coding-workflow-rules/eval.yaml .tmp/prepare-local-test/special.yaml
USERPROFILE="$PWD/.tmp/prepare-local-test/user&dir" HOME=/nonexistent bash references/评测方案/skill-up/prepare-local.sh ../../../.tmp/prepare-local-test/special.yaml; echo "exit=$?"
grep -c 'user&dir/.claude' .tmp/prepare-local-test/special.local.yaml
```

预期：`exit=0`，最后一条输出 `4`。若出现 sed 报错或替换成 `user&dir` 之外的内容，说明转义没做对。

### Task 2: 路径校验与失败保护

**Files:**
- Modify: `references/评测方案/skill-up/prepare-local.sh`
- Test: `.tmp/prepare-local-test/`（复用 Task 1 的临时目录）

**Interfaces:**
- Consumes: Task 1 的脚本入口与用户目录解析。
- Produces: 退出码语义（0 成功、1 处理失败、2 用法或参数错误）；替换后路径校验规则；临时文件名 `<目标名>.tmp.<进程号>`；失败时不写任何目标文件。

- [ ] **Step 1: 写失败检查（命令）**

先造一个假用户目录，里面没有技能路径：

```bash
mkdir -p .tmp/prepare-local-test/empty-user
cp evals/coding-workflow-rules/eval.yaml .tmp/prepare-local-test/empty-user.yaml
USERPROFILE="$PWD/.tmp/prepare-local-test/empty-user" HOME=/nonexistent bash references/评测方案/skill-up/prepare-local.sh ../../../.tmp/prepare-local-test/empty-user.yaml; echo "exit=$?"
ls .tmp/prepare-local-test/empty-user.local.yaml 2>/dev/null; echo "target_exists=$?"
```

预期：现在脚本会成功生成，`exit=0`、`target_exists=0`。这正是要修的行为；改完后应为 `exit=1` 且目标不存在。

- [ ] **Step 2: 实现校验与临时文件**

实现要求：

- 处理每一行：匹配 `^[[:space:]]*(-[[:space:]]+)?path:` 且值含 `@USERPROFILE@` 的行，提取值（双引号包裹或到行尾；无引号时 ` #` 之后按注释忽略），替换占位符，得到路径。
- 对每个路径检查：是目录，且其中 `SKILL.md` 是普通文件。缺失项收集后一次列全到 stderr，退出 1，不写任何文件。
- 替换后仍含 `@USERPROFILE@` 视为内部错误，退出 1。
- 所有校验通过后再写文件：先写 `<目标名>.tmp.<进程号>`，成功后 `mv` 覆盖目标；写失败删除临时文件并退出 1。
- stderr 统一前缀 `prepare-local: `。

- [ ] **Step 3: 跑检查确认缺失路径被拦住**

```bash
USERPROFILE="$PWD/.tmp/prepare-local-test/empty-user" HOME=/nonexistent bash references/评测方案/skill-up/prepare-local.sh ../../../.tmp/prepare-local-test/empty-user.yaml; echo "exit=$?"
ls .tmp/prepare-local-test/empty-user.local.yaml 2>/dev/null; echo "target_exists=$?"
```

预期：stderr 一次列出 4 条缺失路径，`exit=1`，`target_exists=2`（文件不存在）。

- [ ] **Step 4: 验证旧目标文件不被覆盖**

```bash
printf 'old\n' > .tmp/prepare-local-test/empty-user.local.yaml
USERPROFILE="$PWD/.tmp/prepare-local-test/empty-user" HOME=/nonexistent bash references/评测方案/skill-up/prepare-local.sh ../../../.tmp/prepare-local-test/empty-user.yaml; echo "exit=$?"
cat .tmp/prepare-local-test/empty-user.local.yaml
```

预期：`exit=1`，内容仍是 `old`。

- [ ] **Step 5: 验证正常路径仍然成功**

```bash
USERPROFILE='C:\Users\GameZ' HOME=/c/Users/GameZ bash references/评测方案/skill-up/prepare-local.sh ../../../.tmp/prepare-local-test/eval.yaml; echo "exit=$?"
```

预期：`exit=0`，`已生成 .../eval.local.yaml`。

### Task 3: 多输入与目标路径重名检测

**Files:**
- Modify: `references/评测方案/skill-up/prepare-local.sh`
- Test: `.tmp/prepare-local-test/`（复用）

**Interfaces:**
- Consumes: Task 1、Task 2 的脚本行为。
- Produces: 支持 1 个或多个位置参数；同一次调用目标路径重复时退出 2；临时文件全部写成功后再统一改名；改名阶段失败时报告已更新与未更新的目标。

- [ ] **Step 1: 写失败检查（命令）**

```bash
cp evals/plain-language/eval-no-skill.yaml .tmp/prepare-local-test/eval-no-skill.yaml
USERPROFILE='C:\Users\GameZ' HOME=/c/Users/GameZ bash references/评测方案/skill-up/prepare-local.sh ../../../.tmp/prepare-local-test/eval.yaml ../../../.tmp/prepare-local-test/eval-no-skill.yaml; echo "exit=$?"
ls .tmp/prepare-local-test/eval.local.yaml .tmp/prepare-local-test/eval-no-skill.local.yaml 2>/dev/null; echo "files=$?"
```

预期：脚本当前只接受 1 个参数，`exit=2` 且两份目标都不存在（`files=2`）。

- [ ] **Step 2: 实现多参数与统一写入**

实现要求：

- 参数至少 1 个；逐个检查存在、是普通文件、可读。
- 按派生规则算出每份目标路径；出现同一目标路径时 stderr 报错，退出 2。
- 先校验全部输入（用户目录、技能路径），任一失败退出 1，所有目标不变。
- 全部通过后写所有临时文件；全部写成功后统一改名。写临时文件失败：删除所有临时文件，退出 1，目标全部不变。改名失败：删除剩余临时文件，stderr 报告哪几份已更新、哪几份没有，退出 1。

- [ ] **Step 3: 跑检查确认两份配置都生成**

```bash
USERPROFILE='C:\Users\GameZ' HOME=/c/Users/GameZ bash references/评测方案/skill-up/prepare-local.sh ../../../.tmp/prepare-local-test/eval.yaml ../../../.tmp/prepare-local-test/eval-no-skill.yaml; echo "exit=$?"
ls .tmp/prepare-local-test/eval.local.yaml .tmp/prepare-local-test/eval-no-skill.local.yaml
```

预期：`exit=0`，两份文件都存在，互不覆盖。

- [ ] **Step 4: 验证重名拒绝**

```bash
cp .tmp/prepare-local-test/eval.yaml .tmp/prepare-local-test/eval.yml
USERPROFILE='C:\Users\GameZ' HOME=/c/Users/GameZ bash references/评测方案/skill-up/prepare-local.sh ../../../.tmp/prepare-local-test/eval.yaml ../../../.tmp/prepare-local-test/eval.yml; echo "exit=$?"
```

预期：`exit=2`，stderr 说明两个输入指向同一目标路径。

### Task 4: 配置与忽略规则

**Files:**
- Modify: `evals/coding-workflow-rules/eval.yaml:13-35`
- Modify: `evals/coding-workflow-rules/.gitignore`

**Interfaces:**
- Consumes: Task 1-3 的脚本与输出命名。
- Produces: 入库配置只含 `@USERPROFILE@`；`git status` 不出现生成的本地配置。

- [ ] **Step 1: 改四条第三方技能路径**

把第 29、31、33、35 行的 `path:` 值改成：

```yaml
    path: "@USERPROFILE@/.claude/plugins/cache/mattpocock/mattpocock-skills/1.3.2/skills/engineering/wayfinder"
    path: "@USERPROFILE@/.claude/plugins/cache/superpowers-dev/superpowers/7.0.2/skills/brainstorming"
    path: "@USERPROFILE@/.claude/plugins/cache/superpowers-dev/superpowers/7.0.2/skills/writing-plans"
    path: "@USERPROFILE@/.claude/plugins/cache/superpowers-dev/superpowers/7.0.2/skills/executing-plans"
```

- [ ] **Step 2: 改注释**

把第 14 行「第三方技能从本机插件缓存装，路径相对 eval root（evals/）；换机器或换检出位置时按层级调整。」改为说明占位符与准备脚本：入库配置只写 `@USERPROFILE@`；跑测前执行 `bash references/评测方案/skill-up/prepare-local.sh <本文件>` 生成 `eval.local.yaml`；用它跑测，`eval.yaml` 不改写。

- [ ] **Step 3: 加忽略规则**

在 `evals/coding-workflow-rules/.gitignore` 追加一行 `*.local.yaml`。

- [ ] **Step 4: 验证生成与校验**

```bash
USERPROFILE='C:\Users\GameZ' HOME=/c/Users/GameZ bash references/评测方案/skill-up/prepare-local.sh ../../../evals/coding-workflow-rules/eval.yaml; echo "exit=$?"
skill-up validate evals/coding-workflow-rules/eval.local.yaml
grep -c 'Users/GameZ' evals/coding-workflow-rules/eval.yaml; echo "username_hits=$?"
git status --short --ignored evals/coding-workflow-rules/ | grep -E 'eval\.local\.yaml'
```

预期：`exit=0`；validate 输出 `✓ eval.yaml is valid`；`username_hits=1`（grep 找不到，退出码 1）；最后一条能看到 `!! evals/coding-workflow-rules/eval.local.yaml`（被忽略）。

### Task 5: 两份实施方案文档

**Files:**
- Modify: `evals/coding-workflow-rules/test-case-design/Implementation Specification.md:14,47,119,124-130`
- Modify: `evals/plain-language/test-case-design/Implementation Specification.md:144-149`

**Interfaces:**
- Consumes: Task 4 的配置写法与生成物名。
- Produces: 跑法文档与配置一致；命令示例不含具体用户名与检出位置。

- [ ] **Step 1: 改 coding-workflow-rules 的跑法**

1.3 节命令行改为两步：

```bash
bash references/评测方案/skill-up/prepare-local.sh ../../../evals/coding-workflow-rules/eval.yaml
skill-up run "$PWD/evals/coding-workflow-rules/eval.local.yaml" --iteration 0 --output-dir "$PWD/evals/coding-workflow-rules/runs/<yyyy-MM-dd-HHmm>"
```

紧接的说明补两句：`eval.yaml` 保持占位符、不手改；每次跑测前重新执行准备脚本。三遍样本与报告落点不变。

- [ ] **Step 2: 改 coding-workflow-rules 的其他相关处**

- 第 47 行「路径按哪一层算」段落补一句：第三方技能路径是占位符替换后的绝对路径，不按 eval root 算；其余相对路径仍按原文。
- ENV-5 对账行补一句：路径用 `@USERPROFILE@` 占位，跑测前由准备脚本生成 `eval.local.yaml`。
- 全文搜索 `Users/` 与 `../../../../../../`，确认没有残留的写死路径。

- [ ] **Step 3: 改 plain-language 的命令示例**

1.3 节 PowerShell 命令改为：

```powershell
$ts = Get-Date -Format "yyyy-MM-dd-HHmm"
& "$HOME/.local/bin/skill-up.exe" run "$PWD/evals/plain-language/eval.yaml" --iteration 0 --output-dir "$PWD/evals/plain-language/runs/$ts"
```

紧随其后的运行二说明里，配置路径改为 `"$PWD/evals/plain-language/eval-no-skill.yaml"`。开头「路径写全，在哪儿跑都是同一句」改为「在仓库根执行，路径不用手改」。

- [ ] **Step 4: 验证文档**

```bash
grep -n 'Users/Administrator\|Users/GameZ' evals/plain-language/test-case-design/'Implementation Specification.md'; echo "exit=$?"
sed -n '144,150p' evals/plain-language/test-case-design/'Implementation Specification.md' | grep -n 'C:/Study/shared-skills'; echo "cmd_exit=$?"
grep -n 'eval\.local\.yaml\|prepare-local' evals/coding-workflow-rules/test-case-design/'Implementation Specification.md' | head
```

预期：第一条 `exit=1`（没有用户名命中）；第二条 `cmd_exit=1`（跑测命令段落没有检出位置）；第三条能看到准备脚本与 `eval.local.yaml` 的说明。

### Task 6: 方案说明、版本号与最终自检

**Files:**
- Modify: `plugin/skills/test-case-design/references/评测方案/skill-up/方案说明.md:16,20,21`
- Modify: `plugin/.claude-plugin/plugin.json`
- Modify: `.claude-plugin/marketplace.json`

**Interfaces:**
- Consumes: Task 1-5 的全部改动。
- Produces: 技能说明与批次做法一致；插件版本号已抬；全部验证通过。

- [ ] **Step 1: 改方案说明第 16 行**

事实列改为：第三方技能从本机已安装的插件缓存取；`skills[].path` 用用户目录占位符 `@USERPROFILE@`，跑测前由使用方提供的准备脚本生成同目录的 `<配置名>.local.yaml`（如 `eval.local.yaml`），用生成的配置跑测，本地配置不入库；随材料带的副本不随插件版本更新。后果列删掉「跨机器只能靠随材料带的副本」「第三方技能随评测材料带副本」，补上占位符与准备脚本的做法。

- [ ] **Step 2: 改方案说明第 20、21 行**

第 20 行改为：说明块写清本批 eval root 是哪一层、规则文本等固定素材怎么随材料走、第三方技能用哪些占位符与准备脚本从本机取、生成的本地配置叫什么与怎么不入库。
第 21 行改为：扫一遍要提交的 `eval.yaml`，出现具体用户名或绝对路径就改；第三方技能用 `@USERPROFILE@` 占位；生成本地配置后确认 `git status` 里没有它。

- [ ] **Step 3: 抬版本号**

`plugin/.claude-plugin/plugin.json` 与 `.claude-plugin/marketplace.json` 的版本号从 `1.44.0` 改为 `1.44.1`，两处一致。

- [ ] **Step 4: 最终自检**

```bash
bash references/评测方案/skill-up/prepare-local.sh ../../../evals/coding-workflow-rules/eval.yaml; echo "exit=$?"
skill-up validate evals/coding-workflow-rules/eval.local.yaml
git status --short evals/coding-workflow-rules/ | grep 'eval.local.yaml'; echo "status_grep=$?"
mkdir -p .tmp/portable-checkout && tar -C . --exclude=.tmp -cf - . | tar -C .tmp/portable-checkout -xf -
(cd .tmp/portable-checkout/plugin/skills/test-case-design && bash references/评测方案/skill-up/prepare-local.sh ../../../evals/coding-workflow-rules/eval.yaml && skill-up validate ../../../evals/coding-workflow-rules/eval.local.yaml); echo "checkout_exit=$?"
bash checks/verify.sh --changed
bash tests/run.sh test-case-design
```

预期：`exit=0`；validate 通过；`status_grep=1`（没有未忽略的本地配置）；`checkout_exit=0`；`checks/verify.sh --changed` 全部通过；`tests/run.sh test-case-design` 全部通过。

- [ ] **Step 5: 清理临时目录**

```bash
rm -rf .tmp/prepare-local-test .tmp/portable-checkout
```

预期：两条目录都不存在。

## 自检记录

- 设计文档的四个对象都有任务覆盖：脚本（Task 1-3）、`eval.yaml` 与 `.gitignore`（Task 4）、两份实施方案（Task 5）、方案说明与版本号（Task 6）。
- 验收口径逐条对应：无用户名（Task 4 Step 4、Task 5 Step 4）、生成路径正确（Task 4 Step 4）、`.gitignore` 生效（Task 4 Step 4）、按新跑法跑通与新检出位置（Task 6 Step 4；实际跑测由阶段 4 测评覆盖）、plain-language 示例（Task 5 Step 3-4）、方案说明（Task 6 Step 1-2）。
- Review Focus 的五条都有验证步骤：特殊字符（Task 1 Step 5）、无引号与注释（Task 2 Step 2 的实现要求 + Task 3 多配置）、同目录多配置（Task 3）、回退（Task 1 Step 4）、路径缺失（Task 2 Step 3）。
- 任务之间没有接口名称不一致；输出命名规则在 Task 1 定义，Task 3、4、6 沿用。
