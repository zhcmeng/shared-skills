# 实施子阶段 5-1 设计：基础模块、入口框架与编号自管子命令

本设计开头精确引用它依赖的定稿：

- `.scratch/test-case-design-json-sources/requirements.md` 的 `Status` 节、`范围内` 节「编号自管」四行、「机械检查脚本」中脚本组织与子命令契约、退出码各行、「输入与取值范围」节「编号前缀」「编号取值」「退出码」行、`改动项与改动边界` 节 `scripts/check_docs.py` 与 `scripts/tcd/`、`numbering.json`、`测试材料` 行、`怎么算做完` 节「机械检查脚本」行；
- `.scratch/test-case-design-json-sources/issues/05-numbering-self-managed.md` 的 `Answer` 节与 `追加订正` 节（发号水位、`names` 输出契约、`numbering.json` 精简与不强制复制）；
- `.scratch/test-case-design-json-sources/issues/04-mechanical-script-one-pass.md` 的 `Answer` 节「已确认的子决策」第 8 条（单入口、模块包、子命令与退出码）；
- `.scratch/test-case-design-json-sources/architecture-design.md` 的 `外部强加的约束` 节、`模块清单与职责` 节（脚本入口、loader、vocab、report、numbering 各行）、`依赖方向` 节与 `架构原则与跨阶段约束` 节；
- `.scratch/test-case-design-json-sources/high-level-design.md` 的 `适用性` 节（本层不适用，`Status: frozen`）；
- `.scratch/test-case-design-json-sources/nonfunctional-requirements.md` 的 `Status` 节（整份不适用）；
- `plugin/skills/test-case-design/references/文档模板.md` 的 `二、唯一标识符与英文名` 节、`三、测试模型规格说明（Test Model Specification.json）` 至 `九、决策依据（Decision Basis.json）` 各节顶层结构与字段表；
- 现行待改文件：`plugin/skills/test-case-design/scripts/check_docs.py`（旧入口，重写对象）、`plugin/skills/test-case-design/numbering.json`（旧配置，精简对象）。

## Intent and the why

本实施子阶段交付阶段 5 的基础层：`scripts/tcd/` 的 `loader.py`、`vocab.py`、`report.py` 基础接口，`scripts/check_docs.py` 作为唯一入口的参数解析、分派、用法与退出码骨架，`scripts/tcd/numbering.py` 的 `issue`、`overview`、`names` 三个子命令，以及精简后的 `numbering.json`。

为什么先做这一块：

1. 旧 `check_docs.py` 按六份 Markdown 文档写，编号检查还要调外部 `numbering-manager` 的 `numbering.py`；票 05 定编号收进本技能脚本直接读六个 JSON 的 `id`，且 `issue` 必须按 `max(A, B)+1` 读水位（A 为当前 JSON 的 id 与冗余编号引用，B 为 `Decision Basis.json` 全文含区间展开），不再是旧版「读 Markdown 标题/表格定义处」。
2. 后续 5-2、5-3 的全部机械检查、5-4 的备料与对账、5-5 的差异与复审都依赖同一套六个 JSON 读入与条目索引（`loader`）、同一份规则常量（`vocab`）、同一套输出与退出码（`report`）。先把这三层以及入口分派立住，后续子阶段只向 `checks/` 与功能模块追加，不重复写读盘、编号解析与错误输出。
3. `issue`/`overview`/`names` 是主控制从第 0 步起就会调用的子命令（写条目前取号、落成前算用例目录名），本子阶段交付后可独立验证。

本子阶段只交付以上基础层与编号子命令；默认检查、`--rules`、`--legacy-keyword`、`--json-report` 与审核辅助子命令分别在 5-2、5-3、5-4、5-5 交付。

## Goals, Non-Goals, Anti-Goals

### 设计范围（判据 1）

- 模块：`architecture-design.md` 的 `模块清单与职责` 节中的脚本入口、`loader`、`vocab`、`report`、`numbering` 五行；本次改动范围只含这几个模块的基础接口与编号子命令。高层设计不适用：`high-level-design.md` 的 `适用性` 节写明本层不适用（`Status: frozen`），本份不按场景步骤写，不新建、不修改高层子文档。
- 处理范围：`requirements.md` 的 `改动项与改动边界` 节 `scripts/check_docs.py` 与 `scripts/tcd/`、`numbering.json` 两行；对应 `requirements.md`「编号自管」四行与「机械检查脚本」中入口与退出码约定。
- 输入：`requirements.md` 的编号前缀、取号水位、`names` 规格、退出码约定；`issues/05-numbering-self-managed.md` 与 `issues/04-mechanical-script-one-pass.md` 的已 resolved 定稿；`文档模板.md` 第二～九节六份 JSON 顶层结构与字段名；现行旧脚本仅作行为参考与迁移对象，不作为规则来源。
- 输出：脚本基础模块 `scripts/tcd/loader.py`、`vocab.py`、`report.py`、`numbering.py` 与入口 `scripts/check_docs.py`；精简后的 `plugin/skills/test-case-design/numbering.json`；对应测试。`issue`、`overview`、`names` 可运行并符合契约。

### Goals

1. `loader` 统一读六个固定文件名 JSON，允许调用方选择六个文件缺失时按空处理还是报输入错；建立 `Entry` 列表与按条目的访问，提供条目字段路径定位（`Entry.path`）、递归取字符串、编号区间展开、当前 JSON 引用编号与 `Decision Basis.json` 文本编号的收集。
2. `vocab` 集中定义七个内建前缀、枚举、配置键等常量；后续子阶段只向它追加，机械检查与 `--rules` 最终同取这一份。
3. `report` 提供输出安全替换（非 BMP 与 U+FE0F）、统一打印与 JSON 文件写出、退出码常量；本子阶段只落这些被入口与编号实际使用的接口，`Issue`/`Report` 结构留到 5-2 引入。
4. `check_docs.py` 只做参数解析、子命令分派、用法输出与退出码映射；实现本子阶段已交付的 `issue`、`overview`、`names` 路由，未知子命令或未交付路由按用法错退 2。
5. `numbering.json` 精简为 `{"extra_series": []}` 形态，只声明项目自定义额外编号前缀系列；产出目录可选放一份同名 `numbering.json`，不强制复制；脚本读取产出目录的可选配置并与内建前缀合并。
6. `issue` 按水位只读打印建议号，支持 `--count`，不写文件、不回收空号；`overview` 打印各前缀的 A/B 水位与下一号；`names` 按 `procedures[].executor` 输出 `{tp_ref, executor, dir_name}` JSON 数组，`脚本` 给 `[]`，其余按位次与宽度规则生成目录名。

### Non-Goals

- 不做默认机械检查的任何规则（字段白名单、枚举、引用悬空、覆盖率、文本词表等归 5-2、5-3）。
- 不做 `--rules`、`--legacy-keyword`、`--json-report`、`prep-review`、`reconcile`、`diff`、`aggregate-reports`、`prep-rereview`（归 5-2～5-5）。
- 不删除 `scripts/review_prep.py`，不改 `tests/test-case-design/test_example.py` 的范本校验（归 5-5）。
- 不改 `SKILL.md`、`references/` 下任何文档、`README.md`、版本号文件（归阶段 6）；不改 `requirements.md`、`issues/` 与其它上游文档。
- 不改 `numbering-manager` 技能；不生成 Markdown 视图；不往产出目录写任何文件。

### Anti-Goals

- 在 `check_docs.py` 入口写编号算法、读 JSON 或格式化报告逻辑；在 `numbering.py` 另写一套区间展开、编号边界或 JSON 读写。
- `issue` 只扫当前 `id` 最大值而丢掉 `Decision Basis.json` 历史水位，或在删掉最大号后重发旧号；`names` 用固定两位宽度或把 `TC` 号补零；`脚本` 规程给非空目录名。
- 让 `vocab.py` 之外再出现一份前缀、枚举或阈值常量；让 `loader.py` 之外再出现一份六个文件名常量；让后续机械检查与 `--rules` 各取一份词表。
- 把 `numbering.json` 保留旧 `documents`、`define`、`checks`、`derive` 字段，或要求产出目录必须有该文件。
- 输出未经安全替换的非 BMP 字符或 U+FE0F；出现模式名或设计手法名（判据 14）；越层写检查规则、审核流程或字段口径（判据 15）。

## Constraints

### 上层约束的承接（判据 2）

| 上层约束（来源） | 本设计做法 |
|:---|:---|
| 外部强加：技能以插件形态分发，测试材料不得放进 `plugin/skills/test-case-design/` | 测试放 `tests/test-case-design/`；技能目录只放脚本、`numbering.json` 模板与参考文档 |
| 外部强加：六个 JSON 文件名固定（`Test Model Specification.json`、`Test Case Specification.json`、`Test Procedure Specification.json`、`Test Data Requirements.json`、`Test Environment Requirements.json`、`Decision Basis.json`） | `loader.py` 的六个 `FILE_*` 常量写死这六个确切文件名，不自造别名、不做大小写或后缀兼容；`SIX_FILES` 按该顺序列出，读盘、报告与材料路径均引用这组常量 |
| 外部强加：脚本输出不得出现码点大于 U+FFFF 的字符与 U+FE0F | `report.safe_text` 统一替换为 `<U+XXXX>` 记号，所有 stdout、JSON 文件写出经它处理 |
| 架构：脚本入口只做参数解析、子命令分派、用法/`--rules` 与退出码映射，不放检查或材料逻辑 | `check_docs.py` 只解析 `argv`、校验选项是否成形、调用功能模块并返回其退出码；输入/环境错误的捕获与退出码 2 由 `numbering.cmd_*` 统一处理；编号计算在 `numbering.py` |
| 架构：依赖单向，入口 → 功能模块 → `loader`/`vocab`/`report`，功能模块互不导入；架构依赖表 `loader`、`vocab`、`report` 各自依赖为无 | `check_docs.py` 导入 `numbering` 与 `report`；`numbering` 导入 `loader`、`vocab`、`report`；`loader`、`vocab`、`report` 互不导入；`loader` 不出现任何编号前缀字面量，前缀只在 `vocab` |
| 架构：`vocab` 是规则编号、词表、枚举与阈值唯一取数处 | 规则编号（后续子阶段）、前缀、枚举、`numbering.json` 配置键全部在 `vocab.py`；区间展开上限 `RANGE_SPAN_MAX = 10000` 是数据读入的解析边界（不是检查规则阈值），与六个文件名、八个来源数组名同放 `loader.py`，不在其它模块复制；`issue`/`overview` 通过 `Docs.entries(prefix)`（按 `id` 前缀匹配）与 `vocab` 前缀常量取条目 |
| 架构：所有子命令只读六个 JSON、不改产出目录；审核材料写 `--out` 传入目录 | `loader.load` 只读；`issue`/`overview` 只打印；`names --out` 只写调用方指定文件路径，不往产出目录写；`numbering.json` 只读产出目录里的可选配置 |
| 架构：退出码全局 0 成功、1 机械错或对账未过、2 用法/输入/环境错、3 仅 `prep-rereview` 降级全量转派 | `report` 定义四个常量；本子阶段成功退 0，输入/用法/环境错退 2；1 与 3 由后续子阶段使用 |
| 架构：`numbering.json` 只声明额外前缀，默认系列内置 | `vocab.py` 内建七前缀与规则；`numbering.json` 仅 `{"extra_series": [...]}`；缺省文件视为空列表 |
| 需求：`names` 直接按 `executor` 裸三值计算，宽度 `W = max(2, len(str(M)))` | `numbering.py` 严格 `==` 比较 `脚本`/`控制器`/`子代理`，不做括号剥离或 `startswith` |

### 非功能约束的详细层应对（判据 13）

`nonfunctional-requirements.md` 整份不适用（`Status` 节）。本子阶段涉及的两个数字来源如下，均照已有定稿/现行规则抄用，不自行新定：

- `names` 的补零宽度 `W = max(2, len(str(M)))`：来自 `requirements.md` `范围内` 节「编号自管」第 3 行（`names` 输出断言），照公式实现。
- 区间展开上限 `RANGE_SPAN_MAX = 10000`：沿用现行脚本 `plugin/skills/test-case-design/scripts/check_docs.py` 的 `COVER_SPAN_MAX = 10000` 与 `referenced()` 的现行区间展开行为（`requirements.md`「机械检查范围」的引用豁免行要求「区间展开与编号边界规则沿用现行」）；本层把旧常量收进 `loader.py`（数值解析的唯一使用处 `ref_numbers`）作为唯一取数处，不改数值。该常量是读入解析边界，不是检查规则阈值；`loader` 不导入 `vocab`，所以放 `loader.py`，不在 `vocab.py` 或其它模块重复定义。

无其它适用约束。

## Approaches

考虑过三种模块接口组织：

1. **入口打印输出，模块只返回数据**：模块返回列表或文本，入口负责序列化并写文件。代价是入口要处理 `--out` 与 JSON 序列化，入口不再只是分派；被否。
2. **功能模块提供命令函数 `cmd_*`，入口只解析与分派**（选用）：每个子命令一个函数，读盘、计算、按统一输出规则打印或写文件都在功能模块，返回退出码 0；输入/环境错误抛 `loader.InputError`，入口统一捕获打印并退 2。与旧脚本 `main` 分派风格一致，入口保持薄，测试可直接调 `main` 或模块函数。
3. **把编号、读盘、输出都做成类**：本子阶段只有一个调用方模块，类层次不带来复用收益；被否。

`numbering.json` schema 考虑过：

1. 沿用旧 `series` 对象数组，每个对象可带 `checks`/`define`/`derive`：Markdown 定位字段已无意义，且与「只声明额外前缀系列」冲突；被否。
2. `{"series": [{"prefix": "EXT-"}]}`：可扩展但每个系列多一层对象，当前只有前缀一个事实；被否。
3. `{"extra_series": ["EXT-"]}`（选用）：顶层仅一个键 `extra_series`（缺省时为 `[]`），值为前缀字符串数组，写法最短、校验与合并最简单；未知键、非对象、非数组、非法前缀、重复或与内建前缀冲突均按输入错退 2。

数据读入模型考虑过「每个模型形态建强类型 dataclass」与「保留原始 JSON 加通用条目索引」：选后者。6 个形态的结构检查在 5-3 才做，loader 只提供统一访问与条目索引；原始 JSON 保留可让各检查按需要定位字段路径，不因 loader 类型过窄而重复解析。

## 模块职责与依赖

```text
scripts/check_docs.py  （唯一入口：解析、分派、用法、退出码）
   ├── tcd/report.py       （退出码常量、safe_text、prefer_utf8、emit、write_json）
   └── tcd/numbering.py    （issue/overview/names 命令行为）
            ├── tcd/loader.py  （六个 JSON 读取、条目索引、引用编号解析、InputError）
            └── tcd/vocab.py   （前缀、枚举、阈值常量）
```

- `tcd/__init__.py`：空包标记，只有文档字符串，不导出符号。
- `loader.py` 不导入 `vocab`、`report` 或任何功能模块；`vocab.py` 不导入任何模块；`report.py` 不导入其它模块；`numbering.py` 只导入 `loader`、`vocab`、`report`；`check_docs.py` 只导入 `report`、`numbering`（后续子阶段再追加对应功能模块）。功能模块之间不互相导入。
- 文件结构与来源数组属于数据访问常量，放在 `loader.py`：六个文件名 `FILE_MODEL`、`FILE_CASE`、`FILE_PROC`、`FILE_DATA`、`FILE_ENV`、`FILE_DECISION`、`SIX_FILES`，八个来源数组名与所属文件（`models`、`coverage_items`、`cases`、`procedures`、`data_items`、`environment_items`、`user_decisions`、`model_decisions`）；这些常量不含编号前缀字面量。
- 七个编号前缀字符串、`EXECUTORS` 等枚举、额外系列配置键与正则放 `vocab.py`；区间展开上限 `RANGE_SPAN_MAX` 放 `loader.py`（见非功能约束一节）。`loader.Entry` 不保存前缀，只保存来源数组名；按前缀取条目由 `Docs.entries(prefix)` 用 `id.startswith(prefix)` 过滤。`loader` 不导入 `vocab`，`vocab` 不导入任何模块，`report` 不导入任何模块，三者互不导入。

### 公开接口清单（判据 3）

#### `tcd.loader`

| 接口 | 参数 | 返回 |
|:---|:---|:---|
| `InputError(message: str)` | `message`：中文错误说明，必填 | 异常对象，`str(exc)` 为 `message` |
| `Entry`（数据类/普通类） | 见数据结构 | — |
| `Docs`（数据类/普通类） | 见数据结构 | — |
| `load(root: Path, allow_missing: bool = False) -> Docs` | 见输入契约 | `Docs` |
| `iter_strings(value: Any) -> Iterator[str]` | 任意 JSON 值 | 递归产生的全部字符串值（不计键名） |
| `ref_numbers(text: str, prefix: str) -> set[int]` | 文本与带连字符前缀 | 文本中该前缀编号数字集合（含区间展开） |
| `json_reference_numbers(docs: Docs, prefix: str) -> set[int]` | 已加载文档与带连字符前缀 | 内建结构化引用（条目 id 与固定引用字段，即 `cmd_issue` 内建前缀的 A 水位）的数字集合；额外前缀的文本扫描不由本函数承担 |
| `decision_text_numbers(docs: Docs, prefix: str) -> set[int]` | 已加载文档与带连字符前缀 | `Decision Basis.json` 全部字符串值中的编号数字集合 |

常量：`RANGE_SPAN_MAX = 10000`（`ref_numbers` 的区间展开上限）。

#### `tcd.vocab`

常量：`PREFIX_TM`、`PREFIX_TCOV`、`PREFIX_TC`、`PREFIX_TP`、`PREFIX_DATA`、`PREFIX_ENV`、`PREFIX_DEC`、`BUILTIN_PREFIXES`（七前缀按上述顺序的元组）、`EXECUTORS = ("脚本", "控制器", "子代理")`、`EXTRA_SERIES_KEY = "extra_series"`、`EXTRA_PREFIX_RE = re.compile(r"^[A-Za-z][A-Za-z0-9_]*-$")`。本子阶段不提供函数；后续子阶段追加常量与 `rules_text()`。

#### `tcd.report`

| 接口 | 参数 | 返回 |
|:---|:---|:---|
| `EXIT_OK = 0`、`EXIT_ISSUES = 1`、`EXIT_USAGE = 2`、`EXIT_REROUTE = 3` | 常量 | — |
| `safe_text(text: str) -> str` | 任意字符串 | 非 BMP 与 U+FE0F 换成 `<U+XXXX>` 的字符串 |
| `prefer_utf8(stream: Any) -> None` | 标准流对象（`sys.stdout`/`sys.stderr`） | 无；终端（`isatty()` 为真）或编码已是 UTF-8 时不动；否则流有 `reconfigure` 时改设 `encoding="utf-8"`，没有（如测试里的 `StringIO`）就放过 |
| `emit(text: str) -> None` | 任意字符串 | 无；向 stdout 打印 `safe_text(text)`，若结果不以换行结尾则补一个换行 |
| `write_json(path: Path, data: Any) -> None` | 目标路径与可 JSON 序列化数据 | 无；先在目标同目录写临时文件（`tempfile.mkstemp`），写完整文本后 `os.replace` 覆盖目标（`ensure_ascii=False`、`indent=2`、末尾换行），全部内容经 `safe_text`；任一步失败删除临时文件并让 `OSError` 抛给调用方，由调用方包装为 `InputError`；目标文件不出现半成品 |

#### `tcd.numbering`

| 接口 | 参数 | 返回 |
|:---|:---|:---|
| `cmd_issue(root: Path, prefix: str, count: int) -> int` | `root` 产出目录；`prefix` 带连字符前缀；`count` 正整数 | 0；打印建议号每行一个 |
| `cmd_overview(root: Path) -> int` | `root` 产出目录 | 0；打印各前缀水位表 |
| `cmd_names(root: Path, out: Optional[Path]) -> int` | `root` 产出目录；`out` 为 `None` 时写 stdout，否则写该文件 | 0 |

#### `scripts/check_docs.py`

| 接口 | 参数 | 返回 |
|:---|:---|:---|
| `USAGE` | 常量，用法说明字符串 | — |
| `main(argv: Optional[Sequence[str]] = None) -> int` | `argv` 缺省取 `sys.argv[1:]` | 退出码 0 或 2（本子阶段） |

### 输入输出契约（判据 4）

- `root`：必须为存在的目录；不存在或不是目录时 `cmd_issue`/`cmd_overview` 经 `load` 抛 `InputError("读不到目录：<root>")`，直接退 2。
- `allow_missing`：`load` 缺省 `False`。`False` 时六个文件任一缺失抛 `InputError("缺文件：<文件名>")`；`True` 时缺失文件在 `Docs.data` 记 `{}`、`Docs.present[name] = False`，其余已存在的文件照常解析。`issue`、`overview` 用 `True`；`names` 用 `True` 但自身要求 Procedure 与 Case 两份存在；默认检查（5-2）用 `False`。
- 文件读取：文件存在但读不到或不是 UTF-8 抛 `InputError("读不了文件：<文件名>（读不到或不是 UTF-8）")`；JSON 解析失败抛 `InputError("<文件名> 不是合法 JSON：<解析器消息>")`。顶层不是 JSON 对象不算输入错：照常存入 `Docs.data`，由 5-2 的顶层类型检查报机械错；本子阶段的索引对非对象/非数组安全跳过。
- `Docs.data`：键为六个文件名，值为对应 `json.loads` 结果；`Docs.present` 键同，值为布尔。`Docs.all_entries` 为按固定顺序扫描出的 `Entry` 列表；`Docs.entries(prefix)` 返回该前缀全部条目（含重复 id，按扫描顺序）；`Docs.entries_with_id(entry_id)` 返回 id 相等的全部条目；`Docs.entry(entry_id)` 返回第一条或 `None`。`Docs.raw(file_name)` 返回 `data.get(file_name, {})`。
- `iter_strings(value)`：字符串直接产出；列表逐项递归；字典按键的插入顺序递归值（不产出键名）；其它类型跳过。`value=None` 不产出。
- `ref_numbers(text, prefix)`：`prefix` 必须含连字符。先按 `re.escape(prefix) + r"(\d+)"` 收集所有数字；再按 `re.escape(prefix) + r"(\d+)\s*(?:至|[～~])\s*" + re.escape(prefix) + r"(\d+)"` 找区间，若 `a <= b` 且 `b - a <= RANGE_SPAN_MAX` 则把 `a..b` 全部加入；区间写反或超上限只保留单点正则抓到的端点。`TC-5` 在 `TC-50` 中按完整数字捕获为 50，不产生 5。
- `json_reference_numbers(docs, prefix)`：收集 `Docs.entries(prefix)` 的 `id` 与全部结构化引用位置里的字符串值，保留严格匹配 `^<prefix>(\d+)$` 的值取数字。结构化引用位置固定为：`coverage_items[].trace_refs[].tm_ref`、`coverage_items[].trace_refs[].element_ids[]`、`model_trace[].tm_refs[]`、`coverage_map[].tcov`、`coverage_map[].tc_refs[]`、`cases[].data_refs[]`、`cases[].env_refs[]`、`cases[].pre_tc_refs[]`、`procedures[].ordered_tc_refs[]`、`procedures[].pre_tp_refs[]`、`procedures[].data_refs[]`、`procedures[].env_refs[]`。这些位置里的非前缀元素标识（如 `R1`、状态名）不会匹配前缀正则，自然被忽略。字段值形态不符（非数组/非字符串/非对象）时跳过该值，不抛错。`loader` 里不写任何具体前缀字面量，只使用传入的 `prefix` 参数。该函数只按固定结构化位置扫描，不区分内建与额外前缀；本子阶段仅内建前缀调用它。额外前缀的 A 水位由 `numbering` 内部函数扫描除 `Decision Basis.json` 外五份 JSON 的全部字符串值得到（用 `loader.ref_numbers` 与 `loader.iter_strings`），不走本函数。
- `decision_text_numbers(docs, prefix)`：对 `Docs.raw(FILE_DECISION)` 的全部字符串值逐个 `ref_numbers(s, prefix)` 取并集；顶层缺失或结构异常时返回空集。
- `cmd_issue(root, prefix, count)`：`count` 必须为 `int` 且 `>= 1`，否则按输入错误打印 `--count 必须是正整数` 并返回 2（入口省略 `--count` 时传 1）；`prefix` 必须逐字等于内建前缀或产出目录可选 `numbering.json` 声明的额外前缀（均带结尾 `-`），否则打印 `不认识的编号前缀：<prefix>（可用：...）` 返回 2；若 `prefix + "-"` 是可用前缀，错误信息补一句「是不是漏了结尾的 -？」。输出：按有效水位加 1 起连续 `count` 个编号，每行一个（如 `TC-5`）。输出经 `emit`；输入/环境错误经 `emit` 打印原因并返回 2。
- `cmd_overview(root)`：输出文本包含根目录绝对路径、表头 `| 前缀 | A 水位 | B 水位 | 下一号 |` 与内建前缀在前、额外前缀在后的行；`A 水位` 显示 `max(json_reference_numbers)` 的数字或 `0`（额外前缀按其文本 A 水位）；`B 水位` 显示 `max(decision_text_numbers)` 的数字或 `0`，`DEC-` 行显示 `-`（DEC 不以 B 定水位）；`下一号` 按 `cmd_issue` 同规则算出。全部经 `emit`；输入/环境错误同 `cmd_issue` 返回 2。
- `cmd_names(root, out)`：`out` 为 `None` 时 stdout 输出 JSON 文本，否则写到 `out`（不向 stdout 输出）；输入/环境错误经 `emit` 打印原因并返回 2。输出 JSON 为数组，**按 `procedures` 数组的原有顺序每 TP 一项**；每项固定三键：`tp_ref`（原 `procedures[].id` 字符串原样，如 `TP-1` 或原始写法）、`executor`（三值裸值之一）、`dir_name`（字符串数组）。
- `safe_text`：码点 `> 0xFFFF` 或 `== 0xFE0F` 的字符替换为 `<U+XXXX>`（至少 4 位大写十六进制），其它保持不变。
- `prefer_utf8`：在 `check_docs.main` 解析参数之前对 `sys.stdout`、`sys.stderr` 各调用一次，沿用旧入口 `prefer_utf8` 的行为：非终端且编码不是 UTF-8、且有 `reconfigure` 时改设 `encoding="utf-8"`；终端不动，无法 `reconfigure` 的流放过。
- `write_json`：先在目标同目录建临时文件写入完整文本，`os.replace` 到目标；写或替换失败时删除临时文件并抛出底层 `OSError`，不捕获、不包装，目标路径不留下半截文件；`numbering` 捕获后抛 `InputError("写不了文件：<path>（<原因>）")`。

### 错误表达（判据 5）

- 模块层（`loader`）统一用 `loader.InputError` 表示用法/输入/环境错误，`str(exc)` 为直接可读的中文说明；不返回错误码元组，不调用 `sys.exit`。
- `numbering` 的三个公开命令函数 `cmd_issue`/`cmd_overview`/`cmd_names` 各自在最外层捕获 `loader.InputError`（含其内部包装的 `OSError`）：`report.emit(str(exc))` 后返回 `report.EXIT_USAGE`（2）；不向入口抛 `InputError`。因此入口不需要导入 `loader`。
- 参数解析阶段的错误（未知子命令、未知选项、缺少必需位置参数、`--count` 后没有整数、`--out` 后没有路径）由 `check_docs.py` 打印 `USAGE` 或一行错误说明并返回 2，不调用功能模块。
- 文件系统错误（目录不存在、文件读不到、写不了 `--out`）在 `loader`/`numbering` 内包装成 `InputError`，由上述命令函数捕获；不吞掉其它编程错误（未捕获异常不属于本设计映射范围）。
- JSON 解析失败归输入错退 2，不当作空文档放行（`allow_missing=True` 仅对「文件不存在」生效，对「存在但坏了」仍抛错）。

### 并发安全（判据 6）

否。全部接口由入口在单进程内顺序调用，调用方需串行调用；模块不持有跨调用的共享可变状态，`Docs` 每次调用新建。

### 接口宽度（判据 7）

本子阶段新增公开函数与方法及参数个数：`load(root, allow_missing=False)` 2；`iter_strings(value)` 1；`ref_numbers(text, prefix)` 2；`json_reference_numbers(docs, prefix)` 2；`decision_text_numbers(docs, prefix)` 2；`Docs.entries(prefix)` 1；`Docs.entries_with_id(entry_id)` 1；`Docs.entry(entry_id)` 1；`Docs.raw(file_name)` 1；`safe_text(text)` 1；`prefer_utf8(stream)` 1；`emit(text)` 1；`write_json(path, data)` 2；`cmd_issue(root, prefix, count)` 3；`cmd_overview(root)` 1；`cmd_names(root, out)` 2；`main(argv=None)` 1。均不超过 4 个参数。公开签名中的万能类型只有 `Any`：`iter_strings(value: Any)`、`prefer_utf8(stream: Any)`、`write_json(path: Path, data: Any)`、`Docs.raw(file_name) -> Any`，以及 `Docs.data`/`Entry.raw` 承载 `json.loads` 的任意 JSON 值；`prefer_utf8` 接受任意标准流（可能是 `TextIOWrapper` 或不支持 `reconfigure` 的测试替身）；JSON 文本的类型由文件内容决定（`Docs.raw` 返回的可能是对象、数组或标量，调用方需按具体字段继续校验），调用方无法在签名里收窄到固定类型，确有必要，检查方再按字段名访问。

## 数据结构（判据 8）

### `Entry`

| 字段 | 类型 | 可选 | 说明 |
|:---|:---|:---|:---|
| `id` | `str` | 否 | 条目对象里的 `id` 值；非字符串的条目不建 `Entry` |
| `array` | `str` | 否 | 所属来源数组名（如 `cases`、`user_decisions`、`model_decisions`） |
| `file` | `str` | 否 | 六个文件名之一 |
| `path` | `str` | 否 | 该条目在文件内的字段路径，如 `models[2]`、`user_decisions[0]` |
| `raw` | `Any` | 否 | 该条目的原始 JSON 对象（字典）；创建后不修改 |

创建后可否修改：创建后不改；仅作为读取视图。

### `Docs`

| 字段/方法 | 类型 | 说明 |
|:---|:---|:---|
| `root` | `Path` | 产出目录 |
| `data` | `dict[str, Any]` | 文件名 → `json.loads` 结果；缺失且允许缺失时为 `{}` |
| `present` | `dict[str, bool]` | 文件名 → 文件是否存在 |
| `all_entries` | `list[Entry]` | 扫描顺序的条目列表 |
| `entries(prefix)` | `list[Entry]` | 按 `Entry.id.startswith(prefix)` 过滤，保留重复与文件扫描顺序 |
| `entries_with_id(entry_id)` | `list[Entry]` | 全部 id 相等条目 |
| `entry(entry_id)` | `Optional[Entry]` | 第一条或 `None` |
| `raw(file_name)` | `Any` | `data.get(file_name, {})` |

字段数量：`Docs` 四个存储字段加四个方法，不超过 15。创建后 `data`、`present` 不再增删；调用方只读。

### 条目来源扫描顺序

`loader` 按以下固定顺序扫描八个来源数组，构造 `Entry`：`Test Model Specification.json` 的 `models`；`Test Case Specification.json` 的 `coverage_items`、`cases`；`Test Procedure Specification.json` 的 `procedures`；`Test Data Requirements.json` 的 `data_items`；`Test Environment Requirements.json` 的 `environment_items`；`Decision Basis.json` 的 `user_decisions`、`model_decisions`。每个数组必须是列表才扫描；元素必须是字典且 `id` 是 `str` 才建条目；否则跳过该元素（结构错误由 5-2/5-3 报机械错）。`Entry.path` 形如 `<数组名>[<下标>]`；`Entry.array` 为数组名。`Docs.entries(prefix)` 只按 `id` 前缀匹配，不按来源数组判断前缀。

### `numbering.json` 配置

- 文件位置：技能目录的 `plugin/skills/test-case-design/numbering.json` 是模板，内容固定 `{"extra_series": []}`；产出目录可选放一份同名文件，脚本运行时只读产出目录那一份（存在才读），不读技能目录模板。
- 序列化：UTF-8 JSON 对象；允许的唯一键 `extra_series` 可省略（缺省 `[]`），值为字符串数组；未知键、非对象、非数组、元素非字符串均输入错。无版本字段：`version` 等未声明键按未知键拒绝，不做旧版本兼容（旧 schema 的 `documents`/`series` 文件按未知键报错退 2）；无时间、金额字段。
- 元素约束：匹配 `EXTRA_PREFIX_RE`（首字符 ASCII 字母，随后字母/数字/下划线，以 `-` 结尾），不得等于内建前缀，数组内不得重复。
- 缺省：产出目录无 `numbering.json` 时额外前缀为空列表；内容为 `{}` 视为合法空配置；有文件但解析失败或校验不通过按输入错退 2。

### `names` 输出 JSON

顶层数组，每项对象三键 `tp_ref`、`executor`、`dir_name`（字段顺序固定，序列化时保持此顺序）；`executor` 只出现 `脚本`/`控制器`/`子代理` 裸值；`dir_name` 为字符串数组。输出文本 UTF-8，`indent=2`，末尾换行。无版本字段，消费者按当前三键结构读取；无时间、金额字段。

## 处理逻辑与判断顺序（判据 10）

### `loader.load`

1. 检查 `root` 是否存在且为目录；否则抛 `InputError("读不到目录：<root>")`。
2. 按 `SIX_FILES` 固定顺序逐个处理：取路径 `root / name`；不存在时若 `allow_missing` 为真记 `data[name] = {}`、`present[name] = False` 并继续，否则抛 `InputError("缺文件：<name>")`。
3. 存在时按 UTF-8 读取（`Path.read_text(encoding="utf-8")`）；读异常抛 `InputError("读不了文件：<name>（读不到或不是 UTF-8）")`。
4. `json.loads` 解析；失败抛 `InputError("<name> 不是合法 JSON：<解析器消息>")`；成功记 `data[name]`、`present[name] = True`。
5. 按「条目来源扫描顺序」遍历八个来源：取 `data[file]`，若为字典取对应数组；若为列表，逐下标取元素；元素为字典且 `id` 为字符串时追加 `Entry(id, array, file, f"{array}[{i}]", item)`。
6. 返回 `Docs`。全程不写盘、不改输入对象。

### `cmd_issue` 与水位算法

1. 校验 `count`：不是整数或 `< 1` 抛 `InputError("--count 必须是正整数")`。
2. `load(root, allow_missing=True)`；读产出目录可选 `numbering.json`（见配置校验），得到额外前缀列表。
3. 校验 `prefix` 属于 `BUILTIN_PREFIXES` 或额外前缀；否则抛 `InputError("不认识的编号前缀：<prefix>（可用：<逗号分隔>）")`。校验顺序为：先允许集合，再计算；错误时不打印任何编号。
4. 计算水位：
   - `prefix == "DEC-"`：`effective = max(json_reference_numbers(docs, "DEC-"), default=0)`（即两数组条目 id 最大数字）；忽略 B。
   - 其它内建前缀：`a = max(json_reference_numbers(docs, prefix), default=0)`；`b = max(decision_text_numbers(docs, prefix), default=0)`；`effective = max(a, b)`。
   - 额外前缀：`a = max(对所有非 `Decision Basis.json` 的字符串值取 ref_numbers(prefix))`；`b = max(decision_text_numbers(docs, prefix), default=0)`；`effective = max(a, b)`。
5. 生成 `effective + 1` 至 `effective + count` 的编号字符串 `f"{prefix}{n}"`；逐个 `report.emit`。
6. 返回 0。不写任何文件、不修改 `Docs`。

删除条目留下的空号不回收由算法自然保证：历史编号保留在其余引用或 `Decision Basis.json` 文本中则 B/A 水位不降；即使历史痕迹全无，水位也只由当前最大号决定，不重发已删除最大号以外的号；本算法与票 05 追加订正第 1 条一致。

### `cmd_overview`

1. `load(root, allow_missing=True)`；读额外前缀配置（校验失败退 2）。
2. 输出根目录绝对路径行（`root.resolve()`）。
3. 输出表头两行：`| 前缀 | A 水位 | B 水位 | 下一号 |` 与分隔行 `|:---|:---|:---|:---|`。
4. 对 `BUILTIN_PREFIXES` 后接额外前缀逐行输出：A 按 `cmd_issue` 第 4 步同规则取 `a`（数字或 0）；B 对非 `DEC-` 取 `b`（数字或 0），`DEC-` 输出 `-`；下一号为 `effective + 1` 的编号字符串。数字与字符串经 `report.emit` 输出。
5. 返回 0；不写盘。

### `cmd_names`

`cmd_names` 在函数最外层捕获 `InputError` 与 `OSError`，按错误表达一节的规则打印并返回 2；下列 1～7 步为正常路径与校验条件。

1. `docs = load(root, allow_missing=True)`；若 `docs.present[FILE_PROC]` 为假抛 `InputError("缺文件：Test Procedure Specification.json")`；若 `docs.present[FILE_CASE]` 为假抛 `InputError("缺文件：Test Case Specification.json")`。
2. 取 `procedures = docs.raw(FILE_PROC).get("procedures")`，必须是列表且每项为字典；否则抛 `InputError("Test Procedure Specification.json 的 procedures 结构不对")`。取 `cases = docs.raw(FILE_CASE).get("cases")`，必须是列表；否则抛 `InputError("Test Case Specification.json 的 cases 结构不对")`。
3. 建用例表：遍历 `cases`，每项须为字典且 `id` 严格匹配 `^TC-([1-9]\d*)$`、`english_name` 为非空字符串；不满足抛 `InputError("用例 <id 或缺省位置> 缺合法 id 或 english_name")`（`TC-01`、`TC-0` 按不合法处理）；数字号重复也抛 `InputError("用例编号重复：<id>")`。记录数字号 `tc_num = int(数字)` 与 `english_name` 原样。
4. 逐条校验规程并收集：每项须有 `id` 严格匹配 `^TP-([1-9]\d*)$`、`executor` 在 `EXECUTORS`（`==` 全等）、`ordered_tc_refs` 为字符串列表；不满足抛 `InputError("<TP 标识或缺省位置> 的 id、executor 或 ordered_tc_refs 不合法")`；对每个引用项须匹配 `^TC-([1-9]\d*)$` 且数字号在用例表中，否则抛 `InputError("<TP> 引用了未定义用例：<引用值>")`；TP 数字号重复抛 `InputError("规程编号重复：<id>")`。
5. 计算 `M = max(所有 TP 数字号, 所有 len(ordered_tc_refs), default=0)`；`W = max(2, len(str(M)))`。
6. 按 `procedures` 数组原有顺序逐项生成输出项（不重排）：
   - `tp_ref` 取原 `id` 字符串原样（如 `TP-1`）；
   - `executor` 原字符串；
   - 若 `executor == "脚本"`：`dir_name = []`；
   - 否则对第 `pos`（从 1 起）个引用 `tc`：`f"tp{tp_num:0{W}d}-{pos:0{W}d}-TC-{tc_num}-{english_name}"`，`tc_num` 不补零，`english_name` 用原样（形制不归 `names` 校验）。
7. `out is None` 时用 `json.dumps(items, ensure_ascii=False, indent=2) + "\n"` 生成文本并 `report.emit` 到 stdout；否则调用 `report.write_json(out, items)`（临时文件成功后替换，失败清理临时文件、不留下半成品目标）；写失败捕获 `OSError` 抛 `InputError("写不了文件：<out>（<原因>）")`。
8. 返回 0。

### `check_docs.py` 入口分派

1. `main(argv=None)`：在解析参数前先对 `sys.stdout`、`sys.stderr` 调 `report.prefer_utf8`（重定向输出按 UTF-8 编码，避免 Windows 中文环境管道乱码与非 GBK 字符抛异常）；缺省 `argv = sys.argv[1:]`；空参数打印 `USAGE` 返回 `EXIT_USAGE`。
2. 读首个参数：
   - `"issue"`：解析 `issue <产出目录> <前缀> [--count <n>]`；位置参数恰好两个；可选 `--count` 后必须跟可转 `int` 的值且只能出现一次，省略时 `count = 1`；其它选项或多余位置参数按用法错返回 2（打印 `USAGE` 与一行说明）。调用 `numbering.cmd_issue(root, prefix, count)`。
   - `"overview"`：解析 `overview <产出目录>`；恰好一个位置参数、无选项；否则用法错 2；调用 `numbering.cmd_overview(root)`。
   - `"names"`：解析 `names <产出目录> [--out <文件>]`；一个位置参数；`--out` 后必须跟路径且至多一次；否则用法错 2；调用 `numbering.cmd_names(root, out)`。
   - 其它值（含后续子阶段才实现的 `--rules`、默认检查路径、`prep-review` 等）：本子阶段按用法错打印 `USAGE` 返回 2；后续子阶段在此分派表登记。
3. 路径参数：产出目录转为 `Path`；`--out` 转为 `Path`（相对路径按当前工作目录解析，不相对产出目录）。
4. 调用功能模块并直接返回其退出码；入口不导入 `loader`、不捕获 `loader.InputError`（`numbering.cmd_*` 已在内部处理输入/环境错误并返回 2）。
5. `USAGE` 写明本子阶段已交付子命令的用法与退出码：成功 0、用法/输入/环境错 2；并写明完整命令将在后续子命令交付后列入。所有 `USAGE` 与错误输出经 `report.emit`（`safe_text`）。

## 错误处理（判据 11）

| 来源 | 怎么发现 | 怎么处理 | 状态 |
|:---|:---|:---|:---|
| 输入不合法：目录不存在、六份缺文件（严格模式）、文件不可读或非 UTF-8、JSON 解析失败、`numbering.json` 结构非法、未知前缀、`--count` 非正整数、`names` 的 procedures/cases 结构或引用不合法 | `loader.load`、可选配置校验、`numbering` 参数与结构校验显式 `raise loader.InputError(...)` | `numbering.cmd_*` 最外层捕获后经 `report.emit` 打印原因，返回 2；不输出部分结果 | 无状态变更；不写文件 |
| 环境失败：`--out` 写文件失败 | `report.write_json` 写临时文件或 `os.replace` 抛 `OSError`，`numbering` 包装为 `InputError("写不了文件：...")`；临时文件在失败分支删除 | `cmd_names` 捕获后同上返回 2；stdout 无 JSON 输出（数据全部生成后再写）；目标 `--out` 不产生半截文件，原文件若存在保持原样 | 不修改产出目录 |
| 依赖失败、超时 | 本子阶段不调用外部程序，无此类错误 | 无 | 无 |
| 内部不变量破坏 | 编程错误不作业务映射，让异常暴露 | 不在本设计处理 | 无 |
| 用法错：未知子命令、未知选项、缺位置参数、选项值不是整数/缺失 | 入口解析 `argv` 时直接判断 | 打印 `USAGE`（或一行说明），返回 2；不调用功能模块 | 无 |

所有错误输出本身经 `report.emit`/`safe_text`，不回显非 BMP 字符。

## 状态与转换（判据 9）

无。本子阶段不引入需要记住的状态或状态迁移：每次命令独立读盘、计算、输出后结束；`Docs` 是单次调用的只读快照，不跨调用保存。产出目录与六个 JSON 不被修改。

## 模块内部抽象（判据 12）

| 抽象 | 当前使用者 | 数量 | 保留/删除与理由 |
|:---|:---|:---|:---|
| `loader.Entry`/`Docs`/`load` 条目索引 | `numbering.cmd_issue`、`cmd_overview`、`cmd_names` | 1 个模块（3 个入口） | 保留：当前即被三个入口共用，统一六份读入、缺失策略与条目来源扫描；避免编号模块自己解析 JSON 与路径 |
| `report.safe_text` | `check_docs.main`、`numbering.cmd_issue`、`cmd_overview`、`cmd_names`、`report.emit`/`write_json` | 多个入口 | 保留：输出安全替换只有一份实现，入口与编号共用 |
| `report.prefer_utf8` | `check_docs.main` | 1 个入口 | 保留：标准输出与错误输出按 UTF-8 编码的唯一实现，沿用旧入口行为，入口在解析参数前各调一次；后续子命令共用同一入口 |
| `report.emit`、`report.write_json` | `check_docs.main`、`numbering` 三个命令 | 多个入口 | 保留：统一标准输出与 JSON 文件写出格式及编码/转义，入口与编号共用 |
| `loader.ref_numbers`/`json_reference_numbers`/`decision_text_numbers` | `numbering`（`cmd_issue`、`cmd_overview`） | 1 个模块 | 保留：区间展开、边界与 A/B 水位的唯一解析实现；当前消除 `issue`/`overview` 各自实现水位计算的重复，后续 5-2 的文本引用检查将复用同一解析，不在本子阶段另建预留接口 |
| `loader.iter_strings` | `numbering`（额外前缀 A 水位扫描） | 1 个模块 | 保留：递归取 JSON 字符串值的唯一实现，当前供额外前缀水位扫描使用，避免在 `numbering` 内再写一份递归遍历 |
| `vocab` 前缀/枚举/配置键常量 | `numbering`（`cmd_issue`、`cmd_overview`、`cmd_names` 三个命令入口） | 1 个模块 | 保留：编号前缀、执行器枚举、配置键的唯一取数处，三个命令入口共用；后续子阶段继续向同一模块追加规则常量 |
| `numbering.json` 的 `extra_series` 配置项 | `numbering` 读取后供 `issue`/`overview` 使用 | 1 个调用方 | 保留：项目自定义额外前缀系列的唯一扩展点，当前即被两个子命令消费 |

下划线私有辅助函数不登记。

## 只写意图与层级分界（判据 14、15）

- 本设计没有以模式名或设计手法名代替说明的内容；未出现策略模式、工厂方法、观察者、缓存、惰性求值等名称。
- 不写函数体、不写测试代码；字段类型、参数范围、判断顺序与错误处理写到详细层要求为止。
- 不改模块边界、依赖方向或对外入口；不补需求、不改字段口径；发现需求缺口时停下回需求环节，不在文档侧自行补写。
- 文档中引用的需求、票与架构位置均写到具体节/行名，不写「同前」「见前文」。

## 测试与验收要点

- 本子阶段测试放 `tests/test-case-design/`，覆盖：`loader` 严格/允许缺失读入、坏 JSON 与缺文件错误、条目索引与重复 id 保留、`ref_numbers` 区间展开/反向/超上限/`TC-5` 与 `TC-50` 边界、A/B 水位取值（`json_reference_numbers` 只扫结构化位置，额外前缀扫五份文本）；`numbering.json` 新 schema 校验（`{}` 合法、未知键/非法前缀/重复退 2）与额外前缀；`issue` 连续发号、`--count` 默认 1 与自定义、删最大号后 B 水位保留、DEC 连号、额外前缀、不带连字符前缀报错与提示、非法 count 退 2；`overview` 输出 A/B 水位与 DEC 行；`names` 按 `procedures` 顺序输出、`tp_ref` 原样、`脚本` 空数组、位次、补零宽度 `W`、同一 TC 在多 TP 各自命名、`--out` 写文件、前导零/结构错误退 2；入口分派与用法错退 2。旧 `.md` 入口测试中依赖 `check_docs.DOCS`/旧编号配置的部分随本子阶段替换。
- 验收命令：`python tests/test-case-design/test_*.py`（本子阶段新增/替换的测试通过）；不运行依赖旧 `.md` 结构的 `test_example.py` 全量校验（5-5 同步）。
