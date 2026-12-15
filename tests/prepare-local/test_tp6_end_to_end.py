#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""阶段 4 脚本批 TP-6：端到端检出位置场景（TC-55 至 TC-57）。

    python tests/prepare-local/test_tp6_end_to_end.py
    bash tests/run.sh prepare-local

三条用例各在仓库根、新检出位置、临时仓库里跑，互不依赖。TC-55 跑完恢复
仓库里本地配置的跑前状态；TC-56、TC-57 的临时目录在用例结束时删除。
"""

import os
import re
import sys

from prepare_local_support import (
    DATA22,
    REPO,
    SKILL_ROOT,
    assert_no_placeholder,
    call_script,
    copy_worktree,
    env_with,
    git,
    norm_path,
    run_cmd,
    run_suite,
    scratch,
    skill_up,
    usage_relpath,
    write_data23,
    write_text,
)


def _placeholder_path_lines(text):
    return [
        line for line in text.splitlines()
        if "path:" in line and "@USERPROFILE@" in line
    ]


def main_flow_generate_then_validate():
    """TC-55；TCOV-60；TM-7 主场景；ENV-8、ENV-9、ENV-10。"""
    rel = usage_relpath()
    cfg = REPO / "evals" / "coding-workflow-rules" / "eval.yaml"
    local = cfg.with_name("eval.local.yaml")
    existed = local.exists()
    old_local = local.read_bytes() if existed else None
    before_cfg = cfg.read_bytes()
    before_text = before_cfg.decode("utf-8")
    placeholder_lines = _placeholder_path_lines(before_text)
    assert len(placeholder_lines) == 4, (
        "评测配置文件应有四条占位符技能路径，实际 %d 条" % len(placeholder_lines)
    )

    try:
        rc, out, err = call_script(
            rel,
            ["../../../evals/coding-workflow-rules/eval.yaml"],
            cwd=SKILL_ROOT,
        )
        assert rc == 0, "在技能根目录执行准备脚本退出码 %s：%s %s" % (rc, out, err)
        assert local.is_file(), "没有在配置同目录生成本地配置"
        assert_no_placeholder(local)

        rc, out, err = run_cmd(
            [skill_up(), "validate", norm_path(local)], cwd=REPO
        )
        assert rc == 0, "校验本地配置退出码 %s：%s %s" % (rc, out, err)
        assert "valid" in out, "校验输出里没有表明配置有效：%r %r" % (out, err)

        assert cfg.read_bytes() == before_cfg, "评测配置文件被改写了"
        after_text = cfg.read_text(encoding="utf-8")
        assert len(_placeholder_path_lines(after_text)) == 4, (
            "评测配置文件的四条技能路径不再是占位符写法"
        )
    finally:
        if existed:
            local.write_bytes(old_local)
        elif local.exists():
            local.unlink()


def new_checkout_location():
    """TC-56；TCOV-61；TM-7 备选场景 1；ENV-8、ENV-9、ENV-10、ENV-11。"""
    rel = usage_relpath()
    with scratch() as tmp:
        copy = tmp / "new-checkout"
        copy_worktree(copy)
        assert not list(copy.rglob("*.local.yaml")), (
            "新检出位置副本里不应带本地配置文件"
        )

        copy_skill = copy / "plugin" / "skills" / "test-case-design"
        cfg = copy / "evals" / "coding-workflow-rules" / "eval.yaml"
        local = cfg.with_name("eval.local.yaml")
        before_cfg = cfg.read_bytes()
        before_text = before_cfg.decode("utf-8")
        placeholder_lines = _placeholder_path_lines(before_text)
        assert len(placeholder_lines) == 4, (
            "副本里的评测配置文件应有四条占位符技能路径"
        )

        arg = os.path.relpath(str(cfg), str(copy_skill)).replace("\\", "/")
        rc, out, err = call_script(rel, [arg], cwd=copy_skill)
        assert rc == 0, "新检出位置执行准备脚本退出码 %s：%s %s" % (rc, out, err)
        assert local.is_file(), "新检出位置没有生成本地配置"
        assert local.parent == cfg.parent, "本地配置没有落在新位置的评测材料目录"
        local_text = assert_no_placeholder(local)

        rc, out, err = run_cmd(
            [skill_up(), "validate", norm_path(local)], cwd=copy
        )
        assert rc == 0, "新位置本地配置校验退出码 %s：%s %s" % (rc, out, err)
        assert "valid" in out, "新位置校验输出里没有 valid：%r %r" % (out, err)
        assert cfg.read_bytes() == before_cfg, "新位置的原评测配置被改写了"

        user_dir = norm_path(os.environ.get("USERPROFILE") or os.environ.get("HOME") or "")
        assert user_dir and re.match(r"^[A-Za-z]:/", user_dir), (
            "本机用户目录不是绝对路径：%r" % user_dir
        )
        old_checkout = norm_path(REPO)
        for line in placeholder_lines:
            m = re.search(r'path:\s*"?([^"\n]+)"?', line)
            assert m, "无法从占位符行解析路径：%r" % line
            expected = m.group(1).strip().replace("@USERPROFILE@", user_dir)
            assert expected in local_text, "生成文件里缺少 %s" % expected
            assert expected.startswith(user_dir + "/"), (
                "生成文件里的路径不以当前用户目录开头：%s" % expected
            )
            assert re.match(r"^[A-Za-z]:/", expected), (
                "生成文件里的路径不是绝对路径：%s" % expected
            )
            assert not expected.startswith(old_checkout + "/"), (
                "生成文件里的路径仍指向原检出位置：%s" % expected
            )
        assert old_checkout not in local_text, "生成文件里出现原检出位置路径"
        assert norm_path(local).startswith(norm_path(copy) + "/"), (
            "本地配置不在新检出位置下"
        )


def local_config_not_in_version_control():
    """TC-57；TCOV-62；TM-7 备选场景 2；DATA-22、DATA-23；ENV-8。"""
    rel = usage_relpath()
    with scratch() as tmp:
        repo = tmp / "repo"
        eval_dir = repo / "evals" / "coding-workflow-rules"
        eval_dir.mkdir(parents=True)
        gitignore_src = REPO / "evals" / "coding-workflow-rules" / ".gitignore"
        assert gitignore_src.is_file(), "仓库里找不到评测材料目录的 .gitignore"
        write_text(eval_dir / ".gitignore", gitignore_src.read_text(encoding="utf-8"))

        cfg = eval_dir / "eval.yaml"
        write_text(cfg, DATA22)
        root = repo / "fake-user"
        write_data23(root)

        rc, out, err = run_cmd([git(), "-C", str(repo), "init", "-q"])
        assert rc == 0, (out, err)
        rc, out, err = run_cmd([git(), "-C", str(repo), "add", "-A"])
        assert rc == 0, (out, err)
        rc, out, err = run_cmd(
            [
                git(), "-C", str(repo),
                "-c", "user.name=prepare-local-test",
                "-c", "user.email=test@example.invalid",
                "commit", "-q", "-m", "baseline",
            ]
        )
        assert rc == 0, "基线提交失败：%s %s" % (out, err)

        rc, out, err = call_script(
            rel, [norm_path(cfg)], env=env_with(USERPROFILE=norm_path(root))
        )
        assert rc == 0, "准备脚本退出码 %s：%s %s" % (rc, out, err)
        local = eval_dir / "eval.local.yaml"
        assert local.is_file(), "没有生成 eval.local.yaml"

        rc, out, err = run_cmd([git(), "-C", str(repo), "status", "--short"])
        assert rc == 0, (out, err)
        assert "eval.local.yaml" not in out, (
            "git status --short 里出现了生成的本地配置：%r" % out
        )

        rc, out, err = run_cmd(
            [
                git(), "-C", str(repo), "check-ignore", "-q",
                "evals/coding-workflow-rules/eval.local.yaml",
            ]
        )
        assert rc == 0, "git check-ignore 退出码 %s：%s %s" % (rc, out, err)


TESTS = [
    ("TC-55", "main_flow_generate_then_validate", main_flow_generate_then_validate),
    ("TC-56", "new_checkout_location", new_checkout_location),
    ("TC-57", "local_config_not_in_version_control", local_config_not_in_version_control),
]


if __name__ == "__main__":
    sys.exit(run_suite(TESTS, sys.argv))
