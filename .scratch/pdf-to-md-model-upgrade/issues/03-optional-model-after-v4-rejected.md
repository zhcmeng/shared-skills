# 普通模式的可选模型怎么办

Type: grilling
Status: resolved

## Question

用户定的是「`PP-StructureV3` 一起换成 `PP-StructureV4`」，但票 01 实测发现 `PP-StructureV4` 被服务拒了：`HTTP 400  code=10007  模型传参错误`。同一时刻 `PP-StructureV3` 提交成功。

所以普通模式那个可选项现在怎么办？

- A. 保留 `PP-StructureV3`，文档照旧，等 V4 在服务上真正可用再换。
- B. 去掉这个可选项，脚本和文档里只留 `PaddleOCR-VL-1.8`。
- C. 脚本里同时写上 V4 和 V3 两个可选项，由 `--model` 选。

### 已定边界

- 脚本里写死带版本号的模型名，不做新旧并存，也不去问服务「有哪些模型可用」。
- 不实测 V4 的其他写法。接口文档给出的名字就是 `PP-StructureV4`，服务返回 10007，说明这个名字当前不被接受。

## Answer

定：**保留 `PP-StructureV3`，脚本和文档都不动。**

- 脚本里本来就没有 `PP-StructureV3` 这个常量，它只出现在 SKILL.md 的参数说明和「两个模型怎么挑」一节里，以及 `convert.py:105` 的一行注释。保留它等于这一处不改。
- `PP-StructureV4` 被服务拒绝（票 01 实测：HTTP 400，code=10007），写进文档会让照着传的人拿到报错。
- 去掉这个可选项会砍掉一个还能用的模型：票 01 实测 `PP-StructureV3` 提交成功，1 页用时 1 秒。
- 等 `PP-StructureV4` 在服务上真正可用（再实测一次不再返回 10007）再换，届时一并改文档。
