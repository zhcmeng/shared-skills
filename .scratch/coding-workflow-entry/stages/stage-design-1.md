# 入口命令架构设计

## 意图与为什么

用户输入一个 slash 命令，就要求模型按 `coding-workflow` 规则走完整流程。做这个入口，是因为过去跑完 wayfinder 后，模型会跳过需求环节、`plan.md` 与设计阶段，直接改文件。入口只要求模型按流程走，不代替用户输入 wayfinder。

## 目标

- 两处可调用：本仓库 `/coding-workflow`，插件安装后 `/shared-skills:coding-workflow`。
- 调用后模型从需求环节一路走到执行，不跳过环节。
- 入口只做入口与授权，流程真相留在 `coding-workflow` 规则。

## 非目标

- 不代替用户输入 `/mattpocock-skills:wayfinder`。
- 不改 `coding-workflow` 规则的环节顺序与产物要求。
- 不改 README 的维护节。

## 反目标

- 模型自行调用入口。用 `disable-model-invocation: true` 防止。
- 流程出现第二份。命令正文不抄流程，只指向规则。
- 使用者的用户目录被写入裸名命令。不扩展 SessionStart hook 同步命令。

## 约束

- Claude Code 命令文件是 `.claude/commands/<name>.md` 单文件；插件命令放插件根 `commands/`，调用名带插件前缀。
- wayfinder 的 `SKILL.md` 有 `disable-model-invocation: true`，模型不能自行调用。
- 插件安装把 `plugin/` 整个目录拷到使用者机器，没有排除机制。
- 本仓库改 `plugin/` 下的内容要抬版本号；新增功能抬中间位。

## 方案

- **A（选定）**：`.claude/commands/` 为源，`plugin/commands/` 由 `26-commands-sync.sh` 同步；`.gitkeep` 占住目录；`include.json` 与 `75` 覆盖命令目录。源与产物分明，检查时同步，不碰用户目录。
- **B**：两处各存一份，检查只比对。排除：用户要求只写一份，避免人工维持两份。
- **C**：插件命令为源，SessionStart hook 同步到 `~/.claude/commands/`。排除：插件命令没有裸名调用，扩 hook 会产生裸名入口，并可能覆盖用户自己的命令。

## 已定的做法

- 命令源放 `.claude/commands/coding-workflow.md`；frontmatter 与正文按票 01 的定稿。
- 插件产物放 `plugin/commands/coding-workflow.md`，由 `26` 生成，不手改。
- 触发规则两份删掉「模型不能自行调用，」半句，由 `25` 校验一致。
- 不扩展 SessionStart hook；不改 `plugin/rules/coding-workflow.md`。

## 留给实施者的

- `26` 的 Bash 写法：源目录不存在时 `fail`；产物目录不存在时建；内容不同就复制；源删的 `.md` 产物也删；只碰 `.md`，保留 `.gitkeep`；允许 0 个 `.md`。
- `75` 的 JSON 检查写法与清单条目的覆盖判断。
- 验证场景的构造与提交拆分；全局依赖与检查链见 `architecture-design.md`。
