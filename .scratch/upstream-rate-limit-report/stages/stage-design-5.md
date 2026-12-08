# 阶段 5 设计：评测用例默认并发跑

## 意图与目标

规则文件里加一条并发规则：写评测配置时 `cases.parallelism` 取 `min(用例中最大可并行的数量, 8)`，几条用例互不相扰时不要取 1，串行的代价按用例数翻倍。互相扰的那几条算一条并发的位置；skill-up 的调度不感知用例之间的依赖，要让它们真的错开，就拆到另一份 `eval.yaml` 里取 `parallelism: 1` 单独跑。

起因是用户问「有没有并发、串行执行的规则」。查下来：

- 规则文件 `plugin/rules/skill-up-run-pass-criteria.md` 里没有并发规则，唯一提到并发的是第 38 行「降并发、串行这类绕开它的做法根本不起作用」，那句说的是上游限流时别降并发。
- 技能文档里有三处，都是写测试方案那一侧的：`references/文档模板.md:413`（第七份「说明」那一块的「这一批能不能并发」）、`references/评测方案/skill-up/usage-notes.md:78`（并发的单位是一条用例，调度是补位式的）、同文件 `:103`（共用一处写死路径的用例不能并发跑）。
- 跑测那一刻加载的是规则文件，它对并发一个字没说。

## 不做

- 不改存量配置。`evals/` 下现有 8 份配置里 `architecture-design` 取 5、`nonfunctional-requirements` 取 4、`translate-docs` 取 4，`plain-language`、`requirements-doc`、`token-counter` 三处取 1。取 1 的三处里 `token-counter` 有真实理由（干净机器用例必须串行），另两处的实施方案写的理由是「报告按顺序好读」和「沿用 1」，改不改由用户定。
- 不改技能文档。`文档模板.md:413` 那条是写测试方案时的指导，与规则文件这条不冲突。
- 不改 skill-up 工具本身。
- 不改规则文件其余各段。

## 约束

- 两份规则副本 `plugin/rules/skill-up-run-pass-criteria.md` 与 `.claude/rules/skill-up-run-pass-criteria.md` 逐字一致；`paths:` 声明不动。
- 文字按 `plugin/skills/plain-language/rules.md` 的要求写；不用 emoji 这类非 BMP 字符。
- 版本号两处从 1.40.1 抬到 1.40.2：对原有内容的修改抬最后一位。
- 提交前跑 `bash checks/verify.sh rules`。

## 考虑过的做法

| 做法 | 取舍 | 结论 |
|:---|:---|:---|
| 规则文件加并发规则，存量配置不动 | 规则是跑测时加载的那份，现在它对并发没说；存量配置属于别的 effort 的产物 | 选 |
| 规则加存量配置一起改 | 改配置要各自走流程，且 `token-counter` 的 1 有真实理由 | 不选 |
| 并发数给具体默认值（如固定 5） | 具体数取决于机器与上游额度，写死一个在别的机器上会出问题 | 不选，改成公式 |
| 并发数按机器扛得住取大，不设上限 | 用户定上限 8 | 不选，取 `min(..., 8)` |
| 判据之外列举常见的必须串行情形 | 列举会被当成封闭清单，模型会拿「不在清单里」当台阶；判据是「共用什么」，不会漏 | 不选，只给判据 |
| 互相扰的那几条整批降到 1 | 把整批拖慢 | 不选 |
| 互相扰的那几条拆到另一份 `eval.yaml` 取 1 单独跑 | 保住主批速度，也真的让那几条错开 | 选 |

## 已定的做法

### 「用例中最大可并行的数量」怎么算

互相扰的那一组整体只占一条并发的位置。一批 15 条用例里 3 条共用一份夹具，算 15 − 3 + 1 = 13 条，`min(13, 8)` 取 8。

### 互相扰的那几条怎么落

skill-up 的配置里没有用例间依赖、互斥、独占这类概念：`cases.parallelism` 只是一个并发数，传给调度器当同时跑几条（`C:\Study\skill-up\internal\runner\runner.go:249`），调度是补位式的，不会因为两条用例共用一份夹具就把它们错开。所以「算的时候占一条并发的位置」只在算的时候成立，跑的时候不保证那几条不同时跑。要真的错开只有两条路：整批降到 1，或拆到另一份 `eval.yaml` 里取 `parallelism: 1` 单独跑。规则写后者。

### 规则文件 `plugin/rules/skill-up-run-pass-criteria.md`

在 `pass_threshold` 那段（「跑完发现阈值不是 `1.0`……」）之后、「有一遍没过」那段之前，插入这一段：

```markdown
**一批用例默认并发跑。**`cases.parallelism` 取 `min(用例中最大可并行的数量, 8)`：几条用例互不相扰时不要取 1，串行的代价按用例数翻倍。
互相扰的那几条（共用一处写死的路径、共用一个环境、共用一份夹具）算一条并发的位置；skill-up 的调度不感知用例之间的依赖，要让它们真的错开，就把那几条拆到另一份 `eval.yaml` 里取 `parallelism: 1` 单独跑，并写明扰在哪、降到几、凭什么。
```

其余各段都不动。

### 项目级副本

改完把 `plugin/rules/skill-up-run-pass-criteria.md` 整份逐字复制到 `.claude/rules/skill-up-run-pass-criteria.md`。

### 版本号

`plugin/.claude-plugin/plugin.json` 与 `.claude-plugin/marketplace.json` 的 `version` 一起从 1.40.1 抬到 1.40.2。两个文件里的 `description` 不改。

## 验收

- 规则文件里有并发段，含公式 `min(用例中最大可并行的数量, 8)`、「算一条并发的位置」、「拆到另一份 `eval.yaml` 里取 `parallelism: 1` 单独跑」这三样。
- 规则文件其余各段与现在一致；`paths:` 声明与现在一致。
- 两份规则副本逐字一致。
- `bash checks/verify.sh rules` 通过。
- 改过的文件里没有码点大于 U+FFFF 的字符。

## 留给实施者的

- 改动顺序与提交粒度。
- 验收里各条命令的具体跑法。
