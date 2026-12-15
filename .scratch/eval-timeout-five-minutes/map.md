# 地图：测评跑测默认超时改为 5 分钟

## Destination

把 `plugin/skills/test-case-design/references/评测方案/skill-up/方案说明.md` 中的默认超时规则改为 5 分钟，并把仓库入库的 `evals/` 现行跑测配置里超过 300 秒的 `timeout_seconds` 全部改为 300。终点是决策已定，可以进入需求环节与 `plan.md`。

## Notes

- 用户 2026-12-15 答问：
  - 交付范围选 A：改 `方案说明.md` 第五节与 `evals/` 现行跑测配置；历史测评设计文档、`runs/` 跑测记录、未入库的 `*.local.yaml` 和测试夹具不动。
  - 存量取值选 A：现行入库存量配置中超过 300 秒的 `timeout_seconds` 全部改为 300（`1800` 100 处、`600` 14 处、`3600` 3 处）。
  - 放宽超时不需要写进规则；用户说明改动原因是默认 30 分钟导致测评出现意外时要很久才能发现。
- 现状事实（2026-12-15 查）：
  - `方案说明.md` 第五节标题为「超时取半小时」，要求 `cases.defaults.timeout_seconds` 写 1800（秒）、不用 skill-up 的默认值 300，并写有「不为个别用例单独放宽」。
  - 多数用例在 `constraints.timeout_seconds` 中单独写了值，会覆盖评测级 `cases.defaults.timeout_seconds`；改动需要覆盖这些用例文件。
  - skill-up 自身默认超时为 300 秒；标量计数不含 `*.local.yaml` 与 `runs/`。
- 测试夹具 `tests/prepare-local/prepare_local_support.py` 里的超时示例不在本次改动范围。

## Decisions so far

- 2026-12-15 问答定下范围与存量取值：
  - 改 `方案说明.md` 第五节与 `evals/` 现行跑测配置；历史设计文档、跑测记录、未入库本地配置、测试夹具不动。
  - 现有 `evals/` 配置中超过 300 秒的 `timeout_seconds` 一律改为 300。
  - 不在规则里写放宽超时的做法。

## Not yet specified

（空。）

## Out of scope

- 历史测评设计文档（`evals/*/test-case-design/`）与 `runs/` 跑测记录。
- 未入库的 `*.local.yaml`。
- 测试夹具里的超时示例（`tests/prepare-local/prepare_local_support.py`）。
- 修改 skill-up 自身代码或默认值（其默认值已是 300 秒）。
- 在 `方案说明.md` 里写放宽超时的规则。
