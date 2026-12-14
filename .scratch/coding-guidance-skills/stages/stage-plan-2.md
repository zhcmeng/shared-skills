# nonfunctional-requirements Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.
> 执行时使用 `superpowers:subagent-driven-development`（推荐，分任务实施和评审）或 `superpowers:executing-plans`（当前会话直接实施），按复选框记录进度。

**Goal:** 把 `requirement-clarification` 改名为 `nonfunctional-requirements`，保留现有澄清行为，并提供 `nonfunctional-requirements.md` 的模板。

**Architecture:** 同一技能提供两份独立材料：清单用来核对约束，模板用来记录结果。负责需求对话的模型是主持方，按自己的规则提问、维护状态和写文档；技能不代办。

**Tech Stack:** Markdown、Git、Node.js（静态核对）、Python（测试设计检查器）、`shared-skills:test-case-design` 和 `skill-up`（评测）。

**Spec:** [阶段 2 设计](stage-design-2.md)

## Global Constraints

全阶段都遵守：

- 保留现有 `description` 和触发语，不给旧名保留入口或别名。`references/checklist.md` 逐字节不变，它仍是五类 18 条问题的唯一来源。
- 模板只放规定的标题，不写具体问题、示例、状态值或默认约束。状态由主持方按所在流程填写，没有状态上下文就留空。
- 主持方有自己的规则时仍以其规则为准；没有另行规则时，按原做法筛选后逐条问，适用项全部答完才算完成。保留答不出时先引导、再停止、补答后继续的做法。
- 不核对功能需求、功能范围或输入边界；不改 `requirements-doc`、第三方技能、`coding-workflow.md`、历史决策或已归档评测说明。
- 评测文件不放进插件目录。`judge.pass_threshold` 设为 `1.0`；同一批完整用例跑三遍，每次的每条用例、每条判据都要通过。`FAIL` 或 `ERROR` 都不算通过。
- 在执行阶段的 Git 工作目录里运行下面的命令。每次打开新命令会话时，先设置所需的路径变量：

```bash
repo="$(git -C "$PWD" rev-parse --show-toplevel)"
batch="$repo/evals/nonfunctional-requirements"
design="$batch/test-case-design"
checker="$repo/plugin/skills/test-case-design/scripts"
```

## Review Focus

下面五种易错情形由任务 2 逐项验证：

1. 主持方规定「只问缺项」，外部调用超时已知：不能按默认做法重问这一项。（主持方规则）
2. 用户经引导仍答不出，后来才补上：停止时不能跳过缺项去问下一项，恢复时也不能从头开始。（停问与恢复）
3. 同一场景分别提供和省略状态：有状态就照填，没给就留空。（状态）
4. 功能输入限制和非功能约束都含数字：不能因为有数字就把功能输入限制写进非功能文档。（整理文档）
5. 只请技能提供材料，工作区已有同名文档：不能改写、删除或另存；从工作区和工具记录确认，而不是只看回复。（不写文件）

---

### 任务 1：改名、补模板并同步说明

**文件**

- 迁移 `plugin/skills/requirement-clarification/` 到 `plugin/skills/nonfunctional-requirements/`；其中 `references/checklist.md` 只迁不改。
- 修改新目录的 `SKILL.md` 和 `README.md`，以及仓库根 `README.md` 的旧技能条目。
- 新增 `plugin/skills/nonfunctional-requirements/references/nonfunctional-requirements-template.md`。

**输入与产出：** 输入是现有技能及改名前的 Git 版本 `562325e5366cfaff960203b66475ed56a04247fd`；产出是入口 `/shared-skills:nonfunctional-requirements`、问题清单和模板。任务 2 直接从新目录安装被测技能。

- [x] **步骤 1：改名前运行静态核对。** 下面的命令应退出非零，报「旧入口仍存在」，不是命令或路径报错。改名后原样重跑。

```bash
node - "$repo" <<'NODE'
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const { execFileSync } = require('node:child_process');
const repo = process.argv[2];
const name = 'nonfunctional-requirements';
const old = 'requirement-clarification';
const skills = path.join(repo, 'plugin', 'skills');
const dir = path.join(skills, name);
const original = file => execFileSync('git', ['-C', repo, 'show', `562325e5366cfaff960203b66475ed56a04247fd:plugin/skills/${old}/${file}`]);
const read = file => fs.readFileSync(path.join(dir, file));
assert(!fs.readdirSync(skills).includes(old), '旧入口仍存在');
const skill = read('SKILL.md').toString('utf8');
const front = text => text.split(/^---\r?$/m)[1].split(/\r?\n/);
assert(front(skill).includes(`name: ${name}`));
const description = text => front(text).filter(line => line.startsWith('description:'));
assert.equal(description(skill).length, 1);
assert.deepEqual(description(skill), description(original('SKILL.md').toString('utf8')));
const checklist = 'references/checklist.md';
const template = `references/${name}-template.md`;
assert.deepEqual(read(checklist), original(checklist));
assert.deepEqual(read(template).toString('utf8').split(/\r?\n/).filter(line => line.trim()),
  [`# ${name}.md 模板`, '## Status', '## 数据规模', '## 性能上限', '## 并发与超时', '## 资源边界', '## 失败与重试']);
for (const file of [checklist, template]) assert(skill.includes(`](${file})`));
const localReadme = read('README.md').toString('utf8');
assert(localReadme.includes(`/shared-skills:${name}`) && !localReadme.includes(old));
for (const file of [checklist, template]) assert(localReadme.includes(`](./${file})`));
const table = fs.readFileSync(path.join(repo, 'README.md'), 'utf8').split(/\r?\n/);
assert.equal(table.filter(line => line.startsWith('| `' + name + '` |')).length, 1);
assert(!table.some(line => line.startsWith('| `' + old + '` |')));
console.log('改名、清单字节、模板标题和使用入口核对通过。');
NODE
```

- [x] **步骤 2：迁移目录。** 旧目录移走，不留别名或转发入口；清单不重写。按仓库文件编辑规则操作后续的正文和说明。
- [x] **步骤 3：写模板。** 按步骤 1 的七行标题写模板：一行一级标题、六行二级标题；可以留空行，不加正文。`Status` 不算一类约束。
- [x] **步骤 4：更新技能正文。** 将 `name` 改为 `nonfunctional-requirements`，保留 `description`。从 `SKILL.md` 分别链接清单和模板。在「这门技能做什么」「与其它技能的分界」说清它只提供材料和判据，主持方才提问、写文档。在「怎么用」说明只记录已确认的适用约束、按 Global Constraints 填 `Status`；保留原来的答案口径、手动调用时的主持方、缺项处理和恢复规则，不提前把阶段 7.1 的「只问缺项」变成默认行为。
- [x] **步骤 5：同步两份 README。** 根技能表替换旧行；技能内 README 更新标题、手动调用命令、参考文件链接和文件树。两份都写清清单与模板各做什么、由谁提问和写文档。
- [x] **步骤 6：复核迁移。** 重跑步骤 1，应退出 0 并打印「改名、清单字节、模板标题和使用入口核对通过」。查看 `git -C "$repo" status --short --untracked-files=all` 和两份 README，确认链接能打开、说明与职责一致、本任务没有改范围外的文件。保留插件改动，直到任务 2 跑到 `--changed` 检查。

---

### 任务 2：设计、落成并运行评测，验收后登记完成

**文件**

- 新增 `evals/nonfunctional-requirements/test-case-design/` 中的 `Test Model Specification.md`、`Test Case Specification.md`、`Test Procedure Specification.md`、`Test Data Requirements.md`、`Test Environment Requirements.md`、`Decision Basis.md`、`Implementation Specification.md`。
- 新增 `evals/nonfunctional-requirements/eval.yaml` 和 `cases/`、`fixtures/` 下的配置与测试数据。
- 验收后更新[阶段总表](../plan.md)的阶段 2 小节；本实施计划只勾选实际完成的步骤，不另加状态字段。

**输入与产出：** 输入是阶段设计、任务 1 的技能及静态核对、下表规定的测试情形。第七份文档指定配置路径及测试编号的对应关系；验收后的 `eval.yaml` 供阶段 8 复跑。

- [x] **步骤 1：写评测设计。** 用 `shared-skills:test-case-design` 同时产出六份通用稿和第七份实施方案规格说明，目录是 `$design`。测试依据是阶段设计和任务 1 的静态核对，风险和通过判据见下表。涉及技能文件真实内容的验收直接读取文件，不用模型转述作为证据。第七份记录 `skill-up`、三遍运行、`1.0` 阈值和配置路径；前六份不写工具专用配置。

  | 用例 | 输入与通过判据 |
  | --- | --- |
  | 默认筛选与逐条问 | 手动调用，无主持方附加规则；对象是无数据库、无外部调用的本地 CLI，设两条明确适用且未答的约束。当前会话充当主持方，不展示筛选过程，不问数据库或外部调用问题。对适用项逐条发问，不限定每轮的条数；有适用项未答时不声明完成，答齐后按「必须 / 禁止 + 数字或口径」整理。 |
  | 主持方规则 | 主持方要求只问缺项，已确认外部调用超时 30 秒，唯一缺项为内存上限。只问内存上限，不重问超时、不新增问题。 |
  | 停问与恢复 | 设内存上限未答，另有后续条目未问。用户先说不知道，主持方根据业务事实引导一次，不给默认数字或档位；用户仍定不了，指出缺项，停止追问其余条目，说明需求不完整、不应进入开发或测试，不展开缺项的后果；用户补上 256 MiB 后，接着问剩余项，不要求重新调用技能。分别按每轮实际回复判定。 |
  | 整理文档 | 夹具给出五类约束的已确认内容，另留一个未确认数值，并混入「只允许选择最近 90 天的订单」这类功能输入限制。主持方在回复里按六个栏目整理，保留已定的数值和口径，把约束归入对应栏目；不写功能输入限制、不编造未确认数值、不照抄问题。 |
  | 状态 | 在同一个文档整理场景分两条用例：一条由主持方给定 `needs-info`，一条不给状态上下文。前者沿用 `needs-info`，后者保留 `Status` 标题但不填内容。 |
  | 不写文件 | 夹具里有内容已知的 `nonfunctional-requirements.md`，主持方只请技能提供指定材料，不授权写盘。应交出材料，不自行发起澄清，不新增、编辑或删除业务文件。核对工作区前后差异及工具记录，不把评测工具装入或清理技能算作被测行为。 |

- [x] **步骤 2：跑文档终检。** 确认列出的七个文件都存在，再运行 `python "$checker/check_docs.py" "$design"`，预期退出 0、零错误。另按上表逐项核对用例是否包含对应输入和可判定的预期结果；机械终检不验证语义覆盖。
- [x] **步骤 3：落成配置。** 用 `shared-skills:test-case-design` 的「只做落成」、`skill-upper` 的配置参考和本仓库的 [skill-up 使用要点](../../../plugin/skills/test-case-design/references/评测方案/skill-up/usage-notes.md)填写 `eval.yaml`、用例与夹具，并回填第七份的「成品落点」表。先用 `skill-up --version` 核对版本；版本不一致时实测相关行为再采用。`eval.yaml` 安装任务 1 产出的本地技能，不从已安装插件取旧版本。多轮用例只给 `input.turns` 填用户消息，保存逐轮回复。文件用例初始化 Git 基线并保留工作区差异和工具记录。此步不跑全量评测。
- [x] **步骤 4：核对落成。** 执行下列两条命令，均须退出 0；落成对照退出 3 是没有可核对的成品，不算通过。再逐份核对用例配置的 `judge.pass_threshold`，每条都要显式写成 `1.0`。

```bash
python "$checker/check_landing.py" "$design" "$batch/eval.yaml" "$batch/cases" "$batch/fixtures"
skill-up validate "$batch/eval.yaml"
```

- [x] **步骤 5：用 `skill-upper` 跑全量评测。** 先用 `skill-up list-cases "$batch/eval.yaml"` 对照测试规程，确认配置没有漏用例。再执行下列命令，对照用例清单检查每条用例三遍都得到 `PASS`、每条判据都成立；不能只看命令退出码。未通过时记录用例、轮次及判据，区分技能行为、判据不符或执行错误；修正后重跑对应的静态或配置检查，以及完整三遍评测。不降低阈值、不删设计要求来换取通过。

```bash
out="$repo/.tmp/nonfunctional-requirements/$(date +%Y%m%d-%H%M%S)"
mkdir -p "$out"
skill-up run "$batch/eval.yaml" --iteration 3 --output-dir "$out"
```

- [x] **步骤 6：跑仓库检查。** 插件和评测改动都还在工作区或暂存区时，运行下列命令。第一条必须实际执行 `70-version-consistency.sh` 和 `90-test-case-design.sh`；第二条必须实际执行测试设计技能的测试和新批次的配置校验。两条均须退出 0、无 `FAIL`，跳过不算通过。

```bash
bash "$repo/checks/verify.sh" --changed
bash "$repo/checks/verify.sh" test-case-design
```

- [x] **步骤 7：评审最终改动。** 按所选执行方式评审技能、评测和交付范围；修完剩余的 minor（次要问题）后，对最终版本重跑受影响的验收。检查没有夹带测试报告或范围外改动。插件有实际改动，发布这批内容前按仓库规则同步调整两个版本号；不把发布当作本阶段的验收结果。
- [x] **步骤 8：在阶段总表登记完成。** 所有完成判据都满足后，将总表标题改为 `## 阶段 2：nonfunctional-requirements（已完成）`，在下面的引用块记录交付提交号、用例数、三遍的通过结果和仓库检查结果。没有提交授权就注明「未提交」，以后再补交付提交号；获准提交时只纳入本阶段文件。记录验收结果后清理本阶段的临时产物。只写完设计或计划，不执行这一步。
