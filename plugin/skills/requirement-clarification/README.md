# requirement-clarification

只做非功能约束的上下文技能：提供一份全量 18 条问题清单，供宿主技能读取。

这份 README 是给人看的。Claude 跑这个技能时不读它，读的是 [SKILL.md](./SKILL.md) 与它指向的 [references/checklist.md](./references/checklist.md)。

## 什么时候会触发

- 检查非功能约束是否定清
- 补性能上限、并发和超时、数据规模这些数字
- 开工前把非功能需求过一遍

也可以点名调用：随插件安装时是 `/shared-skills:requirement-clarification`。

## 怎么用

宿主技能读取清单，按当前实际情况筛选——程序形态（服务端、CLI、批处理）、有无数据库、有无外部调用、部署环境——筛出的条目逐条问。宿主有自己的询问规则时，以宿主为准。

答案落成「必须 / 禁止 + 数字或口径」，不写「尽量」「注意」。筛出的条目全部有答案才算完成；用户坚持答不出时，技能声明需求不完整并停止。

手动调用时，当前对话的模型充当宿主。

## 不做什么

- 不写测试用例：那归 `test-case-design`。
- 不做压力测试：那归 `grilling`。
- 不管功能需求与范围边界、输入边界。
- 不写文件、不独立出文档。
- 不发起对话、不接管询问。

## 文件结构

```text
skills/requirement-clarification/
├── README.md                  你正在读的这份（Claude 不读）
├── SKILL.md                   主流程入口，会读 references/checklist.md
└── references/
    └── checklist.md           全量 18 条问题清单
```

## 来源

内容据一份生命周期信息模型文档的 §2.2 整理。
