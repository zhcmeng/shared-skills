# Claude Code 适配的独立目录与按需加载

Type: grilling
Status: resolved

## Question

阶段 5 设计原把 Claude Code 的机制与「输入」栏、环境项写法写进 `references/文档模板.md` 第四、七节。用户要求把 Claude Code 适配抽出来，作为独立目录下的内容，同样按需加载，因为后续还会支持其他 harness。

要定的事：

1. 抽哪些内容：只抽这次新增的 Claude Code 平台适配知识，还是也动 `方案说明.md` 里与 Claude Code 有关的既有段落。
2. 独立目录放哪、怎么分文件：给后续 harness 留同构目录。
3. 按需加载的路由怎么走：从六份阶段已读的 `文档模板.md` 第四、七节指过去，还是在 `SKILL.md` 或别处加指向；第七份和 `方案说明.md` 第六节怎么指。
4. 原 `文档模板.md` 与 `方案说明.md` 第六节的哪些句子改成指路，哪些删掉。

## Answer

2026-12-14 与用户定下三件事。

1. **抽哪些内容**：只抽阶段 5 原定写进 `references/文档模板.md` 第四、七节的 Claude Code 适配知识（仅用户调用技能的「输入」栏写法、测试环境需求的环境项写法）。`方案说明.md` 里讲 skill-up 的既有段落不动，仍只在第七份路线读。
2. **目录怎么放**：`references/harness/claude-code/说明.md`，一个 harness 一个目录、一个说明文件；以后支持别的 harness 时在旁边建 `references/harness/<harness 名>/说明.md`。
3. **怎么按需读到**：不改 `SKILL.md`；在 `文档模板.md` 第四、七节各加一句条件指向——测试项是某个 harness 里的技能时，读 `references/harness/<harness 名>/说明.md`。`方案说明.md` 第六节里「环境项与『输入』栏怎么写」改指新文件；`实施方案规格说明.md` 入口一仍保持写前读 `方案说明.md` 全文。`文档模板.md` 不写 Claude Code 适配内容，只留指向；`方案说明.md` 第六节只写 skill-up 落成侧，不复制新文件内容。
