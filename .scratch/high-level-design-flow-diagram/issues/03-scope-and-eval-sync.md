# 改动范围与评测同步

Type: grilling
Status: resolved
Blocked by: （无）

## Question

这次改动改哪些文件、同步到什么程度：

- 只改 `plugin/skills/high-level-design/` 的模板与判据，还是同时改 `SKILL.md`；
- `evals/high-level-design/` 的用例、夹具与测试设计文档是否同步改（其中引用了步骤表五列与时序图参与方要求的文字）；
- 这次是否做测评、是否建测评阶段；
- 是否改 `checks/` 下的校验脚本。

## Answer

用户定下（2026-12-23）：

- **同时改 `SKILL.md`，只改第 36 行那一句**：把「适用的正式内容才按「合格」里写明的表格与图给出；照已有草稿整理时草稿整栏没有给出内容的，写明缺什么即可，也不用表格；」改成指向模板的说法。用语示例：「适用的正式内容才按「合格」写明的要求、照模板的栏目形态给出；照已有草稿整理时草稿整栏没有给出内容的，写明缺什么即可，也不用按模板的栏目形态写；」。具体措辞到开发阶段定；`SKILL.md` 其余不动。形态的规定只在模板一处：模板开头总则与各栏骨架、判据 3、4 的「合格」同步改，两边保持一致。这次改的技能文件是 `plugin/skills/high-level-design/SKILL.md`（这一句）、`plugin/skills/high-level-design/references/criteria.md`、`plugin/skills/high-level-design/references/high-level-design-template.md`。
- **这次不动 `evals/high-level-design/`**（用户：先不改）：测试设计文档（`Decision Basis.md`、`Test Case Specification.md`、`Test Data Requirements.md`、`Test Model Specification.md` 里 36 处旧形态说法）、8 条用例里写死的旧形态（`tp01-01`、`tp01-02`、`tp01-03`、`tp02-03`、`tp02-04`、`tp02-05`、`tp05-01`、`tp05-02`）与夹具 `tp01-02-TC-6` 的 `criteria-answers.md` 里 1 处引用都不改，列为范围外；旧评测与新形态暂时对不上。
- **这次不建测评阶段、不跑测**：评测材料没改，跑测说明不了新形态对不对。
- **不改 `checks/` 下的校验脚本**：现有脚本不查这次要改的内容（`95-coding-workflow-skill.sh` 只查 coding-workflow 正文里有没有 `high-level-design.md` 这个文件名）。交付前跑 `bash checks/verify.sh` 通过即可。
- 交付前按仓库约定，把 `plugin/.claude-plugin/plugin.json` 与 `.claude-plugin/marketplace.json` 的版本号一起抬最后一位，两处一致。
