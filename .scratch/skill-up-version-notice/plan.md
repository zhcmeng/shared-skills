# skill-up 版本不匹配时提示

## 目标

shared-skills 插件的 hook 在模型调用 skill-up 之前，检测本机 skill-up CLI 与 test-case-design 声明的配套版本是否一致。本机旧于声明，拦住这次调用并给升级命令；本机新于声明，放行并警告。不自动升级。不调用 skill-up 时不发生任何检查。

## 前提

- 决策来源：[map.md](map.md) 与 `issues/` 下六张已解决的票。
- 本机 `skill-up` 是 0.16.0；test-case-design 现在锁的是 v0.14.0。声明文件的初始值取实施当时的锁定版本，不写死 0.14.0。
- 检测是 PreToolUse hook，不在 SessionStart 里：`plugin/hooks/session-start` 与 `checks/verify.d/10-session-start.sh` 都不动。
- hooks.json 的 `if` 字段按命令内容过滤：命令里没有 skill-up 时 Claude Code 不启动 hook 进程。`if` 一条规则只写一个工具名，Bash 与 PowerShell 各要一条 handler。
- 不加 `plugin/rules/` 下的常驻规则，也不动规则条数。
- 版本号：新增 hook，按 README「维护」一节抬中间位（1.39.0 抬到 1.40.0），在阶段 1 交付前抬。
- 每个阶段按仓库流程走：先 `brainstorming` 出设计文档（`stages/stage-design-N.md`），设计获批后 `writing-plans` 出实施计划（`stages/stage-plan-N.md`），确认后执行。

## 阶段

### 阶段 1：声明文件、调用前检查的 hook

- **目的**：让「本机 skill-up CLI 与声明不一致」在调用 skill-up 之前被说出来：旧于声明拦住并给升级命令，新于声明警告。
- **设计文档**：[stages/stage-design-1.md](stages/stage-design-1.md)
- **改哪些文件**：
  - 新增 [../../plugin/hooks/skill-up-check](../../plugin/hooks/skill-up-check)
  - [../../plugin/hooks/hooks.json](../../plugin/hooks/hooks.json)：两条 PreToolUse handler
  - 新增 [../../plugin/skills/test-case-design/compat.env](../../plugin/skills/test-case-design/compat.env)
  - 新增 [../../checks/verify.d/65-skill-up-check.sh](../../checks/verify.d/65-skill-up-check.sh)
  - [../../checks/verify.d/60-wiring.sh](../../checks/verify.d/60-wiring.sh)：两条 handler 的断言
  - [../../README.md](../../README.md)：「维护」一节的模块名单
  - [../../plugin/.claude-plugin/plugin.json](../../plugin/.claude-plugin/plugin.json) 与 [../../.claude-plugin/marketplace.json](../../.claude-plugin/marketplace.json)：版本号
- **完成判据**：
  - 真实机器上五种情形各出现一次正确的结果：本机旧于声明被拦住并带升级命令；本机新于声明照跑并有警告；技能目录缺被拦住并带装法；找不到 `skill-up` 命令被拦住并带安装命令；声明读不到或版本认不出时被拦住并说清原因。
  - 平时跑别的 Bash 命令，hook 进程不启动。
  - `bash checks/verify.sh --changed` 通过；`bash checks/verify.sh` 全量通过。
  - 提示文案符合说人话规则，不含 emoji 这类非 BMP 字符。

### 阶段 2：四处版本一致的提交前检查、与适配计划的衔接

- **目的**：让声明文件不会和文档、测试里的版本号悄悄分叉，并让 0.16.0 适配那份计划知道声明文件的存在。
- **改哪些文件**：
  - `checks/verify.d/` 下新开一块，或并入 [../../checks/verify.d/90-test-case-design.sh](../../checks/verify.d/90-test-case-design.sh)
  - [../skill-up-test-case-design-adaptation/plan.md](../skill-up-test-case-design-adaptation/plan.md)：阶段 2 的文件清单补上 `compat.env`
  - 新开检查模块时，[../../README.md](../../README.md)「维护」一节的模块名单
- **阶段设计要定的事**：
  - 检查并入 90 还是新开一块；`# watch:` 声明盯哪些路径。
  - 四处版本各自怎么读：`compat.env` 的键、README 散文里的 `vX.Y.Z`、usage-notes 顶部那一行、`tests/test-case-design/test_example.py` 里的 `VENDOR_PIN`。读不到时判失败还是判提示。
- **完成判据**：
  - 故意把四处改得不一致时，`bash checks/verify.sh --changed` 拦住；一致时通过。
  - 适配计划阶段 2 的文件清单里有 `compat.env`。

## 依赖关系

```text
阶段 1：声明文件、调用前检查的 hook
   |
   v
阶段 2：四处版本一致的提交前检查、适配计划衔接
```

阶段 2 的设计要知道阶段 1 定下的声明文件路径与键名。阶段 2 的设计不依赖阶段 1 里提示文案、命令写法这些结论。

## 范围外

- 不自动升级，不下载、不替换、不改用户文件（[动作边界：只提示，不升级](issues/03-action-boundary.md)）。
- 不判断上游 skill-upper 技能的版本（[上游技能版本管不管](issues/04-skill-version-tracking.md)）。
- 不加常驻规则（[常驻规则](issues/06-standing-rule.md)）。
- 不做 test-case-design 从 v0.14.0 对到 v0.16.0 的适配（[与 0.16.0 适配计划的衔接](issues/05-coordination-with-adaptation.md)）。
- 不改 test-case-design 文档里「读之前先跑 `skill-up --version` 对一下」那几处（同上）。
