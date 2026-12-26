# 需求：coding-workflow 与 test-case-design 的测评落成与跑测分流

## Status

ready

2026-12-26 用户核对通过，状态改为 `ready`。同日按已定共识订正范围内一处笔误（「不止写」改为「只写」）。

## 范围内

| 项 | 内容 |
|:---|:---|
| `coding-workflow` 测评阶段的分流 | `plugin/skills/coding-workflow/SKILL.md` 第 3 节总流程图「测评阶段」行与第 5 节「测评」第 3 条：设计文档经用户确认后，测试项是技能、规则等给模型使用的内容时，由 `/skill-upper` 落成与跑测；其它测试项不调用 `/skill-upper`。只写「不调用 `/skill-upper`」，不写「直接执行」。 |
| `test-case-design` 的同类表述 | `plugin/skills/test-case-design/SKILL.md` 的 description 与第 35 行（「管到哪为止」一节）、`plugin/skills/test-case-design/README.md` 里的同样写法，改为按测试项区分：测试项是技能、规则等给模型使用的内容时用 `/skill-upper`，其它测试项不调用 `/skill-upper`。 |
| 术语 | 涉及被测的那个东西时统一用「测试项」，不用「被测对象」（按 `GLOSSARY.md`）。 |
| 版本号 | 交付前按仓库约定把 `plugin/.claude-plugin/plugin.json` 与 `.claude-plugin/marketplace.json` 的版本号一起抬最后一位，两处一致。 |

## 范围外

| 项 | 内容 |
|:---|:---|
| 评测材料与跑测 | 不改 `evals/coding-workflow-rules/` 与其它 `evals/`；不建测评阶段，不跑测。 |
| `skill-judge` | 用户明确跳过：本次不按 `shared-skills:skill-judge` 判据核对现状、不修旧问题，交付前不做 `skill-judge` 复查。 |
| 其它文件 | 不改 `plugin/skills/coding-workflow/references/plan.md`、`plugin/skills/test-case-design/references/`、`plugin/skills/test-case-design/scripts/check_docs.py`、`plugin/skills/test-case-design/numbering.json`、`checks/`、`docs/` 与其它技能。 |
| 既有规则 | 不改「有测评时测评独立成阶段」、阶段类型五种取值与判定、开发阶段不涉及测评等既有规则；不改 `skill-upper` 技能本身。 |

## 触发条件

| 情形 | 说明 |
|:---|:---|
| 执行 `coding-workflow` 到测评阶段，设计文档经用户确认要落成与跑测 | 按总流程图与第 5 节「测评」第 3 条判断测试项类型，决定是否调用 `/skill-upper`。 |
| 用 `test-case-design` 设计完六份测评方案，要接下一步落成与跑测 | 按测试项类型决定下一步是否用 `/skill-upper`。 |

## 核心流程

```mermaid
flowchart TD
  触发["测评设计文档经用户确认，要落成与跑测"] --> 判断{"测试项是技能、规则等给模型使用的内容？"}
  判断 -->|"是：测试项是技能、规则等给模型使用的内容"| 技能["由 /skill-upper 落成与跑测"]
  判断 -->|"否：其它测试项"| 其它["不调用 /skill-upper"]
```

## 输入与取值范围

| 项 | 边界 |
|:---|:---|
| 输入 | 本需求没有输入。 |

## 改动项与改动边界

| 项 | 边界 |
|:---|:---|
| 技能类需求判断 | 本需求是技能类需求：修改已有技能 `plugin/skills/coding-workflow/` 与 `plugin/skills/test-case-design/`（改其中影响模型使用的文件）。按用户要求本次跳过 `shared-skills:skill-judge` 的现状核对与问题挑选，旧问题不修。 |
| `plugin/skills/coding-workflow/SKILL.md` | 只改第 3 节总流程图测评阶段几行与第 5 节「测评」第 3 条；两句的说法一致，都用「测试项是技能、规则等给模型使用的内容」；其余不动。 |
| `plugin/skills/test-case-design/SKILL.md` | 只改 description 与第 35 行（「管到哪为止」一节）里写死 `/skill-upper` 的表述；其余不动。 |
| `plugin/skills/test-case-design/README.md` | 只改写死 `/skill-upper` 的同样表述（第 5、18、68 行）；其余不动。 |
| 不改的文件 | `evals/`、`checks/`、`docs/`、`coding-workflow/references/plan.md`、`test-case-design/references/`、`test-case-design/scripts/check_docs.py`、`test-case-design/numbering.json` 及其它技能都不改。 |
| 版本号 | `plugin/.claude-plugin/plugin.json` 与 `.claude-plugin/marketplace.json` 两处一致并抬最后一位（当前 1.46.5）。 |

## 正常结果

| 情形 | 结果 |
|:---|:---|
| 测试项是技能、规则等给模型使用的内容 | 设计文档经用户确认后，由 `/skill-upper` 落成与跑测。`coding-workflow` 的总流程图与第 5 节第 3 条、`test-case-design` 的 description 与第 35 行、README 的说法一致。 |
| 其它测试项 | 设计文档经用户确认后，不调用 `/skill-upper`；条文不写「直接执行」。 |

## 异常结果

| 情形 | 结果 |
|:---|:---|
| 无 | 本需求不涉及异常情形。 |

## 怎么算做完

| 项 | 验收条件 |
|:---|:---|
| 文本改动 | `plugin/skills/coding-workflow/SKILL.md`、`plugin/skills/test-case-design/SKILL.md`、`plugin/skills/test-case-design/README.md` 按范围内各项改好；改动处关于测试项分流的说法一致；`evals/` 与上列不改的文件未被改动。 |
| 仓库校验 | `bash checks/verify.sh` 通过。 |
| 版本号 | `plugin/.claude-plugin/plugin.json` 与 `.claude-plugin/marketplace.json` 的版本号一致并已抬最后一位。 |
| 交付前复查 | 用户明确跳过 `skill-judge`，不做交付前复查。 |
| 测评 | 本次不做测评，不建测评阶段。 |
