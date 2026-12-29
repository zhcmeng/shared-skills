# 原型：按步骤看测评方案 JSON 源 + 第 6 步复查 + 范围对账 + 落成对账

> 从上往下按编号读：每步先写做什么、谁动手、产物，再给产物真实内容和运行输出与退出码。全部数字、退出码、命令输出、文件内容由 `proto.py` 与 `build_demo.py` 在沙盒里真实运行产生；只有两处子代理返回文本为模拟（标 [模拟]）。方案目录 `sandbox/design-out` 是独立 git 仓库，第 6 步版本链的 BASE、送审版本提交与审查包区间都在它里面跑。

## 目录

1. 怎么读这份原型
2. 流程第 0 步：开工输入 + 范围基线
3. 流程第 1 步：技术选型（四个决定）
4. 流程第 2 步：TD1 建测试模型
5. 流程第 3 步：TD2 定测试覆盖项（TCOV）
6. 流程第 4 步：TD3 导出测试用例（TC + 对应表）
7. 流程第 5 步：TD4 编测试规程 + 测试数据 + 测试环境
8. 第 5 步后：决策依据的写法与 Markdown 渲染视图
9. 流程第 6 步（一）：记 BASE + 合并机械检查 check
10. 流程第 6 步（二）：回第 3–5 步补范围，重跑 check
11. 流程第 6 步（三）：补 TC-7，check 通过并写覆盖率表
12. 流程第 6 步（四）：提交送审版本 rev-1，生成首轮审查包（BASE..REV-1）
13. 流程第 6 步（五）：派 1 个只读子代理、返回与核实分拣
14. 流程第 6 步（六）：回改、重跑 check、提交 rev-2、生成复检包（FIX_BASE..HEAD）
15. 流程第 6 步（七）：复检返回、终检与汇报；零变更分支
16. 流程第 6 步（八）：机械门禁与送审前置条件的负例（临时副本上演示，不改主线）
17. 流程第 7 步：终检与渲染视图
18. 测评阶段落成环节：落成对账（不在 test-case-design 内，归 coding-workflow）
19. 收束：待拍板项、与现行方案对照、git 出现在哪


---

## 步骤 1　怎么读这份原型

- 谁动手：—

这份原型按流程顺序排成连续步骤，从上往下读：每步先写「做什么」，再写「产物」，紧接着是这个产物在沙盒里的真实内容、这一步命令的真实输出与退出码，末尾给出下一步。

- 全部数字、退出码、命令输出、文件内容由 .scratch/test-design-redesign/prototype/proto.py 与 build_demo.py 在沙盒里真实运行产生；只有两处子代理返回文本是模拟的（第 13 步的 3 个 4 行块、第 15 步的「判据核对通过」），页面标黄。
- 方案产出目录 sandbox/design-out 是独立 git 仓库：第 0 步打一个空提交作为进入第 6 步前的 HEAD（BASE）；第 6 步每轮送审前本地提交送审版本（rev-1、rev-2）；审查包按 BASE..HEAD / FIX_BASE..HEAD 的提交列表、diff --stat、diff -U10 生成；DEC 只增不改用 check --base BASE 拿 git 里的旧文件比。
- 每一步底部的「下一步」是页内锚点链接，也可用开头的目录跳转。

#### 已定前提（本轮对话 + 票 07 的结论）

- 目的地：测评方案载体格式 + 第 6 步独立复查 + 测试范围对账 + 落成对账，一起重设计，决策定完再交接 coding-workflow。
- 移除「用户直接改文档」规则：Decision Basis 的「用户决策块可直接改」删掉，方案全部由模型驱动修改；JSON 里的 user_decisions 是「模型按用户输入记录」；用户决策、模型决策两块都保留。
- 机械判定分界线：不依赖读懂语义、能用固定规则对同一份文档每次得出同一结论的检查归脚本；收不进规则的留语义判据（票 07 Q1）。
- 完成准则固定 100%，覆盖率整块归脚本：按技术算 T（扣不可行项）、N，判 N == T；C 只作显示；判据 7 与子代理的覆盖率结果段协议删掉（票 07 Q2/Q3）。
- 一个入口：check 默认跑结构/编号 + 范围对账 + 覆盖率 + DEC 只增不改 + 不可行项结构，退出码 0 通过 / 1 有不符合项 / 2 输入或参数错；--rules 一并列出全部规则；不可行项理由是否成立留语义判据（票 07 Q7/Q8）。
- 第 6 步版本链照 superpowers:subagent-driven-development 放 test-case-design 自身：主控记 BASE；每轮送审前把当前六份做本地提交（送审版本）；审查包用 BASE..HEAD（初次）与 FIX_BASE..HEAD（复检，FIX_BASE = 上一轮审查看到的 HEAD），全量用起始..HEAD；DEC 模型决策旧条只增不改（1 起连号保留），由 check --base BASE 拿 git show BASE:./Decision Basis.json 的旧条与当前比（票 07 Q4/Q5/Q6）。
- coding-workflow 配套改（已定未落盘）：SKILL.md:98 只规定每个阶段结束时做一次本地提交，删「阶段内不提交」；:147 阶段完成引用块记提交区间（起点..最后一笔）。

#### 目录（按顺序读）

见页首目录；每一步都有编号锚点。


---

## 步骤 2　流程第 0 步：开工输入 + 范围基线

- 谁动手：模型 + 脚本 scope_init
- 产物：scope-baseline.json（常驻，脚本写一次、之后只读）、方案目录的初始空提交（第 6 步记作 BASE）

#### 做什么

第 0 步仍向用户要两样：测试依据（requirements.md）与风险信息；产出目录没给就问。脚本动作有两处：一是把「被测范围全集」枚举出来写进 scope-baseline.json——后面范围对账的锚点；源码侧有三种候选口径，脚本把三种口径的清单都写进文件，主线选用 dir-all（完全不依赖 git）：源码目录全部 .py（不含 __init__.py）与测试目录全部 test_*.py（目录 glob，三口径共用）。二是方案目录 design-out 是独立 git 仓库，开工先打一个空提交，作为进入第 6 步前的 HEAD（第 9 步记作 BASE，供第 6 步的版本链与 DEC 旧条比对用）。

#### 产物内容：scope-baseline.json（真实文件全文）

```
{
  "version": 1,
  "source_mode": "dir-all",
  "scope_start_commit": "9c1223248194de91b80fd2fc9280251de826df66",
  "source_files": [
    "src/legacy_helper.py",
    "src/merge_core.py",
    "src/report.py",
    "src/util_log.py",
    "src/validate.py"
  ],
  "source_files_by_mode": {
    "dir-all": [
      "src/legacy_helper.py",
      "src/merge_core.py",
      "src/report.py",
      "src/util_log.py",
      "src/validate.py"
    ],
    "git-range": [
      "src/merge_core.py",
      "src/report.py",
      "src/util_log.py",
      "src/validate.py"
    ],
    "basis": [
      "src/merge_core.py"
    ]
  },
  "test_files": [
    "tests/test_legacy_helper.py",
    "tests/test_merge_conflict.py",
    "tests/test_merge_core.py",
    "tests/test_report.py",
    "tests/test_util.py",
    "tests/test_validate.py"
  ]
}
```

#### 源码全集三口径对照（Q2 待拍板，都是本原型真实枚举结果）

| 口径 | 规则 | 实跑结果 | 依赖 git |
|---|---|---|---|
| dir-all（原型主线） | src 目录全部 .py（不含 __init__.py） | 5 个：src/legacy_helper.py、src/merge_core.py、src/report.py、src/util_log.py、src/validate.py | 不依赖 |
| git-range | git diff <起点>..HEAD --name-only -- src | 4 个：src/merge_core.py、src/report.py、src/util_log.py、src/validate.py | 只读本地 git 历史，不需要任何提交 |
| basis | 测试依据点名的文件 | 1 个：src/merge_core.py | 不依赖；本原型里 src/report.py 不会被发现（重现漏测） |

> 备注：推荐 dir-all + 测试目录全集：完全去 git、不会漏，本需求没改的老文件（legacy_helper.py）也要写非空排除理由，理由成为可审清单（第 9 步会看到空理由被硬拦）。若被测源码目录很大、老文件极多，可选 git-range 只读区间 diff。测试文件全集 = 6 个：tests/test_legacy_helper.py、tests/test_merge_conflict.py、tests/test_merge_core.py、tests/test_report.py、tests/test_util.py、tests/test_validate.py。

#### 沙盒 proj 的 git 历史（只给 git-range 口径提供对照数据）

下面 4 个提交里夹带了 README、.scratch 计划、docs 说明文件；git-range 用 -- src 路径过滤，只看源码目录。选 dir-all 的话这一段都不需要。

```
96887ba test: 新增汇总报告与冲突测试（夹带 docs 文档）
 docs/notes.md                | 1 +
 tests/test_merge_conflict.py | 8 ++++++++
 tests/test_report.py         | 8 ++++++++
 3 files changed, 17 insertions(+)
46342cc feat2: 唯一键校验与调试标记（夹带 .scratch 计划）
 .scratch/plan.md |  1 +
 src/util_log.py  |  2 +-
 src/validate.py  | 10 ++++++++++
 3 files changed, 12 insertions(+), 1 deletion(-)
86dbc2c feat1: 空表支持 None 输入、新增汇总报告（夹带 README）
 README.md         | 2 ++
 src/merge_core.py | 2 ++
 src/report.py     | 7 +++++++
 3 files changed, 11 insertions(+)
9c12232 base: 初始版本
 README.md                   |  1 +
 src/legacy_helper.py        |  2 ++
 src/merge_core.py           | 15 +++++++++++++++
 src/util_log.py             |  2 ++
 src/validate.py             |  5 +++++
 tests/__init__.py           |  0
 tests/test_legacy_helper.py |  7 +++++++
 tests/test_merge_core.py    | 13 +++++++++++++
 tests/test_util.py          |  7 +++++++
 tests/test_validate.py      |  7 +++++++
 10 files changed, 59 insertions(+)
```


---

## 步骤 3　流程第 1 步：技术选型（四个决定）

- 谁动手：模型
- 产物：Test Model Specification.json → strategy_summary（常驻）

#### 做什么

按依据从七门技术里选技术与档位、定怎么组合、建什么模型、定风险等级，每个决定写清依据，全部落进 strategy_summary。完成准则固定 100%（票 07 Q2 已删「项目测试计划可低于 100%」分支），不再作为可配字段写进策略摘要；脚本按常量 100% 判 N == T，范围排除口径也在这里供范围对账读。

#### 产物内容：Test Model Specification.json → strategy_summary（初始版全文）

```
{
  "techniques": [
    "等价类划分"
  ],
  "risk_level": "中",
  "scope_exclusions": [
    {
      "kind": "source",
      "path": "src/legacy_helper.py",
      "reason": "本需求未改动的历史命名辅助函数，不属于本轮验收对象，且已有 test_legacy_helper.py 自测"
    },
    {
      "kind": "source",
      "path": "src/util_log.py",
      "reason": ""
    }
  ],
  "basis_docs": [
    "requirements.md"
  ]
}
```

- techniques：决定覆盖率按哪门技术算（脚本 check 里算 T、N 用）。
- risk_level、basis_docs：风险等级与测试依据清单。
- 完成准则固定 100%：不是字段，脚本按常量判 N == T；有档位的三门照旧选档。
- scope_exclusions：范围排除清单（kind=source/test，必须带非空 reason 才算豁免）。本原型故意把 src/util_log.py 的 reason 留空：第 9 步 check 的范围对账会拦它。
- JSON 键名用英文 snake_case、值写中文；字段名固定后脚本按键取值，不受全半角与写法变体影响。


---

## 步骤 4　流程第 2 步：TD1 建测试模型

- 谁动手：模型
- 产物：Test Model Specification.json → models（TM）

#### 做什么

按选定技术建测试模型，每个模型一个编号（TM-n）与英文名，后续 TCOV 与 DEC 都用编号引用它。

#### 产物内容：models（初始版全文）

```
[
  {
    "id": "TM-1",
    "name": "记录合并等价类",
    "technique": "等价类划分",
    "description": "merge_records 分为新键合并、同值重复键合并、同键异值冲突拒绝三类"
  },
  {
    "id": "TM-2",
    "name": "输入合法性分类",
    "technique": "等价类划分",
    "description": "is_empty_sheet 与 validate_keys 对空表、None、缺 key 行的分类"
  }
]
```

> 备注：模型内部怎么描述由技术决定（判定表、状态图、列表、文字），JSON 里用字段承载；编号体系不变。


---

## 步骤 5　流程第 3 步：TD2 定测试覆盖项（TCOV）

- 谁动手：模型
- 产物：Test Case Specification.json → coverage_items（TCOV）

#### 做什么

从模型导出测试覆盖项。每个 TCOV 带 technique（算覆盖率时按它归组）、model_refs（追溯到模型）与 source_files（它对应的源码文件——范围对账的源码侧依据）。判不可行的项 infeasible=true 且在 infeasible_reason 里写明原因：脚本查结构（原因非空、对应表写 infeasible 且无 TC 编号、T 剔除不可行项），理由成不成立留语义判据。

#### 产物内容：coverage_items（初始版全文）

```
[
  {
    "id": "TCOV-1",
    "name": "merge_new_key",
    "description": "merge_records 对右侧新键正常合并返回合并结果",
    "technique": "等价类划分",
    "level": "高",
    "infeasible": false,
    "model_refs": [
      "TM-1"
    ],
    "source_files": [
      "src/merge_core.py"
    ]
  },
  {
    "id": "TCOV-2",
    "name": "merge_conflict_reject",
    "description": "merge_records 对同键不同值抛 MergeError",
    "technique": "等价类划分",
    "level": "高",
    "infeasible": false,
    "model_refs": [
      "TM-1"
    ],
    "source_files": [
      "src/merge_core.py"
    ]
  },
  {
    "id": "TCOV-3",
    "name": "empty_or_none_sheet",
    "description": "is_empty_sheet 对空表与 None 返回 True",
    "technique": "等价类划分",
    "level": "中",
    "infeasible": false,
    "model_refs": [
      "TM-2"
    ],
    "source_files": [
      "src/merge_core.py"
    ]
  },
  {
    "id": "TCOV-4",
    "name": "missing_key_false",
    "description": "validate_keys 对缺少指定 key 的行返回 False",
    "technique": "等价类划分",
    "level": "高",
    "infeasible": false,
    "model_refs": [
      "TM-2"
    ],
    "source_files": [
      "src/validate.py"
    ]
  },
  {
    "id": "TCOV-6",
    "name": "huge_input_memory",
    "description": "超大输入行数触发内存溢出保护分支",
    "technique": "等价类划分",
    "level": "低",
    "infeasible": true,
    "infeasible_reason": "需要构造 10^9 行输入才能触发，验收环境 8GB 内存无法构造，判不可行",
    "model_refs": [
      "TM-2"
    ],
    "source_files": []
  }
]
```

> 备注：旧方案里覆盖项只有模型追溯、没有源码文件关联；新增 source_files 字段是范围对账能硬查「源码文件有没有建覆盖项」的前提。本原型初始漏了 src/report.py（没有以它为 source_files 的 TCOV），第 9 步 check 会报出来；TCOV-6 是预置的不可行项（原因已写，对应表 infeasible、无 TC），不计入覆盖率分母 T。


---

## 步骤 6　流程第 4 步：TD3 导出测试用例（TC + 对应表）

- 谁动手：模型
- 产物：Test Case Specification.json → test_cases、coverage_map（TC）

#### 做什么

每条用例写目标、输入、预期结果、判据落在哪一层，并把它覆盖的 TCOV 与引用的数据/环境项写成引用字段；「覆盖项 ↔ 用例」对应表逐 TCOV 列出覆盖它的用例编号。

#### 产物内容：test_cases（初始版全文）

```
[
  {
    "id": "TC-1",
    "name": "merge_basic_new_key",
    "title": "右侧新键合并",
    "input": "left={'a':1}, right={'b':2}",
    "expected": [
      "merge_records 返回值等于 {'a': 1, 'b': 2}"
    ],
    "criteria_layer": "落在输出上",
    "tcov_refs": [
      "TCOV-1"
    ],
    "data_refs": [
      "DATA-1"
    ],
    "env_refs": [
      "ENV-1"
    ]
  },
  {
    "id": "TC-2",
    "name": "merge_conflict",
    "title": "同键异值拒绝",
    "input": "left={'a':1}, right={'a':2}",
    "expected": [
      "抛出 MergeError 且消息含冲突键 a",
      "终端打印 merge failed 提示"
    ],
    "criteria_layer": "要读执行过程",
    "tcov_refs": [
      "TCOV-2"
    ],
    "data_refs": [
      "DATA-1"
    ],
    "env_refs": [
      "ENV-1"
    ]
  },
  {
    "id": "TC-3",
    "name": "empty_sheet",
    "title": "空表判定",
    "input": "rows=[]",
    "expected": [
      "is_empty_sheet([]) 返回 True"
    ],
    "criteria_layer": "落在输出上",
    "tcov_refs": [
      "TCOV-3"
    ],
    "data_refs": [
      "DATA-1"
    ],
    "env_refs": [
      "ENV-1"
    ]
  },
  {
    "id": "TC-4",
    "name": "missing_key",
    "title": "缺 key 行校验",
    "input": "rows=[{'v': 'x'}], key='id'",
    "expected": [
      "validate_keys 返回值是 False"
    ],
    "criteria_layer": "落在输出上",
    "tcov_refs": [
      "TCOV-4"
    ],
    "data_refs": [
      "DATA-2"
    ],
    "env_refs": [
      "ENV-1"
    ]
  }
]
```

#### 产物内容：coverage_map（初始版全文）

```
[
  {
    "tcov": "TCOV-1",
    "tc_refs": [
      "TC-1"
    ],
    "status": "covered"
  },
  {
    "tcov": "TCOV-2",
    "tc_refs": [
      "TC-2"
    ],
    "status": "covered"
  },
  {
    "tcov": "TCOV-3",
    "tc_refs": [],
    "status": "open"
  },
  {
    "tcov": "TCOV-4",
    "tc_refs": [
      "TC-4"
    ],
    "status": "covered"
  },
  {
    "tcov": "TCOV-6",
    "tc_refs": [],
    "status": "infeasible"
  }
]
```

- expected 拆成数组：每条判据一条，判据层（criteria_layer）只允许「落在输出上」「要读执行过程」两个值，机械检查会查。
- 引用只从规定字段解析（tcov_refs / data_refs / env_refs）：脚本只认字段，正文里写「参见 TC-99」不会被误算成必须连带审的引用旧条目。
- TC-2 初始 expected 里埋了一句附带判据「终端打印 merge failed 提示」（判据 1 的典型问题），第 13 步首轮复查会指出它。
- coverage_map 初始把 TCOV-3 留空：第 9 步第一次 check 算覆盖率 3/4=75%、第 10 步补范围后 4/5=80%，都报缺口 TCOV-3；第 11 步补 TC-7 后达标。


---

## 步骤 7　流程第 5 步：TD4 编测试规程 + 测试数据 + 测试环境

- 谁动手：模型
- 产物：Test Procedure Specification.json、Test Data Requirements.json、Test Environment Requirements.json

#### 做什么

TP 给用例排序（tc_refs 有序引用）、写每条规程执行/改动哪些测试文件（test_files，测试文件全集对账的方案侧依据）、批次与运行器；识别测试数据项（DATA）与测试环境项（ENV）。

#### 产物内容：procedures（初始版全文）

```
[
  {
    "id": "TP-1",
    "name": "merge_core 批",
    "tc_refs": [
      "TC-1",
      "TC-2",
      "TC-3"
    ],
    "test_files": [
      "tests/test_merge_core.py"
    ],
    "runner": "python -m unittest discover -s tests",
    "batch": 1,
    "data_refs": [
      "DATA-1"
    ],
    "env_refs": [
      "ENV-1"
    ]
  },
  {
    "id": "TP-2",
    "name": "validate 与回归批",
    "tc_refs": [
      "TC-4"
    ],
    "test_files": [
      "tests/test_validate.py",
      "tests/test_util.py",
      "tests/test_legacy_helper.py"
    ],
    "runner": "python -m unittest discover -s tests",
    "batch": 2,
    "data_refs": [
      "DATA-1"
    ],
    "env_refs": [
      "ENV-1"
    ]
  }
]
```

#### 产物内容：data_items 与 env_items（初始版全文）

```
{
  "data_items": [
    {
      "id": "DATA-1",
      "name": "left_rows",
      "description": "含 id=1 的单行记录表 {'a': 1}"
    },
    {
      "id": "DATA-2",
      "name": "no_id_rows",
      "description": "缺 id 字段的单行记录 [{'v': 'x'}]"
    }
  ],
  "env_items": [
    {
      "id": "ENV-1",
      "name": "local_python",
      "description": "默认本机 Python 3 解释器环境，类型：本地进程"
    }
  ]
}
```

> 备注：初始 TP 的 test_files 只列了 4 个旧测试文件（test_merge_core、test_validate、test_util、test_legacy_helper），漏了本需求新增的 tests/test_report.py 与 tests/test_merge_conflict.py——第 9 步 check 的范围对账会抓出这两条。


---

## 步骤 8　第 5 步后：决策依据的写法与 Markdown 渲染视图

- 谁动手：模型 + 脚本 render
- 产物：Decision Basis.json（常驻）；六个同名 .md 渲染视图（常驻）

#### 做什么

决策依据分两块：user_decisions（模型按用户输入记录）；model_decisions（只增不改，推翻旧条目用新条目加 supersedes 字段订正，旧条目原文保留）。同时脚本 render 把六份 JSON 渲染成同名 .md 视图（文件头标注「脚本生成，勿手改」），供人阅读、也兼容按旧文件名的 Markdown 读方案的下游（skill-upper 按六个英文文件名读全文）。

#### 产物内容：Decision Basis.json（初始版全文）

```
{
  "schema_version": 1,
  "user_decisions": [
    {
      "id": "DEC-1",
      "decision": "本轮测评覆盖需求验收条件全部条目，落成后全量测试通过",
      "source": "用户给的",
      "item_refs": []
    }
  ],
  "model_decisions": [
    {
      "id": "DEC-2",
      "decision": "本轮选等价类划分一门技术，按 100% 覆盖要求",
      "alternatives": [
        "判定表测试",
        "场景测试（用例测试）"
      ],
      "reason": "被测行为以输入类别分支为主，无复杂组合维度",
      "item_refs": [
        "TM-1",
        "TM-2"
      ]
    },
    {
      "id": "DEC-3",
      "decision": "规程按模块分为 2 个批次",
      "alternatives": [
        "单批全量顺序执行",
        "按 3 个模块分批"
      ],
      "reason": "初期只涉及 merge_core 与 validate 两批落点",
      "item_refs": [
        "TP-1",
        "TP-2"
      ]
    }
  ]
}
```

#### 产物内容：渲染出的 Test Model Specification.md（真实文件开头）

```
<!-- 由脚本从同名 .json 源渲染，勿手改 -->

# 测试模型规格说明

## 测试策略摘要

- 技术：等价类划分
- 风险等级：中
- 完成准则：覆盖率固定要求 100%（不随项目测试计划变）

## 测试模型

### TM-1 记录合并等价类

- 方法：等价类划分
- 说明：merge_records 分为新键合并、同值重复键合并、同键异值冲突拒绝三类

### TM-2 输入合法性分类

- 方法：等价类划分
- 说明：is_empty_sheet 与 validate_keys 对空表、None、缺 key 行的分类

...
```

- DEC 1 起连号由 check 查；模型决策块只增不改由 check --base BASE 查：用 git show BASE:./Decision Basis.json 的模型决策旧条与当前比，旧编号缺报 DEC-DEL-001、旧条内容变报 DEC-MOD-001（栏内去首尾空白后逐字比）；新增编号与用户决策块改动放行；BASE 中无该文件或目录不在 git 仓库时跳过并打印说明。
- 旧规则「用户决策块可直接改」和相应说明、测试断言一起删除；「用户决策」「模型决策」两块与「用户给的」来源保留。
- 渲染视图若按旧模板表头与栏目输出，只读 Markdown 的下游可以不动（设计阶段定映射）。


---

## 步骤 9　流程第 6 步（一）：记 BASE + 合并机械检查 check

- 谁动手：主控（记 BASE）+ 脚本 check
- 产物：check 报告（stdout）；退出码

#### 做什么

进入第 6 步先由主控记 BASE = git rev-parse HEAD（design-out 此时 HEAD 是第 0 步打的空提交，尚无六份方案）。随后跑 check：一个入口默认跑全部机械检查——结构/编号（编号唯一、DEC 1 起连号、引用闭合、对应表一一对应、不可行项结构与原因、判据层取值）、范围对账（读 scope-baseline.json）、覆盖率判定（按技术算 T、N，完成准则固定 100% 判 N == T，达标时写 coverage_check）、DEC 只增不改（--base BASE 拿 git 旧文件比）。退出码 0 通过 / 1 有不符合项 / 2 输入或参数错。

#### 第一次跑：不通过（退出码 1）

```
proto.py check <方案目录> --base 171fa80b

退出码：1
check：检查条目 19 个（含策略摘要共 20 个对象）。

【结构检查】
通过（编号唯一、DEC 1 起连号、引用闭合、对应表一一对应、不可行项结构与原因、判据层取值合法）。

【范围对账】
源码全集口径：dir-all；源码全集 5 个（已关联 2 个），测试文件全集 6 个（已落入规程 4 个）。
SCOPE-EXC-001 排除项 src/util_log.py（source）的排除理由为空，不能豁免范围对账
SCOPE-SRC-001 源码文件 src/report.py 在范围基线内，但未出现在任何覆盖项的 source_files 中，也未在范围排除里写明理由
SCOPE-TST-001 测试文件 tests/test_merge_conflict.py 在范围基线内，但没有任何测试规程的 test_files 包含它，也未在范围排除里写明理由
SCOPE-TST-001 测试文件 tests/test_report.py 在范围基线内，但没有任何测试规程的 test_files 包含它，也未在范围排除里写明理由

【覆盖率】（完成准则固定 100%）
等价类划分｜TCOV-1～TCOV-4｜4｜3｜75%｜要求 100%（固定）｜未达标
  COV-001 技术 等价类划分 覆盖率未达标（N != T，缺口 TCOV-3），回第 4 步补用例或按不可行处理并记 DEC
覆盖率表未写入（保持空表），补完缺口后重跑 check。

【DEC 只增不改】
DEC 旧条比对：BASE 171fa80b 中取不到 Decision Basis.json（首次产出或无基线），跳过（结构检查照旧）。

结果：不通过（5 处），退出码 1。
```

> 备注：这一轮同时给出范围对账 4 处、覆盖率 3/4=75% 未达标（缺口 TCOV-3）；DEC 旧条比对因 BASE 是空提交（首次产出）跳过并打印说明。退出码非 0 不能提交送审版本。

#### --rules：一个入口列出全部规则

```
python proto.py check --rules

退出码：0
check_docs.py 默认检查的全部规则：
  CHK-DUP：编号重复
  CHK-DEC-SEQ：决策依据编号从 1 起连号
  CHK-REF：字段引用闭合（只认引用字段）
  CHK-MAP：覆盖项与对应表一一对应，对应表引用的用例存在
  CHK-INF：不可行项：覆盖项写明不可行原因，对应表 status=infeasible 且 tc_refs 为空，T 剔除不可行项
  CHK-LAYER：criteria_layer 只允许 落在输出上 / 要读执行过程
  CHK-COV：已写入的覆盖率自检表数值合法
  COV-001：覆盖率按技术算 T（扣不可行项）、N；完成准则固定 100%，判定 N == T，缺口报 TCOV 编号
  SCOPE-EXC-001：范围排除项 kind 合法且 reason 非空
  SCOPE-SRC-001：源码全集内文件必须有 TCOV.source_files 落点或带非空理由的排除项
  SCOPE-TST-001：测试文件全集内文件必须落入某 TP.test_files 或带非空理由的排除项
  DEC-DEL-001：BASE 里的模型决策旧条目被删（只增不改）
  DEC-MOD-001：BASE 里的模型决策旧条目内容被改（只增不改）
退出码：0 通过 / 1 有不符合项 / 2 输入或参数错。
```

> 备注：规则码与 check 输出是同一份常量；退出码 0/1/2 的约定写在规则清单末尾。


---

## 步骤 10　流程第 6 步（二）：回第 3–5 步补范围，重跑 check

- 谁动手：模型（改 JSON）+ 脚本（check）
- 产物：Test Case Specification.json、Test Procedure Specification.json、Test Model Specification.json、Decision Basis.json（更新）

#### 做什么

按 check 报出的 4 处范围缺口回第 3–5 步补覆盖项、补规程落点、写明非空排除理由；顺带用 DEC-4 订正 DEC-3（只增不改）。

#### 回改的条目（真实 JSON）

```
{
  "TCOV-5（新增，关联 src/report.py）": {
    "id": "TCOV-5",
    "name": "summary_lines",
    "description": "format_summary 对非空行输出逐行 row: 前缀文本",
    "technique": "等价类划分",
    "level": "中",
    "infeasible": false,
    "model_refs": [
      "TM-2"
    ],
    "source_files": [
      "src/report.py"
    ]
  },
  "TC-5（新增）": {
    "id": "TC-5",
    "name": "summary_rows",
    "title": "非空行汇总输出",
    "input": "rows=[{'id': 1}]",
    "expected": [
      "format_summary 返回值含 row: 前缀行"
    ],
    "criteria_layer": "落在输出上",
    "tcov_refs": [
      "TCOV-5"
    ],
    "data_refs": [
      "DATA-1"
    ],
    "env_refs": [
      "ENV-1"
    ]
  },
  "TC-6（新增，补冲突测试落点）": {
    "id": "TC-6",
    "name": "conflict_unittest_landing",
    "title": "冲突拒绝落 unittest 执行",
    "input": "在 unittest 进程内执行冲突用例",
    "expected": [
      "test_conflict_raises 断言 assertRaises(MergeError) 通过"
    ],
    "criteria_layer": "落在输出上",
    "tcov_refs": [
      "TCOV-2"
    ],
    "data_refs": [
      "DATA-1"
    ],
    "env_refs": [
      "ENV-1"
    ]
  },
  "TP-3（新增，test_files 补 2 个新测试文件）": {
    "id": "TP-3",
    "name": "新增报告与冲突测试批",
    "tc_refs": [
      "TC-5",
      "TC-6"
    ],
    "test_files": [
      "tests/test_report.py",
      "tests/test_merge_conflict.py"
    ],
    "runner": "python -m unittest discover -s tests",
    "batch": 3,
    "data_refs": [
      "DATA-1"
    ],
    "env_refs": [
      "ENV-1"
    ]
  },
  "scope_exclusions 的 util_log 项（补齐理由）": {
    "kind": "source",
    "path": "src/util_log.py",
    "reason": "内部调试前缀工具，不属于对外验收行为；本需求只改了 strip 清理空格，已有 test_util.py 自测覆盖"
  },
  "DEC-4（新增，订正 DEC-3）": {
    "id": "DEC-4",
    "decision": "规程由 2 批调整为 3 批，新增报告与冲突测试独立成批",
    "alternatives": [
      "并入 TP-1",
      "新增独立 TP-3"
    ],
    "reason": "新增测试文件需要独立落点清单与明确执行顺序",
    "item_refs": [
      "TP-3"
    ],
    "supersedes": "DEC-3"
  }
}
```

#### 第二次跑：范围对账通过；覆盖率 4/5=80% 未达标（退出码 1）

```
proto.py check <方案目录> --base 171fa80b

退出码：1
check：检查条目 24 个（含策略摘要共 25 个对象）。

【结构检查】
通过（编号唯一、DEC 1 起连号、引用闭合、对应表一一对应、不可行项结构与原因、判据层取值合法）。

【范围对账】
源码全集口径：dir-all；源码全集 5 个（已关联 3 个），测试文件全集 6 个（已落入规程 6 个）。
通过。

【覆盖率】（完成准则固定 100%）
等价类划分｜TCOV-1～TCOV-5｜5｜4｜80%｜要求 100%（固定）｜未达标
  COV-001 技术 等价类划分 覆盖率未达标（N != T，缺口 TCOV-3），回第 4 步补用例或按不可行处理并记 DEC
覆盖率表未写入（保持空表），补完缺口后重跑 check。

【DEC 只增不改】
DEC 旧条比对：BASE 171fa80b 中取不到 Decision Basis.json（首次产出或无基线），跳过（结构检查照旧）。

结果：不通过（1 处），退出码 1。
```

> 备注：TCOV-6 已判不可行并写了原因，不计入分母 T，所以 T=5（TCOV-1～TCOV-5）、N=4、覆盖率 80%，缺口 TCOV-3。check 退 1，仍不能提交送审版本。


---

## 步骤 11　流程第 6 步（三）：补 TC-7，check 通过并写覆盖率表

- 谁动手：模型 + 脚本 check
- 产物：Test Case Specification.json → coverage_check（脚本写）

#### 做什么

覆盖率整块归脚本：从 coverage_items 按 technique 数分母 T（剔除 infeasible）、从 coverage_map 数 N（tc_refs 非空），完成准则固定 100%，判 N == T；C＝N÷T 只作显示。未达标不写表、退 1 报缺口 TCOV 编号；达标才把结果写进 coverage_check 并退 0。

#### 回第 4 步补 TC-7 并更新对应表

```
{
  "TC-7（新增）": {
    "id": "TC-7",
    "name": "none_sheet",
    "title": "None 输入判为空表",
    "input": "rows=None",
    "expected": [
      "is_empty_sheet(None) 返回 True"
    ],
    "criteria_layer": "落在输出上",
    "tcov_refs": [
      "TCOV-3"
    ],
    "data_refs": [
      "DATA-1"
    ],
    "env_refs": [
      "ENV-1"
    ]
  },
  "coverage_map 的 TCOV-3 行（修改后）": {
    "tcov": "TCOV-3",
    "tc_refs": [
      "TC-3",
      "TC-7"
    ],
    "status": "covered"
  }
}
```

#### 第三次跑：通过并写表（退出码 0）

```
proto.py check <方案目录> --base 171fa80b

退出码：0
check：检查条目 25 个（含策略摘要共 26 个对象）。

【结构检查】
通过（编号唯一、DEC 1 起连号、引用闭合、对应表一一对应、不可行项结构与原因、判据层取值合法）。

【范围对账】
源码全集口径：dir-all；源码全集 5 个（已关联 3 个），测试文件全集 6 个（已落入规程 6 个）。
通过。

【覆盖率】（完成准则固定 100%）
等价类划分｜TCOV-1～TCOV-5｜5｜5｜100%｜要求 100%（固定）｜达标
覆盖率全部达标（N == T，完成准则固定 100%）；已写入 Test Case Specification.json 的 coverage_check。

【DEC 只增不改】
DEC 旧条比对：BASE 171fa80b 中取不到 Decision Basis.json（首次产出或无基线），跳过（结构检查照旧）。

结果：通过（退出码 0）。
```

#### 写入 JSON 的 coverage_check

```
[
  {
    "technique": "等价类划分",
    "tcov_ids": "TCOV-1～TCOV-5",
    "T": 5,
    "N": 5,
    "ratio_text": "5÷5＝100%",
    "required": "100%"
  }
]
```

#### 同一份结果渲染到 Test Case Specification.md 的「覆盖率自检」表

```
## 覆盖率自检

| 技术 | 覆盖项编号 | T | N | 覆盖率 | 完成准则要求 |
|---|---|---|---|---|---|
| 等价类划分 | TCOV-1～TCOV-5 | 5 | 5 | 5÷5＝100% | 100% |
```

> 备注：判据 7 与子代理的覆盖率结果段、格式检查、补派名额全删：子代理不再读覆盖项清单/对应表/策略摘要去重算覆盖率。覆盖率数字只证明「方案自己的覆盖项都被用例覆盖」，管不到「该建覆盖项的没建」——那归 check 里的范围对账。


---

## 步骤 12　流程第 6 步（四）：提交送审版本 rev-1，生成首轮审查包（BASE..REV-1）

- 谁动手：主控 + 脚本 packet
- 产物：送审版本 rev-1（本地提交）；packet-round1.md（临时）

#### 做什么

照 superpowers:subagent-driven-development 的做法：每轮送审前把当前六份做一次本地提交（送审版本 rev-1）；主控再用脚本按 BASE..REV-1 生成自包含审查包 packet.md。BASE 里没有六份方案 ⇒ 首轮全量模式。包的开头按 SDD 式审查包放区间提交列表（git log）、diff --stat、diff -U10；后面放审查判据全文（临时内嵌）、变更条目全文、直接引用旧条目全文、相关对应表片段、已算覆盖率、策略摘要、模板取值要点。审查包只按已提交的版本区间生成，工作区有未提交改动会拒绝。

#### 提交送审版本 rev-1

```
git -C <方案目录> add -A && git commit -m '送审版本 rev-1：首轮方案（范围补齐、覆盖率 100%）'

BASE（进入第 6 步前的 HEAD，空提交）= 171fa80b
git add -A && git commit -m '送审版本 rev-1：首轮方案（范围补齐、覆盖率 100%）'
REV-1（首轮送审版本）= 3d0ef397

3d0ef39 送审版本 rev-1：首轮方案（范围补齐、覆盖率 100%）
171fa80 base: 进入第 6 步前的 HEAD（尚无六份方案）
```

#### 生成首轮审查包（运行输出）

```
packet_run(<方案目录>, rules.md, packet-round1.md, base=171fa80b)

退出码：0
已生成审查包（版本区间 171fa80b..3d0ef397，模式 首轮全量）：变更 25 条、引用旧条目 0 条、删除 0 条，包共 1076 行 / 20022 字符。
```

#### 产物内容：packet-round1.md（开头到第 1 个变更条目，diff 正文省略；全文见 sandbox/packet-round1.md）

```
# 独立复查审查包

## 1. 版本区间与提交统计（SDD 式审查包）
- 区间：`171fa80b..3d0ef397`（模式：首轮全量；BASE/FIX_BASE = 171fa80b，HEAD = 3d0ef397）
- 变更条目数：25；删除条目数：0；直接引用旧条目数：0；策略摘要变更：是
- 变更条目编号：TM-1、TM-2、TCOV-1、TCOV-2、TCOV-3、TCOV-4、TCOV-5、TCOV-6、TC-1、TC-2、TC-3、TC-4、TC-5、TC-6、TC-7、TP-1、TP-2、TP-3、DATA-1、DATA-2、ENV-1、DEC-1、DEC-2、DEC-3、DEC-4
- 直接引用旧条目编号：（无）
- 删除条目编号：（无）
- 审查范围边界：只审第 3 节变更条目与第 4 节直接引用旧条目（新旧矛盾顺带发现直接冲突才报）；判据第 5 条依据核对需要查源码时，只查这些条目对应的行为，不自行扩大到整篇方案或其他模块；覆盖率已由脚本计算（见第 5 节），不重算。

### 1.1 区间提交列表（git log --oneline）
```
3d0ef39 送审版本 rev-1：首轮方案（范围补齐、覆盖率 100%）
```

### 1.2 变更统计（git diff --stat，六份 JSON 源）
```
Decision Basis.json                |  52 +++++++
 Test Case Specification.json       | 277 +++++++++++++++++++++++++++++++++++++
 Test Data Requirements.json        |  15 ++
 Test Environment Requirements.json |  10 ++
 Test Model Specification.json      |  38 +++++
 Test Procedure Specification.json  |  65 +++++++++
 6 files changed, 457 insertions(+)
```

### 1.3 原始差异（git diff -U10，六份 JSON 源）
（此处省略 495 行 diff 正文，见 packet-round1.md 全文）

## 2. 审查判据（内嵌全文，临时材料）
## 总则
- 只审派单包内的变更条目与直接引用旧条目；不自行扩大到清单外旧条目；机械项由主流程脚本负责，不查不报。
- 依据核对（第 5 条）需要查源码时只读派单给的测试项源码目录、只查包内条目对应的行为，不执行被测程序。

### 1. 执行过程层用例的附带动作
- 要回答：`criteria_layer` 为「要读执行过程」的测试用例，`expected` 里有没有「做不到就算这条用例没过」以外的东西？
- 合格：每条判据都通过这一问；可有可无的附带动作写进预期结果即不符合，改法是删掉该附带判据。

### 2. 判据判行为结果，不把回复措辞当判据
- 要回答：`expected` 判的是测试依据要求的那件事有没有做到，还是只要求回复里说出某个词？
- 合格：判产物状态、返回值或可观察行为；测试依据本身要求「向用户说明/报告」时才判回复内容而不抠固定措辞。

### 3. 用户原话输入的指代唯一性
- 要回答：输入为原话且带「这段/上面那段」指代时，单读这句话能否唯一定下所指？
- 合格：能唯一定下所指为合格；字面参数或引号内原文抄写的输入不按本条判。

### 4. 无关动作与夹具/数据边界
- 要回答：这条用例的前置、输入与预期里，哪些不是判这条预期结果所必需的？
- 合格：从预期推不出来的编译、运行实现代码、写实现等无关动作须删去，或在 `item_refs` 指向的 DEC 里写明保留理由；预期本身要判按源码改的行为时源码可留在夹具。

### 5. 依据核对
- 要回答：范围内测试用例的预期结果与测试依据文档及源码在该分支的行为是否一致？
- 合格：预期有依据支撑、触发条件能走到对应分支；与依据或源码相反、把未规定的值写成硬判据的报不符合。

### 6. 两类语义一致性
- 要回答：每条范围内 TC 的预期结果能否判它声称覆盖的 TCOV？范围内 DEC 理由与改法是否自洽、与引用旧条目是否直接矛盾？
- 合格：对照第 5 节对应表与 TC 的 expected 判断；明显判不到 TCOV 要害的报不符合（只查范围内条目，不全面重核未变更旧 TC）。

## 3. 变更条目正文
### TM-1（测试模型）

```json
{
  "id": "TM-1",
  "name": "记录合并等价类",
  "technique": "等价类划分",
  "description": "merge_records 分为新键合并、同值重复键合并、同键异值冲突拒绝三类"
}
```

### TM-2（测试模型）

```json
{
  "id": "TM-2",
  "name": "输入合法性分类",
  "technique": "等价类划分",
  "description": "is_empty_sheet 与 validate_keys 对空表、None、缺 key 行的分类"
}
```

...（后续变更条目同格式，略；全文见同目录 packet-round1.md）
```

> 备注：对比现行：不再给六份文档路径 + 行号区间 + 旧 diff.txt（近 2000 行）+ prefilter.txt（800 行）+ 模板路径；子代理只拿这一个包路径 + 源码目录。包内条目全文与引用旧条目是原型形态（票 03/11 可继续定）；区间与提交统计按票 07 Q6 的 git 版本链生成。


---

## 步骤 13　流程第 6 步（五）：派 1 个只读子代理、返回与核实分拣

- 谁动手：模型（派单与分拣）+ 子代理（返回）
- 产物：子代理返回的 4 行块（对话内）、分拣表（对话内）

#### 怎么做

用 Agent 工具派 1 个 shared-skills:criteria-checker（只读，工具硬锁 Read/Grep/Glob，无 Bash，omitClaudeMd）。派单 prompt 极短：给 packet-round1.md 绝对路径 + 测试项源码目录 + 一句「按包内判据返回」。

#### 子代理返回（模拟文本，原型不真调模型）

> [模拟] 下面 3 个 4 行块是模拟的子代理返回文本；其余数字、退出码、文件内容都是真实跑出来的。

```
判据：1. 执行过程层用例的附带动作
位置：TC-2 expected 第 2 条
问题与依据：criteria_layer 为「要读执行过程」，预期里「终端打印 merge failed 提示」不是合并拒绝所必需的结果，被测不打印也能完成拒绝
改法要点：删除该附带判据，或在 DEC 写明保留理由（本处建议直接删除）

判据：6. 两类语义一致性
位置：TC-4 与 TCOV-4
问题与依据：TC-4 只写 validate_keys 返回值是 False，未指明 key 名称，疑似判不到 TCOV-4 缺 key 拒绝的要害
改法要点：核对 TCOV-4 描述并在预期里点明 key 与返回值

判据：6. 两类语义一致性
位置：TCOV-5 与 TC-5
问题与依据：TCOV-5 关联 src/report.py 汇总逻辑，当前只有非空行用例 TC-5，同文件空行输出 (empty) 分支无任何用例覆盖
改法要点：为 TCOV-5 补一条空行输入用例并更新对应表
```

#### 主流程逐条核实与分拣

| 块 | 判据 | 说了什么 | 核实结论 | 处置 |
|---|---|---|---|---|
| 1 | 判据 1 附带动作 | TC-2 预期含「终端打印 merge failed 提示」 | 属实：criteria_layer 是要读执行过程，打印提示不是拒绝所必需 | 改：删除该判据，记 DEC-5（见第 14 步） |
| 2 | 判据 6 语义一致性 | TC-4 未指明 key 名称，疑似判不到 TCOV-4 | 误报：TC-4 的 input 已写 key='id'，expected 为 validate_keys 返回 False，与 TCOV-4 描述一致 | 不改文档、不记 DEC，只在汇报里写明未采纳理由 |
| 3 | 判据 6 语义一致性 | TCOV-5 缺空行 (empty) 分支用例 | 属实：src/report.py 的 if not lines 分支无任何用例覆盖 | 改：补 TC-8 并更新对应表（触及覆盖关系 → 复检） |

> 备注：「误报不改、不记 DEC、只在汇报里写一句理由」的规则保持现行做法。


---

## 步骤 14　流程第 6 步（六）：回改、重跑 check、提交 rev-2、生成复检包（FIX_BASE..HEAD）

- 谁动手：模型（改 JSON）+ 主控 + 脚本
- 产物：送审版本 rev-2（本地提交）；packet-round2.md（临时）

#### 回改的条目（真实 JSON）

```
{
  "TC-2（修改后，删掉附带判据）": {
    "id": "TC-2",
    "name": "merge_conflict",
    "title": "同键异值拒绝",
    "input": "left={'a':1}, right={'a':2}",
    "expected": [
      "抛出 MergeError 且消息含冲突键 a"
    ],
    "criteria_layer": "要读执行过程",
    "tcov_refs": [
      "TCOV-2"
    ],
    "data_refs": [
      "DATA-1"
    ],
    "env_refs": [
      "ENV-1"
    ]
  },
  "TC-8（新增，空行汇总）": {
    "id": "TC-8",
    "name": "summary_empty",
    "title": "空行汇总输出占位文本",
    "input": "rows=[]",
    "expected": [
      "format_summary([]) 返回值等于 '(empty)'"
    ],
    "criteria_layer": "落在输出上",
    "tcov_refs": [
      "TCOV-5"
    ],
    "data_refs": [
      "DATA-1"
    ],
    "env_refs": [
      "ENV-1"
    ]
  },
  "coverage_map 的 TCOV-5 行（修改后）": {
    "tcov": "TCOV-5",
    "tc_refs": [
      "TC-5",
      "TC-8"
    ],
    "status": "covered"
  },
  "DEC-5（新增，记录删除附带判据）": {
    "id": "DEC-5",
    "decision": "删除 TC-2 预期中的「终端打印 merge failed 提示」附带判据",
    "alternatives": [
      "保留并记理由",
      "删除"
    ],
    "reason": "模块职责是合并冲突时抛异常，打印提示并非每次必做，留着会导致测试随环境时过时不过",
    "item_refs": [
      "TC-2"
    ]
  }
}
```

第 2 块（误报）不改文档、不记 DEC，只在第 15 步的汇报里写明未采纳理由。

#### 重跑 check（--base BASE）并提交送审版本 rev-2

```
check --base 171fa80b → render → git commit（送审版本 rev-2）

退出码：0
check：检查条目 27 个（含策略摘要共 28 个对象）。

【结构检查】
通过（编号唯一、DEC 1 起连号、引用闭合、对应表一一对应、不可行项结构与原因、判据层取值合法）。

【范围对账】
源码全集口径：dir-all；源码全集 5 个（已关联 3 个），测试文件全集 6 个（已落入规程 6 个）。
通过。

【覆盖率】（完成准则固定 100%）
等价类划分｜TCOV-1～TCOV-5｜5｜5｜100%｜要求 100%（固定）｜达标
覆盖率全部达标（N == T，完成准则固定 100%）；已写入 Test Case Specification.json 的 coverage_check。

【DEC 只增不改】
DEC 旧条比对：BASE 171fa80b 中取不到 Decision Basis.json（首次产出或无基线），跳过（结构检查照旧）。

结果：通过（退出码 0）。

---

git add -A && git commit -m '送审版本 rev-2：按首轮复查回改（删 TC-2 附带判据、补 TC-8、记 DEC-5）'
REV-2（第二轮送审版本 = 复检基线 FIX_BASE 的终点）= b89eb537

b89eb53 送审版本 rev-2：按首轮复查回改（删 TC-2 附带判据、补 TC-8、记 DEC-5）
3d0ef39 送审版本 rev-1：首轮方案（范围补齐、覆盖率 100%）
171fa80 base: 进入第 6 步前的 HEAD（尚无六份方案）
```

#### 生成复检包（FIX_BASE=REV-1..HEAD=REV-2）

```
packet_run(<方案目录>, rules.md, packet-round2.md, base=3d0ef397)

退出码：0
已生成审查包（版本区间 3d0ef397..b89eb537，模式 增量）：变更 3 条、引用旧条目 4 条、删除 0 条，包共 345 行 / 6847 字符。
```

#### 产物内容：packet-round2.md 全文（复检增量包，全部内容）

```
# 独立复查审查包

## 1. 版本区间与提交统计（SDD 式审查包）
- 区间：`3d0ef397..b89eb537`（模式：增量；BASE/FIX_BASE = 3d0ef397，HEAD = b89eb537）
- 变更条目数：3；删除条目数：0；直接引用旧条目数：4；策略摘要变更：否
- 变更条目编号：TC-2、TC-8、DEC-5
- 直接引用旧条目编号：TCOV-2、TCOV-5、DATA-1、ENV-1
- 删除条目编号：（无）
- 审查范围边界：只审第 3 节变更条目与第 4 节直接引用旧条目（新旧矛盾顺带发现直接冲突才报）；判据第 5 条依据核对需要查源码时，只查这些条目对应的行为，不自行扩大到整篇方案或其他模块；覆盖率已由脚本计算（见第 5 节），不重算。

### 1.1 区间提交列表（git log --oneline）
```
b89eb53 送审版本 rev-2：按首轮复查回改（删 TC-2 附带判据、补 TC-8、记 DEC-5）
```

### 1.2 变更统计（git diff --stat，六份 JSON 源）
```
Decision Basis.json          | 12 ++++++++++++
 Test Case Specification.json | 25 ++++++++++++++++++++++---
 2 files changed, 34 insertions(+), 3 deletions(-)
```

### 1.3 原始差异（git diff -U10，六份 JSON 源）
```diff
diff --git a/Decision Basis.json b/Decision Basis.json
index 7c9cf00..33b5b0c 100644
--- a/Decision Basis.json	
+++ b/Decision Basis.json	
@@ -40,13 +40,25 @@
       "decision": "规程由 2 批调整为 3 批，新增报告与冲突测试独立成批",
       "alternatives": [
         "并入 TP-1",
         "新增独立 TP-3"
       ],
       "reason": "新增测试文件需要独立落点清单与明确执行顺序",
       "item_refs": [
         "TP-3"
       ],
       "supersedes": "DEC-3"
+    },
+    {
+      "id": "DEC-5",
+      "decision": "删除 TC-2 预期中的「终端打印 merge failed 提示」附带判据",
+      "alternatives": [
+        "保留并记理由",
+        "删除"
+      ],
+      "reason": "模块职责是合并冲突时抛异常，打印提示并非每次必做，留着会导致测试随环境时过时不过",
+      "item_refs": [
+        "TC-2"
+      ]
     }
   ]
 }
diff --git a/Test Case Specification.json b/Test Case Specification.json
index dca3f7c..f922ea8 100644
--- a/Test Case Specification.json	
+++ b/Test Case Specification.json	
@@ -104,22 +104,21 @@
       "env_refs": [
         "ENV-1"
       ]
     },
     {
       "id": "TC-2",
       "name": "merge_conflict",
       "title": "同键异值拒绝",
       "input": "left={'a':1}, right={'a':2}",
       "expected": [
-        "抛出 MergeError 且消息含冲突键 a",
-        "终端打印 merge failed 提示"
+        "抛出 MergeError 且消息含冲突键 a"
       ],
       "criteria_layer": "要读执行过程",
       "tcov_refs": [
         "TCOV-2"
       ],
       "data_refs": [
         "DATA-1"
       ],
       "env_refs": [
         "ENV-1"
@@ -212,20 +211,39 @@
       "criteria_layer": "落在输出上",
       "tcov_refs": [
         "TCOV-3"
       ],
       "data_refs": [
         "DATA-1"
       ],
       "env_refs": [
         "ENV-1"
       ]
+    },
+    {
+      "id": "TC-8",
+      "name": "summary_empty",
+      "title": "空行汇总输出占位文本",
+      "input": "rows=[]",
+      "expected": [
+        "format_summary([]) 返回值等于 '(empty)'"
+      ],
+      "criteria_layer": "落在输出上",
+      "tcov_refs": [
+        "TCOV-5"
+      ],
+      "data_refs": [
+        "DATA-1"
+      ],
+      "env_refs": [
+        "ENV-1"
+      ]
     }
   ],
   "coverage_map": [
     {
       "tcov": "TCOV-1",
       "tc_refs": [
         "TC-1"
       ],
       "status": "covered"
     },
@@ -252,21 +270,22 @@
       "status": "covered"
     },
     {
       "tcov": "TCOV-6",
       "tc_refs": [],
       "status": "infeasible"
     },
     {
       "tcov": "TCOV-5",
       "tc_refs": [
-        "TC-5"
+        "TC-5",
+        "TC-8"
       ],
       "status": "covered"
     }
   ],
   "coverage_check": [
     {
       "technique": "等价类划分",
       "tcov_ids": "TCOV-1～TCOV-5",
       "T": 5,
       "N": 5,
```

## 2. 审查判据（内嵌全文，临时材料）
## 总则
- 只审派单包内的变更条目与直接引用旧条目；不自行扩大到清单外旧条目；机械项由主流程脚本负责，不查不报。
- 依据核对（第 5 条）需要查源码时只读派单给的测试项源码目录、只查包内条目对应的行为，不执行被测程序。

### 1. 执行过程层用例的附带动作
- 要回答：`criteria_layer` 为「要读执行过程」的测试用例，`expected` 里有没有「做不到就算这条用例没过」以外的东西？
- 合格：每条判据都通过这一问；可有可无的附带动作写进预期结果即不符合，改法是删掉该附带判据。

### 2. 判据判行为结果，不把回复措辞当判据
- 要回答：`expected` 判的是测试依据要求的那件事有没有做到，还是只要求回复里说出某个词？
- 合格：判产物状态、返回值或可观察行为；测试依据本身要求「向用户说明/报告」时才判回复内容而不抠固定措辞。

### 3. 用户原话输入的指代唯一性
- 要回答：输入为原话且带「这段/上面那段」指代时，单读这句话能否唯一定下所指？
- 合格：能唯一定下所指为合格；字面参数或引号内原文抄写的输入不按本条判。

### 4. 无关动作与夹具/数据边界
- 要回答：这条用例的前置、输入与预期里，哪些不是判这条预期结果所必需的？
- 合格：从预期推不出来的编译、运行实现代码、写实现等无关动作须删去，或在 `item_refs` 指向的 DEC 里写明保留理由；预期本身要判按源码改的行为时源码可留在夹具。

### 5. 依据核对
- 要回答：范围内测试用例的预期结果与测试依据文档及源码在该分支的行为是否一致？
- 合格：预期有依据支撑、触发条件能走到对应分支；与依据或源码相反、把未规定的值写成硬判据的报不符合。

### 6. 两类语义一致性
- 要回答：每条范围内 TC 的预期结果能否判它声称覆盖的 TCOV？范围内 DEC 理由与改法是否自洽、与引用旧条目是否直接矛盾？
- 合格：对照第 5 节对应表与 TC 的 expected 判断；明显判不到 TCOV 要害的报不符合（只查范围内条目，不全面重核未变更旧 TC）。

## 3. 变更条目正文
### TC-2（测试用例）

```json
{
  "id": "TC-2",
  "name": "merge_conflict",
  "title": "同键异值拒绝",
  "input": "left={'a':1}, right={'a':2}",
  "expected": [
    "抛出 MergeError 且消息含冲突键 a"
  ],
  "criteria_layer": "要读执行过程",
  "tcov_refs": [
    "TCOV-2"
  ],
  "data_refs": [
    "DATA-1"
  ],
  "env_refs": [
    "ENV-1"
  ]
}
```

### TC-8（测试用例）

```json
{
  "id": "TC-8",
  "name": "summary_empty",
  "title": "空行汇总输出占位文本",
  "input": "rows=[]",
  "expected": [
    "format_summary([]) 返回值等于 '(empty)'"
  ],
  "criteria_layer": "落在输出上",
  "tcov_refs": [
    "TCOV-5"
  ],
  "data_refs": [
    "DATA-1"
  ],
  "env_refs": [
    "ENV-1"
  ]
}
```

### DEC-5（决策依据条目）

```json
{
  "id": "DEC-5",
  "decision": "删除 TC-2 预期中的「终端打印 merge failed 提示」附带判据",
  "alternatives": [
    "保留并记理由",
    "删除"
  ],
  "reason": "模块职责是合并冲突时抛异常，打印提示并非每次必做，留着会导致测试随环境时过时不过",
  "item_refs": [
    "TC-2"
  ]
}
```

## 4. 直接引用旧条目正文
### TCOV-2（测试覆盖项）

```json
{
  "id": "TCOV-2",
  "name": "merge_conflict_reject",
  "description": "merge_records 对同键不同值抛 MergeError",
  "technique": "等价类划分",
  "level": "高",
  "infeasible": false,
  "model_refs": [
    "TM-1"
  ],
  "source_files": [
    "src/merge_core.py"
  ]
}
```

### TCOV-5（测试覆盖项）

```json
{
  "id": "TCOV-5",
  "name": "summary_lines",
  "description": "format_summary 对非空行输出逐行 row: 前缀文本",
  "technique": "等价类划分",
  "level": "中",
  "infeasible": false,
  "model_refs": [
    "TM-2"
  ],
  "source_files": [
    "src/report.py"
  ]
}
```

### DATA-1（测试数据项）

```json
{
  "id": "DATA-1",
  "name": "left_rows",
  "description": "含 id=1 的单行记录表 {'a': 1}"
}
```

### ENV-1（测试环境项）

```json
{
  "id": "ENV-1",
  "name": "local_python",
  "description": "默认本机 Python 3 解释器环境，类型：本地进程"
}
```

## 5. 相关对应表片段与已算覆盖率

| 覆盖项 | 覆盖它的测试用例 | 状态 |
|---|---|---|
| TCOV-2 | TC-2 | covered |
| TCOV-5 | TC-5、TC-8 | covered |

已算覆盖率（脚本结果）：

- 等价类划分｜TCOV-1～TCOV-5｜5｜5｜100%｜要求 100%（固定）｜达标

## 6. 测试策略摘要（全局区段）

```json
{
  "techniques": [
    "等价类划分"
  ],
  "risk_level": "中",
  "scope_exclusions": [
    {
      "kind": "source",
      "path": "src/legacy_helper.py",
      "reason": "本需求未改动的历史命名辅助函数，不属于本轮验收对象，且已有 test_legacy_helper.py 自测"
    },
    {
      "kind": "source",
      "path": "src/util_log.py",
      "reason": "内部调试前缀工具，不属于对外验收行为；本需求只改了 strip 清理空格，已有 test_util.py 自测覆盖"
    }
  ],
  "basis_docs": [
    "requirements.md"
  ]
}
```

## 7. 模板取值要点（替代整读模板文件）

- criteria_layer 取值只有两种：`落在输出上`（判产物/回复内容）与 `要读执行过程`（判执行过程动作）。
- 覆盖项 infeasible=true 表示已判不可行并须在 infeasible_reason 写明原因，对应表该行 status 写 infeasible 且 tc_refs 为空；T 已剔除不可行项。
- 覆盖率由脚本按 N == T（完成准则固定 100%）判好并写入 coverage_check，本次复查不重算覆盖率。
- DEC 模型决策块旧条目只增不改由 check --base 用 git 基线检查，本次复查不重核旧 DEC 原文。
```

> 备注：复检基线 FIX_BASE = 上一轮审查看到的 HEAD（REV-1）。复检包区间 REV-1..REV-2，只含本轮回改的 3 条变更（TC-2、TC-8、DEC-5）与 4 条直接引用旧条目（TCOV-2、TCOV-5、DATA-1、ENV-1）。触发规则：原型按「回改后提交 rev-2 就出增量复检包」；现行「触及覆盖关系或改增 TC 超 10 条」阈值留不留，待票 03/10 定。


---

## 步骤 15　流程第 6 步（七）：复检返回、终检与汇报；零变更分支

- 谁动手：脚本 + 模型
- 产物：最终 JSON 与渲染视图；第 6 步完成汇报

#### 复检返回（模拟文本）

> [模拟] 模拟复检返回：一行「判据核对通过」。

#### 终检与汇报（真实输出）

```
python proto.py check <原型目录>\sandbox\design-out --base 171fa80b

退出码：0
check：检查条目 27 个（含策略摘要共 28 个对象）。

【结构检查】
通过（编号唯一、DEC 1 起连号、引用闭合、对应表一一对应、不可行项结构与原因、判据层取值合法）。

【范围对账】
源码全集口径：dir-all；源码全集 5 个（已关联 3 个），测试文件全集 6 个（已落入规程 6 个）。
通过。

【覆盖率】（完成准则固定 100%）
等价类划分｜TCOV-1～TCOV-5｜5｜5｜100%｜要求 100%（固定）｜达标
覆盖率全部达标（N == T，完成准则固定 100%）；已写入 Test Case Specification.json 的 coverage_check。

【DEC 只增不改】
DEC 旧条比对：BASE 171fa80b 中取不到 Decision Basis.json（首次产出或无基线），跳过（结构检查照旧）。

结果：通过（退出码 0）。

第 6 步汇报：首轮独立复查报 3 条，采纳 2 条（删 TC-2 附带判据、补 TC-8 覆盖空行汇总，已记 DEC-5），未采纳 1 条（TC-4 判据指代误报：TC-4 输入栏已写明 key='id'、TCOV-4 只要求缺指定 key 返回 False，两者一致，未改文档、未记 DEC）。复检返回「判据核对通过」。最终 check 退 0；覆盖率（脚本算）：等价类划分 5/5 = 100%（完成准则固定 100%）。第 6 步在方案目录做了 2 次本地送审提交：rev-1、rev-2。
```

> 备注：最终 check 仍传 --base BASE（固定为进入第 6 步前的 HEAD，BASE 是空提交所以 DEC 旧条比对跳过）。第 6 步在方案目录共做 2 次本地送审提交（rev-1、rev-2）；之后不改文档，不再重跑。

#### 零变更分支：条目改过又改回、工作区干净且无新提交，审查包判空变更

把 TC-4 的 input 临时改成别的值写盘，再改回原值写盘；工作区相对 rev-2 干净，以 rev-2 为起点生成审查包：

```
packet_run(<方案目录>, rules.md, packet-round3.md, base=b89eb537)

退出码：0
git status --porcelain（六份 JSON 源）：（空，工作区干净）

审查包结果：b89eb537..b89eb537 六份 JSON 源无变更 → 不派子代理。
```

#### 产物内容：packet-round3.md 全文

```
# 独立复查审查包

版本区间 b89eb537..b89eb537 内六份 JSON 源无变更（空变更）。主流程不派子代理。
```

> 备注：已审版本 rev-2 之后没有新提交，审查包判空变更，不派子代理。


---

## 步骤 16　流程第 6 步（八）：机械门禁与送审前置条件的负例（临时副本上演示，不改主线）

- 谁动手：脚本 + 模型
- 产物：各负例的 stdout 与退出码

#### 做什么

在临时副本上分别演示四种失败：DEC 旧条被改（只增不改）、引用字段写不存在的编号、不可行项原因为空、工作区有未提交改动就生成审查包。

#### 负例 1：旧模型决策 DEC-2 的理由被改（--base REV-1）

```
python proto.py check <原型目录>\sandbox\_neg-dec --base 3d0ef397

退出码：1
check：检查条目 28 个（含策略摘要共 29 个对象）。

【结构检查】
通过（编号唯一、DEC 1 起连号、引用闭合、对应表一一对应、不可行项结构与原因、判据层取值合法）。

【范围对账】
源码全集口径：dir-all；源码全集 5 个（已关联 3 个），测试文件全集 6 个（已落入规程 6 个）。
通过。

【覆盖率】（完成准则固定 100%）
等价类划分｜TCOV-1～TCOV-5｜5｜5｜100%｜要求 100%（固定）｜达标
覆盖率全部达标（N == T，完成准则固定 100%）；已写入 Test Case Specification.json 的 coverage_check。

【DEC 只增不改】
DEC 旧条比对（BASE 3d0ef397）：模型决策旧条 3 条，被删 0 条、被改 1 条；新增条目与用户决策块改动放行。
DEC-MOD-001 模型决策 DEC-2 的旧条内容被改（只增不改）：涉及字段 reason；改口径请新增一条 DEC 并用 supersedes 指向旧条

结果：不通过（1 处），退出码 1。
```

> 备注：BASE 固定取上一版（REV-1）；副本里把改过 DEC-2 的提交再提交一次也不移动 BASE，旧条被改仍被查出 DEC-MOD-001；同批新增的 DEC-5、DEC-6 不报（只增不改允许新增与订正条目，历史靠 git 提交记录看）。

#### 负例 2：引用字段写了不存在的编号 DATA-99

```
python proto.py check <原型目录>\sandbox\_neg-ref --base 171fa80b

退出码：1
check：检查条目 27 个（含策略摘要共 28 个对象）。

【结构检查】
CHK-REF TC-1 引用了未定义的条目 DATA-99（字段引用闭合检查）

【范围对账】
源码全集口径：dir-all；源码全集 5 个（已关联 3 个），测试文件全集 6 个（已落入规程 6 个）。
通过。

【覆盖率】（完成准则固定 100%）
等价类划分｜TCOV-1～TCOV-5｜5｜5｜100%｜要求 100%（固定）｜达标
覆盖率全部达标（N == T，完成准则固定 100%）；已写入 Test Case Specification.json 的 coverage_check。

【DEC 只增不改】
DEC 旧条比对：BASE 171fa80b 中取不到 Decision Basis.json（首次产出或无基线），跳过（结构检查照旧）。

结果：不通过（1 处），退出码 1。
```

> 备注：引用只从规定字段解析；正文里写「参见 TC-99 的例子」不会被误算成必须连带审的引用旧条目。

#### 负例 3：不可行项写了 infeasible=true 但原因为空

```
python proto.py check <原型目录>\sandbox\_neg-inf --base 171fa80b

退出码：1
check：检查条目 27 个（含策略摘要共 28 个对象）。

【结构检查】
CHK-INF 覆盖项 TCOV-6 判了不可行，但 infeasible_reason 为空（须写明不可行原因）

【范围对账】
源码全集口径：dir-all；源码全集 5 个（已关联 3 个），测试文件全集 6 个（已落入规程 6 个）。
通过。

【覆盖率】（完成准则固定 100%）
等价类划分｜TCOV-1～TCOV-5｜5｜5｜100%｜要求 100%（固定）｜达标
覆盖率全部达标（N == T，完成准则固定 100%）；已写入 Test Case Specification.json 的 coverage_check。

【DEC 只增不改】
DEC 旧条比对：BASE 171fa80b 中取不到 Decision Basis.json（首次产出或无基线），跳过（结构检查照旧）。

结果：不通过（1 处），退出码 1。
```

> 备注：机械只查不可行项结构；理由成不成立、剔除是否补记 DEC 留给语义判据（票 09 定措辞）。

#### 负例 4：改完文档没提交送审版本就生成审查包

```
packet_run(<副本目录>, rules.md, base=REV-2)

退出码：1
工作区有未提交改动（Test Case Specification.json）。本轮送审前先提交送审版本（git commit），审查包只按已提交的版本区间生成。
```

> 备注：审查包只按已提交的版本区间生成；工作区脏时先提交送审版本（rev-n），再生成包。


---

## 步骤 17　流程第 7 步：终检与渲染视图

- 谁动手：脚本 check / render
- 产物：六份同名 .md 渲染视图（最终）

#### 做什么

终检 = check --base BASE 退 0（第 6 步最后一次结果沿用，其间不再改文档）；render 把六份 Markdown 视图刷新到最新。下面是最终渲染出的 Test Case Specification.md（脚本从 JSON 生成，文件头注释勿手改）。

#### 产物内容：Test Case Specification.md（全文）

```
<!-- 由脚本从同名 .json 源渲染，勿手改 -->

# 测试用例规格说明

## 测试覆盖项清单

| 编号 | 描述 | 方法 | 级别 | 不可行 | 不可行原因 |
|---|---|---|---|---|---|
| TCOV-1 | merge_records 对右侧新键正常合并返回合并结果 | 等价类划分 | 高 | 否 | — |
| TCOV-2 | merge_records 对同键不同值抛 MergeError | 等价类划分 | 高 | 否 | — |
| TCOV-3 | is_empty_sheet 对空表与 None 返回 True | 等价类划分 | 中 | 否 | — |
| TCOV-4 | validate_keys 对缺少指定 key 的行返回 False | 等价类划分 | 高 | 否 | — |
| TCOV-6 | 超大输入行数触发内存溢出保护分支 | 等价类划分 | 低 | 是 | 需要构造 10^9 行输入才能触发，验收环境 8GB 内存无法构造，判不可行 |
| TCOV-5 | format_summary 对非空行输出逐行 row: 前缀文本 | 等价类划分 | 中 | 否 | — |

## 测试用例

| 编号 | 目标 | 输入 | 预期结果 | 判据落在哪一层 | 追溯覆盖项 |
|---|---|---|---|---|---|
| TC-1 | 右侧新键合并 | left={'a':1}, right={'b':2} | merge_records 返回值等于 {'a': 1, 'b': 2} | 落在输出上 | TCOV-1 |
| TC-2 | 同键异值拒绝 | left={'a':1}, right={'a':2} | 抛出 MergeError 且消息含冲突键 a | 要读执行过程 | TCOV-2 |
| TC-3 | 空表判定 | rows=[] | is_empty_sheet([]) 返回 True | 落在输出上 | TCOV-3 |
| TC-4 | 缺 key 行校验 | rows=[{'v': 'x'}], key='id' | validate_keys 返回值是 False | 落在输出上 | TCOV-4 |
| TC-5 | 非空行汇总输出 | rows=[{'id': 1}] | format_summary 返回值含 row: 前缀行 | 落在输出上 | TCOV-5 |
| TC-6 | 冲突拒绝落 unittest 执行 | 在 unittest 进程内执行冲突用例 | test_conflict_raises 断言 assertRaises(MergeError) 通过 | 落在输出上 | TCOV-2 |
| TC-7 | None 输入判为空表 | rows=None | is_empty_sheet(None) 返回 True | 落在输出上 | TCOV-3 |
| TC-8 | 空行汇总输出占位文本 | rows=[] | format_summary([]) 返回值等于 '(empty)' | 落在输出上 | TCOV-5 |

## 覆盖项 ↔ 用例对应表

| 覆盖项编号 | 覆盖它的用例编号 | 状态 |
|---|---|---|
| TCOV-1 | TC-1 | covered |
| TCOV-2 | TC-2 | covered |
| TCOV-3 | TC-3、TC-7 | covered |
| TCOV-4 | TC-4 | covered |
| TCOV-6 | （空） | infeasible |
| TCOV-5 | TC-5、TC-8 | covered |

## 覆盖率自检

| 技术 | 覆盖项编号 | T | N | 覆盖率 | 完成准则要求 |
|---|---|---|---|---|---|
| 等价类划分 | TCOV-1～TCOV-5 | 5 | 5 | 5÷5＝100% | 100% |
```


---

## 步骤 18　测评阶段落成环节：落成对账（不在 test-case-design 内，归 coding-workflow）

- 谁动手：模型（landing-map、补测试）+ 脚本 landing-check
- 产物：landing-map.json（常驻）、测试文件更新

#### 做什么

landing-map.json 把方案里每条 TC 映射到测试文件::方法；landing-check 做三件事：① 每条 TC 有映射（LAND-001）；② AST 查映射的方法存在且有断言（LAND-002/003；看 assert 语句、self.assert* 调用、assertRaises）；③ 子进程 sys.settrace 跑全量 unittest，统计范围基线内未排除源文件的语句行覆盖，未命中行必须补测或写进 accepted_uncovered 并给理由（LAND-COV-001）；unittest 有失败报 LAND-TEST-001。

#### 初次映射（只映射 4 条 TC，TC-3 指到无断言方法 test_touch_only）

```
{
  "version": 1,
  "map": [
    {
      "tc": "TC-1",
      "file": "tests/test_merge_core.py",
      "func": "test_merge_new_key"
    },
    {
      "tc": "TC-2",
      "file": "tests/test_merge_conflict.py",
      "func": "test_conflict_raises"
    },
    {
      "tc": "TC-3",
      "file": "tests/test_merge_core.py",
      "func": "test_touch_only"
    },
    {
      "tc": "TC-4",
      "file": "tests/test_validate.py",
      "func": "test_missing_key"
    }
  ],
  "accepted_uncovered": []
}
```

#### 第一次跑：不通过（退出码 1，8 处）

```
python landing-check <方案目录> <项目目录>（内部：AST 查断言 + 子进程 settrace 跑全量 unittest 统计源码行覆盖）

退出码：1
测试与行覆盖子进程退出码：0
全量 unittest：运行 8 项，失败 0，错误 0。
源码行覆盖（范围基线内、未排除的 3 个文件，AST 语句行口径）：
  - src/merge_core.py：命中 12/13 行，未命中 [16]
  - src/report.py：命中 6/7 行，未命中 [6]
  - src/validate.py：命中 5/13 行，未命中 [5, 9, 10, 11, 12, 13, 14, 15]
LAND-001 测试用例 TC-5 未在 landing-map.json 中映射到任何测试方法（不接受按模块估算已覆盖）
LAND-001 测试用例 TC-6 未在 landing-map.json 中映射到任何测试方法（不接受按模块估算已覆盖）
LAND-001 测试用例 TC-7 未在 landing-map.json 中映射到任何测试方法（不接受按模块估算已覆盖）
LAND-001 测试用例 TC-8 未在 landing-map.json 中映射到任何测试方法（不接受按模块估算已覆盖）
LAND-002 映射的测试方法没有任何断言：tests/test_merge_core.py::test_touch_only（TC TC-3）
LAND-COV-001 src/merge_core.py 有 1 行未执行且未写明不可行理由，行号 [16]
LAND-COV-001 src/report.py 有 1 行未执行且未写明不可行理由，行号 [6]
LAND-COV-001 src/validate.py 有 8 行未执行且未写明不可行理由，行号 [5, 9, 10, 11, 12, 13, 14, 15]
结果：落成对账不通过（8 处），退出码 1。
```

> 备注：LAND-002 拦下「挂在已有 unittest 上但没有断言」的方法（正对应本次诊断 17110 的承认）；行覆盖再兜住函数内的分支（文件级范围对账管不到函数内）：report.py 的 (empty) 分支、validate.py 的 require_unique 整段、merge_core.py 的 rows is None 分支。

#### 回改：补真实测试断言（最终测试文件全文）

```
import unittest
from merge_core import merge_records, is_empty_sheet


class MergeCoreTest(unittest.TestCase):
    def test_merge_new_key(self):
        self.assertEqual(merge_records({"a": 1}, {"b": 2}), {"a": 1, "b": 2})

    def test_empty_sheet(self):
        self.assertTrue(is_empty_sheet([]))

    def test_touch_only(self):
        merge_records({"a": 1}, {"b": 2})

    def test_is_empty_none(self):
        self.assertIs(is_empty_sheet(None), True)
```

```
import unittest
from report import format_summary


class ReportTest(unittest.TestCase):
    def test_format_summary_rows(self):
        out = format_summary([{"id": 1}])
        self.assertIn("row:", out)

    def test_format_summary_empty(self):
        self.assertEqual(format_summary([]), '(empty)')
```

```
import unittest
from validate import validate_keys, require_unique


class ValidateTest(unittest.TestCase):
    def test_missing_key(self):
        self.assertFalse(validate_keys([{"v": "x"}], key="id"))

    def test_validate_ok(self):
        self.assertTrue(validate_keys([{"id": 1}], key="id"))

    def test_require_unique_ok(self):
        self.assertTrue(require_unique([{"id": 1}, {"id": 2}]))

    def test_require_unique_dup(self):
        with self.assertRaises(ValueError):
            require_unique([{"id": 1}, {"id": 1}])
```

#### 回改：最终 landing-map.json（全文）

```
{
  "version": 1,
  "map": [
    {
      "tc": "TC-1",
      "file": "tests/test_merge_core.py",
      "func": "test_merge_new_key"
    },
    {
      "tc": "TC-2",
      "file": "tests/test_merge_conflict.py",
      "func": "test_conflict_raises"
    },
    {
      "tc": "TC-3",
      "file": "tests/test_merge_core.py",
      "func": "test_empty_sheet"
    },
    {
      "tc": "TC-4",
      "file": "tests/test_validate.py",
      "func": "test_missing_key"
    },
    {
      "tc": "TC-5",
      "file": "tests/test_report.py",
      "func": "test_format_summary_rows"
    },
    {
      "tc": "TC-6",
      "file": "tests/test_merge_conflict.py",
      "func": "test_conflict_raises"
    },
    {
      "tc": "TC-7",
      "file": "tests/test_merge_core.py",
      "func": "test_is_empty_none"
    },
    {
      "tc": "TC-8",
      "file": "tests/test_report.py",
      "func": "test_format_summary_empty"
    }
  ],
  "accepted_uncovered": []
}
```

#### 第二次跑：通过（退出码 0）

```
python landing-check <方案目录> <项目目录>（内部：AST 查断言 + 子进程 settrace 跑全量 unittest 统计源码行覆盖）

退出码：0
测试与行覆盖子进程退出码：0
全量 unittest：运行 13 项，失败 0，错误 0。
源码行覆盖（范围基线内、未排除的 3 个文件，AST 语句行口径）：
  - src/merge_core.py：命中 13/13 行，未命中 无
  - src/report.py：命中 7/7 行，未命中 无
  - src/validate.py：命中 13/13 行，未命中 无
结果：落成对账通过（映射齐、每处方法有断言、全量通过、源码行覆盖达标或有理由），退出码 0。
```


---

## 步骤 19　收束：待拍板项、与现行方案对照、git 出现在哪

- 谁动手：—

#### 待拍板项

| 项 | 原型里的假设 | 要定什么 |
|---|---|---|
| Q2 源码全集口径 | dir-all（原型主线）；git-range 只读 / basis 点名作为对照 | 选哪个口径 |
| JSON 键名 | 英文 snake_case 字段名，值中文 | 是否需要中文字段名 |
| Markdown 渲染视图 | 保留，同名 .md 由脚本渲染、头注勿手改 | 是否保留；渲染是否严格按旧模板表头（供 skill-upper 等下游） |
| 基础文件存放 | scope-baseline.json 放产出目录常驻，随送审提交进版本链 | 是否放临时目录 / 是否随产出提交 |
| numbering.json 是否沿用 | 原型未接（check 直接查连号/唯一） | 沿用（numbering-manager 改读 JSON）或由新检查取代 |
| 复检触发 | 回改后提交 rev-2 就出增量复检包（本轮 345 行） | 是否保留「触及覆盖关系或 >10 条」的阈值 |
| 审查包内容 | SDD 式 commits/stat/diff -U10 + 自包含的判据与条目全文（首轮 1076 行，复检 345 行） | 自包含条目正文是否保留、首轮包要不要更小（票 03/11 定） |
| 行覆盖口径 | 原型用 AST 语句行近似 + sys.settrace | 正式建议 coverage.py 或 trace 模块 |

#### 与现行方案（1.46.19 第 6 步）对照

| 维度 | 现行方案 | 本原型 |
|---|---|---|
| 载体 | 六份手写 Markdown 表格 + 叙述 | 六个 JSON 源（键英文、值中文）+ 脚本渲染同名 .md 视图 |
| 增量范围 | 固定 B0 的 git diff 截六份文档（多轮退化全量） | SDD 式 git 版本链：主控记 BASE，每轮送审前提交送审版本，审查包按 BASE..HEAD / FIX_BASE..HEAD（FIX_BASE = 上一轮审查看到的 HEAD） |
| 子代理输入 | 8 项路径 + 行号区间 + diff.txt（约 1900 行）+ prefilter.txt（约 800 行） | 单个自包含 packet.md，开头带 SDD 式提交列表、stat、diff -U10；复检包只含本轮回改条目与直接引用旧条目 |
| 覆盖率 | 子代理每轮读三块全量重算 + 结果段格式校验 + 补派名额 + 判据 7 | check 单入口脚本算 T、N，完成准则固定 100% 判 N == T，写表报缺口；判据 7 与结果段协议删除 |
| 复检 | 条件复检至多一次，固定 B0 基线下实际还是全量 | 回改后提交 rev-2，复检包取 FIX_BASE..HEAD 的变更条目与引用旧条目（345 行 vs 首轮 1076 行） |
| 测试范围 | 只有方案自己的 TCOV，覆盖率 100% 不保证代码/测试全覆盖 | 范围对账并入 check 每次全量跑：源码文件 ↔ TCOV.source_files / 非空排除理由；测试文件 ↔ TP.test_files / 非空理由 |
| 不可行项 | 无判据核理由 | 结构归脚本（原因非空、对应表 infeasible 无 TC、T 剔除）；理由成立留语义判据 |
| 落成 | 模型自建第 9 步，完成 = unittest 全绿 | 落成对账：TC→方法映射与断言检查 + 全量跑测 + 源码行覆盖未命中清单 |
| 入口 | 「手上已经有一组用例」旁路入口（被绕过且绕过补模型/覆盖项） | 取消旁路，一条主流程；已有方案继承编号、增量修订 |
| 用户直改 | Decision Basis 用户决策块用户可直接改 | 移除；全部模型驱动修改；DEC 订正用 supersedes 字段；两块都保留 |
| DEC 只增不改 | 规则写了但没有代码检查 | check --base BASE 用 git show BASE:./Decision Basis.json 比模型决策旧条；旧条被删/被改报错，新增与用户决策块改动放行 |
| git | 第 6 步要求普通提交、固定 B0、非 git 仓库不做第 6 步 | 第 6 步照 SDD 式版本链在方案目录做送审本地提交（BASE、REV-n、FIX_BASE）；范围对账源码全集仍按票 04（dir-all 不依赖 git） |

#### git 在本方案里出现在哪

- 第 6 步版本链（票 07 Q6）：方案目录 sandbox/design-out 是独立 git 仓库；第 0 步打一个空提交作为进入第 6 步前的 HEAD（BASE）；每轮送审前主控把当前六份做一次本地提交（rev-1、rev-2）；审查包从 BASE..REV-1（首轮）与 REV-1..REV-2（复检）取提交列表、diff --stat、diff -U10；DEC 只增不改用 check --base BASE 拿 git show BASE:./Decision Basis.json 的旧模型决策与当前比（第 16 步负例演示旧条被改报 DEC-MOD-001）。
- 方案目录的提交历史（第 6 步完成后，共 3 个提交：空 base、rev-1、rev-2）：
- 源码全集口径仍是候选（票 04）：git-range 只读一次 git diff 起点..HEAD --name-only -- src，只读、不提交；主线 dir-all 不用它。
- 落成对账的行覆盖证据用 sys.settrace + unittest 子进程，不用 git。

```
b89eb53 送审版本 rev-2：按首轮复查回改（删 TC-2 附带判据、补 TC-8、记 DEC-5）
3d0ef39 送审版本 rev-1：首轮方案（范围补齐、覆盖率 100%）
171fa80 base: 进入第 6 步前的 HEAD（尚无六份方案）
```

#### 原型文件位置

- HTML 页：.scratch/test-design-redesign/prototype/prototype.html（本文件）
- Markdown 版：.scratch/test-design-redesign/prototype/prototype.md（同内容）
- 原型脚本：.scratch/test-design-redesign/prototype/proto.py（check_docs 单入口含结构/范围对账/覆盖率/DEC、packet_run 按 git 版本链生成审查包、landing_check、render_all_markdown）与 build_demo.py（搭沙盒与跑 16 个场景）
- 沙盒：.scratch/test-design-redesign/prototype/sandbox/design-out（方案产出目录，独立 git 仓库，含 base/rev-1/rev-2 提交）与 sandbox/proj（被测示例项目）
- 场景记录原文：.scratch/test-design-redesign/prototype/records.json
