# 阶段 4 设计：补齐落成代码的存量编号缺口

## 意图与为什么

落成对照跑 `plugin/skills/test-case-design/scripts/check_landing.py` 时，`evals/test-case-design/test-case-design/` 这套设计文档与 `tests/prepare-local/test_prepare_local.py` 这份落成测试代码之间有 61 条编号对不上：设计文档里定义过的六类编号中，有 61 条在成品里一处也没出现（TM-5~8 四条、TCOV 五十条、DATA-16~20 五条、ENV-12 与 ENV-13 两条）。原因是落成测试代码时只标了 TC 编号与部分 DATA、ENV 编号，四个测试模型、五十条覆盖项完全没标，另漏了五条数据项与两条环境项。后果是文档与成品各说各的：拿编号搜不过去，读者从代码里看不出一个测试函数覆盖哪些覆盖项、哪个夹具对应哪条数据项、哪条用例依赖哪项环境。用户 2026-12-17 定：把这 61 条缺口全部修复，让落成对照全量 0 处错误。

## 目标与非目标

**Goals**

- 在 `tests/prepare-local/test_prepare_local.py` 里把 61 条编号补到语义对应的位置：50 条 TCOV 按覆盖项到用例的对应表标到各自的测试函数；TM-5~8 按模型与规程的对应标到文件头并写明各自对应哪条规程；DATA-16~20 标到各自铺夹具的代码处；ENV-12 标到文件头，ENV-13 标到依赖它的两条测试函数。
- 标注后落成对照全量 0 处错误、退出码 0；`python tests/prepare-local/test_prepare_local.py` 全部通过。

**设计范围**

`high-level-design.md` 判为不适用（`Status` 为 `frozen`，正文只有不适用结论），没有场景与步骤可对应。本设计管的是 `tests/prepare-local/test_prepare_local.py` 这一份脚本批测试文件的编号标注（注释与文档字符串），不改任何函数行为。

**Non-goals**

- 不改测试逻辑、断言、执行顺序与输出格式。
- 不改 `tests/prepare-local/` 下的其它文件（`test_tp5_prepare_script.py`、`test_tp6_end_to_end.py`、`prepare_local_support.py`）。
- 不改设计文档六份与 `evals/test-case-design/` 下任何文件。
- 不新增、删除或改名测试函数。

**Anti-goals**

- 把 61 条编号堆在文件头凑数（方案 B）——不满足「标在语义对应的位置」。
- 为了通过落成对照把编号塞进无关函数或字符串——标注要与覆盖项到用例的对应表、模型与规程的对应、数据项与环境项的定义一致。
- 改测试行为，让落成对照「看起来过了」。

## Constraints

- 上层约束的承接：`architecture-design.md` 与 `high-level-design.md` 都是 `frozen` 的「本层不适用」结论文档，没有模块边界、依赖方向、跨组件数据流、通信协议、数据库结构、技术选型与部署形态的约束要承接。
- 非功能约束的详细层应对：`nonfunctional-requirements.md` 的 Status 是 `ready` 的不适用结论文档，没有数据规模、性能上限、并发与超时、资源边界、失败与重试的约束要应对。
- 只改 `tests/prepare-local/test_prepare_local.py` 的注释与文档字符串，不改函数逻辑、断言、执行顺序与输出格式。
- 标注位置与语义对应：TCOV 照设计文档里覆盖项到用例的对应表（TC → TCOV），TM 照模型与规程的对应（TP-5 → TM-5；TP-6 → TM-6、TM-8；TP-7 → TM-7），DATA 照数据项定义里的夹具描述，ENV 照环境项定义里的使用范围（ENV-12 全批使用，ENV-13 只有 TC-21、TC-25 依赖）。
- 标注惯例照 `tests/token-counter/test_count_tokens.py` 与本文件既有写法：模块头 docstring 写模型与环境项，测试函数 docstring 写「覆盖 TCOV-…」，`# DATA-n：…` 写在夹具旁，`"""ENV-n：…"""` 写在对应函数里。
- 语言判据：改的是 Python 文件的注释与文档字符串，不改代码行为，`shared-skills:language-idioms` 无适用条目（该技能当前只有 Erlang 条目），设计不引用语言判据。
- 实施后 `python tests/prepare-local/test_prepare_local.py` 全部通过、落成对照 0 处错误、`bash checks/verify.sh --changed` 通过。

## Approaches

**方案 A（已选）：照 `tests/token-counter/test_count_tokens.py` 的惯例逐处标注。** 文件头 docstring 补模型 TM-5~8（写明各自对应哪条规程）与环境项 ENV-12；每个测试函数加 docstring 写「覆盖 TCOV-…」；五个数据项在铺夹具的行旁加 `# DATA-16：…` 形式的注释；ENV-13 标在 TC-21、TC-25 两个函数里。读者从函数能看出它覆盖哪些覆盖项，从夹具能看出数据项，从依赖处能看出环境项。这是 2026-12-17 用户选定的方案。

**方案 B：只在文件头集中列出 61 条编号。** 不取：看不出哪条覆盖项对哪条用例、哪个数据项在哪，不满足「标在语义对应的位置」。

**方案 C：只逐函数标 TCOV、段头标 TM，文件头不列清单。** 不取：比 A 少全量总览，查全量编号要翻遍文件。

## The parts of the how they decided

**文档改动（四处）**

1. 文件头 docstring（第 3–11 行）在现有段落之后追加模型与环境项两行：模型 TM-5（迁移交付面，TP-5）、TM-6（调用目录与相对路径，TP-6）、TM-7（准备脚本行为，TP-7）、TM-8（迁移后调用走法，TP-6）；环境项 ENV-12（被核对的仓库工作树）。
2. 29 个测试函数各加一行 docstring，写 `TC-<编号>：覆盖 TCOV-…。`，覆盖项照下表逐函数写全；TC-21 与 TC-25 的 docstring 另注明环境项 ENV-13。
3. 五个数据项在铺夹具处加注释，句式照 `# DATA-10：…`：TC-39 的 `x.yaml`/`x.yml` 前标 DATA-16；TC-40 的 `y.local.yaml`/`y.yaml` 前标 DATA-17；TC-41 的 `z.yaml` 与 `z.local.yaml` 目录前标 DATA-18；TC-43 的 `w.yaml`/`w.local.yaml` 前标 DATA-19；TC-44 的 `crlf.yaml` 前标 DATA-20。
4. ENV-13 写在 TC-21（`root_invocation_generate_validate`）与 TC-25（`new_checkout_location_generate_validate`）的 docstring 里：本机插件缓存里的四条技能路径。

**TCOV 到测试函数的对应（照设计文档的覆盖项到用例对应表）**

| 函数（TC） | 覆盖项 |
|:---|:---|
| `script_location_usage_hint`（TC-15） | TCOV-86、TCOV-87、TCOV-88、TCOV-113 |
| `explanation_doc_new_usage`（TC-17） | TCOV-98、TCOV-99、TCOV-100、TCOV-101 |
| `version_numbers_consistent`（TC-18） | TCOV-106 |
| `placeholder_config_validates`（TC-19） | TCOV-102 |
| `full_repo_verify_passes`（TC-20） | TCOV-105 |
| `root_invocation_generate_validate`（TC-21） | TCOV-103、TCOV-107、TCOV-142 |
| `root_invocation_unconverted_param`（TC-22） | TCOV-108 |
| `repo_root_verbatim_command_not_found`（TC-23） | TCOV-109、TCOV-144 |
| `new_checkout_location_generate_validate`（TC-25） | TCOV-143 |
| `local_config_ignored_source_unchanged`（TC-26） | TCOV-104、TCOV-146 |
| `single_input_generate_and_write`（TC-27） | TCOV-111、TCOV-114、TCOV-116、TCOV-117、TCOV-124、TCOV-126、TCOV-133、TCOV-139 |
| `input_name_variants_and_multiple_inputs`（TC-28） | TCOV-112、TCOV-116 |
| `missing_or_directory_input_rejected`（TC-29） | TCOV-115、TCOV-141 |
| `user_dir_fallback_and_unavailable`（TC-30） | TCOV-118、TCOV-119 |
| `user_dir_spelling_normalized`（TC-31） | TCOV-120 |
| `user_dir_space_and_ampersand`（TC-32） | TCOV-121 |
| `user_dir_relative_rejected`（TC-33） | TCOV-122 |
| `path_value_formats_recognized`（TC-34） | TCOV-123 |
| `no_placeholder_copy_with_hint`（TC-35） | TCOV-125 |
| `missing_skill_dir_or_skill_md`（TC-36） | TCOV-127、TCOV-128、TCOV-140 |
| `missing_paths_listed_all_no_partial_write`（TC-37） | TCOV-130 |
| `relative_path_value_rejected`（TC-38） | TCOV-129 |
| `target_collision_yaml_and_yml`（TC-39） | TCOV-131、TCOV-141 |
| `target_equals_input_rejected`（TC-40） | TCOV-132 |
| `target_directory_rejected`（TC-41） | TCOV-135 |
| `existing_target_file_overwritten`（TC-42） | TCOV-134 |
| `failure_keeps_existing_target`（TC-43） | TCOV-136 |
| `crlf_preserved`（TC-44） | TCOV-137 |
| `last_line_without_newline_checked`（TC-45） | TCOV-138 |

**详细层判据逐条应对**

- 判据 1（设计范围）：已写在 Goals 下的「设计范围」。
- 判据 2（上层约束的承接）：两份全局设计不适用，无约束要承接，已写在 Constraints。
- 判据 3（公开接口清单）：不适用。本设计不新增、不删除、不改名任何函数，也不改函数签名。
- 判据 4（输入输出契约）：不适用。没有函数输入输出的变化。
- 判据 5（错误表达）：不适用。没有运行时接口变化。
- 判据 6（并发安全）：不适用。没有并发逻辑改动。
- 判据 7（接口宽度）：不适用。公开符号数量与函数参数个数不变。
- 判据 8（数据结构）：不适用。不新增或改动数据结构；数据项标注释，复用现有常量 `DATA10`、`DATA13`。
- 判据 9（状态与转换）：不适用。测试文件没有需要记住的模块状态。
- 判据 10（算法与判断顺序）：不适用。没有算法与判断顺序改动。
- 判据 11（错误处理）：不适用。没有错误处理改动。
- 判据 12（模块内部抽象）：不适用。没有新增抽象、回调或配置项。
- 判据 13（非功能约束的详细层应对）：非功能整份不适用，无约束要应对，已写在 Constraints。
- 判据 14（只写意图，模式写代价）：全文没有出现模式名或设计手法名。
- 判据 15（层级分界）：本设计不抄完整场景（高层设计不适用）、不改模块边界与依赖方向、不写语言规则、不补需求、不写函数体与测试代码。

## What's left to the builder

- docstring 与注释句子的具体措辞：在 Goals 与「文档改动」给的编号对应范围内自行组织，做到平白、可照做；不影响结果，实施者自行决定。
- 夹具注释写在铺夹具的哪一行前（第一行铺设之前即可）与换行折行方式：自行决定。
- 实施顺序：先改文件头与各测试函数 docstring，再补 DATA-16~20 注释，再跑 `python tests/prepare-local/test_prepare_local.py`、落成对照与 `bash checks/verify.sh --changed`。
