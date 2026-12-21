# 架构设计：skill-up 与 test-case-design 的边界重划

## Status

frozen

## 系统边界

系统是「测试设计与评测落成技能系统」：`test-case-design`、`numbering-manager`、`skill-upper` 三个技能包，加 `skill-up-check` hook，加本仓库的开发期验证材料。

| 交互方 | 方向 | 交互内容 |
|:---|:---|:---|
| 使用人 | 双向 | 提出测试设计、落成、跑测的需求；接收测评方案、落地方案与跑测结果 |
| 开发者（本仓库维护者） | 双向 | 跑 `tests/run.sh`、`checks/verify.sh` 与 `evals/` 下的评测；接收通过或失败的结果 |
| 模型（Claude Code 会话） | 双向 | 读技能正文与脚本；按流程产出文档、调用脚本与 `skill-up` |
| `skill-up` CLI | 双向 | 接收落成配置与运行命令；返回运行结果与报告 |
| Claude Code 插件机制 | 进 | 安装 `plugin/`、注册技能、在工具调用前触发 hook |

```mermaid
flowchart LR
  user["使用人"]
  dev["开发者（本仓库维护者）"]
  model["模型（Claude Code 会话）"]
  cli["skill-up CLI"]
  plugin["Claude Code 插件机制"]
  sys["测试设计与评测落成技能系统"]

  user <-->|"提出需求 / 接收文档与结果"| sys
  dev <-->|"跑检查、测试与评测 / 接收结果"| sys
  model <-->|"读技能正文与脚本 / 产出文档与命令"| sys
  sys <-->|"提交配置与命令 / 接收运行结果"| cli
  plugin -->|"安装插件、注册技能、触发 hook"| sys
```

被测技能与 Agent Engine 由 `skill-up` CLI 启动与回收，不是本系统的交互方；它们与 `skill-up` 的关系不在本系统内。

## 外部强加的约束

| 约束 | 来源 |
|:---|:---|
| 技能以 `SKILL.md` 加 YAML frontmatter 注册，目录名即技能名，`description` 决定何时触发 | Claude Code Agent Skill 机制 |
| 插件安装把 `plugin/` 整目录拷到使用者机器，没有排除机制 | shared-skills 的插件分发方式 |
| hook 由 Claude Code 在 PreToolUse 触发，输出必须是 JSON，异常时不能阻塞会话 | Claude Code hook 接口 |
| `skill-upper` 装在 `~/.claude/skills/` 或 `$CLAUDE_CONFIG_DIR/skills/` 下，不在插件目录里 | skill-up 项目的安装方式 |
| skill-up 安装技能时排除 `evals/`，安装副本里没有技能自己的评测材料 | skill-up 项目的安装器（`internal/skill/`） |
| `skill-up` 的版本、子命令与参数由上游项目决定 | skill-up 项目 |
| 使用者机器同时有 Windows 与 POSIX，Python 小版本不可控 | 使用者环境 |
| 六份测评方案的口径取自 GB/T 38634 系列标准的修订征求意见稿 | 上游标准 |

## 模块清单与职责

```text
测试设计与评测落成技能系统
├── test-case-design
├── numbering-manager
├── skill-upper
├── skill-up-check
└── 开发期验证材料
```

| 模块 | 职责 | 对外暴露面 |
|:---|:---|:---|
| test-case-design | 把测试依据整理成六份测评方案 | `SKILL.md`；六个固定文件名；`scripts/check_docs.py`；随产出目录的编号配置 `numbering.json` |
| numbering-manager | 按配置管理文档与成品里的编号 | `SKILL.md`；子命令 `overview`、`issue`、`names`、`check`、`reconcile`；JSON 配置格式 |
| skill-upper | 按测评方案与落地方案执行评测 | `SKILL.md`；`scripts/check_landing.py`、`scripts/check_landing_spec.py`、`scripts/prepare-local.sh`；`compat.env`；落成侧编号配置 `numbering.json` |
| skill-up-check | 在模型调用 `skill-up` 前核对运行环境与版本声明 | PreToolUse hook 入口 |
| 开发期验证材料 | 在开发期验证技能与脚本的行为与文件结构 | `tests/run.sh`；`checks/verify.sh` |

`evals/` 的归属：本仓库的 `evals/test-case-design/` 等与 `C:\Study\skill-up\skills\skill-upper\evals/` 都是开发期验证材料，都不随插件或技能安装分发——插件只分发 `plugin/`，skill-up 的安装器排除 `evals/`。两处都归开发期验证材料模块，跑测方式各按所在仓库的约定：本仓库的 `evals/` 由开发者按 `skill-up` 运行，`skill-upper/evals/` 由 skill-up 项目自己的测试链运行。

按变更原因划分：三个技能各按职责划分，一次业务改动只落在其中一侧——改测试设计方法或六份的编号系列只落在 `test-case-design`，改编号的规则引擎只落在 `numbering-manager`，改落成或跑测纪律只落在 `skill-upper`；没有按「文档 / 脚本 / 配置」这种技术层分模块。项目编号惯例的改动落在使用者提供的项目配置上，不落在任何模块。配置格式是三者共用的接口，破坏性变更时两份业务配置（以及使用者按项目给出的项目配置）与解析器一起改，列在变化场景表里并写明理由；加可选字段时只改 `numbering-manager`。

## 依赖方向

| 模块 | 依赖谁 | 被几个模块依赖 | 改动频率 |
|:---|:---|:---|:---|
| test-case-design | numbering-manager（子命令与配置传入约定） | 2（skill-upper、开发期验证材料） | 中 |
| numbering-manager | — | 3（test-case-design、skill-upper、开发期验证材料） | 低 |
| skill-upper | test-case-design（六份文件与随产出的编号配置）、numbering-manager（子命令与配置传入约定） | 2（skill-up-check、开发期验证材料） | 高 |
| skill-up-check | skill-upper（读其安装副本里的 `compat.env`） | 1（开发期验证材料） | 低 |
| 开发期验证材料 | test-case-design、numbering-manager、skill-upper、skill-up-check | 0 | 中 |

编号配置的归属：`numbering-manager` 不内置任何业务编号系列，也不带默认配置。配置由业务方随需求传入，可传多份，按顺序合并。配置里分两类内容：系列定义（每个系列一条，含前缀、数字格式、定义处识别、检查规则、写法、派生名字模板；幂等键是前缀，前缀同时是系列名）与全局规则（文档集合、落成侧规则）。同一前缀的系列定义出现两次才算重复定义，落成侧规则里按前缀引用系列不参与判重。本需求有两个业务方，各维护自己那份：`test-case-design` 的 `numbering.json` 写文档集合（六份文件名）与七类系列定义，由它在产出六份时写进产出目录；`skill-upper` 的 `numbering.json` 只写落成侧规则（成品写法对全部系列共用、正向检查的系列名单与只反查的系列、引用锚点、不可行覆盖项排除、部分落成判定，以及要读的文档名与栏目名），放在自己的技能目录。正向检查的系列名单由落成侧配置给出，不在名单里的系列只反查；项目新增的系列要不要正向，也由落成侧配置决定。对账时编号技能同时收这两份：产出目录那份给文档侧，技能目录那份给落成侧，两边的业务知识不互相复制。产出的配置缺失时，调用方停下报输入错误，不静默跳过编号检查。使用者的项目编号配置放在产出目录（文件名与主配置区分），调用方自动追加；它只能新增系列定义（如 `Lid-`），与已有前缀相同即按重复定义报错。配置格式只由 `numbering-manager` 解析，调用方不读配置内容，只传路径。

稳定模块里的变化点：`numbering-manager` 是稳定模块（改动频率低、被 3 个模块依赖），其中需要变化的是不同业务方的编号系列与检查规则——这些全在业务方传入的配置里，脚本只认配置格式与内置的写法名。依赖方只依赖子命令与配置传入约定，不依赖系列的定义规则；`skill-upper` 的落成侧规则按前缀引用它要检查的系列，名单纯属它的业务配置。

有一条从改动频率低的模块指向改动频率高的模块的边：`skill-up-check`（低）读 `skill-upper`（高）安装副本里的 `compat.env`。按低频侧定义接口处理：`compat.env` 的文件名、落点与 `skill_up_cli` 声明格式由 `skill-up-check` 这一侧约定并写进它接受的输入约定，`skill-upper` 负责在安装目录里提供符合该约定的文件；hook 行为变化不要求 `skill-upper` 跟着改，`skill-upper` 改其它内容也不要求 hook 跟着改。

改动频率按高、中、低三档记，看上面这条判据时「中」并入低的一档比。按这个口径还有一条边：开发期验证材料（中）依赖 `skill-upper`（高）。它改不了被验证技能定接口的方式：验证材料测的是 `skill-upper` 公开的文件名、脚本命令行与输出，这些约定由被验证技能的公开文档给出（另有专门记接口的那一行 `skill-up-check` 的声明约定）；验证材料只按这些公开约定写断言、随 `skill-upper` 改动同步跟改，不为了测试在 `skill-upper` 上加测试专用接口。

```mermaid
flowchart LR
  tcd["test-case-design"]
  nm["numbering-manager"]
  su["skill-upper"]
  check["skill-up-check"]
  dev["开发期验证材料"]

  tcd --> nm
  su --> tcd
  su --> nm
  check --> su
  dev --> tcd
  dev --> nm
  dev --> su
  dev --> check
```

## 变化场景

| 变化类别 | 要改的模块 | 个数 | 说明 |
|:---|:---|:---|:---|
| 改编号技能的规则引擎或内置写法名 | numbering-manager | 1 | — |
| 改编号配置的格式 | numbering-manager、test-case-design（配置）、skill-upper（配置） | 3 | 配置格式是三个模块共用的接口：破坏性变更时两份业务配置（test-case-design 与 skill-upper 各一份）和使用者的项目配置（有的话）要按新格式重写，加可选字段时只改 numbering-manager；没有更少的落点 |
| 改六份测评方案的编号系列或派生模板 | test-case-design（随产出的配置） | 1 | — |
| 改落成侧编号规则（成品写法、引用锚点、部分落成） | skill-upper（技能目录里的配置） | 1 | — |
| 改某个项目的编号惯例 | 无（使用者另给一份项目配置，经 `--config` 追加） | 0 | — |
| 改六份测评方案的栏目或契约检查 | test-case-design | 1 | — |
| 改落成流程、跑测纪律或失败归因 | skill-upper | 1 | — |
| 升级 `skill-up` CLI，配套版本号变化 | skill-upper（`compat.env`） | 1 | — |
| 改本仓库技能的评测材料 | 开发期验证材料（`evals/<技能名>/`） | 1 | — |
| 改 `skill-upper` 的评测材料 | 开发期验证材料（skill-up 源码仓库的 `skills/skill-upper/evals/`） | 1 | — |
| 新增一门技能接入编号管理 | 新技能（自带配置） | 1 | — |
| 改 hook 的拦截行为或声明格式 | skill-up-check、skill-upper（提供声明文件） | 2 | — |
| 被测技能换一种落地方式 | skill-upper | 1 | — |

## 跨模块抽象

| 抽象 | 使用者 | 使用者数 | 处置 |
|:---|:---|:---|:---|
| 六份测评方案的固定文件名约定 | skill-upper、开发期验证材料 | 2 | 保留 |
| `numbering-manager` 的子命令（含人读输出） | test-case-design、skill-upper、开发期验证材料 | 3 | 保留 |
| `numbering-manager` 的 `--json` 输出 | test-case-design、开发期验证材料 | 2 | 保留 |
| `numbering-manager` 的配置传入约定（`--config` 传路径，可多份合并） | test-case-design、skill-upper、开发期验证材料 | 3 | 保留 |
| 随产出目录的编号配置 `numbering.json` | skill-upper、开发期验证材料 | 2 | 保留 |
| `compat.env` 的 `skill_up_cli` 声明格式与落点 | skill-up-check、开发期验证材料 | 2 | 保留 |

## 技术选型与部署形态

| 选型 | 解决什么问题 | 代价 | 替代方案 |
|:---|:---|:---|:---|
| 技能正文用 Markdown 加 YAML frontmatter | 宿主按 frontmatter 注册与触发技能，模型直接读正文 | 没有类型检查，写法靠检查脚本与评测验证 | 从代码生成技能文档；宿主不认生成物 |
| 脚本用纯标准库 Python 3 | 不用在用户机器上装依赖，Windows 与 POSIX 都能跑 | 用不了 YAML 等第三方库，配置改用 JSON | 用 PyYAML；用户机器要另装依赖 |
| 编号配置用 JSON 文件 | 标准库直接读，机读输出稳定 | 不能写注释 | 用 YAML；要第三方库 |
| 技能之间用盘上 Markdown 文件与命令行交接 | 两个技能独立安装、独立演进，改一侧不要求另一侧同时发版 | 没有类型约束，靠文件名与节名约定 | 共享代码库；两个技能装在不同位置，做不到 |
| hook 只用 bash 内建命令 | 任何平台都能在 PreToolUse 立刻返回，不依赖外部命令 | 要避开 bash 3.2 不支持的写法 | 用 Python 写 hook；启动慢，还要依赖解释器路径 |
| 开发期验证材料里的脚本测试用 `tests/run.sh` 扫 `test_*.py` | 与本仓库现有检查链一致 | 只覆盖脚本与文件结构，模型行为要靠评测 | 用 pytest；用户机器不一定装 |
| 技能行为用 `skill-up` 的评测材料验证 | 模型按技能正文执行的结果只能跑起来看 | 要装 CLI 与 Agent Engine，跑得慢 | 人工评审；覆盖不了模型行为 |

部署形态按位置、进程与模块分层如下（`skill-up` 与 Claude Code 宿主各自是独立进程）：

```text
部署拓扑
├── 使用者机器
│   ├── Claude Code 宿主进程
│   │   ├── 插件缓存 shared-skills/<版本>/            （plugin/ 整目录）
│   │   │   ├── skills/test-case-design
│   │   │   ├── skills/numbering-manager
│   │   │   └── hooks/skill-up-check                 （PreToolUse 时由宿主调用）
│   │   └── 技能安装目录（~/.claude/skills 或 $CLAUDE_CONFIG_DIR/skills）
│   │       └── skill-upper/                         （含 compat.env，安装器排除 evals/）
│   ├── skill-up 进程                                 （~/.local/bin/skill-up）
│   └── 使用者指定的产出目录                           （六份测评方案、落地方案、评测配置、编号配置）
└── 本仓库
    ├── plugin/                                      （分发内容）
    ├── checks/                                      （开发期检查）
    ├── tests/                                       （开发期测试）
    ├── evals/                                       （开发期评测材料，不随插件分发）
    └── .scratch/                                    （需求与设计过程）

skill-up 源码仓库（C:\Study\skill-up）
├── skills/skill-upper/                              （源码，含 evals/）
│   ├── SKILL.md、references/、assets/、scripts/
│   └── evals/                                       （开发期评测材料，安装器排除）
└── internal/skill/                                  （安装器：复制技能时排除 evals/）
```

本设计不出现模式名或架构风格名。

| 项 | 判断 | 依据 |
|:---|:---|:---|
| 只写意图，模式写代价 | 不适用 | 全文没有出现模式名或架构风格名；技术选型表给的是具体做法、代价与替代方案，不是模式名 |

## 非功能约束的架构应对

| 项 | 判断 | 依据 |
|:---|:---|:---|
| 非功能约束的架构应对 | 不适用 | `nonfunctional-requirements.md` 的 Status 为 `ready`，正文写明本需求不涉及非功能约束，四类筛选维度均无适用条目，没有逐条可对应的约束 |

## 架构原则与跨阶段约束

| 原则或约束 | 原因 | 来源 |
|:---|:---|:---|
| 六份测评方案只由 `test-case-design` 产出与修改 | 跑测侧直接改设计会让设计有两个源头 | 票 01、票 05 |
| 落成、跑测、按跑测结果改被测技能只由 `skill-upper` 做 | 设计侧不执行评测，职责不重叠 | 票 01 |
| 编号的发号、校验与对账只在 `numbering-manager` 里实现，其他模块调它的子命令 | 编号规则会变，复制脚本会分叉 | 票 02、票 04 |
| `numbering-manager` 不内置任何业务编号系列，配置由业务方随需求提供，可多份合并 | 编号技能要服务不同业务方，业务知识各归各的；配置是数据，不是编号技能的资产 | 判据 6、需求「输入与取值范围」 |
| `numbering-manager` 只解析配置，调用方只传路径、不读配置内容 | 配置格式只属于编号技能，调用方不靠读配置来工作 | 判据 6 |
| 落成侧配置按前缀引用系列，不重复写系列定义；引用不参与判重 | 系列定义以前缀为幂等键；业务知识不互相复制 | 需求「通用编号管理技能」 |
| 产出目录里的编号配置由 `test-case-design` 在产出时写出，缺了调用方停下报错 | 它是六份的编号知识，随产出交给下游；静默跳过会让编号检查变弱 | 需求「产出目录」与「异常结果」 |
| 成品落点表只在 `skill-upper` 里读；对账时它把落成状态与成品路径传给编号技能 | 成品落点表是落成用的那张表，读表归 `skill-upper`；编号技能不内建落地方案格式，引用锚点按配置里声明的写法识别，文档集合由配置给出 | 需求「通用编号管理技能」与「异常结果」两条 |
| `compat.env` 的声明格式与落点由 `skill-up-check` 侧约定，`skill-upper` 按约定提供文件 | 让依赖边成立在「低频侧定义接口、高频侧实现」上 | 判据 5 |
| 评测材料放在各自源码仓库里，不随插件或技能安装分发 | 插件只分发 `plugin/`，skill-up 安装器排除 `evals/`；评测材料是开发期验证用的，不是技能运行时内容 | 仓库规则、skill-up 安装方式 |
| 技能正式内容不出现也不指向 `README` | `README` 写给人看，不被技能运行时读取 | 仓库规则、skill-judge 判据 |
| `plugin/` 下不放测试材料 | 插件安装把 `plugin/` 整目录发给使用者 | 仓库规则 |
| 脚本只读、纯标准库 Python、Windows 与 POSIX 都能跑 | 使用者机器环境不可控 | 需求「改动项与改动边界」的约束一条 |
| 技能之间不读对方的内部实现，只读约定的文件名与命令行 | 两个技能独立安装与演进 | 票 03 |
| 六份测评方案的语言与文件名约定（正文中文、文件名英文）不变 | 下游按固定文件名读，改动会让已有产出失效 | 需求「输入与取值范围」 |