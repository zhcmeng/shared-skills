# 辅助脚本与平台说明放在哪一侧

Type: grilling
Status: open
Blocked by: 02

## Question

`test-case-design` 下面有三类跟落成／跑测沾边的辅助物：`references/评测方案/skill-up/prepare-local.sh`（跑测前把 `@USERPROFILE@` 换成本机路径、生成 `eval.local.yaml`）、`references/harness/claude-code/说明.md`（Claude Code 下输入栏与环境项怎么写）、`scripts/check_landing.py`（落成后的编号对账）。要定：

1. `prepare-local.sh` 归哪边：按 12-09「运行与配置知识迁进 skill-upper」，是否迁到 `skill-upper`，`test-case-design` 只保留占位符、本地配置不入库、第七份里怎么写落点这些设计约定并指向它；迁移时调用路径与文档引用怎么改；
2. `harness/claude-code/说明.md` 归哪边：它的「输入栏怎么写」「环境项怎么写」是设计规则，机制事实与 `skill-upper` 的 `runtime-behavior.md`「Skill installation」「User invocation」重复——是否留在 `test-case-design`、只把机制事实改为引用；
3. `check_landing.py`（以及 `check_docs.py`、`issue_ids.py`）分别归哪边、`skill-upper` 落成后该调用哪个；
4. 两边 `references/` 有没有其它也是「操作」却住在 `test-case-design` 的文件要一起归位。
