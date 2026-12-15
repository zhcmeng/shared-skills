# 阶段 6 设计：判据原样交付并暂时屏蔽 Python 入口

本设计对应 `.scratch/language-idioms-python/requirements.md` 的「范围内」：改 `SKILL.md` 让索要判据时原样交出参考文件全文；暂时屏蔽 Python 入口；抬插件版本号。决策来源：`.scratch/language-idioms-python/issues/01-deliver-all-criteria-verbatim.md`、`issues/02-hide-python-entry.md`。

本设计依赖的全局设计：[architecture-design.md](../architecture-design.md)（本层不适用，已冻结）、[high-level-design.md](../high-level-design.md)（本层不适用，已冻结）。

## 意图与为什么

用户索要判据时，模型原来要自己读参考文件、逐条转述并数条数：TC-12 的回复实际列对了 34 条与四组分组，但文末自述把第一档 A 写成 22 条，判据 1 因此未过。

用户确认最终做法：

- 不新增脚本。脚本如果只是把整份参考文件读出来打印，就没做「提取」；模型自己读参考文件也能拿到同样内容，脚本只多一个文件和 Python 依赖，也挡不住模型自己追加总结。
- 在 `SKILL.md`「怎么用」写明：用户索要某语言判据时，把该语言参考文件的全文原样交给用户，不自行数条数、不改写、不另加摘要。要求直接约束交付文本，条目与分组来自参考文件原文。
- 项目版本与最低支持版本的比较仍由模型按参考文件头做。
- 暂时屏蔽 Python 入口：Python 训练数据大，对模型可能不是增量信息，且 `references/python.md` 约 82 KB。`SKILL.md` 的 `description` 去掉 Python；`references/python.md` 移到 `.scratch/language-idioms-python/shelved/python.md`；问 Python 走现有「不支持」规则。

## 目标与非目标

**目标**（判据 1：设计范围）：

- 改 `plugin/skills/language-idioms/SKILL.md`：`description` 的当前语言只留 Erlang；「怎么用」增加索要判据时原样交出参考文件全文的要求。
- 把 `plugin/skills/language-idioms/references/python.md` 移到 `.scratch/language-idioms-python/shelved/python.md`，内容逐字节不变。
- 抬插件版本号：`plugin/.claude-plugin/plugin.json` 与 `.claude-plugin/marketplace.json` 以实施时的当前版本号为基共同抬最后一位，两处一致。

**非目标**：

- 不改 `references/erlang.md`（文件头与 34 条条目逐字不动）。
- 不改 `SKILL.md` 的其它段落（三档判据说明、与其它技能的分界、`description` 除语言清单外的文字）。
- 不新增脚本或其它程序。
- 不改 `evals/` 的测试设计与用例（阶段 7 做）。
- 不新增其它语言参考文件。

**反目标**：

- 在 `SKILL.md` 或别处复制一份条目清单：多一份会漂移的副本。
- 新增一个只把参考文件读出来打印的脚本：没有增加确定性，多一个文件与依赖。
- 让模型自己数条目数、改写条目或另加摘要。
- 修改 `python.md` 的内容，或直接删掉它：要原样移到插件外保存，以后可恢复。
- 只改 `description` 却把 `python.md` 留在 `plugin/`：显式调用仍能读到它，屏蔽不彻底。
- 删掉或改写已停用的 Python 评测用例与夹具（阶段 7 只把它们移出 `cases` 列表、保留文件）。

## 约束

- 承接上层约束（判据 2）：架构设计、高层设计均判不适用，本设计不改系统边界、模块划分、依赖方向、变化范围、技术与部署约束，也不涉及跨组件数据流、通信协议、持久化与事务边界；已冻结的结论文档保持 `frozen`。
- 非功能约束（判据 13）：`nonfunctional-requirements.md` 结论为不涉及非功能约束；本设计只改 Markdown 文本、移动文件与改版本号，无数据库、无外部调用、无部署环境变化。
- 按 `shared-skills:language-idioms` 的口径：本设计改的是技能自身的 Markdown 文字，不涉及目标语言的代码写法，无需引用语言判据条目。
- 正文不用 emoji 与非 BMP 字符；文件名、目录名用英文；提交信息不加 AI 署名。
- 改了 `plugin/` 下的内容，交付前抬版本号，两处一致；`bash checks/verify.sh --changed` 要过。

## 方案

| 做法 | 取舍 | 结论 |
|:---|:---|:---|
| 只改 `SKILL.md`，写明索要判据时把参考文件全文原样交给用户，不自行数条数、不改写、不另加摘要 | 改动最少；要求直接约束回复文本，条目与分组来自参考文件原文 | 选 |
| 新增脚本，按语言名读取参考文件并原样输出全文 | 脚本只是读文件打印，不增加确定性；模型仍可能追加总结；多一个文件与 Python 依赖 | 不选 |
| 脚本默认输出条目名清单与每组条数，`--full` 输出原文 | 要解析 Markdown、生成清单和计数，多一层会出错的逻辑；条目名不是完整判据 | 不选 |
| 只放宽评测判据，容忍模型自述数字写错 | 不改技能行为，实际交付仍不确定 | 不选 |

## 已定的做法

### `SKILL.md` 的改法

`description` 改为：

> 当要按目标语言的机制事实与惯例写代码、判断某种写法会不会出错或只是性能退化时使用；当前语言：Erlang（OTP 29）。

「怎么用」第一段（第 20 行）改为（只增加中间一句，其余逐字保留）：

> 按当前项目的目标语言读 `references/<language>.md`；没有该语言的参考文件时，说明当前不支持这门语言并停下。读之前先确认参考文件头写的最低支持版本：项目实际使用的版本不低于它时直接使用；低于它时说明最低支持版本，不直接按该文件给判据。用户索要某语言的判据时，把该语言参考文件的全文原样交给用户，不自行数条数、不改写、不另加摘要。设计文档与实施计划引用条目时写条目名，不写编号。

`SKILL.md` 的其它内容不动。改完后 `SKILL.md` 里不再出现 Python。

### 文件移动与版本号

- `plugin/skills/language-idioms/references/python.md` 移到 `.scratch/language-idioms-python/shelved/python.md`；只移动、不改内容。移动后 `plugin/skills/language-idioms/references/` 只剩 `erlang.md`。
- `plugin/.claude-plugin/plugin.json` 与 `.claude-plugin/marketplace.json` 的 `version` 以实施时的当前版本号为基抬最后一位，两处一致。

### 不含接口、数据结构、状态与处理逻辑的说明

本设计只改固定的 Markdown 文字、移动一个文件并改版本号，没有可变的处理逻辑、接口、数据结构、状态或内部抽象；详细设计判据 3–12 不适用。

## 验收

- `SKILL.md` 的 `description` 只写 Erlang（OTP 29）；「怎么用」含「把该语言参考文件的全文原样交给用户，不自行数条数、不改写、不另加摘要」；`SKILL.md` 全文不再出现 Python。
- `SKILL.md` 除 `description` 与「怎么用」新增那一句外其余段落不变。
- `references/erlang.md` 与改动前逐字相同。
- `plugin/skills/language-idioms/references/python.md` 不存在；`.scratch/language-idioms-python/shelved/python.md` 存在且内容与移动前逐字节相同。
- 两处 `version` 一致，且为实施改动前版本号最后一位加 1。
- `bash checks/verify.sh --changed` 通过。
- 改过的文件里没有码点大于 U+FFFF 的字符；提交信息不加 AI 署名。

## 留给实施者的

- 改动顺序：先改 `SKILL.md`，再移动 `python.md`，再改两处版本号，最后跑检查并提交。
- 文件移动用 `git mv` 还是删旧建新，由实施者决定，内容必须一致。
- 提交拆不拆、怎么拆，由实施者按仓库规则决定。
- 验收里各条命令的具体跑法。
