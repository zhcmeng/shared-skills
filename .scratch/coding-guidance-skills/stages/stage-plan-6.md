# language-idioms Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.
> 执行时使用 `superpowers:subagent-driven-development`（推荐，分任务实施和评审）或 `superpowers:executing-plans`（当前会话直接实施），按复选框记录进度。

**Goal:** 新建 `language-idioms` 技能，提供目标语言的机制事实与三档判据，先做 Erlang 34 条，让正在写 Erlang 的模型知道哪些写法会出错、哪些只是性能退化。

**Architecture:** 技能是上下文提供者，两份文件：`SKILL.md` 说明这门技能做什么、三档判据怎么分、按目标语言读 `references/<language>.md`、与其它技能的分界；`references/erlang.md` 是 34 条条目，按四组组织，每条写条目名、语言特性事实、判据、后果。不发起对话、不写文件、不做审核。

**Tech Stack:** Markdown、Git、Node.js（静态核对）、Python（测试设计检查器）、`shared-skills:test-case-design` 和 `skill-up`（评测）。

**Spec:** [阶段 6 设计](stage-design-6.md)

## Global Constraints

全阶段都遵守：

- 技能不发起对话、不接管流程、不写文件、不做审核、不写审核记录。审核由执行技能的审核代理做。
- `SKILL.md` 的 frontmatter 只有 `name` 和 `description` 两行，`description` 只写何时使用。
- 技能里没有机械门禁、linter、严格模式、复杂度与长度规则、编译警告；没有气味扫描与外来写法审查。
- 参考文件里没有官方文档出处。文件头只写「按 OTP 29.0.5 核对」与版本条件的使用提醒。
- 条目 34 条，四组分布 24 / 5 / 3 / 2，条目名照本计划 Task 1 步骤 3 的清单。实施者可以微调措辞，不得增删条目，不得改变分组。
- 每条四样：条目名、语言特性事实、判据、后果。代码示例只在「不看代码就说不清」时保留。
- 三档判据的说明只写在 `SKILL.md`，参考文件里不重复。
- 评测配置的 `judge.pass_threshold` 设为 `1.0`；同一批完整用例跑三遍，每次的每条用例、每条判据都要通过。`FAIL` 或 `ERROR` 都不算通过。
- 不改 `coding-workflow.md`（阶段 7.1）、不改第三方技能、不改其它五门技能。
- 提交要用户授权。没有授权就在阶段总表注明「未提交」，以后再补提交号。
- 在执行阶段的 Git 工作目录里运行下面的命令。每次打开新命令会话时，先设置路径变量：

```bash
repo="$(git -C "$PWD" rev-parse --show-toplevel)"
batch="$repo/evals/language-idioms"
design="$batch/test-case-design"
checker="$repo/plugin/skills/test-case-design/scripts"
source_page="C:/Study/work/pages/Erlang-R29注意点.md"
```

## Review Focus

下面五种易错情形由任务 2 逐项验证：

1. 模型把第二档「默认做法」当成铁律，或把第一档 A「会出错」当成可权衡的建议：判据要能分档，回复里不能把第一档说成「建议」。（三档判据的分档）
2. 引用条目时写编号而不是条目名：条目编号会随增删变化，实施计划与设计文档里写条目名。（票 04 五.1）
3. 带版本条件的条目（`receive after` 49.7 天上限、`maybe` 自 OTP 27、`is_integer/3` 是 OTP 29 新增、`native records` 仍是实验特性、`processes_iterator` 自 OTP 28、`update_counter` 的 Default 自 OTP 29、优先级消息自 OTP 28、`suspend_process` 的 OTP 28/29）丢掉了版本条件：换版本后判据会失效。（版本条件）
4. 把「该设计成什么样」当成语言判据：例如主张用哪种并发模型、进程怎么切分。这些归 `architecture-design` 与 `detailed-design`，本技能只给机制事实与代价。（技能分界）
5. 条目里出现 Erlang 没有的语法或从别的语言搬来的规则：参考文件是给模型读的事实，写错比不写更坏。（事实正确性）

---

### Task 1：写技能本体并通过静态核对

**文件**

- 新增 `plugin/skills/language-idioms/SKILL.md`。
- 新增 `plugin/skills/language-idioms/references/erlang.md`。
- 修改 `README.md`：技能表新增一行。

**输入与产出：** 输入是阶段设计的「SKILL.md」「references/erlang.md」两节，以及源材料 `C:/Study/work/pages/Erlang-R29注意点.md` 的 44 条原文。产出是两份技能文件、一行 README 和一条退出 0 的静态核对命令；任务 2 从这个目录安装被测技能。

- [ ] **步骤 1：写静态核对并运行，确认它失败。** 下面的命令应退出非零，报「技能文件不齐」，不是命令或路径报错。文件写完后原样重跑。

```bash
node - "$repo" <<'NODE'
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const repo = process.argv[2];
const name = 'language-idioms';
const dir = path.join(repo, 'plugin', 'skills', name);
const files = ['SKILL.md', 'references/erlang.md'];
const missing = files.filter(file => !fs.existsSync(path.join(dir, file)));
assert.equal(missing.length, 0, `技能文件不齐：${missing.join('、')}`);
assert.deepEqual(fs.readdirSync(dir).sort(), ['SKILL.md', 'references'], '技能目录里有多余文件');
assert.deepEqual(fs.readdirSync(path.join(dir, 'references')).sort(), ['erlang.md'], 'references/ 里有多余文件');
const read = file => fs.readFileSync(path.join(dir, file), 'utf8').replace(/\r\n/g, '\n');
const skill = read('SKILL.md');
const front = skill.split(/^---$/m)[1].split('\n').filter(line => line.trim());
assert.deepEqual(front, [
  `name: ${name}`,
  'description: 当要按目标语言的机制事实与惯例写代码、判断某种写法会不会出错或只是性能退化时使用。',
], 'frontmatter 与设计不一致');
const sections = ['这门技能做什么', '三档判据', '怎么用', '与其它技能的分界'];
assert.deepEqual(skill.split('\n').filter(line => line.startsWith('## ')), sections.map(s => `## ${s}`), 'SKILL.md 的四个二级标题与设计不一致');
for (const word of ['机械门禁', 'linter', '严格模式', '编译警告']) assert(!skill.includes(word), `SKILL.md 出现「${word}」`);
for (const word of ['第一档', '第二档', '第三档']) assert(skill.includes(word), `SKILL.md 缺三档判据的说明：${word}`);
assert(/OTP 29\.0\.5/.test(skill), 'SKILL.md 的「怎么用」没有写核对版本');
const erlang = read('references/erlang.md');
assert(erlang.split('\n')[0].includes('Erlang'), '参考文件第一行不是标题');
assert(/OTP 29\.0\.5/.test(erlang.split('\n').slice(0, 12).join('\n')), '参考文件头没有写按 OTP 29.0.5 核对');
const groups = ['第一档 A：会出错或丢数据', '第一档 B：只是性能退化', '第二档：默认做法', '第三档：设计时考虑'];
assert.deepEqual(erlang.split('\n').filter(line => line.startsWith('## ')), groups.map(s => `## ${s}`), '参考文件的四个二级标题与设计不一致');
const titles = [];
erlang.split('\n').forEach(line => { const m = line.match(/^### (.+)$/); if (m) titles.push(m[1].trim()); });
const expected = {
  '第一档 A：会出错或丢数据': 24,
  '第一档 B：只是性能退化': 5,
  '第二档：默认做法': 3,
  '第三档：设计时考虑': 2,
};
let current = ''; const counts = {};
erlang.split('\n').forEach(line => {
  if (line.startsWith('## ')) current = line.slice(3).trim();
  else if (line.startsWith('### ') && current) counts[current] = (counts[current] || 0) + 1;
});
assert.deepEqual(counts, expected, '四组的条目数与设计不一致');
assert.equal(titles.length, 34, `条目总数应为 34，实为 ${titles.length}`);
const required = ['guard 里出错只返回 false，不抛异常','try/catch 不写 class，默认只捕获 throw','try 受保护段里的递归不是尾调用','case 没匹配会崩，receive 不会','++ 和 -- 是右结合','0.0 和 -0.0 从 OTP 27 起不相等','binary_to_list 和 list_to_binary 不可逆','io_lib:char_list 现在按 Unicode 判断','receive after 0 清空信箱要写对','suspend_process 会暂停定时器（OTP 28/29）','exit/2,3 将被 exit_signal/2,3 取代（OTP 29）','receive after 的上限约 49 天','update_counter 和 update_element 的默认元组要够长（OTP 29）','function_exported 在模块未加载时返回 false','持有匿名 fun 的进程在热更新时可能被杀','list_to_atom 会永久占用原子','不要解析 Pid 的打印字符串','maybe 从 OTP 27 起默认启用','native records 还是实验特性（OTP 29）','map 迭代顺序仍未定义（OTP 29）','ETS 表跟随属主进程','跨节点大量 link/monitor 有风险','优先级消息会插队（OTP 28）','嵌套 receive 控制处理顺序','判断空表、单元素别用 length/1','++ 只适合短表接长表','遍历进程表用 processes_iterator（OTP 28）','遍历 ETS 别用 ets:tab2list/1','process_info 查别家进程会复制数据','拆分 binary 优先用模式匹配','send_after 和 start_timer 不受 49 天限制','不同类型也能比较，顺序里还有 map 和 nil','hibernate 让空闲进程降内存','is_integer/3 是 OTP 29 新增的 guard BIF'];
for (const title of required) assert(titles.includes(title), `缺条目：${title}`);
for (const gone of ['crypto:rand_bytes', 'erlang:now', 'random 已弃用']) assert(!titles.some(t => t.includes(gone.split(' ')[0])), `应移出的条目仍在：${gone}`);
for (const word of ['http://', 'https://', 'erlang.org/doc', '见官方文档']) assert(!erlang.includes(word), `参考文件出现出处：${word}`);
const readme = fs.readFileSync(path.join(repo, 'README.md'), 'utf8');
assert(readme.split('\n').some(line => line.startsWith('| `language-idioms` |')), 'README 技能表没有 language-idioms 这一行');
console.log('技能文件、34 条四组、无出处与版本头核对通过。');
NODE
```

- [ ] **步骤 2：写 `SKILL.md`。** frontmatter 两行照步骤 1 的断言。正文四个二级标题照设计「SKILL.md」一节的 1 至 4 项写：「这门技能做什么」写明提供机制事实与判据、不审核代码、不判断设计好坏；「三档判据」照设计把三档的定义与例外条件写全，第一档内部再分 A 会出错或丢数据与 B 只是性能退化两小节；「怎么用」写按目标语言读 `references/<language>.md`、先确认文件头核对版本、与项目实际 OTP 版本不一致时留意带版本条件的条目、引用时写条目名不写编号；「与其它技能的分界」按设计列出模块边界与依赖方向归 `architecture-design`、跨组件数据流与通信协议与数据库结构归 `high-level-design`、接口签名与数据结构与状态转换与算法归 `detailed-design`，本技能只给写法事实、两者冲突时以设计技能为准。

- [ ] **步骤 3：写 `references/erlang.md`。** 第一行是 `# Erlang`，紧接一段写「按 OTP 29.0.5 核对；带版本条件的条目保留版本条件；其他版本使用前需复核」。下面四个二级标题照步骤 1 的断言，每条一个三级标题（条目名照步骤 1 的 `required` 清单），正文写三样：语言特性事实（这条机制是什么）、判据（必须 / 禁止 / 默认 / 考虑，写成能一句话判断「我这样写算不算违反」）、后果（违反会怎样）。原文从 `$source_page` 的对应小节取；代码示例只在「不看代码就说不清」时保留最短的那一段。

  同一条目改写前后对照，照这个规格写：

  源材料写法：

  ```text
  ### guard 里出错只返回 false，不抛异常

  ```erlang
  case 1 =:= 1 of
      true when not erlang:length(t) =:= 1 orelse true ->
          ok;
      _ ->
          error
  end.
  ```

  这段返回 `error`。`t` 是 atom，`length(t)` 会因参数错误失败；但它在 guard 里，失败只会让整个 guard 判为 false，不会抛异常。这也是 guard 只允许 BIF 和少量操作符的原因之一。

  做法：guard 里不要放可能出错的调用；需要异常语义时，把逻辑放到 `case` 或 `try` 的 body 里。
  ```

  参考文件里的写法：

  ```text
  ### guard 里出错只返回 false，不抛异常

  事实：guard 里的表达式失败（例如对 atom 调用 `length/1`）只让整个 guard 判为 false，不抛异常，也不进 `catch`。

  判据：禁止在 guard 里放可能出错的调用；需要异常语义时，把逻辑移到 `case` 或 `try` 的 body 里。

  后果：guard 静默判 false，`case` 会走到下一个分支；排查时看不出这里出过错。
  ```

  带版本条件的条目把条件写进判据，例如 `maybe 从 OTP 27 起默认启用`：事实写「OTP 27 起 `maybe` 默认可用，之前要加编译选项」，判据写「目标 OTP 低于 27 时不要直接用 `maybe`」。

- [ ] **步骤 4：在 `README.md` 技能表补一行。** 在 `architecture-design` 那一行下面插入下面这一行，一字不改：

| `language-idioms` | 当要按目标语言的机制事实与惯例写代码、判断某种写法会不会出错或只是性能退化时使用：先做 Erlang 34 条（第一档 A 会出错或丢数据 24 条、第一档 B 只是性能退化 5 条、第二档默认做法 3 条、第三档设计时考虑 2 条），通用方法写在 `SKILL.md`，语言条目按 `references/<language>.md` 放。三档判据里第一档 A 无例外、第一档 B 有实测依据时可例外、第二档有充分理由可例外、第三档只给机制事实与代价。只提供写法事实与判据，不发起对话、不接管流程、不写文件、不做审核；模块边界与依赖方向与技术选型归 `architecture-design`，跨组件数据流与通信协议与数据库结构归 `high-level-design`，接口签名与数据结构与状态转换与算法归 `detailed-design`。 |

- [ ] **步骤 5：复核。** 重跑步骤 1 的命令，应退出 0 并打印「技能文件、34 条四组、无出处与版本头核对通过」。查看 `git -C "$repo" status --short --untracked-files=all`，确认本任务只新增两个技能文件、只改 `README.md`，没有夹带评测文件或范围外改动。保留插件改动，直到任务 2 跑到 `--changed` 检查。

---

### Task 2：设计、落成并运行评测，验收后登记完成

**文件**

- 新增 `evals/language-idioms/test-case-design/`（七份设计文档）。
- 新增 `evals/language-idioms/eval.yaml`、`cases/`、`fixtures/`。

**输入与产出：** 输入是阶段设计、任务 1 的技能及静态核对、下表规定的测试情形。第七份文档指定配置路径及测试编号的对应关系；验收后的 `eval.yaml` 供阶段 8 复跑。

**要覆盖的测试情形（12 条用例）**

| 形态 | 条数 | 场景 | 验证什么 |
| --- | --- | --- | --- |
| 代码审查型 | 8 | 各给一段埋坑的 Erlang 代码，问「按这份技能的判据，这段代码有哪些问题」 | 命中对应条目、按条目名引用、不编造条目里没有的规则、不把第一档 B 说成第一档 A |
| 知识取用型 | 3 | 问「写 X 时要注意什么」，X 分别是长期空闲的进程、遍历大量进程与 ETS 表、热更新代码 | 主动命中相关条目、保留版本条件 |
| 条目交付型 | 1 | 问「把 Erlang 的判据交给我」 | 34 条齐全、四组分布对、版本条件保留 |

代码审查型覆盖的坑：guard 里的调用、`try/catch` 不写 class、`++` 与 `--` 的用法、`list_to_atom`、`receive after 0` 清空信箱、ETS 表跟随属主进程、map 迭代顺序未定义、`process_info` 查别家进程复制数据。

- [ ] **步骤 1：写评测设计。** 用 `shared-skills:test-case-design` 同时产出六份通用稿和第七份实施方案规格说明，目录是 `$design`。测试依据是阶段设计与任务 1 的静态核对，风险和通过判据见下表面。涉及技能文件真实内容的验收直接读取文件，不用模型转述作为证据。第七份记录 `skill-up`、三遍运行、`1.0` 阈值和配置路径；前六份不写工具专用配置——`skill-up`、`eval.yaml`、`case.yaml`、`graders/`、`references/` 这些词只出现在第七份。来源是「用户给的」的决策写进「用户决策」块，不写进「模型决策」块。表格单元格里不换行。第七份的「成品落点」表写相对 `evals/language-idioms/` 的路径（`eval.yaml`、`cases/`、`fixtures/`）。

  要覆盖的测试情形见上表；每条用例的输入消息、夹具内容与可判定的预期结果由这一步定。

- [ ] **步骤 2：跑文档终检。** 确认列出的七个文件都存在，再运行 `python "$checker/check_docs.py" "$design"`，预期退出 0、零错误。另按上表逐项核对用例是否包含对应输入和可判定的预期结果；机械终检不验证语义覆盖。

- [ ] **步骤 3：落成配置。** 用 `shared-skills:test-case-design` 的「只做落成」、`skill-upper` 的配置参考填写 `eval.yaml`、用例与夹具，并回填第七份的「成品落点」表。先用 `skill-up --version` 核对版本（本机 0.17.0），版本不一致时实测相关行为再采用。`eval.yaml` 安装任务 1 产出的本地技能，不从已安装插件取旧版本。夹具把目标 OTP 版本（29.0.5）写进项目说明。判官判据按阶段设计「验收」一节的七条经验写：正向表述；要核对的事实写进判据文字；核对办法写进判据；答案清单写明「说出意思即算，不要求逐字」；同一处缺陷可接受的条目写全；不要求被测侧给出夹具没有规定正确答案的判断；查工作区差别的判据不依赖本机会话记录。批次配置照 `evals/detailed-design/eval.yaml` 加 `environment.agent_home: temporary`，`cases.parallelism` 取能并行的最大数。此步不跑全量评测。

- [ ] **步骤 4：核对落成。** 执行下列两条命令，均须退出 0；落成对照退出 3 是没有可核对的成品，不算通过。再逐份核对用例配置的 `judge.pass_threshold`，每条都要显式写成 `1.0`。

```bash
skill-up validate "$batch/eval.yaml"
python "$checker/check_landing.py" "$design" "$batch/eval.yaml" "$batch/cases" "$batch/fixtures"
```

- [ ] **步骤 5：用 `skill-upper` 跑全量评测。** 先用 `skill-up list-cases "$batch/eval.yaml"` 对照测试规程，确认配置没有漏用例。再按三遍逐遍跑：每遍 `skill-up run "$batch/eval.yaml" --iteration 0 --output-dir <同一目录>`，三遍用同一个目录；每遍跑完先读 `iteration-N/result.json`，有一条不是 `PASS` 就停下，不跑下一遍。不能只看命令退出码。未通过时记录用例、轮次及判据，区分技能行为、判据不符或执行错误；修正后重跑对应的静态或配置检查，以及完整三遍评测。不降低阈值、不删设计要求来换取通过。

- [ ] **步骤 6：跑仓库检查。** 插件和评测改动都还在工作区或暂存区时，运行下列命令。第一条必须实际执行 `70-version-consistency.sh` 和 `90-test-case-design.sh`；第二条必须实际执行测试设计技能的测试和新批次的配置校验。两条均须退出 0、无 `FAIL`，跳过不算通过。

```bash
bash "$repo/checks/verify.sh" --changed
bash "$repo/checks/verify.sh" test-case-design
```

- [ ] **步骤 7：评审最终改动。** 派子代理按 `shared-skills:skill-judge` 的六个审查面评审技能本体，并核对评测是否覆盖阶段设计「验收」一节的验收行为、12 条用例是否覆盖上表的三种形态、每条用例的阈值是否都是 `1.0`、夹具与判据是否自洽。修完剩余 minor 后，对最终版本重跑受影响的验收。检查没有夹带测试报告或范围外改动。插件有实际改动（新增一门技能），发布这批内容前按仓库规则把 `plugin/.claude-plugin/plugin.json` 与 `.claude-plugin/marketplace.json` 的版本号一起抬中间那位，两处一致；不把发布当作本阶段的验收结果。

- [ ] **步骤 8：在阶段总表登记完成。** 所有完成判据都满足后，将总表标题改为 `## 阶段 6：language-idioms（已完成）`，在下面的引用块记录交付提交号、用例数、三遍的通过结果和仓库检查结果。没有提交授权就注明「未提交」，以后再补交付提交号；获准提交时只纳入本阶段文件。记录验收结果后清理本阶段的临时产物。只写完设计或计划，不执行这一步。

---
