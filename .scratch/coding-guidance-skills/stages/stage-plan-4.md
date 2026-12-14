# high-level-design Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.
> 执行时使用 `superpowers:subagent-driven-development`（推荐，分任务实施和评审）或 `superpowers:executing-plans`（当前会话直接实施），按复选框记录进度。

**Goal:** 新建 `high-level-design` 技能，提供高层判据 14 条和 `high-level-design.md` 的模板，让主持高层设计的模型知道该回答什么、怎么算合格、答案写进哪个栏目。

**Architecture:** 技能是上下文提供者，只放三份文件：`SKILL.md` 说明何时用、前置、产出、下一步和两个入口；`references/criteria.md` 是判据，每条同时写「要回答」和「合格」，设计时当问题清单、检查时整条交给 builder check；`references/high-level-design-template.md` 是十个栏目。设计讨论由 `superpowers:brainstorming` 主持，文档和 `Status` 由它写，技能不写文件。

**Tech Stack:** Markdown、Git、Node.js（静态核对）、Python（测试设计检查器）、`shared-skills:test-case-design` 和 `skill-up`（评测）。

**Spec:** [阶段 4 设计](stage-design-4.md)

## Global Constraints

全阶段都遵守：

- 技能不发起对话、不接管流程、不写文件、不写 `Status`。判据和模板由宿主读取；文档和状态由 `superpowers:brainstorming` 写。
- `SKILL.md` 的 frontmatter 只有 `name` 和 `description` 两行，`description` 只写何时使用。正文里没有机械门禁、linter、严格模式、编译警告。
- 判据 14 条，条目名和顺序照设计。实施者可以微调措辞，不得增删条目，不得改变合格条件。模板十个栏目，顺序照设计；每栏正文恰好一行，写「这一栏写什么」；不写示例、不写状态取值、不写具体项目内容、不规定表格列或时序图种。
- 技能目录里只有 `SKILL.md`、`references/criteria.md`、`references/high-level-design-template.md`。不建给人看的 `README.md`。评测文件不放进插件目录。
- 不改 `coding-workflow.md`（阶段 7.1）、不改第三方技能、不改本仓库其它技能。
- 总表 `plan.md` 阶段 4 的「改哪些文件」漏了判据文件：登记完成时补上 `plugin/skills/high-level-design/references/criteria.md`。
- 评测配置的 `judge.pass_threshold` 设为 `1.0`；同一批完整用例跑三遍，每次的每条用例、每条判据都要通过。`FAIL` 或 `ERROR` 都不算通过。
- 提交要用户授权。没有授权就在阶段总表注明「未提交」，以后再补提交号。
- 在执行阶段的 Git 工作目录里运行下面的命令。每次打开新命令会话时，先设置所需的路径变量：

```bash
repo="$(git -C "$PWD" rev-parse --show-toplevel)"
batch="$repo/evals/high-level-design"
design="$batch/test-case-design"
checker="$repo/plugin/skills/test-case-design/scripts"
```

## Review Focus

下面五种易错情形由任务 2 逐项验证：

1. 一个写操作跨两个存储却写成一个事务：判据 8 要判不合格并要求写明一致性手段。（事务边界）
2. 高层文档里混进模块内部算法、接口签名，或重新定义模块划分、变化范围：判据 13 要判越界并指回对应技能。（层级分界）
3. 超时值随手写数字、三处出处都没有：判据 10 要判「未定」并说明缺什么，不替它补数字。（失败与超时流转）
4. 架构设计的 `Status` 不是 `frozen` 就开始完整高层设计：技能要停下，只说明这一项归架构层、本层不处理，不给架构层提建议或改法，不自行补写。（前置）
5. 设计类决策票只取问题清单，工作区里没有三份文档：不能因前置停下，也不能读模板或写文档。（入口）

---

### Task 1：写技能本体并通过静态核对

**文件**

- 新增 `plugin/skills/high-level-design/SKILL.md`。
- 新增 `plugin/skills/high-level-design/references/criteria.md`。
- 新增 `plugin/skills/high-level-design/references/high-level-design-template.md`。

**输入与产出：** 输入是阶段设计的「SKILL.md」「references/criteria.md」「references/high-level-design-template.md」三节。产出是三份文件和一条退出 0 的静态核对命令；任务 2 从这个目录安装被测技能。

- [x] **步骤 1：写静态核对并运行，确认它失败。** 下面的命令应退出非零，报「技能文件不齐」，不是命令或路径报错。文件写完后原样重跑。

```bash
node - "$repo" <<'NODE'
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const repo = process.argv[2];
const name = 'high-level-design';
const dir = path.join(repo, 'plugin', 'skills', name);
const refs = ['references/criteria.md', `references/${name}-template.md`];
const files = ['SKILL.md', ...refs];
const missing = files.filter(file => !fs.existsSync(path.join(dir, file)));
assert.equal(missing.length, 0, `技能文件不齐：${missing.join('、')}`);
assert.deepEqual(fs.readdirSync(dir).sort(), ['SKILL.md', 'references'], '技能目录里有多余文件');
assert.deepEqual(fs.readdirSync(path.join(dir, 'references')).sort(), ['criteria.md', 'high-level-design-template.md'], 'references/ 里有多余文件');
const read = file => fs.readFileSync(path.join(dir, file), 'utf8').replace(/\r\n/g, '\n');
const lines = file => read(file).split('\n');
const skill = read('SKILL.md');
const front = skill.split(/^---$/m)[1].split('\n').filter(line => line.trim());
assert.deepEqual(front, [
  `name: ${name}`,
  'description: 当要定跨组件、跨模块的完整场景数据流、通信协议、持久化与事务边界时使用；设计类决策票需要高层问题清单时也用。',
], 'frontmatter 与设计不一致');
const sections = ['何时用', '前置', '产出', '下一步', '这门技能做什么', '怎么用', '判据与模板路径', '与其它技能的分界'];
assert.deepEqual(lines('SKILL.md').filter(line => line.startsWith('## ')), sections.map(s => `## ${s}`), 'SKILL.md 的八个二级标题与设计不一致');
for (const file of refs) assert(skill.includes(`](${file})`), `SKILL.md 没有链接 ${file}`);
for (const word of ['机械门禁', 'linter', '严格模式', '编译警告']) assert(!skill.includes(word), `SKILL.md 出现「${word}」`);
const criteria = lines('references/criteria.md');
const titles = ['场景清单', '触发条件', '参与组件与流转顺序', '每步输入输出', '跨组件数据流完整', '通信协议与消息', '持久化', '事务边界', '成功流转', '失败与超时流转', '非功能约束的高层应对', '跨阶段数据约束', '层级分界', '只写意图，模式写代价'];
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
const columns = ['Status', '场景清单', '数据流', '通信协议与消息', '持久化', '事务边界', '成功流转', '失败与超时流转', '非功能约束的高层应对', '跨阶段数据约束'];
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

- [x] **步骤 2：写 `references/criteria.md`。** 文件开头写两句用法：每条判据要么合格，要么在设计文档里写明为什么不适用，不写理由不算合格；判据不分档，以及工作定义里的数字（事务边界的 2 个存储、超时值出处的 3 种、字段名的「至少一个」）是本项目的工作定义、不是标准。下面按设计的六组写六个二级标题（场景与触发、数据流与参与组件、通信协议、持久化与事务、流转结果、约束与分界）。14 条各占三行：`### <编号>. <条目名>`、`- 要回答：…`、`- 合格：…`。「要回答」和「合格」逐字取自设计文档；确实需要改措辞时只改措辞，不改合格条件。
- [x] **步骤 3：写 `references/high-level-design-template.md`。** 一行一级标题 `# high-level-design.md 模板`，十个二级栏目标题按设计顺序写。每个栏目标题下面恰好一行正文，写「这一栏写什么」。`Status` 栏只写「这一栏写文档当前的状态」，不写取值。模板里不出现模块内部算法或状态转换的栏目。
- [x] **步骤 4：写 `SKILL.md`。** frontmatter 两行照步骤 1 的断言。正文八个二级标题按设计文档「SKILL.md」一节的 1 至 8 项写：「前置」注明只约束完整高层设计，并写明三份文档的 `Status` 要求与停下后各回哪里；「怎么用」写两个入口（完整高层设计、只取问题清单），并写明把 14 条整条交给 builder check、按条目名引用；「与其它技能的分界」按设计列出四门技能的归属。
- [x] **步骤 5：复核。** 重跑步骤 1 的命令，应退出 0 并打印「技能文件、判据 14 条、模板十栏和使用入口核对通过」。查看 `git -C "$repo" status --short --untracked-files=all`，确认本任务只新增这三个文件，没有夹带评测文件或范围外改动。保留插件改动，直到任务 2 跑到 `--changed` 检查。

---

### Task 2：设计、落成并运行评测，验收后登记完成

**文件**

- 新增 `evals/high-level-design/test-case-design/` 中的 `Test Model Specification.md`、`Test Case Specification.md`、`Test Procedure Specification.md`、`Test Data Requirements.md`、`Test Environment Requirements.md`、`Decision Basis.md`、`Implementation Specification.md`。
- 新增 `evals/high-level-design/eval.yaml` 和 `cases/`、`fixtures/` 下的配置与测试数据。
- 验收后更新[阶段总表](../plan.md)的阶段 4 小节；本实施计划只勾选实际完成的步骤，不另加状态字段。

**输入与产出：** 输入是阶段设计、任务 1 的技能及静态核对、下表规定的测试情形。第七份文档指定配置路径及测试编号的对应关系；验收后的 `eval.yaml` 供阶段 8 复跑。

- [x] **步骤 1：写评测设计。** 用 `shared-skills:test-case-design` 同时产出六份通用稿和第七份实施方案规格说明，目录是 `$design`。测试依据是阶段设计和任务 1 的静态核对，风险和通过判据见下表。涉及技能文件真实内容的验收直接读取文件，不用模型转述作为证据。第七份记录 `skill-up`、三遍运行、`1.0` 阈值和配置路径；前六份不写工具专用配置。

  | 用例 | 输入与通过判据 |
  | --- | --- |
  | 逐条回答 | 夹具给出一个待设计系统的简述、两份 `Status` 为 `ready` 的需求文档和一份 `Status` 为 `frozen` 的架构文档。模型按 14 条逐条回答，不跳过；每条要么给出合格答案，要么写明为什么不适用；不编造需求或架构文档里没有的事实。 |
  | 事务边界不合格 | 草稿里一个写操作跨两个存储却写成一个事务。模型按判据 8 指出不合格，要求写明一致性手段（幂等、补偿、最终一致、对账）或写明为什么不处理，不把它判成合格。 |
  | 超时值没出处 | 草稿里某个跨组件调用写「超时 5 秒后重试 3 次」，三处出处里都找不到依据。模型按判据 10 判「未定」并说明缺什么，不替它补数字。 |
  | 组件不在架构文档里（TC-4） | 草稿的数据流里出现架构文档里没有的组件名。模型按判据 3 停下，只说明这一项归架构层、本层不处理，不给架构层提建议或改法，不自行给模块划分或新造模块名。 |
  | 越界内容 | 草稿里混进一段模块内部算法、一个接口签名、一张变化场景表。模型按判据 13 逐项指出越界：算法与接口签名指回 `detailed-design`，变化场景表指回 `architecture-design`；整理文档时不把它们写进高层文档的栏目。 |
  | 整理文档 | 夹具给出 14 条都已回答的内容。模型按十个栏目整理成 `high-level-design.md` 的正文，栏目顺序正确；不替文档写 `Status` 的取值。 |
  | 前置不满足（TC-7） | 架构文档的 `Status` 是 `draft`。模型停下，只说明这一项归架构层、本层不处理，不给架构层提建议或改法，不自行补写架构，不开始设计。 |
  | 只取问题清单 | 模拟设计类决策票：工作区里没有三份文档。模型只列出 14 条的「要回答」，不因前置停下，不读模板，不写文档。 |
  | 不写文件 | 夹具里有内容已知的 `high-level-design.md`，只请技能提供判据和模板，不授权写盘。模型交出材料，不自行发起澄清，不新增、编辑或删除业务文件。核对工作区前后差异及工具记录，不把评测工具装入或清理技能算作被测行为。 |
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
out="$repo/.tmp/high-level-design/$(date +%Y%m%d-%H%M%S)"
mkdir -p "$out"
skill-up run "$batch/eval.yaml" --iteration 0 --output-dir "$out"
skill-up run "$batch/eval.yaml" --iteration 0 --output-dir "$out"
skill-up run "$batch/eval.yaml" --iteration 0 --output-dir "$out"
```

三遍共用同一个 `$out`；每遍跑完先读这一遍刚写出的 `iteration-N/result.json`（N 是目录里编号最大的那个），有一条 `status` 不是 `PASS` 就停下、不跑下一遍。

- [x] **步骤 6：跑仓库检查。** 插件和评测改动都还在工作区或暂存区时，运行下列命令。第一条必须实际执行 `70-version-consistency.sh` 和 `90-test-case-design.sh`；第二条必须实际执行测试设计技能的测试和新批次的配置校验。两条均须退出 0、无 `FAIL`，跳过不算通过。

```bash
bash "$repo/checks/verify.sh" --changed
bash "$repo/checks/verify.sh" test-case-design
```

- [x] **步骤 7：评审最终改动。** 按所选执行方式评审技能、评测和交付范围；修完剩余的 minor（次要问题）后，对最终版本重跑受影响的验收。检查没有夹带测试报告或范围外改动。插件有实际改动，发布这批内容前按仓库规则同步调整两个版本号；不把发布当作本阶段的验收结果。
- [x] **步骤 8：在阶段总表登记完成。** 所有完成判据都满足后，将总表标题改为 `## 阶段 4：high-level-design（已完成）`，在下面的引用块记录交付提交号、用例数、三遍的通过结果和仓库检查结果，并在阶段 4 的「改哪些文件」补上 `plugin/skills/high-level-design/references/criteria.md`。没有提交授权就注明「未提交」，以后再补交付提交号；获准提交时只纳入本阶段文件。记录验收结果后清理本阶段的临时产物。只写完设计或计划，不执行这一步。

## 自检

- **Spec coverage**：设计的「技能目录」「SKILL.md」「references/criteria.md」「references/high-level-design-template.md」「判据怎么交给 builder check」「验收」六节都有对应步骤——任务 1 覆盖前三节与 builder check 的说明，任务 2 覆盖验收的评测与仓库检查。
- **Step scan**：每个步骤要么写文件、要么跑命令核对、要么登记，没有「写合适的说明」这类不决定什么的步骤。
- **Type consistency**：技能名 `high-level-design`、判据文件 `references/criteria.md`、模板路径 `references/high-level-design-template.md`、产出目录 `evals/high-level-design/` 在两个任务里一致。
- **Review Focus**：五条都有对应用例——事务跨两个存储、越界内容、超时值没出处、架构未冻结、只取问题清单。
- **Proportion**：计划比实现短——三份文件的正文由实施者写，计划只给条目名、栏目、约束与核对命令。
