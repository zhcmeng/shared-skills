# 架构设计

Status: frozen

## 系统边界

`test-case-design` 技能包（提示词、参考文档、语义判据文件与本地 Python 脚本）为使用方把需求、功能、技能、提示词、代码或已有一组用例设计为六个 JSON 测评方案，并提供机械检查、审核辅助材料与对账工具。

| 交互方 | 方向 | 交互内容 |
|:---|:---|:---|
| 使用方（Claude Code 里的用户与主模型会话） | 双向 | 用户给需求、测试项与产出目录；主模型读技能文档与判据、调用脚本、读报告、写六个 JSON |
| 产出目录的六个 JSON 文件 | 双向 | 主模型写入六个 JSON；脚本只读六个 JSON；主控制把六个 JSON 提交到本地 git 仓库 |
| 本地 git 仓库 | 双向 | 主控制提交六个 JSON；脚本读取基线提交与工作区状态（`--base` 等） |
| 系统临时材料目录 | 双向 | 脚本写审核材料（规则、共享对照文件、brief、报告、差异文件等）；子代理读写报告文件 |
| 通用子代理（`Agent` 工具派发） | 双向 | 主控制给 brief 与材料路径；子代理读六个 JSON、依据与材料，写报告文件并回简短结论 |
| 测试项源码（可选） | 入 | 主控制把源码路径写进 brief，子代理只读对照；脚本不执行被测程序 |
| 下游落成 `skill-upper`（仓库外） | 出 | 读取六个 JSON 的文件名与字段（如 `DATA.body`）用于落成 |

```mermaid
flowchart LR
  user["使用方（用户与主模型会话）"]
  sys["test-case-design 技能包"]
  json["产出目录的六个 JSON 文件"]
  git["本地 git 仓库"]
  tmp["系统临时材料目录"]
  sub["通用子代理"]
  src["测试项源码（可选）"]
  down["下游落成 skill-upper"]

  user <-->|"给需求、测试项与产出目录 / 读文档、调脚本、写 JSON"| sys
  sys <-->|"读写"| json
  sys <-->|"读基线 / 提交"| git
  sys <-->|"写材料 / 读报告"| tmp
  sys <-->|"派 brief / 收报告"| sub
  src -->|"只读对照"| sys
  sys -->|"六个 JSON"| down
```

## 外部强加的约束

| 约束 | 来源 |
|:---|:---|
| 技能以插件形态分发：`plugin/` 整目录拷贝给使用者，无排除机制；测试材料、临时文件不得放入 `plugin/skills/test-case-design/` | shared-skills 插件分发机制与 `checks/verify.d/90-test-case-design.sh` |
| 技能文本由 Claude Code 里的模型阅读执行，语义审核子代理经 `Agent` 工具派发 | Claude Code 运行环境 |
| 脚本在用户本机用 Python 3 运行，依赖本地 `git` 命令读取提交历史；产出目录不在 git 仓库内时第 6 步停止 | 用户本机环境与流程约定 |
| 六个 JSON 文件名固定，下游 `skill-upper` 按六个通用文件名读取（其现写死六个 `.md` 文件名，同步问题留给用户后续决定） | 下游 `skill-upper` 落成约定 |
| `plugin/.claude-plugin/plugin.json` 与 `.claude-plugin/marketplace.json` 的版本号须一致并随 `plugin/` 改动抬起 | 仓库 `CLAUDE.md` 规则 |
| 技能文本与脚本输出不得出现码点大于 U+FFFF 的字符与 U+FE0F | 用户全局规则 |

## 模块清单与职责

```text
test-case-design 技能包
├── 技能主流程
├── 参考文档
├── 语义判据文件
├── 脚本入口
├── loader
├── vocab
├── report
├── checks
├── numbering
├── prepare
├── review
├── diff
└── rereview
```

| 模块 | 职责 | 对外暴露面 |
|:---|:---|:---|
| 技能主流程 | 编排八步测试设计流程与第 6 步审核流程 | `SKILL.md` 主流程提示词（八步步骤、子命令调用与审核运行规则） |
| 参考文档 | 提供六个 JSON 的模板、示例、流程说明、覆盖率准则、技术说明与异常处理 | `文档模板.md`、`文档示例.md`、`流程.md`、`覆盖率与完成准则.md`、`异常处理.md`、`技术选型与组合.md`、`技术/*.md` |
| 语义判据文件 | 提供 8 个判据组节、整体审查判据节与复审判据与报告格式节 | `review-criteria.md` 的判据节文本（按组节整节抽取） |
| 脚本入口 | 解析命令行参数并分派子命令，统一退出码映射 | `check_docs.py` 命令行（默认检查、`--rules`、`issue`、`overview`、`names`、`prep-review`、`reconcile`、`diff`、`aggregate-reports`、`prep-rereview`） |
| loader | 读入六个 JSON 并建立条目索引与字段路径定位 | 六个 JSON 的条目索引与字段路径访问 |
| vocab | 集中定义规则编号、词表、枚举与阈值常量 | 规则常量与词表（机械检查与 `--rules` 的唯一取数处） |
| report | 构造问题条目并输出文本/JSON 报告与退出码映射 | 问题条目结构、文本/JSON 报告、退出码映射 |
| checks | 按域执行全部机械检查 | 机械检查结果（问题条目集合） |
| numbering | 计算下一编号、打印编号水位与用例目录名 | `issue`、`overview`、`names` 子命令行为 |
| prepare | 生成审核前的共享对照文件与各组 brief 附件 | `prep-review` 输出材料 |
| review | 对账各报告已核对条目并聚合多组共指不符合 | `reconcile`、`aggregate-reports` |
| diff | 按主键 `id` 对两个版本的六个 JSON 做结构化比较 | `diff` 结构化差异结果 |
| rereview | 计算复审应审清单 `S` 与降级全量触发器并生成复审 brief | `prep-rereview` 输出材料与降级转派退出码 |

按变更原因划分：按职责与变更原因划分——改流程提示词只落在技能主流程；改字段模板与参考说明只落在参考文档；改语义判据文本只落在语义判据文件；改某类机械检查只落在 checks 的对应子模块；改规则、词表、枚举或阈值只落在 vocab；新增或改子命令只落在脚本入口与对应功能模块。没有按技术分层（模型/服务/控制器）划分模块。

## 依赖方向

| 模块 | 依赖谁 | 被几个模块依赖 | 改动频率 |
|:---|:---|:---|:---|
| 技能主流程 | 参考文档、语义判据文件、脚本入口 | 0 | 中 |
| 参考文档 | 无 | 1 | 中 |
| 语义判据文件 | 无 | 2 | 中 |
| 脚本入口 | checks、numbering、prepare、review、diff、rereview、report | 1 | 中 |
| loader | 无 | 6 | 低 |
| vocab | 无 | 5 | 低 |
| report | 无 | 7 | 低 |
| checks | loader、vocab、report | 1 | 高 |
| numbering | loader、vocab、report | 1 | 中 |
| prepare | loader、vocab、report、语义判据文件 | 1 | 中 |
| review | loader、vocab、report | 1 | 中 |
| diff | loader、report | 2 | 低 |
| rereview | loader、vocab、report、diff | 1 | 中 |

```mermaid
flowchart LR
  main["技能主流程"] --> refs["参考文档"]
  main --> criteria["语义判据文件"]
  main --> entry["脚本入口"]
  entry --> report["report"]
  entry --> checks["checks"]
  entry --> numbering["numbering"]
  entry --> prepare["prepare"]
  entry --> review["review"]
  entry --> diff["diff"]
  entry --> rereview["rereview"]
  checks --> loader["loader"]
  checks --> vocab["vocab"]
  checks --> report
  numbering --> loader
  numbering --> vocab
  numbering --> report
  prepare --> loader
  prepare --> vocab
  prepare --> report
  prepare --> criteria
  review --> loader
  review --> vocab
  review --> report
  diff --> loader
  diff --> report
  rereview --> loader
  rereview --> vocab
  rereview --> report
  rereview --> diff
```

稳定模块里的变化点：

- `loader`（低改动频率、被 6 个模块依赖）：有。六个 JSON 的读入与条目索引是各功能模块的统一访问点，字段结构调整只改 `loader` 的访问函数，依赖方经统一接口读数据，不各自读文件解析。
- `vocab`（低改动频率、被 5 个模块依赖）：有。规则编号、词表、枚举、阈值只在 `vocab` 定义，依赖方经它取数，不复制常量；`--rules` 取同一份。
- `report`（低改动频率、被 7 个模块依赖）：有。问题条目结构与退出码映射由 `report` 提供，检查与材料模块只构造问题条目、不各自决定退出码。
- `diff`（低改动频率、被 2 个模块依赖：脚本入口与 `rereview`）：有。结构化差异结果的结构是 `diff` 的对外接口，`rereview` 经它计算 `S` 与降级判断，不重复实现 JSON 比较逻辑。

## 变化场景

| 变化类别 | 要改的模块 | 个数 | 说明 |
|:---|:---|:---|:---|
| 新增或修改一条机械检查规则 | vocab、checks | 2 | — |
| 新增或修改一条语义判据 | 语义判据文件（分组或应审清单变化时加 prepare） | 2 | — |
| 新增或修改一个子命令 | 脚本入口、对应功能模块、技能主流程 | 3 | 新增子命令要同时在入口注册解析与分派、在功能模块实现行为、在技能主流程写明调用时机与退出码，三处服务同一契约，缺一处命令不可用；入口与实现属脚本、调用说明属提示词，两类交付不能合并 |
| 改一个字段的格式或白名单 | 参考文档（文档模板）、loader、checks、vocab | 4 | 字段格式同时服务模型填写（模板）与脚本检查（读入定位、白名单检查、枚举常量），文档与代码两类无法合并，不能收敛到 2 个以内 |
| 改审核流程（待办清单、复审循环、运行材料） | 技能主流程 | 1 | — |
| 改报告输出格式 | report | 1 | — |
| 改项目自定义编号前缀配置 | numbering、vocab、参考文档 | 3 | 编号前缀同时出现在内建常量、配置读取与文档说明三处，无法收敛到 2 个以内 |

## 跨模块抽象

| 抽象 | 使用者 | 使用者数 | 处置 |
|:---|:---|:---|:---|
| `loader` 条目索引与字段路径访问 | checks、numbering、prepare、review、diff、rereview | 6 | 保留 |
| `vocab` 规则编号、词表、枚举、阈值常量 | checks、numbering、prepare、review、rereview | 5 | 保留 |
| `report` 问题条目结构与报告/退出码映射 | 脚本入口、checks、numbering、prepare、review、diff、rereview | 7 | 保留 |
| `diff` 结构化差异结果 | rereview | 1 | 保留：`rereview` 直接复用 `diff` 的结构化比较结果计算 `S` 与降级判断，不重复实现比较逻辑，降低当前复杂度 |

只在模块内部使用、不跨模块的抽象不入本表（归详细设计）。

## 技术选型与部署形态

| 选型 | 解决什么问题 | 代价 | 替代方案 |
|:---|:---|:---|:---|
| 脚本用 Python 3 标准库实现 | 用户本机随插件运行，无额外安装 | 需用户本机有 Python 3 | Node 或 Shell；仓库现行脚本为 Python，多语言环境不一致 |
| JSON 结构比较用 `json.loads` 按 `id` 深比较 | JSON 多行对象按行文本 diff 无法归到条目 | 需同时读取两个版本的 JSON | 行文本 diff；行号会漂移、对象跨行易串条目 |
| 审核材料走文件交接（brief、报告、差异文件） | 子代理不继承主控制上下文也能拿到完整依据 | 需写文件并按固定目录清理 | 直接写入 prompt；长材料被截断、前后不一致 |
| 规则、词表、枚举与阈值集中在 `vocab.py` | 检查规则与 `--rules` 输出会不一致 | 新增规则要同时改词表与检查代码 | 各检查模块自带词表；两处维护易漂移 |

部署拓扑：

```text
部署拓扑
├── 用户本机 Claude Code（插件目录）
│   └── test-case-design 技能包
│       ├── 文档层：技能主流程、参考文档、语义判据文件
│       └── 脚本层：脚本入口 → 功能模块 → loader / vocab / report
├── 用户本机 Python 进程（每次子命令一次运行，无常驻进程）
├── 产出目录（用户指定）：六个 JSON 文件
├── 系统临时目录/tcd-review-<产出目录绝对路径的短哈希>/：审核材料
└── 本地 git 仓库：基线提交与工作区状态
```

## 非功能约束的架构应对

| 项 | 判断 | 依据 |
|:---|:---|:---|
| 非功能约束的架构应对 | 不适用 | `nonfunctional-requirements.md` 判定本需求不涉及非功能约束（无数据规模、性能上限、并发与超时、资源边界、失败与重试条目），没有需要架构应对的约束 |

## 架构原则与跨阶段约束

| 原则或约束 | 原因 | 来源 |
|:---|:---|:---|
| 脚本子命令只读六个 JSON、不改产出目录；审核材料只写调用方传入的临时材料目录或指定报告路径 | 防误写方案与污染产出目录 | 需求「机械检查脚本」「审核运行材料」 |
| 规则编号、词表、枚举、阈值只在 `vocab.py` 定义，机械检查与 `--rules` 共用一份 | 防检查与规则说明不一致 | 需求「机械检查脚本」 |
| 脚本入口只做参数解析、子命令分派、用法/`--rules` 输出与退出码映射，不放检查逻辑 | 入口保持薄、功能归模块 | 需求「机械检查脚本」 |
| 功能模块依赖单向（入口 → 功能模块 → `loader`/`vocab`/`report`），功能模块互不导入 | 防循环依赖，便于按域修改检查 | 需求「机械检查脚本」 |
| 语义判据文件按固定标题分节（8 个判据组节 + 整体审查节 + 复审判据与报告格式节），脚本按组节整节抽取 | 分组 brief 只给本组判据原文 | 需求「语义判据」「备料」 |
| 六个 JSON 文件名固定；`Test Data Requirements.json` 的 `data_items[].body` 为落成逐字照抄的唯一来源 | 下游落成依赖稳定契约 | 需求「产出本体」「数据需求」 |
| 退出码全局约定 0 成功、1 机械错或对账未过、2 用法/输入/环境错、3 仅 `prep-rereview` 降级全量转派 | 主控制按退出码分流流程 | 需求「机械检查脚本」 |
