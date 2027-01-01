"""编号检查适配：调用 numbering-manager 的公开 CLI 检查编号并并入报告。"""

import json
import subprocess
import sys
from pathlib import Path

from .. import loader, report, vocab

_SKILL_DIR = Path(__file__).resolve().parents[3]
NUMBERING_SCRIPT = (
    Path(__file__).resolve().parents[4]
    / "numbering-manager" / "scripts" / "numbering.py"
)
MAIN_CONFIG_NAME = "numbering.json"

_RULE_MAP = {
    "format": vocab.RULE_ID_FORMAT,
    "duplicate": vocab.RULE_DUPLICATE_ID,
    "contiguous": vocab.RULE_DEC_SEQ,
    "dangling": vocab.RULE_DANGLING_REF,
}


def config_paths(root: Path) -> list[Path]:
    """只传产出目录的 numbering.json 这一份完整配置；缺了直接报输入错误。

    这份文件由第 0 步从技能目录原样复制（内建七系列）；不回退技能目录模板兜底，
    缺了就提示复制。
    """
    main_cfg = Path(root) / MAIN_CONFIG_NAME
    if not main_cfg.is_file():
        raise loader.InputError(
            f"产出目录缺 {MAIN_CONFIG_NAME}：把本技能目录下的 {MAIN_CONFIG_NAME} "
            f"原样复制到产出目录后再检查（{main_cfg}）"
        )
    return [main_cfg]


def run(root: Path, rep: report.Report) -> None:
    """调 numbering-manager check --json --with-locations，错误映射进统一报告。"""
    script = NUMBERING_SCRIPT
    if not script.is_file():
        raise loader.InputError(f"找不到 numbering-manager 脚本：{script}")
    cmd = [sys.executable, str(script), "check", str(root), "--json",
           "--with-locations"]
    for cfg in config_paths(root):
        cmd.extend(["--config", str(cfg)])
    try:
        proc = subprocess.run(
            cmd, capture_output=True, text=True, encoding="utf-8"
        )
    except OSError as exc:
        raise loader.InputError(f"调用 numbering-manager 失败：{exc}") from exc
    try:
        data = json.loads(proc.stdout)
    except ValueError as exc:
        raise loader.InputError(
            f"numbering-manager 输出不是合法 JSON（退出码 {proc.returncode}）："
            f"{proc.stdout.strip() or proc.stderr.strip()}"
        ) from exc
    if proc.returncode == report.EXIT_USAGE:
        errs = data.get("errors", []) if isinstance(data, dict) else []
        msg = "\n".join(str(e) for e in errs) or f"退出码 {proc.returncode}"
        raise loader.InputError(msg)
    if proc.returncode not in (report.EXIT_OK, report.EXIT_ISSUES) \
            or not isinstance(data, dict):
        raise loader.InputError(
            f"numbering-manager check 执行失败（退出码 {proc.returncode}）："
            f"{proc.stderr.strip()}"
        )
    for item in data.get("errors", []):
        rule = _RULE_MAP.get(item.get("rule", ""), item.get("rule", ""))
        rep.err(
            item.get("file", ""),
            item.get("entry_id", ""),
            item.get("field", ""),
            rule,
            item.get("message", ""),
        )
