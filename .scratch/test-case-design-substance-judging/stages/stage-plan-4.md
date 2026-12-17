# 阶段 4 补齐落成代码的存量编号缺口 Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** 在 `tests/prepare-local/test_prepare_local.py` 补齐 61 条编号标注（TM-5~8、TCOV 50 条、DATA-16~20、ENV-12/13），让落成对照全量 0 处错误。

**Architecture:** 只改一个文件的注释与文档字符串：文件头 docstring 补模型与环境项；29 个测试函数各加一行 docstring 标覆盖项；五个数据项在铺夹具处加注释；ENV-13 标在 TC-21、TC-25 两个函数。不改任何代码逻辑、断言、执行顺序与输出格式。

**Tech Stack:** Python 3、Markdown、Bash。

**Spec:** `.scratch/test-case-design-substance-judging/stages/stage-design-4.md`

## Global Constraints

- 只改 `tests/prepare-local/test_prepare_local.py` 的注释与文档字符串；不改函数逻辑、断言、执行顺序与输出格式。
- 不改 `tests/prepare-local/` 下其它文件；不改设计文档与 `evals/test-case-design/` 下任何文件。
- 编号照设计文档的对应表原样写连字符（`TCOV-86`、`DATA-16`、`ENV-13`），不写成下划线或补零。
- 落成对照命令（在仓库根跑）：
  `python plugin/skills/test-case-design/scripts/check_landing.py evals/test-case-design/test-case-design evals/test-case-design/eval.yaml evals/test-case-design/eval.incomplete-install.yaml evals/test-case-design/eval.no-seventh-tool.yaml evals/test-case-design/eval.seventh-available.yaml evals/test-case-design/cases evals/test-case-design/fixtures tests/prepare-local/test_prepare_local.py`
  期望：0 处错误、退出码 0。
- `python tests/prepare-local/test_prepare_local.py` 全部通过。
- `bash checks/verify.sh --changed` 通过。
- 本批不自动提交；提交与否由用户决定。

## Review Focus

- docstring 插入破坏 Python 语法或缩进：每个函数体第一行放 docstring，跑 `python -m py_compile tests/prepare-local/test_prepare_local.py` 应通过。
- 编号与对应表不符：TCOV-116 要同时出现在 TC-27 与 TC-28 两个函数，TCOV-141 要同时出现在 TC-29 与 TC-39 两个函数；其它编号各归一处。用 Task 1 的核对步骤检查。
- 编号误写进运行代码（比如改成字符串常量）：只在注释与 docstring 里出现，测试行为不变；Task 2 用 `git diff` 人工核对。
- DATA/ENV 注释放进错误函数：DATA-16→TC-39、DATA-17→TC-40、DATA-18→TC-41、DATA-19→TC-43、DATA-20→TC-44；ENV-13→TC-21、TC-25。

---

### Task 1: 文件头与 29 个测试函数的 docstring

**Files:**
- Modify: `tests/prepare-local/test_prepare_local.py`

**Interfaces:**
- Consumes: 无。
- Produces: 文件头 docstring 里的 TM-5~8 与 ENV-12；29 个测试函数的 docstring，各写「TC-<编号>：覆盖 TCOV-…。」；供 Task 2 的核对步骤与落成对照使用。

- [ ] **Step 1: 模块 docstring 末尾追加两行**

在 `tests/prepare-local/test_prepare_local.py` 开头 docstring 现有段落（以「TP-5、TP-6、TP-7 三条规程的用例互不依赖。」结尾）之后、闭合的三引号之前，追加：

```text
模型：TM-5（迁移交付面，TP-5）、TM-6（调用目录与相对路径，TP-6）、TM-7（准备脚本行为，TP-7）、TM-8（迁移后调用走法，TP-6）。
环境项：ENV-12（被核对的仓库工作树：本文件的用例在仓库工作树上读文件、查版本控制、跑只读校验）。
```

- [ ] **Step 2: 给 29 个测试函数各加一行 docstring**

每个函数的函数体第一行加 `"""TC-<编号>：覆盖 TCOV-…。"""`（编号与覆盖项照下表；TC-21 与 TC-25 的 docstring 末尾另加「环境依赖 ENV-13：本机插件缓存里的四条技能路径。」，ENV-13 同时在 Task 2 核对）。

| 函数 | docstring 内容 |
|:---|:---|
| `script_location_usage_hint` | TC-15：覆盖 TCOV-86、TCOV-87、TCOV-88、TCOV-113。 |
| `explanation_doc_new_usage` | TC-17：覆盖 TCOV-98、TCOV-99、TCOV-100、TCOV-101。 |
| `version_numbers_consistent` | TC-18：覆盖 TCOV-106。 |
| `placeholder_config_validates` | TC-19：覆盖 TCOV-102。 |
| `full_repo_verify_passes` | TC-20：覆盖 TCOV-105。 |
| `root_invocation_generate_validate` | TC-21：覆盖 TCOV-103、TCOV-107、TCOV-142；环境依赖 ENV-13：本机插件缓存里的四条技能路径。 |
| `root_invocation_unconverted_param` | TC-22：覆盖 TCOV-108。 |
| `repo_root_verbatim_command_not_found` | TC-23：覆盖 TCOV-109、TCOV-144。 |
| `new_checkout_location_generate_validate` | TC-25：覆盖 TCOV-143；环境依赖 ENV-13：本机插件缓存里的四条技能路径。 |
| `local_config_ignored_source_unchanged` | TC-26：覆盖 TCOV-104、TCOV-146。 |
| `single_input_generate_and_write` | TC-27：覆盖 TCOV-111、TCOV-114、TCOV-116、TCOV-117、TCOV-124、TCOV-126、TCOV-133、TCOV-139。 |
| `input_name_variants_and_multiple_inputs` | TC-28：覆盖 TCOV-112、TCOV-116。 |
| `missing_or_directory_input_rejected` | TC-29：覆盖 TCOV-115、TCOV-141。 |
| `user_dir_fallback_and_unavailable` | TC-30：覆盖 TCOV-118、TCOV-119。 |
| `user_dir_spelling_normalized` | TC-31：覆盖 TCOV-120。 |
| `user_dir_space_and_ampersand` | TC-32：覆盖 TCOV-121。 |
| `user_dir_relative_rejected` | TC-33：覆盖 TCOV-122。 |
| `path_value_formats_recognized` | TC-34：覆盖 TCOV-123。 |
| `no_placeholder_copy_with_hint` | TC-35：覆盖 TCOV-125。 |
| `missing_skill_dir_or_skill_md` | TC-36：覆盖 TCOV-127、TCOV-128、TCOV-140。 |
| `missing_paths_listed_all_no_partial_write` | TC-37：覆盖 TCOV-130。 |
| `relative_path_value_rejected` | TC-38：覆盖 TCOV-129。 |
| `target_collision_yaml_and_yml` | TC-39：覆盖 TCOV-131、TCOV-141。 |
| `target_equals_input_rejected` | TC-40：覆盖 TCOV-132。 |
| `target_directory_rejected` | TC-41：覆盖 TCOV-135。 |
| `existing_target_file_overwritten` | TC-42：覆盖 TCOV-134。 |
| `failure_keeps_existing_target` | TC-43：覆盖 TCOV-136。 |
| `crlf_preserved` | TC-44：覆盖 TCOV-137。 |
| `last_line_without_newline_checked` | TC-45：覆盖 TCOV-138。 |

- [ ] **Step 3: 语法与测试通过**

Run:
```bash
python -m py_compile tests/prepare-local/test_prepare_local.py
python tests/prepare-local/test_prepare_local.py
```
Expected: 两条都退出码 0；测试脚本输出里每条都是通过。

- [ ] **Step 4: 核对编号集合**

Run:
```bash
python - <<'EOF'
import re
text = open('tests/prepare-local/test_prepare_local.py', encoding='utf-8').read()
tcov = sorted(set(re.findall(r'TCOV-\d+', text)), key=lambda s: int(s.split('-')[1]))
print(len(tcov))
for n in ('TCOV-116', 'TCOV-141'):
    print(n, text.count(n))
print(sorted(set(re.findall(r'TM-[5-8]', text))))
print(sorted(set(re.findall(r'ENV-1[23]', text))))
EOF
```
Expected: 第一行 `50`；`TCOV-116 2`、`TCOV-141 2`；TM 列表 `['TM-5', 'TM-6', 'TM-7', 'TM-8']`；ENV 列表 `['ENV-12', 'ENV-13']`。

- [ ] **Step 5: 不提交**

本批不自动提交；提交与否由用户决定。

---

### Task 2: 数据项注释、ENV-13 落点与全量验证

**Files:**
- Modify: `tests/prepare-local/test_prepare_local.py`

**Interfaces:**
- Consumes: Task 1 的 docstring 产出（TC-21、TC-25 已含 ENV-13）。
- Produces: 五处 `# DATA-16：…` 到 `# DATA-20：…` 夹具注释；落成对照与仓库校验结果。

- [ ] **Step 1: 五处夹具前加数据项注释**

在下列函数的铺夹具代码前各加一行注释：

| 函数 | 注释 |
|:---|:---|
| `target_collision_yaml_and_yml` | `# DATA-16：同目录的 x.yaml 与 x.yml，正文都同 DATA-10。` |
| `target_equals_input_rejected` | `# DATA-17：同目录的 y.local.yaml 与 y.yaml，正文都同 DATA-10。` |
| `target_directory_rejected` | `# DATA-18：同目录的 z.yaml（正文同 DATA-10）与名为 z.local.yaml 的目录。` |
| `failure_keeps_existing_target` | `# DATA-19：同目录的 w.yaml（正文同 DATA-13，会校验失败）与 w.local.yaml（内容一行「旧内容标记」加换行）。` |
| `crlf_preserved` | `# DATA-20：正文与 DATA-10 相同、每行以 CRLF 结尾的配置文件（共 8 行、8 个 CRLF）。` |

- [ ] **Step 2: 确认改动只落在注释与 docstring**

Run:
```bash
git diff -- tests/prepare-local/test_prepare_local.py
```
Expected: 新增行只有 `#` 开头的注释行与三引号 docstring 内容；没有函数体的执行语句、断言或输出文本被改动。

- [ ] **Step 3: 测试脚本通过**

Run:
```bash
python tests/prepare-local/test_prepare_local.py
```
Expected: 退出码 0，全部用例通过。

- [ ] **Step 4: 落成对照全量通过**

Run:
```bash
python plugin/skills/test-case-design/scripts/check_landing.py evals/test-case-design/test-case-design evals/test-case-design/eval.yaml evals/test-case-design/eval.incomplete-install.yaml evals/test-case-design/eval.no-seventh-tool.yaml evals/test-case-design/eval.seventh-available.yaml evals/test-case-design/cases evals/test-case-design/fixtures tests/prepare-local/test_prepare_local.py
```
Expected: 输出「共 0 处错误，0 处提示。」，退出码 0。

- [ ] **Step 5: 仓库校验**

Run:
```bash
bash checks/verify.sh --changed
```
Expected: 全部模块通过，退出码 0。

- [ ] **Step 6: 不提交**

本批不自动提交；把结果交给用户，由用户决定是否提交。