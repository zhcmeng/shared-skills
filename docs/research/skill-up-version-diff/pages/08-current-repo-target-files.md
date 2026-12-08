# 当前仓库目标文件的现状（只读，未修改）

访问日期 2026-12-06。仓库根：`C:/Study/shared-skills`。

## 目标文件清单

| 文件 | 作用 | 端 |
|:---|:---|:---|
| `plugin/rules/skill-up-run-pass-criteria.md` | 常驻规则：跑 3 遍、每条判据全成立才算通过 | 新增未跟踪文件（同内容在 `.claude/rules/`） |
| `plugin/skills/test-case-design/SKILL.md` | 技能主流程 | 159 行左右（含落成边界） |
| `plugin/skills/test-case-design/README.md` | 给人看的技能说明 | 版本锁定与产出约定 |
| `plugin/skills/test-case-design/references/评测方案/skill-up/README.md` | 技能自己写的方案说明 | 锁定 v0.14.0 |
| `plugin/skills/test-case-design/references/评测方案/skill-up/usage-notes.md` | 技能自己写的实况笔记 | 锁定 v0.14.0，105 行 |
| `plugin/skills/test-case-design/references/文档模板.md` | 六份与第七份的栏位契约 | 第 427 行「同一批默认跑一遍」 |
| `plugin/skills/test-case-design/references/文档示例.md` | 填写示例 | 第 294 行「同一批默认跑一遍」 |
| `plugin/skills/test-case-design/references/实施方案与落成.md` | 第七份与落成步骤 | 读取 `/skill-upper` 与 usage-notes |
| `plugin/skills/test-case-design/scripts/check_docs.py` | 产出自检 | 不解析 skill-up 配置语义 |
| `plugin/skills/test-case-design/scripts/check_landing.py` | 落成对账 | 只对编号与路径 |
| `tests/test-case-design/test_example.py` | 技能测试 | `VENDOR_PIN = "v0.14.0"`（第 69 行） |
| `checks/verify.d/90-test-case-design.sh` | 仓库检查链 | watch: `evals/ plugin/skills/test-case-design/ tests/test-case-design/` |

## 关键行与原文

### plugin/rules/skill-up-run-pass-criteria.md

29 行。frontmatter 的 `paths` 覆盖：
`**/eval.yaml`、`**/eval-*.yaml`、`**/cases/**/*.yaml`、`**/result.json`、
`**/grading.json`、`**/benchmark.json`。

正文的五个判断：

1. 默认跑 3 遍，3 遍里每一遍的每条用例都 PASS、每条判据都成立才算通过。
2. 跑法 `skill-up run <配置路径> --iteration 3`；看终端汇总行。
3. `pass_threshold` 是过线比例；要每条判据成立写 `1.0`；新落成按 `1.0` 写。
4. 有一遍没过就是没通过；ERROR 是没拿到结论，同样不算通过。
5. 与 `test-case-design` 文档「同一批默认跑一遍」冲突时，以本条为准。

### plugin/skills/test-case-design/references/评测方案/skill-up/README.md

第 12 行：

> **锁定版本：`v0.14.0`（2026-10-20）。** … 读 `usage-notes.md` 前先跑一次
> `skill-up --version`；与这个版本不一致时，把 `usage-notes.md` 当历史版本用，
> 产出里涉及运行时行为的结论标「待确认」。

### plugin/skills/test-case-design/references/评测方案/skill-up/usage-notes.md

- 第 5 行：`**对着的版本：skill-up v0.14.0（2026-10-20）**`
- 第 11 行：版本不一致时按历史版本用、运行时结论标「待确认」。
- 第 38 行：铺夹具跳过 `.` 开头的文件与目录（标注 2026-10-02、v0.12.0 实测）。
- 第 45 行：`skills` 只能配在 `eval.yaml`；在用例层写会「validate 照样报 valid」，
  多出的字段静默丢掉（2026-11-04、v0.14.0 实测）。
- 第 79 行：MCP 工具名写 `server::tool`，并明说「不是 `mcp__server__tool` 那种写法」；
  转录是否同样记录标「待确认」。
- 第 82 行：`pass_threshold` 按条计分；要全成立写 `1.0`；不写时的默认值「没试过」。
- 第 83 行：报告格式要显式列；`result.json` 一直写，HTML 要列 `html`。
- 第 84 行：判官回话要能直接当 JSON 读，代码围栏不算；解析失败重试一次；
  超时或重试失败报 ERROR。
- 第 86 行：相对 `--output-dir` 从 0.14.0 起可用。
- 第 95 行：`setup_steps` 是批次级；用例层没有这个字段（同第 45 行）。

### plugin/skills/test-case-design/references/文档模板.md

- 第 421 行：输出目录按批取时间戳；`iteration-N/` 由方案自己追加；报告不进 git。
- 第 427 行：**同一批默认跑一遍**；不靠多跑看稳不稳；`--iteration` 不传时
  skill-up 自己在上一回后面追加 `iteration-N/`。

### plugin/skills/test-case-design/references/文档示例.md

- 第 294 行：同一批默认跑一遍，与模板第 427 行同义。

### plugin/skills/test-case-design/SKILL.md

- 第 36 行：落成只摆配置、不跑测；跑测与按结果改判据是 `/skill-upper` 的活。
- 第 163-165 行：落成排在文档之后；落成要读四样，含 `/skill-upper` 与 usage-notes。
- 第 192 行：`skill-up` 是方案名，通用稿不认具体环境。

### tests/test-case-design/test_example.py

- 第 69 行：`VENDOR_PIN = "v0.14.0"`。
- 第 346-349 行：检查 `references/评测方案/skill-up/README.md` 里是否出现这个版本号。
  也就是说，升级锁定的版本时必须同步改测试常量，否则这条测试失败。

### evals/ 下的落成产出

- `evals/translate-docs/test-case-design/Implementation Specification.md` 第 52 行：
  「`skills`、`environment.setup_steps`、`cases.parallelism`、`cases.defaults` 只认批次那一层；
  配到一条用例那一层不会报错，是默默丢掉的。」
  这描述的是 v0.14 及以前的行为，在 v0.15+ 的严格解析下不再成立（见 notes 第 3.2 节与第 5.5 节）。
- `evals/plain-language/test-case-design/Implementation Specification.md` 第 51 行有同类表述：
  「`skills` 只能配在 `eval.yaml` 那一层，一条用例一层配不了」。

### 仓库当前状态

- 工作区有未提交改动：`.claude-plugin/marketplace.json`、`plugin/.claude-plugin/plugin.json`、
  `checks/verify.d/25-rules-sync.sh`、`.scratch/coding-guidance-skills/map.md`；
  新增未跟踪规则两份（`plugin/rules/`、`.claude/rules/`）。
- `checks/verify.d/25-rules-sync.sh` 已把 `skill-up-run-pass-criteria.md` 列入双副本一致性检查。
- 本次研究没有改动以上任何正式文件。

## 本机环境（判断「需进一步验证/环境限制」用）

- `command -v skill-up` → `C:/Users/GameZ/.local/bin/skill-up`
- `skill-up --version` → `skill-up version 0.16.0`
- `~/.claude/skills/skill-upper/` 安装于 2026-11-20 22:36。
  按忽略行尾（CRLF/LF）比较：
  - `SKILL.md`、`references/cli.md`、`references/judge-types.md`、`references/case-yaml.md`、
    `references/install.md`、`README.md` 与 **v0.15.0 完全相同**；
  - `references/eval-yaml.md` 与 v0.15.0 相同，比 v0.16.0 少一行（v0.16.0 新增的
    mocked MCP `tools` 说明）。
  - 因此本机 `/skill-upper` 参考文档实际是 v0.15.0 内容，而 CLI 是 0.16.0。
- `test-case-design` 的 README/usage-notes/测试锁定 v0.14.0。三者（技能锁定 0.14、
  参考文档 0.15、CLI 0.16）不一致。
