# 需求：评测技能路径可移植

Status: ready

## 范围内

- 在 `evals/coding-workflow-rules/eval.yaml` 里，四个第三方技能（`wayfinder`、`brainstorming`、`writing-plans`、`executing-plans`）的路径改用占位符（如 `@USERPROFILE@`），不写死用户名。
- 新增准备脚本：按当前用户的用户目录把占位符替换成实际路径，生成同目录的 `eval.local.yaml`。
- `eval.local.yaml` 加入 `evals/coding-workflow-rules/.gitignore`，不入库。
- `eval.yaml` 本身不改写，跑完无需恢复；每次跑测前执行一次准备脚本。
- 实施方案规格说明的跑法改为：先执行准备脚本，再用生成的 `eval.local.yaml` 跑测；报告落点与三遍样本的要求不变。
- 准备脚本做成所有评测目录通用：仓库内任意 `eval.yaml` 都能处理。
- 验收覆盖换机器：在一台新机器或新的检出位置，拿到仓库后按新跑法直接跑通，不需要手改配置。
- `plain-language/test-case-design/Implementation Specification.md` 里的跑测命令示例一并改为不写死用户名的写法。
- `plugin/skills/test-case-design/references/评测方案/skill-up/方案说明.md` 同步改为新做法：第三方技能从本机已安装插件缓存取，用用户目录占位符加准备脚本生成本地配置；不把「随材料带副本」当默认做法——副本不会随第三方技能的版本更新，同步麻烦且容易跑成旧测试。

## 范围外

- 不改 skill-up 的程序或配置解析规则。
- 不改评测的用例、判据、夹具与测试设计文档的内容。
- 不把第三方技能复制进仓库。
- 不改变夹具的规则拼合文本与同步方式。

## 触发条件

- 在本机跑评测之前。

## 输入边界

- 输入：`evals/coding-workflow-rules/eval.yaml` 与当前用户的用户目录。
- 占位符名与脚本落点由设计阶段定，不影响结果。

## 正常结果

- 执行准备脚本后生成 `eval.local.yaml`，四条第三方技能路径指向当前用户下的插件缓存。
- `skill-up validate` 能加载生成的配置。

## 异常结果

- 插件缓存里找不到对应技能时，准备脚本报错退出，不生成可用的本地配置。

## 验收口径

- `eval.yaml` 四条路径不含具体用户名。
- 执行准备脚本后生成的 `eval.local.yaml` 四条路径指向当前用户下的插件缓存。
- `eval.local.yaml` 被 `.gitignore` 挡住，`git status` 里不出现；`eval.yaml` 保持占位符写法，跑测不改写它。
- 按新跑法在 `coding-workflow-rules` 评测上跑通。
- 在一台新机器或新的检出位置，按新跑法直接跑通，不需要手改配置。
- `plain-language/test-case-design/Implementation Specification.md` 的跑测命令示例不含具体用户名。
- 方案说明不再把「第三方技能随评测材料带副本」作为默认做法；核对句允许本机生成的本地配置含绝对路径，但要求它不入库。
