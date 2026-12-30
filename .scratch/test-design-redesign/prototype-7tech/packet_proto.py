"""审查包格式 v2 原型（throwaway）：回答审查包是否完全由脚本提供、需要哪些额外输入、如何避免模型重跑机械检查。

核心契约：
1. 审查包文件与派单 prompt 全部由脚本生成，主流程不拼写任何文字。
2. 调用方只传参数（git 区间 --base/--head、测试依据路径 --basis、可选测试项源码路径 --src-dir），不传任何审查内容文件。
3. 生成前先跑机械门禁（proto_full.check_docs 带 --base）并检查工作区与 --head 一致；门禁不过不生成包，也不留旧包/旧 prompt。
4. 给模型的包里只有纯语义任务与按判据预连接好的证据材料：不给六份 JSON 路径、不给 rules.txt、不给 git log、
   不给覆盖率计算任务与结果段回传要求。

CLI：
  python packet_proto.py packet2 --repo <目录> --base <REV> --head <REV>
      [--basis <测试依据路径>]... [--src-dir <源码路径>]... [--out <审查包输出路径>]
"""
import json
import re
import sys
from pathlib import Path

import proto_full as pf

# 审查包固定格式清单（与 build_bundle_v2 实际输出的 ## 标题一一对应，代码内自检）
SECTION_SPECS = [
    {
        "key": "scope",
        "name": "本次审查任务、区间与核对材料路径",
        "what": "区间提交号；脚本自动判定的送审模式（首轮全量/区间增量）；测试依据文档路径清单；测试项源码路径清单；机械门禁已通过声明",
        "source": "git 参数 + 调用方传入的路径参数（只给路径）+ 脚本跑门禁的结论",
        "criteria": "全局定位与 S4/S5 依据来源",
        "exclude": "不写人工「范围说明」自由文本；不放覆盖率 T/N 计算表供核对",
    },
    {
        "key": "changes",
        "name": "变更与送审范围清单",
        "what": "新增/改动/删除条目编号；因模型元素改动连带纳入的未改覆盖项；改动条目字段级旧值→新值简表；直接引用旧条目编号（仅供知会）；区间非方案 JSON 变更文件名单（如依据或源码）",
        "source": "脚本用 git show 比 BASE..HEAD 六份 JSON 机械算出",
        "criteria": "限定审查边界（防扩散审旧条目）",
        "exclude": "不含 git log 提交历史；不附原始逐行 git diff 大段文本",
    },
    {
        "key": "models",
        "name": "建模语义审查材料",
        "what": "每个送审 TM 的完整结构本体 JSON + 它在 model_trace 中对应的依据出处行 + 该模型当前导出的全部覆盖项与覆盖情况简表",
        "source": "脚本从 HEAD 的模型 JSON 与覆盖项/对应表预连接生成",
        "criteria": "S3（建模语义是否抓准需求与风险、导出是否充分）",
        "exclude": "不附字段白名单/类型/编号形制检查要求；不让模型重查 model_trace 引用闭合",
    },
    {
        "key": "tcov_cards",
        "name": "覆盖项证据卡",
        "what": "每张卡含：覆盖项描述与技术、trace_refs 指向的模型元素对象原文（脚本内嵌）、覆盖它的 TC 列表（id、前置条件、输入、预期、判据层）或不可行结清说明与理由原文",
        "source": "脚本按 trace_refs 与 coverage_map 预先跨表连接（join）后内嵌",
        "criteria": "S4（预期与依据一致、能判覆盖项）、S6（trace_refs 业务对应）、S1（不可行覆盖项理由）",
        "exclude": "不让模型自己去六份 JSON 跨表找关联、核对对应表缺行/多行/孤儿 TC、查 status 与 tc_refs 联动",
    },
    {
        "key": "context",
        "name": "关联夹具、规程与决策上下文",
        "what": "仅被本次送审用例引用的 DATA/ENV 条目原文；送审 TP 的目标与按顺序展开的 TC 列表；本次区间新增/改动的 DEC 条目全文",
        "source": "脚本按 data_refs/env_refs/ordered_tc_refs 与 git 变更精确提取",
        "criteria": "夹具与无关动作语义核对（现行判据 4 类）、规程顺序语义、S1 补记 DEC 与 DEC 理由自洽",
        "exclude": "不给全量旧 DATA/ENV 列表（现行技能同样禁止）；不查执行器层配对与 TP 引用闭合",
    },
    {
        "key": "exemptions",
        "name": "导出豁免核对清单",
        "what": "本次区间新增豁免、豁免理由被修改（旧→新）、取消豁免计数与全量覆盖项追溯索引（附每条覆盖项的覆盖情况与 TC 编号，便于核对「别处已覆盖」是否属实）",
        "source": "脚本按 git 基准比对新旧 excluded_reason 字段并预连接对应表算出",
        "criteria": "S2（导出豁免理由三问把关）",
        "exclude": "不让模型重查 excluded_reason 是否非空、是否违反一对一禁豁免（脚本已查）",
    },
    {
        "key": "criteria",
        "name": "语义审查判据与返回格式",
        "what": "纯语义判据 S1–S6 全文 + 固定返回格式（4 行问题块或单行「判据核对通过」）",
        "source": "脚本内嵌固定文本（不依赖外部 rules.txt）",
        "criteria": "模型唯一执行的任务说明",
        "exclude": "内嵌不含机械判据；不要求末尾返回覆盖率结果段（现行第 7 条要求模型重算并回传结果段的做法取消）",
    },
]


def task_criteria_v2():
    return """【你的任务：只按下列语义判据做内容审查，机械检查已由脚本全部做完】
边界声明（最高优先级）：
- 字段白名单、必需字段、类型与取值范围、编号形制与连号、引用编号存在性、对应表行齐全与 status/tc_refs 联动、执行器层配对、DEC 连号与旧条只增不改、excluded_reason 非空与一对一禁豁免、覆盖率 T/N/C 计算与 N==T 达标——以上全部由脚本在生成审查包前判定通过。
- 因此你【不重查、不核对、不重算、不报】上述任何机械项；也【不输出覆盖率结果段】。
- 审查范围以本包第 2 节列出的本次送审条目及第 3～6 节提供的证据材料为准。对第 5 节附带的上下文旧条目，只在它与你本轮审查的条目直接矛盾时顺带指出，不逐份翻旧条目找问题。

语义判据（逐条核对，命中范围且不成立才报）：
- S1（不可行理由是否成立）：看第 4 节标为「按不可行结清」的覆盖项及其理由原文（第 3 节模型导出简表也有标示），判断该理由是否真能证明这条覆盖项无法执行或无法被覆盖（如物理上凑不出该边界增量、条件组合物理互斥）。另外对照第 5 节本次新增/改动的决策记录，看按项目口径应记决策依据的不可行剔除有没有记录、记录的理由与实际改法是否一致。字段非空与 T 扣除脚本已查，你只判理由真伪。
- S2（导出豁免理由是否成立）：对照第 6 节「导出豁免核对清单」，逐项审本次新增豁免与理由被修改的豁免：① 理由类型是否正当（正当的是「该测试点已被另一条覆盖项/场景真实覆盖、不必重复导出」或「不在本期测试范围内且有明确依据」；「不重要」「不好构造」「不想写」不算正当）；② 若声称「别处已覆盖」，去第 6 节的全量覆盖项索引（必要时结合第 3 节模型元素）核对所指覆盖项/场景是否真的包含被豁免元素的行为与预期，且那条覆盖项确实有用例在测、不是尚无 TC 的空项；③ 豁免后该元素对应的业务风险是否仍有覆盖项管着、没有借豁免整块漏测。
- S3（建模语义是否抓准需求与风险）：对照第 1 节给出的测试依据文档路径（自行 Read），审第 3 节送审模型的建模质量：状态集合与转换是否漏了关键业务路径；判定表条件桩/动作桩是否漏了关键原因与结果；分类树的分类是否互斥且穷尽风险维度；等价类划分条件是否合理；组合参数与取值是否有代表性；边界区间是否对准规格；场景主/备选流是否覆盖真实业务交互。并看该模型导出的全部覆盖项简表，判断取全或取子集是否与测试策略和风险相符。模型字段格式脚本已查，你只判「建得对不对、全不全」。
- S4（预期与依据一致、用例能判覆盖项）：对第 4 节每张覆盖项证据卡，结合第 1 节测试依据文档（及测试项源码路径，如提供）审两点：① 每张卡下列出的每条用例（TC）的预期结果是否与测试依据一致（有没有把依据没要求的结果写成硬判据、或与依据/源码行为相反）；② 把这条用例放在它声称覆盖的测试覆盖项上执行，预期结果能否真的判出该覆盖项要测的属性成立与否（例如覆盖项测超界拒绝而用例只判正常返回，即为不能判）。同时核对预期里判的是否为测试依据要求的行为结果（该判产物状态时不能只判回复措辞；测试依据本身要求向用户说明/询问时，判说明的内容而非死抠固定句式）。
- S5（模型数值与测试依据/测试项源码一致）：若第 1 节给出了测试项源码路径，按路径用 Grep/Read 定点核对第 3、4 节模型中写明的数值、限额、上下限、条件取值与源码实际定义是否一致（例如源码限额已改而模型上限仍是旧值即不符）；未提供源码路径时不因未查源码报不符合。
- S6（追溯与映射在业务上成立）：① 第 4 节证据卡中「覆盖项描述 + 它引用的模型元素原文」放在一起看，两者在业务含义上是否真对应（是否存在覆盖项文字写的是甲、引用的模型元素却是乙的错挂）；② 判定表规则里的合并说明（merged_note）写的「管哪几种组合」是否与实际条件取值一致；③ 第 4 节用例的预期与模型元素含义是否吻合。编号是否存在、元素 id 在不在模型里，脚本已查，不属本条。
- 补充（夹具与输入语义，现行判据 3/4 类）：结合第 4、5 节的输入、前置条件与 DATA 数据项内容看：① 输入是用户原话且带「这段/上面那段」指代时，单读这句话能否唯一定下要数哪一段（命令行参数或引号内字面样本除外）；② 从预期结果推不出来的无关动作（如要求被测去编译、装工具、改实现代码）有没有混进用例或夹具，有且无第 5 节 DEC 保留理由的为不符（以现有源码本身为输入的设计类测试除外）。"""


def _git_paths(root: Path):
    top = pf._repo_top(root)
    rel_dir = root.resolve().relative_to(top.resolve()).as_posix()
    rel_paths = [("%s/%s" % (rel_dir, fn)) if rel_dir != "." else fn for fn in pf.FILES.values()]
    return top, rel_dir, rel_paths


def _map_by_id(items):
    return {x["id"]: x for x in (items or []) if isinstance(x, dict) and "id" in x}


def _elem_lookup(models_by_id):
    """(tm_id, element_id) -> 元素对象（含不可行规则也能找到，用于忠实展示引用内容）。"""
    out = {}
    for mid, m in models_by_id.items():
        form = m.get("model_form")
        for eid, eobj in pf.model_elements(m).items():
            out[(mid, eid)] = eobj
        if form == "判定表":
            for r in m.get("rules") or []:
                if isinstance(r, dict) and r.get("id"):
                    out[(mid, r["id"])] = r
    return out


def build_prompt_text(out_path: Path, basis, src_dirs):
    lines = [
        "你是测评方案的独立语义复查子代理。本次审查材料已由脚本组装完毕，并且全部机械检查已由脚本判定通过。",
        "",
        "你的唯一任务：阅读下面的审查包文件，严格按包内最后一节《语义审查判据与返回格式》完成语义审查并返回结果。",
        "",
        "1. 审查包文件（必读全文）：%s" % str(out_path.resolve()),
        "2. 测试依据文档路径（判据要求核对测试依据时按此读取）：",
    ]
    if basis:
        lines.extend("   - %s" % b for b in basis)
    else:
        lines.append("   - （未提供额外测试依据文件）")
    lines.append("3. 测试项源码路径（核对数值与逻辑时定点 Read/Grep，不整目录通读）：")
    if src_dirs:
        lines.extend("   - %s" % s for s in src_dirs)
    else:
        lines.append("   - （未提供测试项源码路径）")
    lines += [
        "",
        "执行边界（逐条严格遵守）：",
        "1. 只读上面列出的审查包文件、测试依据文档与测试项源码路径；不要去找或读取六份测评方案 JSON 源文件、不要找 rules.txt/diff.txt 等文件、不要翻技能目录、不要运行 git 命令。",
        "2. 格式、字段白名单、编号、引用闭合、对应表联动与覆盖率均已由脚本检查通过：不重查、不报任何机械项，不重算覆盖率，也不在回复末尾输出覆盖率结果段。",
        "3. 审查范围以审查包内的送审范围清单与证据材料为准；对附带的未改旧条目上下文，只在发现与本轮改动条目直接矛盾时顺带指出，不为找问题通读排查其余旧条目。",
        "4. 返回格式只用审查包最后一节规定的两种之一：无不符合项回单行「判据核对通过」；有不符合项逐条回 4 行块（判据/位置/问题与依据/改法要点），不写开场白和结尾总结。",
        "5. 不修改任何文件、不新建目录、不运行被测程序。",
        "",
    ]
    return "\n".join(lines)


def build_bundle_v2(root: Path, base: str, head: str, basis=None, src_dirs=None, out_path=None):
    """生成审查包 v2 与派单 prompt。返回 dict(ok, exit_code, message, bundle_text, prompt_text, manifest, section_stats, out, prompt_out)。"""
    basis = list(basis or [])
    src_dirs = list(src_dirs or [])
    result = {"ok": False, "exit_code": 2, "message": "", "bundle_text": "", "prompt_text": "",
              "manifest": SECTION_SPECS, "section_stats": [], "out": None, "prompt_out": None}

    out_p = Path(out_path) if out_path else None
    prompt_p = (Path(str(out_p) + ".prompt.txt")) if out_p else None

    def fail(code, msg):
        # 门禁失败时清掉可能残留的旧包与旧 prompt，杜绝主流程误派旧材料
        for p in (out_p, prompt_p):
            if p is not None and p.exists():
                p.unlink()
        result["exit_code"] = code
        result["message"] = msg
        return result

    try:
        pf._check_rev(root, base)
        pf._check_rev(root, head)
    except pf.InputError as e:
        return fail(2, "输入错误：%s" % e)

    top, rel_dir, rel_paths = _git_paths(root)
    _, dirty = pf._git(top, ["diff", "--name-only", head, "--"] + rel_paths)
    if dirty.strip():
        return fail(2, "拒绝生成审查包：工作区六份 JSON 与 --head 提交（%s）不一致。请先普通提交使 HEAD 与被审内容一致，再生成审查包。\n未提交文件：%s"
                    % (head[:8], "、".join(dirty.split())))

    # 机械门禁（含 --base 的 DEC 旧条只增不改检查）
    code, check_txt = pf.check_docs(root, base)
    if code != 0:
        return fail(1 if code == 1 else code,
                    "拒绝生成审查包：机械门禁 check 未通过（退出码 %d）。机械错误由主流程修复，不派模型。\n"
                    "（以下报错只交主流程，不进审查包；审查包与派单文件均未生成）\n\n%s" % (code, check_txt))

    # 机械门禁全过，以下全部内容从 HEAD 提交读取（与门禁通过的版本一致）
    new = pf.load_at_rev(root, head)
    old = pf.load_at_rev(root, base) or {k: None for k in pf.FILES}
    old_ent = {eid: v for eid, (_, v) in pf.all_entries(old).items()}
    new_ent = {eid: v for eid, (_, v) in pf.all_entries(new).items()}

    added, changed, removed = [], [], []
    for eid in sorted(set(old_ent) | set(new_ent), key=pf._sk):
        if eid not in old_ent:
            added.append(eid)
        elif eid not in new_ent:
            removed.append(eid)
        elif old_ent[eid] != new_ent[eid]:
            changed.append(eid)

    changed_elem_by_model = {}
    for eid in changed:
        if eid.startswith("TM-"):
            ids = set()
            for line in pf.diff_paths(old_ent[eid], new_ent[eid], path=eid):
                m_id = re.search(r"\[id=([^\]]+)\]", line)
                if m_id:
                    ids.add(m_id.group(1))
            changed_elem_by_model[eid] = ids
    pulled_tcov, affected_detail = [], []
    for eid, elem_ids in sorted(changed_elem_by_model.items(), key=lambda kv: pf._sk(kv[0])):
        if not elem_ids:
            continue
        for cid, cobj in sorted(new_ent.items(), key=lambda kv: pf._sk(kv[0])):
            if not cid.startswith("TCOV-") or cid in added or cid in changed:
                continue
            for tr in cobj.get("trace_refs") or []:
                if tr.get("tm_ref") == eid:
                    hit = sorted(set(tr.get("element_ids") or []) & elem_ids, key=pf._sk)
                    if hit and cid not in pulled_tcov:
                        pulled_tcov.append(cid)
                        affected_detail.append((cid, hit))
    pulled_tcov.sort(key=pf._sk)

    in_scope_set = set(added) | set(changed) | set(pulled_tcov)
    scope_ordered = sorted(in_scope_set, key=pf._sk)
    ref_old = []
    for eid in scope_ordered:
        for r in pf.refs_of_entry(new_ent[eid]):
            if r in new_ent and r not in in_scope_set and r not in ref_old:
                ref_old.append(r)
    ref_old.sort(key=pf._sk)

    # 索引
    models_list = new["model"].get("models") or []
    models_by_id = _map_by_id(models_list)
    cov_list = new["case"].get("coverage_items") or []
    cov_by_id = _map_by_id(cov_list)
    cases_by_id = _map_by_id(new["case"].get("cases") or [])
    tp_by_id = _map_by_id(new["proc"].get("procedures") or [])
    data_by_id = _map_by_id(new["data"].get("data_items") or [])
    env_by_id = _map_by_id(new["env"].get("environment_items") or [])
    row_by_tcov = {r.get("tcov"): r for r in (new["case"].get("coverage_map") or []) if isinstance(r, dict)}
    el_lookup = _elem_lookup(models_by_id)

    def cov_status_text(cid):
        r = row_by_tcov.get(cid) or {}
        st = r.get("status")
        if st == "infeasible":
            return "按不可行结清（无对应用例）"
        tcs = [t for t in (r.get("tc_refs") or []) if t in cases_by_id]
        if tcs:
            return "由 %s 覆盖" % "、".join(tcs)
        return "尚无对应用例"

    sections = []  # list of (spec, body_lines)

    # 1 任务与材料路径
    mode_text = ("首轮全量（脚本机械判定：git 基准 %s 中没有任何测评方案条目，本次区间即全量起点）" % base[:8]) if not old_ent else (
        "区间增量（脚本机械判定：git 基准 %s 已含测评方案条目，本次只审 %s..%s 变更与连带条目）" % (base[:8], base[:8], head[:8]))
    s1 = [
        "- git 审查区间：%s..%s（包内条目内容一律取自 `git show HEAD:...`，与刚通过机械门禁的版本完全一致）" % (base, head),
        "- 送审模式：%s（由脚本按基准判定，无需调用方手写范围说明）" % mode_text,
        "- 测试依据文档路径（判据要求核对依据时按此路径自行 Read）：",
    ]
    s1 += (["  - %s" % b for b in basis] if basis else ["  - （未提供额外测试依据文件）"])
    s1.append("- 测试项源码路径（核对数值与代码逻辑时按此路径定点 Read/Grep）：")
    s1 += (["  - %s" % s for s in src_dirs] if src_dirs else ["  - （未提供测试项源码路径）"])
    s1 += [
        "- 机械门禁结论：脚本在生成前已对本提交运行全部机械检查，结果为通过（0 项不符合），其中包含覆盖率 T/N 计算与达标判定。",
        "- 由此产生的分工：格式、字段白名单、编号、引用闭合、对应表联动、覆盖率计数与达标均已结清，**不属于你的任务**；你只做第 7 节列出的语义判断。",
    ]
    sections.append((SECTION_SPECS[0], s1))

    # 2 变更与送审范围清单
    type_count = {}
    entry_kind = {eid: k for eid, (k, _) in pf.all_entries(new).items()}
    for eid in scope_ordered:
        k = entry_kind[eid]
        type_count[k] = type_count.get(k, 0) + 1
    s2 = [
        "- 新增条目（%d）：%s" % (len(added), "、".join(added) or "无"),
        "- 改动条目（%d）：%s" % (len(changed), "、".join(changed) or "无"),
        "- 删除条目（%d，仅供知会，不审已删除内容）：%s" % (len(removed), "、".join(removed) or "无"),
        "- 因模型元素改动连带纳入送审的未改覆盖项（%d，其证据卡已一并放在第 4 节）：%s" % (
            len(pulled_tcov), "、".join("%s（命中元素 %s）" % (cid, "、".join(ids)) for cid, ids in affected_detail) or "无"),
        "- 本次送审条目总计：%d 项" % len(scope_ordered),
        "- 被送审条目直接引用的未改旧条目编号（%d，仅供知会——审查需要的片段已直接嵌在第 4/5 节，不用自己去翻源文件）：%s" % (len(ref_old), "、".join(ref_old) or "无"),
        "",
        "### 改动条目字段级变化（脚本递归比对新旧 JSON 算出，替代逐行 git diff）",
    ]
    field_changes = []
    for eid in changed:
        ds = pf.diff_paths(old_ent[eid], new_ent[eid], path=eid)
        for d in ds[:12]:
            field_changes.append("- %s" % d.replace("（内容见第 5 节全文）", "（完整内容见第 3 节模型本体或第 4 节证据卡）"))
    s2 += field_changes or ["- （无字段级文本差异）"]
    _, all_changed_raw = pf._git(top, ["diff", "--name-only", "-z", "%s..%s" % (base, head)])
    changed_names = [f for f in all_changed_raw.split("\0") if f]
    non_plan_files = [f for f in changed_names if f not in rel_paths]
    s2 += ["", "### 本区间仓库内六份方案 JSON 之外的变更文件（如测试依据或源码文件；六份 JSON 变更已由上方条目清单列出，不再给出其文件路径）",
           "- " + ("、".join(non_plan_files) or "无")]
    sections.append((SECTION_SPECS[1], s2))

    # 3 建模语义审查材料
    tm_in_scope = [eid for eid in scope_ordered if eid.startswith("TM-") and eid in models_by_id]
    s3 = []
    if tm_in_scope:
        for mid in tm_in_scope:
            m = models_by_id[mid]
            s3.append("### %s（model_form=%s）" % (mid, m.get("model_form")))
            s3.append("目标：%s；风险等级：%s" % (m.get("goal"), m.get("risk_level")))
            trace_rows = [t for t in (new["model"].get("model_trace") or [])
                          if isinstance(t, dict) and mid in (t.get("tm_refs") or [])]
            s3.append("追溯表中本条依据出处：")
            if trace_rows:
                for tr in trace_rows:
                    s3.append("- 依据：%s%s" % (tr.get("basis"), ("；说明：" + tr.get("note")) if tr.get("note") else ""))
            else:
                s3.append("- （追溯表中无对应行）")
            s3.append("模型结构本体（取自 HEAD JSON）：")
            s3.append("```json\n" + json.dumps({k: v for k, v in m.items() if k not in ("id", "goal", "risk_level")}, ensure_ascii=False, indent=2) + "\n```")
            # 该模型导出的全部覆盖项简表
            covs_of_tm = []
            for c in cov_list:
                tms_of_c = [tr.get("tm_ref") for tr in (c.get("trace_refs") or []) if isinstance(tr, dict)]
                if mid in tms_of_c:
                    covs_of_tm.append("- %s（%s）：%s ｜ 覆盖情况：%s" % (c["id"], c.get("technique"), c.get("description"), cov_status_text(c["id"])))
            s3.append("该模型当前导出的全部覆盖项简表（%d 条，含未改覆盖项，供判断导出是否充分）：" % len(covs_of_tm))
            s3 += covs_of_tm or ["- （无）"]
            s3.append("")
    else:
        s3.append("（本次送审范围无模型本体改动）")
    sections.append((SECTION_SPECS[2], s3))

    # 4 覆盖项证据卡
    tcov_scope = [eid for eid in scope_ordered if eid.startswith("TCOV-") and eid in cov_by_id]
    # 同时把送审 TP 引用的 TC 等关联覆盖情况补齐：若送审 TC 本身改了，也要能看它与它覆盖的 TCOV 的关系——此处覆盖项证据卡覆盖送审 TCOV；另在节末补「送审用例但未被上述卡列出的」简卡
    s4 = []
    used_tc_ids = set()
    if tcov_scope:
        for cid in tcov_scope:
            c = cov_by_id[cid]
            s4.append("### %s 覆盖项证据卡" % cid)
            s4.append("- 技术：%s；风险等级：%s" % (c.get("technique"), c.get("risk_level")))
            s4.append("- 覆盖项描述：%s" % c.get("description"))
            s4.append("- 追溯引用指向的模型元素原文（脚本按 trace_refs 从模型中取出内嵌）：")
            for tr in c.get("trace_refs") or []:
                tm_id = tr.get("tm_ref")
                m = models_by_id.get(tm_id)
                for eid in tr.get("element_ids") or []:
                    eobj = el_lookup.get((tm_id, eid))
                    label = "%s 的模型元素 %s" % (tm_id, eid)
                    if m is not None:
                        label = "%s（%s）的元素 %s" % (tm_id, m.get("model_form"), eid)
                    s4.append("  - %s：" % label)
                    s4.append("    ```json")
                    s4.append("    " + json.dumps(eobj, ensure_ascii=False) if eobj is not None else "    null")
                    s4.append("    ```")
            r = row_by_tcov.get(cid) or {}
            tcs = [cases_by_id[t] for t in (r.get("tc_refs") or []) if t in cases_by_id]
            for t in tcs:
                used_tc_ids.add(t["id"])
            if r.get("status") == "infeasible":
                s4.append("- 覆盖情况：脚本已按不可行结清（无对应用例）。不可行理由原文：「%s」" % (c.get("infeasible_reason") or ""))
            elif tcs:
                s4.append("- 覆盖它的用例（共 %d 条，前置/输入/预期原文）：" % len(tcs))
                for t in tcs:
                    s4.append("  - %s（判据层：%s）" % (t["id"], t.get("assertion_layer")))
                    s4.append("    - 前置条件：%s" % t.get("preconditions"))
                    s4.append("    - 输入：%s" % t.get("input"))
                    s4.append("    - 预期结果：%s" % t.get("expected"))
                    s4.append("    - 引用数据/环境项编号：data_refs=%s，env_refs=%s" % (t.get("data_refs"), t.get("env_refs")))
            else:
                s4.append("- 覆盖情况：当前尚无对应用例（供知会，不属机械报错范围）。")
            s4.append("")
    else:
        s4.append("（本次送审范围无覆盖项改动）")

    extra_tcs = [eid for eid in scope_ordered if eid.startswith("TC-") and eid in cases_by_id and eid not in used_tc_ids]
    if extra_tcs:
        s4.append("### 本次送审但未在上面证据卡中列到的用例补充材料")
        for tid in extra_tcs:
            t = cases_by_id[tid]
            used_tc_ids.add(tid)
            s4.append("- %s（判据层：%s）：前置=%s；输入=%s；预期=%s；data_refs=%s；env_refs=%s"
                      % (tid, t.get("assertion_layer"), t.get("preconditions"), t.get("input"), t.get("expected"), t.get("data_refs"), t.get("env_refs")))
    sections.append((SECTION_SPECS[3], s4))

    # 5 关联夹具、规程与决策上下文
    s5 = []
    used_data, used_env = [], []
    for tid in sorted(used_tc_ids, key=pf._sk):
        t = cases_by_id.get(tid) or {}
        for dr in t.get("data_refs") or []:
            if dr in data_by_id and dr not in used_data:
                used_data.append(dr)
        for er in t.get("env_refs") or []:
            if er in env_by_id and er not in used_env:
                used_env.append(er)
    s5.append("### 本次相关用例引用的测试数据项（按 data_refs 精确带出，非全量 DATA 表）")
    if used_data:
        for d in used_data:
            s5.append("- %s：`%s`" % (d, json.dumps(data_by_id[d], ensure_ascii=False)))
    else:
        s5.append("- （本次送审材料未引用数据项）")
    s5.append("")
    s5.append("### 本次相关用例引用的测试环境项（按 env_refs 精确带出，非全量 ENV 表）")
    if used_env:
        for e in used_env:
            s5.append("- %s：`%s`" % (e, json.dumps(env_by_id[e], ensure_ascii=False)))
    else:
        s5.append("- （本次送审材料未引用环境项）")
    s5.append("")
    s5.append("### 送审测试规程与顺序展开（供规程排序语义核对；执行器配对等机械项脚本已查）")
    tp_scope = [eid for eid in scope_ordered if eid.startswith("TP-") and eid in tp_by_id]
    if tp_scope:
        for pid in tp_scope:
            p = tp_by_id[pid]
            s5.append("- %s（目标：%s；执行器：%s；改动范围：%s；启动：%s；停止条件：%s；与其它规程关系：%s）"
                      % (pid, p.get("goal"), p.get("executor"), p.get("change_scope"), p.get("startup"), p.get("stop_condition"), p.get("relation")))
            ordered = p.get("ordered_tc_refs") or []
            s5.append("  按执行顺序的用例清单（共 %d 条）：" % len(ordered))
            for i, tc_id in enumerate(ordered, 1):
                t = cases_by_id.get(tc_id) or {}
                s5.append("  %d. %s：%s" % (i, tc_id, t.get("goal", "")))
    else:
        s5.append("- （本次送审范围无规程条目改动）")
    s5.append("")
    s5.append("### 本次区间新增或改动的决策依据（DEC）全文")
    dec_scope = [eid for eid in scope_ordered if eid.startswith("DEC-")]
    if dec_scope:
        user_ids = {d.get("id") for d in (new["dec"].get("user_decisions") or []) if isinstance(d, dict)}
        for did in dec_scope:
            d = new_ent[did]
            block_name = "用户定的块" if did in user_ids else "模型判的块"
            s5.append("- %s（属「%s」，所在步骤：%s）：\n  - 决定：%s\n  - 考虑过的其它做法：%s\n  - 依据/理由：%s\n  - 依据来源：%s"
                      % (did, block_name, d.get("step"), d.get("decision"), d.get("alternatives"), d.get("rationale"), d.get("source")))
    else:
        s5.append("- （本次区间无新增或改动的 DEC 条目）")
    sections.append((SECTION_SPECS[4], s5))

    # 6 导出豁免核对清单
    def collect_ex(docs_):
        ex = {}
        for m in ((docs_.get("model") or {}).get("models") or []):
            if not isinstance(m, dict) or "id" not in m:
                continue
            for eid, eobj in pf.model_elements(m).items():
                why = str(eobj.get("excluded_reason", "")).strip() if isinstance(eobj, dict) else ""
                if why:
                    ex["%s.%s" % (m["id"], eid)] = (m["id"], eid, why, eobj)
        return ex

    old_ex, new_ex = collect_ex(old), collect_ex(new)
    added_ex = sorted(set(new_ex) - set(old_ex), key=pf._sk)
    changed_ex = sorted(k for k in set(old_ex) & set(new_ex) if old_ex[k][2] != new_ex[k][2])
    cleared_ex = sorted(set(old_ex) - set(new_ex), key=pf._sk)
    s6 = [
        "当前仍生效豁免总数 %d；本次区间新增豁免 %d 项、豁免理由被修改 %d 项、取消豁免 %d 项。" % (len(new_ex), len(added_ex), len(changed_ex), len(cleared_ex)),
        "",
        "### 本次区间新增豁免（逐项审理由是否成立）",
    ]
    if added_ex:
        for k in added_ex:
            _, _, why, eobj = new_ex[k]
            s6.append("- %s：豁免理由原文 = 「%s」" % (k, why))
            s6.append("  元素内容（不含理由字段） = `%s`" % json.dumps({kk: vv for kk, vv in eobj.items() if kk != "excluded_reason"}, ensure_ascii=False))
    else:
        s6.append("- （本次区间无新增豁免）")
    s6 += ["", "### 本次区间豁免理由被修改（旧理由不默认继承，必须重审）"]
    if changed_ex:
        for k in changed_ex:
            s6.append("- %s：旧理由「%s」 → 新理由「%s」" % (k, old_ex[k][2], new_ex[k][2]))
    else:
        s6.append("- （本次区间无豁免理由修改）")
    if cleared_ex:
        s6 += ["", "- 本次取消豁免（通常因已补覆盖，供知会）：" + "、".join(cleared_ex)]
    s6 += ["", "### 全量覆盖项追溯索引（核对「别处已覆盖」时看：描述与引用元素对不对得上、且该覆盖项有没有 TC 在测）"]
    for c in sorted(cov_list, key=lambda x: pf._sk(x.get("id", ""))):
        trs = ["%s:%s" % (tr.get("tm_ref"), "/".join(tr.get("element_ids") or [])) for tr in (c.get("trace_refs") or [])]
        s6.append("- %s（%s）：%s ｜ 覆盖情况：%s ｜ 引用：%s" % (c.get("id"), c.get("technique"), c.get("description"), cov_status_text(c.get("id")), "; ".join(trs)))
    sections.append((SECTION_SPECS[5], s6))

    # 7 判据与返回格式
    s7 = [
        task_criteria_v2(),
        "",
        "### 返回格式（严格二选一，不输出其它任何文字）",
        "- 全部符合：只回一行，内容为「判据核对通过」。",
        "- 有不符合项：每个不符合项回一个 4 行块，块与块之间空一行：",
        "  判据：<编号与判据名，如 S4 预期与依据一致>",
        "  位置：<条目编号，如 TC-3 或 TM-1>",
        "  问题与依据：<一两句话说清事实与依据出处（写明依据文档条目或源码位置）>",
        "  改法要点：<一句话给出改法>",
        "",
        "注意：不要附覆盖率结果段；不要写「机械检查通过」之类的复述；不要把脚本已判的机械项写进问题块。",
    ]
    sections.append((SECTION_SPECS[6], s7))

    # 拼装与清单自检
    headings_expected = []
    bundle_lines = [
        "# 测评方案语义审查包（脚本全自动生成 v2）",
        "本包由脚本生成；全部机械检查已在生成前通过。审查者只需阅读本包及以下指明的测试依据/源码路径。",
        "",
    ]
    section_stats = []
    for idx, (spec, body) in enumerate(sections, 1):
        heading = "%d. %s" % (idx, spec["name"])
        headings_expected.append(heading)
        start_line = len(bundle_lines) + 1
        bundle_lines.append("## " + heading)
        bundle_lines.extend(body)
        bundle_lines.append("")
        end_line = len(bundle_lines)
        section_stats.append({
            "heading": heading, "lines": end_line - start_line + 1, "chars": sum(len(x) for x in body),
            "body_lines": len(body),
        })
    text = "\n".join(bundle_lines)
    headings_actual = re.findall(r"^## (.+)$", text, flags=re.M)
    if headings_actual != headings_expected:
        raise AssertionError("审查包标题与格式清单不一致：%r != %r" % (headings_actual, headings_expected))

    prompt_text = build_prompt_text(out_p or Path("review-bundle.md"), basis, src_dirs)
    if "<" in prompt_text or ">" in prompt_text:
        raise AssertionError("派单 prompt 中仍残留尖括号占位符")

    if out_p is not None:
        out_p.parent.mkdir(parents=True, exist_ok=True)
        out_p.write_text(text, encoding="utf-8")
        prompt_p.write_text(prompt_text, encoding="utf-8")

    result.update({
        "ok": True, "exit_code": 0,
        "message": "审查包与派单 prompt 已生成（机械门禁通过）：共 %d 行 / %d 字符；送审条目 %d 项" % (len(text.splitlines()), len(text), len(scope_ordered)),
        "bundle_text": text, "prompt_text": prompt_text,
        "section_stats": section_stats, "out": str(out_p) if out_p else None,
        "prompt_out": str(prompt_p) if prompt_p else None,
    })
    return result


def main(argv=None):
    sys.stdout.reconfigure(encoding="utf-8")
    argv = list(sys.argv[1:] if argv is None else argv)
    if not argv or argv[0] != "packet2":
        print("用法：python packet_proto.py packet2 --repo <目录> --base <REV> --head <REV> [--basis <路径>]... [--src-dir <路径>]... [--out <文件>]")
        return 2
    try:
        repo = Path(argv[argv.index("--repo") + 1])
        base = argv[argv.index("--base") + 1]
        head = argv[argv.index("--head") + 1]
    except (ValueError, IndexError):
        print("参数错误：--repo、--base、--head 均为必填")
        return 2
    basis = [argv[i + 1] for i, a in enumerate(argv[:-1]) if a == "--basis"]
    src_dirs = [argv[i + 1] for i, a in enumerate(argv[:-1]) if a == "--src-dir"]
    out = Path(argv[argv.index("--out") + 1]) if "--out" in argv else None
    r = build_bundle_v2(repo, base, head, basis=basis, src_dirs=src_dirs, out_path=out)
    print(r["message"])
    if r["ok"]:
        print("各节规模：" + "；".join("%s（%d 行）" % (s["heading"], s["lines"]) for s in r["section_stats"]))
        if out:
            print("审查包路径：%s" % out.resolve())
            print("派单 prompt 路径：%s.prompt.txt" % out.resolve())
    return r["exit_code"]


if __name__ == "__main__":
    sys.exit(main())
