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
