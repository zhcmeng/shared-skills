# skill-up 的工具事实与 test-case-design 的设计知识归哪边

Type: grilling
Status: resolved
Blocked by: （无）

## Question

`test-case-design` 的 `references/评测方案/skill-up/方案说明.md` 里现在同时写着「skill-up 的工具事实与操作」（`TMP`/`TEMP`、超时 300、模型别名与凭据、调试跑与验收跑的命令、`user_simulator` 字段、`max_turns` 等）和「这些事实对测试设计的后果／设计约定」。同样的工具事实也写在 `skill-upper` 的 `runtime-behavior.md`、`run-discipline.md`、`eval-yaml.md`、`case-yaml.md` 里。要定：

1. 两类内容的归属规则：skill-up 的可执行事实是否只写在 `skill-upper` 的 `references/`，作为唯一出处，`test-case-design` 只留设计后果与设计约定并指向对应节？
2. `方案说明.md` 逐节怎么处理：哪些段落删掉、哪些改成引用（指向 `skill-upper` 的哪一节）、哪些属于设计约定要留（如「判官写 opus、被测写 sonnet」「超时的配额」「测试方式怎么选」）。
3. 「事实与后果」总表的维护方式：是否保留、依据指向 `skill-upper` 的哪份文件；skill-upper 改了事实之后怎样发现 `test-case-design` 要跟着改（同步约定）。

## Answer

用户 2026-12-20 改边界（订正 [两个技能的入口分工：正式测试设计与直接建评测用例怎么分界](01-entry-split.md)）：`test-case-design` 只出测评方案（六份，不认落地方式）；`skill-upper` 管落地方案（第七份）、落成、跑测、按跑测结果改被测技能；两侧接口是测评方案（六份），单向交接。

据此，本票的归属定为：

1. **可执行事实与设计后果都归 `skill-upper`。** `skill-upper` 的 `references/` 是 skill-up 与 Claude Code 相关事实的唯一出处；方案相关的设计后果与约定（钩子不生效 → 靠钩子的用例跑不了原样；判官 opus、被测 sonnet；超时配额 300；测试方式怎么选；判据与无关动作；环境与路径的跑测摆法；「跑不了原样」怎么写）也归 `skill-upper`，放在它自己的 `references/` 里、只在本技能内部指向。
2. **从 `test-case-design` 迁出的内容**：`references/评测方案/skill-up/方案说明.md` 整份、`references/harness/claude-code/说明.md`、`references/评测方案/skill-up/prepare-local.sh`；与落地方案绑定的契约与检查：`references/实施方案规格说明.md`、`references/文档模板.md` 第十节、`references/文档示例.md` 第七节、`check_docs.py` 对第七份的那组检查、`scripts/check_landing.py`。逐件落点与改法由「辅助脚本与平台说明放在哪一侧」「设计文档交给落成的接口：怎么读、怎么回填、怎么对账」两张票细化。
3. **`test-case-design` 只留六份测评方案的通用设计知识**：技术文件、流程、覆盖率与完成准则、文档模板与示例（不含落地方案部分）、`check_docs.py` 对六份的检查；不再出现任何 skill-up 相关的词与指针。
4. **原「事实与后果」总表与两侧同步约定不再需要。** 两侧不再各留一份 skill-up 相关的设计后果，跨技能同步问题随之消失；`skill-upper` 内部把自己的设计约定与事实放在一处维护，指向本技能内的文件与节即可。
5. **编号管理抽成通用技能（用户定）**：取号（现 `issue_ids.py`）、文档内编号定义与引用检查、落成编号对账（现 `check_landing.py`）归一门新的通用编号管理技能，配置驱动，可给后续其他需要管理编号的地方使用；六份文档的契约检查（栏目、禁用词、枚举等）留在 `test-case-design`；落地方案的契约与其检查归 `skill-upper`。能力范围：编号系列配置（前缀、数字格式、定义处识别、检查规则）、发号（从盘上推号、空号不回收）、扫描定义与引用、校验（重复、悬空、连号、形制）、落成/成品对账（双向、部分落成、引用锚点）、按模板派生名字、机读输出与统一退出码；具体接口与格式到需求环节定。
