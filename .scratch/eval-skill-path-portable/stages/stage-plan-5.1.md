# 准备脚本迁入技能（阶段 5.1）实施计划

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** 把 `evals/prepare-local.sh` 迁到 `plugin/skills/test-case-design/references/评测方案/skill-up/prepare-local.sh` 随插件分发，删除旧文件，把所有引用改成技能根相对路径，并抬起插件版本号。

**Architecture:** 脚本整文件移动，只改 `usage()` 的路径文案；技能内 `方案说明.md` 与仓库内文档的引用统一改成技能根相对路径 `references/评测方案/skill-up/prepare-local.sh`，含调用命令的文档在命令处补「在 test-case-design 技能根目录执行」；既有 `test_example.py` 的目录文件清单随动。

**Tech Stack:** bash 3.2+、sed、Git Bash（Windows 本机）、Python 3（测试）。

**Spec:** `.scratch/eval-skill-path-portable/stages/stage-design-5.1.md`

## Global Constraints

- 设计文档是唯一依据；范围外内容不动。
- 脚本行为不改：只改第 7 行 `usage()` 的路径文案；错误前缀 `prepare-local:`、退出码（0/1/2/130）、其余输出与注释不动。
- 脚本保持 `100644` 提交，不依赖可执行位；调用统一用 `bash`，技能根目录相对写法 `bash references/评测方案/skill-up/prepare-local.sh <eval.yaml> [<eval.yaml> ...]`。
- 引用路径字符串统一写成技能根相对路径 `references/评测方案/skill-up/prepare-local.sh`；仓库内文档含调用命令处补「在 test-case-design 技能根目录执行」，命令里的输入路径按技能根相对（技能根到仓库根是 `../../../`）或绝对路径写。
- 不改 `tests/prepare-local/` 这个测试代码目录名；`Decision Basis.md`、`Test Procedure Specification.md` 不动。
- `plugin/` 改动后把 `plugin/.claude-plugin/plugin.json` 与 `.claude-plugin/marketplace.json` 的版本号一起抬最后一位，两处一致；本计划写时两处是 `1.45.5`，实施时以读到的当前值为准。
- 不新增自动检查、不改 `checks/`；不把脚本在两处保留两份。
- 本计划不包含 git 提交步骤；用户要求提交时另行执行。提交信息不加任何 AI 署名。
- 临时验证文件放仓库根 `.tmp/` 下，验证完删除。

## Review Focus

- **执行目录不对：** 从仓库根直接敲 `bash references/评测方案/skill-up/prepare-local.sh ...` 找不到脚本；从技能根执行却仍传仓库根相对路径（如 `evals/...`）找不到输入。文档命令处必须写清在技能根目录执行并把输入参数换算成 `../../../` 或绝对路径。
- **目录文件清单检查失败：** 新脚本进了 `references/评测方案/skill-up/` 而 `test_example.py` 的 `VENDOR_FILES` 没加 `prepare-local.sh`，`check_vendored` 会报「期望只有 方案说明.md」。
- **权限位变可执行：** 移动后 `git ls-files -s` 必须是 `100644`，不是 `100755`。
- **旧路径漏改：** `eval.local.yaml` 等生成物、历史文档命令参数、`stage-plan-3.md` 新检出位置那一行都容易漏；按 Task 5 的全仓 grep 核对，只剩迁移记录文件。
- **替换后命令不自洽：** 只换脚本路径不换算输入参数，仓库内文档的命令从技能根照抄会失败；Task 3、Task 4 对每处命令参数都给了目标写法。

---

### Task 1: 准备脚本迁入技能目录并删除旧文件

**Files:**
- Create: `plugin/skills/test-case-design/references/评测方案/skill-up/prepare-local.sh`（由 `evals/prepare-local.sh` 移动而来）
- Delete: `evals/prepare-local.sh`
- Test: `.tmp/prepare-local-5.1/`（临时目录，任务结束删除）

**Interfaces:**
- Consumes: 无。
- Produces: 技能根相对调用命令 `bash references/评测方案/skill-up/prepare-local.sh <eval.yaml> [<eval.yaml> ...]`；脚本行为、输出与退出码与原 `evals/prepare-local.sh` 一致（只改 `usage()` 路径文案）；文件权限 `100644`。

- [ ] **Step 1: 移动脚本**

在仓库根执行：

```bash
git mv evals/prepare-local.sh plugin/skills/test-case-design/references/评测方案/skill-up/prepare-local.sh
```

- [ ] **Step 2: 改 `usage()` 的路径文案**

用 Read 打开新脚本，用 Edit 改第 7 行：

- 原：`  echo "用法: bash evals/prepare-local.sh <eval.yaml> [<eval.yaml> ...]" >&2`
- 新：`  echo "用法: bash references/评测方案/skill-up/prepare-local.sh <eval.yaml> [<eval.yaml> ...]" >&2`

其余各行不动。

- [ ] **Step 3: 语法与权限检查**

在仓库根执行：

```bash
bash -n plugin/skills/test-case-design/references/评测方案/skill-up/prepare-local.sh; echo "syntax_exit=$?"
git ls-files -s plugin/skills/test-case-design/references/评测方案/skill-up/prepare-local.sh
test ! -e evals/prepare-local.sh; echo "old_gone=$?"
grep -c "evals/prepare-local.sh" plugin/skills/test-case-design/references/评测方案/skill-up/prepare-local.sh
```

预期：`syntax_exit=0`；`git ls-files -s` 输出以 `100644` 开头；`old_gone=0`（旧文件已不存在，`test !` 为真）；`grep -c` 输出 `0`。

- [ ] **Step 4: 在 `.tmp/` 造验证夹具**

在仓库根执行：

```bash
D=.tmp/prepare-local-5.1
mkdir -p "$D/user/fake-skill" "$D/work"
: > "$D/user/fake-skill/SKILL.md"
printf 'skills:\r\n  - source: local_path\r\n    path: "@USERPROFILE@/fake-skill"\r\n' > "$D/work/eval.yaml"
printf 'skills:\n  - source: local_path\n    path: "@USERPROFILE@/missing-skill"\n' > "$D/work/bad.yaml"
sha256sum "$D/work/eval.yaml" > "$D/before.sha"
```

`eval.yaml` 故意用 CRLF 行尾，同时验证 CRLF 保持；`bad.yaml` 的技能路径指向不存在的目录，用于缺失路径报错。

- [ ] **Step 5: 验证正常生成、占位符替换与 CRLF 保持（从技能根执行）**

在仓库根执行：

```bash
D="$PWD/.tmp/prepare-local-5.1"
(cd plugin/skills/test-case-design && USERPROFILE="$D/user" HOME=/nonexistent bash references/评测方案/skill-up/prepare-local.sh ../../../.tmp/prepare-local-5.1/work/eval.yaml); echo "exit=$?"
grep -c "@USERPROFILE@" "$D/work/eval.local.yaml"; echo "placeholder_left=$?"
grep -c $'\r' "$D/work/eval.local.yaml"
sha256sum -c "$D/before.sha"
```

预期：`exit=0`，stdout 一行 `已生成 <路径>`；`placeholder_left=1`（grep 未命中，0 处占位符残留）；CRLF 行数是 `3`；输入文件校验和不变。

- [ ] **Step 6: 验证技能路径缺失报错且不写目标**

在仓库根执行：

```bash
D="$PWD/.tmp/prepare-local-5.1"
(cd plugin/skills/test-case-design && USERPROFILE="$D/user" HOME=/nonexistent bash references/评测方案/skill-up/prepare-local.sh ../../../.tmp/prepare-local-5.1/work/bad.yaml); echo "exit=$?"
ls "$D/work/bad.local.yaml" 2>/dev/null; echo "target_exists=$?"
```

预期：`exit=1`，stderr 以 `prepare-local: ` 开头并列出缺失的技能路径，stdout 为空；`target_exists=2`（目标文件未生成）。

- [ ] **Step 7: 验证无参数与非法参数退出 2**

在仓库根执行：

```bash
(cd plugin/skills/test-case-design && bash references/评测方案/skill-up/prepare-local.sh); echo "noarg_exit=$?"
(cd plugin/skills/test-case-design && bash references/评测方案/skill-up/prepare-local.sh ../../../.tmp/prepare-local-5.1/work/nope.yaml); echo "badarg_exit=$?"
```

预期：无参数时 stderr 打印 `用法: bash references/评测方案/skill-up/prepare-local.sh <eval.yaml> [<eval.yaml> ...]`、`noarg_exit=2`；不存在的输入文件时 stderr 以 `prepare-local: ` 开头报错、`badarg_exit=2`。

- [ ] **Step 8: 清理临时目录**

在仓库根执行：

```bash
rm -rf .tmp/prepare-local-5.1
```

---

### Task 2: `方案说明.md` 与既有目录文件检查随动

**Files:**
- Modify: `plugin/skills/test-case-design/references/评测方案/skill-up/方案说明.md`
- Modify: `tests/test-case-design/test_example.py`

**Interfaces:**
- Consumes: Task 1 放入 `references/评测方案/skill-up/prepare-local.sh`。
- Produces: `方案说明.md` 第 16 行写明脚本路径与技能根调用命令；`test_example.py` 的 `VENDOR_FILES` 含 `"prepare-local.sh"`。

- [ ] **Step 1: 改 `方案说明.md` 第 16 行**

用 Read 打开 `plugin/skills/test-case-design/references/评测方案/skill-up/方案说明.md`，在第 16 行的「对设计的后果」列里用 Edit 做两处替换：

- 原：`跑测前由使用方提供的准备脚本生成同目录的 `<配置名>.local.yaml`（如 `eval.local.yaml`），用生成的配置跑测，本地配置不入库；`
- 新：`跑测前由本技能内的准备脚本生成同目录的 `<配置名>.local.yaml`（如 `eval.local.yaml`），用生成的配置跑测，本地配置不入库；准备脚本在 `references/评测方案/skill-up/prepare-local.sh`，在技能根目录执行 `bash references/评测方案/skill-up/prepare-local.sh <eval.yaml> [<eval.yaml> ...]`；`

同一行后段的「跑测前用准备脚本生成 `eval.local.yaml`」与第 21、22 行核对句不改。改完确认该行仍只有一行、表格列数不变。

- [ ] **Step 2: 改 `test_example.py` 的目录文件清单**

用 Read 打开 `tests/test-case-design/test_example.py`，做三处 Edit：

1. 第 51 行：`VENDOR_FILES = ("方案说明.md",)` → `VENDOR_FILES = ("方案说明.md", "prepare-local.sh")`
2. `check_vendored` 的 docstring（第 313 行起）：
   - 首行「这一支里只剩本技能自己写的一份；上游原文不再随包，依赖写死在 SKILL.md 里。」→「这一支里只剩方案说明与准备脚本；上游原文不再随包，依赖写死在 SKILL.md 里。」
   - 列表项「- 目录里只剩自己写的那一份，多一份少一份都算错；」→「- 目录里只剩方案说明与准备脚本两份，多一份少一份都算错；」
3. 第 432 行的测试名：`"skill-up 的方案说明只剩本技能自己写的一份，事实指到 `/skill-upper`"` → `"skill-up 目录只剩方案说明与准备脚本，事实指到 `/skill-upper`"`

其它检查逻辑与失败文案不改（失败文案自动列出 `VENDOR_FILES` 的两项）。

- [ ] **Step 3: 跑 test-case-design 测试验证**

在仓库根执行：

```bash
bash tests/run.sh test-case-design
```

预期：全部通过，退出码 `0`，其中包含改名后的「skill-up 目录只剩方案说明与准备脚本，事实指到 `/skill-upper`」一项。

---

### Task 3: 改当前使用中的仓库内文档

**Files:**
- Modify: `evals/coding-workflow-rules/eval.yaml`
- Modify: `evals/coding-workflow-rules/test-case-design/Implementation Specification.md`
- Modify: `evals/coding-workflow-rules/test-case-design/Test Case Specification.md`
- Modify: `evals/coding-workflow-rules/test-case-design/Test Model Specification.md`

**Interfaces:**
- Consumes: Task 1 的新脚本路径。
- Produces: 四个文件里旧路径 `evals/prepare-local.sh` 0 处；脚本路径写成 `references/评测方案/skill-up/prepare-local.sh`；含调用命令处有执行目录说明，命令参数可照抄执行。

- [ ] **Step 1: 改 `evals/coding-workflow-rules/eval.yaml` 第 14-15 行注释**

用 Read/Edit 改为：

```yaml
# 第三方技能从本机插件缓存装。入库配置只写 @USERPROFILE@ 占位符；跑测前在
# test-case-design 技能根目录执行 bash references/评测方案/skill-up/prepare-local.sh <本文件>，
# 生成同目录的 eval.local.yaml 供跑测使用，eval.yaml 不改写。
```

- [ ] **Step 2: 改 `Implementation Specification.md` 的 4 处**

用 Read/Edit 改 `evals/coding-workflow-rules/test-case-design/Implementation Specification.md`：

1. 第 42 行：`跑测前由 `evals/prepare-local.sh` 生成 `eval.local.yaml`` → `跑测前由 `references/评测方案/skill-up/prepare-local.sh`（在 test-case-design 技能根目录执行）生成 `eval.local.yaml``
2. 第 59 行：`两条命令：先跑 `evals/prepare-local.sh`，` → `两条命令：先跑 `references/评测方案/skill-up/prepare-local.sh`（在 test-case-design 技能根目录执行），`
3. 第 123 行：`跑测前由 `evals/prepare-local.sh` 生成 `eval.local.yaml`` → `跑测前由 `references/评测方案/skill-up/prepare-local.sh`（在 test-case-design 技能根目录执行）生成 `eval.local.yaml``
4. 第 139 行命令块及下一段的「在仓库根执行，路径不用手改」改为：

```bash
# 在 test-case-design 技能根目录（plugin/skills/test-case-design/）执行
bash references/评测方案/skill-up/prepare-local.sh ../../../evals/coding-workflow-rules/eval.yaml
# 在仓库根执行
TMP='C:\Study\skill-up-tmp' TEMP='C:\Study\skill-up-tmp' skill-up run "$PWD/evals/coding-workflow-rules/eval.local.yaml" --iteration 0 --output-dir "$PWD/evals/coding-workflow-rules/runs/<yyyy-MM-dd-HHmm>"
```

紧随其后的「在仓库根执行，路径不用手改：准备脚本把……」改为「第一条在 test-case-design 技能根目录执行，输入路径 `../../../evals/coding-workflow-rules/eval.yaml` 不用手改；第二条在仓库根执行，路径不用手改：准备脚本把……」，句末与原句其余内容不变。

- [ ] **Step 3: 改 `Test Case Specification.md`**

用 Read/Edit 改 `evals/coding-workflow-rules/test-case-design/Test Case Specification.md`：

1. 把 TC-37 至 TC-57 输入栏里 20 处 `bash evals/prepare-local.sh` 全部替换为 `bash references/评测方案/skill-up/prepare-local.sh`（文件内共 20 处，逐处替换直到 `grep -c "bash evals/prepare-local.sh"` 为 0）。
2. 第 78 行说明段末尾追加一句：「TC-37 至 TC-57 输入栏里的准备脚本命令在 test-case-design 技能根目录执行，数据项路径写绝对路径或相对技能根目录的路径。」
3. 第 135 行 TC-55：描述里的「仓库根执行准备脚本」改为「test-case-design 技能根目录执行准备脚本」；前置条件里的「；在仓库根执行」改为「；在 test-case-design 技能根目录执行」。
4. 第 136 行 TC-56：输入栏里的「在新检出位置的根执行第一步」改为「在新检出位置的 test-case-design 技能根目录执行第一步」。
5. TC-57 第二、三行的 `git status --short`、`git check-ignore -q` 仍在仓库根执行，不改。

- [ ] **Step 4: 改 `Test Model Specification.md` 第 299 行**

用 Read/Edit 把 `` `evals/prepare-local.sh` 源码（退出码、校验顺序、临时文件与改名） `` 改为 `` `references/评测方案/skill-up/prepare-local.sh` 源码（退出码、校验顺序、临时文件与改名） ``。

- [ ] **Step 5: 验证四处改动**

在仓库根执行：

```bash
grep -n "evals/prepare-local.sh" evals/coding-workflow-rules/eval.yaml evals/coding-workflow-rules/test-case-design/"Implementation Specification.md" evals/coding-workflow-rules/test-case-design/"Test Case Specification.md" evals/coding-workflow-rules/test-case-design/"Test Model Specification.md"; echo "old_hits=$?"
grep -c "references/评测方案/skill-up/prepare-local.sh" evals/coding-workflow-rules/eval.yaml evals/coding-workflow-rules/test-case-design/"Implementation Specification.md" evals/coding-workflow-rules/test-case-design/"Test Case Specification.md" evals/coding-workflow-rules/test-case-design/"Test Model Specification.md"
git diff --name-only -- evals/coding-workflow-rules/test-case-design/"Decision Basis.md" evals/coding-workflow-rules/test-case-design/"Test Procedure Specification.md"
```

预期：`old_hits=1`（grep 无输出）；四个新路径计数分别为 `1`、`4`、`20`、`1`；`git diff --name-only` 无输出（这两份不动）。

---

### Task 4: 改阶段 3 历史文档里的旧路径

**Files:**
- Modify: `.scratch/eval-skill-path-portable/stages/stage-design-3.md`
- Modify: `.scratch/eval-skill-path-portable/stages/stage-plan-3.md`

**Interfaces:**
- Consumes: Task 1 的新脚本路径与调用口径。
- Produces: 两份文档旧路径 `evals/prepare-local.sh` 0 处；脚本路径写成技能根相对；首次出现准备脚本命令处有执行目录说明；历史命令中相对仓库根的输入参数加上 `../../../` 前缀。

- [ ] **Step 1: 改 `stage-design-3.md` 的 7 处路径**

把该文件里 7 处 `evals/prepare-local.sh` 全部替换为 `references/评测方案/skill-up/prepare-local.sh`。在「### 3. 公开接口清单」的接口表前补一句：「调用命令在 test-case-design 技能根目录执行。」

把两处命令里的仓库根相对输入路径改为相对技能根：

- 第 234 行：`bash evals/prepare-local.sh evals/coding-workflow-rules/eval.yaml` → `bash references/评测方案/skill-up/prepare-local.sh ../../../evals/coding-workflow-rules/eval.yaml`
- 第 261 行：同上（脚本路径已换，参数同样加 `../../../`）。

其余路径若是说明文字（如新增清单、选用表、约束句），只换路径字符串，不改句子。

- [ ] **Step 2: 改 `stage-plan-3.md` 的 24 处路径与命令参数**

1. 把该文件里 24 处 `evals/prepare-local.sh` 全部替换为 `references/评测方案/skill-up/prepare-local.sh`。
2. 在 `## Global Constraints` 末尾补一条：「文中准备脚本命令在 test-case-design 技能根目录执行；命令里相对仓库根的输入路径按 `../../../` 前缀换算（技能根到仓库根是 `../../..`）。」
3. 每处 `bash references/评测方案/skill-up/prepare-local.sh` 后面紧跟的相对仓库根输入参数（`evals/...`、`.tmp/...`）前加 `../../../`。例如：
   - `bash references/评测方案/skill-up/prepare-local.sh .tmp/prepare-local-test/eval.yaml` → `bash references/评测方案/skill-up/prepare-local.sh ../../../.tmp/prepare-local-test/eval.yaml`
   - `bash references/评测方案/skill-up/prepare-local.sh evals/coding-workflow-rules/eval.yaml` → `bash references/评测方案/skill-up/prepare-local.sh ../../../evals/coding-workflow-rules/eval.yaml`
4. 第 323 行新检出位置的命令改为在该新检出位置的技能根目录执行：

```bash
(cd .tmp/portable-checkout/plugin/skills/test-case-design && bash references/评测方案/skill-up/prepare-local.sh ../../../evals/coding-workflow-rules/eval.yaml && skill-up validate ../../../evals/coding-workflow-rules/eval.local.yaml); echo "checkout_exit=$?"
```

5. 命令块里 `cp`、`mkdir`、`grep`、`ls`、`rm`、`git`、`tar`、`skill-up validate`（本条命令之外）等非准备脚本命令及其路径不改，仍按仓库根算。

- [ ] **Step 3: 验证两份历史文档**

在仓库根执行：

```bash
grep -c "evals/prepare-local.sh" .scratch/eval-skill-path-portable/stages/stage-design-3.md .scratch/eval-skill-path-portable/stages/stage-plan-3.md
grep -c "references/评测方案/skill-up/prepare-local.sh" .scratch/eval-skill-path-portable/stages/stage-design-3.md .scratch/eval-skill-path-portable/stages/stage-plan-3.md
```

预期：旧路径两份都是 `0`；新路径计数分别是 `7` 和 `24`。

---

### Task 5: 抬版本号、重新生成本地配置、全量验证与完成记录

**Files:**
- Modify: `plugin/.claude-plugin/plugin.json`
- Modify: `.claude-plugin/marketplace.json`
- Regenerate（不入库）: `evals/coding-workflow-rules/eval.local.yaml`
- Modify: `.scratch/eval-skill-path-portable/plan.md`

**Interfaces:**
- Consumes: Task 1–4 的脚本、引用与检查改动。
- Produces: 两处版本号一致且已抬最后一位；重新生成的 `eval.local.yaml` 用新路径；全仓旧路径 grep 只剩迁移记录；`checks/verify.sh` 通过；`plan.md` 阶段 5.1 标为已完成。

- [ ] **Step 1: 抬两处版本号**

读 `plugin/.claude-plugin/plugin.json` 与 `.claude-plugin/marketplace.json` 的当前 `version`（本计划写时两处均为 `1.45.5`），各抬最后一位（`1.45.5` → `1.45.6`），用 Edit 改两处；若实施时当前值不是 `1.45.5`，以读到的值为准抬最后一位。

在仓库根执行验证：

```bash
grep -n '"version"' plugin/.claude-plugin/plugin.json .claude-plugin/marketplace.json
```

预期：两处版本号相同。

- [ ] **Step 2: 用新位置的脚本重新生成 `eval.local.yaml`**

在仓库根执行：

```bash
(cd plugin/skills/test-case-design && bash references/评测方案/skill-up/prepare-local.sh ../../../evals/coding-workflow-rules/eval.yaml); echo "exit=$?"
grep -c "@USERPROFILE@" evals/coding-workflow-rules/eval.local.yaml; echo "placeholder_left=$?"
git status --short evals/coding-workflow-rules/ | grep 'eval.local.yaml'; echo "ignored_check=$?"
```

预期：`exit=0`，输出 `已生成 …eval.local.yaml`；`placeholder_left=1`（无残留占位符）；`ignored_check=1`（`git status` 输出里没有它，被 `.gitignore` 忽略）。若生成报错（如本机技能路径缺失），停下按报错报告，不手改配置。

- [ ] **Step 3: 校验受影响配置**

在仓库根执行：

```bash
skill-up validate evals/coding-workflow-rules/eval.yaml
skill-up validate evals/coding-workflow-rules/eval.local.yaml
```

预期：两份都输出有效（`✓ eval.yaml is valid ...`）。

- [ ] **Step 4: 全仓核对旧路径与不该改的内容**

在仓库根执行：

```bash
grep -rn "evals/prepare-local\.sh" --exclude-dir=.git --exclude-dir=.tmp --exclude-dir=runs --exclude-dir=__pycache__ . | cut -c1-160
grep -rn "tests/prepare-local/" --exclude-dir=.git --exclude-dir=.tmp --exclude-dir=runs . | wc -l
```

预期：第一条只列迁移记录文件：`.scratch/eval-skill-path-portable/requirements.md`、`plan.md`、`map.md`、`issues/02-migrate-prepare-local-into-skill.md`、`stages/stage-design-5.1.md`、`stages/stage-plan-5.1.md`（若某些文件没写旧路径字样可不在列）；除此之外没有命中。`tests/prepare-local/` 仍在多处命中（`wc -l` 不为 0），目录名未被误改。

- [ ] **Step 5: 跑全量检查**

在仓库根执行：

```bash
bash tests/run.sh test-case-design
bash checks/verify.sh
```

预期：两者退出码都是 `0`。

- [ ] **Step 6: 更新 `plan.md` 完成记录**

把 `.scratch/eval-skill-path-portable/plan.md` 里阶段 5.1 的标题「### 阶段 5.1：准备脚本迁入技能」改为「### 阶段 5.1：准备脚本迁入技能（已完成）」，并在标题下补引用块，照阶段 1–3 的行文写完成记录：

> 结论来源：[票 02 准备脚本迁入技能随插件分发](issues/02-migrate-prepare-local-into-skill.md)。
>
> 完成记录：设计 [stage-design-5.1.md](stages/stage-design-5.1.md)、实施计划 [stage-plan-5.1.md](stages/stage-plan-5.1.md)；交付 `plugin/skills/test-case-design/references/评测方案/skill-up/prepare-local.sh`、删除 `evals/prepare-local.sh`、改技能内与仓库内引用、`test_example.py` 随动、版本号抬至 <实施时的新值>；`checks/verify.sh` 通过。提交号在用户提交后补记。

提交号一行若用户已提交则写实际提交号，未提交就写「提交号由用户提交后补记」。
