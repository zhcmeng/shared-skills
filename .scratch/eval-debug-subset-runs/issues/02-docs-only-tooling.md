# 只用现成筛选开关、只改规则文档

Type: grilling
Status: resolved

## Question

用现有 `--include-case-name` / `--exclude-case-name` 做调试子集跑，还是给 `skill-up` 加新 CLI 功能或自动拼参数的脚本？改哪些仓库？

## Answer

2026-12-14 与用户确认：只用现成开关，本次只改规则文档，不加 CLI 开关、不做自动解析 `result.json` 拼命令的脚本；实际用一圈后仍觉得麻烦再另开需求。范围包括 `C:\Study\skill-up` 的跑测纪律和 `/skill-upper` 技能说明，以及本仓库 `test-case-design` 里讲跑测的地方。
