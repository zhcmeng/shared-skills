# 方案说明.md 新增节与旧事实修正

Type: grilling
Status: resolved
Blocked by: 04

## Question

票「不同测试方式的适用场景指导：写到哪一侧、写哪些内容」（04）已定 `方案说明.md` 整篇重排（事实与后果总表 → 不同测试方式怎么选 → 用户的输入怎么摆（含仅用户调用技能）→ 环境与路径 → 模型与凭据 → 判据与无关动作 →「跑不了原样」→ 跑测），且 skill-up 已有的描述不复述、只给指引。

在这套结构下，与多轮／模拟用户相关的条目要补写什么（每条只写对设计的后果，字段与限制只给指引），旧事实行「多轮只收 `user` 角色」怎么改？

候选素材：case 级只有 `user_simulator.scenario`；`input.prompt` 与 `input.turns` 互斥；`scenario` 可与 `turns` 共存、`turn.respond` 是模拟器指令；自治模式与停止判断；`constraints.max_turns` 是硬上限（默认 10），超限是执行错误不是截断；整条用例一个超时预算、模拟用户调用默认 30 秒；eval 级 `user_simulator.{provider,protocol,model,timeout_seconds}`；三种凭据；模拟用户消息以 user 角色进入 transcript；模拟用户能看到完整会话历史。

## Answer

- **旧事实行「多轮只收 `user` 角色」**：删掉那一行；多轮与模拟用户的内容改写进重排后的章节（见下），不在「事实与后果」总表里留行。
- **重排后的章节里补写的条目**（每条写「事实 ＋ 对设计的后果」；字段与凭据细节只给指引，不复述 `/skill-upper` 的用法）：
  - **「用户的输入怎么摆」**：固定开场写在 `input.prompt`（算第一轮），多轮时不写 `input.turns`；case 级的场景只有 `user_simulator.scenario` 一处（没有结构化的事实字段，事实写成散文）；模拟用户看得到完整会话历史，后续回复由它生成，也能自己决定何时停；混合时 `scenario` 可与 `input.turns` 共存，`turn.respond` 是给模拟器的本轮指令，固定 `content` 与模拟轮可混排；模拟用户消息以 `user` 角色进会话记录。细节指 `/skill-upper` 的 `references/case-yaml.md`「Multi-turn conversation」「Simulated user replies」两节。
  - **「模型与凭据」**：模拟用户单独配一个模型（eval 级 `user_simulator` 的 `provider`、`protocol`、`model`、`timeout_seconds`），不复用被测与判官的模型；凭据走它自己的一路（不占用被测的 `--api-key`，密钥不写进配置）。细节指 `eval-yaml.md`「Independent user simulator model」。
  - **「跑测」**：`max_turns` 是硬上限（默认 10），超限是执行错误不是截断；整条用例一个超时预算，模拟用户每次调用另有自己的超时（默认 30 秒）；诊断看每轮的 `source` 与 `stop_reason`。
  - **「判据与无关动作」**：沿用票「不同测试方式的适用场景指导：写到哪一侧、写哪些内容」（04）定的判据写法（只评价被测、不钉台词、不依赖轮数），不另加事实条目。
