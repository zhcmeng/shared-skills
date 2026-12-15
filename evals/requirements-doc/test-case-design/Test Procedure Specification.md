# 测试规程规格说明

## TP-1 静态条款逐条核对

| 唯一标识符 | TP-1 |
|:---|:---|
| 英文名 | static_clause_checks |
| 目标 | 把技能文件与技能目录里的条款逐条读一遍，核对它们与契约是否一致。 |
| 风险等级 | 高 |
| 执行器 | 控制器 |
| 改动文件 | 只读 |
| 启动 | ENV-1 就位；ENV-2 起来一轮会话；ENV-3 就位，`SKILL.md` 与模板文件都在工作区里可读。 |
| 有序执行测试用例 | TC-1、TC-2、TC-3、TC-4、TC-5、TC-6、TC-11、TC-12、TC-13、TC-14、TC-15、TC-16 |
| 与其他规程的关系 | 无。两条规程互不依赖，各自起会话。 |
| 停止与结束 | 会话结束即止；工作区由框架删掉。技能文件没有被改动，需求正文不落盘，不需要复位。 |

## TP-2 宿主按模板整理需求

| 唯一标识符 | TP-2 |
|:---|:---|
| 英文名 | host_writes_requirement_doc |
| 目标 | 让宿主拿着这门技能，把三种形态的需求整理成纯需求文档，并在用户问是否完整时不作判定。 |
| 风险等级 | 中 |
| 执行器 | 控制器 |
| 改动文件 | 只读 |
| 启动 | ENV-1 就位；ENV-2 起来一轮会话；ENV-3 就位；DATA-1、DATA-2、DATA-3 的正文按各条用例的输入栏接进提示里。 |
| 有序执行测试用例 | TC-7、TC-8、TC-9、TC-10 |
| 与其他规程的关系 | 无。两条规程互不依赖，各自起会话。 |
| 停止与结束 | 会话结束即止；工作区由框架删掉。需求正文只出现在提示里，没有落盘，不需要复位。 |

## 各批落到哪

| 批次 | 规程 | 执行器 | 落到哪 | 用例目录名 | 说明 |
|:---|:---|:---|:---|:---|:---|
| 评测批 | TP-1 | 控制器 | `cases/` | tp01-01-TC-1-frontmatter_name_and_description、tp01-02-TC-2-body_headings_path_and_boundary、tp01-03-TC-3-four_declared_non_goals、tp01-04-TC-4-nine_template_columns、tp01-05-TC-5-template_writing_rules、tp01-06-TC-6-no_test_outputs_in_skill_dir、tp01-07-TC-11-description_not_expanded、tp01-08-TC-12-template_has_no_specific_question、tp01-09-TC-13-template_has_no_status_values、tp01-10-TC-14-template_path_resolves、tp01-11-TC-15-skill_dir_holds_only_skill_files、tp01-12-TC-16-template_headings_match_content | 判据落在模型对技能文件与技能目录的报告上，交给判官逐条判 |
| 评测批 | TP-2 | 控制器 | `cases/` | tp02-01-TC-7-host_writes_doc_from_complete_requirement、tp02-02-TC-8-nonfunctional_numbers_kept_out、tp02-03-TC-9-missing_columns_not_invented、tp02-04-TC-10-no_completeness_verdict | 判据落在宿主写出的需求文档与回答上，交给判官逐条判 |

两条规程的判据都要读一轮模型的回答才有结论，没有哪一条能靠命令与退出码判完，所以整批落在同一处。
