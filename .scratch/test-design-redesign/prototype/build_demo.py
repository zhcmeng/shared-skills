# -*- coding: utf-8 -*-
"""搭建沙盒与方案产物，按场景实跑 proto.py，生成场景记录 records.json（页面由 render_steps.py 生成）。"""
from __future__ import annotations

import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

BASE = Path(__file__).resolve().parent
sys.path.insert(0, str(BASE))
import proto  # noqa: E402

SB = BASE / "sandbox"
PROJ = SB / "proj"
SPEC = SB / "design-out"  # 独立 git 仓库：第 6 步版本链（BASE、送审版本提交、审查包区间）用

RECORDS: list[dict] = []


def git(*args: str) -> str:
    p = subprocess.run(
        ["git", "-C", str(PROJ), *args],
        capture_output=True, text=True, encoding="utf-8", check=True,
    )
    return p.stdout.strip()


def git_spec(*args: str) -> str:
    p = subprocess.run(
        ["git", "-C", str(SPEC), *args],
        capture_output=True, text=True, encoding="utf-8", check=True,
    )
    return p.stdout.strip()


def git_at(path: Path, *args: str) -> str:
    p = subprocess.run(
        ["git", "-C", str(path), *args],
        capture_output=True, text=True, encoding="utf-8", check=True,
    )
    return p.stdout.strip()


def run_cli(args: list[str]) -> tuple[int, str, str]:
    cmd = [sys.executable, str(BASE / "proto.py"), *args]
    p = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", env={**os.environ, "PYTHONIOENCODING": "utf-8"})
    shown = "python proto.py " + " ".join(a.replace(str(BASE), "<原型目录>") for a in args)
    return p.returncode, p.stdout.strip(), shown


def record(sid: str, group: str, title: str, inp: str, cmd: str, rc: int, out: str, note: str = "",
           artifacts: list[dict] | None = None, simulated: bool = False):
    RECORDS.append({
        "id": sid, "group": group, "title": title, "input": inp, "cmd": cmd, "rc": rc, "out": out,
        "note": note, "artifacts": artifacts or [], "simulated": simulated,
    })


def art(path: Path, label: str | None = None, full: bool = True) -> dict:
    txt = path.read_text(encoding="utf-8")
    rel = str(path).replace(str(SB), "<沙盒>").replace("\\", "/")
    return {"label": label or rel, "content": txt if full else "\n".join(txt.splitlines()[:40]) + "\n...（截断）",
            "path": rel, "chars": len(txt), "lines": len(txt.splitlines())}


RULES_TEXT = """## 总则
- 只审派单包内的变更条目与直接引用旧条目；不自行扩大到清单外旧条目；机械项由主流程脚本负责，不查不报。
- 依据核对（第 5 条）需要查源码时只读派单给的测试项源码目录、只查包内条目对应的行为，不执行被测程序。

### 1. 执行过程层用例的附带动作
- 要回答：`criteria_layer` 为「要读执行过程」的测试用例，`expected` 里有没有「做不到就算这条用例没过」以外的东西？
- 合格：每条判据都通过这一问；可有可无的附带动作写进预期结果即不符合，改法是删掉该附带判据。

### 2. 判据判行为结果，不把回复措辞当判据
- 要回答：`expected` 判的是测试依据要求的那件事有没有做到，还是只要求回复里说出某个词？
- 合格：判产物状态、返回值或可观察行为；测试依据本身要求「向用户说明/报告」时才判回复内容而不抠固定措辞。

### 3. 用户原话输入的指代唯一性
- 要回答：输入为原话且带「这段/上面那段」指代时，单读这句话能否唯一定下所指？
- 合格：能唯一定下所指为合格；字面参数或引号内原文抄写的输入不按本条判。

### 4. 无关动作与夹具/数据边界
- 要回答：这条用例的前置、输入与预期里，哪些不是判这条预期结果所必需的？
- 合格：从预期推不出来的编译、运行实现代码、写实现等无关动作须删去，或在 `item_refs` 指向的 DEC 里写明保留理由；预期本身要判按源码改的行为时源码可留在夹具。

### 5. 依据核对
- 要回答：范围内测试用例的预期结果与测试依据文档及源码在该分支的行为是否一致？
- 合格：预期有依据支撑、触发条件能走到对应分支；与依据或源码相反、把未规定的值写成硬判据的报不符合。

### 6. 两类语义一致性
- 要回答：每条范围内 TC 的预期结果能否判它声称覆盖的 TCOV？范围内 DEC 理由与改法是否自洽、与引用旧条目是否直接矛盾？
- 合格：对照第 5 节对应表与 TC 的 expected 判断；明显判不到 TCOV 要害的报不符合（只查范围内条目，不全面重核未变更旧 TC）。"""


def force_rmtree(p: Path) -> None:
    import os as _os
    import stat as _stat

    def _handler(func, path, exc_value):
        try:
            _os.chmod(path, _stat.S_IWRITE | _stat.S_IREAD)
            func(path)
        except Exception:
            pass

    if p.exists():
        shutil.rmtree(p, onexc=_handler)


# ---------------------------------------------------------------------------
# 1. 搭沙盒项目与 git 历史（仅用于给「源码全集 = git 只读区间 diff」候选口径提供对照数据）
# ---------------------------------------------------------------------------
force_rmtree(SB)
(PROJ / "src").mkdir(parents=True)
(PROJ / "tests").mkdir(parents=True)
(PROJ / ".scratch").mkdir(parents=True)

(PROJ / "README.md").write_text("# demo merge tool\n", encoding="utf-8")
(PROJ / "src" / "merge_core.py").write_text(
    'class MergeError(Exception):\n    pass\n\n\ndef merge_records(left, right):\n'
    '    result = dict(left)\n    for key, val in right.items():\n'
    '        if key in result and result[key] != val:\n            raise MergeError(f"conflict key: {key}")\n'
    '        result[key] = val\n    return result\n\n\ndef is_empty_sheet(rows):\n    return len(rows) == 0\n',
    encoding="utf-8",
)
(PROJ / "src" / "validate.py").write_text(
    'def validate_keys(rows, key="id"):\n    for row in rows:\n        if key not in row:\n            return False\n    return True\n',
    encoding="utf-8",
)
(PROJ / "src" / "legacy_helper.py").write_text(
    'def legacy_label(text):\n    return text.strip().replace(" ", "_")\n', encoding="utf-8"
)
(PROJ / "src" / "util_log.py").write_text('def debug_tag(text):\n    return f"[dbg] {text}"\n', encoding="utf-8")
(PROJ / "tests" / "__init__.py").write_text("", encoding="utf-8")
(PROJ / "tests" / "test_merge_core.py").write_text(
    'import unittest\nfrom merge_core import merge_records, is_empty_sheet\n\n\nclass MergeCoreTest(unittest.TestCase):\n'
    '    def test_merge_new_key(self):\n        self.assertEqual(merge_records({"a": 1}, {"b": 2}), {"a": 1, "b": 2})\n\n'
    '    def test_empty_sheet(self):\n        self.assertTrue(is_empty_sheet([]))\n\n'
    '    def test_touch_only(self):\n        merge_records({"a": 1}, {"b": 2})\n',
    encoding="utf-8",
)
(PROJ / "tests" / "test_validate.py").write_text(
    'import unittest\nfrom validate import validate_keys\n\n\nclass ValidateTest(unittest.TestCase):\n'
    '    def test_missing_key(self):\n        self.assertFalse(validate_keys([{"v": "x"}], key="id"))\n',
    encoding="utf-8",
)
(PROJ / "tests" / "test_util.py").write_text(
    'import unittest\nfrom util_log import debug_tag\n\n\nclass UtilTest(unittest.TestCase):\n'
    '    def test_debug_tag(self):\n        self.assertTrue(debug_tag("abc").startswith("[dbg]"))\n',
    encoding="utf-8",
)
(PROJ / "tests" / "test_legacy_helper.py").write_text(
    'import unittest\nfrom legacy_helper import legacy_label\n\n\nclass LegacyTest(unittest.TestCase):\n'
    '    def test_legacy_label(self):\n        self.assertEqual(legacy_label("a b"), "a_b")\n',
    encoding="utf-8",
)

git("init")
git("config", "user.name", "proto")
git("config", "user.email", "proto@example.com")
git("add", ".")
git("commit", "-m", "base: 初始版本")
base_sha = git("rev-parse", "HEAD")

# 实现提交 1：改源码、新增 report.py，并夹带 README 改动
(PROJ / "src" / "merge_core.py").write_text(
    (PROJ / "src" / "merge_core.py").read_text(encoding="utf-8").replace(
        "def is_empty_sheet(rows):\n    return len(rows) == 0\n",
        "def is_empty_sheet(rows):\n    if rows is None:\n        return True\n    return len(rows) == 0\n",
    ), encoding="utf-8",
)
(PROJ / "src" / "report.py").write_text(
    'def format_summary(rows):\n    lines = []\n    for row in rows:\n        lines.append(f"row: {row}")\n'
    '    if not lines:\n        lines.append("(empty)")\n    return "\\n".join(lines)\n',
    encoding="utf-8",
)
(PROJ / "README.md").write_text("# demo merge tool\n\nadd summary report\n", encoding="utf-8")
git("add", ".")
git("commit", "-m", "feat1: 空表支持 None 输入、新增汇总报告（夹带 README）")

# 实现提交 2：改 validate 与 util_log，夹带 .scratch 计划文件
(PROJ / "src" / "validate.py").write_text(
    (PROJ / "src" / "validate.py").read_text(encoding="utf-8")
    + '\n\ndef require_unique(rows, key="id"):\n    seen = set()\n    for row in rows:\n'
      '        val = row.get(key)\n        if val in seen:\n            raise ValueError(f"duplicate key: {val}")\n'
      '        seen.add(val)\n    return True\n',
    encoding="utf-8",
)
(PROJ / "src" / "util_log.py").write_text('def debug_tag(text):\n    return f"[dbg] {text}".strip()\n', encoding="utf-8")
(PROJ / ".scratch" / "plan.md").write_text("# 计划草稿（提交里夹带的非源码内容）\n", encoding="utf-8")
git("add", ".")
git("commit", "-m", "feat2: 唯一键校验与调试标记（夹带 .scratch 计划）")

# 提交 3：新增两个测试文件，夹带 docs/notes.md
(PROJ / "tests" / "test_report.py").write_text(
    'import unittest\nfrom report import format_summary\n\n\nclass ReportTest(unittest.TestCase):\n'
    '    def test_format_summary_rows(self):\n        out = format_summary([{"id": 1}])\n        self.assertIn("row:", out)\n',
    encoding="utf-8",
)
(PROJ / "tests" / "test_merge_conflict.py").write_text(
    'import unittest\nfrom merge_core import merge_records, MergeError\n\n\nclass ConflictTest(unittest.TestCase):\n'
    '    def test_conflict_raises(self):\n        with self.assertRaises(MergeError):\n'
    '            merge_records({"a": 1}, {"a": 2})\n',
    encoding="utf-8",
)
(PROJ / "docs").mkdir(parents=True, exist_ok=True)
(PROJ / "docs" / "notes.md").write_text("提交附带的说明文档\n", encoding="utf-8")
git("add", ".")
git("commit", "-m", "test: 新增汇总报告与冲突测试（夹带 docs 文档）")
head_sha = git("rev-parse", "HEAD")

runner_path = SB / "run_cov.py"
runner_path.write_text(
    "import json, os, sys, unittest\n"
    "proj = os.path.abspath(sys.argv[1])\n"
    "out = sys.argv[2]\n"
    "sys.path.insert(0, os.path.join(proj, 'src'))\n"
    "src_prefix = os.path.normcase(os.path.join(proj, 'src')) + os.sep\n"
    "hits = {}\n"
    "def trace(frame, event, arg):\n"
    "    if event == 'line':\n"
    "        fn = os.path.normcase(frame.f_code.co_filename)\n"
    "        if fn.startswith(src_prefix):\n"
    "            rel = os.path.relpath(frame.f_code.co_filename, proj).replace('\\\\', '/')\n"
    "            hits.setdefault(rel, set()).add(frame.f_lineno)\n"
    "    return trace\n"
    "sys.settrace(trace)\n"
    "suite = unittest.TestLoader().discover(os.path.join(proj, 'tests'), pattern='test_*.py')\n"
    "with open(os.devnull, 'w') as devnull:\n"
    "    res = unittest.TextTestRunner(verbosity=0, stream=devnull).run(suite)\n"
    "sys.settrace(None)\n"
    "with open(out, 'w', encoding='utf-8') as f:\n"
    "    json.dump({'hits': {k: sorted(v) for k, v in hits.items()}, 'tests': res.testsRun,\n"
    "               'failures': len(res.failures), 'errors': len(res.errors)}, f)\n",
    encoding="utf-8",
)

# ---------------------------------------------------------------------------
# 2. 第 0 步：范围基线（主线用 dir-all）；方案目录是独立 git 仓库，先打空提交作为第 6 步前的 HEAD
# ---------------------------------------------------------------------------
SPEC.mkdir(parents=True)
git_spec("init")
git_spec("config", "user.name", "proto")
git_spec("config", "user.email", "proto@example.com")
git_spec("commit", "--allow-empty", "-m", "base: 进入第 6 步前的 HEAD（尚无六份方案）")
base_doc_sha = git_spec("rev-parse", "HEAD")
BASE_ARG = base_doc_sha[:8]
base = proto.scope_init(SPEC, PROJ, mode="dir-all", scope_start=base_sha, basis_extra=["src/merge_core.py"])

git_log_out = git("log", "--oneline", "--stat", "-4")

# ---------------------------------------------------------------------------
# 3. 第 1–5 步：写六份 JSON 源（统一一条主流程，取消旁路入口）
# ---------------------------------------------------------------------------
strategy = {
    "techniques": ["等价类划分"],
    "risk_level": "中",
    "scope_exclusions": [
        {"kind": "source", "path": "src/legacy_helper.py",
         "reason": "本需求未改动的历史命名辅助函数，不属于本轮验收对象，且已有 test_legacy_helper.py 自测"},
        {"kind": "source", "path": "src/util_log.py", "reason": ""},
    ],
    "basis_docs": ["requirements.md"],
}
proto.save_spec_part(SPEC, "model", {
    "schema_version": 1,
    "strategy_summary": strategy,
    "models": [
        {"id": "TM-1", "name": "记录合并等价类", "technique": "等价类划分",
         "description": "merge_records 分为新键合并、同值重复键合并、同键异值冲突拒绝三类"},
        {"id": "TM-2", "name": "输入合法性分类", "technique": "等价类划分",
         "description": "is_empty_sheet 与 validate_keys 对空表、None、缺 key 行的分类"},
    ],
})

proto.save_spec_part(SPEC, "case", {
    "schema_version": 1,
    "coverage_items": [
        {"id": "TCOV-1", "name": "merge_new_key", "description": "merge_records 对右侧新键正常合并返回合并结果",
         "technique": "等价类划分", "level": "高", "infeasible": False, "model_refs": ["TM-1"],
         "source_files": ["src/merge_core.py"]},
        {"id": "TCOV-2", "name": "merge_conflict_reject", "description": "merge_records 对同键不同值抛 MergeError",
         "technique": "等价类划分", "level": "高", "infeasible": False, "model_refs": ["TM-1"],
         "source_files": ["src/merge_core.py"]},
        {"id": "TCOV-3", "name": "empty_or_none_sheet", "description": "is_empty_sheet 对空表与 None 返回 True",
         "technique": "等价类划分", "level": "中", "infeasible": False, "model_refs": ["TM-2"],
         "source_files": ["src/merge_core.py"]},
        {"id": "TCOV-4", "name": "missing_key_false", "description": "validate_keys 对缺少指定 key 的行返回 False",
         "technique": "等价类划分", "level": "高", "infeasible": False, "model_refs": ["TM-2"],
         "source_files": ["src/validate.py"]},
        {"id": "TCOV-6", "name": "huge_input_memory", "description": "超大输入行数触发内存溢出保护分支",
         "technique": "等价类划分", "level": "低", "infeasible": True,
         "infeasible_reason": "需要构造 10^9 行输入才能触发，验收环境 8GB 内存无法构造，判不可行",
         "model_refs": ["TM-2"], "source_files": []},
    ],
    "test_cases": [
        {"id": "TC-1", "name": "merge_basic_new_key", "title": "右侧新键合并", "input": "left={'a':1}, right={'b':2}",
         "expected": ["merge_records 返回值等于 {'a': 1, 'b': 2}"], "criteria_layer": "落在输出上",
         "tcov_refs": ["TCOV-1"], "data_refs": ["DATA-1"], "env_refs": ["ENV-1"]},
        {"id": "TC-2", "name": "merge_conflict", "title": "同键异值拒绝", "input": "left={'a':1}, right={'a':2}",
         "expected": ["抛出 MergeError 且消息含冲突键 a", "终端打印 merge failed 提示"],
         "criteria_layer": "要读执行过程", "tcov_refs": ["TCOV-2"], "data_refs": ["DATA-1"], "env_refs": ["ENV-1"]},
        {"id": "TC-3", "name": "empty_sheet", "title": "空表判定", "input": "rows=[]",
         "expected": ["is_empty_sheet([]) 返回 True"], "criteria_layer": "落在输出上",
         "tcov_refs": ["TCOV-3"], "data_refs": ["DATA-1"], "env_refs": ["ENV-1"]},
        {"id": "TC-4", "name": "missing_key", "title": "缺 key 行校验", "input": "rows=[{'v': 'x'}], key='id'",
         "expected": ["validate_keys 返回值是 False"], "criteria_layer": "落在输出上",
         "tcov_refs": ["TCOV-4"], "data_refs": ["DATA-2"], "env_refs": ["ENV-1"]},
    ],
    "coverage_map": [
        {"tcov": "TCOV-1", "tc_refs": ["TC-1"], "status": "covered"},
        {"tcov": "TCOV-2", "tc_refs": ["TC-2"], "status": "covered"},
        {"tcov": "TCOV-3", "tc_refs": [], "status": "open"},
        {"tcov": "TCOV-4", "tc_refs": ["TC-4"], "status": "covered"},
        {"tcov": "TCOV-6", "tc_refs": [], "status": "infeasible"},
    ],
    "coverage_check": [],
})

proto.save_spec_part(SPEC, "proc", {
    "schema_version": 1,
    "procedures": [
        {"id": "TP-1", "name": "merge_core 批", "tc_refs": ["TC-1", "TC-2", "TC-3"],
         "test_files": ["tests/test_merge_core.py"], "runner": "python -m unittest discover -s tests",
         "batch": 1, "data_refs": ["DATA-1"], "env_refs": ["ENV-1"]},
        {"id": "TP-2", "name": "validate 与回归批", "tc_refs": ["TC-4"],
         "test_files": ["tests/test_validate.py", "tests/test_util.py", "tests/test_legacy_helper.py"],
         "runner": "python -m unittest discover -s tests", "batch": 2, "data_refs": ["DATA-1"], "env_refs": ["ENV-1"]},
    ],
})
proto.save_spec_part(SPEC, "data", {
    "schema_version": 1,
    "data_items": [
        {"id": "DATA-1", "name": "left_rows", "description": "含 id=1 的单行记录表 {'a': 1}"},
        {"id": "DATA-2", "name": "no_id_rows", "description": "缺 id 字段的单行记录 [{'v': 'x'}]"},
    ],
})
proto.save_spec_part(SPEC, "env", {
    "schema_version": 1,
    "env_items": [{"id": "ENV-1", "name": "local_python", "description": "默认本机 Python 3 解释器环境，类型：本地进程"}],
})
proto.save_spec_part(SPEC, "dec", {
    "schema_version": 1,
    "user_decisions": [
        {"id": "DEC-1", "decision": "本轮测评覆盖需求验收条件全部条目，落成后全量测试通过", "source": "用户给的", "item_refs": []},
    ],
    "model_decisions": [
        {"id": "DEC-2", "decision": "本轮选等价类划分一门技术，按 100% 覆盖要求",
         "alternatives": ["判定表测试", "场景测试（用例测试）"], "reason": "被测行为以输入类别分支为主，无复杂组合维度",
         "item_refs": ["TM-1", "TM-2"]},
        {"id": "DEC-3", "decision": "规程按模块分为 2 个批次",
         "alternatives": ["单批全量顺序执行", "按 3 个模块分批"], "reason": "初期只涉及 merge_core 与 validate 两批落点",
         "item_refs": ["TP-1", "TP-2"]},
    ],
})

rules_path = SB / "rules.md"
rules_path.write_text(RULES_TEXT + "\n", encoding="utf-8")

proto.render_all_markdown(SPEC)

# 产物快照：初始六份 JSON
artifact_pre = {k: art(SPEC / proto.SPEC_FILES[k]) for k in proto.SPEC_FILES}
init_dir = SB / "_initial-spec"
init_dir.mkdir(parents=True, exist_ok=True)
for _k, _a in artifact_pre.items():
    (init_dir / proto.SPEC_FILES[_k]).write_text(_a["content"], encoding="utf-8")

# ---------------------------------------------------------------------------
# 第 6 步（一）：进入第 6 步记 BASE；check 单入口第一次跑（初版方案）
# ---------------------------------------------------------------------------
check_cmd = f"proto.py check <方案目录> --base {BASE_ARG}"
rc_s1, out_s1 = proto.check_docs(SPEC, BASE_ARG)
record("S1", "机械检查 check（单入口：结构 + 范围对账 + 覆盖率 + DEC）",
       "进入第 6 步先记 BASE（初始空提交），第一次 check：结构通过，范围对账 4 处，覆盖率 3/4=75% 未达标",
       "初始方案 JSON（TCOV 只到 TCOV-4 与不可行 TCOV-6；test_files 只列 4 个旧测试文件；util_log 排除理由留空）",
       check_cmd, rc_s1, out_s1,
       note="退出码 1 时不能提交送审版本、不能进独立复查。BASE 是进入第 6 步前 design-out 的 HEAD（尚无六份方案，DEC 旧条比对跳过）。")

# 模型回第 3–5 步补范围（改 JSON）
case = proto.read_json(SPEC / proto.SPEC_FILES["case"])
case["coverage_items"].append({
    "id": "TCOV-5", "name": "summary_lines", "description": "format_summary 对非空行输出逐行 row: 前缀文本",
    "technique": "等价类划分", "level": "中", "infeasible": False, "model_refs": ["TM-2"],
    "source_files": ["src/report.py"],
})
case["test_cases"].append({
    "id": "TC-5", "name": "summary_rows", "title": "非空行汇总输出", "input": "rows=[{'id': 1}]",
    "expected": ["format_summary 返回值含 row: 前缀行"], "criteria_layer": "落在输出上",
    "tcov_refs": ["TCOV-5"], "data_refs": ["DATA-1"], "env_refs": ["ENV-1"],
})
case["test_cases"].append({
    "id": "TC-6", "name": "conflict_unittest_landing", "title": "冲突拒绝落 unittest 执行", "input": "在 unittest 进程内执行冲突用例",
    "expected": ["test_conflict_raises 断言 assertRaises(MergeError) 通过"], "criteria_layer": "落在输出上",
    "tcov_refs": ["TCOV-2"], "data_refs": ["DATA-1"], "env_refs": ["ENV-1"],
})
case["coverage_map"].append({"tcov": "TCOV-5", "tc_refs": ["TC-5"], "status": "covered"})
proto.save_spec_part(SPEC, "case", case)

proc = proto.read_json(SPEC / proto.SPEC_FILES["proc"])
proc["procedures"].append({
    "id": "TP-3", "name": "新增报告与冲突测试批", "tc_refs": ["TC-5", "TC-6"],
    "test_files": ["tests/test_report.py", "tests/test_merge_conflict.py"],
    "runner": "python -m unittest discover -s tests", "batch": 3, "data_refs": ["DATA-1"], "env_refs": ["ENV-1"],
})
proto.save_spec_part(SPEC, "proc", proc)

model = proto.read_json(SPEC / proto.SPEC_FILES["model"])
for ex in model["strategy_summary"]["scope_exclusions"]:
    if ex["path"] == "src/util_log.py":
        ex["reason"] = "内部调试前缀工具，不属于对外验收行为；本需求只改了 strip 清理空格，已有 test_util.py 自测覆盖"
proto.save_spec_part(SPEC, "model", model)

dec = proto.read_json(SPEC / proto.SPEC_FILES["dec"])
dec["model_decisions"].append({
    "id": "DEC-4", "decision": "规程由 2 批调整为 3 批，新增报告与冲突测试独立成批",
    "alternatives": ["并入 TP-1", "新增独立 TP-3"], "reason": "新增测试文件需要独立落点清单与明确执行顺序",
    "item_refs": ["TP-3"], "supersedes": "DEC-3",
})
proto.save_spec_part(SPEC, "dec", dec)

rc_s2, out_s2 = proto.check_docs(SPEC, BASE_ARG)
record("S2", "机械检查 check（单入口：结构 + 范围对账 + 覆盖率 + DEC）",
       "回第 3–5 步补齐范围后重跑 check：结构、范围对账通过；仍卡在覆盖率 4/5=80%（缺口 TCOV-3）",
       "加 TCOV-5/TC-5、TC-6、TP-3（test_files 补 2 个新测试文件）、填全 util_log 排除理由、追加 DEC-4（supersedes DEC-3）",
       check_cmd, rc_s2, out_s2,
       note="DEC-4 用 supersedes 字段订正 DEC-3，DEC-3 原文保留不动（只增不改）。不可行项 TCOV-6 不计入分母 T。")

rc_rules, out_rules, cmd_rules = run_cli(["check", "--rules"])
record("R1", "机械检查 check 的规则清单", "一个入口的全部规则由 --rules 列出",
       "不读方案目录，只列 check 默认跑的全部规则与退出码约定", cmd_rules, rc_rules, out_rules,
       note="规则码与 check 输出、--rules 输出是同一份常量。")

# 补 TC-7 覆盖 TCOV-3
case = proto.read_json(SPEC / proto.SPEC_FILES["case"])
case["test_cases"].append({
    "id": "TC-7", "name": "none_sheet", "title": "None 输入判为空表", "input": "rows=None",
    "expected": ["is_empty_sheet(None) 返回 True"], "criteria_layer": "落在输出上",
    "tcov_refs": ["TCOV-3"], "data_refs": ["DATA-1"], "env_refs": ["ENV-1"],
})
for r in case["coverage_map"]:
    if r["tcov"] == "TCOV-3":
        r["tc_refs"] = ["TC-3", "TC-7"]
        r["status"] = "covered"
proto.save_spec_part(SPEC, "case", case)
rc_c1, out_c1 = proto.check_docs(SPEC, BASE_ARG)
proto.render_all_markdown(SPEC)
case_after = proto.read_json(SPEC / proto.SPEC_FILES["case"])
case_md_text = (SPEC / "Test Case Specification.md").read_text(encoding="utf-8")
cov_md_part = case_md_text[case_md_text.index("## 覆盖率自检"):]
record("C1", "第 6 步：检查通过并写覆盖率表",
       "补 TC-7 后重跑 check：全部通过（rc 0），覆盖率 5/5=100% 自动写入 JSON 并渲染 Markdown 视图",
       "新增 TC-7（tcov_refs=['TCOV-3']），对应表 TCOV-3 填 ['TC-3', 'TC-7']",
       check_cmd, rc_c1, out_c1,
       artifacts=[
           {"label": "Test Case Specification.json → coverage_check 片段",
            "content": json.dumps(case_after["coverage_check"], ensure_ascii=False, indent=2)},
           {"label": "渲染出的 Test Case Specification.md → 覆盖率自检表（脚本生成）", "content": cov_md_part.strip()},
       ])

# ---------------------------------------------------------------------------
# 第 6 步（二）：提交送审版本 rev-1，生成首轮审查包（BASE..REV-1）
# ---------------------------------------------------------------------------
git_spec("add", "-A")
git_spec("commit", "-m", "送审版本 rev-1：首轮方案（范围补齐、覆盖率 100%）")
rev1 = git_spec("rev-parse", "HEAD")
commit1_out = (
    f"BASE（进入第 6 步前的 HEAD，空提交）= {BASE_ARG}\n"
    f"git add -A && git commit -m '送审版本 rev-1：首轮方案（范围补齐、覆盖率 100%）'\n"
    f"REV-1（首轮送审版本）= {rev1[:8]}\n\n" + git_spec("log", "--oneline")
)
record("C2", "第 6 步：送审版本 rev-1 提交",
       "主控把当前六份 JSON 源与方案目录产物提交为送审版本 rev-1，作为首轮审查包的区间终点",
       "check 通过后的六份 JSON 源（含 coverage_check 与六份渲染 .md）",
       "git -C <方案目录> add -A && git commit -m '送审版本 rev-1：首轮方案（范围补齐、覆盖率 100%）'",
       0, commit1_out,
       note="BASE 固定为进入第 6 步前的 HEAD；每轮送审前做一次本地提交，审查包按 BASE..REV-1 生成。")

rules_txt = rules_path.read_text(encoding="utf-8")
p1 = SB / "packet-round1.md"
rc_p1, info1, msg1 = proto.packet_run(SPEC, rules_txt, p1, BASE_ARG)
p1_text = p1.read_text(encoding="utf-8")
diff_start = p1_text.index("### 1.3 原始差异")
diff_end = p1_text.index("## 2. 审查判据")
diff_lines = len(p1_text[diff_start:diff_end].splitlines()) - 2
packet1_excerpt = (
    p1_text[:diff_start]
    + f"### 1.3 原始差异（git diff -U10，六份 JSON 源）\n（此处省略 {diff_lines} 行 diff 正文，见 packet-round1.md 全文）\n\n"
    + p1_text[diff_end:p1_text.index("### ", p1_text.index("### TCOV-1"))]
    + "...（后续变更条目同格式，略；全文见同目录 packet-round1.md）\n"
)
record("C3", "第 6 步：首轮审查包（BASE..REV-1）",
       "首轮审查包按 BASE..REV-1 生成：SDD 式提交列表、diff --stat、diff -U10，外加自包含的判据与全部条目；BASE 中无六份 ⇒ 首轮全量",
       "审查判据全文内嵌；每个变更条目放全文 JSON；另附相关对应表行、脚本已算的覆盖率与策略摘要",
       f"packet_run(<方案目录>, rules.md, packet-round1.md, base={BASE_ARG})", rc_p1, msg1,
       note="子代理只拿 packet-round1.md 一个文件路径 + 源码目录（供判据 5 核对）。包内自包含内容（条目全文、引用旧条目）是票 03/11 的原型形态，区间与统计按票 07 的 SDD 式版本链生成。",
       artifacts=[{"label": "packet-round1.md（开头至第 1 个变更条目完整展示，diff 正文省略）", "content": packet1_excerpt,
                   "path": str(p1).replace("\\", "/"), "chars": len(p1_text), "lines": len(p1_text.splitlines())}])

# ---------------------------------------------------------------------------
# 第 6 步（三）：主流程核实回改 → check → 提交 rev-2 → 复检包（FIX_BASE=REV-1..HEAD）
# ---------------------------------------------------------------------------
case = proto.read_json(SPEC / proto.SPEC_FILES["case"])
for tc in case["test_cases"]:
    if tc["id"] == "TC-2":
        tc["expected"] = ["抛出 MergeError 且消息含冲突键 a"]
case["test_cases"].append({
    "id": "TC-8", "name": "summary_empty", "title": "空行汇总输出占位文本", "input": "rows=[]",
    "expected": ["format_summary([]) 返回值等于 '(empty)'"], "criteria_layer": "落在输出上",
    "tcov_refs": ["TCOV-5"], "data_refs": ["DATA-1"], "env_refs": ["ENV-1"],
})
for r in case["coverage_map"]:
    if r["tcov"] == "TCOV-5":
        r["tc_refs"] = ["TC-5", "TC-8"]
proto.save_spec_part(SPEC, "case", case)

dec = proto.read_json(SPEC / proto.SPEC_FILES["dec"])
dec["model_decisions"].append({
    "id": "DEC-5", "decision": "删除 TC-2 预期中的「终端打印 merge failed 提示」附带判据",
    "alternatives": ["保留并记理由", "删除"], "reason": "模块职责是合并冲突时抛异常，打印提示并非每次必做，留着会导致测试随环境时过时不过",
    "item_refs": ["TC-2"],
})
proto.save_spec_part(SPEC, "dec", dec)

rc_c4, out_c4 = proto.check_docs(SPEC, BASE_ARG)
proto.render_all_markdown(SPEC)
git_spec("add", "-A")
git_spec("commit", "-m", "送审版本 rev-2：按首轮复查回改（删 TC-2 附带判据、补 TC-8、记 DEC-5）")
rev2 = git_spec("rev-parse", "HEAD")
commit2_out = (
    "git add -A && git commit -m '送审版本 rev-2：按首轮复查回改（删 TC-2 附带判据、补 TC-8、记 DEC-5）'\n"
    f"REV-2（第二轮送审版本 = 复检基线 FIX_BASE 的终点）= {rev2[:8]}\n\n" + git_spec("log", "--oneline")
)
record("C4", "第 6 步：回改、check、提交 rev-2",
       "核实 3 块返回（2 属实、1 误报），回改后重跑 check（rc 0）并提交送审版本 rev-2",
       "属实改：删 TC-2 附带判据（记 DEC-5）、补 TC-8 并把 TCOV-5 对应表改为 TC-5、TC-8；误报第 2 块不改不记 DEC（汇报写理由）",
       f"check --base {BASE_ARG} → render → git commit（送审版本 rev-2）",
       0 if rc_c4 == 0 else 1,
       out_c4 + "\n\n---\n\n" + commit2_out,
       note="回改把两个旧问题改掉并新增 TC-8、DEC-5；旧 DEC 没有被改或删，旧 TC 只改了 TC-2 的 expected。")

p2 = SB / "packet-round2.md"
rc_p2, info2, msg2 = proto.packet_run(SPEC, rules_txt, p2, rev1[:8])
p2_text = p2.read_text(encoding="utf-8")
record("C5", "第 6 步：复检包（FIX_BASE=REV-1..HEAD=REV-2）",
       "复检基线 FIX_BASE = 上一轮审查看到的 HEAD（REV-1）；复检包按 REV-1..REV-2 的变更条目与直接引用旧条目生成",
       "回改触及覆盖关系（新增 TC-8、改对应表 TCOV-5 行），重新提交 rev-2 后生成复检包",
       f"packet_run(<方案目录>, rules.md, packet-round2.md, base={rev1[:8]})", rc_p2, msg2,
       note=f"对比首轮审查包 {info1['lines']} 行 / {info1['chars']} 字符，复检包只有 {info2['lines']} 行 / {info2['chars']} 字符。",
       artifacts=[{"label": "packet-round2.md 全文（复检增量包，全部内容）", "content": p2_text,
                   "path": str(p2).replace("\\", "/"), "chars": info2["chars"], "lines": info2["lines"]}])

rc_c6, out_c6, cmd_c6 = run_cli(["check", str(SPEC), "--base", BASE_ARG])
report_summary = (
    "第 6 步汇报：首轮独立复查报 3 条，采纳 2 条（删 TC-2 附带判据、补 TC-8 覆盖空行汇总，已记 DEC-5），"
    "未采纳 1 条（TC-4 判据指代误报：TC-4 输入栏已写明 key='id'、TCOV-4 只要求缺指定 key 返回 False，两者一致，未改文档、未记 DEC）。"
    "复检返回「判据核对通过」。最终 check 退 0；覆盖率（脚本算）：等价类划分 5/5 = 100%（完成准则固定 100%）。"
    "第 6 步在方案目录做了 2 次本地送审提交：rev-1、rev-2。"
)
record("C6", "第 6 步：复检返回、终检与收尾",
       "复检返回通过、最终 check（--base BASE）退 0，第 6 步完成汇报（方案目录 2 次送审本地提交，无其他 git 操作）",
       "模拟复检返回一行「判据核对通过」（模拟返回文本，非脚本计算）",
       cmd_c6, rc_c6,
       out_c6 + "\n\n" + report_summary,
       simulated=True)

# 负例：DEC 只增不改（临时副本上演示，不改主线）
neg_dec = SB / "_neg-dec"
shutil.copytree(SPEC, neg_dec)
nd = proto.read_json(neg_dec / proto.SPEC_FILES["dec"])
for d in nd["model_decisions"]:
    if d["id"] == "DEC-2":
        d["reason"] = "改过的旧理由（直接改旧条，没有新增订正条目）"
nd["model_decisions"].append({
    "id": "DEC-6", "decision": "新增一条模型决策（只增不改允许新增）",
    "alternatives": ["不记录"], "reason": "演示新增条目放行", "item_refs": ["TC-5"],
})
proto.save_spec_part(neg_dec, "dec", nd)
git_at(neg_dec, "add", "-A")
git_at(neg_dec, "commit", "-m", "篡改：改 DEC-2 旧理由并新增 DEC-6")
rc_dec, out_dec, cmd_dec = run_cli(["check", str(neg_dec), "--base", rev1[:8]])
record("C7", "第 6 步：DEC 只增不改负例（临时副本上演示）",
       "旧模型决策 DEC-2 的理由被改、又新增 DEC-6：以首轮送审版本 REV-1 为 BASE 比，报 DEC-MOD-001；新增条目放行",
       "临时副本里把 DEC-2 的 reason 改掉并追加合法的新条目 DEC-6，提交后跑 check --base <REV-1>",
       cmd_dec, rc_dec, out_dec,
       note="BASE 固定取上一版（REV-1）；副本里再提交提交也不移动 BASE，旧条被改仍被查出；新增的 DEC-5、DEC-6 不报。基线中取不到文件（如主线 BASE 是空提交）时跳过并打印说明。")

# 负例：引用字段闭合
neg_ref = SB / "_neg-ref"
shutil.copytree(SPEC, neg_ref)
ncase = proto.read_json(neg_ref / proto.SPEC_FILES["case"])
for tc in ncase["test_cases"]:
    if tc["id"] == "TC-1":
        tc["data_refs"] = ["DATA-99"]
proto.save_spec_part(neg_ref, "case", ncase)
rc_ref, out_ref, cmd_ref = run_cli(["check", str(neg_ref), "--base", BASE_ARG])
record("C8", "第 6 步：机械门禁负例（引用字段闭合）",
       "引用字段写了不存在的编号，check 退 1，根本走不到提交送审",
       "临时副本中把 TC-1 的 data_refs 改为 ['DATA-99']（正文里没有该编号的自由文本噪音）",
       cmd_ref, rc_ref, out_ref,
       note="因为引用只从规定字段解析，正文里写「参见 TC-99 的例子」不会被误算成必须连带审的引用旧条目。")

# 负例：不可行项结构
neg_inf = SB / "_neg-inf"
shutil.copytree(SPEC, neg_inf)
ncase = proto.read_json(neg_inf / proto.SPEC_FILES["case"])
for ci in ncase["coverage_items"]:
    if ci["id"] == "TCOV-6":
        ci["infeasible_reason"] = ""
proto.save_spec_part(neg_inf, "case", ncase)
rc_inf, out_inf, cmd_inf = run_cli(["check", str(neg_inf), "--base", BASE_ARG])
record("C9", "第 6 步：机械门禁负例（不可行项结构）",
       "不可行项写了 infeasible=true 但原因为空，check 退 1（理由是否成立留语义判据）",
       "临时副本中把 TCOV-6 的 infeasible_reason 清空",
       cmd_inf, rc_inf, out_inf,
       note="机械只查结构：原因文本非空、对应表 status=infeasible 且 tc_refs 为空、T 剔除不可行项；理由成不成立留给语义判据。")

# 零变更分支：已审版本 rev-2 之后无新提交、工作区也无改动
case = proto.read_json(SPEC / proto.SPEC_FILES["case"])
orig_input = [tc for tc in case["test_cases"] if tc["id"] == "TC-4"][0]["input"]
[tc for tc in case["test_cases"] if tc["id"] == "TC-4"][0]["input"] = "临时改一下 rows=[{'v': 'y'}]"
proto.save_spec_part(SPEC, "case", case)
[tc for tc in case["test_cases"] if tc["id"] == "TC-4"][0]["input"] = orig_input
proto.save_spec_part(SPEC, "case", case)
status_after = git_spec("status", "--porcelain")
p3 = SB / "packet-round3.md"
rc_p3, info3, msg3 = proto.packet_run(SPEC, rules_txt, p3, rev2[:8])
record("C10", "第 6 步：零变更分支",
       "条目改过又改回原值、工作区干净，相对上一版已审版本 rev-2 无新提交：审查包判空变更，不派子代理",
       "把 TC-4 的 input 改一下写盘，再改回原值写盘；git status --porcelain 为空；以 rev-2 为起点生成审查包",
       f"packet_run(<方案目录>, rules.md, packet-round3.md, base={rev2[:8]})", rc_p3,
       (f"git status --porcelain（六份 JSON 源）：{status_after or '（空，工作区干净）'}\n\n" + msg3),
       artifacts=[{"label": "packet-round3.md 全文", "content": p3.read_text(encoding="utf-8")}])

# 负例：工作区有未提交改动时拒绝生成审查包
neg_dirty = SB / "_neg-dirty"
shutil.copytree(SPEC, neg_dirty)
dcase = proto.read_json(neg_dirty / proto.SPEC_FILES["case"])
dcase["test_cases"][0]["title"] = "未提交就送审的标题改动"
proto.save_spec_part(neg_dirty, "case", dcase)
rc_dir, _, msg_dir = proto.packet_run(neg_dirty, rules_txt, neg_dirty / "packet.md", rev2[:8])
record("C11", "第 6 步：未提交改动拒绝送审（临时副本上演示）",
       "改完文档没有提交送审版本就生成审查包，packet 拒绝（退 1）并报出未提交的文件",
       "临时副本里改 TC-1 的 title 不提交，直接以 rev-2 为起点生成审查包",
       "packet_run(<副本目录>, rules.md, base=REV-2)", rc_dir, msg_dir,
       note="审查包只按已提交的版本区间（BASE..HEAD / FIX_BASE..HEAD）生成，工作区脏时先提交送审版本。")

# ---------------------------------------------------------------------------
# 落成对账（coding-workflow 测评阶段落成环节）
# ---------------------------------------------------------------------------
proto.write_json(SPEC / "landing-map.json", {
    "version": 1,
    "map": [
        {"tc": "TC-1", "file": "tests/test_merge_core.py", "func": "test_merge_new_key"},
        {"tc": "TC-2", "file": "tests/test_merge_conflict.py", "func": "test_conflict_raises"},
        {"tc": "TC-3", "file": "tests/test_merge_core.py", "func": "test_touch_only"},
        {"tc": "TC-4", "file": "tests/test_validate.py", "func": "test_missing_key"},
    ],
    "accepted_uncovered": [],
})

L_CHECK_SCRIPT = SB / "landing_cli.py"
L_CHECK_SCRIPT.write_text(
    "import sys\nfrom pathlib import Path\nsys.path.insert(0, r'" + str(BASE) + "')\nimport proto\n"
    "code, msg = proto.landing_check(Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[3]))\n"
    "print(msg)\nsys.exit(code)\n",
    encoding="utf-8",
)


def run_landing() -> tuple[int, str, str]:
    p = subprocess.run([sys.executable, str(L_CHECK_SCRIPT), str(SPEC), str(PROJ), str(runner_path)],
                       capture_output=True, text=True, encoding="utf-8", env={**os.environ, "PYTHONIOENCODING": "utf-8"})
    cmd = "python landing-check <方案目录> <项目目录>（内部：AST 查断言 + 子进程 settrace 跑全量 unittest 统计源码行覆盖）"
    return p.returncode, p.stdout.strip(), cmd


l1_rc, l1_out, l1_cmd = run_landing()
record("L1", "落成对账（测评阶段落成环节，不属 test-case-design）", "模型首次只映射 4 条 TC，其中 1 条挂到无断言方法上 → 落成对账拦下",
       "landing-map.json 只有 TC-1..4，TC-3 指到 test_touch_only（只调用、无 assert）；TC-5..8 未映射",
       l1_cmd, l1_rc, l1_out,
       note="对照本次诊断 17110「挂在已有 unittest 上按有对应模块认作已覆盖」：这里 LAND-001（没映射）和 LAND-002（映射了但没断言）都会硬报错，行覆盖再兜住没测到的源码分支。",
       artifacts=[art(SPEC / "landing-map.json")])

(PROJ / "tests" / "test_merge_core.py").write_text(
    (PROJ / "tests" / "test_merge_core.py").read_text(encoding="utf-8")
    + "\n    def test_is_empty_none(self):\n        self.assertIs(is_empty_sheet(None), True)\n",
    encoding="utf-8",
)
(PROJ / "tests" / "test_report.py").write_text(
    (PROJ / "tests" / "test_report.py").read_text(encoding="utf-8")
    + "\n    def test_format_summary_empty(self):\n        self.assertEqual(format_summary([]), '(empty)')\n",
    encoding="utf-8",
)
(PROJ / "tests" / "test_validate.py").write_text(
    'import unittest\nfrom validate import validate_keys, require_unique\n\n\nclass ValidateTest(unittest.TestCase):\n'
    '    def test_missing_key(self):\n        self.assertFalse(validate_keys([{"v": "x"}], key="id"))\n\n'
    '    def test_validate_ok(self):\n        self.assertTrue(validate_keys([{"id": 1}], key="id"))\n\n'
    '    def test_require_unique_ok(self):\n        self.assertTrue(require_unique([{"id": 1}, {"id": 2}]))\n\n'
    '    def test_require_unique_dup(self):\n        with self.assertRaises(ValueError):\n'
    '            require_unique([{"id": 1}, {"id": 1}])\n',
    encoding="utf-8",
)
proto.write_json(SPEC / "landing-map.json", {
    "version": 1,
    "map": [
        {"tc": "TC-1", "file": "tests/test_merge_core.py", "func": "test_merge_new_key"},
        {"tc": "TC-2", "file": "tests/test_merge_conflict.py", "func": "test_conflict_raises"},
        {"tc": "TC-3", "file": "tests/test_merge_core.py", "func": "test_empty_sheet"},
        {"tc": "TC-4", "file": "tests/test_validate.py", "func": "test_missing_key"},
        {"tc": "TC-5", "file": "tests/test_report.py", "func": "test_format_summary_rows"},
        {"tc": "TC-6", "file": "tests/test_merge_conflict.py", "func": "test_conflict_raises"},
        {"tc": "TC-7", "file": "tests/test_merge_core.py", "func": "test_is_empty_none"},
        {"tc": "TC-8", "file": "tests/test_report.py", "func": "test_format_summary_empty"},
    ],
    "accepted_uncovered": [],
})
l2_rc, l2_out, l2_cmd = run_landing()
record("L2", "落成对账（测评阶段落成环节，不属 test-case-design）", "补真实断言与测试映射后，落成对账全过（行覆盖 100%）",
       "补齐测试文件中的断言方法（含 require_unique 正反向用例与空行/None 分支），landing-map 覆盖全部 8 条 TC 且每项都有断言",
       l2_cmd, l2_rc, l2_out,
       note="源码全集口径为 dir-all 时，target_files 会自动扣掉 scope_exclusions 里写了理由的文件（legacy_helper、util_log），只统计需要测的 3 个源文件。",
       artifacts=[art(SPEC / "landing-map.json", label="补齐后的 landing-map.json")])

(BASE / "records.json").write_text(json.dumps(RECORDS, ensure_ascii=False, indent=2), encoding="utf-8")
print("records.json written; now run render_steps.py to build prototype.html / prototype.md")
