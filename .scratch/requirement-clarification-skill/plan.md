# 计划：requirement-clarification 技能

## 目标

把票 01–04 的结论落成 shared-skills 插件里的 requirement-clarification 技能。

## 阶段

### 阶段 1：写 SKILL.md

先做设计（`stages/stage-design-1.md`，brainstorming 产出），再写计划（`stages/stage-plan-1.md`，writing-plans 产出），确认后执行。

内容按票 01–04 的结论：

- 定位：只做非功能约束，不发起、不接管对话，由宿主技能读取使用；手动调用时当前对话的模型充当宿主。
- 全量 18 条问题清单：数据规模、性能上限、并发与超时、资源边界、失败与重试。
- 筛选规则：宿主按程序形态（服务端、CLI、批处理）、有无数据库、有无外部调用、部署环境自行筛选，不展示筛选过程；筛出的必须全部答完。
- 停止规则：先从业务事实引导一次；用户仍坚持答不出，声明需求不完整、停止、声明不应进入开发或测试；缺口只说缺哪项；用户补上数字后接着问。
- 答案要求：必须 / 禁止 + 数字或口径，不写「尽量」「注意」。
- description：只写使用场景。
- 产出：`plugin/skills/requirement-clarification/SKILL.md`。

### 阶段 2：接入仓库

先做设计（`stages/stage-design-2.md`），再写计划（`stages/stage-plan-2.md`），确认后执行。

- 技能目录 `README.md`：给人看的维护说明（这技能是什么、清单怎么改、与哪些技能分界）。
- 仓库根 `README.md` 的技能表格加一行。
- 版本号：`plugin/.claude-plugin/plugin.json` 与 `.claude-plugin/marketplace.json` 从 1.36.3 抬到 1.37.0（新增技能，抬中间位）。
- 检查：`bash checks/verify.sh --changed`。

## 不做

- 技能建成后的测评：交给 `skill-upper` 与 `skill-judge`。
- 做成常驻规则。
- §2.2 以外的生命周期环节。
