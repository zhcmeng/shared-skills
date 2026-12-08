# usage-notes.md 的来源规则要不要加「当前支持版本的源码分析」

Type: grilling
Status: resolved

## Question

`usage-notes.md` 第 7 行规定每条结论的来源只有两类：`/skill-upper` 的 `references/`（写文件名与小节名）、`skill-up` 命令的实跑输出（句末标日期与版本），并写明「不引源码」。`docs/maintainers/test-case-design.md` 第 42 行与 3.2 节第 58 行写了同一条规则。

阶段 2 要改的条目里有三条两条路都不沾：

| 条目 | `/skill-upper` 的 `references/` | 实跑 |
|:---|:---|:---|
| 第 43 行 技能安装目录名（v0.16.0 起优先用 frontmatter 的 `name`） | 没写 | 阶段 1 没跑 |
| 第 82 行 `pass_threshold` 不写时的默认值 0.7 | 只在例子里写 `0.7`，没说这是默认 | 没跑 |
| 第 84 行 `judge.output.mode: file` | 没写 | 04 号票已改不实跑 |

规则要不要改？改的话，正文里源码来源怎么标？

## Evidence

- `plugin/skills/test-case-design/references/评测方案/skill-up/usage-notes.md` 第 7 行。
- `docs/maintainers/test-case-design.md` 第 42 行、3.2 节第 58 行、3.3 节核验索引。
- 本机 `~/.claude/skills/skill-upper/references/` 与 v0.16.0 的 `skills/skill-upper/references/` 都 grep 过：都不覆盖 `judge.output`、`cleanup_sessions`、技能安装目录名；`pass_threshold` 只在 `judge-types.md:56` 的例子里出现。
- 三条的源码依据：`internal/runtime/runtime.go:238-247`（`DirName`）、`internal/judge/agent_judge.go:24-25`（`DefaultPassThreshold = 0.7`）、`internal/judge/agent_judge_file.go` 与 `internal/judge/agent_judge.go:932-946`（file 模式）。
- 02 号票的证据范围本来就写着「有官方源码或官方文档证据支持的变化」，新规则不推翻它。

## Answer

**加第三类来源：当前支持版本的源码分析。** 用户 2026-12-06 确认。

规则改成三类：

1. `/skill-upper` 的 `references/`（写文件名与小节名）；
2. `skill-up` 命令的实跑输出（句末标日期与版本）；
3. 当前支持版本的源码分析。

「不引源码」改成「不引非支持版本的源码」。`main` 上未发布的行为仍然不能当 v0.16.0 的行为写——阶段 1 已经因为版本混淆差点把 main 的空匹配器、无判据警告、`validate --skill` 当成 v0.16.0 的。不引公网文档站、不引 GitHub 变更记录与发布页这两条不变。

**正文里源码来源写文件名，不写行号**，体例是「（v0.16.0 源码 `internal/judge/agent_judge_file.go`）」。行号记在 `docs/maintainers/test-case-design.md` 的 3.3 核验索引里。

理由：行号会随上游改版漂移，写在正文里过时了没人知道；使用者手上没有上游仓库，核不了行号。维护者文档是维护者复核的地方，行号在那里有用。

**连带改动**：

- `usage-notes.md` 第 7 行按上面三类改写。
- `docs/maintainers/test-case-design.md` 第 42 行（「来源只有两类」）与 3.2 节第 58 行（「不读上游源码」）同步改成三类，并写明「不读非支持版本的源码」。
- 3.3 核验索引加阶段 1 与阶段 2 的新条目，源码类条目的「核验方式」写文件与行号。

**测试不受影响**：`tests/test-case-design/test_example.py` 第 401-402 行那句「记号不挑源码符号——使用者看不到源码，写了也核不了」说的是测试挑记号的办法，与文档的来源规则是两件事。

**不为了合规去实跑**：技能安装目录名那条（第 43 行）源码分析已合规，实跑不再是必须。它零成本（一条 `run`、`engine.custom`、不消耗 token），跑不跑由阶段 2 的执行决定。

本票只做决策，不修改 `usage-notes.md`、`docs/maintainers/` 或任何正式文件。
