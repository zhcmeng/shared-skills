# 把 coding-workflow 规则改成仅用户调用的技能，并带上 effort 模板

Type: grilling
Status: resolved

## Question

`.claude/rules/coding-workflow-trigger.md` 与 `.claude/rules/coding-workflow.md` 现在是常驻规则：前者每会话注入，后者按 `paths` 在读写 `.scratch/` 时加载。同时 `plugin/commands/coding-workflow.md` 提供 `/coding-workflow` 命令。

要定的事：

1. 这两条规则改成技能后，由谁调用——模型按 description 自行调用，还是只由用户手工调用？
2. 两条规则怎么并进技能；`plugin/rules/` 与 `.claude/rules/` 下的两份文件留不留。
3. `plugin/commands/coding-workflow.md` 还需不需要。
4. effort 模板（`.scratch/<effort>/` 各文档的骨架）放哪；`plan.md` 阶段小节的格式现在只写在票 08 里，使用者拿不到票 08。
5. 规则同步链（`checks/verify.d/25-rules-sync.sh` 的双副本列表、README 常驻规则表与条数、离线包白名单、两份插件描述）跟不跟着改。
6. 现有规则评测（39 条用例，夹具内嵌规则全文）什么时候重做。

## Answer

2026-12-14 用户定：

1. **只由用户手工调用。** 新技能 `coding-workflow` 的 `SKILL.md` frontmatter 加 `disable-model-invocation: true`，只有用户输入 `/coding-workflow` 才能触发，模型与其它技能都够不到。本仓库已有先例：`plugin/skills/commit/SKILL.md`。
2. **两条规则合成一门技能正文，两份规则文件删掉。** 入口那几行放在正文开头。留着规则文件就还是常驻加载，等于没改。
3. **`plugin/commands/coding-workflow.md` 去掉。** 技能本身能用 `/coding-workflow` 调用。
4. **模板放 `plugin/skills/coding-workflow/templates/`**，`plan.md` 阶段小节的格式（类型加四项）写进技能正文；校验模块盯技能正文与模板目录。票 08 留作本仓库的历史记录。
5. **规则同步链跟着改**：双副本列表、README 常驻规则表与条数、离线包白名单、两份插件描述里的条数。
6. **测评最后统一做**：全部改完后统一测评；夹具怎么装技能、39 条判据怎么改，到测评阶段再处理。
7. **与六门编码指导技能保持两层**：`coding-workflow` 只管流程与产物落点，六门各自管模板与判据。仅用户调用的技能可以调用模型可调用的技能，这条链可行；它调不到 `wayfinder`，与「wayfinder 由用户输入」一致。
8. **版本号**：新增技能，抬中间那位，两处一致。

连带的既有决策变化：票 14、票 15 定的「写进 `coding-workflow.md` 两份副本并同步全部内嵌副本」改为写进技能正文；内嵌副本不再同步。

### 2026-12-14 订正：模板的位置与范围

第 4 条当天被用户订正，上面原条目保留。订正后的结论：

1. **模板放 `plugin/skills/coding-workflow/references/`**，与其它技能的模板同一位置，不另建 `templates/` 目录。
2. **只放 `plan.md` 一份骨架。** 其余产物的格式由对应技能给出，不重复建：`map.md` 与 `issues/` 归 wayfinder，`glossary.md` 归 domain-modeling，`requirements.md`、`nonfunctional-requirements.md`、`architecture-design.md`、`high-level-design.md` 各有技能自己的模板，`stages/stage-design-N.md` 归 brainstorming 与 detailed-design，`stages/stage-plan-N.md` 归 writing-plans。
3. 校验模块盯技能正文与 `references/plan.md`。
