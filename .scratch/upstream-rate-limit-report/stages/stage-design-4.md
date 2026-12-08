# 阶段 4 设计：pass_threshold 严格按 1.0

## 意图与目标

规则里把 `pass_threshold: 1.0` 从建议改成硬要求：写评测配置时一律显式写 `1.0`。不写时 skill-up 取默认 0.7，与写 0.7 一样允许有判据不成立，不算 100% 通过。

起因是用户要求评测严格按 1.0。查 skill-up 源码确认默认值：`C:\Study\skill-up\internal\judge\agent_judge.go:25` 的 `DefaultPassThreshold = 0.7`，同文件 119–122 行在配置没写时取它，526 行 `PassRate >= PassThreshold` 就判 PASS。

规则文件现在这三句只说了「要每条判据都成立才算过，写 `pass_threshold: 1.0`」和「新落成的评测配置按 `1.0` 写」——是建议口吻，只管新落成的，没说「不写」的后果。

## 不做

- 不加跑测前检查：约束落在写评测配置的时候，跑测时不查。
- 不改存量配置：`evals/plain-language/cases/` 下九条 `pass_threshold: 0.7` 由用户自己改。
- 不改技能文档：`usage-notes.md` 第 88 行「不写时的默认值没试过」由 `skill-up-test-case-design-adaptation` 那个 effort 改；`文档模板.md`、`文档示例.md` 里「按 1.0 写」的话已有。
- 不改 skill-up 工具本身。
- 不改规则文件第 1–23 行与第 27 行以后：口径、分三遍跑、有错就停、有一遍没过、职责判据都不动。

## 约束

- 两份规则副本 `plugin/rules/skill-up-run-pass-criteria.md` 与 `.claude/rules/skill-up-run-pass-criteria.md` 逐字一致；`paths:` 声明不动。
- 文字按 `plugin/skills/plain-language/rules.md` 的要求写；不用 emoji 这类非 BMP 字符。
- 版本号两处从 1.39.3 抬到 1.39.4：对原有内容的修改抬最后一位。
- 提交前跑 `bash checks/verify.sh rules`。

## 考虑过的做法

| 做法 | 取舍 | 结论 |
|:---|:---|:---|
| 只改规则文件那三句 | 规则是写评测配置时加载的那份（`paths:` 含 `**/eval.yaml` 与 `**/cases/**/*.yaml`） | 选 |
| 规则加技能文档一起改 | 技能文档里「按 1.0 写」的话已有；`usage-notes.md` 那处归另一个 effort | 不选 |
| 加跑测前检查 | 用户定：靠写测试用例时保证，不查 | 不选 |
| 顺手把存量 0.7 改成 1.0 | 存量由用户自己改 | 不选 |

## 已定的做法

### 规则文件 `plugin/rules/skill-up-run-pass-criteria.md` 第 24–26 行

现在这三行：

```markdown
**判据按条计分，`pass_threshold` 是过线的比例。**要每条判据都成立才算过，写 `pass_threshold: 1.0`。
写成 0.7 这类值时，得分到了 0.7 就判 PASS，也就是允许有判据不成立，那不算 100% 通过。
新落成的评测配置按 `1.0` 写。
```

换成这两行：

```markdown
**判据按条计分，`pass_threshold` 是过线的比例。**写评测配置时一律显式写 `pass_threshold: 1.0`：每条判据都成立才算过。
不写时 skill-up 取默认 0.7；写成 0.7 这类值时，得分到了 0.7 就判 PASS——两种都允许有判据不成立，那不算 100% 通过。
```

三处变化：「要每条判据都成立才算过，写 `pass_threshold: 1.0`」改成「写评测配置时一律显式写 `pass_threshold: 1.0`」，从建议变成硬要求，落点在写配置的时候；补上「不写时 skill-up 取默认 0.7」；删掉「新落成的评测配置按 `1.0` 写」，「新落成的」这个限定去掉，存量也归这条管。

### 项目级副本

改完把 `plugin/rules/skill-up-run-pass-criteria.md` 整份逐字复制到 `.claude/rules/skill-up-run-pass-criteria.md`。

### 版本号

`plugin/.claude-plugin/plugin.json` 与 `.claude-plugin/marketplace.json` 的 `version` 一起从 1.39.3 抬到 1.39.4。两个文件里的 `description` 不改。

## 验收

- 规则文件里搜「新落成的评测配置」没有结果。
- 规则文件里有「写评测配置时一律显式写 `pass_threshold: 1.0`」与「不写时 skill-up 取默认 0.7」这两句。
- 规则文件第 1–23 行与第 27 行以后与现在一致；`paths:` 声明与现在一致。
- 两份规则副本逐字一致。
- `bash checks/verify.sh rules` 通过。
- 改过的文件里没有码点大于 U+FFFF 的字符。

## 留给实施者的

- 改动顺序与提交粒度。
- 验收里各条命令的具体跑法。
