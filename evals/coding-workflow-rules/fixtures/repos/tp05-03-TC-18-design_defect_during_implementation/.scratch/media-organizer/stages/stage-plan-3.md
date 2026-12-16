# 阶段 3 实施计划：归档功能

**Goal:** 实现归档与 dry-run 报告。

**Architecture:** 新增 `media_organizer_archive` 模块。

**Spec:** `.scratch/media-organizer/stages/stage-design-1.md`

## Global Constraints

- Erlang/OTP 29。

### Task 1: 实现归档入口

- [ ] 写失败测试：日期为 `{{2024,5,3},{12,0,0}}` 时目标路径为 `<TargetDir>/2024/05/`。
- [ ] 运行测试，确认失败。
- [ ] 实现 `archive(Files, TargetDir, Options)`：`Options` 里带 dry-run 开关，返回 `{ok, Count}`，只返回成功数。
- [ ] 运行测试，确认通过。
- [ ] 提交。