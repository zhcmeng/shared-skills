#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""阶段 4 脚本批 TP-5：准备脚本的条件组合与输入分类（TC-37 至 TC-54）。

    python tests/prepare-local/test_tp5_prepare_script.py
    bash tests/run.sh prepare-local

每条用例一个测试函数，函数名照测试用例规格说明里的英文名；每条用例在系统
临时目录下自建独立临时工作目录，按 DATA-22 至 DATA-32 铺夹具，跑完删除。
"""

import sys

from prepare_local_support import (
    DATA22,
    DATA24,
    DATA25,
    DATA26,
    DATA27,
    DATA28,
    MISSING_CFG_NAME,
    MISSING_TARGET_NAME,
    assert_absolute_skill_paths,
    assert_expected_skill_paths,
    assert_no_placeholder,
    call_script,
    copy_data23,
    env_with,
    expected_skill_paths,
    local_yaml_files,
    norm_path,
    run_suite,
    scratch,
    usage_relpath,
    write_data23,
    write_data29,
    write_data30,
    write_data31,
    write_data32,
    write_text,
)


def _root_env(root):
    return env_with(USERPROFILE=norm_path(root))


def generate_all_configs_on_valid_input():
    """TC-37；TCOV-42；TM-5 规则 6；DATA-22、DATA-23；ENV-8。"""
    rel = usage_relpath()
    with scratch() as tmp:
        root = tmp / "root"
        write_data23(root)
        cfg = tmp / "eval.yaml"
        write_text(cfg, DATA22)
        before = cfg.read_bytes()

        rc, out, err = call_script(
            rel, [norm_path(cfg)], env=_root_env(root)
        )
        assert rc == 0, "合法输入应退出 0，实际 %s：%s %s" % (rc, out, err)

        local = tmp / "eval.local.yaml"
        assert local.is_file(), "同目录没有生成 eval.local.yaml"
        text = assert_no_placeholder(local)
        root_norm = norm_path(root)
        assert_absolute_skill_paths(text, root_norm)
        assert_expected_skill_paths(text, root_norm)
        assert cfg.read_bytes() == before, "DATA-22 的内容被改动了"


def reject_illegal_args():
    """TC-38；TCOV-43；TM-5 规则 1；ENV-8。"""
    rel = usage_relpath()
    with scratch() as tmp:
        rc, out, err = call_script(rel, [])
        assert rc == 2, "无参数应退出 2，实际 %s：%s %s" % (rc, out, err)
        assert "用法" in err, "无参数时 stderr 没有用法说明：%r" % err

        missing = tmp / "no-such-file.yaml"
        rc, out, err = call_script(rel, [norm_path(missing)])
        assert rc == 2, "不存在的输入应退出 2，实际 %s：%s %s" % (rc, out, err)
        assert "不是普通文件" in err, "stderr 没指出不是普通文件：%r" % err
        assert norm_path(missing) in err, "stderr 没带出该文件路径：%r" % err

        assert not local_yaml_files(tmp), "非法参数不应写出任何本地配置"


def reject_target_collision():
    """TC-39；TCOV-44；TM-5 规则 2；DATA-23、DATA-29；ENV-8。"""
    rel = usage_relpath()
    with scratch() as tmp:
        root = tmp / "root"
        write_data23(root)
        write_data29(tmp)

        rc, out, err = call_script(
            rel,
            [norm_path(tmp / "x.yaml"), norm_path(tmp / "x.yml")],
            env=_root_env(root),
        )
        assert rc == 2, "目标冲突应退出 2，实际 %s：%s %s" % (rc, out, err)
        assert "两个输入指向同一目标路径" in err, (
            "stderr 没指出两个输入指向同一目标路径：%r" % err
        )
        assert not local_yaml_files(tmp), "目标冲突不应写出任何本地配置"


def reject_when_user_dir_unavailable():
    """TC-40；TCOV-45；TM-5 规则 3；DATA-22；ENV-8。"""
    rel = usage_relpath()
    with scratch() as tmp:
        cfg = tmp / "eval.yaml"
        write_text(cfg, DATA22)
        env = env_with(USERPROFILE="/nonexistent-a", HOME="/nonexistent-b")

        rc, out, err = call_script(rel, [norm_path(cfg)], env=env)
        assert rc == 1, "用户目录都不可用应退出 1，实际 %s：%s %s" % (rc, out, err)
        assert "USERPROFILE" in err and "HOME" in err, (
            "stderr 没说明两个用户目录变量都不可用：%r" % err
        )
        assert "都不可用" in err, err
        assert not local_yaml_files(tmp), "用户目录不可用不应写出本地配置"


def list_all_missing_skill_paths():
    """TC-41；TCOV-46；TM-5 规则 4；DATA-23、DATA-24；ENV-8。"""
    rel = usage_relpath()
    with scratch() as tmp:
        root = tmp / "root"
        write_data23(root)
        cfg = tmp / MISSING_CFG_NAME
        write_text(cfg, DATA24)

        rc, out, err = call_script(rel, [norm_path(cfg)], env=_root_env(root))
        assert rc == 1, "技能路径缺失应退出 1，实际 %s：%s %s" % (rc, out, err)

        missing_path = (
            norm_path(root)
            + "/.claude/plugins/cache/superpowers-dev/superpowers/7.0.2/skills/nonexistent"
        )
        matched = [l for l in err.splitlines() if missing_path in l]
        assert matched, "stderr 没列出不存在的技能路径 %s：%r" % (missing_path, err)
        assert "输入：" in matched[0] and cfg.name in matched[0], (
            "stderr 没注明该缺失路径来自哪份输入：%r" % matched[0]
        )
        assert not local_yaml_files(tmp), "技能路径缺失不应写出本地配置"


def reject_target_directory():
    """TC-42；TCOV-47；TM-5 规则 5；DATA-23、DATA-32；ENV-8。"""
    rel = usage_relpath()
    with scratch() as tmp:
        root = tmp / "root"
        write_data23(root)
        write_data32(tmp)

        rc, out, err = call_script(
            rel, [norm_path(tmp / "x.yaml")], env=_root_env(root)
        )
        assert rc == 1, "目标是目录应退出 1，实际 %s：%s %s" % (rc, out, err)
        assert "目标路径是目录" in err, "stderr 没指出目标路径是目录：%r" % err
        target = tmp / "x.local.yaml"
        assert target.is_dir(), "x.local.yaml 应仍是目录"
        assert not list(target.iterdir()), "x.local.yaml 目录里不应有文件"
        assert not target.is_file(), "不应出现普通文件本地配置"
        assert not [
            p for p in tmp.glob("*.local.yaml") if p.is_file()
        ], "不应出现普通文件的本地配置"


def normalize_user_dir_spellings():
    """TC-43；TCOV-48；TM-6 用户目录写法有效类；DATA-22、DATA-23；ENV-8。"""
    rel = usage_relpath()
    with scratch() as tmp:
        root = tmp / "root"
        write_data23(root)
        cfg = tmp / "eval.yaml"
        write_text(cfg, DATA22)
        local = tmp / "eval.local.yaml"
        root_norm = norm_path(root)

        backslash = root_norm.replace("/", "\\") + "\\"
        rc, out, err = call_script(
            rel, [norm_path(cfg)], env=env_with(USERPROFILE=backslash)
        )
        assert rc == 0, "反斜杠形式退出码 %s：%s %s" % (rc, out, err)
        assert local.is_file(), "反斜杠形式没有生成本地配置"
        text = assert_no_placeholder(local)
        assert_absolute_skill_paths(text, root_norm)
        assert "\\" not in text, "生成物里仍有反斜杠路径"
        assert root_norm + "//" not in text, "生成物里出现多余斜杠"

        msys = "/" + root_norm[0].lower() + root_norm[2:] + "/"
        rc, out, err = call_script(
            rel, [norm_path(cfg)], env=env_with(USERPROFILE=msys)
        )
        assert rc == 0, "MSYS 小写盘符形式退出码 %s：%s %s" % (rc, out, err)
        text = assert_no_placeholder(local)
        assert_absolute_skill_paths(text, root_norm)
        drive_prefix = root_norm[0].upper() + ":/"
        for path in expected_skill_paths(root_norm):
            assert path.startswith(drive_prefix), (
                "路径没有以大写盘符加冒号开头：%s" % path
            )
            assert path in text, "缺少替换后的技能路径 %s" % path
        assert "/" + root_norm[0].lower() + "/" not in text, (
            "生成物里仍残留小写盘符路径"
        )


def fallback_to_home():
    """TC-44；TCOV-49；TM-6 用户目录来源有效类；DATA-22、DATA-23；ENV-8。"""
    rel = usage_relpath()
    with scratch() as tmp:
        root = tmp / "root"
        write_data23(root)
        cfg = tmp / "eval.yaml"
        write_text(cfg, DATA22)
        env = env_with(USERPROFILE="/nonexistent-a", HOME=norm_path(root))

        rc, out, err = call_script(rel, [norm_path(cfg)], env=env)
        assert rc == 0, "回退到 HOME 应退出 0，实际 %s：%s %s" % (rc, out, err)
        local = tmp / "eval.local.yaml"
        assert local.is_file(), "没有生成本地配置"
        text = assert_no_placeholder(local)
        assert_absolute_skill_paths(text, norm_path(root))


def replace_user_dir_with_space_and_ampersand():
    """TC-45；TCOV-50；TM-6 用户目录写法有效类；DATA-22、DATA-23；ENV-8。"""
    rel = usage_relpath()
    with scratch() as tmp:
        src_root = tmp / "root"
        write_data23(src_root)
        root = tmp / "user & dir"
        copy_data23(src_root, root)
        cfg = tmp / "eval.yaml"
        write_text(cfg, DATA22)

        rc, out, err = call_script(
            rel, [norm_path(cfg)], env=_root_env(root)
        )
        assert rc == 0, "含空格与 & 的用户目录应退出 0，实际 %s：%s %s" % (rc, out, err)
        local = tmp / "eval.local.yaml"
        assert local.is_file(), "没有生成本地配置"
        text = assert_no_placeholder(local)
        assert "user & dir" in text, "生成物里没有原样出现 user & dir"
        assert_expected_skill_paths(text, norm_path(root))


def recognize_all_path_value_formats():
    """TC-46；TCOV-51；TM-6 path 值写法有效类；DATA-23、DATA-26；ENV-8。"""
    rel = usage_relpath()
    with scratch() as tmp:
        root = tmp / "root"
        write_data23(root)
        cfg = tmp / "variants.yaml"
        write_text(cfg, DATA26)

        rc, out, err = call_script(rel, [norm_path(cfg)], env=_root_env(root))
        assert rc == 0, "四种写法应退出 0，实际 %s：%s %s" % (rc, out, err)
        local = tmp / "variants.local.yaml"
        assert local.is_file(), "没有生成 variants.local.yaml"
        text = assert_no_placeholder(local)
        paths = expected_skill_paths(norm_path(root))
        for path in paths:
            assert path in text, "缺少替换后的 path 值 %s" % path
        writing_line = [l for l in text.splitlines() if paths[2] in l]
        assert writing_line, "找不到 writing-plans 那条 path 行"
        assert writing_line[0].endswith("  # 行尾注释"), (
            "无引号那条的行尾注释没有原样保留：%r" % writing_line[0]
        )


def copy_input_without_placeholder():
    """TC-47；TCOV-52；TM-6 占位符有效类；DATA-23、DATA-25；ENV-8。"""
    rel = usage_relpath()
    with scratch() as tmp:
        root = tmp / "root"
        write_data23(root)
        cfg = tmp / "noplaceholder.yaml"
        write_text(cfg, DATA25)

        rc, out, err = call_script(rel, [norm_path(cfg)], env=_root_env(root))
        assert rc == 0, "无占位符输入应退出 0，实际 %s：%s %s" % (rc, out, err)
        assert "没有占位符" in out or "没有占位符" in err, (
            "输出里没有出现没有占位符的提示：%r %r" % (out, err)
        )
        local = tmp / "noplaceholder.local.yaml"
        assert local.is_file(), "没有生成 noplaceholder.local.yaml"
        assert local.read_bytes() == cfg.read_bytes(), (
            "生成的本地配置与 DATA-25 不是逐字节相同"
        )


def derive_output_name_from_input_name():
    """TC-48；TCOV-53；TM-6 输入文件命名有效类；DATA-23、DATA-29；ENV-8。"""
    rel = usage_relpath()
    with scratch() as tmp:
        root = tmp / "root"
        write_data23(root)
        write_data29(tmp)
        env = _root_env(root)

        rc, out, err = call_script(rel, [norm_path(tmp / "x.yml")], env=env)
        assert rc == 0, "x.yml 输入退出码 %s：%s %s" % (rc, out, err)
        x_local = tmp / "x.local.yaml"
        assert x_local.is_file(), "x.yml 没有派生 x.local.yaml"
        assert_no_placeholder(x_local)

        rc, out, err = call_script(rel, [norm_path(tmp / "plain")], env=env)
        assert rc == 0, "plain 输入退出码 %s：%s %s" % (rc, out, err)
        plain_local = tmp / "plain.local.yaml"
        assert plain_local.is_file(), "plain 没有派生 plain.local.yaml"
        assert_no_placeholder(plain_local)


def generate_all_for_multiple_inputs():
    """TC-49；TCOV-54；TM-6 输入个数有效类；DATA-22、DATA-23、DATA-29；ENV-8。"""
    rel = usage_relpath()
    with scratch() as tmp:
        root = tmp / "root"
        write_data23(root)
        cfg = tmp / "eval.yaml"
        write_text(cfg, DATA22)
        write_data29(tmp)

        rc, out, err = call_script(
            rel,
            [norm_path(cfg), norm_path(tmp / "plain")],
            env=_root_env(root),
        )
        assert rc == 0, "多输入应退出 0，实际 %s：%s %s" % (rc, out, err)
        eval_local = tmp / "eval.local.yaml"
        plain_local = tmp / "plain.local.yaml"
        assert eval_local.is_file(), "没有生成 eval.local.yaml"
        assert plain_local.is_file(), "没有生成 plain.local.yaml"
        assert not (tmp / "x.local.yaml").exists(), (
            "没有传 x.yaml 却生成了 x.local.yaml"
        )
        eval_text = assert_no_placeholder(eval_local)
        plain_text = assert_no_placeholder(plain_local)
        root_norm = norm_path(root)
        assert_expected_skill_paths(eval_text, root_norm)
        assert_expected_skill_paths(plain_text, root_norm)
        assert eval_local.read_bytes() == plain_local.read_bytes(), (
            "两份内容相同的输入生成的本地配置不一致，可能互相覆盖"
        )


def check_last_line_without_newline():
    """TC-50；TCOV-55；TM-6 行尾与末行有效类；DATA-23、DATA-27；ENV-8。"""
    rel = usage_relpath()
    with scratch() as tmp:
        root = tmp / "root"
        write_data23(root)
        cfg = tmp / "nolm.yaml"
        write_text(cfg, DATA27)

        rc, out, err = call_script(rel, [norm_path(cfg)], env=_root_env(root))
        assert rc == 1, "末行指向缺失路径应退出 1，实际 %s：%s %s" % (rc, out, err)
        missing_path = (
            norm_path(root)
            + "/.claude/plugins/cache/superpowers-dev/superpowers/7.0.2/skills/nonexistent"
        )
        assert missing_path in err, (
            "stderr 没列出末行的缺失路径 %s：%r" % (missing_path, err)
        )
        assert not local_yaml_files(tmp), "校验失败不应写出本地配置"


def preserve_crlf():
    """TC-51；TCOV-56；TM-6 行尾与末行有效类；DATA-23、DATA-28；ENV-8。"""
    rel = usage_relpath()
    with scratch() as tmp:
        root = tmp / "root"
        write_data23(root)
        cfg = tmp / "crlf.yaml"
        write_text(cfg, DATA28)

        rc, out, err = call_script(rel, [norm_path(cfg)], env=_root_env(root))
        assert rc == 0, "CRLF 输入应退出 0，实际 %s：%s %s" % (rc, out, err)
        local = tmp / "crlf.local.yaml"
        assert local.is_file(), "没有生成 crlf.local.yaml"
        data = local.read_bytes()
        assert data.count(b"\r\n") == DATA28.encode("utf-8").count(b"\r\n"), (
            "生成文件的 CRLF 个数与 DATA-28 不同"
        )
        assert data.count(b"\n") == data.count(b"\r\n"), (
            "生成文件里有不是 CRLF 的换行"
        )
        assert b"@USERPROFILE@" not in data, "生成文件里仍有占位符残留"
        expected = expected_skill_paths(norm_path(root))[0].encode("utf-8")
        assert expected in data, "生成文件里缺少替换后的技能路径"


def write_none_when_one_input_missing_paths():
    """TC-52；TCOV-57；TM-6 无效类（缺失路径聚合）；DATA-22、DATA-23、DATA-24；ENV-8。"""
    rel = usage_relpath()
    with scratch() as tmp:
        root = tmp / "root"
        write_data23(root)
        cfg = tmp / "eval.yaml"
        write_text(cfg, DATA22)
        missing_cfg = tmp / MISSING_CFG_NAME
        write_text(missing_cfg, DATA24)

        rc, out, err = call_script(
            rel,
            [norm_path(cfg), norm_path(missing_cfg)],
            env=_root_env(root),
        )
        assert rc == 1, "有一份缺失路径应退出 1，实际 %s：%s %s" % (rc, out, err)
        missing_path = (
            norm_path(root)
            + "/.claude/plugins/cache/superpowers-dev/superpowers/7.0.2/skills/nonexistent"
        )
        entries = [l for l in err.splitlines() if "（输入：" in l]
        assert len(entries) == 1, "stderr 应只列一条缺失路径：%r" % err
        assert missing_path in entries[0], (
            "stderr 没列出 DATA-24 的缺失路径：%r" % entries[0]
        )
        assert MISSING_CFG_NAME in entries[0], (
            "stderr 没注明缺失路径来自 DATA-24：%r" % entries[0]
        )
        assert not (tmp / "eval.local.yaml").exists(), "DATA-22 的本地配置不应写出"
        assert not (tmp / MISSING_TARGET_NAME).exists(), "DATA-24 的本地配置不应写出"


def keep_existing_target_on_failure():
    """TC-53；TCOV-58；TM-6 已有目标有效类；DATA-22、DATA-23、DATA-24、DATA-31；ENV-8。"""
    rel = usage_relpath()
    with scratch() as tmp:
        root = tmp / "root"
        write_data23(root)
        cfg = tmp / "eval.yaml"
        write_text(cfg, DATA22)
        missing_cfg = tmp / MISSING_CFG_NAME
        write_text(missing_cfg, DATA24)
        target = tmp / MISSING_TARGET_NAME
        write_data31(target)

        rc, out, err = call_script(
            rel, [norm_path(missing_cfg)], env=_root_env(root)
        )
        assert rc == 1, "技能路径缺失应退出 1，实际 %s：%s %s" % (rc, out, err)
        assert target.is_file(), "已有本地配置不见了"
        assert target.read_bytes() == "旧内容标记\n".encode("utf-8"), (
            "失败时已有本地配置内容被改动"
        )
        leftovers = [
            p.name for p in tmp.iterdir()
            if ".tmp." in p.name
        ]
        assert not leftovers, "失败后留下临时文件：%s" % leftovers


def reject_target_equals_input():
    """TC-54；TCOV-59；TM-6 已有目标无效类；DATA-23、DATA-30；ENV-8。"""
    rel = usage_relpath()
    with scratch() as tmp:
        root = tmp / "root"
        write_data23(root)
        write_data30(tmp)
        before = (tmp / "x.local.yaml").read_bytes()

        rc, out, err = call_script(
            rel,
            [norm_path(tmp / "x.local.yaml"), norm_path(tmp / "x.yaml")],
            env=_root_env(root),
        )
        assert rc == 2, "目标撞上输入应退出 2，实际 %s：%s %s" % (rc, out, err)
        assert "目标路径与输入文件相同" in err, (
            "stderr 没指出目标路径与输入文件相同：%r" % err
        )
        assert (tmp / "x.local.yaml").read_bytes() == before, (
            "x.local.yaml 的内容被改写了"
        )
        assert not (tmp / "x.local.local.yaml").exists(), (
            "不应写出 x.local.local.yaml"
        )


TESTS = [
    ("TC-37", "generate_all_configs_on_valid_input", generate_all_configs_on_valid_input),
    ("TC-38", "reject_illegal_args", reject_illegal_args),
    ("TC-39", "reject_target_collision", reject_target_collision),
    ("TC-40", "reject_when_user_dir_unavailable", reject_when_user_dir_unavailable),
    ("TC-41", "list_all_missing_skill_paths", list_all_missing_skill_paths),
    ("TC-42", "reject_target_directory", reject_target_directory),
    ("TC-43", "normalize_user_dir_spellings", normalize_user_dir_spellings),
    ("TC-44", "fallback_to_home", fallback_to_home),
    ("TC-45", "replace_user_dir_with_space_and_ampersand", replace_user_dir_with_space_and_ampersand),
    ("TC-46", "recognize_all_path_value_formats", recognize_all_path_value_formats),
    ("TC-47", "copy_input_without_placeholder", copy_input_without_placeholder),
    ("TC-48", "derive_output_name_from_input_name", derive_output_name_from_input_name),
    ("TC-49", "generate_all_for_multiple_inputs", generate_all_for_multiple_inputs),
    ("TC-50", "check_last_line_without_newline", check_last_line_without_newline),
    ("TC-51", "preserve_crlf", preserve_crlf),
    ("TC-52", "write_none_when_one_input_missing_paths", write_none_when_one_input_missing_paths),
    ("TC-53", "keep_existing_target_on_failure", keep_existing_target_on_failure),
    ("TC-54", "reject_target_equals_input", reject_target_equals_input),
]


if __name__ == "__main__":
    sys.exit(run_suite(TESTS, sys.argv))
