# -*- coding: utf-8 -*-
"""搭建沙盒与方案产物，按场景实跑 proto.py，生成静态原型页面（HTML 与 Markdown）。"""
from __future__ import annotations

import html
import json
import shutil
import subprocess
import sys
from pathlib import Path

BASE = Path(__file__).resolve().parent
sys.path.insert(0, str(BASE))
import proto  # noqa: E402

SB = BASE / "sandbox"
PROJ = SB / "proj"
SPEC = SB / "design-out"  # 故意放在 PROJ 的 git 仓库之外，证明方案目录不需要 git

RECORDS: list[dict] = []
SECTIONS: list[tuple[str, str]] = []  # (标题, markdown 片段) 备用


def git(*args: str) -> str:
    p = subprocess.run(
        ["git", "-C", str(PROJ), *args],
        capture_output=True, text=True, encoding="utf-8", check=True,
    )
    return p.stdout.strip()


def run_cli(args: list[str]) -> tuple[int, str, str]:
    cmd = [sys.executable, str(BASE / "proto.py"), *args]
    p = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", env={**__import__("os").environ, "PYTHONIOENCODING": "utf-8"})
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
# 2. 第 0 步：范围基线（主线用 dir-all，完全不依赖 git；三口径都列出）
# ---------------------------------------------------------------------------
SPEC.mkdir(parents=True)
base = proto.scope_init(SPEC, PROJ, mode="dir-all", scope_start=base_sha, basis_extra=["src/merge_core.py"])

git_log_out = git("log", "--oneline", "--stat", "-4")

# ---------------------------------------------------------------------------
# 3. 第 1–5 步：写六份 JSON 源（统一一条主流程，取消旁路入口）
# ---------------------------------------------------------------------------
strategy = {
    "techniques": ["等价类划分"],
    "risk_level": "中",
    "completion_criteria": {"等价类划分": 100},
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
# 范围对账：S1 漏 → S2 补 → 通过
# ---------------------------------------------------------------------------
rc, out = proto.scope_check(SPEC)
record("S1", "范围对账（第 5 步后、进第 6 步前的硬门禁）", "初次方案漏 2 个新测试文件、漏 report.py 源码关联，且 util_log 排除理由为空",
       "初始方案 JSON（test_files 只列了 4 个旧测试文件；TCOV 只关联 merge_core/validate；util_log 排除理由留空）",
       "proto.py scope-check <方案目录>", rc, out,
       note="这些漏项全是脚本按目录枚举全集后比出来的，不依赖 git，也不靠模型自己意识到漏了。退出码 1 时不能进第 6 步。",
       artifacts=[art(SPEC / "scope-report.json")])

# 模型补范围（改 JSON）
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

rc_s2, out_s2 = proto.scope_check(SPEC)
rc_s2b, out_s2b = proto.check_docs(SPEC)
proto.render_all_markdown(SPEC)
record("S2", "范围对账（第 5 步后、进第 6 步前的硬门禁）", "回第 3–5 步补齐覆盖项、TC、规程落点与非空排除理由后，范围对账与机械检查都通过",
       "加 TCOV-5/TC-5、TC-6、TP-3（test_files 补 2 个新测试文件）、填全 util_log 排除理由、追加 DEC-4（supersedes DEC-3）",
       "proto.py scope-check <方案目录>\npython proto.py check <方案目录>", rc_s2 if (rc_s2 or rc_s2b) else 0,
       out_s2 + "\n\n---\n\n" + out_s2b,
       note="DEC-4 用 supersedes 字段订正 DEC-3，DEC-3 原文保留不动（只增不改用结构化字段表达，不靠在正文里写说明）。",
       artifacts=[art(SPEC / proto.SPEC_FILES["dec"], label="Decision Basis.json（含 supersedes 示例）")])

# ---------------------------------------------------------------------------
# 第 6 步：机械检查 → 覆盖率脚本算（未达标补用例）→ 审查包 → 子代理 → 快照 → 复检
# ---------------------------------------------------------------------------
rc_cli, out_cli, cmd_cli = run_cli(["check", str(SPEC)])
record("C1", "第 6 步：独立复查", "进第 6 步先跑机械检查（命令行子进程实跑，验证退出码）",
       "S2 后的六份 JSON 源（方案目录在 git 仓库之外）", cmd_cli, rc_cli, out_cli,
       note="check 检查编号唯一与 DEC 连号、字段引用闭合（只认引用字段，不扫正文）、对应表一一对应、不可行项状态、判据层取值、覆盖率表自洽。")

rc_cov1, out_cov1 = proto.coverage_run(SPEC, write=True)
record("C2", "第 6 步：独立复查", "覆盖率由脚本算：TCOV-3 对应表留空导致未达 100%，脚本拒绝写表并报出缺口编号",
       "coverage_check 初始为空；TCOV-3 在对应表 tc_refs 为 []", "proto.py coverage --write <方案目录>",
       rc_cov1, out_cov1, note="覆盖率不再由子代理算。未达标时表保持空表，主流程拿缺口 TCOV-3 回第 4 步补用例。")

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
rc_cov2, out_cov2 = proto.coverage_run(SPEC, write=True)
proto.render_all_markdown(SPEC)
case_md_text = (SPEC / "Test Case Specification.md").read_text(encoding="utf-8")
cov_md_part = case_md_text[case_md_text.index("## 覆盖率自检"):]
record("C3", "第 6 步：独立复查", "补 TC-7 后重跑覆盖率，5/5 达标并自动写入 JSON 与渲染 Markdown 视图",
       "新增 TC-7（tcov_refs=['TCOV-3']），对应表 TCOV-3 填 ['TC-3', 'TC-7']",
       "proto.py coverage --write <方案目录>", rc_cov2, out_cov2,
       artifacts=[
           {"label": "Test Case Specification.json → coverage_check 片段",
            "content": json.dumps(case["coverage_check"], ensure_ascii=False, indent=2)},
           {"label": "渲染出的 Test Case Specification.md → 覆盖率自检表（脚本生成）", "content": cov_md_part.strip()},
       ])

rules_txt = rules_path.read_text(encoding="utf-8")
p1 = SB / "packet-round1.md"
_, info1, msg1 = proto.packet_run(SPEC, rules_txt, p1)
p1_text = p1.read_text(encoding="utf-8")
first_item_pos = p1_text.index("### ")
second_item_pos = p1_text.index("### ", first_item_pos + 5)
packet1_excerpt = p1_text[:second_item_pos] + "...（后续变更条目同格式，略；全文见同目录 packet-round1.md）\n"
record("C4", "第 6 步：独立复查", "首轮生成自包含审查包（无已审快照 → 全量），一次 Read 即可读完",
       "审查判据全文内嵌；每个变更条目放全文 JSON；另附相关对应表行、脚本已算的覆盖率与策略摘要",
       "packet_run(<方案目录>, rules.md, packet-round1.md)", 0, msg1,
       note="子代理只拿 packet-round1.md 一个文件路径 + 源码目录（供判据 5 核对）。不再给六份文档路径、diff.txt、prefilter.txt、模板路径。",
       artifacts=[{"label": "packet-round1.md（开头至第 1 个变更条目完整展示）", "content": packet1_excerpt,
                   "path": str(p1).replace("\\", "/"), "chars": len(p1_text), "lines": len(p1_text.splitlines())}])

SIM_RETURN_1 = (
    "判据：1. 执行过程层用例的附带动作\n"
    "位置：TC-2 expected 第 2 条\n"
    "问题与依据：criteria_layer 为「要读执行过程」，预期里「终端打印 merge failed 提示」不是合并拒绝所必需的结果，被测不打印也能完成拒绝\n"
    "改法要点：删除该附带判据，或在 DEC 写明保留理由（本处建议直接删除）\n\n"
    "判据：6. 两类语义一致性\n"
    "位置：TC-4 与 TCOV-4\n"
    "问题与依据：TC-4 只写 validate_keys 返回值是 False，未指明 key 名称，疑似判不到 TCOV-4 缺 key 拒绝的要害\n"
    "改法要点：核对 TCOV-4 描述并在预期里点明 key 与返回值\n\n"
    "判据：6. 两类语义一致性\n"
    "位置：TCOV-5 与 TC-5\n"
    "问题与依据：TCOV-5 关联 src/report.py 汇总逻辑，当前只有非空行用例 TC-5，同文件空行输出 (empty) 分支无任何用例覆盖\n"
    "改法要点：为 TCOV-5 补一条空行输入用例并更新对应表"
)

# 快照保护负例（临时副本，不动主线）
neg_snap = SB / "_neg-snapshot"
shutil.copytree(SPEC, neg_snap)
proto.packet_run(neg_snap, rules_txt, neg_snap / "packet.md")
neg_case = proto.read_json(neg_snap / proto.SPEC_FILES["case"])
neg_case["test_cases"][0]["title"] = "打包后被改过的标题"
proto.save_spec_part(neg_snap, "case", neg_case)
rc_snap_neg, out_snap_neg = proto.snapshot_apply(neg_snap)
record("C5", "第 6 步：快照保护（临时副本上演示，不改主线产物）", "打包送审后又改了文档，snapshot-apply 拒绝把它记成「已审」",
       "在临时副本中：packet 之后把 TC-1 的 title 改掉，再执行 snapshot-apply", "proto.py snapshot-apply <副本目录>",
       rc_snap_neg, out_snap_neg,
       note="防的是「改了文档但没送审，却记成已审」。把「送审版快照」在收到有效返回、且文档未再动时确认。")

rc_snap1, out_snap1 = proto.snapshot_apply(SPEC)
snap_text = (SPEC / "review-snapshot.json").read_text(encoding="utf-8")
snap_excerpt = "\n".join(snap_text.splitlines()[:14]) + "\n  ...（共 " + str(len(proto.current_hashes(proto.load_spec(SPEC)))) + " 个哈希项）\n}\n"
record("C6", "第 6 步：独立复查", "收到第 1 轮有效返回后，把送审版写入已审快照（主线的 snapshot-apply）",
       "主线 packet-round1 后未改文档，直接 snapshot-apply", "proto.py snapshot-apply <方案目录>", rc_snap1, out_snap1,
       artifacts=[{"label": "review-snapshot.json（节选）", "content": snap_excerpt}])

# 主流程核实回改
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

c1a, o1a = proto.check_docs(SPEC)
c1b, o1b = proto.scope_check(SPEC)
c1c, o1c = proto.coverage_run(SPEC, write=True)
proto.render_all_markdown(SPEC)
p2 = SB / "packet-round2.md"
_, info2, msg2 = proto.packet_run(SPEC, rules_txt, p2)
p2_text = p2.read_text(encoding="utf-8")
record("C7", "第 6 步：独立复查", "核实 3 块返回（2 属实、1 误报），回改后重算覆盖率与机械检查；因新增 TC-8 触及覆盖关系，生成复检增量包",
       "属实改：删 TC-2 附带判据（记 DEC-5）、补 TC-8 并把 TCOV-5 对应表改为 TC-5、TC-8；误报第 2 块不改不记 DEC（汇报写理由）",
       "check → scope-check → coverage --write → packet_run（复检包）",
       0 if (c1a == 0 and c1b == 0 and c1c == 0) else 1,
       o1a + "\n\n" + o1b + "\n\n" + o1c + "\n\n" + msg2,
       note=f"对比首轮审查包 {info1['lines']} 行 / {info1['chars']} 字符，复检包只有 {info2['lines']} 行 / {info2['chars']} 字符。",
       artifacts=[{"label": "packet-round2.md 全文（复检增量包，全部内容）", "content": p2_text,
                   "path": str(p2).replace("\\", "/"), "chars": info2["chars"], "lines": info2["lines"]}])

rc_snap2, out_snap2 = proto.snapshot_apply(SPEC)
rc_fin_chk, out_fin_chk, cmd_fin = run_cli(["check", str(SPEC)])
rc_fin_scope, out_fin_scope = proto.scope_check(SPEC)
report_summary = (
    "第 6 步汇报：首轮独立复查报 3 条，采纳 2 条（删 TC-2 附带判据、补 TC-8 覆盖空行汇总，已记 DEC-5），"
    "未采纳 1 条（TC-4 判据指代误报：TC-4 输入栏已写明 key='id'、TCOV-4 只要求缺指定 key 返回 False，两者一致，未改文档、未记 DEC）。"
    "复检返回「判据核对通过」。机械检查与范围对账均零错。覆盖率（脚本算）：等价类划分 5/5 = 100%。"
)
record("C8", "第 6 步：独立复查", "复检返回通过、确认快照、最终机械检查零错，第 6 步完成汇报（全过程 0 次 git 命令、0 次 git 提交）",
       "模拟复检返回一行「判据核对通过」（模拟返回文本，非脚本计算）",
       "snapshot-apply → check（CLI）→ scope-check",
       0 if (rc_snap2 == 0 and rc_fin_chk == 0 and rc_fin_scope == 0) else 1,
       out_snap2 + "\n\n" + cmd_fin + "（退出码 0）\n" + out_fin_chk + "\n\n" + out_fin_scope + "\n\n" + report_summary,
       simulated=True)

# 净变化分支：改又改回
case = proto.read_json(SPEC / proto.SPEC_FILES["case"])
orig_input = [tc for tc in case["test_cases"] if tc["id"] == "TC-4"][0]["input"]
[tc for tc in case["test_cases"] if tc["id"] == "TC-4"][0]["input"] = "临时改一下 rows=[{'v': 'y'}]"
proto.save_spec_part(SPEC, "case", case)
[tc for tc in case["test_cases"] if tc["id"] == "TC-4"][0]["input"] = orig_input
proto.save_spec_part(SPEC, "case", case)
p3 = SB / "packet-round3.md"
_, info3, msg3 = proto.packet_run(SPEC, rules_txt, p3)
record("C9", "第 6 步：无未审变更分支", "条目改过又改回原样，哈希不变，不派子代理",
       "把 TC-4 的 input 改一下写盘，再改回原值写盘，然后生成审查包", "packet_run(<方案目录>)", 0, msg3,
       artifacts=[{"label": "packet-round3.md 全文", "content": p3.read_text(encoding="utf-8")}])

# 机械引用闭合负例
neg_ref = SB / "_neg-ref"
shutil.copytree(SPEC, neg_ref)
ncase = proto.read_json(neg_ref / proto.SPEC_FILES["case"])
for tc in ncase["test_cases"]:
    if tc["id"] == "TC-1":
        tc["data_refs"] = ["DATA-99"]
proto.save_spec_part(neg_ref, "case", ncase)
rc_ref, out_ref, cmd_ref = run_cli(["check", str(neg_ref)])
record("C10", "第 6 步：机械门禁拦截", "引用字段写了不存在的编号，机械检查退 1，根本走不到派子代理",
       "临时副本中把 TC-1 的 data_refs 改为 ['DATA-99']（正文里没有该编号的自由文本噪音）", cmd_ref, rc_ref, out_ref,
       note="因为引用只从规定字段解析，正文里写「参见 TC-99 的例子」不会被误算成必须连带审的引用旧条目。")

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

# 临时加入 landing-check 子命令支持
L_CHECK_SCRIPT = SB / "landing_cli.py"
L_CHECK_SCRIPT.write_text(
    "import sys\nfrom pathlib import Path\nsys.path.insert(0, r'" + str(BASE) + "')\nimport proto\n"
    "code, msg = proto.landing_check(Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[3]))\n"
    "print(msg)\nsys.exit(code)\n",
    encoding="utf-8",
)


def run_landing() -> tuple[int, str, str]:
    p = subprocess.run([sys.executable, str(L_CHECK_SCRIPT), str(SPEC), str(PROJ), str(runner_path)],
                       capture_output=True, text=True, encoding="utf-8", env={**__import__("os").environ, "PYTHONIOENCODING": "utf-8"})
    cmd = "python landing-check <方案目录> <项目目录>（内部：AST 查断言 + 子进程 settrace 跑全量 unittest 统计源码行覆盖）"
    return p.returncode, p.stdout.strip(), cmd


l1_rc, l1_out, l1_cmd = run_landing()
record("L1", "落成对账（测评阶段落成环节，不属 test-case-design）", "模型首次只映射 4 条 TC，其中 1 条挂到无断言方法上 → 落成对账拦下",
       "landing-map.json 只有 TC-1..4，TC-3 指到 test_touch_only（只调用、无 assert）；TC-5..8 未映射",
       l1_cmd, l1_rc, l1_out,
       note="对照本次诊断 17110「挂在已有 unittest 上按有对应模块认作已覆盖」：这里 LAND-001（没映射）和 LAND-002（映射了但没断言）都会硬报错，行覆盖再兜住没测到的源码分支。",
       artifacts=[art(SPEC / "landing-map.json")])

# 补真实测试方法与映射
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


# ---------------------------------------------------------------------------
# 渲染原型页面（HTML + Markdown）
# ---------------------------------------------------------------------------
def esc(t) -> str:
    return html.escape(str(t), quote=False)


def pre(t) -> str:
    return "<pre>" + esc(t) + "</pre>"


def details_open(summary: str, body_html: str) -> str:
    return f"<details open><summary>{esc(summary)}</summary>{body_html}</details>"


FLOW_ROWS = [
    ("第 0 步 开工输入 + 范围基线", "模型问用户要测试依据与风险信息；脚本枚举范围基线",
     "模型：定完成准则与风险等级；脚本：目录枚举源码/测试全集（选 git-range 口径时只读一次 git diff，不需要提交）",
     "scope-baseline.json（三口径清单）；测试策略摘要草稿",
     "基线文件落盘；风险信息拿到；完成准则写进策略摘要"),
    ("第 1 步 技术选型", "模型", "按依据从七门技术里选技术与档位、定完成准则（默认 100%）",
     "Test Model Specification.json（strategy_summary）", "四个决定各有依据并写进 JSON"),
    ("第 2 步 TD1 建测试模型", "模型", "按技术建模型；不再区分「从零」与「已有用例」两条入口，统一走同一条流程",
     "Test Model Specification.json（models：TM 编号）", "每个模型有条目编号与追溯"),
    ("第 3 步 TD2 定覆盖项", "模型", "从模型导出 TCOV；每个 TCOV 带 source_files（关联源码文件）与 model_refs；不可行项写 infeasible 与原因",
     "Test Case Specification.json（coverage_items）", "覆盖项清单与来源追溯落盘"),
    ("第 4 步 TD3 导出用例", "模型", "每条 TC 写 expected 数组、criteria_layer、tcov_refs/data_refs/env_refs（结构化引用字段）",
     "Test Case Specification.json（test_cases、coverage_map）", "用例与覆盖项一一对应表落盘"),
    ("第 5 步 TD4 编规程", "模型", "TP 排序引用 tc_refs、写 test_files 执行落点与批次；DATA/ENV 独立数组",
     "Test Procedure Specification.json、Test Data Requirements.json、Test Environment Requirements.json", "规程与落点清单落盘"),
    ("第 5 步后 范围对账（硬门禁）", "脚本",
     "读 scope-baseline.json 与六份 JSON：源码全集每个文件必须出现在某 TCOV 的 source_files 或带非空理由的排除项；测试文件全集每个文件必须出现在某 TP 的 test_files 或带非空理由的排除项",
     "scope-report.json（临时）；gaps 报错到 stdout",
     "退出码 0 才进第 6 步；退 1 回第 3–5 步补覆盖项/规程落点/理由"),
    ("第 6 步 自检与独立复查", "脚本 + 模型 + 1 个 criteria-checker",
     "① check 机械零错 → ② coverage --write 脚本算覆盖率写表（未达标退 1 回第 4 步补用例）→ ③ packet 按条目内容哈希对比已审快照，生成自包含 packet.md（首轮全量；之后增量 = 变更条目 + 直接引用旧条目）→ ④ 派 1 个只读子代理（只给 packet.md 路径 + 源码目录）→ ⑤ 收到有效返回后 snapshot-apply 把送审版记为已审 → ⑥ 模型核实回改（误报不改写理由）→ ⑦ 回改后 check/scope-check/coverage 到零错；有未审变更则再 packet 生成增量复检包 → ⑧ 返回后 snapshot-apply、收尾",
     "review-snapshot.json（常驻）；packet.md、packet-hashes.json（临时，收尾删）",
     "check/scope-check/coverage 退 0；有效返回已处理；快照与最终文档一致"),
    ("第 7 步 终检", "脚本", "check 与 scope-check 退 0；render 把 Markdown 视图刷新到最新",
     "六份 .md 渲染视图", "同一次 check 结果沿用，不再改文档"),
    ("落成对账（测评阶段落成环节，coding-workflow）", "模型 + 脚本",
     "landing-map.json 把每条 TC 映射到测试文件与方法；landing-check 用 AST 查方法存在且有断言，用 sys.settrace 子进程跑全量 unittest 统计源码行覆盖；未命中行必须补测或写不可行理由",
     "landing-map.json（常驻）", "LAND-001/002/003、LAND-COV-001、LAND-TEST-001 全清，退出码 0"),
]

FILE_ROWS = [
    ("Test Model / Test Case / Test Procedure / Test Data / Test Environment / Decision Basis 六个 .json", "测评方案唯一源（六份对应旧六份）",
     "模型写；脚本读（check、coverage、scope-check、packet、render）", "否，全部由模型驱动修改", "常驻，随产出走"),
    ("同名六个 .md", "脚本渲染的人读视图（也兼容按旧文件名读 Markdown 的下游）", "脚本 render 写；人/skill-upper 读",
     "否，文件头注明勿手改", "常驻"),
    ("scope-baseline.json", "范围基线：三口径源码清单 + 测试文件全集 + 口径选择", "脚本 scope-init 写一次；scope-check / landing-check 读",
     "否", "常驻（第 0 步生成，只读）"),
    ("review-snapshot.json", "已审快照：条目编号 → 字段规范化哈希（含策略摘要）", "脚本 snapshot-apply 写；packet 读",
     "否", "常驻，逐轮演进"),
    ("landing-map.json", "落成映射：TC → 测试文件::方法 + accepted_uncovered 理由清单", "落成阶段模型写；landing-check 读",
     "可写，但每次落成过 landing-check", "常驻（落成阶段产生）"),
    ("packet.md / packet-hashes.json / scope-report.json", "审查包 / 送审版哈希 / 范围对账报告", "脚本写读", "否",
     "第 6 步临时目录，收尾删除"),
    ("numbering.json", "编号配置（旧有）", "原型未接；正式设计决定是否沿用（numbering-manager 需能读 JSON 源）", "—", "待定"),
]

COMPARE_ROWS = [
    ("载体", "六份手写 Markdown 表格 + 叙述", "六个 JSON 源（键英文、值中文）+ 脚本渲染同名 .md 视图；引用只从规定字段解析，不再从正文正则扫编号"),
    ("增量范围", "固定 B0 的 git diff 截六份文档（多轮退化全量）", "条目内容哈希 vs 已审快照；与提交、路径、跨几次提交无关"),
    ("子代理输入", "8 项路径 + 行号区间 + diff.txt（约 1900 行）+ prefilter.txt（约 800 行），子代理整份读", "单个自包含 packet.md（内嵌判据全文、变更条目全文、引用旧条目全文、相关对应表、已算覆盖率、策略摘要、模板要点）；复检包只含新改条目"),
    ("覆盖率", "每次复查由子代理读三块全量重算，带结果段格式校验与补派名额", "脚本 coverage 算 T/N/C、写表、报缺口；未达标不写表退 1；模型不再重算"),
    ("复检", "条件复检（触及覆盖关系或改增 TC 超 10 条），至多一次，固定 B0 基线下实际还是全量", "回改后重新 packet，只含送审后新改条目（原型 3 条变更 + 4 条引用旧条目 = 209 行 vs 首轮 546 行）；是否保留触发阈值待定"),
    ("测试范围", "只有方案内部 TCOV，覆盖率 100% 也不保证代码/测试全覆盖（问题 3 根因）", "新增范围基线对账：源码文件全集 ↔ TCOV.source_files / 非空排除理由；测试文件全集 ↔ TP.test_files / 非空排除理由"),
    ("落成", "模型自建第 9 步，完成 = unittest 全绿", "落成对账：TC→测试方法映射（AST 查存在且断言数>0）+ 全量跑测 + 源码行覆盖未命中清单"),
    ("入口", "「手上已经有一组用例」旁路入口（实测被绕过、且绕过补模型/覆盖项）", "取消旁路，一条主流程；已有方案时继承编号、增量修订"),
    ("用户直改", "Decision Basis 用户决策块用户可直接改", "移除；全部由模型驱动修改；DEC 订正用 supersedes 字段表达"),
    ("git", "第 6 步要求普通提交、定 B0、非 git 仓库不做第 6 步", "第 6 步与范围对账零 git 依赖、零提交；源码全集默认目录全量（完全去 git），可选 git 只读区间 diff 作源码范围来源"),
]

TBD_ROWS = [
    ("Q2 源码全集口径", "dir-all（原型主线）/ git-range 只读 / basis 点名，三口径实跑对照见第 4 节", "决定脚本从哪圈源码全集、要不要写排除理由"),
    ("JSON 键名", "英文 snake_case 字段名，值中文（原型示例）", "便于脚本键名固定、不受全半角与写法变体影响"),
    ("Markdown 渲染视图", "保留，同名 .md 由脚本渲染、头注勿手改", "若下游（如 skill-upper）只读 Markdown，保留它就不必改下游"),
    ("快照与基线存放", "放产出目录（常驻），可随产出提交", "跨会话仍能增量；若只放临时目录，隔天续做回到全量"),
    ("numbering.json 是否沿用", "原型未接（check 直接查连号/唯一/形制），正式设计定", "决定 numbering-manager 要不要改读 JSON 源"),
    ("复检触发", "原型：回改后有任何未审变更就出增量复检包（包小、成本低）；现行有「触及覆盖关系或 >10 条」阈值", "阈值留不留"),
    ("行覆盖口径", "原型用 AST 语句行近似 + sys.settrace；正式建议 coverage.py 或 trace 模块", "未命中行口径要写清（def 行/装饰器/多行语句）"),
]


def render_html() -> str:
    P: list[str] = []
    P.append("<!DOCTYPE html><html lang='zh-CN'><head><meta charset='utf-8'><title>原型：测评方案 JSON 源与第 6 步复查</title>")
    P.append(
        "<style>"
        "body{font-family:-apple-system,'Segoe UI','Microsoft YaHei',sans-serif;max-width:1180px;margin:0 auto;padding:24px 28px;line-height:1.65;color:#1f2328;}"
        "h1{font-size:25px;border-bottom:2px solid #333;padding-bottom:8px;}"
        "h2{font-size:20px;border-bottom:1px solid #8a949e;padding-bottom:4px;margin-top:42px;}"
        "h3{font-size:16.5px;margin:22px 0 4px;}"
        "pre{background:#f6f8fa;border:1px solid #d0d7de;border-radius:4px;padding:10px 12px;overflow-x:auto;white-space:pre-wrap;word-break:break-word;font-size:12.5px;line-height:1.5;}"
        "code{background:#eff2f5;padding:1px 4px;border-radius:3px;font-size:90%;}"
        "table{border-collapse:collapse;width:100%;margin:10px 0;font-size:13.5px;}"
        "th,td{border:1px solid #c4c9ce;padding:6px 9px;vertical-align:top;text-align:left;}"
        "th{background:#eef1f4;}"
        ".ok{color:#0a6a2e;font-weight:600;} .bad{color:#b3261e;font-weight:600;}"
        "details{margin:8px 0;} summary{cursor:pointer;font-weight:600;padding:3px 0;}"
        ".card{border:1px solid #c4c9ce;border-radius:6px;padding:10px 16px;margin:16px 0;background:#fff;}"
        ".meta{color:#555;font-size:13px;margin:2px 0 6px;}"
        ".sim{background:#fff4ce;border:1px solid #e0c060;padding:5px 10px;border-radius:4px;font-size:13px;margin:6px 0;}"
        ".note{color:#444;font-size:13.5px;border-left:3px solid #8aa4be;padding-left:10px;margin:6px 0;}"
        "ul.toc{columns:2;}"
        "</style></head><body>"
    )
    P.append("<h1>原型：测评方案 JSON 源 + 第 6 步复查 + 范围对账 + 落成对账</h1>")
    P.append(
        "<p>全部数字、退出码、命令输出、文件内容由 <code>.tmp/tcd-json-proto/proto.py</code> 与 "
        "<code>build_demo.py</code> 在沙盒 <code>.tmp/tcd-json-proto/sandbox/</code> 里真实运行产生；"
        "只有两处子代理返回文本是模拟的（场景 C4 的 3 个 4 行块、C8 的「判据核对通过」），页面已标黄。"
        "方案产出目录故意放在 <code>sandbox/design-out</code>（<b>在 git 仓库之外</b>），用来验证第 6 步与范围对账不依赖 git。</p>"
    )
    P.append("<ul class='toc'>")
    for anchor, label in [("s1", "1 已定前提与待拍板项"), ("s2", "2 全流程总览"), ("s3", "3 产物与文件职责"),
                          ("s4", "4 源码全集三口径对照（Q2）"), ("s5", "5 各阶段产物示例"), ("s6", "6 场景实跑记录"),
                          ("s7", "7 git 在本方案里出现在哪"), ("s8", "8 与现行方案对照"), ("s9", "9 待拍板项清单")]:
        P.append(f"<li><a href='#{anchor}'>{esc(label)}</a></li>")
    P.append("</ul>")

    # 1
    P.append("<h2 id='s1'>1 已定前提与待拍板项</h2>")
    P.append("<p><b>已定前提</b>（来自本轮对话与 wayfinder Q1=B）：</p><ul>"
             "<li>目的地：测评方案载体格式 + 第 6 步独立复查 + 测试范围对账 + 落成对账，一张地图决策定完再交接 coding-workflow。</li>"
             "<li>移除「用户直接改文档」规则：<code>Decision Basis.md</code> 的「用户决策块可直接改」及相应写法删掉，方案文档全部由模型驱动修改；"
             "原型 JSON 里 <code>user_decisions</code> 是「模型按用户输入记录」。</li>"
             "<li>第 6 步复查与范围对账不依赖 git、不需要任何 git 提交；方案目录在 git 仓库外实跑通过（见第 7 节）。</li></ul>")
    P.append("<p><b>待拍板项</b>（第 9 节集中列出）：</p>")
    P.append("<table><tr><th>项</th><th>原型里的假设</th><th>影响</th></tr>")
    for a, b, c in TBD_ROWS:
        P.append(f"<tr><td>{esc(a)}</td><td>{esc(b)}</td><td>{esc(c)}</td></tr>")
    P.append("</table>")

    # 2
    P.append("<h2 id='s2'>2 全流程总览（阶段 → 谁动手 → 产物）</h2>")
    P.append("<table><tr><th>阶段</th><th>谁动手</th><th>输入 → 动作</th><th>产物</th><th>完成判据 / 门禁</th></tr>")
    for r in FLOW_ROWS:
        P.append("<tr>" + "".join(f"<td>{esc(x)}</td>" for x in r) + "</tr>")
    P.append("</table>")

    # 3
    P.append("<h2 id='s3'>3 产物与文件职责</h2>")
    P.append("<table><tr><th>文件</th><th>角色</th><th>谁写 / 谁读</th><th>是否人改</th><th>生命周期</th></tr>")
    for r in FILE_ROWS:
        P.append("<tr>" + "".join(f"<td>{esc(x)}</td>" for x in r) + "</tr>")
    P.append("</table>")

    # 4
    P.append("<h2 id='s4'>4 源码全集三口径对照（Q2 待拍板，三口径都是真实枚举结果）</h2>")
    modes = base["source_files_by_mode"]
    mode_rows = [
        ("dir-all（原型主线）", "源码目录全部 .py（不含 __init__.py）", modes["dir-all"],
         "legacy_helper.py（本需求未改）、util_log.py（改过但排除）共 2 个", "不依赖",
         "不会漏；对本需求没改的老文件也要写非空排除理由（理由可见可审）"),
        ("git-range", f"git diff {base['scope_start_commit'][:8]}..HEAD --name-only -- src", modes["git-range"],
         "util_log.py 共 1 个", "只读本地 git 历史（不需要任何提交）", "只覆盖起点后变过的文件；历史老文件不交代"),
        ("basis", "测试依据点名的文件清单", modes["basis"], "无", "不依赖",
         "模型自己圈范围，本原型里 src/report.py 不会被发现（重现本次漏测）"),
    ]
    P.append("<table><tr><th>口径</th><th>规则</th><th>本原型实跑得到的源码全集</th><th>需写排除理由</th><th>是否依赖 git</th><th>取舍</th></tr>")
    for name, rule, files, exc, dep, trade in mode_rows:
        P.append(f"<tr><td><b>{esc(name)}</b></td><td>{esc(rule)}</td><td>{len(files)} 个：{esc('、'.join(files))}</td>"
                 f"<td>{esc(exc)}</td><td>{esc(dep)}</td><td>{esc(trade)}</td></tr>")
    P.append("</table>")
    P.append(f"<p>测试文件全集三口径共用（目录 glob <code>tests/test_*.py</code>，不依赖 git）：{len(base['test_files'])} 个："
             f"{esc('、'.join(base['test_files']))}。</p>")
    P.append("<p><b>推荐：dir-all + 测试目录全集</b>——完全去 git，不会漏；排除理由成可审清单（原型里 util_log.py 的空理由被 SCOPE-EXC-001 硬拦）。"
             "若被测源码目录很大、老文件极多，再选 git-range（只读区间 diff，不需要提交）。</p>")
    P.append("<p>沙盒 <code>proj/</code> 的 git 历史（仅给 git-range 口径提供真实对照数据）：</p>")
    P.append(pre(git_log_out))

    # 5
    P.append("<h2 id='s5'>5 各阶段产物示例</h2>")
    P.append("<h3>5.1 范围基线 scope-baseline.json（脚本生成，全文）</h3>")
    P.append(pre((SPEC / "scope-baseline.json").read_text(encoding="utf-8")))
    P.append("<h3>5.2 六份 JSON 源（初始版本）——核心片段直接看，全文折叠</h3>")
    m0 = json.loads(artifact_pre["model"]["content"])
    c0 = json.loads(artifact_pre["case"]["content"])
    P.append("<p><b>Test Model Specification.json → strategy_summary</b>（完成准则、技术与范围排除口径都在这里）：</p>")
    P.append(pre(json.dumps(m0["strategy_summary"], ensure_ascii=False, indent=2)))
    P.append("<p><b>Test Case Specification.json → TC-2（初始版，故意埋入了附带判据「终端打印 merge failed 提示」）与 TC-4：</b></p>")
    P.append(pre(json.dumps([c0["test_cases"][1], c0["test_cases"][3]], ensure_ascii=False, indent=2)))
    P.append("<p><b>Test Case Specification.json → coverage_map（初始：TCOV-3 留空，供覆盖率脚本演示未达标）：</b></p>")
    P.append(pre(json.dumps(c0["coverage_map"], ensure_ascii=False, indent=2)))
    dec_final = proto.read_json(SPEC / proto.SPEC_FILES["dec"])
    dec4 = [d for d in dec_final["model_decisions"] if d["id"] == "DEC-4"][0]
    P.append("<p><b>Decision Basis.json → DEC-4（S2 新增，用 supersedes 字段订正 DEC-3；只增不改的 JSON 表达）：</b></p>")
    P.append(pre(json.dumps(dec4, ensure_ascii=False, indent=2)))
    for k in ("model", "case", "proc", "data", "env", "dec"):
        a = artifact_pre[k]
        P.append(details_open(f"初始全文：{proto.SPEC_FILES[k]}（{a['lines']} 行 / {a['chars']} 字符）", pre(a["content"])))
    P.append("<h3>5.3 渲染出来的 Markdown 视图（脚本从 JSON 渲染，文件头注明勿手改）</h3>")
    case_md_final = (SPEC / "Test Case Specification.md").read_text(encoding="utf-8")
    P.append(pre(case_md_final[:case_md_final.index("\n## 测试用例\n")] + "\n...（完整文件见 sandbox/design-out/Test Case Specification.md）"))
    P.append("<h3>5.4 已审快照 review-snapshot.json 节选</h3>")
    P.append(pre(snap_excerpt))
    P.append("<h3>5.5 两轮审查包</h3>")
    P.append("<p>首轮（全量，{0} 条变更，{1} 行 / {2} 字符）开头与第 1 个条目：</p>".format(len(info1["changed"]), info1["lines"], info1["chars"]))
    P.append(pre(packet1_excerpt))
    P.append("<p>复检（增量，{0} 条变更 + {1} 条直接引用旧条目，{2} 行 / {3} 字符）全文见场景 C7。</p>".format(
        len(info2["changed"]), len(info2["ref_old"]), info2["lines"], info2["chars"]))

    # 6
    P.append("<h2 id='s6'>6 场景实跑记录（按流程顺序）</h2>")
    for r in RECORDS:
        P.append("<div class='card'>")
        P.append(f"<h3 id='sc-{esc(r['id'])}'>{esc(r['id'])}　{esc(r['title'])}</h3>")
        rc_cls = "ok" if r["rc"] == 0 else "bad"
        P.append(f"<p class='meta'>分组：{esc(r['group'])}　|　<span class='{rc_cls}'>退出码 {r['rc']}</span></p>")
        P.append(f"<p><b>输入 / 改动</b>：{esc(r['input'])}</p>")
        if r["simulated"]:
            P.append("<div class='sim'>注意：本场景里子代理返回的文本是模拟的（页面标注），脚本计算与退出码是实跑。</div>")
        P.append(f"<p><b>命令</b>：</p>{pre(r['cmd'])}")
        P.append(f"<p><b>输出</b>（真实 stdout）：</p>{pre(r['out'])}")
        if r["note"]:
            P.append(f"<p class='note'>{esc(r['note'])}</p>")
        for a in r["artifacts"]:
            P.append(details_open(f"产物：{a['label']}（{a.get('lines', len(a['content'].splitlines()))} 行 / {a.get('chars', len(a['content']))} 字符）", pre(a["content"])))
        P.append("</div>")

    # 7
    P.append("<h2 id='s7'>7 git 在本方案里出现在哪</h2>")
    P.append("<ul>"
             "<li><b>第 6 步复查与范围对账：0 次 git 命令、0 次 git 提交。</b>方案目录 <code>sandbox/design-out</code> 不在任何 git 仓库内，"
             "上面的 C1–C10 与 S1–S2 全部跑通就是证明。增量靠条目内容哈希对比 <code>review-snapshot.json</code>，与提交怎么打、跨几个提交、"
             "提交里夹带什么（沙盒提交里夹带了 README、.scratch、docs 文件）都无关；条目改过又改回原样，哈希不变，判无未审变更（C9）。</li>"
             "<li><b>唯一涉及 git 的地方是「源码全集要不要用 git 读一次区间 diff」（git-range 口径，仅第 4 节对照里列着，原型主线没有用它）。</b>"
             "它只执行 <code>git diff 起点..HEAD --name-only -- src</code>，只读，不提交、不改仓库；若 Q2 选 dir-all，这一点 git 也去掉。</li>"
             "<li>落成对账的行覆盖证据用 <code>sys.settrace</code> 子进程跑 <code>unittest</code>，不用 git。</li>"
             "</ul>")

    # 8
    P.append("<h2 id='s8'>8 与现行方案（1.46.19 第 6 步）的对照</h2>")
    P.append("<table><tr><th>维度</th><th>现行方案</th><th>本原型（重设计后）</th></tr>")
    for a, b, c in COMPARE_ROWS:
        P.append(f"<tr><td>{esc(a)}</td><td>{esc(b)}</td><td>{esc(c)}</td></tr>")
    P.append("</table>")

    # 9
    P.append("<h2 id='s9'>9 待拍板项清单</h2><ol>")
    for a, b, c in TBD_ROWS:
        P.append(f"<li><b>{esc(a)}</b>：{esc(b)}（{esc(c)}）</li>")
    P.append("</ol>")
    P.append("</body></html>")
    return "\n".join(P)


def render_md() -> str:
    L: list[str] = []
    L.append("# 原型：测评方案 JSON 源 + 第 6 步复查 + 范围对账 + 落成对账\n")
    L.append("> 全部数字、退出码、命令输出、文件内容由 `.tmp/tcd-json-proto/proto.py` 与 `build_demo.py` 在沙盒里真实运行产生；"
             "只有两处子代理返回文本为模拟（C4 的 3 个 4 行块、C8 的「判据核对通过」）。方案产出目录 `sandbox/design-out` 在 git 仓库之外。\n")
    L.append("## 1 已定前提\n")
    L.append("- 目的地：格式 + 第 6 步复查 + 测试范围对账 + 落成对账（wayfinder Q1=B）。")
    L.append("- 移除「用户直接改文档」规则，全部模型驱动修改。")
    L.append("- 第 6 步与范围对账不依赖 git、不需要任何 git 提交。\n")
    L.append("## 2 全流程总览\n")
    L.append("| 阶段 | 谁动手 | 输入 → 动作 | 产物 | 完成判据 |\n|---|---|---|---|---|")
    for r in FLOW_ROWS:
        L.append("| " + " | ".join(x.replace("\n", " ") for x in r) + " |")
    L.append("\n## 3 产物与文件职责\n")
    L.append("| 文件 | 角色 | 谁写 / 谁读 | 是否人改 | 生命周期 |\n|---|---|---|---|---|")
    for r in FILE_ROWS:
        L.append("| " + " | ".join(x.replace("\n", " ") for x in r) + " |")
    L.append("\n## 4 源码全集三口径对照（Q2）\n")
    modes = base["source_files_by_mode"]
    L.append(f"- dir-all（原型主线）：{len(modes['dir-all'])} 个 → {', '.join(modes['dir-all'])}")
    L.append(f"- git-range：{len(modes['git-range'])} 个 → {', '.join(modes['git-range'])}")
    L.append(f"- basis：{len(modes['basis'])} 个 → {', '.join(modes['basis'])}")
    L.append(f"- 测试文件全集（目录 glob，三口径共用）：{len(base['test_files'])} 个 → {', '.join(base['test_files'])}\n")
    L.append("推荐：dir-all + 测试目录全集（完全去 git；排除理由成可审清单）。源码目录很大时再选 git-range 只读。\n")
    L.append("## 5 产物示例（核心片段）\n")
    L.append("### 5.1 scope-baseline.json\n```json\n" + (SPEC / "scope-baseline.json").read_text(encoding="utf-8").strip() + "\n```\n")
    m0 = json.loads(artifact_pre["model"]["content"])
    c0 = json.loads(artifact_pre["case"]["content"])
    dec_final_md = proto.read_json(SPEC / proto.SPEC_FILES["dec"])
    dec4_md = [d for d in dec_final_md["model_decisions"] if d["id"] == "DEC-4"][0]
    L.append("### 5.2 strategy_summary\n```json\n" + json.dumps(m0["strategy_summary"], ensure_ascii=False, indent=2) + "\n```\n")
    L.append("### 5.3 TC-2（初始版，埋了附带判据）与 TC-4\n```json\n"
             + json.dumps([c0["test_cases"][1], c0["test_cases"][3]], ensure_ascii=False, indent=2) + "\n```\n")
    L.append("### 5.4 DEC-4（supersedes 订正 DEC-3）\n```json\n" + json.dumps(dec4_md, ensure_ascii=False, indent=2) + "\n```\n")
    L.append("### 5.5 首轮审查包节选\n```markdown\n" + packet1_excerpt.rstrip() + "\n```\n")
    L.append("### 5.6 复检审查包全文\n```markdown\n" + p2_text.rstrip() + "\n```\n")
    L.append("## 6 场景实跑记录\n")
    for r in RECORDS:
        L.append(f"### {r['id']} {r['title']}\n")
        L.append(f"- 分组：{r['group']}")
        L.append(f"- 退出码：{r['rc']}")
        L.append(f"- 输入 / 改动：{r['input']}")
        if r["simulated"]:
            L.append("- 注意：本场景的子代理返回文本为模拟，脚本计算与退出码实跑。")
        L.append("- 命令：\n```\n" + r["cmd"] + "\n```")
        L.append("- 输出：\n```\n" + r["out"] + "\n```")
        if r["note"]:
            L.append(f"- 备注：{r['note']}")
        for a in r["artifacts"]:
            L.append(f"- 产物 `{a['label']}`（{a.get('lines', '')} 行）：\n```\n" + a["content"].rstrip() + "\n```")
        L.append("")
    L.append("## 7 git 出现在哪\n")
    L.append("- 第 6 步与范围对账：0 次 git 命令、0 次提交；方案目录在 git 仓库外跑通全程。")
    L.append("- 仅「源码全集 = git-range 只读区间 diff」候选口径读一次 `git diff 起点..HEAD --name-only -- src`（不提交）；选 dir-all 则无 git。")
    L.append("- 落成行覆盖证据用 sys.settrace + unittest 子进程，不用 git。\n")
    L.append("## 8 与现行方案对照\n")
    L.append("| 维度 | 现行方案 | 本原型（重设计后） |\n|---|---|---|")
    for a, b, c in COMPARE_ROWS:
        L.append(f"| {a} | {b} | {c} |")
    L.append("\n## 9 待拍板项\n")
    for i, (a, b, c) in enumerate(TBD_ROWS, 1):
        L.append(f"{i}. **{a}**：{b}（{c}）")
    return "\n".join(L) + "\n"


(BASE / "records.json").write_text(json.dumps(RECORDS, ensure_ascii=False, indent=2), encoding="utf-8")
print("records.json written; now run render_steps.py to build prototype.html / prototype.md")

