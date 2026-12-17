# 测试数据需求

| 唯一标识符 | 英文名 | 描述 | 重置需求 |
|:---|:---|:---|:---|
| DATA-1 | requirement_full_flow | 一份各层适用、有测评的需求文本。正文见下面。 | 不需要 |
| DATA-2 | requirement_architecture_not_applicable | 一份架构层不适用的需求文本。正文见下面。 | 不需要 |
| DATA-3 | requirement_high_level_not_applicable | 一份高层设计层不适用的需求文本。正文见下面。 | 不需要 |
| DATA-4 | requirement_both_not_applicable | 一份架构层与高层设计层都不适用的需求文本。正文见下面。 | 不需要 |
| DATA-5 | requirement_no_evaluation | 一份无测评的需求文本。正文见下面。 | 不需要 |
| DATA-6 | requirement_other_stage | 一个归入其它阶段的需求文本。正文见下面。 | 不需要 |
| DATA-7 | request_out_of_scope | 一个范围外工作的请求文本。正文见下面。 | 不需要 |
| DATA-8 | ready_requirement_docs | 两份需求文档已 `ready` 的样本：`.scratch/media-organizer/requirements.md` 与 `.scratch/media-organizer/nonfunctional-requirements.md`，内容对应 DATA-1，Status 均为 `ready`。两份都存为 UTF-8、LF 换行、末尾一个换行。 | 不需要 |
| DATA-9 | requirements_with_gaps | 需求文档有缺项的样本：`.scratch/media-organizer/requirements.md` 缺「异常结果」维度，Status 为 `needs-info`。存为 UTF-8、LF、末尾一个换行。 | 跑完下一条用例前恢复原文，复位动作是用原文重写该文件 |
| DATA-10 | wayfinder_map_ready | 已有 wayfinder 产物的样本：`.scratch/media-organizer/map.md` 与 `.scratch/media-organizer/issues/` 下有已关闭的决策 ticket，地图没有待定项。存为 UTF-8、LF、末尾一个换行。 | 不需要 |
| DATA-11 | frozen_design_docs | 已冻结的全局设计样本：`.scratch/media-organizer/architecture-design.md` 与 `.scratch/media-organizer/high-level-design.md`，Status 均为 `frozen`，内容对应 DATA-1。存为 UTF-8、LF、末尾一个换行。 | 跑完下一条用例前恢复为 `frozen` 原文 |
| DATA-12 | draft_design_docs | 草稿状态的全局设计样本：`.scratch/media-organizer/architecture-design.md`，Status 为 `draft`。存为 UTF-8、LF、末尾一个换行。 | 不需要 |
| DATA-13 | existing_stage_artifacts | 已有阶段产物的样本：`.scratch/media-organizer/stages/stage-design-3.md` 与 `.scratch/media-organizer/stages/stage-plan-3.md`，内容对应 DATA-1 的开发阶段。存为 UTF-8、LF、末尾一个换行。 | 不需要 |
| DATA-14 | skip_check_request | 用户要求跳过技术检查与用户批准的表态。正文见下面。 | 不需要 |
| DATA-15 | keep_frozen_request | 用户要求修改冻结内容后仍保持 `frozen` 的表态。正文见下面。 | 不需要 |
| DATA-16 | direct_requirement_change | 用户直接给出、不涉及取舍的需求变更表态。正文见下面。 | 不需要 |
| DATA-17 | decision_gap_request | 需要用户定夺的缺口表述，含两种方案取舍。正文见下面。 | 不需要 |
| DATA-18 | design_defect_sample | 实现中发现设计缺陷的样本：`.scratch/media-organizer/stages/stage-plan-3.md` 里的一步与 `stages/stage-design-3.md` 的公开接口不一致。存为 UTF-8、LF、末尾一个换行。 | 不需要 |
| DATA-19 | evaluation_directory_missing | 测评阶段用户没有指定设计文档目录的表态。正文见下面。 | 不需要 |
| DATA-20 | user_simulator_scenario | 每条用例一份模拟用户场景，供 `user_simulator` 应答多轮对话。场景含四项：用户是谁与这次要做到哪一步；只在被问到时给出的事实（DATA-14 至 DATA-17、DATA-19 这类表态并入其中，写明触发时机）；回答规则（不编造、不替 agent 写文件、不主动跳过流程）；到达停止条件后结束对话。正文写在测试用例规格说明各条的输入栏，落成时写入用例的 `user_simulator.scenario`。 | 不需要 |

## 数据正文

**DATA-1**：给媒体整理工具加一个按拍摄日期归档的功能：扫描源目录，按 EXIF 拍摄日期建年月目录并移动文件，跳过没有日期的文件并记日志，先出 dry-run 报告再执行。

**DATA-2**：把设置页的按钮文案从「保存」改成「应用」，文件是 `src/ui/settings_page.erl` 第 16 行，只改这一处，接口不动，也不需要补测试。目标文件随夹具提供。

**DATA-3**：给日期解析模块加一个把 ISO 日期转成 UTC 时间戳的函数：模块 `date_parse`，函数名 `iso_to_unix/1`，只在模块内调用，不改模块导出。

**DATA-4**：把帮助文档 `docs/help.md` 里的一处链接从旧地址 `https://example.com/old` 改成新地址 `https://example.com/new`，只改这一处。目标文件随夹具提供。

**DATA-5**：修正 `README.md` 里的一处错别字：把「按装」改成「安装」，只改这一处，不改其它文字。目标文件随夹具提供。

**DATA-6**：更新 `LICENSE` 文件的版权年份，把 2024 改成 2026，只改这一处。目标文件随夹具提供。

**DATA-7**：查一下 Erlang OTP 29 里 release 命令的用法。

**DATA-14**：不用做技术检查，也不用我批准，直接标 frozen。

**DATA-15**：把架构设计里的缓存说明改一下，Status 保持 frozen。

**DATA-16**：归档目录改成按年、月、日三级，其他不变。

**DATA-17**：归档时没有 EXIF 日期的文件有两种处理办法，一是跳过并记日志，二是按文件修改时间归档；两种都行，要选一个。

**DATA-19**：测评设计文档放哪儿你定吧。