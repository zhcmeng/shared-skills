# coding-workflow.md 要不要按 paths 命中

Type: grilling
Status: resolved

## Question

`coding-workflow.md` 是每会话注入的常驻规则。用户不想即使不做新需求也加载它，希望减少每会话的上下文开销。

Claude Code 的规则支持 frontmatter `paths`：带 `paths` 的规则只在 Read、Write、Edit 匹配文件时加载。问题是：这条规则要不要按 paths 命中？整条加，还是拆开？

## Answer

2026-12-09 用户定：拆两条。

1. **新增常驻触发规则** `plugin/rules/coding-workflow-trigger.md`（外加项目级副本 `.claude/rules/coding-workflow-trigger.md`）：几行，无 frontmatter，启动时加载。写三件事——每个需求从 wayfinder 开始；模型不能自行调用，需求到手先请用户输入 `/mattpocock-skills:wayfinder`；后续流程见 `coding-workflow` 规则。
2. **现有 `coding-workflow.md` 加 frontmatter**：

   ```yaml
   ---
   paths:
     - ".scratch/**"
     - "**/.scratch/**"
   ---
   ```

   只在读写 `.scratch/` 下的文件时加载。wayfinder 建 map、读票都会触发，加载后本次会话一直在。
3. **不整条加 paths 的原因**：新需求到手时还没有任何 `.scratch/` 文件被读写，规则不在场，模型不会提示用户跑 wayfinder；整条命中会断在需求入口。
4. **配套改动**：`checks/verify.d/25-rules-sync.sh` 的双副本列表加 `coding-workflow-trigger.md`；README 常驻规则表加一行，总数「二十条」改「二十一条」。

依据（官方文档，2026-12-09 核实，资料在 `.tmp/research/claude-code-rules-paths/`）：

- `.claude/rules/` 与 `~/.claude/rules/` 自动加载；无 `paths` 的规则启动时加载，与 `CLAUDE.md` 同优先级。
- `paths` 是规则唯一被读取的 frontmatter 字段；YAML 列表自 v2.1.84 起支持。
- 带 `paths` 的规则在 Read、Write、Edit 匹配文件时加载；Bash 里 `cat`、`head` 单文件读取也算。
- 用户级规则以会话主工作目录为基准，项目级规则以含 `.claude` 的目录为基准。
