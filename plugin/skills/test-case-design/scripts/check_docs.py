#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""校验 test-case-design 产出的六份通用稿是否符合技能定下的契约。

用法：

    python check_docs.py <产出目录>
    python check_docs.py --rules        把「它会拒绝什么」打出来，不用产出目录

退出码：0 全过；1 有错；2 用法不对、读不到文件、缺编号配置或找不到编号技能。

`--rules` 是给写产出的人看的一条命令：禁用词、认哪几栏、哪些取值写死了，一次打全
（内容按下面说的同一份来源现取，与检查时用的是一份）。**要确认它会拒绝什么，跑这条
命令就行，不必读这份脚本的源码**。

管的都是机械项：栏目齐不齐、对应表有没有留空、枚举出的英文名合不合形制、禁用词与
出处有没有漏进来。**编号规则不在这里做**：把产出目录的 numbering.json（与可选的
numbering.project.json）交给同插件的 numbering-manager，由 `numbering.py check`
查非空、重复、连号、悬空、形制，`numbering.py names` 派生测试规程的目录名。判断性的
东西（模型建得对不对、覆盖项取全没有、用例导得够不够、英文名取得准不准）不在这里
管——那是人看的，脚本报不了。

六份通用稿缺一份时记错并跳过编号检查与目录名比对（编号技能要读齐六份），契约检查
照做；缺 numbering.json 或找不到编号技能脚本是输入错误，退 2。

测试数据需求与测试环境需求里定义了、却没有任何用例与规程引用的编号，算提示（孤儿）
——某条数据或某项环境可能确实没有哪条用例直接引它。

契约不在这份脚本里另立一套，来源是技能自己的两份文件：

  - `references/文档模板.md`：产出各份的栏目与编号方案（第二节）
  - `SKILL.md` 的两张词表：「必须照写的几个词」表的右列、「六份里不许出现的东西」
    表的左列（具体环境名）

两张表改了，这里跟着变；解析不出来时直接报错退出，不拿一份空表去判。

一条要紧的区分：**「提到过」不等于「定义过」**。每个对象都单独认「定义处」——章节
标题、加粗的**唯一标识符**、或表里以该编号打头的那一行。
"""

import json
import re
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
SKILL_MD = HERE.parent / "SKILL.md"

# 六份产出的文件名。产出都用英文文件名，正文是中文——脚本读的只是文件名，
# 栏目、编号、禁用词那几项照旧按中文认。
MODEL_DOC = "Test Model Specification.md"
CASE_DOC = "Test Case Specification.md"
PROC_DOC = "Test Procedure Specification.md"
DATA_DOC = "Test Data Requirements.md"
ENV_DOC = "Test Environment Requirements.md"
DECISION_DOC = "Decision Basis.md"
DOCS = [MODEL_DOC, CASE_DOC, PROC_DOC, DATA_DOC, ENV_DOC, DECISION_DOC]

# 同插件的编号技能；配置与判定规矩都归它，这里只从命令行调它。
NUMBERING = (Path(__file__).resolve().parent.parent.parent
             / "numbering-manager" / "scripts" / "numbering.py")
NUMBERING_OK = "编号技能检查通过：非空、重复、连号、悬空、形制"
SKIP_NOTE = "六份不齐，编号检查与目录名比对跳过——把缺的补齐再跑"

# 文档模板第六、七节：这两份的栏是写死的，正好几栏就是几栏。
# 这两组只做「认定义处」用，所以不含英文名——英文名另查，见下面 NAME_COL 那段说明。
DATA_COLS = ["唯一标识符", "描述", "重置需求"]
ENV_COLS = ["唯一标识符", "测试环境项", "描述"]
# 文档模板第八节的两张对应表
TRACE_COLS = ["依据的出处", "模型编号", "说明"]
MAP_COLS = ["覆盖项编号", "覆盖项描述", "覆盖它的用例编号"]
# 「覆盖它的用例编号」那一格：还等着补用例的留空（下面按留空报错），判为不可行、
# 已从分母里剔除的写这四个字（后面可以接一句原因）。两种「没有用例」意思不同——
# 一种是欠着的，一种是结清的——写成一个样子，读的人分不出来，脚本也分不出来。
INFEASIBLE = "不可行"
# 文档模板第四节：覆盖项清单四栏
COV_COLS = ["唯一标识符", "描述", "风险等级", "可追溯性"]
# 用例那几栏里必查的三栏。前置条件可以全篇统一说明一次，可追溯性由对应表承接，
# 风险等级是「需要时写」——按模板这三栏都不必逐条出现，故不列。
CASE_COLS = ["目标", "输入", "预期结果"]

# 文档模板第四节：用例表里那一栏「判据落在哪一层」——写这条用例的判据得看着什么才判得了。
# 写在用例上而不是规程上：同一条规程里两种都有是常事。这一栏决定用例落成什么形式，
# 也是「各批落到哪」分批的依据——落在输出上的归可跑测试，要读执行过程的归评测用例。
# 一栏漏了、取值写错，都不会有人喊：落成那一步才发现，那时候通用稿已经定了稿。
LAYER_COL = "判据落在哪一层"
LAYERS = ("落在输出上", "要读执行过程")
# 「执行器」栏与这一栏是同一件事的两面：脚本跑的规程，判据只能落在命令、退出码与盘上的
# 文件上；靠模型跑的那两种（控制器、子代理），判据要读一轮执行过程。对不上就是有一处
# 写错了，而分批正是按这两栏分的——错了会把一条要读过程的用例落成一段跑命令的代码。
EXECUTOR_LAYER = {"脚本": ("落在输出上",), "控制器": ("要读执行过程",),
                  "子代理": ("要读执行过程",)}

# 文档模板第九节：决策依据文档分两块写，一行一条决策，栏目写死。
# 第一块「用户决策」装「用户给的」那几条——用户拍板的，可以直接改；第二块「模型决策」
# 装其余几条——只增不改。块名由脚本认，所以在这里定死；这两块分得对不对是机械项：
# 「依据的来源」栏只填三个值之一，哪一行归哪一块判得了。
DEC_COLS = ["唯一标识符", "在哪一步", "决定", "考虑过的其他做法", "依据", "依据的来源"]
USER_HEAD = "用户决策"
MODEL_HEAD = "模型决策"
USER_SRC = "用户给的"

# 文档模板第四节：测试用例规格说明分四块写，第四块是「覆盖率自检」——一行一门
# 选定的技术，记这一门（这一档）识别的覆盖项条数 T、已被用例覆盖的条数 N、算出来
# 的覆盖率与完成准则的要求。
# 第 6 步自检的结论落在这一块，所以缺了报错；六栏写死，与模板一致。
COVER_HEAD = "覆盖率自检"
COVER_COLS = ["技术（档位）", "覆盖项编号", "覆盖项总数 T", "已被用例覆盖 N",
              "覆盖率 N÷T", "完成准则要求"]
# 覆盖项编号栏：`TCOV-3` 是单个，`TCOV-1～TCOV-4` 是范围（全角波浪号与半角都认）。
COVER_ID = re.compile(r"TCOV-(\d+)")
COVER_RANGE = re.compile(r"TCOV-(\d+)\s*[～~]\s*TCOV-(\d+)")
# 一段范围最多展开这么多条。`TCOV-1～TCOV-999999999` 这种少打或多打几位的笔误，
# 按「认不出」报就行，别真去铺一个十亿长的列表——那会把脚本拖死，一句话也报不出来。
# 一份产出里的覆盖项数远到不了这个量级，真到了也该拆表写。
COVER_SPAN_MAX = 10000
# 覆盖率栏：`8÷8＝100%`——全角除号与等号，一位小数或不带小数。
COVER_CELL = re.compile(r"(\d+)÷(\d+)＝(\d+(?:\.\d)?)%")

# 测试规程的两栏取值写死（文档模板第五节）。取值后面允许带一句括号说明，
# 所以按「起头」判，不按全等。
EXECUTORS = ("脚本", "控制器", "子代理")
CHANGES = ("只读", "会写")

# 文档模板第五节末：测试规程规格说明末尾另起一节，把这套规程按落点分批，
# 表里把每条规程列到。分得对不对（判据落在哪）是判断，脚本只核列全没有。
BATCH_HEAD = "各批落到哪"
BATCH_COLS = ["批次", "规程", "落到哪"]

# 同一张表里评测批行与填了目录名的脚本批行，按执行顺序列该规程用例的目录名。
# 评测工具按目录名的字母序跑（`--case` 接的也是目录名），名字排成什么顺序就跑成
# 什么顺序——两段位次各定两位，字母序才等于「先规程号、再规程内位次」。
# 落成可跑测试的行（「执行器」栏是「脚本」）这一栏空着。
CASE_DIR_COL = "用例目录名"
EVAL_EXECUTORS = ("控制器", "子代理")

# SKILL.md 里「产出文档里只写测试内容，不把技能文件里的节号与出处带出去」点名的东西。
# 禁用词表本身从 SKILL.md 解析，不在这里再抄一份。
LEAKED = ["references/", "GB/T", "TD1", "TD2", "TD3", "TD4"]

# 「英文名」这一栏：给下游把条目落成代码时照抄的名字核（模板第二节）。
# 六类条目都带它，决策依据那份不带——那份记的是过程，不落成任何对象。
#
# 认条目定义处用的那几组栏（COV_COLS、CASE_COLS、DATA_COLS、ENV_COLS、DEC_COLS）特意
# 不把这一栏并进去：并进去以后，技能改版前写下的产出目录会认不出自己的条目，编号技能
# 就照着发重号。这一栏另查一遍即可，两边不搭着。
NAME_COL = "英文名"
# 小写字母起头，只含小写字母、数字、下划线
NAME_RE = re.compile(r"[a-z][a-z0-9_]*")
# 名字里不许拿编号起头：下游拼标识符时自己会带编号，带了就成 tcov_1_tcov_1_…
NAME_IS_ID = re.compile(r"(tm|tcov|tc|tp|data|env|dec)_?\d")
# 名字中段或末尾也不许带内置编号（`merge_tcov_12`、`foo_tc_1`）：前面要么是开头、
# 要么是下划线，`metadata_2`、`csv2` 这类普通词不命中。起点那一路仍由 NAME_IS_ID 报。
_NAME_IS_ID_MID = re.compile(r"(?:^|_)(tm|tcov|tc|tp|data|env|dec)_?\d")
# 评测用例的目录名：tp<规程号两位>-<规程内执行位次两位>-TC-<用例编号>-<英文名>。
# 用例编号那段不补零（`[1-9]\d*` 挡掉 `TC-01`），英文名那段与条目上那一栏合同一个形制。
CASE_DIR_RE = re.compile(r"^tp(\d{2})-(\d{2})-TC-([1-9]\d*)-(" + NAME_RE.pattern + r")$")
# 模型与规程不写成宽表：模型用加粗字段，规程写在两列表里。两种写法都认。
# 加粗字段前面允许带列表前缀（- / * / +），产出里常把字段写成列表项。
NAME_BOLD = re.compile(r"^\s*(?:[-*+]\s+)?\*\*" + NAME_COL + r"\*\*[：:]\s*(.*?)\s*$", re.M)
NAME_ROW = re.compile(r"^\|\s*" + NAME_COL + r"\s*\|\s*([^|]*?)\s*\|\s*$", re.M)

# 模型与规程标题块里逐块核的栏（文档模板第二、五节，B14）；英文名单独归 B7 查，
# 不在这两张表里。没有标题块或只有加粗定义的旧写法退回全篇粗查时，用带英文名的表。
_MODEL_FIELDS = ["唯一标识符", "目标", "风险等级", "测试策略摘要", "测试模型"]
_MODEL_FIELDS_FALLBACK = ["唯一标识符", NAME_COL, "目标", "风险等级",
                          "测试策略摘要", "测试模型"]
_PROC_FIELDS = ["唯一标识符", "目标", "启动", "有序执行测试用例",
                "与其他规程的关系", "停止与结束"]
_PROC_FIELDS_FALLBACK = ["唯一标识符", NAME_COL, "目标", "启动", "有序执行测试用例",
                         "与其他规程的关系", "停止与结束"]

# 这几个从「容易写成」一栏里解析出来，但不能按字面禁：
#   「测试用例」「测试数据」本身是技能要求的术语（测试用例规格说明、测试数据需求）；
#   「统写成「要」」是一条行文纪律，不是一个词。
NOT_BANNED = {"测试用例", "测试数据", "统写成「要」"}

# SKILL.md 里「六份里不许出现的东西」那一节列的词，脚本按它查，命中就报错。
# 表里现在只有具体环境名三个词，不查 DECISION_DOC——那一份记的是过程，「当时定的是
# 本机 Windows」是照实记，不是违规。落地方式的名字、配置文件名、判据目录名不再按词
# 查，改由 SKILL.md 那条通用规则约束。
#
# 档位（哪几个词算环境名）写在脚本里，不塞进那张表的第三列：哪几个词是环境名是
# 一次判断，不是配置；摆在这儿一眼看得见。词本身照旧只写在 SKILL.md 里一处，
# 两处分叉由 test_check_docs.py 的 check_env_word_scope() 盯着。
ENV_WORDS = ("WSL2", "Docker", "本机 Windows")
SCHEME_WORDS_MIN = len(ENV_WORDS)


def banned_words():
    """取 SKILL.md「必须照写的几个词」表右列，按顿号与斜杠拆开。"""
    if not SKILL_MD.is_file():
        return []
    text = SKILL_MD.read_text(encoding="utf-8")
    m = re.search(r"^## 必须照写的几个词\s*$(.*?)^## ", text, re.S | re.M)
    if not m:
        return []
    words = []
    for line in m.group(1).splitlines():
        line = line.strip()
        if not line.startswith("|"):
            continue
        cells = [c.strip() for c in line.strip("|").split("|")]
        if len(cells) < 2 or cells[0] == "本技能要求":
            continue
        if set(cells[0]) <= set(":-"):  # 分隔行
            continue
        for w in re.split(r"[、／/]", cells[1]):
            w = w.strip()
            if w and w not in NOT_BANNED:
                words.append(w)
    return words


def scheme_words():
    """取 SKILL.md「六份里不许出现的东西」表左列，整词收，不拆。

    和 banned_words() 一个样子，只差一点：这一列不按顿号与斜杠拆开——拆了
    「本机 Windows」就成了「本机」和「Windows」，「Windows」这个词本身不该禁。
    """
    if not SKILL_MD.is_file():
        return []
    text = SKILL_MD.read_text(encoding="utf-8")
    m = re.search(r"^## 六份里不许出现的东西\s*$(.*?)^## ", text, re.S | re.M)
    if not m:
        return []
    words = []
    for line in m.group(1).splitlines():
        line = line.strip()
        if not line.startswith("|"):
            continue
        cells = [c.strip() for c in line.strip("|").split("|")]
        if len(cells) < 2 or cells[0] == "词":
            continue
        if set(cells[0]) <= set(":-"):  # 分隔行
            continue
        words.append(cells[0])
    return words


def split_row(line):
    """把一行表格切成单元格：`\\|` 是转义的竖线，属于格里，不当分隔符。

    不认转义的话，一格里有 `\\|`（写命令行的地方常事，比如 `cat x \\| python y.py`），
    它后面那几栏整个往前错一位——`row[i]` 拿到的是隔壁栏的内容，读出来的是另一个
    意思，还不报错。这个错位一直躲着：以前按位置读的只有第一栏（编号）与第二栏
    （英文名），都在转义点的前面。
    """
    s = line.strip()
    if s.startswith("|"):
        s = s[1:]
    if s.endswith("|") and not s.endswith("\\|"):
        s = s[:-1]
    return [c.strip().replace("\\|", "|") for c in re.split(r"(?<!\\)\|", s)]


def tables(text):
    """切出 Markdown 表格，返回 [(表头, [数据行, ...]), ...]。

    连续以 | 开头的行算一张表；第二行不是 |---| 分隔行的，不是表格，丢掉。
    """
    blocks, cur = [], []
    for line in text.splitlines():
        s = line.strip()
        if s.startswith("|") and s.endswith("|") and len(s) > 1:
            cur.append(s)
        else:
            if cur:
                blocks.append(cur)
            cur = []
    if cur:
        blocks.append(cur)

    parsed = []
    for block in blocks:
        if len(block) < 2:
            continue
        rows = [split_row(r) for r in block]
        if not all(re.fullmatch(r":?-{2,}:?", c) for c in rows[1]):
            continue
        parsed.append((rows[0], rows[2:]))
    return parsed


def pick_all(parsed, cols):
    """表头含齐 cols 的**所有**表。"""
    return [(h, b) for h, b in parsed if all(c in h for c in cols)]


def pick(parsed, cols):
    found = pick_all(parsed, cols)
    return found[0] if found else (None, None)


def ids_from_text(text, prefix):
    """从章节标题、加粗标签、表首格里认定义处。返回 {编号: 出处说明}。"""
    out = {}
    for m in re.finditer(r"^#{1,6}\s*(.+)$", text, re.M):
        n = re.search(prefix + r"(\d+)", m.group(1))
        if n:
            out.setdefault(int(n.group(1)), "标题")
    for m in re.finditer(r"\*\*([^*\n]+?)\*\*", text):
        n = re.search(prefix + r"(\d+)", m.group(1))
        if n:
            out.setdefault(int(n.group(1)),
                           "加粗标签「%s」" % m.group(1).strip())
    return out


def ids_from_rows(parsed, cols, prefix):
    """表头含齐 cols 的表里，首格恰好是 PREFIX-n 的那些行。"""
    out = {}
    for head, body in pick_all(parsed, cols):
        for row in body:
            if not row:
                continue
            m = re.fullmatch(prefix + r"(\d+)", row[0])
            if m:
                out.setdefault(int(m.group(1)), "表首格")
    return out


def defined(parsed, text, cols, prefix):
    out = ids_from_text(text, prefix)
    out.update(ids_from_rows(parsed, cols, prefix))
    return out


def check_name(value, rep, where, who):
    """一条「英文名」：不能空、要合形制、不许拿编号起头。

    判的是形制，不是名字取得好不好——名字取得准不准由人看。
    """
    if not value:
        rep.err(where, "%s 的「英文名」是空的——空着等于这个名字还是留给下游每次现取" % who)
        return
    if not NAME_RE.fullmatch(value):
        rep.err(where, "%s 的「英文名」不合形制：%s——应是小写字母起头，"
                       "只含小写字母、数字、下划线" % (who, value))
        return
    if NAME_IS_ID.match(value):
        rep.err(where, "%s 的「英文名」以编号起头：%s——编号由下游自己拼，"
                       "这一栏只写名字本身" % (who, value))
    elif _NAME_IS_ID_MID.search(value):
        rep.err(where, "%s 的「英文名」中段或末尾带编号：%s——编号由下游自己拼，"
                       "这一栏只写名字本身" % (who, value))


def _check_block_name(block, prefix, doc, noun, measure, rep):
    """模型/规程每个标题块的「英文名」：恰一个非空值，形制照 check_name。

    缺失或空值报 `模型缺栏目：英文名（TM-n）`／`规程缺栏目：英文名（TP-n）`；
    一块多个值报 `…的「英文名」写了 N 个`。缺失、空值与多个值只在这里报一次，
    B14 的字段清单不含英文名。
    """
    bid = block["id"]
    values = [v for v in field_values(block["text"], NAME_COL) if v]
    if not values:
        rep.err(doc, "%s缺栏目：%s（%s%d）" % (noun, NAME_COL, prefix, bid))
    elif len(values) > 1:
        rep.err(doc, "%s%d 的「%s」写了 %d 个——每%s%s都要有一个"
                % (prefix, bid, NAME_COL, len(values), measure, noun))
    else:
        check_name(values[0], rep, doc, "%s%d" % (prefix, bid))


def check_name_col(head, body, rep, where, label):
    """宽表里的「英文名」栏：栏在不在、每一行的值合不合形制。"""
    if NAME_COL not in head:
        rep.err(where, "%s缺栏目：%s" % (label, NAME_COL))
        return
    i = head.index(NAME_COL)
    for row in body:
        if not row:
            continue
        check_name(row[i] if i < len(row) else "", rep, where, row[0])


def case_layers(parsed):
    """用例表里的 {用例号: 「判据落在哪一层」栏的值}。

    只认带这一栏的用例表；没有这一栏的表整个跳过。没有这一栏是「写产出的时候还没
    这一栏」还是「这一版漏了」，脚本分不出来，由 check_case 那一处按「全篇都没这一栏」
    报一条提示——产出是更早的版本上写的，照旧；新写的补上。
    """
    out = {}
    for head, body in pick_all(parsed, CASE_COLS):
        if LAYER_COL not in head:
            continue
        i = head.index(LAYER_COL)
        for row in body:
            if not row:
                continue
            m = re.fullmatch(r"TC-(\d+)", row[0])
            if m:
                out.setdefault(int(m.group(1)),
                               row[i].strip() if i < len(row) else "")
    return out


def name_fields(text):
    """模型与规程的「英文名」：加粗字段与两列表行两种写法都收。"""
    return [m.strip() for m in NAME_BOLD.findall(text) + NAME_ROW.findall(text)]


def field_values(text, label):
    """某个栏目的取值：加粗字段与两列表行两种写法都收。

    规程的「执行器」「改动文件」用它。这两个名字特意不放进 check_proc 里那张
    粗查表——文末「各批落到哪」那张表的表头里有「执行器」三字，粗查会被它蒙混
    过去：一条规程都没填，也会判成「栏在」。
    """
    bold = re.compile(r"^\s*(?:[-*+]\s+)?\*\*" + label + r"\*\*[：:]\s*(.*?)\s*$", re.M)
    row = re.compile(r"^\|\s*" + label + r"\s*\|\s*([^|]*?)\s*\|\s*$", re.M)
    return [m.strip() for m in bold.findall(text) + row.findall(text)]


_BOLD_DEF_LINE_RE = re.compile(r"^\s*(?:[-+]\s+)?\*\*([^*\n]+)\*\*(.*)$")


def _bold_def_id(line, prefix):
    """独立成行的加粗定义：返回编号，否则 None（B6 与加粗条目切块共用）。

    整行只有一个加粗段，加粗内容以 `PREFIX-数字` 起头且数字后接结尾或空白；
    冒号收尾只认裸编号（`**DATA-1**：`），带标题还以冒号收尾的按正文标签忽略。
    """
    m = _BOLD_DEF_LINE_RE.fullmatch(line)
    if not m:
        return None
    content, tail = m.group(1), m.group(2).strip()
    if tail not in ("", "：", ":"):
        return None
    lm = re.match(r"^" + re.escape(prefix) + r"(\d+)(?:$|\s)", content)
    if not lm:
        return None
    if tail and lm.end() != len(content):
        return None
    return int(lm.group(1))


def _bold_def_entries(text, prefix):
    """独立成行加粗定义的条目区域：延续到下一个标题或下一个加粗定义前一行。"""
    lines = text.splitlines()
    marks = []
    for idx, line in enumerate(lines):
        if re.match(r"^#{1,6}\s+", line):
            marks.append(("heading", idx, None))
            continue
        bid = _bold_def_id(line, prefix)
        if bid is not None:
            marks.append(("bold", idx, bid))
    out = []
    for pos, (kind, idx, bid) in enumerate(marks):
        if kind != "bold":
            continue
        next_idx = marks[pos + 1][1] if pos + 1 < len(marks) else len(lines)
        out.append({
            "id": bid,
            "start": idx + 1,
            "end": next_idx,
            "text": "\n".join(lines[idx:next_idx]),
        })
    return out


def _check_bold_def_names(text, prefix, doc, noun, measure, leftover, rep):
    """混合布局里只有加粗定义的编号：逐条按加粗条目切块查英文名。

    返回 (已按条目查过的编号集合, 这些条目里出现过的名字值集合)。
    """
    covered = set()
    checked_values = set()
    for entry in _bold_def_entries(text, prefix):
        if entry["id"] not in leftover:
            continue
        _check_block_name(entry, prefix, doc, noun, measure, rep)
        covered.add(entry["id"])
        checked_values.update(field_values(entry["text"], NAME_COL))
    return covered, checked_values


def referenced(text, prefix):
    """一份文档里出现的某个前缀的编号集合——出现过就算，不区分它在哪一栏。

    区间写法也算：`DATA-6 至 DATA-14`、`DATA-6～DATA-14`、`DATA-6~DATA-14`
    把中间的编号一并算作出现。起点不大于终点且跨度不超过 COVER_SPAN_MAX 时展开；
    写反了或超长的只保留正则已经抓到的端点，不报错。
    """
    p = re.escape(prefix)
    out = {int(n) for n in re.findall(p + r"(\d+)", text)}
    for m in re.finditer(p + r"(\d+)\s*(?:至|[～~])\s*" + p + r"(\d+)", text):
        a, b = int(m.group(1)), int(m.group(2))
        if a <= b and b - a <= COVER_SPAN_MAX:
            out.update(range(a, b + 1))
    return out


def brief(nums, prefix, limit=10):
    shown = "、".join("%s%d" % (prefix, n) for n in nums[:limit])
    return shown + ("…" if len(nums) > limit else "")


def safe_text(text: str) -> str:
    """把非 BMP 字符与 U+FE0F 变体选择符换成 <U+XXXX> 记号。

    码点大于 0xFFFF 的字符（emoji 等）与 U+FE0F 在按 UTF-16 码元处理文本的地方
    会被算成两个码元：长度算多、截断到一半、显示成方框。输出里一律换成 ASCII
    记号（大写十六进制，至少 4 位），不回显原字符。
    """
    return "".join("<U+%04X>" % ord(c)
                   if ord(c) > 0xFFFF or ord(c) == 0xFE0F else c
                   for c in text)


class Report:
    def __init__(self):
        self.errors = 0
        self.warns = 0

    def err(self, where, msg):
        self.errors += 1
        print("  [错误] %s：%s" % (safe_text(where), safe_text(msg)))

    def warn(self, where, msg):
        self.warns += 1
        print("  [提示] %s：%s" % (safe_text(where), safe_text(msg)))

    def ok(self, msg):
        print("  [通过] %s" % safe_text(msg))


def json_or_none(text):
    """解析 JSON；解析不了返回 None，不抛。"""
    try:
        return json.loads(text)
    except (ValueError, TypeError):
        return None


def configs_for(root):
    """编号配置：产出目录必有的 numbering.json，加可选的项目配置。"""
    out = [str(root / "numbering.json")]
    project = root / "numbering.project.json"
    if project.is_file():
        out.append(str(project))
    return out


def numbering_call(subcmd, root, configs, extra=()):
    """调编号技能的一个子命令，返回 CompletedProcess；输出一律按 UTF-8 解。"""
    cmd = [sys.executable, str(NUMBERING), subcmd, str(root)]
    cmd += list(extra)
    for path in configs:
        cmd += ["--config", path]
    cmd.append("--json")
    return subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8")


def numbering_check(root, configs, rep):
    """跑编号技能的 check，把结果记进 rep。返回 None 表示继续，返回 2 表示输入错误。"""
    proc = numbering_call("check", root, configs)
    data = json_or_none(proc.stdout)
    if proc.returncode == 0:
        if not isinstance(data, dict) or not isinstance(data.get("errors"), list):
            print(safe_text(proc.stdout.rstrip()) or "编号技能 check 的输出不是 JSON")
            return 2
        rep.ok(NUMBERING_OK)
        return None
    if proc.returncode == 1:
        if not isinstance(data, dict) or not isinstance(data.get("errors"), list):
            print(safe_text(proc.stdout.rstrip()) or "编号技能 check 的输出不是 JSON")
            return 2
        for e in data["errors"]:
            if isinstance(e, dict):
                rep.err(e.get("where") or "编号检查", e.get("message", ""))
        return None
    # 退 2 / 其它：输入错误或配置错，把编号技能的话打出来，停下
    if isinstance(data, dict) and isinstance(data.get("errors"), list) \
            and all(isinstance(x, str) for x in data["errors"]):
        for line in data["errors"]:
            print(safe_text(line))
    else:
        print(safe_text(proc.stdout.rstrip() or proc.stderr.rstrip())
              or "编号技能 check 跑不起来")
    return 2


def numbering_names(root, configs):
    """跑编号技能的 names。返回 (names_map | None, errors | None, fatal)。"""
    proc = numbering_call("names", root, configs)
    data = json_or_none(proc.stdout)
    if proc.returncode == 0:
        if not isinstance(data, dict) or not isinstance(data.get("procedures"), list):
            print(safe_text(proc.stdout.rstrip()) or "编号技能 names 的输出不是 JSON")
            return None, None, True
        names_map = {}
        for item in data["procedures"]:
            label = item.get("procedure", "")
            m = re.search(r"(\d+)$", label)
            if not m:
                print("编号技能 names 返回的规程号读不出数字：%s" % safe_text(label))
                return None, None, True
            names_map[int(m.group(1))] = list(item.get("names", []))
        return names_map, None, False
    if proc.returncode == 2:
        if isinstance(data, dict) and isinstance(data.get("errors"), list) \
                and all(isinstance(x, str) for x in data["errors"]):
            return None, list(data["errors"]), False
        print(safe_text(proc.stdout.rstrip()) or "编号技能 names 的输出不是 JSON")
        return None, None, True
    print(safe_text(proc.stdout.rstrip() or proc.stderr.rstrip())
          or "编号技能 names 跑不起来")
    return None, None, True


def check_model(text, rep):
    """测试模型规格说明：栏齐；末尾「依据 → 模型」表指得到每个模型。"""
    parsed = tables(text)
    tms = defined(parsed, text, [], "TM-")
    if tms:
        rep.ok("模型共 %d 个，都有定义处：%s" % (len(tms), brief(sorted(tms), "TM-")))

    blocks = doc_blocks(text, "TM-")
    if blocks:
        # B14/B7：按块查字段与英文名（同号块各查各的）；有标题块时不再全篇粗查。
        for b in blocks:
            _check_block_name(b, "TM-", MODEL_DOC, "模型", "个", rep)
            for label in _MODEL_FIELDS:
                if not any(field_values(b["text"], label)):
                    rep.err(MODEL_DOC, "模型缺栏目：%s（TM-%d）" % (label, b["id"]))
        # 有定义却没有标题块（只有加粗定义）的 TM：保留原有全篇粗查，并逐条按
        # 加粗定义切块查英文名（标题块里的英文名已在上面逐块查过，不重复报）。
        missing_ids = set(tms) - {b["id"] for b in blocks}
        if missing_ids:
            covered, entry_names = _check_bold_def_names(
                text, "TM-", MODEL_DOC, "模型", "个", missing_ids, rep)
            missing = [f for f in _MODEL_FIELDS_FALLBACK
                       if not (f == NAME_COL and missing_ids <= covered)
                       and ("**%s**" % f) not in text
                       and ("| %s |" % f) not in text]
            if missing:
                rep.err(MODEL_DOC, "模型缺栏目：%s" % "、".join(missing))
            block_names = set()
            for b in blocks:
                block_names.update(field_values(b["text"], NAME_COL))
            for value in dict.fromkeys(name_fields(text)):
                if value not in block_names and value not in entry_names:
                    check_name(value, rep, MODEL_DOC, "模型")
    else:
        # 没有标题块的旧写法：维持原有全篇字段查法与英文名数量对账
        missing = [f for f in _MODEL_FIELDS_FALLBACK
                   if ("**%s**" % f) not in text and ("| %s |" % f) not in text]
        if missing:
            rep.err(MODEL_DOC, "模型缺栏目：%s" % "、".join(missing))

        # 一个模型一个英文名，只看数量对不对得上；哪一行配哪个模型由人看
        names = name_fields(text)
        if names and len(names) != len(tms):
            rep.err(MODEL_DOC, "%d 个模型，英文名写了 %d 个——每个模型都要有一个"
                    % (len(tms), len(names)))
        for value in names:
            check_name(value, rep, MODEL_DOC, "模型")

    head, body = pick(parsed, TRACE_COLS)
    if head is None:
        rep.err(MODEL_DOC, "末尾没有「依据 → 模型」对应表（表头应为：%s）" % " | ".join(TRACE_COLS))
        return set(tms)

    listed = set()
    for row in body:
        if len(row) < len(TRACE_COLS):
            rep.err(MODEL_DOC, "对应表有一行栏数不够：%s" % " | ".join(row))
            continue
        # 一行可以挂多个模型（`TM-1、TM-2`）：只取第一个的话，后一个静默地丢了，
        # 下面那句「没进表」就把它报成漏——而它明明写在表里，照着报错去补会补出重复行。
        found = re.findall(r"TM-(\d+)", row[head.index("模型编号")])
        if found:
            listed.update(int(x) for x in found)
        else:
            rep.err(MODEL_DOC, "对应表有一行的「模型编号」栏不是 TM- 编号：%s" % row[0])
        for name in ("依据的出处", "说明"):
            if not row[head.index(name)]:
                rep.err(MODEL_DOC, "对应表有一行的「%s」是空的" % name)

    for n in sorted(set(tms) - listed):
        rep.err(MODEL_DOC, "TM-%d 没进「依据 → 模型」表，追溯断在这里" % n)
    for n in sorted(listed - set(tms)):
        rep.err(MODEL_DOC, "对应表里的 TM-%d 在正文里找不到定义处" % n)
    if tms and set(tms) == listed:
        rep.ok("每个模型都进了「依据 → 模型」表")
    return set(tms)


def infeasible_covs(text):
    """对应表里判为不可行、已从分母里剔除的覆盖项：{编号}。

    认法：那一格写着「不可行」，且一个 TC- 编号都没有。这些覆盖项不会有用例，
    不算欠用例。
    """
    head, body = pick(tables(text), MAP_COLS)
    out = set()
    if head is None:
        return out
    for row in body:
        if len(row) < len(MAP_COLS):
            continue
        m = COVER_ID.fullmatch(row[head.index("覆盖项编号")].strip())
        if not m:
            continue
        cell = row[head.index("覆盖它的用例编号")]
        if INFEASIBLE in cell and not re.search(r"TC-\d+", cell):
            out.add(int(m.group(1)))
    return out


def check_case(text, rep, tms):
    """测试用例规格说明：覆盖项与用例的栏目、对应表、覆盖率。"""
    parsed = tables(text)

    # 没找到覆盖项清单表时先提示，写明「逐条检查跳过」：契约检查照做，表里的逐行查不了。
    cov_tables = pick_all(parsed, COV_COLS)
    if not cov_tables:
        rep.warn(CASE_DOC, "没找到覆盖项清单表（表头应含 %s），逐条检查跳过" % "、".join(COV_COLS))
    tcovs = defined(parsed, text, COV_COLS, "TCOV-")
    if tcovs:
        rep.ok("覆盖项共 %d 个，都有定义处：%s"
               % (len(tcovs), brief(sorted(tcovs), "TCOV-")))
    rows = sum(len(body) for _, body in cov_tables)
    if cov_tables and rows != len(tcovs):
        rep.err(CASE_DOC, "覆盖项表里共 %d 行，编号有 %d 个，对不上" % (rows, len(tcovs)))

    # 覆盖项清单逐行：可追溯性不能空，指到的模型要存在
    for head, body in pick_all(parsed, COV_COLS):
        for row in body:
            if len(row) < len(COV_COLS):
                rep.err(CASE_DOC, "覆盖项有一行栏数不够：%s" % " | ".join(row))
                continue
            trace = row[head.index("可追溯性")]
            if not trace:
                rep.err(CASE_DOC, "覆盖项 %s 的「可追溯性」是空的" % row[0])
                continue
            trace_tms = re.findall(r"TM-(\d+)", trace)
            if not trace_tms:
                rep.err(CASE_DOC, "覆盖项 %s 的「可追溯性」没写 TM- 编号"
                                  "——这一栏至少填模型编号" % row[0])
            if tms is not None:
                for n in trace_tms:
                    if int(n) not in tms:
                        rep.err(CASE_DOC, "覆盖项 %s 追溯到 TM-%s，模型文档里没有这个模型"
                                % (row[0], n))

    # 用例定义处：宽表首格、加粗标签、标题，三种版面都认
    case_tables = pick_all(parsed, CASE_COLS)
    if not case_tables:
        rep.warn(CASE_DOC, "没找到用例表（表头应含 %s），用例定义处只按标题与加粗标签认"
                  % "、".join(CASE_COLS))
    wrong = sorted({head[0] for head, _ in case_tables if head[0] != "唯一标识符"})
    if wrong:
        # 一份文档里常有好几张用例表（按风险分组），同一条错误只报一次
        rep.err(CASE_DOC, "用例表首栏写的是「%s」，模板第四节这一栏叫「唯一标识符」"
                % "、".join(wrong))
    for head, body in pick_all(parsed, COV_COLS):
        check_name_col(head, body, rep, CASE_DOC, "覆盖项清单")
    for head, body in case_tables:
        check_name_col(head, body, rep, CASE_DOC, "用例表")
    # 用例表里那三栏逐行不能空。空着一格是静默的：读的人当它是「没写」，
    # 落成的人当它是「随便」，一条用例到落成那一步就散了。
    blanks = []
    for head, body in case_tables:
        for row in body:
            if len(row) < len(head):
                rep.err(CASE_DOC, "用例表有一行栏数不够：%s" % " | ".join(row))
                continue
            for col in CASE_COLS:
                if not row[head.index(col)]:
                    blanks.append((row[0], col))
    for name, col in sorted(blanks):
        rep.err(CASE_DOC, "用例 %s 的「%s」栏是空的——模板第四节里这三栏逐条都要写"
                % (name, col))
    tcs = defined(parsed, text, CASE_COLS, "TC-")
    if tcs:
        rep.ok("用例共 %d 个，都有定义处：%s" % (len(tcs), brief(sorted(tcs), "TC-")))
    rows = sum(len(body) for _, body in case_tables)
    if case_tables and rows != len(tcs):
        rep.err(CASE_DOC, "用例表里共 %d 行，编号有 %d 个，对不上" % (rows, len(tcs)))

    # 「判据落在哪一层」那一栏：栏在不在、取值对不对。取值写错是静默的——落成那一步
    # 才发现判据落错了地方，那时候通用稿已经定了稿。栏整个不在时只提示：更早的版本上
    # 没有这一栏，那时候写下的产出不该因此多出一条错。
    layers = case_layers(parsed)
    if any(LAYER_COL in head for head, _ in case_tables):
        wrong = {n: v for n, v in layers.items() if not v.startswith(LAYERS)}
        for n in sorted(wrong):
            rep.err(CASE_DOC, "用例 TC-%d 的「%s」栏取值不在给定的两个里：%s"
                              "——只能是 %s" % (n, LAYER_COL, wrong[n],
                                            "、".join(LAYERS)))
        blank = sorted(n for n, v in layers.items() if not v)
        for n in blank:
            rep.err(CASE_DOC, "用例 TC-%d 的「%s」栏是空的" % (n, LAYER_COL))
        if not wrong and not blank:
            rep.ok("「%s」栏 %d 条用例都填了，取值都在给定的两个里"
                   % (LAYER_COL, len(layers)))
    elif case_tables:
        rep.warn(CASE_DOC, "用例表里没有「%s」这一栏（模板第四节要这一栏）——"
                           "这一栏决定用例落成什么形式；产出是在更早的版本上写的就"
                           "照旧，新写的补上" % LAYER_COL)

    # 对应表
    head, body = pick(parsed, MAP_COLS)
    if head is None:
        rep.err(CASE_DOC, "末尾没有「覆盖项 ↔ 用例」对应表（表头应为：%s）" % " | ".join(MAP_COLS))
        return
    listed, empty, covered_ids = set(), [], set()
    infeasible = infeasible_covs(text)
    for row in body:
        if len(row) < len(MAP_COLS):
            rep.err(CASE_DOC, "对应表有一行栏数不够：%s" % " | ".join(row))
            continue
        m = re.fullmatch(r"TCOV-(\d+)", row[head.index("覆盖项编号")])
        if not m:
            rep.err(CASE_DOC, "对应表的覆盖项编号对不上格式：%s" % row[0])
            continue
        n = int(m.group(1))
        listed.add(n)
        if not row[head.index("覆盖项描述")]:
            rep.err(CASE_DOC, "TCOV-%d 那行的「覆盖项描述」是空的" % n)
        covered = row[head.index("覆盖它的用例编号")]
        if not covered:
            empty.append(n)
            continue
        if n in infeasible:
            continue          # 判过不可行了：不欠用例，原因写在「覆盖项描述」栏
        found = re.findall(r"TC-(\d+)", covered)
        if not found:
            # 既没有编号、也没写「不可行」：这一格谁也读不懂——是还欠着用例，还是
            # 判过不可行了？两种「没有用例」写成一个样子，读的人和脚本都分不出来。
            rep.err(CASE_DOC, "TCOV-%d 那行的「覆盖它的用例编号」没有 TC- 编号、也没写「%s」"
                              "——没有用例覆盖只有两种情形：判为不可行、已从分母里剔除的写"
                              "「%s」，还等着补用例的留空" % (n, INFEASIBLE, INFEASIBLE))
            continue
        for x in found:
            if int(x) not in tcs:
                rep.err(CASE_DOC, "TCOV-%d 引用了没有定义处的 TC-%s" % (n, x))
            covered_ids.add(int(x))

    if empty:
        rep.err(CASE_DOC, "对应表留空 %d 行：%s ——留空表示这条覆盖项还没有用例覆盖。"
                          "完成准则要求 100%% 时这里不该有空行，回第 4 步补用例；"
                          "准则更低、或者判为不可行已从分母里剔除的，写「%s」并说明为什么"
                % (len(empty), brief(empty, "TCOV-"), INFEASIBLE))
    for n in sorted(set(tcovs) - listed):
        rep.err(CASE_DOC, "TCOV-%d 没进对应表" % n)
    for n in sorted(listed - set(tcovs)):
        rep.err(CASE_DOC, "对应表里的 TCOV-%d 在覆盖项清单里找不到" % n)
    orphan = sorted(set(tcs) - covered_ids)
    if orphan:
        rep.err(CASE_DOC, "有定义处却没被任何覆盖项引用的用例：%s" % brief(orphan, "TC-"))
    if tcovs and set(tcovs) == listed and not empty and not orphan:
        rep.ok("对应表 %d 行：覆盖项一个不多一个不少、没有留空、没有孤儿用例" % len(body))
    return


def batch_block(text):
    """切出测试规程规格说明里的「各批落到哪」那一块；没有这一块时返回 None。"""
    m = re.search(r"^#{2,}\s*[^\n]*" + BATCH_HEAD + r"[^\n]*$", text, re.M)
    if not m:
        return None
    rest = text[m.end():]
    nxt = re.search(r"^##\s", rest, re.M)
    return rest[:nxt.start()] if nxt else rest


def coverage_block(text):
    """切出测试用例规格说明里的「覆盖率自检」那一块；没有这一块时返回 None。

    这一块是顶层小节，与别的块并列，所以切到下一个 `^##` 为止——同一份里还有别的
    块要切，各自认各自的块名，不并成一个。
    """
    m = re.search(r"^#{2,}\s*[^\n]*" + COVER_HEAD + r"[^\n]*$", text, re.M)
    if not m:
        return None
    rest = text[m.end():]
    nxt = re.search(r"^##\s", rest, re.M)
    return rest[:nxt.start()] if nxt else rest


def expand_cover_ids(cell):
    """「覆盖项编号」栏 → ([编号, ...], [认不出的段, ...])。

    一段一段分（顿号、半角与全角逗号都认）：`TCOV-3` 是单个，`TCOV-1～TCOV-4` 是
    范围。范围写反了（起点大于终点）算认不出；长过 `COVER_SPAN_MAX` 的也算——
    那必是笔误，照直展开会把脚本拖死。认不出的段原样带回去由调用方报错——
    这里不静默丢掉，丢掉了 T 就跟着算小。
    """
    nums, bad = [], []
    for part in re.split(r"[、,，]", cell):
        part = part.strip()
        if not part:
            continue
        m = COVER_RANGE.fullmatch(part)
        if m:
            a, b = int(m.group(1)), int(m.group(2))
            if a > b or b - a + 1 > COVER_SPAN_MAX:
                bad.append(part)
            else:
                nums.extend(range(a, b + 1))
            continue
        m = COVER_ID.fullmatch(part)
        if m:
            nums.append(int(m.group(1)))
            continue
        bad.append(part)
    return nums, bad


def _executor_kind(value):
    """「执行器」栏的取值认出的三值之一（允许后面带括号说明）；认不出返回 None。"""
    for word in EXECUTORS:
        if value.startswith(word):
            return word
    return None


def _check_dirs_for_row(row, head, names_map, rep):
    """一行「用例目录名」栏的核对（评测批与脚本批共用）。

    这一行的「规程」栏不是恰好一条 TP 时返回不报——批次表行级检查已经在
    「执行器」栏存在时报过（避免同一行两条错）；目录名清单要与编号技能派生的
    名字逐项全等。空值、重复、缺少、排序、条数五类差异的诊断文字沿用既有格式。
    """
    pi = head.index("规程")
    di = head.index(CASE_DIR_COL) if CASE_DIR_COL in head else None
    proc = row[pi] if pi < len(row) else ""
    tps = sorted({int(n) for n in re.findall(r"TP-(\d+)", proc)})
    if len(tps) != 1:
        return
    n = tps[0]
    cell = row[di] if di is not None and di < len(row) else ""
    if not cell.strip():
        rep.err(PROC_DOC, "「%s」表里 TP-%d 那一行的「%s」栏是空的——落成评测用例的"
                          "行要按执行顺序把该规程全部用例的目录名列全，顿号隔开"
                % (BATCH_HEAD, n, CASE_DIR_COL))
        return
    want = names_map.get(n)
    if want is None:
        rep.warn(PROC_DOC, "编号技能没给出 TP-%d 的派生名字（这条规程没排用例？），"
                           "「%s」栏这一行没查" % (n, CASE_DIR_COL))
        return
    tokens = [x.strip() for x in re.split(r"[、,，]", cell) if x.strip()]
    if tokens == want:
        rep.ok("TP-%d 的目录名清单 %d 条，与编号技能派生的名字逐项对得上"
               % (n, len(want)))
        return
    problems = []
    dup = sorted({t for t in tokens if tokens.count(t) > 1})
    if dup:
        problems.append("目录名清单里重复了：%s" % "、".join(dup))
    missing = [x for x in want if x not in tokens]
    if missing:
        problems.append("目录名清单里少：%s" % "、".join(missing))
    extra = [x for x in tokens if x not in want]
    if extra:
        problems.append("目录名清单里多出：%s" % "、".join(extra))
    for pos, (got, exp) in enumerate(zip(tokens, want), 1):
        if got != exp:
            problems.append("第 %d 个对不上：写的是 %s，应为 %s" % (pos, got, exp))
    if not problems:
        problems.append("条数对不上：写了 %d 条，应为 %d 条" % (len(tokens), len(want)))
    rep.err(PROC_DOC, "TP-%d 的「%s」栏与编号技能派生的名字对不上——%s"
            % (n, CASE_DIR_COL, "；".join(problems)))


def check_case_dirs(head, body, rep, names_map):
    """「各批落到哪」表里评测批行与填了目录名的脚本批行：「用例目录名」栏与派生的名字对得上。

    判哪一行是评测批，看「执行器」栏（文档模板第五节：那一栏里的「控制器」与
    「子代理」都归落成评测用例的那一批）。落成可跑测试的行（执行器是「脚本」）
    这一栏按模板空着，空着不报；写了的照样与派生的名字逐项对（B10）。

    「规程」栏的条数问题由 check_batches 的 B11 行级检查负责，这里不重复报。
    表里没有「执行器」栏时判不出哪几行是评测批，整块跳过，不猜——报一个「查过了」
    反而更坏。但跳过要留一句话：末尾照打「机械项全过」，不吭声的话读的人会以为这
    一栏查过了。所以跳过时走提示通道说一声，不加错。

    names_map 是编号技能 names 给的 {规程号: [目录名, ...]}；None 表示 names 退 2
    （已经报了错），这一栏整块跳过。
    """
    if names_map is None:
        return
    if "执行器" not in head:
        rep.warn(PROC_DOC, "「%s」表里没有「执行器」栏，看不出哪几行落成评测用例——"
                           "「%s」这一栏这次没查" % (BATCH_HEAD, CASE_DIR_COL))
        return
    ei = head.index("执行器")
    di = head.index(CASE_DIR_COL) if CASE_DIR_COL in head else None
    for row in body:
        val = row[ei] if ei < len(row) else ""
        if val.startswith(EVAL_EXECUTORS):
            _check_dirs_for_row(row, head, names_map, rep)
            continue
        if val.startswith("脚本"):
            cell = row[di] if di is not None and di < len(row) else ""
            if cell.strip():
                _check_dirs_for_row(row, head, names_map, rep)
            continue
        if not val.startswith(EXECUTORS):
            # 取值不在给定的几个里（写错字那种）也查不了，同样留一句话：
            # 「脚本」是正常的不查，别的都得说一声。
            rep.warn(PROC_DOC, "「%s」表里这一行的「执行器」栏是「%s」，不在给定的"
                               "几个里——这一行的「%s」栏没查"
                    % (BATCH_HEAD, val, CASE_DIR_COL))


def check_batches(text, rep, tps, names_map, executors=None):
    """「各批落到哪」那一块：在不在；表里列出的规程是不是全部规程；表头有「执行器」
    栏时逐行查 B11 的几项。

    只管机械项——分得对不对（判据落在哪、分界有没有劈开一条规程）是判断，
    脚本报不了。这里只保证「每条规程都被表列到」与「表里没有不存在的号」，
    有了这两条，人看那张表时才不至于漏看半套。

    有「执行器」栏时（B11）：一行恰好一个 TP（同号重复写两次按两个号计数）、
    同一 TP 不占多行、不跨脚本批与评测批、「落到哪」栏非空、行执行器与规程块里
    的「执行器」一致。没有「执行器」栏时分不出批，整块跳过，只做原有列全与
    存在性检查。

    names_map 从编号技能 names 取来，「用例目录名」那一栏靠它逐项对。
    executors 是 check_proc 从各 TP 块读出的 {规程号: 执行器值}；缺省（None）或
    某条规程没有合法取值时跳过一致性检查。
    """
    block = batch_block(text)
    if block is None:
        rep.err(PROC_DOC, "没有「%s」这一块——规程按落点分批，分法与各批落到哪"
                          "写在这里；只落一类也要写，表里一行" % BATCH_HEAD)
        return
    head, body = pick(tables(block), BATCH_COLS)
    if head is None:
        rep.err(PROC_DOC, "「%s」里没有那张表（表头至少要有：%s）"
                % (BATCH_HEAD, " | ".join(BATCH_COLS)))
        return
    if not body:
        rep.err(PROC_DOC, "「%s」表一行都没有——只落一类也要写一行，"
                          "写明全部规程落同一处" % BATCH_HEAD)
        return
    i = head.index("规程")
    listed = set()
    for row in body:
        if len(row) <= i or not row[i]:
            rep.err(PROC_DOC, "「%s」表有一行的「规程」栏是空的：%s"
                    % (BATCH_HEAD, " | ".join(row)))
            continue
        listed |= {int(n) for n in re.findall(r"TP-(\d+)", row[i])}
    missing = sorted(set(tps) - listed)
    if missing:
        rep.err(PROC_DOC, "这些规程没被「%s」那张表列到：%s"
                % (BATCH_HEAD, brief(missing, "TP-")))
    extra = sorted(listed - set(tps))
    if extra:
        rep.err(PROC_DOC, "「%s」那张表里列了不存在的规程：%s"
                % (BATCH_HEAD, brief(extra, "TP-")))
    if not missing and not extra:
        rep.ok("「%s」那张表把 %d 条规程都列到了" % (BATCH_HEAD, len(tps)))
    if "执行器" in head:
        ei = head.index("执行器")
        li = head.index("落到哪")
        tp_rows = {}
        buckets = {}
        for idx, row in enumerate(body, 1):
            if len(row) <= i or not row[i]:
                continue
            proc = row[i]
            row_tps = [int(n) for n in re.findall(r"TP-(\d+)", proc)]
            if len(row_tps) != 1:
                rep.err(PROC_DOC, "「%s」表里这一行的「规程」栏要一条规程一行——"
                                  "这一行写的是「%s」" % (BATCH_HEAD, proc))
            uniq = sorted(set(row_tps))
            for tp in uniq:
                tp_rows.setdefault(tp, []).append(idx)
            val = row[ei] if ei < len(row) else ""
            kind = _executor_kind(val)
            if kind is not None:
                bucket = "脚本" if kind == "脚本" else "评测"
                for tp in uniq:
                    buckets.setdefault(tp, set()).add(bucket)
            dest = row[li] if li < len(row) else ""
            if not dest.strip():
                for tp in uniq:
                    rep.err(PROC_DOC, "「%s」表里 TP-%d 那一行的「落到哪」栏是空的"
                            % (BATCH_HEAD, tp))
            for tp in uniq:
                block_val = executors.get(tp) if executors else None
                block_kind = _executor_kind(block_val) if block_val else None
                if kind is not None and block_kind is not None \
                        and block_kind != kind:
                    rep.err(PROC_DOC, "TP-%d 在规程块里的「执行器」是「%s」，"
                                      "「各批落到哪」表里写的是「%s」——两处对不上"
                            % (tp, block_val, val))
        for tp in sorted(tp_rows):
            if len(tp_rows[tp]) > 1:
                rep.err(PROC_DOC, "「%s」表里 TP-%d 出现在多行（第 %s 行）"
                                  "——一条规程只在一行"
                        % (BATCH_HEAD, tp,
                           "、".join(str(x) for x in tp_rows[tp])))
        for tp in sorted(buckets):
            if len(buckets[tp]) > 1:
                rep.err(PROC_DOC, "TP-%d 同时排在脚本批与评测批——分界要落在规程边界上"
                        % tp)
    check_case_dirs(head, body, rep, names_map)


def check_coverage(text, rep):
    """「覆盖率自检」那一块：在不在、表齐不齐、数对不对得上。

    核的是机械项——T 等于那一栏列出来的条数、N 等于这些编号在对应表里非空的条数、
    覆盖率栏的算式算得对、引的编号都有定义处。T 该是几（那要拿各技术的算式核模型，
    模型是自由格式）、完成准则要求抄得对不对（那是散文），脚本核不了。
    「覆盖率自检」块与表头在但一行数据都没有时先记通过项放行（第 6 步先机械核对，
    覆盖率由独立复查子代理重算后再由主流程写入）；填入数据行后照常严核。
    """
    block = coverage_block(text)
    if block is None:
        rep.err(CASE_DOC, "没有「%s」这一块——第 6 步算出来的覆盖率连同 N、T 写在这一块里"
                % COVER_HEAD)
        return
    head, body = pick(tables(block), COVER_COLS)
    if head is None:
        rep.err(CASE_DOC, "「%s」里没有那张表（表头应为：%s）"
                % (COVER_HEAD, " | ".join(COVER_COLS)))
        return
    if not body:
        rep.ok("覆盖率自检表暂无数据行（待第 6 步重算后写入）")
        return

    defined_cov = defined(tables(text), text, COV_COLS, "TCOV-")
    # 按表头名取栏，与 check_case 同一套。按位次取（row[0]、row[2]）的话，对应表
    # 前面多一栏——比如加一列「序号」——就会读错栏，报出「只有 0 条非空」这种假错。
    map_head, map_body = pick(tables(text), MAP_COLS)
    covered = {}
    for row in map_body or []:
        if not row or not map_head or len(row) < len(map_head):
            continue
        m = COVER_ID.fullmatch(row[map_head.index("覆盖项编号")].strip())
        if m:
            # 「已被用例覆盖」认的是编号，不是「这一格有没有字」：判为不可行的那一格
            # 写着「不可行」，有字，但它一条用例也没覆盖。
            covered[int(m.group(1))] = bool(
                re.search(r"TC-\d+", row[map_head.index("覆盖它的用例编号")]))

    listed, bad_rows = set(), 0
    for row in body:
        cells = list(row) + [""] * (len(COVER_COLS) - len(row))
        tech = cells[0]
        where = "「%s」表里%s那一行" % (COVER_HEAD, ("%s" % tech) if tech else "有一行")
        if not all(cells[:len(COVER_COLS)]):
            rep.err(CASE_DOC, "%s有空栏——六栏都要填" % where)
            bad_rows += 1
            continue
        nums, bad = expand_cover_ids(cells[1])
        if bad:
            rep.err(CASE_DOC, "%s的「覆盖项编号」栏认不出这几段：%s"
                              "（写成 TCOV-3 或 TCOV-1～TCOV-4；范围别写反、"
                              "一段别超过 %d 条）" % (where, "、".join(bad), COVER_SPAN_MAX))
            bad_rows += 1
            continue
        if not nums:
            rep.err(CASE_DOC, "%s的「覆盖项编号」栏一个编号都没有" % where)
            bad_rows += 1
            continue
        listed.update(nums)
        unknown = [n for n in nums if n not in defined_cov]
        if unknown:
            # 写的是范围时，展开会把已删的空号也带进来：这是写法问题，不是编号写错。
            hint = ("——跨过已删的空号时不许写范围，改写成逐个列（如 TCOV-1、TCOV-3），"
                    "T 按实际条数写" if re.search(r"[～~]", cells[1]) else "")
            rep.err(CASE_DOC, "%s引的编号在覆盖项清单里没有定义处：%s%s"
                    % (where, brief(unknown, "TCOV-"), hint))
            bad_rows += 1
            continue
        m = COVER_CELL.fullmatch(cells[4].replace(" ", ""))
        if not m:
            rep.err(CASE_DOC, "%s的「覆盖率」栏写成「%s」——照 N÷T＝xx.x%% 写"
                    % (where, cells[4]))
            bad_rows += 1
            continue
        t_raw, n_raw = cells[2], cells[3]
        # 用 isdecimal 不用 isdigit：`'²'.isdigit()` 是 True 而 `int('²')` 会抛，
        # 上标、圈号这类数字字符（从别处粘过来常带）会把整份报告打废。
        if not t_raw.isdecimal() or int(t_raw) != len(nums):
            rep.err(CASE_DOC, "%s的「覆盖项总数 T」写的是 %s，这一栏列了 %d 条覆盖项"
                    % (where, t_raw, len(nums)))
            bad_rows += 1
            continue
        if not n_raw.isdecimal() or int(n_raw) > int(t_raw):
            rep.err(CASE_DOC, "%s的「已被用例覆盖 N」写的是 %s，T 是 %s"
                    % (where, n_raw, t_raw))
            bad_rows += 1
            continue
        if (int(m.group(1)), int(m.group(2))) != (int(n_raw), int(t_raw)):
            rep.err(CASE_DOC, "%s的覆盖率栏写的是 %s÷%s，与 T、N 两栏（%s÷%s）对不上"
                    % (where, m.group(1), m.group(2), n_raw, t_raw))
            bad_rows += 1
            continue
        want = round(int(n_raw) * 100.0 / int(t_raw), 1)
        if abs(float(m.group(3)) - want) > 1e-9:
            rep.err(CASE_DOC, "%s的覆盖率写成 %s%%，按 %s÷%s 算应是 %s%%"
                    % (where, m.group(3), n_raw, t_raw, "%g" % want))
            bad_rows += 1
            continue
        real = sum(1 for n in nums if covered.get(n))
        if real != int(n_raw):
            rep.err(CASE_DOC, "%s写的是 %s 条已被用例覆盖，对应表里这些编号只有 %d 条非空"
                    % (where, n_raw, real))
            bad_rows += 1

    if bad_rows:
        # 有行报了错就先不报「这些编号没进任何一行」：那几行的编号可能压根没解析
        # 出来，报出去是假话——编号明明写在那一行里，读的人会照着去补重复的行。
        # 行里那些错改完，这一句自然就对了。
        return
    rep.ok("覆盖率自检 %d 行" % len(body))
    left = sorted(n for n in defined_cov if n not in listed)
    if left:
        rep.warn(CASE_DOC, "覆盖项清单里有 %d 条没进「%s」的任何一行：%s"
                          "（判为不可行、已剔除的不列，那是正常的；不是不可行就该列上）"
                 % (len(left), COVER_HEAD, brief(left, "TCOV-")))


# 规程排用例的那一栏。加粗字段与两列表行两种写法都收（范本用的是后者）。
PROC_ORDER_FIELD = "有序执行测试用例"
ORDER_BOLD = re.compile(r"^\*\*" + PROC_ORDER_FIELD + r"\*\*[：:]\s*(.*?)\s*$", re.M)
ORDER_ROW = re.compile(r"^\|\s*" + PROC_ORDER_FIELD + r"\s*\|\s*([^|]*?)\s*\|\s*$", re.M)


def _strip_order_parens(content: str) -> str:
    """去掉成对且不跨行的圆括号及其中的内容（从最内层逐层剥），不配对或跨行的括号原样保留。

    与 plugin/skills/numbering-manager/scripts/numbering.py 的
    _strip_order_parens 同一规则，改动须同步。
    """
    pattern = re.compile(r"\([^()\n]*\)|（[^（）\n]*）")
    limit = len(content) // 2 + 1
    for _ in range(limit):
        stripped = pattern.sub("", content)
        if stripped == content:
            break
        content = stripped
    return content


def proc_cases(text):
    """测试规程规格说明：每条规程排了哪些用例。返回 (order, mentioned, bad_head)。

    - `order`：{规程号: [用例号，按「有序执行测试用例」栏里的先后]}。位次按这一栏
      数，不按编号大小——按前置与后置条件排出来的次序与编号序本来就可以不一样。
    - `mentioned`：所有规程块里出现过的用例号，含「启动」「停止与结束」那几栏里
      顺带提到的。保留在返回值里供兼容；「每条用例都被某条规程排到」改用 `order`
      （见 B8），不再拿「提到过」当「排进去」。
    - `bad_head`：标题没以编号起头、但标题里带着编号的那几块（「一、TP-1 主干」
      这种）。这时「一条也没排到」是这个格式问题造成的，得说准是哪一处。

    一条规程从它的标题到下一个标题算一块。标题必须以编号起头：认错了标题，块就切错，
    用例会算到别的规程头上。

    check_proc 与 check_coverage 那一侧都用这一份：两边各写一份，迟早一边认得出、
    一边认不出。
    """
    order, mentioned, bad_head = {}, set(), []
    for block in re.split(r"^#{1,6}\s+", text, flags=re.M)[1:]:
        first = block.splitlines()[0].strip() if block.strip() else ""
        m = re.match(r"TP-(\d+)", first)
        if not m:
            if re.search(r"TP-\d+", first):
                bad_head.append(first)
            continue
        mentioned |= {int(n) for n in re.findall(r"TC-(\d+)", block)}
        found = ORDER_BOLD.findall(block) + ORDER_ROW.findall(block)
        content = _strip_order_parens(found[0] if found else "")
        order[int(m.group(1))] = [int(n) for n in
                                  re.findall(r"TC-(\d+)", content)]
    return order, mentioned, bad_head


def _check_proc_subheadings(text: str, rep: Report) -> None:
    """B18：TP 标题之后、下一个同级或更高级标题之前，不许出现更深一级的标题。

    按任意标题切块（proc_cases 与编号技能的 find_procedures 都这样切）会把这条
    规程的「有序执行测试用例」栏截断：子标题一出现，块就在那里断了。这里把它报成
    机械错误。每个 TP 报第一条即止；没有 TP 标题或没有子标题时无输出。
    """
    heads = []
    for lineno, line in enumerate(text.splitlines(), 1):
        m = re.match(r"^(#{1,6})\s+(.*?)\s*$", line)
        if m:
            heads.append((lineno, len(m.group(1)), m.group(2)))
    for i, (_lineno, level, title) in enumerate(heads):
        m = re.match(r"TP-(\d+)", title)
        if not m:
            continue
        for sub_line, sub_level, sub_title in heads[i + 1:]:
            if sub_level <= level:
                break
            rep.err(PROC_DOC, "TP-%d 里出现更深一级的子标题「%s」（第 %d 行）——"
                              "按任意标题切块会把这条规程的「有序执行测试用例」"
                              "栏截断；把子标题移到规程块外或改成非标题写法"
                    % (int(m.group(1)), sub_title, sub_line))
            break


_PROC_COUNT_SENTENCE = re.compile(
    r"本文件把\s*(\d+)\s*条测试用例编排成\s*(\d+)\s*条测试规程")


def _check_proc_count_sentence(text, tps, case_count, rep):
    """B17：开头段里的固定计数句「本文件把 a 条测试用例编排成 b 条测试规程」。

    只在命中固定句式、且拿得到用例总数（case_count 非 None）时比对数字；
    未命中、拿不到或数字相等都静默跳过，不提示、不报错。
    """
    if case_count is None:
        return
    parts = sections(text)
    lead = parts[0][1] if parts and parts[0][0] is None else ""
    m = _PROC_COUNT_SENTENCE.search(lead)
    if not m:
        return
    said_cases, said_tps = int(m.group(1)), int(m.group(2))
    actual_tps = len(tps)
    if said_cases != case_count or said_tps != actual_tps:
        rep.err(PROC_DOC, "开头计数句写「%s」，实际定义了 %d 条测试用例、%d 条测试规程"
                % (m.group(0), case_count, actual_tps))


# doc_entries 按文档名认这个文档有哪些条目系列：(prefix, 表头必须含齐的栏)
# 栏为 None 的用 doc_blocks 按标题切块（模型与规程不写成宽表）。
_ENTRY_SERIES = {
    MODEL_DOC: (("TM-", None),),
    PROC_DOC: (("TP-", None),),
    CASE_DOC: (("TCOV-", COV_COLS), ("TC-", CASE_COLS)),
    DATA_DOC: (("DATA-", DATA_COLS),),
    ENV_DOC: (("ENV-", ENV_COLS),),
    DECISION_DOC: (("DEC-", DEC_COLS),),
}

# B6 重复定义检查按这个系列顺序查：表头必须含齐的定义栏；空列表表示「用全部表」
# （TM-/TP- 与既有 defined 的口径一致，按全部表认表首格）。
_DEF_SERIES = (
    ("TM-", []),
    ("TCOV-", COV_COLS),
    ("TC-", CASE_COLS),
    ("TP-", []),
    ("DATA-", DATA_COLS),
    ("ENV-", ENV_COLS),
    ("DEC-", DEC_COLS),
)


def doc_blocks(text: str, prefix: str) -> list[dict]:
    """标题以 prefix 加数字起头的块，按行号升序；同号块保留多条。

    块从标题行到下一个任意级别标题前一行（或文件末）。字段：id（编号）、
    title（标题文字，不含 #）、level（# 个数）、start（标题行号，1 起）、
    end（块末行号，含）、text（start 到 end 的原始文本，含标题行）。
    标题以 prefix 后紧跟数字起头才收；没以编号起头的标题不算块。
    """
    lines = text.splitlines()
    heads = []
    for lineno, line in enumerate(lines, 1):
        m = re.match(r"^(#{1,6})\s+(.*?)\s*$", line)
        if m:
            heads.append((lineno, len(m.group(1)), m.group(2)))
    blocks = []
    for i, (lineno, level, title) in enumerate(heads):
        m = re.match(re.escape(prefix) + r"(\d+)", title)
        if not m:
            continue
        end = heads[i + 1][0] - 1 if i + 1 < len(heads) else len(lines)
        blocks.append({
            "id": int(m.group(1)),
            "title": title,
            "level": level,
            "start": lineno,
            "end": end,
            "text": "\n".join(lines[lineno - 1:end]),
        })
    return blocks


def _table_entry_rows(text, prefix, cols):
    """表头含齐 cols 的表里，首格恰好是 prefix 加数字的数据行：(编号, 行号, 原文)。"""
    out = []
    blocks, cur = [], []
    for lineno, raw in enumerate(text.splitlines(), 1):
        s = raw.strip()
        if s.startswith("|") and s.endswith("|") and len(s) > 1:
            cur.append((lineno, raw, s))
        else:
            if cur:
                blocks.append(cur)
            cur = []
    if cur:
        blocks.append(cur)
    for block in blocks:
        if len(block) < 2:
            continue
        rows = [split_row(item[2]) for item in block]
        if not all(re.fullmatch(r":?-{2,}:?", c) for c in rows[1]):
            continue
        head = rows[0]
        if not all(c in head for c in cols):
            continue
        for idx in range(2, len(block)):
            lineno, raw, _ = block[idx]
            row = rows[idx]
            if not row:
                continue
            m = re.fullmatch(re.escape(prefix) + r"(\d+)", row[0])
            if m:
                out.append((int(m.group(1)), lineno, raw))
    return out


def _entry_sort_key(entry):
    return (entry["start"], entry["end"])


def doc_entries(text: str, filename: str) -> list[dict]:
    """该文档的全部条目区域，按行号升序。

    字段：file（传入的 filename）、prefix、id、start、end、text。表格类条目
    （TCOV-、TC-、DATA-、ENV-、DEC-）取数据行：start=end=该行行号，text 为该行
    原文；模型/规程条目（TM-、TP-）取 doc_blocks 的每个块。同号重复给出多条。
    """
    out = []
    for prefix, cols in _ENTRY_SERIES.get(filename, ()):
        if cols is None:
            for b in doc_blocks(text, prefix):
                out.append({
                    "file": filename,
                    "prefix": prefix,
                    "id": b["id"],
                    "start": b["start"],
                    "end": b["end"],
                    "text": b["text"],
                })
            continue
        for num, lineno, raw in _table_entry_rows(text, prefix, cols):
            out.append({
                "file": filename,
                "prefix": prefix,
                "id": num,
                "start": lineno,
                "end": lineno,
                "text": raw,
            })
    out.sort(key=_entry_sort_key)
    return out


def check_proc(text, rep, tcs, names_map, layers=None, case_count=None):
    """测试规程规格说明：栏齐；用例排得进去也排得全。

    names_map：编号技能 names 派生的 {规程号: [目录名, ...]}，转给 check_batches 对
    「用例目录名」那一栏。
    layers：从测试用例规格说明取来的 {用例号: 「判据落在哪一层」栏的值}，用来与
    「执行器」栏对——两栏分处两份文档，却是同一件事的两面，见 EXECUTOR_LAYER 那一段。
    case_count：用例总数，供 B17 窄检查用，缺省跳过。
    """
    _check_proc_subheadings(text, rep)
    parsed = tables(text)

    tps = defined(parsed, text, [], "TP-")
    if tps:
        rep.ok("规程共 %d 个，都有定义处：%s" % (len(tps), brief(sorted(tps), "TP-")))
    _check_proc_count_sentence(text, tps, case_count, rep)

    blocks = doc_blocks(text, "TP-")
    executor_map = {}
    executors = None
    if blocks:
        # B14/B7：按块查字段、执行器、改动文件与英文名（同号块各查各的）
        for b in blocks:
            _check_block_name(b, "TP-", PROC_DOC, "规程", "条", rep)
            for label in _PROC_FIELDS:
                if not any(field_values(b["text"], label)):
                    rep.err(PROC_DOC, "规程缺栏目：%s（TP-%d）" % (label, b["id"]))
        bad_exec = set()
        for label, allowed in (("执行器", EXECUTORS), ("改动文件", CHANGES)):
            all_ok = True
            for b in blocks:
                values = field_values(b["text"], label)
                filled = [v for v in values if v]
                if len(filled) != 1:
                    rep.err(PROC_DOC, "%d 条规程，「%s」栏写了 %d 个（TP-%d）——"
                                       "每条规程都要有这一栏"
                            % (len(tps), label, len(filled), b["id"]))
                    all_ok = False
                    if label == "执行器":
                        bad_exec.add(b["id"])
                    continue
                value = filled[0]
                if not value.startswith(allowed):
                    rep.err(PROC_DOC, "「%s」栏的取值不在给定的几个里：%s"
                                       "——只能是 %s（TP-%d）"
                            % (label, value, "、".join(allowed), b["id"]))
                    all_ok = False
                    if label == "执行器":
                        bad_exec.add(b["id"])
                    continue
                if label == "执行器":
                    if b["id"] in executor_map and executor_map[b["id"]] != value:
                        bad_exec.add(b["id"])
                    else:
                        executor_map[b["id"]] = value
            if all_ok:
                rep.ok("「%s」栏 %d 条规程都填了" % (label, len(tps)))
        # 同号多块里只要有一块执行器缺失或非法，这条 TP 就不进 executor_map：
        # 层次检查与批次表一致性检查跳过它，不拿另一块的值顶替。
        for bad in bad_exec:
            executor_map.pop(bad, None)
        # 有定义却没有标题块（只有加粗定义）的 TP：保留原有全篇粗查，并逐条按
        # 加粗定义切块查英文名（标题块里的英文名已在上面逐块查过，不重复报）。
        missing_ids = set(tps) - {b["id"] for b in blocks}
        if missing_ids:
            covered, entry_names = _check_bold_def_names(
                text, "TP-", PROC_DOC, "规程", "条", missing_ids, rep)
            missing = [f for f in _PROC_FIELDS_FALLBACK
                       if not (f == NAME_COL and missing_ids <= covered)
                       and ("**%s**" % f) not in text
                       and ("| %s |" % f) not in text]
            if missing:
                rep.err(PROC_DOC, "规程缺栏目：%s" % "、".join(missing))
            block_names = set()
            for b in blocks:
                block_names.update(field_values(b["text"], NAME_COL))
            for value in dict.fromkeys(name_fields(text)):
                if value not in block_names and value not in entry_names:
                    check_name(value, rep, PROC_DOC, "规程")
    else:
        # 没有标题块的旧写法：维持原有全篇字段查法、英文名数量对账与执行器检查
        missing = [f for f in _PROC_FIELDS_FALLBACK
                   if ("**%s**" % f) not in text and ("| %s |" % f) not in text]
        if missing:
            rep.err(PROC_DOC, "规程缺栏目：%s" % "、".join(missing))

        # 规程自己的英文名，与 names_map（用例的目录名）不是一回事，名字错开
        proc_names = name_fields(text)
        if proc_names and len(proc_names) != len(tps):
            rep.err(PROC_DOC, "%d 条规程，英文名写了 %d 个——每条规程都要有一个"
                    % (len(tps), len(proc_names)))
        for value in proc_names:
            check_name(value, rep, PROC_DOC, "规程")

        for label, allowed in (("执行器", EXECUTORS), ("改动文件", CHANGES)):
            values = field_values(text, label)
            if len(values) != len(tps):
                rep.err(PROC_DOC, "%d 条规程，「%s」栏写了 %d 个——每条规程都要有这一栏"
                        % (len(tps), label, len(values)))
                continue
            surplus = [v for v in values if not v.startswith(allowed)]
            for value in surplus:
                rep.err(PROC_DOC, "「%s」栏的取值不在给定的几个里：%s——只能是 %s"
                        % (label, value, "、".join(allowed)))
            if not surplus:
                rep.ok("「%s」栏 %d 条规程都填了" % (label, len(values)))
                if label == "执行器":
                    executors = values

    if not tps:
        return
    # 切块这件事只留一份实现（proc_cases）：用例覆盖与 layers 对执行器都用它。
    order, _mentioned, bad_head = proc_cases(text)
    # B8：排了哪些以「有序执行测试用例」栏为准（B9 已在 proc_cases 里剔除括号说明），
    # 块里别处顺带提到的（mentioned）不算排进去；同一条规程里重复列的另报。
    scheduled = {tc for lst in order.values() for tc in lst}
    for tp in sorted(order):
        counts = {}
        for tc in order[tp]:
            counts[tc] = counts.get(tc, 0) + 1
        dup = sorted(tc for tc, k in counts.items() if k > 1)
        if dup:
            rep.err(PROC_DOC, "TP-%d 的「%s」栏里重复列了用例：%s"
                    % (tp, PROC_ORDER_FIELD,
                       "、".join("TC-%d（出现 %d 次）" % (tc, counts[tc])
                                for tc in dup)))
    check_batches(text, rep, set(tps), names_map, executors=executor_map)

    # 「执行器」栏与用例那一栏「判据落在哪一层」对不对得上（见 EXECUTOR_LAYER）。
    # 两栏分处两份文档，说的却是同一件事的两面，而分批正是按这两栏分的：错了会把
    # 一条要读过程的用例落成一段跑命令的代码。
    #
    # 只查一个方向：脚本跑的规程，排的用例一条都不许是「要读执行过程」——脚本读不回
    # 「它跑起来一路做了什么」。反过来不查：控制器排的用例里混着「落在输出上」是常事
    # （一条用例被两条规程各排一次，两条的执行器可以不一样），且按分批的规矩，
    # 控制器与子代理本来就整条归评测用例那一批。
    if layers:
        if blocks:
            pairs = [(tp, executor_map[tp]) for tp in sorted(executor_map)]
        elif executors:
            pairs = list(zip(sorted(tps), executors))
        else:
            pairs = []
        for tp, value in pairs:
            if not value.startswith("脚本"):
                continue
            off = [tc for tc in order.get(tp, [])
                   if layers.get(tc) and not layers[tc].startswith("落在输出上")]
            if off:
                rep.err(PROC_DOC, "TP-%d 的「执行器」是「脚本」，它排的这几条用例"
                                  "「%s」栏写的却是「要读执行过程」：%s——脚本读不回"
                                  "「它跑起来一路做了什么」，这样的判据它判不了；"
                                  "要么把执行器改成控制器或子代理，要么把判据落到"
                                  "命令、退出码与盘上的文件上"
                        % (tp, LAYER_COL, brief(off, "TC-")))

    if bad_head:
        rep.err(PROC_DOC, "这些规程的标题没以编号起头，认不出规程的边界：%s"
                          "——标题写成「TP-N 目标」的样子（编号紧跟 # 之后，前头不加序号）"
                % "、".join("「%s」" % s for s in bad_head))
    if not scheduled:
        if not bad_head:
            rep.err(PROC_DOC, "每条规程都没排出用例（「有序执行测试用例」那栏是空的？）")
        return
    un = sorted(set(tcs) - scheduled)
    if un:
        rep.err(PROC_DOC, "这些用例没被任何一条规程排进去：%s" % brief(un, "TC-"))
    else:
        rep.ok("全部 %d 条用例都被规程排到了" % len(tcs))


def check_flat(text, rep, name, cols, prefix, used=None):
    """测试数据需求 / 测试环境需求：栏写死，编号与行数对得上。

    used：用例与规程里出现过的编号集合。给了就顺带报孤儿；给 None 表示不判
    ——两份引用文档缺一份时，缺的那份已经有硬错误，这里再刷一屏提示没有用。
    """
    parsed = tables(text)
    nums = defined(parsed, text, cols, prefix)
    if nums:
        label = "数据项" if prefix == "DATA-" else "环境项"
        rep.ok("%s共 %d 个，都有定义处：%s" % (label, len(nums), brief(sorted(nums), prefix)))

    if used is not None:
        idle = sorted(set(nums) - used)
        if idle:
            rep.warn(name, "这些编号定义了，但用例与规程里都没引用：%s"
                           "——确认是故意不引，还是漏了" % brief(idle, prefix))

    head, body = pick(parsed, cols)
    if head is None:
        rep.err(name, "没找到表头为「%s」的表" % " | ".join(cols))
        return
    # 「英文名」是模板给这两份加的栏（模板第二、六、七节），决策依据那份不走这里
    if NAME_COL not in head:
        rep.err(name, "缺栏目：%s" % NAME_COL)
    want = [c for c in cols + [NAME_COL] if c in head]
    extra = [c for c in head if c not in cols + [NAME_COL]]
    if extra:
        rep.err(name, "多出模板没有的栏：%s" % "、".join(extra))
    if len(body) != len(nums):
        rep.err(name, "表里 %d 行，编号有 %d 个，对不上" % (len(body), len(nums)))
    # 逐格按表头取，不按下标硬切：加了一栏之后位置全往后挪，按位置切会看错格子
    for row in body:
        if [c for c in want if head.index(c) >= len(row)]:
            rep.err(name, "有一行栏数不够：%s" % " | ".join(row))
            continue
        if [c for c in want if not row[head.index(c)]]:
            rep.err(name, "有一行有空栏：%s" % " | ".join(row))
    if NAME_COL in head:
        i = head.index(NAME_COL)
        for row in body:
            if len(row) > i:
                check_name(row[i], rep, name, row[0] if row else "?")


def sections(text):
    """按 `##` 标题切块，返回 [(标题, 正文), ...]。

    第一个标题之前的那一段，标题写 None。决策依据分两块写，两块各自的表要分开放、
    分开看，所以先按标题切开。
    """
    parts = re.split(r"^(##\s+[^\n]*)$", text, flags=re.M)
    out = [(None, parts[0])]
    for i in range(1, len(parts) - 1, 2):
        out.append((parts[i].strip(), parts[i + 1]))
    return out


def check_decision_blocks(text, rep):
    """两块分得对不对：用户拍板的单独在前一块，其余在后一块。

    分块是机械项——「依据的来源」栏只填 `技能定的`、`从测试项推的`、`用户给的` 之一，
    哪一行该归哪一块判得了。分开的意义在用处上：用户要能一眼看到自己拍板的那几条、
    随手改；混在一起，他就得逐行翻「依据的来源」栏才找得出来。
    """
    for title, body in sections(text):
        for head, rows in tables(body):
            if not all(c in head for c in DEC_COLS):
                continue
            i = head.index("依据的来源")
            src = [(r[0], r[i]) for r in rows if len(r) > i]
            if title is None or not (USER_HEAD in title or MODEL_HEAD in title):
                where = ("标题「%s」底下" % title) if title else "开头没有标题的那一段里"
                rep.err(DECISION_DOC, "%s有一张决策表，不在「%s」「%s」这两块里——"
                                      "这份分两块写：你拍板的那几条放「%s」，其余放「%s」"
                        % (where, USER_HEAD, MODEL_HEAD, USER_HEAD, MODEL_HEAD))
                continue
            if USER_HEAD in title:
                bad = ["%s（依据的来源写着「%s」）" % (dec, s) for dec, s in src
                       if s != USER_SRC]
                if bad:
                    rep.err(DECISION_DOC, "「%s」那一块只装「%s」那几条，这里混进了"
                                          "别的来源：%s"
                            % (USER_HEAD, USER_SRC, "、".join(bad)))
            else:
                bad = [dec for dec, s in src if s == USER_SRC]
                if bad:
                    rep.err(DECISION_DOC, "%s 的依据是「%s」，却写在「%s」那一块里——"
                                          "这几条要单独放在「%s」那一块，好让你一眼看到、"
                                          "随手就改"
                            % ("、".join(bad), USER_SRC, MODEL_HEAD, USER_HEAD))


_DEC_SOURCES = ("技能定的", "从测试项推的", USER_SRC)
_STEP_RE = re.compile(r"第 [0-6] 步")
_DEC_RANGE_COUNT_BEFORE = re.compile(
    r"共\s*(\d+)\s*条(?:测试)?用例[^。；;\n]*?TC-(\d+)\s*至\s*TC-(\d+)")
_DEC_RANGE_COUNT_AFTER = re.compile(
    r"TC-(\d+)\s*至\s*TC-(\d+)\s*共\s*(\d+)\s*条")
_DEC_RANGE_DATA_AFTER = re.compile(
    r"DATA-(\d+)\s*至\s*DATA-(\d+)\s*共\s*(\d+)\s*条")
_DEC_ORDER_ANCHOR = re.compile(r"顺序为[：:]")
_DEC_ORDER_ONE = re.compile(r"TC-(\d+)")
_DEC_ORDER_RANGE = re.compile(r"TC-(\d+)\s*(?:至|[～~])\s*TC-(\d+)")
_DEC_ORDER_GROUP_FULL = re.compile(r"^([^（）()]*)（([^（）()]*)）$")
_DEC_ORDER_GROUP_HALF = re.compile(r"^([^（）()]*)\(([^（）()]*)\)$")


def _check_one_decision_range(dec_id, prefix, a, b, n, rep):
    if a > b or b - a > COVER_SPAN_MAX:
        return
    actual = b - a + 1
    if actual != n:
        rep.err(DECISION_DOC,
                "%s 的「决定」里写的区间 %s-%d 至 %s-%d 实际有 %d 条，不是 %d 条"
                % (dec_id, prefix, a, prefix, b, actual, n))


def _check_decision_ranges(dec_id, cell, rep):
    """B20 第 1 条：「决定」格里的「区间 + 共 N 条」句式自洽（窄检查）。

    命中固定句式才查：a ≤ b 且跨度不超过 COVER_SPAN_MAX 时要求 b-a+1 == N；
    反向或超长跳过本条；未命中不报。
    """
    for m in _DEC_RANGE_COUNT_BEFORE.finditer(cell):
        _check_one_decision_range(dec_id, "TC", int(m.group(2)), int(m.group(3)),
                                  int(m.group(1)), rep)
    for m in _DEC_RANGE_COUNT_AFTER.finditer(cell):
        _check_one_decision_range(dec_id, "TC", int(m.group(1)), int(m.group(2)),
                                  int(m.group(3)), rep)
    for m in _DEC_RANGE_DATA_AFTER.finditer(cell):
        _check_one_decision_range(dec_id, "DATA", int(m.group(1)), int(m.group(2)),
                                  int(m.group(3)), rep)


def _parse_decision_order(tail):
    """把「顺序为：」后的子串按严格窄语法解析成 TC 序列；不合语法返回 None。

    语法：以 `→` 切成若干组，每组是「可选组标题 + 恰好一对括号（全角或半角）」，
    括号内以 `、`、`,`、`，` 分隔列表项，每项整体是 `TC-n` 或 `TC-a 至/～/~ TC-b`。
    括号外还写 TC 编号、括号内混非列表文字、组内两组括号、区间反向或超长、
    有空组或空列表项，都算不合语法。
    """
    seq = []
    for group in tail.split("→"):
        g = group.strip()
        m = _DEC_ORDER_GROUP_FULL.fullmatch(g) or _DEC_ORDER_GROUP_HALF.fullmatch(g)
        if not m:
            return None
        title, inner = m.group(1), m.group(2)
        if "TC-" in title or not inner.strip():
            return None
        for item in re.split(r"[、,，]", inner):
            s = item.strip()
            if not s:
                return None
            mr = _DEC_ORDER_RANGE.fullmatch(s)
            if mr:
                a, b = int(mr.group(1)), int(mr.group(2))
                if a > b or b - a > COVER_SPAN_MAX:
                    return None
                seq.extend(range(a, b + 1))
                continue
            mo = _DEC_ORDER_ONE.fullmatch(s)
            if not mo:
                return None
            seq.append(int(mo.group(1)))
    return seq


def _check_decision_order(dec_id, cell, proc_order, rep):
    """B20 第 2 条：「决定」格「顺序为：」清单与 TP「有序执行测试用例」逐项比。

    没有锚点、同格不是恰好一个 TP 编号、该 TP 不在 proc_order 里、或顺序清单
    不合严格窄语法时，整条静默跳过。
    """
    anchor = _DEC_ORDER_ANCHOR.search(cell)
    if not anchor or proc_order is None:
        return
    tps = re.findall(r"TP-(\d+)", cell)
    if len(tps) != 1:
        return
    tp = int(tps[0])
    if tp not in proc_order:
        return
    tail = cell[anchor.end():].rstrip()
    if tail.endswith("。"):
        tail = tail[:-1].rstrip()
    if not tail:
        return
    seq = _parse_decision_order(tail)
    if seq is None:
        return
    tp_seq = proc_order[tp]
    if seq == tp_seq:
        return
    common = min(len(seq), len(tp_seq))
    for i in range(common):
        if seq[i] != tp_seq[i]:
            rep.err(DECISION_DOC,
                    "%s 的「决定」里「顺序为」列的 TC 序列与 TP-%d 的"
                    "「有序执行测试用例」不一致：第 %d 项写的是 `TC-%d`，"
                    "规程栏是 `TC-%d`"
                    % (dec_id, tp, i + 1, seq[i], tp_seq[i]))
            return
    if len(seq) < len(tp_seq):
        rep.err(DECISION_DOC,
                "%s 的「决定」里「顺序为」列的 TC 序列与 TP-%d 的"
                "「有序执行测试用例」不一致：规程栏多出 %s，「决定」里没写"
                % (dec_id, tp,
                   "、".join("TC-%d" % n for n in tp_seq[len(seq):])))
    else:
        rep.err(DECISION_DOC,
                "%s 的「决定」里「顺序为」列的 TC 序列与 TP-%d 的"
                "「有序执行测试用例」不一致：「决定」里多出 %s，规程栏没有"
                % (dec_id, tp,
                   "、".join("TC-%d" % n for n in seq[len(tp_seq):])))


def check_decision(text, rep, proc_order=None):
    """决策依据文档：分两块写，一条决策一行，栏目齐、不留空。

    编号连续与否归编号技能查（DEC- 系列配了 contiguous）；这里管栏目与两块。
    proc_order：从测试规程规格说明的 proc_cases 取来的 {规程号: [用例号顺序]}，
    只供 B20 的「顺序为：」窄检查，缺省跳过。
    """
    parsed = tables(text)
    nums = defined(parsed, text, DEC_COLS, "DEC-")

    blocks = pick_all(parsed, DEC_COLS)
    if not blocks:
        rep.err(DECISION_DOC, "没找到表头为「%s」的表" % " | ".join(DEC_COLS))
        return
    # 分成两块之后，一张表里只装一部分号，行数要按所有表合起来数
    rows = 0
    for head, body in blocks:
        extra = [c for c in head if c not in DEC_COLS]
        if extra:
            rep.err(DECISION_DOC, "多出模板没有的栏：%s" % "、".join(extra))
        rows += len(body)
        step_i = head.index("在哪一步")
        source_i = head.index("依据的来源")
        decision_i = head.index("决定")
        for row in body:
            if len(row) < len(DEC_COLS):
                rep.err(DECISION_DOC, "有一行栏数不够：%s" % " | ".join(row))
                continue
            if not all(row[:len(DEC_COLS)]):
                rep.err(DECISION_DOC, "有一行有空栏：%s" % " | ".join(row))
            dec_id = row[0]
            if not dec_id:
                continue
            # B15：依据的来源三值枚举、在哪一步的步数形制；空栏既报既有空栏错，
            # 也按本项判不过枚举/形制。
            step = row[step_i] if step_i < len(row) else ""
            if not _STEP_RE.fullmatch(step):
                rep.err(DECISION_DOC,
                        "%s 的「在哪一步」写的是「%s」——应写成「第 N 步」"
                        "（N 为 0 到 6）" % (dec_id, step))
            source = row[source_i] if source_i < len(row) else ""
            if source not in _DEC_SOURCES:
                rep.err(DECISION_DOC,
                        "%s 的「依据的来源」栏写的是「%s」——只能是 %s"
                        % (dec_id, source, " / ".join(_DEC_SOURCES)))
            # B20：只在「决定」格扫固定句式与「顺序为：」清单
            cell = row[decision_i] if decision_i < len(row) else ""
            if cell:
                _check_decision_ranges(dec_id, cell, rep)
                _check_decision_order(dec_id, cell, proc_order, rep)
    if rows != len(nums):
        rep.err(DECISION_DOC, "表里 %d 行，编号有 %d 个，对不上" % (rows, len(nums)))

    check_decision_blocks(text, rep)


def words_for(name, banned, scheme):
    """这一份要查哪些词。

    具体环境名不查 Decision Basis.md——那一份记的是过程，写了「当时定的是本机
    Windows」是照实记，不是违规；其余几项六份全查；LEAKED 那六个词照旧六份都查。
    """
    out = list(banned)
    out += [w for w in scheme if w not in ENV_WORDS]
    if name != DECISION_DOC:
        out += [w for w in scheme if w in ENV_WORDS]
    return out + LEAKED


def check_words(texts, rep, banned, scheme):
    hits = {}
    for name, text in texts.items():
        for w in words_for(name, banned, scheme):
            if w in text:
                hits.setdefault(name, []).append(w)
    if not hits:
        rep.ok("没有禁用词，也没带技能的节号与出处")
        return
    for name, words in hits.items():
        rep.err(name, "出现不该出现的词：%s" % "、".join(sorted(set(words))))


def check_sections(texts, rep):
    """模板说测试用例规格说明分四块写。多出来的顶层小节只提示不判错——
    多一段算不算「多造」是人的判断，脚本不替人定。
    """
    heads = re.findall(r"^##\s+(.+)$", texts.get(CASE_DOC, ""), re.M)
    known = ("覆盖项", "测试用例", "对应表", COVER_HEAD)
    extra = [h for h in heads if not any(k in h for k in known)]
    if extra:
        rep.warn(CASE_DOC, "有模板四块之外的顶层小节：%s"
                           "（模板说这份分四块写；多出来的算不算多造，自己定）" % "、".join(extra))


def _check_chars(texts: dict[str, str], rep: Report) -> None:
    """B19：非 BMP 字符与 U+FE0F 变体选择符，按 (文件, 行号) 每行报一条。

    报错只列 U+XXXX 码点记号，不回显原字符（原字符本身就是这类字符）。
    """
    for name in DOCS:
        text = texts.get(name)
        if text is None:
            continue
        for lineno, line in enumerate(text.splitlines(), 1):
            marks = []
            for c in line:
                if ord(c) > 0xFFFF or ord(c) == 0xFE0F:
                    mark = "U+%04X" % ord(c)
                    if mark not in marks:
                        marks.append(mark)
            if marks:
                rep.err("%s:%d" % (name, lineno),
                        "文档里有非 BMP 字符或 U+FE0F 变体选择符（码点：%s）"
                        "——请删掉或换成 BMP 内的符号" % "、".join(marks))


def _check_duplicate_defs(texts: dict[str, str], rep: Report) -> None:
    """B6：同一系列同一编号跨标题、加粗、表首格重复定义。

    加粗定义只认独立成行的写法：整行（允许 `-`/`+` 列表前缀）只有一个加粗段，
    段后只能有空白（或加粗内容就是裸编号时带一个冒号），加粗内容以 `PREFIX-数字`
    起头且数字后是结尾或空白（如 `**TM-1 标题**`、`**DATA-1**`）。正文行内加粗、
    表格单元格里的强调、`**DATA-n**：正文` 与 `**DATA-n 的正文**：` 这类正文标签、
    内容含顿号或多个编号的加粗都不算定义容器。
    同一标题块内「一个标题 + 恰好一个同号加粗」算一处正常写法；同块内两个及
    以上加粗、或标题与多个加粗并存算重复。表首格每行是独立容器，不并入标题块。
    """
    doc_order = {name: i for i, name in enumerate(DOCS)}
    for prefix, cols in _DEF_SERIES:
        p = re.escape(prefix)
        events = {}
        for name in DOCS:
            text = texts.get(name)
            if text is None:
                continue
            cur_head = None
            for lineno, line in enumerate(text.splitlines(), 1):
                hm = re.match(r"^#{1,6}\s+(.+)$", line)
                if hm:
                    cur_head = lineno
                    mm = re.search(p + r"(\d+)", hm.group(1))
                    if mm:
                        ev = events.setdefault(int(mm.group(1)),
                                               {"blocks": {}, "tables": []})
                        grp = ev["blocks"].setdefault((name, lineno),
                                                      {"标题": [], "加粗": []})
                        grp["标题"].append(lineno)
                bid = _bold_def_id(line, prefix)
                if bid is not None:
                    ev = events.setdefault(bid, {"blocks": {}, "tables": []})
                    grp = ev["blocks"].setdefault((name, cur_head),
                                                  {"标题": [], "加粗": []})
                    grp["加粗"].append(lineno)
            for num, lineno, _ in _table_entry_rows(text, prefix, cols):
                ev = events.setdefault(num, {"blocks": {}, "tables": []})
                ev["tables"].append((name, lineno))

        for num in sorted(events):
            ev = events[num]
            places = []
            for (name, _head), grp in ev["blocks"].items():
                hs, bs = grp["标题"], grp["加粗"]
                if len(hs) == 1 and len(bs) == 1:
                    places.append((name, hs[0], "标题"))
                else:
                    for lineno in hs:
                        places.append((name, lineno, "标题"))
                    for lineno in bs:
                        places.append((name, lineno, "加粗"))
            for name, lineno in ev["tables"]:
                places.append((name, lineno, "表首格"))
            if len(places) > 1:
                ranked = sorted((doc_order.get(f, len(DOCS)), f, l, kind)
                                for f, l, kind in places)
                locs = "、".join("%s:%d（%s）" % (f, l, kind)
                                for _, f, l, kind in ranked)
                rep.err(ranked[0][1], "编号重复定义：%s%d 出现 %d 处（%s）"
                        % (prefix, num, len(ranked), locs))


def _check_name_unique(texts: dict[str, str], rep: Report) -> None:
    """B7：同一类条目的英文名不许重复；跨类不比较（TCOV 与 TC 可以同名）。

    TM/TP 取各自标题块的英文名字段，TCOV/TC/DATA/ENV 取各自宽表的「英文名」栏。
    """
    for name in DOCS:
        text = texts.get(name)
        if text is None or name == DECISION_DOC:
            continue
        for prefix, cols in _ENTRY_SERIES.get(name, ()):
            category = prefix[:-1]
            seen = {}
            if cols is None:
                for b in doc_blocks(text, prefix):
                    for value in field_values(b["text"], NAME_COL):
                        if value:
                            seen.setdefault(value, []).append("%s%d" % (prefix, b["id"]))
            else:
                for head, body in pick_all(tables(text), cols):
                    if NAME_COL not in head:
                        continue
                    i = head.index(NAME_COL)
                    for row in body:
                        if not row or i >= len(row):
                            continue
                        value = row[i].strip()
                        if value:
                            seen.setdefault(value, []).append(row[0] or "?")
            for value, ids in seen.items():
                if len(ids) > 1:
                    rep.err(name, "英文名「%s」在 %s 里重复：%s"
                            % (value, category, "、".join(ids)))


def prefer_utf8(stream):
    """这一路输出被重定向走时，改成按 UTF-8 吐字节；真控制台不动。

    Windows 中文版上标准流接的是管道时，Python 取的是区域编码 cp936：中文落成 GBK
    字节，而接住它的一方（Claude Code 的任务窗口、编辑器里的输出面板）一律按 UTF-8
    解，屏幕上就是「���」——自检的结论成了乱码，等于没报。真控制台不切：那里的编码
    是 Python 按终端挑好的，换掉反而会花屏。

    流不认得 reconfigure（比如测试里的 StringIO）就放过，不是报错。
    """
    if stream.isatty():
        return
    if (getattr(stream, "encoding", "") or "").lower().replace("-", "") == "utf8":
        return
    reconfigure = getattr(stream, "reconfigure", None)
    if reconfigure is not None:
        reconfigure(encoding="utf-8")


def print_rules():
    """把这份脚本会拒绝什么打出来——判据按它检查时用的同一份来源现取。

    这张清单是给写产出的人看的：想确认「哪些词不许写、认哪些节标题、认哪几栏、哪些
    取值写死了」，跑这一条就行，不必去读这份一千多行的脚本。**同一份来源**是要紧的
    ——两张词表现解析（与检查时调的是同一个函数），标题、栏位与取值直接引下面那些
    常量；表改了或常量改了，这里跟着变，不会打出一份与检查时对不上的说法。

    判断性的东西不在这里打：模型建得对不对、覆盖项取全没有、用例导得够不够，那是给
    人看的，脚本本来就不管。
    """
    banned = banned_words()
    scheme = scheme_words()
    if len(banned) < 5 or len(scheme) < SCHEME_WORDS_MIN:
        print("没能从 SKILL.md 的两张词表解析出禁用词（只拿到 %d 个与 %d 个）。"
              % (len(banned), len(scheme)))
        print("多半是那两张表的写法变了，去 %s 看一眼。" % safe_text(str(SKILL_MD)))
        return 2
    env = [w for w in scheme if w in ENV_WORDS]

    print("check_docs.py 会拒绝什么——下面是它检查时用的同一份来源，不必读它的源码。\n")

    print("【查哪几份】")
    print("  六份通用稿，缺一份报错（缺一份时编号检查与目录名比对跳过，契约检查照做）：")
    for name in DOCS:
        print("    " + name)
    print("  产出目录里还要有 numbering.json（与可选的 numbering.project.json）。\n")

    print("【禁用词】两张表都从 SKILL.md 现解析——改表就是改判据")
    print("  一、「必须照写的几个词」表右列，六份里出现即报错，%d 个：" % len(banned))
    print("     " + safe_text("、".join(banned)))
    print("  二、「六份里不许出现的东西」表左列（具体环境名），除 %s 外查五份，%d 个：%s"
          % (DECISION_DOC, len(scheme), safe_text("、".join(scheme))))
    print("     （那一份记的是过程，照实写环境名不算违规）")
    print("  三、技能点名不许带出产出的，%d 个：%s"
          % (len(LEAKED), safe_text("、".join(LEAKED))))
    print("  四、通用规则（不是机械检查项，靠人看）：六份通用稿不认任何落地方式——")
    print("     不写落地方式的名字、它自己的配置文件名、它给判据留的目录名。\n")

    print("【编号校验与目录名】")
    print("  编号校验（非空、重复、连号、悬空、形制）由编号技能按产出目录的 numbering.json")
    print("  （与可选的 numbering.project.json）做：numbering.py check")
    print("  用例目录名由编号技能按 derive 模板派生：numbering.py names")
    print("  测试规程规格说明「各批落到哪」表的「用例目录名」栏要与它逐项一致\n")

    print("【认哪几栏】定义处 = 编号打头的那一行、加粗的 **唯一标识符**、或章节标题；")
    print("           只在正文里提一句不算定义。下面这些栏是脚本点名要有的")
    print("           （表里还可以有别的栏，比如编号、英文名、前置条件）：")
    for label, cols in [
        ("覆盖项", COV_COLS),
        ("用例", CASE_COLS),
        ("数据项", DATA_COLS),
        ("环境项", ENV_COLS),
        ("决策", DEC_COLS),
        ("模型的「依据 → 模型」表", TRACE_COLS),
        ("覆盖项 ↔ 用例对应表", MAP_COLS),
        ("覆盖率自检", COVER_COLS),
        ("各批落到哪", BATCH_COLS),
    ]:
        print("  %s：%s" % (label, " | ".join(cols)))
    print("  测试模型、测试规程不写成宽表，所以没有固定栏：模型用加粗字段，规程写在两列表里。\n")

    print("【认哪些节标题】块是按标题认的：标题里没有这几个词，那一块就等于没写")
    print("  %s 分四块，顶层小节标题里要含：覆盖项、测试用例、对应表、%s"
          % (CASE_DOC, COVER_HEAD))
    print("    （四块之外的顶层小节只提示、不判错）")
    print("  %s 末尾另起一节：%s——栏：%s" % (PROC_DOC, BATCH_HEAD, " | ".join(BATCH_COLS)))
    print("    这一节里落成评测用例的行（「执行器」栏是 %s）另要一栏：%s"
          % ("、".join(EVAL_EXECUTORS), CASE_DIR_COL))
    print("  %s 分两块：%s | %s" % (DECISION_DOC, USER_HEAD, MODEL_HEAD))
    print("  模型的加粗字段、规程的两列表左栏：唯一标识符、%s、%s\n"
          % (NAME_COL, PROC_ORDER_FIELD))

    print("【写死的取值与形制】")
    print("  「执行器」栏：%s——后面可以带一句括号说明" % " / ".join(EXECUTORS))
    print("  「改动文件」栏：%s" % " / ".join(CHANGES))
    print("  用例表的 %s 三栏逐行都要写：哪一格空着都报错——空着是静默的，读的人当它"
          "「没写」，落成的人当它「随便」" % " / ".join(CASE_COLS))
    print("  对应表的「%s」栏：有两种「没有用例」——判为不可行、已从分母里剔除的写「%s」，"
          "还等着补用例的留空（留空报错，因为它欠着）；既没编号也没写「%s」的报错，"
          "那一格读不出是两种里的哪一种" % (MAP_COLS[2], INFEASIBLE, INFEASIBLE))
    print("  「%s」栏：%s——栏在就逐条查取值；栏整个不在时只提示（更早的版本上没有"
          "这一栏）。「执行器」是「脚本」的规程排的用例一条都不许是「%s」"
          % (LAYER_COL, " / ".join(LAYERS), LAYERS[1]))
    print("  「英文名」栏：%s（小写字母起头，只含小写字母、数字、下划线；不许拿编号起头）"
          "；六类条目都要有这一栏，决策除外" % NAME_RE.pattern)
    print("  「用例目录名」栏：%s" % CASE_DIR_RE.pattern)
    print("  决策依据分两块：「%s」（可以直接改）与「%s」（只增不改）；「依据的来源」栏"
          "填「%s」的那几条归前一块\n" % (USER_HEAD, MODEL_HEAD, USER_SRC))

    print("【第 6 步机械检查新增】硬检查命中即报错；窄检查只在命中固定句式时判，"
          "未命中跳过")
    print("  B5 悬空引用：编号技能按产出目录 numbering.json 的 dangling_documents，"
          "在 %d 份文档全文查 %s 的悬空引用（六份齐全时才跑编号检查）"
          % (len(DOCS), "、".join(p for p, _ in _DEF_SERIES)))
    print("  B6 重复定义：%s 按标题、加粗、表首格三类定义容器逐一查；"
          "加粗只认独立成行、以编号打头的加粗定义（如 **TM-1 标题**、**DATA-1**），"
          "行内加粗、表格里的强调与「**编号**：正文」式正文标签不算；"
          "同一编号出现两处及以上报错（同一标题块内一个标题配一个同号加粗算一处）"
          % "、".join(p for p, _ in _DEF_SERIES))
    print("  B7 英文名：逐块查模型/规程的「%s」字段（认 %s 与 %s 两种写法）；"
          "缺字段、空值、一块写了多个都报错；名字须匹配 %s，不许拿编号起头，"
          "中段或末尾也不许带内置编号；同一类条目里英文名不许重复；"
          "没有标题块时退回全篇英文名数量对账，有标题块但另有加粗定义编号时"
          "逐条按加粗条目查英文名"
          % (NAME_COL, NAME_BOLD.pattern, NAME_ROW.pattern, NAME_RE.pattern))
    print("  B8 漏排与重复排：每条用例必须至少排进一条规程的「%s」栏（按这一栏算，"
          "正文里提到过不算）；同一规程的这一栏里同一用例重复列报错"
          % PROC_ORDER_FIELD)
    print("  B9 位次污染：「%s」栏先剥掉成对的圆括号说明（全角、半角都认），"
          "括号里面的 TC 编号不算位次；与编号技能的 ordered_refs 同一规则"
          % PROC_ORDER_FIELD)
    print("  B10 脚本批的「%s」栏：执行器以「%s」起头的行，这一栏空着不报；"
          "填了就与编号技能派生的名字逐项核对（与评测批同一套比对）"
          % (CASE_DIR_COL, EXECUTORS[0]))
    print("  B11 「%s」表有「执行器」栏时逐行查：「规程」栏恰一条规程、同一 TP 不占多行、"
          "同一 TP 不同时排在脚本批与评测批、「落到哪」栏非空、行与规程块的"
          "「执行器」一致（任一边认不出合法取值就跳过这条）" % BATCH_HEAD)
    print("  B12 覆盖项的「可追溯性」栏非空时必须至少含一个 TM- 编号")
    print("  B13 区间引用：PREFIX-a 至/～/~ PREFIX-b 且跨度不超过 %d 时，中间编号一并"
          "算作已引用（用于 DATA/ENV 孤儿提示）；反向或超长不展开" % COVER_SPAN_MAX)
    print("  B14 逐块字段：模型按 TM 标题块查 %s；"
          "规程按 TP 标题块查 %s；规程每块「执行器」恰一个且以 %s 之一开头，"
          "「改动文件」恰一个且以 %s 之一开头；执行器与用例层次按块配对；"
          "没有标题块时退回全篇粗查字段"
          % ("、".join(_MODEL_FIELDS), "、".join(_PROC_FIELDS),
             " / ".join(EXECUTORS), " / ".join(CHANGES)))
    print("  B15 决策依据：「依据的来源」只能是 %s；「在哪一步」必须匹配 %s"
          % (" / ".join(_DEC_SOURCES), _STEP_RE.pattern))
    print("  B17 窄检查：开头段命中固定句式 %s 时比对两个数字"
          "（a 对用例总数、b 对规程数），不等报错；未命中、拿不到用例总数"
          "或数字相符时跳过" % _PROC_COUNT_SENTENCE.pattern)
    print("  B18 规程子标题：TP 标题之后、下一个同级或更高级标题之前出现更深一级的"
          "子标题报错——按任意标题切块会把「%s」栏截断" % PROC_ORDER_FIELD)
    print("  B19 字符：文档里有码点 > U+FFFF（emoji 等）或 U+FE0F 变体选择符时报错，"
          "只列 U+XXXX 码点记号、不回显原字符")
    print("  B20 窄检查（DEC「决定」格）：命中「TC-a 至 TC-b 共 N 条」等句式时要求 "
          "b-a+1 = N（a≤b 且跨度 ≤ %d 才查）；命中「顺序为：」且同格恰一个 TP、"
          "该 TP 排在规程里时，按各组括号内 TC 列表项展开的序列要与该 TP 的「%s」"
          "栏逐项一致；未命中、拿不到规程顺序或语法不合跳过\n"
          % (COVER_SPAN_MAX, PROC_ORDER_FIELD))

    print("【退出码】0 全过；1 有错；2 用法不对、读不到文件、缺编号配置或找不到编号技能脚本。")
    print("【其余判据】编号怎么编、各栏怎么填：references/文档模板.md")
    print("【这里不管】模型建得对不对、覆盖项取全没有、用例导得够不够——那是人看的。")
    return 0


def main():
    # 在解析参数之前：用法写错、读不到目录时那几句提示也是中文
    prefer_utf8(sys.stdout)
    prefer_utf8(sys.stderr)
    if len(sys.argv) == 2 and sys.argv[1] == "--rules":
        return print_rules()
    if len(sys.argv) != 2:
        print("用法：python check_docs.py <产出目录>")
        print("      python check_docs.py --rules     把判据打出来（不用产出目录）")
        return 2
    root = Path(sys.argv[1])
    if not root.is_dir():
        print("读不到目录：%s" % safe_text(str(root)))
        return 2

    banned = banned_words()
    if len(banned) < 5:
        print("没能从 SKILL.md 的「必须照写的几个词」表解析出禁用词（只拿到 %d 个）。" % len(banned))
        print("多半是那张表的写法变了，去 %s 看一眼。" % safe_text(str(SKILL_MD)))
        return 2

    scheme = scheme_words()
    if len(scheme) < SCHEME_WORDS_MIN:
        print("没能从 SKILL.md 的「六份里不许出现的东西」表解析出禁用词（只拿到 %d 个）。" % len(scheme))
        print("多半是那张表的写法变了，去 %s 看一眼。" % safe_text(str(SKILL_MD)))
        return 2

    numbering_json = root / "numbering.json"
    if not numbering_json.is_file():
        print("读不到编号配置：%s——把本技能目录下的 numbering.json 原样复制进产出目录"
              "（项目另有编号惯例时另放 numbering.project.json）"
              % safe_text(str(numbering_json)))
        return 2
    configs = configs_for(root)
    if not NUMBERING.is_file():
        print("找不到编号技能脚本：%s——同插件的 numbering-manager 没装全，重装后再跑"
              % safe_text(str(NUMBERING)))
        return 2

    rep = Report()
    print("检查目录：%s\n" % safe_text(str(root)))

    texts, missing = {}, []
    for name in DOCS:
        p = root / name
        if not p.is_file():
            missing.append(name)
            continue
        try:
            texts[name] = p.read_text(encoding="utf-8")
        except (UnicodeDecodeError, OSError):
            print("读不了文档（不是 UTF-8 或读不到）：%s" % safe_text(name))
            return 2
    for name in missing:
        rep.err(name, "缺这份文档")
    if not texts:
        print("\n六份文档一份都没读到，先确认目录对不对。")
        return 1

    names_map, names_errors = None, None
    if missing:
        print("  " + SKIP_NOTE)
    else:
        fatal = numbering_check(root, configs, rep)
        if fatal is not None:
            return fatal
        names_map, names_errors, fatal = numbering_names(root, configs)
        if fatal:
            return 2

    # 用例与规程要跨文档查引用，所以定义处先都算出来，再逐份检查
    tcs = defined(tables(texts.get(CASE_DOC, "")), texts.get(CASE_DOC, ""), CASE_COLS, "TC-")
    tc_layers = case_layers(tables(texts.get(CASE_DOC, "")))

    # 全局检查放在逐份检查之前：B19 字符扫描 → B6 重复定义
    _check_chars(texts, rep)
    _check_duplicate_defs(texts, rep)

    tms = None
    if MODEL_DOC in texts:
        print("[%s]" % MODEL_DOC)
        tms = check_model(texts[MODEL_DOC], rep)

    if CASE_DOC in texts:
        print("\n[%s]" % CASE_DOC)
        check_case(texts[CASE_DOC], rep, tms)
        check_coverage(texts[CASE_DOC], rep)
        check_sections(texts, rep)

    if PROC_DOC in texts:
        print("\n[%s]" % PROC_DOC)
        check_proc(texts[PROC_DOC], rep, set(tcs), names_map, tc_layers,
                   case_count=len(tcs) if CASE_DOC in texts else None)
        if names_errors:
            for e in names_errors:
                rep.err(PROC_DOC, e)

    # 数据项与环境项有没有人用——两份引用文档都在才判。
    used_data = used_env = None
    if CASE_DOC in texts and PROC_DOC in texts:
        case_text = texts[CASE_DOC]
        used_data = referenced(case_text, "DATA-") | referenced(texts[PROC_DOC], "DATA-")
        used_env = referenced(case_text, "ENV-") | referenced(texts[PROC_DOC], "ENV-")

    if DATA_DOC in texts:
        print("\n[%s]" % DATA_DOC)
        check_flat(texts[DATA_DOC], rep, DATA_DOC, DATA_COLS, "DATA-", used_data)
    if ENV_DOC in texts:
        print("\n[%s]" % ENV_DOC)
        check_flat(texts[ENV_DOC], rep, ENV_DOC, ENV_COLS, "ENV-", used_env)

    if DECISION_DOC in texts:
        print("\n[%s]" % DECISION_DOC)
        check_decision(texts[DECISION_DOC], rep,
                       proc_order=proc_cases(texts[PROC_DOC])[0]
                       if PROC_DOC in texts else None)

    _check_name_unique(texts, rep)

    print("\n[禁用词与出处]")
    check_words(texts, rep, banned, scheme)

    print("\n共 %d 处错误，%d 处提示。" % (rep.errors, rep.warns))
    if rep.errors == 0:
        print("机械项全过。判断性的东西（模型建得对不对、覆盖项取全没有）还得自己看。")
        return 0
    return 1


if __name__ == "__main__":
    sys.exit(main())
