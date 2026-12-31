"""退出码常量、非 BMP 安全替换、统一打印与原子 JSON 写文件。"""

import json
import os
import re
import tempfile
from pathlib import Path
from typing import Any

EXIT_OK = 0
EXIT_ISSUES = 1
EXIT_USAGE = 2
EXIT_REROUTE = 3

_UNSAFE_RE = re.compile(r"[\U00010000-\U0010FFFF\uFE0F]")


def safe_text(text: str) -> str:
    """把码点 > 0xFFFF 或 == 0xFE0F 的字符换成 <U+XXXX> 记号。"""
    return _UNSAFE_RE.sub(lambda m: f"<U+{ord(m.group(0)):04X}>", text)


def prefer_utf8(stream: Any) -> None:
    """非终端且编码不是 UTF-8 时，把流改成按 UTF-8 输出；无法 reconfigure 的放过。"""
    isatty = getattr(stream, "isatty", None)
    if callable(isatty) and isatty():
        return
    encoding = (getattr(stream, "encoding", "") or "").lower().replace("-", "")
    if encoding == "utf8":
        return
    reconfigure = getattr(stream, "reconfigure", None)
    if reconfigure is not None:
        reconfigure(encoding="utf-8")


def emit(text: str) -> None:
    """经 safe_text 后写到 stdout；不以换行结尾时补一个换行。"""
    result = safe_text(text)
    print(result, end="")
    if not result.endswith("\n"):
        print()


def write_json(path: Path, data: Any) -> None:
    """先在目标同目录写临时文件，再 os.replace 到目标；失败删除临时文件。"""
    path = Path(path)
    text = safe_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n")
    fd, tmp = tempfile.mkstemp(dir=path.parent, prefix=".tcd-", suffix=".tmp")
    try:
        try:
            handle = os.fdopen(fd, "w", encoding="utf-8", newline="\n")
        except BaseException:
            try:
                os.close(fd)
            except OSError:
                pass
            raise
        with handle:
            handle.write(text)
        os.replace(tmp, path)
    except BaseException:
        try:
            os.unlink(tmp)
        except OSError:
            pass
        raise


class Issue:
    """一条机械检查问题记录：需求固定的报告六要素。"""

    __slots__ = ("file", "entry_id", "field", "rule", "level", "message")

    def __init__(
        self,
        file: str,
        entry_id: str,
        field: str,
        rule: str,
        level: str,
        message: str,
    ) -> None:
        self.file = file
        self.entry_id = entry_id
        self.field = field
        self.rule = rule
        self.level = level
        self.message = message

    def to_dict(self) -> dict[str, str]:
        """按下发顺序输出六键字典。"""
        return {
            "file": self.file,
            "entry_id": self.entry_id,
            "field": self.field,
            "rule": self.rule,
            "level": self.level,
            "message": self.message,
        }


def _format_issue_line(issue: Issue) -> str:
    """单条 issue 的人读行：err 与 warn 共用同一格式。"""
    return (
        f"[{issue.level}] {issue.rule} {issue.file} "
        f"{issue.entry_id or '-'} {issue.field or '-'}："
        f"{issue.message}"
    )


class Report:
    """一次检查的 issue 追加容器，产出人读文本与 JSON 报告。"""

    def __init__(self) -> None:
        self.issues: list[Issue] = []
        self.coverage_lines: list[str] = []

    def coverage(self, text: str) -> None:
        """追加一行覆盖率文本；不创建 Issue，不影响退出码。"""
        self.coverage_lines.append(text)

    def err(
        self,
        file: str,
        entry_id: str,
        field: str,
        rule: str,
        message: str,
    ) -> None:
        self.issues.append(Issue(file, entry_id, field, rule, "err", message))

    def warn(
        self,
        file: str,
        entry_id: str,
        field: str,
        rule: str,
        message: str,
    ) -> None:
        self.issues.append(Issue(file, entry_id, field, rule, "warn", message))

    @property
    def has_errors(self) -> bool:
        return any(issue.level == "err" for issue in self.issues)

    def exit_code(self) -> int:
        return EXIT_ISSUES if self.has_errors else EXIT_OK

    def format_text(self) -> str:
        errs = [issue for issue in self.issues if issue.level == "err"]
        warns = [issue for issue in self.issues if issue.level == "warn"]
        lines = [f"机械检查：{len(errs)} 个错误，{len(warns)} 个提示。"]
        if self.coverage_lines:
            lines.append("覆盖率：")
            for line in self.coverage_lines:
                lines.append(f"  {line}")
        for issue in errs:
            lines.append(_format_issue_line(issue))
        if warns:
            lines.append("")
            lines.append("[提示]")
            for issue in warns:
                lines.append(_format_issue_line(issue))
        return "\n".join(lines) + "\n"

    def to_json(self) -> dict[str, Any]:
        return {"issues": [issue.to_dict() for issue in self.issues]}
