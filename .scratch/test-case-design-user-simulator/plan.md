# test-case-design-user-simulator 实施计划

## 目标

按 wayfinder 的四张决策票改 `test-case-design` 技能的参考文档：整篇重排 `references/评测方案/skill-up/方案说明.md` 并新增「不同测试方式怎么选」与多轮／模拟用户条目；同步 `references/文档模板.md` 第十节「说明」的必写清单与第 425 行；在 `references/harness/claude-code/说明.md` 第一节补多轮斜杠规则；同步 `references/实施方案规格说明.md` 的章节引用；交付前抬插件版本号。

## 前提

- `requirements.md` 与 `nonfunctional-requirements.md` 的 Status 均为 `ready`（用户 2026-12-17 核对）。
- 决策依据：[map.md](map.md) 的 `Decisions so far` 与四张已解决的票：「不同测试方式的适用场景指导：写到哪一侧、写哪些内容」（04）、「第七份「说明」块的多轮用户侧写法」（01）、「方案说明.md 新增节与旧事实修正」（02）、「模板第十节旧事实行与 harness 斜杠规则」（03）。
- 事实依据：`/skill-upper` 的 `references/case-yaml.md`、`eval-yaml.md`、`runtime-behavior.md` 等；本机 `C:\Study\skill-up` 与核查笔记 `.tmp/research/skill-up-user-simulator/notes.md`。
- 现状：`方案说明.md` 有七节（七条事实表、跑不了原样、模型栏角色别名、运行目录、超时五分钟、仅用户调用技能、别让被测和判官做无关的事）；`文档模板.md` 第十节「说明」必写清单与第 425 行；`harness/claude-code/说明.md` 第一节；`实施方案规格说明.md` 第 13 行对 `方案说明.md` 第四、六、七节的引用。
- 仓库规则：本次动了 `plugin/`，交付前把 `plugin/.claude-plugin/plugin.json` 与 `.claude-plugin/marketplace.json` 的版本号一起抬最后一位（当前两处都是 `1.45.16`），两处一致；提交与否由用户决定。

## 阶段

### 阶段 1：架构设计（全局）（已完成）

**类型**：架构设计

> 完成记录：结论文档 [architecture-design.md](architecture-design.md) 正文写「本层不适用」与依据，`Status: frozen`；用户 2026-12-17 确认。提交号由用户提交后补记。

**目的**

判断本需求是否改变 shared-skills 插件的系统边界、模块划分、依赖方向、变化范围与技术部署约束。判断：本层不适用。依据：本次只改 `test-case-design` 技能内的 Markdown 参考文档（`方案说明.md`、`文档模板.md` 第十节、`harness/claude-code/说明.md` 第一节与 `实施方案规格说明.md` 的一处章节引用），不改变系统边界、模块划分、依赖方向、变化范围与技术部署约束。

**改哪些文件**

- 新增 `.scratch/test-case-design-user-simulator/architecture-design.md`（结论文档）

**关键实现点**

1. 按架构层职责判不适用，正文只写「本层不适用」与依据，不套技能模板栏目。
2. 用户确认后 `Status: frozen`，不要求 builder check。

**完成判据**

- 结论文档经用户确认，`Status: frozen`。

### 阶段 2：高层设计（全局）（已完成）

**类型**：高层设计

> 完成记录：结论文档 [high-level-design.md](high-level-design.md) 正文写「本层不适用」与依据，`Status: frozen`；用户 2026-12-17 确认。提交号由用户提交后补记。

**目的**

判断本需求是否存在跨组件、跨模块的完整场景数据流、通信协议、持久化与事务边界。判断：本层不适用。依据：本次只改 Markdown 文档，没有跨组件数据流、通信协议、持久化与事务边界。

**改哪些文件**

- 新增 `.scratch/test-case-design-user-simulator/high-level-design.md`（结论文档）

**关键实现点**

1. 按高层层职责判不适用，正文只写「本层不适用」与依据，不套技能模板栏目。
2. 用户确认后 `Status: frozen`，不要求 builder check。

**完成判据**

- 结论文档经用户确认，`Status: frozen`。

### 阶段 3：开发（方案说明重排与技能文档同步）（已完成）

**类型**：开发

> 完成记录：重排并补写 `plugin/skills/test-case-design/references/评测方案/skill-up/方案说明.md`（八节），改 `references/文档模板.md` 第十节，在 `references/harness/claude-code/说明.md` 第一节补多轮斜杠规则，同步 `references/实施方案规格说明.md` 的章节引用；版本号两处 `1.45.16` → `1.45.17`；`bash checks/verify.sh` 通过、`bash tests/run.sh test-case-design` 通过。另把 `tests/prepare-local/test_prepare_local.py` 的 `usage_relpath()` 改为按内容查找（原硬编码第 16 行，重排后 47 例回归失败），并把 `evals/coding-workflow-rules/eval.yaml` 的 wayfinder 路径改到本机插件缓存 `@USERPROFILE@/.claude/plugins/cache/mattpocock/mattpocock-skills/1.3.2/skills/engineering/wayfinder`；`bash tests/run.sh prepare-local` 全部通过。另按用户要求修掉范围外旧引用：`evals/high-level-design/test-case-design/Decision Basis.md` 的旧节号改成章节名，`evals/test-case-design/test-case-design/` 四个文件的「第 16 行」改为「第 15 行」，`plugin/skills/test-case-design/README.md` 树状图描述同步；`bash checks/verify.sh` 与 `bash tests/run.sh test-case-design` 通过。提交号由用户提交后补记。

**目的**

按已定决策改 `test-case-design` 的四份参考文档：重排并补写 `方案说明.md`（新增「不同测试方式怎么选」与配套判据写法，补多轮／模拟用户条目，删旧事实行，字段与凭据只给指引）、同步 `文档模板.md` 第十节「说明」必写清单与第 425 行、在 `harness/claude-code/说明.md` 第一节补多轮斜杠规则、同步 `实施方案规格说明.md` 里对 `方案说明.md` 的章节引用；交付前抬插件版本号并通过仓库检查。

**改哪些文件**

- `plugin/skills/test-case-design/references/评测方案/skill-up/方案说明.md`
- `plugin/skills/test-case-design/references/文档模板.md`（只第十节）
- `plugin/skills/test-case-design/references/harness/claude-code/说明.md`（只第一节）
- `plugin/skills/test-case-design/references/实施方案规格说明.md`（只同步对 `方案说明.md` 的章节引用）
- 新增 `.scratch/test-case-design-user-simulator/stages/stage-design-3.md`、`stage-plan-3.md`
- 交付前：`plugin/.claude-plugin/plugin.json`、`.claude-plugin/marketplace.json`（版本号一起抬最后一位，两处一致）

**关键实现点**

1. `方案说明.md` 按写第七份的环节重排：保留「事实与后果」总表在最前；后面依次是「不同测试方式怎么选」（含配套判据写法）→「用户的输入怎么摆（含仅用户调用技能）」→「环境与路径」→「模型与凭据」→「判据与无关动作」→「跑不了原样」那几条怎么写 →「跑测（超时、调试与验收）」；现有七节里重复、交叉的内容并进对应节。
2. 选型规则与配套判据写法按票 04：单轮用 `input.prompt`；多轮默认自主模拟（`input.prompt` ＋ `user_simulator.scenario`）；整条台词已确定、不依赖被测回答才用 `input.turns` 固定台词；个别固定轮用固定 `content`（混合）；判据只评价被测、不钉模拟用户会说的台词、不依赖轮数；模拟用户跑偏算用例设计问题。
3. 多轮与模拟用户的事实和设计后果按票 02 分进「用户的输入怎么摆」「模型与凭据」「跑测」，删掉旧事实行「多轮只收 `user` 角色」；skill-up 已有的字段用法与限制只给指引，不复述 `/skill-upper` 的 references。
4. `文档模板.md` 第十节按票 01、03 改：「说明」必写清单加「不同测试方式怎么选」，扩写「消息与上下文怎么渲染」（开场句与 `input.prompt` 的对应、`scenario` 的事实与回答规则（含主动性）、`max_turns`），模拟用户的模型与凭据写进说明块讲模型的那一栏，判据写法引 `方案说明.md` 不另立条目，不规定固定小节号与条序；第 425 行删掉旧事实例子，只指向 `方案说明.md` 的「事实与后果」总表；前九节不动。
5. `harness/claude-code/说明.md` 第一节按票 03 补「多轮只在第一轮以 `/技能名` 开头」的写法规则：固定多轮写在第一条 `turns` 的 `content` 开头，模拟用户写在 `input.prompt` 开头，后续轮与模拟用户的 scenario 不写斜杠命令；写成写法规则，不写成机制事实。
6. 同步 `实施方案规格说明.md` 里对 `方案说明.md` 第四、六、七节的引用，改到重排后的章节。
7. 不改范围外文件；交付前按仓库规则抬版本号两处一致；跑 `bash checks/verify.sh` 确认通过。

**完成判据**

- `requirements.md`「怎么算做完」的验收条件全部满足；`bash checks/verify.sh` 通过；版本号两处一致；六份通用稿、`evals/`、上游 `C:\Study\skill-up` 与已安装副本未改；完成记录写入本表。

**设计文档**

`stages/stage-design-3.md`：按 `superpowers:brainstorming` 写，判据来自 `shared-skills:detailed-design`；语言判据按需读 `shared-skills:language-idioms`（本需求是文档改动，不引用语言判据）；builder check 与用户批准后，用 `superpowers:writing-plans` 写 `stages/stage-plan-3.md` 再执行。

**结论来源**

地图四张决策票（04、01、02、03）与 `requirements.md`「改动项与改动边界」。

## 依赖关系

```text
阶段 1 ─→ 阶段 2 ─→ 阶段 3
```

- 阶段 1、2 不适用，结论文档冻结后进入阶段 3。
- 阶段 3 只依赖阶段 1、2 的结论文档冻结，无其它前置阶段。

## 范围外

- 六份通用稿：`文档模板.md` 前九节、`技术/场景测试.md`、`流程.md`、`覆盖率与完成准则.md`、`文档示例.md` 不动。
- 不改 `evals/` 下的评测配置与用例。
- 不改上游 `C:\Study\skill-up`。
- 不改插件缓存与 `~/.claude/skills/skill-upper/` 已安装副本。
- 不改 `plugin/skills/test-case-design/scripts/` 下的检查脚本与 `tests/test-case-design/` 下的测试。
- 不改其它技能。
