# 实施子阶段 5-4 实施计划：审核备料、对账与聚合

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** 实现 `prep-review`、`reconcile`、`aggregate-reports` 三个审核辅助子命令：生成共享对照材料、组 brief 与专属附件、`overall-brief.md`、`warn.txt`；按完整字符串核对应审键与已核对键；解析 8 份报告生成表 A 并保留未结构化解析内容；同步 `vocab` 常量、`USAGE` 与 `--rules` 用法段和入口测试。

**Architecture:** `tcd/prepare.py` 负责 `prep-review` 的材料生成（校验、判据节抽取、共享事实、7 种模型元素展开、8 组附件内嵌）；`tcd/review.py` 负责 `reconcile` 与 `aggregate-reports`（对账、报告固定块解析、表 A 渲染）；两模块只导入 `loader`/`vocab`/`report`（`review` 不导入 `loader`），互不导入、均不导入 `checks`。`check_docs.py` 只做三个子命令的参数解析、分派、临时机械报告编排与退出码映射；未传 `--mech-report` 时调用既有 `checks.cmd_check` 生成临时 JSON 报告并在 `finally` 删除。`vocab.py` 追加审核材料文件名、固定标题、块标签、空集合标记、目录哈希参数、`N_SWITCH_TEXT_RE` 与表 A 附注。`checks/_rules.py` 只更新用法与退出码说明段。

**Tech Stack:** Python 3 标准库（`ast`、`dataclasses`、`decimal.Decimal`、`hashlib`、`json`、`os`、`re`、`tempfile`、`pathlib`）；测试用 `unittest`、`tempfile`、`contextlib.redirect_stdout`、`unittest.mock`。

**Spec:** `C:/Study/shared-skills/.claude/worktrees/stage-5/.scratch/test-case-design-json-sources/stages/stage-design-5-4.md`

**执行前必读的定稿与位置（沿设计的引用链收集）：**

- `C:/Study/shared-skills/.claude/worktrees/stage-5/.scratch/test-case-design-json-sources/stages/stage-design-5-4.md` 全文（本计划的唯一设计依据；材料结构、输出格式、附件内容、错误表达与退出码以它为准）。
- `C:/Study/shared-skills/.claude/worktrees/stage-5/.scratch/test-case-design-json-sources/stages/stage-design-5-3.md` 的 `公开接口清单（判据 3）`（`tcd.report.Report`、`tcd.loader`、`checks.cmd_check`、`checks.cmd_rules`、`_rules.rules_text`）、`处理逻辑与判断顺序（判据 10）` 的 `checks.cmd_check`、`_rules.rules_text`、`_shared` 函数语义。
- `C:/Study/shared-skills/.claude/worktrees/stage-5/.scratch/test-case-design-json-sources/requirements.md` 的 `范围内` 节「机械检查脚本」「审核模式」「备料」「语义判据」「审核运行材料」行、`输入与取值范围` 节「退出码」「临时材料目录」行、`正常结果` 节「审前备料与对账」行、`异常结果` 节「`reconcile` 未审全」行、`怎么算做完` 节「语义审核体系」行。
- `C:/Study/shared-skills/.claude/worktrees/stage-5/.scratch/test-case-design-json-sources/issues/08-semantic-criteria-groups.md` 第 1 节报告格式与 `## 已核对条目`规则、各判据组应审清单，第 3.1～3.3 节，第 5 节整体审查材料路径，第 6.1～6.3 节。
- `C:/Study/shared-skills/.claude/worktrees/stage-5/.scratch/test-case-design-json-sources/issues/04-mechanical-script-one-pass.md` 的 `Question` 节「已确认的子决策」第 8 条；`issues/07-full-review-n-plus-1.md` 的 `Answer` 节第 1～4 条；`issues/09-fix-and-rereview-loop.md` 的 `Answer` 节已确认第 8、9 条；`issues/10-review-runtime-and-model-params.md` 的 `Answer` 节「审核运行材料、台账、模型参数与第 6/7 步衔接定稿摘要」第 1～6 条。
- `C:/Study/shared-skills/.claude/worktrees/stage-5/.scratch/test-case-design-json-sources/architecture-design.md` 的 `模块清单与职责`、`依赖方向`、`架构原则与跨阶段约束`；`high-level-design.md` 的 `适用性`；`nonfunctional-requirements.md` 的 `Status`。
- `C:/Study/shared-skills/.claude/worktrees/stage-5/plugin/skills/test-case-design/references/review-criteria.md` 全文（二级标题与固定七行标签）；`文档模板.md` 的第三～九节（模型形态字段、`coverage_items`、`cases`、`procedures`、`data_items`、`environment_items`、`DEC` 字段）；`覆盖率与完成准则.md` 第三、四节；`技术选型与组合.md`。
- 现行待改文件：`plugin/skills/test-case-design/scripts/check_docs.py`、`scripts/tcd/vocab.py`、`scripts/tcd/checks/_rules.py`；新增 `scripts/tcd/prepare.py`、`scripts/tcd/review.py`；参考 `scripts/tcd/loader.py`、`scripts/tcd/report.py`、`scripts/tcd/checks/__init__.py`、`scripts/review_prep.py`（只作候选词表与分句方式参照）；测试 `tests/test-case-design/test_prepare.py`、`test_review.py`、`test_check_docs.py`、`test_checks_legacy.py`。

## Global Constraints

- 工作目录是 worktree `C:/Study/shared-skills/.claude/worktrees/stage-5`（分支 `stage-5`）；所有命令与提交都在此目录内执行，不切主仓库。
- 本子阶段只改这些文件：修改 `plugin/skills/test-case-design/scripts/check_docs.py`、`scripts/tcd/vocab.py`、`scripts/tcd/checks/_rules.py`；新增 `scripts/tcd/prepare.py`、`scripts/tcd/review.py`；新增测试 `tests/test-case-design/test_prepare.py`、`test_review.py`，修改 `tests/test-case-design/test_check_docs.py`、`test_checks_legacy.py`。不改 `loader.py`、`report.py`、`checks/` 除 `_rules.py` 外的任何文件、`schema.py`、`refs.py`、`decisions.py`、`text.py`、`legacy.py`、`numbering.py`、`review_prep.py`、`SKILL.md`、`references/`、`README.md`、版本号、`test_example.py`、需求与 issue 文件；不把测试或临时产物放进 `plugin/skills/test-case-design/`。
- 依赖单向：`check_docs.py` 可导入 `checks`、`prepare`、`review`、`report`、`numbering`、`tempfile`；`prepare.py` 只导入 `loader`、`vocab`、`report` 与标准库；`review.py` 只导入 `vocab`、`report` 与标准库；两者互不导入，均不导入 `checks`；`checks/_rules.py` 保持只导入 `loader`、`vocab`、`schema`。
- 审核材料的文件名、固定二级标题、报告块标签、空集合标记、目录哈希前缀与长度、表 A 附注、`N_SWITCH_TEXT_RE` 全部在 `vocab.py` 定义；`prepare.py`、`review.py` 不写这些字面量（测试 fixture 与错误消息中的说明文字除外）；`_rules.py` 只同步用法与退出码说明，不新增规则、词表或阈值输出，不打印 `N_SWITCH_TEXT_RE`。
- 退出码：`prep-review` 退 0/2；`reconcile` 退 0/1/2；`aggregate-reports` 退 0/2；本子阶段不使用退 3。`aggregate-reports` 在 8 组未全部通过 `reconcile`（含缺报告、缺段、差集非空、brief 输入错）时退 2 且不写 `table-a.md`。
- `prep-review` 只写 `--out` 目录：拒绝 `--out` 等于或位于产出目录内；只覆盖 `shared.md`、`warn.txt`、`brief-1..8.md`、`overall-brief.md`（`--user-summary` 给出时复制 `user-summary.md`）；不创建/覆盖/删除 `rules.txt`、`ledger.md`、`report-*.md` 或其他文件；`rules.txt` 必须已存在。全部校验与文本计算完成后再写文件；写入用同目录临时文件 + `os.replace`，失败清理临时文件。
- 所有生成文本（`.md`、`.txt`、终端输出、错误消息）经 `report.safe_text`；UTF-8 无 BOM、LF、末尾一个换行；顺序由声明顺序或明确规则决定，不用时间戳、随机值或目录遍历顺序。
- 判据文件路径按 `scripts/tcd/prepare.py` 的 `Path(__file__).resolve().parents[2] / "references"` 定位 `review-criteria.md`、`文档模板.md`、`覆盖率与完成准则.md`、`技术选型与组合.md`；只读文本，不导入为模块；判据节抽取不改变原文。
- `reconcile` 的应审键与已核对键按完整字符串比较：`（无）` 只在独占一行时视为空集合；不剥列表符号、不做前缀或子串匹配；同一行重复键去重；组 6 对键 `TC-<n>|TCOV-<m>` 是独立键。
- 固定不符合块的解析与表 A 聚合照设计：只聚合 `条目` 被 2 个及以上不同报告组报出的结构化块；缺标签、标签顺序错、`条目` 非法或 `判据` 为空都进「未结构化解析」并原样保留；`判据核对通过`、Markdown 标题与空行不进未结构化解析段；`## 已核对条目` 及之后不解析为不符合块。
- 结构化索引只用 `loader.ref_numbers` 展开编号区间；不写第二套区间或编号正则。报告块标签正则由 `vocab.REPORT_BLOCK_LABELS` 派生；键正则由 `vocab.BUILTIN_PREFIXES` 派生。
- 所有消息、测试源码与计划正文字符只用 BMP（不出现码点大于 U+FFFF 的字符或 U+FE0F）。
- 不装新工具；不改仓库配置；不 push；不 `--amend`；提交信息不加 `Co-Authored-By` 等署名。各任务提交带 `--no-verify`（旧 `test_example.py` 在 5-5 重写前必然失败），并在提交报告中注明；不得用于绕过其它仓库规则。
- 提交只用显式文件路径，不用 `git add -A`；不 `git add` 设计/计划/`.scratch/` 文件或他人产物。
- 无需求缺口；发现设计或需求缺口停下报告，不自行补写。

## Review Focus

- 输入校验失败不留下半份材料：`--out` 在产出目录内、缺 `rules.txt`、依据/源码/摘要不存在、机械报告有 `err` 或格式不对、判据文件缺节或重复，都必须在写文件之前退 2，`--out` 中已有的 `rules.txt`、`ledger.md`、旧报告保持原样。由 Task 2 的 `PrepHappyPathTests` 错误用例与 `test_prep_failure_writes_nothing` 覆盖。
- 非 BMP 与非法输入文本不破坏输出：六 JSON 文本或依据文件含码点大于 U+FFFF 的字符时，生成的材料用 `report.safe_text` 替换为 `<U+...>`；非 UTF-8 的 `--user-summary`、机械报告或报告文件退 2，不抛 `UnicodeDecodeError`。由 Task 2 的 `test_safe_text_applied`、Task 6 的 `test_reconcile_non_utf8_report_exit_2` 覆盖。
- 报告块边界判断：缺标签、标签顺序错、标签行后跟非下一标签、`判据` 为空、`条目` 非法、块前后散文，都进「未结构化解析」且保留原行与绝对路径；半角冒号也可解析；`## 已核对条目` 段内的文字不被当成不符合块；`判据核对通过` 不误报。由 Task 6 的 `test_scan_report_malformed_blocks` 与 `test_table_a_unstructured_kept` 覆盖。
- 订正链、DEC 编号与引用区间：互提索引用 `ref_numbers` 避免 `DEC-1` 命中 `DEC-10`；被订正链末端取最新有效条目，撤销记录不带入组 5；环不无限循环；组 8 无 DEC 时链表与索引写「（无）」。由 Task 5 的 `test_group8_chains_and_reverse_index` 与 Task 4 的 `test_group5_tail_and_forbid` 覆盖。
- 空集合、缺报告与多报：应审键为空写 `（无）` 且报告空段过对账；报告多一个键或缺一个键退 1；`TC-1` 与 `TC-10` 严格区分；组 6 只写 `TC-1` 不算覆盖 `TC-1|TCOV-1`；`--brief`/`--report` 单对模式只读传入路径。由 Task 6 的 `test_reconcile_empty_and_pair_keys`、`test_reconcile_exit_codes`、`test_reconcile_single_pair` 覆盖。
- 源码静态索引不执行被测：`--src` 指向的 Python 文件含 `sys.exit(2)`、模块常量、`if` 条件、长字符串时被索引，文件顶层的写标记语句不运行；语法错与非法 UTF-8 文件跳过并记说明，不抛异常；未给 `--src` 时写未提供说明。由 Task 4 的 `test_source_index_static_only` 与 `test_group4_literal_positions` 覆盖。

---

### Task 1: `vocab.py` 审核材料常量与用法/退出码同步

**Files:**
- Modify: `C:/Study/shared-skills/.claude/worktrees/stage-5/plugin/skills/test-case-design/scripts/tcd/vocab.py`
- Modify: `C:/Study/shared-skills/.claude/worktrees/stage-5/plugin/skills/test-case-design/scripts/tcd/checks/_rules.py`
- Modify: `C:/Study/shared-skills/.claude/worktrees/stage-5/plugin/skills/test-case-design/scripts/check_docs.py`（只改 `USAGE` 常量）
- Test: `C:/Study/shared-skills/.claude/worktrees/stage-5/tests/test-case-design/test_prepare.py`（新建，先放常量测试）
- Test: `C:/Study/shared-skills/.claude/worktrees/stage-5/tests/test-case-design/test_check_docs.py`（补 `--rules` 词断言）
- Test: `C:/Study/shared-skills/.claude/worktrees/stage-5/tests/test-case-design/test_checks_legacy.py`（补 `--rules` 新用法行断言）

**Interfaces:**
- Consumes: 设计 `公开接口清单（判据 3）` 的 `tcd.vocab` 追加常量表与 `scripts/check_docs.py` 命令行；`stage-design-5-3.md` 的 `_rules._USAGE_LINES` 与 `rules_text` 行为。
- Produces: 下列常量与别名（值逐字如下）：

```python
REVIEW_DIR_PREFIX = "tcd-review-"
REVIEW_DIR_HASH_LEN = 12
SHARED_MD = "shared.md"
WARN_TXT = "warn.txt"
RULES_TXT = "rules.txt"
OVERALL_BRIEF_MD = "overall-brief.md"
TABLE_A_MD = "table-a.md"
USER_SUMMARY_MD = "user-summary.md"
BRIEF_MD_TEMPLATE = "brief-{}.md"
REPORT_MD_TEMPLATE = "report-{}.md"
REPORT_OVERALL_MD = "report-overall.md"
GROUP_COUNT = 8
BRIEF_KEYS_HEADING = "## reconcile 应审键清单"
CHECKED_HEADING = "## 已核对条目"
EMPTY_LIST_MARK = "（无）"
REPORT_BLOCK_LABELS = ("判据", "条目", "覆盖项", "字段", "问题与依据", "改法要点", "关联条目")
TABLE_A_NOTE = "某组未报某条目 ≠ 该组主张其合格"
UNSTRUCTURED_LABEL = "未结构化解析"
CRITERIA_TOTAL_HEADING = "## 总则"
CRITERIA_GROUP_PREFIX = "## 判据组 "
CRITERIA_OVERALL_HEADING = "## 整体审查判据"
N_SWITCH_TEXT_RE = re.compile(r"(?<![0-9A-Za-z-])[1-9]\d*-switch(?![0-9A-Za-z-])")
MODEL_FORM_ORDER = MODEL_FORMS  # 别名，不新增副本
```

- `USAGE` 与 `_rules._USAGE_LINES` 同时追加以下行（保留原有行与结尾「其余子命令在后续子阶段提供。」）：

```text
  check_docs.py prep-review <产出目录> --out <临时材料目录> --basis <依据文件> [--src <路径>]... [--user-summary <文件>] [--mech-report <文件>] [--baseline-diff <文件>]
  check_docs.py reconcile --out <临时材料目录> [--brief <brief 文件> --report <报告文件>]
  check_docs.py aggregate-reports --out <临时材料目录>
prep-review 退出码：0 成功；2 用法、输入、环境错误、机械检查未退 0 或规则文件缺失。
reconcile 退出码：0 全部应审键已核对；1 缺报告、缺已核对段或应审与已核对不一致；2 用法、输入或环境错误。
aggregate-reports 退出码：0 表 A 已生成（未结构化解析只附注）；2 用法、输入、环境错误或 8 组未全部通过对账。
```

- [ ] **Step 1: 写失败测试**

  新建 `test_prepare.py`，顶部与现有测试相同设置 `sys.path`：

  ```python
  HERE = Path(__file__).resolve().parent
  SCRIPTS = HERE.parent.parent / "plugin" / "skills" / "test-case-design" / "scripts"
  sys.path.insert(0, str(SCRIPTS))
  from tcd import vocab  # noqa: E402

  class ReviewConstantsTests(unittest.TestCase):
      def test_file_name_and_heading_constants(self):
          self.assertEqual(vocab.SHARED_MD, "shared.md")
          self.assertEqual(vocab.WARN_TXT, "warn.txt")
          self.assertEqual(vocab.RULES_TXT, "rules.txt")
          self.assertEqual(vocab.OVERALL_BRIEF_MD, "overall-brief.md")
          self.assertEqual(vocab.TABLE_A_MD, "table-a.md")
          self.assertEqual(vocab.USER_SUMMARY_MD, "user-summary.md")
          self.assertEqual(vocab.BRIEF_MD_TEMPLATE, "brief-{}.md")
          self.assertEqual(vocab.REPORT_MD_TEMPLATE, "report-{}.md")
          self.assertEqual(vocab.REPORT_OVERALL_MD, "report-overall.md")
          self.assertEqual(vocab.GROUP_COUNT, 8)
          self.assertEqual(vocab.BRIEF_KEYS_HEADING, "## reconcile 应审键清单")
          self.assertEqual(vocab.CHECKED_HEADING, "## 已核对条目")
          self.assertEqual(vocab.EMPTY_LIST_MARK, "（无）")
          self.assertEqual(vocab.REPORT_BLOCK_LABELS,
                           ("判据", "条目", "覆盖项", "字段", "问题与依据", "改法要点", "关联条目"))
          self.assertEqual(vocab.TABLE_A_NOTE, "某组未报某条目 ≠ 该组主张其合格")
          self.assertEqual(vocab.UNSTRUCTURED_LABEL, "未结构化解析")
          self.assertEqual(vocab.CRITERIA_TOTAL_HEADING, "## 总则")
          self.assertEqual(vocab.CRITERIA_GROUP_PREFIX, "## 判据组 ")
          self.assertEqual(vocab.CRITERIA_OVERALL_HEADING, "## 整体审查判据")
          self.assertEqual(vocab.REVIEW_DIR_PREFIX, "tcd-review-")
          self.assertEqual(vocab.REVIEW_DIR_HASH_LEN, 12)
          self.assertIs(vocab.MODEL_FORM_ORDER, vocab.MODEL_FORMS)

      def test_nswitch_text_regex_matches_sentences_only(self):
          self.assertIsNotNone(vocab.N_SWITCH_TEXT_RE.search("订正 DEC-4：档位改为 2-switch"))
          self.assertIsNotNone(vocab.N_SWITCH_TEXT_RE.search("12-switch"))
          self.assertIsNone(vocab.N_SWITCH_TEXT_RE.search("0-switch"))
          self.assertIsNone(vocab.N_SWITCH_TEXT_RE.search("x2-switch"))
          self.assertIsNone(vocab.N_SWITCH_TEXT_RE.search("2-switchx"))
  ```

  在 `test_check_docs.py` 的 `test_rules_command` 中补 `prep-review`、`reconcile`、`aggregate-reports`、`机械检查未退 0`；在 `test_checks_legacy.py` 的 `test_rules_text_contains_all_rules_words_and_thresholds` 末尾断言：

  ```python
  for needle in (
      "check_docs.py prep-review <产出目录>",
      "check_docs.py reconcile --out",
      "check_docs.py aggregate-reports --out",
      "prep-review 退出码：0 成功；2 用法、输入、环境错误、机械检查未退 0 或规则文件缺失。",
      "reconcile 退出码：0 全部应审键已核对；1 缺报告、缺已核对段或应审与已核对不一致；2 用法、输入或环境错误。",
      "aggregate-reports 退出码：0 表 A 已生成（未结构化解析只附注）；2 用法、输入、环境错误或 8 组未全部通过对账。",
  ):
      self.assertIn(needle, text)
  self.assertNotIn("N_SWITCH_TEXT_RE", text)
  ```

- [ ] **Step 2: 运行测试确认失败**

  Run: `python tests/test-case-design/test_prepare.py`
  Expected: FAIL（`AttributeError` 或常量不存在）

- [ ] **Step 3: 实现常量与用法行**

  在 `vocab.py` 末尾追加上述常量，`MODEL_FORM_ORDER` 用别名；在 `_rules._USAGE_LINES` 与 `check_docs.USAGE` 的原有行之后、`其余子命令在后续子阶段提供。` 之前插入同样 6 行（三个用法行与三个退出码行）；不改 `_rules.rules_text()` 的其它段。

- [ ] **Step 4: 运行测试确认通过**

  Run: `python tests/test-case-design/test_prepare.py`、`python tests/test-case-design/test_check_docs.py`、`python tests/test-case-design/test_checks_legacy.py`
  Expected: 三个文件退出码 0

- [ ] **Step 5: 提交**

  ```bash
  git add plugin/skills/test-case-design/scripts/tcd/vocab.py plugin/skills/test-case-design/scripts/tcd/checks/_rules.py plugin/skills/test-case-design/scripts/check_docs.py tests/test-case-design/test_prepare.py tests/test-case-design/test_check_docs.py tests/test-case-design/test_checks_legacy.py
  git commit --no-verify -m "feat(test-case-design): 增加审核材料常量与三个子命令用法"
  ```

---

### Task 2: `tcd.prepare` 校验、判据抽取、共享材料与 brief 骨架

**Files:**
- Create: `C:/Study/shared-skills/.claude/worktrees/stage-5/plugin/skills/test-case-design/scripts/tcd/prepare.py`
- Test: `C:/Study/shared-skills/.claude/worktrees/stage-5/tests/test-case-design/test_prepare.py`

**Interfaces:**
- Consumes: `vocab` 的 Task 1 常量、`loader.load`/`InputError`/`ref_numbers`/`SIX_FILES`、`report.emit`/`safe_text`/`EXIT_OK`/`EXIT_USAGE`；设计 `公开接口清单（判据 3）`、`输入输出契约（判据 4）`、`处理逻辑与判断顺序（判据 10）` 的 `prep-review` 步骤与 `shared.md`、`warn.txt`、`brief-1..8.md`、`overall-brief.md` 格式。
- Produces:
  - `PrepReviewRequest`（`@dataclass(frozen=True)`，字段 `root: Path`、`out_dir: Path`、`basis: tuple[Path, ...]`、`sources: tuple[Path, ...]`、`user_summary: Optional[Path]`、`mech_report: Path`、`baseline_diff: Optional[Path]`）。
  - `review_dir(prod_dir: Path) -> Path`：`realpath` → `normcase` → UTF-8 编码的 SHA-256 前 12 位小写十六进制 → `Path(tempfile.gettempdir()) / ("tcd-review-" + 12 位)`；不创建目录。
  - `cmd_prep_review(request: PrepReviewRequest) -> int`：按设计「`prepare.cmd_prep_review`」12 步执行，成功退 0、打印 `已生成审核材料：shared.md、warn.txt、brief-1.md .. brief-8.md、overall-brief.md（目录：<out>）`；错误打印说明退 2。
  - 私有接口（供后续任务使用，签名固定）：
    - 模块常量：`REFERENCES_DIR`、`CRITERIA_PATH`、`DOC_TEMPLATE_PATH`、`COVERAGE_DOC_PATH`、`TECH_SELECTION_PATH`（均为 `Path`；分别对应 `references/`、`review-criteria.md`、`文档模板.md`、`覆盖率与完成准则.md`、`技术选型与组合.md`）。
    - `@dataclass class _Context`：`docs: loader.Docs`、`models: list[Any]`、`tcovs: list[Any]`、`cases: list[Any]`、`procs: list[Any]`、`data: list[Any]`、`env: list[Any]`、`user_decs: list[Any]`、`model_decs: list[Any]`、`decs: list[Any]`（先 user 后 model）、`coverage_map: list[Any]`；辅助按 id 查对象可用模块函数完成。
    - `@dataclass class _Material`：`request: PrepReviewRequest`、`ctx: _Context`、`criteria: dict[str, str]`、`basis_texts: dict[Path, str]`（绝对路径 -> 全文）、`user_summary_text: Optional[str]`、`baseline: Optional[dict[str, Any]]`（`{"path": Path, "base_rev": Optional[str], "empty_tree": Optional[bool]}`）、`warns: list[dict[str, Any]]`。
    - `_split_sections(text: str) -> list[tuple[str, str]]`：按 `## ` 二级标题切分，返回 `(标题行, 原文整节含标题)`；标题重复保留检测能力。
    - `_load_criteria(path: Path = CRITERIA_PATH) -> dict[str, str]`：返回键 `"总则"`、`"判据组 1"`…`"判据组 8"`、`"整体审查判据"`；组标题必须为 `## 判据组 <N>：...`（可解析数字 1～8）；缺任一、重复任一或文件读不了抛 `loader.InputError`。
    - `_build_context(docs: loader.Docs) -> _Context`：按设计「上下文索引口径」收集列表；畸形值安全跳过。
    - `_variant_of(model: Any) -> Optional[str]`：与 `checks/_shared.model_variant_of` 同规则的本模块私有实现（状态转移合法 variant 原串；组合 `strength` 且 `strategy.variant == ""`；分类树 `variant`；其余四门 `variant == ""` 返回 `""`；非法 `None`）。
    - `_expand_element(model: Any, element_id: str) -> str`、`_expand_tcov(ctx: _Context, tcov: Any) -> list[str]`、`_expand_models(ctx: _Context) -> list[str]`：按设计「模型元素展开函数（共享）」输出。
    - `_attach_group(group: int, material: _Material) -> list[str]`：本任务先对 1～8 组返回 `["（无）"]`，后续任务替换对应分支。
    - `_render_clusters(material: _Material) -> list[str]`：本任务先返回 `["（无）"]`，Task 3 替换。
    - `_render_shared(material: _Material) -> str`、`_render_brief(material: _Material, group: int) -> str`、`_render_overall_brief(material: _Material) -> str`、`_render_warn(warns: list[dict[str, Any]]) -> str`。
    - `_write_atomic(path: Path, text: str) -> None`：把 `report.safe_text(text)` 以 UTF-8、`newline="\n"` 写到同目录临时文件后 `os.replace`；失败清理临时文件并抛 `OSError`。

- [ ] **Step 1: 写失败测试**

  在 `test_prepare.py` 追加（保留 Task 1 测试）。测试辅助：

  ```python
  def make_review_root(tmp: Path) -> Path:
      # 写六 JSON：TM-1 状态转移[全状态]（states 待支付/已支付，T1/T2），
      # TCOV-1 覆盖 待支付、TCOV-2 覆盖 已支付，TC-1 输入含非 BMP 字符 ch = chr(0x1F600)
      # 与 "提交支付 --dry-run"，preconditions "处于待支付"，expected "退出码 0"，
      # data_refs ["DATA-1"]，env_refs ["ENV-1"]，pre_tc_refs []；
      # TP-1 executor 脚本、ordered_tc_refs ["TC-1"]、startup "启动服务"、relation "顺序执行"；
      # DATA-1 reset_requirement "每个用例前重置"、body ""；ENV-1 item_name "订单服务"；
      # user_decisions 空，model_decisions [DEC-1 step 第 1 步]；coverage_map 两条均 tc_refs ["TC-1"]。
      # 用 json.dumps(ensure_ascii=False) 写文件；全部 JSON 字段照模板骨架补齐。
      return tmp

  def make_request(root: Path, out: Path, **overrides) -> prepare.PrepReviewRequest:
      basis = tmp_basis_file()
      kwargs = dict(root=root, out_dir=out, basis=(basis,), sources=(),
                    user_summary=None, mech_report=tmp_mech_report([]), baseline_diff=None)
      kwargs.update(overrides)
      return prepare.PrepReviewRequest(**kwargs)
  ```

  （`tmp_basis_file` 写 `依据文件第一行`；`tmp_mech_report` 写 `{"issues": issues}`。）

  ```python
  class ReviewDirTests(unittest.TestCase):
      def test_review_dir_is_stable_absolute_and_does_not_create(self):
          root = Path(tempfile.mkdtemp())
          first = prepare.review_dir(root)
          second = prepare.review_dir(root / ".")
          self.assertEqual(first, second)
          self.assertTrue(first.name.startswith("tcd-review-"))
          self.assertEqual(len(first.name), len("tcd-review-") + 12)
          self.assertRegex(first.name[len("tcd-review-"):], r"^[0-9a-f]{12}$")
          self.assertEqual(first.parent, Path(tempfile.gettempdir()))
          self.assertFalse(first.exists())

  class CriteriaTests(unittest.TestCase):
      def test_load_real_criteria_sections(self):
          data = prepare._load_criteria()
          self.assertIn("## 总则", data["总则"])
          for n in range(1, 9):
              self.assertTrue(data[f"判据组 {n}"].startswith(f"## 判据组 {n}："))
          self.assertIn("## 整体审查判据", data["整体审查判据"])
          self.assertNotIn("## 判据组 2：", data["判据组 1"])
      def test_missing_or_duplicate_section_raises_input_error(self):
          # 临时判据文本缺一组 -> loader.InputError；重复 总则 -> loader.InputError
  ```

  `ExpandTests` 直接构造 `loader.Docs` 与模型 dict，逐形态断言 `_expand_element`/`_expand_tcov` 包含：状态 `from=待支付`、`event=支付`、`to=已支付`；判定表 `条件[`、`动作[`、`infeasible_reason=`；分类树 `ROOT(` 与叶名；等价类 `kind`；组合 `A=x`；边界值含 `Decimal` 计算出的点值与 `target_value`（TCOV 有 `target_value` 时）；场景 `actor` 与 `action`。

  `PrepHappyPathTests`（用 `make_review_root` 与临时 `out`，先写 `out/rules.txt` 内容 `"规则占位\n"`，mech report 显式传入一条 `{"file":"Test Data Requirements.json","entry_id":"DATA-1","field":"data_refs","rule":"W1","level":"warn","message":"data_refs 字段未引用（文本是否提及见对照材料）"}`，`user_summary` 写 `"用户摘要正文\n"`，`sources` 给一个存在目录；不直接使用 `make_request` 的默认空 mech report）：
  - `test_generates_all_materials_and_preserves_others`：预置 `out/ledger.md`、`out/report-1.md` 与 `out/rules.txt`；调 `cmd_prep_review` 退 0；断言 `shared.md`、`warn.txt`、`brief-1.md`…`brief-8.md`、`overall-brief.md`、`user-summary.md` 存在；`ledger.md`、`report-1.md`、`rules.txt` 内容不变；`warn.txt` 含 `机械检查 warn 提示（仅提示，不产生不符合）` 与 `[warn] W1 Test Data Requirements.json DATA-1 data_refs：data_refs 字段未引用（文本是否提及见对照材料）`；`shared.md` 含主标题 `# 审核共享对照材料` 与其下 6 个二级标题（`## 材料绝对路径`、`## 工具硬边界与阅读范围`、`## 模型摘要`、`## TCOV 元素展开与反向映射`、`## 跨条目全量一行总览表`、`## 高相关簇表`）与 `TC-1`、`TCOV-1`、`TP-1（executor：脚本，位次：1）`、`| id | data_refs | pre_tc_refs | 所属 TCOV | input（压缩空白） | preconditions | expected |`、非 BMP 字符被替换成 `<U+1F600>` 且原文 `chr(0x1F600)` 不在输出中；`overall-brief.md` 含 `## 整体审查判据`、`table-a.md`、`report-overall.md`、`report-1.md`，不含 `## reconcile 应审键清单`。
  - `test_brief_keys_and_attachments_skeleton`：提取各 brief：组 1/2/4 应审键为 `TC-1`；组 3 为 `TC-1`、`TP-1`；组 5 为 `TM-1`、`TCOV-1`、`TCOV-2`；组 6 为 `TC-1|TCOV-1`、`TC-1|TCOV-2`；组 7 为 `TC-1`、`TP-1`、`DATA-1`、`ENV-1`（按 `vocab.BUILTIN_PREFIXES` 的 `TC` 在 `TP` 之前的顺序）；组 8 为 `DEC-1`；组 1 判据原文含 `## 总则` 与 `## 判据组 1：` 且不含 `## 判据组 2：`；组 2 子清单 `2.1` 行写 `（无）`（`assertion_layer` 为 `落在输出上`）；组 5 子清单 `5.4` 行含 `TM-1`；每份 brief 含 `## 材料绝对路径与只读边界` 与完整绝对路径、`report-N.md` 路径、工具硬边界句；附件区暂写 `（无）`；`shared.md` 的高相关簇段写 `（无）`。
  - `test_safe_text_applied`：`chr(0x1F600) not in` 所有生成文件文本，且 `shared.md`/`brief-3.md` 含 `<U+1F600>`。
  - `test_failure_writes_nothing`：分别构造 `--out` 位于 root 内（`root / "out"`）、缺 `rules.txt`、`basis` 指向不存在文件、机械报告有 `level:"err"`、机械报告非法 JSON、`user_summary` 非 UTF-8 文件、`baseline_diff` 非法 JSON；每次只保留预置的 `rules.txt`（和 `ledger.md`）并将返回 2，`shared.md`/`warn.txt`/`brief-1.md` 不存在；stdout 含 `prep-review` 或具体原因。
  - `test_review_dir_error_hint`：缺 `rules.txt` 时 stdout 含 `prepare.review_dir(root)` 返回路径的字符串。

- [ ] **Step 2: 运行测试确认失败**

  Run: `python tests/test-case-design/test_prepare.py`
  Expected: FAIL（`ModuleNotFoundError: tcd.prepare`）

- [ ] **Step 3: 实现 `prepare.py` 的 Task 2 部分**

  按设计「`prepare.cmd_prep_review`」顺序：校验 `--out` 不位于/等于 `root`（`resolve()`）、`out` 存在为目录或创建、`rules.txt` 存在且为文件（缺失错误含 `review_dir(root)` 提示）；校验 basis 至少一个且均为可读 UTF-8 文件、sources 存在、user_summary 可读 UTF-8、baseline_diff 合法 JSON 对象并取 `base_rev`/`empty_tree`、判据文件节、机械报告六字段与零 `err`、`loader.load(root)`；构造 `_Material`；先渲染全部文本再写。写文件顺序 `warn.txt`、`shared.md`、`brief-1.md`…`brief-8.md`、`overall-brief.md`、需复制的 `user-summary.md`。材料格式照设计「输出：`shared.md`」「输出：`brief-1.md` … `brief-8.md`」「输出：`overall-brief.md`」「输出：`warn.txt`」；本任务 `shared.md` 的高相关簇段与每份 brief 的 `## 本组专属附件` 先输出 `（无）`；`_attach_group` 与 `_render_clusters` 预留占位。所有读取错误捕获为 `loader.InputError`/`OSError`/`UnicodeDecodeError` 后打印并退 2；不写宽泛 `except Exception`。

- [ ] **Step 4: 运行测试确认通过**

  Run: `python tests/test-case-design/test_prepare.py`
  Expected: PASS（Task 1 与 Task 2 用例全过）

- [ ] **Step 5: 提交**

  ```bash
  git add plugin/skills/test-case-design/scripts/tcd/prepare.py tests/test-case-design/test_prepare.py
  git commit --no-verify -m "feat(test-case-design): 实现 prep-review 校验、共享材料与 brief 骨架"
  ```

---

### Task 3: 高相关簇表与组 1～3 专属附件

**Files:**
- Modify: `C:/Study/shared-skills/.claude/worktrees/stage-5/plugin/skills/test-case-design/scripts/tcd/prepare.py`
- Test: `C:/Study/shared-skills/.claude/worktrees/stage-5/tests/test-case-design/test_prepare.py`

**Interfaces:**
- Consumes: Task 2 的 `_Context`、`_Material`、`_attach_group`、`_render_clusters`、`_load_criteria`、`loader.ref_numbers`、`vocab.TRANSCRIBE_PREFIXES`/`LITERAL_PATTERNS`。
- Produces:
  - `_render_clusters(material: _Material) -> list[str]`：按设计「输出：`shared.md`」第 7 节 a/b/c/d 规则生成；只输出成员数 ≥2 的簇；无簇返回 `["（无）"]`。
  - `_sentences(text: str) -> list[str]`：按正则 `[。；;\n①-⑩]|\d+[）)]` 切分，去空串并去首尾空白。
  - `_clause_hits(text: str, words: Sequence[str]) -> list[tuple[str, str]]`：逐分句返回 `(命中词, 分句原文)`，同分句多命中按 `words` 顺序逐一产出；用于组 3 的转述与指代候选。
  - `_attach_group` 的 `1`、`2`、`3` 分支：返回设计「附件生成（每组）」组 1/2/3 的小节行列表（每节以 `### ` 标题开头）；其余组仍返回 `["（无）"]`。

- [ ] **Step 1: 写失败测试**

  在 `test_prepare.py` 追加 `Group123Tests`，用新的小夹具（可复用 `make_review_root` 并覆盖字段）：
  - 模型 TM-1 状态转移[全状态]；TCOV-1 覆盖 `待支付`；TC-1、TC-2 均引用 `DATA-1`、`ENV-1`，均被 `coverage_map` 的 `TCOV-1` 覆盖，`pre_tc_refs` 空；TC-1 `preconditions="处于待支付"`，TC-2 同；`common_preconditions="所有用例前重置订单表"`。
  - TC-1 `input`：
    ```text
    提交 --dry-run 支付
    用户提出：点击提交
    测试人员先打开 `订单-1` 页面
    上面那段说明需要核对
    备注：
    下一行内容
    ```
    TC-2 `input="提交 --dry-run 支付"`、`expected="退出码 1 错误码 E_AUTH"`；TC-1 `expected="退出码 1 错误码 E_AUTH"`；无 TC-10。
  - TP-1 `startup="启动服务"`、`relation="接着执行"`；DEC-1 `decision="TC-1 至 TC-2 的顺序约定"`；DEC-2 `decision="TC-10 与 TC-1 无关"`；DEC-3 `decision="TC-2 的单条说明"`。
  - 测试方法：
    - `test_high_related_clusters`：提取 `shared.md` 的 `## 高相关簇表` 段（辅助 `_section(text, heading, next_prefix)`）；断言该段含 TC-1 与 TC-2，类别 `a`、`b`、`c`、`d` 各至少一块（d 的键含 `E_AUTH` 与 `TM-1`），含 `DATA-1` 的 `description` 原文，且不出现仅单成员簇说明；另用单 TC 夹具断言 `（无）`。
    - `test_group1_attachment`：brief-1 `## 本组专属附件` 含 `### 依据路径`、依据文件绝对路径、`### TC 上下文` 且含 `TC-1` 与 `assertion_layer`、`### TC ↔ TCOV ↔ 模型元素展开` 含 `T1: from=待支付`、`### 规则文件` 含 `rules.txt` 与「机械项已由脚本检查，不查不报」。
    - `test_group2_reverse_index_and_fixtures`：brief-2 附件含 `### 逐条 TC 上下文卡`、`### 公共前置与前置闭包`（`common_preconditions` 原文）、`### 关联 TP 上下文`（`TP-1`、`executor=脚本`、`startup`、`stop_and_teardown`）、`### 夹具原文`（`DATA-1` 的 `body`/`reset_requirement`、`ENV-1` 的 `item_name`）；`TC-1` 的 DEC 反向索引含 DEC-1 与 DEC-2（区间展开 `TC-1 至 TC-2` 覆盖 TC-1），且不把 DEC-2 的 `TC-10` 当成 TC-1 的文本命中只凭编号（断言 DEC-2 出现是因为文本含 `TC-1` 本身；另用只含 `TC-10` 的 DEC-4 断言不出现在 TC-1 项下）；`TC-2` 项下有 DEC-1、DEC-3。
    - `test_group3_transcription_and_reference_cards`：brief-3 附件含 `### 3.1 输入与转述候选`，其中 `用户提出：点击提交` 所在分句因以 `vocab.TRANSCRIBE_PREFIXES` 开头不被标为候选（断言 `TC-1｜候选词=用户提出` 不存在），而 `测试人员` 候选命中并带「候选提示非结论」；含 `### 3.2 指代候选卡`，`订单-1` 出现在引号/反引号内片段且不出现在外文本片段，`上面那段` 候选命中，含 `冒号后` 与「候选提示非结论」；含 `### 3.3 已挂 refs 对照卡`，列出 `DATA-1` 三字段与 `ENV-1` 两字段及 `TP-1` 的 `startup`。

- [ ] **Step 2: 运行测试确认失败**

  Run: `python tests/test-case-design/test_prepare.py`
  Expected: FAIL（簇与附件仍为 `（无）`）

- [ ] **Step 3: 实现簇表与组 1～3 附件**

  在 `prepare.py` 增加聚类辅助（旗标正则 `(?:^|\s)--?[A-Za-z][\w-]*`、命令主词取压缩空白后首个 `^[A-Za-z][A-Za-z0-9_.-]*$` 词、前缀取压缩空白后前 16 字符、退出码/错误码集合与 TM 集合、仅成员 ≥2）及 `_attach_group` 的 1/2/3 分支；严格按设计对应附件文字与排序。组 1 的上下文行与组 2 的 DEC 反向索引用 `loader.ref_numbers`；组 3 分句用 `_sentences`。候选词表与宽松变化词不得与 `vocab.TRANSCRIBE_PREFIXES` 混用：3.1 跳过以 `TRANSCRIBE_PREFIXES` 中任一词开头的分句。

- [ ] **Step 4: 运行测试确认通过**

  Run: `python tests/test-case-design/test_prepare.py`
  Expected: PASS

- [ ] **Step 5: 提交**

  ```bash
  git add plugin/skills/test-case-design/scripts/tcd/prepare.py tests/test-case-design/test_prepare.py
  git commit --no-verify -m "feat(test-case-design): 生成高相关簇表与组 1 至 3 专属附件"
  ```

---

### Task 4: 组 4～6 专属附件（字面值位置、源码静态索引、选档与组合、边界提示）

**Files:**
- Modify: `C:/Study/shared-skills/.claude/worktrees/stage-5/plugin/skills/test-case-design/scripts/tcd/prepare.py`
- Test: `C:/Study/shared-skills/.claude/worktrees/stage-5/tests/test-case-design/test_prepare.py`

**Interfaces:**
- Consumes: Task 2 的 `_Material`/`_Context`/`_attach_group`、Task 3 的 `_sentences`；`vocab.N_SWITCH_TEXT_RE`、`vocab.RISK_FORMS`、`vocab.STRENGTHS`、`vocab.MODEL_FORMS`；`loader.ref_numbers`。
- Produces:
  - 私有辅助：
    - `_decision_chains(ctx: _Context) -> dict[str, dict[str, Any]]`：键为全部 DEC 编号；每项含 `chain: list[str]`（从本条目沿订正/撤销边到末端，含本条目）、`tail: str`、`status`（`"有效末端"`/`"已撤销，不作为有效约定"`/`"检测到环"`）、`tail_entry: Optional[dict]`。算法照设计「订正链末端的建边算法」：目标为 `DEC_CORRECTION_RE`/`DEC_REVOKE_RE` 捕获编号，同目标只留源数字最大者；从每条 DEC 沿边走到无出边或遇已访问节点；末端 `decision` 以 `撤销 DEC-` 开头为已撤销。
    - `_boundary_points(boundary: Any, cls: Any, method: str) -> list[str]`：用 `Decimal(str(x))` 精确计算并返回 `format(d, "f")` 字符串列表；二值/三值规则照 `文档模板.md` 与 `覆盖率与完成准则.md` 对应边界值说明。
    - `_source_index(sources: Sequence[Path], base: Path) -> list[str]`：按设计组 4 源码索引规则扫描文件/目录，跳过目录名 `{.git, node_modules, .venv, venv, site-packages, dist, build, __pycache__}`、不跟随符号链接；Python 用 `ast.parse` 提取 `sys.exit`/`exit` 参数、`return` 常量（模块常量表展开一层）、`If`/`While` 条件 `ast.unparse`、长度 ≥4 字符串常量；JS/TS/Shell 用正则；语法或解码失败写跳过行，不抛异常；所有行带行号与相对路径（相对 `base` 或源根）。
  - `_attach_group` 的 `4`、`5`、`6` 分支：返回设计组 4/5/6 的小节行列表；其余组保持现状（7、8 仍 `（无）`）。

- [ ] **Step 1: 写失败测试**

  在 `test_prepare.py` 追加 `Group456Tests`：
  - `test_group4_literal_positions_and_no_src`：
    - 依据文件两行：`第一行：订单退出码为 2，错误码 E_AUTH。` 与 `第二行：标记 RESET-OK 重复 RESET-OK。`；TC-1 `expected="退出码 2，错误码 E_AUTH，标记 `RESET-OK`，另见 NOTFOUND"`；断言 brief-4 附件含 `### 预期结果字面值 ↔ 依据出现位置`，退出码行含 `值=2`、`出现次数=1`、位置含依据文件名与 `:1`；`E_AUTH` 行 `出现次数=1` 行号 1；`RESET-OK` 行 `出现次数=2` 行号 2；`NOTFOUND` 行 `出现次数=0` 且 `（无）`，且没有因此退 2。未给 `--src` 时 `### 源码静态索引` 段写 `（未提供源码路径，本附件不生成）`。
  - `test_source_index_static_only`：临时 `src/sample.py` 写入（`MARKER` 为临时目录下的绝对路径字符串）：

    ```python
    import sys
    from pathlib import Path
    MARKER = Path("<tmp>/marker.txt")
    RC = 3
    MARKER.write_text("ran", encoding="utf-8")
    def f(x):
        if x > 1:
            return RC
        sys.exit(2)
        print("payload")
    ```

    另放 `src/broken.py` 内容 `def f(:`、`src/note.bin` 写入非法 UTF-8 字节；以 `sources=(src,)` 运行 `prep-review`；断言 brief-4 含 `sample.py`、`sys.exit`/`2`、`RC` 或 `3`、`x > 1`、`payload`，含 `broken.py` 的跳过说明与 `note.bin` 按扩展名跳过说明；断言 `marker.txt` 不存在（未执行被测代码）；不抛异常且退 0。
  - `test_group4_dec_related`：`user_decisions` 一条 `DEC-1` 与 `model_decisions` 一条点名 `TC-1` 的 `DEC-2`；断言小组附件 `### DEC 关联摘录` 含两条完整字段与 `source`；无点名时写 `（无）`。
  - `test_group5_tail_and_forbid`：夹具：
    - `TM-1` 组合模型 `strategy.variant=""`、`strength="成对"`、`risk_level="高"`、`parameters=[{"id":"P1","name":"A","values":["x","y"]},{"id":"P2","name":"B","values":["p","q"]}]`、`constraints=[{"id":"C1","forbid":{"A":"x"},"reason":"A=x 与场景冲突"}]`（`base_values` 不适用于 `成对`，不写）；
    - `TCOV-1` 元素 `A=x`、`B=p`，可行；`TCOV-2` 元素 `A=x`、`B=q`，可行；`TCOV-3` 元素 `A=y`、`B=p`，`infeasible_reason="组合本身不可能"`；`TCOV-4` 元素 `A=y`、`B=q`，可行；均 `trace_refs` 指向 TM-1；
    - `TM-2` 状态转移[全状态] `risk_level="中"`；
    - `DEC-1` `step="第 0 步"`、`decision="风险中等，状态模型选全状态，组合选成对"`；`DEC-2` `decision="订正 DEC-1：组合档位改为 成对 并保留理由"`（订正链末端仍为 DEC-2）；`DEC-3` `decision="订正 DEC-2：组合档位改为 2-switch"`（末端 DEC-3，且含 2-switch）；
    - 断言 brief-5 含完成准则固定句；`### 风险定级与选档 DEC（订正链末端）` 含 DEC-3 与 `2-switch`，不含作为非末端被替换的 DEC-1/DEC-2 的 `id｜...` 条目行（可用 `DEC-1｜` 与 `DEC-2｜` 断言不在该段）；`### forbid 命中与未命中不可行清单` 含 `C1`、`命中 TCOV=TCOV-1、TCOV-2`（或按实际编号排序一致的行；测试断言含 `TCOV-1`、`TCOV-2` 及 `未命中任何 forbid 的不可行 TCOV` 段含 `TCOV-3`）；`### 有档位模型选档对照表` 含 `TM-1`、`成对`、`全方案有档位模型数=2`；`### 全方案技术组合结构表` 含 `strategy.techniques` 并集与 `TM-2` 行。
  - `test_group6_pairs_boundary_and_scenario`：
    - 边界值模型 `TM-1`（`model_form="边界值"`、`boundary_method="三值边界"`，`classes=[{"id":"CL-1","name":"金额","param":"金额","min":0.1,"max":0.3,"step":0.1}]`，`boundaries=[{"id":"B1","class_id":"CL-1","side":"lower","value":0.1},{"id":"B2","class_id":"CL-1","side":"upper","value":0.3}]`）；`TCOV-1` `element_ids=["B1"]`、`target_value=0.2`；TC-1 覆盖它，`input="输入金额 0.1 到 0.3"`、`preconditions="账户可用"`、`data_refs=["DATA-1"]`、`env_refs=["ENV-1"]`；断言 brief-6 含 `### 逐对 (TC, TCOV) 合并对照`、`TC-1|TCOV-1`、TC 原文、`DATA-1` / `ENV-1` 字段、`Decimal 边界候选点提示集`、`目标值` 或 `target_value`，且不含浮点伪影 `0.30000000000000004` 与 `0.10000000000000001`。
    - 另建场景模型 `TM-2`、场景 `SC-1`、`TCOV-2` 指向场景、TC-2 覆盖它；断言对应块含 `场景步骤` 与 `action` 原文；组合块含 `constraints` 命中情况。
  - `test_group4_6_empty_lists_stay_safe`：缺 `sources`、无 DEC、无边界/场景时附件对应处写 `（无）` 或未提供说明，不抛异常。

- [ ] **Step 2: 运行测试确认失败**

  Run: `python tests/test-case-design/test_prepare.py`
  Expected: FAIL（组 4～6 仍为 `（无）`）

- [ ] **Step 3: 实现组 4～6 附件与辅助**

  按设计「附件生成（每组）」组 4/5/6 的小节与算法实现；注意组 4 源码索引绝不执行源码（不用 `exec`/`eval`/`subprocess`/`importlib` 导入被测文件）；组 5 订正链末端取 `_decision_chains` 中 `status == "有效末端"` 的条目（被撤销链不取）；组 5 的 N-switch 文字匹配用 `vocab.N_SWITCH_TEXT_RE.search`；组 6 边界点只用 `Decimal(str(x))` 与 `format(d, "f")`。组 4 的 `expected` 提取顺序先字面量、再退出码、再错误码；同类去重保序。

- [ ] **Step 4: 运行测试确认通过**

  Run: `python tests/test-case-design/test_prepare.py`
  Expected: PASS

- [ ] **Step 5: 提交**

  ```bash
  git add plugin/skills/test-case-design/scripts/tcd/prepare.py tests/test-case-design/test_prepare.py
  git commit --no-verify -m "feat(test-case-design): 生成组 4 至 6 专属附件"
  ```

---

### Task 5: 组 7～8 专属附件（规程上下文、复位相邻对、refs 差集、订正链与互提索引）

**Files:**
- Modify: `C:/Study/shared-skills/.claude/worktrees/stage-5/plugin/skills/test-case-design/scripts/tcd/prepare.py`
- Test: `C:/Study/shared-skills/.claude/worktrees/stage-5/tests/test-case-design/test_prepare.py`

**Interfaces:**
- Consumes: Task 2 的 `_Material`/`_Context`/`_attach_group`、Task 4 的 `_decision_chains`；`loader.ref_numbers`；设计组 7/8 附件各小节。
- Produces:
  - `_attach_group` 的 `7`、`8` 分支返回设计组 7/8 的小节行列表；`_attach_group` 对 1～8 组全部实现，不再返回占位 `（无）`（仅各组内部无内容时按设计写 `（无）`）。

- [ ] **Step 1: 写失败测试**

  在 `test_prepare.py` 追加 `Group78Tests`，夹具用自定义 JSON：
  - 两条 TP：`TP-1`（`ordered_tc_refs=["TC-1","TC-2"]`、`data_refs=["DATA-1"]`、`env_refs=["ENV-1"]`、`relation="接下来执行 TP-2"`、`startup="准备 DATA-1"`、`stop_and_teardown="清理"`、`pre_tp_refs=[]`）；`TP-2`（`ordered_tc_refs=["TC-3"]`、`data_refs=["DATA-1"]`、`pre_tp_refs=["TP-1"]`、`startup="复用 TP-1 环境"`、`relation="无"`）；`TP-3`（`ordered_tc_refs=["TC-4"]`、`pre_tp_refs=[]`、`relation="后续 TP-3"`，与 TP-1 无共享 refs）。
  - 四 TC：`TC-1` `preconditions="在 TC-3 之后；不能提 TC-2"`（`pre_tc_refs=[]`，用于 `g7-pre-ref-candidates` 非过滤否定与区间/先后）、`input="先做 DATA-1 再写 DATA-2"`、`data_refs=["DATA-1"]`、`expected="退出码 0"`、`assertion_layer="落在输出上"`；`TC-2` `preconditions="按顺序"`、`data_refs=[]`、`input="修改 DATA-1 的数据"`、`expected="状态已更新"`；`TC-3` `pre_tc_refs=["TC-1"]`、`data_refs=["DATA-1"]`；`TC-4` 在 TP-3，`input="查询 orders_table 记录"`、`data_refs=[]`、`env_refs=[]`（文本不写 DATA/ENV 编号，用于 token 候选）。
  - `common_preconditions="公共前置提及 DATA-2；必须执行 TC-2 之后再做 TC-1"`。
  - `DATA-1` `description="订单数据库 表 orders_table 记录"`、`reset_requirement="不需要"`、`body="orders_table 行数据"`；`DATA-2` `description="日志文件 log_file 内容"`、`reset_requirement="每个用例前清空"`。
  - `ENV-1` `item_name="订单服务"`、`description="可启动服务"`；`ENV-2` `item_name="日志目录"`、`description="日志落盘"`。
  - DEC：`DEC-1` `decision="订正 DEC-4：改为方案 A"`（订正目标 DEC-4），`DEC-2` `decision="撤销 DEC-4：不再采用"`（撤销目标 DEC-4），`DEC-3` `decision="参考 DEC-1 与 DEC-10"`，`DEC-4` `decision="原始约定"`，`DEC-10` `decision="其他约定"`；`DEC-5` `rationale="引用 DEC-1"`（后序提及 DEC-1）。
  - 测试方法：
    - `test_group7_tp_tc_context_and_direct_successors`：brief-7 含 `### g7-tp-tc-context`、`TP-1` 的 `direct_successors` 含 `TP-2`、`ordered_tc_refs` 位次 `1`/`2`、`TC-1` 的 `host_tps` 含 `TP-1` 位次与 `executor`。
    - `test_group7_pair_matrix_conditions`：`### g7-tp-pair-matrix` 含 `TP-1` 与 `TP-2`（一方 `pre_tp_refs` 含另一方）、`TP-1` 与 `TP-3`（`relation` 文本提及 TP-3 或共享引用之一；按夹具至少一条明确：`TP-1.relation` 不提及 TP-3 时，另设 `TP-1.relation="接下来执行 TP-2 与 TP-3"` 并断言 `TP-1`/`TP-3` 入矩阵），不含 `TP-2` 与 `TP-3` 的无条件配对。
    - `test_group7_pre_ref_candidates_and_adjacent`：`### g7-pre-ref-candidates` 含 `TC-3`（TC-1 前置提到但不在 `pre_tc_refs`）、含 `TC-2`（公共前置/相邻对）、原分句「不能提 TC-2」保留不因否定被删；含同 TP 相邻对 `TC-1` 与 `TC-2` 的 `preconditions`；状态转移 TCOV 关联转换时含「模型转换参考，非 TC 实际结束状态断言」。
    - `test_group7_data_reset_pairs_and_text_hint`：`### g7-data-reset-pairs` 中 DATA-1 来源含 `direct`、`via_tp`；当前 TC-2 `input` 含「修改」且 `reset_requirement == "不需要"` 时对应行有 `text_hint=true`；DATA-2 的 `reset_requirement` 非「不需要」时不带 `text_hint=true`；TP-1 末位 TC-2 行含 `TP 末位` 与 `TP-2` 首条 TC-3 的模型待判顺序候选（若 relation 提及 TP-2）；每行附紧邻下一条 TC 的 `id`/`preconditions`/`input`（不筛是否引用 DATA）。
    - `test_group7_ref_diff_token_and_env`：`### g7-data-env-ref-diff` 含 `M - R` 或 `DATA-2`（TC-1 文本提到 DATA-2 但 `data_refs` 不含）、`common_preconditions` 来源栏含 `DATA-2`/`TC-2`；对未提编号的 TC/TP 用 `orders_table`/`log_file` 之类 ≥4 token 命中候选（按夹具设计至少 `orders_table` 或 `log_file` 在 DATA description 中），命中列出 `DATA-1` 或 `DATA-2`；含「仅提示，本身不产生不符合」；`### ENV 清单与第 0 步 DEC` 列 `ENV-1`、`ENV-2` 按顺序，并含 step 第 0 步 DEC（可另加 `DEC-6` step 第 0 步）。
    - `test_group8_chains_reverse_index_and_baseline`：brief-8 含 `### 订正链末端对照表`：DEC-4 目标被 DEC-1（订正）与 DEC-2（撤销）同时指向，取源数字最大的 DEC-2 为最新源，链到末端后 `status` 为已撤销；DEC-1 自身末端为有效，DEC-2 自身末端为已撤销（其 `decision` 以 `撤销 DEC-` 开头）；含 `### DEC 文本互提反向索引`：`DEC-1 ← DEC-3` 与 `DEC-1 ← DEC-5`；另加 `DEC-11` `decision="只参考 DEC-10"`，断言 DEC-1 项下不出现 DEC-11（`DEC-1` 不被 `DEC-10` 的子串命中）；未给 `--baseline-diff` 时含「未提供基线 diff」；给出 `--baseline-diff` 文件 `{"base_rev":"abc123","empty_tree":false}` 时含绝对路径、`base_rev=abc123`、`empty_tree=false`、`仅为基线以来累计差异，非逐条 DEC 改法记录`；用户摘要未给时 `### 用户输入摘要` 写「未提供」。

- [ ] **Step 2: 运行测试确认失败**

  Run: `python tests/test-case-design/test_prepare.py`
  Expected: FAIL（组 7、8 仍为 `（无）`）

- [ ] **Step 3: 实现组 7～8 附件**

  按设计「附件生成（每组）」的组 7（六个小节）与组 8（五个小节）实现；`loader.ref_numbers(text, "TC-")`/`"TP-"`/`"DATA-"`/`"ENV-"`/`"DEC-"` 展开区间；TP 对矩阵条件逐条实现，配对顺序 `i<j` 按 TP 声明顺序；`g7-data-reset-pairs` 的 DATA 来源 direct/via_tp/text_only 关系、当前/下一条/末位与 `text_hint` 照设计；ENV 清单用声明顺序，不按下标认头两条；组 8 订正链调用 Task 4 的 `_decision_chains`，互提只取编号大于当前 DEC 的后序条目，`baseline_diff` 顶层字段只读 `base_rev` 与 `empty_tree`。

- [ ] **Step 4: 运行测试确认通过**

  Run: `python tests/test-case-design/test_prepare.py`
  Expected: PASS

- [ ] **Step 5: 提交**

  ```bash
  git add plugin/skills/test-case-design/scripts/tcd/prepare.py tests/test-case-design/test_prepare.py
  git commit --no-verify -m "feat(test-case-design): 生成组 7 与组 8 专属附件"
  ```

---

### Task 6: `tcd.review` 对账、报告解析与表 A 聚合

**Files:**
- Create: `C:/Study/shared-skills/.claude/worktrees/stage-5/plugin/skills/test-case-design/scripts/tcd/review.py`
- Test: `C:/Study/shared-skills/.claude/worktrees/stage-5/tests/test-case-design/test_review.py`

**Interfaces:**
- Consumes: `vocab` 的文件名模板、标题、块标签、`BUILTIN_PREFIXES`、`TABLE_A_NOTE`、`UNSTRUCTURED_LABEL`、`EMPTY_LIST_MARK`、`GROUP_COUNT`；`report.emit`/`safe_text`/`EXIT_OK`/`EXIT_ISSUES`/`EXIT_USAGE`；设计「`review` 的解析与对账」「`cmd_reconcile` 顺序」「`cmd_aggregate_reports` 顺序」「报告固定块扫描算法」「输出：`table-a.md`」「输出：`reconcile` 终端输出」。
- Produces:
  - `@dataclass(frozen=True) class ParsedBlock`：字段 `report_group: int`、`report_path: Path`、`line_no: int`、`criterion: str`、`item: str`、`coverage: str`、`field: str`、`problem: str`、`fix: str`、`related: str`。
  - `@dataclass(frozen=True) class UnstructuredChunk`：`report_group: int`、`report_path: Path`、`line_no: int`、`text: str`。
  - `cmd_reconcile(out_dir: Path, brief: Optional[Path] = None, report_path: Optional[Path] = None) -> int`：默认 8 组；`brief` 与 `report_path` 同时给时单对；只给一个时打印用法说明退 2；返回 0/1/2，逐对输出照设计。
  - `cmd_aggregate_reports(out_dir: Path) -> int`：先内部全量对账预检；未过打印 `8 组尚未全部通过对账，未生成表 A：<未完成组>` 退 2；通过后写 `out_dir / vocab.TABLE_A_MD`，打印 `表 A 已生成：<绝对路径>（多组共指条目 N 个，未结构化解析 M 条）` 退 0；读/写失败退 2。
  - 私有接口：`class _InputError(Exception)`（本模块私有输入错，不导入 `loader`）、`_single_key_re() -> re.Pattern`（由 `vocab.BUILTIN_PREFIXES` 派生，禁止在 `review.py` 写死 `TC-` 等字面前缀）、`_pair_key_re() -> re.Pattern`（`TC-<n>|TCOV-<m>` 由前缀常量拼出）、`_read_expected_keys(text: str) -> list[str]`（缺/重复段抛 `_InputError`）、`_read_checked_keys(text: str) -> Optional[list[str]]`（缺段返回 `None`，重复段抛 `_InputError`）、`_reconcile_pairs(pairs: list[tuple[int, Path, Path]]) -> tuple[list[str], bool, bool]`（返回逐对消息行、是否存在输入错、是否全过；不打印）、`_scan_report(text: str, group: int, path: Path) -> tuple[list[ParsedBlock], list[UnstructuredChunk]]`、`_render_table_a(blocks: list[ParsedBlock], unstructured: list[UnstructuredChunk]) -> str`、`_write_atomic(path: Path, text: str) -> None`（与 `prepare` 同语义，不导入 `prepare`）。

- [ ] **Step 1: 写失败测试**

  新建 `test_review.py`，顶部 `sys.path` 同现有测试，导入 `review`、`vocab`、`report`、`loader`。辅助：

  ```python
  def write_file(path: Path, text: str) -> Path:
      path.parent.mkdir(parents=True, exist_ok=True)
      path.write_text(text, encoding="utf-8", newline="\n")
      return path

  def make_checked(keys):
      body = "\n".join(keys) if keys else vocab.EMPTY_LIST_MARK
      return f"判据核对通过\n\n{vocab.CHECKED_HEADING}\n{body}\n"

  def make_brief(keys):
      body = "\n".join(keys) if keys else vocab.EMPTY_LIST_MARK
      return f"# brief\n\n{vocab.BRIEF_KEYS_HEADING}\n{body}\n\n## 材料\n"

  def make_out(tmp: Path) -> Path:
      out = tmp / "out"; out.mkdir()
      for n in range(1, 9):
          write_file(out / vocab.BRIEF_MD_TEMPLATE.format(n), make_brief([f"TC-{n}"]))
          write_file(out / vocab.REPORT_MD_TEMPLATE.format(n), make_checked([f"TC-{n}"]))
      return out
  ```

  `ReconcileTests`：
  - `test_reconcile_full_pass_exit_0`：`cmd_reconcile(out)` 退 0；stdout 含 8 行 `组 1：通过（应审 1 键）` … `组 8：通过` 与 `对账通过。`。
  - `test_reconcile_exit_codes`：缺 `report-3.md` -> 1 且输出 `组 3：未完成（缺报告：<绝对路径>）`；把 `report-3.md` 改成无 `## 已核对条目` 的 `判据核对通过` -> 1 且含「报告缺」；删掉 `report-3.md` 的 `TC-3` 加 `TC-30` -> 1 且输出缺审 `TC-3`、多报 `TC-30`；把已核对行写成 `- TC-3` -> 1（多报 `- TC-3`、缺审 `TC-3`）；`report-3.md` 改写非 UTF-8 字节 -> 2；`report-3.md` 有重复 `## 已核对条目` -> 2。
  - `test_reconcile_empty_and_pair_keys`：把某一组 brief 应审清单改成 `（无）`、报告段空（只有标题无内容） -> 0；同一组报告写 `TC-1` -> 1（多报）且组状态含 `应审 0`；改组 6 brief 清单为 `TC-1|TCOV-1`，报告写 `TC-1|TCOV-1` -> 0；报告只写 `TC-1` 与 `TCOV-1` 两行 -> 1（缺审对键、多报两键）；`TC-1` 与 `TC-10` 分别测试不互相满足。
  - `test_reconcile_input_errors_exit_2`：brief 缺文件、brief 无 `## reconcile 应审键清单`、brief 清单非法键 `BAD-1`、`--out` 不存在、只传 `brief` 不传 `report`（调用 `cmd_reconcile(out, brief=...)`）均退 2，stdout 含 `对账` 或 `用法`。
  - `test_reconcile_single_pair`：`cmd_reconcile(tmp, brief=临时 brief(应审 ["TC-9"]), report_path=临时报告(已核对 ["TC-9"]))` 退 0，stdout 含 `对账：通过`；报告缺 -> 1 含 `对账：未完成`；brief/报告中 `TC-9` 不与其他组文件发生关系（同目录存在 8 组旧文件也不读）。

  `ScanAndAggregateTests`：
  - `test_read_expected_and_checked_keys`：直接测私有解析：`（无）` 空、重复键去重、列表符号保留为键、标题后到下一 `## ` 停止（brief）、报告段读到文件末尾、重复标题抛 `review._InputError`、缺应审段抛 `review._InputError`、缺已核对段返回 `None`。
  - `test_scan_report_malformed_blocks`：输入文本含：
    - 标准块 7 行 `- 判据：B1` 等得到 `ParsedBlock`；半角冒号 `- 判据: B1` 也解析；
    - 缺 `- 改法要点` 的 6 行块 -> `UnstructuredChunk`，原文保留；
    - `判据` 为空或 `条目` 为 `BAD` -> 未结构化，文本保留；
    - `- 判据：B2` 后跟散文行 -> 未结构化且包含两行；
    - `# 标题`、`判据核对通过`、空行不产生块；
    - `## 已核对条目` 之后的伪块不解析；`判据核对通过` 不算未结构化。
  - `test_aggregate_precheck_fails_exit_2_no_write`：造 8 组中 `report-4.md` 缺一个键；先写旧 `table-a.md` 内容 `旧表`；`cmd_aggregate_reports` 退 2，stdout 含 `8 组尚未全部通过对账`，`table-a.md` 仍为 `旧表`。
  - `test_table_a_aggregates_only_multi_group_items`：8 组全过；`report-1.md` 在 `判据核对通过` 前写 TC-1 块（判据 `1.1`、字段 `input`、问题 `问题一`、改法 `改法一`、关联 `TC-2`）与 TC-2 块（仅组 1 报）；`report-4.md` 写 TC-1 块（判据 `4.1`、字段 `expected`、问题 `问题二`、改法 `改法二`、关联空）与 TC-1 块（判据 `4.2`、字段 `input`、问题 `问题三`、改法 `改法三`、关联 `DEC-1`）；`report-5.md` 写一个缺 `- 关联条目：` 的块（问题 `残缺问题`）；`report-2.md` 写一行散文 `这行不是块`。`cmd_aggregate_reports` 退 0；读 `table-a.md` 断言：
    - 含 `# 多组共指不符合聚合表（表 A）` 与附注 `某组未报某条目 ≠ 该组主张其合格`；
    - `### TC-1` 出现，`### TC-2` 不出现；
    - `涉及组与判据编号：组 1（1.1）；组 4（4.1、4.2）`；
    - `问题一`、`问题二`、`问题三`、`关联条目 TC-2`、`关联条目 DEC-1` 原文都在，且 `### TC-1` 内按字段字符串升序排列：`字段 expected` 一行在前（`e` 在 `i` 之前），`字段 input` 两行相邻在后（空字段排最后规则另测）；
    - `## 未结构化解析` 段含 `report-5.md` 绝对路径、`残缺问题`、`report-2.md` 绝对路径、`这行不是块`；不含 `判据核对通过`；不含 `## 已核对条目` 段中的键；
    - stdout 含 `多组共指条目 1 个` 与 `未结构化解析`。
  - `test_table_a_no_multi_and_no_unstructured`：8 组全过且报告只有 `判据核对通过` 与唯一组块；表 A 含 `（无被 2 个及以上判据组同时判不符合的主条目）`，未结构化段写 `（无）`；退 0。
  - `test_table_a_safe_text_and_empty_field_order`：输入含非 BMP 字符的问题与空 `字段`；断言输出无原字符、含 `<U+...>`，空字段行排在非空字段之后。

- [ ] **Step 2: 运行测试确认失败**

  Run: `python tests/test-case-design/test_review.py`
  Expected: FAIL（`ModuleNotFoundError: tcd.review`）

- [ ] **Step 3: 实现 `review.py`**

  按设计实现解析、对账、扫描与渲染。注意：`_read_expected_keys` 只接受完整键（单键由 `BUILTIN_PREFIXES` 派生正则，对键 `TC-n|TCOV-m`），非法文本抛 `_InputError` 由公开命令捕获打印退 2；`_read_checked_keys` 不校验键格式；`cmd_reconcile` 对每个 brief 先读，报告缺失按未完成退 1，报告读不了/非 UTF-8 退 2；`_reconcile_pairs` 返回状态供 `aggregate` 复用；`_scan_report` 以 `## 已核对条目` 截断，按 `REPORT_BLOCK_LABELS` 逐行匹配，块不完整时把起始行起的原始行做成一个 `UnstructuredChunk` 并跳过到下一个可扫描位置，连续散文段合并；渲染表 A 时所有原文只经 `safe_text`，不做 Markdown 转义；`table-a.md` 路径、报告绝对路径均用 `Path.resolve()`。写文件用同目录临时文件 + `os.replace`。

- [ ] **Step 4: 运行测试确认通过**

  Run: `python tests/test-case-design/test_review.py`
  Expected: PASS

- [ ] **Step 5: 提交**

  ```bash
  git add plugin/skills/test-case-design/scripts/tcd/review.py tests/test-case-design/test_review.py
  git commit --no-verify -m "feat(test-case-design): 实现对账与多组共指聚合表"
  ```

---

### Task 7: `check_docs.py` 三个子命令参数解析、分派与临时机械报告

**Files:**
- Modify: `C:/Study/shared-skills/.claude/worktrees/stage-5/plugin/skills/test-case-design/scripts/check_docs.py`
- Test: `C:/Study/shared-skills/.claude/worktrees/stage-5/tests/test-case-design/test_check_docs.py`

**Interfaces:**
- Consumes: Task 2 的 `prepare.PrepReviewRequest`/`cmd_prep_review`、Task 6 的 `review.cmd_reconcile`/`cmd_aggregate_reports`、既有 `checks.cmd_check(root, legacy_keywords, base, json_report)`、`report` 退出码、`tempfile`、`json`。
- Produces: `_run_prep_review(rest: list[str]) -> int`、`_run_reconcile(rest: list[str]) -> int`、`_run_aggregate_reports(rest: list[str]) -> int`；`main` 在 `issue`/`overview`/`names` 之后分派 `prep-review`、`reconcile`、`aggregate-reports`，其余仍走默认检查；不改 `checks`、`numbering` 的行为。

- [ ] **Step 1: 写失败测试**

  在 `test_check_docs.py` 追加（顶部补 `from unittest import mock` 已有；补 `from test_check_docs import ...` 不需要，测试在本文件内复用 `minimal_docs`/`write_docs`）：
  - `test_new_subcommand_usage_errors`：下列 argv 均退 2，stdout 含 `用法` 或具体原因：`["prep-review"]`、`["prep-review", str(tmp)]`（缺 `--out`）、`["prep-review", str(tmp), "--out"]`、`["prep-review", str(tmp), "--out", str(tmp/"o")]`（缺 `--basis`）、`["prep-review", "a", "b", "--out", "o", "--basis", "x"]`（两个位置参数）、`["prep-review", str(tmp), "--out", "o", "--basis", "x", "--out", "o2"]`、`["reconcile"]`、`["reconcile", "--out"]`、`["reconcile", "--out", str(tmp), "--brief", "b"]`（缺 `--report`）、`["reconcile", "--out", str(tmp), "--report", "r"]`（缺 `--brief`）、`["reconcile", "--out", str(tmp), "extra"]`、`["aggregate-reports"]`、`["aggregate-reports", "--out", str(tmp), "extra"]`、`["aggregate-reports", "--out", str(tmp), "--out", str(tmp)]`。`["prep-review", "x"]` 仍退 2。
  - `test_prep_review_entry_runs_default_check_when_no_mech_report`：用 `minimal_docs()` 写一个合法产出目录 `root`；`out` 下先写 `rules.txt`；捕获 `checks.cmd_check`（`mock.patch.object(check_docs.checks, "cmd_check", wraps=check_docs.checks.cmd_check)`）或直接运行；调 `run_main("prep-review", str(root), "--out", str(out), "--basis", str(basis_file))` 退 0，生成 `shared.md`、`warn.txt`、`brief-1.md`…；断言 `out` 中没有 `mech-report.json`/`mech-report.txt`，且 `out` 中无临时 `tcd-mech-*.json`；用 mock 捕获 `cmd_check` 的 `json_report` 路径，运行后断言该路径不存在（已在 `finally` 删除）。
  - `test_prep_review_entry_mech_failure_exit_2_and_cleanup`：用 `mock.patch.object(check_docs.checks, "cmd_check")`，让 fake 向 `json_report` 写 `{"issues":[]}` 并返回 1；调用退 2，stdout 含 `机械检查未退 0，未生成审核材料。`；捕获的临时路径不存在；`out/shared.md` 不存在。另 fake 返回 2：退 2，临时路径不存在，不生成材料。
  - `test_prep_review_entry_with_mech_report_skips_check`：写一个合法 `mech.json` `{"issues":[{"file":"Test Data Requirements.json","entry_id":"DATA-1","field":"data_refs","rule":"W1","level":"warn","message":"data_refs 字段未引用（文本是否提及见对照材料）"}]}`；`mock.patch.object(check_docs.checks, "cmd_check")` 并断言未调用；调 `run_main("prep-review", root, "--out", out, "--basis", basis, "--mech-report", mech)` 退 0；`warn.txt` 含该 `[warn] W1`；再传一份带 `level:"err"` 的报告退 2 且不生成材料。
  - `test_reconcile_and_aggregate_dispatch`：用 8 个 brief/report 对（可借 `test_review` 辅助或本地写 `brief-N.md`/`report-N.md`）写 `out`；`run_main("reconcile", "--out", str(out))` 退 0 且输出含 `对账通过。`；`run_main("aggregate-reports", "--out", str(out))` 退 0 且生成 `table-a.md`；再造缺一份报告时 `aggregate-reports` 退 2 且不写表 A，`reconcile` 退 1。
  - `test_entry_rejects_unknown_option_and_missing_values`：`["reconcile", "--out", str(tmp), "--bogus"]`、`["aggregate-reports", "--out"]`、`["prep-review", str(tmp), "--out", str(tmp), "--basis"]` 均 2 且提示具体原因。
  - 更新现有 `EntryUsageTests.test_no_args_and_unknown_commands_exit_2` 的 `for word in (...)` 加 `prep-review`、`reconcile`、`aggregate-reports`；确保新增用例不改变原 issue/overview/names 测试。

- [ ] **Step 2: 运行测试确认失败**

  Run: `python tests/test-case-design/test_check_docs.py`
  Expected: FAIL（新子命令被当作默认检查或参数错误路径不符）

- [ ] **Step 3: 实现入口解析与分派**

  - 在 `check_docs.py` 顶部 `import json`、`import tempfile`、`from tcd import prepare, review`。
  - `_run_prep_review`：循环解析 `--out`、`--basis`（可重复，至少一个）、`--src`（可重复）、`--user-summary`、`--mech-report`、`--baseline-diff`；每个选项后必须有值（下一个 token 存在；路径值即使以 `-` 开头也按值接收；空串非法）；单值选项重复报错；未知 `-` 开头选项报错；恰好一个位置参数作为 `root`。若未给 `--mech-report`：`tempfile.NamedTemporaryFile(prefix="tcd-mech-", suffix=".json", delete=False)` 取得路径并关闭，调用 `checks.cmd_check(root, None, None, path)`；返回 2 时删除临时文件并返回 2，返回 1 时删除临时文件、`report.emit("机械检查未退 0，未生成审核材料。")` 并返回 2，返回 0 时把临时路径作为 `mech_report` 传入；`try/finally` 删除临时文件。构造 `prepare.PrepReviewRequest(root, out, tuple(basis), tuple(src), user_summary, mech_path, baseline_diff)` 调 `prepare.cmd_prep_review`。
  - `_run_reconcile`：解析 `--out`（必需一次）、`--brief`、`--report`（各至多一次，必须成对出现）；不接受位置参数；调 `review.cmd_reconcile(out, brief, report)`。
  - `_run_aggregate_reports`：只接受 `--out`（必需一次）；不接受其它选项或位置参数；调 `review.cmd_aggregate_reports(out)`。
  - `main` 增加三个分派分支；所有用法错误走 `_usage_error` 返回 2。

- [ ] **Step 4: 运行测试确认通过**

  Run: `python tests/test-case-design/test_check_docs.py`、`python tests/test-case-design/test_prepare.py`、`python tests/test-case-design/test_review.py`、`python tests/test-case-design/test_checks_legacy.py`
  Expected: 全部 PASS。再跑 `tests/test-case-design/` 下除 `test_example.py` 的全部测试，退出码均为 0（记录命令与结果）。

- [ ] **Step 5: 提交**

  ```bash
  git add plugin/skills/test-case-design/scripts/check_docs.py tests/test-case-design/test_check_docs.py
  git commit --no-verify -m "feat(test-case-design): 接入三个审核子命令入口与分派"
  ```

---

## Self-Review

- **Spec coverage**：设计范围、公开接口、输入输出、错误表达、并发、接口宽度、数据结构、处理逻辑、错误处理、模块内部抽象、测试要点均已落到 Task 1～7：T1 常量/用法；T2 请求/校验/判据/共享/骨架；T3 簇与组 1～3；T4 组 4～6；T5 组 7～8；T6 对账/聚合/表 A；T7 入口与临时机械报告。
- **Step scan**：每步为测试、验证失败、实现、验证通过、提交；实现步只给签名、常量与行为依据，不贴产品函数体；测试步给关键断言与夹具要求。
- **Type consistency**：`PrepReviewRequest`、`review_dir`、`cmd_prep_review`、`cmd_reconcile(out_dir, brief=None, report_path=None)`、`cmd_aggregate_reports(out_dir)` 及 `vocab` 常量名在全部任务一致；`prepare.py` 私有函数名与 Task 2～5 接口一致；`review.py` 私有解析函数在 Task 6 一致。
- **Review Focus**：五条均有对应用例：校验失败不写材料（T2）、非 BMP/非 UTF-8（T2/T6）、报告块边界（T6）、订正链/互提（T4/T5）、空集合/多报/单对（T6）、源码索引不执行（T4）。
- **Proportion**：计划只给接口、常量、测试断言与行为来源，不转录实现；复杂附件细节以设计对应小节为准。
