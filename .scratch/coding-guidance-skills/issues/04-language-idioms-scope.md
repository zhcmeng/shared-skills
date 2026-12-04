# 语言范式技能的内容与 Erlang 参考

Type: grilling
Status: resolved
Blocked by: 02

## Question

`language-idioms` 是 1 门技能，通用方法写在正文，语言判据按 `references/<language>.md` 放，先做 Erlang。要定三件事。

**一、通用方法写什么**

提案：
- 机械门禁：linter、严格模式、复杂度与长度规则全部打开，当门禁用。
- 骨架层形态判据：非 OO 语言里出现基类、继承、成对的实体服务命名，打回；错误处理形态与语言惯例相反，打回。
- 气味扫描：各语言的实现体扫描项（文件长度、职责混合、重复等）。
- 外来写法审查：不带前文，以该语言老手的身份挑出「从别的语言搬过来的写法」，每条要出处。

待确认：是否还有遗漏？「冷门语言对‘模型知道’打折、出处必须打开核对」这条放正文还是放各语言参考？

**二、Erlang 参考覆盖哪些条目**

提案：
- 并发模型：进程、消息传递、无共享、进程边界与错误隔离。
- 错误传播：let it crash、监督树、退出信号、链接与监视。
- 资源释放：端口、文件、ETS 表、进程的清理。
- 惯用组织与命名：OTP 行为（GenServer、Supervisor、Application）的使用边界，模块与函数命名。
- 各条判据的出处：Erlang/OTP 官方文档、OTP Design Principles、Erlang Style Guide。

待确认：条目是否合适？Erlang 的进程边界常与模块边界重合，这部分判据归语言范式还是设计意图？提案是按文档原文划：设计意图问「边界切在哪」，语言范式提供「用进程、监督树怎么表达」的机制事实与判据。

**三、参考文件怎么组织**

提案：`references/erlang.md` 一份，按「机制事实 → 形态判据 → 气味扫描 → 外来写法」组织，每条判据标出处。新增语言时加文件，通用方法不动。

待确认：这个组织是否同意？

以上待确认项已于 2026-12-04 全部确认，结论见 Answer。原提案里的机械门禁、气味扫描、外来写法审查三项已被否决，不进技能。

## Answer

2026-12-04 确认以下结论。

### 一、技能定位与结构

1. **定位**：上下文提供者，不提供审核功能。不发起对话、不写文件、不接管流程。审核由 `superpowers:executing-plans` 与 `superpowers:subagent-driven-development` 的审核代理做；审核留痕沿用它们的既有机制（ledger、最终消息里的 Rulings 与 Deferred minors、git 历史），不新增 `reviews/` 目录或审查报告。
2. **两层结构**：`SKILL.md` 写通用描述，`references/<language>.md` 写特定语言的条目。新增语言时加 `references/<language>.md`。
3. **`SKILL.md` 正文四部分**：这门技能做什么、三档判据的说明、怎么用（按需读 `references/<language>.md`）、与其它技能的分界。frontmatter 的 description 只写何时使用。
4. **不含的内容**：机械门禁、linter、严格模式、编译警告或其他工具规则。
5. **取消的规则**：「冷门语言对模型知道打折、出处必须打开核对」不再保留。写进参考文件的条目一律逐条按官方文档核对过，核对记录留在本票，不区分语言冷热门。

### 二、三档判据

- **第一档 必须/禁止**：违反会出错、崩溃、静默走错分支、丢数据或有稳定性风险。内部按后果分两小节：A 会出错或丢数据，无例外；B 只是性能退化，有实测依据时可例外。
- **第二档 默认做法**：违反不会出错，但不符合惯例；有充分理由可例外。
- **第三档 设计时考虑**：语言文档只给机制事实和代价，是否采用由设计技能决定。

### 三、Erlang 参考内容（37 条）

来源 `C:\Study\work\pages\Erlang-R29注意点.md`，共 44 条，纳入 37 条，不纳入 7 条。

**第一档 A，会出错或丢数据，无例外（27 条）**

guard 里出错只返回 false；try/catch 不写 class 默认只捕获 throw；try 受保护段里的递归不是尾调用；case 没匹配会崩而 receive 不会；`++` 与 `--` 右结合且 `--` 只删第一个匹配；0.0 与 -0.0 从 OTP 27 起不相等；binary_to_list 与 list_to_binary 不可逆；io_lib:char_list 按 Unicode 判断；receive after 0 清空信箱要写对；suspend_process 会暂停定时器（OTP 28/29）；exit/2,3 将被 exit_signal/2,3 取代（OTP 29）；receive after 的上限约 49.7 天；update_counter 与 update_element 的 Default 长度（OTP 29）；function_exported 在模块未加载时返回 false；持有匿名 fun 的进程在热更新时可能被杀；list_to_atom 会永久占用原子；crypto:rand_bytes 已移除；erlang:now 已弃用；random 已弃用；不要解析 Pid 的打印字符串；maybe 的使用边界（OTP 27 起默认）；native records 还是实验特性（OTP 29）；map 迭代顺序仍未定义（OTP 29）；ETS 表跟随属主进程；跨节点大量 link/monitor 有风险；优先级消息会插队（OTP 28）；嵌套 receive 会跳过其他消息。

**第一档 B，只是性能退化，有实测依据时可例外（5 条）**

判断空表、单元素别用 length/1；`++` 只适合短表接长表；遍历进程表用 processes_iterator 而非 `processes/0`（OTP 28）；遍历 ETS 别用 tab2list；process_info 查别家进程会复制数据。

**第二档 默认做法（3 条）**

拆分 binary 优先用模式匹配；长超时用 send_after；不同类型也能比较但顺序含 map 与 nil。

**第三档 设计时考虑（2 条）**

hibernate 让空闲进程降内存；is_integer/3 是 OTP 29 新增的 guard BIF。

**不纳入（7 条）**

代码路径里当前目录不再排最前（归部署形态）；erlc 的警告输出到 stderr（编译警告，已排除）；-noshell 的 raw 与 cooked 模式；Shell 常用命令；-remsh 调试与 q() 会停远程节点；进程、端口、原子的默认值表（部署参数）；不要再用 -smp 和 +K。

### 四、文件写法

1. **参考文件不带官方文档出处**。它是给模型读的上下文，模型不打开出处核对；核对发生在写文件时，核对记录留在本票。
2. **文件头只写核对版本**：按 OTP 29.0.5 核对；带版本条件的条目保留版本条件；其他版本使用前需复核。三档判据的说明在 `SKILL.md` 正文，不在参考文件里重复。
3. **每条写法**：条目名 + 语言特性事实 + 判据（必须 / 禁止 / 默认 / 考虑）+ 后果；只在能消除歧义时加最小代码示例。

### 五、产出里的依据

1. 设计文档和实施计划引用语言判据时写明依据，写条目名，例如「依据 language-idioms/erlang.md「长超时用 send_after」」。不写条目编号，编号会随条目增删而变。
2. 落点：设计文档写在依赖该判据的决定处，实施计划写在 `Global Constraints` 对应那一行，都不新增字段。
3. 这条要求要写进 `.claude/rules/coding-workflow.md`，留到实施阶段改。审核代理的 ledger 由第三方技能管控，不归本地图定格式。
4. 票 01 第 3 条的措辞要跟着改，见该票的 Comments。
