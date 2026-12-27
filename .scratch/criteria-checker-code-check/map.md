# criteria-checker 读代码核对

## Destination

把「criteria-checker 核对判据时给核对资料」的取舍全部定成无待定项：主控制派单时怎么给核对资料目录、怎么移除复检。定完交接给 `/shared-skills:coding-workflow` 流程走需求、设计、实施。本图只定决策，不直接修改任何技能正文文件。

## Notes

- **起点（2026-12-27 用户发现）**：`plugin/agents/criteria-checker.md` 第 18 行把「代码根目录」列为可选参数（「给了才用 Read、Grep、Glob 查代码事实，没给不查」）；`plugin/skills/coding-workflow/references/criteria-checker-dispatch.md` 第 10 行只写「代码根目录可选，给了才查」；三个设计技能（architecture-design、high-level-design、detailed-design）「怎么用」的派单说明只列被审文档、判据文件、依据文档。没有任何地方说明什么时候该传，实际评审中主模型从不传，criteria-checker 只读判据、设计文档与依据文档，不读代码。
- **为什么要读代码**：判据里有需要核对真实代码事实的条目——`plugin/skills/architecture-design/references/criteria.md` 判据 11「跨模块抽象」与 `plugin/skills/detailed-design/references/criteria.md` 判据 12「模块内部抽象」要求逐个登记使用者名单和数量、配置项必须有当前存在的调用方。不读代码只能核对文档有没有写名单，核对不了名单与数量是否与真实代码一致。上一张图 `builder-check-review` 的实测里，判据核对对照现有代码核实 import 与属性访问，发现抽象的使用者名单对不上（见该图 `map.md` 核心实测事实一节）。
- **已定取舍（建图时与用户逐题确认；需求文档核对时用户收窄范围为只做两件事：主控制给核对资料目录、移除复检，其他规则一律不加）**：
  1. 地图终点：只定决策，交接给 `/shared-skills:coding-workflow` 流程落地（与 `builder-check-review` 相同）。
  2. 输入参数第 4 项「代码根目录」改名「核对资料目录」（代码、skill 等，由主控制决定给哪些）；dispatch 文档派单节第 10 行相应改写（票 02、票 01 定）。
  3. 移除复检：照 builder check 交互一次派发、分拣后交用户批准，连带删改六处文件里「复检」「以 `判据核对通过` 为通过依据」相关的句子（票 01 定）。
  4. 其他一律不加：不设报缺行；不加「给了就要匹配核对」「对不上文字反馈」「通用核对规则加一条」等新规则；`SendMessage` 随复检一并去掉（需求文档核对时用户定）。
  5. 改动落点：`plugin/agents/criteria-checker.md`、`plugin/skills/coding-workflow/references/criteria-checker-dispatch.md`、`plugin/skills/coding-workflow/SKILL.md`、三个设计技能 `SKILL.md`（architecture-design、high-level-design、detailed-design）。
- **沿用上一张图的约束**：第三方 skill 只引用，不重复、不覆盖、不修改；`plugin/` 下会原样打包发给使用者，草稿只放 `.scratch/`；`plugin/` 有实际变动时交付前同步抬 `plugin/.claude-plugin/plugin.json` 与 `.claude-plugin/marketplace.json` 版本号（按 `CLAUDE.md` 规则）。
- **提问方式**：grilling 每次只问一个问题，等用户回答再问下一个，每题给推荐答案。
- **交接给 `coding-workflow`**：后续会话读本图 `Decisions so far` 与各票 `## Answer` 作为需求环节的直接输入；是否进行测评、是否进行 skill-judge 由需求环节按 `coding-workflow` 规则询问，本图不预设。
- **相关资产**：上一张图 `.scratch/builder-check-review/map.md`、`issues/06-stage12-review-skill.md`（criteria-checker 的输入参数与契约、language-idioms 方式 1、复检规则）、`issues/01-scope-and-rerun.md`（阶段 3 判据核对传代码根目录的原文）。

## Decisions so far

- [criteria-checker 正文的核对资料目录与移除复检](issues/02-agent-code-check-rules.md)：输入参数第 4 项「代码根目录」改名「核对资料目录」（代码、skill 等，调用方决定给哪些）；删「复检」节；其他一律不改。
- [主控制派单给核对资料的规则与移除复检](issues/01-dispatch-code-root-rule.md)：dispatch 文档派单节第 10 行改写为「核对资料目录可选（代码、skill 等），按被审文档由主模型决定给哪些，给了才查」；移除复检（照 builder check 交互：一次派发、分拣后交用户批准），连带删改六处文件里「复检」「以 `判据核对通过` 为通过依据」相关句子；不加对不上反馈处理等其它规则。

## Not yet specified

## Out of scope

- 落地实施（改 `plugin/` 下文件、抬版本号、验证）：本图只定决策，交接 `/shared-skills:coding-workflow` 流程执行。
- 修改三个设计技能「怎么用」与 `coding-workflow/SKILL.md` 里票 01 已定范围之外的内容（票 01 只改其中「复检」「判据核对通过」相关句子）。
- 修改各层 `criteria.md`、`language-idioms` 判据文件：本图不改判据文件内容。
- 修改 `criteria-checker` 的工具集（`tools: Read, Grep, Glob` 不变）与 `model` 参数：本图不涉及。
- 测评落成与跑测：由 `coding-workflow` 需求环节按流程询问是否进行，不在本图定。
