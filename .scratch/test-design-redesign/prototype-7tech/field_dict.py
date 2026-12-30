"""字段含义字典数据与零遗漏校验（供 render_steps.py 调用）。

每张字段表 = (表标题, [(字段路径, 类型, 含义, 取值与必填规则, 谁用/怎么用), ...])。
verify() 会把基线六份 JSON 实际扫描出的字段路径（规范化后）与所有表登记的字段路径比对：
要求并集完全相等且各表之间无重复登记，否则抛 AssertionError。
"""


def norm_path(p):
    """把动态键归一成稳定路径：tree 递归合并为一个节点说明项；conditions/actions 下的桩 id 归成占位符；各元素上的豁免字段归一。"""
    if p == "models[].tree" or p.startswith("models[].tree."):
        return "models[].tree"
    if p == "models[].base_values" or p.startswith("models[].base_values."):
        return "models[].base_values"
    if p == "models[].constraints[].forbid" or p.startswith("models[].constraints[].forbid."):
        return "models[].constraints[].forbid"
    if p.startswith("models[].") and p.endswith(".excluded_reason"):
        return "models[].<可导出元素>.excluded_reason"
    for pre, ph in (("models[].rules[].conditions.", "models[].rules[].conditions.{条件桩id}"),
                    ("models[].rules[].actions.", "models[].rules[].actions.{动作桩id}")):
        if p.startswith(pre):
            return ph
    return p


def _scan_one(data, is_model=False):
    acc = set()

    def walk(o, path):
        if isinstance(o, dict):
            for k, v in o.items():
                np = (path + "." + k) if path else k
                acc.add(np)
                walk(v, np)
        elif isinstance(o, list):
            for it in o:
                walk(it, path + "[]")

    walk(data, "")
    return {norm_path(p) for p in acc} if is_model else acc


def scan_fields(docs, extra_models=()):
    """递归扫描六份 JSON 的字段路径；模型文件额外合并扫描 extra_models 里的真实场景模型文档，使选填/条件键也有真实出处。"""
    out = {}
    for fk, data in docs.items():
        if fk == "model":
            acc = _scan_one(data, is_model=True)
            for em in extra_models:
                acc |= _scan_one(em, is_model=True)
            out[fk] = acc
        else:
            out[fk] = _scan_one(data)
    return out


# ------------------------------------------------------------ Test Model Specification.json 分桶

MODEL_COMMON = (
    "模型文件公共字段（models 数组每项都有 + 文件级 model_trace）",
    [
        ("models", "数组[对象]", "全部测试模型清单，一个 TM 元素对应一个测试模型。每个模型顶层只允许公共 6 键（id、english_name、goal、risk_level、strategy、model_form）加该 model_form 声明的结构字段（组合另含可选 base_values）。", "必填，非空数组；元素 id 须为 TM-数字；顶层未声明字段一律报 MODEL-UNKNOWN-FIELD。", "脚本查 id 唯一、按 model_form 查字段白名单（MODEL-UNKNOWN-FIELD）与必需键（MODEL-FIELD-MISSING）；子代理审整体模型划分是否合理（S3）。"),
        ("models[].id", "字符串", "测试模型编号。", "必填，格式 TM-数字（如 TM-1），六份文件全局唯一。", "脚本查格式与查重（ID-FORMAT / ID-DUP）；作为引用目标。"),
        ("models[].english_name", "字符串", "英文短名，供派生目录/文件名等机器标识使用。", "必填，^[a-z][a-z0-9_]*$（全小写、下划线分词）。", "脚本查正则形制（STRUCT-NAME）；落成与命名工具使用。"),
        ("models[].goal", "字符串", "这个模型要达成什么测试目的（一句话说明建模目标）。", "必填，非空字符串。", "脚本查非空；子代理审目标与测试依据是否吻合（S3）。"),
        ("models[].risk_level", "字符串", "模型对应风险级别标识。", "基线填「高/中」，非空字符串（取值集合若有白名单需在契约里定，本原型只查非空/保留字段）。", "子代理结合风险判断模型粒度是否够（S3）。"),
        ("models[].strategy", "对象", "测试策略摘要：本模型选了哪些测试技术、策略补充说明。", "必填对象，含 techniques，可选 note。", "脚本查 techniques（见下两行）。"),
        ("models[].strategy.techniques", "数组[字符串]", "声明本模型选用的测试技术名。", "必填非空数组，每个元素必须在 7 门白名单内（状态转移测试/判定表测试/分类树方法/等价类划分/组合测试/边界值分析/场景测试）。", "脚本查 7 门白名单（MODEL-TECH-WL）并与 model_form 对应（MODEL-TECH-MATCH）。"),
        ("models[].strategy.note", "字符串", "策略补充说明（例如为什么选这个覆盖方法、策略层面的备注），不存模型本体规则。", "可选字符串（建议字段；本模型有 strategy 对象时它可写空串或不写，本原型基线都写了）。", "脚本不查它的业务内容（不是模型本体规则）；子代理理解策略意图时参考。"),
        ("models[].model_form", "字符串", "模型本体的结构形态标识，决定这条模型对象允许出现哪套结构字段以及怎么校验。", "必填，7 值白名单：状态转移、判定表、分类树、等价类、组合、边界值、场景。", "脚本查白名单（MODEL-FORM）与字段白名单（MODEL-UNKNOWN-FIELD）；与 strategy.techniques 对应（MODEL-TECH-MATCH）。"),
        ("model_trace", "数组[对象]", "「依据 → 模型」追溯表：就是现行 文档模板.md 第八节规定的模型文档末尾那张「依据 → 模型」表改成 JSON 后的键名，回答「这个模型是按哪条依据建出来的」。", "文件顶层必填数组；每行写 basis（依据出处）与 tm_refs（模型编号）。", "脚本查 basis 非空、tm_refs 非空且引用的 TM 存在；不按它自动拉模型进审查范围（源码/依据变更连带规则归票 03/04）。"),
        ("model_trace[].basis", "字符串", "对应现行表第 1 列「依据的出处」：这段依据在哪里（模板要求写文档名加条目号或段落名）。", "必填非空字符串（原型示例写成了需求标题，后续字段题收紧格式）。", "脚本查非空；子代理据此回查测试依据审 S3。"),
        ("model_trace[].tm_refs", "数组[字符串]", "对应现行表第 2 列「模型编号」：照这段依据建出来的模型编号列表（原型用数组一行挂多个 TM，模板原文是一行一个编号、多行展开，留后续字段题统一）。", "必填非空数组，元素必须是 models 里存在的 TM id。", "脚本查非空与引用闭合（REF-DANGLING）。"),
        ("model_trace[].note", "字符串", "对应现行表第 3 列「说明」：这个模型取自这段依据的哪一部分、覆盖哪个方面（可顺笔写给人看的来源备注）。", "字符串，可空串（模板要求说明取自哪部分，是否强制非空留字段题定）。", "说明性文字，供阅读与语义审参考；不参与脚本自动匹配。"),
    ],
)

SHARED_CLASSES = (
    "跨 model_form 同名键：classes（等价类与边界值都用这个键名装数组，但里面元素结构不同）",
    [
        ("models[].classes", "数组[对象]", "数组容器名。model_form=等价类 时装等价类列表；model_form=边界值 时装有序取值区间列表。", "两种 model_form 下都必填非空数组；各自元素结构见对应分表。", "脚本按所在模型的 model_form 选用对应的内部校验函数。"),
        ("models[].classes[].id", "字符串", "元素编号。在等价类模型里是一个等价类的编号；在边界值模型里是一个有序区间的编号。", "必填非空字符串、同模型内唯一（如 EC-1 或 R-AMT）。", "脚本查非空与唯一（MODEL-EC-ID / MODEL-BV-RANGE）；边界值的 id 不进 TCOV，TCOV 引用的是 boundaries 的 id。"),
    ],
)

BY_FORM = {
    "状态转移": (
        "状态转移专属字段（model_form=状态转移）",
        [
            ("models[].states", "数组[字符串]", "有限状态集合：被测对象所有离散状态的名字。", "必填非空字符串数组、无重复（如 [\"待机\",\"已插卡\",\"已验证\",\"处理中\"]）。", "脚本查非空无重复（MODEL-STATES）；也是判断转换 from/to 合法性的取值域。"),
            ("models[].transitions", "数组[对象]", "状态转换（转移）列表，每个对象是一条有向转换。", "必填非空数组。", "脚本逐条查字段与唯一性；可导出模型元素就是这些转换。"),
            ("models[].transitions[].id", "字符串", "转换编号（如 T1、T2），供覆盖项 trace_refs 引用。", "必填字符串、模型内唯一。", "脚本查重（MODEL-EID-DUP）与引用闭合（REF-ELEMENT-DANGLING）；TCOV 的 element_ids 写它。"),
            ("models[].transitions[].from", "字符串", "起始状态：发生这条转换前所在的状态名。", "必填，必须是 states 里的一个状态名。", "脚本查在 states 内（MODEL-STATE-REF）。"),
            ("models[].transitions[].event", "字符串", "触发事件：什么事件触发了这次状态转换。", "必填非空字符串（如 \"插卡\"）。", "脚本查非空（MODEL-TRANS-FIELD）；与 from、guard 一起查重。"),
            ("models[].transitions[].guard", "字符串", "事件守护条件：事件发生时还必须满足的前提条件，才走这条转换。", "字符串，无条件可写空串 \"\"。", "参与 (from, event, guard) 唯一性判定（MODEL-TRANS-DUP）；条件业务合理性由 S3 审。"),
            ("models[].transitions[].to", "字符串", "结束状态：转换完成后进入的状态名。", "必填，必须是 states 里的一个状态名。", "脚本查在 states 内（MODEL-STATE-REF）。"),
            ("models[].transitions[].action", "字符串", "动作与输出：转换发生时测试项执行的动作或产生的输出。", "必填非空字符串（如 \"读取卡信息\"）。", "脚本查非空（MODEL-TRANS-FIELD）；内容是否符合依据由 S3 审。"),
        ],
    ),
    "判定表": (
        "判定表专属字段（model_form=判定表）",
        [
            ("models[].condition_stubs", "数组[对象]", "条件桩列表：判定表要考虑的输入条件（原因）定义。", "必填非空数组，每个含 id、name、values。", "脚本查桩非空与 id 唯一（MODEL-COND）。"),
            ("models[].condition_stubs[].id", "字符串", "条件桩编号（如 C1），对应 rules.conditions 字典里的键。", "必填字符串、条件桩内唯一。", "脚本查唯一；核对每条规则 conditions 的键集合是否刚好等于全部条件桩 id（MODEL-RULE-KEYS）。"),
            ("models[].condition_stubs[].name", "字符串", "条件名称（给人看的中文名，如 \"卡未挂失\"）。", "字符串（建议非空；id 作机械键）。", "读者/子代理看条件含义（S3）；机械比对用 id。"),
            ("models[].condition_stubs[].values", "数组[字符串]", "该条件允许取的值域（布尔条件写 [\"Y\",\"N\"]）。", "必填非空数组（脚本自动在其上并上合并符 \"-\" 作为合法条件取值）。", "脚本据此判规则 conditions 取值是否越域（MODEL-COND-VAL）。"),
            ("models[].action_stubs", "数组[对象]", "动作桩列表：判定表在条件满足后可能产生的输出动作（结果）定义。", "必填非空数组，每个含 id、name。", "脚本查桩非空与 id 唯一（MODEL-COND）。"),
            ("models[].action_stubs[].id", "字符串", "动作桩编号（如 A1），对应 rules.actions 字典里的键。", "必填字符串、动作桩内唯一。", "脚本查唯一；核对每条规则 actions 的键集合与全部动作桩一致（MODEL-RULE-KEYS）。"),
            ("models[].action_stubs[].name", "字符串", "动作名称（中文名，如 \"允许出钞\"）。", "字符串。", "读者/子代理看动作含义（S3）。"),
            ("models[].rules", "数组[对象]", "判定规则列表，每条规则对应判定表的一列。", "必填非空数组。", "脚本逐条做组合与取值校验；其中可行规则（infeasible=false）是可导出模型元素。"),
            ("models[].rules[].id", "字符串", "规则编号（如 R1、R4），对应文档里的「规则 N」。", "必填字符串、模型内唯一。", "脚本查重（MODEL-EID-DUP）；覆盖项一对一引用它（可行规则）。"),
            ("models[].rules[].conditions", "对象", "这条规则下各条件桩的取值表（字典：键=条件桩 id，值=该条件的取值）。", "必填对象；键集合必须与 condition_stubs 的 id 集合完全相同（不多不少）。", "脚本查键集合（MODEL-RULE-KEYS）与取值域（MODEL-COND-VAL）。"),
            ("models[].rules[].conditions.{条件桩id}", "字符串", "某个具体条件桩在这条规则里的取值（示例：\"C1\":\"Y\"）。", "取值须 ∈ 该条件桩 values ∪ {\"-\"}；\"-\" 是合并符，表示该条件在这条规则里无关紧要、同时管 Y 和 N。", "脚本查取值在值域内（MODEL-COND-VAL）；出现 \"-\" 时要求 merged_note 非空（MODEL-MERGED-NOTE）；组合字典查重（MODEL-RULE-DUP）。"),
            ("models[].rules[].actions", "对象", "这条规则下各动作桩的执行结果表（字典：键=动作桩 id，值=Y 或 N）。", "必填对象；键集合必须与 action_stubs 的 id 集合完全相同。", "脚本查键集合（MODEL-RULE-KEYS）与动作取值域（MODEL-ACT-VAL）。"),
            ("models[].rules[].actions.{动作桩id}", "字符串", "某个具体动作桩在这条规则里是否执行（示例：\"A1\":\"Y\" 执行，\"N\" 不执行）。", "可行规则（infeasible=false）只能写 \"Y\" 或 \"N\"；不可行规则（infeasible=true）允许写 \"-\" 表示无动作。", "脚本按 infeasible 分别判取值合法性（MODEL-ACT-VAL）。"),
            ("models[].rules[].infeasible", "布尔值", "标记这条判定规则是不是「不可行规则」（物理上凑不出这组条件组合）。", "必填布尔值：true 或 false（对应技术文件里规则栏标 * 的含义，JSON 用显式布尔字段）。", "脚本查必须为布尔（MODEL-INFEAS-FLAG）；决定动作取值域；true 时不进入可导出元素集合。"),
            ("models[].rules[].infeasible_reason", "字符串", "不可行规则的原因：为什么这组条件凑不到一起（注意：不可行覆盖项的 infeasible_reason 在 Test Case Specification.json 里，两处同名不同对象）。", "infeasible=true 时必填非空；infeasible=false 时写空串 \"\"。", "脚本查「标 true 就必须非空」（MODEL-INFEAS-REASON）；原因内容成不成立属建模语义（S3 模型层规则原因）。"),
            ("models[].rules[].merged_note", "字符串", "合并列说明：本条规则因写了「-」而同时管哪几种具体条件组合。", "可选字段名，但只要任一条件值为 \"-\" 就必须非空；没有 \"-\" 时可写空串或不写。", "脚本查「含 \"-\" 则 merged_note 非空」（MODEL-MERGED-NOTE）；说明写得准不准由 S6 语义判据审。"),
        ],
    ),
    "分类树": (
        "分类树专属字段（model_form=分类树）",
        [
            ("models[].tree", "对象（递归节点）", "分类树根节点（根是被测输入域，下一层是分类，再下一层是类别叶子，可继续递归子分类）。节点结构固定为 {id, label, children}：id=节点编号（字符串，全树唯一）；label=分类或类别名称（字符串，同一父节点下不重复）；children=子节点数组（叶节点写 []）。", "必填对象，含非空 children；叶节点 children 为 []。基线 JSON 里 tree 下出现的所有 id/label/children 都属于这一递归结构。", "脚本递归查 id 非空唯一、label 非空（MODEL-TREE-ID）、同一父节点下子节点 label 不重复（MODEL-TREE-DUP）、有叶子（MODEL-TREE-EMPTY）；叶节点（带 id/label 的对象）是可导出模型元素，TCOV 的 element_ids 引叶子 id。"),
        ],
    ),
    "等价类": (
        "等价类专属字段（model_form=等价类；数组名 classes 与 classes[].id 见上方「同名键」表）",
        [
            ("models[].classes[].stage", "字符串", "处理环节：这个等价类属于测试项的输入、内部处理还是输出环节。", "必填，三值之一：\"输入处理\"、\"内部处理\"、\"输出处理\"。", "脚本查三值枚举（MODEL-EC-STAGE）。"),
            ("models[].classes[].group", "字符串", "所属分组名：该等价类属于哪个输入/输出参数（如 \"取款金额\"）。", "必填非空字符串。", "脚本查非空（MODEL-EC-COND）；分组归类合理性由 S3 审。"),
            ("models[].classes[].kind", "字符串", "等价类有效性：这个等价类代表合法输入还是非法输入。", "必填，二值：\"有效\" 或 \"无效\"。", "脚本查二值（MODEL-EC-KIND）。注意与场景 scenarios[].kind 同名不同义，见易混表。"),
            ("models[].classes[].condition", "字符串", "等价类取值条件：满足什么条件的输入落在这个等价类里。", "必填非空字符串（如 \"0 < 金额 ≤ 50000\"）。", "脚本查非空（MODEL-EC-COND）；条件边界与互斥穷尽的业务合理性由 S3 审。等价类与 TCOV 一对一引用其 id。"),
        ],
    ),
    "组合": (
        "组合专属字段（model_form=组合）",
        [
            ("models[].strength", "字符串", "组合测试覆盖档位（本模型选哪种组合强度）。", "必填，四值之一：\"完全组合\"、\"成对测试\"、\"单一选择\"、\"基本选择\"。", "脚本查四值（MODEL-CT-STRENGTH）；与 base_values 联动。"),
            ("models[].parameters", "数组[对象]", "参数取值表（P-V 对来源）：列出参与组合的每个参数（P）及其可选值（V）。", "必填非空数组，每个含 id、name、values。", "脚本查非空与唯一（MODEL-CT-PARAM）；脚本把每个参数的每个值展开成一个可导出模型元素 P-V 对。"),
            ("models[].parameters[].id", "字符串", "参数编号（如 P1、P2），内部标识用。", "必填字符串、参数间唯一。", "脚本查唯一（MODEL-CT-PARAM）。"),
            ("models[].parameters[].name", "字符串", "参数名称（如 \"渠道\"、\"卡种\"），同时用于拼 P-V 对元素 id。", "必填字符串、参数间 name 唯一（脚本要求唯一以让「参数名=值」作为无歧义元素 id）。", "脚本查 name 唯一（MODEL-CT-PARAM）；TCOV 的 element_ids 引形如 \"渠道=本行\" 的元素 id。"),
            ("models[].parameters[].values", "数组[字符串]", "该参数的候选取值列表（值域有限且可控）。", "必填非空数组、值不重复。", "脚本查非空无重复（MODEL-CT-PARAM）。"),
            ("models[].constraints", "数组[对象]", "参数取值之间的约束列表（哪些参数值不能凑在一起）；无约束写空数组 []。", "数组（本模型必填该键，无约束时为 []），每项含 id、forbid、reason。", "脚本查结构（MODEL-CT-CON）并用 forbid 判定覆盖项组合是否违禁。"),
            ("models[].constraints[].id", "字符串", "约束编号（如 CON-1）。", "必填非空字符串、约束间唯一。", "脚本查非空唯一（MODEL-CT-CON）。"),
            ("models[].constraints[].forbid", "对象", "禁止的参数取值组合（字典：键=参数 name，值=该参数的一个 value）。只要一条覆盖项组合包含了这里列的全部键值对，就命中禁止约束。", "非空对象；每个键必须是已声明的 parameters[].name，每个值必须在对应参数的 values 里。", "脚本查 forbid 合法性（MODEL-CT-CON）；查每条 TCOV 组合若命中 forbid 就必须 status=infeasible 且有原因，否则报 MODEL-COMB-CONSTRAINT。"),
            ("models[].constraints[].reason", "字符串", "这条约束存在的原因（如 \"跨行通道暂不受理信用卡取现\"）。", "必填非空字符串。", "脚本查非空（MODEL-CT-CON）；理由真不真由 S3/S1 语义判据审。"),
        ],
    ),
    "边界值": (
        "边界值专属字段（model_form=边界值；数组名 classes 与 classes[].id 见上方「同名键」表）",
        [
            ("models[].boundary_method", "字符串", "边界值识别方法：用二值还是三值边界（注意这不是覆盖档位，方法定了每边界出几个点）。", "必填，二值之一：\"二值边界\" 或 \"三值边界\"。", "脚本查二值枚举（MODEL-BV-METHOD）。"),
            ("models[].classes[].name", "字符串", "有序区间的名称（如 \"单笔取款金额（元）\"）。", "字符串（描述该区间对应哪个输入量）。", "读者与子代理识别区间含义（S3）。"),
            ("models[].classes[].min", "数值（整数或小数）", "有序区间的下边界值。", "必填数值，且 min ≤ max。", "脚本查数值类型与 min<=max（MODEL-BV-RANGE），并作为 lower 边界的标准 value。"),
            ("models[].classes[].max", "数值（整数或小数）", "有序区间的上边界值。", "必填数值，且 min ≤ max。", "脚本查数值类型与范围（MODEL-BV-RANGE），并作为 upper 边界的标准 value。"),
            ("models[].classes[].step", "数值（整数或小数）", "最小增量步长（边界外一个增量距离的值 = 边界值 ± step）。", "必填数值且 > 0。", "脚本查 step>0（MODEL-BV-RANGE）；算「边界外值」时用它（单步语义审可读）。"),
            ("models[].boundaries", "数组[对象]", "边界列表：每个需要测试的边界（区间的下边界或上边界）一条记录。", "必填非空数组，每项含 id、class_id、side、value。", "脚本逐条查归属与数值（见下四行）；boundaries 就是可导出模型元素（TCOV 的 element_ids 引它）。"),
            ("models[].boundaries[].id", "字符串", "边界编号（如 B-MIN、B-MAX），供覆盖项引用。", "必填字符串、模型内唯一。", "脚本查非空唯一（MODEL-BV-ID）与 TCOV 引用闭合。"),
            ("models[].boundaries[].class_id", "字符串", "该边界属于哪个区间（引用 models[].classes[].id）。", "必填，值必须是 classes 里存在的区间 id。", "脚本查引用存在（MODEL-BV-REF）。"),
            ("models[].boundaries[].side", "字符串", "该边界是区间的下边界还是上边界。", "必填，二值：\"lower\"（下边界）或 \"upper\"（上边界）。", "脚本查二值（MODEL-BV-SIDE）并据此选 min 或 max 核对 value。"),
            ("models[].boundaries[].value", "数值", "边界上的具体数值（必须与所属区间的 min 或 max 一致）。", "必填数值；side=lower 时必须等于区间 min，side=upper 时必须等于区间 max。", "脚本查数值相等（MODEL-BV-VALUE），防止边界标签和区间数值写歪。"),
        ],
    ),
    "场景": (
        "场景专属字段（model_form=场景）",
        [
            ("models[].actors", "数组[对象]", "参与者列表：与测试项发生交互的角色（用户 U、ATM 系统 S、外部系统等）。", "必填非空数组，每项含 id、name。", "脚本查非空、id 非空唯一（MODEL-SC-ACTOR）。"),
            ("models[].actors[].id", "字符串", "参与者代号（如 \"U\" 用户、\"S\" 系统），被 steps[].actor 引用。", "必填字符串、唯一。", "脚本查唯一并作为 actor 合法取值域。"),
            ("models[].actors[].name", "字符串", "参与者名称说明（如 \"用户\"、\"ATM 系统\"）。", "字符串。", "读者与子代理理解角色含义（S3）。"),
            ("models[].steps", "数组[对象]", "交互动作库：模型中所有可引用的动作步骤定义（每个动作带唯一 id 和发出者）。", "必填非空数组，每项含 id、actor、action。", "脚本查非空、id 唯一（MODEL-SC-STEP）。"),
            ("models[].steps[].id", "字符串", "动作编号（如 U1、S1、S4），供场景 step_ids 引用。", "必填字符串、全模型 steps 内唯一。", "脚本查唯一并作为场景 step_ids 的合法取值域（MODEL-SC-STEP）。"),
            ("models[].steps[].actor", "字符串", "动作发出者：这个动作是用户做的还是系统做的。", "必填，必须是 actors[].id 里的一个值。", "脚本查在 actors 内（MODEL-SC-ACTOR）。"),
            ("models[].steps[].action", "字符串", "动作内容描述（如 \"输入密码\"、\"提示密码错误并退卡\"）。", "必填非空字符串。", "脚本查非空（MODEL-SC-STEP）；动作描述准确性由 S3 审。"),
            ("models[].scenarios", "数组[对象]", "场景列表：由动作 id 组成的一条条主场景或备选场景序列，每个场景是可导出模型元素。", "必填非空数组，每项含 id、kind、title、step_ids。", "脚本逐场景校验；TCOV 的 element_ids 引 scenarios[].id。"),
            ("models[].scenarios[].id", "字符串", "场景编号（如 SC-1、SC-2），供覆盖项引用。", "必填字符串、场景间唯一。", "脚本查非空唯一（MODEL-SC-ID）与引用闭合。"),
            ("models[].scenarios[].kind", "字符串", "场景类型：主场景（典型流程）还是备选场景（分支/异常/错误处理）。", "必填，二值：\"主场景\" 或 \"备选场景\"；全模型至少要有一个主场景。", "脚本查二值与至少一个主场景（MODEL-SC-MAIN）。注意与等价类 classes[].kind 同名不同义。"),
            ("models[].scenarios[].title", "字符串", "场景标题（一句话概括这条场景干什么，如 \"正常取款主流程\"）。", "必填非空字符串。", "脚本查非空（MODEL-SC-STEP）。"),
            ("models[].scenarios[].step_ids", "数组[字符串]", "组成这条场景的交互序列：按先后顺序列出 steps 里的动作 id。", "必填非空字符串数组，每个元素必须在 steps[].id 里。", "脚本查非空与 id 闭合（MODEL-SC-STEP）；序列顺序在业务上对不对由 S3 审。"),
        ],
    ),
}

EXTRA_OPTIONAL_MODEL = (
    "豁免与条件字段（excluded_reason、base_values，来自 B2b 与 D18b 真实文档扫描）",
    [
        ("models[].<可导出元素>.excluded_reason", "字符串", "「本模型元素不导出为覆盖项」的豁免理由。挂在 transitions[] / 分类树叶子 / boundaries[] / scenarios[] 等元素对象上（判定表可行规则与等价类不允许用它豁免一对一）。本行由 B2b 场景真实文档里的 models[].transitions[].excluded_reason 归一扫描而来。", "可选；元素没被任何 TCOV 引用时必须写非空（否则报 MODEL-EXPORT-GAP 退 1）。", "脚本查非空并在报告末尾单列豁免清单；理由是否成立由语义判据 S2 审。"),
        ("models[].base_values", "对象", "组合「基本选择」档位的基本值表（键=参数 name，值=基本取值），例如 {\"渠道\":\"本行\",\"卡种\":\"借记卡\"}。本行来自 D18b 场景真实文档扫描。", "可选键；仅当 strength=\"基本选择\" 时必填，且每个参数都要配 ∈ values 的合法基本值。", "脚本查基本选择档位必填且值合法（MODEL-CT-BASE）。"),
    ],
)

# ------------------------------------------------------------ 其余五份 JSON

CASE_TABLES = [
    ("Test Case Specification.json — 覆盖项（coverage_items）与追溯", [
        ("coverage_items", "数组[对象]", "测试覆盖项清单：每条覆盖项是某项技术从模型导出的一个待覆盖点。", "必填数组（按覆盖率口径非空）。", "脚本查元素 id、字段与对应表；清单长度扣不可行即 T。"),
        ("coverage_items[].id", "字符串", "覆盖项编号（如 TCOV-1），对应表用它关联用例。", "必填，格式 TCOV-数字、全局唯一。", "脚本查唯一与对应表闭合（COV-MAP-DANGLING 等）。"),
        ("coverage_items[].english_name", "字符串", "覆盖项英文短名（供命名派生等）。", "字符串（建议按 ^[a-z][a-z0-9_]*$；本原型对 TCOV 未强制 english_name 正则，与 TC/TM 一致可后续统一）。", "命名派生使用。"),
        ("coverage_items[].description", "字符串", "覆盖项描述：这条覆盖项具体要覆盖什么（如规则内容、类别组合、边界点值）。不可行覆盖项的描述里也可带说明。", "必填非空字符串。", "脚本查非空（STRUCT-MISSING）；子代理读它理解覆盖意图（S4/S6）。"),
        ("coverage_items[].risk_level", "字符串", "覆盖项风险级别。", "基线填「高/中」字符串（本原型未强制非空，与 TM 对齐可在契约定必填）。", "子代理参考风险审优先级与粒度（S3）。"),
        ("coverage_items[].technique", "字符串", "本条覆盖项按哪门测试技术导出（决定覆盖率 T 按哪门技术分组统计）。", "必填，7 门白名单之一；必须与所引模型 model_form 对应的技术一致。", "脚本查 7 门白名单（COV-TECH-WL）与模型技术一致（MODEL-COV-TECH）。"),
        ("coverage_items[].variant", "字符串", "覆盖档位名（为区分不同覆盖档位预留的字段，如 0-switch、成对测试）。", "字符串；无档位技术或不分档统计时留空串 \"\"。基线里统一写了空串（档位实际写在模型 strength 或 strategy 里）——档位究竟写哪一处归 T4 定，避免两处维护。", "脚本本版只透传/分组预留（本原型 cov_summary 按 technique 分组，未按 variant 再拆组）。"),
        ("coverage_items[].trace_refs", "数组[对象]", "模型追溯引用：本条覆盖项来自哪个模型的哪几个元素。每条结构 {tm_ref, element_ids}。", "必填非空数组。", "脚本查非空（STRUCT-MISSING）、引用闭合与导出对账。"),
        ("coverage_items[].trace_refs[].tm_ref", "字符串", "被引用的模型编号（对应 Test Model Specification.json 里的 TM id）。", "必填，必须是存在的 TM id。", "脚本查模型存在（REF-DANGLING）。"),
        ("coverage_items[].trace_refs[].element_ids", "数组[字符串]", "被引用的模型元素编号列表：转换 id / 规则 id / 叶子类别 id / 等价类 id / P-V 对 id（如 \"渠道=本行\"）/ 边界 id / 场景 id。", "必填非空数组，每个 id 在该模型可导出元素里；判定表/等价类只能写 1 个（一对一）；分类树/组合可写多个表示组合。", "脚本查元素存在（REF-ELEMENT-DANGLING）、不可行规则禁引（MODEL-INFEAS-EXPORTED）、一对一基数（MODEL-COV-CARDINALITY）、组合约束（MODEL-COMB-*）。"),
        ("coverage_items[].infeasible_reason", "字符串", "覆盖项不可行原因：这条已导出的覆盖项为什么执行不了（用于「不可行留在清单里扣 T」的技术，如边界值/组合约束）。判定表不可行规则不在清单里，不写这里。", "字符串，可空串；非空时必须与对应表 status=infeasible 联动。", "脚本查它与 status 一致、status=infeasible 时非空（INFEAS-*）并从 T 扣除；理由真伪由 S1 审。"),
    ]),
    ("Test Case Specification.json — 测试用例（cases 与 common_preconditions）", [
        ("cases", "数组[对象]", "测试用例清单（TC 条目）。", "必填数组。", "脚本查字段、引用、对应表与规程排入。"),
        ("common_preconditions", "字符串", "全部用例共享的公共前置条件（可抽出来不逐条重复写）。", "字符串（基线非空）。", "供阅读与执行落成参考；本原型只查是字符串。"),
        ("cases[].id", "字符串", "用例编号（如 TC-1）。", "必填，格式 TC-数字、全局唯一。", "脚本查唯一与引用闭合。"),
        ("cases[].english_name", "字符串", "用例英文短名，用于派生测试目录名。", "必填，^[a-z][a-z0-9_]*$。", "脚本查正则（STRUCT-NAME）；编号/派生目录用。"),
        ("cases[].goal", "字符串", "测试目标：这条用例验证什么。", "必填非空字符串。", "脚本查非空；子代理审目标与覆盖项匹配（S4）。"),
        ("cases[].risk_level", "字符串", "用例风险级别。", "字符串（基线「高/中」）。", "参考信息。"),
        ("cases[].preconditions", "字符串", "该用例自己的前置条件（执行前必须满足的状态）。", "字符串（基线非空；若写了 ENV-数字 或 TC-数字，对应引用数组必须也写它）。", "脚本查 REF-BODY（正文写了编号就要进 env_refs / pre_tc_refs）。"),
        ("cases[].input", "字符串", "输入数据与操作描述（给什么输入、做什么操作）。", "必填非空字符串；写了 DATA-数字 时 data_refs 必须包含。", "脚本查非空与 REF-BODY（DATA 编号对齐）；输入是否真能触发覆盖项由 S4 审。"),
        ("cases[].expected", "字符串", "预期结果：执行后应观察到什么才算通过。", "必填非空字符串。", "脚本只查非空；预期与测试依据一致、能否判出覆盖项对错由 S4 语义判据审。"),
        ("cases[].assertion_layer", "字符串", "断言层（判定结果靠哪一层信息）：看最终输出就能判，还是必须读执行过程。", "必填，二值：\"落在输出上\" 或 \"要读执行过程\"。", "脚本查二值（STRUCT-LAYER），并与排入它的规程 executor 配对（REF-EXEC-LAYER）。"),
        ("cases[].data_refs", "数组[字符串]", "本用例用到的测试数据编号列表（引用 DATA 文件里的 DATA id）。", "数组（可空）；每个元素须存在于 DATA 清单，正文写了的 DATA 编号也须在此。", "脚本查引用闭合（REF-DANGLING）与正文一致（REF-BODY）。"),
        ("cases[].env_refs", "数组[字符串]", "本用例依赖的环境编号列表（引用 ENV 文件里的 ENV id）。", "数组（可空）；元素须存在于 ENV 清单，前置条件写了的 ENV 编号须在此。", "脚本查引用闭合与 REF-BODY。"),
        ("cases[].pre_tc_refs", "数组[字符串]", "前置用例编号列表：执行本用例前必须先跑过哪些 TC。", "数组（可空）；元素须为存在的 TC id，前置条件写了的 TC 编号须在此。", "脚本查引用闭合（含不查重自己——本原型查存在性）与 REF-BODY。"),
    ]),
    ("Test Case Specification.json — 覆盖项↔用例对应表（coverage_map）", [
        ("coverage_map", "数组[对象]", "覆盖项与用例的对应关系清单（每条覆盖项一行，明确它是 covered、infeasible 还是 uncovered）。", "必填数组；每个 TCOV 恰好一行（不多不少）。", "脚本查每 TCOV 有且仅有一行（COV-MAP-DUP / COV-MAP-MISSING / COV-MAP-DANGLING）。"),
        ("coverage_map[].tcov", "字符串", "这一行对应哪条覆盖项。", "必填，存在的 TCOV id。", "脚本查存在且不重复。"),
        ("coverage_map[].status", "字符串", "覆盖结清状态：已被用例覆盖 / 不可行结清 / 尚未覆盖。", "必填，三值：\"covered\"、\"infeasible\"、\"uncovered\"。", "脚本查三值（INFEAS-STATUS）及与 tc_refs、infeasible_reason 联动（INFEAS-TC / INFEAS-REASON / COV-EMPTY-REFS / INFEAS-MISMATCH）。"),
        ("coverage_map[].tc_refs", "数组[字符串]", "覆盖这条覆盖项的用例编号列表。status=infeasible 时写空数组；covered 时至少一个 TC。", "数组；引用已存在的 TC id；每个 TC 至少要出现在某一行的 tc_refs 里（不允许孤儿 TC）。", "脚本查引用闭合、TC 被使用（COV-ORPHAN-TC）、status=covered 时用于算 N。"),
    ]),
]

PROC_TABLE = (
    "Test Procedure Specification.json（测试规程与批次）",
    [
        ("procedures", "数组[对象]", "测试规程列表：规定用例按什么顺序、由谁（执行器）执行、何时停。", "必填非空数组。", "脚本查字段、引用与执行器配对。"),
        ("procedures[].id", "字符串", "规程编号（如 TP-1）。", "必填，TP-数字、唯一。", "脚本查唯一与引用闭合。"),
        ("procedures[].english_name", "字符串", "规程英文短名。", "字符串。", "命名参考。"),
        ("procedures[].goal", "字符串", "规程目的（这批规程要达成什么）。", "字符串。", "阅读参考。"),
        ("procedures[].risk_level", "字符串", "规程风险级别。", "字符串。", "参考信息。"),
        ("procedures[].executor", "字符串", "规程执行器：这批用例由脚本、控制器还是子代理跑。", "必填，三值：\"脚本\"、\"控制器\"、\"子代理\"。", "脚本查枚举（STRUCT-EXEC）并与 ordered_tc_refs 里 TC 的 assertion_layer 配对：脚本↔落在输出上；控制器/子代理↔要读执行过程（REF-EXEC-LAYER）。"),
        ("procedures[].change_scope", "字符串", "执行对环境的改动范围：只读还是会在环境里写状态。", "必填，二值：\"只读\" 或 \"会写\"。", "脚本查二值（STRUCT-EXEC）。"),
        ("procedures[].startup", "字符串", "启动规程：执行这批用例前如何启动/准备环境。", "必填非空字符串。", "脚本查非空（STRUCT-MISSING）。"),
        ("procedures[].ordered_tc_refs", "数组[字符串]", "有序用例列表：本规程按什么顺序执行哪些 TC。", "必填非空数组，每个必须是存在的 TC id；每条 TC 至少排进一个规程。", "脚本查非空、引用闭合、执行器层配对、无漏排 TC（REF-TP-MISSING）。"),
        ("procedures[].relation", "字符串", "与其它规程的先后/依赖关系说明（如 \"先于 TP-2\"）。", "字符串。", "供调度阅读；业务顺序合理性由子代理审。"),
        ("procedures[].stop_condition", "字符串", "停止条件：出现什么情况就中止本规程。", "必填非空字符串。", "脚本查非空（STRUCT-MISSING）。"),
        ("procedures[].env_refs", "数组[字符串]", "本规程依赖的环境编号列表。", "数组，引用存在的 ENV id。", "脚本查引用闭合。"),
        ("procedures[].data_refs", "数组[字符串]", "本规程准备/使用的测试数据编号列表。", "数组，引用存在的 DATA id。", "脚本查引用闭合。"),
        ("procedures[].tp_refs", "数组[字符串]", "本规程关联的其它规程编号（如先后衔接的 TP）。", "数组，引用存在的 TP id。", "脚本查引用闭合。"),
        ("batches", "数组[对象]", "批次清单：把规程落成到评测/测试目录时的分批安排（每批对应哪个规程、落到哪）。", "数组，每项含 batch、tp_ref、target、note。", "本原型只登记结构，未做批次-规程强一致检查（如需机械判可在契约里定）。"),
        ("batches[].batch", "字符串", "批次名称（如 \"脚本批\"）。", "字符串。", "阅读参考。"),
        ("batches[].tp_ref", "字符串", "该批次执行的规程编号。", "字符串（指向 TP id）。", "读者/落地方案用。"),
        ("batches[].target", "字符串", "该批次产物/测试落点目录（如 tests/ 或 cases/）。", "字符串。", "落地方案参考。"),
        ("batches[].note", "字符串", "批次补充说明。", "字符串。", "阅读参考。"),
    ],
)

DATA_TABLE = (
    "Test Data Requirements.json（测试数据要求）",
    [
        ("data_items", "数组[对象]", "测试数据条目清单（各 TC 和 TP 用 data_refs 引用它）。", "必填数组。", "脚本查 id 唯一、字段非空与引用闭合。"),
        ("data_items[].id", "字符串", "数据编号（如 DATA-1）。", "必填，DATA-数字、全局唯一。", "脚本查唯一与引用闭合。"),
        ("data_items[].english_name", "字符串", "数据英文短名。", "必填非空字符串（英文命名建议同形制）。", "命名与引用可读性。"),
        ("data_items[].description", "字符串", "这条测试数据是什么、要满足什么要求（账号状态、数值等描述）。", "必填非空字符串。", "脚本查非空（STRUCT-MISSING）；数据是否满足用例需求由 S4 审。"),
        ("data_items[].reset_requirement", "字符串", "数据复位要求：用例之间怎么恢复这条数据（如 \"用例间恢复余额\"）。", "必填非空字符串（无需复位可写 \"无需\"）。", "脚本查非空（STRUCT-MISSING）。"),
    ],
)

ENV_TABLE = (
    "Test Environment Requirements.json（测试环境要求）",
    [
        ("environment_items", "数组[对象]", "测试环境条目清单（TC 和 TP 用 env_refs 引用）。", "必填数组。", "脚本查 id 唯一、字段非空与引用闭合。"),
        ("environment_items[].id", "字符串", "环境编号（如 ENV-1）。", "必填，ENV-数字、全局唯一。", "脚本查唯一与引用闭合。"),
        ("environment_items[].english_name", "字符串", "环境英文短名。", "必填非空字符串。", "命名参考。"),
        ("environment_items[].item_name", "字符串", "环境项名称（如 \"ATM 模拟器环境\"）。", "必填非空字符串。", "脚本查非空（STRUCT-MISSING）。"),
        ("environment_items[].description", "字符串", "环境配置要求描述（版本、依赖、可达性等）。", "必填非空字符串。", "脚本查非空；环境要求是否够用由子代理审。"),
    ],
)

_DEC_FIELDS = [
    ("id", "字符串", "决策记录编号（如 DEC-1）。", "必填，DEC-数字、全局唯一；两块合起来编号须从 1 起连续不断号。", "脚本查全局唯一与连号（DEC-GAP）。"),
    ("step", "字符串", "决策发生在第几步。", "必填，形如 \"第 0 步\" 到 \"第 6 步\"。", "脚本查格式正则（STRUCT-DEC-STEP）。"),
    ("decision", "字符串", "决定了什么（一句话写清结论）。", "必填非空字符串。", "脚本查非空；--base 时属于被保护的五栏之一，旧条改动报 DEC-MOD。"),
    ("alternatives", "字符串", "考虑过的其他做法/备选方案（写「考虑过的其他做法」，不写空话）。", "必填非空字符串。", "脚本查非空；--base 五栏比对之一（DEC-MOD）。"),
    ("rationale", "字符串", "依据：为什么这么定。", "必填非空字符串。", "脚本查非空；--base 五栏比对之一（DEC-MOD）。"),
    ("source", "字符串", "这条决策依据的来源类别（也是划分两块的依据）。", "必填三值：\"用户给的\"、\"从测试项推的\"、\"技能定的\"。", "脚本查三值（DEC-SOURCE）与分块一致（DEC-BLOCK）；--base 五栏比对之一。"),
]
DEC_TABLE = (
    "Decision Basis.json（决策依据：用户决策块 + 模型决策块）",
    [("user_decisions", "数组[对象]", "用户决策块：来源是「用户给的」的决策放这里。", "数组，每项含下列 id/step/decision/alternatives/rationale/source 六字段。", "脚本查每项 source 必须为「用户给的」（DEC-BLOCK）。"),
     ("model_decisions", "数组[对象]", "模型决策块：来源不是用户给的（技能定的、从测试项推的）决策放这里。旧条只增不改保护的就是这一块。", "数组，字段结构同 user_decisions。", "脚本查每项 source 不能是「用户给的」（DEC-BLOCK）；--base 时比对这块旧条五栏（DEC-MOD / DEC-DEL）。")]
    + [("user_decisions[]." + f, t, "[用户决策] " + d, v, u) for f, t, d, v, u in _DEC_FIELDS]
    + [("model_decisions[]." + f, t, "[模型决策] " + d, v, u) for f, t, d, v, u in _DEC_FIELDS]
)

# 易混字段对照表
CONFUSING = [
    ("model_trace vs trace_refs", "model_trace 在模型文件里，按「需求/测试依据 → 导出了哪几个 TM」追溯（basis + tm_refs），粗粒度到模型；trace_refs 在每条覆盖项上，按「覆盖项 ← 来自哪个 TM 的哪几个具体元素」追溯（tm_ref + element_ids），细粒度到转换/规则/类别。前者回答「这模型是哪条需求要的」，后者回答「这条覆盖项对应模型里哪几行」。"),
    ("model_form vs strategy.techniques vs coverage_items[].technique", "model_form 是「模型 JSON 用哪种字段格式存」；strategy.techniques 是「建模选了哪门测试技术」；两者强绑定（状态转移 model_form ↔ 状态转移测试 techniques）。coverage_items[].technique 是「这条覆盖项按哪门技术导出」，既决定它归哪门技术检查导出规则，也决定覆盖率 T 按哪门分组；任何模型的覆盖项 technique 都必须与所引模型 model_form 对应的技术一致（MODEL-COV-TECH），TCOV 也不能跨技术引用别的模型元素。"),
    ("infeasible（模型规则上） vs infeasible_reason vs status=\"infeasible\" vs excluded_reason", "四种「不测/不导出」分得很清：① 判定表规则凑不出条件：在模型 rules[] 上写 infeasible=true 和 infeasible_reason，根本不导出为 TCOV（导出会被 MODEL-INFEAS-EXPORTED 拦下），T 自然不含它；② 已导出的覆盖项物理执行不了（如边界外增量为 0）：在覆盖项清单里保留该 TCOV、写 TCOV 的 infeasible_reason，并在 coverage_map 里把该行 status 写成 \"infeasible\"、tc_refs 写 []，脚本把它从 T 里扣掉；③ 模型某个元素（如转换 T3）不需单独导成覆盖项（已由别处覆盖）：在模型该元素对象上写 excluded_reason（豁免字段），脚本允许它不被 TCOV 引用并把豁免列出来；④ 普通还没配用例的覆盖项：status 写 \"uncovered\"（欠测，N<T 会报 COV-NOT-MET，不能当不可行蒙混）。"),
    ("同名不同义的键：kind 与 classes", "kind 在等价类 classes[] 里是有效性（有效/无效），在场景 scenarios[] 里是场景类型（主场景/备选场景）；classes 在等价类模型里是等价类数组、在边界值模型里是有序区间数组。因为二者只出现在不同 model_form 的模型里，脚本按 model_form 分派不会判错。但如果你觉得字段名本身也该区分开（例如场景改用 scenario_kind、边界值区间数组改用 intervals），现在定 T1 时一句话就能改，属于纯命名调整。"),
    ("TCOV 的 variant vs 组合模型的 strength", "variant 本意是覆盖档位标识，但基线样本里 TCOV.variant 全填了空串、档位信息写在组合模型 strength（以及状态转移 strategy.note）里。同一信息两边放容易漏同步。归 T4（覆盖档位与 T 分组口径）统一：要么删掉 TCOV.variant 只从模型/策略读档位，要么强制 TCOV.variant 必填并作为分组依据——本次字典如实标出，不在 T1 私自拍。"),
]


def model_sections():
    return [
        MODEL_COMMON,
        SHARED_CLASSES,
        BY_FORM["状态转移"],
        BY_FORM["判定表"],
        BY_FORM["分类树"],
        BY_FORM["等价类"],
        BY_FORM["组合"],
        BY_FORM["边界值"],
        BY_FORM["场景"],
        EXTRA_OPTIONAL_MODEL,
    ]


def all_sections():
    return {
        "model": model_sections(),
        "case": CASE_TABLES,
        "proc": [PROC_TABLE],
        "data": [DATA_TABLE],
        "env": [ENV_TABLE],
        "dec": [DEC_TABLE],
    }


def verify(docs, extra_models=()):
    """校验各文件主字段表覆盖实际扫描路径（含合并扫描的真实场景模型文档）：0 遗漏、0 虚构、0 重复登记。"""
    scanned = scan_fields(docs, extra_models)
    report = {}
    for fk, secs in all_sections().items():
        registered = []
        for title, rows in secs:
            for row in rows:
                assert len(row) == 5, "行不是五列：%r" % (row,)
                registered.append(row[0])
        reg_set = set(registered)
        dup = sorted({x for x in registered if registered.count(x) > 1})
        missing = sorted(scanned[fk] - reg_set)
        extra = sorted(reg_set - scanned[fk])
        assert not dup and not missing and not extra, "%s 字段字典校验失败：重复=%s 遗漏=%s 虚构=%s" % (fk, dup, missing, extra)
        report[fk] = len(scanned[fk])
    return report

