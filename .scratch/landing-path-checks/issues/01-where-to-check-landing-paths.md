# 落成路径检查补在哪一侧

Type: grilling
Status: resolved

## Question

这次 32 条用例的 `context.repo_fixture` 按评测材料根写，skill-up 按 eval root 解析，跑测前没有检查拦住。要补一个机械检查，让这类路径在落成时或落成后就被抓住。要定三件事：

1. 检查放在哪一层：
   - `skill-up validate`（改 `C:/Study/skill-up` 的 Go 代码，落成时必跑）；
   - `test-case-design` 的 `check_landing.py`（只动 `shared-skills`，落成后对账时跑）；
   - 两边都做。
2. 检查哪些字段：全部按 eval root 解析的本地路径（`repo_fixture`、`skills[].path`、`judge.skills[].path`、`apply_diff`、`script_path`、`attachments`），还是只查这次点名的 `repo_fixture` 与 `skills[].path`。
3. 缺路径时怎么报：硬错误还是警告；报错写不写字段、所属用例或技能、原始值、解析后的绝对路径、eval root。

## Comments

- 2026-12-09 建票并认领。推荐做法：`skill-up validate` + 全部按 eval root 解析的字段 + 硬错误，错误里写明 eval root 与解析后的路径；替代做法是只改 `check_landing.py`。待用户定。
- 2026-12-10 用户定方向：先不做检查，从源头解决；编写测评一定经过 `shared-skills:test-case-design`，不会绕开，所以只改它。原问题 1 的答案即「先不做」，问题 2、3 随之作废。

## Answer

2026-12-10 用户定：先不做检查，从源头解决，源头只改 `shared-skills:test-case-design`。

1. **检查搁置。** `skill-up validate` 与 `check_landing.py` 都不加路径存在性检查；以后需要时另开 effort。
2. **源头落点：** `plugin/skills/test-case-design/references/评测方案/skill-up/方案说明.md`。它是写第七份「说明」块时逐条对照的事实表，只记 skill-up 对设计的后果，正好容纳路径基准这条事实。
3. **加第五条事实与后果**，标题「四条事实，四条后果」改「五条」：
   - 事实：相对路径的基准是运行时找到的 eval root——从 `eval.yaml` 所在目录往上找 `SKILL.md`；找不到就退到 `eval.yaml` 所在目录的**上一层**。评测材料根（`eval.yaml` 所在的那层）不一定是基准。
   - 后果：配置里所有本地路径按这一层算。评测材料摆放位置自定义时，第七份的「说明」块要写明本批的 eval root 是哪一层；落成时照它写，不照评测材料根写。
4. **不动的文档：** `skill-upper` 的参考文档（`eval-yaml.md`、`landing.md`、`runtime-behavior.md`）不改——落成的人不会绕开 `test-case-design` 直接照它写。
5. **落成：** 2026-12-10 已写进 `方案说明.md` 第一节事实表第五行，并加进表后的「落成前核对」。
