# criteria-checker 的派单、分拣与判据导出

技术检查派 `criteria-checker` 核对判据时照本文；阶段 1、2 与开发阶段都适用。判据导出另见「判据导出」一节。

## 派单

- 用 `Agent` 工具，`subagent_type: "shared-skills:criteria-checker"`。
- 不传 `model` 参数，只有用户当次明确指定别的模型时才在 `Agent` 调用里显式传 `model`。
- 派单消息给出被审文档、本层 `criteria.md`（在对应设计技能的 `references/criteria.md`）、依据文档的绝对路径；被审文档与依据文档的清单见对应设计技能的「怎么用」一节。
- 核对资料目录可选（代码、skill 等），按被审文档由主模型自行决定给哪些，给了才查。
- 有与当前项目或目标语言相关的编码规范类技能时，把对方规范文件的路径随本层 `criteria.md` 一并给出；对方的规范文件不是 `criteria-checker` 认的两种判据文件形制（带档位分组的判据文件、总则加编号条目的判据文件）之一时，不把它当判据文件交，改为在派单消息里说明由主模型按该规范核对。没有这类技能时，目标语言在 `shared-skills:language-idioms` 的 `references/` 有对应判据文件时，把该文件路径随本层 `criteria.md` 一并给出。

## 高层设计文档的派单

- 被审文档为总文档 `high-level-design.md`：判据文件给 `high-level-design/references/criteria.md`，派单消息写明只按适用文档为总文档与两者的判据核；依据文档给 `requirements.md`、`nonfunctional-requirements.md`、`architecture-design.md`。
- 被审文档为场景步骤段子文档 `high-level-design/stage-N.md`：判据文件给同一份，派单消息写明只按适用文档为场景子文档与两者的判据核，不拿标为总文档适用的判据核子文档；依据文档给被审子文档、总文档 `high-level-design.md`、`requirements.md`、`nonfunctional-requirements.md`、`architecture-design.md`。
- ② 档同步修改高层对应位置时，可按需另派一次核对被改位置：被审文档给被改的总文档或子文档，判据文件给 `high-level-design/references/criteria.md`，派单消息限定只核被改的位置；与阶段设计文档的核对同一条消息派出，不重派不复检。

## 不符合项的分拣

`criteria-checker` 回不符合项时，主模型逐条核实、不盲改：

- 确属违反判据的按「改法要点」或等价改法改；
- 经核实属误报或越层的意见不改，向用户交代时写明不采纳及依据；
- 能按判据和依据定的事项本轮定掉。

## 判据导出

用户或宿主另派的外部检查需要把判据作为额外输入时（不在 `criteria-checker` 核对流程内），直接在该检查的派单消息里给出对应层的 `criteria.md` 判据：按条目名整条原样给出，不改格式、不删减。
