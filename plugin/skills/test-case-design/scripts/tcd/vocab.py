"""编号前缀、执行器枚举、额外系列配置键等规则常量。"""

import re

PREFIX_TM = "TM-"
PREFIX_TCOV = "TCOV-"
PREFIX_TC = "TC-"
PREFIX_TP = "TP-"
PREFIX_DATA = "DATA-"
PREFIX_ENV = "ENV-"
PREFIX_DEC = "DEC-"

BUILTIN_PREFIXES = (
    PREFIX_TM,
    PREFIX_TCOV,
    PREFIX_TC,
    PREFIX_TP,
    PREFIX_DATA,
    PREFIX_ENV,
    PREFIX_DEC,
)

EXECUTORS = ("脚本", "控制器", "子代理")

EXTRA_SERIES_KEY = "extra_series"

EXTRA_PREFIX_RE = re.compile(r"^[A-Za-z][A-Za-z0-9_]*-$")
