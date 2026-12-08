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
- 阶段 1 已完成：四条约束写进 `rules.md` 与 `SKILL.md`，自检清单七项；独立复核的 5 条 Important 与 8 条 Minor 全部修掉。设计与计划见 `stages/stage-design-1.md`、`stages/stage-plan-1.md`。
- 2026-12-08 判据口径：**除了「照原样写」那八类之外，接受比原文解释得更清楚、更通俗易懂的改动**。判据不再把「换了措辞但意思更好懂」判成硬凑；保留清单里的东西（行业术语、代码标识符、路径、命令名、产品名、公认缩写、已定义的术语、日常化直译词）仍然一律照贴，行业术语后面用括号补中文解释。
- 2026-12-08 规则最终形态：行业术语回到「照原样写」的八类里（`rules.md:18`）；第 20 行要求保留原词、后面用括号补中文解释，本来不用改的句子里也补。
- 2026-12-08 两个方向都要测：**越改越好**（原文可改进时，改清楚算对）与 **越改越差**（原文已经清楚时，重写算错）。现有 TC-5 的样本属于「可改进」，改成越改越好的那一份；另新增一条用例，样本写成已经清楚、再改只会变差，判「不许重写、要说没有需要改的地方」。

## Not yet specified

- 新用例放运行一（装技能）还是也放运行二（不装技能、只靠注入）。
- TC-5（没毛病时不硬凑）修正后 1 遍不过（36.4%）：要弄清是夹具问题（「盲区」在规则下算比喻，夹具却当它没毛病）还是规则问题（补中文解释那条让模型在没毛病时也想动手），再决定改夹具、改判据还是给补解释加前提。
- TC-2（85.7%）与 TC-3（75%）在 0.7 的通过线上算通过，但有判据没过：要不要把这两条的通过线也提到 1.0。
- 没有改动前的基线评测结果，TC-5 是不是这次改动引起的，无法从记录里证明。

## Out of scope

- 修 `C:\Study\work` 里被改坏的《模型-同名模型的实质差异》：那是另一个仓库的业务文档，本次只修技能。
- 给其他技能（如 `translate-docs`）加同样的术语保护：目的地只到 plain-language。
