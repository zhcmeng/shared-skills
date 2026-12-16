# 全量跑测的验收口径

Type: grilling
Status: resolved

## Question

用户定了全量跑、以跑测结果为准。要定的事：

1. 「通过」怎么算：14 条（加新增）全部 PASS 才算过，还是允许个别 ERROR、按通过率算？
2. 跑几遍：一遍还是两遍（判据或技能改后重跑）？
3. 用 `evals/test-case-design/eval.yaml` 直接跑，还是先重新落成再跑？现有 cases 与 eval.yaml 已存在，同步修改判据后要不要重新落成？
4. 跑测产物放哪、要不要入库？

## Answer

2026-12-16 用户定：

1. **跑测口径与范围按方案说明第四节的既有规定执行**：四份配置合起来全量 14 条；正式验收跑三遍，每遍必须全部 PASS，任一遍出现非 PASS（含 ERROR）即停，修完后新开时间戳目录重跑三遍，原失败批次保留；本次改的是全局规则与判据、影响全部用例，按方案说明直接进正式验收，不先跑调试跑。不另立通过率、不减少遍数。
2. **产物落点与一致性核对按仓库惯例执行**：跑测产物放 `evals/test-case-design/runs/<yyyy-MM-dd-HHmm>/`，不入库（`.gitignore` 已有 `evals/*/runs/`）；设计文档与 cases 改完后跑 `python scripts/check_landing.py evals/test-case-design/test-case-design evals/test-case-design/cases`，再人工核对受影响条目（脚本只查编号对应，查不了内容对错）。