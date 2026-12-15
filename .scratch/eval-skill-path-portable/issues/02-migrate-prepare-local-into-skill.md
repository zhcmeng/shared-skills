# 准备脚本迁入技能随插件分发

Type: grilling
Status: resolved

## Question

`evals/prepare-local.sh` 现在放在仓库的 `evals/` 下，属于仓库开发工具，只有拿到本仓库的人能用；装了 shared-skills 插件的其他用户拿不到它，而 `plugin/skills/test-case-design/references/评测方案/skill-up/方案说明.md` 里已经写了「跑测前由使用方提供的准备脚本生成同目录的 `.local.yaml`」，没交代脚本从哪里来、怎么拿到。

要把这个脚本迁移到相关技能里，让其他用户也能用到。需要定下这几处：

- 放哪门技能、技能里哪一处：放 `plugin/skills/test-case-design/references/评测方案/skill-up/` 与方案说明放在一起，还是放同技能的 `scripts/` 下；或者放 `skill-upper`（源仓库 `C:\Study\skill-up\skills\skill-upper\`，不在本插件里，涉及另一个仓库和安装渠道）。放 `test-case-design` 会碰到它的边界——该技能只出设计文档，落成与跑测归 `/skill-upper`。
- 原 `evals/prepare-local.sh` 去留：搬进技能后删掉原文件、改为指向技能内那一份，还是两处保留；两处保留要防两份漂移。
- 引用改哪些：`evals/coding-workflow-rules/eval.yaml` 的注释、`evals/coding-workflow-rules/test-case-design/Implementation Specification.md` 与 `evals/plain-language/test-case-design/Implementation Specification.md` 里的跑测命令、`plugin/skills/test-case-design/references/评测方案/skill-up/方案说明.md` 的措辞。若落进 `plugin/`，按仓库规则还要抬插件版本号。
- 其他用户拿到的路径怎么调用：技能装到使用者机器后的实际路径与命令示例怎么写，脚本的可执行权限怎么保证。
- 怎么验收：原脚本的行为与既有引用仍然可用、技能内路径存在、其他用户按文档能直接调用；是否补自动化检查。

相关前情见 [占位符与准备脚本](01-placeholder-and-script.md) 与 `stages/stage-design-3.md`（其中原定「`evals/prepare-local.sh` 属于仓库开发工具，不进 `plugin/`」）。

## Answer

- 落点：准备脚本移到 `plugin/skills/test-case-design/references/评测方案/skill-up/prepare-local.sh`，与 `方案说明.md` 同目录，随插件分发。
- 原文件：删除 `evals/prepare-local.sh`。脚本行为不变，只改位置与用法提示。
- 引用全量修改：`evals/coding-workflow-rules/eval.yaml` 注释；`evals/coding-workflow-rules/test-case-design/` 的 `Implementation Specification.md`、`Test Case Specification.md`（TC-37 至 TC-57 的输入命令）、`Test Model Specification.md`、`Decision Basis.md`；`.scratch/eval-skill-path-portable/stages/stage-design-3.md` 与 `stage-plan-3.md`；`方案说明.md` 写明脚本路径与调用命令，并把「使用方提供的准备脚本」改为指技能内脚本。`evals/coding-workflow-rules/eval.local.yaml` 是生成物、不入库，不手改，按新位置的脚本重新生成。本票的 Question 与 Answer 记的是迁移动作本身，不在此列。
- 调用写法：按技能根目录相对路径写 `bash references/评测方案/skill-up/prepare-local.sh <eval.yaml> [<eval.yaml> ...]`；脚本保持 `100644` 提交，统一用 `bash` 调用，不依赖可执行位。
- 验收：不新增自动检查。`bash -n` 新脚本；在 `.tmp/` 临时目录验证原行为（占位符替换、缺技能路径报错、非法参数、CRLF 保持）；全仓 grep 确认旧路径引用都已改掉；`skill-up validate` 校验受影响配置；跑全量 `checks/verify.sh`；按仓库规则把 `plugin/.claude-plugin/plugin.json` 与 `.claude-plugin/marketplace.json` 版本号一起抬高（抬最后一位）。
