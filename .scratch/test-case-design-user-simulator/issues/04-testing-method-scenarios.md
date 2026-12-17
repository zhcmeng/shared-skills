# 不同测试方式的适用场景指导：写到哪一侧、写哪些内容

Type: grilling
Status: resolved
Blocked by: （无）

## Question

单轮固定输入（`input.prompt`）、固定多轮剧本（`input.turns` 的 `content`）、混合（`content` ＋ `respond`）、自主模拟用户（`input.prompt` ＋ `user_simulator.scenario`）这几种测试方式，各自的适用场景与选择依据的指导写到哪一侧、写什么？同时 `references/评测方案/skill-up/方案说明.md` 现在比较散乱、逻辑性不强，这次一并重排它的结构，把「不同测试方式怎么选」放进去。

## Answer

- **写到哪一侧**：只写 `plugin/skills/test-case-design/` 下的文档，不改上游 `C:\Study\skill-up`。
- **落点**：`plugin/skills/test-case-design/references/评测方案/skill-up/方案说明.md`。
- **不复述 skill-up 已有内容**：字段用法与限制只给指引，指向 `/skill-upper` 的 `references/case-yaml.md`（「Multi-turn conversation」「Simulated user replies」两节）、`eval-yaml.md`（「Independent user simulator model」）、`runtime-behavior.md` 等；`方案说明.md` 只写 skill-up 没写、属于测试设计的判断与后果。
- **重排 `方案说明.md`**：保留「事实与后果」总表放最前当依据；后面各节按写第七份时要交代的环节排：不同测试方式怎么选 → 用户的输入怎么摆（含仅用户调用技能）→ 环境与路径 → 模型与凭据 → 判据与无关动作 →「跑不了原样」那几条怎么写（单独一节）→ 跑测（超时、调试与验收）。现有七节里重复、交叉的内容并进对应节。
- **「不同测试方式怎么选」的选型规则**：单轮用例用 `input.prompt`；多轮用例默认用自主模拟（`input.prompt` ＋ `user_simulator.scenario`，scenario 写事实、回答规则、何时停）；只有整条用例的用户台词在写用例时已全部确定、不依赖被测回答的，才用 `input.turns` 固定台词；个别轮次必须是固定一句话时用固定 `content`（混合），其余轮由模拟用户接。
- **配套判据写法**（写在同一节）：选定模拟用户后，判据只评价被测、不钉模拟用户会说的台词、不依赖轮数；运行中模拟用户跑偏算用例设计问题。
- **后续**：票「方案说明.md 新增节与旧事实修正」（02）解除阻塞，按重排后的结构收多轮与模拟用户的事实、改旧事实行；票「第七份「说明」块的多轮用户侧写法」（01）解除阻塞。
