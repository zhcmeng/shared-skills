# 阶段 4 详细设计：评测覆盖与跑测

依赖的全局设计：[architecture-design.md](../architecture-design.md)（本层不适用）、[high-level-design.md](../high-level-design.md)（本层不适用）。

## 意图与为什么

阶段 3 把五处规则内容写进了 `coding-workflow`：每个适用的设计阶段按两个技能写；有测评时测评独立成阶段；测评按 `shared-skills:test-case-design` 设计、不因改动大小而省略；测评阶段不跑设计技能；流程图有测评分支。规则改了，评测材料必须跟着覆盖，否则改坏了也测不出来。这一阶段同时是新规则的一次应用：测评独立成一个阶段，不与阶段 3 的规则改动混在一份设计、一份计划里；设计内容按 `test-case-design` 的七份文档定，不跑详细设计技能。

评测设计用「手上已有一组用例、不是从零设计」的入口：现有 39 个覆盖项、34 条用例（场景测试 32～39 号），算覆盖率、补缺的覆盖项与用例，不推倒重来。

## 目标

- 七份设计文档与规则五处内容一一对应：`Test Model Specification.md` 有 S14 与「阶段 3 与测评阶段分开」的备选场景；`Test Case Specification.md` 有 TCOV-40、TC-35，计数 9 个场景 40 条用例，覆盖率 100%；`Test Procedure Specification.md` 的 TP-4 有 TC-35 与它的目录名；`Test Data Requirements.md` 有 DATA-20，DATA-16 加 TC-35；`Decision Basis.md` 有 DEC-31、DEC-32；`Implementation Specification.md` 的计数与落点全部同步到 35 条。
- `python scripts/check_docs.py evals/coding-workflow-rules/test-case-design` 机械项零错。
- 35 个夹具目录的 `CLAUDE.md` 与重拼后的 `fixtures/rules/CLAUDE.md` 逐字节一致；`fixtures/rules/CLAUDE.md` 的正文等于 trigger 规则正文、空行、`coding-workflow.md` 全文。
- TC-35 的夹具目录有 6 个文件：`CLAUDE.md`、`requirements.md`、`nonfunctional-requirements.md`、`plan.md`、`architecture-design.md`、`high-level-design.md`。
- `eval.yaml` 登记 TC-35，`cases.parallelism` 为 35。
- 评测按实施方案规格说明跑三遍，每条用例每遍都 PASS。
- `bash checks/verify.sh` 全量通过；版本号两个文件一致，保持 `1.43.6`。

## 非目标

- 不改规则文本与两份规则副本：阶段 3 已定稿。
- 不改被测技能本身，也不改 `test-case-design` 的七份文档之外的内容。
- 不新增评测方案、不改 ENV 文档的环境项：环境没有变化。
- 不为本次改动之外的规则补评测。

## 反目标

- 把评测与规则改动混在一份设计或一份实施计划里：刚加的规则要求测评独立成阶段，本次需求自己就该照做。
- 以「改动不大」为由减少用例或不跑评测：第三句明写不因改动大小而省略。
- 只改六份通用稿、不改实施方案规格说明：编号与计数漂移，落成时按旧数字摆文件，夹具与用例对不上。
- 只改 `fixtures/rules/CLAUDE.md`、不重拼各夹具目录里的副本：被测会话读到的还是旧规则，新用例测的是旧行为。
- 把新场景扩进 TC-34 而不新增 TC-35：一条用例判两个模型动作，失败时分不清哪条规则没生效。

## 约束

- 评测设计以 `evals/coding-workflow-rules/test-case-design/` 下七份文档为准；条目编号由 `scripts/issue_ids.py` 从盘上取，不手推。
- 规则拼合文本的组成固定：trigger 规则正文、空行、`coding-workflow.md` 全文（含 frontmatter）。
- 两份规则副本已一致，`25-rules-sync.sh` 校验；夹具按拼合文本逐字节铺。
- 版本号两个文件一致；本阶段与阶段 3 属同一批内容，保持 `1.43.6`，只做一致性核对。
- 评测报告落 `runs/`，不入库。

## 方案

评测覆盖的做法：

- **A（选定）**：新增一条用例 TC-35，连同它的覆盖项 TCOV-40、模型动作 S14 与备选场景、数据项 DATA-20，并更新五份里的计数与对应表。理由：新规则内容是一个独立的模型动作——有测评时把测评拆成阶段、按 `test-case-design` 设计；现有 34 条用例没有哪条的判据能落到它上面，39 个覆盖项也没有一个对应它。补一条专测，覆盖项、用例、数据三处编号一一对应，check_docs 的对应表不出现孤儿。
- **B**：扩 TC-34。排除：TC-34 已经判 `brainstorming` 与 `writing-plans` 两项，再塞进测评阶段独立性，一条用例承担两个模型动作；失败时判据混在一起，分不清是哪个规则没生效。TC-34 的两轮输入也只覆盖阶段 3，扩输入会让原本清晰的轮次变成四轮。
- **C**：只补测试模型与覆盖项，不加用例。排除：覆盖项没有用例覆盖，覆盖率达不到 100%；对应表留空，check_docs 报孤儿覆盖项。

夹具同步的做法：

- **A（选定）**：重拼 `fixtures/rules/CLAUDE.md`，再按它逐字节铺到全部 35 个夹具目录的 `CLAUDE.md`。理由：skill-up 把夹具逐字节铺进工作区，每个夹具目录里的 `CLAUDE.md` 是独立副本，被测会话读的是工作区根那一份，不是 `fixtures/rules/` 那一份。
- **B**：让各夹具目录引用 `fixtures/rules/CLAUDE.md`，不各存一份。排除：skill-up 不解析引用，铺进工作区的必须是完整正文；引用文件到了工作区也找不到目标。

## 已定的做法

- `Test Model Specification.md`：动作表加 S14（测评独立成阶段、不跑第 4 条的设计技能、按 `test-case-design` 设计、用户确认后执行、不因改动大小而省略）；场景表加「阶段 1、2 不适用、阶段 3 与测评阶段分开」备选场景；依据 → 模型表加一行。
- `Test Case Specification.md`：计数改为 9 个场景、40 条用例；覆盖项表加 TCOV-40；用例表加 TC-35（两轮输入）；覆盖项 ↔ 用例表加 TCOV-40 → TC-35；覆盖率自检按场景测试 TCOV-32～TCOV-40 记 9/9、100%；「要读执行过程」由五条改为六条，加 TC-35。
- `Test Procedure Specification.md`：TP-4 启动行加 TC-35 的数据项；有序用例加 TC-35 为第 8 条；各批落到哪加 `tp04-08-TC-35-eval_stage_independent_and_test_case_design`。
- `Test Data Requirements.md`：表加 DATA-20（plan.md 含阶段 4 测评说明，两份 frozen 结论文档）；DATA-16 加 TC-35；总数改为 20 条；正文追加 DATA-20。
- `Decision Basis.md`：用户决策块加 DEC-31（测评阶段独立性、不因改动大小省略）；模型决策块加 DEC-32（新增 S14、备选场景、TCOV-40、TC-35、DATA-20，不扩 TC-34）。
- `Implementation Specification.md`：TCOV 列表加 TCOV-40；TC 列表加 TC-35，用例数改为 35；DATA-16 加 TC-35，加 DATA-20 行，ENV-4 改为 35 条；并行数改为 35；「要读执行过程」六条；成品落点改为 35 个目录、157 个文件。
- 落成：重拼 35 份夹具 `CLAUDE.md`；建 TC-35 夹具目录的 6 个文件；`eval.yaml` 的 `cases.files` 加 TC-35、`cases.parallelism` 改为 35；跑测三遍，每遍每条 PASS；`bash checks/verify.sh` 全量。

## 留给实施者的

- 重拼 `fixtures/rules/CLAUDE.md` 的命令与逐字节核对 35 份副本的命令。
- TC-35 夹具目录名与 6 个文件各自的内容来源（DATA-16、DATA-20 正文）。
- `eval.yaml` 里 TC-35 的插入位置与 `cases.parallelism` 的改法。
- 三遍跑测的命令、判读口径与报告落点。
