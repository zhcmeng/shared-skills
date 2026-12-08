# 评测方案支持哪些 runtime

Type: grilling
Status: resolved

## Question

`usage-notes.md` 要不要写 docker 与 OpenSandbox 档的行为？本技能的评测方案用哪一档 runtime？

## Evidence

- 九份 `eval*.yaml` 零 `runtime` 字段，默认 `none`（命令在宿主机上跑）。
- 设计原拟补一条「docker 与 OpenSandbox 档下文件类判据判的是沙箱内工作区」。用户 2026-12-08 指出：本技能不支持 docker 和沙箱方式，这一点要明确写出，避免模型走偏。
- `usage-notes.md` 现有三处涉及这两档：第 40 行「两档没验证」的尾巴、第 57 行 `opensandbox runtime` 条目、第 68 行 `.ps1` 判官的举例。

## Answer

- **本技能只用 `none` runtime**：不走 docker，也不走 OpenSandbox 沙箱；写第七份时不要往这两档配。
- `usage-notes.md` **开头写一条适用范围**，只写在这一处，别的文档不重复；第 57 行条目补「（本技能不用，只用 `none`）」；第 40 行末尾「`docker` 与 `opensandbox` 两档没验证，要保险仍可走用例配置的 `context.files` 逐条写，不指夹具目录」删掉。
- 原拟补的 docker/OpenSandbox 文件判据事实**不写**；`repo_fixture` 那条只写 `none` 档的事实。
- 文档示例里的「短信网关沙箱」是被测项目自己的环境项，与 skill-up 的 runtime 无关，不动；`SKILL.md` 的 Docker 是「六份通用稿不许出现的词」，不动。

本票的落地设计见 `stages/stage-design-3.md` 的 usage-notes 一节。
