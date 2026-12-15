# 需求：评测技能路径可移植

Status: ready

2026-12-15 用户为阶段 6 选定范围 B：清理迁移留下的旧版本与残留，除仓库清理外还包括本机插件更新与旧版本缓存清理。范围内新增阶段 6 的两项（清理仓库残留并同步版本说明、更新本机插件并清理旧版本缓存）；范围外新增不删迁移记录、历史验收产物及其他插件缓存，不手改安装记录；正常结果与异常结果各新增一条；验收口径新增对应条目。受影响的条目是上述新增条目，其余条目不受影响。用户 2026-12-15 核对通过，状态恢复 `ready`。

2026-12-15 票 02「准备脚本迁入技能随插件分发」带来需求变更：范围内新增准备脚本迁入技能、删除旧文件、全量改引用、调用写法与版本号抬升五项；验收口径新增对应五项；范围外第 2 条改为只允许更新旧路径引用；输入边界第 2 条改为记录票 02 定下的脚本落点。受变更影响的条目是上述新增与改写的条目，其余条目不受影响。

2026-12-15 核对发现范围内引用清单误列 `Decision Basis.md`：该文件只有 `tests/prepare-local/` 目录名，不含旧脚本路径。已从清单删去该文件名；受影响的条目是范围内「引用全量改到新路径」。状态退回 `needs-info`，用户已于 2026-12-15 核对通过，状态恢复 `ready`。

## 范围内

- 在 `evals/coding-workflow-rules/eval.yaml` 里，四个第三方技能（`wayfinder`、`brainstorming`、`writing-plans`、`executing-plans`）的路径改用占位符（如 `@USERPROFILE@`），不写死用户名。
- 新增准备脚本：按当前用户的用户目录把占位符替换成实际路径，生成同目录的 `eval.local.yaml`。
- `eval.local.yaml` 加入 `evals/coding-workflow-rules/.gitignore`，不入库。
- `eval.yaml` 本身不改写，跑完无需恢复；每次跑测前执行一次准备脚本。
- 实施方案规格说明的跑法改为：先执行准备脚本，再用生成的 `eval.local.yaml` 跑测；报告落点与三遍样本的要求不变。
- 准备脚本做成所有评测目录通用：仓库内任意 `eval.yaml` 都能处理。
- 验收覆盖换机器：在一台新机器或新的检出位置，拿到仓库后按新跑法直接跑通，不需要手改配置。
- `plain-language/test-case-design/Implementation Specification.md` 里的跑测命令示例一并改为不写死用户名的写法。
- `plugin/skills/test-case-design/references/评测方案/skill-up/方案说明.md` 同步改为新做法：第三方技能从本机已安装插件缓存取，用用户目录占位符加准备脚本生成本地配置；不把「随材料带副本」当默认做法——副本不会随第三方技能的版本更新，同步麻烦且容易跑成旧测试。
- 准备脚本迁入 `plugin/skills/test-case-design/references/评测方案/skill-up/prepare-local.sh`（与 `方案说明.md` 同目录），随插件分发，装了插件的其他用户也能用（见票 02「准备脚本迁入技能随插件分发」）。
- 删除 `evals/prepare-local.sh`；脚本行为不变，只改位置与用法提示。
- 引用全量改到新路径：`evals/coding-workflow-rules/eval.yaml` 注释、`evals/coding-workflow-rules/test-case-design/` 的 `Implementation Specification.md`、`Test Case Specification.md`（TC-37 至 TC-57 的输入命令）、`Test Model Specification.md`、`.scratch/eval-skill-path-portable/stages/stage-design-3.md` 与 `stage-plan-3.md`；`方案说明.md` 写明脚本路径与调用命令，「使用方提供的准备脚本」改为指技能内脚本。`evals/coding-workflow-rules/eval.local.yaml` 是生成物、不入库，不手改，按新位置的脚本重新生成。
- 调用命令按技能根目录相对路径写 `bash references/评测方案/skill-up/prepare-local.sh <eval.yaml> [<eval.yaml> ...]`；脚本保持 `100644` 提交，统一用 `bash` 调用，不依赖可执行位。
- 改动 `plugin/` 后按仓库规则抬高插件版本号：`plugin/.claude-plugin/plugin.json` 与 `.claude-plugin/marketplace.json` 两处一致，抬最后一位。
- 清理迁移留下的旧版本与残留：删除旧路径残留的过期产物（旧字节码、已完成的临时副本），按新位置脚本重新生成并校验本地配置，将 `README.md` 的版本号同步到当前插件清单版本。
- 更新本机插件并清理旧版本缓存：包含迁入脚本的插件版本提交推送后，用 `claude plugin` 标准命令更新本机 marketplace 克隆与已安装插件，核对安装目录含迁入后的准备脚本；删除本机该插件缓存中不再被运行中进程占用的旧版本目录，仍被占用的保留并记录。

## 范围外

- 不改 skill-up 的程序或配置解析规则。
- 不改评测的用例、判据、夹具与测试设计文档的内容（本次只更新其中指向准备脚本旧路径的引用）。
- 不把第三方技能复制进仓库。
- 不改变夹具的规则拼合文本与同步方式。
- 不删 `.scratch/eval-skill-path-portable/` 迁移记录、历史 `runs/` 验收产物、其他任务的临时目录与其他插件的缓存。
- 不手改 `installed_plugins.json` 或插件安装目录，不绕过 `claude plugin` 命令。

## 触发条件

- 在本机跑评测之前。

## 输入边界

- 输入：`evals/coding-workflow-rules/eval.yaml` 与当前用户的用户目录。
- 占位符名与脚本落点见票 02「准备脚本迁入技能随插件分发」：脚本落点为 `plugin/skills/test-case-design/references/评测方案/skill-up/prepare-local.sh`。

## 正常结果

- 执行准备脚本后生成 `eval.local.yaml`，四条第三方技能路径指向当前用户下的插件缓存。
- `skill-up validate` 能加载生成的配置。
- 仓库工作树里的旧路径残留产物已清理；包含迁入脚本的当前插件版本已装到本机，安装目录含迁入后的准备脚本，旧版本缓存目录按占用情况清理完成。

## 异常结果

- 插件缓存里找不到对应技能时，准备脚本报错退出，不生成可用的本地配置。
- 插件更新命令失败、版本号或安装结果核对不符时停下报告，不手改安装记录；旧版本缓存仍被运行中进程占用时保留该版本并记录。

## 验收口径

- `eval.yaml` 四条路径不含具体用户名。
- 执行准备脚本后生成的 `eval.local.yaml` 四条路径指向当前用户下的插件缓存。
- `eval.local.yaml` 被 `.gitignore` 挡住，`git status` 里不出现；`eval.yaml` 保持占位符写法，跑测不改写它。
- 按新跑法在 `coding-workflow-rules` 评测上跑通。
- 在一台新机器或新的检出位置，按新跑法直接跑通，不需要手改配置。
- `plain-language/test-case-design/Implementation Specification.md` 的跑测命令示例不含具体用户名。
- 方案说明不再把「第三方技能随评测材料带副本」作为默认做法；核对句允许本机生成的本地配置含绝对路径，但要求它不入库。
- 新位置的脚本存在、可读且行为与原脚本一致（占位符替换、缺技能路径报错、非法参数、CRLF 保持等）；`evals/prepare-local.sh` 已删除，除迁移记录外全仓没有指向旧路径的引用。
- `方案说明.md` 写明脚本在技能内的路径与调用命令；受影响配置通过 `skill-up validate`；仓库全量 `checks/verify.sh` 通过；`plugin/.claude-plugin/plugin.json` 与 `.claude-plugin/marketplace.json` 的版本号一致。
- 仓库工作树（排除 `.git/`、迁移记录与历史 `runs/`）没有 `evals/prepare-local.sh` 路径引用，旧脚本文件不存在；`evals/coding-workflow-rules/eval.local.yaml` 由新位置脚本生成、通过 `skill-up validate` 且被忽略规则挡住。
- 两处插件版本号一致，`README.md` 的版本号与当前版本一致。
- 包含迁入脚本的插件版本提交推送后，本机 marketplace 克隆跟到最新提交且不再含 `evals/prepare-local.sh`；已安装插件显示该版本与最新提交号，安装目录的 `prepare-local.sh` 与仓库同名文件逐字节一致。
- 本机 shared-skills 插件缓存中不再被运行中进程占用的旧版本目录已删除；仍占用的旧版本保留并在完成记录中写明；其他插件缓存未改动。
