# 阶段 3 方案说明重排与技能文档同步 Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** 按阶段 3 设计改 `test-case-design` 的四份参考文档（重排并补写 `方案说明.md`、改 `文档模板.md` 第十节、补 `harness/claude-code/说明.md` 第一节、同步 `实施方案规格说明.md` 的章节引用）并抬插件版本号，使多轮用例默认用模拟用户、不同测试方式怎么选写进技能。

**Architecture:** 先把 `方案说明.md` 按八节重排并搬、补、删（它是「不同测试方式怎么选」「模型与凭据」等章节名的源头），再按它改 `文档模板.md` 第十节、`harness/claude-code/说明.md` 第一节、`实施方案规格说明.md` 的章节引用，最后抬版本号并跑 `bash checks/verify.sh`。全是 Markdown 文字，不改代码、测试与评测配置。

**Tech Stack:** Markdown、Bash、Claude Code 插件。

**Spec:** `.scratch/test-case-design-user-simulator/stages/stage-design-3.md`

## Global Constraints

- 六份通用稿不动：`文档模板.md` 前九节、`技术/场景测试.md`、`流程.md`、`覆盖率与完成准则.md`、`文档示例.md`。
- 不改 `evals/`、上游 `C:\Study\skill-up`、已安装副本（插件缓存与 `~/.claude/skills/skill-upper/`）、`plugin/skills/test-case-design/scripts/`、`tests/test-case-design/`、其它技能。
- 事实以 `/skill-upper` 的 `references/` 为准；字段的填法与凭据细节不复述，只在正文给指引；票 02 明列的事实（如 `max_turns` 默认 10、模拟用户每次调用超时默认 30 秒）照写；核对不到就标「待确认」，不照印象写。
- 同一件事只写一处；搬家不丢原有信息（数字、限制、例外条件、命令）。
- 正文中文、平白；术语照技能既有叫法（测试项、说明块、通用稿、落成、判据、运行目录、收尾）。
- 语言判据依据：本需求是文档改动，不涉及 Erlang 代码，不引用 `shared-skills:language-idioms` 的条目。
- 交付前把 `plugin/.claude-plugin/plugin.json` 与 `.claude-plugin/marketplace.json` 的版本号从 `1.45.16` 一起抬最后一位到 `1.45.17`，两处一致。
- 本批不自动提交；提交与否由用户决定，提交信息不加 AI 署名。
- 实施完 `bash checks/verify.sh` 必须通过。

## Review Focus

- 搬家时丢了旧节里的信息：数字（`300`、`1.0` 这类）、限制条件、例外、命令与字段名，以及「别让被测和判官做无关的事」里逐条的例子。
- 把 `/skill-upper` 的字段用法或默认值抄回 `方案说明.md`（该给指引的只写一句指引）。
- 自指节号没改全：`方案说明.md` 里还留着「见本文件第四节」「第六节」「第七节」这类旧节号指代。
- `文档模板.md` 前九节或第十节其它文字被误改；第 425 行仍列着旧事实例子或例子被改坏。
- 版本号只改一处，或把中间位抬成 2 而不是最后一位；版本号之外误改清单其它字段。

---

### Task 1: 重排并补写 `方案说明.md`

**Files:**
- Modify: `plugin/skills/test-case-design/references/评测方案/skill-up/方案说明.md`

**Interfaces:**
- Consumes: 无。
- Produces: 八个 `##` 章节，标题依次为 `## 一、事实与后果`、`## 二、不同测试方式怎么选`、`## 三、用户的输入怎么摆（含仅用户调用技能）`、`## 四、环境与路径`、`## 五、模型与凭据`、`## 六、判据与无关动作`、`## 七、「跑不了原样」那几条怎么写`、`## 八、跑测（超时、调试与验收）`；这些章节名供 Task 2、Task 4 引用。文首的 `# skill-up 方案说明` 标题与第 3 行导语不动。

- [ ] **Step 1: 确认现有七节与锚点**

Run:
```bash
grep -n "^## " plugin/skills/test-case-design/references/评测方案/skill-up/方案说明.md
```

Expected: 七节，标题为「一、七条事实，七条后果」「二、「跑不了原样」那几条怎么写」「三、模型栏写角色别名」「四、跑测的运行目录放到用户主目录和仓库之外」「五、超时取五分钟」「六、仅用户调用的技能（落成侧）」「七、别让被测和判官做无关的事」。

- [ ] **Step 2: 按设计文档的「一、`方案说明.md` 的具体内容」重写整份文档**

按 `.scratch/test-case-design-user-simulator/stages/stage-design-3.md` 的「一、方案说明.md 的具体内容」逐节写，搬移对应关系如下：

- 一、事实与后果：原标题「七条事实，七条后果」改「事实与后果」；删「多轮只收 `user` 角色」整行；其余六行原样保留；表前引语保留；表后的「落成前核对一遍」两条挪到第四节。
- 二、不同测试方式怎么选：新增；写出选型规则（单轮 `input.prompt`；多轮默认自主模拟 `input.prompt` ＋ `user_simulator.scenario`；整条台词已全部确定、不依赖被测回答才用 `input.turns` 固定台词；个别轮次固定一句话用固定 `content` 混合，其余轮由模拟用户接）与配套判据写法（只评价被测、不钉模拟用户会说的台词、不依赖轮数；运行中模拟用户跑偏算用例设计问题），并给 `/skill-upper` 的 `references/case-yaml.md`「Multi-turn conversation」「Simulated user replies」两节的指引。
- 三、用户的输入怎么摆（含仅用户调用技能）：先写多轮与模拟用户的五条（固定开场在 `input.prompt`（算第一轮）、多轮不写 `input.turns`；case 级场景只有 `user_simulator.scenario` 一处、无结构化事实字段、事实写成散文；模拟用户看得到完整会话历史、后续回复由它生成、也能自己决定何时停；混合时 `scenario` 可与 `input.turns` 共存、`turn.respond` 是给模拟器的本轮指令、固定 `content` 与模拟轮可混排；模拟用户消息以 `user` 角色进会话记录），再放原第六节「仅用户调用的技能（落成侧）」的落成做法（装在哪、落到配置的哪一处、探针怎么跑、判据可以落在会话记录里的斜杠调用标记上）；原第六节末条「写第七份「说明」块的跑测命令：带 `TMP`、`TEMP`」改为指向本文件「四、环境与路径」与「八、跑测」，不重复命令。
- 四、环境与路径：原第四节开头两段、`TMP`／`TEMP` 干净目录的两条条件、清单位置由跑测的人选、带 `TMP`／`TEMP` 的跑测命令、`~/.config/skill-up/config.yaml` 的 `env` 段与 `env -u TMP -u TEMP`、"Linux 与 macOS" 说明、「跑一遍看会话记录」核对；加上从第一节搬来的「落成前核对一遍」两条。原第四节的「跑测分两种」与调试跑命令行挪到第八节。
- 五、模型与凭据：原第三节全部条目，加 02 的模拟用户模型与凭据（eval 级 `user_simulator` 的 `provider`、`protocol`、`model`、`timeout_seconds`；不复用被测与判官模型；凭据走它自己一路，不占用被测的 `--api-key`，密钥不写进配置；指引到 `/skill-upper` 的 `references/eval-yaml.md`「Independent user simulator model」）。
- 六、判据与无关动作：原第七节内容。
- 七、「跑不了原样」那几条怎么写：原第二节内容。
- 八、跑测（超时、调试与验收）：原第五节「超时取五分钟」、原第四节「跑测分两种：调试跑与正式验收跑」与调试跑命令行、02 的三条（`max_turns` 是硬上限、默认 10，超限是执行错误不是截断；整条用例一个超时预算，模拟用户每次调用另有自己的超时、默认 30 秒；诊断看每轮的 `source` 与 `stop_reason`）。

- [ ] **Step 3: 验证结构与旧内容**

Run:
```bash
grep -n "^## " plugin/skills/test-case-design/references/评测方案/skill-up/方案说明.md
grep -n "多轮只收" plugin/skills/test-case-design/references/评测方案/skill-up/方案说明.md
grep -n "见本文件第[四五六七八]节\|见本文件第四节\|本文件第六节\|本文件第七节" plugin/skills/test-case-design/references/评测方案/skill-up/方案说明.md
```

Expected: 第一条输出八个 `##` 标题且与上面 Interfaces 一致；第二条无输出；第三条无输出（旧自指节号已改）。

- [ ] **Step 4: 人工核对 diff，确认没有丢信息、没有复述字段细节**

Run:
```bash
git diff -- plugin/skills/test-case-design/references/评测方案/skill-up/方案说明.md
```

Expected: 每个旧条目的意思都能在新章节找到对应；没有把 `max_turns` 默认值以外的字段说明抄进来；字段用法与凭据细节只写指引。

- [ ] **Step 5: 不提交**

本批不自动提交。

---

### Task 2: 改 `文档模板.md` 第十节

**Files:**
- Modify: `plugin/skills/test-case-design/references/文档模板.md`

**Interfaces:**
- Consumes: Task 1 产出的章节名「不同测试方式怎么选」「事实与后果」「模型与凭据」。
- Produces: `文档模板.md` 第十节「说明」必写清单的新条目与第 425 行的改法，供阶段 4 之后的产出遵守。

- [ ] **Step 1: 定位说明清单与第 425 行**

Run:
```bash
grep -n "消息与上下文怎么渲染\|判据分几层、怎么落到这套方案的判官上\|判据的通过口径\|多轮只收" plugin/skills/test-case-design/references/文档模板.md
```

Expected: 命中「说明」清单里的对应四条，其中「多轮只收」只出现在第 425 行的一句话里。

- [ ] **Step 2: 改「说明」的必写清单与第 425 行**

按 `.scratch/test-case-design-user-simulator/stages/stage-design-3.md` 的「二、`文档模板.md` 第十节」：

1. 在「消息与上下文怎么渲染（用户的输入怎么拼、技能或配置怎么进上下文）」这一条之前插入：

```markdown
- **不同测试方式怎么选**：写清本批用了哪些测试方式（单轮固定输入、固定多轮剧本、混合、自主模拟用户），哪些用例或轮次是固定剧本的例外、为什么。选型与配套判据写法见同目录 `references/评测方案/<方案名>/方案说明.md` 的「不同测试方式怎么选」一节
```

2. 把「消息与上下文怎么渲染（用户的输入怎么拼、技能或配置怎么进上下文）」一条改为：

```markdown
- 消息与上下文怎么渲染（用户的输入怎么拼、技能或配置怎么进上下文）：多轮用模拟用户时，写明开场句与 `input.prompt` 的对应、`user_simulator.scenario` 里写了哪些事实与回答规则（含主动性）、`max_turns`
```

3. 在其后加一条：

```markdown
- **模型与凭据**：判官、被测与模拟用户各用哪个模型、凭据从哪来；模拟用户的模型与凭据照同目录 `references/评测方案/<方案名>/方案说明.md` 的「模型与凭据」一节写
```

4. 判据两条（「判据分几层、怎么落到这套方案的判官上」「判据的通过口径」）不动。
5. 第 425 行「跑不了原样的那几条」一条里，把括号列举旧事实的那段改成只指向总表：

```markdown
**事实从同目录的 `references/评测方案/<方案名>/方案说明.md` 的「事实与后果」总表里取，不靠实测**——那份里写着的直接引；那份里没写到的，标成「待确认」，不写成事实
```

- [ ] **Step 3: 验证只改第十节**

Run:
```bash
grep -n "不同测试方式怎么选\|模型与凭据\|user_simulator.scenario\|多轮只收\|事实与后果" plugin/skills/test-case-design/references/文档模板.md
git diff --stat -- plugin/skills/test-case-design/references/文档模板.md
git diff -U0 -- plugin/skills/test-case-design/references/文档模板.md | grep "^@@"
```

Expected: `不同测试方式怎么选`、`模型与凭据`、`user_simulator.scenario`、`事实与后果` 各命中新增或改写的条目；`多轮只收` 无输出；diff 的 `@@` 行号都落在第十节（第 315 行之后）。

- [ ] **Step 4: 不提交**

本批不自动提交。

---

### Task 3: `harness/claude-code/说明.md` 第一节补多轮斜杠规则

**Files:**
- Modify: `plugin/skills/test-case-design/references/harness/claude-code/说明.md`

**Interfaces:**
- Consumes: 无。
- Produces: 第一节的「多轮用例只在第一轮写 `/技能名`」写法规则；第二节不动。

- [ ] **Step 1: 定位第一节第一段**

Run:
```bash
grep -n "第一轮输入以 \`/技能名\` 开头\|^## " plugin/skills/test-case-design/references/harness/claude-code/说明.md
```

Expected: 第一节（`## 一、测试用例规格说明的「输入」栏怎么写`）下找到「第一轮输入以 `/技能名` 开头」那一句。

- [ ] **Step 2: 在第一段之后加一段写法规则**

插入：

```markdown
**多轮用例只在第一轮写 `/技能名`**：固定多轮写在第一条 `turns` 的 `content` 开头，模拟用户写在 `input.prompt` 开头；技能在第一轮载入后在同一会话里接着跑，后续轮按普通用户的话写，不写 `/技能名`；模拟用户的 scenario 里也不写斜杠命令。这条是写法规则，不写成机制事实（多轮 `--resume` 下斜杠调用是否同样有效没有实测）。
```

- [ ] **Step 3: 验证**

Run:
```bash
grep -n "多轮用例只在第一轮写" plugin/skills/test-case-design/references/harness/claude-code/说明.md
git diff --stat -- plugin/skills/test-case-design/references/harness/claude-code/说明.md
```

Expected: 新段在第一节内；第二节「测试环境需求的环境项怎么写」未改。

- [ ] **Step 4: 不提交**

本批不自动提交。

---

### Task 4: 同步 `实施方案规格说明.md` 的章节引用

**Files:**
- Modify: `plugin/skills/test-case-design/references/实施方案规格说明.md`

**Interfaces:**
- Consumes: Task 1 的新章节名（环境与路径、跑测（超时、调试与验收）、用户的输入怎么摆（含仅用户调用技能）、判据与无关动作、不同测试方式怎么选）。
- Produces: 第 13 行按章节名引用 `方案说明.md`，不再写旧节号。

- [ ] **Step 1: 定位旧引用**

Run:
```bash
grep -n "方案说明第四节\|第六节写仅用户调用\|第七节写别让被测和判官" plugin/skills/test-case-design/references/实施方案规格说明.md
```

Expected: 命中第 13 行那一整段。

- [ ] **Step 2: 把旧节号引用改为按章节名引用**

把「方案说明第四节写跑测命令怎么带 `TMP`、`TEMP`（运行目录放到用户主目录和仓库之外）以及调试跑与正式验收跑的区分（`--include-case-name`、`-debug` 输出目录、失败后新开批次），第六节写仅用户调用的技能在 skill-up 落成侧的装法、落点与探针，第七节写别让被测和判官做无关的事——写「说明」块、设计「输入」栏与夹具时照这几节。」改为按新章节名引用：

- 「环境与路径」写运行目录怎么放到用户主目录和仓库之外（`TMP`、`TEMP`）；
- 「跑测（超时、调试与验收）」写跑测命令与调试跑、正式验收跑的区分（`--include-case-name`、`-debug` 输出目录、失败后新开批次）；
- 「用户的输入怎么摆（含仅用户调用技能）」写仅用户调用的技能在 skill-up 落成侧的装法、落点与探针；
- 「判据与无关动作」写别让被测和判官做无关的事；
- 「不同测试方式怎么选」写单轮、固定多轮、混合、模拟用户的选法。

末尾「写「说明」块、设计「输入」栏与夹具时照这几节」保留。

- [ ] **Step 3: 验证**

Run:
```bash
grep -n "方案说明第[一二三四五六七八]节\|第四节写\|第六节写\|第七节写" plugin/skills/test-case-design/references/实施方案规格说明.md
grep -n "环境与路径\|跑测（超时、调试与验收）\|不同测试方式怎么选" plugin/skills/test-case-design/references/实施方案规格说明.md
```

Expected: 第一条无输出；第二条命中第 13 行改后的引用。

- [ ] **Step 4: 不提交**

本批不自动提交。

---

### Task 5: 抬版本号、全量校验、写完成记录

**Files:**
- Modify: `plugin/.claude-plugin/plugin.json`
- Modify: `.claude-plugin/marketplace.json`
- Modify: `.scratch/test-case-design-user-simulator/plan.md`

**Interfaces:**
- Consumes: Task 1–4 的全部改动。
- Produces: 版本号 `1.45.17` 两处一致；校验通过；`plan.md` 阶段 3 的完成记录。

- [ ] **Step 1: 确认当前版本号**

Run:
```bash
grep -n '"version"' plugin/.claude-plugin/plugin.json .claude-plugin/marketplace.json
```

Expected: 两处都是 `1.45.16`。

- [ ] **Step 2: 两处一起改为 `1.45.17`**

把 `plugin/.claude-plugin/plugin.json` 与 `.claude-plugin/marketplace.json` 的 `"version": "1.45.16"` 改为 `"version": "1.45.17"`，其它字段不动。

- [ ] **Step 3: 跑仓库校验**

Run:
```bash
bash checks/verify.sh
```

Expected: 全部通过，退出码 0；若某个检查因本次改动失败，修到通过，不改范围外文件。

- [ ] **Step 4: 确认没有范围外文件被改**

Run:
```bash
git status --short
```

Expected: 改动只有本节 Task 1–4 的四个技能文档、两个版本号文件与 `.scratch/test-case-design-user-simulator/` 下的文件；`evals/`、`C:\Study\skill-up`、其它技能未动。

- [ ] **Step 5: 在 `plan.md` 阶段 3 补完成记录，不提交**

在 `.scratch/test-case-design-user-simulator/plan.md` 的阶段 3 标题下加引用块记录：改了哪几份文件、版本号两处 `1.45.16` → `1.45.17`、`bash checks/verify.sh` 通过；提交号由用户提交后补记。本批不自动提交。
