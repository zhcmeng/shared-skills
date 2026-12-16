# 方案说明.md 新增节与旧事实修正

Type: grilling
Status: open
Blocked by: （无）

## Question

`references/评测方案/skill-up/方案说明.md` 新增的「多轮会话用模拟用户」一节要收哪些事实，旧事实行「多轮只收 `user` 角色」怎么改？

候选事实：case 级只有 `user_simulator.scenario`；`input.prompt` 与 `input.turns` 互斥；`scenario` 可与 `turns` 共存、`turn.respond` 是模拟器指令；自治模式与停止判断；`constraints.max_turns` 是硬上限（默认 10），超限是执行错误不是截断；整条用例一个超时预算、模拟用户调用默认 30 秒；eval 级 `user_simulator.{provider,protocol,model,timeout_seconds}`；三种凭据；模拟用户消息以 user 角色进入 transcript；模拟用户能看到完整会话历史。