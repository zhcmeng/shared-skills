# -*- coding: utf-8 -*-
"""阶段 4 脚本批（TP-5、TP-6）共用的夹具与断言。

DATA-22 至 DATA-32 由这里按测试数据需求原样提供，用例运行时在各自的临时
工作目录里铺开。通用命令定位、临时目录与路径规范化复用
test_prepare_local.py 里的工具函数。
"""

import os
import re
import shutil
from pathlib import Path

import test_prepare_local as base

REPO = base.REPO
SKILL_ROOT = base.SKILL_ROOT
EXPLANATION = base.EXPLANATION

bash = base.bash
git = base.git
skill_up = base.skill_up
run_cmd = base.run_cmd
env_with = base.env_with
norm_path = base.norm_path
usage_relpath = base.usage_relpath
call_script = base.call_script
real_temp_base = base.real_temp_base
scratch = base.scratch
write_text = base.write_text
write_bytes = base.write_bytes
copy_worktree = base.copy_worktree
local_yaml_files = base.local_yaml_files
assert_no_placeholder = base.assert_no_placeholder

# DATA-22：评测配置文件副本，含四条 @USERPROFILE@ 技能路径。
DATA22 = (
    "schema_version: v1alpha1\n"
    "\n"
    "environment:\n"
    "  type: none\n"
    "  agent_home: temporary\n"
    "\n"
    "skills:\n"
    "  - source: local_path\n"
    '    path: "../plugin/skills/requirements-doc"\n'
    "  - source: local_path\n"
    '    path: "../plugin/skills/nonfunctional-requirements"\n'
    "  - source: local_path\n"
    '    path: "../plugin/skills/architecture-design"\n'
    "  - source: local_path\n"
    '    path: "../plugin/skills/high-level-design"\n'
    "  - source: local_path\n"
    '    path: "../plugin/skills/detailed-design"\n'
    "  - source: local_path\n"
    '    path: "../plugin/skills/language-idioms"\n'
    "  - source: local_path\n"
    '    path: "@USERPROFILE@/.claude/plugins/cache/mattpocock/mattpocock-skills/1.3.2/skills/engineering/wayfinder"\n'
    "  - source: local_path\n"
    '    path: "@USERPROFILE@/.claude/plugins/cache/superpowers-dev/superpowers/7.0.2/skills/brainstorming"\n'
    "  - source: local_path\n"
    '    path: "@USERPROFILE@/.claude/plugins/cache/superpowers-dev/superpowers/7.0.2/skills/writing-plans"\n'
    "  - source: local_path\n"
    '    path: "@USERPROFILE@/.claude/plugins/cache/superpowers-dev/superpowers/7.0.2/skills/executing-plans"\n'
    "\n"
    "engine:\n"
    "  name: claude_code\n"
    "  model:\n"
    "    provider: anthropic\n"
    "    name: sonnet\n"
    "\n"
    "cases:\n"
    "  files:\n"
    "    - coding-workflow-rules/cases/tp01-01-TC-1-enter_design_when_both_ready.yaml\n"
    "  defaults:\n"
    "    timeout_seconds: 1800\n"
    "    expect:\n"
    "      exit_code: 0\n"
    "  parallelism: 36\n"
    "\n"
    "report:\n"
    "  formats: [json, html]\n"
    "  artifacts: [transcript]\n"
    "\n"
    "benchmark:\n"
    "  enabled: false\n"
)

# DATA-24：与 DATA-22 相同，仅 brainstorming 一条改为不存在的技能目录。
DATA24 = DATA22.replace(
    '    path: "@USERPROFILE@/.claude/plugins/cache/superpowers-dev/superpowers/7.0.2/skills/brainstorming"\n',
    '    path: "@USERPROFILE@/.claude/plugins/cache/superpowers-dev/superpowers/7.0.2/skills/nonexistent"\n',
)
assert DATA24 != DATA22, "DATA-24 替换没有生效"

# DATA-25：不含占位符的配置片段。
DATA25 = (
    "schema_version: v1alpha1\n"
    "\n"
    "skills:\n"
    "  - source: local_path\n"
    '    path: "../no/such/dir"\n'
)

# DATA-26：四条 path 值写法各不相同的配置片段。
DATA26 = (
    "schema_version: v1alpha1\n"
    "\n"
    "skills:\n"
    "  - source: local_path\n"
    '    path: "@USERPROFILE@/.claude/plugins/cache/mattpocock/mattpocock-skills/1.3.2/skills/engineering/wayfinder"\n'
    "  - source: local_path\n"
    "    path: @USERPROFILE@/.claude/plugins/cache/superpowers-dev/superpowers/7.0.2/skills/brainstorming\n"
    "  - source: local_path\n"
    "    path: @USERPROFILE@/.claude/plugins/cache/superpowers-dev/superpowers/7.0.2/skills/writing-plans  # 行尾注释\n"
    '  - path: "@USERPROFILE@/.claude/plugins/cache/superpowers-dev/superpowers/7.0.2/skills/executing-plans"\n'
)

# DATA-27：一条占位符路径指向不存在的技能目录，文件末尾不加换行符。
DATA27 = (
    "schema_version: v1alpha1\n"
    "\n"
    "skills:\n"
    "  - source: local_path\n"
    '    path: "@USERPROFILE@/.claude/plugins/cache/superpowers-dev/superpowers/7.0.2/skills/nonexistent"'
)

# DATA-28：全文 CRLF 的配置片段。
DATA28 = (
    "skills:\r\n"
    "  - source: local_path\r\n"
    '    path: "@USERPROFILE@/.claude/plugins/cache/mattpocock/mattpocock-skills/1.3.2/skills/engineering/wayfinder"\r\n'
)

# DATA-23：假用户目录树里的四条技能相对路径。
SKILL_REL_PATHS = (
    ".claude/plugins/cache/mattpocock/mattpocock-skills/1.3.2/skills/engineering/wayfinder",
    ".claude/plugins/cache/superpowers-dev/superpowers/7.0.2/skills/brainstorming",
    ".claude/plugins/cache/superpowers-dev/superpowers/7.0.2/skills/writing-plans",
    ".claude/plugins/cache/superpowers-dev/superpowers/7.0.2/skills/executing-plans",
)

# 给 DATA-24 选的文件名与它派生的目标名；DATA-31 用同一目标名。
MISSING_CFG_NAME = "missing.yaml"
MISSING_TARGET_NAME = "missing.local.yaml"


def write_data23(root):
    """DATA-23：四棵技能目录，每份 SKILL.md 一行 # skill。"""
    root = Path(root)
    for rel in SKILL_REL_PATHS:
        base.write_text(root / rel / "SKILL.md", "# skill\n")


def expected_skill_paths(root_norm):
    return [root_norm + "/" + rel for rel in SKILL_REL_PATHS]


def assert_expected_skill_paths(data, root_norm):
    for path in expected_skill_paths(root_norm):
        assert path in data, "缺少替换后的技能路径 %s" % path


def assert_absolute_skill_paths(data, root_norm):
    paths = expected_skill_paths(root_norm)
    for path in paths:
        assert path in data, "缺少替换后的技能路径 %s" % path
        assert re.match(r"^[A-Za-z]:/", path), "技能路径不是绝对路径：%s" % path


def write_data29(directory):
    """DATA-29：同目录三份与 DATA-22 内容相同的副本。"""
    directory = Path(directory)
    for name in ("x.yaml", "x.yml", "plain"):
        base.write_text(directory / name, DATA22)


def write_data30(directory):
    """DATA-30：x.local.yaml 与 x.yaml，内容都是一行 skills:。"""
    directory = Path(directory)
    for name in ("x.local.yaml", "x.yaml"):
        base.write_text(directory / name, "skills:\n")


def write_data31(path):
    """DATA-31：与 DATA-24 派生的目标同名的本地配置文件。"""
    base.write_text(path, "旧内容标记\n")


def write_data32(directory):
    """DATA-32：x.yaml 与同名目录 x.local.yaml。"""
    directory = Path(directory)
    base.write_text(directory / "x.yaml", "skills:\n")
    (directory / "x.local.yaml").mkdir(parents=True, exist_ok=True)


def copy_data23(src, dst):
    shutil.copytree(str(src), str(dst))


def run_suite(tests, argv):
    """按 test_prepare_local.py 的输出格式逐条跑用例。"""
    import sys
    import traceback

    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
        sys.stderr.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass

    filters = set(argv[1:])
    picked = [
        item for item in tests
        if not filters or item[0] in filters or item[1] in filters
    ]
    if filters and not picked:
        print("没有匹配的用例：%s" % " ".join(sorted(filters)))
        return 1

    bad = 0
    for tid, name, func in picked:
        try:
            func()
        except Exception as exc:
            bad += 1
            print("[失败] %s %s" % (tid, name))
            tb = traceback.format_exc().strip().splitlines()
            for line in tb[-6:]:
                print("       %s" % line)
            if not isinstance(exc, AssertionError):
                print("       %s: %s" % (type(exc).__name__, exc))
        else:
            print("[通过] %s %s" % (tid, name))

    print()
    if bad:
        print("%d 例没过" % bad)
        return 1
    print("全部通过（%d 例）" % len(picked))
    return 0
