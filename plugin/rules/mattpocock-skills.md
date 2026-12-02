# Agent skills

### Issue tracker

建 issue、写 spec、取回 ticket 时，看 `.scratch/<feature>/` 下的 Markdown 文件。`.scratch/` 纳入 git 管理，随仓库一起提交，不写进 `.gitignore`。

### Triage labels

应用或读取 triage 状态时，沿用默认五个角色名（`needs-triage` 到 `wontfix`）。

### Domain docs

探索代码、给领域概念命名时，单上下文：仓库根一个 `GLOSSARY.md`，加 `docs/adr/`。
