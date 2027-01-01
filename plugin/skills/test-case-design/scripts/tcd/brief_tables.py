"""判据附件表的共用纯渲染：供全量 prep-review 与复审 prep-rereview 共同复用。

本模块不依赖 prepare 或 rereview；输入为鸭子类型 ctx（具备 models、tcovs、
cases、procs、data、env、user_decs、model_decs、decs、coverage_map、docs 属性）。
"""

import re
from dataclasses import dataclass
from decimal import Decimal, InvalidOperation
from typing import Any, Optional, Sequence

from . import loader, vocab

_WHITESPACE_RE = re.compile(r"\s+")
_SENTENCE_SPLIT_RE = re.compile(r"[。；;\n①-⑩]|\d+[）)]")
_DEC_ID_RE = re.compile("^" + re.escape(vocab.PREFIX_DEC) + r"(\d+)$")
_RISK_DEC_KEYWORDS = (
    "风险",
    "定级",
    "选档",
    "档位",
    "覆盖强度",
    "完全组合",
    "成对",
    "单一选择",
    "基本选择",
    "最小化",
    "最大化",
    "全状态",
    "全转移",
    "0-switch",
)
_G7_CHANGE_WORDS = (
    "写",
    "写入",
    "改写",
    "删",
    "删除",
    "清空",
    "修改",
    "改动",
    "覆盖",
    "移动",
    "重命名",
    "创建",
    "新建",
    "更新",
    "重置",
    "保存",
    "生成",
    "替换",
    "追加",
    "插入",
    "格式化",
    "恢复",
)
_G7_TOKEN_RE = re.compile(r"[A-Za-z0-9._]{4,}")


@dataclass
class BriefContext:
    """六 JSON 的只读索引，字段与 prepare._Context 一致。"""

    docs: loader.Docs
    models: list[Any]
    tcovs: list[Any]
    cases: list[Any]
    procs: list[Any]
    data: list[Any]
    env: list[Any]
    user_decs: list[Any]
    model_decs: list[Any]
    decs: list[Any]
    coverage_map: list[Any]


def _as_dict(value: Any) -> dict[str, Any]:
    return value if isinstance(value, dict) else {}


def _as_list(value: Any) -> list[Any]:
    return value if isinstance(value, list) else []


def _text(value: Any) -> str:
    return value if isinstance(value, str) else ""


def _str_list(value: Any) -> list[str]:
    return [item for item in _as_list(value) if isinstance(item, str)]


def _squash(text: str) -> str:
    """压缩连续空白为一个空格并去首尾。"""
    return _WHITESPACE_RE.sub(" ", text).strip()


def _has_infeasible_reason(value: Any) -> bool:
    """非空串即视为不可行理由（含纯空白）。"""
    text = _text(value)
    if text.strip() == "":
        return text != ""
    return True


def _num_text(value: Any) -> str:
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        return _text(value)
    try:
        return format(Decimal(str(value)), "f")
    except InvalidOperation:
        return str(value)


def _decimal_of(value: Any) -> Optional[Decimal]:
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        return None
    try:
        return Decimal(str(value))
    except InvalidOperation:
        return None


def _id_sort_key(identifier: str) -> tuple[int, int, str]:
    """按 BUILTIN_PREFIXES 前缀顺序、同前缀数字升序；无法解析按字符串兜底。"""
    for index, prefix in enumerate(vocab.BUILTIN_PREFIXES):
        if identifier.startswith(prefix):
            digits = identifier[len(prefix):]
            if digits.isdigit():
                return (index, int(digits), identifier)
            return (index, 1 << 60, identifier)
    return (len(vocab.BUILTIN_PREFIXES), 0, identifier)


def _sorted_ids(identifiers: list[str]) -> list[str]:
    return sorted(set(identifiers), key=_id_sort_key)


def _tail_number(identifier: str) -> int:
    match = re.search(r"(\d+)$", identifier)
    return int(match.group(1)) if match else (1 << 60)


def _find_in_list(
    items: list[Any], identifier: str
) -> Optional[dict[str, Any]]:
    for item in items:
        if isinstance(item, dict) and item.get("id") == identifier:
            return item
    return None


def _find_model(ctx: Any, tm_id: str) -> Optional[dict[str, Any]]:
    return _find_in_list(ctx.models, tm_id)


def _find_case(ctx: Any, tc_id: str) -> Optional[dict[str, Any]]:
    return _find_in_list(ctx.cases, tc_id)


def _tc_to_tcovs(ctx: Any) -> dict[str, list[str]]:
    """TC → 所覆盖 TCOV，按 coverage_map 声明顺序去重保序。"""
    result: dict[str, list[str]] = {}
    for row in ctx.coverage_map:
        row = _as_dict(row)
        tcov = row.get("tcov")
        if not isinstance(tcov, str):
            continue
        for tc_id in _str_list(row.get("tc_refs")):
            bucket = result.setdefault(tc_id, [])
            if tcov not in bucket:
                bucket.append(tcov)
    return result


def _tc_host_tps(
    ctx: Any,
) -> dict[str, list[tuple[str, str, int]]]:
    """TC → [(tp_id, executor, 位次)]，按 procedures 声明顺序与位次。"""
    result: dict[str, list[tuple[str, str, int]]] = {}
    for proc in ctx.procs:
        proc = _as_dict(proc)
        tp_id = _text(proc.get("id"))
        executor = _text(proc.get("executor"))
        for position, tc_id in enumerate(
            _str_list(proc.get("ordered_tc_refs")), start=1
        ):
            result.setdefault(tc_id, []).append((tp_id, executor, position))
    return result


def _common_preconditions(ctx: Any) -> str:
    case_doc = _as_dict(ctx.docs.raw(loader.FILE_CASE))
    return _text(case_doc.get("common_preconditions"))


def build_context(docs: loader.Docs) -> BriefContext:
    """从已加载的六 JSON 建立只读索引；畸形值安全跳过。"""
    model_doc = _as_dict(docs.raw(loader.FILE_MODEL))
    case_doc = _as_dict(docs.raw(loader.FILE_CASE))
    proc_doc = _as_dict(docs.raw(loader.FILE_PROC))
    data_doc = _as_dict(docs.raw(loader.FILE_DATA))
    env_doc = _as_dict(docs.raw(loader.FILE_ENV))
    decision_doc = _as_dict(docs.raw(loader.FILE_DECISION))

    def objects(container: dict[str, Any], key: str) -> list[Any]:
        return [
            item for item in _as_list(container.get(key))
            if isinstance(item, dict)
        ]

    user_decs = objects(decision_doc, "user_decisions")
    model_decs = objects(decision_doc, "model_decisions")
    return BriefContext(
        docs=docs,
        models=objects(model_doc, "models"),
        tcovs=objects(case_doc, "coverage_items"),
        cases=objects(case_doc, "cases"),
        procs=objects(proc_doc, "procedures"),
        data=objects(data_doc, "data_items"),
        env=objects(env_doc, "environment_items"),
        user_decs=user_decs,
        model_decs=model_decs,
        decs=user_decs + model_decs,
        coverage_map=objects(case_doc, "coverage_map"),
    )


def _variant_of(model: Any) -> Optional[str]:
    if not isinstance(model, dict):
        return None
    form = model.get("model_form")
    if not isinstance(form, str) or form not in vocab.MODEL_FORMS:
        return None
    strategy = model.get("strategy")
    if not isinstance(strategy, dict):
        return None
    variant = strategy.get("variant")
    if form == "状态转移":
        if isinstance(variant, str) and vocab.STATE_VARIANT_RE.fullmatch(
            variant
        ):
            return variant
        return None
    if form == "分类树":
        if isinstance(variant, str) and variant in vocab.TREE_VARIANTS:
            return variant
        return None
    if form == "组合":
        if not (isinstance(variant, str) and variant == ""):
            return None
        strength = model.get("strength")
        if isinstance(strength, str) and strength in vocab.STRENGTHS:
            return strength
        return None
    if isinstance(variant, str) and variant == "":
        return ""
    return None


def _boundary_points(boundary: Any, cls: Any, method: str) -> list[str]:
    """用 Decimal(str(x)) 计算边界点值（二值/三值规则），返回字符串列表。"""
    boundary = _as_dict(boundary)
    cls = _as_dict(cls)
    low = _decimal_of(cls.get("min"))
    high = _decimal_of(cls.get("max"))
    step = _decimal_of(cls.get("step"))
    if low is None or high is None or step is None:
        return []
    side = boundary.get("side")
    if side == "lower":
        if method == vocab.BOUNDARY_TERTIARY:
            values = [low - step, low, low + step]
        else:
            values = [low, low - step]
    elif side == "upper":
        if method == vocab.BOUNDARY_TERTIARY:
            values = [high - step, high, high + step]
        else:
            values = [high, high + step]
    else:
        return []
    return [format(value, "f") for value in dict.fromkeys(values)]


def tree_path(
    node: Any, target_id: str
) -> Optional[list[tuple[str, str]]]:
    node = _as_dict(node)
    node_id = node.get("id")
    if not isinstance(node_id, str):
        return None
    label = _text(node.get("label"))
    if node_id == target_id:
        return [(node_id, label)]
    for child in _as_list(node.get("children")):
        sub = tree_path(child, target_id)
        if sub is not None:
            return [(node_id, label)] + sub
    return None


def tree_counts(tree: Any) -> tuple[int, int]:
    """返回 (顶层分类数, 叶节点数)。"""
    tree = _as_dict(tree)
    children = _as_list(tree.get("children"))
    top = len(children)
    leaves = 0
    stack = list(children)
    while stack:
        node = stack.pop()
        if not isinstance(node, dict):
            continue
        sub = _as_list(node.get("children"))
        if sub:
            stack.extend(sub)
        else:
            leaves += 1
    return (top, leaves)


def _tcov_element_ids(tcov: Any, tm_id: str) -> list[str]:
    """TCOV 中 trace_refs 指向 tm_id 的 element_ids（去重保序）。"""
    result: list[str] = []
    for ref in _as_list(_as_dict(tcov).get("trace_refs")):
        ref = _as_dict(ref)
        if _text(ref.get("tm_ref")) != tm_id:
            continue
        for element_id in _str_list(ref.get("element_ids")):
            if element_id not in result:
                result.append(element_id)
    return result


def _combo_forbid_hit(tcov: Any, tm_id: str, forbid: Any) -> bool:
    """TCOV 是否命中组合模型的一条 forbid：元素含 forbid 全部键值对。"""
    tcov = _as_dict(tcov)
    has_ref = any(
        _text(_as_dict(ref).get("tm_ref")) == tm_id
        for ref in _as_list(tcov.get("trace_refs"))
    )
    if not has_ref:
        return False
    forbid_dict = _as_dict(forbid)
    if not forbid_dict:
        return False
    pairs: dict[str, str] = {}
    for element_id in _tcov_element_ids(tcov, tm_id):
        name, sep, value = element_id.partition("=")
        if sep:
            pairs[name] = value
    return all(
        pairs.get(name) == value for name, value in forbid_dict.items()
    )


def decision_chains(ctx: Any) -> dict[str, dict[str, Any]]:
    """订正链与末端表：DEC 编号 → chain/tail/status/tail_entry。"""
    entries: dict[str, dict[str, Any]] = {}
    for dec in ctx.decs:
        dec = _as_dict(dec)
        dec_id = dec.get("id")
        if isinstance(dec_id, str) and dec_id not in entries:
            entries[dec_id] = dec
    edges: dict[str, tuple[int, str]] = {}
    for dec_id, dec in entries.items():
        match = _DEC_ID_RE.match(dec_id)
        if match is None:
            continue
        source_number = int(match.group(1))
        decision = _text(dec.get("decision"))
        target_match = vocab.DEC_CORRECTION_RE.match(decision)
        if target_match is None:
            target_match = vocab.DEC_REVOKE_RE.match(decision)
        if target_match is None:
            continue
        target = vocab.PREFIX_DEC + target_match.group(1)
        kept = edges.get(target)
        if kept is None or source_number > kept[0]:
            edges[target] = (source_number, dec_id)
    result: dict[str, dict[str, Any]] = {}
    for dec_id in sorted(entries, key=_id_sort_key):
        chain = [dec_id]
        visited = {dec_id}
        current = dec_id
        status = "有效末端"
        while True:
            next_edge = edges.get(current)
            if next_edge is None:
                break
            nxt = next_edge[1]
            if nxt in visited:
                status = "检测到环"
                break
            chain.append(nxt)
            visited.add(nxt)
            current = nxt
        tail = chain[-1]
        tail_entry = entries.get(tail)
        if status != "检测到环":
            decision = _text(_as_dict(tail_entry).get("decision"))
            if decision.startswith("撤销 " + vocab.PREFIX_DEC):
                status = "已撤销，不作为有效约定"
        result[dec_id] = {
            "chain": chain,
            "tail": tail,
            "status": status,
            "tail_entry": tail_entry,
        }
    return result


def expand_element(model: Any, element_id: str) -> str:
    """按所属 model_form 与档位展开单个元素 id。"""
    model = _as_dict(model)
    form = model.get("model_form")
    if form == "状态转移":
        if _variant_of(model) == vocab.STATE_VARIANT_ALL:
            return f"状态「{element_id}」"
        transition = _find_in_list(
            _as_list(model.get("transitions")), element_id
        )
        if transition is None:
            return f"{element_id}（未找到转换）"
        guard = _text(transition.get("guard")) or "（空）"
        valid = transition.get("valid")
        if valid is True:
            valid_text = "true"
        elif valid is False:
            valid_text = "false"
        else:
            valid_text = "（非布尔值）"
        return (
            f"{element_id}: from={_text(transition.get('from'))}，"
            f"event={_text(transition.get('event'))}，"
            f"guard={guard}，"
            f"to={_text(transition.get('to'))}，"
            f"action={_text(transition.get('action'))}，"
            f"valid={valid_text}"
        )
    if form == "判定表":
        rule = _find_in_list(_as_list(model.get("rules")), element_id)
        if rule is None:
            return f"{element_id}（未找到规则）"
        condition_stubs = [
            stub for stub in _as_list(model.get("condition_stubs"))
            if isinstance(stub, dict)
        ]
        action_stubs = [
            stub for stub in _as_list(model.get("action_stubs"))
            if isinstance(stub, dict)
        ]
        conditions = _as_dict(rule.get("conditions"))
        actions = _as_dict(rule.get("actions"))
        condition_parts = []
        condition_tuple = []
        for stub in condition_stubs:
            stub_id = _text(stub.get("id"))
            stub_name = _text(stub.get("name"))
            value = conditions.get(stub_id)
            value_text = value if isinstance(value, str) else "（缺）"
            condition_parts.append(f"{stub_id}/{stub_name}={value_text}")
            condition_tuple.append(value_text)
        action_parts = []
        for stub in action_stubs:
            stub_id = _text(stub.get("id"))
            stub_name = _text(stub.get("name"))
            value = actions.get(stub_id)
            value_text = value if isinstance(value, str) else "（缺）"
            action_parts.append(f"{stub_id}/{stub_name}={value_text}")
        reason = _text(rule.get("infeasible_reason")) or "（空）"
        merged = _text(rule.get("merged_note")) or "（空）"
        return (
            f"规则 {element_id}：条件[{'，'.join(condition_parts)}]；"
            f"动作[{'，'.join(action_parts)}]；"
            f"infeasible_reason={reason}；"
            f"merged_note={merged}；"
            f"条件元组=({', '.join(condition_tuple)})"
        )
    if form == "分类树":
        path = tree_path(model.get("tree"), element_id)
        if path is None:
            return f"{element_id}（未找到节点）"
        return " > ".join(f"{nid}({label})" for nid, label in path)
    if form == "等价类":
        cls = _find_in_list(_as_list(model.get("classes")), element_id)
        if cls is None:
            return f"{element_id}（未找到等价类）"
        return (
            f"{element_id}（{_text(cls.get('kind'))}／"
            f"{_text(cls.get('stage'))}／{_text(cls.get('group'))}）："
            f"{_text(cls.get('condition'))}"
        )
    if form == "组合":
        return element_id
    if form == "边界值":
        boundary = _find_in_list(
            _as_list(model.get("boundaries")), element_id
        )
        if boundary is None:
            return f"{element_id}（未找到边界）"
        class_id = _text(boundary.get("class_id"))
        cls = _find_in_list(_as_list(model.get("classes")), class_id)
        cls_dict = _as_dict(cls)
        method = _text(model.get("boundary_method"))
        points = _boundary_points(boundary, cls_dict, method)
        point_text = ", ".join(points) if points else vocab.EMPTY_LIST_MARK
        return (
            f"{element_id}：param={_text(cls_dict.get('param'))}，"
            f"class={class_id}/{_text(cls_dict.get('name'))}，"
            f"range=[{_num_text(cls_dict.get('min'))}, "
            f"{_num_text(cls_dict.get('max'))}]，"
            f"step={_num_text(cls_dict.get('step'))}，"
            f"side={_text(boundary.get('side'))}，"
            f"value={_num_text(boundary.get('value'))}；"
            f"点值集={{{point_text}}}"
        )
    if form == "场景":
        scenario = _find_in_list(
            _as_list(model.get("scenarios")), element_id
        )
        if scenario is None:
            return f"{element_id}（未找到场景）"
        actors: dict[str, str] = {}
        for actor in _as_list(model.get("actors")):
            if isinstance(actor, dict) and isinstance(actor.get("id"), str):
                actors[actor["id"]] = _text(actor.get("name"))
        steps: dict[str, dict[str, Any]] = {}
        for step in _as_list(model.get("steps")):
            if isinstance(step, dict) and isinstance(step.get("id"), str):
                steps[step["id"]] = step
        step_texts: list[str] = []
        for step_id in _str_list(scenario.get("step_ids")):
            step = steps.get(step_id)
            if step is None:
                step_texts.append(f"{step_id}（未找到步骤）")
                continue
            actor_id = _text(step.get("actor"))
            actor_text = actors.get(actor_id) or actor_id
            step_texts.append(
                f"{step_id}｜{actor_text}：{_text(step.get('action'))}"
            )
        return (
            f"{element_id}（{_text(scenario.get('kind'))}）："
            f"{_text(scenario.get('title'))}；步骤："
            + ("；".join(step_texts) if step_texts else vocab.EMPTY_LIST_MARK)
        )
    return f"{element_id}（未知形态）"


def expand_elements(model: Any, element_ids: list[str]) -> str:
    form = _text(_as_dict(model).get("model_form"))
    expanded = [
        expand_element(model, element_id) for element_id in element_ids
    ]
    if form == "状态转移" and _variant_of(model) != vocab.STATE_VARIANT_ALL:
        return " → ".join(expanded)
    return "、".join(expanded)


def expand_tcov(ctx: Any, tcov: Any) -> list[str]:
    """展开一条 TCOV：头行、infeasible_reason、trace_refs 与 target_value。"""
    tcov = _as_dict(tcov)
    tcov_id = _text(tcov.get("id"))
    lines = [
        f"{tcov_id}｜{_text(tcov.get('technique'))}｜"
        f"{_text(tcov.get('variant'))}｜{_text(tcov.get('description'))}"
    ]
    reason = _text(tcov.get("infeasible_reason"))
    if _has_infeasible_reason(tcov.get("infeasible_reason")):
        lines.append(f"infeasible_reason：{reason}")
    for ref in _as_list(tcov.get("trace_refs")):
        ref = _as_dict(ref)
        tm_ref = _text(ref.get("tm_ref"))
        element_ids = _str_list(ref.get("element_ids"))
        ids_text = (
            "、".join(element_ids) if element_ids else vocab.EMPTY_LIST_MARK
        )
        model = _find_model(ctx, tm_ref)
        if model is None:
            lines.append(f"trace_ref：{tm_ref}（缺失） → {ids_text}")
            continue
        expanded = expand_elements(model, element_ids) or vocab.EMPTY_LIST_MARK
        lines.append(f"trace_ref：{tm_ref} → {ids_text}：{expanded}")
    target = tcov.get("target_value")
    if target is not None and not isinstance(target, bool):
        lines.append(f"target_value={_num_text(target)}")
    return lines


def model_structure_summary(model: dict[str, Any], form: Any) -> str:
    if form == "状态转移":
        states = _str_list(model.get("states"))
        events = _str_list(model.get("events"))
        transitions = _as_list(model.get("transitions"))
        return (
            f"states=[{'、'.join(states)}]；events=[{'、'.join(events)}]；"
            f"transitions={len(transitions)} 条"
        )
    if form == "判定表":
        condition_stubs = _as_list(model.get("condition_stubs"))
        action_stubs = _as_list(model.get("action_stubs"))
        rules = _as_list(model.get("rules"))
        return (
            f"condition_stubs={len(condition_stubs)} 个；"
            f"action_stubs={len(action_stubs)} 个；rules={len(rules)} 条"
        )
    if form == "分类树":
        top, leaves = tree_counts(model.get("tree"))
        return f"顶层分类={top} 个；叶={leaves} 个"
    if form == "等价类":
        return f"classes={len(_as_list(model.get('classes')))} 个"
    if form == "组合":
        parameter_parts = []
        for param in _as_list(model.get("parameters")):
            param = _as_dict(param)
            values = _str_list(param.get("values"))
            parameter_parts.append(
                f"{_text(param.get('name'))}=[{'、'.join(values)}]"
            )
        parameters_text = "；".join(parameter_parts) or vocab.EMPTY_LIST_MARK
        constraints = _as_list(model.get("constraints"))
        base_values = model.get("base_values")
        if isinstance(base_values, dict) and base_values:
            base_parts = [
                f"{key}={_text(value)}" for key, value in base_values.items()
            ]
            base_text = "、".join(base_parts)
        else:
            base_text = vocab.EMPTY_LIST_MARK
        return (
            f"strength={_text(model.get('strength')) or vocab.EMPTY_LIST_MARK}；"
            f"parameters={parameters_text}；constraints={len(constraints)} 条；"
            f"base_values={base_text}"
        )
    if form == "边界值":
        class_parts = []
        for cls in _as_list(model.get("classes")):
            cls = _as_dict(cls)
            class_parts.append(
                f"{_text(cls.get('name'))}"
                f"[{_num_text(cls.get('min'))}, {_num_text(cls.get('max'))}]"
                f" step={_num_text(cls.get('step'))}"
                f" param={_text(cls.get('param'))}"
            )
        classes_text = "；".join(class_parts) or vocab.EMPTY_LIST_MARK
        boundaries = _as_list(model.get("boundaries"))
        method_text = (
            _text(model.get("boundary_method")) or vocab.EMPTY_LIST_MARK
        )
        return (
            f"boundary_method={method_text}；"
            f"classes={classes_text}；boundaries={len(boundaries)} 个"
        )
    if form == "场景":
        return (
            f"actors={len(_as_list(model.get('actors')))} 个；"
            f"steps={len(_as_list(model.get('steps')))} 个；"
            f"scenarios={len(_as_list(model.get('scenarios')))} 个"
        )
    return vocab.EMPTY_LIST_MARK


def model_summary_lines(model: Any) -> list[str]:
    model = _as_dict(model)
    tm_id = _text(model.get("id"))
    form = _text(model.get("model_form"))
    variant = _variant_of(model)
    if variant is None:
        variant_text = "无法判定"
    elif variant == "":
        variant_text = "无"
    else:
        variant_text = variant
    risk = model.get("risk_level")
    risk_text = risk if isinstance(risk, str) and risk != "" else "无"
    lines = [
        f"{tm_id}｜{form}｜档位 {variant_text}｜risk_level {risk_text}｜"
        f"goal {_text(model.get('goal'))}"
    ]
    strategy = _as_dict(model.get("strategy"))
    techniques = _str_list(strategy.get("techniques"))
    note = _text(strategy.get("note"))
    lines.append(
        f"strategy.techniques："
        f"{'、'.join(techniques) if techniques else vocab.EMPTY_LIST_MARK}；"
        f"strategy.note：{note if note else '（空）'}"
    )
    lines.append("结构摘要：" + model_structure_summary(model, form))
    return lines


def expand_models(ctx: Any) -> list[str]:
    """模型摘要 + 全部 TCOV 展开，供共享材料与附件复用。"""
    lines: list[str] = []
    for model in ctx.models:
        lines.extend(model_summary_lines(model))
    for tcov in ctx.tcovs:
        lines.extend(expand_tcov(ctx, tcov))
    return lines


def _list_text(items: list[str]) -> str:
    return "、".join(items) if items else vocab.EMPTY_LIST_MARK


def _value_text(value: str) -> str:
    return value if value != "" else "（空）"


def _sentences(text: str) -> list[str]:
    """按句号、分号、换行、圈码与序号切分句，去空串并去首尾空白。"""
    if not text:
        return []
    return [
        part.strip()
        for part in _SENTENCE_SPLIT_RE.split(text)
        if part.strip()
    ]


def _clauses_for_ref(text: str, prefix: str, number: int) -> list[str]:
    """按分句规则取含该编号（含区间展开）的原分句。"""
    return [
        sentence
        for sentence in _sentences(text)
        if number in loader.ref_numbers(sentence, prefix)
    ]


def _is_risk_dec(dec: Any) -> bool:
    dec = _as_dict(dec)
    if _text(dec.get("step")) == "第 0 步":
        return True
    decision = _text(dec.get("decision"))
    if any(word in decision for word in _RISK_DEC_KEYWORDS):
        return True
    return vocab.N_SWITCH_TEXT_RE.search(decision) is not None


def _model_forms_of_tcov(ctx: Any, tcov: Any) -> list[str]:
    forms: list[str] = []
    for ref in _as_list(_as_dict(tcov).get("trace_refs")):
        tm_ref = _text(_as_dict(ref).get("tm_ref"))
        form = _text(_as_dict(_find_model(ctx, tm_ref)).get("model_form"))
        if form and form not in forms:
            forms.append(form)
    return forms


def risk_dec_tail_section(ctx: Any) -> list[str]:
    """选档 DEC 订正链末端文本小节（不含前导空行）。"""
    lines = ["### 风险定级与选档 DEC（订正链末端）", ""]
    chains = decision_chains(ctx)
    tail_entries: list[dict[str, Any]] = []
    for dec_id in sorted(chains, key=_id_sort_key):
        info = chains[dec_id]
        if info["tail"] != dec_id or info["status"] != "有效末端":
            continue
        tail_entry = info["tail_entry"]
        if _is_risk_dec(tail_entry):
            tail_entries.append(_as_dict(tail_entry))
    if tail_entries:
        for dec in tail_entries:
            lines.append(
                f"{_text(dec.get('id'))}｜"
                f"{_squash(_text(dec.get('step')))}｜"
                f"{_squash(_text(dec.get('source')))}｜"
                f"{_squash(_text(dec.get('decision')))}｜"
                f"{_squash(_text(dec.get('rationale')))}"
            )
    else:
        lines.append(vocab.EMPTY_LIST_MARK)
    lines.append("定级与选档理由核对用；DEC 纯文字与字段一致性归 8.1")
    return lines


def model_trace_expand_section(ctx: Any) -> list[str]:
    """模型元素与 trace_refs 展开对照小节（全量）。"""
    lines = ["### 模型元素与 trace_refs 对照", ""]
    expansion = expand_models(ctx)
    lines.extend(expansion if expansion else [vocab.EMPTY_LIST_MARK])
    return lines


def risk_variant_table_section(ctx: Any) -> list[str]:
    """有档位模型选档对照表小节（不含前导空行）。"""
    lines = ["### 有档位模型选档对照表", ""]
    risk_models = [
        _as_dict(model)
        for model in ctx.models
        if _as_dict(model).get("model_form") in vocab.RISK_FORMS
    ]
    if risk_models:
        for model in risk_models:
            tm_id = _text(model.get("id"))
            variant = _variant_of(model)
            if variant is None:
                variant_text = "无法判定"
            elif variant == "":
                variant_text = "无"
            else:
                variant_text = variant
            feasible_count = 0
            seen_tcovs: set[str] = set()
            for tcov in ctx.tcovs:
                tcov = _as_dict(tcov)
                tcov_id = _text(tcov.get("id"))
                if tcov_id in seen_tcovs:
                    continue
                if _has_infeasible_reason(tcov.get("infeasible_reason")):
                    continue
                if any(
                    _text(_as_dict(ref).get("tm_ref")) == tm_id
                    for ref in _as_list(tcov.get("trace_refs"))
                ):
                    seen_tcovs.add(tcov_id)
                    feasible_count += 1
            lines.append(
                f"{tm_id}｜{_text(model.get('model_form'))}｜"
                f"risk_level="
                f"{_value_text(_text(model.get('risk_level')))}｜"
                f"model_variant_of={variant_text}｜"
                f"可行 TCOV 条数={feasible_count}"
            )
    else:
        lines.append(vocab.EMPTY_LIST_MARK)
    lines.append(f"全方案有档位模型数={len(risk_models)}")
    return lines


def technique_combo_section(ctx: Any) -> list[str]:
    """全方案技术组合结构表小节（不含前导空行）。"""
    lines = ["### 全方案技术组合结构表", ""]
    techniques: list[str] = []
    for model in ctx.models:
        strategy = _as_dict(_as_dict(model).get("strategy"))
        for technique in _str_list(strategy.get("techniques")):
            if technique not in techniques:
                techniques.append(technique)
    techniques_text = (
        "、".join(techniques) if techniques else vocab.EMPTY_LIST_MARK
    )
    lines.append(
        f"strategy.techniques 并集（{len(techniques)} 种）："
        f"{techniques_text}"
    )
    distribution = []
    for form in vocab.MODEL_FORMS:
        count = sum(
            1
            for model in ctx.models
            if _as_dict(model).get("model_form") == form
        )
        distribution.append(f"{form}={count}")
    lines.append("model_form 分布：" + "、".join(distribution))
    if ctx.models:
        for model in ctx.models:
            model = _as_dict(model)
            strategy = _as_dict(model.get("strategy"))
            model_techniques = _str_list(strategy.get("techniques"))
            model_techniques_text = (
                "、".join(model_techniques)
                if model_techniques
                else vocab.EMPTY_LIST_MARK
            )
            note = _squash(_text(strategy.get("note"))) or "（空）"
            lines.append(
                f"{_text(model.get('id'))}｜"
                f"{_text(model.get('model_form'))}｜"
                f"techniques={model_techniques_text}｜"
                f"strategy.note={note}"
            )
    else:
        lines.append(vocab.EMPTY_LIST_MARK)
    connections: list[str] = []
    for tcov in ctx.tcovs:
        tcov = _as_dict(tcov)
        tm_refs: list[str] = []
        for ref in _as_list(tcov.get("trace_refs")):
            tm_ref = _text(_as_dict(ref).get("tm_ref"))
            if tm_ref and tm_ref not in tm_refs:
                tm_refs.append(tm_ref)
        if len(tm_refs) >= 2:
            connections.append(
                f"{_text(tcov.get('id'))}：" + " ↔ ".join(tm_refs)
            )
    lines.append("模型间连接：")
    lines.extend(
        connections if connections else ["（无跨模型 trace 连接）"]
    )
    return lines


def tp_tc_context_section(ctx: Any) -> list[str]:
    """TP 与 TC 汇总上下文小节（含 direct_successors 与 host_tps）。"""
    lines = ["### g7-tp-tc-context", ""]
    host_map = _tc_host_tps(ctx)
    lines.append("TP：")
    if ctx.procs:
        for proc in ctx.procs:
            proc = _as_dict(proc)
            tp_id = _text(proc.get("id"))
            successors = [
                _text(_as_dict(other).get("id"))
                for other in ctx.procs
                if tp_id in _str_list(_as_dict(other).get("pre_tp_refs"))
            ]
            ordered = [
                f"{pos}:{tc_id}"
                for pos, tc_id in enumerate(
                    _str_list(proc.get("ordered_tc_refs")), start=1
                )
            ]
            lines.append(
                f"- {tp_id}｜goal={_text(proc.get('goal'))}｜"
                f"executor={_text(proc.get('executor'))}｜"
                f"change_scope={_text(proc.get('change_scope'))}｜"
                f"startup={_text(proc.get('startup'))}｜"
                f"stop_and_teardown={_text(proc.get('stop_and_teardown'))}｜"
                f"relation={_text(proc.get('relation'))}｜"
                f"pre_tp_refs={_list_text(_str_list(proc.get('pre_tp_refs')))}｜"
                f"direct_successors={_list_text(successors)}｜"
                f"data_refs={_list_text(_str_list(proc.get('data_refs')))}｜"
                f"env_refs={_list_text(_str_list(proc.get('env_refs')))}｜"
                f"ordered_tc_refs={_list_text(ordered)}"
            )
    else:
        lines.append(vocab.EMPTY_LIST_MARK)
    lines.append("")
    lines.append("TC：")
    if ctx.cases:
        for case in ctx.cases:
            case = _as_dict(case)
            tc_id = _text(case.get("id"))
            lines.append(
                f"- {tc_id}｜goal={_text(case.get('goal'))}｜"
                f"preconditions={_text(case.get('preconditions'))}｜"
                f"input={_text(case.get('input'))}｜"
                f"expected={_text(case.get('expected'))}｜"
                f"assertion_layer={_text(case.get('assertion_layer'))}｜"
                f"data_refs={_list_text(_str_list(case.get('data_refs')))}｜"
                f"env_refs={_list_text(_str_list(case.get('env_refs')))}｜"
                f"pre_tc_refs={_list_text(_str_list(case.get('pre_tc_refs')))}｜"
                f"host_tps={_host_tps_text(host_map, tc_id)}"
            )
    else:
        lines.append(vocab.EMPTY_LIST_MARK)
    return lines


def _host_tps_text(
    host_map: dict[str, list[tuple[str, str, int]]], tc_id: str
) -> str:
    rows = host_map.get(tc_id, [])
    if not rows:
        return "无宿主 TP"
    return "；".join(
        f"{tp_id}（executor：{executor}，位次：{pos}）"
        for tp_id, executor, pos in rows
    )


def state_transition_lines(ctx: Any) -> list[str]:
    result: list[str] = []
    tc_to_tcovs = _tc_to_tcovs(ctx)
    tcov_by_id: dict[str, Any] = {}
    for tcov in ctx.tcovs:
        tcov = _as_dict(tcov)
        tcov_id = tcov.get("id")
        if isinstance(tcov_id, str):
            tcov_by_id.setdefault(tcov_id, tcov)
    for case in ctx.cases:
        case = _as_dict(case)
        tc_id = _text(case.get("id"))
        for tcov_id in tc_to_tcovs.get(tc_id, []):
            tcov = tcov_by_id.get(tcov_id)
            if tcov is None:
                continue
            for ref in _as_list(tcov.get("trace_refs")):
                ref = _as_dict(ref)
                tm_id = _text(ref.get("tm_ref"))
                model = _find_model(ctx, tm_id)
                if (
                    model is None
                    or model.get("model_form") != "状态转移"
                ):
                    continue
                for element_id in _str_list(ref.get("element_ids")):
                    transition = _find_in_list(
                        _as_list(model.get("transitions")), element_id
                    )
                    if transition is None:
                        continue
                    transition = _as_dict(transition)
                    result.append(
                        f"- {tc_id}｜{tcov_id}｜{tm_id}｜{element_id}："
                        f"from={_text(transition.get('from'))}，"
                        f"event={_text(transition.get('event'))}，"
                        f"to={_text(transition.get('to'))}｜"
                        f"模型转换参考，非 TC 实际结束状态断言"
                    )
    return result if result else [vocab.EMPTY_LIST_MARK]


def pre_ref_candidates_section(ctx: Any) -> list[str]:
    """前置引用候选分句与同 TP 相邻顺序对小节。"""
    lines = ["### g7-pre-ref-candidates", ""]
    host_map = _tc_host_tps(ctx)
    common = _common_preconditions(ctx)
    lines.append("候选含否定/条件句，必须读原句判断")
    lines.append("")
    lines.append("TC 前置提到候选：")
    if ctx.cases:
        for case in ctx.cases:
            case = _as_dict(case)
            tc_id = _text(case.get("id"))
            known = set(_str_list(case.get("pre_tc_refs")))
            sources: list[tuple[str, str]] = [
                ("preconditions", _text(case.get("preconditions"))),
                ("common_preconditions", common),
            ]
            for tp_id, _executor, _pos in host_map.get(tc_id, []):
                proc = _as_dict(_find_in_list(ctx.procs, tp_id))
                sources.append(
                    (f"{tp_id}.startup", _text(proc.get("startup")))
                )
            entries: list[str] = []
            for source_label, text in sources:
                for number in sorted(
                    loader.ref_numbers(text, vocab.PREFIX_TC)
                ):
                    candidate = vocab.PREFIX_TC + str(number)
                    if candidate in known:
                        continue
                    clauses = _clauses_for_ref(
                        text, vocab.PREFIX_TC, number
                    )
                    clause_text = (
                        "；".join(clauses) if clauses else "（未定位分句）"
                    )
                    entries.append(
                        f"  - 候选 {candidate}｜来源={source_label}｜"
                        f"分句={clause_text}｜候选宿主 TP："
                        f"{_host_tps_text(host_map, candidate)}"
                    )
            lines.append(
                f"{tc_id}（宿主 TP：{_host_tps_text(host_map, tc_id)}）："
            )
            lines.extend(entries if entries else ["  - " + vocab.EMPTY_LIST_MARK])
    else:
        lines.append(vocab.EMPTY_LIST_MARK)
    lines.append("")
    lines.append("同 TP 相邻顺序对：")
    adjacent_lines: list[str] = []
    for proc in ctx.procs:
        proc = _as_dict(proc)
        tp_id = _text(proc.get("id"))
        ordered = _str_list(proc.get("ordered_tc_refs"))
        for index in range(len(ordered) - 1):
            first = ordered[index]
            second = ordered[index + 1]
            first_case = _as_dict(_find_case(ctx, first))
            second_case = _as_dict(_find_case(ctx, second))
            adjacent_lines.append(
                f"- {tp_id}｜相邻对：{first} → {second}｜"
                f"{first}.preconditions="
                f"{_value_text(_text(first_case.get('preconditions')))}｜"
                f"{second}.preconditions="
                f"{_value_text(_text(second_case.get('preconditions')))}"
            )
    lines.extend(
        adjacent_lines if adjacent_lines else [vocab.EMPTY_LIST_MARK]
    )
    lines.append("")
    lines.append("状态转移转换参考：")
    lines.extend(state_transition_lines(ctx))
    return lines


def tp_pair_matrix_section(ctx: Any) -> list[str]:
    """跨 TP 两两组合条件对照小节。"""
    lines = ["### g7-tp-pair-matrix", ""]
    procs = [_as_dict(proc) for proc in ctx.procs]
    host_map = _tc_host_tps(ctx)
    cross_pairs: set[frozenset[str]] = set()
    for case in ctx.cases:
        case = _as_dict(case)
        tc_id = _text(case.get("id"))
        host_tps = [row[0] for row in host_map.get(tc_id, [])]
        for ref in _str_list(case.get("pre_tc_refs")):
            ref_hosts = [row[0] for row in host_map.get(ref, [])]
            for tp_a in host_tps:
                for tp_b in ref_hosts:
                    if tp_a != tp_b:
                        cross_pairs.add(frozenset((tp_a, tp_b)))
    rows: list[str] = []
    for index in range(len(procs)):
        for other_index in range(index + 1, len(procs)):
            first = procs[index]
            second = procs[other_index]
            first_id = _text(first.get("id"))
            second_id = _text(second.get("id"))
            if not first_id or not second_id:
                continue
            first_text = (
                _text(first.get("relation"))
                + "\n"
                + _text(first.get("startup"))
            )
            second_text = (
                _text(second.get("relation"))
                + "\n"
                + _text(second.get("startup"))
            )
            first_pre_tps = set(_str_list(first.get("pre_tp_refs")))
            second_pre_tps = set(_str_list(second.get("pre_tp_refs")))
            shared_data = _sorted_ids(
                list(
                    set(_str_list(first.get("data_refs")))
                    & set(_str_list(second.get("data_refs")))
                )
            )
            shared_env = _sorted_ids(
                list(
                    set(_str_list(first.get("env_refs")))
                    & set(_str_list(second.get("env_refs")))
                )
            )
            conditions: list[str] = []
            if (
                _tail_number(second_id)
                in loader.ref_numbers(first_text, vocab.PREFIX_TP)
                or _tail_number(first_id)
                in loader.ref_numbers(second_text, vocab.PREFIX_TP)
            ):
                conditions.append("①")
            if frozenset((first_id, second_id)) in cross_pairs:
                conditions.append("②")
            if (
                second_id in first_pre_tps
                or first_id in second_pre_tps
            ):
                conditions.append("③")
            if first_pre_tps & second_pre_tps:
                conditions.append("④")
            if shared_data or shared_env:
                conditions.append("⑤")
            if not conditions:
                continue
            rows.append(
                f"- {first_id} ↔ {second_id}｜"
                f"满足条件={'、'.join(conditions)}｜"
                f"{first_id}.relation="
                f"{_squash(_text(first.get('relation')))}｜"
                f"{second_id}.relation="
                f"{_squash(_text(second.get('relation')))}｜"
                f"{first_id}.pre_tp_refs="
                f"{_list_text(_str_list(first.get('pre_tp_refs')))}｜"
                f"{second_id}.pre_tp_refs="
                f"{_list_text(_str_list(second.get('pre_tp_refs')))}｜"
                f"{first_id}.change_scope="
                f"{_squash(_text(first.get('change_scope')))}｜"
                f"{second_id}.change_scope="
                f"{_squash(_text(second.get('change_scope')))}｜"
                f"{first_id}.startup="
                f"{_squash(_text(first.get('startup')))}｜"
                f"{second_id}.startup="
                f"{_squash(_text(second.get('startup')))}｜"
                f"共享 data_refs={_list_text(shared_data)}｜"
                f"共享 env_refs={_list_text(shared_env)}"
            )
    lines.extend(rows if rows else [vocab.EMPTY_LIST_MARK])
    return lines


def data_reset_pairs_section(ctx: Any) -> list[str]:
    """g7-data-reset-pairs 后继对照表小节。"""
    lines = ["### g7-data-reset-pairs", ""]
    procs = [_as_dict(proc) for proc in ctx.procs]
    cases = [_as_dict(case) for case in ctx.cases]
    data_items = [_as_dict(item) for item in ctx.data]
    if not data_items:
        lines.append(vocab.EMPTY_LIST_MARK)
        return lines
    host_map = _tc_host_tps(ctx)
    common = _common_preconditions(ctx)

    def text_only_tcs(data_id: str) -> list[str]:
        result: list[str] = []
        number = _tail_number(data_id)
        for case in cases:
            text = (
                _text(case.get("input"))
                + "\n"
                + _text(case.get("preconditions"))
            )
            if (
                number in loader.ref_numbers(text, vocab.PREFIX_DATA)
                and data_id not in _str_list(case.get("data_refs"))
            ):
                result.append(_text(case.get("id")))
        return result

    def text_only_tps(data_id: str) -> list[str]:
        result: list[str] = []
        number = _tail_number(data_id)
        for proc in procs:
            if (
                number
                in loader.ref_numbers(
                    _text(proc.get("startup")), vocab.PREFIX_DATA
                )
                and data_id not in _str_list(proc.get("data_refs"))
            ):
                result.append(_text(proc.get("id")))
        return result

    for data in data_items:
        data_id = _text(data.get("id"))
        direct = [
            _text(case.get("id"))
            for case in cases
            if data_id in _str_list(case.get("data_refs"))
        ]
        via_parts: list[str] = []
        for proc in procs:
            if data_id in _str_list(proc.get("data_refs")):
                via_parts.append(
                    f"{_text(proc.get('id'))}（"
                    f"{_list_text(_str_list(proc.get('ordered_tc_refs')))}）"
                )
        lines.append(
            f"{data_id}｜description={_text(data.get('description'))}｜"
            f"body={_value_text(_text(data.get('body')))}｜"
            f"reset_requirement={_text(data.get('reset_requirement'))}"
        )
        lines.append(f"  - direct TC：{_list_text(direct)}")
        lines.append(
            "  - via_tp："
            + ("；".join(via_parts) if via_parts else vocab.EMPTY_LIST_MARK)
        )
        lines.append(
            f"  - text_only TC：{_list_text(text_only_tcs(data_id))}"
        )
        lines.append(
            f"  - text_only TP：{_list_text(text_only_tps(data_id))}"
        )

    lines.append("")
    lines.append("按 TP 位次的复位相邻对照：")
    any_row = False
    for data in data_items:
        data_id = _text(data.get("id"))
        direct_tcs = {
            _text(case.get("id"))
            for case in cases
            if data_id in _str_list(case.get("data_refs"))
        }
        via_tp_ids = {
            _text(proc.get("id"))
            for proc in procs
            if data_id in _str_list(proc.get("data_refs"))
        }
        via_tcs: set[str] = set()
        for proc in procs:
            if _text(proc.get("id")) in via_tp_ids:
                via_tcs.update(_str_list(proc.get("ordered_tc_refs")))
        text_tcs = set(text_only_tcs(data_id))
        relevant = direct_tcs | via_tcs | text_tcs
        candidate_tp_ids = set(via_tp_ids)
        for tc_id in direct_tcs | text_tcs:
            for tp_id, _executor, _pos in host_map.get(tc_id, []):
                candidate_tp_ids.add(tp_id)
        reset_requirement = _text(data.get("reset_requirement"))
        for proc in procs:
            proc = _as_dict(proc)
            tp_id = _text(proc.get("id"))
            if tp_id not in candidate_tp_ids:
                continue
            ordered = _str_list(proc.get("ordered_tc_refs"))
            for zero_index, tc_id in enumerate(ordered):
                if tc_id not in relevant:
                    continue
                pos = zero_index + 1
                case = _as_dict(_find_case(ctx, tc_id))
                parts = [
                    f"- {data_id}｜{tp_id}｜位次={pos}｜{tc_id}",
                    f"description={_text(data.get('description'))}",
                    f"body={_value_text(_text(data.get('body')))}",
                    f"reset_requirement={reset_requirement}",
                    f"input={_text(case.get('input'))}",
                    f"preconditions="
                    f"{_value_text(_text(case.get('preconditions')))}",
                    f"expected={_text(case.get('expected'))}",
                ]
                if zero_index + 1 < len(ordered):
                    next_id = ordered[zero_index + 1]
                    next_case = _as_dict(_find_case(ctx, next_id))
                    parts.append(
                        f"紧邻下一条 TC：id={next_id}｜"
                        f"preconditions="
                        f"{_value_text(_text(next_case.get('preconditions')))}｜"
                        f"input={_text(next_case.get('input'))}"
                    )
                else:
                    parts.append("后继：TP 末位")
                    related: list[str] = []
                    for number in sorted(
                        loader.ref_numbers(
                            _text(proc.get("relation")), vocab.PREFIX_TP
                        )
                    ):
                        related_id = vocab.PREFIX_TP + str(number)
                        related_proc = _as_dict(
                            _find_in_list(ctx.procs, related_id)
                        )
                        related_ordered = _str_list(
                            related_proc.get("ordered_tc_refs")
                        )
                        if related_ordered:
                            related.append(
                                f"{related_id} 首条 {related_ordered[0]}"
                            )
                        else:
                            related.append(
                                f"{related_id} 首条 "
                                f"{vocab.EMPTY_LIST_MARK}"
                            )
                    parts.append(
                        "模型待判顺序："
                        + (
                            "；".join(related)
                            if related
                            else vocab.EMPTY_LIST_MARK
                        )
                    )
                parts.append(
                    f"common_preconditions={_value_text(common)}"
                )
                parts.append(
                    f"stop_and_teardown="
                    f"{_text(proc.get('stop_and_teardown'))}"
                )
                combined = (
                    _text(case.get("input"))
                    + "\n"
                    + _text(case.get("preconditions"))
                    + "\n"
                    + _text(case.get("expected"))
                )
                if reset_requirement.strip() == "不需要" and any(
                    word in combined for word in _G7_CHANGE_WORDS
                ):
                    parts.append("text_hint=true")
                lines.append("｜".join(parts))
                any_row = True
    if not any_row:
        lines.append(vocab.EMPTY_LIST_MARK)
    return lines


def _ref_ids(numbers: Any, prefix: str) -> list[str]:
    """把编号数字集合转为带前缀的编号列表，按数字升序。"""
    return [prefix + str(number) for number in sorted(numbers)]


def _ref_ids_in_text(text: str, prefix: str) -> list[str]:
    return _ref_ids(loader.ref_numbers(text, prefix), prefix)


def _ref_numbers_from_ids(
    identifiers: Sequence[str], prefix: str
) -> set[int]:
    """从引用编号列表里取属于指定前缀的数字集合。"""
    numbers: set[int] = set()
    for identifier in identifiers:
        if identifier.startswith(prefix):
            tail = identifier[len(prefix):]
            if tail.isdigit():
                numbers.add(int(tail))
    return numbers


def ref_diff_owner_lines(
    owner_id: str,
    text: str,
    data_refs: Sequence[str],
    env_refs: Sequence[str],
) -> list[str]:
    m_data = loader.ref_numbers(text, vocab.PREFIX_DATA)
    r_data = _ref_numbers_from_ids(data_refs, vocab.PREFIX_DATA)
    m_env = loader.ref_numbers(text, vocab.PREFIX_ENV)
    r_env = _ref_numbers_from_ids(env_refs, vocab.PREFIX_ENV)
    lines = [
        f"- {owner_id}｜"
        f"M_DATA={_list_text(_ref_ids(m_data, vocab.PREFIX_DATA))}｜"
        f"R_DATA={_list_text(_ref_ids(r_data, vocab.PREFIX_DATA))}｜"
        f"M_DATA - R_DATA="
        f"{_list_text(_ref_ids(m_data - r_data, vocab.PREFIX_DATA))}｜"
        f"R_DATA - M_DATA="
        f"{_list_text(_ref_ids(r_data - m_data, vocab.PREFIX_DATA))}｜"
        f"M_ENV={_list_text(_ref_ids(m_env, vocab.PREFIX_ENV))}｜"
        f"R_ENV={_list_text(_ref_ids(r_env, vocab.PREFIX_ENV))}｜"
        f"M_ENV - R_ENV="
        f"{_list_text(_ref_ids(m_env - r_env, vocab.PREFIX_ENV))}｜"
        f"R_ENV - M_ENV="
        f"{_list_text(_ref_ids(r_env - m_env, vocab.PREFIX_ENV))}"
    ]
    for number in sorted(m_data - r_data):
        clauses = _clauses_for_ref(text, vocab.PREFIX_DATA, number)
        lines.append(
            f"  - M_DATA - R_DATA 原分句：{vocab.PREFIX_DATA}{number}｜"
            f"分句={('；'.join(clauses) if clauses else '（未定位分句）')}"
        )
    for number in sorted(m_env - r_env):
        clauses = _clauses_for_ref(text, vocab.PREFIX_ENV, number)
        lines.append(
            f"  - M_ENV - R_ENV 原分句：{vocab.PREFIX_ENV}{number}｜"
            f"分句={('；'.join(clauses) if clauses else '（未定位分句）')}"
        )
    return lines


def token_hits(ctx: Any, text: str) -> list[str]:
    hits: list[str] = []
    for item in ctx.data:
        item = _as_dict(item)
        item_id = _text(item.get("id"))
        seen: set[str] = set()
        for token in _G7_TOKEN_RE.findall(_text(item.get("description"))):
            if token in seen:
                continue
            seen.add(token)
            if token in text:
                hits.append(f"{token} → {item_id}")
    for item in ctx.env:
        item = _as_dict(item)
        item_id = _text(item.get("id"))
        seen = set()
        for token in _G7_TOKEN_RE.findall(_text(item.get("item_name"))):
            if token in seen:
                continue
            seen.add(token)
            if token in text:
                hits.append(f"{token} → {item_id}")
    return hits


def data_env_ref_diff_section(
    ctx: Any,
    warns: Sequence[dict[str, Any]],
    warn_note: Optional[str] = None,
) -> list[str]:
    """g7-data-env-ref-diff 差集表与原分句小节；warn_note 非空时替代空附注行。"""
    lines = ["### g7-data-env-ref-diff", ""]
    tc_texts: list[tuple[str, str]] = []
    lines.append("TC：")
    if ctx.cases:
        for case in ctx.cases:
            case = _as_dict(case)
            tc_id = _text(case.get("id"))
            text = (
                _text(case.get("input"))
                + "\n"
                + _text(case.get("preconditions"))
            )
            tc_texts.append((tc_id, text))
            lines.extend(
                ref_diff_owner_lines(
                    tc_id,
                    text,
                    _str_list(case.get("data_refs")),
                    _str_list(case.get("env_refs")),
                )
            )
    else:
        lines.append(vocab.EMPTY_LIST_MARK)
    lines.append("")
    tp_texts: list[tuple[str, str]] = []
    lines.append("TP：")
    if ctx.procs:
        for proc in ctx.procs:
            proc = _as_dict(proc)
            tp_id = _text(proc.get("id"))
            text = _text(proc.get("startup"))
            tp_texts.append((tp_id, text))
            lines.extend(
                ref_diff_owner_lines(
                    tp_id,
                    text,
                    _str_list(proc.get("data_refs")),
                    _str_list(proc.get("env_refs")),
                )
            )
    else:
        lines.append(vocab.EMPTY_LIST_MARK)
    lines.append("")
    common = _common_preconditions(ctx)
    lines.append(
        "common_preconditions｜来源=common_preconditions｜"
        f"DATA 提及="
        f"{_list_text(_ref_ids_in_text(common, vocab.PREFIX_DATA))}｜"
        f"ENV 提及="
        f"{_list_text(_ref_ids_in_text(common, vocab.PREFIX_ENV))}｜"
        f"TC 提及="
        f"{_list_text(_ref_ids_in_text(common, vocab.PREFIX_TC))}"
    )

    lines.append("")
    lines.append("token 候选（文本未提任何 DATA/ENV 编号的 TC/TP）：")
    token_lines: list[str] = []
    for owner_id, text in tc_texts + tp_texts:
        if (
            loader.ref_numbers(text, vocab.PREFIX_DATA)
            or loader.ref_numbers(text, vocab.PREFIX_ENV)
        ):
            continue
        hits = token_hits(ctx, text)
        token_lines.append(
            f"- {owner_id}｜文本={_squash(text)}｜命中：{_list_text(hits)}"
        )
    lines.extend(token_lines if token_lines else [vocab.EMPTY_LIST_MARK])

    lines.append("")
    lines.append("反向引用清单：")
    reverse_lines: list[str] = []
    cases = [_as_dict(case) for case in ctx.cases]
    procs = [_as_dict(proc) for proc in ctx.procs]
    for data in ctx.data:
        data = _as_dict(data)
        data_id = _text(data.get("id"))
        number = _tail_number(data_id)
        ref_tcs = [
            _text(case.get("id"))
            for case in cases
            if data_id in _str_list(case.get("data_refs"))
        ]
        ref_tps = [
            _text(proc.get("id"))
            for proc in procs
            if data_id in _str_list(proc.get("data_refs"))
        ]
        text_tcs = [
            owner_id for owner_id, text in tc_texts
            if number in loader.ref_numbers(text, vocab.PREFIX_DATA)
        ]
        text_tps = [
            owner_id for owner_id, text in tp_texts
            if number in loader.ref_numbers(text, vocab.PREFIX_DATA)
        ]
        reverse_lines.append(
            f"- {data_id}｜TC refs 引用：{_list_text(ref_tcs)}｜"
            f"TP refs 引用：{_list_text(ref_tps)}｜"
            f"文本提及 TC：{_list_text(text_tcs)}｜"
            f"文本提及 TP：{_list_text(text_tps)}"
        )
    for env in ctx.env:
        env = _as_dict(env)
        env_id = _text(env.get("id"))
        number = _tail_number(env_id)
        ref_tcs = [
            _text(case.get("id"))
            for case in cases
            if env_id in _str_list(case.get("env_refs"))
        ]
        ref_tps = [
            _text(proc.get("id"))
            for proc in procs
            if env_id in _str_list(proc.get("env_refs"))
        ]
        text_tcs = [
            owner_id for owner_id, text in tc_texts
            if number in loader.ref_numbers(text, vocab.PREFIX_ENV)
        ]
        text_tps = [
            owner_id for owner_id, text in tp_texts
            if number in loader.ref_numbers(text, vocab.PREFIX_ENV)
        ]
        reverse_lines.append(
            f"- {env_id}｜TC refs 引用：{_list_text(ref_tcs)}｜"
            f"TP refs 引用：{_list_text(ref_tps)}｜"
            f"文本提及 TC：{_list_text(text_tcs)}｜"
            f"文本提及 TP：{_list_text(text_tps)}"
        )
    lines.extend(
        reverse_lines if reverse_lines else [vocab.EMPTY_LIST_MARK]
    )

    lines.append("")
    lines.append("机械 warn.txt 中未引用提示（单列附注）：")
    unused_warns = [
        issue
        for issue in warns
        if issue.get("rule") == vocab.RULE_UNUSED_DATA_ENV
    ]
    if unused_warns:
        for issue in unused_warns:
            lines.append(
                f"- [{issue.get('level', vocab.LEVEL_WARN)}] "
                f"{issue.get('rule', '')} {issue.get('file', '')} "
                f"{issue.get('entry_id') or '-'} "
                f"{issue.get('field') or '-'}：{issue.get('message', '')}"
            )
    elif warn_note is not None:
        lines.append(warn_note)
    else:
        lines.append(vocab.EMPTY_LIST_MARK)
    lines.append("仅提示，本身不产生不符合")
    return lines


def env_and_step0_section(ctx: Any) -> list[str]:
    """ENV 清单与第 0 步 DEC 小节。"""
    lines = ["### ENV 清单与第 0 步 DEC", ""]
    lines.append("ENV 清单（按 environment_items 声明顺序）：")
    if ctx.env:
        for env in ctx.env:
            env = _as_dict(env)
            lines.append(
                f"- {_text(env.get('id'))}｜"
                f"item_name={_text(env.get('item_name'))}｜"
                f"description={_text(env.get('description'))}"
            )
    else:
        lines.append(vocab.EMPTY_LIST_MARK)
    lines.append("")
    lines.append("第 0 步 DEC：")
    step0 = [
        _as_dict(dec)
        for dec in ctx.decs
        if _text(_as_dict(dec).get("step")) == "第 0 步"
    ]
    if step0:
        for dec in step0:
            lines.append(
                f"- {_text(dec.get('id'))}｜"
                f"step={_text(dec.get('step'))}｜"
                f"source={_text(dec.get('source'))}｜"
                f"decision={_text(dec.get('decision'))}｜"
                f"rationale={_text(dec.get('rationale'))}｜"
                f"alternatives={_text(dec.get('alternatives'))}"
            )
    else:
        lines.append(vocab.EMPTY_LIST_MARK)
    return lines


def chain_section(ctx: Any) -> list[str]:
    """订正链末端对照表小节。"""
    lines = ["### 订正链末端对照表", ""]
    chains = decision_chains(ctx)
    if not chains:
        lines.append(vocab.EMPTY_LIST_MARK)
        return lines
    for dec_id in sorted(chains, key=_id_sort_key):
        info = chains[dec_id]
        chain_text = " → ".join(info["chain"])
        status = _text(info["status"])
        tail = _text(info["tail"])
        tail_entry = _as_dict(info.get("tail_entry"))
        tail_decision = _squash(_text(tail_entry.get("decision")))
        lines.append(
            f"{dec_id}：链 {chain_text}；末端 {tail}（{status}）｜"
            f"末端 decision={_value_text(tail_decision)}"
        )
    return lines


def reverse_section(ctx: Any) -> list[str]:
    """DEC 文本互提反向索引小节。"""
    lines = ["### DEC 文本互提反向索引", ""]
    entries: list[dict[str, Any]] = []
    seen: set[str] = set()
    for dec in ctx.decs:
        dec = _as_dict(dec)
        dec_id = dec.get("id")
        if isinstance(dec_id, str) and dec_id not in seen:
            seen.add(dec_id)
            entries.append(dec)
    if not entries:
        lines.append(vocab.EMPTY_LIST_MARK)
        return lines
    ordered = sorted(
        entries, key=lambda item: _id_sort_key(_text(item.get("id")))
    )
    for dec in ordered:
        dec_id = _text(dec.get("id"))
        match = _DEC_ID_RE.match(dec_id)
        if match is None:
            lines.append(f"{dec_id}：{vocab.EMPTY_LIST_MARK}")
            continue
        number = int(match.group(1))
        hits: list[dict[str, Any]] = []
        for other in ordered:
            other_id = _text(other.get("id"))
            other_match = _DEC_ID_RE.match(other_id)
            if other_match is None:
                continue
            if int(other_match.group(1)) <= number:
                continue
            texts = [
                _text(other.get(field))
                for field in ("decision", "alternatives", "rationale")
            ]
            if any(
                number in loader.ref_numbers(text, vocab.PREFIX_DEC)
                for text in texts
            ):
                hits.append(other)
        if not hits:
            lines.append(f"{dec_id}：{vocab.EMPTY_LIST_MARK}")
            continue
        lines.append(f"{dec_id}：")
        for other in hits:
            lines.append(
                f"- {dec_id} ← {_text(other.get('id'))}："
                f"{_squash(_text(other.get('decision')))}"
            )
    return lines


def label_section(
    section: Sequence[str], criterion_name: str, note: str = ""
) -> list[str]:
    """在 ### 标题紧下方插入判据引用名行，其余行原样保留。"""
    lines = list(section)
    if not lines:
        return []
    label = f"判据引用名：{criterion_name}"
    if note:
        label += f"；{note}"
    rest = lines[1:]
    if rest and rest[0] == "":
        return [lines[0], label] + rest
    return [lines[0], label, ""] + rest


def tcov_relation_table_section(ctx: Any) -> list[str]:
    """TCOV 与模型 trace_refs 关系对照（供 5.5 核对模型间关系）。"""
    lines = [
        "### TCOV 与模型 trace_refs 关系对照",
        "",
        "供核对各 TCOV 指向的模型集合（trace_refs 的 tm_ref 汇总）与模型间输入/覆盖关系。",
    ]
    if not ctx.tcovs:
        lines.append(vocab.EMPTY_LIST_MARK)
        return lines
    for tcov in ctx.tcovs:
        tcov = _as_dict(tcov)
        tm_refs: list[str] = []
        for ref in _as_list(tcov.get("trace_refs")):
            tm_ref = _text(_as_dict(ref).get("tm_ref"))
            if tm_ref and tm_ref not in tm_refs:
                tm_refs.append(tm_ref)
        forms = _model_forms_of_tcov(ctx, tcov)
        lines.append(
            f"- {_text(tcov.get('id'))}｜tm_refs={_list_text(tm_refs)}｜"
            f"model_forms={_list_text(forms)}｜"
            f"infeasible_reason="
            f"{_value_text(_text(tcov.get('infeasible_reason')))}"
        )
    return lines


def tp_successor_precondition_section(ctx: Any) -> list[str]:
    """各 TP 的 direct_successors、relation 提及后继及后继首条前置/startup 对照。

    供 7.1-a 第二款跨 TP 衔接与 7.3-a ② TP 末位紧邻下一条 TC 前置推演使用。
    """
    lines = [
        "### TP 直接后继与后继首条前置表",
        "",
        "direct_successors 由其它 TP 的 pre_tp_refs 反算；relation 提及的其它 TP "
        "另列为 relation 提及后继供判明确顺序。首条 TC 前置取该后继 TP "
        "ordered_tc_refs 第 1 条对应 TC 的 preconditions，startup 取该后继 TP 的 startup。",
    ]
    if not ctx.procs:
        lines.append(vocab.EMPTY_LIST_MARK)
        return lines
    any_proc = False
    for proc in ctx.procs:
        proc = _as_dict(proc)
        tp_id = _text(proc.get("id"))
        if not tp_id:
            continue
        any_proc = True
        successors = [
            _text(_as_dict(other).get("id"))
            for other in ctx.procs
            if tp_id in _str_list(_as_dict(other).get("pre_tp_refs"))
        ]
        succ_text = _list_text(successors)
        lines.append(
            f"- {tp_id}｜direct_successors={succ_text}｜"
            f"relation={_text(proc.get('relation'))}｜"
            f"stop_and_teardown={_text(proc.get('stop_and_teardown'))}｜"
            f"本 TP startup={_text(proc.get('startup'))}"
        )
        related_candidates: list[tuple[str, str]] = []
        for sid in successors:
            related_candidates.append((sid, "direct_successors"))
        for number in sorted(
            loader.ref_numbers(
                _text(proc.get("relation")), vocab.PREFIX_TP
            )
        ):
            mid = vocab.PREFIX_TP + str(number)
            if mid == tp_id or any(mid == item[0] for item in related_candidates):
                continue
            related_candidates.append((mid, "relation 提及"))
        if not related_candidates:
            lines.append(f"  - 后继明细：{vocab.EMPTY_LIST_MARK}")
            continue
        for next_tp_id, source_kind in related_candidates:
            next_proc = _as_dict(_find_in_list(ctx.procs, next_tp_id))
            if not next_proc:
                lines.append(
                    f"  - {source_kind} {next_tp_id}：未找到该 TP 定义"
                )
                continue
            next_ordered = _str_list(next_proc.get("ordered_tc_refs"))
            next_startup = _text(next_proc.get("startup"))
            next_stop = _text(next_proc.get("stop_and_teardown"))
            if not next_ordered:
                lines.append(
                    f"  - {source_kind} {next_tp_id}：startup="
                    f"{_value_text(next_startup)}｜首条 TC={vocab.EMPTY_LIST_MARK}"
                    f"（ordered_tc_refs 为空）"
                )
                continue
            first_id = next_ordered[0]
            first_case = _as_dict(_find_case(ctx, first_id))
            lines.append(
                f"  - {source_kind} {next_tp_id}｜首条 TC={first_id}｜"
                f"首条 preconditions="
                f"{_value_text(_text(first_case.get('preconditions')))}｜"
                f"{next_tp_id} startup={_value_text(next_startup)}｜"
                f"{next_tp_id} relation={_text(next_proc.get('relation'))}"
            )
    if not any_proc:
        lines.append(vocab.EMPTY_LIST_MARK)
    return lines


def dec_full_table_section(ctx: Any) -> list[str]:
    """全部 DEC 六字段原文对照（供 8.1 全部后续 DEC/source 核对与 5.4）。"""
    lines = ["### 全部 DEC 原文对照", ""]
    seen: set[str] = set()
    entries: list[dict[str, Any]] = []
    for dec in ctx.decs:
        dec = _as_dict(dec)
        dec_id = dec.get("id")
        if isinstance(dec_id, str) and dec_id not in seen:
            seen.add(dec_id)
            entries.append(dec)
    if not entries:
        lines.append(vocab.EMPTY_LIST_MARK)
        return lines
    ordered = sorted(
        entries, key=lambda item: _id_sort_key(_text(item.get("id")))
    )
    user_ids = {
        _text(_as_dict(dec).get("id")) for dec in ctx.user_decs
    }
    for dec in ordered:
        dec_id = _text(dec.get("id"))
        origin = "user_decisions" if dec_id in user_ids else "model_decisions"
        lines.append(
            f"- {dec_id}｜所属={origin}｜step={_text(dec.get('step'))}｜"
            f"source={_text(dec.get('source'))}｜"
            f"decision={_text(dec.get('decision'))}｜"
            f"rationale={_text(dec.get('rationale'))}｜"
            f"alternatives={_text(dec.get('alternatives'))}"
        )
    return lines


def dec_change_list_from_series(
    ctx: Any, dec_series: Any
) -> dict[str, list[str]]:
    """把 diff 的 series.DEC（added/changed）按当前所属数组拆成四组有序编号。"""
    user_ids = {
        _text(_as_dict(dec).get("id")) for dec in ctx.user_decs
    }
    model_ids = {
        _text(_as_dict(dec).get("id")) for dec in ctx.model_decs
    }
    series = _as_dict(dec_series)
    added = [
        item for item in _as_list(series.get("added")) if isinstance(item, str)
    ]
    changed = [
        item for item in _as_list(series.get("changed")) if isinstance(item, str)
    ]
    return {
        "added_model": _sorted_ids([x for x in added if x in model_ids]),
        "changed_user": _sorted_ids(
            [x for x in changed if x in user_ids]
        ),
        "added_user": _sorted_ids([x for x in added if x in user_ids]),
        "changed_model": _sorted_ids(
            [x for x in changed if x in model_ids]
        ),
    }


def _ids_or_wu(ids: Sequence[str]) -> str:
    """编号列表顿号连接，空写「无」（判据 8.1-③a 清单空值口径）。"""
    return "、".join(ids) if ids else "无"


def dec_change_list_lines(ctx: Any, dec_series: Any) -> list[str]:
    """四行本轮新增/修改 DEC 清单正文（空写「无」），供 prep-review 与复审共用。"""
    groups = dec_change_list_from_series(ctx, dec_series)
    return [
        f"- 本轮新增 model_decisions 清单：{_ids_or_wu(groups['added_model'])}",
        f"- 本轮修改 user_decisions 清单：{_ids_or_wu(groups['changed_user'])}",
        f"- 本轮新增 user_decisions 清单（补充）：{_ids_or_wu(groups['added_user'])}",
        f"- 本轮修改 model_decisions 清单（补充）：{_ids_or_wu(groups['changed_model'])}",
    ]


def combo_boundary_hint_section(ctx: Any) -> list[str]:
    """组合约束命中与 Decimal 边界候选点提示（供 6.1 参考，不作硬判）。"""
    lines = [
        "### 组合约束与 Decimal 边界候选点提示表",
        "",
        "只作 6.1 参考提示，不作脚本硬判依据；注意编号数字、负号、多步中间值与夹紧边界。",
    ]
    if not ctx.tcovs:
        lines.append(vocab.EMPTY_LIST_MARK)
        return lines
    any_hint = False
    for tcov in ctx.tcovs:
        tcov = _as_dict(tcov)
        tcov_id = _text(tcov.get("id"))
        emitted: list[str] = []
        for model in ctx.models:
            model = _as_dict(model)
            if model.get("model_form") != "组合":
                continue
            tm_id = _text(model.get("id"))
            constraints = _as_list(model.get("constraints"))
            if not constraints:
                continue
            for constraint in constraints:
                constraint = _as_dict(constraint)
                forbid = _as_dict(constraint.get("forbid"))
                forbid_text = (
                    "，".join(
                        f"{name}={_text(value)}"
                        for name, value in forbid.items()
                    )
                    if forbid
                    else vocab.EMPTY_LIST_MARK
                )
                hit = _combo_forbid_hit(tcov, tm_id, forbid)
                emitted.append(
                    f"- constraints 命中情况：{tm_id}｜"
                    f"constraints[{_text(constraint.get('id'))}]｜"
                    f"forbid={forbid_text}｜"
                    f"{'命中' if hit else '未命中'}｜"
                    f"reason={_squash(_text(constraint.get('reason')))}"
                )
        for model in ctx.models:
            model = _as_dict(model)
            if model.get("model_form") != "边界值":
                continue
            tm_id = _text(model.get("id"))
            if not any(
                _text(_as_dict(ref).get("tm_ref")) == tm_id
                for ref in _as_list(tcov.get("trace_refs"))
            ):
                continue
            method = _text(model.get("boundary_method"))
            grouped: dict[str, list[str]] = {}
            for boundary in _as_list(model.get("boundaries")):
                boundary = _as_dict(boundary)
                class_id = _text(boundary.get("class_id"))
                cls = _find_in_list(_as_list(model.get("classes")), class_id)
                if cls is None:
                    continue
                cls = _as_dict(cls)
                param = _text(cls.get("param"))
                bucket = grouped.setdefault(param, [])
                for point in _boundary_points(boundary, cls, method):
                    if point not in bucket:
                        bucket.append(point)
            if grouped:
                for param, points in grouped.items():
                    point_text = (
                        ", ".join(points) if points else vocab.EMPTY_LIST_MARK
                    )
                    emitted.append(
                        f"- Decimal 边界候选点提示集={param}={point_text}"
                    )
        if emitted:
            lines.append(f"- {tcov_id}：")
            lines.extend("  " + item for item in emitted)
            any_hint = True
    if not any_hint:
        lines.append(vocab.EMPTY_LIST_MARK)
    return lines
