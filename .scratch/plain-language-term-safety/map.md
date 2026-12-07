## Destination

修订 `shared-skills:plain-language`（`plugin/skills/plain-language/rules.md` 与 `SKILL.md`），并补一批回归评测用例，使它在模型、API、基础设施这类技术文档里不再误改行业术语、不删原文信息、不新增原文没有的判断、改叫法时全文统一。改完按仓库规则跑检查与 3 遍评测，全部通过。

## Notes

- 领域：Agent Skill 的写作约束与事后改写；评测用 skill-up。
- 每个会话先读：`plugin/skills/plain-language/SKILL.md`、`plugin/skills/plain-language/rules.md`、`evals/plain-language/eval.yaml`、`evals/plain-language/test-case-design/` 下现有的设计文档、README 的「维护」与「常驻规则」两节。
- 流程按 `.claude/rules/coding-workflow.md`：每个阶段先 `superpowers:brainstorming`，设计获批后 `superpowers:writing-plans`，产物放 `.scratch/plain-language-term-safety/stages/`。
- 评测用例的设计走 `shared-skills:test-case-design`；跑测走 `skill-up`，按 `.claude/rules/skill-up-run-pass-criteria.md` 跑 3 遍、每条用例每条判据都成立才算通过。
- 改动只落在 `plugin/` 与 `evals/`。`C:\Study\work` 的业务文档不动。
- 改 `rules.md` 会动到 SessionStart 注入，跑 `bash checks/verify.sh session-start`；动 `evals/` 或 `plugin/skills/` 跑 `bash checks/verify.sh test-case-design`；抬版本号跑 `bash checks/verify.sh version-consistency`。
- 交付前抬版本号：`plugin/.claude-plugin/plugin.json` 与仓库根 `.claude-plugin/marketplace.json` 一起抬最后那位（这次是对原有内容的修改）。

## Decisions so far

<!-- 以下决定在画图这一轮的问答里定下，没有对应的 ticket 文件。 -->

- 目标与范围：只修技能与评测材料，不改 `C:\Study\work` 的业务文档。
- 诊断结论：16 条误伤候选里 11 条是规则没覆盖，5 条是模型没遵守已写明的规则。四个缺口是——中文行业术语不在「照原样写」清单里；改文件模式没写「信息不增不减」；没有「改叫法时全文统一」的要求；没有「拿不准时保留」的兜底。
- 新约束的落点：术语保护判据、拿不准时保留、信息不增不减、改叫法时全文统一，四条都写进 `rules.md`（每个会话开头注入，写作与改文件共用）。`SKILL.md` 补两处——「信息不增不减」从「重说」一节提到两种用法共用；改文件后加一份自检清单。
- 术语保护怎么写：写判据加少量示例，不做枚举；拿不准时保留原词、只补中文解释。
- 评测夹具：合成样本，取材于这次的真实误伤词，不用另一个仓库的文档片段。
- 通过线：新用例一律 `pass_threshold: 1.0`；现有 TC-1 也改成 1.0。
- 事实：`rules.md` 是规则的唯一来源，没有副本（README「维护」一节）；`plugin/rules/` 下二十条常驻规则里没有它的拷贝。

## Not yet specified

- 四条新约束的具体措辞与示例：哪些词算行业通用术语、要不要写反例、「补中文解释」算不算「增」、自检清单有哪几项。要等阶段 1 的 brainstorming 定。
- 新用例放运行一（装技能）还是也放运行二（不装技能、只靠注入）。取决于阶段 1 的判据写成什么样。
- 评测跑测若新用例或 TC-1 在 3 遍里不过，是判据卡了附带动作还是技能真有问题。要看到跑测结果才能定。

## Out of scope

- 修 `C:\Study\work` 里被改坏的《模型-同名模型的实质差异》：那是另一个仓库的业务文档，本次只修技能。
- 给其他技能（如 `translate-docs`）加同样的术语保护：目的地只到 plain-language。
