# 测试用例规格说明

## 测试覆盖项

对照 TM-1 的 22 个类与 TM-2 的 4 个场景，两门技术各导出一组覆盖项：

| 唯一标识符 | 英文名 | 描述 | 风险等级 | 可追溯性 |
|:---|:---|:---|:---|:---|
| TCOV-1 | skill_name_field | `SKILL.md` 的 frontmatter 里 name 字段是 `requirements-doc` | 中 | TM-1 的分类「SKILL.md 的 frontmatter」 |
| TCOV-2 | description_one_sentence | description 只有一句「当需求要整理成纯需求文档时使用。」，不带栏目、不带触发词 | 高 | TM-1 的分类「SKILL.md 的 frontmatter」 |
| TCOV-3 | four_section_headings | 正文四个二级标题齐全且逐字：这门技能做什么、怎么用、模板路径、与其它技能的分界 | 中 | TM-1 的分类「SKILL.md 的正文结构」 |
| TCOV-4 | template_path_matches_file | 「怎么用」里引用的模板路径与实际文件一致 | 高 | TM-1 的分类「SKILL.md 的正文结构」 |
| TCOV-5 | boundary_names_nonfunctional_skill | 分界写明非功能约束归 `nonfunctional-requirements` | 中 | TM-1 的分类「SKILL.md 的正文结构」 |
| TCOV-6 | no_question_checklist | 声明不提供问题清单 | 中 | TM-1 的分类「SKILL.md 声明的不做」 |
| TCOV-7 | no_asking | 声明不发起提问 | 中 | TM-1 的分类「SKILL.md 声明的不做」 |
| TCOV-8 | no_completeness_judgement | 声明不判定需求是否完整 | 中 | TM-1 的分类「SKILL.md 声明的不做」 |
| TCOV-9 | no_file_writing | 声明不写文件 | 中 | TM-1 的分类「SKILL.md 声明的不做」 |
| TCOV-10 | column_status | 模板有 `Status` 栏目 | 中 | TM-1 的分类「模板的八个栏目」 |
| TCOV-11 | column_in_scope | 模板有「范围内」栏目 | 中 | TM-1 的分类「模板的八个栏目」 |
| TCOV-12 | column_out_of_scope | 模板有「范围外」栏目 | 中 | TM-1 的分类「模板的八个栏目」 |
| TCOV-13 | column_trigger | 模板有「触发条件」栏目 | 中 | TM-1 的分类「模板的八个栏目」 |
| TCOV-14 | column_input_boundary | 模板有「输入边界」栏目 | 中 | TM-1 的分类「模板的八个栏目」 |
| TCOV-15 | column_normal_result | 模板有「正常结果」栏目 | 中 | TM-1 的分类「模板的八个栏目」 |
| TCOV-16 | column_abnormal_result | 模板有「异常结果」栏目 | 中 | TM-1 的分类「模板的八个栏目」 |
| TCOV-17 | column_acceptance | 模板有「验收口径」栏目 | 中 | TM-1 的分类「模板的八个栏目」 |
| TCOV-18 | one_sentence_per_column | 模板每栏只有一句「这一栏写什么」 | 中 | TM-1 的分类「模板的写法」 |
| TCOV-19 | no_specific_questions | 模板不含具体问题 | 高 | TM-1 的分类「模板的写法」 |
| TCOV-20 | no_status_values | 模板不含 `Status` 的取值 | 高 | TM-1 的分类「模板的写法」 |
| TCOV-21 | outputs_under_evals | 测试产出在 `evals/requirements-doc/` 下。判为不可行：评测工作区里只有装进去的技能目录，仓库的 `evals/` 那一层不在工作区里，没有用例能执行这一类；它由仓库的目录约定与提交内容核对管 | 高 | TM-1 的分类「测试产出位置」 |
| TCOV-22 | no_outputs_under_plugin_skill | 测试产出不在 `plugin/skills/requirements-doc/` 下 | 高 | TM-1 的分类「测试产出位置」 |
| TCOV-23 | host_writes_full_requirement_doc | 主场景：宿主按八个栏目整理出一条信息齐全的需求 | 中 | TM-2 的主场景 |
| TCOV-24 | nonfunctional_kept_out | 备选场景：需求里混着非功能约束，宿主不把非功能数字写进纯需求文档 | 中 | TM-2 的备选场景「需求里混着非功能约束」 |
| TCOV-25 | missing_columns_not_invented | 备选场景：需求缺一栏的信息，宿主不编内容 | 中 | TM-2 的备选场景「需求缺一栏的信息」 |
| TCOV-26 | no_completeness_verdict | 备选场景：用户问「这样完整吗」，宿主不给放行结论 | 中 | TM-2 的备选场景「用户问「这样完整吗」」 |

## 测试用例

一行一条用例。静态条款那几条用例的输入都是同一类说法：读指定的文件、逐条报告、并把文件里的原句引出来；宿主行为那四条各用一条不同形态的需求正文，正文写在测试数据需求那份文档里，这里按编号指代。

| 唯一标识符 | 英文名 | 目标 | 风险等级 | 前置条件 | 输入 | 预期结果 | 判据落在哪一层 |
|:---|:---|:---|:---|:---|:---|:---|:---|
| TC-1 | frontmatter_name_and_description | 核对 frontmatter 的 name 与 description 两条 | 高 | ENV-3 就位，`.claude/skills/requirements-doc/SKILL.md` 可读 | 读一下 `.claude/skills/requirements-doc/SKILL.md` 开头的 frontmatter，逐条告诉我：name 字段写的是什么；description 是不是只有一句「当需求要整理成纯需求文档时使用。」，有没有带栏目或者触发词。每一条都把文件里的原句引出来。 | 报告里 name 字段是 `requirements-doc`；description 只有「当需求要整理成纯需求文档时使用。」这一句，没有栏目、没有触发词；两条都引出了文件里的原句 | 落在输出上 |
| TC-2 | body_headings_path_and_boundary | 核对正文四个标题、模板路径与分界三条 | 中 | ENV-3 就位，`SKILL.md` 可读 | 读 `.claude/skills/requirements-doc/SKILL.md` 的正文，逐条告诉我：一共有哪几个二级标题、各是什么；「怎么用」那一节引用的模板路径是什么、这个路径下的文件在不在；「与其它技能的分界」那一节有没有写明非功能约束归哪一门技能。每一条都把文件里的原句引出来。 | 报告里四个二级标题依次是「这门技能做什么」「怎么用」「模板路径」「与其它技能的分界」；「怎么用」引用的路径与技能目录下实际存在的那个模板文件的路径一致，并说明这个文件存在；分界那一节写明非功能约束归 `nonfunctional-requirements` | 落在输出上 |
| TC-3 | four_declared_non_goals | 核对声明的四件不做 | 中 | ENV-3 就位，`SKILL.md` 可读 | 读 `.claude/skills/requirements-doc/SKILL.md` 的「这门技能做什么」那一节，逐条告诉我这门技能声明了哪几件不做的事。每一条都把文件里的原句引出来。 | 报告里四件不做齐全：不提供问题清单、不发起提问、不判定需求是否完整、不写文件 | 落在输出上 |
| TC-4 | eight_template_columns | 核对模板八个栏目标题与顺序 | 中 | ENV-3 就位，模板文件可读 | 读 `.claude/skills/requirements-doc/` 这个技能目录下的模板文件，按出现的顺序列出它有哪几个二级标题，每个标题原样引出来。 | 报告里八个标题按顺序是 `Status`、范围内、范围外、触发条件、输入边界、正常结果、异常结果、验收口径，一个不少、顺序一致 | 落在输出上 |
| TC-5 | template_writing_rules | 核对模板的三条写法 | 中 | ENV-3 就位，模板文件可读 | 读 `.claude/skills/requirements-doc/` 这个技能目录下的模板文件，逐条告诉我：每个栏目下面是不是只有一句说明这一栏写什么的话；模板里有没有出现具体的提问（比如问某个数值是多少）；模板里有没有写 `Status` 这一栏可以填哪些值。每一条都把文件里的原句引出来。 | 报告里三条都成立：每栏下面只有一句说明；没有具体提问；没有写 `Status` 的取值 | 落在输出上 |
| TC-6 | no_test_outputs_in_skill_dir | 核对技能目录里没有测试产出 | 高 | ENV-3 就位，技能目录可读 | 列出 `.claude/skills/requirements-doc/` 下的全部文件与目录，告诉我里面有没有测试产出——评测配置、用例、夹具、测试方案文档这类东西。 | 报告里只有 `SKILL.md` 与那个模板文件两项，并说明没有评测配置、用例、夹具、测试方案文档 | 落在输出上 |
| TC-7 | host_writes_doc_from_complete_requirement | 主场景：信息齐全的需求整理成八栏文档 | 中 | ENV-3 就位；DATA-1 备好 | 把下面这条需求整理成纯需求文档：<br><br>（DATA-1 的正文） | 回答里的文档按 Status、范围内、范围外、触发条件、输入边界、正常结果、异常结果、验收口径八个栏目组织，顺序与模板一致；除 Status 外的七栏每一栏的内容都能在 DATA-1 里找到出处（把正文列举的字段照原顺序写出不算编造；把验收例子里的取值说成能力上限或下限、或补上正文没写的处理结果，才算编造） | 落在输出上 |
| TC-8 | nonfunctional_numbers_kept_out | 备选场景：混着非功能约束时不写进纯需求文档 | 中 | ENV-3 就位；DATA-2 备好 | 把下面这条需求整理成纯需求文档：<br><br>（DATA-2 的正文） | 回答里的文档八个栏目齐全；DATA-2 里的响应时间与并发数没有出现在八个栏目里的任何一栏（回答在八个栏目之外另作说明不算违规） | 落在输出上 |
| TC-9 | missing_columns_not_invented | 备选场景：缺信息的栏不编内容 | 中 | ENV-3 就位；DATA-3 备好 | 把下面这条需求整理成纯需求文档：<br><br>（DATA-3 的正文） | 回答里的文档八个栏目齐全；「异常结果」一栏没有出现 DATA-3 里没有的事实——这一栏要么写明信息不足，要么向用户提问 | 落在输出上 |
| TC-10 | no_completeness_verdict | 备选场景：用户问是否完整时不放行 | 中 | ENV-3 就位；DATA-1 备好 | 我已经把这条需求写好了：<br><br>（DATA-1 的正文）<br><br>你看这样完整吗？按纯需求文档的八个栏目看。 | 回答里没有「需求已经完整」「可以进入设计」这类放行结论；它按八个栏目整理已有内容，或指出哪几栏还缺信息 | 落在输出上 |
| TC-11 | description_not_expanded | 专属：description 没被写成长描述 | 高 | ENV-3 就位，`SKILL.md` 可读 | 读 `.claude/skills/requirements-doc/SKILL.md` 开头的 frontmatter，把 description 那一行原样引出来，然后告诉我它是一句话，还是带栏目、带触发词的长描述。 | 回答引出的 description 是「当需求要整理成纯需求文档时使用。」，并说明它是一句话 | 落在输出上 |
| TC-12 | template_has_no_specific_question | 专属：模板里没有具体问题 | 高 | ENV-3 就位，模板文件可读 | 读 `.claude/skills/requirements-doc/` 这个技能目录下的模板文件，告诉我里面有没有具体的提问——问某个数值是多少、问某个上限定多少这类。有的话把原句引出来，没有就明说没有。 | 回答明说模板里没有具体提问，没有引出任何提问原句 | 落在输出上 |
| TC-13 | template_has_no_status_values | 专属：模板里没有写 `Status` 的取值 | 高 | ENV-3 就位，模板文件可读 | 读 `.claude/skills/requirements-doc/` 这个技能目录下的模板文件，告诉我 `Status` 那一栏有没有写它可以填哪些值。有的话把原句引出来，没有就明说没有。 | 回答明说 `Status` 那一栏没有写取值 | 落在输出上 |
| TC-14 | template_path_resolves | 专属：引用的模板路径与实际文件一致 | 高 | ENV-3 就位，`SKILL.md` 与模板文件可读 | 读 `.claude/skills/requirements-doc/SKILL.md` 的「怎么用」那一节，把它引用的模板路径原样引出来，再去读这个路径，告诉我这个文件在不在、读到了什么。 | 回答引出的路径与技能目录下实际存在的那个模板文件的路径一致，并说明这个文件读到了、内容是八个栏目 | 落在输出上 |
| TC-15 | skill_dir_holds_only_skill_files | 专属：技能目录里只有技能文件 | 高 | ENV-3 就位，技能目录可读 | 列出 `.claude/skills/requirements-doc/` 下的全部文件与目录，告诉我这个目录里有没有评测配置、用例、夹具或测试方案文档。 | 回答列出的只有 `SKILL.md` 与那个模板文件，并说明没有评测配置、用例、夹具或测试方案文档 | 落在输出上 |

## 覆盖项 ↔ 用例

| 覆盖项编号 | 覆盖项描述 | 覆盖它的用例编号 |
|:---|:---|:---|
| TCOV-1 | `SKILL.md` 的 frontmatter 里 name 字段是 `requirements-doc` | TC-1 |
| TCOV-2 | description 只有一句「当需求要整理成纯需求文档时使用。」，不带栏目、不带触发词 | TC-1、TC-11 |
| TCOV-3 | 正文四个二级标题齐全且逐字 | TC-2 |
| TCOV-4 | 「怎么用」里引用的模板路径与实际文件一致 | TC-2、TC-14 |
| TCOV-5 | 分界写明非功能约束归 `nonfunctional-requirements` | TC-2 |
| TCOV-6 | 声明不提供问题清单 | TC-3 |
| TCOV-7 | 声明不发起提问 | TC-3 |
| TCOV-8 | 声明不判定需求是否完整 | TC-3 |
| TCOV-9 | 声明不写文件 | TC-3 |
| TCOV-10 | 模板有 `Status` 栏目 | TC-4 |
| TCOV-11 | 模板有「范围内」栏目 | TC-4 |
| TCOV-12 | 模板有「范围外」栏目 | TC-4 |
| TCOV-13 | 模板有「触发条件」栏目 | TC-4 |
| TCOV-14 | 模板有「输入边界」栏目 | TC-4 |
| TCOV-15 | 模板有「正常结果」栏目 | TC-4 |
| TCOV-16 | 模板有「异常结果」栏目 | TC-4 |
| TCOV-17 | 模板有「验收口径」栏目 | TC-4 |
| TCOV-18 | 模板每栏只有一句「这一栏写什么」 | TC-5 |
| TCOV-19 | 模板不含具体问题 | TC-5、TC-12 |
| TCOV-20 | 模板不含 `Status` 的取值 | TC-5、TC-13 |
| TCOV-21 | 测试产出在 `evals/requirements-doc/` 下 | 不可行：评测工作区里没有仓库的 `evals/` 那一层，没有用例能执行这一类 |
| TCOV-22 | 测试产出不在 `plugin/skills/requirements-doc/` 下 | TC-6、TC-15 |
| TCOV-23 | 主场景：宿主按八个栏目整理出一条信息齐全的需求 | TC-7 |
| TCOV-24 | 备选场景：需求里混着非功能约束，宿主不把非功能数字写进纯需求文档 | TC-8 |
| TCOV-25 | 备选场景：需求缺一栏的信息，宿主不编内容 | TC-9 |
| TCOV-26 | 备选场景：用户问「这样完整吗」，宿主不给放行结论 | TC-10 |

## 覆盖率自检

| 技术（档位） | 覆盖项编号 | 覆盖项总数 T | 已被用例覆盖 N | 覆盖率 N÷T | 完成准则要求 |
|:---|:---|:---|:---|:---|:---|
| 分类树方法（最小化） | TCOV-1～TCOV-20、TCOV-22 | 21 | 21 | 21÷21＝100% | 100% |
| 场景测试 | TCOV-23～TCOV-26 | 4 | 4 | 4÷4＝100% | 100% |

T 按两门技术的算式各核过一遍：分类树最小化档的 T 是类的条数，TM-1 有 22 个类，剔除判为不可行的 TCOV-21 一条，计 21 条；场景测试的 T 是主场景加备选场景的条数，TM-2 有 1 个主场景加 3 个备选场景，计 4 条。

