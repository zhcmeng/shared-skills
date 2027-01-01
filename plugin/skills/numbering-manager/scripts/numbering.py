#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""通用编号管理：按调用方给的 JSON 配置，管文档与成品里的编号。

用法：

    python numbering.py overview <根目录> --config <文件>... [--json]
    python numbering.py issue <根目录> <前缀> [--count N] --config <文件>... [--json]
    python numbering.py names <根目录> [规程号] --config <文件>... [--json]
    python numbering.py check <根目录> --config <文件>... [--json] [--with-locations]
    python numbering.py reconcile <根目录> [成品路径 ...] [--landing-status landed|partial|not-yet] --config <文件>... [--json]

脚本不认识任何具体的编号系列：系列定义、文档集合、检查规则、落成侧规则全在配置里。
配置按 --config 给出的顺序合并：documents 去重并集，series 按前缀判重，landing 只能有一份。

退出码：0 正常；1 校验不通过或对账不一致；2 用法或输入错误；3 尚未落成。
"""

import functools
import json
import re
import string
import sys
from pathlib import Path

SUBCOMMANDS = ("overview", "issue", "names", "check", "reconcile")

TOP_KEYS = {"documents", "series", "landing", "strict_series"}
SERIES_KEYS = {"prefix", "number_format", "define", "checks", "derive", "watermark"}
DEFINE_KEYS = {"headings", "bold", "table_columns", "json"}
DEFINE_JSON_KEYS = {"locations", "scan_strings"}
LOCATION_KEYS = {"document", "array", "field"}
CHECKS_KEYS = {"require_nonempty", "duplicate", "contiguous", "dangling_documents",
               "expand_ranges"}
WATERMARK_KEYS = {"json_refs", "text_documents"}
JSON_REF_KEYS = {"document", "path"}
DERIVE_KEYS = {"template", "procedure_series", "order_field", "case_series",
               "name_field", "case_columns", "json"}
DERIVE_JSON_KEYS = {"procedure_document", "procedure_array", "case_document",
                    "case_array", "skip", "auto_width", "value_field"}
SKIP_KEYS = {"field", "values"}
LANDING_KEYS = {"forward_series", "backward_series", "infeasible", "anchors", "partial_marker"}
INFEASIBLE_KEYS = {"document", "id_column", "case_column", "series", "case_series", "marker"}
ANCHORS_KEYS = {"document"}

RANGE_SPAN_MAX = 10000

USAGE = """用法：
    python numbering.py overview <根目录> --config <文件>... [--json]
    python numbering.py issue <根目录> <前缀> [--count N] --config <文件>... [--json]
    python numbering.py names <根目录> [规程号] --config <文件>... [--json]
    python numbering.py check <根目录> --config <文件>... [--json] [--with-locations]
    python numbering.py reconcile <根目录> [成品路径 ...] [--landing-status landed|partial|not-yet] --config <文件>... [--json]

--config 必给、可重复；配置由业务方给出，脚本不内置任何编号系列。"""


class InputError(Exception):
    """输入或配置错误：消息列出来，退出码 2。"""


_UNSAFE_RE = re.compile(r"[\U00010000-\U0010FFFF\uFE0F]")


def safe_text(text):
    """把码点大于 U+FFFF 或等于 U+FE0F 的字符换成 <U+XXXX> 记号，防 UTF-16 劈开。"""
    return _UNSAFE_RE.sub(lambda m: "<U+%04X>" % ord(m.group(0)), text)


def out(text=""):
    """统一标准输出出口：先经 safe_text 再打印一行。"""
    print(safe_text(str(text)))


def prefer_utf8(stream):
    """这一路输出被重定向走时，改成按 UTF-8 吐字节；真控制台不动。"""
    if stream.isatty():
        return
    if (getattr(stream, "encoding", "") or "").lower().replace("-", "") == "utf8":
        return
    reconfigure = getattr(stream, "reconfigure", None)
    if reconfigure is not None:
        reconfigure(encoding="utf-8")


def emit_errors(messages, as_json):
    if as_json:
        out(json.dumps({"ok": False, "errors": list(messages)}, ensure_ascii=False))
    else:
        for m in messages:
            out(m)


def emit_not_landed(messages, as_json):
    if as_json:
        out(json.dumps({"ok": False, "not_landed": True, "errors": list(messages)},
                         ensure_ascii=False))
    else:
        for m in messages:
            out(m)


def _check_keys(obj, allowed, where, errors):
    if not isinstance(obj, dict):
        errors.append("%s 应该是对象" % where)
        return False
    for k in obj:
        if k not in allowed:
            errors.append("不认识的配置字段：%s（在 %s）" % (k, where))
    return True


def _list_of_str(value, where, errors):
    if not isinstance(value, list) or not all(isinstance(v, str) for v in value):
        errors.append("%s 应该是字符串数组" % where)
        return []
    return list(value)


def _bool_of(obj, key, default, path, prefix, errors):
    if key not in obj:
        return default
    val = obj[key]
    if not isinstance(val, bool):
        errors.append("%s.%s 应该是布尔（系列 %s）" % (path, key, prefix))
        return default
    return val


TEMPLATE_FIELDS = ("procedure", "position", "case", "name")
NUMERIC_FIELDS = ("procedure", "position", "case")


def validate_template(template, prefix, errors):
    """加载时检查 derive.template：占位符只许四个，格式说明要能套。

    未知占位符、非法的格式说明与转换说明都在这里报成配置错误，不等到输出时才炸。
    """
    if not isinstance(template, str) or not template:
        errors.append("derive.template 应该是非空字符串（系列 %s）" % prefix)
        return
    formatter = string.Formatter()
    try:
        parsed = list(formatter.parse(template))
    except ValueError as exc:
        errors.append("derive.template 格式非法：%s（系列 %s）" % (exc, prefix))
        return
    bad = False
    for _, field_name, spec, conversion in parsed:
        if field_name is None:
            continue
        if field_name not in TEMPLATE_FIELDS:
            errors.append("derive.template 里有不认识的占位符：{%s}（系列 %s）"
                          % (field_name, prefix))
            bad = True
            continue
        if conversion is not None and conversion not in ("s", "r", "a"):
            errors.append("derive.template 的转换说明不认识：!%s（系列 %s）"
                          % (conversion, prefix))
            bad = True
        if spec:
            sample = "x" if field_name == "name" else 1
            try:
                format(sample, spec)
            except (ValueError, TypeError) as exc:
                errors.append("derive.template 的格式说明非法：{%s:%s}（系列 %s）：%s"
                              % (field_name, spec, prefix, exc))
                bad = True
    if bad:
        return
    try:
        formatter.format(template, procedure=1, position=1, case=1, name="x")
    except (ValueError, KeyError, IndexError, TypeError) as exc:
        errors.append("derive.template 格式非法：%s（系列 %s）" % (exc, prefix))


def _normalize_series(raw, errors):
    if not isinstance(raw, dict):
        errors.append("series 里每一项应该是对象")
        return None
    _check_keys(raw, SERIES_KEYS, "系列", errors)
    prefix = raw.get("prefix")
    if not isinstance(prefix, str) or not prefix:
        errors.append("系列缺少 prefix")
        return None
    number_format = raw.get("number_format", "plain")
    if number_format != "plain":
        errors.append("不认识的 number_format：%s（系列 %s）" % (number_format, prefix))

    define_raw = raw.get("define", {})
    if isinstance(define_raw, dict):
        _check_keys(define_raw, DEFINE_KEYS, "define（系列 %s）" % prefix, errors)
    else:
        errors.append("define 应该是对象（系列 %s）" % prefix)
        define_raw = {}
    define = {
        "headings": _bool_of(define_raw, "headings", True, "define", prefix, errors),
        "bold": _bool_of(define_raw, "bold", True, "define", prefix, errors),
        "table_columns": _list_of_str(define_raw.get("table_columns", []),
                                      "define.table_columns（系列 %s）" % prefix, errors),
    }
    define["json"] = _normalize_define_json(define_raw.get("json"), prefix, errors)

    checks_raw = raw.get("checks", {})
    if isinstance(checks_raw, dict):
        _check_keys(checks_raw, CHECKS_KEYS, "checks（系列 %s）" % prefix, errors)
    else:
        errors.append("checks 应该是对象（系列 %s）" % prefix)
        checks_raw = {}
    checks = {
        "require_nonempty": _bool_of(checks_raw, "require_nonempty", True,
                                     "checks", prefix, errors),
        "duplicate": _bool_of(checks_raw, "duplicate", True,
                              "checks", prefix, errors),
        "contiguous": _bool_of(checks_raw, "contiguous", False,
                               "checks", prefix, errors),
        "dangling_documents": _list_of_str(
            checks_raw.get("dangling_documents", []),
            "checks.dangling_documents（系列 %s）" % prefix, errors),
        "expand_ranges": _bool_of(checks_raw, "expand_ranges", False,
                                  "checks", prefix, errors),
    }

    watermark = _normalize_watermark(raw.get("watermark"), prefix, errors)

    derive = None
    if "derive" in raw:
        if not isinstance(raw["derive"], dict):
            errors.append("derive 应该是对象（系列 %s）" % prefix)
        else:
            derive = raw["derive"]
            _check_keys(derive, DERIVE_KEYS, "derive（系列 %s）" % prefix, errors)
            required = set(DERIVE_KEYS) - {"json"}
            missing = sorted(required - set(derive))
            if missing:
                errors.append("derive 缺少字段：%s（系列 %s）"
                              % ("、".join(missing), prefix))
                derive = None
            else:
                derive = {
                    "template": derive["template"],
                    "procedure_series": derive["procedure_series"],
                    "order_field": derive["order_field"],
                    "case_series": derive["case_series"],
                    "name_field": derive["name_field"],
                    "case_columns": _list_of_str(
                        derive["case_columns"],
                        "derive.case_columns（系列 %s）" % prefix, errors),
                    "json": _normalize_derive_json(
                        derive.get("json"), prefix, errors),
                }
                for key in ("procedure_series", "order_field",
                            "case_series", "name_field"):
                    if not isinstance(derive[key], str) or not derive[key]:
                        errors.append("derive.%s 应该是非空字符串（系列 %s）"
                                      % (key, prefix))
                validate_template(derive["template"], prefix, errors)

    return {"prefix": prefix, "number_format": "plain",
            "define": define, "checks": checks, "derive": derive,
            "watermark": watermark}


def _nonempty_str(value, label, errors):
    if not isinstance(value, str) or not value:
        errors.append("%s 应该是非空字符串" % label)
        return False
    return True


def _normalize_define_json(raw, prefix, errors):
    out = {"locations": [], "scan_strings": False}
    if raw is None:
        return out
    label = "define.json（系列 %s）" % prefix
    if not _check_keys(raw, DEFINE_JSON_KEYS, label, errors):
        return out
    out["scan_strings"] = _bool_of(raw, "scan_strings", False,
                                   label, prefix, errors)
    locs = raw.get("locations", [])
    if not isinstance(locs, list):
        errors.append("%s.locations 应该是数组" % label)
        return out
    for i, loc in enumerate(locs):
        wlabel = "%s.locations[%d]" % (label, i)
        if not _check_keys(loc, LOCATION_KEYS, wlabel, errors):
            continue
        if not all(_nonempty_str(loc.get(k), "%s.%s" % (wlabel, k), errors)
                   for k in ("document", "array")):
            continue
        field = loc.get("field", "id")
        if not _nonempty_str(field, "%s.field" % wlabel, errors):
            continue
        out["locations"].append({
            "document": loc["document"], "array": loc["array"], "field": field,
        })
    return out


def _normalize_watermark(raw, prefix, errors):
    out = {"json_refs": [], "text_documents": []}
    if raw is None:
        return out
    label = "watermark（系列 %s）" % prefix
    if not _check_keys(raw, WATERMARK_KEYS, label, errors):
        return out
    out["text_documents"] = _list_of_str(
        raw.get("text_documents", []), "%s.text_documents" % label, errors)
    refs = raw.get("json_refs", [])
    if not isinstance(refs, list):
        errors.append("%s.json_refs 应该是数组" % label)
        return out
    for i, ref in enumerate(refs):
        rlabel = "%s.json_refs[%d]" % (label, i)
        if not _check_keys(ref, JSON_REF_KEYS, rlabel, errors):
            continue
        if not _nonempty_str(ref.get("document"), "%s.document" % rlabel, errors):
            continue
        path = ref.get("path")
        if not isinstance(path, list) or not path or not all(
                isinstance(p, str) and p for p in path):
            errors.append("%s.path 应该是非空字符串数组" % rlabel)
            continue
        out["json_refs"].append({"document": ref["document"], "path": list(path)})
    return out


def _normalize_derive_json(raw, prefix, errors):
    if raw is None:
        return None
    label = "derive.json（系列 %s）" % prefix
    if not _check_keys(raw, DERIVE_JSON_KEYS, label, errors):
        return None
    ok = True
    for key in ("procedure_document", "procedure_array",
                "case_document", "case_array"):
        if not _nonempty_str(raw.get(key), "%s.%s" % (label, key), errors):
            ok = False
    auto_width = _bool_of(raw, "auto_width", False, label, prefix, errors)
    value_field = raw.get("value_field")
    if value_field is not None and not _nonempty_str(
            value_field, "%s.value_field" % label, errors):
        ok = False
    skip = None
    if "skip" in raw:
        sraw = raw["skip"]
        if _check_keys(sraw, SKIP_KEYS, "%s.skip" % label, errors):
            sok = _nonempty_str(sraw.get("field"), "%s.skip.field" % label, errors)
            svals = sraw.get("values")
            if not isinstance(svals, list) or not all(
                    isinstance(v, str) for v in svals):
                errors.append("%s.skip.values 应该是字符串数组" % label)
                sok = False
            if sok:
                skip = {"field": sraw["field"], "values": list(svals)}
            else:
                ok = False
        else:
            ok = False
    if not ok:
        return None
    return {
        "procedure_document": raw["procedure_document"],
        "procedure_array": raw["procedure_array"],
        "case_document": raw["case_document"],
        "case_array": raw["case_array"],
        "auto_width": auto_width,
        "skip": skip,
        "value_field": value_field,
    }


def _default_landing():
    return {
        "forward_series": [],
        "backward_series": [],
        "infeasible": None,
        "anchors": None,
        "partial_marker": "还没落成",
    }


def _normalize_landing(raw, errors):
    _check_keys(raw, LANDING_KEYS, "landing", errors)
    landing = _default_landing()
    landing["forward_series"] = _list_of_str(raw.get("forward_series", []),
                                             "landing.forward_series", errors)
    landing["backward_series"] = _list_of_str(raw.get("backward_series", []),
                                              "landing.backward_series", errors)
    if "partial_marker" in raw:
        if isinstance(raw["partial_marker"], str) and raw["partial_marker"]:
            landing["partial_marker"] = raw["partial_marker"]
        else:
            errors.append("landing.partial_marker 应该是非空字符串")

    if "infeasible" in raw:
        inf = raw["infeasible"]
        if not isinstance(inf, dict):
            errors.append("landing.infeasible 应该是对象")
        else:
            _check_keys(inf, INFEASIBLE_KEYS, "landing.infeasible", errors)
            missing = sorted(INFEASIBLE_KEYS - set(inf))
            if missing:
                errors.append("landing.infeasible 缺少字段：%s" % "、".join(missing))
            else:
                bad = False
                for key in ("document", "id_column", "case_column",
                            "series", "case_series", "marker"):
                    if not isinstance(inf[key], str) or not inf[key]:
                        errors.append("landing.infeasible.%s 应该是非空字符串" % key)
                        bad = True
                if not bad:
                    landing["infeasible"] = {k: inf[k] for k in INFEASIBLE_KEYS}

    if "anchors" in raw:
        anc = raw["anchors"]
        if not isinstance(anc, dict):
            errors.append("landing.anchors 应该是对象")
        else:
            _check_keys(anc, ANCHORS_KEYS, "landing.anchors", errors)
            if "document" not in anc:
                errors.append("landing.anchors 缺少字段：document")
            elif not isinstance(anc["document"], str) or not anc["document"]:
                errors.append("landing.anchors.document 应该是非空字符串")
            else:
                landing["anchors"] = {"document": anc["document"]}
    return landing


def load_config(paths):
    """读并合并全部 --config 文件。出错抛 InputError（消息一行一条）。"""
    if not paths:
        raise InputError("要给 --config <文件>，至少一份")
    docs, series_by_prefix, series_order = [], {}, []
    landing = None
    errors = []
    strict_series = False
    for p in paths:
        path = Path(p)
        try:
            text = path.read_text(encoding="utf-8")
        except UnicodeDecodeError:
            errors.append("配置文件不是 UTF-8：%s" % p)
            continue
        except OSError as exc:
            errors.append("读不到配置文件：%s（%s）" % (p, exc))
            continue
        try:
            raw = json.loads(text)
        except json.JSONDecodeError as exc:
            errors.append("配置不是合法 JSON：%s（%s）" % (p, exc))
            continue
        if not isinstance(raw, dict):
            errors.append("配置顶层应该是对象：%s" % p)
            continue
        _check_keys(raw, TOP_KEYS, "顶层（%s）" % p, errors)
        if "strict_series" in raw:
            if not isinstance(raw["strict_series"], bool):
                errors.append("strict_series 应该是布尔：%s" % p)
            else:
                strict_series = strict_series or raw["strict_series"]
        for name in _list_of_str(raw.get("documents", []), "documents（%s）" % p, errors):
            if name not in docs:
                docs.append(name)
        raw_series = raw.get("series", [])
        if not isinstance(raw_series, list):
            errors.append("series 应该是数组（%s）" % p)
            raw_series = []
        for item in raw_series:
            s = _normalize_series(item, errors)
            if s is None:
                continue
            if s["prefix"] in series_by_prefix:
                errors.append("系列重复定义：%s" % s["prefix"])
                continue
            series_by_prefix[s["prefix"]] = s
            series_order.append(s["prefix"])
        if "landing" in raw:
            if landing is not None:
                errors.append("landing 规则只能在所有配置里出现一次")
            elif isinstance(raw["landing"], dict):
                landing = _normalize_landing(raw["landing"], errors)
            else:
                errors.append("landing 应该是对象")

    if errors:
        raise InputError("\n".join(errors))

    series = [series_by_prefix[p] for p in series_order]
    if not series:
        raise InputError("配置里没有任何系列定义")

    if landing is None:
        landing = _default_landing()

    derive_series = [s for s in series if s["derive"] is not None]
    if len(derive_series) > 1:
        errors.append("derive 只能配在一个系列上")
    for s in series:
        dj = s["define"].get("json", {})
        if s["checks"]["duplicate"] and not s["define"]["headings"] \
                and not s["define"]["table_columns"] and not dj.get("locations"):
            errors.append("系列 %s 打开了 duplicate，但 define 没有可数的来源"
                          "（headings 为真、table_columns 非空或 json.locations 非空）" % s["prefix"])
    prefixes = set(series_by_prefix)
    refs = []
    for s in derive_series:
        refs.append(s["derive"]["procedure_series"])
        refs.append(s["derive"]["case_series"])
    refs += landing["forward_series"] + landing["backward_series"]
    if landing["infeasible"]:
        refs.append(landing["infeasible"]["series"])
        refs.append(landing["infeasible"]["case_series"])
    for ref in refs:
        if ref not in prefixes:
            errors.append("引用了没有定义的系列前缀：%s" % ref)
    if errors:
        raise InputError("\n".join(errors))

    return {"documents": docs, "series": series, "landing": landing,
            "strict_series": strict_series}


def read_documents(root, names):
    """读 <root>/<名字>；缺的文件跳过。不是 UTF-8 或读不了抛 InputError。"""
    out = {}
    for name in names:
        path = root / name
        if path.is_file():
            try:
                out[name] = path.read_text(encoding="utf-8")
            except UnicodeDecodeError:
                raise InputError("文档不是 UTF-8：%s" % name)
            except OSError as exc:
                raise InputError("读不到文档：%s（%s）" % (name, exc))
    return out


def split_row(line):
    s = line.strip()
    if s.startswith("|"):
        s = s[1:]
    if s.endswith("|") and not s.endswith("\\|"):
        s = s[:-1]
    return [c.strip().replace("\\|", "|") for c in re.split(r"(?<!\\)\|", s)]


def tables(text):
    """切出 Markdown 表格，返回 [(表头, [数据行, ...]), ...]。"""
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


def _where(name, lineno):
    return "%s:%d" % (name, lineno)


def _is_json_doc(name):
    return name.lower().endswith(".json")


def _json_load(name, text):
    try:
        return json.loads(text)
    except ValueError as exc:
        raise InputError("JSON 文档不是合法 JSON：%s（%s）" % (name, exc))


@functools.lru_cache(maxsize=None)
def _num_patterns(prefix):
    """前缀前不紧邻 ASCII 字母数字下划线，防止 XREQ-50 误中 REQ-50。"""
    boundary = r"(?<![A-Za-z0-9_])"
    spelled = boundary + re.escape(prefix)
    single = re.compile(spelled + r"(\d+)")
    span = re.compile(
        spelled + r"(\d+)\s*(?:至|[～~])\s*" + spelled + r"(\d+)"
    )
    return single, span


def _to_int(s):
    try:
        return int(s)
    except (ValueError, TypeError):
        return None


def _extract_numbers(text, prefix, expand_ranges=False):
    single, span = _num_patterns(prefix)
    out = set()
    for m in single.finditer(text):
        n = _to_int(m.group(1))
        if n is not None:
            out.add(n)
    if expand_ranges:
        for m in span.finditer(text):
            a, b = _to_int(m.group(1)), _to_int(m.group(2))
            if a is None or b is None:
                continue
            if 0 <= b - a <= RANGE_SPAN_MAX:
                out.update(range(a, b + 1))
    return out


def _array_items(doc_obj, array_label):
    """沿点分键名取数组（仅字典键下钻），取不到或末端不是数组返回 None。"""
    cur = doc_obj
    for key in array_label.split("."):
        if not isinstance(cur, dict) or key not in cur:
            return None
        cur = cur[key]
    return cur if isinstance(cur, list) else None


def _walk_path(obj, keys):
    """沿 keys 逐段取 dict 键并展开一层 list，产出末端项。"""
    if not keys or not isinstance(obj, dict):
        return
    head, rest = keys[0], keys[1:]
    if head not in obj:
        return
    child = obj[head]
    if not isinstance(child, list):
        return
    for item in child:
        if not rest:
            yield item
        else:
            yield from _walk_path(item, rest)


def _iter_field_values(doc_obj, path):
    """按路径取引用字段的值：路径末段为字段名，前面各段逐层展开 list。"""
    if not path:
        return
    for item in _walk_path(doc_obj, path[:-1]):
        if isinstance(item, dict):
            yield item.get(path[-1])


def _iter_strings(value):
    if isinstance(value, str):
        yield value
    elif isinstance(value, list):
        for item in value:
            yield from _iter_strings(item)
    elif isinstance(value, dict):
        for item in value.values():
            yield from _iter_strings(item)


def _iter_doc_strings(doc_obj, entry_arrays):
    """产出 (字段路径, 字符串值, 条目 id)：键名不计，条目数组内继承其 id。"""
    def walk(value, path, cur_entry, is_top):
        if isinstance(value, str):
            yield path, value, cur_entry
        elif isinstance(value, list):
            for i, item in enumerate(value):
                yield from walk(item, "%s[%d]" % (path, i), cur_entry, False)
        elif isinstance(value, dict):
            for k, child in value.items():
                kpath = "%s.%s" % (path, k) if path else k
                if is_top and k in entry_arrays and isinstance(child, list):
                    for i, item in enumerate(child):
                        sub_id = (item.get("id")
                                  if isinstance(item, dict)
                                  and isinstance(item.get("id"), str) else "")
                        yield from walk(item, "%s[%d]" % (kpath, i), sub_id, False)
                else:
                    yield from walk(child, kpath, cur_entry, False)
    yield from walk(doc_obj, "", "", True)


def _id_entries(texts, series):
    """按 define.json.locations 取 JSON 条目 id 记录（仅字符串 id）。"""
    dj = series["define"].get("json", {})
    out = []
    for loc in dj.get("locations", []):
        doc, arr_label, field = loc["document"], loc["array"], loc["field"]
        if doc not in texts or not _is_json_doc(doc):
            continue
        doc_obj = _json_load(doc, texts[doc])
        arr = _array_items(doc_obj, arr_label)
        if arr is None:
            continue
        for i, item in enumerate(arr):
            if not isinstance(item, dict):
                continue
            raw = item.get(field)
            if not isinstance(raw, str):
                continue
            m = re.fullmatch(re.escape(series["prefix"]) + r"(\d+)", raw)
            digits = m.group(1) if m else None
            num = _to_int(digits) if digits is not None else None
            if num is None:
                digits = None
            entry_field = "%s[%d]" % (arr_label, i)
            field_path = "%s.%s" % (entry_field, field)
            out.append({
                "digits": digits, "num": num, "raw": raw,
                "file": doc, "entry_id": raw, "field": field_path,
                "entry_field": entry_field,
                "where": "%s %s" % (doc, field_path),
            })
    return out


def _entry_arrays_for(series):
    dj = series["define"].get("json", {})
    return {loc["array"] for loc in dj.get("locations", [])
            if "." not in loc["array"]}


def _watermark_top(doc_texts, all_texts, series):
    """发号/总览水位：定义处、配置 json_refs 与 text_documents 三处最大号。"""
    prefix = series["prefix"]
    top = max(defined(doc_texts, series), default=0)
    wm = series.get("watermark") or {}
    for ref in wm.get("json_refs", []):
        doc = ref["document"]
        if doc not in all_texts or not _is_json_doc(doc):
            continue
        obj = _json_load(doc, all_texts[doc])
        pat = re.compile(r"^" + re.escape(prefix) + r"(\d+)$")
        for val in _iter_field_values(obj, ref["path"]):
            vals = val if isinstance(val, list) else [val]
            for v in vals:
                if isinstance(v, str):
                    m = pat.fullmatch(v)
                    if m:
                        try:
                            top = max(top, int(m.group(1)))
                        except ValueError:
                            pass
    for doc in wm.get("text_documents", []):
        if doc not in all_texts:
            continue
        raw_text = all_texts[doc]
        if _is_json_doc(doc):
            obj = _json_load(doc, raw_text)
            chunks = _iter_strings(obj)
        else:
            chunks = [raw_text]
        for s in chunks:
            for n in _extract_numbers(s, prefix, expand_ranges=True):
                top = max(top, n)
    return top


def define_places(texts, series):
    """按系列的 define 找定义处，产出 (数字串, 位置, 来源)。

    Markdown 来源（headings/bold/table）只扫非 .json 文件；json 来源认 JSON 条目 id。
    """
    prefix = series["prefix"]
    p = re.escape(prefix)
    define = series["define"]
    if define["headings"]:
        for name, text in texts.items():
            if _is_json_doc(name):
                continue
            for lineno, line in enumerate(text.splitlines(), 1):
                m = re.match(r"^#{1,6}\s+(.+)$", line)
                if not m:
                    continue
                mm = re.search(p + r"(\d+)", m.group(1))
                if mm:
                    yield mm.group(1), _where(name, lineno), "heading"
    if define["bold"]:
        bold_re = re.compile(r"\*\*([^*\n]*?" + p + r"(\d+)[^*\n]*?)\*\*")
        for name, text in texts.items():
            if _is_json_doc(name):
                continue
            for lineno, line in enumerate(text.splitlines(), 1):
                for m in bold_re.finditer(line):
                    yield m.group(2), _where(name, lineno), "bold"
    cols = define["table_columns"]
    for name, text in texts.items():
        if _is_json_doc(name):
            continue
        for head, body in tables(text):
            if cols and not all(c in head for c in cols):
                continue
            for row in body:
                if not row:
                    continue
                m = re.fullmatch(p + r"(\d+)", row[0])
                if m:
                    yield m.group(1), "%s 表首格" % name, "table"
    dj = define.get("json", {})
    if dj.get("locations"):
        for entry in _id_entries(texts, series):
            if entry["digits"] is not None:
                yield entry["digits"], entry["where"], "json"
    if dj.get("scan_strings"):
        for name, text in texts.items():
            if not _is_json_doc(name):
                continue
            obj = _json_load(name, text)
            for s in _iter_strings(obj):
                for n in sorted(_extract_numbers(s, prefix, expand_ranges=True)):
                    yield str(n), name, "json_str"


def defined(texts, series):
    """按系列的 define 认定义处。texts: {文件名: 正文}。返回 {编号: [位置, ...]}。"""
    out = {}
    for digits, where, _ in define_places(texts, series):
        try:
            n = int(digits)
        except ValueError:
            continue
        out.setdefault(n, []).append(where)
    return out


def referenced(texts, prefix):
    """在给定的文档里出现的该前缀的编号集合。"""
    out = set()
    for text in texts.values():
        out |= _extract_numbers(text, prefix, expand_ranges=False)
    return out


def stray_hint(series, doc_texts, all_texts):
    top = _watermark_top(doc_texts, all_texts, series)
    missing = sorted(referenced(doc_texts, series["prefix"])
                     - set(defined(doc_texts, series)))
    if not missing:
        return None
    names = "、".join("%s%d" % (series["prefix"], n) for n in missing)
    wm = series.get("watermark") or {}
    if wm.get("json_refs") or wm.get("text_documents"):
        return ("提示：文档里出现过 %s，但只有引用、没有定义处——多半是引用还没配上条目，"
                "或者编号写错了。发号按配置的水位来源一起算，下一个可用是 %s%d。"
                % (names, series["prefix"], top + 1))
    return ("提示：文档里出现过 %s，但只有引用、没有定义处——多半是引用还没配上条目，"
            "或者编号写错了。发号只按定义处算，下一个可用是 %s%d。"
            % (names, series["prefix"], top + 1))


def _define_doc_names(config):
    out = []
    for s in config["series"]:
        for loc in s["define"].get("json", {}).get("locations", []):
            if loc["document"] not in out:
                out.append(loc["document"])
    return out


def _read_texts_for_series_docs(root, config):
    """读 documents、define.json.locations 文档与 watermark 涉及文档。

    doc_texts 含 documents 与 define.json.locations 文档；all_texts 另含 watermark 文档。
    """
    doc_names = list(config["documents"])
    for n in _define_doc_names(config):
        if n not in doc_names:
            doc_names.append(n)
    names = list(doc_names)
    for s in config["series"]:
        wm = s.get("watermark") or {}
        extra = (list(wm.get("text_documents", []))
                 + [r["document"] for r in wm.get("json_refs", [])])
        for n in extra:
            if n not in names:
                names.append(n)
    all_texts = read_documents(root, names)
    doc_texts = {n: all_texts[n] for n in doc_names if n in all_texts}
    return doc_texts, all_texts


def cmd_overview(args, config):
    root = args["root"]
    doc_texts, all_texts = _read_texts_for_series_docs(root, config)
    rows = []
    for s in config["series"]:
        top = max(defined(doc_texts, s), default=0)
        next_num = _watermark_top(doc_texts, all_texts, s) + 1
        rows.append({"prefix": s["prefix"], "max_defined": top, "next": next_num,
                     "hint": stray_hint(s, doc_texts, all_texts)})
    if args["json"]:
        out(json.dumps({"root": str(root), "series": rows}, ensure_ascii=False, indent=2))
        return 0
    out("根目录：%s\n" % root)
    if not doc_texts:
        out("目录里还没有配置列出的文档，各系列都从 1 起。\n")
    out("| 前缀 | 已用到 | 下一个可用 |")
    out("|:---|:---|:---|")
    for row in rows:
        used = "%s%d" % (row["prefix"], row["max_defined"]) if row["max_defined"] else "无"
        out("| %s | %s | %s%d |" % (row["prefix"], used, row["prefix"], row["next"]))
    for row in rows:
        if row["hint"]:
            out("\n" + row["hint"])
    return 0


def find_series(config, prefix):
    for s in config["series"]:
        if s["prefix"] == prefix:
            return s
    return None


def default_define_series(prefix):
    """配置里没有这个前缀时，按标题、加粗标签、任何表首格认定义处。"""
    return {"prefix": prefix, "number_format": "plain",
            "define": {"headings": True, "bold": True, "table_columns": [],
                       "json": {"locations": [], "scan_strings": False}},
            "checks": {"require_nonempty": False, "duplicate": False,
                       "contiguous": False, "dangling_documents": [],
                       "expand_ranges": False},
            "derive": None,
            "watermark": {"json_refs": [], "text_documents": []}}


def cmd_issue(args, config):
    root = args["root"]
    prefix = args["prefix"]
    doc_texts, all_texts = _read_texts_for_series_docs(root, config)
    series = find_series(config, prefix)
    if series is None:
        if config.get("strict_series"):
            avail = [s["prefix"] for s in config["series"]]
            msg = "不认识的编号前缀：%s（可用：%s）" % (prefix, "、".join(avail))
            if prefix + "-" in avail:
                msg += " 是不是漏了结尾的 `-`？"
            emit_errors([msg], args["json"])
            return 2
        if not prefix.endswith("-") and referenced(all_texts, prefix + "-"):
            msg = ("提示：盘上用的是「%s-」这个前缀（%s-1 这样的写法）。你给的前缀是「%s」，"
                   "是不是漏了结尾的 `-`？这次不发号。" % (prefix, prefix, prefix))
            emit_errors([msg], args["json"])
            return 2
        series = default_define_series(prefix)
    top = _watermark_top(doc_texts, all_texts, series)
    numbers = ["%s%d" % (prefix, n) for n in range(top + 1, top + 1 + args["count"])]
    hint = stray_hint(series, doc_texts, all_texts)
    if args["json"]:
        out(json.dumps({"prefix": prefix, "numbers": numbers, "hint": hint},
                         ensure_ascii=False, indent=2))
        return 0
    for n in numbers:
        out(n)
    if hint:
        out("\n" + hint)
    return 0


def is_zero_padded(digits):
    return len(digits) > 1 and digits.startswith("0")


def countable_places(texts, series):
    """duplicate 数的定义处来源：json.locations 非空数 json，否则 table 或 heading。"""
    define = series["define"]
    if define.get("json", {}).get("locations"):
        want = "json"
    else:
        want = "table" if define["table_columns"] else "heading"
    out = {}
    for digits, where, kind in define_places(texts, series):
        if kind == want:
            try:
                n = int(digits)
            except ValueError:
                continue
            out.setdefault(n, []).append(where)
    return out


def scan_references(texts, prefix, expand_ranges=False):
    """在给定文档里找引用，返回 {编号: [位置, ...]}（按出现顺序）。"""
    out = {}
    for name, text in texts.items():
        if _is_json_doc(name):
            obj = _json_load(name, text)
            for s in _iter_strings(obj):
                for n in sorted(_extract_numbers(s, prefix, expand_ranges)):
                    out.setdefault(n, []).append(name)
        else:
            for lineno, line in enumerate(text.splitlines(), 1):
                for n in sorted(_extract_numbers(line, prefix, expand_ranges)):
                    out.setdefault(n, []).append(_where(name, lineno))
    return out


def _scan_ref_occurrences(texts, prefix, expand_ranges, entry_arrays):
    """JSON 引用位置明细：{编号: [(file, entry_id, field_path), ...]}，按字段去重。"""
    out = {}
    for name, text in texts.items():
        if _is_json_doc(name):
            obj = _json_load(name, text)
            for fpath, s, entry_id in _iter_doc_strings(obj, entry_arrays):
                for n in _extract_numbers(s, prefix, expand_ranges):
                    loc = (name, entry_id, fpath)
                    bucket = out.setdefault(n, [])
                    if loc not in bucket:
                        bucket.append(loc)
        else:
            for lineno, line in enumerate(text.splitlines(), 1):
                for n in _extract_numbers(line, prefix, expand_ranges):
                    out.setdefault(n, []).append(
                        (name, "", _where(name, lineno)))
    return out


def zero_pad_places(texts, ref_texts, series):
    """定义处与 dangling_documents 引用里补了零的编号，返回 [(原文, 位置)]。"""
    prefix = series["prefix"]
    p = re.escape(prefix)
    seen, out = set(), []
    has_json_id = bool(series["define"].get("json", {}).get("locations"))

    def add(digits, where):
        if not is_zero_padded(digits):
            return
        key = (prefix + digits, where)
        if key not in seen:
            seen.add(key)
            out.append(key)

    for digits, where, kind in define_places(texts, series):
        if kind != "json":
            add(digits, where)
    if not has_json_id:
        for name, text in ref_texts.items():
            for lineno, line in enumerate(text.splitlines(), 1):
                for mm in re.finditer(p + r"(\d+)", line):
                    add(mm.group(1), _where(name, lineno))
    return out


def make_issue(series, rule, message, where, loc=None):
    issue = {"series": series["prefix"] if series else None,
             "rule": rule, "message": message, "where": where}
    if loc is not None:
        issue["_loc"] = loc
    return issue


def _export_issue(item, with_locations):
    out = {k: item[k] for k in ("series", "rule", "message", "where")}
    if with_locations:
        loc = item.get("_loc") or ("", "", "")
        out["file"], out["entry_id"], out["field"] = loc
    return out


def format_issue(issue):
    head = "[%s] %s" % (issue["series"] if issue["series"] is not None else "-",
                        issue["rule"])
    tail = "（%s）" % issue["where"] if issue["where"] else ""
    return "%s：%s%s" % (head, issue["message"], tail)


def check_series(texts, ref_texts, series, all_entry_arrays=None):
    prefix = series["prefix"]
    p = re.escape(prefix)
    checks = series["checks"]
    expand = checks.get("expand_ranges", False)
    dj = series["define"].get("json", {})
    locations = dj.get("locations", [])
    is_json = bool(locations)
    numbers = set(defined(texts, series))
    own_refs = {n: ref_texts[n] for n in checks["dangling_documents"]
                if n in ref_texts}
    issues = []
    if checks["require_nonempty"] and not numbers:
        issues.append(make_issue(series, "require_nonempty",
                                 "系列 %s 一个编号都没有" % prefix, None))
    if checks["duplicate"]:
        places = countable_places(texts, series)
        for n in sorted(places):
            locs = places[n]
            if len(locs) > 1:
                loc = None
                if is_json:
                    entries = _id_entries(texts, series)
                    hits = [e for e in entries if e["num"] == n]
                    second = hits[1] if len(hits) > 1 else hits[0]
                    loc = (second["file"], "%s%d" % (prefix, n),
                           second["entry_field"])
                issues.append(make_issue(
                    series, "duplicate",
                    "编号 %s%d 重复定义：共 %d 处（%s）"
                    % (prefix, n, len(locs), "、".join(locs)),
                    "、".join(locs), loc=loc))
    if checks["contiguous"] and numbers:
        top = max(numbers)
        missing = [i for i in range(1, top + 1) if i not in numbers]
        extra = sorted(n for n in numbers if n < 1)
        if missing or extra:
            parts = []
            if missing:
                parts.append("缺号：%s" % "、".join("%s%d" % (prefix, n) for n in missing))
            if extra:
                parts.append("多出：%s" % "、".join("%s%d" % (prefix, n) for n in extra))
            loc = None
            if is_json:
                f0 = locations[0]["document"]
                arrs = "/".join(l["array"] for l in locations)
                loc = (f0, "", arrs)
            issues.append(make_issue(series, "contiguous",
                                     "编号不是从 1 起连续（%s）" % "；".join(parts),
                                     None, loc=loc))
    if own_refs:
        if is_json:
            occurrences = _scan_ref_occurrences(
                own_refs, prefix, expand,
                all_entry_arrays if all_entry_arrays is not None
                else _entry_arrays_for(series))
            for n in sorted(occurrences):
                if n not in numbers:
                    for fname, eid, fpath in occurrences[n]:
                        issues.append(make_issue(
                            series, "dangling",
                            "引用的编号 %s%d 没有定义处" % (prefix, n),
                            "%s %s" % (fname, fpath),
                            loc=(fname, eid, fpath)))
        else:
            refs = scan_references(own_refs, prefix, expand)
            for n in sorted(refs):
                if n not in numbers:
                    issues.append(make_issue(
                        series, "dangling",
                        "引用了没有定义处的 %s%d" % (prefix, n),
                        "、".join(refs[n])))
    if is_json:
        pat = re.compile(r"^" + p + r"[1-9]\d*$")
        for entry in _id_entries(texts, series):
            raw = entry["raw"]
            try:
                ok = pat.fullmatch(raw) is not None
            except ValueError:
                ok = False
            if not ok:
                issues.append(make_issue(
                    series, "format",
                    "id「%s」不符合「%s<正整数>」的形制" % (raw, prefix),
                    entry["where"],
                    loc=(entry["file"], entry["entry_id"], entry["field"])))
    for raw, where in zero_pad_places(texts, own_refs, series):
        digits = raw[len(prefix):]
        num = _to_int(digits)
        if num is None:
            continue
        issues.append(make_issue(
            series, "format",
            "编号补了零：%s，应为 %s（前缀+数字不补零）"
            % (raw, prefix + str(num)),
            where))
    return issues


def cmd_check(args, config):
    root = args["root"]
    read_names = list(config["documents"])
    for n in _define_doc_names(config):
        if n not in read_names:
            read_names.append(n)
    texts = read_documents(root, read_names)
    if not any(n in texts for n in config["documents"]):
        if config["documents"]:
            msg = "一份文档都没读到，列出的文档：%s" % "、".join(config["documents"])
        else:
            msg = "一份文档都没读到（配置里 documents 为空）"
        emit_errors([msg], args["json"])
        return 2
    ref_names = []
    for s in config["series"]:
        for n in s["checks"]["dangling_documents"]:
            if n not in ref_names:
                ref_names.append(n)
    missing = [n for n in ref_names if not (root / n).is_file()]
    if missing:
        emit_errors(["读不到悬空引用文档：%s" % "、".join(missing)], args["json"])
        return 2
    ref_texts = read_documents(root, ref_names)
    errors, warnings = [], []
    all_entry_arrays = set()
    for s in config["series"]:
        all_entry_arrays |= _entry_arrays_for(s)
    for s in config["series"]:
        errors += check_series(texts, ref_texts, s, all_entry_arrays)
    with_loc = args.get("with_locations", False)
    exported_errors = [_export_issue(e, with_loc) for e in errors]
    exported_warnings = [_export_issue(w, with_loc) for w in warnings]
    ok = not errors
    if args["json"]:
        out(json.dumps({"ok": ok, "errors": exported_errors,
                          "warnings": exported_warnings},
                         ensure_ascii=False, indent=2))
        return 0 if ok else 1
    for e in errors:
        out(format_issue(e))
    for w in warnings:
        out(format_issue(w))
    out("校验%s：%d 个错误，%d 个提示" % ("通过" if ok else "不通过",
                                            len(errors), len(warnings)))
    return 0 if ok else 1


def find_procedures(texts, proc_prefix):
    """按标题切规程块。返回 (规程列表, 错误列表)。"""
    heading = re.compile(r"^#{1,6}\s+(.*)$")
    p = re.escape(proc_prefix)
    procs, errors = [], []
    for name, text in texts.items():
        blocks, cur = [], None
        for lineno, line in enumerate(text.splitlines(), 1):
            m = heading.match(line)
            if m:
                if cur is not None:
                    blocks.append(cur)
                cur = [lineno, m.group(1).strip(), [line]]
            elif cur is not None:
                cur[2].append(line)
        if cur is not None:
            blocks.append(cur)
        for lineno, title, lines in blocks:
            m = re.match(p + r"(\d+)", title)
            if m:
                procs.append({"number": int(m.group(1)), "doc": name,
                              "lineno": lineno, "text": "\n".join(lines)})
            elif re.search(p + r"\d+", title):
                errors.append("%s:%d 标题没以编号起头：%s（规程标题要以 %s<数字> 起头）"
                              % (name, lineno, title, proc_prefix))
    return procs, errors


def _strip_order_parens(content: str) -> str:
    """去掉成对且不跨行的圆括号及其中的内容（从最内层逐层剥），不配对或跨行的括号原样保留。"""
    pattern = re.compile(r"\([^()\n]*\)|（[^（）\n]*）")
    limit = len(content) // 2 + 1
    for _ in range(limit):
        stripped = pattern.sub("", content)
        if stripped == content:
            break
        content = stripped
    return content


def ordered_refs(block_text, order_field, case_prefix):
    """规程块里 order_field 栏引用的用例号数字，按栏里的先后顺序。"""
    field = re.escape(order_field)
    bold = re.compile(r"^\*\*" + field + r"\*\*[：:]\s*(.*?)\s*$", re.M)
    row = re.compile(r"^\|\s*" + field + r"\s*\|\s*([^|]*?)\s*\|\s*$", re.M)
    found = bold.findall(block_text) + row.findall(block_text)
    content = found[0] if found else ""
    content = _strip_order_parens(content)
    return re.findall(re.escape(case_prefix) + r"(\d+)", content)


def case_name_map(texts, derive):
    """用例号 -> 英文名。表头含齐 case_columns 的表里取 name_field 栏。"""
    p = re.escape(derive["case_series"])
    cols = derive["case_columns"]
    field = derive["name_field"]
    out = {}
    for text in texts.values():
        for head, body in tables(text):
            if not all(c in head for c in cols):
                continue
            if field not in head:
                continue
            idx = head.index(field)
            for row in body:
                if not row:
                    continue
                m = re.fullmatch(p + r"(\d+)", row[0])
                if not m:
                    continue
                val = row[idx].strip() if idx < len(row) else ""
                out.setdefault(int(m.group(1)), val)
    return out


def format_width(spec):
    m = re.match(r"^(?:(.)?([<>=^]))?([+\- ])?(#)?(0)?(\d+)?([,_])?(\.\d+)?[bcdoxXn%]?$",
                 spec)
    return int(m.group(6)) if m and m.group(6) else None


def fill_template(template, values):
    """按模板填值。数值占位符超出格式说明的位宽时返回 (None, 描述)。"""
    for _, field_name, spec, _ in string.Formatter().parse(template):
        if field_name in NUMERIC_FIELDS and spec:
            width = format_width(spec)
            if width is not None and len(str(values[field_name])) > width:
                return None, "{%s:%s} 最多 %d 位，填的是 %d" % (
                    field_name, spec, width, values[field_name])
    return template.format(**values), None


def _read_json_array(root, doc_name, array_label):
    path = root / doc_name
    if not path.is_file():
        raise InputError("缺文件：%s" % doc_name)
    try:
        text = path.read_text(encoding="utf-8")
    except (UnicodeDecodeError, OSError) as exc:
        raise InputError("读不了文件：%s（%s）" % (doc_name, exc))
    obj = _json_load(doc_name, text)
    arr = _array_items(obj, array_label)
    if arr is None:
        raise InputError("%s 的 %s 结构不对" % (doc_name, array_label))
    return arr


def _int_from_prefixed(value, prefix):
    m = re.fullmatch(re.escape(prefix) + r"[1-9]\d*", value) if isinstance(value, str) else None
    if m is None:
        return None
    try:
        return int(value[len(prefix):])
    except ValueError:
        return None


def _with_auto_width(template, width):
    parts = []
    for lit, fname, spec, conv in string.Formatter().parse(template):
        parts.append(lit.replace("{", "{{").replace("}", "}}"))
        if fname is None:
            continue
        if width is not None and fname in ("procedure", "position") and not spec:
            spec = "0%dd" % width
        conv_s = ("!" + conv) if conv else ""
        spec_s = (":" + spec) if spec else ""
        parts.append("{%s%s%s}" % (fname, conv_s, spec_s))
    return "".join(parts)


def _cmd_names_json(args, config, derive, jcfg):
    root = args["root"]
    proc_prefix = derive["procedure_series"]
    case_prefix = derive["case_series"]
    order_field = derive["order_field"]
    name_field = derive["name_field"]
    value_field = jcfg.get("value_field")
    case_arr_label = jcfg["case_array"]
    proc_arr_label = jcfg["procedure_array"]
    cases = _read_json_array(root, jcfg["case_document"],
                             jcfg["case_array"])
    procs_raw = _read_json_array(root, jcfg["procedure_document"],
                                 jcfg["procedure_array"])
    skip = jcfg.get("skip")

    case_names = {}
    for index, item in enumerate(cases):
        data = item if isinstance(item, dict) else {}
        label = (data.get("id") if isinstance(data.get("id"), str)
                 else "%s[%d]" % (case_arr_label, index))
        tc_num = _int_from_prefixed(data.get("id"), case_prefix)
        name = data.get(name_field)
        if tc_num is None or not isinstance(name, str) or name == "":
            emit_errors(["条目 %s 缺合法 id 或 %s" % (label, name_field)], args["json"])
            return 2
        if tc_num in case_names:
            emit_errors(["%s 内编号重复：%s" % (case_arr_label, data.get("id"))],
                        args["json"])
            return 2
        case_names[tc_num] = name

    problems = []
    collected = []
    seen_tp = set()
    for index, item in enumerate(procs_raw):
        if not isinstance(item, dict):
            problems.append("%s[%d] 不是对象" % (proc_arr_label, index))
            continue
        data = item
        tp_id = data.get("id")
        label = (tp_id if isinstance(tp_id, str)
                 else "%s[%d]" % (proc_arr_label, index))
        tp_num = _int_from_prefixed(tp_id, proc_prefix)
        refs = data.get(order_field)
        check_field = skip["field"] if skip else value_field
        ex_val = data.get(check_field) if check_field else ""
        bad = False
        if tp_num is None or tp_num in seen_tp:
            problems.append("%s 缺合法或不重复的 id" % label)
            bad = True
        if check_field and not isinstance(ex_val, str):
            problems.append("%s 的 %s 应为字符串" % (label, check_field))
            bad = True
        if not isinstance(refs, list) or not all(isinstance(r, str) for r in refs):
            problems.append("%s 的 %s 应为字符串数组" % (label, order_field))
            bad = True
        if bad:
            continue
        seen_tp.add(tp_num)
        resolved = []
        for ref in refs:
            tc_num = _int_from_prefixed(ref, case_prefix)
            if tc_num is None or tc_num not in case_names:
                problems.append("%s 的 %s 引用了未定义的编号：%s"
                                % (tp_id, order_field, ref))
            else:
                resolved.append((tc_num, case_names[tc_num]))
        collected.append({"tp_id": tp_id, "num": tp_num,
                          "value": ex_val, "resolved": resolved})

    want = args["procedure"]
    picked = collected
    if want is not None:
        want_num = _int_from_prefixed(want, proc_prefix)
        if want_num is None:
            emit_errors(["规程号格式不对：%s（应为 %s<正整数>）" % (want, proc_prefix)],
                        args["json"])
            return 2
        picked = [p for p in collected if p["num"] == want_num]
        if not picked and not problems:
            emit_errors(["盘上没有 %s 这条规程" % want], args["json"])
            return 2

    if problems:
        emit_errors(problems, args["json"])
        return 2

    width = None
    if jcfg.get("auto_width"):
        width_base = 0
        for p in collected:
            width_base = max(width_base, p["num"], len(p["resolved"]))
        width = max(2, len(str(width_base)))
    template = _with_auto_width(derive["template"], width)

    items, name_problems = [], []
    for p in picked:
        if skip and p["value"] in skip["values"]:
            dir_names = []
        else:
            dir_names = []
            for pos, (tc_num, name) in enumerate(p["resolved"], 1):
                values = {"procedure": p["num"], "position": pos,
                          "case": tc_num, "name": name}
                drawn, err = fill_template(template, values)
                if err is not None:
                    name_problems.append("%s 的第 %d 项：位宽装不下——%s"
                                         % (p["tp_id"], pos, err))
                else:
                    dir_names.append(drawn)
        entry_out = {"tp_ref": p["tp_id"]}
        if value_field:
            entry_out[value_field] = p["value"]
        entry_out["dir_name"] = dir_names
        items.append(entry_out)
    if name_problems:
        emit_errors(name_problems, args["json"])
        return 2
    if args["json"]:
        out(json.dumps(items, ensure_ascii=False, indent=2))
    else:
        for item in items:
            out("%s：%s" % (item["tp_ref"], "、".join(item["dir_name"])))
    return 0


def cmd_names(args, config):
    root = args["root"]
    derived = None
    for s in config["series"]:
        if s["derive"] is not None:
            derived = s
            break
    if derived is None:
        emit_errors(["配置里没有配 derive 的系列，names 无从派生名字"], args["json"])
        return 2
    derive = derived["derive"]
    if derive.get("json") is not None:
        return _cmd_names_json(args, config, derive, derive["json"])
    proc_prefix = derive["procedure_series"]
    case_prefix = derive["case_series"]
    texts = read_documents(root, config["documents"])
    procs, bad = find_procedures(texts, proc_prefix)
    if bad:
        emit_errors(bad, args["json"])
        return 2
    want = args["procedure"]
    if want is not None:
        m = re.fullmatch(re.escape(proc_prefix) + r"(\d+)", want)
        if not m:
            emit_errors(["规程号格式不对：%s（应为 %s<数字>）" % (want, proc_prefix)],
                        args["json"])
            return 2
        want_num = int(m.group(1))
        picked = [p for p in procs if p["number"] == want_num]
        if not picked:
            emit_errors(["盘上没有 %s 这条规程" % want], args["json"])
            return 2
    else:
        if not procs:
            emit_errors(["一条规程都没有：在 documents 里没找到以 %s<数字> 起头的标题"
                         % proc_prefix], args["json"])
            return 2
        picked = sorted(procs, key=lambda p: p["number"])
    names_map = case_name_map(texts, derive)
    problems, procedures = [], []
    for proc in picked:
        n = proc["number"]
        label = "%s%d" % (proc_prefix, n)
        refs = ordered_refs(proc["text"], derive["order_field"], case_prefix)
        if not refs:
            problems.append("%s 还没写「%s」栏，或者栏里没有 %s 编号"
                            % (label, derive["order_field"], case_prefix))
            continue
        got = []
        for pos, digits in enumerate(refs, 1):
            case_num = int(digits)
            case_label = "%s%d" % (case_prefix, case_num)
            values = {"procedure": n, "position": pos, "case": case_num,
                      "name": names_map.get(case_num, "")}
            drawn, err = fill_template(derive["template"], values)
            if err is not None:
                problems.append("%s 的第 %d 条用例：位宽装不下——%s"
                                % (label, pos, err))
                continue
            if case_num not in names_map:
                problems.append("%s 的「%s」栏引了 %s，文档里查不到这条用例的定义"
                                % (label, derive["order_field"], case_label))
                continue
            if not names_map[case_num]:
                problems.append("%s 引的 %s 的「%s」栏是空的（必填）"
                                % (label, case_label, derive["name_field"]))
                continue
            got.append(drawn)
        procedures.append({"procedure": label, "names": got})
    if problems:
        emit_errors(problems, args["json"])
        return 2
    if args["json"]:
        out(json.dumps({"procedures": procedures}, ensure_ascii=False, indent=2))
        return 0
    for item in procedures:
        out("%s：%s" % (item["procedure"], "、".join(item["names"])))
    return 0


MAX_BYTES = 8 * 1024 * 1024

ANCHOR_SEC_XY = re.compile(r"^###\s+(\d+\.\d+)\s*(.*?)\s*$")
ANCHOR_SUB_N = re.compile(r"^\*\*(\d+)\.\s*(.+?)\*\*")
ANCHOR_ITEM_N = re.compile(r"^\*\*第\s*(\d+)\s*条：\s*(.+?)\*\*")
ANCHOR_REF_FULL = re.compile(r"(\d+\.\d+)\s*第\s*(\d+)\s*小节(?:\s*第\s*(\d+)\s*条)?")
ANCHOR_REF_BARE = re.compile(r"第\s*(\d+)\s*小节(?:\s*第\s*(\d+)\s*条)?")


def all_document_names(config):
    """全部文档名：documents 加各处的文档名，按首次出现去重。"""
    names = []

    def add(name):
        if name not in names:
            names.append(name)

    for name in config["documents"]:
        add(name)
    for s in config["series"]:
        for name in s["checks"]["dangling_documents"]:
            add(name)
    if config["landing"]["infeasible"]:
        add(config["landing"]["infeasible"]["document"])
    if config["landing"]["anchors"]:
        add(config["landing"]["anchors"]["document"])
    return names


def load_all_documents(root, config):
    """读全部文档。documents 全缺或在列出的非 documents 文档读不到都抛 InputError。

    返回 (documents 的正文, 全部文档的正文, 全部文档名)。documents 缺哪份不算错。
    """
    doc_texts = read_documents(root, config["documents"])
    if not doc_texts:
        if config["documents"]:
            msg = "一份文档都没读到，列出的文档：%s" % "、".join(config["documents"])
        else:
            msg = "一份文档都没读到（配置里 documents 为空）"
        raise InputError(msg)
    all_names = all_document_names(config)
    texts = dict(doc_texts)
    missing = []
    for name in all_names:
        if name in texts:
            continue
        path = root / name
        if not path.is_file():
            missing.append(name)
            continue
        try:
            texts[name] = path.read_text(encoding="utf-8")
        except UnicodeDecodeError:
            raise InputError("文档不是 UTF-8：%s" % name)
        except OSError as exc:
            raise InputError("读不到文档：%s（%s）" % (name, exc))
    if missing:
        raise InputError("读不到文档：%s" % "、".join(missing))
    return doc_texts, texts, all_names


def finished_pattern(prefix):
    """成品里认这个前缀的编号：分隔符写连字符或下划线都算，数字不补零。"""
    base = prefix[:-1] if prefix.endswith(("-", "_")) else prefix
    return re.compile(re.escape(base) + r"[-_](?!0)(\d+)(?!\d)")


def scan_finished(paths, doc_paths):
    """读成品。返回 (正文, 读到份数, 提示列表, 读不到的路径列表)。"""
    parts, n, warnings, missing = [], 0, [], []
    dropped = 0
    for raw in paths:
        p = Path(raw)
        if not p.exists():
            missing.append(raw)
            continue
        if p.is_file():
            files = [p]
        else:
            files = sorted(
                f for f in p.rglob("*")
                if f.is_file()
                and not any(seg.startswith(".")
                            for seg in f.relative_to(p).parts[:-1]))
        for f in files:
            try:
                if f.resolve() in doc_paths:
                    dropped += 1
                    continue
            except OSError:
                pass
            try:
                size = f.stat().st_size
            except OSError:
                warnings.append(make_issue(
                    None, "unreadable", "读不了这个文件：%s" % f, str(f)))
                continue
            if size > MAX_BYTES:
                warnings.append(make_issue(
                    None, "too_large",
                    "文件超过 %d MB，没读：%s" % (MAX_BYTES // 1024 // 1024, f), str(f)))
                continue
            try:
                parts.append(f.read_text(encoding="utf-8"))
            except (UnicodeDecodeError, OSError):
                warnings.append(make_issue(
                    None, "unreadable",
                    "文件不是 UTF-8 或读不了，没读：%s" % f, str(f)))
                continue
            n += 1
    if dropped:
        warnings.append(make_issue(
            None, "skipped",
            "产物目录里的文档不算成品，跳过了 %d 份" % dropped, None))
    return "\n".join(parts), n, warnings, missing


def infeasible_ids(text, infeasible):
    """对应表里判为不可行、已从正向检查的分母里剔除的编号。"""
    p = re.escape(infeasible["series"])
    id_col = infeasible["id_column"]
    case_col = infeasible["case_column"]
    case_pat = re.compile(re.escape(infeasible["case_series"]) + r"\d+")
    marker = infeasible["marker"]
    out = set()
    for head, body in tables(text):
        if id_col not in head or case_col not in head:
            continue
        i = head.index(id_col)
        j = head.index(case_col)
        for row in body:
            if len(row) <= i or len(row) <= j:
                continue
            m = re.fullmatch(p + r"(\d+)", row[i].strip())
            if not m:
                continue
            cell = row[j]
            if marker in cell and not case_pat.search(cell):
                out.add(int(m.group(1)))
    return out


def reconcile_forward(doc_texts, config, blob, status, infeasible_set):
    issues, warnings = [], []
    landing = config["landing"]
    marker = landing["partial_marker"]
    inf_prefix = landing["infeasible"]["series"] if landing["infeasible"] else None
    for prefix in landing["forward_series"]:
        series = find_series(config, prefix)
        nums = set(defined(doc_texts, series))
        if prefix == inf_prefix:
            nums -= infeasible_set
        if not nums:
            continue
        seen = {int(m) for m in finished_pattern(prefix).findall(blob)}
        miss = sorted(nums - seen)
        if not miss:
            continue
        listed = "、".join("%s%d" % (prefix, n) for n in miss)
        if status == "partial":
            warnings.append(make_issue(
                series, "forward",
                "这些条目定义了，成品里一处也没出现：%s——成品落点那一块里还写着「%s」，"
                "还没落成的那几处不算错；已经落成的那几处要是也在这儿，那就是漏了"
                % (listed, marker), None))
        else:
            issues.append(make_issue(
                series, "forward",
                "这些条目定义了，成品里一处也没出现：%s——编号在成品里照抄"
                "（前缀后的分隔符写连字符或下划线，数字不补零），一条至少出现一次"
                % listed, None))
    return issues, warnings


def reconcile_backward(doc_texts, config, blob):
    issues = []
    for prefix in config["landing"]["backward_series"]:
        series = find_series(config, prefix)
        nums = set(defined(doc_texts, series))
        seen = {int(m) for m in finished_pattern(prefix).findall(blob)}
        extra = sorted(seen - nums)
        if extra:
            listed = "、".join("%s%d" % (prefix, n) for n in extra)
            issues.append(make_issue(
                series, "backward",
                "成品里出现了产出里没有定义处的编号：%s——号写错了，或者产出里漏了这条"
                % listed, None))
    return issues


def parse_anchor_sections(text):
    """读锚点文档的小节与条。返回 {节号: {"title", "subs", "items"}}。"""
    out, xy, sub = {}, None, None
    for line in text.splitlines():
        m = ANCHOR_SEC_XY.match(line)
        if m:
            xy, sub = m.group(1), None
            out.setdefault(xy, {"title": m.group(2), "subs": {}, "items": {}})
            continue
        if line.startswith("##"):
            xy, sub = None, None
            continue
        if xy is None:
            continue
        m = ANCHOR_SUB_N.match(line)
        if m:
            sub = int(m.group(1))
            out[xy]["subs"][sub] = m.group(2)
            continue
        m = ANCHOR_ITEM_N.match(line)
        if m:
            out[xy]["items"].setdefault(sub, {})[int(m.group(1))] = m.group(2)
    return out


def scan_anchor_refs(text, with_bare=False):
    """扫文本里引锚点的地方，返回 [(原文, 节号, 小节号, 条号或 None)]。"""
    out, xy = [], None
    for line in text.splitlines():
        m = ANCHOR_SEC_XY.match(line)
        if m:
            xy = m.group(1)
            continue
        if line.startswith("##"):
            xy = None
            continue
        for m in ANCHOR_REF_FULL.finditer(line):
            out.append((m.group(0), m.group(1), int(m.group(2)),
                        int(m.group(3)) if m.group(3) else None))
        if with_bare:
            for m in ANCHOR_REF_BARE.finditer(ANCHOR_REF_FULL.sub("", line)):
                out.append((m.group(0), xy, int(m.group(1)),
                            int(m.group(2)) if m.group(2) else None))
    return out


def span(nums):
    nums = sorted(nums)
    if len(nums) > 1 and nums == list(range(nums[0], nums[-1] + 1)):
        return "第 %d 至第 %d" % (nums[0], nums[-1])
    return "、".join("第 %d" % n for n in nums)


def resolve_anchor_ref(struct, xy, sub_n, item_n):
    if xy is None:
        return ""
    sec = struct.get(xy)
    if sec is None:
        return "锚点文档里没有 %s 这一节" % xy
    if not sec["subs"]:
        return "%s（%s）底下没有编号的小节" % (xy, sec["title"])
    if sub_n not in sec["subs"]:
        return "%s 底下只有%s 小节" % (xy, span(sec["subs"]))
    if item_n is None:
        return ""
    items, title = sec["items"].get(sub_n, {}), sec["subs"][sub_n]
    if not items:
        return "%s 第 %d 小节（%s）底下没有编号的条" % (xy, sub_n, title)
    if item_n not in items:
        return "%s 第 %d 小节（%s）底下只有%s 条" % (xy, sub_n, title, span(items))
    return ""


def check_anchor_refs(anchor_text, sources):
    struct = parse_anchor_sections(anchor_text)
    groups = {}
    for where, text, bare_ok in sources:
        for raw, xy, sub_n, item_n in scan_anchor_refs(text, bare_ok):
            why = resolve_anchor_ref(struct, xy, sub_n, item_n)
            if why:
                groups.setdefault(where, []).append((raw, why))
    problems = []
    for where, hits in groups.items():
        count = {}
        for raw, why in hits:
            count[(raw, why)] = count.get((raw, why), 0) + 1
        msgs = []
        for (raw, why), cnt in count.items():
            if cnt > 1:
                msgs.append("引的锚点小节号 `%s`（%d 处）指不到——%s" % (raw, cnt, why))
            else:
                msgs.append("引的锚点小节号 `%s` 指不到——%s" % (raw, why))
        problems.append(make_issue(None, "anchor", "；".join(msgs), where))
    return problems


def cmd_reconcile(args, config):
    status = args["status"]
    as_json = args["json"]
    if status == "not-yet":
        emit_not_landed(
            ["这一批的成品还没落成，没有可对照的东西——落成之后再来对账。"], as_json)
        return 3
    root = args["root"]
    paths = args["paths"]
    if not paths:
        emit_errors(["没给成品路径：reconcile 要接着给成品文件或目录路径"
                     "（--landing-status not-yet 时不需要）"], as_json)
        return 2
    missing_paths = [raw for raw in paths if not Path(raw).exists()]
    if missing_paths:
        emit_errors(["成品路径读不到：%s" % "、".join(missing_paths)], as_json)
        return 2
    try:
        doc_texts, texts, all_names = load_all_documents(root, config)
    except InputError as exc:
        emit_errors(str(exc).splitlines(), as_json)
        return 2
    doc_paths = set()
    for name in all_names:
        try:
            doc_paths.add((root / name).resolve())
        except OSError:
            pass
    blob, n, warnings, scan_missing = scan_finished(paths, doc_paths)
    if scan_missing:
        emit_errors(["成品路径读不到：%s" % "、".join(scan_missing)], as_json)
        return 2
    if n == 0:
        emit_errors(["成品一份都没读到，先确认路径对不对"], as_json)
        return 2
    landing = config["landing"]
    inf_set = set()
    if landing["infeasible"]:
        inf_set = infeasible_ids(texts[landing["infeasible"]["document"]],
                                 landing["infeasible"])
    forward, partial_warnings = reconcile_forward(
        doc_texts, config, blob, status, inf_set)
    warnings = warnings + partial_warnings
    backward = reconcile_backward(doc_texts, config, blob)
    anchors = []
    if landing["anchors"]:
        anchor_doc = landing["anchors"]["document"]
        sources = [(name, text, False)
                   for name, text in texts.items() if name != anchor_doc]
        sources.append((anchor_doc, texts[anchor_doc], True))
        sources.append(("成品", blob, False))
        anchors = check_anchor_refs(texts[anchor_doc], sources)
    ok = not (forward or backward or anchors)
    partial = status == "partial"
    if as_json:
        out(json.dumps({"ok": ok, "partial": partial, "forward": forward,
                          "backward": backward, "anchors": anchors,
                          "warnings": warnings}, ensure_ascii=False, indent=2))
        return 0 if ok else 1
    out("根目录：%s" % root)
    out("成品：读到 %d 份文件，共 %d 个字符\n" % (n, len(blob)))
    if partial:
        out("按部分落成查：成品里找不到的编号只算提示（「%s」）。\n"
              % landing["partial_marker"])
    for title, items in (("正向", forward), ("反向", backward), ("引用锚点", anchors)):
        out("[%s]" % title)
        if items:
            for it in items:
                out("  " + format_issue(it))
        else:
            out("  通过")
    if warnings:
        out("[提示]")
        for w in warnings:
            out("  " + format_issue(w))
    out("\n共 %d 处错误，%d 处提示。" % (
        len(forward) + len(backward) + len(anchors), len(warnings)))
    if ok:
        out("编号在两边对得上。")
    return 0 if ok else 1


def parse_args(sub, rest):
    configs, positional, as_json = [], [], False
    count, status = None, "landed"
    with_locations = False
    i = 0
    while i < len(rest):
        a = rest[i]
        if a == "--config":
            if i + 1 >= len(rest):
                raise InputError("--config 后面要跟文件路径")
            configs.append(rest[i + 1])
            i += 2
            continue
        if a == "--json":
            as_json = True
            i += 1
            continue
        if a == "--with-locations":
            if sub != "check":
                raise InputError("--with-locations 只在 check 子命令上用")
            with_locations = True
            i += 1
            continue
        if a == "--count":
            if sub != "issue":
                raise InputError("--count 只在 issue 子命令上用")
            if i + 1 >= len(rest) or not rest[i + 1].isdecimal() or int(rest[i + 1]) < 1:
                raise InputError("--count 要是正整数")
            count = int(rest[i + 1])
            i += 2
            continue
        if a == "--landing-status":
            if sub != "reconcile":
                raise InputError("--landing-status 只在 reconcile 子命令上用")
            if i + 1 >= len(rest) or rest[i + 1] not in ("landed", "partial", "not-yet"):
                raise InputError("--landing-status 只能是 landed、partial、not-yet")
            status = rest[i + 1]
            i += 2
            continue
        if a.startswith("--"):
            raise InputError("不认识的选项：%s" % a)
        positional.append(a)
        i += 1
    if not positional:
        raise InputError("缺少 <根目录>")
    root = Path(positional[0])
    if not root.is_dir():
        raise InputError("读不到目录：%s" % root)
    out = {"root": root, "configs": configs, "json": as_json,
           "with_locations": with_locations}
    if sub == "issue":
        if len(positional) != 2:
            raise InputError("issue 要 <根目录> <前缀>")
        if not positional[1].strip():
            raise InputError("issue 的 <前缀> 不能为空")
        out["prefix"] = positional[1]
        out["count"] = count or 1
    elif sub == "names":
        if len(positional) > 2:
            raise InputError("names 最多接 <根目录> 与一个规程号")
        out["procedure"] = positional[1] if len(positional) == 2 else None
    elif sub == "reconcile":
        out["paths"] = positional[1:]
        out["status"] = status
    else:
        if len(positional) != 1:
            raise InputError("%s 只接 <根目录>" % sub)
    return out


def main(argv=None):
    prefer_utf8(sys.stdout)
    prefer_utf8(sys.stderr)
    if argv is None:
        argv = sys.argv[1:]
    if not argv or argv[0] not in SUBCOMMANDS:
        if "--json" in argv:
            emit_errors(["不认识的子命令：%s" % (argv[0] if argv else "")], True)
        else:
            out(USAGE)
        return 2
    sub = argv[0]
    try:
        args = parse_args(sub, argv[1:])
    except InputError as exc:
        emit_errors([str(exc)], "--json" in argv)
        return 2
    try:
        config = load_config(args["configs"])
    except InputError as exc:
        emit_errors(str(exc).splitlines(), args["json"])
        return 2
    try:
        if sub == "overview":
            return cmd_overview(args, config)
        if sub == "issue":
            return cmd_issue(args, config)
        if sub == "check":
            return cmd_check(args, config)
        if sub == "names":
            return cmd_names(args, config)
        if sub == "reconcile":
            return cmd_reconcile(args, config)
    except InputError as exc:
        emit_errors(str(exc).splitlines(), args["json"])
        return 2
    emit_errors(["不认识的子命令：%s" % sub], args["json"])
    return 2


if __name__ == "__main__":
    sys.exit(main())
