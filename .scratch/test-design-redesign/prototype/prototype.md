# 原型：六个 JSON 源（不产 .md 视图）——字段契约与读写方式

**这个原型要回答什么问题**：在已定「六个 JSON 源作唯一真相、不常驻产 `.md`、也不做导出脚本」之后：
1. 六份 JSON 各自怎么摆字段（票 02 子问题 4）：自由格式的「测试模型」本体、策略摘要、引用、不可行、有序执行列表、批次、数据正文、DEC 两块各放哪个字段；
2. 没有 `.md` 后，机械检查单入口、编号发号与目录名派生、git 版本链审查包（全量与增量都走 git）、`skill-upper` 读什么与落成对账怎么工作（票 02 子问题 5 与 skill-upper 纳入范围后的交接）；
3. 候选取舍清单 T1–T12 按哪一项拍。

**边界声明**：原型是 throwaway 探索，只放在 `.scratch/test-design-redesign/prototype/`，没有改 `plugin/`、没有改 `skill-upper` 源仓库。`plugin/` 里的现行脚本只在对照组里被只读运行。正式契约以票 02 的 `## Answer` 为准。

**真实运行说明**：本文件所有命令、退出码、输出文字、目录列表、包规模都由 `python build_demo.py` 真实执行子进程产出，写入 `records.json` 后由 `python render_steps.py` 渲染。本子集只做机械检查、版本链与对账，不含子代理语义复查环节，没有任何模拟的子代理回复；判据文件用占位文本。

**重跑**：在 `prototype/` 目录执行 `python build_demo.py && python render_steps.py`。

## 一、本原型依据的已定前提

- 源与视图（2026-12-30 用户：「按推荐定：六个 JSON 源，不常驻 .md，不需要导出。先出个原型」）：六个 JSON 文件名沿用旧六个英文名换 `.json` 后缀；不常驻产 `.md`，也不做导出 `.md` 的脚本。
- skill-upper 纳入范围、不作限制（2026-12-30 用户）：允许改 `C:/Study/skill-up/skills/skill-upper` 源仓库让它改读 JSON；本机安装副本（`.agents` 与 `.claude` 链接）不直接改。
- 整个 skill 按 git 做增量，全量也用 git（2026-12-30 用户）：已记票 03 Comments（选 A），等票 03 解锁写 Answer。本原型把全量也用 git 区间落到了审查包上。
- 票 07 已定：完成准则固定 100%，脚本算 T（扣不可行）与 N 判 `N == T`，C 只显示；删判据 7 与子代理覆盖率结果段；DEC 两块保留、模型决策只增不改、1 起连号、`git show BASE:...` 比；不可行结构归脚本、理由留语义判据；`check` 单入口退出码 0/1/2、`--rules` 全列。
- 范围对账归脚本但口径归票 04：本原型 `check` 未实现范围对账，只在 `--rules` 里注明，不把票 04 未拍口径塞进原型当事实。
- 移除「用户直接改文档」（map Notes 前提 1）：全部由模型驱动修改 JSON。

## 二、六份 JSON 全文与字段对照

### Test Model Specification.json

```json
{
  "models": [
    {
      "id": "TM-1",
      "english_name": "login_state",
      "goal": "覆盖登录与口令错误的状态转换",
      "risk_level": "高",
      "strategy": {
        "techniques": [
          "状态转移测试"
        ],
        "note": "按 N=1 转换覆盖选状态转换；口令长度边界另用边界值分析补充（TM-2）"
      },
      "model_body": "| 转换 | 起始状态 | 事件 | 结束状态 | 动作与输出 |\n|---|---|---|---|---|\n| T1 | 未登录 | 输入正确口令 | 已登录 | 建立会话并返回令牌 |\n| T2 | 已登录 | 退出登录 | 未登录 | 清除会话 |\n| T3 | 未登录 | 输入错误口令 | 未登录 | 返回口令错误提示 |\n\n状态变量只有两个取值：未登录、已登录；不含锁定状态（本期用户不纳入锁定，见 DEC-1 的相邻决策）。"
    },
    {
      "id": "TM-2",
      "english_name": "password_length_boundaries",
      "goal": "覆盖口令长度的有效边界与越界值",
      "risk_level": "中",
      "strategy": {
        "techniques": [
          "边界值分析"
        ],
        "note": "长度下限 8 取边界内点 8 与边界外点 7；理论极值另列覆盖项并在不可行时给原因"
      },
      "model_body": "- 最小有效长度 = 8：边界外点 7，边界内点 8\n- 理论极值上界：2^63 字符（超出物理内存，记为不可行覆盖项）"
    }
  ],
  "model_trace": [
    {
      "basis": "需求 REQ-LOGIN-01",
      "tm_refs": [
        "TM-1"
      ],
      "note": "登录状态转换规则出处"
    },
    {
      "basis": "需求 REQ-LOGIN-02",
      "tm_refs": [
        "TM-2"
      ],
      "note": "口令最小长度 8 出处"
    }
  ]
}
```

| JSON 字段 | 对应旧文档哪一栏/块 | 类型 | 说明 |
|---|---|---|---|
| `models[].id` | 块标题 TM-n | 字符串，TM-数字 | 模型唯一标识符；对应标题文字里的编号 |
| `models[].english_name` | 英文名 | 字符串 | 形制 ^[a-z][a-z0-9_]*$ |
| `models[].goal` | 目标 | 字符串 | 自由文本 |
| `models[].risk_level` | 风险等级 | 字符串 | 高 / 中 / 低 等 |
| `models[].strategy.techniques` | 测试策略摘要·用了哪几门技术 | 字符串数组 | 结构化列表，例：["状态转移测试"] |
| `models[].strategy.note` | 测试策略摘要·怎么组合 | 字符串 | 组合方式说明；完成准则不再写这里（固定 100%） |
| `models[].model_body` | 测试模型（自由格式本体） | 字符串（Markdown 文本） | 表、列表、自然语言、图的文字表达都放进这个字符串字段，换行是 \n；渲染预览直接用文本 |
| `model_trace[]（basis / tm_refs / note）` | 文末「依据 → 模型」3 列表 | 对象数组 | 依据出处、TM 编号数组、说明；tm_refs 供脚本查引用闭合 |

### Test Case Specification.json

```json
{
  "coverage_items": [
    {
      "id": "TCOV-1",
      "english_name": "login_success",
      "description": "未登录输入正确口令转为已登录并返回令牌",
      "risk_level": "高",
      "technique": "状态转移测试",
      "variant": "N=1 转换覆盖",
      "tm_refs": [
        "TM-1"
      ],
      "trace_note": "TM-1 的转换 T1",
      "infeasible_reason": ""
    },
    {
      "id": "TCOV-2",
      "english_name": "logout_success",
      "description": "已登录退出登录转为未登录并清除会话",
      "risk_level": "高",
      "technique": "状态转移测试",
      "variant": "N=1 转换覆盖",
      "tm_refs": [
        "TM-1"
      ],
      "trace_note": "转换 T2",
      "infeasible_reason": ""
    },
    {
      "id": "TCOV-3",
      "english_name": "wrong_password_rejected",
      "description": "未登录输入错误口令保持未登录并提示口令错误",
      "risk_level": "高",
      "technique": "状态转移测试",
      "variant": "N=1 转换覆盖",
      "tm_refs": [
        "TM-1"
      ],
      "trace_note": "转换 T3",
      "infeasible_reason": ""
    },
    {
      "id": "TCOV-4",
      "english_name": "password_length_huge",
      "description": "口令长度为 2^63 字符时的处理",
      "risk_level": "低",
      "technique": "边界值分析",
      "variant": "",
      "tm_refs": [
        "TM-2"
      ],
      "trace_note": "理论极值 2^63 字符",
      "infeasible_reason": "需约 9.2×10^18 字节内存，远超任何可执行测试环境的物理内存上限，无法构造该输入"
    },
    {
      "id": "TCOV-5",
      "english_name": "password_length_7",
      "description": "7 位口令低于下限 8 被拒绝设置",
      "risk_level": "中",
      "technique": "边界值分析",
      "variant": "",
      "tm_refs": [
        "TM-2"
      ],
      "trace_note": "最小值 8 的边界外点 7",
      "infeasible_reason": ""
    },
    {
      "id": "TCOV-6",
      "english_name": "password_length_8",
      "description": "8 位口令达到下限 8 被接受并可登录",
      "risk_level": "中",
      "technique": "边界值分析",
      "variant": "",
      "tm_refs": [
        "TM-2"
      ],
      "trace_note": "最小值 8 的边界内点 8",
      "infeasible_reason": ""
    }
  ],
  "cases": [
    {
      "id": "TC-1",
      "english_name": "login_success_sets_session",
      "goal": "验证正确口令登录建立会话",
      "risk_level": "高",
      "preconditions": "测试服务可用（ENV-1）",
      "input": "账号 user1 与正确口令 DATA-1",
      "expected": "返回非空会话令牌，会话状态为已登录",
      "assertion_layer": "落在输出上",
      "data_refs": [
        "DATA-1"
      ],
      "env_refs": [
        "ENV-1"
      ],
      "pre_tc_refs": []
    },
    {
      "id": "TC-2",
      "english_name": "logout_clears_session",
      "goal": "验证退出登录清除会话",
      "risk_level": "高",
      "preconditions": "已按 TC-1 登录成功且会话有效",
      "input": "调用退出登录接口",
      "expected": "原会话令牌失效，账号状态为未登录",
      "assertion_layer": "落在输出上",
      "data_refs": [],
      "env_refs": [],
      "pre_tc_refs": [
        "TC-1"
      ]
    },
    {
      "id": "TC-3",
      "english_name": "wrong_password_keeps_logged_out",
      "goal": "验证错误口令不建立会话",
      "risk_level": "高",
      "preconditions": "测试服务可用（ENV-1）",
      "input": "账号 user1 与错误口令 DATA-2",
      "expected": "返回口令错误提示，账号状态保持未登录",
      "assertion_layer": "落在输出上",
      "data_refs": [
        "DATA-2"
      ],
      "env_refs": [
        "ENV-1"
      ],
      "pre_tc_refs": []
    },
    {
      "id": "TC-4",
      "english_name": "password_7_rejected",
      "goal": "验证 7 位口令被拒绝",
      "risk_level": "中",
      "preconditions": "测试服务可用（ENV-1）",
      "input": "使用 DATA-3 的第 1 组 7 位口令注册",
      "expected": "返回口令至少 8 位的错误提示，注册未生效",
      "assertion_layer": "落在输出上",
      "data_refs": [
        "DATA-3"
      ],
      "env_refs": [
        "ENV-1"
      ],
      "pre_tc_refs": []
    },
    {
      "id": "TC-5",
      "english_name": "password_8_accepted_flow",
      "goal": "验证 8 位口令通过注册并登录的过程符合预期",
      "risk_level": "中",
      "preconditions": "干净浏览器配置就绪（ENV-2）",
      "input": "在注册页使用 DATA-3 的第 2 组 8 位口令注册并随即登录",
      "expected": "页面提示注册成功并进入已登录首页，期间无报错提示",
      "assertion_layer": "要读执行过程",
      "data_refs": [
        "DATA-3"
      ],
      "env_refs": [
        "ENV-2"
      ],
      "pre_tc_refs": []
    }
  ],
  "common_preconditions": "账号 user1 在每条用例开始前重置为初始状态（未登录、口令为 DATA-1 对应的正确口令）。",
  "coverage_map": [
    {
      "tcov": "TCOV-1",
      "status": "covered",
      "tc_refs": [
        "TC-1"
      ]
    },
    {
      "tcov": "TCOV-2",
      "status": "covered",
      "tc_refs": [
        "TC-2"
      ]
    },
    {
      "tcov": "TCOV-3",
      "status": "covered",
      "tc_refs": [
        "TC-3"
      ]
    },
    {
      "tcov": "TCOV-4",
      "status": "infeasible",
      "tc_refs": []
    },
    {
      "tcov": "TCOV-5",
      "status": "covered",
      "tc_refs": [
        "TC-4"
      ]
    },
    {
      "tcov": "TCOV-6",
      "status": "covered",
      "tc_refs": [
        "TC-5"
      ]
    }
  ]
}
```

| JSON 字段 | 对应旧文档哪一栏/块 | 类型 | 说明 |
|---|---|---|---|
| `coverage_items[].id / english_name` | 覆盖项表：唯一标识符 / 英文名 | 字符串 | TCOV-n 与英文名 |
| `coverage_items[].description` | 覆盖项表：描述 | 字符串 | 自由文本 |
| `coverage_items[].risk_level` | 覆盖项表：风险等级 | 字符串 | 风险等级 |
| `coverage_items[].technique / variant` | （原模板没有对应列，覆盖率自检按技术（档）分行） | 字符串 / 字符串 | 原型假设：直接标在这条覆盖项属于哪门技术、哪个档（无档位 variant 写 ""），脚本按它分组算 T，不解析描述文字 |
| `coverage_items[].tm_refs` | 覆盖项表：可追溯性 | 字符串数组 | 关联的 TM 编号数组，供脚本建引用索引 |
| `coverage_items[].trace_note` | 覆盖项表：可追溯性里的补充说明 | 字符串 | 元素名说明（如「转换 T1」）；若写 TM-n 编号必须已在 tm_refs 里（REF-BODY 检查） |
| `coverage_items[].infeasible_reason` | 描述/对应表里的「不可行+原因」 | 字符串（空串=可行） | 票 07 Q8：不可行原因字段，非空即该覆盖项不可行 |
| `cases[]（id, english_name, goal, risk_level, preconditions, input, expected, assertion_layer）` | 用例表 8 栏 | 各栏一个字符串字段 | assertion_layer 取值 落在输出上 / 要读执行过程；输入输出照常写中文 |
| `cases[].data_refs / env_refs / pre_tc_refs` | 前置条件与输入栏里引用的 DATA/ENV/TC 编号 | 字符串数组 | 原型假设：引用字段单独列，且正文里出现的编号必须写进对应引用字段（REF-BODY） |
| `common_preconditions` | 用例表外「公共前置条件」段 | 字符串 | 整段文字一个字段 |
| `coverage_map[].tcov / status / tc_refs` | 「覆盖项 ↔ 用例」对应表 3 列 | 字符串 / status 枚举 / 数组 | status ∈ covered / infeasible / uncovered；infeasible 时 tc_refs 必须空；「覆盖项描述」列不重复存（需要时按 tcov 查描述） |
| `（不落 JSON 字段）` | 「覆盖率自检」6 列表 | 由脚本每次算 | T（扣不可行）、N、C（只显示）、完成准则 100% 都由脚本算出；本原型不写回 JSON，只打印/放进审查包（候选 T3 待拍） |

### Test Procedure Specification.json

```json
{
  "procedures": [
    {
      "id": "TP-1",
      "english_name": "run_output_judged_cases",
      "goal": "跑可由脚本判结果的登录与口令边界用例",
      "risk_level": "中",
      "executor": "脚本",
      "change_scope": "只读",
      "startup": "确认测试服务可用（ENV-1）",
      "ordered_tc_refs": [
        "TC-1",
        "TC-2",
        "TC-3",
        "TC-4"
      ],
      "relation": "先执行本批，再交给 TP-2",
      "stop_condition": "任一命令退出码非零即停止",
      "env_refs": [
        "ENV-1"
      ],
      "data_refs": [],
      "tp_refs": [
        "TP-2"
      ]
    },
    {
      "id": "TP-2",
      "english_name": "run_process_judged_case",
      "goal": "跑需要观察页面操作过程才能判定的用例",
      "risk_level": "中",
      "executor": "子代理",
      "change_scope": "只读",
      "startup": "准备干净浏览器配置（ENV-2）",
      "ordered_tc_refs": [
        "TC-5"
      ],
      "relation": "在 TP-1 完成之后执行",
      "stop_condition": "TC-5 给出判定后结束",
      "env_refs": [
        "ENV-2"
      ],
      "data_refs": [],
      "tp_refs": [
        "TP-1"
      ]
    }
  ],
  "batches": [
    {
      "batch": "脚本批",
      "tp_ref": "TP-1",
      "target": "tests/test_login_flow.py",
      "note": "落成 unittest 测试函数"
    },
    {
      "batch": "评测批",
      "tp_ref": "TP-2",
      "target": "cases/ 下以派生用例目录名命名的目录",
      "note": "落成评测用例配置"
    }
  ]
}
```

| JSON 字段 | 对应旧文档哪一栏/块 | 类型 | 说明 |
|---|---|---|---|
| `procedures[].id / english_name / goal / risk_level` | TP 窄表：唯一标识符 / 英文名 / 目标 / 风险等级 | 字符串 | 逐字段平铺 |
| `procedures[].executor / change_scope` | 执行器 / 改动文件 | 枚举字符串 | executor ∈ 脚本/控制器/子代理；change_scope ∈ 只读/会写 |
| `procedures[].startup` | 启动 | 字符串 | 正文可写 ENV-n/DATA-n（须同步写 env_refs/data_refs） |
| `procedures[].ordered_tc_refs` | 有序执行测试用例 | 字符串数组（有序） | 数组顺序即执行位次，目录名派生的位次直接取下标+1；不再靠剥括号正则 |
| `procedures[].relation / stop_condition` | 与其他规程的关系 / 停止与结束 | 字符串 | 自由文本 |
| `procedures[].env_refs / data_refs / tp_refs` | 块内引用的 ENV/DATA/TP 编号 | 字符串数组 | 引用字段，闭合与正文一致性由 check 查 |
| `batches[]（batch / tp_ref / target / note）` | 「各批落到哪」：批次 / 规程 / 落到哪 / 说明 | 对象数组 | 一行一 TP（tp_ref 单个字符串）；「执行器」列渲染/派生时从 TP 取，不重复存 |
| `（不落 JSON 字段）` | 「各批落到哪」的「用例目录名」列 | 脚本派生 | 按 tp{两位}-{位次两位}-TC-{用例号}-{英文名} 从 ordered_tc_refs 派生（场景 A2） |

### Test Data Requirements.json

```json
{
  "data_items": [
    {
      "id": "DATA-1",
      "english_name": "valid_password",
      "description": "user1 的正确口令（8 位字母数字组合）",
      "reset_requirement": "每条用例前确认未被修改",
      "body_text": ""
    },
    {
      "id": "DATA-2",
      "english_name": "wrong_password",
      "description": "user1 的错误口令（与正确口令仅末位不同）",
      "reset_requirement": "无需重置",
      "body_text": ""
    },
    {
      "id": "DATA-3",
      "english_name": "boundary_passwords",
      "description": "边界口令组合，正文见下面",
      "reset_requirement": "无需重置",
      "body_text": "第 1 组（7 位）：Passw0r\n第 2 组（8 位）：Passw0rd"
    }
  ]
}
```

| JSON 字段 | 对应旧文档哪一栏/块 | 类型 | 说明 |
|---|---|---|---|
| `data_items[]（id, english_name, description, reset_requirement）` | 数据表 4 列 | 字符串 | id 形如 DATA-n；不再有多栏/少栏问题（键集合固定） |
| `data_items[].body_text` | 表下「正文见下面」自由文本段 | 字符串 | 该条若是文字正文（接消息用的长文本），正文放这里，description 写「正文见下面」 |

### Test Environment Requirements.json

```json
{
  "environment_items": [
    {
      "id": "ENV-1",
      "english_name": "python_service_runtime",
      "item_name": "Python 测试服务运行环境",
      "description": "已安装 Python 3.13，本地测试服务在默认端口运行"
    },
    {
      "id": "ENV-2",
      "english_name": "clean_browser_profile",
      "item_name": "干净浏览器配置",
      "description": "不带历史 Cookie 与本地存储的浏览器用户目录"
    }
  ]
}
```

| JSON 字段 | 对应旧文档哪一栏/块 | 类型 | 说明 |
|---|---|---|---|
| `environment_items[]（id, english_name, item_name, description）` | 环境表 4 列 | 字符串 | item_name 对应旧「测试环境项」栏；键集合固定，多键可被 check 拦（本原型未加多键报错，待 T 清单说明） |

### Decision Basis.json

```json
{
  "user_decisions": [
    {
      "id": "DEC-1",
      "step": "第 0 步",
      "decision": "本期只测登录与口令长度边界，不纳入找回密码",
      "alternatives": "把找回密码一起纳入",
      "rationale": "用户明确限定本期范围只交付登录",
      "source": "用户给的"
    }
  ],
  "model_decisions": [
    {
      "id": "DEC-2",
      "step": "第 2 步",
      "decision": "登录状态模型用状态转移测试、取 N=1 转换覆盖",
      "alternatives": "改用场景法不写状态表",
      "rationale": "状态少、转换明确，状态表能直接导出 TCOV",
      "source": "从测试项推的"
    },
    {
      "id": "DEC-3",
      "step": "第 3 步",
      "decision": "口令长度边界取 7、8，并把 2^63 列为不可行覆盖项",
      "alternatives": "只写 7 和 8 不列 2^63",
      "rationale": "理论极值不可构造，列出并写明不可行原因便于交代取舍",
      "source": "技能定的"
    },
    {
      "id": "DEC-4",
      "step": "第 5 步",
      "decision": "TC-1 至 TC-4 排进脚本批 TP-1",
      "alternatives": "全部排进同一个子代理批",
      "rationale": "这四条判据都落在输出上，脚本可直接判定",
      "source": "从测试项推的"
    },
    {
      "id": "DEC-5",
      "step": "第 5 步",
      "decision": "TC-5 单独排进子代理执行的 TP-2",
      "alternatives": "改写预期强行并入 TP-1",
      "rationale": "判据要看页面操作过程，按执行器与判据层配对原则单列",
      "source": "从测试项推的"
    }
  ]
}
```

| JSON 字段 | 对应旧文档哪一栏/块 | 类型 | 说明 |
|---|---|---|---|
| `user_decisions[] / model_decisions[]` | 两块：## 用户决策 与 ## 模型决策 | 两个数组 | 分块从标题变成字段名；user_decisions 只放 source=用户给的（票 07 Q5） |
| `每条 6 键：id, step, decision, alternatives, rationale, source` | 6 列：唯一标识符 / 在哪一步 / 决定 / 考虑过的其他做法 / 依据 / 依据的来源 | 字符串 | DEC 编号两块合起来 1 起连号；DEC 旧条只增不改按 model_decisions 的 decision/alternatives/rationale/source/step 五栏比对（user_decisions 不查） |
| `（不设字段）` | 块首说明句、「可直接改」说法 | 不写 | 票 07 / map Notes 前提 1：删除「用户直接改文档」；块首说明句属排版，本原型不产 .md 所以没有 |

补充：原型只查必备字段与取值，未加「多一个键就报错」的白名单；若要严格禁多键，建议加一条键集合白名单检查（归字段结构细则一起定）。

## 三、哪些值不存进 JSON

| 值 | 从哪来 | 为什么不存 |
|---|---|---|
| 覆盖率 T、N、C 与达标结论 | 脚本每次从 coverage_items + coverage_map 现算 | 源文件只装设计内容；派生数字写回 JSON 会污染 git 送审 diff（候选 T3） |
| 各批落到哪里的「执行器」栏与「用例目录名」栏 | 执行器从对应 TP 的 executor 取；用例目录名按规则派生 | 避免同一事实写两处后不一致（现行 check_docs 就要专门查两栏执行器一致） |
| 对应表的「覆盖项描述」列 | 按 tcov 到 coverage_items 查 description | 对应表只存 tcov、status、tc_refs |
| 标题层级、表头文字、两列/宽表排版 | 不存在（不产 .md） | 模板文件改成「JSON 字段契约 + 示例 JSON」，不再有 Markdown 表头契约 |

## 四、各读写方读什么、写什么

| 角色 / 工具 | 读什么 | 写什么/输出 | 说明 |
|---|---|---|---|
| 主流程模型（第 0–5 步） | 读六个 .json 写/改条目（驱动模型修改） | 六个 .json | 每步写完可用脚本发号/查号；不再逐段编辑 Markdown 表 |
| 主流程模型（第 6 步） | 记 BASE、跑 check、提交送审版本、跑 packet 生成包、核实回改 | 六个 .json、git 提交 | 改 JSON 后跑 check 到退出码 0，再 git commit 送审版本 |
| 机械检查入口（现 check_docs.py → 改读 JSON） | 六个 .json（不读 .md）；带 --base 时 git show 取 BASE 的 Decision Basis.json | 终端报告（退出码 0/1/2） | 一个入口跑字段/编号/引用/不可行结构/覆盖率/DEC 旧条；--rules 打印全规则 |
| 编号发号与查号（现 numbering.py issue/check → 改读 JSON） | 六个 .json 里的 id 字段 | 新编号字符串（由模型写进 JSON） | 非 DEC 最大号+1、不回收空号；DEC 按两块合计连号；names 从 ordered_tc_refs + english_name 派生目录名 |
| 审查包生成（packet） | git show BASE/HEAD 版本的六个 .json + git log/diff 区间 | 审查包文件（Markdown 文本包） | 包里内嵌判据全文、范围内条目 JSON 全文、关联旧条目、脚本算的覆盖率；不依赖 .md，也不读工作区 |
| criteria-checker 子代理（只读） | 派单给它的审查包路径 + 源码/依据路径 | 判据核对通过 / 4 行块 | 它的工具仍硬锁 Read/Grep/Glob、不读 .md 也没有任何问题；判据具体改写归票 08/09 |
| skill-upper 落成模型（纳入本次需求） | 六个 .json（按六个固定 JSON 文件名读，不再找 .md） | Implementation Specification.md（第七份，仍 .md）与 eval.yaml/cases 等 | skill-upper 的 SKILL.md、landing.md 把「六个固定英文名 .md」前置改成「六个 .json」，正文提示按 JSON 字段读 |
| skill-upper 对账脚本（check_landing.py 改读 JSON） | 六个 .json 的定义与不可行集合 + 成品落点声明 + Implementation Specification.md | 对账通过/失败清单与退出码 | 不再调 numbering.py reconcile 去读 .md 表；不可行从 status=infeasible 直接取（F 组演示） |

## 五、候选取舍清单（T1–T12）

### T1 TM「测试模型」自由本体怎么存

- 原型里怎么做：model_body 一个字符串字段存 Markdown 原文（状态表、列表、文字都可以放）
- 候选选项：
  - A. 一个 model_body 字符串存 Markdown 原文（原型用）
  - B. 按技术拆结构化字段（状态表给 transitions 数组、分类树给 tree 数组……）
- 推荐：推荐 A
- 取舍与代价：现行模板明确允许「自然语言、形式化语言、表格、图形、引用」自由格式；统一 schema 要为每门技术造一套结构，限制表达且工作量大。代价：字符串里带 \n，手改 JSON 时要保持合法转义——模型用读写工具改 JSON 并由 check 验证解析成功即可。

### T2 「测试策略摘要」怎么存

- 原型里怎么做：strategy 对象：techniques 数组 + note 组合说明文字
- 候选选项：
  - A. strategy: {techniques: [...], note: "..."}（原型用）
  - B. 整段自由文本 strategy_text
- 推荐：推荐 A
- 取舍与代价：技术清单是下游/审查包常用信息，单列数组方便机器读；组合说明仍是自由文本。完成准则已固定 100%，不再放这里。

### T3 覆盖率结果落点：写回 JSON 还是只由脚本算

- 原型里怎么做：不写回 JSON，脚本每次现算，输出在 check 报告和审查包第 6 节
- 候选选项：
  - A. 只算不写（原型用）
  - B. 脚本写回 JSON 的 coverage_check 字段并随送审提交
- 推荐：推荐 A
- 取舍与代价：T/N/C 是派生结果。选 B 的话每次改几条覆盖项，JSON diff 里就会多出一段覆盖率字段改动，审查包按 diff 取范围时也会把它当「变更」噪声。选 A 时第 6 步完成判据就是「check 退出码 0」，达标事实已经在通过记录与审查包里。

### T4 覆盖项属于哪门技术哪个档：写在哪

- 原型里怎么做：写在每条覆盖项上（technique + variant 字段），脚本按它分组算 T
- 候选选项：
  - A. 覆盖项带 technique/variant 字段（原型用）
  - B. 只在模型 strategy 里声明技术，T 的条数按「技术内编号（T1/PART-2）」解析描述栏
- 推荐：推荐 A
- 取舍与代价：选 B 要解析描述栏里的「转换 T1」「PART-2」这类文字编号，跨技术格式各异、容易数错（正是票 07 把覆盖率移给脚本想要摆脱的解析脆弱性）。选 A 每行自带归属，分组计数是纯数据操作。

### T5 引用字段：单独存引用数组吗

- 原型里怎么做：单独存 tm_refs / data_refs / env_refs / pre_tc_refs / tp_refs 数组，并要求正文里的编号必须写进引用数组
- 候选选项：
  - A. 引用数组 + 正文编号一致性机械检查（原型用，REF-BODY）
  - B. 不存引用数组，只在自由文本里写编号，脚本用正则从正文抓
- 推荐：推荐 A
- 取舍与代价：增量波及（谁引用了被改条目）必须靠结构化引用建索引；纯靠正则抓正文会把举例提及的编号也当成依赖。选 A 的代价是模型改正文加引用时要同步写数组——但 REF-BODY 检查会硬拦漏写，不会静默漏。正则从正文抓也会抓错示例编号。

### T6 不可行怎么表达

- 原型里怎么做：coverage_map 行用 status（covered / infeasible / uncovered）+ tc_refs 数组；覆盖项带 infeasible_reason 文本
- 候选选项：
  - A. status 三值 + infeasible_reason（原型用，贴票 07 Q8 写的 status: infeasible）
  - B. 只用覆盖项 infeasible 布尔 + 对应表 tc_refs 数组（不要 status）
- 推荐：推荐 A
- 取舍与代价：票 07 Q8 的结论里已经写了「JSON 侧 status: infeasible 且 tc_refs 空」，选 A 与已拍板口径一致，对应表每行状态一眼可读。注意：不管选 A 还是 B，「不可行理由是否成立」都不归脚本。

### T7 DEC 订正怎么写、字段叫什么

- 原型里怎么做：字段 id/step/decision/alternatives/rationale/source；订正在 decision 文本里写「订正 DEC-n：…」，不另加 supersedes 字段
- 候选选项：
  - A. 不加 supersedes，按现行在 decision 里写「订正 DEC-n」（原型用）
  - B. 加可选 supersedes: ["DEC-n"] 字段并由 check 查被引编号存在
- 推荐：推荐 A（若你想让脚本一眼追口径演化链，再选 B）
- 取舍与代价：票 07 只定了「改口径新增订正条目」，没定 supersedes 字段；现行 DEC-11 示例就是文字写「订正 DEC-11」。选 B 多一个字段，但能机械核对「订正的是哪条旧 DEC」并防止写错编号。

### T8 TP 有序执行列表的元素形态

- 原型里怎么做：ordered_tc_refs 是纯 TC 编号字符串数组 ["TC-1","TC-2"]
- 候选选项：
  - A. 纯编号数组（原型用）
  - B. 对象数组 [{"tc_ref":"TC-1","note":"...步骤说明"}]
- 推荐：推荐 A
- 取舍与代价：顺序就是数组下标，派生目录名、查重、B8 未排用例检查都最直接。现行括号说明本来就在解析位次时剥掉；需要交代某一步怎么执行时写进 startup/stop_condition 或新增一个可选 exec_notes 文本字段，不让编号列表里混散文。

### T9 发号、查号、派生 names 放哪做（读写方实现路径）

- 原型里怎么做：在 test-case-design 自己的脚本里做（读 JSON），不改通用的 numbering.py
- 候选选项：
  - A. 本技能脚本读 JSON 实现 issue/check/names；numbering.py 不动（推荐）
  - B. 扩展 numbering.py 支持 JSON 格式配置（numbering.json 增加 format: json）
- 推荐：推荐 A
- 取舍与代价：numbering.py 是 numbering-manager 的通用 Markdown 编号工具（测试夹具、别的配置都按 Markdown 契约写）；为它加 JSON 解析面要动 define/derive/headings/table_columns 一整套配置语义。test-case-design 实际用到的编号规则很少：最大号+1、不回收空号、DEC 连号与分块、一条目录名模板——放进 check_docs.py（或其同目录兄弟脚本）约几十行，规则跟本技能的 check 永远用同一份数据源，不会出现「发号读 .md、检查读 JSON」的时差。

### T10 numbering.json 与产出目录里的文件清单

- 原型里怎么做：产出目录只放六个 JSON 源（以及票 04/05 要定的范围基线等配置，若定下来）；不再要求放 numbering.json
- 候选选项：
  - A. 产出目录不放 numbering.json（推荐，配合 T9 选 A）
  - B. 仍放 numbering.json（documents 改成 .json 文件名），留作编号配置单源
- 推荐：推荐 A
- 取舍与代价：选 A 后，evals 里「产出目录只有六份文档」类判据（tp04-01 等）改成检查六个 JSON + check 通过；skill-upper 的 check_landing.py:255 要求目录有 numbering.json 的前置检查同步删掉或改成查六个 JSON。若你想让编号模板可配置，选 B。

### T11 skill-upper 与 numbering.py 在落成对账里的分工

- 原型里怎么做：skill-upper 的 check_landing.py 改读 JSON 拿编号与不可行项（不再走 numbering.py reconcile 读 .md）；numbering.py 保持纯 Markdown 工具不动
- 候选选项：
  - A. check_landing.py 直接读 JSON（或调 test-case-design 提供的 JSON 对账入口），不调 numbering.py reconcile（推荐）
  - B. 改 numbering.py reconcile 读 JSON
- 推荐：推荐 A（与 T9、T10 一致）
- 取舍与代价：reconcile 的正文正则扫描、引锚核对与 skill-upper 的 Implementation Specification.md 模板紧耦合（skill-upper 自带 numbering.json 里写着 anchors/infeasible 配置）。让 check_landing.py 改读 JSON 并明确「读哪些成品声明/表」（F 组演示了两种读法与假通过差别），比给通用 reconcile 加 JSON 分支更清楚。具体对账规则措辞归票 05/14 定，本票只定「改读 JSON、不再依赖六份 .md」。

### T12 编号前缀正则散落硬编码的收敛（子问题 5 第 3 小点）

- 原型里怎么做：在 check 的 JSON 检查代码里用一份前缀常量表，不再维护 numbering.json 配置里的第二份
- 候选选项：
  - A. 收敛成代码里一份常量（推荐）
  - B. 保留一份配置文件作唯一来源（若不选 T10-A，则选 B）
- 推荐：推荐 A（与 T10 配合）
- 取舍与代价：前缀集合就七类（TM/TCOV/TC/TP/DATA/ENV/DEC），不是经常变的配置；放一份常量并由 --rules 打出来，比 JSON 配置与脚本正则两处同步更不容易漂。

## 六、场景穷举（全部为真实运行结果）

### 一、JSON 源长什么样（含「用例目录名」等派生值）

产出目录里只有六个 .json，没有任何 .md。所有字段都是英文 snake_case 键，文字值仍是中文。

#### A2 「用例目录名」等派生值：脚本算，不存 JSON

现行「各批落到哪」里的「用例目录名」由 numbering.py 按模板 tp{两位}-{位次}-TC-{用例号}-{英文名} 派生。原型用 JSON 里的 ordered_tc_refs 顺序与 english_name 直接派生，输出如下。

退出码 `0`：

```bash
$ python proto.py names sandbox/base-json
```

输出：

```text
TP-1：tp01-01-TC-1-login_success_sets_session、tp01-02-TC-2-logout_clears_session、tp01-03-TC-3-wrong_password_keeps_logged_out、tp01-04-TC-4-password_7_rejected
TP-2：tp02-01-TC-5-password_8_accepted_flow
```

**解读**：批次与「落到哪」是模型定的，存 batches（batches 里只有 batch / tp_ref / target / note，不重复存执行器——执行器从 TP 条目取，用例目录名由上面派生）。

### 二、机械检查单入口 check（读六个 JSON 源）

对应票 07 已定：check_docs.py 一个入口跑全部机械检查，一次报告、退出码 0/1/2、--rules 列全规则。以下全部是真实运行输出。范围对账（源码/测试全集）按票 04 另定，本原型未实现。

#### B1 基线通过：六个 JSON 合规、目录里没有 .md

基线含 6 条覆盖项，其中 TCOV-4 为不可行（在边界值分析组里从 T 扣掉），其余 5 条都有用例覆盖。命令：ls 列目录 + check。

退出码 `0`：

```bash
$ ls sandbox/base-json
```

输出：

```text
Decision Basis.json
Test Case Specification.json
Test Data Requirements.json
Test Environment Requirements.json
Test Model Specification.json
Test Procedure Specification.json
```

退出码 `0`：

```bash
$ python proto.py check sandbox/base-json
```

输出：

```text
检查目录：sandbox\base-json（六个 JSON 源，无 .md 视图）
结果：通过（0 项不符合）

覆盖率（脚本算，完成准则固定 100%，判 N == T；T 已扣不可行项）：
- 状态转移测试（N=1 转换覆盖）：T=3（覆盖项 3，不可行剔除 0），N=3，C=100%（要求 100%）→ 达标
- 边界值分析：T=2（覆盖项 3，不可行剔除 1），N=2，C=100%（要求 100%）→ 达标
```

**解读**：要点：覆盖率按覆盖项自带的 technique + variant 字段分组，不解析策略摘要或描述栏里的文字；不可行项 TCOV-4 使边界值组 T 从 3 扣到 2。C=100% 只是显示值，判定是 N == T。

#### B2 覆盖率不达标：一条非不可行覆盖项没有用例

把 TCOV-5 的对应行改成 status=uncovered、tc_refs=[]，跑 check。

退出码 `1`：

```bash
$ python proto.py check sandbox/case-B2
```

输出：

```text
检查目录：sandbox\case-B2（六个 JSON 源，无 .md 视图）
结果：有 2 项不符合
- [COV-ORPHAN-TC] 孤儿用例 TC-4：没有被任何覆盖项的 tc_refs 引用
- [COV-NOT-MET] 边界值分析：N/T=1/2（50%），要求 100%，未覆盖：TCOV-5

覆盖率（脚本算，完成准则固定 100%，判 N == T；T 已扣不可行项）：
- 状态转移测试（N=1 转换覆盖）：T=3（覆盖项 3，不可行剔除 0），N=3，C=100%（要求 100%）→ 达标
- 边界值分析：T=2（覆盖项 3，不可行剔除 1），N=1，C=50%（要求 100%）→ 未达标
```

**解读**：要点：结构问题与覆盖缺口一次列全。TCOV-5 变成 uncovered 后，原本靠它引用的 TC-4 不再被任何 tc_refs 引用，所以同时报「孤儿用例」——说明对应表和覆盖项一起动才算改完。

#### B3 不可行结构①：标 infeasible 但原因字段空

把 TCOV-4 的 infeasible_reason 清空（对应表 status 仍是 infeasible）。

退出码 `1`：

```bash
$ python proto.py check sandbox/case-B3
```

输出：

```text
检查目录：sandbox\case-B3（六个 JSON 源，无 .md 视图）
结果：有 1 项不符合
- [INFEAS-REASON] TCOV-4 标为不可行，但覆盖项的 infeasible_reason 为空

覆盖率（脚本算，完成准则固定 100%，判 N == T；T 已扣不可行项）：
- 状态转移测试（N=1 转换覆盖）：T=3（覆盖项 3，不可行剔除 0），N=3，C=100%（要求 100%）→ 达标
- 边界值分析：T=2（覆盖项 3，不可行剔除 1），N=2，C=100%（要求 100%）→ 达标
```

**解读**：票 07 Q8 已定：结构归脚本（原因非空）。此时 T 不扣该项而 N<T，所以同时报 COV-NOT-MET。

#### B4 不可行结构②：status 是 infeasible 却写了用例

把 TCOV-5 的 status 改 infeasible，tc_refs 保留 ["TC-4"]，且覆盖项补了原因文本。

退出码 `1`：

```bash
$ python proto.py check sandbox/case-B4
```

输出：

```text
检查目录：sandbox\case-B4（六个 JSON 源，无 .md 视图）
结果：有 1 项不符合
- [INFEAS-TC] TCOV-5 status 是 infeasible 但 tc_refs 写了用例：['TC-4']

覆盖率（脚本算，完成准则固定 100%，判 N == T；T 已扣不可行项）：
- 状态转移测试（N=1 转换覆盖）：T=3（覆盖项 3，不可行剔除 0），N=3，C=100%（要求 100%）→ 达标
- 边界值分析：T=1（覆盖项 3，不可行剔除 2），N=1，C=100%（要求 100%）→ 达标
```

**解读**：不可行就不能同时挂着覆盖它的用例（现行规则「含不可行且不含 TC 编号」在 JSON 里变成 status 与 tc_refs 两个字段各自查，不会再靠字符串猜）。

#### B5 不可行结构③：覆盖项写了原因但对应表标 covered

给 TCOV-6 填 infeasible_reason，但对应表保持 status=covered、tc_refs=["TC-5"]。

退出码 `1`：

```bash
$ python proto.py check sandbox/case-B5
```

输出：

```text
检查目录：sandbox\case-B5（六个 JSON 源，无 .md 视图）
结果：有 1 项不符合
- [INFEAS-MISMATCH] TCOV-6 的 infeasible_reason 非空，但对应表 status 是 covered

覆盖率（脚本算，完成准则固定 100%，判 N == T；T 已扣不可行项）：
- 状态转移测试（N=1 转换覆盖）：T=3（覆盖项 3，不可行剔除 0），N=3，C=100%（要求 100%）→ 达标
- 边界值分析：T=1（覆盖项 3，不可行剔除 2），N=1，C=100%（要求 100%）→ 达标
```

**解读**：两处信息必须一致：一处说不可行、另一处说已被用例覆盖，机械检查直接拦下，不让两处说法悄悄分叉。

#### B6 引用闭合：data_refs 里写了不存在的 DATA-99

把 TC-1 的 data_refs 改成 ["DATA-1", "DATA-99"]（正文不动）。

退出码 `1`：

```bash
$ python proto.py check sandbox/case-B6
```

输出：

```text
检查目录：sandbox\case-B6（六个 JSON 源，无 .md 视图）
结果：有 1 项不符合
- [REF-DANGLING] TC-1 引用了不存在的编号 DATA-99

覆盖率（脚本算，完成准则固定 100%，判 N == T；T 已扣不可行项）：
- 状态转移测试（N=1 转换覆盖）：T=3（覆盖项 3，不可行剔除 0），N=3，C=100%（要求 100%）→ 达标
- 边界值分析：T=2（覆盖项 3，不可行剔除 1），N=2，C=100%（要求 100%）→ 达标
```

**解读**：对照 B7：字段里写了编号但盘上没有 = REF-DANGLING；正文写了编号但字段没写 = REF-BODY（下一场景）。两类各管一头，不会漏。

#### B7 正文编号未写进引用字段（REF-BODY）

把 TC-3 的 input 改为「账号 user1 与 DATA-2 或 DATA-99 口令」，data_refs 保持 ["DATA-2"]。

退出码 `1`：

```bash
$ python proto.py check sandbox/case-B7
```

输出：

```text
检查目录：sandbox\case-B7（六个 JSON 源，无 .md 视图）
结果：有 1 项不符合
- [REF-BODY] TC-3 正文写了 DATA-99，但 data_refs 里没写（正文编号必须写进引用字段）

覆盖率（脚本算，完成准则固定 100%，判 N == T；T 已扣不可行项）：
- 状态转移测试（N=1 转换覆盖）：T=3（覆盖项 3，不可行剔除 0），N=3，C=100%（要求 100%）→ 达标
- 边界值分析：T=2（覆盖项 3，不可行剔除 1），N=2，C=100%（要求 100%）→ 达标
```

**解读**：为什么需要这条：增量复查若按「引用字段」建索引找被波及条目，模型在正文里写了 DATA-99 却没填 data_refs，索引就抓不到这条依赖。这条把「正文编号」和「引用字段」焊死。

#### B8 执行器与判据层不匹配（REF-EXEC-LAYER）

把 TC-5（判据层「要读执行过程」）加进脚本规程 TP-1 的 ordered_tc_refs。

退出码 `1`：

```bash
$ python proto.py check sandbox/case-B8
```

输出：

```text
检查目录：sandbox\case-B8（六个 JSON 源，无 .md 视图）
结果：有 1 项不符合
- [REF-EXEC-LAYER] TP-1（执行器 脚本）排了 TC-5，但它的判据层是「要读执行过程」

覆盖率（脚本算，完成准则固定 100%，判 N == T；T 已扣不可行项）：
- 状态转移测试（N=1 转换覆盖）：T=3（覆盖项 3，不可行剔除 0），N=3，C=100%（要求 100%）→ 达标
- 边界值分析：T=2（覆盖项 3，不可行剔除 1），N=2，C=100%（要求 100%）→ 达标
```

**解读**：现行 check_docs.py 的 EXECUTOR_LAYER 就是查这件事；JSON 下直接比两个字段，不依赖表格列名。

#### B9 DEC 编号跳号与块归属错误（不依赖 --base）

新增一条 DEC-9（跳过 6/7/8）放 model_decisions，并把 DEC-2 的 source 改为「用户给的」。

退出码 `1`：

```bash
$ python proto.py check sandbox/case-B9
```

输出：

```text
检查目录：sandbox\case-B9（六个 JSON 源，无 .md 视图）
结果：有 2 项不符合
- [DEC-BLOCK] DEC-2 在 model_decisions 块但 source 是「用户给的」
- [DEC-GAP] DEC 编号不是从 1 起连号：现有 [1, 2, 3, 4, 5, 9]

覆盖率（脚本算，完成准则固定 100%，判 N == T；T 已扣不可行项）：
- 状态转移测试（N=1 转换覆盖）：T=3（覆盖项 3，不可行剔除 0），N=3，C=100%（要求 100%）→ 达标
- 边界值分析：T=2（覆盖项 3，不可行剔除 1），N=2，C=100%（要求 100%）→ 达标
```

**解读**：DEC 1 起连号与分块归属属结构检查，每次全量跑；「旧条文本有没有被改」才走 --base 的 git 比对。

#### B10 非 DEC 编号允许空号，发新号从最大号 +1（不回收空号）

删掉 TCOV-5 与 TC-4 后跑 check，再用原型 issue 命令模拟发号。

退出码 `0`：

```bash
$ python proto.py check sandbox/case-B10
```

输出：

```text
检查目录：sandbox\case-B10（六个 JSON 源，无 .md 视图）
结果：通过（0 项不符合）

覆盖率（脚本算，完成准则固定 100%，判 N == T；T 已扣不可行项）：
- 状态转移测试（N=1 转换覆盖）：T=3（覆盖项 3，不可行剔除 0），N=3，C=100%（要求 100%）→ 达标
- 边界值分析：T=1（覆盖项 2，不可行剔除 1），N=1，C=100%（要求 100%）→ 达标
```

退出码 `0`：

```bash
$ python proto.py issue sandbox/case-B10 TCOV-
```

输出：

```text
TCOV-7
```

退出码 `0`：

```bash
$ python proto.py issue sandbox/case-B10 DATA- --count 2
```

输出：

```text
DATA-4、DATA-5
```

**解读**：对应现行「除 DEC- 外其余编号不回收空号」与「每跑一次都从盘上现数最大号」。原型 issue 直接数 JSON 里的最大号，不读 .md，也不会在改 JSON 后未重渲染时发重号。

#### B11 --rules 输出全部机械检查规则（一次列全）

对应票 07 Q7：--rules 一并列出全部规则，主流程可把它作为规则说明附进审查包。

退出码 `0`：

```bash
$ python proto.py rules
```

输出：

```text
机械检查规则（原型 proto.py，check 单入口；退出码 0 通过 / 1 有不符合项 / 2 输入或参数错）

文件与顶层：产出目录直接读六个 .json 源文件（旧六个英文名换后缀），不要求任何 .md。
  model：models[]（id, english_name, goal, risk_level, strategy{techniques,note}, model_body, 可选 tm_refs），model_trace[]（basis, tm_refs, note）
  case：coverage_items[]（id, english_name, description, risk_level, technique, variant, tm_refs, trace_note, infeasible_reason），
        cases[]（id, english_name, goal, risk_level, preconditions, input, expected, assertion_layer, data_refs, env_refs, pre_tc_refs），
        common_preconditions，coverage_map[]（tcov, status, tc_refs）
  proc：procedures[]（id, english_name, goal, risk_level, executor, change_scope, startup, ordered_tc_refs, relation, stop_condition, env_refs, data_refs, tp_refs），batches[]（batch, tp_ref, target, note）
  data：data_items[]（id, english_name, description, reset_requirement, body_text）
  env：environment_items[]（id, english_name, item_name, description）
  dec：user_decisions[]、model_decisions[]（id, step, decision, alternatives, rationale, source）

STRUCT-*：必备字段非空；english_name 匹配 ^[a-z][a-z0-9_]*$；assertion_layer ∈ {落在输出上, 要读执行过程}；
  executor ∈ {脚本, 控制器, 子代理}；change_scope ∈ {只读, 会写}；DEC step 匹配 ^第 [0-6] 步$。
ID-*：id 前缀与编号格式（TM-/TCOV-/TC-/TP-/DATA-/ENV-/DEC-）；任何编号不得重复定义。非 DEC 编号不回收空号（不查连号）。
DEC-GAP：DEC 编号两块合起来必须从 1 起连号。
DEC-BLOCK / DEC-SOURCE：user_decisions 只放 source=用户给的；model_decisions 不放用户给的；source ∈ {技能定的, 从测试项推的, 用户给的}。
DEC-DEL / DEC-MOD（--base）：git show <base>:<Decision Basis.json> 的 model_decisions 旧条一个不能少；step/decision/alternatives/rationale/source 五栏去首尾空白后逐字相等；新增编号与 user_decisions 改动放行；BASE 无该文件或不在 git 仓库则跳过并说明。
REF-DANGLING：tm_refs / data_refs / env_refs / pre_tc_refs / tp_refs / ordered_tc_refs / tc_refs 里的编号必须在盘上已定义。
REF-BODY：正文出现的编号必须写进对应引用字段——用例 preconditions/input 里的 DATA-、preconditions 里的 ENV- 与 TC-，规程 startup 里的 DATA-/ENV-、relation/stop_condition 里的 TP-，覆盖项 trace_note 里的 TM-。
REF-EXEC-LAYER：规程 executor 为脚本时其 ordered_tc_refs 的用例 assertion_layer 须为「落在输出上」；控制器/子代理须为「要读执行过程」。
REF-TP-MISSING / REF-TP-DUP / REF-SELF：每条 TC 至少排进一条 TP 的 ordered_tc_refs；同一 TP 内不重复；前置条件不能引自己。
INFEAS-*（不可行结构）：coverage_map.status ∈ {covered, infeasible, uncovered}；infeasible 必须 tc_refs 空且覆盖项 infeasible_reason 非空；infeasible_reason 非空则 status 必须是 infeasible；covered 必须 tc_refs 非空。
COV-*：每个 TCOV 进对应表且不重复；对应表不列未定义 TCOV；每个 TC 至少被一条覆盖项的 tc_refs 引用（非孤儿）。
覆盖率：按覆盖项 technique + variant 分组，T = 组内覆盖项数 − 不可行项数，N = 组内 status=covered 且 tc_refs 非空的条数，判 N == T（完成准则固定 100%，C 只作显示）。不可行理由是否成立不在机械检查里。
BATCH-*：batches 的 tp_ref 已定义、同一 TP 只出现一次、target 非空；用例目录名由脚本按 tp{procedure:02d}-{position:02d}-TC-{case}-{name} 派生，不进 JSON。
不在机械检查内（留语义判据）：不可行理由是否成立、剔除是否补记 DEC、预期与依据/源码是否一致等（判据措辞归后续票）。
未含在本原型：范围对账（源码/测试全集）的口径归票 04，本原型 check 未接 scope-baseline。
```

**解读**：下面默认折叠的是真实输出全文；在 sample-output/rules.txt 也存了一份。

#### B12 输入或参数错：缺文件、JSON 语法坏 → 退出码 2

区分「设计内容不符合（退 1）」与「输入本身读不了（退 2）」。

退出码 `2`：

```bash
$ python proto.py check sandbox/case-B12a
```

输出：

```text
输入错误：缺 JSON 源文件：Decision Basis.json
退出码：2
```

退出码 `2`：

```bash
$ python proto.py check sandbox/case-B12b
```

输出：

```text
输入错误：JSON 解析失败：Test Case Specification.json（Expecting property name enclosed in double quotes: line 1 column 3 (char 2)）
退出码：2
```

### 三、DEC 只增不改：走 git 版本链（--base）

场景目录 sandbox/design-out 是独立 git 仓库。版本链按票 07 Q6：BASE = 进入第 6 步时主控记的 HEAD（第 5 步末的提交，里面已有初稿六份 JSON）；第 6 步每轮送审前提交送审版本 REV-1、REV-2。

#### C1 新增 DEC 与改「用户决策」块：放行

在 model_decisions 末尾新增 DEC-6（接在 DEC-5 后，连号不变），并修改 user_decisions 里 DEC-1 的依据文字。

退出码 `0`：

```bash
$ python proto.py check sandbox/design-out --base 2040489c1c64d14e7fb25067a4e58b9473efb722
```

输出：

```text
检查目录：sandbox\design-out（六个 JSON 源，无 .md 视图）
结果：通过（0 项不符合）

覆盖率（脚本算，完成准则固定 100%，判 N == T；T 已扣不可行项）：
- 状态转移测试（N=1 转换覆盖）：T=3（覆盖项 3，不可行剔除 0），N=3，C=100%（要求 100%）→ 达标
- 边界值分析：T=2（覆盖项 3，不可行剔除 1），N=2，C=100%（要求 100%）→ 达标

DEC 旧条比对：BASE=2040489c，比对 4 条旧模型决策（user_decisions 不查，新增放行）
```

**解读**：只增不改只管 model_decisions 的旧条：新增编号放行；user_decisions 块完全不查文本变化（票 07 Q5 两块都保留，Q4 只增不改指模型决策块）。

#### C2 改旧模型决策内容：报 DEC-MOD（被改）

把旧 DEC-3 的 rationale（依据）改成别的说法。

退出码 `1`：

```bash
$ python proto.py check sandbox/design-out --base 2040489c1c64d14e7fb25067a4e58b9473efb722
```

输出：

```text
检查目录：sandbox\design-out（六个 JSON 源，无 .md 视图）
结果：有 1 项不符合
- [DEC-MOD] 旧模型决策 DEC-3 被改：依据（改口径应新增订正条目）

覆盖率（脚本算，完成准则固定 100%，判 N == T；T 已扣不可行项）：
- 状态转移测试（N=1 转换覆盖）：T=3（覆盖项 3，不可行剔除 0），N=3，C=100%（要求 100%）→ 达标
- 边界值分析：T=2（覆盖项 3，不可行剔除 1），N=2，C=100%（要求 100%）→ 达标

DEC 旧条比对：BASE=2040489c，比对 4 条旧模型决策（user_decisions 不查，新增放行）
```

**解读**：比的是 git show BASE:./Decision Basis.json 里那五条旧 DEC 的五栏（step/decision/alternatives/rationale/source），不是工作区对 HEAD——所以中间有送审提交也不会失明。

#### C3 只给旧条加首尾空格：不算改

给旧 DEC-2 的 decision 文本首尾各加两个空格。

退出码 `0`：

```bash
$ python proto.py check sandbox/design-out --base 2040489c1c64d14e7fb25067a4e58b9473efb722
```

输出：

```text
检查目录：sandbox\design-out（六个 JSON 源，无 .md 视图）
结果：通过（0 项不符合）

覆盖率（脚本算，完成准则固定 100%，判 N == T；T 已扣不可行项）：
- 状态转移测试（N=1 转换覆盖）：T=3（覆盖项 3，不可行剔除 0），N=3，C=100%（要求 100%）→ 达标
- 边界值分析：T=2（覆盖项 3，不可行剔除 1），N=2，C=100%（要求 100%）→ 达标

DEC 旧条比对：BASE=2040489c，比对 4 条旧模型决策（user_decisions 不查，新增放行）
```

**解读**：票 07 已定：栏内去首尾空白后逐字比，其余逐字。避免缩进/换行格式调整被误报。

#### C4 删旧条：删尾条只报 DEC-DEL，删中间条同时断连号

两次运行：①删最后一条 DEC-5；②删中间一条 DEC-3。

退出码 `1`：

```bash
$ python proto.py check sandbox/design-out --base 2040489c1c64d14e7fb25067a4e58b9473efb722
```

输出：

```text
检查目录：sandbox\design-out（六个 JSON 源，无 .md 视图）
结果：有 1 项不符合
- [DEC-DEL] 旧模型决策 DEC-5 被删（只增不改）

覆盖率（脚本算，完成准则固定 100%，判 N == T；T 已扣不可行项）：
- 状态转移测试（N=1 转换覆盖）：T=3（覆盖项 3，不可行剔除 0），N=3，C=100%（要求 100%）→ 达标
- 边界值分析：T=2（覆盖项 3，不可行剔除 1），N=2，C=100%（要求 100%）→ 达标

DEC 旧条比对：BASE=2040489c，比对 4 条旧模型决策（user_decisions 不查，新增放行）
```

退出码 `1`：

```bash
$ python proto.py check sandbox/design-out --base 2040489c1c64d14e7fb25067a4e58b9473efb722
```

输出：

```text
检查目录：sandbox\design-out（六个 JSON 源，无 .md 视图）
结果：有 2 项不符合
- [DEC-GAP] DEC 编号不是从 1 起连号：现有 [1, 2, 4, 5]
- [DEC-DEL] 旧模型决策 DEC-3 被删（只增不改）

覆盖率（脚本算，完成准则固定 100%，判 N == T；T 已扣不可行项）：
- 状态转移测试（N=1 转换覆盖）：T=3（覆盖项 3，不可行剔除 0），N=3，C=100%（要求 100%）→ 达标
- 边界值分析：T=2（覆盖项 3，不可行剔除 1），N=2，C=100%（要求 100%）→ 达标

DEC 旧条比对：BASE=2040489c，比对 4 条旧模型决策（user_decisions 不查，新增放行）
```

**解读**：删 DEC-5 后编号 1..4 仍然连号，DEC-GAP 不报，只有 --base 比对报出 DEC-DEL。说明「只增不改」必须由 git 基线查，不能靠连号顺带查。

#### C5 BASE 里没有该文件（首次产出）：跳过旧条比对并打印说明

用起点空提交 START（里面只有 README，没有六个 JSON）作为 --base 跑 check。

退出码 `0`：

```bash
$ python proto.py check sandbox/design-out --base 3a789944bea36eb227f0456aab075d37a39c1e1f
```

输出：

```text
检查目录：sandbox\design-out（六个 JSON 源，无 .md 视图）
结果：通过（0 项不符合）

覆盖率（脚本算，完成准则固定 100%，判 N == T；T 已扣不可行项）：
- 状态转移测试（N=1 转换覆盖）：T=3（覆盖项 3，不可行剔除 0），N=3，C=100%（要求 100%）→ 达标
- 边界值分析：T=2（覆盖项 3，不可行剔除 1），N=2，C=100%（要求 100%）→ 达标

DEC 旧条比对：跳过（BASE 3a789944 里没有 Decision Basis.json，或目录不在 git 仓库）；DEC 结构/连号检查照常
```

**解读**：票 07 已定：BASE 中无该文件或不在 git 仓库 → 无基线，跳过 DEC 旧条比对并打印说明，结构检查照常。

#### C6 --base 传了不存在的提交：参数错退 2

故意给 --base 一个解析不到的提交号。

退出码 `2`：

```bash
$ python proto.py check sandbox/design-out --base deadbeef1234
```

输出：

```text
输入错误：基线提交不存在：deadbeef1234
退出码：2
```

**解读**：对应票 07 退出码 2（输入或参数错），不会把「基线不存在」误当成「无历史可跳过」而漏查 DEC。

### 四、审查包：按 git 版本链取，全量也用 git

机制按票 07 Q6 与 2026-12-30 用户补充（全量也用 git）：主控记 BASE，每轮送审前本地提交送审版本，审查包用 BASE..HEAD / FIX_BASE..HEAD。全量审查也给 git 区间（起始..HEAD），条目范围取 HEAD 全部条目。所有内容用 git show 从提交读，不读工作区。波及半径里的「反向引用、同组存量、源码/依据变化触发」归票 03/10，本原型只实现一层向下直接引用 + 对应表行变化演示。

#### E1 首轮全量审查包：全量也给 git 区间（BASE..REV-1）

区间 BASE..REV-1（BASE 与 REV-1 都是真实提交），--mode full 表示条目范围取 HEAD 全部条目。

退出码 `0`：

```bash
$ python proto.py packet --repo sandbox/design-out --base 2040489c1c64d14e7fb25067a4e58b9473efb722 --head de0939911c6e4d73fc7f60bdc7dcf291c9612c96 --mode full --criteria sandbox/criteria-demo.md --out sample-output/packet-round1.md
```

输出：

```text
审查包已生成（全量审查（按 HEAD 全部条目））
区间：2040489c..de093991
条目统计：新增 25，改动 0，删除 0，直接引用旧条目 0，对应表连带 0
包规模：522 行 / 9417 字符
包文件：sample-output/packet-round1.md
```

包第 1–3 节（完整包见 `sample-output/packet-round1.md`）：

```text
# 审查包（全量审查（按 HEAD 全部条目））

- 版本区间：`2040489c1c64d14e7fb25067a4e58b9473efb722..de0939911c6e4d73fc7f60bdc7dcf291c9612c96`（HEAD = `de0939911c6e4d73fc7f60bdc7dcf291c9612c96`）
- 内容来源：条目全文、对应表行与覆盖率全部取自 `git show de093991:...`（提交里的六个 JSON 源），不读工作区文件
- 判据：已内嵌在本包第 7 节，子代理不用另找判据文件

## 1. 区间提交（git log --oneline）
```text
de09399 第 6 步：首轮送审版本 REV-1
```

## 2. 变更统计（git diff --stat，六份 JSON）
```text
Test Case Specification.json | 6 ++++--
 1 file changed, 4 insertions(+), 2 deletions(-)
```

## 3. 送审范围（条目清单与纳入原因）
- 本次新增条目（25）：DATA-1、DATA-2、DATA-3、DEC-1、DEC-2、DEC-3、DEC-4、DEC-5、ENV-1、ENV-2、TC-1、TC-2、TC-3、TC-4、TC-5、TCOV-1、TCOV-2、TCOV-3、TCOV-4、TCOV-5、TCOV-6、TM-1、TM-2、TP-1、TP-2
- 本次改动条目（0）：无
- 本次删除条目（0，只给编号）：无
- 变更条目直接引用的未改条目（向下引用一层，0）：无
- 对应表行变化连带纳入（候选补法演示，0）：无
- 非条目块变更（1）：覆盖项↔用例对应表
- 全量模式：上述「新增条目」列即 HEAD 全部条目（25 条）。
```

**解读**：区间里的 git log / diff --stat / git diff -U10 只统计六份 .json。B1 基线的规则里 range 覆盖是 JSON 字段，diff 直接落在行级 JSON 文本上。

#### E2 复检增量审查包：FIX_BASE..HEAD（REV-1..REV-2）

复检基线 FIX_BASE 取上一轮审查看到的 HEAD（REV-1）。本轮改 3 处：TC-2 预期、TCOV-3 描述、对应表 TCOV-2 行多挂 TC-1，另新增 DEC-6。

退出码 `0`：

```bash
$ python proto.py packet --repo sandbox/design-out --base de0939911c6e4d73fc7f60bdc7dcf291c9612c96 --head 7c21ed777e95fd2170fb4cba2feacc28f0bf8fe3 --mode incremental --criteria sandbox/criteria-demo.md --out sample-output/packet-round2.md
```

输出：

```text
审查包已生成（增量复查）
区间：de093991..7c21ed77
条目统计：新增 1，改动 2，删除 0，直接引用旧条目 2，对应表连带 1
包规模：297 行 / 6051 字符
包文件：sample-output/packet-round2.md
```

包第 1–3 节（完整包见 `sample-output/packet-round2.md`）：

```text
# 审查包（增量复查）

- 版本区间：`de0939911c6e4d73fc7f60bdc7dcf291c9612c96..7c21ed777e95fd2170fb4cba2feacc28f0bf8fe3`（HEAD = `7c21ed777e95fd2170fb4cba2feacc28f0bf8fe3`）
- 内容来源：条目全文、对应表行与覆盖率全部取自 `git show 7c21ed77:...`（提交里的六个 JSON 源），不读工作区文件
- 判据：已内嵌在本包第 7 节，子代理不用另找判据文件

## 1. 区间提交（git log --oneline）
```text
7c21ed7 第 6 步：回改后送审版本 REV-2
```

## 2. 变更统计（git diff --stat，六份 JSON）
```text
Decision Basis.json          | 8 ++++++++
 Test Case Specification.json | 7 ++++---
 2 files changed, 12 insertions(+), 3 deletions(-)
```

## 3. 送审范围（条目清单与纳入原因）
- 本次新增条目（1）：DEC-6
- 本次改动条目（2）：TC-2、TCOV-3
- 本次删除条目（0，只给编号）：无
- 变更条目直接引用的未改条目（向下引用一层，2）：TC-1、TM-1
- 对应表行变化连带纳入（候选补法演示，1）：TCOV-2
- 非条目块变更（1）：覆盖项↔用例对应表
```

**解读**：注意「直接引用旧条目」与「对应表行变化连带」两段（原型演示的补法候选）：改 TC-2 预期会自动带上它引用的编号；对应表行变化在纯条目 diff 里不算条目改动，原型演示把对应行涉及的 TCOV 与 TC 一并拉进来。正式波及规则归票 10。

#### E3 全量重审：起始提交..HEAD（START..REV-2）+ HEAD 全部条目

用户定「全量也一样用 GIT」：需要全量重审时，区间取起始提交 START 到当前 HEAD（git log / diff 仍给），条目范围取 HEAD 全部条目。

退出码 `0`：

```bash
$ python proto.py packet --repo sandbox/design-out --base 3a789944bea36eb227f0456aab075d37a39c1e1f --head 7c21ed777e95fd2170fb4cba2feacc28f0bf8fe3 --mode full --criteria sandbox/criteria-demo.md --out sample-output/packet-full.md
```

输出：

```text
审查包已生成（全量审查（按 HEAD 全部条目））
区间：3a789944..7c21ed77
条目统计：新增 26，改动 0，删除 0，直接引用旧条目 0，对应表连带 0
包规模：1009 行 / 21061 字符
包文件：sample-output/packet-full.md
```

生成的完整包文件：`sample-output/packet-full.md`

**解读**：完整包见 sample-output/packet-full.md。即使工作区后续被改脏，下面 E5 验证包内容不随工作区变化。

#### E4 区间内无变更：判空变更、不派子代理

把 FIX_BASE 和 HEAD 给成同一个提交（例如已审版本之后没有新提交）。

退出码 `10`：

```bash
$ python proto.py packet --repo sandbox/design-out --base 7c21ed777e95fd2170fb4cba2feacc28f0bf8fe3 --head 7c21ed777e95fd2170fb4cba2feacc28f0bf8fe3 --mode incremental --criteria sandbox/criteria-demo.md
```

输出：

```text
空变更：区间 7c21ed77..7c21ed77 内没有条目或对应表变更，不派子代理
```

**解读**：原型给空变更约定的退出码是 10（0 已生成 / 10 空变更不派单 / 2 输入错），正式契约里的退出码与触发阈值归票 03 子问题 4 定。

#### E5 工作区有未提交改动：审查包仍只反映送审提交（实测验证）

在沙盒工作区把 TC-1 的预期改成标记串但不提交，生成包，再跑一个检查脚本看包里有没有这个标记（含标记则退 1）。

退出码 `0`：

```bash
$ # 操作步骤：在工作区把 TC-1.expected 改为 'WORKTREE_DIRTY_MARK_不应进包' 并保存（不 git commit）
```

输出：

```text
工作区已改脏，HEAD 仍停在 REV-2
```

退出码 `0`：

```bash
$ python proto.py packet --repo sandbox/design-out --base de0939911c6e4d73fc7f60bdc7dcf291c9612c96 --head 7c21ed777e95fd2170fb4cba2feacc28f0bf8fe3 --mode incremental --criteria sandbox/criteria-demo.md --out sandbox\packet-dirty-test.md
```

输出：

```text
审查包已生成（增量复查）
区间：de093991..7c21ed77
条目统计：新增 1，改动 2，删除 0，直接引用旧条目 2，对应表连带 1
包规模：297 行 / 6051 字符
包文件：sandbox/packet-dirty-test.md
```

退出码 `0`：

```bash
$ python sandbox\check_packet_clean.py sandbox\packet-dirty-test.md
```

输出：

```text
包内是否含工作区脏标记 'WORKTREE_DIRTY_MARK_不应进包' ： False
```

**解读**：第三条检查脚本退出码 0、输出 False，表示包里不含工作区脏标记。原因：条目全文用 git show HEAD:文件 取，git log/diff 只比提交，所以脏工作区混不进送审内容。

### 五、落成对账：skill-upper 改读 JSON 后怎么对

skill-upper 已纳入本次需求（map Notes 前提 5）。原型演示两件事：①模型怎么从 JSON 拿信息（不再按六份 .md 读全文）；②脚本对账改读 JSON（原型 landing_reconcile 对应改读 JSON 的 check_landing.py + numbering.py reconcile）。

#### F1 落成对账通过：编号按 JSON 源定义核对，不可行 TCOV 豁免

对账脚本直接读六个 JSON 源拿「已定义编号全集」和「不可行 TCOV 集合」（来自 coverage_map 的 status=infeasible），只从成品的落点声明行（design_id / design_ids）核对每个编号有没有落点，再核对第七份落地方案里引用的编号都存在。默认即 --mode declared。

退出码 `0`：

```bash
$ python proto.py reconcile sandbox/base-json --artifacts sandbox/artifacts-ok --spec sandbox/artifacts-ok/Implementation Specification.md
```

输出：

```text
落成对账（skill-upper 改读 JSON 源版），模式：declared：只认成品里的 design_id:/design_ids: 落点声明行（目录名、注释正文里的偶然编号不算数）
- 定义编号全集（六个 JSON 源）：25 个；其中不可行 TCOV（不要求在成品出现）：TCOV-4
- 正向核对（成品须包含，不可行 TCOV 豁免）：19 个编号
- 反向核对（须已定义）：核对到 19 个编号
- 引锚核对（Implementation Specification.md 引用的编号须已定义）：22 个编号
- 已排除读取的派生文件：Decision Basis.json、Test Case Specification.json、Test Data Requirements.json、Test Environment Requirements.json、Test Model Specification.json、Test Procedure Specification.json（防 reconcile 拿源文件喂饱正则）
结果：通过（0 项不符合）
```

**解读**：对比现行 skill-upper 的 check_landing.py：它调 numbering.py reconcile 去解析 Test Case Specification.md 的 Markdown 对应表认「不可行」，并在成品全文用正则找编号。改读 JSON 后不可行直接取 status 字段；落点按声明行认（声明位具体是成品里的标记还是落地方案的对应表，归票 05 定）。脚本主动排除六份 JSON 源，防它们里的编号把核对喂饱。

#### F2 漏落成 1 条（删掉 TC-3 的落点声明）：全文 grep 假通过 vs 声明位核对抓出

把成品测试文件里 TC-3 的落点声明行删掉，其余不动。注意：eval.yaml 里派生的用例目录名 tp01-03-TC-3-... 还留着 TC-3 字样。同一目录分别用 grep 模式和 declared 模式跑。

退出码 `0`：

```bash
$ python proto.py reconcile sandbox/base-json --artifacts sandbox/artifacts-missing --spec sandbox/artifacts-missing/Implementation Specification.md --mode grep
```

输出：

```text
落成对账（skill-upper 改读 JSON 源版），模式：grep：全文正则找编号（旧 reconcile 式做法，目录名里的 TC-3 也算命中）
- 定义编号全集（六个 JSON 源）：25 个；其中不可行 TCOV（不要求在成品出现）：TCOV-4
- 正向核对（成品须包含，不可行 TCOV 豁免）：19 个编号
- 反向核对（须已定义）：核对到 19 个编号
- 引锚核对（Implementation Specification.md 引用的编号须已定义）：22 个编号
- 已排除读取的派生文件：Decision Basis.json、Test Case Specification.json、Test Data Requirements.json、Test Environment Requirements.json、Test Model Specification.json、Test Procedure Specification.json（防 reconcile 拿源文件喂饱正则）
结果：通过（0 项不符合）
```

退出码 `1`：

```bash
$ python proto.py reconcile sandbox/base-json --artifacts sandbox/artifacts-missing --spec sandbox/artifacts-missing/Implementation Specification.md
```

输出：

```text
落成对账（skill-upper 改读 JSON 源版），模式：declared：只认成品里的 design_id:/design_ids: 落点声明行（目录名、注释正文里的偶然编号不算数）
- 定义编号全集（六个 JSON 源）：25 个；其中不可行 TCOV（不要求在成品出现）：TCOV-4
- 正向核对（成品须包含，不可行 TCOV 豁免）：19 个编号
- 反向核对（须已定义）：核对到 18 个编号
- 引锚核对（Implementation Specification.md 引用的编号须已定义）：22 个编号
- 已排除读取的派生文件：Decision Basis.json、Test Case Specification.json、Test Data Requirements.json、Test Environment Requirements.json、Test Model Specification.json、Test Procedure Specification.json（防 reconcile 拿源文件喂饱正则）
结果：有 1 项不符合
- [LAND-FORWARD] 成品落点声明（design_id 行）里找不到编号 TC-3
```

**解读**：实测结果：grep 模式退出码是 0（判通过）——因为目录名里嵌了 TC-3，全文正则照样命中！declared 模式只认 design_id 声明行，退出码 1 报出 TC-3 未落成。这也是现行 numbering.py reconcile 全文正则方式的一个盲区（目录名内嵌编号会替漏掉的函数充数）。

#### F3 落地方案引用了六份里没有的 ENV-99：报 LAND-ANCHOR

往第七份落地方案里加一行「额外环境见 ENV-99」，其余不动。

退出码 `1`：

```bash
$ python proto.py reconcile sandbox/base-json --artifacts sandbox/artifacts-bad-anchor --spec sandbox/artifacts-bad-anchor/Implementation Specification.md
```

输出：

```text
落成对账（skill-upper 改读 JSON 源版），模式：declared：只认成品里的 design_id:/design_ids: 落点声明行（目录名、注释正文里的偶然编号不算数）
- 定义编号全集（六个 JSON 源）：25 个；其中不可行 TCOV（不要求在成品出现）：TCOV-4
- 正向核对（成品须包含，不可行 TCOV 豁免）：19 个编号
- 反向核对（须已定义）：核对到 19 个编号
- 引锚核对（Implementation Specification.md 引用的编号须已定义）：23 个编号
- 已排除读取的派生文件：Decision Basis.json、Test Case Specification.json、Test Data Requirements.json、Test Environment Requirements.json、Test Model Specification.json、Test Procedure Specification.json（防 reconcile 拿源文件喂饱正则）
结果：有 1 项不符合
- [LAND-ANCHOR] Implementation Specification.md 引用了六份里没有的编号 ENV-99
```

**解读**：引锚核对仍读 Implementation Specification.md（它是 .md，由 skill-upper 写）；只有「六份测评方案」改读 JSON。

#### F4 落点声明里写了未定义编号 DATA-99：报 LAND-BACKWARD

在成品目录多放一个 extra.yaml，里面写一行声明 design_id: DATA-99（DATA-99 在六个 JSON 源里没有定义）。

退出码 `1`：

```bash
$ python proto.py reconcile sandbox/base-json --artifacts sandbox/artifacts-bad-back --spec sandbox/artifacts-bad-back/Implementation Specification.md
```

输出：

```text
落成对账（skill-upper 改读 JSON 源版），模式：declared：只认成品里的 design_id:/design_ids: 落点声明行（目录名、注释正文里的偶然编号不算数）
- 定义编号全集（六个 JSON 源）：25 个；其中不可行 TCOV（不要求在成品出现）：TCOV-4
- 正向核对（成品须包含，不可行 TCOV 豁免）：19 个编号
- 反向核对（须已定义）：核对到 20 个编号
- 引锚核对（Implementation Specification.md 引用的编号须已定义）：22 个编号
- 已排除读取的派生文件：Decision Basis.json、Test Case Specification.json、Test Data Requirements.json、Test Environment Requirements.json、Test Model Specification.json、Test Procedure Specification.json（防 reconcile 拿源文件喂饱正则）
结果：有 1 项不符合
- [LAND-BACKWARD] 成品出现了未定义的编号 DATA-99
```

**解读**：反向核对防止落成阶段自己发明编号或写错号。

### 附：对照组——如果不改现行脚本，直接拿六个 JSON 给它会发生什么（真实运行现行脚本）

这一组跑的是仓库里现有的 plugin/skills/.../check_docs.py 和 numbering.py（原型没有改它们，它们只读 .md）。用来验证「哪些下游不改就一定会卡」。对照目录 sandbox/legacy-target 里放了六个 .json 和现行 numbering.json。

#### D1 现行 check_docs.py 对纯 JSON 目录

跑现行 plugin/skills/test-case-design/scripts/check_docs.py <只含六个 JSON 的目录>。

退出码 `1`：

```bash
$ python <仓库>/plugin/skills/test-case-design/scripts/check_docs.py <仓库>/.scratch/test-design-redesign/prototype/sandbox/legacy-target
```

输出：

```text
检查目录：C:\Study\shared-skills\.scratch\test-design-redesign\prototype\sandbox\legacy-target

  [错误] Test Model Specification.md：缺这份文档
  [错误] Test Case Specification.md：缺这份文档
  [错误] Test Procedure Specification.md：缺这份文档
  [错误] Test Data Requirements.md：缺这份文档
  [错误] Test Environment Requirements.md：缺这份文档
  [错误] Decision Basis.md：缺这份文档

六份文档一份都没读到，先确认目录对不对。
```

**解读**：现行脚本按 cd.DOCS 找六个固定 .md 文件名，报六份全缺。改法：让它直接读六个 .json（票 02 子问题 5），或写 JSON 结构检查替代 Markdown 表头解析。

#### D2 现行 numbering.py check 与 issue 对纯 JSON 目录

先跑 check，再跑 issue TC-（模拟发一个新用例号）。

退出码 `2`：

```bash
$ python <仓库>/plugin/skills/numbering-manager/scripts/numbering.py check <仓库>/.scratch/test-design-redesign/prototype/sandbox/legacy-target --config <仓库>/plugin/skills/test-case-design/numbering.json
```

输出：

```text
一份文档都没读到，列出的文档：Test Model Specification.md、Test Case Specification.md、Test Procedure Specification.md、Test Data Requirements.md、Test Environment Requirements.md、Decision Basis.md
```

退出码 `0`：

```bash
$ python <仓库>/plugin/skills/numbering-manager/scripts/numbering.py issue <仓库>/.scratch/test-design-redesign/prototype/sandbox/legacy-target TC- --config <仓库>/plugin/skills/test-case-design/numbering.json
```

输出：

```text
TC-1
```

**解读**：重点看第二条的真实结果：issue TC- 退出码是 0，发出的号是 TC-1——而盘上 JSON 里明明已经定义了 TC-1 到 TC-5！现行 numbering.py 只读六份 .md，读不到就把最大号当 0，于是从 1 重新发号。结论：JSON 源下绝不能直接调现行发号命令，发号必须改读 JSON（原型 issue 已演示）。

#### D3 现行 numbering.py reconcile（skill-upper 间接调用的对账）

跑 reconcile <六份 JSON 所在目录> <成品文件>。

退出码 `2`：

```bash
$ python <仓库>/plugin/skills/numbering-manager/scripts/numbering.py reconcile <仓库>/.scratch/test-design-redesign/prototype/sandbox/legacy-target <仓库>/.scratch/test-design-redesign/prototype/sandbox/legacy-target/artifact.txt --config <仓库>/plugin/skills/test-case-design/numbering.json
```

输出：

```text
一份文档都没读到，列出的文档：Test Model Specification.md、Test Case Specification.md、Test Procedure Specification.md、Test Data Requirements.md、Test Environment Requirements.md、Decision Basis.md
```

**解读**：reconcile 也走六份 .md 定义处 + Markdown 对应表解析。skill-upper 纳入本次需求后，这条链改为直接读 JSON（如本原型 F 组的 landing_reconcile）。

## 七、文件清单

- `prototype.html`、`prototype.md`：展示页。
- `proto.py`：逻辑模块；`build_demo.py`：场景脚本；`render_steps.py`：渲染脚本。
- `sample-output/`：六个基线 JSON、`packet-round1.md`、`packet-round2.md`、`packet-full.md`、`rules.txt`。
- `sandbox/`（重跑重建、不入库）：`design-out/` 是独立 git 仓库，含 START、BASE、REV-1、REV-2 提交。
