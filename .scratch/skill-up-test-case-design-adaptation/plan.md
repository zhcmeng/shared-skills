# test-case-design 与 skill-up / skill-upper 的分工清理

## 目标

把 `/shared-skills:test-case-design` 收缩成只出文档的设计技能，把 skill-up 的全部事实与操作交还 `skill-upper`；同时修好 skill-up 一个真实的 bug（判官可能读到被测的会话文件）。跑测纪律从本仓库的规则文件迁进 `skill-upper` 的 `references/run-discipline.md`。

本计划不修改上游 `alibaba/skill-up`，改动只留在用户的 fork `zhcmeng/skill-up`。

## 前提

- 工作推进到 `skill-up v0.17.2`（2026-12-09），包含上游 `b5f6d93` 及之前全部提交。
- 本机 `skill-up` 已编译安装为基于 `be783e8` 的构建，含会话查找修复。
- `C:\Study\skill-up` 的 `origin` 指向 `zhcmeng/skill-up`，`upstream` 指向 `alibaba/skill-up`。
- 版本差异与当前文件影响已经记录在 `docs/research/skill-up-version-diff/notes.md`。
- 阶段 1 已定论四条事实（2026-12-06）：错误文本已实跑；点文件夹具已实跑，推翻 `usage-notes.md` 第 38 行；MCP 工具名按官方文档加源码一致性，未实跑；`judge.output.mode: file` 按源码写，未实跑。记录在 `docs/research/skill-up-version-diff/pages/09-stage1-runtime-evidence.md`。
- `test-case-design` 至今**一行未改**：垫片三份、规则文件、`check_landing.py` 都还在原位，等阶段 3 处理。
- 已知环境限制：`internal/agent`、`internal/evaluator` 与 `skills/skill-upper/evals/test_regression_scripts.py` 在 Windows 上有大面积既有失败（路径反斜杠假设），与本次改动无关，不能当验证判据。

## 阶段

### 阶段 1：验证 v0.16.0 运行时事实（2026-12-06 已执行）

- **目的**：把影响文档措辞的未决事实分成“已证实、待验证、无法验证”，避免用源码推断替代实际运行结果。
- **改哪些文件**：只更新 `docs/research/skill-up-version-diff/` 下的研究记录；如验证结果改变地图决策，再更新 `.scratch/skill-up-test-case-design-adaptation/map.md` 与对应 issue。
- **设计文档**：[阶段 1 设计](stages/stage-design-1.md)
- **实际做了什么**：
  - 在 `versions/v0.16.0/` 上逐条核对了 `notes.md` 与 `sources.md` 引用的全部行号，修正偏差，记入 `notes.md` 第 9.6 节；
  - 用本机 `skill-up v0.16.0` 跑了七份 `validate` 配置，拿到严格解析与校验的完整报错文本（加载期 `yaml: unmarshal errors:` 加行号与 Go 类型名，校验期 `validation failed: validation errors:` 加列表项）；
  - 用 `engine.custom` 本地脚本引擎加 `rule_based` 的 `files_exist` 实跑点文件夹具，三遍全 PASS，并做了反向对照实验确认判据能判 FAIL。**结论推翻了 `usage-notes.md` 第 38 行**：v0.16.0 的 `type: none` 铺夹具不跳过点文件；
  - MCP 工具名与 `judge.output.mode: file` 两项没有实跑：前者有官方 `judge-types.md:27,37` 的陈述加源码两侧一致，后者由 `internal/judge/agent_judge_file.go` 与 `agent_judge.go:932-946` 确定了模板、占位符要求、失败表现与恢复规则。
- **产出**：`docs/research/skill-up-version-diff/pages/09-stage1-runtime-evidence.md`（入库）；`notes.md` 第 9.5、9.6 节与 `sources.md` 已按结果更新；`map.md` 的 Not yet specified 三条已定论。
- **完成判据**：每个未决事实都有运行结果、来源路径和明确分类；若环境阻塞，记录阻塞原因和未完成项，不伪造结论。
- **04 号票已改**（2026-12-06）：原定实跑 `judge.output.mode: file`，源码核对后改为不跑、按源码写、标注未实跑。

### 阶段 2：更新 skill-up 参考资料与版本锁定（2026-12-07 已执行）

- **目的**：让评测方案的版本声明、使用说明和 v0.16.0 的实际规则一致。
- **改哪些文件**：
  - `plugin/skills/test-case-design/references/评测方案/skill-up/README.md`；
  - `plugin/skills/test-case-design/references/评测方案/skill-up/usage-notes.md`；
  - `tests/test-case-design/test_example.py`；
  - `docs/maintainers/test-case-design.md`（05 号票的连带改动：来源规则、3.3 核验索引、3.4 节）；
  - `plugin/.claude-plugin/plugin.json` 与 `.claude-plugin/marketplace.json`（版本号）。
- **设计文档**：[阶段 2 设计](stages/stage-design-2.md)
- **实施计划**：[阶段 2 实施计划](stages/stage-plan-2.md)
- **实际做了什么**：
  - 版本锁定三处同步到 `v0.16.0`（2026-11-17），维护者文档 3.4 节补上第三处；
  - 来源规则从两类扩成三类（05 号票），`usage-notes.md` 第 7 行与维护者文档第 42 行、3.1 节、3.2 节同步；
  - `usage-notes.md` 八处条目按 v0.16.0 改写：第 38 行（点文件不跳过，阶段 1 实跑推翻原文）、第 43 行（frontmatter `name`）、第 45 行（case 层 `skills` 加载期报错）、第 79 行（`mcp__<server>__<tool>`）、第 82 行（`pass_threshold` 默认 0.7）、第 83 行（`report.formats` 校验）、第 84 行（围栏与 `judge.output.mode: file`）、第 95 行（case 层 `setup_steps` 加载期报错）；
  - 第 84 行原文「包在代码围栏里不算」在 v0.16.0 是反的，按源码改成「纯 JSON 或一层完整 ` ```json ` 围栏都算」，并列出各拒绝形态的报错文本；
  - 新增五条：退出码只有 0 和 1、`--cleanup-sessions` 与 `environment.cleanup_sessions`、mock MCP 只支持 stdio、mocked MCP 的 `tools` map 与响应参数模板、`repo_fixture` 基准是 eval root；
  - 维护者文档 3.3 核验索引改 2 行、加 13 行，源码类条目写文件与行号；
  - 插件版本号从 `1.39.0` 抬到 `1.39.1`（执行期间另一个会话把版本抬到了 1.39.0，计划的 1.38.2 作废）。
- **产出**：六份文件改动；`bash tests/run.sh test-case-design` 与 `bash checks/verify.sh test-case-design` 全部通过；三处版本锁定一致。
- **完成判据**：参考资料不再把 v0.14.0 行为当作当前版本行为；测试中的版本锁定与 README 一致；所有未验证内容都有明确边界。

### 阶段 2.1：修复上游 skill-up 按 session id 查会话文件（2026-12-09 已执行）

- **目的**：修掉「判官与被测共用 workspace，`findAgentSessionJSONL` 取最新一份，判官可能读到被测的会话文件」这个上游 bug。这是本技能侧不做拆分规避（15 号票）之后唯一的解法。
- **设计文档**：[阶段 2.1 设计](stages/stage-design-2.1.md)；[阶段 2.1 实施计划](stages/stage-plan-2.1.md)。
- **实际做了什么**：
  - 从 `upstream/main`（`7bf272c`）切 `fix/session-id-lookup`；
  - 新增 `skipIfNoBash` 辅助函数（只查 bash，不按宿主系统跳过）；旧测试一字未动——它们在 Windows 上因路径拼写假设本就不成立，`go test` 仍跳过；
  - `findAgentSessionJSONL` 加 `sessionID` 参数；非空时经 `SKILL_UP_SESSION_ID` 环境变量让脚本按 `*<id>*.jsonl` 匹配，找不到直接 `exit 0`、不回退取最新；为空时走原有逻辑；
  - `claude_code.go` 的 `Run`、`RunTurn`、`buildSessionResult`、`findClaudeSessionFile` 传 id；`qodercli.go` 把已解析的 id 传给 `findSessionFile`；`qwen_code.go` 传空串；
  - 新增两个测试：`TestFindClaudeSessionFileUsesSessionID`（「别人的」文件 mtime 更新时仍取到自己那份）、`TestFindClaudeSessionFileMissingIDReturnsEmpty`（id 找不到时返回空）；
  - `CHANGELOG.md` 的 `[Unreleased]` 加 Fixed 条；
  - 打标签 `v0.17.1`，编译 `bin/skill-up.exe`，备份原文件后替换 `~/.local/bin/skill-up.exe`；`--version` 显示 `0.17.1`，`validate` 通过；
  - 分支与标签已推 `origin`（`zhcmeng/skill-up`）。
- **已知**：`internal/agent` 与 `internal/evaluator` 在 Windows 上有 8 个既有失败，用 `git stash` 对比确认改动前就存在，与本次修复无关。
- **分支状态**：`fix/session-id-lookup` 已推送但**尚未合进 `main`**；阶段 2.2 之前要合。

### 阶段 2.2：把运行与配置知识迁进 skill-upper（2026-12-09 已执行）

- **目的**：按 17 号票与用户 2026-12-09 的职责划分，把 skill-up 的一切事实迁进 `skill-upper`；`test-case-design` 只管测试设计与文档形制。
- **硬约束**：**只新增文件，`skill-upper` 原有文件一律不改**（用户 2026-12-09 定），便于将来从上游同步。`SKILL.md` 允许最小插入（十行），不改任何现有句子。
- **改哪些文件**：全部在 `C:\Study\skill-up` 仓库的 `skills/skill-upper/` 下（**注意：skill-upper 是 Agent Skill，与 skill-up 这个 CLI 同仓库但不同物**）：
  - 新增 `references/runtime-behavior.md`（303 行：工具实况七块 + 一节 Corrections）；
  - 新增 `references/landing.md`（136 行：落成流程六块 + 凭据）；
  - 新增 `references/run-discipline.md`（95 行：四块跑测纪律）；
  - `SKILL.md` 五处插入（实测 10 行新增、0 行删除）；
  - `CHANGELOG.md` 的 `[Unreleased]` 加 Added 条。
- **实际范围核对**：`git diff main --stat` 显示 5 个文件、553 行全新增、0 删除；七个原有 reference 的 `git diff` 为空。
- **明确不做的两件**（与 17 号票原文不同，用户后来的裁决改了）：
  - **不迁 `check_landing.py`**：它依赖 `check_docs.py` 的文档格式契约，留在 `test-case-design`，迁移会让依赖方向反过来；
  - **不加 live 评测用例**：`evals/cases/` 与 `evals/eval.yaml` 不动。
- **设计文档**：[阶段 2.2 设计](stages/stage-design-2.2.md)；[阶段 2.2 实施计划](stages/stage-plan-2.2.md)。
- **验证**：`skill-up validate --skill skills/skill-upper` 通过；`git diff` 证明原有文件未动。
- **分支与版本**：从合并了 2.1 的 `main` 切 `feat/skill-upper-landing`，worktree 在 `C:\Study\skill-up-2.2`；标签 `v0.17.2`。完成后已合进 `main`、推送到 `zhcmeng/skill-up`，worktree 与分支已清理。

### 阶段 2.3：把 skill-upper 打成一个可分发的 zip（2026-12-09 已执行）

- **目的**：阶段 2.2 改完的 `skill-upper` 要能被安装。
- **实际做了什么**：没有写脚本——一条 `zip` 命令加一次解压校验。产物是 `C:/Study/offline-kit/skills/skill-upper.zip`（48 KB，15 个文件，18 个条目，顶层 `skill-upper/`），替换了 11 月 18 日的旧包。
- **排除**：`evals/`（评测材料，使用者用不上）、`__pycache__`、`*.pyc`、`.DS_Store`、`runs/`。
- **重跑**：

  ```bash
  cd C:/Study/skill-up/skills && zip -r -q /tmp/su.zip skill-upper -x '*/__pycache__/*' '*.pyc' '*/.DS_Store' '*/runs/*' 'skill-upper/evals/*'
  unzip -l /tmp/su.zip   # 校验顶层与文件数
  cp /tmp/su.zip C:/Study/offline-kit/skills/skill-upper.zip
  ```

- **安装**：解压得到 `skill-upper/`，整体拷进 `~/.claude/skills/`。要求 `skill-up` 0.17.1 或更高。
- **不替换本机安装**（用户 2026-12-09 定）：只打离线包，`~/.claude/skills/skill-upper/` 保持原样。

### 阶段 3：test-case-design 收缩为「只出文档」

- **目的**：按 17 号票，把 `test-case-design` 收缩到只出六份文档与第七份实施方案规格说明；运行、配置、落成、跑测全部交出去。
- **设计文档**：**待重写**。现有 `stages/stage-design-3.md`（284 行）与 `stages/stage-plan-3.md`（713 行）建立在一个已被推翻的前提上——「落成留在本技能、垫片按 83 条清单逐条清理」；17 号票之后这两份**整体作废**，只保留其中与「第七份四块改三块」相关的结构改动。
- **改哪些文件**：
  - `plugin/skills/test-case-design/SKILL.md`：删第 30-36、61、65、69、89、126、161-167、204 行的落成表述；`description` 末句「落成只摆配置」「照实施方案规格说明落成评测配置时也用它」两处删掉，改为指向 `/skill-upper`。
  - `plugin/skills/test-case-design/references/实施方案与落成.md` → 只留第一节「只出实施方案那一份」，改名 `实施方案规格说明.md`（去掉「与落成」）。
  - `plugin/skills/test-case-design/references/评测方案/skill-up/`：
    - **删** `usage-notes.md`（135 行，内容进 skill-upper 的 `runtime-behavior.md`）；
    - **删** `credentials.md`（52 行，内容进 `landing.md`）；
    - **删** `README.md`（15 行，只是索引）；
    - **新增** `方案说明.md`：只写设计判断与指路——写第七份的方案节时，要拿 skill-up 的哪些事实判断「这条设计能不能原样落成」，每条事实对应什么设计后果（钩子不生效 → 靠钩子触发的用例跑不了原样；装进去不等于会被唤起 → 判据要落在技能自己的触发词上；`workspace_diff` 在非 git 工作区静默省略 → 差集类判据会落空；多轮只收 `user` → 拿不到被测上一轮的回答）。每条后面写「详见 `/skill-upper` 的 `references/runtime-behavior.md`」，**不抄事实本身**。
  - **`scripts/check_landing.py` 与 `tests/test-case-design/test_check_landing.py` 不动**——它依赖 `check_docs.py` 的文档格式契约，迁走会让依赖方向反过来。落成对照的调用留在设计侧的 `文档模板.md` 里。
  - **删** `plugin/rules/skill-up-run-pass-criteria.md` 与 `.claude/rules/skill-up-run-pass-criteria.md`：纪律已在 `skill-upper` 的 `references/run-discipline.md`。
  - `checks/verify.d/25-rules-sync.sh` 第 72 行的双副本列表去掉 `skill-up-run-pass-criteria.md`。
  - `plugin/hooks/session-start` 需处理旧副本清理：它现在只复制存在的规则，不删已移除的规则副本；用户机器上那份 `skill-up-run-pass-criteria.md` 会一直留着。要加一条**只针对这个文件名**的清理，并让 `25-rules-sync.sh` 验一次。
  - `plugin/skills/test-case-design/references/文档模板.md` 第十节：第七份四块改三块（删「怎么跑、报告落在哪」），理由从「跑测归规则文件」改为「跑测归 `/skill-upper`」；「成品落点」那一块保留；加一句「落成之后跑 `scripts/check_landing.py` 复核」作为设计侧自检。
  - `plugin/skills/test-case-design/references/文档示例.md`：跟着模板改。
  - `plugin/skills/test-case-design/scripts/check_docs.py`：`IMPL_BLOCKS` 四块改三块。
  - `tests/test-case-design/test_example.py`：它守着垫片三份的若干断言（`VENDOR_FILES`、`USAGE_FACTS` 八条记号等），目录内容变了要跟着改。
  - `docs/maintainers/test-case-design.md`：与垫片、规则文件、落成相关的段落。
  - `plugin/.claude-plugin/plugin.json` 与 `.claude-plugin/marketplace.json`（版本号）。
  - `plan.md` 与 `map.md`。
- **完成判据**：技能正文零「落成」表述；`方案说明.md` 是垫片目录里唯一的文件；规则文件不存在；`bash tests/run.sh test-case-design` 与 `bash checks/verify.sh test-case-design` 通过；九份 `validate` 用本机 `skill-up 0.17.x` 通过。

### 阶段 4：验证规则、测试和端到端配置

- **目的**：证明收缩后的两技能与现有检查链相容，并确认跑测纪律在 `skill-upper` 那边完整可用。
- **改哪些文件**：通常不修改；只有测试暴露出与适配目标直接相关的约束时，才修改对应测试或检查文件。
- **关键实现点**：
  - 用 `skill-up validate` 检查九份批次配置；
  - 运行 `bash tests/run.sh test-case-design`；
  - 运行 `bash checks/verify.sh test-case-design`（`25-rules-sync.sh` 里那份规则已删，检查应自动适配）；
  - 核对 `skills/skill-upper/references/run-discipline.md` 八条纪律齐全，且判据明细指向 `grading.assertion_results`；
  - 认证和引擎条件满足时，用代表性配置按纪律分三遍跑（每遍 `--iteration 0`，逐遍停下看结果）；
  - 记录实际失败、环境阻塞和未运行的项目，不用「配置校验通过」代替评测运行通过。
- **完成判据**：配置校验、技能测试和相关检查通过；代表性运行若执行则三遍均符合纪律；若无法运行，明确记录阻塞，不宣称端到端验证完成。

## 依赖关系

```text
阶段 1：运行时事实验证（已执行）
   |
   v
阶段 2：参考资料与版本锁定（已执行）
   |
   v
阶段 2.1：修复 skill-up 会话查找（已执行）
   |
   v
阶段 2.2：运行与配置知识迁进 skill-upper（已执行）
   |
   v
阶段 2.3：打包 skill-upper 的 zip（已执行）
   |
   v
阶段 3：test-case-design 收缩为「只出文档」  ← 待执行
   |
   v
阶段 4：验证规则、测试和端到端配置          ← 待执行
```

阶段 2.1 与阶段 2.2 改的是同一个仓库（`C:\Study\skill-up`），但改的是不同的东西：2.1 改 CLI 的 Go 代码（`internal/agent/`），2.2 改 Agent Skill 的文档（`skills/skill-upper/`）。

阶段 2.3 只读 `C:\Study\skill-up`，写产物到 offline-kit；它把 2.2 的结果打成可分发的包。

阶段 2.2 必须在阶段 3 之前：先让 `skill-upper` 接住运行与配置知识，`test-case-design` 才敢删掉自己那份。顺序反了会有一段时间两边都没有——现在 2.2 已完成，阶段 3 可以动了。

阶段 4 必须在阶段 3 完成后执行——它验收的是收缩后的两个技能。

## 范围外

- 不在阶段 2.1、2.2 之外修改 `C:\Study\skill-up` 仓库。2.1 只改会话查找相关文件；2.2 只新增 `skills/skill-upper/` 下三份 reference 与 `CHANGELOG.md`。
- 不向上游 `alibaba/skill-up` 发任何东西（issue、PR）。所有改动留在 `zhcmeng/skill-up`。
- 不迁移 `check_landing.py` 与 `test_check_landing.py`：留在 `test-case-design`，避免依赖方向反过来。
- 不替换本机已安装的 `skill-upper`：只打离线包。
- 不改 `plugin/skills/test-case-design/SKILL.md` 的设计方法、八步流程与六份文档的栏位——只删落成相关的部分。
- 不迁移、重写与本适配无关的评测技能、规则、测试或版本号。
- 不修复 Windows 上既有的测试失败（`internal/agent`、`internal/evaluator`、`test_regression_scripts.py` 的路径反斜杠问题）——与本次目标无关。
- 不把完整模型评测结果、认证状态或网络可用性当作源代码版本差异的结论。
