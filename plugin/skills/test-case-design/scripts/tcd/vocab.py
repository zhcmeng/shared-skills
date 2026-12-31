"""编号前缀、执行器枚举、额外系列配置键、规则编号、词表、枚举与阈值等规则常量。"""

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

# 报告等级
LEVEL_ERR = "err"
LEVEL_WARN = "warn"

# 规则编号
RULE_TOP_LEVEL = "B1"
RULE_UNKNOWN_FIELD = "B2"
RULE_MISSING_FIELD = "B3"
RULE_TYPE = "B4"
RULE_DANGLING_REF = "B5"
RULE_DUPLICATE_ID = "B6"
RULE_ENGLISH_NAME = "B7"
RULE_EMPTY_TEXT = "B8"
RULE_ENUM = "B9"
RULE_RISK_LEVEL = "B10"
RULE_STRATEGY_TECH = "B11"
RULE_VARIANT = "B12"
RULE_ALT_SHELL = "B13"
RULE_INFEASIBLE = "B14"
RULE_DEC_STEP_SOURCE = "B15"
RULE_INPUT_PLACEHOLDER = "B16"
RULE_FUZZY_WORD = "B17"
RULE_TRANSCRIBE = "B18"
RULE_CHARS = "B19"
RULE_DEC_PATTERN = "B20"
RULE_EXCUSE_WORD = "B21"
RULE_STRATEGY_NOTE = "B22"
RULE_DATA_DESC = "B23"
RULE_DATA_BODY = "B24"
RULE_WORDS = "B25"
RULE_LEGACY_KEYWORD = "B26"
RULE_APPEND_ONLY = "B27"
RULE_ID_FORMAT = "B28"
RULE_DEC_SEQ = "B29"

RULES = (
    (
        RULE_TOP_LEVEL,
        LEVEL_ERR,
        "顶层结构与键白名单",
        "六份 JSON 顶层必须是对象，只允许规定的顶层键且全部必填；"
        "补上缺少的键，删掉未知键。",
    ),
    (
        RULE_UNKNOWN_FIELD,
        LEVEL_ERR,
        "对象字段白名单",
        "各对象键集固定，出现字段表外的键报错；按该对象的字段表改名或删除。",
    ),
    (
        RULE_MISSING_FIELD,
        LEVEL_ERR,
        "必填字段",
        "对象缺少必填键报错；按字段表补齐必填字段。",
    ),
    (
        RULE_TYPE,
        LEVEL_ERR,
        "字段类型",
        "字段的 JSON 类型须与字段表一致（布尔不算数字）；改成期望类型的值。",
    ),
    (
        RULE_DANGLING_REF,
        LEVEL_ERR,
        "悬空引用",
        "除 `Decision Basis.json` 外的五份 JSON 文本里引用的 TM、TCOV、TC、"
        "TP、DATA、ENV、DEC 编号须在当前六个 JSON 中有定义；"
        "`Decision Basis.json` 整份豁免。改成已定义的编号或补齐定义。",
    ),
    (
        RULE_DUPLICATE_ID,
        LEVEL_ERR,
        "重复定义",
        "同一条目编号在六个文件的条目数组中只能定义一次；重复定义改编号或删除重复项。",
    ),
    (
        RULE_ENGLISH_NAME,
        LEVEL_ERR,
        "英文名形制与唯一性",
        "六类条目的 english_name 须匹配 ^[a-z][a-z0-9_]*$ 且同类内唯一；"
        "按正则改写并去掉重复。",
    ),
    (
        RULE_EMPTY_TEXT,
        LEVEL_ERR,
        "必填文本非空",
        "标为非空的文本字段 strip() 后不能为空（english_name 由 B7、条目 id 由 B28 另报）；"
        "补上实质内容。",
    ),
    (
        RULE_ENUM,
        LEVEL_ERR,
        "固定枚举",
        "闭集枚举字段取原值全等比较，不在允许值内报错；改成允许值之一。",
    ),
    (
        RULE_RISK_LEVEL,
        LEVEL_ERR,
        "risk_level 条件键与值域",
        "状态转移、分类树、组合模型必须写 risk_level 且取值为 高、中、低；"
        "补上或改成允许值。",
    ),
    (
        RULE_STRATEGY_TECH,
        LEVEL_ERR,
        "strategy.techniques 取值",
        "model_form 合法时 strategy.techniques 必须是恰好一个与形态对应的技术全称；"
        "改成对应的单元素数组。",
    ),
    (
        RULE_VARIANT,
        LEVEL_ERR,
        "档位值域",
        "strategy.variant 与组合 strength 须符合形态规定的档位取值"
        "（组合、判定表、等价类、边界值、场景的 variant 必须为空串）；改成合法档位。",
    ),
    (
        RULE_ALT_SHELL,
        LEVEL_ERR,
        "DEC.alternatives 空壳与雷同",
        "DEC.alternatives 不能只写空壳词，也不能与 decision 一字不差；"
        "写当时考虑过的其他做法。",
    ),
    (
        RULE_INFEASIBLE,
        LEVEL_ERR,
        "infeasible_reason 空值与空壳",
        "infeasible_reason 只能是空串（可行）或具体不可行理由，"
        "不能是空白串或空壳词；补写具体理由。",
    ),
    (
        RULE_DEC_STEP_SOURCE,
        LEVEL_ERR,
        "DEC step 与 source 归属",
        "DEC.step 写成第 0 到 6 步，source 须在枚举内且 user_decisions 只能是"
        "「用户给的」、model_decisions 只能是「技能定的」或「从测试项推的」；改正。",
    ),
    (
        RULE_INPUT_PLACEHOLDER,
        LEVEL_ERR,
        "input 整格占位词",
        "cases[].input 整格只写占位词（待定、略、TBD、TODO，大小写不敏感）报错；"
        "写能摆出这次输入的操作。",
    ),
    (
        RULE_FUZZY_WORD,
        LEVEL_ERR,
        "expected 模糊词",
        "cases[].expected 剥离成对同行字面量后出现模糊词"
        "（尽量、合理地、合理即可、当成答案）报错；改写成可判定的判据。",
    ),
    (
        RULE_TRANSCRIBE,
        LEVEL_ERR,
        "input 开头固定转述词",
        "cases[].input 不能以「用户提出：」「用户要求：」等固定转述句式开头；"
        "写被测那边会原样说出的输入。",
    ),
    (
        RULE_CHARS,
        LEVEL_ERR,
        "非 BMP 与 U+FE0F 字符",
        "字符串值与键名不得含码点大于 U+FFFF 的字符或 U+FE0F；"
        "删掉或换成 BMP 内的符号，消息只记 U+XXXX 码点。",
    ),
    (
        RULE_DEC_PATTERN,
        LEVEL_ERR,
        "DEC 固定句式",
        "decision 中「X 至 Y 共 N 条」的区间条数须与实际相符，"
        "「顺序为：…」所列 TC 序列须与对应 TP 的 ordered_tc_refs 一致；"
        "第 1 条查全部条目，第 2 条只查订正链末端有效条目。",
    ),
    (
        RULE_EXCUSE_WORD,
        LEVEL_ERR,
        "infeasible_reason 借口词",
        "infeasible_reason 去首尾空白与末尾标点后整串等于借口词报错；"
        "写客观不可行的理由。",
    ),
    (
        RULE_STRATEGY_NOTE,
        LEVEL_ERR,
        "strategy.note 纯技术名拼接空壳",
        "strategy.note 去掉技术名与填充词后不剩实质内容报错；写清怎么组合与完成准则。",
    ),
    (
        RULE_DATA_DESC,
        LEVEL_ERR,
        "DATA.description 空壳指代",
        "DATA.description 仅写「正文见下面」「正文见下」报错；在这一栏写规格说明。",
    ),
    (
        RULE_DATA_BODY,
        LEVEL_ERR,
        "DATA.body 整份内联",
        "cases[].input 或 preconditions 整份内联了某 DATA 的 body（30 字及以上）报错；"
        "改为按编号引用并挂 data_refs。",
    ),
    (
        RULE_WORDS,
        LEVEL_ERR,
        "禁用词、泄露词与具体环境名",
        "文本出现禁用词、泄露词或具体环境名报错"
        "（环境名只在 Decision Basis.json 豁免）；删除或改写。",
    ),
    (
        RULE_LEGACY_KEYWORD,
        LEVEL_ERR,
        "旧口径关键词",
        "传入 --legacy-keyword 时，除 Decision Basis.json 外五份 JSON 的字符串值"
        "出现关键词（区分大小写）报错；改写旧口径表述。",
    ),
    (
        RULE_APPEND_ONLY,
        LEVEL_ERR,
        "model_decisions 只增不改",
        "给出 `--base` 才查：基线 model_decisions 的旧条目不能删除，"
        "六个字段不能改动，只能新增订正或撤销条目。",
    ),
    (
        RULE_ID_FORMAT,
        LEVEL_ERR,
        "条目 id 形制",
        "八个条目数组的 id 须全串匹配「<前缀>-<正整数>」；改成合法编号。",
    ),
    (
        RULE_DEC_SEQ,
        LEVEL_ERR,
        "DEC 连号",
        "user_decisions 与 model_decisions 的 DEC 编号须合起来从 DEC-1 起连续无重号；"
        "改成连续编号。",
    ),
)

# 枚举与形制
MODEL_FORMS = ("状态转移", "判定表", "分类树", "等价类", "组合", "边界值", "场景")
TECHNIQUES = (
    "状态转移测试",
    "判定表测试",
    "分类树方法",
    "等价类划分",
    "组合测试",
    "边界值分析",
    "场景测试",
)
TECHNIQUE_BY_FORM = {
    "状态转移": "状态转移测试",
    "判定表": "判定表测试",
    "分类树": "分类树方法",
    "等价类": "等价类划分",
    "组合": "组合测试",
    "边界值": "边界值分析",
    "场景": "场景测试",
}
RISK_FORMS = ("分类树", "组合", "状态转移")
RISK_LEVELS = ("高", "中", "低")
STRENGTHS = ("完全组合", "成对", "单一选择", "基本选择")
TREE_VARIANTS = ("最小化", "最大化")
STATE_VARIANT_RE = re.compile(r"^(全状态|全转移|0-switch|[1-9]\d*-switch)$")
BOUNDARY_METHODS = ("二值边界", "三值边界")
BOUNDARY_SIDES = ("lower", "upper")
EQUIV_STAGES = ("输入处理", "内部处理", "输出处理")
EQUIV_KINDS = ("有效", "无效")
SCENARIO_KINDS = ("主场景", "备选场景")
CHANGE_SCOPES = ("只读", "会写")
ASSERTION_LAYERS = ("落在输出上", "要读执行过程")
DEC_SOURCES = ("用户给的", "技能定的", "从测试项推的")
DEC_USER_SOURCE = "用户给的"
DEC_MODEL_SOURCES = ("技能定的", "从测试项推的")
ENGLISH_NAME_RE = re.compile(r"^[a-z][a-z0-9_]*$")
DEC_STEP_RE = re.compile(r"^第 [0-6] 步$")
DEC_CORRECTION_RE = re.compile(r"^订正 DEC-(\d+)：")
DEC_REVOKE_RE = re.compile(r"^撤销 DEC-(\d+)：")

# 词表与阈值
BANNED_WORDS = (
    "测试条件",
    "测试的证据",
    "被测对象",
    "覆盖点",
    "覆盖目标",
    "测试脚本",
    "测试流程",
    "测试用例文档",
    "正确用例",
    "错误用例",
    "逐条方式",
    "最少用例方式",
    "测试完备性准则",
    "测试充分性准则",
    "未定义行为",
    "未指定功能",
    "优先级",
)
ENV_WORDS = ("WSL2", "Docker", "本机 Windows")
LEAKED_WORDS = ("references/", "GB/T", "TD1", "TD2", "TD3", "TD4")
FUZZY_WORDS = ("尽量", "合理地", "合理即可", "当成答案")
LITERAL_PATTERNS = (r"`[^`\n]+`", r"“[^”\n]+”", r"「[^」\n]+」", r"\"[^\"\n]+\"")
TRANSCRIBE_PREFIXES = ("用户提出：", "用户提出:", "用户要求：", "用户要求:")
INPUT_PLACEHOLDERS = ("待定", "略", "TBD", "TODO")
INFEASIBLE_SHELL = ("无", "没有", "不适用", "N/A", "n/a")
INFEASIBLE_EXCUSES = (
    "不好测",
    "难测",
    "太麻烦",
    "麻烦",
    "工作量大",
    "成本太高",
    "成本过高",
    "优先级低",
    "风险低",
    "低风险",
    "不重要",
    "暂时不测",
    "暂不测试",
    "后续再补",
    "以后再说",
    "不需要测",
    "没必要测",
)
DEC_ALTERNATIVES_SHELL = ("无", "没有", "无其他", "N/A", "-")
DATA_DESCRIPTION_SHELL = ("正文见下面", "正文见下")
NOTE_FILLERS = ("", "和", "与", "及", "加")
BODY_INLINE_MIN_LEN = 30

# B20 句式
DEC_RANGE_COUNT_BEFORE = re.compile(
    r"共\s*(\d+)\s*条(?:测试)?用例[^。；;\n]*?TC-(\d+)\s*至\s*TC-(\d+)"
)
DEC_RANGE_COUNT_AFTER = re.compile(
    r"TC-(\d+)\s*至\s*TC-(\d+)\s*共\s*(\d+)\s*条"
)
DEC_RANGE_DATA_AFTER = re.compile(
    r"DATA-(\d+)\s*至\s*DATA-(\d+)\s*共\s*(\d+)\s*条"
)
DEC_ORDER_ANCHOR = re.compile(r"顺序为[：:]")
DEC_ORDER_ONE = re.compile(r"TC-(\d+)")
DEC_ORDER_RANGE = re.compile(r"TC-(\d+)\s*(?:至|[～~])\s*TC-(\d+)")
DEC_ORDER_GROUP_FULL = re.compile(r"^([^（）()]*)（([^（）()]*)）$")
DEC_ORDER_GROUP_HALF = re.compile(r"^([^（）()]*)\(([^（）()]*)\)$")
DEC_ORDER_TP = re.compile(r"TP-(\d+)")
DEC_ORDER_ITEM_SPLIT = re.compile(r"[、,，]")
