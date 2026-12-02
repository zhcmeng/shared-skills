# 阶段 2 设计：接入仓库

## 意图与为什么

把已写好的技能接入 shared-skills 插件：使用者装上后能看到它、找到它、知道它与其他技能的边界；插件版本号抬到包含这个新技能的版本。

## 目标

- 技能目录 `README.md`：简短版，给人看。
- 仓库根 `README.md` 技能表格加一行。
- `plugin/.claude-plugin/plugin.json` 与 `.claude-plugin/marketplace.json` 的版本号从 1.36.3 抬到 1.37.0。
- 跑 `bash checks/verify.sh --changed`，通过。

## 非目标

- 不改 `test-case-design` 的 description。
- 不改 `plugin.json` 的 description——它不是完整技能清单，现有多个技能也未列出。
- 不做测评（`skill-upper`、`skill-judge`）。

## 约束

- 技能 README 给人看，Claude 运行时不读；运行只读 `SKILL.md` 与 `references/checklist.md`。
- 不写仓库外路径。
- 文件名英文，正文中文。
- 版本号两处必须一致；新增技能抬中间位，1.36.3 → 1.37.0。

## 做法

选 A：简短 README。详细版会把 SKILL.md 与票的内容再写一遍，两处容易漂移；本技能运行时只有两个文件，没有脚本和复杂背景要展开。

## 技能 README 结构

1. `# requirement-clarification`
2. 一句话：只做非功能约束的上下文技能，提供全量 18 条问题清单，供宿主技能读取。
3. 给人看的声明：Claude 运行时不读这份，读 `SKILL.md` 与 `references/checklist.md`。
4. 什么时候会触发：检查非功能约束、补性能上限、并发和超时定多少、数据规模多大、开工前把非功能需求过一遍。
5. 怎么用：宿主读取清单，按程序形态、有无数据库、有无外部调用、部署环境筛选，筛出的逐条问；答案落成「必须 / 禁止 + 数字或口径」；筛出的全部有答案才算完成；用户坚持答不出时声明需求不完整并停止。手动调用时当前对话的模型充当宿主。
6. 不做什么：不写测试用例、不做压力测试、不管功能需求与范围/输入边界、不写文件、不发起对话。
7. 文件结构：`README.md`（这份）、`SKILL.md`（主流程）、`references/checklist.md`（18 条清单）。

来源只写一句：内容据一份生命周期信息模型文档的 §2.2 整理，不写路径。

## 仓库 README 表格行

| `requirement-clarification` | 给需求里的非功能约束做澄清：提供 18 条全量问题清单，覆盖性能上限、并发与超时、失败与重试、资源边界、数据规模；宿主技能按实际情况筛选，筛出的必须全部答完。只管非功能约束，不管功能与边界；不发起对话、不独立出文档。用户坚持答不出时声明需求不完整并停止。 |

## 版本号

- `plugin/.claude-plugin/plugin.json`：`"version": "1.36.3"` → `"1.37.0"`。
- `.claude-plugin/marketplace.json`：`plugins[]` 里 `shared-skills` 那一项的 `"version": "1.36.3"` → `"1.37.0"`。

## 检查

`bash checks/verify.sh --changed`，期望全部通过。

## 验收

- 技能 README 存在，含上述各节。
- 仓库 README 表格有 `requirement-clarification` 一行。
- 两处版本号都是 1.37.0。
- `checks/verify.sh --changed` 通过。
