# eval-skill-path-portable 实施计划

## 目标

评测配置里第三方技能的路径与本机用户名、检出位置解耦：`eval.yaml` 写 `@USERPROFILE@` 占位符，准备脚本生成同目录的 `eval.local.yaml` 供跑测，本地配置不入库。并把准备脚本迁入 `plugin/skills/test-case-design/references/评测方案/skill-up/prepare-local.sh` 随插件分发，装了 shared-skills 插件的其他用户也能用；删除原 `evals/prepare-local.sh`，引用全量改到新路径。

## 前提

- 决策依据：[票 01 占位符与准备脚本](issues/01-placeholder-and-script.md)、[票 02 准备脚本迁入技能随插件分发](issues/02-migrate-prepare-local-into-skill.md)。
- 需求与验收口径以 [requirements.md](requirements.md) 为准（`ready`，票 02 变更与引用清单纠正已核对通过）；[nonfunctional-requirements.md](nonfunctional-requirements.md) 不适用且保持 `ready`。
- 相关现状：
  - `evals/coding-workflow-rules/eval.yaml` 的第三方技能路径用 `@USERPROFILE@`；`evals/coding-workflow-rules/.gitignore` 忽略 `*.local.yaml`。
  - `evals/coding-workflow-rules/test-case-design/` 已有阶段 4 的测试设计文档（模型 TM-5～7、覆盖项 TCOV-42～62、用例 TC-37～57、规程 TP-5～6、数据 DATA-22～32、环境 ENV-8～11、决策 DEC-35～50）；脚本批未落成。
  - 仓库规则：改动 `plugin/` 须把 `plugin/.claude-plugin/plugin.json` 与 `.claude-plugin/marketplace.json` 的版本号一起抬高，两处一致。
- 票 02 已定的约束：调用命令按技能根目录相对路径写 `bash references/评测方案/skill-up/prepare-local.sh <eval.yaml> [<eval.yaml> ...]`；脚本保持 `100644` 提交，统一用 `bash` 调用；不新增自动检查。

## 阶段

### 阶段 1：架构设计（全局）（已完成）

> 结论来源：[票 01](issues/01-placeholder-and-script.md)。
>
> 完成记录：提交 `4f5d3f6`；结论文档 [architecture-design.md](architecture-design.md) 正文写「本层不适用」与依据，`Status: frozen`。

**类型**：架构设计

**目的**

判断本需求是否改变 shared-skills 插件的系统边界、模块划分、依赖方向、变化范围与技术部署约束。

**改哪些文件**

- 新增 `.scratch/eval-skill-path-portable/architecture-design.md`（结论文档）

**关键实现点**

1. 按架构层职责判断为不适用，正文只写「本层不适用」与依据，不套技能模板栏目。
2. 用户确认后 `Status: frozen`，不要求 builder check。

**完成判据**

- 结论文档经用户确认，`Status: frozen`。

### 阶段 2：高层设计（全局）（已完成）

> 结论来源：[票 01](issues/01-placeholder-and-script.md)。
>
> 完成记录：提交 `4f5d3f6`；结论文档 [high-level-design.md](high-level-design.md) 正文写「本层不适用」与依据，`Status: frozen`。

**类型**：高层设计

**目的**

判断本需求是否存在跨组件、跨模块的完整场景数据流、通信协议、持久化与事务边界。

**改哪些文件**

- 新增 `.scratch/eval-skill-path-portable/high-level-design.md`（结论文档）

**关键实现点**

1. 按高层层职责判断为不适用（单机本地流程），正文只写「本层不适用」与依据。
2. 用户确认后 `Status: frozen`，不要求 builder check。

**完成判据**

- 结论文档经用户确认，`Status: frozen`。

### 阶段 3：详细设计（脚本与配置写法）（已完成）

> 结论来源：[票 01](issues/01-placeholder-and-script.md)。
>
> 完成记录：提交 `4f5d3f6`；设计 [stage-design-3.md](stages/stage-design-3.md)、实施计划 [stage-plan-3.md](stages/stage-plan-3.md)；交付 `evals/prepare-local.sh`、`@USERPROFILE@` 写法的 `eval.yaml`、`.gitignore`、两份实施方案的跑法改动、`方案说明.md` 改动，插件版本号抬到 `1.44.1`。

**类型**：开发

**目的**

定通用准备脚本的落点、输入输出与行为（占位符替换、用户目录来源、找不到技能路径时的处理）；定占位符名、生成文件命名与 `.gitignore`；定 `eval.yaml` 与实施方案文档的跑法改法；定验证方式。

**改哪些文件**

- 新增 `evals/prepare-local.sh`
- 改 `evals/coding-workflow-rules/eval.yaml`，新增 `evals/coding-workflow-rules/.gitignore`
- 改 `evals/coding-workflow-rules/test-case-design/Implementation Specification.md`、`evals/plain-language/test-case-design/Implementation Specification.md`
- 改 `plugin/skills/test-case-design/references/评测方案/skill-up/方案说明.md`
- 改 `plugin/.claude-plugin/plugin.json`、`.claude-plugin/marketplace.json`
- 新增 `stages/stage-design-3.md`、`stages/stage-plan-3.md`

**关键实现点**

1. 准备脚本用 bash 写：按 `USERPROFILE`（回退 `HOME`）替换 `@USERPROFILE@`，生成同目录 `<配置名>.local.yaml`；校验技能路径与目标路径，失败不写目标。
2. `eval.yaml` 的第三方技能路径用 `@USERPROFILE@` 占位；本地配置被 `.gitignore` 忽略，不入库。
3. 实施方案跑法改为两步：先执行准备脚本，再用生成的 `eval.local.yaml` 跑测。
4. 方案说明改为占位符加本机插件缓存的做法。

**完成判据**

- 阶段 3 自检通过：脚本生成、`skill-up validate`、路径存在性与 `.gitignore` 生效；实际跑测与换位置验收由阶段 4 覆盖。

### 阶段 4：测评（独立）（已完成）

> 完成记录：设计文档 `evals/coding-workflow-rules/test-case-design/` 七份（经用户确认）；控制器批 40 条用例落成于 `evals/coding-workflow-rules/eval.yaml` 与 `cases/`，`runs/2026-12-15-1151/iteration-1` 至 `iteration-3` 三轮均 40/40 PASS；脚本批 21 条用例落成于 `tests/prepare-local/test_tp5_prepare_script.py`（TP-5，TC-37 至 TC-54，18 例）与 `tests/prepare-local/test_tp6_end_to_end.py`（TP-6，TC-55 至 TC-57，3 例），共用夹具模块为 `tests/prepare-local/prepare_local_support.py`；两个测试脚本 21 例全部通过。提交号由用户提交后补记。

**类型**：测评

**目的**

为路径可移植改造设计并执行一组测试用例，覆盖准备脚本的生成、占位符替换、路径校验与失败行为，以及按新跑法在 `coding-workflow-rules` 评测上跑通、在新检出位置跑通（对应 `requirements.md` 验收口径第 4、5 条）。

**改哪些文件**

- 改 `evals/coding-workflow-rules/test-case-design/` 的六份设计文档（提交 `4f5d3f6` 已补测试设计：模型 TM-5～7、覆盖项 TCOV-42～62、用例 TC-37～57、规程 TP-5～6、数据 DATA-22～32、环境 ENV-8～11、决策 DEC-35～50）
- 落成 `tests/prepare-local/test_tp5_prepare_script.py`、`tests/prepare-local/test_tp6_end_to_end.py`（脚本批 21 条用例）与控制器批评测用例

**关键实现点**

1. 按 `shared-skills:test-case-design` 设计；控制器批与脚本批分开。
2. 设计文档经用户确认后落成配置并执行；脚本批按规程落 `tests/prepare-local/`。
3. 指向准备脚本的路径引用以阶段 5.1 改后的新路径为准。

**完成判据**

- 设计文档经用户确认；落成并执行，`requirements.md` 验收口径第 4、5 条通过。

### 阶段 5.1：准备脚本迁入技能（已完成）

> 结论来源：[票 02 准备脚本迁入技能随插件分发](issues/02-migrate-prepare-local-into-skill.md)。
>
> 完成记录：设计 [stage-design-5.1.md](stages/stage-design-5.1.md)、实施计划 [stage-plan-5.1.md](stages/stage-plan-5.1.md)；交付 `plugin/skills/test-case-design/references/评测方案/skill-up/prepare-local.sh`、删除 `evals/prepare-local.sh`、改技能内与仓库内引用、`test_example.py` 随动；该阶段改了 `plugin/` 但未实际抬版本号，迁移脚本随后续提交 `2f6e966` 将插件版本抬到 `1.45.8`；`checks/verify.sh` 通过。提交号由用户提交后补记。

**类型**：开发

**目的**

把准备脚本从 `evals/prepare-local.sh` 迁到 `plugin/skills/test-case-design/references/评测方案/skill-up/prepare-local.sh` 随插件分发；删除旧文件并把所有引用改到新路径，调用命令按技能根目录相对路径写。

**改哪些文件**

- 新增 `plugin/skills/test-case-design/references/评测方案/skill-up/prepare-local.sh`（行为沿用原脚本，只改位置与 `usage` 文案）
- 删除 `evals/prepare-local.sh`
- 改 `plugin/skills/test-case-design/references/评测方案/skill-up/方案说明.md`
- 改 `evals/coding-workflow-rules/eval.yaml` 注释
- 改 `evals/coding-workflow-rules/test-case-design/` 的 `Implementation Specification.md`、`Test Case Specification.md`（TC-37 至 TC-57 的输入命令）、`Test Model Specification.md`
- 改 `.scratch/eval-skill-path-portable/stages/stage-design-3.md`、`stage-plan-3.md`
- 改 `plugin/.claude-plugin/plugin.json`、`.claude-plugin/marketplace.json`（版本号抬最后一位，两处一致）
- 新增 `stages/stage-design-5.1.md`、`stages/stage-plan-5.1.md`
- `evals/coding-workflow-rules/eval.local.yaml` 是生成物、不入库，不手改，用新位置脚本重新生成

**关键实现点**

1. 脚本行为不变，只移动位置与改用法提示；调用写法统一为 `bash references/评测方案/skill-up/prepare-local.sh <eval.yaml> [<eval.yaml> ...]`，脚本保持 `100644` 提交。
2. 全量改引用；`方案说明.md` 写明脚本在技能内的路径与调用命令，把「使用方提供的准备脚本」改为指技能内脚本。
3. 不新增自动检查。验收：`bash -n` 新脚本；`.tmp/` 临时目录验证原行为（占位符替换、缺技能路径报错、非法参数、CRLF 保持）；全仓 grep 旧路径引用已改全；`skill-up validate` 校验受影响配置；跑全量 `checks/verify.sh`；版本号一致。

**完成判据**

- 阶段 5.1 的设计文档经用户批准并执行完成；`requirements.md` 新增的范围内条目与验收口径全部满足；完成记录写入本表。

### 阶段 5.2：测评补充（已完成）

> 完成记录：设计文档 `evals/test-case-design/test-case-design/` 六份（经用户确认）；落成 `tests/prepare-local/test_prepare_local.py`（TP-5、TP-6、TP-7，TC-15、TC-17 至 TC-23、TC-25 至 TC-45 共 29 例）；`python -X utf8 tests/prepare-local/test_prepare_local.py` 通过。2026-12-15 按用户决定去掉旧版本与残留测试：移除 TC-16、TC-24 及其覆盖项，用例由 31 例变为 29 例，相应更新设计文档与测试代码，旧版本与残留处理转阶段 6。提交号由用户提交后补记。

**类型**：测评

**目的**

为准备脚本迁入技能补充测评，覆盖：新位置脚本按技能根目录相对路径调用、行为与原位置一致（占位符替换、校验与失败行为）、`方案说明.md` 按新写法可照着用。

**改哪些文件**

- 新增测评设计文档与落成配置（产出目录在阶段 5.2 设计时定）

**关键实现点**

1. 按 `shared-skills:test-case-design` 设计；不跑设计技能。设计文档经用户确认后落成配置并执行。
2. 覆盖 `requirements.md` 新增验收口径中可由测评验证的条目。

**完成判据**

- 测评设计文档经用户确认，落成并执行通过。

### 阶段 6：旧版本与残留处理（已完成）

> 完成记录：删除过期产物 `tests/prepare-local/__pycache__/`、`.tmp/stage-9.2/`、`.tmp/stage4-verify/`；两处插件清单保持 `1.45.8`（提交 `2f6e966` 已包含迁入脚本并抬版本），`README.md` 同步为 `1.45.8`；用新位置脚本重新生成并校验 `evals/coding-workflow-rules/eval.local.yaml`（`skill-up validate` 通过）；全仓与 marketplace 克隆旧路径命中只剩 `.scratch/eval-skill-path-portable/` 下迁移记录，`evals/prepare-local.sh` 不存在；`bash checks/verify.sh` 通过；此前改动提交 `bfd10a4` 已推送。本机 marketplace 克隆更新到 `bfd10a4`，`claude plugin update shared-skills@shared-skills` 将已安装插件从 `1.45.7` 更新到 `1.45.8`，安装目录中 `prepare-local.sh` 与仓库文件 sha256 一致；旧版本缓存删除 18 个未占用目录，保留运行中进程占用的 `1.44.2`、`1.45.4`、`1.45.7` 与当前 `1.45.8`。本条完成记录提交号由用户提交后补记。

**类型**：其它

**目的**

处理迁移留下的旧版本与残留，不由测评用例覆盖。用户 2026-12-15 选定范围 B：按 `requirements.md` 验收口径清理仓库内除迁移记录、历史 `runs/` 之外的旧准备脚本路径残留产物，用新脚本重新生成本地配置，把 `README.md` 的版本号同步到当前插件清单版本（`1.45.8`，该版本已包含迁入脚本）；包含迁入脚本的版本提交推送后，更新本机 marketplace 克隆与已安装插件，清理本机 shared-skills 插件缓存中不再被运行中进程占用的旧版本目录，仍被占用的保留并记录。替代原来由阶段 5.2 用例 TC-16、TC-24 覆盖的核对工作。

**改哪些文件**

- 删除过期产物：`tests/prepare-local/__pycache__/`、`.tmp/stage-9.2/`、`.tmp/stage4-verify/`
- 改 `README.md`（版本号同步）、`.scratch/eval-skill-path-portable/plan.md`（订正阶段 5.1 版本记录并登记阶段 6 完成）
- 重新生成不入库的 `evals/coding-workflow-rules/eval.local.yaml`
- 本机：用 `claude plugin marketplace update shared-skills`、`claude plugin update shared-skills@shared-skills` 更新 `~/.claude/plugins/marketplaces/shared-skills` 与已安装插件；删除 `~/.claude/plugins/cache/shared-skills/shared-skills/` 中未被运行中进程占用的旧版本目录

**关键实现点**

1. 本阶段为「其它」类型的一次性维护，按 `plan.md` 直接执行，不产出阶段设计文档与实施计划。
2. 仓库段：清理旧路径残留产物；保留 `.scratch/eval-skill-path-portable/` 迁移记录、历史 `runs/`、其他任务临时目录与其他插件缓存；用新位置脚本重新生成并校验 `eval.local.yaml`；核对两处版本号一致并同步 `README.md`。
3. 本机安装段：以包含迁入脚本的当前版本已提交并推送到 `origin/main` 为前提；只用 `claude plugin` 标准命令更新 marketplace 克隆与已安装插件，核对新版本、提交号与安装目录里的 `prepare-local.sh`；清旧缓存时按版本目录的 `.in_use/` 标记判断运行中 PID，在用的保留并记录，不手改 `installed_plugins.json` 或安装目录。
4. 不把旧版本或残留检查写回测评用例；清理与安装结果由本阶段的核对步骤确认。

**完成判据**

- 本阶段直接执行完成：仓库工作树（排除 `.git/`、迁移记录与历史 `runs/`）没有旧脚本路径引用，`evals/prepare-local.sh` 不存在，`evals/coding-workflow-rules/eval.local.yaml` 由新脚本生成并通过 `skill-up validate`；两处插件版本号一致，`README.md` 版本同步；本机 marketplace 克隆跟到最新提交且不再含旧脚本，已安装插件为该版本、安装目录的 `prepare-local.sh` 与仓库文件逐字节一致；不再被占用的旧版本缓存目录已删除，仍在用的保留并记录；`bash checks/verify.sh` 通过；完成记录写入本表。

## 依赖关系

```text
阶段 1 ─→ 阶段 2 ─→ 阶段 3 ─→ 阶段 4
                          └─→ 阶段 5.1 ─→ 阶段 5.2
                                             │
                                             ▼
                                          阶段 6
```

- 阶段 1、2 不适用，结论文档冻结后进入阶段 3；阶段 3 承接两层的结论。
- 阶段 4 依赖阶段 3 的脚本与配置现状。
- 阶段 5.1 依赖阶段 3：迁入的是阶段 3 建出的脚本；阶段 5.1 同时更新阶段 4 设计文档中指向旧路径的引用。
- 阶段 5.2 依赖阶段 5.1：测的是迁移后的脚本位置、调用写法与说明文档；按用户决定不含旧版本或残留的测试。
- 阶段 6 依赖阶段 5.1、5.2：处理准备脚本迁移留下的旧版本与残留；仓库段之后、更新本机插件与清理旧缓存之前，需要先把包含迁入脚本的当前版本提交并推送。
- 阶段 4 与阶段 5.1 在 `evals/coding-workflow-rules/test-case-design/` 的引用路径上有交叉；阶段 5.1 先改路径，阶段 4 后续落成与执行以新路径为准。

## 范围外

- 不改 skill-up 的程序或配置解析规则。
- 不把第三方技能复制进仓库；不改变夹具的规则拼合文本与同步方式。
- 除旧路径引用的更新外，不改评测的用例、判据、夹具与测试设计文档的内容。
- 不改变准备脚本的行为；不新增自动检查。
- 不改 `skill-upper`（源码在另一仓库，不在本插件里）。
