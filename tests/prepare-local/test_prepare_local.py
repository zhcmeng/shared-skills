#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""准备脚本迁入技能后的脚本批测试（TP-5、TP-6、TP-7）。

    python tests/prepare-local/test_prepare_local.py
    bash tests/run.sh prepare-local

一条用例一个测试函数，函数名照测试用例规格说明里的英文名。每条用例在系统临时
目录下自建独立的测试目录，跑完删除；仓库工作树只读，需要生成或提交基线的都在
临时副本里做。TP-5、TP-6、TP-7 三条规程的用例互不依赖。
"""

import json
import os
import re
import shutil
import stat
import subprocess
import sys
import tempfile
import traceback
from contextlib import contextmanager
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
SKILL_ROOT = REPO / "plugin" / "skills" / "test-case-design"
EXPLANATION = SKILL_ROOT / "references" / "评测方案" / "skill-up" / "方案说明.md"

# DATA-10：带四条占位符路径的配置，8 行，UTF-8，LF，末行有换行。
DATA10 = (
    "skill_alpha:\n"
    '  path: "@USERPROFILE@/skills/alpha"\n'
    "skill_beta:\n"
    '  path: "@USERPROFILE@/skills/beta"\n'
    "skill_gamma:\n"
    '  path: "@USERPROFILE@/skills/gamma"\n'
    "skill_delta:\n"
    '  path: "@USERPROFILE@/skills/delta"\n'
)

# DATA-11：四种 path 行写法。
DATA11 = (
    "skills:\n"
    '  - path: "@USERPROFILE@/skills/alpha"\n'
    "  - path: @USERPROFILE@/skills/beta\n"
    "  - path: @USERPROFILE@/skills/gamma # 行尾注释\n"
    '  path: "@USERPROFILE@/skills/delta"\n'
)

# DATA-12：不含占位符。
DATA12 = "skills:\n  - path: skills/alpha\n"

# DATA-13：一条目录不存在、一条目录里没有 SKILL.md。
DATA13 = (
    "skills:\n"
    '  - path: "@USERPROFILE@/skills/no-such-dir"\n'
    '  - path: "@USERPROFILE@/skills/empty-dir"\n'
)

# DATA-14：另一份含缺失路径的配置。
DATA14 = 'skills:\n  - path: "@USERPROFILE@/skills/no-such-dir-2"\n'

# DATA-15：替换后不是绝对路径。
DATA15 = 'skills:\n  - path: "foo/@USERPROFILE@"\n'

# DATA-21：8 行，末行指向缺失技能路径，末尾没有换行符。
DATA21 = (
    "skill_alpha:\n"
    '  path: "@USERPROFILE@/skills/alpha"\n'
    "skill_beta:\n"
    '  path: "@USERPROFILE@/skills/beta"\n'
    "skill_gamma:\n"
    '  path: "@USERPROFILE@/skills/gamma"\n'
    "skill_delta:\n"
    '  - path: "@USERPROFILE@/skills/no-such-dir-2"'
)


# ---------------------------------------------------------------- 外部工具定位

def _under_system_stub(path):
    low = str(path).lower().replace("\\", "/")
    return "/windows/system32/" in low or "/windowsapps/" in low


def _find_tool(name, extra=()):
    candidates = []
    found = shutil.which(name)
    if found:
        candidates.append(found)
    candidates.extend(extra)
    for c in candidates:
        if not c:
            continue
        if name == "bash" and _under_system_stub(c):
            continue
        if Path(c).is_file():
            return c
    raise RuntimeError("找不到可用的 %s" % name)


def bash():
    pf = os.environ.get("ProgramFiles", r"C:\Program Files")
    return _find_tool(
        "bash",
        extra=[
            str(Path(pf) / "Git" / "usr" / "bin" / "bash.exe"),
            str(Path(pf) / "Git" / "bin" / "bash.exe"),
        ],
    )


def git():
    pf = os.environ.get("ProgramFiles", r"C:\Program Files")
    return _find_tool(
        "git",
        extra=[
            str(Path(pf) / "Git" / "cmd" / "git.exe"),
            str(Path(pf) / "Git" / "ucrt64" / "bin" / "git.exe"),
            str(Path(pf) / "Git" / "bin" / "git.exe"),
        ],
    )


def skill_up():
    home = os.environ.get("USERPROFILE") or os.environ.get("HOME") or str(Path.home())
    return _find_tool(
        "skill-up",
        extra=[
            str(Path(home) / ".local" / "bin" / "skill-up.exe"),
            str(Path(home) / ".local" / "bin" / "skill-up"),
        ],
    )


# ---------------------------------------------------------------- 命令与路径

def run_cmd(args, cwd=None, env=None):
    p = subprocess.run(
        [str(a) for a in args],
        cwd=str(cwd) if cwd is not None else None,
        env=env,
        capture_output=True,
    )
    return (
        p.returncode,
        p.stdout.decode("utf-8", errors="replace"),
        p.stderr.decode("utf-8", errors="replace"),
    )


def env_with(**updates):
    env = os.environ.copy()
    for key, value in updates.items():
        env[key] = value
    return env


def norm_path(path):
    """按准备脚本的规则把路径写成规范化形式：正斜杠、大写盘符、去尾斜杠。"""
    s = str(path).replace("\\", "/")
    m = re.match(r"^/([A-Za-z])/(.*)$", s)
    if m:
        s = m.group(1).upper() + ":/" + m.group(2)
    while len(s) > 1 and s.endswith("/"):
        s = s[:-1]
    if re.fullmatch(r"[A-Za-z]:", s):
        s += "/"
    return s


def usage_relpath():
    """从《方案说明.md》第 16 行读出从技能根算的脚本相对路径。"""
    lines = EXPLANATION.read_text(encoding="utf-8").splitlines()
    assert len(lines) >= 16, "《方案说明.md》不足 16 行"
    line = lines[15]
    m = re.search(r"bash\s+(\S*prepare-local\.sh)\s+<[^>]+>", line)
    assert m, "《方案说明.md》第 16 行找不到 bash 加脚本相对路径的用法：%r" % line
    return m.group(1)


def call_script(script_arg, args, cwd=SKILL_ROOT, env=None):
    """以 bash 调用脚本：script_arg 是相对路径或绝对路径，args 是脚本参数。"""
    return run_cmd([bash(), script_arg] + list(args), cwd=cwd, env=env)


_REAL_TEMP = None


def real_temp_base():
    """系统临时目录的规范化形式，避开 Windows 8.3 短名带来的两种写法。"""
    global _REAL_TEMP
    if _REAL_TEMP is None:
        rc, out, err = run_cmd([bash(), "-c", "cd /tmp && pwd -P"])
        assert rc == 0 and out.strip(), "取系统临时目录失败：%r %r" % (out, err)
        _REAL_TEMP = norm_path(out.strip().splitlines()[-1])
    return _REAL_TEMP


def _rmtree(path):
    path = Path(path)
    if not path.exists():
        return
    for root, dirs, files in os.walk(path):
        for name in dirs + files:
            try:
                os.chmod(os.path.join(root, name), stat.S_IWRITE)
            except OSError:
                pass
    shutil.rmtree(path, ignore_errors=True)


@contextmanager
def scratch():
    """ENV-10：系统临时目录下的一条用例独立临时测试目录，跑完删除。"""
    path = Path(tempfile.mkdtemp(prefix="prepare-local-", dir=real_temp_base()))
    try:
        yield path
    finally:
        _rmtree(path)


def write_text(path, text):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(text.encode("utf-8"))


def write_bytes(path, data):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(data)


def write_data9(root):
    """DATA-9：临时用户根目录树。"""
    root = Path(root)
    for name in ("alpha", "beta", "gamma", "delta"):
        p = root / "skills" / name / "SKILL.md"
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_bytes("示例技能\n".encode("utf-8"))
    (root / "skills" / "empty-dir").mkdir(parents=True, exist_ok=True)


def copy_worktree(dst):
    """ENV-11：把仓库工作树里受版本管理的与未忽略的文件整体复制到副本。"""
    p = subprocess.run(
        [
            git(),
            "-C",
            str(REPO),
            "ls-files",
            "--cached",
            "--others",
            "--exclude-standard",
            "-z",
        ],
        capture_output=True,
    )
    assert p.returncode == 0, p.stderr.decode("utf-8", errors="replace")
    dst = Path(dst)
    dst.mkdir(parents=True, exist_ok=True)
    for raw in p.stdout.split(b"\0"):
        if not raw:
            continue
        rel = raw.decode("utf-8")
        src_file = REPO / rel
        if not src_file.is_file():
            continue
        target = dst / rel
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(src_file, target)


def local_yaml_files(root):
    return sorted(p for p in Path(root).rglob("*.local.yaml"))


def disabled_modules():
    text = (REPO / "checks" / "verify.sh").read_text(encoding="utf-8")
    m = re.search(r"declare -A disabled_modules=\((.*?)\)", text, re.S)
    assert m, "checks/verify.sh 里找不到 disabled_modules 名单"
    return set(re.findall(r"\[([^\]]+)\]=1", m.group(1)))


def script_args(tmp, *names):
    return [norm_path(Path(tmp) / n) for n in names]


def assert_no_placeholder(path):
    data = Path(path).read_text(encoding="utf-8")
    assert "@USERPROFILE@" not in data, "%s 里仍有占位符" % path
    return data


def assert_skill_paths(data, root_norm):
    for name in ("alpha", "beta", "gamma", "delta"):
        expected = "%s/skills/%s" % (root_norm, name)
        assert expected in data, "缺少替换后的技能路径 %s" % expected


# ---------------------------------------------------------------- TP-5 迁移交付面

def script_location_usage_hint():
    rel = usage_relpath()
    script = SKILL_ROOT / rel
    assert script.is_file(), "脚本不是普通文件：%s" % script
    assert os.access(script, os.R_OK), "脚本不可读：%s" % script

    git_rel = script.relative_to(REPO).as_posix()
    rc, out, err = run_cmd([git(), "-C", str(REPO), "ls-files", "-s", "--", git_rel])
    assert rc == 0, (out, err)
    lines = [l for l in out.splitlines() if l.strip()]
    assert lines and lines[0].startswith("100644 "), out

    rc, out, err = call_script(rel, [], cwd=SKILL_ROOT)
    assert rc == 2, "无参数退出码应为 2，实际 %s" % rc
    assert out == "", "无参数时 stdout 应为空：%r" % out
    nonempty = [l for l in err.splitlines() if l.strip()]
    assert nonempty, "无参数时 stderr 为空"
    usage = nonempty[0]
    assert usage.startswith("用法: bash "), usage
    rest = usage[len("用法: bash "):]
    first_token = rest.split()[0]
    assert first_token == rel, "用法行里的脚本路径 %r 与相对路径 %r 不同" % (first_token, rel)
    assert re.search(r"<\S+>\s+\[\s*<\S+\s+\.\.\.\s*\]", rest), (
        "用法行没写明参数是一份或多份评测配置：%r" % usage
    )


def old_path_gone_references_migrated():
    rel = usage_relpath()
    old = "evals/prepare-local.sh"
    assert not (REPO / "evals" / "prepare-local.sh").exists(), "旧路径脚本还在"

    rc, out, err = run_cmd([git(), "-C", str(REPO), "grep", "-nF", old])
    assert rc == 0, (out, err)
    hits = [l for l in out.splitlines() if l.strip()]
    assert hits, "git grep 没有命中迁移记录"
    for line in hits:
        path_part = line.split(":", 1)[0]
        assert path_part.startswith(".scratch/eval-skill-path-portable/"), (
            "旧路径引用出现在迁移记录之外：%s" % line
        )

    six = [
        "evals/coding-workflow-rules/eval.yaml",
        "evals/coding-workflow-rules/test-case-design/Implementation Specification.md",
        "evals/coding-workflow-rules/test-case-design/Test Case Specification.md",
        "evals/coding-workflow-rules/test-case-design/Test Model Specification.md",
        ".scratch/eval-skill-path-portable/stages/stage-design-3.md",
        ".scratch/eval-skill-path-portable/stages/stage-plan-3.md",
    ]
    for relfile in six:
        text = (REPO / relfile).read_text(encoding="utf-8")
        assert rel in text, "%s 里没有出现新相对路径 %s" % (relfile, rel)
        assert old not in text, "%s 里仍出现旧路径 %s" % (relfile, old)
        if relfile.endswith("eval.yaml"):
            comment_lines = [
                l for l in text.splitlines()
                if l.lstrip().startswith("#") and "prepare-local" in l
            ]
            assert comment_lines, "评测配置的注释没有提到准备脚本路径"
            assert any(rel in l for l in comment_lines), comment_lines

    tp = REPO / "evals/coding-workflow-rules/test-case-design/Test Procedure Specification.md"
    tp_text = tp.read_text(encoding="utf-8")
    assert old not in tp_text, "Test Procedure Specification.md 里仍出现旧路径"
    assert "test-case-design 技能根目录" in tp_text
    assert any("准备脚本" in l and "技能根目录" in l for l in tp_text.splitlines())


def explanation_doc_new_usage():
    rel = usage_relpath()
    assert (SKILL_ROOT / rel).is_file(), "方案说明写的相对路径在技能根下找不到脚本"
    text = EXPLANATION.read_text(encoding="utf-8")
    assert rel in text, "方案说明里没有写脚本在技能内的相对路径"
    assert "技能根目录" in text
    cmd_lines = [l for l in text.splitlines() if ("bash " + rel) in l]
    assert cmd_lines, "方案说明里没有写 bash 加相对路径的调用命令"
    assert any("技能根目录" in l for l in cmd_lines), "调用命令没写明在技能根目录执行"
    assert any(
        re.search(
            r"bash\s+" + re.escape(rel) + r"\s+<\S+>\s+\[\s*<\S+\s+\.\.\.\s*\]", l
        )
        for l in cmd_lines
    ), "调用命令没写明参数是一份或多份评测配置"
    assert "使用方提供" not in text, "方案说明里仍出现「使用方提供」的旧说法"
    assert "本技能内" in text
    assert "<配置名>.local.yaml" in text
    assert "同目录" in text
    assert "不入库" in text


def version_numbers_consistent():
    plugin = json.loads(
        (REPO / "plugin" / ".claude-plugin" / "plugin.json").read_text(encoding="utf-8")
    )
    market = json.loads(
        (REPO / ".claude-plugin" / "marketplace.json").read_text(encoding="utf-8")
    )
    plugin_version = plugin.get("version")
    market_version = market["plugins"][0].get("version")
    assert plugin_version and isinstance(plugin_version, str)
    assert plugin_version == market_version, (
        "两处版本号不一致：plugin.json=%r marketplace.json=%r"
        % (plugin_version, market_version)
    )


def placeholder_config_validates():
    rc, out, err = run_cmd(
        [skill_up(), "validate", "evals/coding-workflow-rules/eval.yaml"], cwd=REPO
    )
    assert rc == 0, (out, err)
    assert "valid" in out, "校验输出里没有 valid：%r %r" % (out, err)


def full_repo_verify_passes():
    rc, out, err = run_cmd([bash(), "checks/verify.sh", ".sh", "--list"], cwd=REPO)
    assert rc == 0, (out, err)
    listed = [l.strip() for l in out.splitlines() if l.strip()]
    all_mods = {p.name for p in (REPO / "checks" / "verify.d").glob("*.sh")}
    expected = all_mods - disabled_modules()
    missing = sorted(expected - set(listed))
    assert not missing, "--list 漏了保留模块：%s" % missing
    extra = sorted(set(listed) - all_mods)
    assert not extra, "--list 列出了 verify.d 里没有的模块：%s" % extra

    rc, out, err = run_cmd([bash(), "checks/verify.sh", ".sh"], cwd=REPO)
    assert rc == 0, "全量检查退出码 %s\n%s\n%s" % (rc, out[-2000:], err[-2000:])
    assert "FAIL" not in out and "FAIL" not in err, "全量检查输出里出现 FAIL"


# ---------------------------------------------------------------- TP-6 调用目录与端到端

def root_invocation_generate_validate():
    rel = usage_relpath()
    with scratch() as tmp:
        copy = tmp / "copy"
        copy_worktree(copy)
        copy_skill = copy / "plugin" / "skills" / "test-case-design"
        cfg = copy / "evals" / "coding-workflow-rules" / "eval.yaml"
        local = cfg.with_name("eval.local.yaml")
        original_bytes = cfg.read_bytes()
        orig_text = original_bytes.decode("utf-8")
        cfg_rel = os.path.relpath(cfg, copy_skill).replace("\\", "/")
        expected_line = "已生成 " + norm_path(cfg.parent) + "/" + local.name

        for arg in (cfg_rel, norm_path(cfg)):
            rc, out, err = call_script(rel, [arg], cwd=copy_skill)
            assert rc == 0, "参数 %r 退出码 %s：%s %s" % (arg, rc, out, err)
            assert expected_line in out.splitlines(), (
                "参数 %r 的 stdout 缺少 %r：%r" % (arg, expected_line, out)
            )

        assert local.is_file(), "本地配置没有生成"
        local_text = local.read_text(encoding="utf-8")
        assert "@USERPROFILE@" not in local_text, "生成的本地配置仍有占位符残留"
        user_dir = norm_path(os.environ.get("USERPROFILE", ""))
        assert user_dir and re.match(r"^[A-Za-z]:/", user_dir), (
            "本机用户目录不是绝对路径：%r" % user_dir
        )
        expected_paths = []
        for line in orig_text.splitlines():
            if "@USERPROFILE@" not in line or "path:" not in line:
                continue
            m = re.search(r'path:\s*"?([^"\n]+)"?', line)
            if m and "@USERPROFILE@" in m.group(1):
                expected_paths.append(m.group(1).strip().replace("@USERPROFILE@", user_dir))
        assert len(expected_paths) == 4, "原配置里应有四条带占位符的技能路径：%r" % expected_paths
        for p in expected_paths:
            assert p.startswith(user_dir + "/"), "技能路径不以本机用户目录开头：%s" % p
            assert re.match(r"^[A-Za-z]:/", p), "技能路径不是绝对路径：%s" % p
            assert p in local_text, "生成的本地配置里缺少 %s" % p

        rc, out, err = run_cmd([skill_up(), "validate", str(local)], cwd=copy)
        assert rc == 0, (out, err)
        assert "valid" in out, "本地配置校验输出里没有 valid：%r %r" % (out, err)

        assert cfg.read_bytes() == original_bytes, "原评测配置被改动了"
        assert b"@USERPROFILE@" in cfg.read_bytes(), "原评测配置不再是占位符写法"


def root_invocation_unconverted_param():
    rel = usage_relpath()
    with scratch() as tmp:
        copy = tmp / "copy"
        copy_worktree(copy)
        copy_skill = copy / "plugin" / "skills" / "test-case-design"
        cases = [
            "evals/coding-workflow-rules/eval.yaml",
            "../../evals/coding-workflow-rules/eval.yaml",
        ]
        for arg in cases:
            rc, out, err = call_script(rel, [arg], cwd=copy_skill)
            assert rc == 2, "参数 %r 的退出码应为 2，实际 %s" % (arg, rc)
            assert err.startswith("prepare-local: "), "stderr 前缀不对：%r" % err
            assert "不是普通文件" in err, "stderr 没说不文件：%r" % err
            assert arg in err, "stderr 没带出该次参数 %r：%r" % (arg, err)
        assert not local_yaml_files(copy), "副本里出现了 .local.yaml 文件"


def repo_root_verbatim_command_not_found():
    rel = usage_relpath()
    with scratch() as tmp:
        copy = tmp / "copy"
        copy_worktree(copy)
        arg = "evals/coding-workflow-rules/eval.yaml"
        rc, out, err = call_script(rel, [arg], cwd=copy)
        assert rc != 0, "仓库根照抄相对命令不应成功"
        assert err.strip() != "", "stderr 为空"
        assert rel in err, "stderr 没有指出找不到的脚本路径 %r：%r" % (rel, err)
        assert any(
            k in err.lower()
            for k in ("no such file", "not found", "cannot open", "找不到", "没有那个文件", "不存在")
        ), "stderr 没有表明找不到脚本：%r" % err
        assert not local_yaml_files(copy), "副本里出现了 .local.yaml 文件"


def old_path_command_not_found():
    with scratch() as tmp:
        copy = tmp / "copy"
        copy_worktree(copy)
        cfg = norm_path(copy / "evals" / "coding-workflow-rules" / "eval.yaml")
        for cwd in (copy, copy / "plugin" / "skills" / "test-case-design"):
            rc, out, err = run_cmd([bash(), "evals/prepare-local.sh", cfg], cwd=cwd)
            assert rc != 0, "旧路径命令不应成功：cwd=%s" % cwd
            assert "evals/prepare-local.sh" in err, "stderr 没提到旧路径：%r" % err
            assert any(
                k in err.lower()
                for k in ("no such file", "not found", "cannot open", "找不到", "没有那个文件", "不存在")
            ), "stderr 没有表明文件不存在：%r" % err
        assert not local_yaml_files(copy), "副本里出现了 .local.yaml 文件"


def new_checkout_location_generate_validate():
    rel = usage_relpath()
    with scratch() as tmp:
        copy = tmp / "new checkout location"
        copy_worktree(copy)
        copy_skill = copy / "plugin" / "skills" / "test-case-design"
        cfg = copy / "evals" / "coding-workflow-rules" / "eval.yaml"
        local = cfg.with_name("eval.local.yaml")
        arg = os.path.relpath(cfg, copy_skill).replace("\\", "/")
        rc, out, err = call_script(rel, [arg], cwd=copy_skill)
        assert rc == 0, (out, err)
        expected_line = "已生成 " + norm_path(cfg.parent) + "/" + local.name
        assert expected_line in out.splitlines(), (out, expected_line)
        assert local.is_file(), "新检出位置没有生成本地配置"
        local_text = local.read_text(encoding="utf-8")
        assert "@USERPROFILE@" not in local_text, "生成物里仍有占位符残留"
        rc, out, err = run_cmd([skill_up(), "validate", str(local)], cwd=copy)
        assert rc == 0, (out, err)
        assert "valid" in out, "新位置的本地配置校验输出里没有 valid：%r %r" % (out, err)


def local_config_ignored_source_unchanged():
    rel = usage_relpath()
    with scratch() as tmp:
        copy = tmp / "copy"
        copy_worktree(copy)
        rc, out, err = run_cmd([git(), "-C", str(copy), "init", "-q"])
        assert rc == 0, (out, err)
        rc, out, err = run_cmd([git(), "-C", str(copy), "add", "-A"])
        assert rc == 0, (out, err)
        rc, out, err = run_cmd(
            [
                git(), "-C", str(copy),
                "-c", "user.name=prepare-local-test",
                "-c", "user.email=test@example.invalid",
                "commit", "-q", "-m", "baseline",
            ]
        )
        assert rc == 0, (out, err)

        copy_skill = copy / "plugin" / "skills" / "test-case-design"
        cfg_rel = "evals/coding-workflow-rules/eval.yaml"
        cfg = copy / cfg_rel
        local = cfg.with_name("eval.local.yaml")
        arg = os.path.relpath(cfg, copy_skill).replace("\\", "/")
        rc, out, err = call_script(rel, [arg], cwd=copy_skill)
        assert rc == 0, (out, err)

        rc, out, err = run_cmd([git(), "-C", str(copy), "status", "--short"])
        assert rc == 0, (out, err)
        assert local.name not in out, "版本控制状态里出现了生成的本地配置：%r" % out

        rc, out, err = run_cmd(
            [git(), "-C", str(copy), "check-ignore", "-v", "--", "evals/coding-workflow-rules/" + local.name]
        )
        assert rc == 0, (out, err)
        assert "*.local.yaml" in out, "check-ignore 没有命中 *.local.yaml 规则：%r" % out

        shown = subprocess.run(
            [git(), "-C", str(copy), "show", "HEAD:" + cfg_rel],
            capture_output=True,
        )
        assert shown.returncode == 0, shown.stderr.decode("utf-8", errors="replace")
        assert cfg.read_bytes() == shown.stdout, "原评测配置与副本基线不一致"
        assert b"@USERPROFILE@" in shown.stdout, "原评测配置不再是占位符写法"


# ---------------------------------------------------------------- TP-7 准备脚本行为等价类

def single_input_generate_and_write():
    rel = usage_relpath()
    with scratch() as tmp:
        root = tmp / "root"
        write_data9(root)
        cfg = tmp / "sample.yaml"
        write_text(cfg, DATA10)
        before = cfg.read_bytes()
        env = env_with(USERPROFILE=norm_path(root))
        rc, out, err = call_script(rel, [norm_path(cfg)], env=env)
        assert rc == 0, (out, err)
        expected = "已生成 " + norm_path(tmp) + "/sample.local.yaml"
        lines = out.splitlines()
        assert lines == [expected], "stdout 应为恰好一行 %r，实际 %r" % (expected, lines)
        local = tmp / "sample.local.yaml"
        assert local.is_file(), "没有生成 sample.local.yaml"
        text = assert_no_placeholder(local)
        assert_skill_paths(text, norm_path(root))
        assert cfg.read_bytes() == before, "原 sample.yaml 被改动"


def input_name_variants_and_multiple_inputs():
    rel = usage_relpath()
    with scratch() as tmp:
        root = tmp / "root"
        write_data9(root)
        plain = tmp / "plain"
        yml = tmp / "sample.yml"
        write_text(plain, DATA10)
        write_text(yml, DATA10)
        before_plain = plain.read_bytes()
        before_yml = yml.read_bytes()
        env = env_with(USERPROFILE=norm_path(root))
        rc, out, err = call_script(rel, [norm_path(plain), norm_path(yml)], env=env)
        assert rc == 0, (out, err)
        expected = {
            "已生成 " + norm_path(tmp) + "/plain.local.yaml",
            "已生成 " + norm_path(tmp) + "/sample.local.yaml",
        }
        lines = out.splitlines()
        assert len(lines) == 2 and set(lines) == expected, "stdout 不符：%r" % lines
        for target in (tmp / "plain.local.yaml", tmp / "sample.local.yaml"):
            assert target.is_file(), "缺少 %s" % target
            text = assert_no_placeholder(target)
            assert_skill_paths(text, norm_path(root))
        assert plain.read_bytes() == before_plain, "原 plain 被改动"
        assert yml.read_bytes() == before_yml, "原 sample.yml 被改动"


def missing_or_directory_input_rejected():
    rel = usage_relpath()
    with scratch() as tmp:
        adir = tmp / "adir"
        adir.mkdir()
        for arg in (norm_path(tmp / "no-such-file"), norm_path(adir)):
            rc, out, err = call_script(rel, [arg])
            assert rc == 2, "参数 %r 退出码应为 2，实际 %s" % (arg, rc)
            assert err.startswith("prepare-local: "), err
            assert "不是普通文件" in err, err
            assert arg in err, "stderr 没带出该次参数 %r：%r" % (arg, err)
        assert not local_yaml_files(tmp), "临时测试目录里出现了 .local.yaml"


def user_dir_fallback_and_unavailable():
    rel = usage_relpath()
    with scratch() as tmp:
        root = tmp / "root"
        write_data9(root)
        cfg = tmp / "sample.yaml"
        write_text(cfg, DATA10)
        env1 = env_with(USERPROFILE="/nonexistent-a", HOME=norm_path(root))
        rc, out, err = call_script(rel, [norm_path(cfg)], env=env1)
        assert rc == 0, (out, err)
        local = tmp / "sample.local.yaml"
        assert local.is_file(), "回退到 HOME 后没有生成本地配置"
        text = assert_no_placeholder(local)
        assert_skill_paths(text, norm_path(root))

        local.unlink()
        env2 = env_with(USERPROFILE="/nonexistent-a", HOME="/nonexistent-b")
        rc, out, err = call_script(rel, [norm_path(cfg)], env=env2)
        assert rc == 1, "用户目录都不可用时应退出 1，实际 %s" % rc
        assert err.startswith("prepare-local: "), err
        assert "USERPROFILE 与 HOME 都不可用" in err, err
        assert not local.exists(), "退出 1 后不应生成本地配置"


def user_dir_spelling_normalized():
    rel = usage_relpath()
    with scratch() as tmp:
        root = tmp / "root"
        write_data9(root)
        cfg = tmp / "sample.yaml"
        write_text(cfg, DATA10)
        root_norm = norm_path(root)
        backslash = root_norm.replace("/", "\\") + "\\"
        msys = "/" + root_norm[0].lower() + root_norm[2:] + "/"
        local = tmp / "sample.local.yaml"
        for val in (backslash, msys):
            if local.exists():
                local.unlink()
            env = env_with(USERPROFILE=val)
            rc, out, err = call_script(rel, [norm_path(cfg)], env=env)
            assert rc == 0, "USERPROFILE=%r 退出码 %s：%s %s" % (val, rc, out, err)
            assert local.is_file(), "USERPROFILE=%r 没有生成本地配置" % val
            text = assert_no_placeholder(local)
            assert_skill_paths(text, root_norm)


def user_dir_space_and_ampersand():
    rel = usage_relpath()
    with scratch() as tmp:
        root = tmp / "user & dir"
        write_data9(root)
        cfg = tmp / "sample.yaml"
        write_text(cfg, DATA10)
        env = env_with(USERPROFILE=norm_path(root))
        rc, out, err = call_script(rel, [norm_path(cfg)], env=env)
        assert rc == 0, (out, err)
        local = tmp / "sample.local.yaml"
        assert local.is_file(), "没有生成本地配置"
        text = assert_no_placeholder(local)
        assert "user & dir" in text, "生成物里没有原样保留 user & dir"
        assert_skill_paths(text, norm_path(root))


def user_dir_relative_rejected():
    rel = usage_relpath()
    with scratch() as tmp:
        (tmp / "reluser").mkdir()
        cfg = tmp / "sample.yaml"
        write_text(cfg, DATA10)
        env = env_with(USERPROFILE="reluser", HOME="")
        rc, out, err = run_cmd(
            [bash(), norm_path(SKILL_ROOT / rel), norm_path(cfg)], cwd=tmp, env=env
        )
        assert rc == 1, "用户目录是相对路径时应退出 1，实际 %s" % rc
        assert err.startswith("prepare-local: "), err
        assert "用户目录不是绝对路径" in err, err
        assert not (tmp / "sample.local.yaml").exists(), "不应生成本地配置"


def path_value_formats_recognized():
    rel = usage_relpath()
    with scratch() as tmp:
        root = tmp / "root"
        write_data9(root)
        cfg = tmp / "forms.yaml"
        write_text(cfg, DATA11)
        env = env_with(USERPROFILE=norm_path(root))
        rc, out, err = call_script(rel, [norm_path(cfg)], env=env)
        assert rc == 0, (out, err)
        local = tmp / "forms.local.yaml"
        assert local.is_file(), "没有生成 forms.local.yaml"
        text = assert_no_placeholder(local)
        assert_skill_paths(text, norm_path(root))
        assert " # 行尾注释" in text, "行尾注释没有原样保留"


def no_placeholder_copy_with_hint():
    rel = usage_relpath()
    with scratch() as tmp:
        cfg = tmp / "noplaceholder.yaml"
        write_text(cfg, DATA12)
        env = env_with(USERPROFILE=norm_path(tmp))
        rc, out, err = call_script(rel, [norm_path(cfg)], env=env)
        assert rc == 0, (out, err)
        lines = out.splitlines()
        hints = [l for l in lines if l.startswith("提示：")]
        assert hints, "stdout 里没有以「提示：」开头的一行：%r" % lines
        assert "noplaceholder.yaml" in hints[0] and "没有占位符" in hints[0], hints[0]
        expected = "已生成 " + norm_path(tmp) + "/noplaceholder.local.yaml"
        assert expected in lines, "stdout 里没有 %r：%r" % (expected, lines)
        local = tmp / "noplaceholder.local.yaml"
        assert local.is_file(), "没有生成 noplaceholder.local.yaml"
        assert local.read_bytes() == cfg.read_bytes(), "生成物与原配置不逐字节相同"


def missing_skill_dir_or_skill_md():
    rel = usage_relpath()
    with scratch() as tmp:
        root = tmp / "root"
        write_data9(root)
        cfg = tmp / "missing.yaml"
        write_text(cfg, DATA13)
        env = env_with(USERPROFILE=norm_path(root))
        rc, out, err = call_script(rel, [norm_path(cfg)], env=env)
        assert rc == 1, "技能路径缺失时应退出 1，实际 %s" % rc
        lines = [l for l in err.splitlines() if l.strip()]
        assert lines, "stderr 为空"
        assert lines[0].startswith("prepare-local: "), lines[0]
        assert "以下技能路径不存在或缺少 SKILL.md:" in lines[0], lines[0]
        p1 = norm_path(root) + "/skills/no-such-dir"
        p2 = norm_path(root) + "/skills/empty-dir"
        for expected_path in (p1, p2):
            matched = [l for l in lines if expected_path in l]
            assert matched, "stderr 没列出 %s：%r" % (expected_path, err)
            assert "missing.yaml" in matched[0], "没注明来自 missing.yaml：%r" % matched[0]
        assert not (tmp / "missing.local.yaml").exists(), "校验失败不应写出目标"


def missing_paths_listed_all_no_partial_write():
    rel = usage_relpath()
    with scratch() as tmp:
        root = tmp / "root"
        write_data9(root)
        write_text(tmp / "missing.yaml", DATA13)
        write_text(tmp / "missing2.yaml", DATA14)
        write_text(tmp / "sample.yaml", DATA10)
        env = env_with(USERPROFILE=norm_path(root))
        args = script_args(tmp, "missing.yaml", "missing2.yaml", "sample.yaml")
        rc, out, err = call_script(rel, args, env=env)
        assert rc == 1, "有缺失项时应退出 1，实际 %s" % rc
        lines = [l for l in err.splitlines() if l.strip()]
        checks = [
            (norm_path(root) + "/skills/no-such-dir", "missing.yaml"),
            (norm_path(root) + "/skills/empty-dir", "missing.yaml"),
            (norm_path(root) + "/skills/no-such-dir-2", "missing2.yaml"),
        ]
        for expected_path, source in checks:
            matched = [l for l in lines if expected_path in l]
            assert matched, "stderr 没列出 %s：%r" % (expected_path, err)
            assert source in matched[0], "没注明来自 %s：%r" % (source, matched[0])
        for name in ("missing.local.yaml", "missing2.local.yaml", "sample.local.yaml"):
            assert not (tmp / name).exists(), "任一失败时不应写出 %s" % name


def relative_path_value_rejected():
    rel = usage_relpath()
    with scratch() as tmp:
        root = tmp / "root"
        write_data9(root)
        cfg = tmp / "relpath.yaml"
        write_text(cfg, DATA15)
        env = env_with(USERPROFILE=norm_path(root))
        rc, out, err = call_script(rel, [norm_path(cfg)], env=env)
        assert rc == 1, "path 值不是绝对路径时应退出 1，实际 %s" % rc
        assert err.startswith("prepare-local: "), err
        assert "path 不是绝对路径" in err, err
        assert not (tmp / "relpath.local.yaml").exists(), "不应写出目标"


def target_collision_yaml_and_yml():
    rel = usage_relpath()
    with scratch() as tmp:
        root = tmp / "root"
        write_data9(root)
        write_text(tmp / "x.yaml", DATA10)
        write_text(tmp / "x.yml", DATA10)
        env = env_with(USERPROFILE=norm_path(root))
        rc, out, err = call_script(rel, script_args(tmp, "x.yaml", "x.yml"), env=env)
        assert rc == 2, "两个输入撞同一目标时应退出 2，实际 %s" % rc
        assert err.startswith("prepare-local: "), err
        assert "两个输入指向同一目标路径" in err, err
        assert not local_yaml_files(tmp), "输入冲突时不应写出任何 .local.yaml 文件"


def target_equals_input_rejected():
    rel = usage_relpath()
    with scratch() as tmp:
        root = tmp / "root"
        write_data9(root)
        write_text(tmp / "y.local.yaml", DATA10)
        write_text(tmp / "y.yaml", DATA10)
        before = (tmp / "y.local.yaml").read_bytes()
        env = env_with(USERPROFILE=norm_path(root))
        rc, out, err = call_script(
            rel, script_args(tmp, "y.local.yaml", "y.yaml"), env=env
        )
        assert rc == 2, "目标与输入相同时应退出 2，实际 %s" % rc
        assert err.startswith("prepare-local: "), err
        assert "目标路径与输入文件相同" in err, err
        assert (tmp / "y.local.yaml").read_bytes() == before, "输入文件 y.local.yaml 被改动"
        assert not (tmp / "y.local.local.yaml").exists(), "不应生成 y.local.local.yaml"


def target_directory_rejected():
    rel = usage_relpath()
    with scratch() as tmp:
        root = tmp / "root"
        write_data9(root)
        write_text(tmp / "z.yaml", DATA10)
        target_dir = tmp / "z.local.yaml"
        target_dir.mkdir()
        env = env_with(USERPROFILE=norm_path(root))
        rc, out, err = call_script(rel, [norm_path(tmp / "z.yaml")], env=env)
        assert rc == 1, "目标是目录时应退出 1，实际 %s" % rc
        assert err.startswith("prepare-local: "), err
        assert "目标路径是目录，不能写入" in err, err
        assert target_dir.is_dir(), "z.local.yaml 应仍是目录"
        assert list(target_dir.iterdir()) == [], "z.local.yaml 目录里不应生成文件"


def existing_target_file_overwritten():
    rel = usage_relpath()
    with scratch() as tmp:
        root = tmp / "root"
        write_data9(root)
        cfg = tmp / "sample.yaml"
        write_text(cfg, DATA10)
        before = cfg.read_bytes()
        local = tmp / "sample.local.yaml"
        write_text(local, "旧内容\n")
        env = env_with(USERPROFILE=norm_path(root))
        rc, out, err = call_script(rel, [norm_path(cfg)], env=env)
        assert rc == 0, (out, err)
        expected = "已生成 " + norm_path(tmp) + "/sample.local.yaml"
        assert expected in out.splitlines(), (out, expected)
        text = assert_no_placeholder(local)
        assert "旧内容" not in text, "已有目标文件没有被覆盖"
        assert_skill_paths(text, norm_path(root))
        assert cfg.read_bytes() == before, "原 sample.yaml 被改动"


def failure_keeps_existing_target():
    rel = usage_relpath()
    with scratch() as tmp:
        root = tmp / "root"
        write_data9(root)
        write_text(tmp / "w.yaml", DATA13)
        local = tmp / "w.local.yaml"
        write_text(local, "旧内容标记\n")
        before = local.read_bytes()
        env = env_with(USERPROFILE=norm_path(root))
        rc, out, err = call_script(rel, [norm_path(tmp / "w.yaml")], env=env)
        assert rc == 1, "技能路径缺失时应退出 1，实际 %s" % rc
        assert local.read_bytes() == before, "失败时已有目标文件内容被改动"
        leftovers = [
            p for p in tmp.iterdir() if p.name.startswith("w.local.yaml.tmp.")
        ]
        assert not leftovers, "失败后留下了临时文件：%r" % leftovers


def crlf_preserved():
    rel = usage_relpath()
    with scratch() as tmp:
        root = tmp / "root"
        write_data9(root)
        data = DATA10.replace("\n", "\r\n").encode("utf-8")
        cfg = tmp / "crlf.yaml"
        write_bytes(cfg, data)
        env = env_with(USERPROFILE=norm_path(root))
        rc, out, err = call_script(rel, [norm_path(cfg)], env=env)
        assert rc == 0, (out, err)
        local = tmp / "crlf.local.yaml"
        assert local.is_file(), "没有生成 crlf.local.yaml"
        out_bytes = local.read_bytes()
        assert b"@USERPROFILE@" not in out_bytes, "生成物里仍有占位符残留"
        assert data.count(b"\r") == 8 and out_bytes.count(b"\r") == 8, (
            "CR 数不对：输入 %s 个，输出 %s 个" % (data.count(b"\r"), out_bytes.count(b"\r"))
        )
        assert out_bytes.count(b"\n") == out_bytes.count(b"\r\n") == 8, "每行应以 CRLF 结尾"


def last_line_without_newline_checked():
    rel = usage_relpath()
    with scratch() as tmp:
        root = tmp / "root"
        write_data9(root)
        cfg = tmp / "nolm.yaml"
        write_bytes(cfg, DATA21.encode("utf-8"))
        assert not DATA21.endswith("\n"), "DATA-21 末行不应有换行符"
        env = env_with(USERPROFILE=norm_path(root))
        rc, out, err = call_script(rel, [norm_path(cfg)], env=env)
        assert rc == 1, "末行指向缺失技能路径时应退出 1，实际 %s" % rc
        expected = norm_path(root) + "/skills/no-such-dir-2"
        matched = [l for l in err.splitlines() if expected in l]
        assert matched, "stderr 没列出末行的缺失路径 %s：%r" % (expected, err)
        assert "nolm.yaml" in matched[0], "没注明来自 nolm.yaml：%r" % matched[0]
        assert not (tmp / "nolm.local.yaml").exists(), "校验失败不应写出目标"


# ---------------------------------------------------------------- 入口

TESTS = [
    ("TC-15", "script_location_usage_hint", script_location_usage_hint),
    ("TC-16", "old_path_gone_references_migrated", old_path_gone_references_migrated),
    ("TC-17", "explanation_doc_new_usage", explanation_doc_new_usage),
    ("TC-18", "version_numbers_consistent", version_numbers_consistent),
    ("TC-19", "placeholder_config_validates", placeholder_config_validates),
    ("TC-20", "full_repo_verify_passes", full_repo_verify_passes),
    ("TC-21", "root_invocation_generate_validate", root_invocation_generate_validate),
    ("TC-22", "root_invocation_unconverted_param", root_invocation_unconverted_param),
    ("TC-23", "repo_root_verbatim_command_not_found", repo_root_verbatim_command_not_found),
    ("TC-24", "old_path_command_not_found", old_path_command_not_found),
    ("TC-25", "new_checkout_location_generate_validate", new_checkout_location_generate_validate),
    ("TC-26", "local_config_ignored_source_unchanged", local_config_ignored_source_unchanged),
    ("TC-27", "single_input_generate_and_write", single_input_generate_and_write),
    ("TC-28", "input_name_variants_and_multiple_inputs", input_name_variants_and_multiple_inputs),
    ("TC-29", "missing_or_directory_input_rejected", missing_or_directory_input_rejected),
    ("TC-30", "user_dir_fallback_and_unavailable", user_dir_fallback_and_unavailable),
    ("TC-31", "user_dir_spelling_normalized", user_dir_spelling_normalized),
    ("TC-32", "user_dir_space_and_ampersand", user_dir_space_and_ampersand),
    ("TC-33", "user_dir_relative_rejected", user_dir_relative_rejected),
    ("TC-34", "path_value_formats_recognized", path_value_formats_recognized),
    ("TC-35", "no_placeholder_copy_with_hint", no_placeholder_copy_with_hint),
    ("TC-36", "missing_skill_dir_or_skill_md", missing_skill_dir_or_skill_md),
    ("TC-37", "missing_paths_listed_all_no_partial_write", missing_paths_listed_all_no_partial_write),
    ("TC-38", "relative_path_value_rejected", relative_path_value_rejected),
    ("TC-39", "target_collision_yaml_and_yml", target_collision_yaml_and_yml),
    ("TC-40", "target_equals_input_rejected", target_equals_input_rejected),
    ("TC-41", "target_directory_rejected", target_directory_rejected),
    ("TC-42", "existing_target_file_overwritten", existing_target_file_overwritten),
    ("TC-43", "failure_keeps_existing_target", failure_keeps_existing_target),
    ("TC-44", "crlf_preserved", crlf_preserved),
    ("TC-45", "last_line_without_newline_checked", last_line_without_newline_checked),
]


def main(argv):
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
        sys.stderr.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass

    filters = set(argv[1:])
    picked = [
        item for item in TESTS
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


if __name__ == "__main__":
    sys.exit(main(sys.argv))
