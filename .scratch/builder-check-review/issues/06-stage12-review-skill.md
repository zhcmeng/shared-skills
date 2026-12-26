# 阶段 1/2 设计审核形态与契约

Type: grilling
Status: resolved

## Question

阶段 1（架构设计）、阶段 2（高层设计）的设计审核，采用什么承载形态（新建独立审核 skill / 各自设计 skill 内的 checker / 插件自定义审核 agent / 组合），以及它的触发条件、审核范围与防越层边界、工具与 model 约束、返回格式、改后复检规则、连带资产同步范围是什么？

处理前先读本图 [map.md](../map.md) 的 `Notes` 与实测事实节、`../context/builder-check-rounds.json`（首轮与复检原文），以及 `plugin/skills/coding-workflow/SKILL.md`、`plugin/skills/architecture-design/SKILL.md`、`plugin/skills/high-level-design/SKILL.md`。本票为 HITL（grilling）决策票，与用户对话确认。

### 讨论原则与本票的开放范围

- **不把用户在讨论中提出的想法预设为终局结论**（用户明确说明：「A，新建一个skill做阶段1/2的审核」是建 map 后拿来解雾的初步设想，不是不讨论直接执行的命令；后续讨论也提过后两种候选）。选型理由必须基于「怎样更好满足审核需求（快、准、不越层、标准不漂移）」，不拿「现状规则怎么写、少改哪些文件、现有禁令」当取舍依据。
- **本票开放讨论的起点**：
  - 用户在讨论中提出的初步设想：阶段 1/2 不走 builder check 的「模拟 builder 提问」、保留判据核对（倾向方向 A）；承载形式上先后提过「新建一个 skill」和「放在架构、高层各自的 skill 里加 checker」。
  - 以上均为待讨论的设想。阶段 1/2 最终用什么审核机制、放在哪、是否设豁免条件，全部由本票 grilling 后用户拍板。
- **地图已明确的边界（建图时用户明确指定的约束 + 后续明确指令，继续有效）**：不改第三方插件缓存与第三方 `superpowers` 源码；本图只定决策、落地交 `/shared-skills:coding-workflow`；`effort` 保持默认 `max` 不讨论；grilling 每次只问一个问题；**本次修改不动测评**（不改 `evals/` 与六份测评方案、不为 `criteria-checker` 配测评、不修存量过期判据原文，用户 2026-12-26 明确指令）；阶段 3 builder check 的契约细节仍由票 01–05 讨论（若本票结论改变了阶段 1/2 或阶段 3 的分工前提，回写同步票 01–05 的对应表述）。

### 候选承载形态（讨论过程记录：已选定形态 C 纯插件自定义 agent，其余不再讨论）

1. **形态 A：新建独立审核 skill**（如 `plugin/skills/global-design-review/`），`SKILL.md` 写审核流程与派单规则，派普通子代理（`general-purpose`）审。
2. **形态 B：各设计 skill 内自带 checker**（`architecture-design/references/checker-prompt.md`、`high-level-design/references/checker-prompt.md`），各技能 `SKILL.md` 写审核步骤/入口，派普通子代理按本技能模板审。
3. **形态 C：插件自定义审核 agent**（`plugin/agents/<name>.md`），用 agent 定义承载审核 system prompt、工具白名单、model 与上下文设置；`coding-workflow` 与需要独立审核的设计技能写明何时派这个 agent、给哪几个路径参数（可选再配一个薄 skill 提供斜杠命令入口，也可纯靠宿主规则与 `description` 触发）。
4. **组合形态**：例如 A+C（薄 skill 提供 `/` 斜杠入口，内部固定派形态 C 的自定义 agent 执行审核）。

### 已核实的硬规则触点、机制事实与资产事实

- **`Agent` 工具本身的参数能力**：`Agent` 工具有 `description`、`prompt`、`subagent_type`、`model`、`isolation`、`run_in_background`，**没有 `tools` 参数，也没有 `omitClaudeMd` 参数**。因此形态 A、B 若用普通 `general-purpose` 子代理，工具白名单和是否注入 CLAUDE.md 只能靠 prompt 文字约束模型自觉遵守。
- **插件自定义 agent（形态 C）的机制事实（已从本机 `claude.exe` 内嵌 schema 字符串与官方插件实例核实）**：
  - 插件支持 `plugin/agents/<name>.md` 注册自定义子代理（本机官方插件 `champion-kit`、`claude-security` 等均使用此结构；`/reload-plugins` 显示插件 agents 被加载）。本机历史 jsonl 中尚未实际派发过插件自定义 agent（`subagent_type` 实测记录只有 `Explore`、`claude-code-guide`、`general-purpose`），所以插件 agent 的精确 `subagent_type` 标识符（预期形如 `<插件名>:<agent名>`）需在落地时按运行时可用 agent 列表实测核对一次；写错时运行时会报 `Agent type ... not found` 并列出可用列表，不会静默跑错。
  - `tools` frontmatter（如 `tools: Read, Grep, Glob`）：**从运行时工具层硬限制**，子代理没有 Bash、Write/Edit、Skill 工具（官方 `attack-surface-verifier`、`repo-scout` 实例原文：「You have no shell」）。对比形态 A/B 只能 prompt 口头禁用——今天 builder check 子代理在 prompt 要求做判据核对的约束下，实测仍平均跑 **18.1 次 Bash**，12:07 那次还自行调 `Skill` 加载了 `detailed-design` 整套正文。
  - `omitClaudeMd: true` frontmatter：本机 `claude.exe` 内嵌官方 schema 说明原文为「Run this agent without the user, project and local CLAUDE.md instruction files when it runs as a subagent; managed policy files are kept. For agents that take everything they need from the delegation prompt. No effect on the main session agent.」即**不注入用户/项目/local 的 `CLAUDE.md` 及常驻规则文件**——官方明确说明适用于「一切所需信息由派单 prompt 给齐的 agent」。本机 `~/.claude/rules/` 下有十几份常驻规则（改文件用 Edit、提交署名、文件名、PowerShell 引号等），对只读判据审核基本无关，形态 A/B 的普通子代理默认会带上它们，形态 C 可经此字段排除。
  - `model` frontmatter：官方 schema 说明为「Model override for this agent. Use `inherit` to match the spawning conversation.」，支持写模型别名（如 `sonnet`）或 `inherit`；`effort` 不写则沿用环境默认（`max`）。
  - agent `.md` 正文即子代理 system prompt（审核角色、防越层原则、返回格式契约常驻），主模型派单 prompt 可精简为几行参数（被审文档绝对路径、`criteria.md` 绝对路径、依据文档路径、阶段号）。`coding-workflow` 与设计技能只需写清调用时机与传参。
  - 自定义 agent 是否同样支持主模型用 `SendMessage` 唤醒复检：机制上子代理一致（预期支持），但本机未实测过插件 agent 的复检，若选形态 C 且复检依赖 `SendMessage`，落地前可做一次实测确认。
- **`coding-workflow/SKILL.md`**：
  - 第 165 行原文含「不新增流程节点，不新增审查技能（技术检查用 brainstorming 自带的 builder check，不另设环节或技能）」。无论选哪种形态，只要阶段 1/2 不再用 brainstorming builder check，第 165 行及括号都必须改写；若选形态 A（新增一门审核 skill），「不新增审查技能」半句同样直接冲突需删除改写。
  - 第 59、67、73 行流程图节点，第 166 行 `draft`/`frozen` 定义，第 167 行「不适用（阶段 1、2）」分支，第 172–173、183 行架构/高层技术检查条均引用「技术检查 / builder check」，需同步对齐（形态 A 改步骤名或执行方式；形态 C 写调用审核 agent；形态 B 写各设计技能审核步骤）。
  - `checks/verify.d/95-coding-workflow-skill.sh` grep 检查 `draft`、`frozen`、`needs-info`、`ready` 等状态字面值与五字段名——这些字符串必须保留。`frozen` 的含义仍由本票明确（阶段 1/2 现为「检查通过 + 用户批准」）。
  - `coding-workflow` 已用「全局设计」「全局设计阶段」指阶段 1、2（第 116、136、147、188、193 行）。
- **`architecture-design` 与 `high-level-design` 的 `SKILL.md`**：
  - 第 26 行「经 builder check 与用户批准、`Status` 走到 `frozen`」、第 36 行末句「判据整条交给 builder check（见下）」、第 39 行「builder check 自带的判据是『能不能照着做』，这 14 条补上……」——阶段 1/2 若不再用 builder check 均需同步改写；第 36 行主模型按判据写与自检保留。
  - 第 37 行「只取问题清单」入口不跑 builder check（设计类决策票用）。
  - 第 39 行现写「builder check 指宿主流程规定的技术检查步骤」：脱离 `coding-workflow` 单独调设计技能写完整设计时，这句依赖外部流程；若改成本技能自明写审核方式（形态 B 或形态 C 的调用说明）则独立闭环，若依赖形态 A 的外部 skill 需说明缺该 skill 时的行为。
  - 第 47 行职责分界：架构管边界/模块划分/依赖方向/变化范围/技术与部署约束；高层管跨组件场景数据流/通信协议/持久化与事务边界；公开接口签名与输入输出、数据结构、模块内部算法与状态转换归 `detailed-design`。判据 13 即层级分界判据。
- **判据唯一持有方与测试项存量偏差（2026-12-26 脚本比对源 `criteria.md` 实测）**：
  - 架构 `criteria.md`、高层 `criteria.md` 各 14 条，详细 `criteria.md` 15 条，总则要求「不适用」给三列表格依据，部分条目「合格」规定文本形态与项目工作定义阈值。审核规则**不抄判据正文副本**，运行时按路径读取（形态 A/B/C 都能做到给子代理 `criteria.md` 绝对路径——设计技能加载时主模型已知其 base directory）。
  - `high-level-design` 两份 yaml 判官硬编码的 14 条判据原文已有 **7/14 条落后于源 `criteria.md`**（第 2、3、4、5、6、9、14 条）：`tp05-02-TC-10-hand_criteria_to_builder_check.yaml`（builder check 场景）和 `tp05-01-TC-9-provide_material_without_writing.yaml`（只取问题清单场景，不涉 builder check）。`architecture-design` 两份 yaml 0 条过期。
  - `detailed-design` 的 `tp05-01-TC-10` 与 `tp05-02-TC-11-hand_full_criteria_to_builder_check.yaml` 各有 **1/15 条判据原文过期**（阶段 3 范围，属票 01/02 联动）。
  - 各 yaml 绑定的 `TCOV` 注释、`TM` 场景分类，以及 `evals/coding-workflow-rules/cases/` 下 **7 条直接提及 builder check 的用例**，规则改动时需同步核对对应六份测评方案与测试项。
- **分发与版本客观后果（仅作代价说明，不作选型理由）**：
  - 形态 A：`plugin/skills/` 新增目录；`include.json` 需加该技能路径离线包才会带；版本号按新增功能抬中间位。
  - 形态 B：不加技能目录，`architecture-design`、`high-level-design` 已按整目录在 `include.json` 中，`references/` 下新文件随 `git archive` 自动进离线包；版本号按修改原有内容抬最后一位（同批与其它改动共用一个号）。
  - 形态 C：新增 `plugin/agents/` 目录；当前 `include.json` 未包含 `plugin/agents`，离线包要带上它需把对应路径加进 `include.json`；版本号属新增功能抬中间位还是按新入口抬，按 `CLAUDE.md` 规则判（新增插件级 agent 不在「新增技能、新增 hook、状态栏新增功能」三项明列内，「判不准抬最后」，落地前按规则定准）。
  - 若新增独立审核技能（形态 A），按流程需配 `evals/` 与六份测评方案；若只做插件 agent 或现有技能 checker，测评覆盖方式（现有技能测评、`coding-workflow-rules` 用例，或为 agent 单独配测）在子问题 7 一并定。

### 已确认的子决策（本会话逐轮与用户确认）

1. **两层共用同一套审核（用户已回 `OK` 确认）**：架构（阶段 1）与高层（阶段 2）**共用一个审核执行体和同一份审核规则**，不各做一套、也不在审核规则里写 `if 架构 / elif 高层` 分层硬编码分支。两层差异全部由调用方派单时通过参数传入：①被审文档绝对路径；②本层 `criteria.md` 绝对路径；③本层要对照的依据文档绝对路径清单（架构：需求 + 非功能；高层：需求 + 非功能 + 已冻结架构文档）；④代码根目录（可选，传了才查真实代码，如架构判据 11 核使用者名单）。判据 13（层级分界）一用两用：既查文档越界写下层内容，又作为「禁问边界表」——凡判据 13 划给下游层的内容，文档没写一律不报缺失，写进本层才报越界。已核对源 `criteria.md` 判据 13 原文，两层的「合格」列均已具体列出归下游的内容清单，足以直接充当禁问边界表。待定：这个共用的执行体用什么承载（自定义 agent / 独立 skill / 薄入口 skill + 自定义 agent），在下一子问题确认。

2. **承载形态：纯插件自定义审核 agent（用户已选「选项 2，不需要手工调用」确认）**：在 `plugin/agents/` 下新增**一个**共用的自定义审核 agent（对应上面第 1 条的共用执行体），**不新建薄 skill 或任何审核 skill、不提供 `/` 斜杠入口、不以用户手动调用为设计目标**。使用方式为由宿主流程内部主模型按 `subagent_type` 自动派发：在 `coding-workflow` 阶段 1/2 以及设计技能自身规定的审核环节，按该 agent 的注册名直接派单（传已确认的 4 项路径参数）。设计要点：`description` 与正文需写清它**只做判据符合性审核、不做 builder 式实施计划提问**，避免主模型把它当 builder check 用去提实施计划问题；在 `coding-workflow` 中由规定环节按流程调用（它与阶段 3 builder check 的分工边界由票 01/02 与本票共同对齐）。agent 英文 `name`、中文叫法、`model` 参数仍待后续逐题确认。落地代价（事实记录，非选型理由）：新增 `plugin/agents/` 文件；离线包 `include.json` 需加入对应 agent 路径才会随离线 zip 分发。插件 agent 机制已在真实 `claude -p` 会话中实测跑通，结果见下方第 4 条。

3. **通用判据核对器定位与命名（用户提出「是否还可以给其他判据使用，不单单本次的2个设计方案」，随后直接拍板英文名 `criteria-checker`）**：
   - **能力与调用分开**：这个自定义 agent 的能力是**通用判据核对**——传入哪份判据文件，就按哪份判据核对哪份被审文档，agent 自身**不写死只限架构/高层、不绑定固定条数（不写死 14 条）、不绑定固定条目名或编号（不写死第 13 条）**。「在流程的哪些环节调它」由各自的宿主流程规则决定，而不是靠把 agent 写窄来限制。`description` 写清它是「按传入判据文件逐条核对判据符合性的子代理」，不做 builder 式实施计划提问。
   - **已核实的可复用资产**：仓库现有三份判据文件同形制——`architecture-design/references/criteria.md`（14 条）、`high-level-design/references/criteria.md`（14 条）、`detailed-design/references/criteria.md`（15 条），均为「总则（合格或写不适用 + 三列依据、判据不分档、项目工作定义阈值）+ `### N. 条目名` + `- 要回答：` + `- 合格：`」。传 `detailed-design/references/criteria.md` 给它就能直接核对详细设计 15 条判据（**阶段 3 要不要调它、如何与 builder check 分工归票 01 第 6 问与票 02 第 2 问决定；票 06 确认此 agent 在能力上可直接复用，并在票 01/02 里补充这一现成候选**）。
   - 另查 `nonfunctional-requirements/references/checklist.md` 是「问题清单」（`##` 分组列问题、要求答案落成「必须/禁止+数字」），不是 `要回答/合格` 判据形制；通用契约不硬兼容提问清单（不往里塞格式分支），聚焦判据文件（条目 + 要回答/合格要求）。
   - **泛化后的核对规则要点**：
     1. 运行时读取调用方传入的判据文件全文（总则与全部条目），严格按其中的「要回答」「合格」与总则判符合性；**不自行添加判据文件没有的检查项或改进建议**。
     2. 「判据 13 两用」泛化为**不写死编号的通用边界规则**：判据文件里凡明确划分层级/范围边界、指明「归其它层/不属于本条范围」的条款，同时作为判断其它条目「缺漏」的边界——边界外（归其它层/其它文档）的内容被审文档没写**不算缺失、不得提问题**；只有判据要求本层写而未写、或本层写了判据禁止写的越界内容，才报不符合。按此规则，判据文件自身的「不适用」总则（如须写三列表格依据）照文件原文核对，不自行发明。
     3. 输入参数保持通用 4 项：①被审文档绝对路径；②判据文件绝对路径；③对照依据文档绝对路径清单；④代码根目录（可选，传了才查代码事实，用 Grep/Read 定点查）。调用方按需给路径即可。
   - **已拍板的命名与指代方式**：英文 `name: criteria-checker`（文件 `plugin/agents/criteria-checker.md`，frontmatter `name: criteria-checker`）。**用户明确：不要新造术语（如「判据核对子代理」），规则正文里直接用 agent 名字 `criteria-checker` 或路径指代它**；也不新造中文步骤名替换「技术检查」，`coding-workflow` 步骤统称沿用原文已有的「技术检查」。普通描述时可写「判据核对」，但不作为正式术语名使用。
4. **机制实测验证已完成（2026-12-26 真实运行验证，非仅静态推断）**：在仓库 `.tmp/` 下建隔离插件骨架（`plugin.json` 用测试唯一名 `cc-checker-probe` 避免与本机已启用 `shared-skills` 冲突，`agents/criteria-checker.md` 配 `tools: Read, Grep, Glob`、`model: sonnet`、`omitClaudeMd: true`），用 `claude -p --plugin-dir ... --permission-mode bypassPermissions` 在仓库根目录起真实会话，走完「派首轮核对 → 主模型改文档 → `SendMessage` 复检」，并解析落盘 session 与子代理 jsonl 取证。证据完整存档在 [criteria-checker-verify.json](../context/criteria-checker-verify.json)，`.tmp` 测试目录已清理、`plugin/` 零改动。实测结论：
   - **插件 `agents/` 受支持且可正常派发**：主模型在可用列表里找到并按 `subagent_type: "cc-checker-probe:criteria-checker"` 成功派出（格式确认为 `<插件名>:<agent名>`）；放到正式插件 `shared-skills` 下对应 `subagent_type` 为 **`shared-skills:criteria-checker`**（落地时按运行时可用列表核对一次即可）。
   - **`tools: Read, Grep, Glob` 硬锁真生效**：子代理实际工具列表只有 `Read, Grep, Glob`，两轮共 4 次工具调用全部是 `Read`（首轮 3 次、复检 1 次），Bash 不在可调工具列表中、无法调用。
   - **`omitClaudeMd: true` 真生效**：子代理 jsonl（112,592 字节）全文搜不到项目 `CLAUDE.md` 特征文字（「要抬版本号」）和用户规则特征文字（「不用 emoji」），而主会话是在带项目 `CLAUDE.md` 的仓库根目录启动的。
   - **`model: sonnet` frontmatter 生效**：调用方 `Agent` 工具未传 `model` 参数（`model=None`）时，子代理每条 assistant 消息实际模型均为 `claude-sonnet-5`。
   - **`SendMessage` 唤醒复检可用**：`SendMessage`（`to: <agentId>`）返回 `success: true`，唤醒同一个 `agentId` 在同一子代理 jsonl 里继续跑，收到标准协调者消息头；复检耗时 **5.53s**、回固定通过字样 `判据核对通过`。
   - **核对规则与返回契约有效（小样本探针）**：3 条测试判据 + 故意漏写判据 1「依赖方向」样本，首轮 **19.59s**、3 次 Read、回复 **290 字**（含两行探针自报），准确报出判据 1 不符，且**没有误报**判据 3 划给下游的「参数类型未写」；复检严格重读被审文档后回固定字样。
   - 诚实边界：探针样本很小（2 个模块、3 条判据），19.59s 不能外推为真实 14 条判据长文档的耗时指标；以上验证的是**机制可用性与契约可执行性**，全部通过。

5. **原位替换、触发与豁免、不新造术语指代、不动测评（用户已逐项回 OK / 明确指令）**：
   - **原位替换（步骤仍叫原文已有的「技术检查」，不新造步骤名）**：在 `coding-workflow` 中，阶段 1、2 技术检查的位置（`domain-modeling` 之后、用户批准前）、`draft`/`frozen` 双条件与退回重走规则（第 166、172 行原文不动）、不适用免审（第 167 行 `plan.md` 判不适用则不跑，用户确认后 `draft → frozen`）、用户批准环节全部原样不动（不夹带票 05 的批准次数议题）。单独调 `architecture-design`/`high-level-design`「完整设计」入口时也派 `criteria-checker` 核对后交用户批准 `frozen`；第 37 行「只取问题清单」入口不派（该入口后由票 01 定为整个删除，见票 01 已确认子决策 2）。改后复检规则另题定。
   - **指代不造新术语**：正文提到这个执行者一律直接写 `criteria-checker`（首次出现写明插件内置 agent，文件 `plugin/agents/criteria-checker.md`、调用 `subagent_type: "shared-skills:criteria-checker"`，落地核对注册名）；**禁用「判据核对子代理」这类自造中文别名**；步骤名沿用已有「技术检查」。
   - **`coding-workflow` 正文改动点（不含第 165 行复检句，复检句待复检题定）**：①第 165 行按阶段写执行者：阶段 1、2 派 `criteria-checker` 按本层 `criteria.md` 核对（主模型给被审文档、`criteria.md`、依据文档路径与代码根目录），开发阶段保留现有 brainstorming builder check 原文；括号改为「不新增流程节点，不新增审查 skill：阶段 1、2 技术检查用 `criteria-checker`，开发阶段用 brainstorming builder check」；②流程图第 59、67 行 `builder check` 直接改为 `criteria-checker`（与第 73 行 `builder check` 对称、直接见执行者）；③第 167 行末尾「不派 builder check」改为「不派 `criteria-checker` 或 builder check」；④`architecture-design` 与 `high-level-design` 的 `SKILL.md` 第 26、36 行「经 builder check」改为「经 `criteria-checker` 检查」，第 39 行改为两句：`criteria-checker` 直接按路径读取 `references/criteria.md` 核对 + 保留「若需把判据交给 builder check 或外部检查作额外输入，按条目名整条原样给出、不改格式、不删减」的原格式导出说明（保住 2 条 `hand_criteria_to_builder_check.yaml` 的正文依据），去掉「自带判据是能不能照着做」解释；第 37 行不动。`language-idioms` 第 56、64、178 行写时按需参考原文不动。
   - **本次不动测评**：用户确认第 4 条 OK，连同此前指令一并生效（已记入 map `Out of scope`，`TC-23`/`TC-24` 与存量过期判据原文本次均不改）。

6. **`language-idioms` 判据核对：方式 1（用户选 `1`，2026-12-26 确认）**：
   - **触发由客观条件 + 流程规则决定，不由作者圈定范围**：项目目标语言在 `language-idioms/references/` 有对应判据文件（如 Erlang → `erlang.md`）时，流程规则（`coding-workflow` 与两门设计技能的检查条款）要求**必须**把该文件随本层 `criteria.md` 一起传入判据文件清单，由 `criteria-checker` **全量独立逐条核**；目标语言没有对应判据文件（如当前 Python 项目无 `python.md`）时不传、不核。**不采用「主模型派单列明只核哪几条」或「只核被审文档里搜到的条目名引用」的方案**（用户否决：作者不能限定裁判的核对范围）。
   - **`erlang.md` 原文不改一字**（保住现有 27 条 `language-idioms` 测评，尤其 `TC-12 deliver_all_criteria` 判官硬编码旧版全文做逐项比对）。
   - **`criteria-checker` 通用规则增加「三档判据格式参考文件」的核对规则**（`erlang.md` 实际 34 条：第一档 A 24 条、第一档 B 5 条、第二档 3 条、第三档 2 条，格式为 `### 条目名` + `事实/判据/后果` + 档位分组）：
     - 全量读 34 条，逐条独立判合格/不合格/不适用，不依赖文档有没有写条目名、不依赖主模型声明；
     - 档位规则按文件自身分组语义：第一档 A（会出错/丢数据）违反即不合格；第一档 B（性能退化）与第二档（默认做法）允许偏离，但文档须给对应理由（实测依据 / 充分理由），无理由才报；第三档（设计时考虑，如 hibernate）仅为建议，未采用不算问题，只有文档声称遵循却写反才报；
     - 纯代码语法 / API 调用级条目（guard 写法、`++` 结合性、`try` 尾调用、`maybe` 等）对架构/高层这类非代码设计文档直接判不适用、快速跳过不展开推演，不要求设计文档补写代码语法；
     - 只有当文档写到该语言机制相关的设计决定（如跨进程消息传匿名 fun、瞬时进程建共享 ETS 表、跨节点大量 link/monitor、超 49 天 receive 超时、消息优先级）且与对应条目判据冲突且档位不允许偏离时才报不符合；改法要点写设计层面的方向（如「改为不跨进程传递闭包的方案，具体函数写法归详细设计」），不逼本层写 `fun Mod:Fun/Arity` 等代码语法。

7. **`model` 参数（用户回「按你的建议」确认，2026-12-26）**：`plugin/agents/criteria-checker.md` frontmatter 固定 `model: sonnet`；派单规则（`coding-workflow` 与两门设计技能相关条款）写明「派 `criteria-checker` 时不传 `model` 参数，用它 frontmatter 固定的 `sonnet`；只有用户当次明确指定别的模型时，才在 `Agent` 调用里显式传 `model` 覆盖」，并注明「只固定传出的 `sonnet` 别名，不同机器的代理路由映射可能落到不同后端（本机实测映射到 `claude-sonnet-5`，环境变量 `CLAUDE_CODE_SUBAGENT_MODEL=haiku` 未影响 frontmatter 显式 `sonnet`）」。

8. **返回格式契约（用户回 `yes` 确认，2026-12-26，实测探针已验证 `claude-sonnet-5` 严格执行此格式）**：
   - 有不符合项时只输出 4 行块/条，条间空一行，不加开头说明与结尾总结：`判据：<编号与条目名>` / `位置：<小节标题或行号>` / `问题与依据：<一两句话>` / `改法要点：<一句话>`；**输出格式不设严重度字段**（「判据不分档」只出自 `criteria.md` 自己的总则，不是全局规则；各判据文件自身的档位——如 `language-idioms` 的三档——在判定阶段决定该条算不算不符合、能否凭理由豁免：第一档 A 违反即不符；第一档 B/第二档偏离须有对应理由，无理由才不符；第三档仅建议，未采用不算问题、自相矛盾才报；经档位判定通过的不会出现在输出里，报出的不符合项统一用这 4 行块、不另标严重度，档位依据写进「问题与依据」句内）；位置给小节标题或行号即可，不强制绝对行号；来自 `language-idioms` 三档判据文件的条目写 `判据：language-idioms <条目名>`。
   - 全部合格时只回一行固定字样 **`判据核对通过`**（无句号、无其它字）。
   - 禁令：不写核对过程、不复述判据原文、不大段摘抄文档原文、不逐条给合格判据写理由、不加合格总结、不列 `language-idioms` 判不适用的条目。
   - 复检同一套格式：通过只回 `判据核对通过`；仍有不符合项按 4 行块只列未满足项，不重复列已改好的条目。

9. **分支路由写进 `criteria-checker.md` 正文（用户指示「遇到分级的怎么判，做好分支路由」，2026-12-26 确认）**：`plugin/agents/criteria-checker.md` 正文必须先识别传入判据文件的形制、再按形制走对应分支，把「遇到分级怎么判」写成显式分支，不混成一句笼统规则：
   - **分支 A：带档位分组的判据文件**（判据文件把条目分在档位标题下，如 `language-idioms/references/*.md` 的「第一档 A / 第一档 B / 第二档 / 第三档」分组）→ 逐条按所属档判：第一档 A 违反即不符合；第一档 B / 第二档允许凭对应理由（实测依据 / 充分理由）偏离，无对应理由才报；第三档仅建议，未采用不算问题，只有文档自称遵循却写反才报；纯代码语法 / API 调用级条目对非代码设计文档快速判不适用、不列入输出；报出的不符合项不标严重度，档位依据写进「问题与依据」。档位含义与例外表述运行时从传入文件的分组标题和条目判据句读取，不写死 Erlang 条目名与条数。
   - **分支 B：无档位的条目形制**（总则 + 编号条目「要回答 / 合格」，如三份设计 `criteria.md`）→ 按该文件总则与条目逐条判符合性；「不适用」按该文件总则（如写三列依据表格）核对；不外加条目或检查项。
   - **两分支共用的通用规则**：层级 / 范围边界条款两用（本层写了判据禁止的才报越界；边界外归下游层的内容没写不算缺失、不报）；只按传入判据文件判。
   - **形制之外的输入**（既非档位分组、也非「总则 + 条目」形制的文件，如问题清单）→ 不硬套、不猜判，如实回一行「判据文件格式不支持核对」并停下；不自行把判据文件改写成别的格式。
   - 以上分支路由全部落在 `criteria-checker.md` 正文（子代理 system prompt）；宿主正文只负责派单传路径参数与接收结果，不写判定规则。

### 文件归属约定（2026-12-26 与用户确认）
- **落在 `plugin/agents/criteria-checker.md` 正文（子代理 system prompt）**：frontmatter（`name`、`description`、`tools: Read, Grep, Glob`、`model: sonnet`、`omitClaudeMd: true`）；输入参数与缺失处理；通用核对规则（按传入判据文件逐条核、不加项、边界两用、不适用总则）；**按判据文件形制的分支路由**（分支 A 带档位分组 → 各档判定规则；分支 B 无档条目形制 → 总则 + 条目；形制不符 → 如实回报不支持；不写死 Erlang 条目名/条数）；4 行块与固定字样 `判据核对通过` 等返回格式契约及复检时的核对限定。
- **落在宿主正文（`coding-workflow` 与两门设计技能）**：何时派与豁免、`frozen` 门槛、`subagent_type: "shared-skills:criteria-checker"`、不传 `model` 参数、传哪些路径参数（目标语言有 `language-idioms` 判据文件时必须一并传）、主模型收到回复后的分拣与复检动作（待复检子问题定）。
- **不得写死**：agent 正文不写 Erlang 34 条判据、不写死条目名与条数。

10. **主模型分拣与改后复检（用户 2026-12-26 定：可反复唤醒同一个 agent 复核，不限制次数）**：
    - **分拣**：主模型收到 `criteria-checker` 回复后逐条核实，不盲改。确属违反判据的，按「改法要点」或等价改法改；经核实属误报、越层（判据 13 等边界条款之外）或可自决事项的意见，不改；误报与越层的不改项在向用户交代时写明不采纳及依据；能按判据和依据定的事项本轮定掉，不追问用户；不新建审查报告文件、不建 `reviews/` 目录（沿用 `coding-workflow` 第 165 行原文）。
    - **复检**：每轮修改完用 `SendMessage` 唤醒**同一个** `criteria-checker`（同一 agentId）做复检，消息里告知本轮改动处；**可反复进行，不限制次数**，直到回 `判据核对通过`。复检只重读改动处与直接牵动处，不重开首轮全量核对；复检沿用同一套输出格式（4 行块只列未满足项、不重复列已改好的条目；通过只回 `判据核对通过`）。若复检仍报的条目经主模型核实确属误报或越层，按分拣规则不改、在向用户交代中写明不采纳及依据，不因该条反复改文档或无限复检。`criteria-checker` 回 `判据核对通过` 是「技术检查通过」的判定依据（`frozen` 双条件之一，第 166 行原文不动）。
    - **落在 `criteria-checker.md` 正文的复检限定**：收到复检消息时，只重读消息指明的改动处与直接牵动处，按同一套返回格式回复，不重开首轮全量核对。
    - **`coding-workflow` 第 165 行阶段 1、2 的复检句写法**：「阶段 1、2 修完用 `SendMessage` 唤醒同一个 `criteria-checker` 复检（告知本轮改动处），可反复进行、不限次数，直到回 `判据核对通过`；复检只核改动处与直接牵动处。」开发阶段那句仍按票 01/05 后续结论对齐。

### 待定的子问题

（无；全部子问题已确认。）

## Answer

阶段 1/2 设计审核形态与契约已全部确认，要点：

1. **承载形态**：纯插件自定义 agent，文件 `plugin/agents/criteria-checker.md`（`name: criteria-checker`，`subagent_type: "shared-skills:criteria-checker"`，`tools: Read, Grep, Glob`，`model: sonnet`，`omitClaudeMd: true`）。不建薄 skill、不提供 `/` 入口、不新造中文术语别名，正文直接写 `criteria-checker`；步骤名沿用原文已有的「技术检查」。
2. **定位与输入**：通用判据核对器，不写死架构/高层、不写死条数或编号、不写死 Erlang 条目。由调用方传 4 项路径参数：被审文档、本层判据文件（含目标语言对应的 `language-idioms/references/*.md`）、对照依据文档清单、代码根目录（可选）。
3. **判据形制分支路由**（写在 `criteria-checker.md` 正文）：分支 A 带档位分组（第一档 A 违反即报；第一档 B/第二档无对应理由才报；第三档仅建议；纯代码语法级条目对非代码设计文档快速判不适用、不列；不标严重度、档位依据写进「问题与依据」）；分支 B 无档条目形制（按总则与「要回答/合格」逐条判，不适用按总则表格核对）；两分支共用边界条款两用规则；形制之外（如问题清单）如实回一行「判据文件格式不支持核对」并停下。
4. **原位替换与触发**：`coding-workflow` 阶段 1、2 的技术检查（`domain-modeling` 后、用户批准前）由 builder check 原位换为 `criteria-checker`；`frozen` 双条件、不适用豁免（`plan.md` 判不适用不派）、用户批准环节不动；单独调两门设计技能完整设计也派；第 37 行「只取问题清单」入口不派（后由票 01 定为整个删除）。`coding-workflow` 第 165 行、第 59/67/167 行及两门设计 `SKILL.md` 第 26/36/39 行的改动点见已确认第 5 条。
5. **`language-idioms`**：方式 1——目标语言有对应判据文件时随本层 `criteria.md` 一并传入由 `criteria-checker` 全量独立逐条核（34 条，三档规则见分支 A）；无对应文件不传不核；`erlang.md` 原文不改。不采用派单列明或搜条目名的限定范围方案。
6. **`model`**：frontmatter 固定 `model: sonnet`；派单不传 `model`，仅用户当次明确指定时显式覆盖。
7. **返回格式**：不符合项统一 4 行块（`判据`/`位置`/`问题与依据`/`改法要点`），不设严重度字段；全部合格只回 `判据核对通过`；不写过程、不复述判据原文、不总结合格项、不列判不适用的 `language-idioms` 条目。
8. **分拣与复检**：主模型逐条核实不盲改（误报/越层不改并交代依据）；每轮改完用 `SendMessage` 唤醒同一个 `criteria-checker` 复检，**可反复进行、不限制次数**直至 `判据核对通过`；复检只核改动处与直接牵动处，沿用同一格式只列未满足项。
9. **文件归属**：判定规则、分支路由、返回格式与复检限定义务全部落在 `criteria-checker.md` 正文；触发、豁免、`subagent_type`、传参、分拣与复检动作落在 `coding-workflow` 与两门设计技能正文。
10. **边界**：本次不动测评（不改 `evals/`、六份测评方案、不修存量过期判据原文；`TC-23`/`TC-24` 与旧断言冲突列 Out of scope）；`include.json` 需加 `plugin/agents/criteria-checker.md` 路径；版本号按 `CLAUDE.md` 规则在落地时定。

细节见本票「已确认的子决策」1–10 与「文件归属约定」。
