# 阶段 3 实施计划：coding-workflow 选择是否进行 skill-judge 与测评、wayfinder 每次只问一个问题

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** 把 `plugin/skills/coding-workflow/SKILL.md` 按设计五处改成「是否进行」选择分支并加 wayfinder 每次只问一个问题规则，版本号抬到 `1.46.7`，通过全量文本比对与 `checks/verify.sh`。

**Architecture:** 四个串行任务：先改 `SKILL.md` 的 skill-judge 与测评分支（设计第 2、3、5、6、7 处），再改 wayfinder 提问节奏（第 1、4 处），再抬两处版本号（第 8 处），最后做一次「全文 == 原文件只替换设计 8 块的结果」严格比对、范围外 git diff 核对与 `checks/verify.sh`。所有替换文本逐字取自 Spec 的「原」「改为」代码块，不另抄、不改写。

**Tech Stack:** Markdown（`SKILL.md`）；JSON（两个插件清单）；Python 3（命令行内联断言，不落测试文件）；Node（JSON 版本断言）；Git Bash（`checks/verify.sh`）。

**Spec:** `.scratch/coding-workflow-judge-eval-choice/stages/stage-design-3.md`（开头引用了 `architecture-design.md` 与 `high-level-design.md`，均为「本层不适用」的 `Status: frozen` 文档）。下文所有「设计第 N 处」指该 Spec「逐处改动」下标题以 `### N.` 开头的段落。

## Global Constraints

- 只改三个 tracked 文件：`plugin/skills/coding-workflow/SKILL.md`、`plugin/.claude-plugin/plugin.json`、`.claude-plugin/marketplace.json`。`git diff --name-only` 在完成后必须恰好等于这三个路径。
- 替换用 Edit 工具，逐字使用 Spec「原」代码块作 `old_string`、「改为」代码块作 `new_string`；空格与换行固定照块内，不自行调整，不做多余润色，不改未列出的任何段落（含第 4 节总则、需求环节第 1–8 条、第 5 节全文、第 6 节全文、frontmatter）。
- 新规则措辞统一「是否进行」「进行」「不进行」；不使用「是否跳过」「跳过 skill-judge」这类说法；`SKILL.md` 改后不得含子串 `是否跳过`。
- 正文不含非 BMP 字符（码点 > U+FFFF）与变体选择符 U+FE0F。
- 语言判据：本次改的是 Markdown 流程文字与 JSON 版本字符串，无编程语言代码，`shared-skills:language-idioms` 无适用条目，计划与设计均不引用语言判据条目。
- 本需求自身不进行 `skill-judge`（不做判据核对、不出问题清单、交付前不做 skill-judge 复查）与不进行测评（不设测评阶段、不调 `test-case-design`、不调 `/skill-upper`、不改 `evals/`）。
- 不执行 `git add`、`git commit`、`git push`；不新建测试文件或校验脚本文件（断言用 `python -I - <<'EOF'` 内联执行）；临时文件若需落盘只放 `C:/Study/shared-skills/.tmp/coding-workflow-judge-eval-choice/` 并在 Task 4 删除。

## Review Focus

- 用户没明确回答被当成「不进行」：第 9、10 条必须各有一句 `用户没明确回答的按「进行」处理` → 由 Task 1 Step 3 断言（出现次数 == 2）。
- skill-judge 被拆成两次询问、或非技能类需求没问测评 / 被问了 skill-judge → 由 Task 1 Step 3 断言短语计数与第 10 条完整新块逐字在位（第 10 条含 `所有需求（技能类与非技能类）都问`）。
- 文本被「顺手优化」或误改总则、第 5 节、第 6 节 → 由 Task 4 Step 1 做「当前全文 == HEAD 依次替换 Spec 8 对块后的结果」逐字符比对，任何额外字节差异都失败。
- 版本号两处不一致或改了 JSON 其它字段 → 由 Task 3 Step 3 用 node 校验两处等于 `1.46.7` 并与 HEAD 原 JSON 比对除 `version` 外所有字段完全相等。
- 误改范围外文件或仓库现有校验（`70-version-consistency.sh`、`95-coding-workflow-skill.sh` 等）失败 → 由 Task 4 Step 1（`git diff --name-only` 集合断言）与 Task 4 Step 3（`bash C:/Study/shared-skills/checks/verify.sh`）覆盖。

---

### Task 1: 改 `SKILL.md` 的 skill-judge 与测评选择分支

**Files:**
- Modify: `C:/Study/shared-skills/plugin/skills/coding-workflow/SKILL.md`（设计第 2、3、5、6、7 处）

**Interfaces:**
- Consumes: Spec「逐处改动」`### 2.`、`### 3.`、`### 5.`、`### 6.`、`### 7.` 段内的「原」「改为」代码块（其中 `### 3.` 有 2 个「原」块和 2 个「改为」块，按前后顺序一一配对）。
- Produces: `SKILL.md` 中第 9 条改好、第 10 条为 `**测评**`、第 11 条为 `**术语与 ADR**`，流程图测评与交付前复查行含「选择进行」条件，写 `plan.md` 测评句与交付前复查段改好。供 Task 4 全文比对读取。

- [ ] **Step 1: 跑 RED 断言，确认这 6 对替换尚未写入**

Run（在 Git Bash 执行）：

```bash
python -I - <<'EOF'
import re, pathlib
root = pathlib.Path("C:/Study/shared-skills")
cur = open(root/"plugin/skills/coding-workflow/SKILL.md", encoding="utf-8", newline="").read()
des = open(root/".scratch/coding-workflow-judge-eval-choice/stages/stage-design-3.md", encoding="utf-8").read()
sec = des.split("**逐处改动**", 1)[1].split("## What's left to the builder", 1)[0]
news = []
for m in re.finditer(r"### (\d+)\. .*?\n(.*?)(?=\n### |\Z)", sec, flags=re.S):
    num = int(m.group(1))
    if num in {2, 3, 5, 6, 7}:
        b = [x.rstrip("\n") for x in re.findall(r"```[^\n]*\n(.*?)```", m.group(2), flags=re.S)]
        news += ([b[2], b[3]] if num == 3 else [b[1]])
missing = [n.splitlines()[0][:30] for n in news if cur.count(n) != 1]
assert not missing, f"未就位的新文本块: {missing}"
print("PASS")
EOF
```

Expected: FAIL（退出码非 0，`AssertionError: 未就位的新文本块: [...]`，列出 6 个首行片段）。注意若提前手工改过才会 PASS，正常起点必须 FAIL。

- [ ] **Step 2: 用 Edit 逐对替换设计第 2、3、5、6、7 处**

在 `C:/Study/shared-skills/plugin/skills/coding-workflow/SKILL.md` 上按下列顺序调用 Edit（每次 `old_string` 取对应段「原」代码块全文，`new_string` 取对应「改为」代码块全文，保留块内换行、不含代码块围栏）：

1. `### 2.`：第 1 个「原」块 → 第 1 个「改为」块（流程图技能类需求判断段）。
2. `### 3.`：第 1 个「原」块（`   ├── 测评阶段（有测评时）…`）→ 第 1 个「改为」块。
3. `### 3.`：第 2 个「原」块（`交付前复查（仅技能类需求…`）→ 第 2 个「改为」块。
4. `### 5.`：第 1 个「原」块（第 9–10 条整段）→ 第 1 个「改为」块（含第 9、10、11 条）。
5. `### 6.`：第 1 个「原」块（写 `plan.md` 测评句）→ 第 1 个「改为」块。
6. `### 7.`：第 1 个「原」块（交付前复查段）→ 第 1 个「改为」块。

顺序按文中行号从前到后；每次 Edit 默认替换 1 处（`replace_all` 不启用，Edit 工具会校验唯一匹配）。

- [ ] **Step 3: 跑 GREEN 断言与关键短语计数**

Run：

```bash
python -I - <<'EOF'
import re, pathlib
root = pathlib.Path("C:/Study/shared-skills")
cur = open(root/"plugin/skills/coding-workflow/SKILL.md", encoding="utf-8", newline="").read()
des = open(root/".scratch/coding-workflow-judge-eval-choice/stages/stage-design-3.md", encoding="utf-8").read()
sec = des.split("**逐处改动**", 1)[1].split("## What's left to the builder", 1)[0]
news = []
for m in re.finditer(r"### (\d+)\. .*?\n(.*?)(?=\n### |\Z)", sec, flags=re.S):
    num = int(m.group(1))
    if num in {2, 3, 5, 6, 7}:
        b = [x.rstrip("\n") for x in re.findall(r"```[^\n]*\n(.*?)```", m.group(2), flags=re.S)]
        news += ([b[2], b[3]] if num == 3 else [b[1]])
for n in news:
    assert cur.count(n) == 1, n.splitlines()[0][:40]
assert cur.count("用户没明确回答的按「进行」处理") == 2
assert cur.count("选项为「进行」（默认）与「不进行」") == 2
assert cur.count("询问是否进行 skill-judge") == 1
assert cur.count("询问用户本次是否进行 skill-judge") == 1
assert "是否跳过" not in cur
assert not re.search(r"(?m)^10\. \*\*术语与 ADR\*\*", cur)
assert re.search(r"(?m)^11\. \*\*术语与 ADR\*\*", cur)
print("PASS")
EOF
```

Expected: 输出 `PASS`，退出码 0。

### Task 2: 改 `SKILL.md` 的 wayfinder 每次只问一个问题规则

**Files:**
- Modify: `C:/Study/shared-skills/plugin/skills/coding-workflow/SKILL.md`（设计第 1、4 处）

**Interfaces:**
- Consumes: Task 1 已改完的 `SKILL.md`（本任务改的位置与 Task 1 不重叠）以及 Spec「逐处改动」`### 1.`、`### 4.` 的「原」「改为」代码块。
- Produces: 第 3 节流程图首行下含 `本流程 wayfinder 阶段向用户提问：每次只问一个问题，等回答再问下一个，每题给推荐答案`；第 4 节 wayfinder 段末含 `每次只问一个问题` 与 `不重复问已答的`。供 Task 4 全文比对读取。

- [ ] **Step 1: 跑 RED 断言，确认这两处尚未写入**

Run：

```bash
python -I - <<'EOF'
import re, pathlib
root = pathlib.Path("C:/Study/shared-skills")
cur = open(root/"plugin/skills/coding-workflow/SKILL.md", encoding="utf-8", newline="").read()
des = open(root/".scratch/coding-workflow-judge-eval-choice/stages/stage-design-3.md", encoding="utf-8").read()
sec = des.split("**逐处改动**", 1)[1].split("## What's left to the builder", 1)[0]
news = []
for m in re.finditer(r"### (\d+)\. .*?\n(.*?)(?=\n### |\Z)", sec, flags=re.S):
    if int(m.group(1)) in {1, 4}:
        b = [x.rstrip("\n") for x in re.findall(r"```[^\n]*\n(.*?)```", m.group(2), flags=re.S)]
        news.append(b[1])
missing = [n.splitlines()[0][:30] for n in news if cur.count(n) != 1]
assert not missing, f"未就位的新文本块: {missing}"
print("PASS")
EOF
```

Expected: FAIL（`AssertionError: 未就位的新文本块: [...]`，含这 2 个新块首行片段）。

- [ ] **Step 2: 用 Edit 替换设计第 1、4 处**

在 `C:/Study/shared-skills/plugin/skills/coding-workflow/SKILL.md` 上：

1. `### 1.`：「原」代码块 → 「改为」代码块（流程图首段，含新加的提问节奏行）。
2. `### 4.`：「原」代码块 → 「改为」代码块（第 4 节「`mattpocock-skills:wayfinder`」段，段末追加规则）。注意此时该段「原」块在文件中作为前缀仍存在，Edit 用整段原块精确匹配后整段替换即可。

- [ ] **Step 3: 跑 GREEN 断言**

Run：

```bash
python -I - <<'EOF'
import re, pathlib
root = pathlib.Path("C:/Study/shared-skills")
cur = open(root/"plugin/skills/coding-workflow/SKILL.md", encoding="utf-8", newline="").read()
des = open(root/".scratch/coding-workflow-judge-eval-choice/stages/stage-design-3.md", encoding="utf-8").read()
sec = des.split("**逐处改动**", 1)[1].split("## What's left to the builder", 1)[0]
for m in re.finditer(r"### (\d+)\. .*?\n(.*?)(?=\n### |\Z)", sec, flags=re.S):
    if int(m.group(1)) in {1, 4}:
        b = [x.rstrip("\n") for x in re.findall(r"```[^\n]*\n(.*?)```", m.group(2), flags=re.S)]
        assert cur.count(b[1]) == 1, b[1][:30]
print("PASS")
EOF
```

Expected: 输出 `PASS`，退出码 0。

### Task 3: 抬两处插件版本号至 `1.46.7`

**Files:**
- Modify: `C:/Study/shared-skills/plugin/.claude-plugin/plugin.json`（`version` 字段）
- Modify: `C:/Study/shared-skills/.claude-plugin/marketplace.json`（`plugins` 内 shared-skills 项的 `version` 字段）

**Interfaces:**
- Consumes: Spec `### 8.`；当前两处 `version` 均为 `"1.46.6"`。
- Produces: 两个 JSON 中对应 `version` 均为字符串 `"1.46.7"`，JSON 其余字段不变。供 Task 4 与 `70-version-consistency.sh` 校验。

- [ ] **Step 1: 跑 RED 断言，确认当前版本不是 `1.46.7`**

Run：

```bash
node -e 'const fs=require("fs");const a=JSON.parse(fs.readFileSync("C:/Study/shared-skills/plugin/.claude-plugin/plugin.json","utf8")).version;const j=JSON.parse(fs.readFileSync("C:/Study/shared-skills/.claude-plugin/marketplace.json","utf8"));const b=j.plugins.find(p=>p.name==="shared-skills").version;if(a!=="1.46.7"||b!=="1.46.7"){console.error("version not 1.46.7:",a,b);process.exit(1)}console.log("PASS");'
```

Expected: FAIL，输出 `version not 1.46.7: 1.46.6 1.46.6`，退出码 1。

- [ ] **Step 2: 用 Edit 改两处 version**

1. 在 `C:/Study/shared-skills/plugin/.claude-plugin/plugin.json` 把 `  "version": "1.46.6",` 改为 `  "version": "1.46.7",`。
2. 在 `C:/Study/shared-skills/.claude-plugin/marketplace.json` 把 `plugins` 里本插件那一项的 `      "version": "1.46.6",` 改为 `      "version": "1.46.7",`。

- [ ] **Step 3: 跑 GREEN 断言（版本一致且其余字段未变）**

Run：

```bash
python -I - <<'EOF'
import json, subprocess
def load_head(rel):
    return json.loads(subprocess.check_output(["git", "-C", "C:/Study/shared-skills", "show", f"HEAD:{rel}"]).decode("utf-8"))
pj_rel = "plugin/.claude-plugin/plugin.json"
mj_rel = ".claude-plugin/marketplace.json"
pj = json.load(open(f"C:/Study/shared-skills/{pj_rel}", encoding="utf-8"))
mj = json.load(open(f"C:/Study/shared-skills/{mj_rel}", encoding="utf-8"))
assert pj["version"] == "1.46.7"
entry = [p for p in mj["plugins"] if p["name"] == "shared-skills"]
assert len(entry) == 1 and entry[0]["version"] == "1.46.7"
pj_old, mj_old = load_head(pj_rel), load_head(mj_rel)
pj_expect = dict(pj_old, version="1.46.7")
mj_expect = dict(mj_old, plugins=[dict(p, version="1.46.7") if p["name"] == "shared-skills" else p for p in mj_old["plugins"]])
assert pj == pj_expect and mj == mj_expect
print("PASS")
EOF
```

Expected: 输出 `PASS`，退出码 0。

### Task 4: 全量核对与仓库校验

**Files:**
- Modify: 无（只读核对；不修改交付文件，不修改测试与校验文件）

**Interfaces:**
- Consumes: Task 1、2 改好的 `plugin/skills/coding-workflow/SKILL.md`；Task 3 改好的两个 JSON；本需求目录 `.scratch/coding-workflow-judge-eval-choice/` 下的 `requirements.md`、`nonfunctional-requirements.md`、`plan.md` 与 `stages/stage-design-3.md`。
- Produces: 校验通过的命令输出（对话报告用），无新文件。

- [ ] **Step 1: 全文字节级期望比对、字符范围与改动文件范围核对**

Run：

```bash
python -I - <<'EOF'
import re, difflib, subprocess, pathlib
root = pathlib.Path("C:/Study/shared-skills")
skill_rel = "plugin/skills/coding-workflow/SKILL.md"
head = subprocess.check_output(["git", "-C", str(root), "show", f"HEAD:{skill_rel}"]).decode("utf-8")
cur = open(root/skill_rel, encoding="utf-8", newline="").read()
des = open(root/".scratch/coding-workflow-judge-eval-choice/stages/stage-design-3.md", encoding="utf-8").read()
sec = des.split("**逐处改动**", 1)[1].split("## What's left to the builder", 1)[0]
pairs = []
for m in re.finditer(r"### (\d+)\. .*?\n(.*?)(?=\n### |\Z)", sec, flags=re.S):
    num = int(m.group(1))
    b = [x.rstrip("\n") for x in re.findall(r"```[^\n]*\n(.*?)```", m.group(2), flags=re.S)]
    if num == 3:
        pairs += [(b[0], b[2]), (b[1], b[3])]
    elif num != 8:
        pairs += [(b[0], b[1])]
assert len(pairs) == 8, len(pairs)
expected = head
for o, n in pairs:
    assert expected.count(o) == 1, o[:30]
    expected = expected.replace(o, n)
if cur != expected:
    diff = list(difflib.unified_diff(expected.splitlines(), cur.splitlines(), lineterm="", n=1))
    raise AssertionError("SKILL.md 超出设计 8 处替换的差异:\n" + "\n".join(diff[:40]))
for rel in [skill_rel, "plugin/.claude-plugin/plugin.json", ".claude-plugin/marketplace.json"]:
    t = open(root/rel, encoding="utf-8", newline="").read()
    assert not any(ord(ch) > 0xFFFF or ord(ch) == 0xFE0F for ch in t), f"非BMP/FE0F: {rel}"
changed = subprocess.check_output(["git", "-C", str(root), "diff", "--name-only"]).decode("utf-8").split()
assert sorted(changed) == sorted([skill_rel, "plugin/.claude-plugin/plugin.json", ".claude-plugin/marketplace.json"]), changed
print("PASS")
EOF
```

Expected: 输出 `PASS`，退出码 0（若失败，AssertionError 会打印前 40 行偏差 diff，按偏差把多余改动退回、缺漏补上后重跑本步）。

- [ ] **Step 2: 本需求自应用一致核对（skill-judge 与测评均为「不进行」）**

Run：

```bash
python -I - <<'EOF'
import re, pathlib
base = pathlib.Path("C:/Study/shared-skills/.scratch/coding-workflow-judge-eval-choice")
req = (base/"requirements.md").read_text(encoding="utf-8")
nfr = (base/"nonfunctional-requirements.md").read_text(encoding="utf-8")
plan = (base/"plan.md").read_text(encoding="utf-8")
for name, doc in [("requirements.md", req), ("nonfunctional-requirements.md", nfr)]:
    m = re.search(r"(?m)^## Status\n+(.*)$", doc)
    assert m and m.group(1).strip() == "ready", f"{name} Status 非 ready"
sec = req.split("## 改动项与改动边界", 1)[1].split("## 正常结果", 1)[0]
assert re.search(r"(?m)^\| skill-judge \| 本需求自身选择：不进行 \|$", sec)
assert re.search(r"(?m)^\| 测评 \| 本需求自身选择：不进行 \|$", sec)
stage_bodies = plan.split("\n### 阶段 ")[1:]
types = [b.split("**类型**：", 1)[1].splitlines()[0].strip() for b in stage_bodies if "**类型**：" in b]
assert "测评" not in types, types
print("PASS")
EOF
```

Expected: 输出 `PASS`，退出码 0。

- [ ] **Step 3: 跑仓库校验脚本**

Run：

```bash
bash C:/Study/shared-skills/checks/verify.sh
```

Expected: 退出码 0，末尾输出 `全部通过`（本次 tracked 改动会命中 `70-version-consistency.sh`、`75-include-manifest.sh`、`90-test-case-design.sh`、`95-coding-workflow-skill.sh` 等 watch 到 `plugin/` 的模块）。
若失败：如实保留并报告完整失败输出；不擅自改 `checks/`、`tests/`、`evals/`、`plugin/rules/` 等范围外文件，停下把失败交回主持会话判断（只有确认是本次三个目标文件引起时，才修正这三个目标文件并重跑 Task 4 全部步骤）。

- [ ] **Step 4: 清理临时目录并确认无残留未跟踪临时文件**

Run：

```bash
rm -rf C:/Study/shared-skills/.tmp/coding-workflow-judge-eval-choice && git -C C:/Study/shared-skills status --porcelain
```

Expected: 命令退出码 0；`git status --porcelain` 只有已知的流程产物目录 `?? .scratch/coding-workflow-judge-eval-choice/` 与三个目标文件的 `M ` 行，没有 `.tmp/` 或其它文件。全程未执行 `git add` / `git commit`。
