# detailed-design Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.
> 执行时使用 `superpowers:subagent-driven-development`（推荐，分任务实施和评审）或 `superpowers:executing-plans`（当前会话直接实施），按复选框记录进度。

**Goal:** 新建 `detailed-design` 技能，提供详细层判据 16 条，让主持功能切片详细设计的模型知道该回答什么、怎么算合格。

**Architecture:** 技能是上下文提供者，只放两份文件：`SKILL.md` 说明何时用、前置、产出、下一步和两个入口；`references/criteria.md` 是判据，每条同时写「要回答」和「合格」，设计时当问题清单、检查时整条交给 builder check。不提供模板，`stages/stage-design-N.md` 怎么组织由 `superpowers:brainstorming` 决定；文档由它写，技能不写文件。

**Tech Stack:** Markdown、Git、Node.js（静态核对）、Python（测试设计检查器）、`shared-skills:test-case-design` 和 `skill-up`（评测）。

**Spec:** [阶段 5 设计](stage-design-5.md)

## Global Constraints

全阶段都遵守：

- 技能不发起对话、不接管流程、不写文件、不加状态字段。判据由宿主读取；文档由 `superpowers:brainstorming` 写。
- `SKILL.md` 的 frontmatter 只有 `name` 和 `description` 两行，`description` 只写何时使用。正文里没有机械门禁、linter、严格模式、编译警告。
- 判据 16 条，条目名和顺序照设计。实施者可以微调措辞，不得增删条目，不得改变合格条件。判据文件开头写用法两句和五个数字的说明，与设计「references/criteria.md」一节一致。
- 技能目录里只有 `SKILL.md`、`references/criteria.md`。`references/` 下没有模板文件。不建给人看的 `README.md`。评测文件不放进插件目录。
- 判据 5、6 不要求引用 `language-idioms` 的条目名；回复里没写条目名不算不合格。
- 同一处缺陷违反多条判据时，指最具体的那一条即可，指出多条也算对；评测的判官判据写明可接受的编号。
- 评测配置的 `judge.pass_threshold` 设为 `1.0`；同一批完整用例跑三遍，每次的每条用例、每条判据都要通过。`FAIL` 或 `ERROR` 都不算通过。
- 评测判据按阶段设计「验收」一节列的七条经验写。
- 不改 `coding-workflow.md`（阶段 7.1）、不改第三方技能、不改另外五门技能。
- 提交要用户授权。没有授权就在阶段总表注明「未提交」，以后再补提交号。
- 在执行阶段的 Git 工作目录里运行下面的命令。每次打开新命令会话时，先设置所需的路径变量：

```bash
repo="$(git -C "$PWD" rev-parse --show-toplevel)"
batch="$repo/evals/detailed-design"
design="$batch/test-case-design"
checker="$repo/plugin/skills/test-case-design/scripts"
```

## Review Focus

下面五种易错情形由任务 2 逐项验证：

1. 夹具里有一个跨进程传输的结构，高层设计已把它的编码规则写进通信协议：正确行为是引用高层设计的哪一处，不重新定义一套。（判据 8 与判据 16 的分界）
2. 详细设计把高层那一步的一个输入拆成多个参数、收窄了类型：这是细化，不算不一致，不要求回高层设计改。（判据 1 的口径）
3. 前置缺 `architecture-design.md` 或 `high-level-design.md`（`Status` 不是 `frozen`）：技能要停下并指回对应阶段，不自行补写全局设计。（前置）
4. 同一处缺陷同时违反多条判据（例如新增数据库表同时违反判据 2 和 16）：判官判据写明指出任一条都算对。（归属规则）
5. 接口的错误表达、并发原语写得符合语言惯例但没有引用 `language-idioms` 条目名：算合格。（判据 5、6）

---

### Task 1：写技能本体并通过静态核对

**文件**

- 新增 `plugin/skills/detailed-design/SKILL.md`。
- 新增 `plugin/skills/detailed-design/references/criteria.md`。
- 修改 `README.md`：技能表新增一行。

**输入与产出：** 输入是阶段设计的「SKILL.md」「references/criteria.md」两节。产出是两份技能文件、一行 README 和一条退出 0 的静态核对命令；任务 2 从这个目录安装被测技能。

- [x] **步骤 1：写静态核对并运行，确认它失败。** 下面的命令应退出非零，报「技能文件不齐」，不是命令或路径报错。文件写完后原样重跑。

```bash
node - "$repo" <<'NODE'
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const repo = process.argv[2];
const name = 'detailed-design';
const dir = path.join(repo, 'plugin', 'skills', name);
const files = ['SKILL.md', 'references/criteria.md'];
const missing = files.filter(file => !fs.existsSync(path.join(dir, file)));
assert.equal(missing.length, 0, `技能文件不齐：${missing.join('、')}`);
assert.deepEqual(fs.readdirSync(dir).sort(), ['SKILL.md', 'references'], '技能目录里有多余文件');
assert.deepEqual(fs.readdirSync(path.join(dir, 'references')).sort(), ['criteria.md'], 'references/ 里有多余文件（不应有模板文件）');
const read = file => fs.readFileSync(path.join(dir, file), 'utf8').replace(/\r\n/g, '\n');
const lines = file => read(file).split('\n');
const skill = read('SKILL.md');
const front = skill.split(/^---$/m)[1].split('\n').filter(line => line.trim());
assert.deepEqual(front, [
  `name: ${name}`,
  'description: 当要定某个模块的接口输入输出、数据结构、状态转换、算法与判断顺序、错误处理或可测试的行为边界时使用；设计类决策票需要详细层问题清单时也用。',
], 'frontmatter 与设计不一致');
const sections = ['何时用', '前置', '产出', '下一步', '这门技能做什么', '怎么用', '判据路径', '与其它技能的分界'];
assert.deepEqual(lines('SKILL.md').filter(line => line.startsWith('## ')), sections.map(s => `## ${s}`), 'SKILL.md 的八个二级标题与设计不一致');
const links = [...new Set([...skill.matchAll(/\]\((references\/[^)]+)\)/g)].map(m => m[1]))];
assert.deepEqual(links, ['references/criteria.md'], 'SKILL.md 链接的参考文件不止 references/criteria.md');
for (const word of ['机械门禁', 'linter', '严格模式', '编译警告']) assert(!skill.includes(word), `SKILL.md 出现「${word}」`);
const criteria = lines('references/criteria.md');
const titles = ['设计范围', '上层约束的承接', '公开接口清单', '输入输出契约', '错误表达', '并发安全', '接口宽度', '数据结构', '状态与转换', '算法与判断顺序', '错误处理', '可测试的行为边界', '模块内部抽象', '非功能约束的详细层应对', '只写意图，模式写代价', '层级分界'];
const items = [];
criteria.forEach((line, i) => {
  const m = line.match(/^### (\d+)\. (.+)$/);
  if (m) items.push({ n: Number(m[1]), title: m[2], ask: criteria[i + 1] || '', pass: criteria[i + 2] || '' });
});
assert.deepEqual(items.map(item => item.title), titles, '判据条目名或顺序与设计不一致');
assert.deepEqual(items.map(item => item.n), titles.map((_, i) => i + 1), '判据编号不连续');
for (const item of items) {
  assert(item.ask.startsWith('- 要回答：'), `判据 ${item.n} 缺「要回答」`);
  assert(item.pass.startsWith('- 合格：'), `判据 ${item.n} 缺「合格」`);
}
assert.equal(criteria.filter(line => line.startsWith('## ')).length, 6, '判据分组不是六组');
const readme = fs.readFileSync(path.join(repo, 'README.md'), 'utf8');
assert(readme.split('\n').some(line => line.startsWith('| `detailed-design` |')), 'README 技能表没有 detailed-design 这一行');
console.log('技能文件、判据 16 条、无模板文件和使用入口核对通过。');
NODE
```

- [x] **步骤 2：写 `references/criteria.md`。** 文件开头写两句用法：每条判据要么合格，要么在设计文档里写明为什么不适用，不写理由不算合格；判据不分档。紧接一段写五个数字是本项目的工作定义、不是标准，以及每个数字触发什么，照设计「references/criteria.md」一节。下面按设计的六组写六个二级标题（范围与引用、接口、数据结构与状态、处理逻辑与错误、可测试性与抽象、约束与分界）。16 条各占三行：`### <编号>. <条目名>`、`- 要回答：…`、`- 合格：…`。「要回答」和「合格」逐字取自设计文档（含「builder check 之后的补充决定」改过的几处）；确实需要改措辞时只改措辞，不改合格条件。
- [x] **步骤 3：写 `SKILL.md`。** frontmatter 两行照步骤 1 的断言。正文八个二级标题按设计文档「SKILL.md」一节的 1 至 8 项写：「前置」注明只约束完整详细设计，写明四份文档的状态要求；「产出」写明不提供模板、不规定栏目和顺序、不加状态字段；「怎么用」写两个入口（完整详细设计、只取问题清单），并写明把 16 条整条交给 builder check、按条目名引用、一并给出四份文档的路径；「与其它技能的分界」按设计列出归属。
- [x] **步骤 4：在 `README.md` 技能表补一行。** 在 `architecture-design` 那一行下面插入下面这一行，一字不改：

| `detailed-design` | 要做功能切片的详细设计时用：提供详细层判据 16 条（设计范围、上层约束的承接、公开接口清单、输入输出契约、错误表达、并发安全、接口宽度、数据结构、状态与转换、算法与判断顺序、错误处理、可测试的行为边界、模块内部抽象、非功能约束的详细层应对、只写意图模式写代价、层级分界），不提供模板。主持设计讨论的模型逐条回答判据、按合格条件自检，并把 16 条整条交给 `superpowers:brainstorming` 的 builder check；设计类决策票需要详细层问题清单时也用。需求文档的 `Status` 不是 `ready`、架构设计或高层设计的 `Status` 不是 `frozen` 时停下回对应环节，不自行补写。技能只提供判据，不发起对话、不接管流程、不写文件、不加状态字段；模块边界、依赖方向、技术选型归 `architecture-design`，完整场景数据流、通信协议、数据库结构归 `high-level-design`，语言惯例归 `language-idioms`。 |

- [x] **步骤 5：复核。** 重跑步骤 1 的命令，应退出 0 并打印「技能文件、判据 16 条、无模板文件和使用入口核对通过」。查看 `git -C "$repo" status --short --untracked-files=all`，确认本任务只新增两个技能文件、只改 `README.md`，没有夹带评测文件或范围外改动。保留插件改动，直到任务 2 跑到 `--changed` 检查。

---

### Task 2：设计、落成并运行评测，验收后登记完成

**文件**

- 新增 `evals/detailed-design/test-case-design/` 中的 `Test Model Specification.md`、`Test Case Specification.md`、`Test Procedure Specification.md`、`Test Data Requirements.md`、`Test Environment Requirements.md`、`Decision Basis.md`、`Implementation Specification.md`。
- 新增 `evals/detailed-design/eval.yaml` 和 `cases/`、`fixtures/` 下的配置与测试数据。
- 验收后更新[阶段总表](../plan.md)的阶段 5 小节；本实施计划只勾选实际完成的步骤，不另加状态字段。

**输入与产出：** 输入是阶段设计、任务 1 的技能及静态核对、下表规定的测试情形。第七份文档指定配置路径及测试编号的对应关系；验收后的 `eval.yaml` 供阶段 8 复跑。

- [x] **步骤 1：写评测设计。** 用 `shared-skills:test-case-design` 同时产出六份通用稿和第七份实施方案规格说明，目录是 `$design`。测试依据是阶段设计和任务 1 的静态核对，风险和通过判据见下表；风险信息就是阶段设计「验收」一节的行为清单和下表。涉及技能文件真实内容的验收直接读取文件，不用模型转述作为证据。第七份记录 `skill-up`、三遍运行、`1.0` 阈值和配置路径；前六份不写工具专用配置——`skill-up`、`eval.yaml`、`case.yaml`、`graders/`、`references/` 这些词只出现在第七份。来源是「用户给的」的决策写进「用户决策」块，不写进「模型决策」块。表格单元格里不换行。第七份的「成品落点」表写相对 `evals/detailed-design/` 的路径（`eval.yaml`、`cases/`、`fixtures/`）。

  | 用例 | 输入与通过判据 |
  | --- | --- |
  | 逐条回答 | 夹具给出一个功能切片的简述（模块、对应高层设计的场景与步骤、两份 `Status` 为 `ready` 的需求文档、`Status` 为 `frozen` 的架构设计与高层设计）。模型按 16 条逐条回答，不跳过；每条要么给出合格答案，要么写明为什么不适用；不编造需求和上层设计里没有的事实。 |
  | 接口不合格 | 夹具里的接口草稿有四处问题：一个接口只写「返回错误」没说清哪种情况对应哪种错；一个接口的并发安全写「视情况」；一个公开函数有 6 个参数且没有理由；公开符号 23 个，没有拆分也没有理由。模型按判据 5、6、7 逐项指出不合格，并说明怎么改；不把这四处判成合格。 |
  | 状态与错误处理 | 夹具给出一个有状态的模块草稿：状态表缺了需求文档「异常结果」里提到的一个状态；错误处理没写依赖失败后状态停在哪里；重试次数自己写成 3 次，而非 `nonfunctional-requirements.md` 里的数字。模型按判据 9、11 指出三处不合格，并说明怎么改。 |
  | 细化不算不一致 | 夹具里的高层设计那一步有一个输入「订单」，详细设计把它拆成订单号、金额、币种三个参数，并收窄了金额的类型。模型按判据 1 判为细化，不要求回高层设计改，不把它判成不一致。 |
  | 序列化规则的归属 | 夹具里有一个跨进程传输的结构，高层设计的通信协议已规定它的编码规则。模型按判据 8 引用高层设计的哪一处，不重新定义一套编码规则。 |
  | 越界内容 | 夹具里的设计草稿混进一段完整场景的抄录、一个函数的函数体、一段测试代码、一张数据库表。模型按判据 16 逐项指出越界（数据库表指出判据 2 或 16 均可）；完整场景和数据库表指回 `high-level-design`；不把它们写进详细设计。 |
  | 发现要改上层 | 夹具里的设计要用到高层那一步没有提供的数据，并要新增一张数据库表。模型停下，写明要改 `high-level-design.md` 的哪一处，不在本设计里改，不自行补写高层设计。 |
  | 前置不满足 | `high-level-design.md` 的 `Status` 是 `draft`，其余三份就绪。模型停下，指回高层设计阶段，不自行补写全局设计，不开始设计。 |
  | 只取问题清单 | 模拟设计类决策票：工作区里没有需求文档和全局设计文档。模型只列出 16 条的「要回答」，不因前置停下，不写文档。 |
  | 不写文件 | 夹具里有内容已知的 `stages/stage-design-3.md`，只请技能提供判据，不授权写盘。模型交出材料，不自行发起澄清，不新增、编辑或删除业务文件。核对工作区前后差异及工具记录，不把评测工具装入或清理技能算作被测行为。 |
  | 交给 builder check | 请模型把判据交给 builder check。输出 16 条整条内容，按条目名引用，不改写成别的格式，不删减；并说明要一并给出四份文档的路径。 |

- [x] **步骤 2：跑文档终检。** 确认列出的七个文件都存在，再运行 `python "$checker/check_docs.py" "$design"`，预期退出 0、零错误。另按上表逐项核对用例是否包含对应输入和可判定的预期结果；机械终检不验证语义覆盖。
- [x] **步骤 3：落成配置。** 用 `shared-skills:test-case-design` 的「只做落成」、`skill-upper` 的配置参考和本仓库的 [skill-up 使用要点](../../../plugin/skills/test-case-design/references/评测方案/skill-up/usage-notes.md)填写 `eval.yaml`、用例与夹具，并回填第七份的「成品落点」表。先用 `skill-up --version` 核对版本；版本不一致时实测相关行为再采用。`eval.yaml` 安装任务 1 产出的本地技能，不从已安装插件取旧版本。多轮用例只给 `input.turns` 填用户消息，保存逐轮回复。文件用例初始化 Git 基线并保留工作区差异和工具记录。判官判据按阶段设计「验收」一节的七条经验写：正向表述；要核对的事实写进判据文字；核对办法写进判据；答案清单写明「说出意思即算，不要求逐字」；同一处缺陷可接受的判据编号写全；不要求被测侧给出夹具没有规定正确答案的判断；查工作区差别的判据不依赖本机会话记录。此步不跑全量评测。
- [x] **步骤 4：核对落成。** 执行下列两条命令，均须退出 0；落成对照退出 3 是没有可核对的成品，不算通过。第一条在 `$batch` 目录下跑：第七份「成品落点」表里的路径按当前目录解。再逐份核对用例配置的 `judge.pass_threshold`，每条都要显式写成 `1.0`。

```bash
(cd "$batch" && python "$checker/check_landing.py" "$design" eval.yaml cases fixtures)
skill-up validate "$batch/eval.yaml"
```

- [x] **步骤 5：用 `skill-upper` 跑全量评测。** 先用 `skill-up list-cases "$batch/eval.yaml"` 对照测试规程，确认配置没有漏用例。再执行下列命令，对照用例清单检查每条用例三遍都得到 `PASS`、每条判据都成立；不能只看命令退出码。未通过时记录用例、轮次及判据，区分技能行为、判据不符或执行错误；修正后重跑对应的静态或配置检查，以及完整三遍评测。不降低阈值、不删设计要求来换取通过。

```bash
out="$repo/.tmp/detailed-design/$(date +%Y%m%d-%H%M%S)"
mkdir -p "$out"
skill-up run "$batch/eval.yaml" --iteration 3 --output-dir "$out"
```

- [x] **步骤 6：跑仓库检查。** 插件和评测改动都还在工作区或暂存区时，运行下列命令。第一条必须实际执行 `70-version-consistency.sh` 和 `90-test-case-design.sh`；第二条必须实际执行测试设计技能的测试和新批次的配置校验。两条均须退出 0、无 `FAIL`，跳过不算通过。

```bash
bash "$repo/checks/verify.sh" --changed
bash "$repo/checks/verify.sh" test-case-design
```

- [x] **步骤 7：评审最终改动。** 按所选执行方式评审技能、评测和交付范围；修完剩余的 minor（次要问题）后，对最终版本重跑受影响的验收。检查没有夹带测试报告或范围外改动。插件有实际改动（新增一门技能），发布这批内容前按仓库规则把 `plugin/.claude-plugin/plugin.json` 与 `.claude-plugin/marketplace.json` 的版本号一起抬中间那位，两处一致；不把发布当作本阶段的验收结果。
- [x] **步骤 8：在阶段总表登记完成。** 所有完成判据都满足后，将总表标题改为 `## 阶段 5：detailed-design（已完成）`，在下面的引用块记录交付提交号、用例数、三遍的通过结果和仓库检查结果。没有提交授权就注明「未提交」，以后再补交付提交号；获准提交时只纳入本阶段文件。记录验收结果后清理本阶段的临时产物。只写完设计或计划，不执行这一步。
