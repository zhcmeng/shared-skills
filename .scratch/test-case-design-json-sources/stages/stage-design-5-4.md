# 实施子阶段 5-4 设计：审核备料、对账与聚合

本设计开头精确引用它依赖的定稿：

- `.scratch/test-case-design-json-sources/requirements.md` 的 `Status` 节、`范围内` 节「机械检查脚本」子命令契约与只读/临时材料行、`输入与取值范围` 节「退出码」「临时材料目录」行、`正常结果` 节「审前备料与对账」行、`异常结果` 节「`reconcile` 未审全」行、`怎么算做完` 节「语义审核体系」行；
- `.scratch/test-case-design-json-sources/issues/08-semantic-criteria-groups.md` 第 1 节「分组、编号与对账总框架」中的报告格式契约、`## 已核对条目` 与 `reconcile` 规则、各判据组应审清单，第 3.1 节子命令与时序、第 3.2 节共享备料附件、第 3.3 节各组专属备料附件、第 5 节整体审查材料路径，第 6.1、6.2、6.3 节与 `prep-review`/`reconcile`/`aggregate-reports` 有关的部分；
- `.scratch/test-case-design-json-sources/issues/04-mechanical-script-one-pass.md` 的 `Question` 节「已确认的子决策」第 8 条脚本文件组织与三个子命令契约；
- `.scratch/test-case-design-json-sources/issues/07-full-review-n-plus-1.md` 的 `Answer` 节第 1～4 条与「追加订正（票 08 定稿…）」第 2、3 条；
- `.scratch/test-case-design-json-sources/issues/09-fix-and-rereview-loop.md` 的 `Answer` 节已确认第 8、9 条与票 08 定稿移交输入第 2、3 条中与复审 `reconcile`、复审报告段落顺序、范围外观察不入对账有关的定稿；
- `.scratch/test-case-design-json-sources/issues/10-review-runtime-and-model-params.md` 的 `Answer` 节「审核运行材料、台账、模型参数与第 6/7 步衔接定稿摘要」第 1～6 条；
- `.scratch/test-case-design-json-sources/architecture-design.md` 的 `外部强加的约束` 节、`模块清单与职责` 节（脚本入口、`loader`、`vocab`、`report`、`prepare`、`review` 各行）、`依赖方向` 节、`跨模块抽象` 节、`技术选型与部署形态` 节、`架构原则与跨阶段约束` 节；
- `.scratch/test-case-design-json-sources/high-level-design.md` 的 `适用性` 节（本层不适用，`Status: frozen`）；
- `.scratch/test-case-design-json-sources/nonfunctional-requirements.md` 的 `Status` 节（整份不适用）；
- `.scratch/test-case-design-json-sources/stages/stage-design-5-1.md` 的 `公开接口清单（判据 3）` 节（`tcd.loader`、`tcd.report`、`scripts/check_docs.py`）；
- `.scratch/test-case-design-json-sources/stages/stage-design-5-3.md` 的 `公开接口清单（判据 3）` 节、`数据结构（判据 8）` 节（`Report`、`RULES`）、`处理逻辑与判断顺序（判据 10）` 节（`checks.cmd_check`、`_rules.rules_text`）、`模块内部抽象（判据 12）` 节；
- `.scratch/test-case-design-json-sources/plan.md` 的「实施子阶段 5-4」小节；
- `plugin/skills/test-case-design/references/review-criteria.md` 的 `总则` 节、`判据组 1` 至 `判据组 8` 各节、`整体审查判据` 节、`复审判据与报告格式` 节；
- `plugin/skills/test-case-design/references/文档模板.md` 的 `三、测试模型规格说明` 至 `九、决策依据` 各节字段表与 `填写口径`；
- `plugin/skills/test-case-design/references/覆盖率与完成准则.md` 的 `三、各技术的覆盖率要求` 节与 `四、覆盖率的计算、判定与写入` 节；
- 现行待改文件与只读参照：`plugin/skills/test-case-design/scripts/check_docs.py`（追加三个子命令分派）、`plugin/skills/test-case-design/scripts/tcd/prepare.py`（新增）、`plugin/skills/test-case-design/scripts/tcd/review.py`（新增）、`plugin/skills/test-case-design/scripts/tcd/vocab.py`（追加审核材料常量）、`plugin/skills/test-case-design/scripts/tcd/checks/_rules.py`（只改用用法与退出码说明段）、`tests/test-case-design/` 中本子阶段测试与入口测试；`scripts/review_prep.py`（只作候选词表与分句方式参照，5-5 删除）、`tcd/loader.py`、`tcd/report.py`、`tcd/checks/__init__.py` 本子阶段不改。

## Intent and the why

本实施子阶段交付三个审核辅助子命令，覆盖全量审核 N+1 的脚本侧材料与对账：

1. `prep-review` 在派出 8 个判据组之前运行：确认机械检查退 0（或读取已确认退 0 的机械报告），把共用的六个 JSON 与依据路径、工具边界、`TC ↔ TCOV ↔ 模型元素` 展开与反向映射、TC 宿主 TP、公共前置与前置闭包、全量一行总览表、高相关簇表写入 `shared.md`；把 `warn` 提示写入 `warn.txt`；从 `review-criteria.md` 按固定二级标题整节抽取判据原文，生成 `brief-1.md` … `brief-8.md`（每组含判据原文、`reconcile` 应审键清单、各判据适用子清单、材料绝对路径与内嵌专属附件）与 `overall-brief.md`。
2. `reconcile` 读取 brief 的应审键清单与报告 `## 已核对条目`，按完整字符串做集合差集；支持空应审集合、组 6 的 `TC-<n>|TCOV-<m>` 对键、显式指定一对 brief 与报告（供 5-5 复审接入）。全过退 0，缺报告、缺 `## 已核对条目` 或集合不一致退 1，用法/输入/环境错退 2。
3. `aggregate-reports` 在 8 组全部通过 `reconcile` 后运行：解析 8 份报告的固定不符合块，生成多组共指不符合聚合表 `table-a.md`（只列被 2 个及以上不同判据组判不符合的主条目，附注「某组未报某条目 ≠ 该组主张其合格」）；不能按固定块解析的内容原样单列并标「未结构化解析」，保证不静默丢发现。

为什么现在做：

1. 5-2、5-3 已把全部机械检查与 `--rules` 一次查完，主控制有可确认的退 0 条件，但派 8 组前的材料、组间统一口径和收报告后的漏审对账还没有脚本化。没有 `brief-1..8.md` 与 `reconcile`，各判据组的判据原文、应审键与材料路径只能靠主控制手抄，容易漏项和漂移；没有 `aggregate-reports`，整体审查拿不到表 A 与跨条目总览、簇表的固定入口。
2. 票 08 把 `reconcile` 的键口径、每组应审清单、报告固定不符合块与表 A 聚合规则定死；票 10 把临时材料目录、扩展名、最小文件集合与 `ledger.md` 分工定死。本子阶段把这些已定条款落成 `prepare.py` 与 `review.py` 的可验证行为。
3. 5-5 的 `prep-rereview` 要复用同一批对照事实、判据节定位常量与 `reconcile` 的 brief/报告校验能力；本子阶段把固定的标题、文件名、键格式与共享事实格式先在 `vocab.py` 和本设计中定死，5-5 只做差异计算与 `S`，不再另起一套材料格式。

## Goals, Non-Goals, Anti-Goals

### 设计范围（判据 1）

- 模块：`architecture-design.md` 的 `模块清单与职责` 节中的 `prepare`、`review`、`vocab`、`脚本入口` 四个模块；`checks/_rules.py` 只改用法与退出码说明段。`loader`、`report`、`checks` 的检查逻辑本子阶段不改；高层设计不适用（`high-level-design.md` 的 `适用性` 节，`Status: frozen`），本份不按场景步骤写，不新建、不修改高层子文档。
- 处理范围：`requirements.md` 的 `范围内` 节「机械检查脚本」子命令契约与只读/临时材料行、`输入与取值范围` 节「退出码」「临时材料目录」行、`正常结果` 节「审前备料与对账」行、`异常结果` 节「`reconcile` 未审全」行、`怎么算做完` 节「语义审核体系」行；票 08 第 1、3、5、6 节中与 `prep-review`、`reconcile`、`aggregate-reports` 有关的定稿；票 10 第 1 条临时材料目录与文件清单、扩展名、`ledger.md` 分工；`plan.md` 的「实施子阶段 5-4」小节。
- 输入：`prep-review` 接收产出目录、临时材料目录、依据文件、可选源码路径、可选用户输入摘要、机械报告 JSON 或由入口先跑默认检查得到的报告、可选基线累计差异 JSON；`reconcile` 接收临时材料目录与可选的一对 brief/报告文件；`aggregate-reports` 接收临时材料目录。三者都只读六个 JSON（`loader.load` 读入的 `Docs`）和临时材料目录中已有的 brief、报告、规则文件。
- 输出：`prepare.py` 写出 `shared.md`、`warn.txt`、`brief-1.md`…`brief-8.md`、`overall-brief.md`（按需复制 `user-summary.md`）；`review.py` 写出 `table-a.md` 或仅打印对账结论；`vocab.py` 增加审核材料常量；入口更新 `USAGE`；`_rules.py` 更新用法与退出码说明；对应测试。不写六个 JSON、不写产出目录、不写 `ledger.md`、不写 `report-N.md`、不写 `rules.txt`。

### Goals

1. `prep-review` 的机械前置：未传 `--mech-report` 时由入口先调既有默认机械检查并写临时 JSON 报告，有 `err` 或检查出错即不生成任何审核材料并退 2；传入 `--mech-report` 时校验其为合法报告且无 `err`，有 `err` 同样不生成材料退 2；`warn` 条目写入 `warn.txt`，只作提示不成不符合。
2. `prep-review` 的判据抽取：按 `review-criteria.md` 的固定二级标题整节抽取 `总则` 与 `判据组 1`…`判据组 8` 写入对应 `brief-N.md`，抽取 `总则` 与 `整体审查判据` 写入 `overall-brief.md`；缺失、重复或格式不对退 2。
3. `prep-review` 的应审清单与子清单：每组 brief 的 `## reconcile 应审键清单` 写本组对账全集（组 1/2/4 全部 `TC-n`；组 3 全部 `TC-n ∪ TP-n`；组 5 全部 `TM-n ∪ TCOV-n`；组 6 全部可行 `TC-n|TCOV-m` 对键；组 7 全部 `TP-n ∪ TC-n ∪ DATA-n ∪ ENV-n`；组 8 全部 `DEC-n`）；`## 各判据适用子清单` 按各判据的机械适用条件列子集；空集合写 `（无）`。
4. `prep-review` 的共享事实与附件：生成 `shared.md` 的全部必需小节（绝对路径、工具硬边界、跨条目阅读解释、模型摘要、TCOV 元素展开、反向映射、TC 宿主 TP 与位次、`common_preconditions` 原文、`pre_tc_refs` 传递闭包摘要、全量一行总览表、高相关簇表）；按票 08 第 3.3 节为 8 组分别生成专属附件并内嵌对应 brief；组 4 源码静态索引仅在给了 `--src` 时生成且不执行被测代码；组 7 含 `direct_successors`、TP 对矩阵、数据复位相邻对、文本与 refs 差集、ENV 清单与第 0 步 DEC；组 8 含订正链末端对照表、DEC 反向提及索引与按条件提供的基线 diff。
5. `prep-review` 只写 `--out` 目录：拒绝 `--out` 等于或位于产出目录内；只覆盖自己生成的 11 个文件（`shared.md`、`warn.txt`、`brief-1..8.md`、`overall-brief.md`），不删除、不改写 `rules.txt`、`ledger.md`、既有报告、`user-summary.md`（仅在传入 `--user-summary` 时复制一次）；所有生成内容经 `report.safe_text` 处理，UTF-8 无 BOM、LF、末尾换行。
6. `reconcile`：默认核对 8 组 `brief-1..8.md` 与 `report-1..8.md`，`--brief <文件> --report <文件>` 时只核对这一对（供复审 brief 与复审报告）；`## 已核对条目` 每行 `strip()` 后按完整字符串比较，`（无）` 视为空集合；缺审键、多报键、缺报告、缺 `## 已核对条目` 均判未完成退 1；brief 缺文件、缺应审清单段或应审键格式非法、`--out` 不存在、参数不正确退 2；全过退 0。
7. `aggregate-reports`：先确认 8 组全部通过 `reconcile`（未过退 2、不生成表 A），再解析 8 份报告的固定七行不符合块；只把被 2 个及以上不同判据组报出相同 `条目` 的记录聚合进表 A，同 `条目` 同 `字段` 相邻排序，逐条保留 `问题与依据`、`改法要点` 原文与来源组、判据号；解析失败或缺少标准标签的内容原样列入「未结构化解析」并保留报告路径；表 A 固定附注「某组未报某条目 ≠ 该组主张其合格」。
8. 入口与用法：`check_docs.py` 登记 `prep-review`、`reconcile`、`aggregate-reports` 三个子命令与参数解析、分派和退出码；`USAGE` 与 `--rules` 用法段同步列出三个子命令及各自退出码含义，保留既有 5-1～5-3 的用法行与退出码行。

### Non-Goals

- 不做 `diff`、`prep-rereview` 与 `S` 计算、降级全量判定、复审口径对照附表（归 5-5）；不改 `scripts/review_prep.py`（5-5 删除）。
- 不改 `checks/` 中 B1–B58、W1 的任何判定、消息或规则注册表；不改 `loader.py`、`report.py`、`checks/__init__.py`；不改 `checks/_rules.py` 的规则、词表、字段与阈值输出，只改用法与退出码段。
- 不改 `SKILL.md`、`references/` 下任何文件、`README.md`、`numbering.json`、版本号文件；不改 `requirements.md`、`issues/` 与其他阶段文档；不写 `ledger.md`、`report-1..8.md`、`report-overall.md`、`rules.txt`、`basis-<序号>.txt`。
- 不解析报告正文生成最终分拣结论，不替主控制核实误报，不重判语义判据，不修改报告原文，不计算覆盖率，不重新执行机械检查规则之外的内容。
- 不把附件或`未结构化解析`内容报成 `err`/`warn`，不因附件内容、候选扫描结果或缺少可选输入而改变退出码（可选输入本身不存在或不可读时按输入错退 2）。

### Anti-Goals

- 在 `prepare.py`、`review.py` 里写规则编号、词表、模型枚举、文件名或二级标题字面量；在 `vocab.py` 之外复制第二份文件名、标题、块标签或步骤标记。
- 让 `prepare` 导入 `checks` 或让 `review` 导入 `prepare`/`checks`；用反向调用入口或子进程绕开依赖方向。
- 把 `rules.txt` 或 `ledger.md` 交给脚本生成或覆盖；在 `prep-review` 中自动补写规则文件、自动创建台账、自动删除临时目录。
- 从 `--mech-report` 有 `err` 时继续生成 brief；把机械检查错误吞成 0；把 `warn` 当错误或把 `warn.txt` 写进 exit code。
- 用 `startswith`、去前缀、去空白后的字符串比较代替应审键的完整字符串比较；把 `TC-1` 与 `TC-10`、`TCOV-1` 混为一谈；把组 6 对键拆成 TC 与 TCOV 两个独立集合；在应审集合为空时报错或把 `（无）` 当键。
- 只对 `## 已核对条目` 做「包含」判断不查多报键；对缺报告或缺失段直接退 2 当输入错；对输入格式错退 1。
- 表 A 把只被 1 个组报出的条目录入，或把同一条目被同一组写多条当成多组；把未结构化解析内容丢掉或并入结构化表；改写 `问题与依据`、`改法要点` 原文；漏写附注。
- 在生成材料里输出码点大于 U+FFFF 的字符或 U+FE0F；用 `datetime.now()`、随机数或目录遍历顺序制造不稳定输出；用绝对路径以外的相对路径写进 brief。

## Constraints

### 上层约束的承接（判据 2）

| 上层约束（来源） | 本设计做法 |
|:---|:---|
| 外部强加：`plugin/` 整目录拷贝，测试材料、临时文件不得放入 `plugin/skills/test-case-design/`（`architecture-design.md` 的 `外部强加的约束` 节） | 测试只放 `tests/test-case-design/`；`plugin/skills/test-case-design/` 下只新增 `scripts/tcd/prepare.py`、`review.py`，不改动参考文档与技能包外的测试材料 |
| 外部强加：脚本在用户本机用 Python 3 运行（`architecture-design.md` 的 `外部强加的约束` 节） | 只用标准库（`ast`、`hashlib`、`json`、`os`、`re`、`tempfile`、`pathlib`）；不引入第三方依赖 |
| 外部强加：脚本输出不得出现码点大于 U+FFFF 的字符与 U+FE0F（`architecture-design.md` 的 `外部强加的约束` 节） | 生成的所有 `.md`、`.txt` 经 `report.safe_text`；消息只用中文与 BMP 符号；测试断言也只含 BMP |
| 架构：脚本入口只做参数解析、子命令分派、用法/`--rules` 输出与退出码映射（`architecture-design.md` 的 `架构原则与跨阶段约束` 节） | `check_docs.py` 只解析 `prep-review`/`reconcile`/`aggregate-reports` 参数、调用功能模块、返回退出码；`prep-review` 未给 `--mech-report` 时由入口调用既有 `checks.cmd_check` 生成临时 JSON 报告（不实现检查规则），`prepare` 仍不导入 `checks` |
| 架构：依赖单向，入口 → 功能模块 → `loader`/`vocab`/`report`，功能模块互不导入（`architecture-design.md` 的 `依赖方向` 节） | `prepare` 只导入 `loader`、`vocab`、`report` 并读取判据文件；`review` 只导入 `vocab`、`report`（不需要 `loader`）；两者互不导入、均不导入 `checks`；入口导入 `checks`、`prepare`、`review`（均为已有或职责表已列的依赖） |
| 架构：`prepare` 依赖 `loader`、`vocab`、`report`、语义判据文件（`architecture-design.md` 的 `依赖方向` 节） | 判据文件路径按 `scripts/tcd/prepare.py` 相对定位到 `references/review-criteria.md` 与参考文档，只读文本，不作为 Python 模块导入 |
| 架构：`review` 依赖 `loader`、`vocab`、`report`（`architecture-design.md` 的 `依赖方向` 节） | 对账与聚合只读写文本文件、只用 `vocab` 常量与 `report.emit`/`safe_text`，可以少依赖 `loader` |
| 架构：`vocab` 是规则编号、词表、枚举与阈值唯一取数处（`architecture-design.md` 的 `架构原则与跨阶段约束` 节） | 审核材料文件名、固定标题、报告块标签、空集合标记、目录哈希参数、表 A 附注全部在 `vocab.py` 定义；`prepare`/`review` 只引用常量 |
| 架构：语义判据文件按固定标题分节（8 个判据组节 + 整体审查节 + 复审判据与报告格式节），脚本按组节整节抽取（`architecture-design.md` 的 `架构原则与跨阶段约束` 节） | `prepare` 按 `review-criteria.md` 的固定二级标题整节抽取 `总则`、`判据组 1`…`判据组 8`、`整体审查判据`，原样写入对应 brief 与 `overall-brief.md`；复审判据节本子阶段不抽取（5-5 处理）；缺失、标题不符或重复退 2 |
| 架构：所有子命令只读六个 JSON、不改产出目录；审核材料只写调用方传入的临时材料目录或指定文件（`architecture-design.md` 的 `架构原则与跨阶段约束` 节） | `prep-review` 拒绝 `--out` 等于或在产出目录内，只写 `--out` 下的固定文件；`reconcile` 只读；`aggregate-reports` 只写 `--out/table-a.md`；都不写产物目录 |
| 架构：退出码全局 0 成功、1 机械错或对账未过、2 用法/输入/环境错、3 仅 `prep-rereview` 降级全量转派（`architecture-design.md` 的 `依赖方向` 节、`requirements.md` 的 `输入与取值范围` 节「退出码」行） | `prep-review` 退 0/2；`reconcile` 退 0/1/2；`aggregate-reports` 退 0/2（8 组未过对账属前置输入状态不满足）；本子阶段不使用退 3 |
| 需求：`prep-review` 在派 8 组前运行，确认机械检查退 0 或读入已确认退 0 的机械报告抽 `warn` 段，生成共享对照文件与 `brief-1..8.md`，附件内嵌进 brief（`requirements.md` 的 `范围内` 节「备料」行、票 08 第 3.1～3.3 节） | `prepare` 按「处理逻辑与判断顺序」节先验证机械报告零 `err`，再计算全部 8 组 brief 与附件文本；附件只出现在对应 `brief-N.md`，不另出附件文件；`shared.md` 只放共享对照与边界 |
| 需求：`reconcile` 按完整字符串做集合差集，支持空集合与组 6 对键，退 0/1/2（`requirements.md` 的 `范围内` 节「机械检查脚本」行、票 08 第 1 节） | `review` 以 `set(expected)` 与 `set(checked)` 比较，缺审与多报分别列出；空应审集合只接受空或 `（无）` 已核对段；组 6 键按完整字符串比较 |
| 需求：`aggregate-reports` 在 8 组全过 `reconcile` 后运行，生成表 A，解析失败附注单列并标「未结构化解析」，退 0/2（`requirements.md` 的 `范围内` 节「机械检查脚本」行、票 08 第 3.1 节） | `review` 先调用同一对账逻辑验证 8 组，再解析报告；解析失败只进未结构化解析段、不改变退出码；成功退 0，前置未满足或读写环境错退 2 |
| 需求：临时材料目录 `<系统临时目录>/tcd-review-<产出自录绝对路径的短哈希>/`（`requirements.md` 的 `输入与取值范围` 节「临时材料目录」行、票 10 第 1 条） | `prepare.review_dir(prod_dir)` 用 `tempfile.gettempdir()`、`os.path.realpath` + `os.path.normcase`、SHA-256 前 12 位小写十六进制生成固定目录；脚本不强制 `--out` 必须等于该路径，由主控制按此算法算出后传入 |
| 需求：临时材料目录最小文件集合与扩展名；`ledger.md` 由主控制维护；`rules.txt` 是 `--rules` 输出（`requirements.md` 的 `审核运行材料` 节各行、票 10 第 1 条） | `prep-review` 只生成 `shared.md`、`warn.txt`、`brief-1..8.md`、`overall-brief.md`（按需复制 `user-summary.md`）；`rules.txt` 与 `ledger.md` 必须由主控制事先放入 `--out`，`prep-review` 只检查 `rules.txt` 存在并不改它，不创建或改写 `ledger.md`；`table-a.md` 由 `aggregate-reports` 生成 |
| 需求：严格枚举全等、数值 `Decimal(str(x))`、非 BMP 安全（`requirements.md` 的 `输入与取值范围` 节「枚举与值域」「数值与规模边界」行） | `prepare` 对 `model_form`、`model_variant_of`、`executor`、`assertion_layer` 等沿用 `vocab` 枚举或同规则的全等比较；边界值提示点用 `Decimal(str(x))`；所有输出经 `safe_text` |

### 非功能约束的详细层应对（判据 13）

`nonfunctional-requirements.md` 为整份不适用结论文档，本设计无适用约束；本子阶段不新增并发、超时、重试或性能上限需求。仅沿用「一次运行只读处理、无网络调用、无后台进程」的脚本形态。

## Approaches

- 方案 A（采用）：按架构职责拆成 `prepare.py` 与 `review.py`。`prepare` 负责读输入、构建共享事实与各组附件、按判据文件抽取写 8 份 brief 与整体 brief、写 `shared.md`/`warn.txt`；`review` 负责 brief 应审清单与报告 `## 已核对条目` 的对账、8 组前置确认、报告固定块解析与表 A 渲染。两模块共享的只有 `vocab` 常量：文件名、标题、块标签、空集合标记、表 A 附注。`prep-review` 的机械检查与规则文本不让 `prepare` 导入 `checks`：入口在未传 `--mech-report` 时调用既有 `checks.cmd_check` 生成临时 JSON 报告并清理，`rules.txt` 由主控制用 `check_docs.py --rules` 预先落盘，`prepare` 只校验存在。代价是入口多一小段临时报告处理，但依赖方向与职责表不变，`prepare` 的所有输入都是路径或文本，测试可直接构造目录验证。
- 方案 B（不采用）：让 `prepare` 直接导入 `checks` 调用 `cmd_check` 与 `_rules.rules_text`。少一段入口代码，但违反 `architecture-design.md` 的依赖方向表与「功能模块互不导入」，且要把 `prepare` 的依赖边改回架构层重审。
- 方案 C（不采用）：把对账、聚合也放进 `prepare.py`，只有一个功能文件。职责混杂：`prepare` 是写材料、`review` 是读报告判完成并聚合，变更原因不同；架构职责表已分列 `prepare` 与 `review`。
- 方案 D（不采用）：让 `aggregate-reports` 同时生成 `overall-brief.md`，或让 `prep-review` 预生成表 A。表 A 必须等 8 份报告存在且过 `reconcile`，`prep-review` 时报告还没有；反过来 `overall-brief.md` 只依赖判据与路径，在 `prep-review` 一次写完更简单，表 A 路径在 brief 中按固定文件名给出并由 `aggregate-reports` 生成，派整体审查前必然已存在。
- 候选扫描方案：不搬旧 `review_prep.py` 的 Markdown 表格解析与 `prefilter` 全局输出，只把其中的词表与分句方式按组定向重写到 `prepare` 私有辅助中：转述/指代候选只进组 3，字面值与源码索引只进组 4，前置提及候选只进组 7；所有候选只作附件事实，不报错。

## 模块职责与依赖

```text
scripts/check_docs.py（改）
   ├── tcd/checks/（不改检查逻辑；_rules.py 只改用法与退出码段）
   ├── tcd/prepare.py（新增）  prep-review：共享材料、brief-1..8、overall-brief、warn.txt
   ├── tcd/review.py（新增）   reconcile、aggregate-reports、table-a.md
   └── tcd/numbering.py（不改）
        loader / vocab / report（loader、report 不改；vocab 追加审核材料常量）
```

- `prepare.py`：对外 `PrepReviewRequest`、`cmd_prep_review`、`review_dir`；内部私有辅助构建六 JSON 索引、模型元素展开、反向映射、宿主 TP、前置闭包、候选扫描、各附件与报告解析无关的文本渲染。
- `review.py`：对外 `cmd_reconcile`、`cmd_aggregate_reports`；内部私有辅助解析 `## 应审键清单`、`## 已核对条目`、固定不符合块、未结构化块、表 A 与未结构化段渲染。
- `vocab.py`：追加审核材料文件名模板、固定标题、空集合标记、块标签顺序、表 A 附注、临时目录短哈希前缀与长度。
- `checks/_rules.py`：只把 `_USAGE_LINES` 与 `_usage_section` 补上三个子命令和各自退出码说明，与 `check_docs.py` 的 `USAGE` 保持一致；不改规则与词表输出。
- 入口 `check_docs.py`：解析 `prep-review`/`reconcile`/`aggregate-reports` 的参数，调用功能模块；`prep-review` 未给 `--mech-report` 时用 `tempfile` 创建临时 JSON 路径，调用既有 `checks.cmd_check(root, None, None, temp_path)`，检查失败映射为退 2 并在 `finally` 删除临时文件；不实现材料或对账逻辑。

依赖方向：`check_docs.py → checks / prepare / review → loader / vocab / report`；`prepare` 与 `review` 互不导入，均不导入 `checks` 与 `numbering`；`prepare` 只读判据与参考文档文件，不导入文档模块。

## 公开接口清单（判据 3）

#### `scripts/check_docs.py` 命令行

```text
check_docs.py prep-review <产出目录> --out <临时材料目录> --basis <依据文件> [--basis <依据文件> ...]
    [--src <源码路径> ...] [--user-summary <文件>] [--mech-report <JSON 文件>] [--baseline-diff <JSON 文件>]
check_docs.py reconcile --out <临时材料目录> [--brief <brief 文件> --report <报告文件>]
check_docs.py aggregate-reports --out <临时材料目录>
```

- `prep-review`：`--out` 必填且只能出现一次；`--basis` 至少一次、可重复；`--src` 可重复、可为 0 次；`--user-summary`、`--mech-report`、`--baseline-diff` 各至多一次；位置参数恰好一个产出目录；退 0/2。
- `reconcile`：`--out` 必填且只能出现一次；`--brief` 与 `--report` 必须同时出现或同时不出现，各至多一次；不接受位置参数；退 0/1/2。
- `aggregate-reports`：`--out` 必填且只能出现一次；不接受其他参数；退 0/2。
- `USAGE` 与 `_rules.py` 的用法段：保留现有用法行与「退出码：0 成功；1 有机械错误；2 用法、输入或环境错误。」行，追加上述三个子命令的用法行与各自退出码说明；现有测试「`check_docs.USAGE` 每一行都出现在 `--rules` 输出」继续成立。

#### `tcd.prepare`

```python
@dataclass(frozen=True)
class PrepReviewRequest:
    root: Path
    out_dir: Path
    basis: tuple[Path, ...]
    sources: tuple[Path, ...]
    user_summary: Optional[Path]
    mech_report: Path
    baseline_diff: Optional[Path]

def review_dir(prod_dir: Path) -> Path: ...
def cmd_prep_review(request: PrepReviewRequest) -> int: ...
```

- `review_dir(prod_dir)`：返回系统临时目录下的审核临时材料目录路径；不创建目录。`cmd_prep_review` 在缺少 `rules.txt` 的错误提示里调用它给出建议目录；主控制按同一算法算出 `--out`，5-5 可按同一入口复用。
- `cmd_prep_review(request)`：完成材料生成，成功打印简短生成摘要并返回 0；任何用法/输入/环境/机械前置错误打印说明并返回 2。入口保证 `request.mech_report` 已指向一个存在的机械报告 JSON（用户传入或入口刚生成的临时文件）；`cmd_prep_review` 自己读取并校验该报告，不回头跑检查。

#### `tcd.review`

```python
def cmd_reconcile(
    out_dir: Path,
    brief: Optional[Path] = None,
    report_path: Optional[Path] = None,
) -> int: ...

def cmd_aggregate_reports(out_dir: Path) -> int: ...
```

- `cmd_reconcile`：`brief` 与 `report_path` 同时为 `None` 时核对全量 8 组；同时非 `None` 时只核对这一对；只给一个时按用法错返回 2。返回 0/1/2 并打印各组状态与差集。
- `cmd_aggregate_reports`：核对 8 组对账通过后解析报告并写 `table-a.md`；成功返回 0 并打印表 A 路径与统计；前置未满足、读写错误返回 2。

#### `tcd.vocab` 追加常量

| 常量 | 值 / 说明 |
|:---|:---|
| `REVIEW_DIR_PREFIX` | `"tcd-review-"` |
| `REVIEW_DIR_HASH_LEN` | `12` |
| `SHARED_MD` | `"shared.md"` |
| `WARN_TXT` | `"warn.txt"` |
| `RULES_TXT` | `"rules.txt"` |
| `OVERALL_BRIEF_MD` | `"overall-brief.md"` |
| `TABLE_A_MD` | `"table-a.md"` |
| `USER_SUMMARY_MD` | `"user-summary.md"` |
| `BRIEF_MD_TEMPLATE` | `"brief-{}.md"` |
| `REPORT_MD_TEMPLATE` | `"report-{}.md"` |
| `REPORT_OVERALL_MD` | `"report-overall.md"` |
| `GROUP_COUNT` | `8` |
| `BRIEF_KEYS_HEADING` | `"## reconcile 应审键清单"` |
| `CHECKED_HEADING` | `"## 已核对条目"` |
| `EMPTY_LIST_MARK` | `"（无）"` |
| `REPORT_BLOCK_LABELS` | `("判据", "条目", "覆盖项", "字段", "问题与依据", "改法要点", "关联条目")` |
| `TABLE_A_NOTE` | `"某组未报某条目 ≠ 该组主张其合格"` |
| `UNSTRUCTURED_LABEL` | `"未结构化解析"` |
| `CRITERIA_TOTAL_HEADING` | `"## 总则"` |
| `CRITERIA_GROUP_PREFIX` | `"## 判据组 "`（后接数字与全角冒号，供按 `N` 定位） |
| `CRITERIA_OVERALL_HEADING` | `"## 整体审查判据"` |
| `N_SWITCH_TEXT_RE` | `re.compile(r"(?<![0-9A-Za-z-])[1-9]\d*-switch(?![0-9A-Za-z-])")`；供整句文本找 N-switch 档位记号，与校验 `strategy.variant` 的整串 `N_SWITCH_RE` 区分；不加入 `--rules` 输出 |
| `MODEL_FORM_ORDER` | 沿用 `vocab.MODEL_FORMS` 的声明顺序，不新增副本 |

## 输入输出契约（判据 4）

### 输入

- **`prep-review` 参数**
  - `<产出目录>`：必须存在且为目录，六份 JSON 可读且合法（`loader.load` 校验）；若不存在、缺文件或 JSON 不合法，沿用 `loader.InputError` 的说明退 2。
  - `--out <临时材料目录>`：不能等于产出目录，也不能位于产出目录下（按 `Path.resolve()` 后的路径判定）；存在时必须是目录，不存在时由 `prep-review` 逐级创建；创建或写入失败退 2。
  - `--basis <文件>`：至少一个；每个必须是存在、可读的 UTF-8 文件（不接受目录）；按传入顺序记绝对路径写入材料清单；读不了退 2。
  - `--src <路径>`：可选、可多个；每个必须存在（文件或目录）；按传入顺序记绝对路径；不存在退 2。未提供时材料与 brief 统一写「未提供源码路径，对照测试依据审，不因未查源码报不符合」。
  - `--user-summary <文件>`：可选；存在且可读 UTF-8；若其 `resolve()` 与 `<out>/user-summary.md` 不同，复制内容到 `<out>/user-summary.md`，材料清单列后者的绝对路径；若已相同则不复制只列路径；未提供时材料清单与 brief 写「未提供用户输入摘要」，不删除 `<out>` 中可能已有的 `user-summary.md`。
  - `--mech-report <JSON 文件>`：可选；给出时由入口传给 `prep-review`；必须是存在、可读、合法 JSON 对象，结构为本项目 `--json-report` 输出格式：`{"issues": [{"file": str, "entry_id": str, "field": str, "rule": str, "level": "err"|"warn", "message": str}, ...]}`；结构不符、字段类型不对、文件读不了或 JSON 解析失败退 2。
  - `--baseline-diff <JSON 文件>`：可选；给出时必须存在、可读、合法 JSON 对象；只用于在组 8 附件中列出绝对路径并尝试读取顶层字符串字段 `base_rev`（有则展示，没有写「未标注」）与布尔字段 `empty_tree`（有则展示）；不解析其内部差异结构；文件缺失、读不了或不是合法 JSON 对象退 2。未给出时组 8 写「未提供基线 diff（全量首轮或空树全量不因缺 diff 报不符合）」。
  - `<out>/rules.txt`：必须已存在且为文件（由主控制用 `check_docs.py --rules` 生成）；缺失退 2，提示先写出规则文件；内容不被本子阶段修改或校验。
- **`reconcile` 输入**
  - `--out <目录>`：必须存在且为目录，否则退 2。
  - 未给 `--brief/--report`：需要 `<out>/brief-1.md`…`brief-8.md` 存在可读且各有 `## reconcile 应审键清单` 段；缺任一 brief、读不了、段缺失或键格式非法均退 2。每组对应报告 `<out>/report-1.md`…`report-8.md`；报告文件不存在算该组未完成（退 1），不是输入错。
  - 给了 `--brief <文件> --report <文件>`：brief 必须存在可读且含合法应审键段（否则退 2）；报告不存在算该对未完成（退 1）；报告存在但读不了或不是 UTF-8 退 2。`--report` 可以指向 `report-rereview.md` 等由 5-5 约定的文件，本模块只按传入路径读取。
  - brief 应审键格式：`## reconcile 应审键清单` 标题行之后到下一个二级标题（`## `）之前，忽略空行；单行 `（无）` 表示空集合；其余非空行 `strip()` 后必须为 `^(TM|TCOV|TC|TP|DATA|ENV|DEC)-[1-9]\d*$` 或 `^TC-[1-9]\d*\|TCOV-[1-9]\d*$`，否则退 2。
  - 报告 `## 已核对条目`：报告文本中必须有独立二级标题行 `## 已核对条目`（可带行尾空白）；从该行之后到文件末尾，忽略空行；单行 `（无）` 表示空集合；其余非空行 `strip()` 后即完整对账键字符串（不剥列表符号、不解释内容）。缺该标题行 -> 该组未完成（退 1）；标题行重复出现 -> 视为格式错退 2。
- **`aggregate-reports` 输入**
  - `--out <目录>`：必须存在且为目录，否则退 2。
  - 先按全量 8 组执行与 `reconcile` 相同的检查：brief 缺失/格式错、报告不可读 -> 退 2；报告缺失、缺 `## 已核对条目`、缺审或多报键 -> 退 2，不生成 `table-a.md`，打印未通过组别。
  - 8 组都对账通过后读取 `report-1.md`…`report-8.md` 全文；任意报告读取失败退 2。
  - `report-N.md` 内容不要求能被完全解析；解析失败只进未结构化解析段。

### 输出：`shared.md`

固定二级/三级标题（顺序固定）：

1. `# 审核共享对照材料`
2. `## 材料绝对路径`
   - 六个 JSON 的绝对路径（按 `loader.SIX_FILES` 顺序）。
   - 测试依据文件绝对路径（`--basis` 顺序列表）。
   - 源码路径绝对路径（`--src` 顺序列表）或「未提供源码路径，对照测试依据审，不因未查源码报不符合」。
   - `rules.txt` 绝对路径；`user-summary.md` 绝对路径或「未提供用户输入摘要」；`shared.md` 自身绝对路径。
3. `## 工具硬边界与阅读范围`
   - 逐字包含票 08 第 3.2 节「测试项与源码工具硬边界」句与「跨条目阅读与限条目的统一解释」段。
4. `## 模型摘要`
   - 每个 `models[]` 按声明顺序一块：`TM-n｜model_form｜档位 model_variant_of（None 写「无法判定」，空串写「无」）｜risk_level（无则写「无」）｜goal`；下一行 `strategy.techniques`、`strategy.note`；再列该形态的关键结构摘要（状态转移：`states`、`events`、转换条数；判定表：条件桩/动作桩/规则条数；分类树：顶层分类数、叶数；等价类：类数；组合：`strength`、参数与取值、`constraints`、`base_values`；边界值：`boundary_method`、区间、边界；场景：角色/步骤/场景数）。
5. `## TCOV 元素展开与反向映射`
   - 每条 `coverage_items[]` 按声明顺序一块：`TCOV-n｜technique｜variant｜description`；`infeasible_reason` 非空时单行原文；`trace_refs` 逐项写 `tm_ref → element_ids`，并将每个 `element_ids` 按所属模型的 `model_form` 展开（规则见「处理逻辑与判断顺序」的展开函数）。
   - `### TC → 所覆盖 TCOV`：每条 TC 一行，列出覆盖的 TCOV 编号；无则「（无）」。
   - `### TCOV → 覆盖它的 TC`：每条 TCOV 一行，列出 `coverage_map` 该行的 `tc_refs`；空则「（无）」。
   - `### TC 宿主 TP 与位次`：每条 TC 一行，列每个宿主 TP：`TP-n（executor：<值>，位次：<从 1 起>）`，多个用 `；`；无宿主写「无宿主 TP」。
   - `### common_preconditions 原文`：原文代码块；空字符串写 `（空）`。
   - `### pre_tc_refs 传递闭包摘要`：每条 TC 一块：`TC-n：直接前置=<逗号列表或（无）>；传递闭包=<编号列表或（无）>`；每个闭包内 TC 另起一行给摘要 `TC-y：goal=<压缩空白>；preconditions=<压缩空白>；input=<压缩空白>；expected=<压缩空白>`；摘要按 TC 编号数字序。
6. `## 跨条目全量一行总览表`
   - 表头 `| id | data_refs | pre_tc_refs | 所属 TCOV | input（压缩空白） | preconditions | expected |`；每条 TC 按 `cases[]` 声明顺序一行；文本单元格压缩连续空白为一个空格、`|` 替换为 `\|`、空串写 `（空）`；数组列用 `、` 连接，空数组写 `（无）`；`所属 TCOV` 来自反向映射。
7. `## 高相关簇表`
   - 按簇类别 `a`、`b`、`c`、`d` 顺序，筛选成员数 ≥2 的簇；每簇一块：
     `### 簇 <类别><序号>：<键说明>`，列成员 TC 及每条的完整 `input`、`preconditions`、`expected` 原文（代码块或缩进原文），以及这些 TC 的 `data_refs` 指向的 `DATA.description` 全文（按 DATA 编号去重）；无簇写 `（无）`。
   - 簇规则：
     - a「命令主词/旗标集合或 input 前缀模板」：三个子键分别成簇，成员数为 ≥2 才输出：① 非空旗标集合（正则 `(?:^|\s)--?[A-Za-z][\w-]*` 提取，统一按原文大小写去重排序）；② 命令主词（`input` 压缩空白后第一个匹配 `^[A-Za-z][A-Za-z0-9_.-]*$` 的词）；③ `input` 前缀模板（压缩空白后的前 16 个字符，不足 16 则取全文）。
     - b「共享 data_refs 元素」：对每个被 ≥2 条 TC 的 `data_refs` 引用的 DATA 编号建一簇，成员为引用它的全部 TC。
     - c「覆盖同一 TCOV」：对每条被 ≥2 条 TC 覆盖的 TCOV 建一簇，成员为该 TCOV 的 `tc_refs` 中全部当前 TC。
     - d「退出码或错误码有交集且覆盖 TM 有交集」：对每条 TC 取 `expected` 中退出码数字集合（`退出码[为是]?\s*(\d+)`、`exit(?:\s+code)?\s*[=:]?\s*(\d+)`、`exit\s+(\d+)`）与大写错误码 token 集合（`\b[A-Z][A-Z0-9_]{2,}\b`）的并集记为 `codes`，取该 TC 覆盖的所有 TCOV 的 `trace_refs[].tm_ref` 集合记为 `tms`；对每个 `(code, tm_id)` 组合，把同时含该 code 且 `tms` 含该 `tm_id` 的 TC 建为一簇；键说明写 `代码或退出码=<code>，TM=<tm_id>`。

### 输出：`warn.txt`

由 `prep-review` 读取机械报告中的 `level == "warn"` 条目生成，UTF-8 无 BOM、LF：

```text
机械检查 warn 提示（仅提示，不产生不符合）
[warn] <rule> <file> <entry_id 或 - > <field 或 - >：<message>
```

无 `warn` 条目时写 `机械检查 warn 提示（仅提示，不产生不符合）\n（无）\n`。每条顺序同机械报告 `issues` 顺序；所有内容经 `report.safe_text`。

### 输出：`brief-1.md` … `brief-8.md`

每份 brief 固定结构（自上而下）：

1. `# 判据组 <N> 审核 brief`
2. `## 判据原文`
   - 先原样放 `总则` 节（共用边界与报告格式），再原样放 `判据组 N` 节；两节按 `review-criteria.md` 原文抽取，不改字、不加解释。
3. `## reconcile 应审键清单`
   - 标题后到下一个二级标题前，每行一个完整键或单个 `（无）`；本组为空时写 `（无）`。键序：普通键按 `vocab.BUILTIN_PREFIXES` 的前缀顺序再到数字升序；组 6 对键按 TC 数字升序、同 TC 按 TCOV 数字升序。
4. `## 各判据适用子清单`
   - 每个标准判据编号一节，格式 `- <判据编号>：<适用键，逗号分隔；空写（无）>`；适用规则见「处理逻辑与判断顺序」的适用子清单表。
5. `## 材料绝对路径与只读边界`
   - 六个 JSON、依据文件、源码路径（或未提供说明）、`rules.txt`、`shared.md`、`user-summary.md`（或未提供说明）的绝对路径；本 brief 绝对路径；`report-N.md` 绝对路径（本子代理唯一可写文件）。
   - 工具硬边界句与跨条目阅读解释段（同 `shared.md`）。
6. `## 本组专属附件`
   - 按「处理逻辑与判断顺序」的附件表生成的小节；空附件写 `（无）`。

### 输出：`overall-brief.md`

固定结构：

1. `# 整体审查 brief`
2. `## 判据原文`：`总则` 节 + `整体审查判据` 节原文。
3. `## 材料绝对路径与只读边界`：六个 JSON、依据文件、源码路径（或未提供说明）、`rules.txt`、`shared.md`（说明含「跨条目全量一行总览表」「高相关簇表」两节）、`table-a.md`、`report-1.md`…`report-8.md`、`user-summary.md`（或未提供说明）、`report-overall.md`（唯一可写文件）的绝对路径；工具硬边界句与跨条目阅读解释段。
4. 不写 `## reconcile 应审键清单`；正文说明整体审查不写 `## 已核对条目`，不进 `reconcile`（与判据节一致）。
5. 说明 `table-a.md` 由 `aggregate-reports` 在本 brief 生成后、整体审查派单前写出；派单时该路径必须已存在。

### 输出：`reconcile` 终端输出

逐组一行（按组号或单对顺序）：

- 通过：`组 N：通过（应审 K 键）`；单对时写 `对账：通过（应审 K 键）`。
- 缺报告：`组 N：未完成（缺报告：<报告绝对路径>）`。
- 缺 `## 已核对条目`：`组 N：未完成（报告缺「## 已核对条目」：<报告绝对路径>）`。
- 集合不一致：`组 N：未完成（应审 K，已核对 M，缺审 J：<逗号分隔键或（无）>；多报 X：<逗号分隔键或（无）>）`；差集列表按完整字符串排序。
- 单对模式时，前述逐对行的行首 `组 N：` 改为 `对账：`（例如 `对账：未完成（缺报告：...）`、`对账：通过（应审 K 键）`），其余内容相同。
- 最后一行：全过写 `对账通过。`；未过写 `对账未通过：<未完成数量> 组未完成。`（单对写 `对账未通过。`）。
- 所有路径与键经 `report.safe_text` 后 `report.emit`。

### 输出：`table-a.md`

固定结构，UTF-8 无 BOM、LF、末尾换行：

1. `# 多组共指不符合聚合表（表 A）`
2. 附注行：`> 附注：某组未报某条目 ≠ 该组主张其合格。各组只写不符合项与已核对编号，未报不代表该组主张该条合格。`
3. `## 多组共指条目`
   - 对每个被 ≥2 个不同判据组（不同报告文件）报出同一 `条目` 的主条目，按条目前缀顺序与数字升序输出一块：
     `### <item_id>`
     `涉及组与判据编号：组 N（判据列表，按报告组顺序取首次出现）；组 M（...）`
     随后每个结构化不符合块一行（同 `条目` 内按 `字段` 字符串升序、空字段排最后；同字段按报告组号、块出现顺序）：
     `- 组 N｜判据 <判据>｜覆盖项 <覆盖项或（空）>｜字段 <字段或（空）>｜问题与依据：<原文>｜改法要点：<原文>｜关联条目 <关联条目或（空）>｜来源报告：<report-N.md 绝对路径>`
   - 无符合条目时写 `（无被 2 个及以上判据组同时判不符合的主条目）`。
4. `## 未结构化解析`
   - 每条未能按固定块完整解析或缺少标准标签、`条目` 为空/非法、`判据` 为空的内容，按报告组号与行号顺序输出：
     `### 未结构化解析 <序号>`
     `报告：<报告绝对路径>（组 N，第 <起始行> 行起）`
     原样内容代码块（至少 3 个反引号围栏，围栏长度大于原内容中连续反引号的最大长度，内容只做 `safe_text`）。
   - 无此类内容写 `（无）`。
   - 报告原文中的 `判据核对通过`、Markdown 标题行、空行不列入本段；`## 已核对条目` 及其后内容不解析为不符合块。

### 报告固定块解析与表 A 口径

- 固定块是连续七行，每行以 `- ` 开头，标签依次为 `vocab.REPORT_BLOCK_LABELS`；标签后用全角或半角冒号均可，冒号后可空；字段值取冒号后文本 `.strip()`，其余文字不改。`问题与依据`、`改法要点` 原文只去首尾空白，不改内部字符。
- 一块必须七个标签齐全且顺序正确才算结构化；`条目` 必须匹配 `^(TM|TCOV|TC|TP|DATA|ENV|DEC)-[1-9]\d*$`，`判据` 去空白后非空。`覆盖项`、`字段`、`关联条目` 允许为空。缺标签、顺序错、同一行重复标签、标签后内容跨行（下一行不是下一个预期标签）均按未结构化处理。
- 组归属由报告文件名 `report-1.md`…`report-8.md` 决定，不由 `判据` 编号推断。
- 表 A 只聚合 `条目` 被 ≥2 个不同组报出的结构化块；一组对同一条目报多条只算一个组。结构化块中 `条目` 只被一个组报出的不进入表 A，只存在于对应报告原文；不进未结构化段。
- 未结构化解析内容不被丢弃、不被改写；即使只有未结构化内容，报告仍可让 `aggregate-reports` 退 0。

## 错误表达（判据 5）

- 所有面向调用方的错误与结果经 `report.emit` 输出（内部经 `safe_text`），退出码通过 `report.EXIT_OK`/`EXIT_ISSUES`/`EXIT_USAGE` 返回；不向 stderr 另写机器格式。
- 用法错误（未知选项、缺值、重复单值选项、位置参数个数不对、`--out` 缺失、`--basis` 未给、`reconcile` 只给 `--brief` 或只给 `--report`）：打印具体原因一行与 `check_docs.USAGE`，退 2。
- `prep-review`：
  - 未传 `--mech-report` 且默认机械检查退 1：默认检查已打印机械报告，入口再打印 `机械检查未退 0，未生成审核材料。`，退 2；默认检查退 2：沿用检查的输入/环境错误输出，退 2。
  - 传入的机械报告文件读不了、不是合法 JSON、缺 `issues` 或条目字段类型不对：打印 `读不了机械报告：<路径>（<原因>）`，退 2。
  - 机械报告中有 `level == "err"`：打印 `机械报告有 <N> 个错误，机械检查未退 0，未生成审核材料。`，退 2。
  - 产出目录、依据、源码、摘要、基线 diff、`--out` 路径、`rules.txt`、判据文件或参考文档检查失败：打印 `prep-review 输入错误：<具体缺什么/读不了什么>`，退 2。
  - 判据文件缺 `总则`、缺 `判据组 N`、缺 `整体审查判据`、标题重复或文件读不了：打印 `判据文件不可用：<原因>`，退 2。
  - 写材料失败（目录不可写、同名位置是目录等）：打印 `写不了审核材料：<路径>（<原因>）`，退 2。
  - 成功：打印 `已生成审核材料：shared.md、warn.txt、brief-1.md .. brief-8.md、overall-brief.md（目录：<out>）`，退 0。
- `reconcile`：
  - 参数/目录/ brief 缺失或读不了、brief 缺应审段或键格式非法、报告不可读或不是 UTF-8、`## 已核对条目` 重复：打印 `reconcile 输入错误：<具体原因>`，退 2。
  - 报告不存在、缺 `## 已核对条目`、缺审或多报：按「输出：`reconcile` 终端输出」逐组打印，退 1。
  - 全过打印各组通过行与 `对账通过。`，退 0。
- `aggregate-reports`：
  - 参数/目录错误、读报告失败、写 `table-a.md` 失败：打印 `aggregate-reports 输入错误：<原因>` 或 `写不了表 A：<路径>（<原因>）`，退 2。
  - 8 组未全部通过 reconcile：打印 `8 组尚未全部通过对账，未生成表 A：<未完成组列表>`，退 2；已有旧 `table-a.md` 不被删除，保持原状。
  - 成功：打印 `表 A 已生成：<table-a.md 绝对路径>（多组共指条目 <N> 个，未结构化解析 <M> 条）`，退 0。
- 不变量破坏（例如模块内部分支不应到达）不吞掉：不写宽泛的 `except Exception`；只有已识别的输入/IO 错误转退 2，其它异常按 Python 原样暴露（调用方看到非 0 退出）。

## 并发安全（判据 6）

- `prep-review`：**否**。同一临时材料目录不能并发调用；调用方按一次审核一次运行串行调用。不同 `--out` 目录并发互不共享可变状态；模块内不用全局可变缓存。
- `reconcile`：**是**（只读各 brief 与报告，不写文件）；多个并发只读互不影响；输出到各自 stdout 由调用方负责归属。
- `aggregate-reports`：**否**（写 `--out/table-a.md`）；同一 `--out` 不可并发；与 `prep-review`/对账不得在同一目录上并发执行。
- `review_dir`：**是**（纯函数，只做路径规范化与哈希，不读写文件）。
- 写文件采用「同目录临时文件写出后 `os.replace` 到目标」的做法；不写临时文件到产出目录或系统其他位置。写失败时删除本次临时文件。不引入锁。

## 接口宽度（判据 7）

| 公开函数 / 类型 | 参数个数 | 说明 |
|:---|:---|:---|
| `prepare.review_dir(prod_dir: Path) -> Path` | 1 | 无万能类型 |
| `prepare.cmd_prep_review(request: PrepReviewRequest) -> int` | 1 | 参数收进 `PrepReviewRequest`，避免 7 个散参数；无万能类型 |
| `review.cmd_reconcile(out_dir: Path, brief: Optional[Path] = None, report_path: Optional[Path] = None) -> int` | 3 | 无万能类型 |
| `review.cmd_aggregate_reports(out_dir: Path) -> int` | 1 | 无万能类型 |

`PrepReviewRequest` 的字段均为 `Path`、`tuple[Path, ...]` 或 `Optional[Path]`，不含 `Any`；`Optional` 只用于确实可缺省的输入（`user_summary`、`baseline_diff`）。内部私有函数不使用 `Any` 以外的万能类型；`Any` 只出现在读取 JSON 后的未类型化数据与 `report.Issue` 字段值上，这些值在入口处按 JSON 结构校验。

## 数据结构（判据 8）

### `PrepReviewRequest`

| 字段 | 类型 | 可选 | 缺省 / 说明 | 创建后可变 |
|:---|:---|:---|:---|:---|
| `root` | `Path` | 否 | 产出目录；必须为目录 | 否（frozen） |
| `out_dir` | `Path` | 否 | 临时材料目录；不在 `root` 内 | 否 |
| `basis` | `tuple[Path, ...]` | 否 | 至少一个；按传入顺序 | 否 |
| `sources` | `tuple[Path, ...]` | 否 | 可为空元组 | 否 |
| `user_summary` | `Optional[Path]` | 是 | `None` 表示未提供 | 否 |
| `mech_report` | `Path` | 否 | 已存在机械报告 JSON（用户传入或入口临时文件） | 否 |
| `baseline_diff` | `Optional[Path]` | 是 | `None` 表示未提供 | 否 |

### 内部结构（不在公开接口）

- `Context`：一次性构造的六 JSON 只读索引，字段包括 `docs: loader.Docs`、按声明顺序的 `models/tcovs/cases/procedures/data/env/dec` 对象列表与按 id 的字典、`coverage_by_tcov: dict[str, dict]`（首行）、`tc_to_tcovs: dict[str, list[str]]`、`tcov_to_tcs: dict[str, list[str]]`、`tc_host_tps: dict[str, list[tuple[str, str, int]]]`、`tc_order: dict[str, int]`、`tp_order: dict[str, int]`；创建后不改。
- `ParsedBlock`：`report_group: int`、`report_path: Path`、`line_no: int`、`criterion: str`、`item: str`、`coverage: str`、`field: str`、`problem: str`、`fix: str`、`related: str`；内部不可变。`UnstructuredChunk`：`report_group: int`、`report_path: Path`、`line_no: int`、`text: str`。
- 报告块标签、标题、文件名模板的字符串常量全部来自 `vocab.py`；`prepare.py` 与 `review.py` 内不写这些字面量（供测试构造的本地 fixture 除外）。

### 输出文件格式与序列化

- 所有脚本生成的 `.md`/`.txt`：UTF-8 无 BOM、换行 `\n`、文件末尾一个 `\n`；内容先经 `report.safe_text`；不存在时间戳、随机值；各表/列表顺序均由上述固定规则决定。
- `brief-1..8.md` 的 `## reconcile 应审键清单` 标题本身用 `vocab.BRIEF_KEYS_HEADING` 精确写出，便于 `reconcile` 以同一常量定位；`overall-brief.md` 不写该标题。
- 报告 `## 已核对条目` 的标题由子代理按判据文件原文写；`review` 用 `vocab.CHECKED_HEADING` 精确定位。
- `table-a.md` 与未结构化解析段的原文不做 Markdown 转义，用列表行或围栏代码块原样承载；`问题与依据`、`改法要点` 内部换行在原文中不存在（固定块是单行字段），若出现多行已按未结构化处理。
- `warn.txt` 只有文本段，不是 JSON；不提供机器可读版本（机械报告 JSON 本身不留在临时材料目录，符合票 10「不放进目录：`mech-report.txt`/`mech-report.json`」）。

## 处理逻辑与判断顺序（判据 10）

### 临时目录短哈希 `review_dir`

1. 取 `os.path.realpath(os.fspath(prod_dir))` 得到规范绝对路径；
2. 对其做 `os.path.normcase`（Windows 上统一小写与反斜杠，POSIX 不变）；
3. 以 UTF-8 编码计算 SHA-256，取十六进制小写前 `REVIEW_DIR_HASH_LEN=12` 个字符；
4. 返回 `Path(tempfile.gettempdir()) / (REVIEW_DIR_PREFIX + 前 12 位)`。
同一产出目录（同一规范路径）每次同结果；不同路径若哈希前缀相同则共用目录（概率极低，不另加碰撞处理）。主控制可按同一算法自行计算后传 `--out`；脚本不强制校验传入目录名。

### 入口 `_run_prep_review`

1. 解析参数：收集位置参数与选项；未知选项、缺值、重复单值选项、无位置或多于一个位置、缺 `--out`、没有 `--basis` -> `_usage_error(...)` 退 2。
2. 记录是否给了 `--mech-report`。
3. 若未给 `--mech-report`：
   - 用 `tempfile.NamedTemporaryFile(prefix="tcd-mech-", suffix=".json", delete=False)` 关闭并取得临时路径（位于系统临时目录，不在 `--out` 或产出目录）；
   - 调 `checks.cmd_check(Path(root), None, None, Path(temp_path))`，捕获返回码同时让其正常输出；
   - 返回码为 2：删除临时文件，返回 2；返回码为 1：删除临时文件，打印 `机械检查未退 0，未生成审核材料。`，返回 2；返回码为 0：继续；
   - 将 `mech_report` 设为临时路径，标记本次为临时文件，`finally` 中删除。
4. 构造 `PrepReviewRequest`（各路径按原样；校验与创建在 `prepare`）。
5. 调 `prepare.cmd_prep_review(request)` 并返回其退出码；无论成功失败都删除临时报告文件（若由入口生成）。

### `prepare.cmd_prep_review`

按以下顺序执行；**全部校验与内容计算完成后才写文件**，前面任一步失败不写出任何材料：

1. **校验请求与目录**：`root` 是目录且 `out_dir` 不等于也不位于 `root` 下（`Path.resolve()` 比较）；`out_dir` 存在时是目录，不存在则 `mkdir(parents=True, exist_ok=True)`；失败按输入/环境错退 2。
2. **校验 `rules.txt`**：`out_dir / vocab.RULES_TXT` 存在且为文件、可读；缺失打印说明并要求主控制先运行 `check_docs.py --rules` 写到该路径，退 2；不读取/改写其内容。
3. **校验路径输入**：`basis` 至少一个且每个为存在可读文件；`sources` 每个存在（文件或目录）；`user_summary` 给出时存在可读文件；`baseline_diff` 给出时存在可读合法 JSON 对象；按规则读 `base_rev`/`empty_tree`；任何失败退 2。
4. **读取并校验判据文件**：定位 `references/review-criteria.md` 与需列路径的参考文档；按行切分二级标题，建立 `heading -> section_text`；必须找到 `总则`、`判据组 1`…`判据组 8`（标题以 `## 判据组 ` 开头且可解析出数字 1～8 与全角冒号）、`整体审查判据`，每个恰好一次；缺/重复/文件不可读退 2。
5. **读取并校验机械报告**：读 `request.mech_report` 为 JSON；校验为对象且 `issues` 为列表、每条六字段为字符串且 `level` ∈ `{err, warn}`；按 `level` 找 `err`，有则打印错误数并退 2；保留 `warn` 列表（顺序同报告）。该报告文件不复制进 `out_dir`。
6. **读六 JSON**：`loader.load(root)`；`InputError` 打印并退 2；用只读访问构造 `Context` 索引（缺失/形态不合法时字段按空处理，不抛异常；机械检查已保证正常路径合法）。
7. **准备用户摘要**：若 `request.user_summary` 存在，读取 UTF-8 文本（失败退 2）；目标 `out_dir / vocab.USER_SUMMARY_MD`；若源与目标不是同一路径，先在内存保存文本，写阶段再原子写出；若相同则不写。生成共享材料时记录展示路径为目标的绝对路径；未给时记「未提供用户输入摘要」。
8. **生成共享材料文本**：按「输出：`shared.md`」依次构造 7 个二级段；内部使用下列展开与索引顺序；所有排序固定。
9. **生成 `warn.txt` 文本**：按「输出：`warn.txt`」格式。
10. **逐组生成 `brief-N.md` 与 `overall-brief.md` 文本**：按「输出：`brief-1..8.md`」与附件表；每组先拼判据原文、应审键清单、子清单、材料边界，再拼附件；附件为空写 `（无）`。
11. **写文件**（顺序固定）：`warn.txt`、`shared.md`、`brief-1.md`…`brief-8.md`、`overall-brief.md`，以及需要复制的 `user-summary.md`；每个文件用同目录临时文件写后 `os.replace`，失败删除临时文件并打印错误退 2（此前已替换的文件保留，重跑可覆盖，不删除其它文件）。
12. 打印成功摘要，返回 0。

### 上下文索引口径

- 对象顺序：`models`、`coverage_items`、`cases`、`procedures`、`data_items`、`environment_items`、`DEC` 均按 JSON 数组声明顺序；`DEC` 按 `user_decisions` 在前、`model_decisions` 在后合并，编号排序处按 `DEC-` 后数字升序。
- 编号排序辅助：先按 `vocab.BUILTIN_PREFIXES` 中的前缀顺序（`TM, TCOV, TC, TP, DATA, ENV, DEC`），同前缀按数字升序；无法解析的数字按字符串兜底。
- `tc_to_tcovs`：遍历 `coverage_map[]` 声明顺序，对每行 `tc_refs` 中每个 TC 追加该行 `tcov`；同一 TC 同一 TCOV 去重保持首次出现。`tcov_to_tcs`：每行 `tcov` 对应 `tc_refs` 当前列表（去重保序）。
- `tc_host_tps`：遍历 `procedures[]` 声明顺序，对每个 `ordered_tc_refs` 位置从 1 起记录 `(tp_id, executor, pos)`；同一 TC 可属多个 TP，均列出。
- `pre_tc_closure(tc_id)`：以当前各 TC 的 `pre_tc_refs` 为边广度优先；不含自身；遇到已访问不再展开（防环）；结果按编号数字升序返回；摘要仍用每个闭包 TC 的当前字段。
- `direct_successors(tp_id)`：遍历 `procedures[]` 声明顺序，凡 `pre_tp_refs` 含 `tp_id` 的 TP 列入；不递归。
- `model_variant_of`：沿用 `_shared` 的语义但本模块不得导入 `checks`；在 `prepare.py` 私有实现同规则（组合取 `strength` 且要求 `variant==""`；分类树取 `variant`；状态转移取合法 `variant`；其余四门要求 `variant==""` 返回 `""`；非法返回 `None`）。

### 模型元素展开函数（共享）

用于 `shared.md` 的 TCOV 展开、组 1/4/5/6 附件：

- 对每个 `trace_refs` 项 `(tm_ref, element_ids)` 先按 `models` 中该 `tm_ref` 找模型；找不到模型写 `TM（缺失）` 并按原样列 id。
- `状态转移`：
  - `model_variant_of == "全状态"`：每个元素即状态名，展开为 `状态「<值>」`；
  - 其余档位（`0-switch`/`全转移`/`N-switch`）：按 `element_ids` 顺序从 `transitions` 按 id 找转换；每条展开为 `<id>: from=<from>，event=<event>，guard=<guard 或（空）>，to=<to>，action=<action>，valid=<true/false>`；多个用 ` → ` 连接；找不到写 `<id>（未找到转换）`。
- `判定表`：按 rule id 找 `rules`；展开 `规则 <id>：条件[<条件桩 id/name>=<值>，...按 condition_stubs 声明顺序，缺键写（缺）>]；动作[<动作桩 id/name>=<值>，...按 action_stubs 声明顺序>]；infeasible_reason=<原文或（空）>；merged_note=<原文或（空）>`；另附 `条件元组=(<按 condition_stubs 顺序的值>)`；找不到写 `<id>（未找到规则）`。
- `分类树`：按全树节点 id 查找叶/节点，沿父链输出 `ROOT(label) > ... > <叶 id>(label)`；找不到写 `<id>（未找到节点）`。
- `等价类`：按 class id 找 `classes`；展开 `<id>（<kind>／<stage>／<group>）：<condition>`；找不到写 `<id>（未找到等价类）`。
- `组合`：按 `element_ids` 原样列 `P=V`，用 `、` 连接；另在模型摘要中列出 `strength`、参数与取值、`constraints`、`base_values`。
- `边界值`：按 boundary id 找 `boundaries` 与所属 `classes`；展开 `<B-id>：param=<param>，class=<class_id/name>，range=[<min>, <max>]，step=<step>，side=<side>，value=<value>；点值集={<按二值/三值规则用 Decimal(str(x)) 计算出的 points(B)，逗号分隔>}`；再附该 TCOV 的 `target_value`（若有）；找不到写 `<id>（未找到边界）`。
- `场景`：按 scenario id 找 `scenarios`；展开 `<id>（<kind>）：<title>；步骤：<step_ids 逐个：<step-id>｜<actor 姓名或 id>：<action>>`；找不到写 `<id>（未找到场景）`。

### 附件生成（每组）

各附件在 brief 的 `## 本组专属附件` 下按下列标题与内容生成；没有内容写 `（无）`；原文文本不做摘要以外的删减，只有标「压缩空白」处将连续空白压成一个空格并去首尾。

- **组 1**：
  - `### 依据路径`：列出全部 `--basis` 绝对路径；说明这是 1.2 交付方式判定的尺子。
  - `### TC 上下文`：每条 TC 一行 `TC-n｜goal=<原文>｜assertion_layer=<值>｜data_refs=<列表或（无）>｜env_refs=<列表或（无）>｜覆盖 TCOV=<列表或（无）>`（原文压缩空白）。
  - `### TC ↔ TCOV ↔ 模型元素展开`：按模型摘要 + TCOV 展开方式生成（内嵌，不只指向 `shared.md`）。
  - `### 规则文件`：`rules.txt` 绝对路径与一句「机械项已由脚本检查，不查不报」。
- **组 2**：
  - `### 逐条 TC 上下文卡`：每条 TC 原样给出 `goal`、`preconditions`、`input`、`expected`、`assertion_layer`、`data_refs`、`env_refs`、`pre_tc_refs`。
  - `### 公共前置与前置闭包`：`common_preconditions` 原文；每条 TC 的 `pre_tc_refs` 传递闭包编号与闭包内 TC 摘要（同 `shared.md` 口径）。
  - `### 关联 TP 上下文`：每条 TC 的宿主 TP：`TP-n｜executor=<值>｜startup=<原文>｜stop_and_teardown=<原文>｜data_refs=<列表>｜env_refs=<列表>`；无宿主写「无宿主 TP」。
  - `### 夹具原文`：每条 TC 与每个宿主 TP 引用的 `DATA` 全字段（`id`、`english_name`、`description`、`body`、`reset_requirement`）与 `ENV` 字段（`id`、`english_name`、`item_name`、`description`）原文，按编号去重；`DATA.description`/`reset_requirement`、`ENV.item_name` 缺一不可。
  - `### TC → 提及它的 DEC 反向索引`：对每条 TC，列出所有 `DEC`（两数组合并）的 `decision`/`rationale`/`alternatives` 文本中出现该 TC 编号或 `TC-a 至 TC-b` 区间覆盖该编号的条目；每条给 `id｜source｜step｜decision｜rationale`（原文压缩空白）；无写 `（无）`；解析用 `loader.ref_numbers` 对每个文本栏取 `TC-` 集合，避免 `TC-5` 命中 `TC-50`。
- **组 3**：
  - `### 3.1 输入与转述候选`：每条 TC：
    - `input`、`preconditions` 原文、引用 `DATA`/`ENV` 全文、宿主 TP 及 `executor`；附注「`executor` 是测试执行器，非被测是否靠模型跑的充要判据；被测形态看测试依据与测试项本身」。
    - 逐分句对 `input` 扫描开放转述候选词；词表为 `用户提出、用户要求、用户说、测试者、测试人员、让其、让被测、先进入、随后用户、接着用户、再让、模拟用户`；分句先按 `[。；;\n①-⑩]|\d+[）)]` 切分；若某分句开头正好是 `vocab.TRANSCRIBE_PREFIXES` 中的机械固定转述词，则跳过该分句的候选标注（机械已管）；命中行写 `TC-n｜候选词=<命中词>｜分句=<分句原文>`，附「候选提示非结论，由模型判断是否为转述」。
  - `### 3.2 指代候选卡`：每条 TC：
    - `input` 与 `preconditions` 分栏；每栏给出 `引号/反引号内片段`（按 `vocab.LITERAL_PATTERNS` 匹配的成对片段去掉首尾定界符后的内容列表）与 `引号/反引号外文本`（删除这些片段后的剩余文本，压缩空白）；
    - 指代候选词：`这段、这一段、上面那段、上面这段、下面那段、下面这段、那段、该段、此段、这段文字、上述这段、上面那份、上面那份样本、那份样本、这篇、那篇、该文件、上述文件、上面提到的、如前所述、上述、前文、下文、它`；在每个分句（同 3.1 分句规则）中列出命中词与所在分句原文；
    - 冒号后行数：对每行含全角或半角冒号的 `input` 文本，列出「该冒号所在行之后非空行数：N」；
    - 关联样本来源：该 TC 的 `data_refs` 指向的 `DATA` id 与 `description`/`body`，以及 `input` 各分段（按分句列表）列出；
    - 固定附注「候选提示非结论，由模型判所指是否唯一」。
  - `### 3.3 已挂 refs 对照卡`：每条 TC 的 `data_refs`/`env_refs` 指向的 `DATA` 的 `body`、`description`、`reset_requirement` 三字段全文与 `ENV` 的 `item_name`、`description` 全文；每条宿主 TP 的 `data_refs`/`env_refs` 与该 TP `startup` 对照。
- **组 4**：
  - `### 逐条 TC 上下文`：每条 TC 全字段（`id`、`english_name`、`goal`、`preconditions`、`input`、`expected`、`assertion_layer`、`data_refs`、`env_refs`、`pre_tc_refs`）+ `common_preconditions` + `pre_tc_refs` 闭包内 TC 的 `input`/`preconditions`/`expected` 摘要 + 宿主 TP 的 `startup` 与同 TP 中排在它前面的 TC 摘要（按 `ordered_tc_refs` 位次）+ `data_refs`/`env_refs` 夹具全文 + TCOV 元素展开。
  - `### 预期结果字面值 ↔ 依据出现位置`：对每条 TC 的 `expected` 抽取：
    - 引号/反引号字面量：成对反引号 `` `...` ``、弯引号 `“...”`、直角引号 `「...」`、英文双引号 `"..."` 内非空内容；
    - 退出码数字：正则 `退出码[为是]?\s*(\d+)`、`exit(?:\s+code)?\s*[=:]?\s*(\d+)`、`exit\s+(\d+)`；
    - 大写错误码 token：`\b[A-Z][A-Z0-9_]{2,}\b`。
    同类去重保持出现顺序。对每个值，在全部 `--basis` 文件文本中按字面子串区分大小写统计出现次数并给 `文件名:行号`（多个行号按文件顺序与行号升序，重复出现同一行只记一次行号、次数照实计）；输出 `TC-n｜类别（字面量/退出码/错误码）｜值=X｜出现次数=N｜位置=...`；0 次写 `0` 与 `（无）`，只作对照事实不报错。
  - `### 源码静态索引`：仅在 `--src` 给出时生成；否则写 `（未提供源码路径，本附件不生成）`。对每个源码路径按给定顺序扫描：文件直接处理；目录递归遍历（按相对路径字典序），跳过目录名 `{.git, node_modules, .venv, venv, site-packages, dist, build, __pycache__}`，不跟随符号链接；按扩展名：
    - `.py`：UTF-8 读取，`ast.parse`；语法/解码错误写 `（跳过无法解析的文件：相对路径）`。提取：`sys.exit(...)` / `exit(...)` 调用的参数 `ast.unparse`（无参写 `（无参数）`）；`return` 语句中能用 `ast.literal_eval` 取值的常量表达式，展开一层模块级常量名（见下）；模块顶层 `Assign`/`AnnAssign` 且值能 `ast.literal_eval` 的常量赋值表 `NAME = 值`（供调用/返回中的 `Name` 展开一层）；`If`/`While` 条件的 `ast.unparse(node.test)`；长度 ≥4 的字符串常量。每项带行号。
    - `.js`、`.jsx`、`.ts`、`.tsx`、`.mjs`、`.cjs`：逐行正则匹配 `process\.exit\s*\(`、`\bexit\s*\(`、`\breturn\b` 的行原文；并抽取引号内长度 ≥4 的字符串字面量。
    - `.sh`、`.bash`、`.zsh`：逐行抽取 `\bexit\s+(\d+)`、`\breturn\s+(\d+)`、引号内长度 ≥4 的字符串字面量。
    - 其他扩展名跳过并写一行 `（按扩展名跳过：相对路径）`。
    不执行任何源码或临时脚本。
  - `### DEC 关联摘录`：全部 `user_decisions` 条目完整字段；另对每条 TC 列出 `model_decisions` 中 `decision` 或 `rationale` 文本点名该 TC（`ref_numbers` 取 `TC-`）的条目完整字段，标注 `source`；无写 `（无）`。
- **组 5**：
  - `### 依据与完成准则`：`--basis` 与 `--src` 路径清单；一句只读禁执行边界；参考文档绝对路径 `文档模板.md`、`覆盖率与完成准则.md`、`技术选型与组合.md`；完成准则口径原文 `完成准则统一为所选档位全部可行覆盖项 100% 覆盖；有档位的三门先按风险等级（models[].risk_level，只用于选档）选定档位，再覆盖该档全部可行覆盖项。`；第 0 步风险信息：`user-summary.md` 路径（或未提供说明）与全部 `step == "第 0 步"` 的 `DEC` 原文（`id`、`step`、`source`、`decision`、`rationale`、`alternatives` 压缩空白）；无写 `（无）`。
  - `### 风险定级与选档 DEC（订正链末端）`：取订正链末端（同组 8 的链算法；撤销记录不作为有效末端）的条目中满足任一条件者：`step == "第 0 步"`，或 `decision` 含 `风险`、`定级`、`选档`、`档位`、`覆盖强度`、`完全组合`、`成对`、`单一选择`、`基本选择`、`最小化`、`最大化`、`全状态`、`全转移`、`0-switch`，或 `decision` 文本经 `vocab.N_SWITCH_TEXT_RE` 搜索命中（匹配 `[1-9]\d*-switch` 记号，如「订正 DEC-4：档位改为 2-switch」）；每条给 `id｜step｜source｜decision｜rationale` 原文压缩空白；无写 `（无）`；标注「定级与选档理由核对用；DEC 纯文字与字段一致性归 8.1」。
  - `### 模型元素与 trace_refs 对照`：按模型摘要 + TCOV 展开方式生成。
  - `### TCOV 不可行清单`：每条 TCOV 一行 `TCOV-n｜model_form=<所属形态或（无）>｜description=<原文压缩空白>｜infeasible_reason=<原文或（空）>`；并另列模型元素级非空理由：`TM-n｜rules[<id>].infeasible_reason=<原文>`。
  - `### forbid 命中与未命中不可行清单`：对每个组合模型每条 `constraints[]`：列出 `TM-n｜constraints[<id>]｜forbid=<参数=值，逗号分隔>｜reason=<原文压缩空白>`；计算命中 TCOV（该 TCOV 有 `trace_refs` 指向本 TM，且从指向本 TM 的 `element_ids` 按第一个 `=` 解析出的参数-取值对包含 `forbid` 全部键值对），列 `命中 TCOV=<编号列表或（无）>；其中 infeasible_reason 非空=<数量>；命中但可行=<数量>`；再列「未命中任何 forbid 的不可行 TCOV 优先核对清单」：全部 `infeasible_reason` 非空且不属于任何组合模型 `constraints[].forbid` 命中的 TCOV 编号与理由；无写 `（无）`。
  - `### 有档位模型选档对照表`：只列 `model_form` 属于 `{分类树, 组合, 状态转移}` 的模型，每行 `TM-n｜model_form｜risk_level=<值>｜model_variant_of=<None 写无法判定，空串写无>｜可行 TCOV 条数=<数量>`；表后写 `全方案有档位模型数=<数量>`。可行 TCOV 条数按引用该模型的 `trace_refs` 且 `infeasible_reason == ""` 的 TCOV 去重计数。
  - `### 全方案技术组合结构表`：`strategy.techniques` 并集技术及种数；各 `model_form` 分布计数；每模型一行 `TM-n｜model_form｜techniques=<列表>｜strategy.note=<原文压缩空白>`；模型间连接：对每条 `trace_refs` 含 ≥2 个不同 `tm_ref` 的 TCOV 列 `TCOV-n：TM-a ↔ TM-b`，无写 `（无跨模型 trace 连接）`。
- **组 6**：
  - `### 逐对 (TC, TCOV) 合并对照`：对 `## reconcile 应审键清单` 中每个 `TC-n|TCOV-m` 按同样顺序一块：
    - 键与原 `TCOV` 展开（同共享展开）、该 TCOV 的 `description`、`infeasible_reason`（应为空）、`variant`；
    - 该 TC 的 `input`、`preconditions` 原文（`input` 保持原文不代脚本抽值），`goal`、`expected`、`assertion_layer`；
    - 引用 `DATA`/`ENV` 原文全文（按 `data_refs`/`env_refs`）；
    - 前置摘要：`pre_tc_refs` 闭包列表与闭包内 TC 摘要、宿主 TP 的 `startup` 摘要；
    - 场景步骤：若 TCOV 指向场景模型，列该场景 `steps` 序列（同场景展开）；非场景写「不适用」；
    - `constraints` 命中情况：若 TCOV 指向组合模型，列该模型每条 `constraints[].forbid` 是否命中本 TCOV（同组 5 命中算法）；非组合写「不适用」；
    - 边界提示：若 TCOV 指向边界值模型，按 `Decimal(str(x))` 精确计算该模型各边界的点值集（二值/三值规则），列出 `Decimal 边界候选点提示集=<按 param 分组列出>`，附注「只作提示，不作脚本硬判依据」；非边界写「不适用」。
- **组 7**：
  - `### g7-tp-tc-context`：每条 TP 一块，含 `goal`、`executor`、`change_scope`、`startup`、`stop_and_teardown`、`relation`、`pre_tp_refs`、`direct_successors`（按 `pre_tp_refs` 反算的直接后继 TP 编号，声明顺序）、`data_refs`、`env_refs`、`ordered_tc_refs` 完整位次表（位次从 1 起）；每条 TC 一块，含 `goal`、`preconditions`、`input`、`expected`、`assertion_layer`、`data_refs`、`env_refs`、`pre_tc_refs`、`host_tps`（所在全部 TP 编号、executor 与位次）。
  - `### g7-pre-ref-candidates`：对每条 TC，扫描 `preconditions`、`common_preconditions` 与其宿主 TP 的 `startup`，用 `loader.ref_numbers(text, "TC-")` 求 TC 编号集合（含 `TC-a 至 TC-b` 区间展开），取不在该 TC `pre_tc_refs` 中的编号；对每个候选附命中的原分句（按 3.1 分句规则取含该编号的分句；区间原句整句附上）以及引用方 TC 与候选 TC 各自宿主 TP 及位次；不按否定词过滤，附「候选含否定/条件句，必须读原句判断」；另对每个 TP 列出同 TP 相邻顺序对 `(S[i], S[i+1])` 及两条 TC 的 `preconditions`；对覆盖状态转移模型的 TC，另附其 TCOV 指向的转换 `from/event/to` 原文，并标明「模型转换参考，非 TC 实际结束状态断言」。
  - `### g7-tp-pair-matrix`：列出满足任一条件的 TP 对（按 TP 声明顺序 `i<j`）：① 一方或双方 `relation`/`startup` 文本用 `loader.ref_numbers(text, "TP-")` 命中了另一方编号；② 存在跨 TP 的 `pre_tc_refs` 引用（一条 TC 的 `pre_tc_refs` 指向另一 TP 的 TC）；③ 一方 `pre_tp_refs` 含另一方；④ 双方 `pre_tp_refs` 集合交集非空；⑤ 双方 `data_refs` 集合交集非空或 `env_refs` 集合交集非空。每行列出双方 `relation`、`pre_tp_refs`、`change_scope`、`startup`（压缩空白）与共享 `data_refs`/`env_refs`（无写「（无）」）。
  - `### g7-data-reset-pairs`：对每条 DATA 先列来源标注：`direct TC`（`data_refs` 含它的 TC）、`via_tp`（`TP.data_refs` 含它的 TP 下全部 TC）、`text_only`（在 TC `input`/`preconditions` 或 TP `startup` 文本中用 `loader.ref_numbers` 命中其编号但对应 refs 字段未含它的 TC/TP）。对每个 TP（包括 `via_tp` 的 TP 及有 direct/text_only 相关 TC 的宿主 TP），若其 `ordered_tc_refs` 中至少一条 TC 相关（direct、via_tp 或 text_only 提及），按位次输出每个相关位置一行：DATA 全字段（`description`、`body`、`reset_requirement`）、当前 TC（`id`、`input`、`preconditions`、`expected`）、紧邻下一条 TC `S[i+1]`（存在时给 `id`、`preconditions`、`input`，不按是否引用 DATA 过滤）、`common_preconditions` 原文或 `（空）`、`TP.stop_and_teardown`；`i` 为末位时写 `后继：TP 末位`，并附当前 TP `relation` 中 `loader.ref_numbers(relation, "TP-")` 命中的相邻 TP 的首条 TC（标「模型待判顺序」）。`reset_requirement.strip() == "不需要"` 且当前 TC 的 `input`+`preconditions`+`expected` 含宽松变化词（`写、写入、改写、删、删除、清空、修改、改动、覆盖、移动、重命名、创建、新建、更新、重置、保存、生成、替换、追加、插入、格式化、恢复` 任一）时，行尾标 `text_hint=true`，否则不标；只作提示不报错。
  - `### g7-data-env-ref-diff`：对每条 TC，`M_DATA`/`M_ENV` 为 `input`+`preconditions` 文本按 `loader.ref_numbers` 得到的编号集合，`R_DATA`/`R_ENV` 为 `data_refs`/`env_refs` 集合；列出集合与 `M - R`、`R - M` 的编号列表；`M - R` 中每个编号附原分句；`common_preconditions` 中提及的编号单列一栏标明来源；对每个 TP，`M_DATA`/`M_ENV` 从 `startup` 取，`R` 从 `data_refs`/`env_refs` 取，同样输出。文本未提任何 `DATA`/`ENV` 编号的 TC/TP，另做 token 候选：对每条 `DATA.description` 与 `ENV.item_name` 用 `[A-Za-z0-9._]{4,}` 取 token，与文本做区分大小写精确子串匹配，命中列出 `token → DATA-n/ENV-n`。最后列每条 DATA/ENV 的反向引用清单（`refs` 引用的 TC/TP 与文本提及的 TC/TP）与机械 `warn.txt` 中未引用提示单列附注，并写明「仅提示，本身不产生不符合」。
  - `### ENV 清单与第 0 步 DEC`：按 `environment_items[]` 声明顺序列全部 `id`、`item_name`、`description`（不按数组下标认定头两条）；列全部 `step == "第 0 步"` 的 `DEC` 原文（两数组顺序：`user_decisions` 在前，`model_decisions` 在后），无写 `（无）`。
- **组 8**：
  - `### 订正链末端对照表`：对全部 `DEC` 按编号数字升序输出一块：`DEC-x：链 DEC-x → DEC-y → ...；末端 DEC-z（有效末端/已撤销，不作为有效约定/检测到环）`；末端行附末端条目的 `decision` 原文压缩空白。建边算法见下。
  - `### DEC 文本互提反向索引`：对每条 `DEC-x`，列出编号大于 x 的 `DEC-y` 中 `decision`/`alternatives`/`rationale` 任一文本用 `loader.ref_numbers(text, "DEC-")` 命中 x 的条目：`DEC-x ← DEC-y：<decision 原文压缩空白>`；无写 `（无）`。
  - `### baseline_diff 与 DEC 变更清单`：由 `--baseline-diff` 决定：未提供写「未提供基线 diff（全量首轮或空树全量不因缺 diff 报不符合）」，并提供「本轮新增 model_decisions / 本轮修改 user_decisions 清单：未提供（不因缺 diff 报不符合）」；提供时写绝对路径、`base_rev=<值或未标注>`、`empty_tree=<true/false 或未标注>`，并写「仅为基线以来累计差异，非逐条 DEC 改法记录；8.1 不得因此要求每条历史 DEC 都能在 diff 中找到对应；本轮新增/修改 DEC 清单见该文件，subagent 可按需只读核对」。
  - `### 用户输入摘要`：列出 `user-summary.md` 绝对路径或「未提供」。
- **订正链末端的建边算法（组 5 与组 8 共用，本模块私有）**：
  1. 取两数组全部 `DEC` 条目，按编号数字升序；对每条 `decision` 以 `vocab.DEC_CORRECTION_RE` 或 `vocab.DEC_REVOKE_RE` 开头者，记目标 `DEC-x` 与源条目 `DEC-y`；源条目 id 的 `DEC-` 后数字必须可解析；为每个目标只保留源数字最大的源（源 id 唯一）。
  2. 对每个 `DEC-x`，从 x 出发沿「目标到源」的选定边前进，记录链上 id；遇到已访问节点则停止并标「检测到环」；无出边为末端。
  3. 末端条目的 `decision` 以 `撤销 DEC-` 开头时标「已撤销，不作为有效约定」，否则标「有效末端」。
  4. 组 5 的「订正链末端有效条目」取步骤 3 中标「有效末端」的末端条目；被撤销链不取。
- **判据适用子清单**：
  | 判据 | 适用键/对象 |
  |:---|:---|
  | 组 1 `1.1`、`1.2`（1.2 的 `1.2-c`→`1.2-a`→`1.2-b`→`1.2-d` 判定顺序见判据原文；子清单只列 `1.1` 与 `1.2` 两行，不拆成子项） | 全部 `TC-n` |
  | 组 2 `2.1` | `assertion_layer == "要读执行过程"` 的 `TC-n` |
  | 组 2 `2.2` | 全部 `TC-n` |
  | 组 3 `3.1`、`3.2` | 全部 `TC-n` |
  | 组 3 `3.3` | 全部 `TC-n` ∪ 全部 `TP-n` |
  | 组 4 `4.1`、`4.2`、`4.3` | 全部 `TC-n` |
  | 组 5 `5.1` | 全部 `TM-n` |
  | 组 5 `5.2` | `infeasible_reason` 非空的 `TCOV-n` ∪ 有非空 `rules[].infeasible_reason` 或非空 `constraints[]` 的 `TM-n` |
  | 组 5 `5.4` | `model_form` ∈ `{分类树, 组合, 状态转移}` 的 `TM-n` |
  | 组 5 `5.5` | 全部 `TM-n` |
  | 组 6 `6.1`、`6.2` | 全部有效对键 `TC-n|TCOV-m` |
  | 组 7 `7.1-a` | 全部 `TP-n` ∪ 全部 `TC-n`（同 TP 与前置衔接） |
  | 组 7 `7.1-b`、`7.2-a`、`7.2-b` | 全部 `TP-n` |
  | 组 7 `7.2-c` | 全部 `TC-n` |
  | 组 7 `7.3-a` | 全部 `DATA-n` |
  | 组 7 `7.3-b` | 全部 `ENV-n` |
  | 组 7 `7.3-c` | 全部 `TC-n` ∪ 全部 `TP-n` |
  | 组 8 `8.1`、`8.2` | 全部 `DEC-n` |
  某判据适用集合为空时写 `（无）`。

### `review` 的解析与对账

- **解析 brief 应审键**：读全文（UTF-8，失败抛输入错）；按行查找以 `vocab.BRIEF_KEYS_HEADING` 开头的独立行（允许行尾空白）；必须恰好出现一次，否则输入错；从下一行到下一个以 `## ` 开头的行或文件末尾收集：忽略空行；只出现一行 `（无）` 时返回空集合；其余每个非空行 `strip()` 后按上述正则校验，非法输入错；收集为有序去重列表（保留首次出现顺序）。同一个标题出现两次 -> 输入错。
- **解析报告已核对键**：读全文；按行查找以 `vocab.CHECKED_HEADING` 开头的行（允许行尾空白）；找不到 -> 返回「缺段」状态；出现多次 -> 输入错；从该行后到文件末尾收集（不因后面再出现 `## ` 停止：格式规定它在最后，后面多出的内容按行处理，不剥列表符号）：忽略空行；只出现一行 `（无）` 时返回空集合；其余 `strip()` 后原样作为键字符串（不做格式校验，多出非法键会在多报集合里体现）。
- **`cmd_reconcile` 顺序**：
  1. 校验 `out_dir` 存在且目录；失败打印退 2。
  2. 若只给 `brief` 或只给 `report_path` -> 用法错退 2。
  3. 构造待核对对：`brief is None` 时 8 对 `(out/brief-N.md, out/report-N.md)`；否则 1 对 `(brief, report_path)`。
  4. 对每对：先读 brief（缺失、读不了、无应审段、键非法 -> 打印输入错退 2）；再处理报告：文件不存在 -> 记未完成「缺报告」；读不了/非 UTF-8 -> 打印输入错退 2；解析 `## 已核对条目`：缺段 -> 记未完成「缺段」；否则计算 `missing = expected - checked`（按排序显示）、`extra = checked - expected`（按排序显示）；两者任一非空 -> 记未完成；都空 -> 记通过。
  5. 打印每对结果与汇总；有任一未完成返回 1，否则 0。
- **`cmd_aggregate_reports` 顺序**：
  1. 校验 `out_dir`；失败退 2。
  2. 以内部同一逻辑对 8 对 brief/report 做对账（不打印逐组对账行，只收集错误/未完成）；若存在输入错或未完成，打印 `8 组尚未全部通过对账，未生成表 A：...`，退 2，不写文件。
  3. 读 8 份报告全文（UTF-8；失败退 2）；逐份解析固定块与未结构化块，得到 `blocks`、`unstructured`。
  4. 聚合：按 `block.item` 分组，保留组号集合；仅 `len(组号集合) >= 2` 的条目为多组共指条目。条目、字段排序按前述规则。
  5. 渲染 `table-a.md` 文本（固定标题、附注、多组共指段、未结构化段）；所有原文经 `safe_text`。
  6. 原子写出 `out_dir / vocab.TABLE_A_MD`；失败打印退 2；成功打印统计与绝对路径，退 0。
- **报告固定块扫描算法**（对一个报告文本）：
  1. 按行切分，带 1 起行号；遍历到 `## 已核对条目` 行即停止（该行及以后不解析）。
  2. 当前行是块起始（正则 `^- 判据\s*[：:]`，允许 `- ` 后标签）时，尝试向后读取 7 行标签，按 `vocab.REPORT_BLOCK_LABELS` 顺序逐行匹配 `^- <标签>\s*[：:](.*)$`；读取成功且 7 个标签顺序齐全 -> 生成候选块；若中途某行不匹配、遇到空行或行数不足 -> 取从起始行到失败前（或下一个起始标签行/文件末尾）的全部原始行作为未结构化块，跳到下一个扫描位置。
  3. 候选块校验：`条目` 去空白后必须匹配 `^(TM|TCOV|TC|TP|DATA|ENV|DEC)-[1-9]\d*$`，`判据` 去空白后非空；通过 -> `ParsedBlock`；不通过 -> 未结构化块（附原因「条目为空或非法」/「判据为空」），原始文本起止行同块。
  4. 非块起始行：忽略空行、Markdown 标题行（`^#{1,6}\s`）、恰好为 `判据核对通过` 的行；其它连续非空行合并为一段未结构化块（起始行号记录第一行，原文保留）；遇到块起始、标题行或空行结束该段。
  5. 报告为空或只有 `判据核对通过`：`blocks` 与 `unstructured` 都为空。

### 状态与转换（判据 9）

无。三个子命令每次运行都是独立的一次性批处理，不保存跨调用的模块状态；文件系统的 `--out` 目录内容可由主控制按流程更新，本模块不维护状态机，也不写 `ledger.md`。重复对同一 `--out` 运行 `prep-review` 覆盖本模块生成的文件；重复运行 `aggregate-reports` 覆盖 `table-a.md`；`reconcile` 无写状态。

### 错误处理（判据 11）

| 来源 | 发现 | 处理 | 出错后状态 |
|:---|:---|:---|:---|
| 用法参数错误 | 入口解析参数 | 打印原因与 `USAGE`，退 2 | 不读不写任何文件 |
| 机械检查未退 0（未传 `--mech-report`） | 入口调用 `checks.cmd_check` 的返回码 | 返回 2，不调 `prepare`，删除临时报告 | 临时材料目录不被创建或改动 |
| 机械报告读不了/格式错/有 `err` | `prepare` 读 JSON 校验 | 打印具体原因退 2 | 不写任何材料；已有旧材料保持原状 |
| 产出目录/JSON 输入错 | `loader.load` 抛 `InputError` | 打印其消息退 2 | 不写任何材料 |
| `--out` 位于产出目录内、路径输入缺失、`rules.txt` 缺失、判据文件缺节/重复 | 逐步校验 | 打印 `prep-review 输入错误：...` 退 2 | 不写任何材料；`--out` 若已创建空目录则保留（不删除用户目录） |
| 材料写入失败 | 写临时文件或 `os.replace` 抛 `OSError` | 删除当前临时文件，打印路径与原因退 2 | 已成功替换的先前文件保留；不写入半截文件；重跑覆盖 |
| 报告/ brief 读取错误 | `reconcile`/`aggregate-reports` 读取 | 输入错打印退 2 | 不写任何文件 |
| 报告缺失、缺 `## 已核对条目`、集合不一致 | `reconcile` 对账 | 记未完成并打印差集退 1 | 不写任何文件 |
| 8 组未全过对账 | `aggregate-reports` 前置校验 | 打印未通过组退 2 | 不生成/不覆盖 `table-a.md` |
| 报告内容无法结构化解析 | `aggregate-reports` 块扫描 | 不报错、不丢弃，写入表 A「未结构化解析」段，退 0 | 生成表 A，结构化与未结构化均保留 |
| 内部不变量被破坏（未预期异常） | 不写出宽泛 `except Exception` | 让异常上抛，不伪装成退 2/0 | 可能留下已写入文件；调用方看到非零退出与 traceback |

### 模块内部抽象（判据 12）

本份新增的公开符号只有上列 4 个函数与 1 个请求类型。逐个写明使用者与保留理由：

| 公开符号 | 使用者与数量 | 收益 / 保留理由 |
|:---|:---|:---|
| `prepare.PrepReviewRequest` | 2 处：`check_docs._run_prep_review` 构造，`prepare.cmd_prep_review` 读取 | 把 7 个输入收成不可变请求对象，入口与功能模块之间只传一个值，避免 7 个散参数和入口直接拼装材料 |
| `prepare.review_dir` | 1 个生产调用方：`prepare.cmd_prep_review` 在缺少 `rules.txt` 的错误提示里给出建议目录；测试直接调用验证同一规则 | 保留理由：目录短哈希规则只在 `vocab` 常量与本函数一处实现，错误提示、主控制与 5-5 用同一算法，不各自抄一遍；函数是纯函数，测试可直接核对 |
| `prepare.cmd_prep_review` | 1 个调用方：`check_docs._run_prep_review` | 入口只做参数解析与临时机械报告编排，材料生成全部留在本函数，职责单一且可独立测试 |
| `review.cmd_reconcile` | 1 个调用方：`check_docs` 的 `reconcile` 分派；`cmd_aggregate_reports` 前置校验调用私有 `_reconcile_pairs`，不复用本公开命令以免嵌套打印 | 对账逻辑可独立调用；单对模式同时供 5-5 复审对账使用（与票 08 复审 `reconcile` 契约一致） |
| `review.cmd_aggregate_reports` | 1 个调用方：`check_docs` 的 `aggregate-reports` 分派 | 把前置对账、报告解析与表 A 写入收在一个可测试入口，入口不承担解析逻辑 |

下划线私有辅助不登记跨模块使用者，只在各自模块内复用：

| 私有辅助（模块） | 职责 |
|:---|:---|
| `prepare._split_sections(text)` / `_load_criteria(path)` | 按 `## ` 二级标题切分判据文件并按固定标题取所需节；重复或缺失抛 `loader.InputError` |
| `prepare._build_context(docs)` | 构建只读 `Context`（模型、TCOV、TC、TP、DATA、ENV、DEC 索引、反向映射、宿主、闭包） |
| `prepare._expand_tcov` / `_expand_element` / `_expand_models` | 按 `model_form` 与 `model_variant_of` 展开 TCOV 元素，供共享材料与多个附件共用 |
| `prepare._variant_of` | 本模块私有的 `model_variant_of` 同规则实现（不导入 `checks`） |
| `prepare._decision_chains` | 订正链与末端表（组 5、组 8 共用） |
| `prepare._tcov_element_ids` / `_combo_forbid_hit` / `_boundary_points` | TCOV 对某模型的元素列表、forbid 命中判断、`Decimal(str(x))` 点值计算 |
| `prepare._sentences` / `_clause_hits` | 分句与候选词命中（组 3、组 4 共用） |
| `prepare._source_index` | 组 4 源码静态索引（`ast.parse` 与正则，不执行代码） |
| `prepare._render_shared` / `_render_brief` / `_render_attachments` | 输出文本渲染；各附件一个私有函数，输入 `Context` 与选项，返回行列表 |
| `prepare._write_atomic(path, text)` | 同目录临时文件 + `os.replace` 写 `safe_text` 后文本；失败清理 |
| `review._read_expected_keys(text)` / `_read_checked_keys(text)` | 解析 brief 与报告固定段，返回键列表或状态 |
| `review._reconcile_pairs(pairs)` | 对给定 brief/报告对执行对账并返回每对状态与差集（`cmd_reconcile` 与 `cmd_aggregate_reports` 共用） |
| `review._scan_report(text, group, path)` | 扫描一份报告得到 `ParsedBlock` 列表与未结构化块列表 |
| `review._render_table_a(blocks, unstructured)` | 生成表 A 与未结构化段文本 |
| `review._write_atomic(path, text)` | 与 `prepare` 相同语义的私有写文件辅助（两模块互不导入，各自保留短小实现） |

没有为未来预留的公开扩展点；`review` 不读取 `shared.md` 或 JSON，`prepare` 不解析不符合块。

### 只写意图与层级分界（判据 14、15）

- 本设计写的是 `prep-review`、`reconcile`、`aggregate-reports` 的行为契约：每份材料包含什么事实、从哪些字段派生、怎样排序与读出、哪些情况退 0/1/2、错误怎么表达。具体 Python 私有函数如何拆行、用列表拼接还是生成器、临时文件命名细节由实现者决定，只要满足上述输入输出契约、固定标题/键格式与退出码。
- 不使用模式名代替说明；不新增模块边界、不改变依赖方向、不新增高层场景步骤；模块分工沿用 `architecture-design.md` 的 `模块清单与职责` 节，字段名与数据结构沿用 `文档模板.md` 与 5-1/5-2/5-3 定稿。
- 所有行为边界以 `requirements.md`、票 04、07、08、09、10、`review-criteria.md` 为据；本设计不补需求、不改语义判据正文、不写 `SKILL.md` 中主控制如何调用与如何填写台账的流程文字（归阶段 6），不写函数体与测试代码（测试代码由实施计划给出）。

### 测试与验收要点

- **新增测试文件**（放 `tests/test-case-design/`，用 `unittest`，与现有测试一样可单独运行）：
  - `test_prepare.py`：
    - `review_dir`：同一路径（含相对/绝对、大小写或分隔符差异在 Windows 下的规范化）返回稳定 `tcd-review-<12 位小写十六进制>`，不同路径不同结果；不创建目录。
    - 判据抽取：用仓库内真实 `review-criteria.md` 验证 8 组与整体 brief 含对应原文且不含其他组判据标题；用临时构造的缺节/重复节判据文件验证退 2。
    - 使用一份最小合法六 JSON 夹具（可复用/扩展 `test_check_docs.py` 的 `minimal_docs()`，含至少一个 TCOV/TC/TP/DATA/ENV/DEC 与多组所需引用），运行 `prep-review`（带已有 `rules.txt`、`--basis`、`--user-summary`，并写一份无 `err` 的 `--mech-report`）：
      - 断言生成 `shared.md`、`warn.txt`、`brief-1..8.md`、`overall-brief.md`；产出目录原文件内容与 `mtime`/列表不变；
      - 断言每份 brief 含 `## reconcile 应审键清单` 且键与规则表一致（组 1/2/4 全部 TC；组 3 TC∪TP；组 5 TM∪TCOV；组 6 对键；组 7 TP∪TC∪DATA∪ENV；组 8 DEC），子清单含 2.1 只列 `要读执行过程` 的 TC、5.4 只列三门模型、空适用集合写 `（无）`；
      - 断言 `shared.md` 含路径、工具硬边界、七种模型元素的展开（夹具覆盖状态、判定表、分类树、等价类、组合、边界值、场景中至少各一或分多个小夹具测试）、TC/TCOV 反向映射、宿主 TP 位次、`common_preconditions` 原文与闭包、总览表头与一行 `TC-1`、高相关簇（共享 data_refs/TCOV 的成员）；
      - 断言各组附件关键内容：组 2 DEC 反向索引、组 3 转述/指代候选（含候选非结论提示、机械固定转述词不重复报候选）、组 4 字面值出现次数与行号、无 `--src` 时源码索引写未提供、给 `--src`（临时 Python 文件含 `sys.exit(2)` 与字符串）时索引含 `sys.exit` 与字符串且不执行该文件（文件在运行时写标记会被执行才出现，断言不存在）、组 5 选档对照表/forbid 命中/未命中清单/技术组合表、组 6 对键块与 Decimal 提示、组 7 `direct_successors`/TP 对矩阵（含一方 `pre_tp_refs` 含另一方与双方有交集两种）/数据复位相邻对（含末位）、文本与 refs 差集、ENV 清单与第 0 步 DEC、组 8 订正链（含订正与撤销末端）/互提索引/未提供 baseline 说明；提供 `--baseline-diff` 时含路径与 `base_rev`；
    - 机械前置：未给 `--mech-report` 时经 `check_docs.py prep-review` 调默认检查，合法夹具退 0；含 `err` 夹具退 2 且不生成文件；传有 `err` 的机械报告退 2 不生成；传 `warn` 的机械报告生成 `warn.txt` 且含 `[warn] W1`、无 `err` 不失败；缺 `rules.txt` 退 2；`--out` 在产出目录内退 2；`--basis` 指向不存在文件退 2；判据/参考文档路径解析可用。
    - 只读与非 BMP：夹具文本含非 BMP 字符时机械检查本身会退 1（B19），构造仅对 `prepare` 直接调用或把非 BMP 放在不触发机械检查的临时输入？测试 `safe_text` 覆盖可通过直接调用渲染私有函数或使用合法 BMP 夹具验证输出不含非 BMP；至少断言 `warn.txt`/brief/report 路径文本经 `safe_text`。
  - `test_review.py`：
    - 解析辅助：brief 应审段空 `（无）`、普通键、组 6 对键、非法键、缺段、重复段；报告 `## 已核对条目` 空/`（无）`/普通/多报/缺段/重复段。
    - `reconcile` 全量 8 组：构造 8 个 brief 与 8 份 `判据核对通过`/块 + 已核对清单，全过退 0；某组缺报告退 1；某组缺已核对段退 1；某组缺一个 `TC-1` 或把 `TC-1` 写成 `- TC-1` 退 1；多报一个键退 1；空应审集合（`（无）`）配空报告段退 0；组 6 对键 `TC-1|TCOV-1` 覆盖、只写 `TC-1` 或 `TCOV-1` 退 1；`TC-1` 与 `TC-10` 严格区分；`--brief ... --report ...` 单对支持复审式应审清单；只给一个参数退 2；brief 缺失/无段退 2；报告非 UTF-8 退 2；空应审集合配非空已核对退 1（多报）。
    - `aggregate-reports`：前置未全过（缺报告/缺键）退 2 且不改已有 `table-a.md`；8 组全过时：只被一组报出的条目不进表 A；被组 1 与组 4 同时报出的 `TC-1` 进表 A，列涉及组与判据、原文 `问题与依据`/`改法要点`，同 `条目` 同 `字段` 相邻；`关联条目` 原文保留；附注固定句；报告中的 `判据核对通过`、标题、`## 已核对条目` 不进未结构化段；缺少某标签的块、空 `条目`、非固定块散文/前言行原样进「未结构化解析」段并带报告绝对路径；全部无多组条目时有多组段 `（无...）` 与未结构化 `（无）`；解析失败仍退 0。
  - **入口与既有测试适配**：
    - `test_check_docs.py`：`USAGE` 增加三个子命令行，既有 `["prep-review", "x"]` 仍退 2 且含 `用法`；新增 `prep-review` 缺参数、`reconcile` 缺 `--out`、只给 `--brief`、`aggregate-reports` 多参数等退 2；`--rules` 输出含新增用法行与三个子命令退出码说明，且每个 `check_docs.USAGE` 行都出现（沿用现有断言）；原有 issue/overview/names/默认检查断言不变。
    - `test_checks_legacy.py` 中 `--rules` 相关断言保持 B1–B58/W1 与阈值不变；如新增 `_USAGE_LINES` 行导致行数断言（若有）更新为与 `USAGE` 一致。
    - 不新增插件目录下的测试材料；不改 `test_example.py`。
- **验收命令**：`python tests/test-case-design/test_prepare.py`、`python tests/test-case-design/test_review.py` 及 `tests/test-case-design/` 下除 `test_example.py` 的既有测试逐个退出码 0；对临时夹具运行 `python plugin/skills/test-case-design/scripts/check_docs.py prep-review ...` 退 0 且其 stdout 概要不含非 BMP；运行 `--rules` 退 0 且含三个子命令用法与退出码说明。
