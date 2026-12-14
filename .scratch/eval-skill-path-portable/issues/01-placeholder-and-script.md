# 占位符与准备脚本

Type: grilling
Status: resolved

## Question

评测配置里第三方技能的路径如何与本机用户名、检出位置解耦？可选做法：技能复制进仓库用相对路径、占位符加准备脚本生成本地配置、写死本机绝对路径。

## Answer

用户选定方案 2：`eval.yaml` 写占位符；新增准备脚本，按当前用户的用户目录把占位符替换成实际路径，生成同目录的 `eval.local.yaml`；`eval.yaml` 本身不改写，跑完无需恢复；`eval.local.yaml` 加入 `.gitignore`，不入库。
