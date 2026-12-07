# 确定内部一致性与验收标准

Type: grilling
Status: resolved
Blocked by: 02

## Question

哪些内部文档冲突纳入适配决策，适配完成后用什么证据验收？

## Answer

纳入三处内部说明冲突的修正决策：

- `plugin/skills/test-case-design/README.md` 中“同一批默认跑一遍”；
- `plugin/skills/test-case-design/references/文档模板.md` 中“同一批默认跑一遍”；
- `plugin/skills/test-case-design/references/文档示例.md` 中“同一批默认跑一遍”。

后续实施阶段应把这三处改为引用或遵循本仓库的跑测规则，避免继续生成与“默认跑 3 遍”相反的测试方案。适配说明中要把这部分单独标为“仓库内部一致性修正”，不声称它是 skill-up 上游版本变化。

验收分四层：

1. 使用本机 `skill-up v0.16.0 validate` 检查现有五份评测配置；
2. 运行 `tests/test-case-design/test_example.py`；
3. 运行 `checks/verify.d/90-test-case-design.sh` 与规则同步检查；
4. 在认证条件允许时，用一个代表性配置执行 `skill-up run --iteration 3`。

如果认证或引擎不可用，记录为环境阻塞，不将其当作技能或配置适配失败。未完成实跑验证的事项继续标记为“待验证”：

- MCP 工具名在实际 Claude Code transcript 中的最终写法；
- 用例层误写 `skills`、`setup_steps` 时的精确错误文本和触发范围；
- 点文件是否仍会被夹具上传逻辑跳过；
- `judge.output.mode: file` 是否需要补入本机 `/skill-upper` 参考文档。

## Evidence

- 用户确认：Q6-Q9 全部同意。
- 研究记录：`docs/research/skill-up-version-diff/notes.md` 第 294-355、407-431、434-454 行。
