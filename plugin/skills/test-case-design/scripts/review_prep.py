#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""给第 6 步复查准备只读材料：候选预筛、旧口径残留扫描与变更清单。

用法：

    python review_prep.py scan-legacy <产出目录> --keyword <词> [--keyword <词> ...]
    python review_prep.py prefilter <产出目录> [--basis <路径> ...]
    python review_prep.py diff <产出目录> [--base <git 修订>] [--head <git 修订>]

只读：不写盘、不建目录、不执行被测程序，唯一输出是 stdout 上的文本。结果交给
主流程与人复核，**不参与退码门禁**。退出码只表示命令有没有跑成：0 命令跑完
（包括有命中、无命中）；2 用法不对或输入读不到。
"""

import re
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import check_docs as cd  # noqa: E402  同目录复用六份文档名与输出转义，不另写一份


def _print_usage() -> int:
    """打印三行用法并返回 2（用法错误的统一出口）。"""
    print(cd.safe_text(
        "用法：python review_prep.py scan-legacy <产出目录> --keyword <词> [--keyword <词> ...]"))
    print(cd.safe_text(
        "      python review_prep.py prefilter <产出目录> [--basis <路径> ...]"))
    print(cd.safe_text(
        "      python review_prep.py diff <产出目录> [--base <git 修订>] [--head <git 修订>]"))
    return 2


def _read_docs(root: Path) -> dict[str, str]:
    """按 cd.DOCS 顺序以 UTF-8 严格读六份文档。

    缺目录打印「读不到目录：…」，缺文件或不是 UTF-8 打印「读不了文档（不是 UTF-8
    或读不到）：<文件名>」；两种失败都返回空字典，调用方据此返回 2。六份齐全时
    返回值有六个键（某份内容为空串也算读到了）。
    """
    if not root.is_dir():
        print(cd.safe_text("读不到目录：%s" % root))
        return {}
    texts = {}
    for name in cd.DOCS:
        path = root / name
        try:
            if not path.is_file():
                raise OSError("not a file")
            texts[name] = path.read_text(encoding="utf-8")
        except (OSError, UnicodeDecodeError):
            print(cd.safe_text("读不了文档（不是 UTF-8 或读不到）：%s" % name))
            return {}
    return texts


def _cmd_scan_legacy(root: Path, keywords: list[str]) -> int:
    """在六份文档里逐行做字面子串查找（区分大小写），命中按文件、行号列出。"""
    texts = _read_docs(root)
    if not texts:
        return 2
    # 同一关键词重复传入只算一次，保留首次出现的参数顺序
    uniq = list(dict.fromkeys(keywords))
    hit = False
    for name in cd.DOCS:
        for lineno, line in enumerate(texts[name].splitlines(), 1):
            for kw in uniq:
                if kw in line:
                    hit = True
                    print(cd.safe_text("%s:%d：%s" % (name, lineno, kw)))
    if not hit:
        print(cd.safe_text("未命中"))
    return 0


def _parse_scan_legacy(args: list[str]) -> tuple[Path, list[str]] | None:
    """解析 scan-legacy 的参数；用法不对返回 None（由调用方打印用法）。"""
    root = None
    keywords = []
    i = 0
    while i < len(args):
        token = args[i]
        if token == "--keyword":
            if (i + 1 >= len(args) or args[i + 1] == ""
                    or args[i + 1] == "--keyword"):
                return None
            keywords.append(args[i + 1])
            i += 2
            continue
        if token.startswith("-") or root is not None:
            return None
        root = Path(token)
        i += 1
    if root is None or not keywords or any(kw == "" for kw in keywords):
        return None
    return root, keywords


# ---------------------------------------------------------------------------
# prefilter：候选预筛（阶段设计 4.1）
# ---------------------------------------------------------------------------

_B1_TITLE = "== B1 要读执行过程层用例与附带动作候选 =="
_B2_TITLE = "== B2 回复措辞 / stdout 文本 / 字面量与析取式候选 =="
_B3_TITLE = "== B3 输入转述 / 分桶 / 指代词候选 =="
_B4_TITLE = "== B4 无关动作与夹具差集候选 =="
_B16_TITLE = "== B16 TM E 编号与 TCOV 对齐候选 =="
_C10_TITLE = "== C10 字面值预筛 =="
_C2_TITLE = "== C2 疑似附带动作且 DEC 未提 TC 候选 =="
_C8_TITLE = "== C8 TCOV ↔ TC 对照视图 =="

# --basis 指目录时只读这些后缀的常规文件；直接指文件时按参数原样读
_BASIS_SUFFIXES = {".md", ".txt", ".py", ".json", ".yaml", ".yml"}

# 公共前置条件段之外，B1～B4 的词表与正则（阶段设计 4.1 第 1～4 条）
_B1_CONNECT_PATTERNS = ("同时", "另外", "此外", "并提示", "并说明", "并告知", "附带",
                        "顺带", "顺便", "还会", "也会", "并且", "以及", "还会?提示",
                        "还要?(提示|输出|打印|说明)")
_B1_OBJECT_PATTERNS = ("提示语", "进度", "日志", "log", "stdout", "回复里(还|也)",
                       "顺带输出", "额外打印")

_B2_REPLY_WORDS = ("回复", "回答", "措辞", "话术", "原话", "原句", "逐字", "一字不差",
                   "复述", "说出", "讲出", "声明", "向用户说明", "向用户报告",
                   "向用户询问", "告诉用户", "提示用户", "回复里明确")
_B2_STDOUT_WORDS = ("stdout", "标准输出", "输出文本", "输出包含", "输出恰", "message",
                    "提示信息", "报错文案", "错误信息")
_B2_DISJUNCTION_WORDS = ("回复", "说明", "提示", "告诉", "报告", "询问")
_B2_LITERAL_RES = (re.compile(r"`([^`\n]+)`"), re.compile(r"“([^”\n]+)”"),
                   re.compile(r"「([^」\n]+)」"), re.compile(r'"([^"\n]+)"'))

_B3_TRANSCRIBE_RE = re.compile(r"用户提出[：:]|用户说[：:]|用户要求[：:]|询问被测")
_B3_FLAG_RE = re.compile(r"(?:^|\s)--?[A-Za-z][\w-]*")
_B3_CMD_START_RE = re.compile(r"^\s*(?:python3?|pytest|uv\s+run|bash|node)\b")
_B3_FUNC_CALL_RE = re.compile(r"[A-Za-z_][A-Za-z0-9_.]*\s*\(")
_B3_QUOTE_RES = (re.compile(r"`[^`\n]+`"), re.compile(r"“[^”\n]+”"),
                 re.compile(r"「[^」\n]+」"), re.compile(r'"[^"\n]+"'))
_B3_CORE_WORDS = ("这段", "这一段", "上面那段", "上面这段", "下面这段", "下面那段",
                  "那段", "该段", "此段", "这段文字", "上述这段")
_B3_SECOND_WORDS = ("上面那份", "上面那份样本", "那份样本", "这篇", "那篇", "该文件",
                    "上述文件", "上面提到的", "如前所述", "上述", "前文", "下文")
_B3_COLON_LONG_MIN = 20
_B3_QUOTE_LITERAL_MAX_LEAD = 12

_B4_ACTION_WORDS = (
    ("编译构建", ("编译", "构建", "build", "cargo build", "go build", "gcc", "clang",
                  "make", "tsc")),
    ("运行测试", ("运行测试", "跑测试", "执行测试套件", "运行全部测试", "跑一遍测试",
                  "pytest", "npm test", "go test", "unittest", "回归测试",
                  "另运行脚本验证", "另外执行一遍看")),
    ("安装工具链", ("安装", "装一下", "pip install", "pip3 install", "npm install",
                    "apt install", "apt-get install", "brew install", "工具链",
                    "编译器", "必须联网下载")),
    ("写实现或测试", ("写实现", "实现代码", "编写实现", "写代码", "修改源码",
                      "改被测源码", "改源码", "写测试", "编写测试用例代码")),
    ("找源码", ("找源码", "查找源码", "搜索源码", "读源码", "读一下源码", "查看源码",
                "阅读源码", "源码文件")),
)
_B4_JUDGE_WORDS = ("另外", "此外", "同时", "判官还需", "还要核对", "一并检查")
_B4_ABS_PATH_RE = re.compile(
    r"[A-Za-z]:[\\/][^\s`|，。；]+\.(?:py|js|ts|java|go|rs|c|cpp|h)")
_B4_REL_PATH_RE = re.compile(r"[\w./-]+\.(?:py|js|ts|java|go|rs)")
_B4_CODE_SPAN_RE = re.compile(r"`[^`\n]+`")

# B16、C10、C8 的正则（阶段设计 4.1 第 5～8 条）
_E_NUM_RE = re.compile(r"E(\d+)")
_TM_NUM_RE = re.compile(r"TM-(\d+)")
_C10_CODE_RE = re.compile(r"\b[A-Z][A-Z0-9_]{2,}\b")
_C10_EXIT_RES = (re.compile(r"退出码[为是]?\s*(\d+)"),
                 re.compile(r"exit code\s*(\d+)"))
_C8_WORD_RE = re.compile(r"[A-Za-z_][A-Za-z0-9_]{2,}")
_C8_CODE_RE = re.compile(r"[A-Z][A-Z0-9_]{2,}")


def _alt_regex(patterns):
    """把词表拼成一条正则：较长的模式排前面，避免短词先吃掉长词的开头。"""
    ordered = sorted(patterns, key=len, reverse=True)
    return re.compile("|".join(ordered))


_B1_CONNECT_RE = _alt_regex(_B1_CONNECT_PATTERNS)
_B1_OBJECT_RE = _alt_regex(_B1_OBJECT_PATTERNS)
_B3_CORE_RE = _alt_regex(_B3_CORE_WORDS)
_B3_ANAPHORA_RE = _alt_regex(_B3_CORE_WORDS + _B3_SECOND_WORDS)


def _push(out: list[str], seen: set[str], line: str) -> None:
    """同一候选只收一次（同 TC 同分句同内容只出一条）。"""
    if line not in seen:
        seen.add(line)
        out.append(line)


def _cell(head: list[str], row: list[str], name: str) -> str:
    """按表头取一格；没有这一栏或行短了都当空串。"""
    if name not in head:
        return ""
    i = head.index(name)
    return row[i] if i < len(row) else ""


def _sentences(text: str) -> list[str]:
    """按 `。；;`、换行、①-⑩ 与 `1）` 这类序号记号切分句（阶段设计 4.1 第 1 条）。"""
    if not text:
        return []
    return [p.strip() for p in re.split(r"[。；;\n①-⑩]|\d+[）)]", text) if p.strip()]


def _parse_prefilter(args: list[str]):
    """解析 prefilter 的 1 个目录与可重复 --basis 选项；用法不对返回 None。"""
    root = None
    basis: list[str] = []
    i = 0
    while i < len(args):
        token = args[i]
        if token == "--basis":
            if (i + 1 >= len(args) or args[i + 1] == ""
                    or args[i + 1].startswith("-")):
                return None
            basis.append(args[i + 1])
            i += 2
            continue
        if token.startswith("-") or root is not None:
            return None
        root = Path(token)
        i += 1
    if root is None:
        return None
    return root, basis


def _read_basis(paths: list[str]) -> tuple[bool, list[str]]:
    """读 --basis 给的依据文本：显式文件严格按 UTF-8 读，目录递归读后缀合规的常规文件。

    显式文件读不了或不是 UTF-8 打印原因并返回 False（调用方退 2）；目录里读不了的
    文件跳过后打一行说明，不中断。路径不存在打印原因并返回 False。
    """
    texts: list[str] = []
    for raw in paths:
        p = Path(raw)
        if p.is_dir():
            try:
                entries = sorted(p.rglob("*"))
            except OSError as exc:
                print(cd.safe_text("读不了依据目录：%s（%s）" % (raw, exc)))
                return False, []
            for f in entries:
                try:
                    if not f.is_file() or f.suffix.lower() not in _BASIS_SUFFIXES:
                        continue
                    texts.append(f.read_text(encoding="utf-8"))
                except (OSError, UnicodeDecodeError):
                    print(cd.safe_text("跳过读不了的文件：%s" % f))
            continue
        if not p.is_file():
            print(cd.safe_text("读不到依据路径：%s" % raw))
            return False, []
        try:
            texts.append(p.read_text(encoding="utf-8"))
        except (OSError, UnicodeDecodeError):
            print(cd.safe_text("读不了依据文件（不是 UTF-8 或读不到）：%s" % raw))
            return False, []
    return True, texts


def _public_preconditions(text: str) -> list[tuple[int, str]]:
    r"""定位用例文档里表外的公共前置条件段（阶段设计 4.1 公共规则）。

    逐行扫描：strip 后以 `|` 开头的表格行不参与；非表格行含字面「前置条件」时
    开一个块，块延续到空行、下一个 `#{1,6}\s` 标题行或下一个表格行之前。
    整块去首尾空白后非空才收，返回 [(起始行号, 块文本)]。
    """
    blocks: list[tuple[int, str]] = []
    cur_start = None
    cur_lines: list[str] = []

    def flush():
        nonlocal cur_start, cur_lines
        if cur_start is not None:
            body = "\n".join(cur_lines).strip()
            if body:
                blocks.append((cur_start, body))
        cur_start = None
        cur_lines = []

    for lineno, raw in enumerate(text.splitlines(), 1):
        s = raw.strip()
        is_table = s.startswith("|")
        is_heading = re.match(r"^#{1,6}\s", raw) is not None
        if cur_start is not None and (not s or is_table or is_heading):
            flush()
        if cur_start is None:
            if s and not is_table and "前置条件" in raw:
                cur_start = lineno
                cur_lines = [raw]
            continue
        cur_lines.append(raw)
    flush()
    return blocks


def _case_rows(case_tables) -> list[dict]:
    """把用例表的 TC 行摊平，按 TC 数字升序（同号保持来源顺序）。"""
    rows = []
    for head, body in case_tables:
        id_col = "唯一标识符" if "唯一标识符" in head else (head[0] if head else "")
        for row in body:
            if not row:
                continue
            m = re.fullmatch(r"TC-(\d+)", _cell(head, row, id_col).strip())
            if not m:
                continue
            rows.append({"n": int(m.group(1)), "head": head, "row": row})
    rows.sort(key=lambda it: it["n"])
    return rows


def _find_hits(text: str, pattern) -> list[str]:
    """正则命中原文，去重保序。"""
    out = []
    seen = set()
    for m in pattern.finditer(text):
        s = m.group(0)
        if s not in seen:
            seen.add(s)
            out.append(s)
    return out


def _merge_hits(*groups) -> list[str]:
    out = []
    seen = set()
    for group in groups:
        for s in group:
            if s not in seen:
                seen.add(s)
                out.append(s)
    return out


def _b1_candidates(rows: list[dict]):
    """B1 的附带动作候选：[(TC 号, 命中词列表, 分句)]，按 TC 升序、来源顺序去重。"""
    out = []
    seen = set()
    for it in rows:
        layer = _cell(it["head"], it["row"], cd.LAYER_COL).strip()
        if not layer.startswith("要读执行过程"):
            continue
        expected = _cell(it["head"], it["row"], "预期结果")
        for sent in _sentences(expected):
            hits = _merge_hits(_find_hits(sent, _B1_CONNECT_RE),
                               _find_hits(sent, _B1_OBJECT_RE))
            if hits:
                key = (it["n"], sent, tuple(hits))
                if key in seen:
                    continue
                seen.add(key)
                out.append((it["n"], hits, sent))
    return out


def _b1_lines(case_text: str, parsed, candidates) -> list[str]:
    """B1：要读执行过程层用例的附带动作候选，段末列层次栏未取到的用例。"""
    lines: list[str] = []
    seen: set[str] = set()
    for n, hits, sent in candidates:
        _push(lines, seen, "附带动作候选｜TC-%d｜命中词：%s｜分句：%s"
              % (n, "、".join(hits), sent))
    if not lines:
        lines.append("（无）")
    missing = sorted(set(cd.defined(parsed, case_text, cd.CASE_COLS, "TC-"))
                     - set(cd.case_layers(parsed)))
    if missing:
        lines.append("层次栏未取到的用例："
                     + "、".join("TC-%d" % n for n in missing))
    return lines


def _b2_literals(text: str) -> list[str]:
    """从一段预期结果里提取引号/反引号字面量，按原文出现顺序去重。"""
    found = []
    for pat in _B2_LITERAL_RES:
        for m in pat.finditer(text):
            val = m.group(1).strip()
            if len(val) >= 2:
                found.append((m.start(), m.end(), val))
    found.sort(key=lambda t: (t[0], t[1]))
    out, seen = [], set()
    for _, _, val in found:
        if val not in seen:
            seen.add(val)
            out.append(val)
    return out


def _basis_status(value: str, basis_blob: str | None) -> str:
    """字面量在依据合集里的出现次数：未给 --basis 时未核对。"""
    if basis_blob is None:
        return "未核对"
    n = basis_blob.count(value)
    return "是（%d 次）" % n if n else "否（0 次）"


def _b2_parts(rows: list[dict], basis_blob: str | None):
    text_lines, literal_lines, disj_lines = [], [], []
    seen_t, seen_l, seen_d = set(), set(), set()
    for it in rows:
        n = it["n"]
        head, row = it["head"], it["row"]
        layer = _cell(head, row, cd.LAYER_COL).strip()
        expected = _cell(head, row, "预期结果")
        for sent in _sentences(expected):
            reply = [w for w in _B2_REPLY_WORDS if w in sent]
            stdout = [w for w in _B2_STDOUT_WORDS if w in sent]
            hits = _merge_hits(reply, stdout)
            if hits:
                _push(text_lines, seen_t,
                      "文本候选｜TC-%d｜层：%s｜命中词：%s｜分句：%s"
                      % (n, layer, "、".join(hits), sent))
            if "或" in sent and any(w in sent for w in _B2_DISJUNCTION_WORDS):
                _push(disj_lines, seen_d, "析取式｜TC-%d｜分句：%s" % (n, sent))
        for val in _b2_literals(expected):
            _push(literal_lines, seen_l,
                  "字面量｜TC-%d｜值：「%s」｜在依据中出现：%s"
                  % (n, val, _basis_status(val, basis_blob)))
    return text_lines, literal_lines, disj_lines


def _b3_quote_spans(text: str) -> int:
    """成对引号/反引号代码段的个数。"""
    return sum(len(pat.findall(text)) for pat in _B3_QUOTE_RES)


def _b3_has_long_after_colon(text: str) -> bool:
    """冒号后面（到行末）去掉空白是否达到长文本门槛。"""
    for m in re.finditer(r"[：:]([^\n]*)", text):
        tail = re.sub(r"\s+", "", m.group(1))
        if len(tail) >= _B3_COLON_LONG_MIN:
            return True
    return False


def _b3_bucket(cell: str) -> tuple[str, list[str]]:
    """粗分桶：按整格特征定一个形态，特征列列出全部命中特征。"""
    feats: list[str] = []
    if _B3_FLAG_RE.search(cell):
        feats.append("旗标")
    if _B3_CMD_START_RE.search(cell):
        feats.append("命令开头")
    if _B3_FUNC_CALL_RE.search(cell):
        feats.append("函数调用")
    if any(pat.search(cell) for pat in _B3_QUOTE_RES):
        outside = cell
        for pat in _B3_QUOTE_RES:
            outside = pat.sub("", outside)
        if len(re.sub(r"\s+", "", outside)) <= _B3_QUOTE_LITERAL_MAX_LEAD:
            feats.append("成对引号")
    if any(f in feats for f in ("旗标", "命令开头", "函数调用")):
        shape = "命令行/代码"
    elif "成对引号" in feats:
        shape = "引号字面"
    else:
        shape = "自然语言"
    return shape, feats


def _b3_anaphora_lines(text: str, tc_label: str, col_label: str) -> list[str]:
    lines = []
    for sent in _sentences(text):
        for m in _B3_ANAPHORA_RE.finditer(sent):
            lines.append("指代词｜%s｜栏：%s｜命中词：%s｜所在句：%s"
                         % (tc_label, col_label, m.group(0), sent))
    return lines


def _b3_multi_line(text: str, tc_label: str, col_label: str):
    """同一格含核心指代词且命中多候选特征时的一条候选。"""
    if not _B3_CORE_RE.search(text):
        return None
    feats = []
    if _b3_has_long_after_colon(text):
        feats.append("冒号后长文本")
    if _b3_quote_spans(text) >= 2:
        feats.append("两个及以上代码块/引号段")
    if not feats:
        return None
    return "多候选文本块｜%s｜栏：%s｜特征：%s" % (tc_label, col_label, "、".join(feats))


def _b3_parts(rows: list[dict], public: list[tuple[int, str]]):
    trans_lines, bucket_lines, anaphora_lines, multi_lines = [], [], [], []
    seen_t, seen_b, seen_a, seen_m = set(), set(), set(), set()
    for it in rows:
        n = it["n"]
        head, row = it["head"], it["row"]
        inp = _cell(head, row, "输入")
        for sent in _sentences(inp):
            if _B3_TRANSCRIBE_RE.search(sent):
                _push(trans_lines, seen_t, "转述候选｜TC-%d｜分句：%s" % (n, sent))
        shape, feats = _b3_bucket(inp)
        _push(bucket_lines, seen_b,
              "分桶｜TC-%d｜形态：%s｜特征：%s"
              % (n, shape, "、".join(feats) if feats else "无"))
        cells = [("输入", inp)]
        if "前置条件" in head:
            cells.append(("前置条件", _cell(head, row, "前置条件")))
        for col_label, cell in cells:
            for line in _b3_anaphora_lines(cell, "TC-%d" % n, col_label):
                _push(anaphora_lines, seen_a, line)
            mline = _b3_multi_line(cell, "TC-%d" % n, col_label)
            if mline:
                _push(multi_lines, seen_m, mline)
    for start, block in public:
        col_label = "公共前置条件（L%d）" % start
        for line in _b3_anaphora_lines(block, "（公共）", col_label):
            _push(anaphora_lines, seen_a, line)
        mline = _b3_multi_line(block, "（公共）", col_label)
        if mline:
            _push(multi_lines, seen_m, mline)
    return trans_lines, bucket_lines, anaphora_lines, multi_lines


def _b4_sentence_hits(sent: str, col_label: str) -> list[tuple[str, list[str]]]:
    """一句里的动作词表/路径正则命中（按类别分组），预期结果另加判官多余动作。"""
    found = []
    for category, words in _B4_ACTION_WORDS:
        hits = [w for w in words if w in sent]
        if category == "找源码":
            hits.extend(m.group(0) for m in _B4_ABS_PATH_RE.finditer(sent))
            hits.extend(m.group(0) for m in _B4_REL_PATH_RE.finditer(sent))
        hits = list(dict.fromkeys(hits))
        if hits:
            found.append((category, hits))
    if col_label == "预期结果":
        hits = []
        for word in _B4_JUDGE_WORDS:
            for m in re.finditer(re.escape(word), sent):
                before = sent[:m.start()].rstrip()
                if not before or before[-1] in "，,：:（(":
                    hits.append(word)
                    break
        if hits:
            found.append(("判官多余动作", hits))
    return found


def _b4_precond_list_line(text: str, tc_label: str, col_label: str):
    """前置条件清单化：反引号独立标识符 > 5 个或含代码围栏。"""
    if not text:
        return None
    has_fence = "```" in text
    count = len(_B4_CODE_SPAN_RE.findall(text))
    if not has_fence and count <= 5:
        return None
    details = []
    if has_fence:
        details.append("代码围栏")
    if count > 5:
        details.append("反引号独立标识符 %d 个" % count)
    flat = " ".join(text.splitlines()).strip()
    return ("动作候选｜%s｜栏：%s｜类别：前置条件清单化｜命中：%s｜分句：%s"
            % (tc_label, col_label, "、".join(details), flat))


def _b4_parts(rows: list[dict], public: list[tuple[int, str]]):
    action_lines, diff_lines = [], []
    seen_a, seen_d = set(), set()
    for it in rows:
        n = it["n"]
        head, row = it["head"], it["row"]
        for col_name in ("输入", "预期结果", "前置条件"):
            if col_name not in head:
                continue
            cell = _cell(head, row, col_name)
            for sent in _sentences(cell):
                for category, hits in _b4_sentence_hits(sent, col_name):
                    _push(action_lines, seen_a,
                          "动作候选｜TC-%d｜栏：%s｜类别：%s｜命中：%s｜分句：%s"
                          % (n, col_name, category, "、".join(hits), sent))
            if col_name == "前置条件":
                line = _b4_precond_list_line(cell, "TC-%d" % n, col_name)
                if line:
                    _push(action_lines, seen_a, line)
    for start, block in public:
        col_label = "公共前置条件（L%d）" % start
        for sent in _sentences(block):
            for category, hits in _b4_sentence_hits(sent, col_label):
                _push(action_lines, seen_a,
                      "动作候选｜（公共）｜栏：%s｜类别：%s｜命中：%s｜分句：%s"
                      % (col_label, category, "、".join(hits), sent))
        line = _b4_precond_list_line(block, "（公共）", col_label)
        if line:
            _push(action_lines, seen_a, line)
    pub_text = "\n".join(block for _, block in public)
    for it in rows:
        n = it["n"]
        head, row = it["head"], it["row"]
        inp = _cell(head, row, "输入")
        pre = _cell(head, row, "前置条件")
        expected = _cell(head, row, "预期结果")
        cite = "\n".join((inp, pre, pub_text))
        data_in = cd.referenced(cite, "DATA-") - cd.referenced(expected, "DATA-")
        env_in = cd.referenced(cite, "ENV-") - cd.referenced(expected, "ENV-")
        if data_in or env_in:
            parts = (["DATA-%d" % k for k in sorted(data_in)]
                     + ["ENV-%d" % k for k in sorted(env_in)])
            _push(diff_lines, seen_d, "夹具差集｜TC-%d｜引用但预期结果未提：%s"
                  % (n, "、".join(parts)))
    return action_lines, diff_lines


def _tcov_rows(coverage_tables) -> list[dict]:
    """把覆盖项表（COV_COLS）的 TCOV 行摊平，按 TCOV 数字升序（同号保持来源顺序）。"""
    rows = []
    for head, body in coverage_tables:
        for row in body:
            if not row:
                continue
            m = re.fullmatch(r"TCOV-(\d+)", _cell(head, row, "唯一标识符").strip())
            if not m:
                continue
            rows.append({"n": int(m.group(1)), "head": head, "row": row})
    rows.sort(key=lambda it: it["n"])
    return rows


def _e_list(nums) -> str:
    """E 编号列表的显示文字：E1、E2；空集合写（无）。"""
    return "、".join("E%d" % x for x in nums) if nums else "（无）"


def _b16_lines(model_text: str, coverage_tables) -> list[str]:
    """B16：TM 块内 E 编号重复/缺号、TCOV 两格不一致、E->TCOV 对齐与偏移候选。"""
    blocks = cd.doc_blocks(model_text, "TM-")
    tm_entries = []
    for b in blocks:
        found = [int(x) for x in _E_NUM_RE.findall(b["text"])]
        tm_entries.append({
            "id": b["id"],
            "start": b["start"],
            "found": found,
            "uniq": list(dict.fromkeys(found)),
        })
    with_e = [t for t in tm_entries if t["uniq"]]
    if not with_e:
        return ["（无）"]

    basic_lines: list[str] = []
    align_lines: list[str] = []
    offset_lines: list[str] = []
    skip_lines: list[str] = []
    seen_basic, seen_align, seen_offset, seen_skip = set(), set(), set(), set()

    e_to_tcov: dict = {}
    tcov_lines: list[str] = []
    seen_tcov: set[str] = set()
    for it in _tcov_rows(coverage_tables):
        n = it["n"]
        head, row = it["head"], it["row"]
        desc = _cell(head, row, "描述")
        trace = _cell(head, row, "可追溯性")
        desc_es = sorted({int(x) for x in _E_NUM_RE.findall(desc)})
        trace_es = sorted({int(x) for x in _E_NUM_RE.findall(trace)})
        if set(desc_es) != set(trace_es):
            _push(tcov_lines, seen_tcov,
                  "TCOV-%d｜描述：%s｜可追溯性：%s"
                  % (n, _e_list(desc_es), _e_list(trace_es)))
        row_es = set(desc_es) | set(trace_es)
        row_tms = {int(x) for x in _TM_NUM_RE.findall(trace)}
        if not row_tms:
            row_tms = {int(x) for x in _TM_NUM_RE.findall(" ".join(row))}
        for tm_key in row_tms:
            for e in row_es:
                e_to_tcov.setdefault((tm_key, e), set()).add(n)

    ordered = sorted(with_e, key=lambda t: (t["id"], t["start"]))
    for t in ordered:
        tid = t["id"]
        uniq = t["uniq"]
        found = t["found"]
        dup = sorted({e for e in uniq if found.count(e) > 1})
        if dup:
            _push(basic_lines, seen_basic,
                  "TM-%d｜重复：%s" % (tid, "、".join("E%d" % e for e in dup)))
        lo, hi = min(uniq), max(uniq)
        if hi > lo and hi - lo <= cd.COVER_SPAN_MAX:
            missing = [e for e in range(lo, hi + 1) if e not in set(uniq)]
            if missing:
                _push(basic_lines, seen_basic,
                      "TM-%d｜缺号：E%d～E%d 中缺 %s"
                      % (tid, lo, hi, "、".join("E%d" % e for e in missing)))

        def tcovs_for(e):
            return sorted(e_to_tcov.get((tid, e), set()))

        pairs = []
        all_single = True
        for e in sorted(uniq):
            tcovs = tcovs_for(e)
            if not tcovs:
                _push(align_lines, seen_align,
                      "TM-%d｜E%d｜无对应 TCOV" % (tid, e))
            elif len(tcovs) > 1:
                _push(align_lines, seen_align,
                      "TM-%d｜E%d｜被多条 TCOV 对应：%s"
                      % (tid, e, "、".join("TCOV-%d" % x for x in tcovs)))
            if len(tcovs) != 1:
                all_single = False
            else:
                pairs.append((e, tcovs[0]))
        if all_single and len(pairs) >= 2:
            diffs = [tcov - e for e, tcov in pairs]
            for i in range(1, len(pairs)):
                if diffs[i] != diffs[i - 1]:
                    e0, t0 = pairs[i - 1]
                    e1, t1 = pairs[i]
                    _push(offset_lines, seen_offset,
                          "偏移突变候选：E%d->TCOV-%d（差 %d）→ "
                          "E%d->TCOV-%d（差 %d）"
                          % (e0, t0, diffs[i - 1], e1, t1, diffs[i]))

    for t in sorted((t for t in tm_entries if not t["uniq"]),
                    key=lambda t: (t["id"], t["start"])):
        _push(skip_lines, seen_skip, "TM-%d｜未识别到 E 编号，跳过" % t["id"])

    lines = basic_lines + tcov_lines + align_lines + offset_lines + skip_lines
    return lines or ["（无）"]


def _c10_lines(rows: list[dict], basis_blob) -> list[str]:
    """C10：每条用例预期结果里的错误码、引号字面量与退出码，加依据出现状态。"""
    lines: list[str] = []
    seen: set[str] = set()
    for it in rows:
        n = it["n"]
        expected = _cell(it["head"], it["row"], "预期结果")
        codes = list(dict.fromkeys(_C10_CODE_RE.findall(expected)))
        literals = _b2_literals(expected)
        exit_hits = []
        for pat in _C10_EXIT_RES:
            for m in pat.finditer(expected):
                exit_hits.append((m.start(), m.group(1)))
        exit_hits.sort()
        exits = list(dict.fromkeys(v for _, v in exit_hits))
        for value in codes:
            _push(lines, seen,
                  "字面值｜TC-%d｜类别：错误码｜值：%s｜在依据中出现：%s"
                  % (n, value, _basis_status(value, basis_blob)))
        for value in literals:
            _push(lines, seen,
                  "字面值｜TC-%d｜类别：引号字面量｜值：%s｜在依据中出现：%s"
                  % (n, value, _basis_status(value, basis_blob)))
        for value in exits:
            _push(lines, seen,
                  "字面值｜TC-%d｜类别：退出码｜值：%s｜在依据中出现：%s"
                  % (n, value, _basis_status(value, basis_blob)))
    return lines or ["（无）"]


def _c2_lines(b1_candidates, decision_text: str) -> list[str]:
    """C2：B1 有附带动作候选、但该 TC 编号在决策依据全文未出现。"""
    refs = cd.referenced(decision_text, "TC-")
    lines: list[str] = []
    seen: set[str] = set()
    for n, _hits, sent in b1_candidates:
        if n in refs:
            continue
        _push(lines, seen,
              "C2｜TC-%d｜DEC 全文未出现该编号｜命中分句：%s" % (n, sent))
    return lines or ["（无）"]


def _c8_words(text: str) -> set[str]:
    """C8 的 ASCII 标识符字面词与大写错误码集合。"""
    return set(_C8_WORD_RE.findall(text)) | set(_C8_CODE_RE.findall(text))


def _c8_lines(coverage_tables, map_tables, rows: list[dict]) -> list[str]:
    """C8：用对应表与覆盖项表生成 TCOV ↔ TC 双向对照，并标弱关联。"""
    cov_rows = _tcov_rows(coverage_tables)
    cov_desc: dict[int, list[str]] = {}
    for it in cov_rows:
        desc = _cell(it["head"], it["row"], "描述").strip()
        if desc:
            cov_desc.setdefault(it["n"], []).append(desc)

    tc_by_tcov: dict[int, set[int]] = {}
    map_desc: dict[int, list[str]] = {}
    for head, body in map_tables:
        for row in body:
            if not row:
                continue
            m = re.fullmatch(r"TCOV-(\d+)", _cell(head, row, "覆盖项编号").strip())
            if not m:
                continue
            n = int(m.group(1))
            desc = _cell(head, row, "覆盖项描述").strip()
            if desc:
                map_desc.setdefault(n, []).append(desc)
            tc_cell = _cell(head, row, "覆盖它的用例编号")
            tc_by_tcov.setdefault(n, set()).update(cd.referenced(tc_cell, "TC-"))

    tc_rows_by_n: dict[int, list[dict]] = {}
    for it in rows:
        tc_rows_by_n.setdefault(it["n"], []).append(it)

    lines: list[str] = []
    tcov_nums = sorted({it["n"] for it in cov_rows} | set(tc_by_tcov))
    for n in tcov_nums:
        descs = cov_desc.get(n) or map_desc.get(n) or []
        desc = descs[0] if descs else "（无）"
        tc_nums = sorted(tc_by_tcov.get(n, set()))
        if not tc_nums:
            lines.append(
                "TCOV-%d｜对应 TC：（无对照）｜描述：%s｜弱关联：（无对照）"
                % (n, desc))
            continue
        tcov_words = _c8_words(
            "\n".join(cov_desc.get(n, []) + map_desc.get(n, [])))
        tc_words: set[str] = set()
        for tn in tc_nums:
            for it in tc_rows_by_n.get(tn, []):
                head, row = it["head"], it["row"]
                tc_words |= _c8_words("\n".join((
                    _cell(head, row, "目标"), _cell(head, row, "输入"),
                    _cell(head, row, "预期结果"))))
        weak = "是" if tcov_words and not (tcov_words & tc_words) else "否"
        lines.append("TCOV-%d｜对应 TC：%s｜描述：%s｜弱关联：%s"
                     % (n, "、".join("TC-%d" % x for x in tc_nums), desc, weak))

    tc_nums = sorted(set(tc_rows_by_n)
                     | {x for s in tc_by_tcov.values() for x in s})
    for n in tc_nums:
        tcovs = sorted(k for k, s in tc_by_tcov.items() if n in s)
        if tcovs:
            lines.append("TC-%d｜对应 TCOV：%s"
                         % (n, "、".join("TCOV-%d" % x for x in tcovs)))
        else:
            lines.append("TC-%d｜对应 TCOV：（无对照）" % n)
    return lines or ["（无）"]


def _join_subcategories(parts: list[list[str]]) -> list[str]:
    """把各小类的候选拼起来：整段全空打一行（无），否则空小类各打（无）。"""
    if not any(parts):
        return ["（无）"]
    out: list[str] = []
    for part in parts:
        out.extend(part if part else ["（无）"])
    return out


def _cmd_prefilter(root: Path, basis: list[str]) -> int:
    """prefilter 子命令：读六份文档与可选依据，按固定八段输出候选（只读）。"""
    texts = _read_docs(root)
    if not texts:
        return 2
    basis_blob = None
    if basis:
        ok, basis_texts = _read_basis(basis)
        if not ok:
            return 2
        basis_blob = "\n".join(basis_texts)
    case_text = texts[cd.CASE_DOC]
    parsed = cd.tables(case_text)
    case_tables = cd.pick_all(parsed, cd.CASE_COLS)
    coverage_tables = cd.pick_all(parsed, cd.COV_COLS)
    map_tables = cd.pick_all(parsed, cd.MAP_COLS)
    rows = _case_rows(case_tables)
    public = _public_preconditions(case_text)
    if case_tables:
        b1_candidates = _b1_candidates(rows)
        b1_lines = _b1_lines(case_text, parsed, b1_candidates)
        b2_lines = _join_subcategories(_b2_parts(rows, basis_blob))
        b3_lines = _join_subcategories(_b3_parts(rows, public))
        b4_lines = _join_subcategories(_b4_parts(rows, public))
        c10_lines = _c10_lines(rows, basis_blob)
        c2_lines = _c2_lines(b1_candidates, texts[cd.DECISION_DOC])
    else:
        print(cd.safe_text(
            "未找到 用例表（表头含「目标」「输入」「预期结果」），这一段候选跳过"))
        b1_lines = b2_lines = b3_lines = b4_lines = ["（无）"]
        c10_lines = c2_lines = ["（无）"]

    if coverage_tables:
        b16_lines = _b16_lines(texts[cd.MODEL_DOC], coverage_tables)
        if case_tables:
            c8_lines = _c8_lines(coverage_tables, map_tables, rows)
            if not map_tables:
                print(cd.safe_text(
                    "未找到 对应表（表头含「覆盖项编号」「覆盖项描述」"
                    "「覆盖它的用例编号」），对应关系标（无对照）"))
        else:
            c8_lines = ["（无）"]
    else:
        print(cd.safe_text(
            "未找到 覆盖项表（表头含「唯一标识符」「描述」「风险等级」"
            "「可追溯性」），这一段候选跳过"))
        b16_lines = c8_lines = ["（无）"]

    sections = (
        (_B1_TITLE, b1_lines),
        (_B2_TITLE, b2_lines),
        (_B3_TITLE, b3_lines),
        (_B4_TITLE, b4_lines),
        (_B16_TITLE, b16_lines),
        (_C10_TITLE, c10_lines),
        (_C2_TITLE, c2_lines),
        (_C8_TITLE, c8_lines),
    )
    for title, lines in sections:
        print(cd.safe_text(title))
        for line in lines:
            print(cd.safe_text(line))
    return 0


# ---------------------------------------------------------------------------
# diff：按 git 提交列出六份文档的变更（阶段设计 4.3）
# ---------------------------------------------------------------------------

_EMPTY_TREE = "4b825dc642cb6eb9a060e54bf8d69288fbee4904"
_DIFF_REF_RE = re.compile(r"(TM|TCOV|TC|TP|DATA|ENV|DEC)-(\d+)")
_DIFF_REF_ORDER = ("TM", "TCOV", "TC", "TP", "DATA", "ENV", "DEC")
_DIFF_HUNK_RE = re.compile(r"^@@ -(\d+)(?:,(\d+))? \+(\d+)(?:,(\d+))? @@")
_DIFF_NONE = "（无）"


def _parse_diff(args: list[str]):
    """解析 diff 的位置参数与可选的 --base、--head；用法不对返回 None。"""
    root = None
    base = None
    head = None
    seen_base = False
    seen_head = False
    i = 0
    while i < len(args):
        token = args[i]
        if token in ("--base", "--head"):
            if i + 1 >= len(args):
                return None
            value = args[i + 1]
            # 空值或 - 开头的值不是 git 修订，挡在 git 之前：既避免把 --output=x
            # 这类选项传给 git 写文件，也避免 -p 让它改比对工作区
            if value == "" or value.startswith("-"):
                return None
            if token == "--base":
                if seen_base:
                    return None
                seen_base = True
                base = value
            else:
                if seen_head:
                    return None
                seen_head = True
                head = value
            i += 2
            continue
        if token.startswith("-") or root is not None:
            return None
        root = Path(token)
        i += 1
    if root is None:
        return None
    return root, base, head


def _run_git(root: Path, git_args: list[str]):
    """只读执行一条 git 命令；git 不可用时打印原因并返回 None。"""
    try:
        return subprocess.run(
            ["git", "-C", str(root)] + git_args,
            capture_output=True, text=True, encoding="utf-8", errors="replace")
    except OSError as exc:
        print(cd.safe_text("git 不可用：%s" % exc))
        return None


def _git_fail(purpose: str, proc) -> int:
    """打印 git 的失败原因（stderr 优先）并返回 2。"""
    detail = (proc.stderr or proc.stdout or "").strip()
    if not detail:
        detail = "退出码 %d" % proc.returncode
    print(cd.safe_text("%s：%s" % (purpose, detail)))
    return 2


def _strip_diff_ab(path: str, prefix: str) -> str:
    """去掉 diff 头里的 a/、b/ 前缀。"""
    return path[len(prefix):] if path.startswith(prefix) else path


def _diff_lines(text: str) -> list[str]:
    """按 LF 切 diff 行；不用 splitlines，免得 U+2028 等字符把行号切乱。"""
    lines = text.split("\n")
    if lines and lines[-1] == "":
        lines.pop()
    return lines


def _parse_diff_text(diff_text: str) -> list[dict]:
    """把 git diff 文本按文件与 hunk 解析成新增、删除行号列表。

    每个文件项：old_path、new_path（仓库相对 POSIX 路径，/dev/null 记 None），
    added（新文档行号）、removed（旧文档行号）。按 hunk 头里的行数消费行，
    不把正文里以 ---、+++ 起头的行误当文件头。
    """
    files = []
    cur = None
    lines = _diff_lines(diff_text)
    i = 0
    total = len(lines)
    while i < total:
        line = lines[i]
        if line.startswith("diff --git "):
            cur = {"old_path": None, "new_path": None,
                   "added": [], "removed": []}
            files.append(cur)
            i += 1
            continue
        if cur is None:
            i += 1
            continue
        if line.startswith("--- "):
            path = line[4:].strip()
            cur["old_path"] = (None if path == "/dev/null"
                               else _strip_diff_ab(path, "a/"))
            i += 1
            continue
        if line.startswith("+++ "):
            path = line[4:].strip()
            cur["new_path"] = (None if path == "/dev/null"
                               else _strip_diff_ab(path, "b/"))
            i += 1
            continue
        m = _DIFF_HUNK_RE.match(line)
        if m:
            old_line = int(m.group(1))
            old_left = int(m.group(2)) if m.group(2) is not None else 1
            new_line = int(m.group(3))
            new_left = int(m.group(4)) if m.group(4) is not None else 1
            i += 1
            while i < total and (old_left > 0 or new_left > 0):
                hl = lines[i]
                if hl.startswith("\\"):
                    i += 1
                    continue
                if hl.startswith("+"):
                    cur["added"].append(new_line)
                    new_line += 1
                    new_left -= 1
                elif hl.startswith("-"):
                    cur["removed"].append(old_line)
                    old_line += 1
                    old_left -= 1
                elif hl.startswith(" ") or hl == "":
                    old_line += 1
                    new_line += 1
                    old_left -= 1
                    new_left -= 1
                else:
                    break
                i += 1
            while i < total and lines[i].startswith("\\"):
                i += 1
            continue
        i += 1
    return files


def _entry_at(entries: list[dict], lineno: int):
    """行号落在哪个条目区域里；不落在任何区域返回 None。"""
    for entry in entries:
        if entry["start"] <= lineno <= entry["end"]:
            return entry
    return None


def _merge_line_ranges(nums: list[int]) -> list[tuple[int, int]]:
    """把行号合并成连续区间（升序）。"""
    merged: list[list[int]] = []
    for n in sorted(set(nums)):
        if merged and n == merged[-1][1] + 1:
            merged[-1][1] = n
        else:
            merged.append([n, n])
    return [(a, b) for a, b in merged]


def _fmt_line_range(start: int, end: int) -> str:
    """单行写 L<n>，多行写 L<start>-L<end>。"""
    if start == end:
        return "L%d" % start
    return "L%d-L%d" % (start, end)


def _cmd_diff(root: Path, base: str | None, head: str | None) -> int:
    """diff 子命令：按 git 提交列出六份文档的变更（只读）。

    先做完所有校验、取文档内容与解析，再一次性打印；任一失败只打原因退 2，
    不输出半截段落。新增文档旧内容按空串、删除文档新内容按空串处理。
    """
    if not root.is_dir():
        print(cd.safe_text("读不到目录：%s" % root))
        return 2
    proc = _run_git(root, ["rev-parse", "--show-toplevel"])
    if proc is None:
        return 2
    if proc.returncode != 0:
        return _git_fail("确认 git 仓库失败", proc)
    proc = _run_git(root, ["rev-parse", "--show-prefix"])
    if proc is None:
        return 2
    if proc.returncode != 0:
        return _git_fail("读取仓库内相对路径失败", proc)
    prefix = proc.stdout.strip().replace("\\", "/")
    if prefix and not prefix.endswith("/"):
        prefix += "/"
    rel_to_name = {prefix + name: name for name in cd.DOCS}

    head_rev = "HEAD" if head is None else head
    if base is None:
        probe = _run_git(root, ["rev-parse", "--verify", "HEAD~1"])
        if probe is None:
            return 2
        base_rev = "HEAD~1" if probe.returncode == 0 else _EMPTY_TREE
    else:
        base_rev = base

    proc = _run_git(root, ["-c", "core.quotepath=false", "diff",
                           "--no-color", "--no-ext-diff", "--no-relative",
                           "--no-renames", "--unified=3",
                           "--src-prefix=a/", "--dst-prefix=b/",
                           base_rev, head_rev, "--"] + cd.DOCS)
    if proc is None:
        return 2
    if proc.returncode != 0:
        return _git_fail("git diff 失败", proc)
    diff_text = proc.stdout
    for line in _diff_lines(diff_text):
        if line.startswith("Binary files "):
            print(cd.safe_text("diff 里有二进制变更，无法按行定位：%s" % line))
            return 2
        if line.startswith(("old mode ", "new mode ")):
            print(cd.safe_text("diff 里有仅模式变化的变更，无法按行定位：%s" % line))
            return 2

    # 每个有差异的文档：用 git show 读该提交里的内容（不读工作区）
    plans = []
    for fd in _parse_diff_text(diff_text):
        old_name = rel_to_name.get(fd["old_path"]) if fd["old_path"] else None
        new_name = rel_to_name.get(fd["new_path"]) if fd["new_path"] else None
        for side, raw_path, mapped in (("旧", fd["old_path"], old_name),
                                       ("新", fd["new_path"], new_name)):
            if raw_path is not None and mapped is None:
                print(cd.safe_text(
                    "diff 里的%s路径对不上六份文档：%s" % (side, raw_path)))
                return 2
        if old_name is None and new_name is None:
            continue
        old_text = ""
        if fd["old_path"] is not None and old_name is not None:
            show = _run_git(root, ["show", "%s:%s" % (base_rev, fd["old_path"])])
            if show is None:
                return 2
            if show.returncode != 0:
                return _git_fail("读取旧文档失败（%s）" % old_name, show)
            old_text = show.stdout
        new_text = ""
        if fd["new_path"] is not None and new_name is not None:
            show = _run_git(root, ["show", "%s:%s" % (head_rev, fd["new_path"])])
            if show is None:
                return 2
            if show.returncode != 0:
                return _git_fail("读取新文档失败（%s）" % new_name, show)
            new_text = show.stdout
        plans.append((old_name, new_name, old_text, new_text, fd))

    old_entries_by_file: dict[str, list[dict]] = {}
    new_entries_by_file: dict[str, list[dict]] = {}
    affected: set[tuple[str, str, int]] = set()
    unassigned_new: dict[str, list[int]] = {}
    unassigned_old: dict[str, list[int]] = {}

    for old_name, new_name, old_text, new_text, fd in plans:
        old_entries = cd.doc_entries(old_text, old_name) if old_name else []
        new_entries = cd.doc_entries(new_text, new_name) if new_name else []
        if old_name:
            old_entries_by_file[old_name] = old_entries
        if new_name:
            new_entries_by_file[new_name] = new_entries
        if new_name:
            for lineno in fd["added"]:
                entry = _entry_at(new_entries, lineno)
                if entry is None:
                    unassigned_new.setdefault(new_name, []).append(lineno)
                else:
                    affected.add((new_name, entry["prefix"], entry["id"]))
        if old_name:
            for lineno in fd["removed"]:
                entry = _entry_at(old_entries, lineno)
                if entry is None:
                    unassigned_old.setdefault(old_name, []).append(lineno)
                else:
                    affected.add((old_name, entry["prefix"], entry["id"]))

    doc_order = {name: idx for idx, name in enumerate(cd.DOCS)}
    changed = []
    for file_name, prefix_name, ident in affected:
        new_regions = [e for e in new_entries_by_file.get(file_name, [])
                       if e["prefix"] == prefix_name and e["id"] == ident]
        if new_regions:
            regions = new_regions
            deleted = False
        else:
            regions = [e for e in old_entries_by_file.get(file_name, [])
                       if e["prefix"] == prefix_name and e["id"] == ident]
            deleted = True
        regions = sorted(regions, key=lambda e: (e["start"], e["end"]))
        changed.append({
            "file": file_name,
            "prefix": prefix_name,
            "id": ident,
            "start": min(e["start"] for e in regions),
            "end": max(e["end"] for e in regions),
            "text": "\n".join(e["text"] for e in regions),
            "deleted": deleted,
        })
    changed.sort(key=lambda c: (doc_order.get(c["file"], len(cd.DOCS)),
                                c["start"], c["end"], c["prefix"], c["id"]))

    section1 = []
    for c in changed:
        line = "- %s｜%s%d｜L%d-L%d" % (
            c["file"], c["prefix"], c["id"], c["start"], c["end"])
        if c["deleted"]:
            line += "（已删除）"
        section1.append(line)

    section2 = []
    for file_name in cd.DOCS:
        new_lines = unassigned_new.get(file_name, [])
        if new_lines:
            for start, end in _merge_line_ranges(new_lines):
                section2.append("- %s｜新文档 %s"
                                % (file_name, _fmt_line_range(start, end)))
        old_lines = unassigned_old.get(file_name, [])
        if old_lines:
            for start, end in _merge_line_ranges(old_lines):
                section2.append("- %s｜旧文档 %s"
                                % (file_name, _fmt_line_range(start, end)))

    changed_ids = {(c["prefix"], c["id"]) for c in changed}
    ref_order = {p: idx for idx, p in enumerate(_DIFF_REF_ORDER)}
    section3 = []
    for c in changed:
        refs = set()
        for pref, num in _DIFF_REF_RE.findall(c["text"]):
            key = (pref + "-", int(num))
            if key == (c["prefix"], c["id"]) or key in changed_ids:
                continue
            refs.add(key)
        ordered = sorted(refs, key=lambda k: (ref_order.get(k[0][:-1],
                                                          len(ref_order)),
                                              k[1]))
        names = "、".join("%s%d" % k for k in ordered) if ordered else _DIFF_NONE
        section3.append("- %s%d｜%s" % (c["prefix"], c["id"], names))

    out = ["== 变更条目 =="]
    out.extend(section1 or [_DIFF_NONE])
    out.append("== 未归入条目的变更 ==")
    out.extend(section2 or [_DIFF_NONE])
    out.append("== 引用旧条目编号清单 ==")
    out.extend(section3 or [_DIFF_NONE])
    out.append("== diff 文本 ==")
    out.extend(_diff_lines(diff_text))
    for line in out:
        print(cd.safe_text(line))
    return 0


def main(argv: list[str] | None = None) -> int:
    # 在解析参数之前：用法写错、读不到目录时那几句提示也是中文
    cd.prefer_utf8(sys.stdout)
    cd.prefer_utf8(sys.stderr)
    args = list(sys.argv[1:] if argv is None else argv)
    if not args:
        return _print_usage()
    sub = args[0]
    rest = args[1:]
    if sub == "scan-legacy":
        parsed = _parse_scan_legacy(rest)
        if parsed is None:
            return _print_usage()
        root, keywords = parsed
        return _cmd_scan_legacy(root, keywords)
    if sub == "prefilter":
        parsed = _parse_prefilter(rest)
        if parsed is None:
            return _print_usage()
        root, basis = parsed
        return _cmd_prefilter(root, basis)
    if sub == "diff":
        parsed = _parse_diff(rest)
        if parsed is None:
            return _print_usage()
        root, base, head = parsed
        return _cmd_diff(root, base, head)
    return _print_usage()


if __name__ == "__main__":
    sys.exit(main())
