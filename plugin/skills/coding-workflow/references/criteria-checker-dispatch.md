# criteria-checker 的派单、分拣、复检与判据导出

技术检查派 `criteria-checker` 核对判据时照本文；阶段 1、2 与开发阶段都适用。判据导出另见「判据导出」一节。

## 派单

- 用 `Agent` 工具，`subagent_type: "shared-skills:criteria-checker"`。
- 不传 `model` 参数，只有用户当次明确指定别的模型时才在 `Agent` 调用里显式传 `model`。
- 派单消息给出被审文档、本层 `criteria.md`（在对应设计技能的 `references/criteria.md`）、依据文档的绝对路径；被审文档与依据文档的清单见对应设计技能的「怎么用」一节。
- 代码根目录可选，给了才查。
- 目标语言在 `shared-skills:language-idioms` 的 `references/` 有对应判据文件时，把该文件路径随本层 `criteria.md` 一并给出。

## 不符合项的分拣

`criteria-checker` 回不符合项时，主模型逐条核实、不盲改：

- 确属违反判据的按「改法要点」或等价改法改；
- 经核实属误报或越层的意见不改，向用户交代时写明不采纳及依据；
- 能按判据和依据定的事项本轮定掉。

## 复检

每轮改完用 `SendMessage` 唤醒同一个 `criteria-checker` 复检（告知本轮改动处），可反复进行、不限次数，直到回 `判据核对通过`；复检只核改动处与直接牵动处。

## 判据导出

用户或宿主另派的外部检查需要把判据作为额外输入时（不在 `criteria-checker` 核对流程内），直接在该检查的派单消息里给出对应层的 `criteria.md` 判据：按条目名整条原样给出，不改格式、不删减。
