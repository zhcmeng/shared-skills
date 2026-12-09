# 落成路径检查补在哪一侧

Type: grilling
Status: claimed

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
