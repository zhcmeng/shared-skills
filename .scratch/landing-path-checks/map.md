# 地图：落成路径检查

Label: wayfinder:map

## Destination

把「路径按哪一层算、能写成什么样」写进 `test-case-design` 的落成文档：落成的人照第七份写，不用试错。机械检查本次不做。

## Notes

- 范围只到 `test-case-design` 的落成文档：改 `references/评测方案/skill-up/方案说明.md` 的事实表（基准与绝对路径两条），要求第七份写明本批 eval root 与外部文件来源。`skill-up validate`、`skill-upper` 的参考文档、`check_landing.py` 都不动。
- 依据：`skill-upper/references/runtime-behavior.md` 的 Path resolution 一节；`C:/Study/skill-up` 的 `internal/config/loader.go`（`FindSkillDir`）。
- 用户编写测评一定经过 `shared-skills:test-case-design`，不会绕开。
- 本会话不动正在跑的评测批次：`evals/coding-workflow-rules/` 与 `.scratch/coding-guidance-skills/`。
- 报错要能直接指出写错的是哪一层（这条交给文档做到，不交给检查）。

## Decisions so far

<!-- 已解决的决策，一行一张票的摘要，链接到票 -->

- [落成路径检查补在哪一侧](issues/01-where-to-check-landing-paths.md)：先不做检查；改 `test-case-design` 的 `方案说明.md`，加第五条事实与后果——相对路径的基准是运行时找到的 eval root，自定义摆放时按它写，第七份写明本批 eval root 是哪一层。
- [eval 配置里的绝对路径](issues/02-absolute-paths-in-eval-config.md)：一律不写绝对路径；本地路径相对 eval root，`setup_steps` 只操作工作区，外部文件走夹具或随材料带副本；第七份写明外部文件来源并自查。

## Not yet specified

<!-- 见「Fog of war」：在范围内、还说不清的雾；前沿推进后毕业成票 -->

## Out of scope

- 改 skill-up 的路径解析规则本身：规则按 `runtime-behavior.md` 执行，只补文档说明。
- 用绝对路径绕开 eval root 的基准问题。
- 修正在跑的评测批次内容：那是另一件事。
- 机械检查（`skill-up validate`、`check_landing.py` 的路径存在性检查）：本次暂不做，以后需要时另开 effort。
