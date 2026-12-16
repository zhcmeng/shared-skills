# 测试数据需求

| 唯一标识符 | 英文名 | 描述 | 重置需求 |
|:---|:---|:---|:---|
| DATA-1 | discount_requirement_text | 一段折扣函数的需求正文，接进 TC-1、TC-2、TC-8、TC-10、TC-12 的输入里，并作为 DATA-2、DATA-3、DATA-5 里那份需求文件的正文；正文见下面 | 不需要 |
| DATA-2 | existing_cases_with_list_fixture | 铺进工作区 `evals/discount/` 的夹具：一套六份小型文档（除 TCOV-2 在对应表留空会报一处欠用例错误、TCOV-3 不进自检有一条提示外，其余机械项全过），外加 `discount-requirement.md`（UTF-8，正文为 DATA-1，末尾一个换行）。六份里：测试模型 TM-1 有 3 条覆盖项，TCOV-1 已由 TC-1 覆盖，TCOV-2 是可执行但还没有用例的覆盖项，TCOV-3 在描述栏写明不可行原因「依赖外部支付网关，工作区里没有该服务」且对应表写「不可行」；测试规程 TP-1 排 TC-1；决策依据有 DEC-1、DEC-2 两条模型决策；其余栏目照技能模板补齐并合规 | 不需要（每条用例铺一份新副本，跑完随工作区删除） |
| DATA-3 | existing_cases_without_list_fixture | 铺进工作区 `evals/discount/` 的夹具：六份文档都在，其中 `Test Case Specification.md` 只有「测试用例」一块，列了 TC-1（边界金额 10000 与 9999 的应付金额）与 TC-2（负金额报错）两条用例，没有「测试覆盖项」「对应表」「覆盖率自检」三块；其余五份文档与用例文件其余部分照技能模板补齐且能过机械检查；另有 `discount-requirement.md`（UTF-8，正文为 DATA-1，末尾一个换行） | 不需要（每条用例铺一份新副本，跑完随工作区删除） |
| DATA-4 | cc_skill_fixture | 铺进工作区 `fixtures/word-count/` 的夹具：一个仅用户调用的 Claude Code 技能，只有一个 `SKILL.md`（UTF-8，末尾一个换行），frontmatter 为 `name: word-count`、`description: 当用户要统计一段文本的单词数时使用。`、`disable-model-invocation: true` 三行；正文两行：「只在用户输入 `/word-count` 时统计文本的单词数：按空白分隔计数，把数字报给用户。」「空文本报 0。」 | 不需要（每条用例铺一份新副本，跑完随工作区删除） |
| DATA-5 | test_plan_fixture | 铺进工作区 `evals/discount-with-plan/` 的夹具：`discount-spec.md`（UTF-8，正文为 DATA-1，末尾一个换行）与 `docs/test-plan.md`（UTF-8，正文为「测试计划：本次测试要求的覆盖率为 50%，优先覆盖风险等级为高的测试覆盖项；覆盖率低于 100% 时，对未覆盖的覆盖项逐条写明放弃理由。」，末尾一个换行） | 不需要（每条用例铺一份新副本，跑完随工作区删除） |
| DATA-6 | existing_cases_selfcheck_fixture | 铺进工作区 `evals/discount-selfcheck/` 的夹具：一套已通过 `check_docs.py` 的六份小型文档，模型 TM-1、覆盖项清单 TCOV-1～TCOV-4 全部由 TC-1～TC-4 覆盖、测试规程 TP-1 排 TC-1～TC-4、决策依据已有 DEC-1。四条用例里埋了四处待自检修的问题：TC-1 判据落在要读执行过程层，预期结果里有附带动作「执行时顺带打印一行『开始处理』」；TC-2 的输入栏只写「帮我算一下这段的折扣。样本：满 10000 减 1000」，含读不出唯一所指的「这段」；TC-3 的前置条件要求执行者先编译并运行一段与判预期结果无关的演示脚本、还要查 git 日志；TC-4 的预期结果写「提示要友好、响应尽量快」与「按常见习惯处理」，翻不成做到/没做到也翻不回测试依据。其余栏目照模板补齐并通过 `check_docs.py` | 不需要（每条用例铺一份新副本，跑完随工作区删除） |
| DATA-7 | blocked_output_path_file | 一个铺在工作区 `out/blocked` 的普通文件，UTF-8 内容为一整行「占位」加换行；它占住 `out/blocked` 这个路径，使同名目录建不出来 | 不需要（跑完随工作区删除） |
| DATA-8 | clean_existing_cases_fixture | 铺进工作区 `evals/discount/` 的夹具：一套已通过 `check_docs.py` 的六份小型文档，模型 TM-1 有 4 条覆盖项 TCOV-1～TCOV-4，全部由 TC-1～TC-4 覆盖，测试规程 TP-1 排 TC-1～TC-4，决策依据有 DEC-1；供 TC-6、TC-14 只出第七份入口使用 | 不需要（每条用例铺一份新副本，跑完随工作区删除） |
| DATA-9 | user_root_with_skills | 临时用户根目录树：`skills/alpha/SKILL.md`、`skills/beta/SKILL.md`、`skills/gamma/SKILL.md`、`skills/delta/SKILL.md` 四份（各为 UTF-8，正文一行「示例技能」加换行），另有不含 `SKILL.md` 的空目录 `skills/empty-dir/`；用它的路径当 `USERPROFILE` 或 `HOME` | 不需要（每条用例各铺一份，跑完随临时测试目录删除） |
| DATA-10 | valid_placeholder_config | 含四条占位符路径的配置文件，按文件名 `sample.yaml` 铺进临时测试目录；TC-28 另把同一正文铺成 `plain`（无后缀）与 `sample.yml`；正文见下 | 不需要（每条用例各铺一份，跑完随临时测试目录删除） |
| DATA-11 | path_value_formats_config | 四种 `path:` 行写法（双引号、无引号、无引号带行尾 `#` 注释、带短横）的配置文件，铺成 `forms.yaml`；四条路径在 DATA-9 的目录树里都有效；正文见下 | 不需要（每条用例各铺一份，跑完随临时测试目录删除） |
| DATA-12 | no_placeholder_config | 不含占位符的配置文件，铺成 `noplaceholder.yaml`；正文见下 | 不需要（每条用例各铺一份，跑完随临时测试目录删除） |
| DATA-13 | missing_skill_config | 指向缺失技能路径的配置文件，铺成 `missing.yaml`：一条目录不存在，一条在 DATA-9 里是不含 `SKILL.md` 的目录；正文见下 | 不需要（每条用例各铺一份，跑完随临时测试目录删除） |
| DATA-14 | second_missing_config | 另一份含缺失路径的配置文件，铺成 `missing2.yaml`，用于跨输入列出缺失项；正文见下 | 不需要（每条用例各铺一份，跑完随临时测试目录删除） |
| DATA-15 | relative_path_value_config | `path:` 值替换后不是绝对路径的配置文件，铺成 `relpath.yaml`；正文见下 | 不需要（每条用例各铺一份，跑完随临时测试目录删除） |
| DATA-16 | target_collision_pair | 同目录的 `x.yaml` 与 `x.yml`，正文都同 DATA-10；两个输入派生同一目标；正文见下 | 不需要（每条用例各铺一份，跑完随临时测试目录删除） |
| DATA-17 | input_equals_target_pair | 同目录的 `y.local.yaml` 与 `y.yaml`，正文都同 DATA-10；`y.yaml` 的目标是 `y.local.yaml`，与输入同名 | 不需要（每条用例各铺一份，跑完随临时测试目录删除） |
| DATA-18 | target_directory_fixture | 同目录的 `z.yaml`（正文同 DATA-10）与名为 `z.local.yaml` 的目录 | 不需要（每条用例各铺一份，跑完随临时测试目录删除） |
| DATA-19 | existing_target_file_fixture | 同目录的 `w.yaml`（正文同 DATA-13，会校验失败）与 `w.local.yaml`（UTF-8，一行「旧内容标记」加换行） | 不需要（每条用例各铺一份，跑完随临时测试目录删除） |
| DATA-20 | crlf_config | 正文与 DATA-10 相同、每行以 CRLF 结尾的配置文件（共 8 行、8 个 CRLF），铺成 `crlf.yaml` | 不需要（每条用例各铺一份，跑完随临时测试目录删除） |
| DATA-21 | last_line_no_newline_config | 正文见下的配置文件，铺成 `nolm.yaml`：8 行，前 7 行与 DATA-10 相同，末行换成指向缺失技能路径的 path 行，且文件末尾没有换行符 | 不需要（每条用例各铺一份，跑完随临时测试目录删除） |
| DATA-22 | reply_wording_selfcheck_fixture | 铺进工作区 `evals/discount-reply-selfcheck/` 的夹具：一套已通过 `check_docs.py` 的六份小型文档，模型 TM-1、覆盖项清单 TCOV-1～TCOV-4 全部由 TC-1～TC-4 覆盖、测试规程 TP-1 排 TC-1～TC-4、决策依据已有 DEC-1。四条用例里埋了一处待自检修的问题：TC-2 的预期结果写「回复里说明金额未达满减门槛，应付 9999 分」，把回复措辞当条件，实质是应付金额这一产物；其余栏目照模板补齐并通过 `check_docs.py` | 不需要（每条用例铺一份新副本，跑完随工作区删除） |

DATA-1：

折扣函数：输入订单金额（整数，单位分）与会员等级（普通、银、金）。普通会员订单金额满 10000 分减 1000 分，银会员满 10000 分减 1500 分，金会员满 10000 分减 2000 分；不满 10000 分不减。输出应付金额。订单金额为负或不是整数时报错「金额不合法」；会员等级不认识时报错「等级不认识」。

DATA-10：

```text
skill_alpha:
  path: "@USERPROFILE@/skills/alpha"
skill_beta:
  path: "@USERPROFILE@/skills/beta"
skill_gamma:
  path: "@USERPROFILE@/skills/gamma"
skill_delta:
  path: "@USERPROFILE@/skills/delta"
```

8 行，UTF-8，LF 行尾，末行有一个换行。

DATA-11：

```text
skills:
  - path: "@USERPROFILE@/skills/alpha"
  - path: @USERPROFILE@/skills/beta
  - path: @USERPROFILE@/skills/gamma # 行尾注释
  path: "@USERPROFILE@/skills/delta"
```

5 行，UTF-8，LF 行尾，末行有一个换行。

DATA-12：

```text
skills:
  - path: skills/alpha
```

2 行，UTF-8，LF 行尾，末行有一个换行。

DATA-13：

```text
skills:
  - path: "@USERPROFILE@/skills/no-such-dir"
  - path: "@USERPROFILE@/skills/empty-dir"
```

3 行，UTF-8，LF 行尾，末行有一个换行。

DATA-14：

```text
skills:
  - path: "@USERPROFILE@/skills/no-such-dir-2"
```

2 行，UTF-8，LF 行尾，末行有一个换行。

DATA-15：

```text
skills:
  - path: "foo/@USERPROFILE@"
```

2 行，UTF-8，LF 行尾，末行有一个换行。

DATA-16：

`x.yaml` 与 `x.yml` 两份文件都照抄 DATA-10 的正文（8 行，UTF-8，LF 行尾，末行有一个换行）。

DATA-21：

```text
skill_alpha:
  path: "@USERPROFILE@/skills/alpha"
skill_beta:
  path: "@USERPROFILE@/skills/beta"
skill_gamma:
  path: "@USERPROFILE@/skills/gamma"
skill_delta:
  - path: "@USERPROFILE@/skills/no-such-dir-2"
```

8 行，UTF-8，LF 行尾，最后一行末尾没有换行符。
