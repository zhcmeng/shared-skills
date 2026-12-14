# 架构设计

Status: frozen

## 变更说明（2026-12-14）

本层改判为适用，退回 `draft` 重走技术检查与用户批准。依据：阶段 9.1 按票 16 把 coding-workflow 两条常驻规则改成一门仅用户调用的技能，改变了 `plugin/` 下 rules、commands、skills 的职责划分与加载机制，落在架构层的「模块划分、变化范围」里。

同日第二次变更：effort 模板从 `templates/` 改放 `references/`，与其它技能的模板同一位置；模板只放 `plan.md` 一份骨架，其余产物的格式由对应技能给出，不重复建。本文第二次退回 `draft`，重走技术检查与用户批准。

## 系统边界

本系统是 shared-skills 插件（仓库 `plugin/` 目录，随插件装到使用者机器上）。

| 交互方 | 方向 | 交互内容 |
|:---|:---|:---|
| 使用者 | 双向 | 输入 `/coding-workflow` 等技能名；读到技能正文、模板与常驻规则 |
| Claude Code 宿主 | 双向 | 自动注册 `plugin/skills/` 下的技能；执行 `plugin/hooks/hooks.json` 注册的钩子；加载配置目录 `rules/` 下的常驻规则；`session-start` 把 `skills/plain-language/rules.md` 注入上下文 |
| 配置目录（`~/.claude` 或 `CLAUDE_CONFIG_DIR`） | 出 | `session-start` 把 `plugin/rules/*.md` 同步进 `<配置目录>/rules/` |
| 仓库开发侧（`checks/`、`evals/`、离线包白名单、README、项目级副本 `.claude/rules/`） | 出 | 校验脚本、评测配置、打包白名单与文档读取 `plugin/` 与 `.claude/` 下的文件 |

```mermaid
flowchart LR
  user["使用者"]
  host["Claude Code 宿主"]
  cfg["配置目录"]
  dev["仓库开发侧"]
  sys["shared-skills 插件"]
  user -->|"输入 /coding-workflow"| host
  host -->|"调用技能"| sys
  sys -->|"技能正文、模板、常驻规则"| user
  host <-->|"注册技能、执行钩子、加载 rules"| sys
  sys -->|"同步常驻规则"| cfg
  host -->|"加载"| cfg
  dev -->|"读取文件"| sys
```

## 外部强加的约束

| 约束 | 来源 |
|:---|:---|
| 插件安装目录带版本号，升级后旧目录消失；配置目录是固定路径，常驻规则只能靠会话启动时复制过去 | 插件安装机制 |
| `<配置目录>/rules/` 下的 `*.md` 会被 Claude Code 当用户级常驻规则自动加载 | Claude Code 行为 |
| `<配置目录>/CLAUDE.md` 是使用者自己的记忆文件，插件不往里写 | `plugin/hooks/session-start` 的注释 |
| 技能的 `disable-model-invocation: true` 使它只能由使用者输入名字触发，模型与其它技能都够不到 | Claude Code 技能机制 |
| `plugin/` 下的东西都会随插件发给每个使用者 | 仓库 `CLAUDE.md` 的维护约定 |
| git 不跟踪空目录；干净检出上不存在的目录不会凭空出现 | git 行为 |

## 模块清单与职责

```text
shared-skills 插件
├── skills
├── rules
├── hooks
├── statusline
└── .claude-plugin
```

| 模块 | 职责 | 对外暴露面 |
|:---|:---|:---|
| skills | 提供按需调用的技能 | 各 `SKILL.md` 的 `name`：`coding-workflow`、`commit`、`requirements-doc` 等 |
| rules | 提供常驻加载的规则 | 各规则文件名，如 `file-edits.md`、`mattpocock-skills.md` |
| hooks | 在会话启动与工具调用前执行处理 | `hooks.json` 注册的 `session-start`、`skill-up-check` |
| statusline | 提供状态栏脚本（已停用，文件保留） | 无 |
| .claude-plugin | 声明插件元数据 | `plugin.json` |

阶段 9.1 删除命令这一路：`plugin/commands/`、`.claude/commands/` 两个目录与 `checks/verify.d/26-commands-sync.sh` 一并删除，`/coding-workflow` 由 `skills/coding-workflow` 提供。删除后插件不再有命令模块，`checks/verify.d/75-include-manifest.sh` 里对 `plugin/commands/` 的 `watch` 声明、脚本内的 commands 分支与注释一并删掉。

按变更原因划分：按插件机制位置划分——文件放哪个目录由分发与加载机制决定（skills 按需调用、rules 常驻加载、hooks 事件触发）。`skills/plain-language/rules.md` 按文件所在模块归 skills，它的常驻注入由 hooks 读技能文件实现。一次改动落在哪些模块：新增一门技能落在 skills、`.claude-plugin` 的版本号与登记清单（离线包白名单、README 的技能名清单）；两份插件描述的文字不是全量技能清单，不随新增技能改。登记清单不是运行时模块，是随插件分发的元数据、打包输入与文档，各自独立存在，所以一次改动会同时落在多处。

## 依赖方向

| 模块 | 依赖谁 | 被几个模块依赖 | 改动频率 |
|:---|:---|:---|:---|
| skills | 无 | 1（hooks） | 中 |
| rules | 无 | 1（hooks） | 低 |
| hooks | rules、skills | 0 | 低 |
| statusline | 无 | 0 | 低 |
| .claude-plugin | 无 | 0 | 低 |

`hooks → skills` 是改动频率低的模块指向改动频率高的模块，这条边改不了：`session-start` 要读 `skills/plain-language/rules.md` 注入写作规则，`skill-up-check` 要读 `skills/*/compat.env`，方向由插件运行机制固定；技能在运行时不会被钩子调用，无法反向依赖。代价是 skills 里 `plain-language/rules.md` 的写法变化会牵动 `session-start` 的注入内容，改动时两边一起看。

稳定模块里的变化点：无。rules 与 hooks 的改动频率都是低，但各自被依赖的模块不到 2 个，够不上「稳定模块」的定义。`session-start` 里硬编码的已删规则名单是 hooks 内部的变化点，本次不改：按用户 2026-12-14 的决定，旧副本的清理作为独立的阶段 14 做，不改名单。

```mermaid
flowchart LR
  hooks --> rules
  hooks --> skills
```

## 变化场景

| 变化类别 | 要改的模块 | 个数 | 说明 |
|:---|:---|:---|:---|
| 把一条常驻规则改成技能（本次） | skills、rules、.claude-plugin、仓库开发侧 | 4 | 仓库开发侧要改：两份插件描述的规则清单与条数、离线包白名单、README 精简为版本号加内容清单、`25-rules-sync.sh` 的双副本列表、`75-include-manifest.sh` 的 `watch` 声明与 commands 分支、项目级副本 `.claude/rules/`、删除 `26-commands-sync.sh`。清单各自服务不同的消费者——README 给人读、离线包白名单是打包输入、两份插件描述是插件元数据、校验脚本里的列表供执行——格式与更新时机不同；合并成一份机器可读清单加生成器会新增一个模块和它到各处清单的依赖边，属于独立的架构改造 |
| 新增一门技能 | skills、.claude-plugin、仓库开发侧 | 3 | skills 放技能本体；`.claude-plugin` 只改版本号（新增功能抬中间那位），描述不是全量技能清单所以不改；仓库开发侧改离线包白名单与 README 的技能名清单。三处服务不同的消费者：版本号给安装机制、白名单给打包、README 给人读；合并需要生成器，理由同上一行 |
| 新增一条常驻规则 | rules、.claude-plugin、仓库开发侧 | 3 | rules 放规则本体；`.claude-plugin` 改描述里的规则清单与条数；仓库开发侧改离线包白名单、README 的规则名清单、`25-rules-sync.sh` 的双副本列表（仅双副本规则）。理由同上一行 |
| 删一条常驻规则 | rules、hooks、.claude-plugin、仓库开发侧 | 4 | 理由同上一行，另加 `session-start` 的已删名单：它只认脚本里硬编码的文件名，与 rules、插件描述、白名单、README 都不共享同一份清单。名单不更新时旧副本留在使用者机器上继续加载，不报错。本次删两条规则但不改这个名单，清理放到阶段 14 |

## 跨模块抽象

| 抽象 | 使用者 | 使用者数 | 处置 |
|:---|:---|:---|:---|
| 无 | — | 0 | — |

本次没有声明供别的模块使用的接口、回调或消息类型。`session-start` 的已删规则名单留在脚本内部，本次不改。

## 技术选型与部署形态

| 选型 | 解决什么问题 | 代价 | 替代方案 |
|:---|:---|:---|:---|
| 流程正文放 skills，`disable-model-invocation: true` | 流程只在使用者输入 `/coding-workflow` 时加载，不占每会话上下文 | 模型不会主动提醒走流程，使用者要自己记得输入 | 常驻规则每会话注入；按票 16 不采用 |
| 常驻规则靠 SessionStart 钩子复制到配置目录 | 插件目录带版本号，配置目录是固定路径 | 每次会话多一次文件比较（本机实测约 1.5 毫秒） | 让配置直接指向插件目录；目录带版本号，升级即失效 |
| `plan.md` 骨架放 `plugin/skills/coding-workflow/references/plan.md`；其余产物的格式由对应技能给出，不重复建 | 开新 effort 时照着拷 `plan.md` | 随插件发给每个使用者 | 放仓库 `.scratch/example/`；使用者机器上没有仓库 |

```text
使用者机器
├── 插件缓存 .../cache/shared-skills/shared-skills/<版本号>/
│   ├── skills/          技能（含 coding-workflow 与它的 references/）
│   ├── rules/           常驻规则（18 份文件）
│   ├── hooks/           钩子
│   ├── statusline/      状态栏脚本（停用）
│   └── .claude-plugin/  插件描述
└── 配置目录 ~/.claude/
    └── rules/           session-start 同步过来的常驻规则
```

部署形态：没有独立进程。插件内容由 Claude Code 宿主加载；钩子由宿主在事件发生时起子进程执行。插件级常驻规则共 19 条：18 份在 `rules/`，另 1 条是 `skills/plain-language/rules.md`，由 `session-start` 注入。

## 非功能约束的架构应对

| 约束 | 架构上的应对 |
|:---|:---|
| 无（`nonfunctional-requirements.md` 的结论是本需求不涉及非功能约束） | 本层不处理 |

## 架构原则与跨阶段约束

| 原则或约束 | 原因 | 来源 |
|:---|:---|:---|
| 流程正文只在使用者输入 `/coding-workflow` 时加载；不再有常驻规则提醒走流程 | 票 16 定的调用方式 | 票 16 |
| `plugin/rules/` 与 `.claude/rules/` 的双副本规则只剩 `mattpocock-skills.md` 与 `superpowers.md`；coding-workflow 两条删除后不得再出现在任何清单里 | 校验脚本按文件名列表核对双副本 | `checks/verify.d/25-rules-sync.sh` 的双副本核对 |
| 阶段 9.1 删除 `plugin/commands/`、`.claude/commands/` 与 `checks/verify.d/26-commands-sync.sh`；离线包白名单里的 `plugin/commands` 条目同时删掉 | 空目录进不了 git，同步模块要求源目录存在；删除后由技能提供 `/coding-workflow` | 用户 2026-12-14 的决定；`26-commands-sync.sh` 的源目录检查 |
| `checks/verify.d/75-include-manifest.sh` 的 `watch` 声明去掉 `plugin/commands/`，脚本里的 commands 分支与注释一并删掉 | 校验入口会检查每个模块声明的目录是否存在，目录删掉后声明不改会让每次校验直接失败 | `checks/verify.sh` 对 `watch` 声明的检查 |
| README 精简为「版本 + 有什么」：只留当前版本号、技能名清单、规则名清单与安装命令；技能表、规则表、状态栏、通知、维护各节删掉。`CLAUDE.md` 里「这个仓库的改动有四类各有讲究……」那句引导与「改完自己跑检查，提交前有钩子兜底」整条删掉，其余三条保留 | 使用者不读细节；README 里的清单与表格没有校验模块兜底，留着就要每次手工同步 | 用户 2026-12-14 的决定 |
| 使用者机器上 `<配置目录>/rules/` 下 `coding-workflow.md` 与 `coding-workflow-trigger.md` 两份旧副本由阶段 14 清理阶段删除；新版本正常使用时不检查旧副本在不在 | 配置目录 `rules/` 下的 `*.md` 会自动加载，旧副本留着就与新技能并存 | 外部强加的约束；用户 2026-12-14 的决定 |
| 阶段 13 的核对对象从四份规则改为两份双副本规则（`mattpocock-skills.md`、`superpowers.md`）与插件目录逐字一致 | coding-workflow 两条已不在规则里 | 票 16 |
| 阶段 9.1 不改 `session-start` 的已删规则名单 | 清理作为独立阶段做 | 用户 2026-12-14 的决定 |
