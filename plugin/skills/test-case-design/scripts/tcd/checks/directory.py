"""产出目录顶层条目白名单检查（B59）：六 JSON、numbering.json 与 .git 之外不许有别的。"""

from pathlib import Path

from .. import loader, report, vocab
from .numbering_check import MAIN_CONFIG_NAME

ALLOWED_NAMES = frozenset(loader.SIX_FILES) | {MAIN_CONFIG_NAME, ".git"}


def run(root: Path, rep: report.Report) -> None:
    """扫描产出目录顶层：白名单外的文件或目录各报一条 err。"""
    root = Path(root)
    if not root.is_dir():
        return
    for entry in sorted(root.iterdir(), key=lambda path: path.name):
        if entry.name in ALLOWED_NAMES:
            continue
        kind = "目录" if entry.is_dir() else "文件"
        rep.err(
            entry.name,
            "",
            "",
            vocab.RULE_DIR_EXTRA,
            f"产出目录顶层只允许六个固定 JSON、{MAIN_CONFIG_NAME} 与 .git，"
            f"多出{kind}「{entry.name}」；本次写入的临时产物删掉，"
            "用户原有的文件请用户处理",
        )
