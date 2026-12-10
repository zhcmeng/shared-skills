# 地图：评测配置的模型栏与超时

Label: wayfinder:map

## Destination

`evals/` 下各评测的跑测配置按两条规定定稿。模型栏只写角色别名：判官写 `opus`、被测写 `sonnet`，两个别名解析到哪个模型由用户级 Claude Code 配置（cc-switch 在代理模式下写入的 `ANTHROPIC_DEFAULT_*_MODEL`）加组织级白名单决定，换模型只改用户级，不改 yaml。超时取半小时（1800 秒）。

## Notes

- 组织级：`C:\Program Files\ClaudeCode\managed-settings.json` 的 `availableModels`，`availableModelsMatch: exact`。2026-12-10 已加 `claude-opus-5`、`claude-sonnet-5`；用户随后手工移除了 `claude-opus-5-5`，不影响这两个别名。
- 用户级：`C:\Users\Administrator\.claude\settings.json` 的 `env`，由 cc-switch 在代理模式下写入。`opus` 解析到 `claude-opus-5`，`sonnet` 解析到 `claude-sonnet-5`。
- cc-switch 实际转给（由 `~/.cc-switch/cc-switch.db` 的 `proxy_request_logs` 核实，2026-12-10）：`claude-opus-5` → `glm-5.4`；`claude-sonnet-5` → `deepseek-flash`。直接请求 `glm-5.4` 会被转成 `deepseek-flash`。
- 别名解析规则：官方文档 `https://code.claude.com/docs/en/model-config` 的 Model aliases 与 Restrict model selection 两节。`--model` 写别名时按 `ANTHROPIC_DEFAULT_*_MODEL` 解析，再按组织级白名单校验；被拦时静默换成白名单内的回退模型，不报错。
- VS Code 插件里的 `claudeCode.environmentVariables` 已移除（2026-12-10），模型只由组织级 + 用户级两层控制。
- 本批评测：`evals/coding-workflow-rules/`（33 个 case、1 个 `eval.yaml`）；其余 9 个技能评测在 `evals/` 下。
- 跑测纪律：三遍全过；有单条失败先单独跑稳三次，再跑全量。出处 `C:\Study\skill-up\skills\skill-upper\references\run-discipline.md`。
- 任一遍有失败就停，不接着跑后面的遍（用户 2026-12-10 定）。每一遍单独一条命令：`skill-up run … --iteration 0 --output-dir <新目录>`，它接在已有遍数后面；前一遍没全过就不跑下一遍。`--iteration 3` 一条命令跑完三遍，中途不停，不用。
- `result.json` 的 `model_name` 与各条的 `judge_context.model` 只记配置里写的别名。别名有没有被白名单换掉，看会话记录里的模型名（`outputs/agent/run/*.jsonl`、`outputs/judge/run/*.jsonl`）与 cc-switch 的请求记录。
- r17、r18 两批的判官 yaml 写 `glm-5.4`，经 cc-switch 实际是 `deepseek-flash`，与被测同模型；这两批结果不作验收依据。
- 参考技能：test-case-design（说明块模板）、skill-upper（跑测纪律与 yaml 字段，只读）。
- 设计文档不记模型选用（用户 2026-12-10 定）：`evals/<评测材料名>/test-case-design/` 下的七份文档不写用哪个模型。模型名只出现在两处：落成时写进 yaml 的角色别名，跑完的 `result.json` 与 cc-switch 请求记录。
- 超时取 1800 秒，其余 9 个评测的超时先不动（用户 2026-12-10 定）。本批已经是 1800。
- **个人规则漏进评测会话（2026-12-10 已解决）**：到 r20 为止的跑测，被测会话与判官会话都带着本机 19 份个人规则——skill-up 的临时工作区建在系统临时目录下（在用户主目录里面），Claude Code 顺着工作区往上找 `.claude/rules/`，把主目录下的规则装了进来；`agent_home: temporary` 挡不住。堵法：运行目录放到 `C:\Study\skill-up-workspaces`，已写进本机 `~/.config/skill-up/config.yaml` 的 `env` 段（TMP/TEMP），并写进方案说明.md 第四节。经过与证据见 [跑测运行目录放到用户主目录和仓库之外](issues/09-run-dir-outside-home-and-repo.md)。

## Decisions so far

- [路线与两层配置](issues/01-route-and-two-layer-config.md)：路线甲；组织级白名单加两个别名指向的 ID；VS Code 插件里的模型配置移除，只留组织级 + 用户级两层。
- [范围与规则落点](issues/02-scope-and-rule-location.md)：`evals/` 全部评测改别名，本批优先；规则只写本仓库 test-case-design 的说明块模板，不写上游 skill-upper。
- [说明块模板写模型栏规则](issues/04-model-rule-in-design-template.md)：规则落点在 `references/评测方案/skill-up/方案说明.md` 第三节（用户纠正，不是 `文档模板.md`）；写四条：别名解析、禁同模型自评、白名单静默换模型、`ANTHROPIC_MODEL` 覆盖。原先的第五条（把实际用的模型写进第七份说明块）已删：模型选用不进设计文档。
- [跑测运行目录放到用户主目录和仓库之外](issues/09-run-dir-outside-home-and-repo.md)：TMP/TEMP 指向 `C:\Study\skill-up-workspaces`，已写进本机 skill-up 用户配置的 `env` 段；做法写进方案说明.md 第四节。探针实跑验证：会话记录里只剩工作区自己的 `CLAUDE.md`。
- [超时取半小时](issues/08-timeout-thirty-minutes.md)：规则写进方案说明.md 第五节——`cases.defaults.timeout_seconds` 写 1800（一条用例的总时间，超了记 ERROR），不用默认 300；本批已是 1800 不用改，其余 9 个评测保持原值。
- [本批改成别名并重跑三遍](issues/03-convert-this-batch-and-rerun.md)：33 个判官栏改 `opus`、被测 `sonnet`；TC-25、TC-32 各单跑三遍、全量 33 条三遍，全 PASS；会话记录核对被测全 `claude-sonnet-5`、判官全 `claude-opus-5`，无个人规则与仓库规则。TC-32 的 prompt 补了「先别动手」限定。作废批次：r18、r19、r20、r24、r26。
- [其他 9 个评测改成别名](issues/05-convert-remaining-evals.md)：106 个 case 的判官栏改 `opus`，`detailed-design`、`language-idioms` 的被测改 `sonnet`；9 个评测 `skill-up validate` 全过。按用户决定只 validate、没实跑。
- [阶段 7.1 完成记录里的模型更正](issues/06-correct-stage-7-1-run-record.md)：在 `.scratch/coding-guidance-skills/plan.md` 阶段 7.1 的「已知情况」里写清 r17/r18 判官实际是 `deepseek-flash`、验收批次用别名且实际模型取自会话记录、r16 的 `ANTHROPIC_MODEL` 来源、r28 之前带个人规则。设计文档不记模型选用。
- [阶段 7.1 收尾](issues/07-close-stage-7-1.md)：`check_docs.py`、`check_landing.py`、`verify.sh --changed` 全过；plan.md 登记阶段 7.1 已完成；版本 1.43.2；提交 `268bdf7` 已推送。`runs/` 与 `.tmp` 不入库、不删除。

## Not yet specified

（暂无。原先记在这里的「其他 9 个评测怎么改」已经写进 [其他 9 个评测改成别名](issues/05-convert-remaining-evals.md)，等本批那张票结了再定。）

## Out of scope

- 改上游 `C:\Study\skill-up` 的 skill-upper 参考文档（用户 2026-12-10 定：只写本仓库）。
- `fable`、`haiku` 两个别名的白名单问题（不在评测配置范围内）。
- 改 VS Code 插件配置（已移除，不再用它控制模型）。
