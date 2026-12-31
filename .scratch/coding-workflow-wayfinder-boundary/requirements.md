# 需求：coding-workflow 的 wayfinder 阶段只定需求

## Status

ready

## 范围内

| 项 | 内容 |
|:---|:---|
| wayfinder 阶段的界线 | 在 `plugin/skills/coding-workflow/SKILL.md` 的 `mattpocock-skills:wayfinder` 一节写明：wayfinder 阶段（含地图上的决策票与 grilling 提问）只定方向、范围、规格层的决策（需求层）；写法、组织、落地层的方案留给后续设计阶段。 |
| 界线判据 | 写成一句判断标准「定下来会改变对外可观察的行为或产物的，属于需求层，在 wayfinder 阶段定；只是写法、组织、落地方式变的，留到后续设计阶段」，后面用括号列两边的代表类目（不写成穷举清单）：需求层列职责边界、覆盖范围、触发条件、产物形态、流程规则，实现层列措辞、章节排布、引用还是复述、副本同步、检查工具、评测用例。 |
| 界线适用的入口 | 凡走 wayfinder 的地方都只管需求（不区分首次发起还是后续补票）；哪些地方用 wayfinder 按原有规则不变。 |
| 回退规则的限定 | 总则「任意节点发现需要用户定夺的缺口……请用户输入 `/mattpocock-skills:wayfinder` 补一张决策 ticket」与需求环节第 6 条「需要用户定夺的缺口（多方案取舍、影响范围边界）……请用户输入 wayfinder 补票」把「缺口」限定为需求缺口；设计阶段（含阶段 1、2）的实现层取舍不回 wayfinder，留给当前设计阶段按自己的流程（brainstorming 的 lay out the approaches；阶段 1、2 走各自的设计技能）交用户选。 |
| 地图完成条件 | 按需求层判：地图上方向、范围、规格层的决策都已定、没有待定的需求项，就可以进入需求环节；实现层的待定项不进 wayfinder，不纳入完成条件，留到后续设计阶段。第 3 节流程图里「按 wayfinder 的地图完成条件确认没有待定项」按同一口径对齐。 |
| 各处表述一致 | 第 3 节流程图、第 4 节总则、`mattpocock-skills:wayfinder` 一节、需求环节第 6 条里与这条界线相关的表述一致。 |
| 版本号 | 本次修改 `plugin/` 下原有技能内容，按仓库规则把版本号最后一位抬高（`1.46.26` → `1.46.27`），`plugin/.claude-plugin/plugin.json` 与 `.claude-plugin/marketplace.json` 两处保持一致。 |
| skill-judge | 改动落在技能包（`coding-workflow`），触发 skill-judge 规则；不进行。 |
| 测评 | 不进行 |

## 范围外

| 项 | 内容 |
|:---|:---|
| 第三方技能 | 不改 `mattpocock-skills:wayfinder`、`mattpocock-skills:grilling` 两个第三方技能本身。 |
| 模板与其他流程节点 | 不改 `plugin/skills/coding-workflow/references/` 下的模板（含 `references/plan.md`）与其他流程节点。 |
| 其它技能与文件 | 不改 `GLOSSARY.md`、`evals/`、`checks/` 与其它技能、判据。 |
| 推送到远端 | 只做本地提交，不推送；是否推送由用户决定。 |
| 其它工作的未提交改动 | 工作区中不属于本需求的未提交改动不纳入各阶段提交。 |
| skill-judge | 不进行：不建 skill-judge 阶段，不读判据，设计与实施时不按判据改，记入范围外。 |
| 测评 | 不进行：不设测评阶段，不做测试设计、落成与跑测，记入范围外。 |

## 触发条件

| 情形 | 说明 |
|:---|:---|
| coding-workflow 流程进入 wayfinder 阶段 | 用户输入 `/mattpocock-skills:wayfinder` 发起后，wayfinder 阶段向用户提问或建决策票时。 |
| 设计或实现阶段发现需要用户定夺的需求缺口 | 按回退规则请用户输入 `/mattpocock-skills:wayfinder` 补一张决策 ticket 时。 |

## 核心流程

```mermaid
flowchart TD
  触发["wayfinder 阶段要向用户提问或建决策票"] --> 判断{"这条决策定下来会改变对外可观察的行为或产物吗？"}
  判断 -->|"会：需求层（方向、范围、规格）"| 需求["在 wayfinder 阶段定：向用户提问、建决策票"]
  判断 -->|"不会：写法、组织、落地"| 留待["不在 wayfinder 定，留给后续设计阶段"]
  需求 --> 完成{"需求层的决策都已定，没有待定的需求项？"}
  完成 -->|"是"| 下一步["进入需求环节"]
  完成 -->|"否"| 继续["继续 wayfinder 阶段"]
```

## 输入与取值范围

| 项 | 边界 |
|:---|:---|
| 本需求没有输入 | 本需求只修改技能文档中的规则文本，没有运行时输入。 |

## 改动项与改动边界

| 项 | 边界 |
|:---|:---|
| `plugin/skills/coding-workflow/SKILL.md` | 第 3 节流程图 wayfinder 行的地图完成条件口径；第 4 节总则「任意节点发现需要用户定夺的缺口」；第 4 节 `mattpocock-skills:wayfinder` 一节（界线本体、判据、适用入口、地图完成条件）；第 4 节需求环节第 6 条「需要用户定夺的缺口」的限定；其余内容不变。 |
| 版本号文件 | `plugin/.claude-plugin/plugin.json` 与 `.claude-plugin/marketplace.json` 的 `version` 同步由 `1.46.26` 改为 `1.46.27`。 |
| skill-judge | 改动落在技能包（`coding-workflow`），触发 skill-judge 规则；不进行。 |
| 测评 | 不进行。 |

## 正常结果

| 情形 | 结果 |
|:---|:---|
| wayfinder 阶段的决策属于需求层 | 在 wayfinder 阶段定：向用户提问、建决策票，收进地图。 |
| 出现实现层（写法、组织、落地）的取舍 | 不在 wayfinder 定，留到后续设计阶段。 |
| 地图上没有待定的需求项 | 按需求层的完成条件确认通过，进入需求环节。 |
| 设计阶段发现需求缺口、需要用户定夺 | 请用户输入 `/mattpocock-skills:wayfinder` 补一张决策 ticket 并等待。 |

## 异常结果

| 情形 | 结果 |
|:---|:---|
| 设计阶段遇到实现层多方案取舍 | 不回 wayfinder，留给当前设计阶段按自己的流程交用户选。 |
| 实现层的待定事项 | 不进 wayfinder，不纳入地图完成条件，留到后续设计阶段。 |

## 怎么算做完

| 项 | 验收条件 |
|:---|:---|
| 界线写入 wayfinder 一节 | `SKILL.md` 的 `mattpocock-skills:wayfinder` 一节写明 wayfinder 阶段只定需求层（方向、范围、规格）的决策，并含判据一句与括号代表类目。 |
| 适用入口 | 写明凡走 wayfinder 的地方都只管需求，不区分首次发起与后续补票。 |
| 回退规则限定 | 总则与需求环节第 6 条把回 wayfinder 的缺口限定为需求缺口；实现层取舍留给当前设计阶段。 |
| 地图完成条件 | 按需求层判：需求层的决策都已定、没有待定的需求项即可进入需求环节；实现层待定项不进 wayfinder、不纳入完成条件。 |
| 表述一致 | 流程图、总则、wayfinder 一节、需求环节第 6 条四处口径一致，不互相冲突。 |
| 其它不变 | 第三方技能、`references/`、`GLOSSARY.md`、`evals/`、`checks/` 等无 diff。 |
| 版本号 | `plugin.json` 与 `marketplace.json` 两处版本号均为 `1.46.27`。 |
| 校验 | `bash checks/verify.sh` 通过。 |
