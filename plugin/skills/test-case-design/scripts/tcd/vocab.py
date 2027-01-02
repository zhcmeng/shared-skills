"""编号前缀、执行器枚举、规则编号、词表、枚举与阈值等规则常量。"""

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
EXECUTOR_SCRIPT = "脚本"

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
RULE_MODEL_ELEMENT_ID = "B30"
RULE_MODEL_ARRAY_UNIQUE = "B31"
RULE_TRACE_ELEMENT = "B32"
RULE_TRACE_FORM = "B33"
RULE_REF_DUP = "B34"
RULE_STATE_STRUCTURE = "B35"
RULE_STATE_COVERAGE = "B36"
RULE_STATE_NSWITCH = "B37"
RULE_TABLE_STRUCTURE = "B38"
RULE_TABLE_WILDCARD = "B39"
RULE_TABLE_COVERAGE = "B40"
RULE_TREE_COVERAGE = "B41"
RULE_EQUIV_COVERAGE = "B42"
RULE_SCENARIO_REFS = "B43"
RULE_SCENARIO_COVERAGE = "B44"
RULE_COMBO_STRUCTURE = "B45"
RULE_COMBO_SHAPE = "B46"
RULE_COMBO_COVERAGE = "B47"
RULE_BOUNDARY_STRUCTURE = "B48"
RULE_BOUNDARY_COVERAGE = "B49"
RULE_COVERAGE_MAP = "B50"
RULE_COVERAGE_LAYER1 = "B51"
RULE_TC_COVERAGE = "B52"
RULE_PROCEDURE_ORDER = "B53"
RULE_PRE_TP = "B54"
RULE_PRE_TC = "B55"
RULE_EXECUTOR_LAYER = "B56"
RULE_MUTEX_MOUNT = "B57"
RULE_MODEL_TRACE = "B58"
RULE_DIR_EXTRA = "B59"
RULE_UNUSED_DATA_ENV = "W1"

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
        "`Decision Basis.json` 整份豁免。编号识别边界：前缀前不得紧邻 ASCII "
        "字母、数字或下划线（DTC-50 不识别为 TC、CODEC-12 不识别为 DEC，"
        "中文前导如「见TC-12」正常识别），数字后按完整连续数字取值，"
        "`TC-5` 不匹配 `TC-50`；`a 至 b` / `a~b` 区间照常展开。"
        "由 numbering-manager 按产出目录的 numbering.json 检查；"
        "改成已定义的编号或补齐定义。",
    ),
    (
        RULE_DUPLICATE_ID,
        LEVEL_ERR,
        "重复定义",
        "同一条目编号在对应条目数组中只能定义一次（由 numbering-manager 按 "
        "numbering.json 检查）；重复定义改编号或删除重复项。",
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
        "编号形制",
        "条目定义处的 id 须全串匹配「<前缀><正整数>」（如 TC-1，不补零、不为 0；"
        "由 numbering-manager 按 numbering.json 检查）；7 类内部引用数组元素"
        "只能是纯对应前缀编号（不含动作或说明文本）：tm_refs 匹配 ^TM-[1-9]\\d*$，"
        "pre_tc_refs、tc_refs、ordered_tc_refs 匹配 ^TC-[1-9]\\d*$，"
        "pre_tp_refs 匹配 ^TP-[1-9]\\d*$，data_refs 匹配 ^DATA-[1-9]\\d*$，"
        "env_refs 匹配 ^ENV-[1-9]\\d*$（ordered_tc_refs 里的准备动作写在 startup "
        "或 preconditions，数组元素只放 TC-<n>；trace_refs 不在此列）。改成合法编号。",
    ),
    (
        RULE_DEC_SEQ,
        LEVEL_ERR,
        "DEC 连号",
        "user_decisions 与 model_decisions 的 DEC 编号数字合起来须覆盖 1 到最大号"
        "无缺号（由 numbering-manager 按 numbering.json 检查；重复由 B6 报，"
        "补零等形制问题由 B28 报）；补齐缺失的 DEC 编号。",
    ),
    (
        RULE_MODEL_ELEMENT_ID,
        LEVEL_ERR,
        "模型内部元素 id 重复",
        "同一模型内的元素数组（状态转移转换、判定表桩与规则、分类树全树节点、"
        "等价类、边界值、组合参数与约束、场景的 actors/steps/scenarios）中，"
        "字符串 id 重复报错并定位第二次出现处；改掉重复 id 或删除重复项。",
    ),
    (
        RULE_MODEL_ARRAY_UNIQUE,
        LEVEL_ERR,
        "枚举数组非空不重复",
        "状态转移的 states、events，判定表每个 condition_stubs[].values，"
        "组合每个 parameters[].values 不能为空数组，且字符串元素不能重复；"
        "补齐取值并去掉重复值。",
    ),
    (
        RULE_TRACE_ELEMENT,
        LEVEL_ERR,
        "trace_refs 引用与元素存在",
        "coverage_items 的 trace_refs 与其中 element_ids 不能为空数组；"
        "tm_ref 指向的模型必须存在，element_ids 的字符串元素必须在对应模型的"
        "元素池内（组合或结构不可用时跳过元素检查）；补上元素或修正引用。",
    ),
    (
        RULE_TRACE_FORM,
        LEVEL_ERR,
        "trace_refs 形态、技术与档位一致",
        "同一 TCOV 的 trace_refs 不能跨不同 model_form；technique 必须与指向形态的"
        " TECHNIQUE_BY_FORM 一致，variant 必须与 model_variant_of(模型) 一致；"
        "改成与指向模型一致。",
    ),
    (
        RULE_REF_DUP,
        LEVEL_ERR,
        "引用数组内部重复",
        "cases/procedures 的引用数组、coverage_map[].tc_refs、model_trace[].tm_refs、"
        "场景 scenarios[].step_ids 以及 trace_refs[].element_ids（N-switch 档豁免）"
        "同一数组内不能有重复字符串；去重或改正。",
    ),
    (
        RULE_STATE_STRUCTURE,
        LEVEL_ERR,
        "状态转移结构",
        "状态转移模型的 transitions[].from/to 须在 states 内、event 须在 events 内，"
        "且 (states × events) 每个格子至少有一条转移；补齐状态、事件或转移。",
    ),
    (
        RULE_STATE_COVERAGE,
        LEVEL_ERR,
        "状态转移覆盖（全状态、0-switch、全转移）",
        "状态转移的全状态、0-switch、全转移档：每条 TCOV 的 element_ids 长度须为 1 "
        "且键属于期望集合 E（全状态为 states，0-switch 为 valid:true 的转换 id，"
        "全转移为全部转换 id），并须与 E 双射；补齐、去重或改正覆盖项。",
    ),
    (
        RULE_STATE_NSWITCH,
        LEVEL_ERR,
        "状态转移 N-switch 覆盖",
        "状态转移的 N-switch 档：TCOV 的 element_ids 须为 N+1 个有效转换 id 且"
        "相邻衔接，与全部长度为 N+1 的合法路径集合 E 双射；累计枚举候选超过 10 万"
        "或 N 无法解析时按输入错误退 2；修正覆盖项或档位。",
    ),
    (
        RULE_TABLE_STRUCTURE,
        LEVEL_ERR,
        "判定表结构",
        "判定表的 condition_stubs、action_stubs 不能为空；规则的 conditions/actions "
        '键集须与桩一致，条件值须在桩取值与 "-" 内、含 "-" 时 merged_note 非空，'
        "可行规则动作只能 Y/N、不可行规则只能 Y/N/-，条件元组不能重复；补齐或修正。",
    ),
    (
        RULE_TABLE_WILDCARD,
        LEVEL_ERR,
        "不可行通配覆盖可行规则",
        '不可行（infeasible_reason 非空）的通配规则若每个条件值为 "-" 或与某条'
        "具体可行规则相同，视为通配覆盖可行规则并报错；写明不可行理由或去掉通配。",
    ),
    (
        RULE_TABLE_COVERAGE,
        LEVEL_ERR,
        "判定表覆盖",
        "指向判定表模型的 TCOV 的 element_ids 长度须为 1 且写单个规则 id；"
        "不可行规则不得被指向且判定表 TCOV 必须可行；可行规则集合 R_ok 与覆盖项"
        "双射；T = len(R_ok)；补齐或改正。",
    ),
    (
        RULE_TREE_COVERAGE,
        LEVEL_ERR,
        "分类树结构与覆盖",
        "分类树根节点 id 须为 ROOT、ROOT 下至少一个顶层分类且每个顶层分类子树至少"
        "有叶；最小化档要求单叶 id 与叶集合双射，最大化档要求每个顶层分类恰含 1 个"
        "叶并与笛卡尔积键集双射；补齐或改正。",
    ),
    (
        RULE_EQUIV_COVERAGE,
        LEVEL_ERR,
        "等价类覆盖",
        "等价类 TCOV 的 trace_refs 须恰指 1 个模型，element_ids 长度须为 1 且写"
        "单个 classes[].id，并与类集合双射；补齐或改正覆盖项。",
    ),
    (
        RULE_SCENARIO_REFS,
        LEVEL_ERR,
        "场景引用",
        "场景模型的 scenarios[].step_ids 元素须在 steps[].id 内，"
        "steps[].actor 须在 actors[].id 内；补齐步骤或修正引用。",
    ),
    (
        RULE_SCENARIO_COVERAGE,
        LEVEL_ERR,
        "场景覆盖",
        "指向场景模型的 TCOV 的 element_ids 长度须为 1 且写单个 scenarios[].id，"
        "并与场景集合双射；补齐或改正覆盖项。",
    ),
    (
        RULE_COMBO_STRUCTURE,
        LEVEL_ERR,
        "组合结构前提",
        '组合模型的 parameters 不能为空，参数 name 不能含 "=" 且模型内唯一；'
        "成对档至少 2 个参数；基本选择档须提供 base_values 且键集等于参数名集、"
        "取值合法；constraints[].forbid 非空且键值在定义内；补齐或修正。",
    ),
    (
        RULE_COMBO_SHAPE,
        LEVEL_ERR,
        "组合 TCOV 形状",
        "组合 TCOV 的 element_ids 须为合法「参数名=值」（按第一个 = 切分），"
        "同一 TCOV 参数名不重复，并符合档位形状（单一选择 1 对、成对 2 个不同参数、"
        "完全组合与基本选择覆盖全部参数且基本选择至多改 1 个）；改覆盖项。",
    ),
    (
        RULE_COMBO_COVERAGE,
        LEVEL_ERR,
        "组合覆盖与禁配",
        "按组合档位构造期望组合键集 E，与形状合法 TCOV 的规范键双射（缺、多、"
        "重复报错）；命中 constraints 禁配约束的组合键不得标为可行；补齐或改正。",
    ),
    (
        RULE_BOUNDARY_STRUCTURE,
        LEVEL_ERR,
        "边界值结构",
        "边界值模型的 classes[].min 不能大于 max、step 必须大于 0；"
        "boundaries[].class_id 须在 classes 内、side 合法时 value 等于对应端点、"
        "同 (class_id, side) 不重复、每个类至少被一条边界引用；补齐或修正。",
    ),
    (
        RULE_BOUNDARY_COVERAGE,
        LEVEL_ERR,
        "边界值 target_value 与覆盖",
        "边界值 TCOV 必须写数字 target_value 且 trace_refs 恰指 1 个边界值模型，"
        "其他 TCOV 禁止写 target_value；element_ids 长度须为 1 且写单个边界 id；"
        "target_value 须属于该边界按二值/三值生成的点值，(参数, 点值) 与期望点集"
        "双射；补齐或修正。",
    ),
    (
        RULE_COVERAGE_MAP,
        LEVEL_ERR,
        "coverage_map 与 coverage_items 对应",
        "每条 TCOV 恰有一行 coverage_map（缺行、多行报错），"
        "coverage_map.tcov 须指向已存在的 TCOV；补齐或删除重复行。",
    ),
    (
        RULE_COVERAGE_LAYER1,
        LEVEL_ERR,
        "覆盖率第①层",
        "覆盖率第①层：可行 TCOV 的 coverage_map.tc_refs 不能为空"
        "（挂 TC 或核实后标为不可行），不可行 TCOV 的 tc_refs 必须为空数组；"
        "按要求挂 TC 或改正可行性。",
    ),
    (
        RULE_TC_COVERAGE,
        LEVEL_ERR,
        "TC 覆盖挂载",
        "每个 TC 须至少出现在一行 coverage_map.tc_refs 中，孤儿 TC 报错；"
        "挂到对应覆盖项。",
    ),
    (
        RULE_PROCEDURE_ORDER,
        LEVEL_ERR,
        "规程排程",
        "每个规程的 ordered_tc_refs 不能为空，每个 TC 至少被一个规程的"
        " ordered_tc_refs 排到；补齐排程。",
    ),
    (
        RULE_PRE_TP,
        LEVEL_ERR,
        "规程前置无环",
        "规程 pre_tp_refs 不能包含自身；规程前置依赖图不能成环"
        "（每个图只报第一个发现的环）；去掉自引用或拆环。",
    ),
    (
        RULE_PRE_TC,
        LEVEL_ERR,
        "用例前置顺序与无环",
        "用例 pre_tc_refs 不能包含自身，依赖图不能成环（有环时跳过顺序检查）；"
        "无环时前置用例须在同规程的先行位次或任何前序规程（pre_tp_refs 传递闭包）"
        "内；调整顺序或前置引用。",
    ),
    (
        RULE_EXECUTOR_LAYER,
        LEVEL_ERR,
        "执行器与断言层次配对",
        "executor 为「脚本」的规程，其 ordered_tc_refs 中的用例 assertion_layer "
        "必须是「落在输出上」；控制器与子代理不检查；改用例层次或执行器。",
    ),
    (
        RULE_MUTEX_MOUNT,
        LEVEL_ERR,
        "互斥挂载覆盖项",
        "同一用例在同一组合模型下不能覆盖同一参数的多个取值，"
        "在同一分类树模型下不能覆盖同一顶层分类的多个叶节点；拆分或调整覆盖项。",
    ),
    (
        RULE_MODEL_TRACE,
        LEVEL_ERR,
        "模型追踪覆盖",
        "每个模型须被 model_trace 中某一行的 tm_refs 引用，否则报错；"
        "补上 model_trace。",
    ),
    (
        RULE_DIR_EXTRA,
        LEVEL_ERR,
        "产出目录顶层多余条目",
        "产出目录顶层只允许六个固定 JSON 文件、numbering.json 与 .git；"
        "出现其他文件或目录报错，本次写入的临时产物删掉，"
        "用户原有的文件请用户处理、不自行删。",
    ),
    (
        RULE_UNUSED_DATA_ENV,
        LEVEL_WARN,
        "DATA/ENV 字段零引用",
        "DATA 的 id 未出现在任何用例或规程的 data_refs、ENV 的 id 未出现在任何"
        " env_refs 时给提示（只 warn，不影响退出码；文本是否提及见对照材料）。",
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
STRENGTH_FULL = "完全组合"
STRENGTH_PAIR = "成对"
STRENGTH_SINGLE = "单一选择"
STRENGTH_BASIC = "基本选择"
COMBO_PAIR_SEP = "="
TREE_VARIANTS = ("最小化", "最大化")
TREE_VARIANT_MIN = "最小化"
TREE_VARIANT_MAX = "最大化"
TREE_ROOT_ID = "ROOT"
STATE_VARIANT_RE = re.compile(r"^(全状态|全转移|0-switch|[1-9]\d*-switch)$")
STATE_VARIANT_ALL = "全状态"
STATE_VARIANT_FULL = "全转移"
STATE_VARIANT_ZERO = "0-switch"
N_SWITCH_RE = re.compile(r"^[1-9]\d*-switch$")
BOUNDARY_METHODS = ("二值边界", "三值边界")
BOUNDARY_BINARY = "二值边界"
BOUNDARY_TERTIARY = "三值边界"
BOUNDARY_SIDES = ("lower", "upper")
EQUIV_STAGES = ("输入处理", "内部处理", "输出处理")
EQUIV_KINDS = ("有效", "无效")
SCENARIO_KINDS = ("主场景", "备选场景")
CHANGE_SCOPES = ("只读", "会写")
ASSERTION_LAYERS = ("落在输出上", "要读执行过程")
ASSERTION_OUTPUT = "落在输出上"
TABLE_WILDCARD = "-"
TABLE_ACTION_YES = "Y"
TABLE_ACTION_NO = "N"
TABLE_ACTIONS_FEASIBLE = ("Y", "N")
TABLE_ACTIONS_INFEASIBLE = ("Y", "N", "-")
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
NSWITCH_ENUM_MAX = 100000
REROUTE_TC_LIMIT = 20
REROUTE_TC_RATIO = 0.25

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

# 审核材料（prep-review / reconcile / aggregate-reports）
REVIEW_DIR_PREFIX = "tcd-review-"
REVIEW_DIR_HASH_LEN = 12
SHARED_MD = "shared.md"
WARN_TXT = "warn.txt"
RULES_TXT = "rules.txt"
OVERALL_BRIEF_MD = "overall-brief.md"
TABLE_A_MD = "table-a.md"
USER_SUMMARY_MD = "user-summary.md"
BRIEF_MD_TEMPLATE = "brief-{}.md"
REPORT_MD_TEMPLATE = "report-{}.md"
REPORT_OVERALL_MD = "report-overall.md"
GROUP_COUNT = 8
BRIEF_KEYS_HEADING = "## reconcile 应审键清单"
CHECKED_HEADING = "## 已核对条目"
EMPTY_LIST_MARK = "（无）"
REPORT_BLOCK_LABELS = (
    "判据",
    "条目",
    "覆盖项",
    "字段",
    "问题与依据",
    "改法要点",
    "关联条目",
)
TABLE_A_NOTE = "某组未报某条目 ≠ 该组主张其合格"
UNSTRUCTURED_LABEL = "未结构化解析"
CRITERIA_TOTAL_HEADING = "## 总则"
CRITERIA_GROUP_PREFIX = "## 判据组 "
CRITERIA_OVERALL_HEADING = "## 整体审查判据"
N_SWITCH_TEXT_RE = re.compile(
    r"(?<![0-9A-Za-z-])[1-9]\d*-switch(?![0-9A-Za-z-])"
)
MODEL_FORM_ORDER = MODEL_FORMS

# 复审（prep-rereview）与差异（diff）
DIFF_JSON = "diff.json"
FINDINGS_MD = "findings.md"
FIX_NOTES_MD = "fix-notes.md"
REREVIEW_BRIEF_MD = "rereview-brief.md"
REPORT_REREVIEW_MD = "report-rereview.md"
REREVIEW_TITLE = "# 复审 brief"
REREVIEW_CRITERIA_HEADING = "## 复审判据与报告格式"
REREVIEW_CRITERIA_SECTION = "## 判据读取说明"
REREVIEW_PATHS_SECTION = "## 材料绝对路径"
REREVIEW_DIFF_SECTION = "## changed_fields 差异表"
REREVIEW_CONTEXT_SECTION = "## 跨条目上下文表"
REREVIEW_SCOPE_SECTION = "## 改动锚点口径对照附表"
REREVIEW_SCOPE_NOTE = (
    "附表按字面特征聚类，不宣称语义完备；附表内对照旧 TC 均为不在 S 应审键清单内的"
    "纯对照项，只作只读对照，不进 S、不进 ## 已核对条目（已在 S 内的 TC 全文见"
    "跨条目上下文表，不重复列为附表对照项）；只核对本轮改动 TC 与附表中相同输入条件"
    "与前置状态下旧 TC 是否直接口径矛盾，有则报在本轮改动 TC，判据填 R.1-口径，"
    "关联条目写旧 TC；## 已核对条目 始终按 S 应审键清单填写。"
)
REREVIEW_ATTACHMENTS_SECTION = "## 判据附件对照表"
REROUTE_TO_FULL_LINE = "reroute_to_full: true"
REROUTE_REASONS_HEADING = "命中原因："
REROUTE_PRECOND_REASON = "common_preconditions 发生变化"
