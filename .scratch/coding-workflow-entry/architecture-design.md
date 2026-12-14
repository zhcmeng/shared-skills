# 架构设计

Status: frozen

## 系统边界

| 交互方 | 方向 | 交互内容 |
|:---|:---|:---|
| 用户 | 双向 | 进：输入 `/coding-workflow` 或 `/shared-skills:coding-workflow`，可选带需求描述；出：接收模型的提问与批准请求 |
| Claude Code 运行时 | 双向 | 进：读取项目命令、插件命令与规则文件；出：把命令正文交给模型执行 |
| Claude Code 配置目录 `~/.claude/rules/` | 出 | 接收 SessionStart hook 同步的规则文本 |
| 插件安装 | 出 | 把整个 `plugin/` 目录（含 commands、rules、skills、hooks、statusline）拷到使用者机器 |

```mermaid
flowchart LR
  U[用户] -->|输入命令| R[Claude Code 运行时]
  R -->|读取| C[.claude/commands/]
  R -->|读取| P[plugin/commands/]
  R -->|读取| RULES[规则文件]
  P -->|随插件分发| I[插件安装]
  H[SessionStart hook] -->|同步 rules| CFG[~/.claude/rules/]
```

## 外部强加的约束

| 约束 | 来源 |
|:---|:---|
| 自定义命令是 `.claude/commands/<name>.md` 单文件；插件命令放插件根 `commands/` | Claude Code 文档 |
| 插件命令的调用名带插件前缀：`/shared-skills:coding-workflow` | Claude Code 文档 |
| `disable-model-invocation: true` 禁止模型自行调用，只允许用户输入命令 | Claude Code 文档 |
| wayfinder 的 `SKILL.md` 有 `disable-model-invocation: true`，模型不能自行调用 | mattpocock 技能配置 |
| 插件安装把 `plugin/` 整个目录拷走，没有排除机制 | Claude Code 插件安装方式 |

## 模块清单与职责

| 模块 | 职责 | 对外暴露 |
|:---|:---|:---|
| `.claude/commands/coding-workflow.md` | 承载入口命令的源文本 | 命令 `/coding-workflow` |
| `plugin/commands/coding-workflow.md` | 承载随插件分发的入口命令 | 命令 `/shared-skills:coding-workflow` |
| `plugin/commands/.gitkeep` | 占住插件命令目录，目录清空后仍留在版本库 | 无 |
| `.claude/rules/coding-workflow-trigger.md` | 承载项目级触发规则副本 | 无 |
| `plugin/rules/coding-workflow-trigger.md` | 承载随插件分发的触发规则 | 无 |
| `.claude/rules/coding-workflow.md` | 承载项目级流程规则副本 | 无 |
| `plugin/rules/coding-workflow.md` | 承载随插件分发的流程规则 | 无 |
| `plugin/rules/mattpocock-skills.md`、`superpowers.md` 及项目级副本 | 承载其余常驻规则，本次不改 | 无 |
| `plugin/hooks/session-start` | 把 `plugin/rules/` 同步到配置目录 | 无 |
| `checks/verify.d/25-rules-sync.sh` | 校验规则同步链的每一环 | 无 |
| `checks/verify.d/26-commands-sync.sh` | 把命令源同步到插件命令目录 | 无 |
| `checks/verify.d/75-include-manifest.sh` | 校验离线包清单与盘上内容一致 | 无 |
| `.claude/skills/package-offline-kit/` | 按清单打离线包 | 无 |
| `.claude/skills/package-offline-kit/include.json` | 列出离线包要带的路径 | 清单路径 |
| `.gitignore` | 放行 `.claude/commands/`，让命令源入库 | 无 |
| `plugin/.claude-plugin/plugin.json` | 承载插件版本号 | 无 |
| `.claude-plugin/marketplace.json` | 承载市场入口版本号 | 无 |

模块按变更原因划分：命令文本在 `.claude/commands/` 改，规则文本在 `plugin/rules/` 与 `.claude/rules/` 改，检查逻辑在 `checks/verify.d/` 改，分发范围在 `include.json` 改，版本号在两个发布文件改。

## 依赖方向

计数按文件级；按目录读的依赖在说明里注明。改动频率按「一年内预计手改次数」分高、中、低；生成产物的频率跟源一致，不另算。

| 模块 | 依赖 | 被几个模块依赖 | 改动频率 |
|:---|:---|:---|:---|
| `.claude/commands/coding-workflow.md` | 引用 `coding-workflow` 规则名；依赖 `.gitignore` 放行 | 1（26，按目录约定） | 低 |
| `plugin/commands/coding-workflow.md` | 无（由 26 生成） | 2（26 写、75 校验） | 低 |
| `plugin/commands/.gitkeep` | 无 | 1（26 保留） | 低 |
| `.claude/rules/coding-workflow-trigger.md` | 无 | 1（25） | 低 |
| `plugin/rules/coding-workflow-trigger.md` | 无 | 2（hook 同步、25 校验） | 低 |
| `.claude/rules/coding-workflow.md` | 无 | 2（命令源引用规则名、25 校验） | 低 |
| `plugin/rules/coding-workflow.md` | 无 | 2（hook 同步、25 校验） | 低 |
| `plugin/rules/mattpocock-skills.md`、`superpowers.md` 及项目级副本 | 无 | 2（hook 同步、25 校验） | 低 |
| `plugin/hooks/session-start` | 读 `plugin/rules/` | 1（25 执行） | 低 |
| `25-rules-sync.sh` | 读 `plugin/rules/`、`.claude/rules/`，执行 hook | 0 | 低 |
| `26-commands-sync.sh` | 读 `.claude/commands/` 目录约定，写 `plugin/commands/` | 0 | 低 |
| `75-include-manifest.sh` | 读 `include.json`、`plugin/rules/`、`plugin/skills/`、`plugin/commands/` | 0 | 低 |
| `package-offline-kit` | 读 `include.json` | 0 | 低 |
| `include.json` | 列出 `plugin/` 下的路径 | 2（75、package-offline-kit） | 低 |
| `.gitignore` | 无 | 1（命令源） | 低 |
| `plugin/.claude-plugin/plugin.json` | 无 | 0 | 低 |
| `.claude-plugin/marketplace.json` | 无 | 0 | 低 |

稳定模块（低改动、被 2 个及以上模块依赖）与变化点：

| 稳定模块 | 变化点 |
|:---|:---|
| `plugin/commands/coding-workflow.md` | 无。内容由 26 从源生成，依赖方只依赖目录与文件名，不读内容 |
| `plugin/rules/coding-workflow-trigger.md` | 本次改文本；依赖方（hook、25）只依赖文件名与路径，不读内容，没有需要抽象的接口 |
| `plugin/rules/coding-workflow.md` | 无。本次不改；依赖方只依赖路径 |
| `plugin/rules/mattpocock-skills.md`、`superpowers.md` 及项目副本 | 无。本次不改；依赖方只依赖路径 |
| `.claude/rules/coding-workflow.md` | 无。本次不改；依赖方只依赖路径 |
| `include.json` | 本次加一条 `plugin/commands`；依赖方按文件整体读取，不依赖单条目的结构，没有需要抽象的接口 |

```mermaid
flowchart LR
  CMD[.claude/commands/coding-workflow.md] -->|引用规则名| CMR[.claude/rules/coding-workflow.md]
  CMD -->|依赖放行| GI[.gitignore]
  SYNC[26-commands-sync.sh] -->|读目录约定| CMDDIR[.claude/commands/]
  SYNC -->|写| PLUG[plugin/commands/coding-workflow.md]
  MAN[75-include-manifest.sh] -->|校验| PLUG
  MAN -->|校验| INC[include.json]
  MAN -->|校验| PR[plugin/rules/ 与 plugin/skills/]
  PKG[package-offline-kit] -->|读清单| INC
  PKG -->|打包| PLUG
  R25[25-rules-sync.sh] -->|校验| PR2[plugin/rules/ 与 .claude/rules/]
  R25 -->|执行| HOOK[session-start]
  HOOK -->|同步| PR
  INC -->|列出| PLUG
```

没有环。26 依赖的是 `.claude/commands/` 的目录约定，不是命令文本；命令正文改动不需要改 26，所以没有从低改动模块指向高改动模块的边。

## 变化场景

| 变化 | 要改的模块 | 个数 | 说明 |
|:---|:---|:---|:---|
| 改命令正文或 frontmatter | `.claude/commands/coding-workflow.md` | 1 | — |
| 改触发规则措辞 | `plugin/rules/coding-workflow-trigger.md`、`.claude/rules/coding-workflow-trigger.md` | 2 | — |
| 改检查逻辑 | `26-commands-sync.sh`、`75-include-manifest.sh` | 2 | — |
| 改离线包范围 | `include.json`、`75-include-manifest.sh` | 2 | — |
| 新增命令 | `.claude/commands/<name>.md`、`plugin/.claude-plugin/plugin.json`、`.claude-plugin/marketplace.json` | 3 | 新增功能要抬版本号，两个版本号是分发入口，必须一致，不能收敛；`.gitignore` 放行的是整个目录，新增文件自动入库 |
| 清空命令目录 | `26-commands-sync.sh`、`plugin/commands/.gitkeep` | 2 | — |

个数超过 2 的只有「新增命令」：两个版本号文件由仓库分发约定要求同时改，无法合并成一个模块，也不能只改一处。

## 跨模块抽象

无。命令与检查脚本之间没有供别的模块使用的接口、回调或消息类型。

## 技术选型与部署形态

| 选型 | 解决什么问题 | 代价 | 替代方案 |
|:---|:---|:---|:---|
| Markdown 命令文件 | 用户可输入 `/coding-workflow` 触发，Claude Code 原生加载 | 单文件，不能带脚本；插件命令带前缀 | skill 目录：可带文件、可裸名，但用户要求命令形态 |
| Bash 检查模块 `26` | 命令源与插件产物保持一致 | 只在开发仓库的 `verify.sh` 里跑，不随插件分发；检查时代改 `plugin/commands/` | 手工复制加只校验：容易漂移；session-start 同步：会给使用者裸名入口，且要改 hook |
| `plugin/commands/.gitkeep` | 命令目录清空后仍保留在版本库 | 离线包会带上这个占位文件 | 禁止清空命令目录：限制以后删命令 |
| 复用 `75` 检查 | 离线包清单覆盖命令目录 | 无新增机制 | 新写一个清单检查模块：与 75 重复 |

部署形态：插件安装把 `plugin/` 整个目录拷到使用者机器；命令由 Claude Code 按 `commands/` 目录加载；规则由 SessionStart hook 同步到 `~/.claude/rules/`。命令不进入用户目录。`.claude/commands/` 要加进 `.gitignore` 的放行列表，命令源才会随仓库提交。

`26` 必须允许命令目录里有 0 个 `.md`：`plugin/commands/.gitkeep` 占住目录，26 只同步与删除 `.md`，不因源目录为空而报错。

## 非功能约束的架构应对

`nonfunctional-requirements.md` 没有适用条目，本层无对应手段。

## 架构原则与跨阶段约束

| 原则或约束 | 原因 | 来源 |
|:---|:---|:---|
| 命令只做入口与授权，流程真相在 `coding-workflow` 规则 | 避免命令与规则各存一份流程、改一处漏一处 | 票 01 的正文定稿 |
| `.claude/commands/` 是命令的唯一源，`plugin/commands/` 由 `26` 生成 | 用户决定源与产物分开；产物手改没有意义 | 本次需求 |
| trigger 规则两份逐字一致，由 `25` 校验 | 本仓库读到的与插件发出去的是同一份 | 依赖方向与 25 的校验行为 |
| 不扩展 SessionStart hook 同步命令 | 插件命令没有裸名调用，扩 hook 会产生裸名入口，并可能覆盖用户自己的命令 | 外部要求：Claude Code 插件命令的调用规则 |
| 命令保留 `disable-model-invocation: true` | 入口只能由用户调用，模型不能自行触发 | 外部要求：Claude Code 的字段语义 |
| 后续阶段不得推翻本表；要改先回架构阶段改这份文档并重新检查 | 架构结论是后续阶段的输入 | 判据 14 |

后续阶段不得推翻上面六条；需要改时回到本文档，按判据重新检查并让用户重新批准。
