"""字段白名单、类型、非空、固定枚举与编号形制检查（B1–B4、B6–B12、B28、B29）。"""

import re
from collections import namedtuple
from typing import Any, Callable, Optional

from .. import loader, report, vocab
from . import _shared

Field = namedtuple("Field", ("name", "type", "required", "non_empty", "enum"))

_TOP_LEVEL_SPEC = {
    loader.FILE_MODEL: (
        ("models", "array"),
        ("model_trace", "array"),
    ),
    loader.FILE_CASE: (
        ("coverage_items", "array"),
        ("cases", "array"),
        ("common_preconditions", "string"),
        ("coverage_map", "array"),
    ),
    loader.FILE_PROC: (("procedures", "array"),),
    loader.FILE_DATA: (("data_items", "array"),),
    loader.FILE_ENV: (("environment_items", "array"),),
    loader.FILE_DECISION: (
        ("user_decisions", "array"),
        ("model_decisions", "array"),
    ),
}

TOP_LEVEL = {
    name: tuple(key for key, _type in _TOP_LEVEL_SPEC[name])
    for name in loader.SIX_FILES
}
_TOP_LEVEL_TYPES = {
    name: dict(_TOP_LEVEL_SPEC[name]) for name in loader.SIX_FILES
}

MODEL_COMMON_FIELDS = (
    Field("id", "string", True, False, None),
    Field("english_name", "string", True, False, None),
    Field("goal", "string", True, True, None),
    Field("model_form", "string", True, False, vocab.MODEL_FORMS),
    Field("strategy", "object", True, False, None),
)

(
    _FORM_STATE,
    _FORM_TABLE,
    _FORM_TREE,
    _FORM_EQUIV,
    _FORM_COMBO,
    _FORM_BOUNDARY,
    _FORM_SCENARIO,
) = vocab.MODEL_FORMS

MODEL_FORM_FIELDS = {
    _FORM_STATE: (
        Field("risk_level", "string", True, False, vocab.RISK_LEVELS),
        Field("states", "array", True, False, None),
        Field("events", "array", True, False, None),
        Field("transitions", "array", True, False, None),
    ),
    _FORM_TABLE: (
        Field("condition_stubs", "array", True, False, None),
        Field("action_stubs", "array", True, False, None),
        Field("rules", "array", True, False, None),
    ),
    _FORM_TREE: (
        Field("risk_level", "string", True, False, vocab.RISK_LEVELS),
        Field("tree", "object", True, False, None),
    ),
    _FORM_EQUIV: (
        Field("classes", "array", True, False, None),
    ),
    _FORM_COMBO: (
        Field("risk_level", "string", True, False, vocab.RISK_LEVELS),
        Field("strength", "string", True, False, vocab.STRENGTHS),
        Field("parameters", "array", True, False, None),
        Field("constraints", "array", True, False, None),
        Field("base_values", "object", False, False, None),
    ),
    _FORM_BOUNDARY: (
        Field("boundary_method", "string", True, False, vocab.BOUNDARY_METHODS),
        Field("classes", "array", True, False, None),
        Field("boundaries", "array", True, False, None),
    ),
    _FORM_SCENARIO: (
        Field("actors", "array", True, False, None),
        Field("steps", "array", True, False, None),
        Field("scenarios", "array", True, False, None),
    ),
}

OBJECT_FIELDS = {
    "strategy": (
        Field("techniques", "array", True, False, None),
        Field("note", "string", True, True, None),
        Field("variant", "string", True, False, None),
    ),
    "model_trace": (
        Field("basis", "string", True, False, None),
        Field("tm_refs", "array", True, False, None),
        Field("note", "string", True, False, None),
    ),
    "coverage_items": (
        Field("id", "string", True, False, None),
        Field("english_name", "string", True, False, None),
        Field("description", "string", True, True, None),
        Field("technique", "string", True, False, vocab.TECHNIQUES),
        Field("variant", "string", True, False, None),
        Field("trace_refs", "array", True, False, None),
        Field("infeasible_reason", "string", True, False, None),
        Field("target_value", "number", False, False, None),
    ),
    "trace_refs": (
        Field("tm_ref", "string", True, False, None),
        Field("element_ids", "array", True, False, None),
    ),
    "cases": (
        Field("id", "string", True, False, None),
        Field("english_name", "string", True, False, None),
        Field("goal", "string", True, True, None),
        Field("preconditions", "string", True, True, None),
        Field("input", "string", True, True, None),
        Field("expected", "string", True, True, None),
        Field("assertion_layer", "string", True, False, vocab.ASSERTION_LAYERS),
        Field("data_refs", "array", True, False, None),
        Field("env_refs", "array", True, False, None),
        Field("pre_tc_refs", "array", True, False, None),
    ),
    "coverage_map": (
        Field("tcov", "string", True, False, None),
        Field("tc_refs", "array", True, False, None),
    ),
    "procedures": (
        Field("id", "string", True, False, None),
        Field("english_name", "string", True, False, None),
        Field("goal", "string", True, True, None),
        Field("executor", "string", True, False, vocab.EXECUTORS),
        Field("change_scope", "string", True, False, vocab.CHANGE_SCOPES),
        Field("startup", "string", True, True, None),
        Field("ordered_tc_refs", "array", True, False, None),
        Field("relation", "string", True, True, None),
        Field("stop_and_teardown", "string", True, True, None),
        Field("env_refs", "array", True, False, None),
        Field("data_refs", "array", True, False, None),
        Field("pre_tp_refs", "array", True, False, None),
    ),
    "data_items": (
        Field("id", "string", True, False, None),
        Field("english_name", "string", True, False, None),
        Field("description", "string", True, True, None),
        Field("body", "string", True, False, None),
        Field("reset_requirement", "string", True, True, None),
    ),
    "environment_items": (
        Field("id", "string", True, False, None),
        Field("english_name", "string", True, False, None),
        Field("item_name", "string", True, True, None),
        Field("description", "string", True, True, None),
    ),
    "decisions": (
        Field("id", "string", True, False, None),
        Field("step", "string", True, False, None),
        Field("decision", "string", True, True, None),
        Field("alternatives", "string", True, True, None),
        Field("rationale", "string", True, True, None),
        Field("source", "string", True, False, vocab.DEC_SOURCES),
    ),
    "transitions": (
        Field("id", "string", True, True, None),
        Field("from", "string", True, False, None),
        Field("event", "string", True, False, None),
        Field("guard", "string", True, False, None),
        Field("to", "string", True, False, None),
        Field("action", "string", True, True, None),
        Field("valid", "boolean", True, False, None),
    ),
    "condition_stubs": (
        Field("id", "string", True, True, None),
        Field("name", "string", True, True, None),
        Field("values", "array", True, False, None),
    ),
    "action_stubs": (
        Field("id", "string", True, True, None),
        Field("name", "string", True, True, None),
    ),
    "rules": (
        Field("id", "string", True, True, None),
        Field("conditions", "object", True, False, None),
        Field("actions", "object", True, False, None),
        Field("infeasible_reason", "string", True, False, None),
        Field("merged_note", "string", True, False, None),
    ),
    "tree_node": (
        Field("id", "string", True, True, None),
        Field("label", "string", True, False, None),
        Field("children", "array", True, False, None),
    ),
    "equiv_classes": (
        Field("id", "string", True, True, None),
        Field("stage", "string", True, False, vocab.EQUIV_STAGES),
        Field("group", "string", True, False, None),
        Field("kind", "string", True, False, vocab.EQUIV_KINDS),
        Field("condition", "string", True, False, None),
    ),
    "parameters": (
        Field("id", "string", True, True, None),
        Field("name", "string", True, True, None),
        Field("values", "array", True, False, None),
    ),
    "constraints": (
        Field("id", "string", True, True, None),
        Field("forbid", "object", True, False, None),
        Field("reason", "string", True, False, None),
    ),
    "boundary_classes": (
        Field("id", "string", True, True, None),
        Field("name", "string", True, False, None),
        Field("min", "number", True, False, None),
        Field("max", "number", True, False, None),
        Field("step", "number", True, False, None),
        Field("param", "string", True, True, None),
    ),
    "boundaries": (
        Field("id", "string", True, True, None),
        Field("class_id", "string", True, False, None),
        Field("side", "string", True, False, vocab.BOUNDARY_SIDES),
        Field("value", "number", True, False, None),
    ),
    "actors": (
        Field("id", "string", True, True, None),
        Field("name", "string", True, False, None),
    ),
    "steps": (
        Field("id", "string", True, True, None),
        Field("actor", "string", True, False, None),
        Field("action", "string", True, False, None),
    ),
    "scenarios": (
        Field("id", "string", True, True, None),
        Field("kind", "string", True, False, vocab.SCENARIO_KINDS),
        Field("title", "string", True, False, None),
        Field("step_ids", "array", True, False, None),
    ),
}

# 数组元素要求为 string 的字段名（按字段表共 15 处，涵盖同名字段的所有出现）。
_STRING_ARRAY_FIELDS = frozenset((
    "states",
    "events",
    "values",
    "step_ids",
    "tm_refs",
    "element_ids",
    "data_refs",
    "env_refs",
    "pre_tc_refs",
    "tc_refs",
    "ordered_tc_refs",
    "pre_tp_refs",
))

# 7 类内部引用数组字段名 → 元素必须全串匹配的编号前缀（B28 形制扩展）。
# trace_refs 指向测试依据而非内部编号，不在此列。
REF_ARRAY_ELEMENT_PREFIX = {
    "tm_refs": vocab.PREFIX_TM,
    "pre_tc_refs": vocab.PREFIX_TC,
    "tc_refs": vocab.PREFIX_TC,
    "ordered_tc_refs": vocab.PREFIX_TC,
    "pre_tp_refs": vocab.PREFIX_TP,
    "data_refs": vocab.PREFIX_DATA,
    "env_refs": vocab.PREFIX_ENV,
}

_REF_ARRAY_ELEMENT_PATTERNS = {
    field_name: re.compile("^" + re.escape(prefix) + r"[1-9]\d*$")
    for field_name, prefix in REF_ARRAY_ELEMENT_PREFIX.items()
}

# 八个条目数组的扫描顺序与 id 前缀：models、coverage_items、cases、procedures、
# data_items、environment_items、user_decisions、model_decisions。
_ENTRY_ARRAYS = (
    (loader.FILE_MODEL, "models", vocab.PREFIX_TM),
    (loader.FILE_CASE, "coverage_items", vocab.PREFIX_TCOV),
    (loader.FILE_CASE, "cases", vocab.PREFIX_TC),
    (loader.FILE_PROC, "procedures", vocab.PREFIX_TP),
    (loader.FILE_DATA, "data_items", vocab.PREFIX_DATA),
    (loader.FILE_ENV, "environment_items", vocab.PREFIX_ENV),
    (loader.FILE_DECISION, "user_decisions", vocab.PREFIX_DEC),
    (loader.FILE_DECISION, "model_decisions", vocab.PREFIX_DEC),
)

# B7 只覆盖的六类条目数组（不含两个 DEC 数组）。
_NAME_ARRAYS = tuple(
    (file_name, array_name)
    for file_name, array_name, prefix in _ENTRY_ARRAYS
    if prefix != vocab.PREFIX_DEC
)

_ID_PATTERNS = {
    prefix: re.compile("^" + re.escape(prefix) + r"[1-9]\d*$")
    for prefix in (
        vocab.PREFIX_TM,
        vocab.PREFIX_TCOV,
        vocab.PREFIX_TC,
        vocab.PREFIX_TP,
        vocab.PREFIX_DATA,
        vocab.PREFIX_ENV,
        vocab.PREFIX_DEC,
    )
}

_DEC_NUMBER_RE = re.compile(
    "^" + re.escape(vocab.PREFIX_DEC) + r"([1-9]\d*)$"
)

# 各形态下需递归检查的对象数组字段 → OBJECT_FIELDS 规格名。
_FORM_OBJECT_ARRAYS = {
    _FORM_STATE: {"transitions": "transitions"},
    _FORM_TABLE: {
        "condition_stubs": "condition_stubs",
        "action_stubs": "action_stubs",
        "rules": "rules",
    },
    _FORM_EQUIV: {"classes": "equiv_classes"},
    _FORM_COMBO: {
        "parameters": "parameters",
        "constraints": "constraints",
    },
    _FORM_BOUNDARY: {
        "classes": "boundary_classes",
        "boundaries": "boundaries",
    },
    _FORM_SCENARIO: {
        "actors": "actors",
        "steps": "steps",
        "scenarios": "scenarios",
    },
}


def _type_ok(value: Any, expected: str) -> bool:
    """按类型判定表检查 JSON 值；布尔不算数字。"""
    if expected == "string":
        return isinstance(value, str)
    if expected == "number":
        return isinstance(value, (int, float)) and not isinstance(value, bool)
    if expected == "boolean":
        return isinstance(value, bool)
    if expected == "array":
        return isinstance(value, list)
    if expected == "object":
        return isinstance(value, dict)
    return False


def _entry_id(item: dict[str, Any]) -> str:
    """条目对象的 entry_id：字符串 id 或空串。"""
    value = item.get("id")
    return value if isinstance(value, str) else ""


def _check_object(
    obj: dict[str, Any],
    path: str,
    fields: tuple[Field, ...],
    file_name: str,
    entry_id: str,
    rep: report.Report,
    hooks: Optional[dict[str, Callable[[Any, str], None]]] = None,
    skip_required: tuple[str, ...] = (),
) -> None:
    """通用对象检查：B2 未知字段 → B3 必填缺失 → 逐字段 B4/B8/B9 与钩子。"""
    allowed = {field.name for field in fields}
    for key in obj.keys():
        if key not in allowed:
            rep.err(
                file_name,
                entry_id,
                f"{path}.{key}",
                vocab.RULE_UNKNOWN_FIELD,
                f"未知字段「{key}」",
            )
    for field in fields:
        if field.required and field.name not in obj:
            if field.name in skip_required:
                continue
            rep.err(
                file_name,
                entry_id,
                f"{path}.{field.name}",
                vocab.RULE_MISSING_FIELD,
                f"缺少必填字段「{field.name}」",
            )
    field_hooks = hooks or {}
    # 带专属钩子的枚举字段（risk_level 归 B10、strength 归 B12）由钩子报错，
    # 通用 B9 跳过，避免重复报告。
    for field in fields:
        if field.name not in obj:
            continue
        value = obj[field.name]
        field_path = f"{path}.{field.name}"
        if not _type_ok(value, field.type):
            rep.err(
                file_name,
                entry_id,
                field_path,
                vocab.RULE_TYPE,
                f"期望 {field.type}，实际 {_shared.type_name(value)}",
            )
            continue
        if field.type == "string":
            if field.non_empty and value.strip() == "":
                rep.err(
                    file_name,
                    entry_id,
                    field_path,
                    vocab.RULE_EMPTY_TEXT,
                    f"{field.name} 不能为空",
                )
            elif (
                field.enum is not None
                and field.name not in field_hooks
                and value not in field.enum
            ):
                rep.err(
                    file_name,
                    entry_id,
                    field_path,
                    vocab.RULE_ENUM,
                    f"{field.name} 的值「{value}」不合法，只能是："
                    + "、".join(field.enum),
                )
        elif field.type == "array" and field.name in _STRING_ARRAY_FIELDS:
            ref_pattern = _REF_ARRAY_ELEMENT_PATTERNS.get(field.name)
            ref_prefix = REF_ARRAY_ELEMENT_PREFIX.get(field.name, "")
            for index, item in enumerate(value):
                if not isinstance(item, str):
                    rep.err(
                        file_name,
                        entry_id,
                        f"{field_path}[{index}]",
                        vocab.RULE_TYPE,
                        f"期望 string，实际 {_shared.type_name(item)}",
                    )
                elif ref_pattern is not None and not ref_pattern.fullmatch(item):
                    rep.err(
                        file_name,
                        entry_id,
                        f"{field_path}[{index}]",
                        vocab.RULE_ID_FORMAT,
                        f"{field.name} 元素「{item}」不是合法纯编号："
                        f"应匹配 ^{ref_prefix}[1-9]\\d*$"
                        f"（即 {ref_prefix}<正整数>，纯编号不含动作或说明文本；"
                        f"{ref_prefix} 数组里不能写准备动作，动作写在 "
                        "startup 或 preconditions）",
                    )
        hook = field_hooks.get(field.name)
        if hook is not None:
            hook(value, field_path)


def _check_id_format(
    file_name: str,
    array_name: str,
    index: int,
    item: dict[str, Any],
    prefix: str,
    rep: report.Report,
) -> None:
    """B28：八个条目数组元素的字符串 id 须全串匹配「<前缀><正整数>」。"""
    value = item.get("id")
    if not isinstance(value, str):
        return
    if _ID_PATTERNS[prefix].fullmatch(value):
        return
    rep.err(
        file_name,
        value,
        f"{array_name}[{index}].id",
        vocab.RULE_ID_FORMAT,
        f"id「{value}」不符合「{prefix}<正整数>」的形制",
    )


def _check_tree(
    node: Any,
    path: str,
    file_name: str,
    entry_id: str,
    rep: report.Report,
) -> None:
    """分类树节点递归检查（B2/B3/B4/B8 及 children 元素）。"""
    if not isinstance(node, dict):
        rep.err(
            file_name,
            entry_id,
            path,
            vocab.RULE_TYPE,
            f"期望 object，实际 {_shared.type_name(node)}",
        )
        return
    _check_object(
        node, path, OBJECT_FIELDS["tree_node"], file_name, entry_id, rep
    )
    children = node.get("children")
    if isinstance(children, list):
        for index, child in enumerate(children):
            _check_tree(
                child,
                f"{path}.children[{index}]",
                file_name,
                entry_id,
                rep,
            )


def _check_nested_objects(
    items: list[Any],
    path: str,
    spec_name: str,
    file_name: str,
    entry_id: str,
    rep: report.Report,
) -> None:
    """检查对象数组：元素非对象报 B4，对象按 OBJECT_FIELDS[spec_name] 检查。"""
    fields = OBJECT_FIELDS[spec_name]
    for index, item in enumerate(items):
        item_path = f"{path}[{index}]"
        if not isinstance(item, dict):
            rep.err(
                file_name,
                entry_id,
                item_path,
                vocab.RULE_TYPE,
                f"期望 object，实际 {_shared.type_name(item)}",
            )
            continue
        _check_object(item, item_path, fields, file_name, entry_id, rep)


def _check_model_strategy(
    strategy: dict[str, Any],
    path: str,
    form: Optional[str],
    valid_form: bool,
    file_name: str,
    entry_id: str,
    rep: report.Report,
) -> None:
    """检查 models[].strategy 及其 B11/B12 专属规则。"""
    _check_object(
        strategy,
        path,
        OBJECT_FIELDS["strategy"],
        file_name,
        entry_id,
        rep,
    )
    techniques = strategy.get("techniques")
    if isinstance(techniques, list):
        if len(techniques) != 1:
            rep.err(
                file_name,
                entry_id,
                f"{path}.techniques",
                vocab.RULE_STRATEGY_TECH,
                "strategy.techniques 必须是恰好一个技术全称的单元素数组",
            )
        else:
            only = techniques[0]
            if not isinstance(only, str):
                rep.err(
                    file_name,
                    entry_id,
                    f"{path}.techniques[0]",
                    vocab.RULE_TYPE,
                    f"期望 string，实际 {_shared.type_name(only)}",
                )
            elif valid_form and only != vocab.TECHNIQUE_BY_FORM[form]:
                rep.err(
                    file_name,
                    entry_id,
                    f"{path}.techniques",
                    vocab.RULE_STRATEGY_TECH,
                    f"strategy.techniques 应为「{vocab.TECHNIQUE_BY_FORM[form]}」，"
                    f"实际是「{only}」",
                )
    if not valid_form:
        return
    variant = strategy.get("variant")
    if not isinstance(variant, str):
        return
    if form == _FORM_STATE:
        if vocab.STATE_VARIANT_RE.fullmatch(variant) is None:
            rep.err(
                file_name,
                entry_id,
                f"{path}.variant",
                vocab.RULE_VARIANT,
                f"{_FORM_STATE}模型的 strategy.variant 要写成 "
                "全状态、全转移、0-switch 或 <N>-switch（如 1-switch）",
            )
    elif form == _FORM_TREE:
        if variant not in vocab.TREE_VARIANTS:
            rep.err(
                file_name,
                entry_id,
                f"{path}.variant",
                vocab.RULE_VARIANT,
                "strategy.variant 只能是：" + "、".join(vocab.TREE_VARIANTS),
            )
    else:
        if variant != "":
            rep.err(
                file_name,
                entry_id,
                f"{path}.variant",
                vocab.RULE_VARIANT,
                f'{form}模型的 strategy.variant 必须是空串 ""',
            )


def _enum_hook(
    file_name: str,
    entry_id: str,
    rep: report.Report,
    rule: str,
    field_name: str,
    allowed: tuple[str, ...],
) -> Callable[[Any, str], None]:
    """B10/B12 专属枚举钩子：值不在允许集合时报对应规则。"""

    def hook(value: Any, field_path: str) -> None:
        if value not in allowed:
            rep.err(
                file_name,
                entry_id,
                field_path,
                rule,
                f"{field_name} 只能是：" + "、".join(allowed),
            )

    return hook


def _form_object_hooks(
    form: str,
    file_name: str,
    entry_id: str,
    rep: report.Report,
) -> dict[str, Callable[[Any, str], None]]:
    """按形态返回对象数组字段的递归检查钩子。"""
    hooks: dict[str, Callable[[Any, str], None]] = {}
    for field_name, spec_name in _FORM_OBJECT_ARRAYS.get(form, {}).items():

        def object_hook(
            value: Any, path: str, _spec: str = spec_name
        ) -> None:
            _check_nested_objects(
                value, path, _spec, file_name, entry_id, rep
            )

        hooks[field_name] = object_hook
    if form == _FORM_TREE:

        def tree_hook(value: Any, path: str) -> None:
            _check_tree(value, path, file_name, entry_id, rep)

        hooks["tree"] = tree_hook
    return hooks


def _check_models(
    file_name: str, items: list[Any], rep: report.Report
) -> None:
    """检查 models[]：公共字段 + 按 model_form 追加字段与专属规则。"""
    for index, item in enumerate(items):
        path = f"models[{index}]"
        if not isinstance(item, dict):
            rep.err(
                file_name,
                "",
                path,
                vocab.RULE_TYPE,
                f"期望 object，实际 {_shared.type_name(item)}",
            )
            continue
        entry_id = _entry_id(item)
        form = item.get("model_form")
        valid_form = isinstance(form, str) and form in vocab.MODEL_FORMS
        fields = MODEL_COMMON_FIELDS + (
            MODEL_FORM_FIELDS[form] if valid_form else ()
        )
        hooks: dict[str, Callable[[Any, str], None]] = {}

        def strategy_hook(
            value: Any,
            field_path: str,
            _form: Optional[str] = form,
            _valid: bool = valid_form,
        ) -> None:
            _check_model_strategy(
                value, field_path, _form, _valid, file_name, entry_id, rep
            )

        hooks["strategy"] = strategy_hook
        if valid_form:
            if form in vocab.RISK_FORMS:
                hooks["risk_level"] = _enum_hook(
                    file_name,
                    entry_id,
                    rep,
                    vocab.RULE_RISK_LEVEL,
                    "risk_level",
                    vocab.RISK_LEVELS,
                )
            if form == _FORM_COMBO:
                hooks["strength"] = _enum_hook(
                    file_name,
                    entry_id,
                    rep,
                    vocab.RULE_VARIANT,
                    "strength",
                    vocab.STRENGTHS,
                )
            hooks.update(
                _form_object_hooks(form, file_name, entry_id, rep)
            )
        skip_required = (
            ("risk_level",) if form in vocab.RISK_FORMS else ()
        )
        _check_object(
            item,
            path,
            fields,
            file_name,
            entry_id,
            rep,
            hooks=hooks,
            skip_required=skip_required,
        )
        if form in vocab.RISK_FORMS and "risk_level" not in item:
            rep.err(
                file_name,
                entry_id,
                f"{path}.risk_level",
                vocab.RULE_RISK_LEVEL,
                f"model_form 为「{form}」的模型必须写 risk_level",
            )
        _check_id_format(
            file_name, "models", index, item, vocab.PREFIX_TM, rep
        )


def _check_object_array(
    file_name: str,
    array_name: str,
    items: list[Any],
    spec_name: str,
    prefix: Optional[str],
    rep: report.Report,
) -> None:
    """检查对象数组；prefix 非空表示条目数组（取元素 id 为 entry_id 并查 B28）。"""
    fields = OBJECT_FIELDS[spec_name]
    for index, item in enumerate(items):
        path = f"{array_name}[{index}]"
        if not isinstance(item, dict):
            rep.err(
                file_name,
                "",
                path,
                vocab.RULE_TYPE,
                f"期望 object，实际 {_shared.type_name(item)}",
            )
            continue
        entry_id = _entry_id(item) if prefix is not None else ""
        hooks: dict[str, Callable[[Any, str], None]] = {}
        if spec_name == "coverage_items":

            def trace_refs_hook(
                value: Any, field_path: str, _entry_id_value: str = entry_id
            ) -> None:
                _check_nested_objects(
                    value,
                    field_path,
                    "trace_refs",
                    file_name,
                    _entry_id_value,
                    rep,
                )

            hooks["trace_refs"] = trace_refs_hook
        _check_object(
            item, path, fields, file_name, entry_id, rep, hooks=hooks
        )
        if prefix is not None:
            _check_id_format(
                file_name, array_name, index, item, prefix, rep
            )


def _check_top_level(
    file_name: str, raw: dict[str, Any], rep: report.Report
) -> None:
    allowed = TOP_LEVEL[file_name]
    for key in raw.keys():
        if key not in allowed:
            rep.err(
                file_name,
                "",
                key,
                vocab.RULE_TOP_LEVEL,
                f"顶层有未知字段「{key}」",
            )
    for key in allowed:
        if key not in raw:
            rep.err(
                file_name,
                "",
                key,
                vocab.RULE_TOP_LEVEL,
                f"顶层缺少必填字段「{key}」",
            )
    types = _TOP_LEVEL_TYPES[file_name]
    for key in allowed:
        if key not in raw:
            continue
        value = raw[key]
        expected = types[key]
        if not _type_ok(value, expected):
            rep.err(
                file_name,
                "",
                key,
                vocab.RULE_TYPE,
                f"期望 {expected}，实际 {_shared.type_name(value)}",
            )
            continue
        _dispatch_top_value(file_name, key, value, rep)


def _dispatch_top_value(
    file_name: str, key: str, value: Any, rep: report.Report
) -> None:
    if file_name == loader.FILE_MODEL:
        if key == "models":
            _check_models(file_name, value, rep)
        elif key == "model_trace":
            _check_object_array(
                file_name, "model_trace", value, "model_trace", None, rep
            )
    elif file_name == loader.FILE_CASE:
        if key == "coverage_items":
            _check_object_array(
                file_name,
                "coverage_items",
                value,
                "coverage_items",
                vocab.PREFIX_TCOV,
                rep,
            )
        elif key == "cases":
            _check_object_array(
                file_name,
                "cases",
                value,
                "cases",
                vocab.PREFIX_TC,
                rep,
            )
        elif key == "coverage_map":
            _check_object_array(
                file_name, "coverage_map", value, "coverage_map", None, rep
            )
    elif file_name == loader.FILE_PROC:
        _check_object_array(
            file_name,
            "procedures",
            value,
            "procedures",
            vocab.PREFIX_TP,
            rep,
        )
    elif file_name == loader.FILE_DATA:
        _check_object_array(
            file_name,
            "data_items",
            value,
            "data_items",
            vocab.PREFIX_DATA,
            rep,
        )
    elif file_name == loader.FILE_ENV:
        _check_object_array(
            file_name,
            "environment_items",
            value,
            "environment_items",
            vocab.PREFIX_ENV,
            rep,
        )
    elif file_name == loader.FILE_DECISION:
        if key == "user_decisions":
            _check_object_array(
                file_name,
                "user_decisions",
                value,
                "decisions",
                vocab.PREFIX_DEC,
                rep,
            )
        elif key == "model_decisions":
            _check_object_array(
                file_name,
                "model_decisions",
                value,
                "decisions",
                vocab.PREFIX_DEC,
                rep,
            )


def _iter_entry_records(docs: loader.Docs):
    """按条目来源扫描顺序产出 (id, 文件名, 数组名, 下标)。"""
    for file_name, array_name, _prefix in _ENTRY_ARRAYS:
        raw = docs.raw(file_name)
        if not isinstance(raw, dict):
            continue
        items = raw.get(array_name)
        if not isinstance(items, list):
            continue
        for index, item in enumerate(items):
            if isinstance(item, dict) and isinstance(item.get("id"), str):
                yield item["id"], file_name, array_name, index


def _run_duplicate_ids(docs: loader.Docs, rep: report.Report) -> None:
    """B6：八个条目数组里重复的条目 id，每重复 id 报一条。"""
    occurrences: dict[str, list[tuple[str, str, int]]] = {}
    order: list[str] = []
    for entry_id, file_name, array_name, index in _iter_entry_records(docs):
        if entry_id not in occurrences:
            occurrences[entry_id] = []
            order.append(entry_id)
        occurrences[entry_id].append((file_name, array_name, index))
    for entry_id in order:
        places = occurrences[entry_id]
        if len(places) < 2:
            continue
        file_name, array_name, index = places[1]
        joined = "、".join(
            f"{place_file} {place_array}[{place_index}]"
            for place_file, place_array, place_index in places
        )
        rep.err(
            file_name,
            entry_id,
            f"{array_name}[{index}]",
            vocab.RULE_DUPLICATE_ID,
            f"编号「{entry_id}」被定义了 {len(places)} 次：{joined}",
        )


def _run_english_names(docs: loader.Docs, rep: report.Report) -> None:
    """B7：六类条目的 english_name 形制与同类唯一性。"""
    pattern = vocab.ENGLISH_NAME_RE.pattern
    for file_name, array_name in _NAME_ARRAYS:
        raw = docs.raw(file_name)
        if not isinstance(raw, dict):
            continue
        items = raw.get(array_name)
        if not isinstance(items, list):
            continue
        first_seen: dict[str, int] = {}
        for index, item in enumerate(items):
            if not isinstance(item, dict):
                continue
            name = item.get("english_name")
            if not isinstance(name, str):
                continue
            entry_id = _entry_id(item)
            field = f"{array_name}[{index}].english_name"
            if vocab.ENGLISH_NAME_RE.fullmatch(name) is None:
                rep.err(
                    file_name,
                    entry_id,
                    field,
                    vocab.RULE_ENGLISH_NAME,
                    f"english_name「{name}」不符合 {pattern}",
                )
            if name == "":
                continue
            if name in first_seen:
                rep.err(
                    file_name,
                    entry_id,
                    field,
                    vocab.RULE_ENGLISH_NAME,
                    f"english_name「{name}」在 {array_name} 中重复"
                    f"（首次见于 {array_name}[{first_seen[name]}]）",
                )
            else:
                first_seen[name] = index


def _run_dec_sequence(docs: loader.Docs, rep: report.Report) -> None:
    """B29：user_decisions 与 model_decisions 合起来从 DEC-1 连号。"""
    raw = docs.raw(loader.FILE_DECISION)
    if not isinstance(raw, dict):
        return
    ids: list[str] = []
    for array_name in ("user_decisions", "model_decisions"):
        items = raw.get(array_name)
        if not isinstance(items, list):
            continue
        for item in items:
            if isinstance(item, dict) and isinstance(item.get("id"), str):
                ids.append(item["id"])
    nums: list[int] = []
    for value in ids:
        match = _DEC_NUMBER_RE.fullmatch(value)
        if match is None:
            continue
        number = _shared.parse_int(match.group(1))
        if number is not None:
            nums.append(number)
    count = len(ids)
    if sorted(nums) != list(range(1, count + 1)):
        actual = "、".join(ids) if ids else "无"
        rep.err(
            loader.FILE_DECISION,
            "",
            "user_decisions/model_decisions",
            vocab.RULE_DEC_SEQ,
            "DEC 编号要跨 user_decisions 与 model_decisions 从 DEC-1 起连号："
            f"共 {count} 条，实际编号为 {actual}",
        )


def run(docs: loader.Docs, rep: report.Report) -> None:
    """按 loader.SIX_FILES 顺序检查顶层与对象字段，再做跨条目 B6/B7/B29。"""
    for file_name in loader.SIX_FILES:
        raw = docs.raw(file_name)
        if not isinstance(raw, dict):
            rep.err(
                file_name,
                "",
                "",
                vocab.RULE_TOP_LEVEL,
                "顶层必须是 JSON 对象",
            )
            continue
        _check_top_level(file_name, raw, rep)
    _run_duplicate_ids(docs, rep)
    _run_english_names(docs, rep)
    _run_dec_sequence(docs, rep)
