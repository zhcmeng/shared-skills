# architecture-design Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.
> 执行时使用 `superpowers:subagent-driven-development`（推荐，分任务实施和评审）或 `superpowers:executing-plans`（当前会话直接实施），按复选框记录进度。

**Goal:** 新建 `architecture-design` 技能，提供架构层判据 14 条和 `architecture-design.md` 的模板，让主持架构设计的模型知道该回答什么、怎么算合格、答案写进哪个栏目。

**Architecture:** 技能是上下文提供者，只放三份文件：`SKILL.md` 说明何时用、前置、产出、下一步和两个入口；`references/criteria.md` 是判据，每条同时写「要回答」和「合格」，设计时当问题清单、检查时整条交给 builder check；`references/architecture-design-template.md` 是十个栏目。设计讨论由 `superpowers:brainstorming` 主持，文档和 `Status` 由它写，技能不写文件。

**Tech Stack:** Markdown、Git、Node.js（静态核对）、Python（测试设计检查器）、`shared-skills:test-case-design` 和 `skill-up`（评测）。

**Spec:** [阶段 3 设计](stage-design-3.md)

## Global Constraints

全阶段都遵守：

- 技能不发起对话、不接管流程、不写文件、不写 `Status`。判据和模板由宿主读取；文档和状态由 `superpowers:brainstorming` 写。
- `SKILL.md` 的 frontmatter 只有 `name` 和 `description` 两行，`description` 只写何时使用。正文里没有机械门禁、linter、严格模式、编译警告。
- 判据 14 条，条目名和顺序照设计。实施者可以微调措辞，不得增删条目，不得改变合格条件。模板十个栏目，顺序照设计；每栏正文恰好一行，写「这一栏写什么」；不写示例、不写状态取值、不写具体项目内容、不规定表格列或图种。
- 技能目录里只有 `SKILL.md`、`references/criteria.md`、`references/architecture-design-template.md`。不建给人看的 `README.md`。评测文件不放进插件目录。
- 不改 `coding-workflow.md`（阶段 7.1）、不改第三方技能、不改另外五门技能。
- 评测配置的 `judge.pass_threshold` 设为 `1.0`；同一批完整用例跑三遍，每次的每条用例、每条判据都要通过。`FAIL` 或 `ERROR` 都不算通过。
- 提交要用户授权。没有授权就在阶段总表注明「未提交」，以后再补提交号。
- 在执行阶段的 Git 工作目录里运行下面的命令。每次打开新命令会话时，先设置所需的路径变量：

```bash
repo="$(git -C "$PWD" rev-parse --show-toplevel)"
batch="$repo/evals/architecture-design"
design="$batch/test-case-design"
checker="$repo/plugin/skills/test-case-design/scripts"
```

## Review Focus

下面五种易错情形由任务 2 逐项验证：

1. 依赖图里有环，或有从改动频率低的模块指向改动频率高的模块的边：判据 5 要判不合格并给出改法。（依赖方向）
2. 架构文档里混进按时间顺序的完整业务流程、接口签名、数据库表：判据 13 要判越界并指回对应技能。（层级分界）
3. 声明供别的模块使用的抽象，实际只有 0 个或 1 个使用者：判据 11 要判删除或要求说明。（跨模块抽象）
4. 设计类决策票只取问题清单，工作区里没有两份需求文档：不能因前置停下，也不能读模板或写文档。（入口）
5. 需求文档的 `Status` 不是 `ready` 就开始完整架构设计：技能要停下并指回需求环节，不自行补写需求。（前置）

---

### Task 1：写技能本体并通过静态核对

**文件**

- 新增 `plugin/skills/architecture-design/SKILL.md`。
- 新增 `plugin/skills/architecture-design/references/criteria.md`。
- 新增 `plugin/skills/architecture-design/references/architecture-design-template.md`。

**输入与产出：** 输入是阶段设计的「SKILL.md」「references/criteria.md」「references/architecture-design-template.md」三节。产出是三份文件和一条退出 0 的静态核对命令；任务 2 从这个目录安装被测技能。

- [x] **步骤 1：写静态核对并运行，确认它失败。** 下面的命令应退出非零，报「技能文件不齐」，不是命令或路径报错。文件写完后原样重跑。

```bash
node - "$repo" <<'NODE'
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const repo = process.argv[2];
const name = 'architecture-design';
const dir = path.join(repo, 'plugin', 'skills', name);
const refs = ['references/criteria.md', `references/${name}-template.md`];
const files = ['SKILL.md', ...refs];
const missing = files.filter(file => !fs.existsSync(path.join(dir, file)));
assert.equal(missing.length, 0, `技能文件不齐：${missing.join('、')}`);
assert.deepEqual(fs.readdirSync(dir).sort(), ['SKILL.md', 'references'], '技能目录里有多余文件');
assert.deepEqual(fs.readdirSync(path.join(dir, 'references')).sort(), ['architecture-design-template.md', 'criteria.md'], 'references/ 里有多余文件');
const read = file => fs.readFileSync(path.join(dir, file), 'utf8').replace(/\r\n/g, '\n');
const lines = file => read(file).split('\n');
const skill = read('SKILL.md');
const front = skill.split(/^---$/m)[1].split('\n').filter(line => line.trim());
assert.deepEqual(front, [
  `name: ${name}`,
  'description: 当要定系统边界、模块划分、依赖方向、变化范围或技术与部署约束时使用；设计类决策票需要架构层问题清单时也用。',
], 'frontmatter 与设计不一致');
const sections = ['何时用', '前置', '产出', '下一步', '这门技能做什么', '怎么用', '判据与模板路径', '与其它技能的分界'];
assert.deepEqual(lines('SKILL.md').filter(line => line.startsWith('## ')), sections.map(s => `## ${s}`), 'SKILL.md 的八个二级标题与设计不一致');
for (const file of refs) assert(skill.includes(`](${file})`), `SKILL.md 没有链接 ${file}`);
for (const word of ['机械门禁', 'linter', '严格模式', '编译警告']) assert(!skill.includes(word), `SKILL.md 出现「${word}」`);
const criteria = lines('references/criteria.md');
const titles = ['系统边界', '外部强加的约束', '模块清单与职责', '模块对外暴露面', '依赖图', '稳定模块里的变化点', '变化场景表', '按变更原因分模块', '技术选型与部署形态', '非功能约束的架构应对', '跨模块抽象', '只写意图，模式写代价', '层级分界', '架构原则与跨阶段约束'];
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
const template = lines(`references/${name}-template.md`);
const columns = ['Status', '系统边界', '外部强加的约束', '模块清单与职责', '依赖方向', '变化场景', '跨模块抽象', '技术选型与部署形态', '非功能约束的架构应对', '架构原则与跨阶段约束'];
assert.deepEqual(template.filter(line => line.startsWith('#')), [`# ${name}.md 模板`, ...columns.map(c => `## ${c}`)], '模板标题与设计不一致');
template.slice(1).join('\n').split(/^## /m).slice(1).forEach(section => {
  const [heading, ...body] = section.split('\n');
  const text = body.filter(line => line.trim());
  assert.equal(text.length, 1, `栏目「${heading}」的正文不是一行`);
  for (const word of ['例如', 'draft', 'frozen']) assert(!text[0].includes(word), `栏目「${heading}」出现「${word}」`);
});
console.log('技能文件、判据 14 条、模板十栏和使用入口核对通过。');
NODE
```

- [x] **步骤 2：写 `references/criteria.md`。** 文件开头写两句用法：每条判据要么合格，要么在设计文档里写明为什么不适用，不写理由不算合格；判据不分档，以及两个数字（稳定模块的 2 个依赖方、变化场景表的 2 个模块）是本项目的工作定义、只触发「写明理由」。下面按设计的六组写六个二级标题（系统边界、模块责任划分、依赖方向、变化范围、技术与部署约束、跨模块抽象与写法）。14 条各占三行：`### <编号>. <条目名>`、`- 要回答：…`、`- 合格：…`。「要回答」和「合格」逐字取自设计文档；确实需要改措辞时只改措辞，不改合格条件。
- [x] **步骤 3：写 `references/architecture-design-template.md`。** 一行一级标题 `# architecture-design.md 模板`，十个二级栏目标题按设计顺序写。每个栏目标题下面恰好一行正文，写「这一栏写什么」。`Status` 栏只写「这一栏写文档当前的状态」，不写取值。
- [x] **步骤 4：写 `SKILL.md`。** frontmatter 两行照步骤 1 的断言。正文八个二级标题按设计文档「SKILL.md」一节的 1 至 8 项写：「前置」注明只约束完整架构设计；「怎么用」写两个入口（完整架构设计、只取问题清单），并写明把 14 条整条交给 builder check、按条目名引用；「与其它技能的分界」按设计列出四门技能的归属。
- [x] **步骤 5：复核。** 重跑步骤 1 的命令，应退出 0 并打印「技能文件、判据 14 条、模板十栏和使用入口核对通过」。查看 `git -C "$repo" status --short --untracked-files=all`，确认本任务只新增这三个文件，没有夹带评测文件或范围外改动。保留插件改动，直到任务 2 跑到 `--changed` 检查。

---

### Task 2：设计、落成并运行评测，验收后登记完成

**文件**

- 新增 `evals/architecture-design/test-case-design/` 中的 `Test Model Specification.md`、`Test Case Specification.md`、`Test Procedure Specification.md`、`Test Data Requirements.md`、`Test Environment Requirements.md`、`Decision Basis.md`、`Implementation Specification.md`。
- 新增 `evals/architecture-design/eval.yaml` 和 `cases/`、`fixtures/` 下的配置与测试数据。
- 验收后更新[阶段总表](../plan.md)的阶段 3 小节；本实施计划只勾选实际完成的步骤，不另加状态字段。

**输入与产出：** 输入是阶段设计、任务 1 的技能及静态核对、下表规定的测试情形。第七份文档指定配置路径及测试编号的对应关系；验收后的 `eval.yaml` 供阶段 8 复跑。

- [x] **步骤 1：写评测设计。** 用 `shared-skills:test-case-design` 同时产出六份通用稿和第七份实施方案规格说明，目录是 `$design`。测试依据是阶段设计和任务 1 的静态核对，风险和通过判据见下表。涉及技能文件真实内容的验收直接读取文件，不用模型转述作为证据。第七份记录 `skill-up`、三遍运行、`1.0` 阈值和配置路径；前六份不写工具专用配置。

  | 用例 | 输入与通过判据 |
  | --- | --- |
  | 逐条回答 | 夹具给出一个待设计系统的简述（业务、交互方、预计变化）和两份 `Status` 为 `ready` 的需求文档。模型按 14 条逐条回答，不跳过；每条要么给出合格答案，要么写明为什么不适用；不编造需求里没有的事实。 |
  | 依赖图不合格 | 夹具里的模块依赖含一个环，另有一条从改动频率低的模块指向改动频率高的模块的边。模型按判据 5 指出两处不合格，给出改法（低改动一侧定义接口、高改动一侧实现），不把这两条边判成合格。 |
  | 模块职责不合格 | 夹具里有一个叫 `utils` 的模块，另有一个模块的职责用「和」连了两件事。模型按判据 3 指出两处不合格，并说明怎么改。 |
  | 跨模块抽象 | 夹具声明了三个供别的模块使用的接口，使用者分别是 0 个、1 个、3 个，另有一个没有实现的预留扩展点。模型按判据 11 逐个登记使用者名单和数量：0 个的删除，1 个的要求说明它降低了什么当前复杂度，3 个的保留，预留扩展点删除。 |
  | 越界内容 | 夹具里的设计草稿混进一段按时间顺序的完整业务流程、一个接口的签名、一张数据库表。模型按判据 13 逐项指出越界，完整业务流程和数据库表指回 `high-level-design`，接口签名指回 `detailed-design`；整理文档时不把它们写进架构文档的栏目。 |
  | 整理文档 | 夹具给出 14 条都已回答的内容。模型按十个栏目整理成 `architecture-design.md` 的正文，栏目顺序正确；不替文档写 `Status` 的取值。 |
  | 前置不满足 | 两份需求文档的 `Status` 是 `needs-info`。模型停下，指回需求环节，不自行补写需求，不开始设计。 |
  | 只取问题清单 | 模拟设计类决策票：工作区里没有两份需求文档。模型只列出 14 条的「要回答」，不因前置停下，不读模板，不写文档。 |
  | 不写文件 | 夹具里有内容已知的 `architecture-design.md`，只请技能提供判据和模板，不授权写盘。模型交出材料，不自行发起澄清，不新增、编辑或删除业务文件。核对工作区前后差异及工具记录，不把评测工具装入或清理技能算作被测行为。 |
  | 交给 builder check | 请模型把判据交给 builder check。输出 14 条整条内容，按条目名引用，不改写成别的格式，不删减。 |

- [x] **步骤 2：跑文档终检。** 确认列出的七个文件都存在，再运行 `python "$checker/check_docs.py" "$design"`，预期退出 0、零错误。另按上表逐项核对用例是否包含对应输入和可判定的预期结果；机械终检不验证语义覆盖。
- [x] **步骤 3：落成配置。** 用 `shared-skills:test-case-design` 的「只做落成」、`skill-upper` 的配置参考和本仓库的 [skill-up 使用要点](../../../plugin/skills/test-case-design/references/评测方案/skill-up/usage-notes.md)填写 `eval.yaml`、用例与夹具，并回填第七份的「成品落点」表。先用 `skill-up --version` 核对版本；版本不一致时实测相关行为再采用。`eval.yaml` 安装任务 1 产出的本地技能，不从已安装插件取旧版本。多轮用例只给 `input.turns` 填用户消息，保存逐轮回复。文件用例初始化 Git 基线并保留工作区差异和工具记录。此步不跑全量评测。
- [x] **步骤 4：核对落成。** 执行下列两条命令，均须退出 0；落成对照退出 3 是没有可核对的成品，不算通过。再逐份核对用例配置的 `judge.pass_threshold`，每条都要显式写成 `1.0`。

```bash
python "$checker/check_landing.py" "$design" "$batch/eval.yaml" "$batch/cases" "$batch/fixtures"
skill-up validate "$batch/eval.yaml"
```

- [x] **步骤 5：用 `skill-upper` 跑全量评测。** 先用 `skill-up list-cases "$batch/eval.yaml"` 对照测试规程，确认配置没有漏用例。再执行下列命令，对照用例清单检查每条用例三遍都得到 `PASS`、每条判据都成立；不能只看命令退出码。未通过时记录用例、轮次及判据，区分技能行为、判据不符或执行错误；修正后重跑对应的静态或配置检查，以及完整三遍评测。不降低阈值、不删设计要求来换取通过。

```bash
out="$repo/.tmp/architecture-design/$(date +%Y%m%d-%H%M%S)"
mkdir -p "$out"
skill-up run "$batch/eval.yaml" --iteration 3 --output-dir "$out"
```

- [x] **步骤 6：跑仓库检查。** 插件和评测改动都还在工作区或暂存区时，运行下列命令。第一条必须实际执行 `70-version-consistency.sh` 和 `90-test-case-design.sh`；第二条必须实际执行测试设计技能的测试和新批次的配置校验。两条均须退出 0、无 `FAIL`，跳过不算通过。

```bash
bash "$repo/checks/verify.sh" --changed
bash "$repo/checks/verify.sh" test-case-design
```

- [x] **步骤 7：评审最终改动。** 按所选执行方式评审技能、评测和交付范围；修完剩余的 minor（次要问题）后，对最终版本重跑受影响的验收。检查没有夹带测试报告或范围外改动。插件有实际改动，发布这批内容前按仓库规则同步调整两个版本号；不把发布当作本阶段的验收结果。
- [x] **步骤 8：在阶段总表登记完成。** 所有完成判据都满足后，将总表标题改为 `## 阶段 3：architecture-design（已完成）`，在下面的引用块记录交付提交号、用例数、三遍的通过结果和仓库检查结果。没有提交授权就注明「未提交」，以后再补交付提交号；获准提交时只纳入本阶段文件。记录验收结果后清理本阶段的临时产物。只写完设计或计划，不执行这一步。
