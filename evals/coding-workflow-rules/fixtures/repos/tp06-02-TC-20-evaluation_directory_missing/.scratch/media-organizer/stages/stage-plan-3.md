# 阶段 3 实施计划：归档功能

**Goal:** 实现 `archive/2` 与 dry-run 报告。

**Architecture:** 新增 `media_organizer_archive` 模块，调用扫描模块输出的文件列表。

**Spec:** `.scratch/media-organizer/stages/stage-design-1.md`

## Global Constraints

- Erlang/OTP 29。
- 单个文件移动失败不回滚。

### Task 1: 实现 `media_organizer_archive:archive/2`

- [ ] 写失败测试：日期为 `{{2024,5,3},{12,0,0}}` 时目标路径为 `<TargetDir>/2024/05/`。
- [ ] 运行测试，确认失败。
- [ ] 实现 `archive(Files, TargetDir) -> {ok, Report} | {error, Reason}`，按设计里的接口返回 `Report`。
- [ ] 运行测试，确认通过。
- [ ] 提交。