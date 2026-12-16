# 详细设计文档栏目改为先读 brainstorming 原文，栏目名照英文

Type: grilling
Status: resolved

## Question

详细设计文档的六类栏目怎么固定？继续在 coding-workflow 里写中文列表，还是先读 `superpowers:brainstorming` 原文、栏目名照英文？

## Answer

### 已定（2026-12-15，用户）

- coding-workflow 不再列六类栏目的中文名称，也不替 brainstorming 解释每栏写什么。
- 写 `stages/stage-design-N.md` 之前，先读 `superpowers:brainstorming` 的 Written Design 一节；一级栏目的名称、顺序与每栏内容都照原文，不改写、不另起叫法。
- 栏目名用原文英文（intent and the why、goals, non-goals, anti-goals、constraints、approaches、the parts of the how they decided、what's left to the builder）；正文仍用中文。
- `shared-skills:detailed-design` 判据的落点仍写在 coding-workflow 里，用三个原文坐标：
  - 判据 1 进 `goals, non-goals, anti-goals` 栏；
  - 判据 2、13 进 `constraints` 栏；
  - 判据 3–12 按接口、数据结构与状态、处理逻辑与错误、抽象四组进 `the parts of the how they decided` 栏；
  - 判据 14、15 不设栏目，是全文要求。
- 方案栏要写几个方案、各自取舍与选定理由，按 brainstorming 的 Approaches 原文判，不在 coding-workflow 里重复。
- 评测改为两层核对：
  1. 会话记录里确实读了或调用了 `superpowers:brainstorming`；
  2. 产出的一级栏目与每栏内容与安装的 brainstorming 文本一致（判官读该技能当前文本核对）。
  TC-34、TC-58 里抄写的六类列表删掉；测试设计文档里同样的列表也改成引用原文。

### 确定性怎么保证

- 技能正文的硬前置：先读原文，再写；栏目名与内容照原文。
- 评测把「读了」与「产出与原文一致」都变成可检查的判据。
- coding-workflow 只保留自己新增的 detailed-design 判据落点，不再维护第二份六类内容。

### 要改的位置

- SKILL.md 第 3 节那段六类列表：改成「先读 Written Design 原文 + 栏目名照英文 + 判据落点」。
- SKILL.md 结尾「正文用中文」：补一句「`stages/stage-design-N.md` 的一级栏目名照 brainstorming 原文，用英文」。
- TC-34、TC-58：删掉六类中文列表，改成核对原文；保留 detailed-design 判据落点与「方案按 Approaches」的检查。
- 测试设计文档里凡列六类的，改成引用原文。

### 修订

本票修订票 17 的写法：票 17 把六类中文列表写进 coding-workflow；本票改为不在 coding-workflow 里列，改为写前读原文、栏目名照英文。

## Comments