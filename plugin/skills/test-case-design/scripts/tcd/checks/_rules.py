"""--rules 文本：规则、词表、阈值、字段白名单、枚举、参数说明与豁免。"""

from .. import loader, vocab
from . import schema

_HEADER = "check_docs.py 机械检查规则与词表（与检查同一份常量）"

_USAGE_LINES = (
    "用法：",
    "  check_docs.py <产出目录> [--legacy-keyword 词1 词2 ...] "
    "[--json-report <文件>] [--base <提交>]",
    "  check_docs.py --rules",
    "  check_docs.py prep-review <产出目录> --out <临时材料目录> --basis <依据文件> "
    "[--src <路径>]... [--user-summary <文件>] [--mech-report <文件>] "
    "[--baseline-diff <文件>]",
    "  check_docs.py reconcile --out <临时材料目录> "
    "[--brief <brief 文件> --report <报告文件>]",
    "  check_docs.py aggregate-reports --out <临时材料目录>",
    "退出码：0 成功；1 有机械错误；2 用法、输入或环境错误。",
    "prep-review 退出码：0 成功；2 用法、输入、环境错误、机械检查未退 0 或规则文件缺失。",
    "reconcile 退出码：0 全部应审键已核对；1 缺报告、报告读不了或不是 UTF-8、缺已核对段或应审与已核对不一致；2 用法、输入或环境错误（含 brief 缺失/读不了/缺应审段/段重复/键非法、报告不是文件或已核对段重复）。",
    "aggregate-reports 退出码：0 表 A 已生成（未结构化解析只附注）；2 用法、输入、环境错误或 8 组未全部通过对账。",
    "  check_docs.py diff <产出目录> --base <提交> [--head <提交或工作区>] --out <文件>",
    "  check_docs.py prep-rereview <产出目录> --base <FIX_BASE> "
    "--out <临时材料目录> --basis <依据文件> "
    "[--basis <依据文件> ...] [--src <路径> ...] [--findings <文件>] "
    "[--fix-notes <文件>] [--user-summary <文件>]",
    "diff 退出码：0 结构化差异已写出；2 用法、输入或环境错误"
    "（含基线/目标提交读不到或 JSON 解析失败）。",
    "prep-rereview 退出码：0 已生成复审 brief 与对账清单；3 命中降级全量"
    "（输出 reroute_to_full: true 与命中原因，不生成复审 brief）；"
    "2 用法、输入或环境错误。",
    "复审降级阈值：S 内 TC 条数大于 "
    f"min({vocab.REROUTE_TC_LIMIT}, ceil({vocab.REROUTE_TC_RATIO} × "
    "当前 TC 总数)) 时转全量审核。",
)

_ENUM_LINES = (
    ("MODEL_FORMS", vocab.MODEL_FORMS),
    ("TECHNIQUES", vocab.TECHNIQUES),
    ("RISK_FORMS", vocab.RISK_FORMS),
    ("RISK_LEVELS", vocab.RISK_LEVELS),
    ("STRENGTHS", vocab.STRENGTHS),
    ("TREE_VARIANTS", vocab.TREE_VARIANTS),
    ("BOUNDARY_METHODS", vocab.BOUNDARY_METHODS),
    ("BOUNDARY_SIDES", vocab.BOUNDARY_SIDES),
    ("EQUIV_STAGES", vocab.EQUIV_STAGES),
    ("EQUIV_KINDS", vocab.EQUIV_KINDS),
    ("SCENARIO_KINDS", vocab.SCENARIO_KINDS),
    ("CHANGE_SCOPES", vocab.CHANGE_SCOPES),
    ("ASSERTION_LAYERS", vocab.ASSERTION_LAYERS),
    ("EXECUTORS", vocab.EXECUTORS),
    ("DEC_SOURCES", vocab.DEC_SOURCES),
    ("DEC_MODEL_SOURCES", vocab.DEC_MODEL_SOURCES),
    ("BUILTIN_PREFIXES", vocab.BUILTIN_PREFIXES),
)


def rules_text() -> str:
    """生成完整 --rules 文本，末尾带一个换行。"""
    lines: list[str] = [_HEADER, ""]
    lines.extend(_usage_section())
    lines.append("")
    lines.extend(_rules_section())
    lines.append("")
    lines.extend(_word_section())
    lines.append("")
    lines.extend(_field_section())
    lines.append("")
    lines.extend(_legacy_section())
    lines.append("")
    lines.extend(_base_section())
    return "\n".join(lines) + "\n"


def _render_words(words) -> str:
    return "、".join('""（空串）' if word == "" else word for word in words)


def _render_field(field: schema.Field) -> str:
    parts = [field.type, "必填" if field.required else "可选"]
    if field.non_empty:
        parts.append("非空")
    if field.enum is not None:
        parts.append("枚举：" + "、".join(field.enum))
    ref_prefix = schema.REF_ARRAY_ELEMENT_PREFIX.get(field.name)
    if field.type == "array" and ref_prefix is not None:
        parts.append(
            f"元素=纯 {ref_prefix}<正整数> 编号（^{ref_prefix}[1-9]\\d*$，不含动作文本）"
        )
    return f"{field.name}（{'；'.join(parts)}）"


def _usage_section() -> list[str]:
    return [
        "用法与退出码",
        *_USAGE_LINES,
        "--json-report：写出 JSON 报告，顶层对象只有 issues，每条为 "
        "file、entry_id、field、rule、level、message 六个字符串字段；"
        "stdout 仍打印人读报告。",
        "默认检查的 --base：给出时读取该提交的 Decision Basis.json 检查 "
        "model_decisions 只增不改；未给出时不检查 B27。",
        "编号发号、总览、用例目录名派生统一由 numbering-manager 的 "
        "scripts/numbering.py 提供（--config 只传产出目录的 numbering.json 一份；"
        "产出目录缺 numbering.json 时退 2 并提示把技能目录的 numbering.json "
        "复制进产出目录）；"
        "默认检查的 B5、B6、B28（条目 id 部分）、B29 由本入口内部调用 "
        "numbering.py check 执行。",
    ]


def _rules_section() -> list[str]:
    lines = ["规则"]
    for rule_id, level, title, description in vocab.RULES:
        lines.append(f"  {rule_id} [{level}] {title}：{description}")
    return lines


def _nswitch_limit_text() -> str:
    """N-switch 枚举累计候选上限的「万」措辞，随 vocab.NSWITCH_ENUM_MAX 派生。"""
    limit = vocab.NSWITCH_ENUM_MAX
    if limit % 10000 == 0:
        return f"{limit // 10000} 万"
    return str(limit)


def _word_section() -> list[str]:
    return [
        "词表与阈值",
        f"  禁用词（六份都查）：{_render_words(vocab.BANNED_WORDS)}",
        "  具体环境名（只查 Decision Basis.json 以外的五份）："
        f"{_render_words(vocab.ENV_WORDS)}",
        f"  泄露词（六份都查）：{_render_words(vocab.LEAKED_WORDS)}",
        "  模糊词（只查 expected，先剥离成对同行字面量）："
        f"{_render_words(vocab.FUZZY_WORDS)}",
        f"  同行字面量剥离正则：{'、'.join(vocab.LITERAL_PATTERNS)}",
        "  固定转述词（只查 input 开头）："
        f"{_render_words(vocab.TRANSCRIBE_PREFIXES)}",
        "  input 占位词（规范化后全等，大小写不敏感）："
        f"{_render_words(vocab.INPUT_PLACEHOLDERS)}",
        f"  infeasible_reason 空壳词：{_render_words(vocab.INFEASIBLE_SHELL)}",
        "  infeasible_reason 借口词（去首尾空白与末尾句号/感叹号后整串全等）："
        f"{_render_words(vocab.INFEASIBLE_EXCUSES)}",
        "  DEC.alternatives 空壳词："
        f"{_render_words(vocab.DEC_ALTERNATIVES_SHELL)}",
        "  DATA.description 空壳词："
        f"{_render_words(vocab.DATA_DESCRIPTION_SHELL)}",
        "  strategy.note 技术名拼接填充词："
        f"{_render_words(vocab.NOTE_FILLERS)}",
        "  阈值：DATA.body 整份内联字符数下限 "
        f"{vocab.BODY_INLINE_MIN_LEN}；编号区间展开上限 "
        f"{loader.RANGE_SPAN_MAX}；N-switch 枚举累计候选上限 "
        f"{_nswitch_limit_text()}（{vocab.NSWITCH_ENUM_MAX}）；"
        "复审降级 TC 条数阈值常数 "
        f"{vocab.REROUTE_TC_LIMIT}、比例常数 {vocab.REROUTE_TC_RATIO}",
        "  覆盖率 C = N÷T 的百分数保留一位小数、半位取偶，"
        "整数不写 .0；只写报告不写 JSON",
        "  N-switch 的 element_ids 豁免内部重复检查"
        "（有序路径可重复经过同一转换）",
        "  词表取舍说明：",
        "  - 模糊词只收高置信完整短语；合理、适当这类两字词干会误中"
        "不合理、不适当、适当性，不收，语义含糊归语义组 1。",
        "  - 固定转述词只收 用户提出/用户要求 两种明确转述句式"
        "（全角、半角冒号都收），不收 用户说： 与句中转述，交语义组 3。",
        "  - 禁用词是 SKILL 表右列全表去重；未定义行为、未指定功能、"
        "优先级本就在表内，不重复追加。",
    ]


def _field_section() -> list[str]:
    lines = ["字段白名单与枚举"]
    lines.append("  顶层键：")
    for file_name in loader.SIX_FILES:
        lines.append(
            f"    {file_name}：{'、'.join(schema.TOP_LEVEL[file_name])}"
        )
    lines.append("  models[] 公共字段：")
    lines.append(
        "    " + "，".join(_render_field(f) for f in schema.MODEL_COMMON_FIELDS)
    )
    lines.append("  models[] 按 model_form 追加字段：")
    for form in vocab.MODEL_FORMS:
        fields = schema.MODEL_FORM_FIELDS[form]
        lines.append(
            f"    {form}：" + "，".join(_render_field(f) for f in fields)
        )
    lines.append("  对象字段：")
    for name, fields in schema.OBJECT_FIELDS.items():
        lines.append(
            f"    {name}：" + "，".join(_render_field(f) for f in fields)
        )
    lines.append("  枚举：")
    for name, values in _ENUM_LINES:
        lines.append(f"    {name}：{_render_words(values)}")
    lines.append(
        "    TECHNIQUE_BY_FORM："
        + "；".join(
            f"{form}→{vocab.TECHNIQUE_BY_FORM[form]}"
            for form in vocab.MODEL_FORMS
        )
    )
    lines.append(
        "    条目 id 形制："
        + "、".join(
            f"^{prefix}[1-9]\\d*$" for prefix in vocab.BUILTIN_PREFIXES
        )
    )
    lines.append(f"    ENGLISH_NAME_RE：{vocab.ENGLISH_NAME_RE.pattern}")
    lines.append(f"    DEC_STEP_RE：{vocab.DEC_STEP_RE.pattern}")
    lines.append(f"    STATE_VARIANT_RE：{vocab.STATE_VARIANT_RE.pattern}")
    lines.append(f"    N_SWITCH_RE：{vocab.N_SWITCH_RE.pattern}")
    lines.append(f"    TABLE_WILDCARD：{vocab.TABLE_WILDCARD}")
    lines.append(
        "    TABLE_ACTIONS_FEASIBLE："
        + "、".join(vocab.TABLE_ACTIONS_FEASIBLE)
    )
    lines.append(
        "    TABLE_ACTIONS_INFEASIBLE："
        + "、".join(vocab.TABLE_ACTIONS_INFEASIBLE)
    )
    lines.append(f"    TREE_ROOT_ID：{vocab.TREE_ROOT_ID}")
    lines.append(f"    COMBO_PAIR_SEP：{vocab.COMBO_PAIR_SEP}")
    lines.append(f"    DEC_CORRECTION_RE：{vocab.DEC_CORRECTION_RE.pattern}")
    lines.append(f"    DEC_REVOKE_RE：{vocab.DEC_REVOKE_RE.pattern}")
    return lines


def _legacy_section() -> list[str]:
    return [
        "--legacy-keyword",
        "  语法：一个选项后跟一个或多个空白分隔的关键词，"
        "到下一个以 - 开头的选项或行尾为止；至少一个关键词。",
        "  关键词不能是空串或纯空白；以 - 开头的词按选项处理"
        "（未知选项退 2）；重复关键词按首次出现顺序去重。",
        "  扫描范围：除 Decision Basis.json 外的五份 JSON 全部字符串值，"
        "不扫键名；Decision Basis.json 豁免。",
        "  匹配口径：区分大小写字面子串；命中报 err（B26），计入退出码 1。",
    ]


def _base_section() -> list[str]:
    return [
        "--base",
        "  只增不改检查（B27）：按 id 对基线提交的 Decision Basis.json 与"
        "当前 model_decisions 做结构化深比较；旧条目不能删除、"
        "六个字段不能改动，允许新增条目。",
        "  基线读取或解析失败退 2；合法空树或基线不含 Decision Basis.json "
        "时按空旧集通过。",
    ]
