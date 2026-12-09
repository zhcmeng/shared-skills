# 12 号票附件：垫片清理审核清单

> **状态：作废（2026-12-09），不要执行。** 17 号票把运行与配置知识整体迁进 `skill-upper`，垫片目录改为只留一份 `方案说明.md`。下面 83 条判定不再适用。当前的做法见 `plan.md` 阶段 3。

用户 2026-12-09 原则：`评测方案/skill-up/` 下的文件只做垫片，补充 skill-upper 没暴露的信息，指导如何基于 skill-up 生成测试用例；其他一律清理。

判定口径：
- **删**：skill-upper 已写清，且这条不含实测坑或经验。
- **留部分**：skill-upper 写了一部分；只保留它没写的那部分，含实测坑与经验。
- **留**：skill-upper 完全没写，或是使用中积累的坑与经验。

「坑与经验」的判定：
- 坑：实测与 skill-upper 的文档或预期不符（如 `install.md` 说 Windows 不支持、`cli.md` 的 `--output-dir` 默认值与实测不符），或踩过才知道的（如判官与被测会话相撞）。
- 经验：本技能实测给出的具体做法或数值（如 `timeout_seconds` 取 1800、`setup_steps` 的固定次序、常驻上下文只能走 `setup_steps`）。

用户已定：保留三份文件（README 重写为索引）；「锁定 v0.17.0」与「只用 `claude_code` 引擎」两条元信息保留；`usage-notes.md` 第 5 行的 v0.16.0 改 v0.17.0。

## README.md

| # | 条目 | 判定 | 处理 |
|:--|:---|:---|:---|
| R1 | 标题与定位声明（本技能自己写、给写第七份的人用） | 留 | 保留 |
| R2 | 三份文件的索引表 | 留 | 按清理后实际内容重写 |
| R3 | 「配置字段与命令在 skill-upper 里；找不到就装全局 `~/.claude/skills/skill-upper/`，不退回公网文档」 | 留部分 | 保留「不退回公网文档、装全局」的约定；「字段与命令在 skill-upper」是重复陈述，压缩成一句 |
| R4 | 锁定版本 v0.17.0、不一致时标「待确认」 | 留 | 保留 |
| R5 | 许可说明（本目录无上游原文） | 删 | 发布合规声明，不属于垫片内容；仓库根有整体许可 |

## credentials.md

| # | 条目 | 判定 | 处理 |
|:--|:---|:---|:---|
| C1 | 定位声明（本技能自己写、收哪几步） | 留 | 保留 |
| C2 | 「按 0.17.0 写；`agent_home` 是 0.17.0 新字段，旧版配了被驳回」 | 留部分 | 保留版本门槛半句（eval-yaml 只列字段，不写版本） |
| C3 | 凭据放哪（`~/.skill-up/credentials.yaml`） | 删 | SKILL.md Step 5 已写 |
| C4 | `providers` 最小写法 | 留部分 | 文件位置已覆盖，但 yaml 格式 skill-upper 没给；保留格式 |
| C5 | 自建网关 `base_url` 写法 | 留部分 | SKILL.md 只给环境变量方式，配置文件里的网关写法保留 |
| C6 | 解析优先级（`--api-key` > 环境变量 > 文件） | 删 | SKILL.md Step 5 与 cli.md 已写 |
| C7 | `temporary` 不读 `credentials.yaml`、只认三个环境变量 | 留部分 | eval-yaml 只说「explicit API credentials」，机制保留 |
| C8 | 无显式凭据退 `inherited`、代价是会话相撞 | 留部分 | `inherited` 默认已覆盖；保留「代价」并指向第八节 |
| C9 | 别写进仓库 `.env`、别提交 `credentials.yaml` | 留部分 | SKILL.md 有「不漏凭据」概括；git 视角两条禁令保留 |
| C10 | 配通验证法（validate + `judge_context.model`） | 留部分 | validate 已覆盖；`judge_context` 验证法保留 |

## usage-notes.md

### 开头（1-13 行）

| # | 条目 | 判定 | 处理 |
|:--|:---|:---|:---|
| U1 | 定位与来源说明（本技能自己写、三类来源） | 留 | 保留 |
| U2 | 版本行 v0.16.0 | — | 改 v0.17.0 |
| U3 | 来源标注体例（日期与版本、三类来源） | 留 | 保留（05、08 号票定的体例，skill-upper 没有） |
| U4 | 只用 `claude_code` 引擎 | 留 | 保留（用户定） |
| U5 | 读前先对版本 | 删 | 与 README 第 13 行重复，并入 README |

### 第一节：一次运行里被测那边怎么起的（15-31 行）

| # | 条目 | 判定 | 处理 |
|:--|:---|:---|:---|
| U6 | claude 实际命令行（`--settings`、`--session-id`、`-p`） | 留 | 整条保留 |
| U7 | 钩子一律不生效（`disableAllHooks`） | 留 | 整条保留 |
| U8 | 常驻上下文可走工作区根 `CLAUDE.md` | 留 | 整条保留 |
| U9 | 权限全开、`bypass_sandbox` 空操作 | 留部分 | 权限全开的表述 eval-yaml 已覆盖；保留「`bypass_sandbox` 对 `claude_code` 是空操作」这条经验 |
| U10 | 没有额外参数口子（`--append-system-prompt` 接不上去） | 留部分 | kwargs 表已覆盖；保留「接不上去、只能走 setup_steps 或改 input」的结论 |
| U11 | 常驻上下文的道只有 setup_steps 一条 | 留 | 综合结论，skill-upper 没有 |
| U12 | 多轮用 `--resume` | 留 | skill-upper 没写 |

### 第二节：工作区（33-41 行）

| # | 条目 | 判定 | 处理 |
|:--|:---|:---|:---|
| U13 | 每条用例一个空临时目录、框架建、跑完删 | 删 | eval-yaml「Execution environments」已写 |
| U14 | 上一轮的东西不进下一轮 | 留部分 | 保留一句（由上一条推论，但影响夹具写法） |
| U15 | 工作区不是 git 时 `workspace_diff` 静默省掉 | 留 | 整条保留（含 `context.git.init` 是解法） |
| U16 | 夹具不用 commit；`git.init` 自动 baseline | 留部分 | 保留 baseline 自动提交与位置 |
| U17 | 铺夹具带权限位、git 不存只读属性 | 留 | 整条保留 |
| U18 | 铺夹具不跳过点文件 | 留 | 保留实测（v0.16.0 推翻旧说法）；删末尾「docker 与 opensandbox 两档没验证」尾巴（09 号票定的） |
| U19 | 工作区外文件不会自己来、要主动补 | 留 | 整条保留 |

### 第三节：技能怎么装进去（43-48 行）

| # | 条目 | 判定 | 处理 |
|:--|:---|:---|:---|
| U20 | 装到 `.claude/skills/`、走本地技能道、目录名取 frontmatter `name` | 留 | 整条保留 |
| U21 | 装的时候跳过 `evals/` 子树 | 留部分 | 结论 eval-yaml 已写；保留探针实测确认那一句 |
| U22 | `skills` 只能配 eval 层；配错位置的报错文本 | 留部分 | 层级已覆盖；保留报错文本 |
| U23 | 装进去不等于会被唤起 | 留 | 整条保留（影响判据设计的实测） |

### 第四节：Windows（50-68 行）

| # | 条目 | 判定 | 处理 |
|:--|:---|:---|:---|
| U24 | skill-up 原生支持 Windows；install.md 的「不支持」指安装器 | 留 | 整条保留（对 install.md 的纠错，最重要） |
| U25 | `none` runtime 可用 | 删 | eval-yaml 已写 |
| U26 | `opensandbox` runtime 可用 | 删 | 本技能不用（09 号票），eval-yaml 已写 |
| U27 | script judge 按扩展名分派 | 留 | 整条保留 |
| U28 | `setup_steps` 由 bash 跑 | 留 | 整条保留 |
| U29 | `.sh` 判官的 bash 查找顺序、WSL 被跳过 | 留 | 整条保留 |
| U30 | 一个都找不着退到 `cmd.exe` | 留 | 整条保留 |
| U31 | 没备 bash 与 Node 起不了真实 agent | 留 | 整条保留（纠正「原生 Windows 跑不了」的误判） |
| U32 | `.ps1` 判官只在 Windows 目标支持 | 留 | 整条保留 |

### 第五节：skill-upper 参考文档里没写的几条（70-97 行）

| # | 条目 | 判定 | 处理 |
|:--|:---|:---|:---|
| U33 | `--workspace` | 留部分 | 保留「要 runtime none 与 parallelism 1、跑完不删」 |
| U34 | `--no-delete` | 留部分 | 保留临时工作区位置（0.17.0 起在系统临时目录） |
| U35 | 退出码只有 0 和 1、1 分不出 FAIL 与 ERROR | 留部分 | 保留「1 分不出」与两条错误文本 |
| U36 | `--cleanup-sessions` 与 `environment.cleanup_sessions` | 留 | skill-upper 完全没写 |
| U37 | 并发单位是单条用例、补位式调度 | 留部分 | 保留调度细节（补位、完成顺序乱） |
| U38 | `environment.agent_home` | 留部分 | 保留 0.17.0 起、支持条件、`--no-delete` 保留临时目录 |
| U39 | `judge.context.profile` | 留 | skill-upper 完全没写 |
| U40 | `judge.model` 或 `judge.engine` 必须有一个、互斥 | 删 | judge-types.md 与 eval-yaml.md 已写 |
| U41 | `judges` 数组 | 删 | judge-types.md 已写 |
| U42 | `user_simulator` | 删 | eval-yaml.md 与 case-yaml.md 已写 |
| U43 | MCP 工具名 `mcp__<server>__<tool>` | 删 | judge-types.md 已写 |
| U44 | mock MCP 只支持 stdio | 留部分 | 保留「只支持 stdio、内置 filesystem 服务」 |
| U45 | mocked MCP 的 `tools` map 与 `{{ params }}` 模板 | 留部分 | 保留模板变量与启动期报错 |
| U46 | `expect` 门控失败时判官断言记 skipped | 留部分 | 保留 `skipped: true` 与理由文本 |
| U47 | 判官整块写在一层 | 留 | skill-upper 没写明整块同层的约束与报错 |
| U48 | `pass_threshold` 按条计分、默认 0.7 | 留部分 | 保留默认 0.7 与 `1.0` 的取舍 |
| U49 | `report.formats` 要显式列、只接受三个值 | 留部分 | 保留 `junit` 与报错文本 |
| U50 | `result.json` 的 `judge_context`（0.17.0 起） | 留 | skill-upper 没写 |
| U51 | 无检查的用例会被告警（0.17.0 起） | 留 | skill-upper 没写 |
| U52 | 判官材料是证据不是指令（0.17.0 起） | 留 | skill-upper 没写 |
| U53 | 判官回话的 JSON 围栏规则、重试、ERROR 归属 | 留 | skill-upper 没写 |
| U54 | `judge.output.mode: file` | 留 | skill-upper 没写 |
| U55 | `timeout_seconds` 显式写 1800 | 留 | skill-upper 没给取值建议 |
| U56 | `materialize context` 失败整条 ERROR | 留 | skill-upper 没写 |
| U57 | 不传 `--output-dir` 的落点与 cli.md 的偏差 | 留 | skill-upper 的 cli.md 与实测不符，属纠错 |

### 第六节：`setup_steps`（99-107 行）

| # | 条目 | 判定 | 处理 |
|:--|:---|:---|:---|
| U58 | `setup_steps` 在 `type: none` 下照样跑 | 留 | skill-upper 只在容器例子下写 |
| U59 | 次序写死：setup_steps → 装 agent → preflight → 装 MCP → 装技能 → 铺夹具 | 留 | 整条保留 |
| U60 | 批次级、一批里每条用例各跑一遍 | 留 | 整条保留 |
| U61 | 共用写死路径的用例不能并发 | 留 | 整条保留 |

### 第七节：路径怎么算、消息怎么拼（109-117 行）

| # | 条目 | 判定 | 处理 |
|:--|:---|:---|:---|
| U62 | 相对路径基准是技能根；最多找 10 层后退让 | 留部分 | 规则句已覆盖；保留退让行为与警告文本 |
| U63 | `cases.files`、`skills[].path`、`repo_fixture` 相对 eval root | 留部分 | 保留报错文本与源码依据 |
| U64 | 评测材料与技能不在一棵树时每次都走退让 | 留 | 整条保留 |
| U65 | 多轮只收 `user` 角色 | 留部分 | 保留「assistant 塞不进去」的后果与报错 |

### 第八节：判官与被测会话相撞（119-135 行）

| # | 条目 | 判定 | 处理 |
|:--|:---|:---|:---|
| U66 | 现象、判据、处置、根因 | 删 | **2026-12-09 改判**：阶段 2.1 已修根因，第八节整节删 |
| U67 | `agent_home: temporary` 只解决跨用例那一半 | 删 | 同上 |
| U68 | 3 万字节安全区实测 | 删 | 同上 |

## 汇总

- README：删 1、留部分 1、留 3。
- credentials：删 2、留部分 6、留 2。
- usage-notes：整条删 2（U5、U13），U18 保留但删末尾「docker 与 opensandbox 两档没验证」一句，留部分 19，整条留 46，版本行改号 1。
- 清理后预计 usage-notes 从 135 行降到约 115 行（删掉的多是长段里重复的句子，整条删除少）。

## 请审核

逐条看「处理」栏。不同意哪一条，指出编号与理由；没有异议就按此执行。

几处可能想改判的条目，单独指出：

- R5（许可说明）：按原则删，但若发布合规上想保一句，可改为留。
- U13（每条用例一个空临时目录）：按「坑与经验」口径判删，因为没有实测坑；若认为「框架建、跑完删」这个具体行为算经验，可改为留部分。
- C9（别写进仓库）：SKILL.md 有「不漏凭据」的概括，可判删；本清单判留部分，理由是 git 视角的两条禁令更具体。
- U14（上一轮不进下一轮）：是 U13 的推论，可判删；本清单判留部分，理由是它约束夹具写法。
- U48（`pass_threshold` 默认 0.7）：judge-types.md 写了按条计分；「默认 0.7」与显式写 `1.0` 的取舍判留部分，若 skill-upper 已写默认值，可改判删。
