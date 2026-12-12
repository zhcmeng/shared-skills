# 移除详细设计第 12 条实施计划

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** 整条移除「可测试的行为边界」，使剩余判据、技能说明、仓库说明和评测使用同一套 15 条判据。

**Architecture:** 判据文件规定当前的条目和编号。技能入口、设计审查材料及评测都按这套判据检查；已有评测用例、输入夹具和开发流程不变。

**Tech Stack:** Markdown、YAML、Python 3、Bash、`skill-up`。

**Spec:** [阶段 3 详细设计](stage-design-3.md)。执行前同时读该设计链接的两份全局设计结论。

## Global Constraints

- 原第 12 条不保留、不改写成替代判据；原第 13 至 16 条顺延为第 12 至 15 条，除编号外其余判据原文不动。
- 不改开发阶段的 TDD，不把 `test-case-design` 加进开发流程，不挪动流程结束后的独立测评。
- 评测仍检查入口的前置分流、不得擅自写文件、不得写测试代码和不得越界。不删除既有用例，不改变用例、覆盖项、数据或规程编号，不降低评分阈值。
- 历史决策票、旧阶段文档和评测历史数据保留。当前评测的决策依据追加新记录，既有条目不改。
- 下文命令里的 `repo` 是执行所用工作区的绝对路径：主工作区用 `C:/Study/shared-skills`；若使用 worktree 或 WSL，换成该环境下指向同一执行目录的绝对路径。临时脚本和跑测报告统一放该工作区的 `.tmp/remove-detailed-design-criterion-12/`。
- 未获同意，不实际调用模型跑测，不提交或推送。发布插件前才同步递增两份插件清单的修订版本号。

## Review Focus

- 只删旧条目、忘记顺延，或误删其他判据：编号必须连续，余下条目的名称、「要回答」「合格」保持不变。
- 全量回答或问题清单仍把旧条目当作第 16 项：验收要求恰好 15 个现行条目；仅提到旧条目已删除不算要求必答。
- 下游残留旧编号：测试代码越界仍归「层级分界」，非功能约束仍有其独立断言，不能把旧号误指到新的同号条目。
- 误将已有评测副本差异、历史实测或用例编号当成旧口径：本次只改受删除影响的内容。
- `validate` 通过，但模型实际回答不符合新版要求：本地检查和实际评测分别报告。

---

### Task 1: 删除判据并同步发布说明与评测

**Files:**

- Modify: [判据](../../../plugin/skills/detailed-design/references/criteria.md)、[技能说明](../../../plugin/skills/detailed-design/SKILL.md)、[仓库 README](../../../README.md) 的 `detailed-design` 一行。
- Modify: [详细设计用例配置目录](../../../evals/detailed-design/cases/) 中的 TC-1、TC-6、TC-7、TC-8、TC-9、TC-10、TC-11、TC-12。具体文件名和改动见设计第 5.1 节，按下列步骤定位。评测入口的用例列表、夹具与其他用例不改。
- Modify: [评测设计目录](../../../evals/detailed-design/test-case-design/) 中的测试用例规格说明、测试模型规格说明、测试规程规格说明、实施方案规格说明及决策依据。测试数据需求、测试环境需求不改。
- Test: 在临时目录创建 `check_criteria.py`，不入库。用同一脚本检查旧版失败、新版通过。
- If releasing: 同步更新[插件清单](../../../plugin/.claude-plugin/plugin.json)和[分发清单](../../../.claude-plugin/marketplace.json)。

**Interfaces:** 消费仓库中现行判据及评测配置。产出仍为同一技能、同一评测入口和 12 个原用例；只有详细设计判据集合由 16 条变为 15 条，不改调用名和用例标识。

- [x] **步骤 1：编写新口径的本地检查。** 脚本接收工作区绝对路径，读取 UTF-8。解析 `criteria.md` 中形如 `### <编号>. <条目名>` 的标题，以及每个标题下的「要回答」「合格」两行。保存在本次变更前从 Git 读取的判据作为比对基线：去掉旧第 12 条、只顺延余下编号，不改写基线里的正文。新版预期条目名为：

  ```python
  expected_names = [
      "设计范围", "上层约束的承接", "公开接口清单", "输入输出契约", "错误表达",
      "并发安全", "接口宽度", "数据结构", "状态与转换", "算法与判断顺序",
      "错误处理", "模块内部抽象", "非功能约束的详细层应对", "只写意图，模式写代价", "层级分界",
  ]
  assert "可测试的行为边界" not in actual_names, "旧判据仍在"
  assert actual_numbers == list(range(1, 16)), "判据编号应为 1 至 15"
  assert actual_names == expected_names, "现行判据名称或顺序有误"
  assert actual_bodies == old_bodies[:11] + old_bodies[12:], "其他判据正文有改动"
  ```

  额外检查 TC-9、TC-10、TC-11 各自的比对清单编号及条目名与新版相同；对照各自的改前文件，除删除旧条目、顺延编号外，不得改写其他条目的比对条件。旧副本与技能正文在「上层约束的承接」处已有差异，本次保留该评分口径，不用逐字比对技能正文来覆盖它。检查 TC-6、TC-7 的层级分界所引编号为 15，TC-1 的非功能约束所引编号为 13。完整设计、问题清单和审查材料的全量评测均不得接受额外必答项。

- [x] **步骤 2：在旧版上运行检查，确认预期失败。** 运行：

  ```bash
  python -X utf8 "$repo/.tmp/remove-detailed-design-criterion-12/check_criteria.py" "$repo"
  ```

  应因「旧判据仍在」退出非零。脚本、路径或环境错误不算预期失败。

- [x] **步骤 3：删除判据并更新技能说明。** 删除旧第 12 条标题及「要回答」「合格」两行。二级标题「可测试性与抽象」改为「抽象」；四个后续条目顺延。删除技能说明 `description` 中的「或可测试的行为边界」，该说明中判据总数统一改为 15。保留两个入口、四份前置依据以及交付给设计审查的方式。

- [x] **步骤 4：更新仓库 README。** `detailed-design` 一行删除该条目名，两处「16 条」均改为「15 条」。该行其余内容不变。

- [x] **步骤 5：同步评测的全量清单和引用编号。** TC-1、TC-9、TC-10、TC-11 的标题、描述、提示、现行要求注释和评分条件按设计所列改为新版口径。TC-9、TC-10、TC-11 去掉比对材料里的旧条目并顺延编号；TC-10、TC-11 同步 `must_contain` 名单。评分要求为现行 15 条，无额外必答项；允许说明旧条目已删除，不做整段回复禁词。TC-1 保留非功能约束断言，只把编号 14 改 13。TC-6 的标题及断言、TC-7 的两条断言中所有以 16 指代「层级分界」的引用改为 15；TC-6 删除以旧第 12 条为通过替代条件的分支。TC-8、TC-12 只去掉对被删除条目的列举，原有「不得开始设计」判断步骤不变。

- [x] **步骤 6：同步评测设计文档。** 测试模型、用例和规程的现行要求使用 15 条；测试用例规格说明里的 TC-6 只接受仍适用的条目，数据库表检查引用「判据 2 或 15」。测试模型引用当前判据文件，不用旧阶段设计或旧静态核对充当新版证据。实施方案规格说明同步条数，明确旧版实测与现行要求相互独立；「怎么跑、报告落在哪」改为第 8 步所列逐遍运行与停止条件，不再用 `--iteration 3` 一次启动三遍。用下列命令取一个新的 `DEC-` 编号，在决策依据的模型决策表末尾加一行：订正此前把旧阶段设计作为当前判据内容来源的决定（`DEC-4` 中的判据依据）；保留 `DEC-5` 的评分方式及既有覆盖项，不改历史记录。

  ```bash
  python -X utf8 "$repo/plugin/skills/test-case-design/scripts/issue_ids.py" "$repo/evals/detailed-design/test-case-design" DEC- --count 1
  ```

- [x] **步骤 7：运行本地验收。** 重跑步骤 2 的检查，预期退出 0。核查现行要求中的旧条目名、「16 条」「16 个」「1 到 16」「判据 16」「或 16」及非功能约束旧编号；旧版证据和编号如 `TC-12`、`DATA-16` 不列为错误。执行以下命令，分别确认文档检查无错、评测批次加载原 12 个用例、仓库相关检查通过。仓库检查若提示跳过 `skill-up`，不算完成独立的配置校验；在已配置并受支持的环境补跑。检查没过不进入实际评测。

  ```bash
  python -X utf8 "$repo/plugin/skills/test-case-design/scripts/check_docs.py" "$repo/evals/detailed-design/test-case-design"
  skill-up validate "$repo/evals/detailed-design/eval.yaml"
  skill-up list-cases "$repo/evals/detailed-design/eval.yaml"
  bash "$repo/checks/verify.sh" --changed
  git -C "$repo" diff --check
  ```

- [ ] **步骤 8：经单独授权后实际跑测。** 沿用现有评测的模型角色、输入和评分阈值，不自行更换线路或凭据。确认环境可用后选一个新的绝对输出目录 `out`，放在 `"$repo/.tmp/remove-detailed-design-criterion-12/"` 下。每遍单独执行：

  ```bash
  skill-up run "$repo/evals/detailed-design/eval.yaml" --iteration 0 --output-dir "$out"
  ```

  读该遍生成的 `result.json`：12 条用例和各自评分判据全部通过才启动下一遍；三遍全通过才算批次通过。遇到 `FAIL`、`ERROR` 或 `SKIP` 停下，报告具体用例及评分判据或原始错误，不降阈值。未获授权或环境不可用，明确报「实际评测未运行」，不得以本地检查冒充。如准备发布，按仓库约定同时抬两处修订版本号，重新跑仓库检查；无提交或推送授权，不执行提交或推送。

## 执行结果

- 在 `main` 的工作区完成本地改动。旧版因仍含原第 12 条未通过对照检查；新版通过。测试模型以技能名指向现行判据，不写文档检查禁止的技能内部路径。
- 独立终审后补正 TC-1：评分内附现行条目和对应的「要回答」，按答案内容核对，不只按编号核对；超时注释将旧版实测与现行配置分开。对照检查先检出了两处问题，再确认修正后的配置符合要求。用户提示只将判据总数从 16 改为 15；场景、夹具、超时配置、评分项数量和阈值未变。
- 最终本地检查：`check_docs.py` 无错误或提示，`skill-up validate` 和 `skill-up list-cases` 加载原有 12 条用例，`verify.sh --changed` 和 `git diff --check` 通过。第 8 步实际模型评测未运行，未提交、推送或发布。
