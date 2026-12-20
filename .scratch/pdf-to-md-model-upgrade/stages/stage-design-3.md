# 阶段 3 详细设计：模型升级、删除财报模式与文档测试同步

本设计依赖全局设计：[architecture-design.md](../architecture-design.md)（本层不适用，`Status: frozen`）、[high-level-design.md](../high-level-design.md)（本层不适用，`Status: frozen`）。需求依据：[requirements.md](../requirements.md)、[nonfunctional-requirements.md](../nonfunctional-requirements.md)（`Status: ready`）。

## 意图与为什么

`pdf-to-md` 技能要把默认模型从 `PaddleOCR-VL-1.6` 升级到 `PaddleOCR-VL-1.8`，并按文档类型选模型：财报类用 `PaddleOCR-VL-1.8`，研报类用 `PP-StructureV3`；同时把财报单页模式（逐页切分、逐页提交、跨页表格合并）整个删掉。wayfinder 的六张票已把要做的决定定完：

- 「1.8 可用、V4 不可用」（01）：`PaddleOCR-VL-1.8` 实测可用；`PP-StructureV4` 被服务拒绝，不写进文档。
- 「新旧输出对比」（02）：普通模式 1.8 不比 1.6 差；研报上 `PP-StructureV3` 保留的图表文字更多，但不稳定。
- 「保留 `PP-StructureV3`」（03）：`PP-StructureV3` 仍可用，保留。
- 「删除财报模式」（04）：财报单页模式整体删除，不留；`--source-type`、`--page-jobs`、`--with pypdf` 与 pypdf 依赖、`FINANCIAL_MODEL`、`FINANCIAL_OPTIONAL_PAYLOAD`、跨页表格合并、SKILL.md 的财报章节、测试里的财报测试都删；普通模式行为不变。
- 「按文档类型选模型，失败换 KEY 重试」（05）：新增 `--doc-type {research,financial}`（默认 `financial`）；`--model` 保留作显式覆盖；提交被拒 5xx、请求超时、网络异常、服务端判任务失败（轮询到 `failed`）换 KEY 重试，每个 KEY 试 3 次，间隔固定 5 秒；所有 KEY 试完仍失败则这份报错、其余继续、最后汇总；失败不改用另一个模型；轮询、取结果、取图三个阶段不换 KEY，保持现有规则。
- 「文档与测试的同步范围」（06）：SKILL.md 的相关章节、技能 README、测试逐字断言、`doctor.py` 的 api 体检命令行、插件版本号。

现有代码里，`convert.py` 的 `_submit_with_pool` 已经会在额度用完、KEY 失效、限流、裸 429 时按规则换 KEY；新加的「可重试失败」也在这个位置处理，并替换掉提交阶段原有的同 KEY 网络重试（2 秒、4 秒后各重试一次）：05 号票把超时、网络异常列入换 KEY 重试，保留那层同 KEY 重试会先等 6 秒再换 KEY，和「间隔固定 5 秒」冲突。

## 目标与非目标

### 设计范围（判据 1）

本次设计的是 `plugin/skills/pdf-to-md/scripts/` 里「选模型、提交任务、轮询、失败重试」这几段处理，以及删除财报单页模式牵动的解析与文档、测试同步。涉及的文件与处理：

- `convert.py`：命令行参数（`parse_args`）、单份文档的转换编排（`convert_one` 的 api 分支）、批量运行与失败汇总（`run`、`run_web`、`main`）、提交加轮询的换 KEY 重试（新函数 `_submit_and_poll`，替换 `_submit_with_pool`）。
- `aistudio.py`：模型名常量（`DOC_TYPE_MODELS`、`DEFAULT_MODEL`）、提交（`submit`）与轮询（`poll`）的错误表达、KEY 池（`TokenPool`）的两个小扩展。
- `markdown.py`：删除跨页表格合并与只服务它的版面几何解析。
- `doctor.py`：api 体检命令行去掉 `--with pypdf`。
- `SKILL.md`、`README.md`、`tests/pdf-to-md/test_pdf_to_md.py`、两处插件版本号。

`high-level-design.md` 判本层不适用，没有高层设计里的场景或步骤编号可以引用。本设计的输入、正常结果与异常结果都取自 `requirements.md` 与 `nonfunctional-requirements.md`，不新增也不收窄。

### 目标

1. 不传 `--model` 时按 `--doc-type` 选模型：`financial`（默认）用 `PaddleOCR-VL-1.8`，`research` 用 `PP-StructureV3`；传了 `--model` 就用它，不看 `--doc-type`；模型名写死带版本号。
2. 提交被拒 5xx（500、502、503、504 等）、提交时超时或网络异常、轮询到任务 `failed` 时换 KEY 重试：每个 KEY 连续最多试 3 次（含第一次提交），每次失败后等 5 秒；所有 KEY 试完仍失败就报错这份文档、其余文档继续，最后汇总；失败不改用另一个模型。
3. 额度用完、KEY 失效、限流、裸 429、轮询与取结果与取图的瞬断保持现有规则；轮询、取结果、取图三个阶段不换 KEY。
4. 删除财报单页模式：`--source-type`、`--page-jobs`、pypdf 依赖与 `--with pypdf`、切单页与逐页提交与单页重试、跨页表格合并、`FINANCIAL_MODEL`、`FINANCIAL_OPTIONAL_PAYLOAD`、相关文档与测试。跨页表格合并只服务财报模式，只服务它的版面几何解析（`_page_geometry`、`Page` 的 `blocks`/`page_size`/`tables` 三个字段、`parsed/*.jsonl` 里的 `blocks`/`page_size`）一起删。
5. 普通模式行为不变：整本提交、三个开关（`OPTIONAL_PAYLOAD`）、跨页表格断开、输出 Markdown 与图片的形态不变。
6. 文档、README、doctor 命令行、测试与插件版本号按 06 号票同步。
7. `1.8` 新增的参数（`useLayoutDeform`、`layoutSplitFormula`、`mergeLayoutBlocks` 等）一个都不用。

### 非目标

- 不做旧模型名兼容，不保留 `PaddleOCR-VL-1.6`。
- 不改 `scripts/aistudio_web.py`，不核对它是否随升级失效。
- 不改 `docs/superpowers/` 下的历史设计、计划文档与仓库根 `README.md`。
- 不按文档内容自动判断文档类型（不做自动路由）。
- 不重构 `convert_one` 的参数表，不改其它脚本接口。
- 不改 `--jobs`、`--debug`、`--force`、`--output` 的语义与默认值。

## 约束

### 上层约束的承接（判据 2）

`architecture-design.md` 与 `high-level-design.md` 的 `Status` 都是 `frozen`，两份都判本层不适用（本次改的是 `pdf-to-md` 技能内的脚本、文档与测试，不改系统边界、模块划分、依赖方向、变化范围、技术与部署约束，也没有跨组件数据流、通信协议或持久化与事务边界）。因此没有与本模块有关的模块边界、依赖方向、跨组件数据流、通信协议、数据库结构、技术选型与部署形态约束需要承接；本设计不改其中任何一条。

### 非功能约束的详细层应对（判据 13）

逐条对应 `nonfunctional-requirements.md` 的约束：

| 约束 | 本层的做法 |
|:---|:---|
| 文件并发数：由 `--jobs` 控制，默认 4 | 不动 `parse_args` 的 `--jobs` 与 `run` 的 `ThreadPoolExecutor(max_workers=args.jobs)`；删除 `--page-jobs` 与页级并发。 |
| 外部调用超时：提交解析任务与取结果 900 秒；提交网址任务、轮询、取图 60 秒 | 沿用 `UPLOAD_TIMEOUT = 900.0` 与 `SMALL_TIMEOUT = 60.0`，不改数值；提交改成单次请求后仍用这两个值（网址提交 60 秒、本地文件上传 900 秒）；取结果 900 秒，轮询与取图 60 秒。 |
| 超时后的处理：超时必须按失败换 KEY 重试，每个 KEY 3 次、间隔固定 5 秒，所有 KEY 试完仍失败必须报错这份文档、其余继续、最后汇总 | `_submit_and_poll` 的可重试失败处理（见「处理逻辑与错误」）；每份文档只抛一次异常给 `run` 的捕获表，`run` 已有的「这份报错、其余继续、最后汇总」照用。数值用 `KEY_RETRY_ATTEMPTS = 3`、`KEY_RETRY_DELAY = 5.0` 两个常量。 |
| 必须换 KEY 重试的失败：提交被拒 5xx（500、502、503、504）、请求超时、网络异常、服务端判任务失败（轮询到 `failed`） | `_submit_and_poll` 把提交的 5xx 拒绝（`SubmitRejected` 且 `classify_rejection` 为 `REJECTION_OTHER`、状态码 500–599）、提交抛出的 `NetworkError`（超时与连不上都走它）、`poll` 抛出的 `TaskFailed` 记为一次可重试失败。 |
| 其它失败的现有规则：12001 换下一个 KEY；12002 提交时冷却换 KEY、轮询时同 KEY 等 5 秒最多 3 次；401/403 换下一个 KEY；裸 429 等 5 秒同 KEY 重试一次再按 `code` 决定；所有 KEY 试完仍失败报错；参数错误直接报错 | 额度、失效、限流、裸 429 的处理顺序原样搬进 `_submit_and_poll`；`TokenPool.retire` 改为按 KEY 值划掉同值的未划掉位置，并发下持有本地 KEY 的线程也能把额度用完或失效的 KEY 划掉；`poll` 内的限流重试与 KEY 失效判断不动；argparse 的参数错误照旧退出（退出码 2），删掉的 `--source-type`、`--page-jobs` 不再被接受。 |
| 失败不换模型 | `_submit_and_poll` 每次重试都用同一个 `model` 参数提交，函数里没有别的模型名。 |
| 轮询、取结果、取图阶段：不得换 KEY；轮询被限流同 KEY 等 5 秒最多 3 次（成功一次计数清零）；轮询与取结果的瞬断同 KEY 重试 3 次；取图重试 2 次、间隔 1 秒 | `aistudio.poll` 只把状态 `failed` 改抛 `TaskFailed`，其限流重试与 `_retry` 不动；`fetch_jsonl` 与 `fetch_image` 不动；`_submit_and_poll` 只对 `poll` 的 `TaskFailed` 做重试，`poll` 的 `SubmitRejected`、其它 `JobFailed`、`NetworkError` 原样抛出。 |
| 重试的副作用：换 KEY 重试必须重新提交整份文档；同一份文档只落一份输出；已转过的文件必须跳过，除非 `--force` | 每次重试都重新调 `aistudio.submit`（整份文档）；落盘只在 `_finish_document` 成功时做一次；`already_done` 与跳过逻辑不动。 |
| 中断后的状态：不保存跨运行进度；重跑时已转过的跳过、未转的重新转换 | 不新增任何落盘状态；沿用 `already_done`。 |

`nonfunctional-requirements.md` 的「数据规模」「性能上限」「资源边界」判不适用，本层没有对应约束要满足。

### 其它约束

- 用户 2026-12-20 的三项确认：换 KEY 重试按「连续」——同一个 KEY 连续试 3 次（每次失败等 5 秒）再换下一个 KEY；「每个 KEY 试 3 次」含第一次提交；重试逻辑放在 `convert.py` 的提交加轮询层，提交阶段原有的同 KEY 网络重试去掉。
- 语言判据：`shared-skills:language-idioms` 当前只收录 Erlang 判据，本需求是 Python 脚本改动，不引用语言判据。
- 仓库规则：本次动了 `plugin/`，交付前把 `plugin/.claude-plugin/plugin.json` 与 `.claude-plugin/marketplace.json` 的版本号一起抬最后一位（当前两处都是 `1.45.19`），两处一致。
- 数值来自 `nonfunctional-requirements.md` 与票 05：3 次、5 秒、5xx（500、502、503、504）、`RATE_LIMIT_COOLDOWN = 5.0`、`ALL_KEYS_LIMITED_WAIT = 30.0`、`RATE_LIMIT_ROUNDS = 3`、`UNKNOWN_429_WAIT = 5.0`、取图 2 次间隔 1 秒；本设计不重新定这些数字。

## 方案

- **换 KEY 重试的顺序**：做法 A 轮换（每次失败换下一个 KEY，每个 KEY 累计 3 次）未采用；**做法 B 连续（采用，用户 2026-12-20 选）**：同一个 KEY 连续试 3 次，每次失败等 5 秒，再换下一个 KEY；两个 KEY 时顺序是 A×3 → B×3。
- **「每个 KEY 试 3 次」的口径**：**含第一次提交（采用，用户 2026-12-20 确认）**——每个 KEY 总共最多试 3 次；「1 次提交加 3 次重试共 4 次」未采用。与原来财报单页「试了 3 次」的口径一致。
- **重试逻辑放在哪一层**：**做法 1（采用，用户 2026-12-20 确认）**——放在 `convert.py` 的提交加轮询层，KEY 池和额度、限流换 KEY 的现有规则都在这里；`aistudio.py` 只加一个「服务端判任务失败」的异常子类 `TaskFailed`，并把提交阶段原有的同 KEY 网络重试去掉。做法 2 全放进 `aistudio.py` 未采用：它拿不到 KEY 池，换不了 KEY。做法 3 把「每个 KEY 试 3 次」的计数放进 `TokenPool` 未采用：池是多个文件线程共用的，一份文档的失败会算到别的文档头上。
- **跨页表格合并的删除范围**：**连同只服务它的版面几何解析一起删（采用）**——`merge_cross_page_tables`、`_cross_page_table_pair` 与独占的辅助函数，`_page_geometry`，`Page` 的 `blocks`/`page_size`/`tables` 三个字段，`parsed/*.jsonl` 的 `blocks`/`page_size`，以及 SKILL.md 里「带版面坐标和页面尺寸、拿它重跑跨页判断」的说明。只删合并函数、留着几何解析未采用：这些字段与解析只为合并存在，合并删掉后没有使用者。原始结果 `raw/*.jsonl` 仍是服务返回的原文，照旧保留。

## 已定的做法

### 接口（判据 3–7）

#### 判据 3：公开接口清单

本次改动的四个脚本的对外接口如下（「本次」列写改 / 新 / 不变；`convert.py` 与 `doctor.py` 的命令行接口也列出）。表里写全参数名与类型、返回类型；只在模块内部使用的函数（下划线开头，如 `_submit_and_poll`、`_retry`）不列。

**命令行**

| 接口 | 怎么调用 | 返回 | 本次 |
|:---|:---|:---|:---|
| `convert.py` 命令行 | `uv run --with requests --with lxml --with tabulate python convert.py <输入…> --output <输出根目录> [--doc-type research\|financial] [--model <模型名>] [--jobs N] [--force] [--debug]` | 退出码：0 全部成功（含跳过与缺图提示）；1 至少一份失败；2 参数、依赖、token 或输入错误 | 改 |
| `doctor.py` 命令行 | `python doctor.py [--output <输出根目录>]` | 退出码：0 全部通过；2 有不通过 | 不变 |

**`aistudio.py`**

| 接口 | 参数（名：类型） | 返回 | 本次 |
|:---|:---|:---|:---|
| `submit` | `target: str`、`model: str`、`token: str` | `str`（任务号） | 改：删 `optional_payload` 参数 |
| `poll` | `job_id: str`、`token: str`、`on_progress=None`（`None` 或 `f(done: int, total: int)`） | `str`（结果 JSONL 地址） | 改：`failed` 状态改抛 `TaskFailed` |
| `fetch_jsonl` | `url: str` | `str`（结果正文） | 不变 |
| `fetch_image` | `url: str` | `bytes` | 不变 |
| `get_tokens` | 无 | `list[str]` | 不变 |
| `get_token` | 无 | `str` | 不变 |
| `classify_rejection` | `exc: SubmitRejected` | `str`（`REJECTION_*` 五类之一） | 不变 |
| `TokenPool(tokens: list[str])` 的 `current` | `exclude=()`（可选，一组 KEY 字符串） | `str`（一个 KEY） | 改：加 `exclude` |
| `TokenPool.retire` | `token: str`、`reason`（通常是 `SubmitRejected`） | `bool`（有未划掉位置被划掉时 `True`，找不到时 `False`） | 改：按 KEY 值划掉同值的未划掉位置，不要求是 `_index` 指向的位置 |
| `TokenPool.cool` | `token: str`、`seconds: float` | `bool` | 不变 |
| `TokenPool.label` | `token: str` | `str` | 不变 |
| `TokenPool.live_tokens` | 无 | `tuple[str, ...]` | 新 |
| 异常：`SubmitRejected` | `(status, code=None, msg="", trace_id=None, what="请求")` | — | 不变 |
| 异常：`AllTokensExhausted`、`NoTokenAvailable` | `(reasons: dict[int, 对象])` | — | 不变 |
| 异常：`JobFailed`、`NetworkError` | `(消息: str)` | — | 不变 |
| 异常：`TaskFailed(JobFailed)` | 同 `JobFailed` | — | 新 |

**`convert.py`**

| 接口 | 参数（名：类型） | 返回 | 本次 |
|:---|:---|:---|:---|
| `parse_args` | `argv: list[str] \| None = None` | `argparse.Namespace`（字段与类型见判据 4） | 改 |
| `convert_one` | `task: Task`、`out_root: str`、`model: str`、`token: str \| TokenPool \| None`、`on_pages=None`、`debug: bool = False`、`backend: str = "api"`、`web_session=None` | `Result` | 改：删 `source_type`、`page_jobs` |
| `run` | `tasks: list[Task]`、`args`（`argparse.Namespace`） | `int`（退出码 0 或 1） | 改 |
| `run_web` | `tasks: list[Task]`、`args`（`argparse.Namespace`） | `int`（退出码 0 或 1） | 改 |
| `main` | `argv: list[str] \| None = None` | `int`（退出码 0、1 或 2） | 改 |
| `collect_inputs` | `raw_inputs: list[str]` | `list[Task]` | 不变 |
| `already_done` | `out_root: str`、`name: str` | `bool` | 不变 |
| `output_dir_name` | `target: str` | `str` | 不变 |
| `check_dependencies` | `names=REQUIRED`（元组）、`hint=_INSTALL_HINT`（字符串） | `None` | 不变 |
| `missing_dependencies` | `names=REQUIRED` | `list[str]` | 不变 |
| `format_duration` | `seconds: float` | `str` | 不变 |
| `prefer_utf8` | `stream`（文本流） | `None` | 不变 |
| `Task` | `target: str`、`name: str`、`origin: str` | dataclass | 不变 |
| `Result` | `name: str`、`pages: int`、`seconds: float`、`missing_images: list[str]` | dataclass | 不变 |
| `Progress` | `total: int`、`stream=None`；方法 `add(name: str)`、`pages(name: str, done: int, total: int)`、`note(text: str)`、`done_line(result: Result)`、`close()` | 无 / `None` | 不变 |
| 异常：`EmptyDocument` | `(消息: str)` | — | 不变 |

**`markdown.py`**

本次只删 `merge_cross_page_tables(pages: list[Page], ignore_labels=()) -> list[Page]`，其余公开接口名称与返回类型不变；参数有改动的只有 `Page`（字段见判据 8）与两个解析函数：

| 接口 | 参数（名：类型） | 返回 | 本次 |
|:---|:---|:---|:---|
| `parse_jsonl` | `raw: str` | `list[Page]` | 改：不读 `prunedResult` |
| `parse_official_json` | `raw: str` | `list[Page]` | 改：不读 `prunedResult` |
| `allocate_names` | `pages: list[Page]` | `dict`（`(页码, 图片名)` → 本地文件名） | 不变 |
| `image_downloads` | `pages: list[Page]`、`names: dict` | `list`（`(本地文件名, 网址)` 元组） | 不变 |
| `clean_markdown` | `text: str`、`resolve`（函数） | `str` | 不变 |
| `assemble` | `pages: list[Page]`、`names: dict` | `str` | 不变 |
| `convert_tables` | `text: str` | `str` | 不变 |
| `strip_wrapper_tags`、`strip_page_markers`、`normalize_blank_lines` | `text: str` | `str` | 不变 |
| `rewrite_image_refs` | `text: str`、`resolve`（函数） | `str` | 不变 |
| 异常：`JsonlLineError`、`OfficialJsonError`、`PlaceholderLeftover` | `(消息: str)` | — | 不变 |

**`doctor.py`**（只有 `smoke_command` 改动）

| 接口 | 参数（名：类型） | 返回 | 本次 |
|:---|:---|:---|:---|
| `smoke_command` | `backend: str`（`"api"` 或 `"official-web"`）、`out_dir: str` | `list[str]`（命令行参数表） | 改：api 分支去 `--with pypdf` |
| `parse_args` | `argv: list[str] \| None = None` | `argparse.Namespace`（`output: str \| None`） | 不变 |
| `main` | `argv: list[str] \| None = None` | `int`（0 或 2） | 不变 |
| `check_uv`、`check_token` | 无 | `Check` | 不变 |
| `check_output_dir` | `path: str` | `Check` | 不变 |
| `check_profile_dir`、`check_credentials` | `path=None` | `Check` | 不变 |
| `check_smoke` | `backend=None`、`runner=None` | `Check` | 不变 |
| `default_base_dir`、`default_profile_dir`、`default_credentials_path` | 无 | `str` | 不变 |
| `prefer_utf8` | `stream`（文本流） | `None` | 不变 |
| `Check` | `name: str`、`ok: bool`、`detail: str = ""`、`fix: str = ""` | dataclass | 不变 |

`_submit_and_poll` 是 `convert.py` 内部函数，只在 `convert_one` 的 api 分支调用，不列对外接口。接口清单与 `architecture-design.md` 一致：架构设计判本层不适用，没有对外暴露面的约束。

#### 判据 4：输入输出契约

**命令行（`parse_args(argv=None)` 返回的 `Namespace`）**

| 字段 | 类型 | 必填 / 缺省 | 取值范围与说明 |
|:---|:---|:---|:---|
| `inputs` | `list[str]` | 必填（至少一个） | 每项是 PDF 文件、装有 PDF 的目录，或 `http://`、`https://` 开头的网址；找不到时报错退出（退出码 2） |
| `output` | `str` | 必填 | 输出根目录；已存在且是文件时报参数错误（退出码 2） |
| `doc_type` | `str` | 缺省 `"financial"` | `"research"` 或 `"financial"`；其它值 argparse 报错；批量转换一个目录时对整批生效。`financial` 对应 `PaddleOCR-VL-1.8`，`research` 对应 `PP-StructureV3` |
| `model` | `str` | 缺省 `None`，解析后必有值 | `--model` 给了就用它，不看 `doc_type`，传什么名字就发什么名字，是否被接口接受由服务决定；不给时解析后填 `aistudio.DOC_TYPE_MODELS[doc_type]` |
| `force` | `bool` | 缺省 `False` | `--force` |
| `jobs` | `int` | 缺省 `4` | ≥ 1；小于 1 报参数错误（退出码 2） |
| `debug` | `bool` | 缺省 `False` | `--debug` |

`--source-type`、`--page-jobs` 已删除，不再接受；传入时 argparse 报参数错误（退出码 2）。

**函数契约**

- `aistudio.submit(target, model, token)`：`target` 是已存在的本地 PDF 文件，或以 `http://`、`https://` 开头的网址；`model`、`token` 都是非空字符串。成功返回非空任务号字符串。
- `aistudio.poll(job_id, token, on_progress=None)`：`job_id` 是 `submit` 返回的任务号；`token` 是提交该任务用的那个 KEY；`on_progress` 可为 `None` 或接收两个整数（已解析页数、总页数）的函数。成功返回结果 JSONL 的地址字符串。
- `TokenPool.current(exclude=())`：`exclude` 可为空或一组 KEY 值；返回一个未划掉、不在冷却中、不在 `exclude` 里的 KEY 字符串。
- `TokenPool.live_tokens()`：返回元组，元素为未划掉的 KEY 值（同值的多个位置去重，按原配置顺序）。
- `convert_one(task, out_root, model, token, on_pages=None, debug=False, backend="api", web_session=None)`：`model` 是非空模型名字符串；`token` 是一个 KEY 字符串、`TokenPool` 或 `None`（`None` 时用空池；`run` 在没拿到 token 时、`run_web` 都传 `None`）；`on_pages` 是 `None` 或 `f(done: int, total: int)`；`debug` 是布尔；`backend` 取 `"api"` 或 `"official-web"`；`web_session` 是 `aistudio_web.WebSession` 实例或 `None`，只在 `backend="official-web"` 时用（为 `None` 时抛 `aistudio_web.BrowserError`）。返回 `Result`。
- `run(tasks, args)`：`tasks` 是 `list[Task]`；`args` 至少有 `output: str`、`model: str`（有值）、`force: bool`、`jobs: int`（≥ 1）、`debug: bool` 属性，可选 `backend: str`（缺省 `"api"`）。返回 `0`（无失败）或 `1`（有失败）。
- `run_web(tasks, args)`：`tasks` 是 `list[Task]`；`args` 至少有 `output: str`、`model: str`（有值）、`force: bool` 属性，可选 `jobs: int`（缺省 1）、`debug: bool`、`browser_profile: str | None`、`browser_channel: str | None`、`login_timeout`（数字，缺省 `aistudio_web.DEFAULT_LOGIN_TIMEOUT`）、`web_timeout`（数字，缺省 `aistudio_web.DEFAULT_WEB_TIMEOUT`）、`no_wait_login: bool`（缺省 `False`）。返回 `0` 或 `1`。
- `main(argv=None)`：`argv` 是 `list[str]` 或 `None`（读 `sys.argv`）；返回退出码：`0` 全部成功、`1` 有文档失败、`2` 参数错误 / 缺依赖 / 找不到输入 / 缺 token。
- `doctor.smoke_command(backend, out_dir)`：`backend` 取 `"api"` 或 `"official-web"`；`out_dir` 是输出目录字符串；返回命令行参数 `list[str]`。`"api"` 分支为 `["uv", "run", "--with", "requests", "--with", "lxml", "--with", "tabulate", "python", CONVERT, SAMPLE_PDF, "--output", out_dir]`（不含 pypdf）；`"official-web"` 分支不变。`doctor.parse_args(argv=None)` 返回 `Namespace(output: str | None)`；`doctor.main(argv=None)` 返回 `0`（全部通过）或 `2`（有不通过）。

#### 判据 5：错误表达

- 命令行参数错误（`--doc-type` 取值不在两个选项里、传入已删除的 `--source-type` 或 `--page-jobs`、缺 `--output`、`--jobs` 小于 1、`--output` 是文件）：argparse 打印中文错误到 stderr，退出码 2。
- 缺依赖：`check_dependencies` 抛 `SystemExit`（消息是安装提示，已不带 `--with pypdf`），`main` 捕获后打印并返回 2。
- 缺 token：`aistudio.get_tokens` 抛 `SystemExit`，`main` 捕获后返回 2。
- 找不到输入：`collect_inputs` 抛 `SystemExit`，`main` 捕获后返回 2。
- `submit`：
  - 服务拒绝（非 200、`code` 非 0、或没给 `jobId`）→ `SubmitRejected`，带状态码、`code`、服务消息、`traceId`；
  - 这一次提交里出现 `requests.RequestException`（超时、连不上等）→ `NetworkError`，消息写明是提交阶段；
  - 本地文件读不了 → `OSError` 原样抛出（不包装，不重试）。
- `poll`：
  - 任务状态 `failed` → `TaskFailed`（`JobFailed` 的子类），消息为 `任务失败：<服务给的原因，没有就写「服务没说原因」>`；
  - 任务说完成却没给结果地址、没见过的任务状态 → `JobFailed`（非 `TaskFailed`）；
  - 轮询请求被拒且同 KEY 的限流重试已用完 → `SubmitRejected`；
  - 轮询的瞬断在同 KEY 重试 3 次后 → `NetworkError`。
- `fetch_jsonl`：HTTP 非 200 → `JobFailed`（消息「取结果失败：HTTP <状态码>」）；同 URL `_retry` 3 次仍网络异常 → `NetworkError`；成功返回按 UTF-8（`utf-8-sig`）解码的文本。
- `fetch_image`：HTTP 非 200 → `NetworkError`（消息「图床返回 HTTP <状态码>」）；`_retry` 按 `IMAGE_RETRY_ATTEMPTS = 2`、`IMAGE_RETRY_DELAY = 1.0` 仍网络异常 → `NetworkError`；成功返回 `bytes`。不抛 `JobFailed`（`_finish_document` 的捕获表里同时接了 `JobFailed` 是既有写法）。
- `TokenPool.current`：还有 KEY 但暂时都不可用（在冷却，或都被 `exclude` 排除）→ `NoTokenAvailable`；KEY 全部被划掉 → `AllTokensExhausted`；两种情况的 `reasons` 按位置列原因：已划掉的写 `retire` 时给的原因，冷却中的写限流冷却，被 `exclude` 排除的写「已试满 3 次」（`AllTokensExhausted(exc.reasons)` 也照此列全）；消息只出现 KEY 序号，不出现 KEY 值。
- `TokenPool.retire`：这把 KEY 在池里没有未划掉的位置（已划掉或不在池里）→ 返回 `False`，不改池；有 → 划掉同值的全部未划掉位置并返回 `True`。
- `convert_one`：把上述异常原样交给调用方；另外会抛 `EmptyDocument`（清理完没有正文）、`JsonlLineError`（结果形状不对）、`OSError`（本机读写失败）。`backend="official-web"` 时还可能有：`web_session is None` → `aistudio_web.BrowserError`（`aistudio_web.OfficialWebError` 的子类）；浏览器、登录、下载、任务等失败 → `aistudio_web.OfficialWebError` 或其子类（`BrowserError`、`LoginRequired`、`TaskFailed`、`DownloadFailed`）；结果 JSON 形状不对 → `md_utils.OfficialJsonError`。官网路径不经过 `_submit_and_poll`，不换 KEY、不重试。
- `run` 的捕获表是 `SubmitRejected`、`JobFailed`（含 `TaskFailed`）、`NetworkError`、`AllTokensExhausted`、`EmptyDocument`、`JsonlLineError`、`OSError`：接住后记为这份失败，打印原因，继续其余文档，最后汇总；有失败返回 1。
- `run_web`：单份失败捕获 `aistudio_web.OfficialWebError`（含子类）、`EmptyDocument`、`md_utils.OfficialJsonError`、`OSError`，记失败后继续下一份；启动浏览器或登录阶段抛 `aistudio_web.OfficialWebError` 时整批记为「浏览器/登录」失败并停止；有失败返回 1，否则 0。`--jobs` 大于 1 时提示「官网方式一次处理一份文件，--jobs 不生效」的输出沿用现有行为。
- `main`：参数错误由 argparse 直接退出（退出码 2，不在 `main` 的捕获范围内）；`SystemExit`（缺依赖、找不到输入、缺 token）由 `main` 捕获，非整数的消息打印到 stderr，返回 2。
- `_submit_and_poll` 试完所有 KEY 仍失败：抛出最后一次失败的那个异常本身（`SubmitRejected`、`NetworkError` 或 `TaskFailed`），不另包一层。
- `doctor.py`：参数错误（不认识的参数）由 argparse 退出（退出码 2）；各项检查不抛异常，失败时返回 `Check(ok=False, detail=<原因>, fix=<处理办法>)`；`smoke_command` 只按 `backend` 拼命令行，不报错；`check_smoke` 在样例缺失、子进程超时或产物不对时返回 `Check(ok=False, ...)`；`doctor.main` 全部通过返回 0，有不通过返回 2（打印「这台机器现在转不了」）。
- 语言判据：本需求是 Python 脚本，`shared-skills:language-idioms` 没有 Python 判据可引，不写条目名。

#### 判据 6：并发安全

- `aistudio.submit`、`poll`、`fetch_jsonl`、`fetch_image`：能被多个线程同时调用（是）；函数不读写共享状态，每次调用只用局部变量。
- `TokenPool.current(exclude)`、`live_tokens()`、`retire`、`cool`、`label`：能被多个线程同时调用（是）；内部 `_lock` 保护池的 `_index`、`_retired`、`_reasons`、`_cool_until`；`exclude` 只是一次调用的过滤条件，不存进池子，`current` 仍像原来一样把 `_index` 移到选中的位置；`live_tokens` 在锁内读。
- `_submit_and_poll`：能被多个线程同时调用（是）；失败计数 `failures`、当前 KEY `token`、等待轮数 `waits`、最后一次异常 `last` 都是每次调用自己的局部变量，不共享；对池的操作都走上面的加锁方法。
- `convert_one`：分两条路径：`backend="api"` 能被多个线程同时调用（是，要求各份的 `task.name` 不同，`collect_inputs` 已保证去重）；共用的 `TokenPool` 线程安全；`backend="official-web"` 不能（否）——它使用的 `web_session` 是 Playwright 同步 API 对象，不是线程安全的，只由 `run_web` 在一个线程里顺序调用。
- `run`：不由多个调用方并发调用（否）；它只能由 `main` 在主线程调用一次，自己建线程池逐份调度，回调 `Progress` 自身有锁。
- `run_web`：不由多个调用方并发调用（否）；只能由主线程调用一次，整个批次共用一个浏览器会话顺序跑。
- `main`：否；进程入口，只调用一次。
- `parse_args`：能被多个线程同时调用（是）；只读 `argv`，每次返回新的 `Namespace`。
- `markdown.parse_jsonl`、`parse_official_json`：能被多个线程同时调用（是）；只用局部变量，每页新建 `Page`。
- `doctor.py` 的 `smoke_command`、`parse_args`、`check_*`、`check_smoke`、`default_*`：能被多个线程同时调用（是）；不读写模块级可变状态，参数与结果都在局部变量里；`check_smoke` 用 `tempfile.TemporaryDirectory` 建独立临时目录。`doctor.main`：否；进程入口，只调用一次。
- 其余公开函数（判据 3 列出的）：
  - `aistudio.get_tokens`、`get_token`：能被多个线程同时调用（是）；只读环境变量 `os.environ`。
  - `aistudio.classify_rejection`：能被多个线程同时调用（是）；只用参数与常量，纯函数。
  - `convert.collect_inputs`、`already_done`、`output_dir_name`、`missing_dependencies`、`check_dependencies`、`format_duration`：能被多个线程同时调用（是）；只读传入参数、文件系统与导入状态，没有模块级可变状态（`collect_inputs` 的提示打印到 stderr，输出可能与其他打印交错，它本身只在主线程调用一次）。
  - `convert.prefer_utf8`：否；它会 `reconfigure` 传入的输出流，只由 `main`、`doctor.main` 在进程启动时调用一次。
  - `convert.Progress` 的 `add`、`pages`、`note`、`done_line`、`close`：能被多个线程同时调用（是）；内部都先拿 `self.lock`（`done_line` 调 `note`，同一把锁），`Progress` 的计数与 `inflight` 由该锁保护；`run` 在主线程里改 `progress.skipped`（跳过循环不在线程池里），`failed`/`done`/`inflight` 由 `run` 在 `with progress.lock` 里改。
  - `markdown` 的 `allocate_names`、`image_downloads`、`clean_markdown`、`assemble`、`convert_tables`、`strip_wrapper_tags`、`strip_page_markers`、`normalize_blank_lines`、`rewrite_image_refs`：能被多个线程同时调用（是）；只用参数与局部变量，只读传入的 `Page` 列表，不读写模块级可变状态。

#### 判据 7：接口宽度

按判据 3 列出的四个脚本的公开名字（不含下划线开头的内部名字）逐个数：

| 脚本 | 现状 | 改后 | 变化 |
|:---|:---|:---|:---|
| `aistudio.py` | 37（常量 24、类与异常 6、函数 7） | 37（常量 23、类与异常 7、函数 7） | 常量删 `FINANCIAL_MODEL`、`FINANCIAL_OPTIONAL_PAYLOAD` 两个，增 `DOC_TYPE_MODELS` 一个；异常增 `TaskFailed` 一个 |
| `convert.py` | 25（常量 6、类 6、函数 13） | 21（常量 5、类 4、函数 12） | 常量删 `FINANCIAL_REQUIRED`、`FINANCIAL_PAGE_ATTEMPTS`、`FINANCIAL_PAGE_RETRY_DELAY` 三个，增 `KEY_RETRY_ATTEMPTS`、`KEY_RETRY_DELAY` 两个；类删 `FinancialSplitError`、`PageFailed` 两个；函数删 `split_pdf_pages` 一个 |
| `markdown.py` | 16（类 4、函数 12） | 15（类 4、函数 11） | 函数删 `merge_cross_page_tables` 一个 |
| `doctor.py` | 23（常量 9、类 1、函数 13） | 23 | 不变 |

- `aistudio.py`（37）、`doctor.py`（23）、`convert.py`（21）的公开名字超过 20 个，不拆分，理由：这些名字绝大多数是模块级常量（地址、超时、间隔、错误分类码）与函数，由同仓库的相邻脚本（`convert.py`、`doctor.py`）与测试直接读取；`aistudio.py` 是唯一发 HTTP 请求的模块，拆分只会多一层转出口。本次只做替换与新增，不新起模块。`markdown.py` 改后 15 个，不超过 20。
- 公开函数参数最多的是 `convert_one`，8 个（`task`、`out_root`、`model`、`token`、`on_pages`、`debug`、`backend`、`web_session`）。超过 4 个，不收成参数对象，理由：它是现有接口，`run`、`run_web` 与大量测试按位置传前四个参数、按关键字传其余；可选参数都是调试、回调、后端开关。本次只删 `source_type`、`page_jobs` 两个旧参数，不重构它的形状。`_submit_and_poll` 是内部函数，4 个参数；其余公开函数都不超过 3 个参数（`aistudio.submit`、`aistudio.poll`、`Progress.pages` 各 3 个），`Progress` 的其余方法最多 2 个参数。
- 公开签名里没有万能类型（没有 `*args`、`**kwargs`、`Any` 这类不约束内容的类型；未写类型注解的沿用现有风格）。

### 数据结构与状态（判据 8–9）

#### 判据 8：数据结构

- `Page`（`markdown.py` 的 `@dataclass`）：改后三个必填字段 `index: int`（页码，从 0 起按页序递增）、`text: str`（这一页的原始正文）、`images: dict[str, str]`（图片名 → 完整网址）；没有可选字段与缺省值。删掉 `blocks: tuple = ()`、`page_size: tuple | None = None`、`tables: tuple = ()`。创建后不就地修改；解析函数按页新建，合并函数删除后没有 `dataclasses.replace` 的调用方。
- `Task`（`convert.py` 的 `@dataclass`）：三个必填字段 `target: str`（本地路径或网址）、`name: str`（输出目录名）、`origin: str`（给人看的来源），无缺省，创建后不修改。不动。
- `Result`（`convert.py` 的 `@dataclass`）：四个必填字段 `name: str`、`pages: int`、`seconds: float`、`missing_images: list[str]`（缺失图片的本地文件名，例如 `"x.jpg"`，没缺时为空列表），无缺省，创建后不修改。不动。
- `_submit_and_poll` 的局部状态：
  - `token`：`str | None`，当前正在试的 KEY；初值 `None`（要换 KEY 时也重置为 `None`）。
  - `failures`：`dict[str, int]`，键是 KEY 值，值是这份文档在这个 KEY 上的可重试失败次数；初值空。
  - `waits`：`int`，全池暂时不可用时已等待的轮数；初值 0。
  - `last`：最后一次可重试失败的异常对象；初值 `None`。
- `TokenPool` 字段（不改名、不改语义）：

| 字段 | 类型 | 初值 | 含义 | 谁能改 |
|:---|:---|:---|:---|:---|
| `_tokens` | `list[str]` | 构造时 KEY 列表的副本 | 按位置存的 KEY 值，同值可重复 | 构造后不再改 |
| `_index` | `int` | `0` | 下次选 KEY 的起点位置 | `current`、`retire`（在 `_lock` 内） |
| `_retired` | `set[int]` | 空集 | 已划掉的位置 | `retire`（在 `_lock` 内） |
| `_reasons` | `dict[int, 对象]` | 空字典 | 划掉的原因（`retire` 的 `reason` 原样存） | `retire`（在 `_lock` 内） |
| `_cool_until` | `dict[int, float]` | 空字典 | 冷却到哪个时刻（`time.monotonic()` 秒） | `cool`（在 `_lock` 内） |
| `_lock` | `threading.Lock` | 构造时新建 | 保护以上可改字段 | — |

  `current` 新增的参数 `exclude` 是可选的可迭代对象（一组 KEY 值），不存进池里；`_reasons_now(now, exclude=())` 给被 `exclude` 排除、未划掉、不在冷却中的位置写原因「已试满 3 次」，`current` 抛 `NoTokenAvailable` 或 `AllTokensExhausted` 时把这份原因传出去。
- 落盘与序列化的结构（本地调试文件，不做版本兼容）：
  - `debug/<时间戳>/task.json`：字段为 `origin`、`target`、`name`、`model`、`backend`、`started_at`；删掉 `source_type`、`page_jobs` 两个字段，不加新字段。`model` 记实际用的模型。
  - `debug/<时间戳>/parsed/pages.jsonl`：每行一个 JSON 对象，字段为 `index`、`text`、`images`；删掉 `blocks`、`page_size`。只有 `pages.jsonl` 一种文件名（不再有 `before-merge.jsonl`、`after-merge.jsonl`）。
  - 其余调试文件（`result.json`、`error.txt`、`raw/*`、`images.json`、`web/*`）的字段与写法不动。
  - 所有调试 JSON 沿用 `_debug_json`（`ensure_ascii=False`、`indent=2`、UTF-8、末尾换行）与 `_debug_write`（UTF-8、LF）。

#### 判据 9：状态与转换

- 全模块不需要跨运行记住任何状态（脚本无数据库、无进度文件）。
- 一份文档一次 `_submit_and_poll` 里的状态：
  - `token`：初值 `None`。`token is None` 时才向 KEY 池要 KEY（`pool.current(exclude=excluded)`）；拿到后，可重试失败且这个 KEY 未试满 3 次时保持这个 `token` 直接重提，不重新取 KEY；试满 3 次、额度用完划掉、KEY 失效划掉、限流冷却、裸 429 第二次仍未知或划掉后，都把 `token` 置回 `None`，下次重新取 KEY。持有期间不重新向池核实这把 KEY 是否已被别的线程冷却或划掉：它若已不可用，下一次提交的错误会按判据 10 第 2 步的分类把它换掉。由 `_submit_and_poll` 的局部变量持有，不共享。
  - 每个 KEY 的失败次数：初值不在 `failures` 里（视作 0）；每次可重试失败加 1；到 3 后这个 KEY 进「已试满」，不再从池里选它（进入 `exclude`）；额度用完或 KEY 失效由 `retire` 划掉，不计失败次数；限流由 `cool` 冷却，不计失败次数；裸 429 第一次同 KEY 等 5 秒重试一次，不计失败次数，第二次拒绝仍为 429 则划掉，第二次若是 5xx 走可重试失败。状态由 `_submit_and_poll` 的局部变量持有，不共享。
  - `last`：每次可重试失败时更新为这次的异常。
  - `waits`：初值 0；`pool.current` 抛 `NoTokenAvailable` 时加 1（不回退、不清零，沿用现有行为）；`waits > RATE_LIMIT_ROUNDS`（3）时抛 `AllTokensExhausted(exc.reasons)`，否则等 `ALL_KEYS_LIMITED_WAIT`（30 秒）后再取 KEY。
  - 试满且不再有可用 KEY 时抛出 `last`，这次调用结束。
- `TokenPool` 的共享状态：每个位置有可用、冷却中（到点恢复）、已划掉（永久）三种；转移事件是 `current`（选下一个可用、不在 `exclude` 的位置，并把 `_index` 移到那里）、`cool`（限流，同值的未划掉位置一起冷却到 `now + 秒数`，不改 `_index`，原有行为）、`retire`（额度用完或 KEY 失效，按 KEY 值把这个值的全部未划掉位置永久划掉、记原因，与 `cool` 一致；`_index` 指向其中位置时前移一位，否则不动；见判据 10「KEY 池的改动」）。状态由池对象持有，内部 `_lock` 保护。
- `poll` 内部的状态（不改，原有行为）：`limited` 计数，初值 0；读状态被拒且类别为限流（`REJECTION_RATE_LIMITED`）或裸 429（`REJECTION_UNKNOWN_429`）时，若 `limited < POLL_RATE_LIMIT_ATTEMPTS`（3）则加 1、等 `POLL_RATE_LIMIT_WAIT`（5 秒）再问；否则抛 `SubmitRejected`。成功读到一次任务状态后 `limited` 清零。轮询的瞬时网络异常由 `_retry` 同 KEY 重试（`RETRY_ATTEMPTS = 3`、`RETRY_DELAY = 2.0`），不换 KEY。
- 状态不落盘，进程中断后重跑沿用现有行为（已转过的文件跳过）。
- 不在表里的事件：提交被拒 400 等不可重试错误直接抛出（这份失败）；`poll` 的 `NetworkError`、其它 `JobFailed`、`SubmitRejected` 直接抛出；`OSError` 直接抛出；这些不改任何计数。

### 处理逻辑与错误（判据 10–11）

#### 判据 10：算法与判断顺序

**命令行与模型解析（`parse_args`）**，按顺序：

1. 定义参数：`inputs`（一到多个）、`--output`（必填）、`--model`（可选，缺省 `None`）、`--doc-type`（`choices=("research", "financial")`，缺省 `"financial"`）、`--force`、`--jobs`（整数，缺省 4）、`--debug`。删掉 `--source-type`、`--page-jobs` 与它们的校验。
2. `--jobs < 1` → `parser.error`（沿用现有位置）。
3. `args.model is None` → `args.model = aistudio.DOC_TYPE_MODELS[args.doc_type]`；否则保留用户给的 `--model`，不看 `--doc-type`。
4. `--output` 是已存在的文件 → `parser.error`（沿用现有位置，在模型解析之后）。
5. 不再有「财报模式固定模型、给定别的模型报错」的逻辑（原有 `source_type == "financial"` 一段整个删掉）。

**单份文档的 API 转换（`convert_one` 的 api 分支）**：

1. 建调试目录（`debug=True` 时）、写 `task.json`（不含 `source_type`、`page_jobs`）。
2. `job_id, jsonl_url = _submit_and_poll(task.target, model, pool, on_progress=on_pages)`。
3. `raw = aistudio.fetch_jsonl(jsonl_url)`，写 `raw/result.jsonl` 与 `raw/job.json`。
4. `pages = md_utils.parse_jsonl(raw)`，写 `parsed/pages.jsonl`。
5. `_finish_document(task, out_root, pages, t0, debug_dir=debug_dir)`：清理、拼装、取图、写 md（去掉 `prefetched`、`failed_urls` 两个只给财报模式用的参数）。

**提交加轮询的换 KEY 重试（`_submit_and_poll(target, model, pool, on_progress=None)` → `(job_id, jsonl_url)`）**：

局部状态见判据 8：`token = None`、`failures = {}`、`waits = 0`、`last = None`。整个函数是一个循环，每次迭代先保证手上有 `token`，再提交、轮询：

1. **取 KEY（只在 `token is None` 时执行；拿到后 `token` 非 `None`）**：
   1. `live = pool.live_tokens()`。若 `live` 非空且其中每个 KEY 都试满（`failures.get(key, 0) >= KEY_RETRY_ATTEMPTS`）→ 抛 `last`。
   2. 记 `excluded = {key for key, n in failures.items() if n >= KEY_RETRY_ATTEMPTS}`；调 `token = pool.current(exclude=excluded)`：
      - 抛 `AllTokensExhausted` → 原样抛出（池里 KEY 全被划掉，或池本来是空的）；
      - 抛 `NoTokenAvailable` → `waits += 1`；`waits > aistudio.RATE_LIMIT_ROUNDS` 时抛 `AllTokensExhausted(exc.reasons)`；否则等 `ALL_KEYS_LIMITED_WAIT`，回到第 1 步。
   `token` 非 `None` 时跳过这一步，直接进第 2 步。是否继续同一个 KEY 由第 4 步决定，不重新问池：多个文件线程共用一个池，重新问池可能拿到别的线程刚换走的另一个 KEY，「同一个 KEY 连续 3 次」就不成立了。持有 `token` 期间也不重新检查这把 KEY 是否已被别的线程冷却或划掉：照旧用它提交一次；它若已不可用，这次提交会以限流、额度用完或 KEY 失效的错误回来，走第 2 步的分类处理换下一个 KEY；若这次提交成功，就照常用它轮询，不改池状态。
2. **提交**：调 `job_id = aistudio.submit(target, model, token)`：
   - 成功 → 第 3 步。
   - 抛 `SubmitRejected` → 按 `aistudio.classify_rejection(exc)` 分类：
     - `REJECTION_RATE_LIMITED` → `pool.cool(token, aistudio.RATE_LIMIT_COOLDOWN)`，`token = None`，回循环开头；
     - `REJECTION_QUOTA`、`REJECTION_KEY_DEAD` → `pool.retire(token, exc)`，`token = None`，回循环开头（`retire` 按 KEY 值划掉同值的未划掉位置，不依赖共享 `_index` 指向哪里；别的线程已经划掉这把 KEY 时返回 `False`，不用再处理）；
     - `REJECTION_UNKNOWN_429` → 等 `UNKNOWN_429_WAIT`，用同一个 `token` 再提交一次：
       - 成功 → 第 3 步；
       - 再抛 `SubmitRejected`（记为 `again`）→ 再分类一次：限流 → `pool.cool(token, aistudio.RATE_LIMIT_COOLDOWN)`，`token = None`，回循环开头；额度、KEY 失效、再次未知 429 → `pool.retire(token, again)`，`token = None`，回循环开头；其它拒绝且状态码 500–599 → 第 4 步（异常用 `again`）；其它 → 抛出 `again`；
       - 再抛 `NetworkError`（记为 `again`）→ 第 4 步（异常用 `again`）；其它异常原样抛出；
     - `REJECTION_OTHER` 且 `500 <= exc.status < 600` → 第 4 步；
     - 其它（例如 400 + code 10004）→ 原样抛出。
   - 抛 `NetworkError`（提交时超时、连不上）→ 第 4 步。
   - 其它异常（如 `OSError`）→ 原样抛出。
3. **轮询**：调 `jsonl_url = aistudio.poll(job_id, token, on_progress=on_progress)`：
   - 成功 → 返回 `(job_id, jsonl_url)`；
   - 抛 `TaskFailed`（任务状态 `failed`）→ 第 4 步（记在这次提交用的 `token` 上）；
   - 抛 `SubmitRejected`、其它 `JobFailed`、`NetworkError` → 原样抛出，不换 KEY，不重试。
4. **可重试失败处理**（用当前 `token` 与这次异常；提交与轮询两处都走到这里）：
   1. `failures[token] = failures.get(token, 0) + 1`；`last = exc`。
   2. 若 `live = pool.live_tokens()` 非空且其中每个 KEY 都已试满 3 次 → 抛 `last`。
   3. 等 `KEY_RETRY_DELAY`（5 秒）。
   4. 若 `failures[token] >= KEY_RETRY_ATTEMPTS` → `token = None`；否则 `token` 保持原值。回到循环开头：`token` 非 `None` 时第 1 步跳过，立即用同一个 KEY 再提交；置 `None` 时由第 1 步取下一个 KEY（已试满的 KEY 在 `excluded` 里被跳过）。

循环的终止：成功返回；或第 1、4 步判定所有未划掉的 KEY 都可重试失败满 3 次，抛出 `last`（最后一次失败的那个异常本身）；或池的 KEY 全部被划掉、池为空，由 `pool.current` 抛 `AllTokensExhausted`；或全池暂时不可用的等待轮数超过 `RATE_LIMIT_ROUNDS`（3 轮），由第 1 步抛 `AllTokensExhausted`。次数上限：3 次只数可重试失败（提交 5xx、提交超时或网络异常、轮询 `TaskFailed`），每个未划掉的 KEY 最多计 3 次（含第一次提交），第 4 次不再用这个 KEY；限流（12002）、额度用完（12001）、KEY 失效（401/403）、裸 429 走现有规则，不占这 3 次——单独一个 KEY 反复被限流时提交可能多于 3 次，由「等待轮数超过 3 轮抛 `AllTokensExhausted`」收尾。

**KEY 池的改动（`TokenPool`）**：

- `_next_available(now, exclude=())`：从 `_index` 起环形找第一个未划掉、不在冷却、且值不在 `exclude` 里的位置；值在 `exclude` 里时，同值的多个位置一起跳过（与 `cool` 对同值的处理一致）。
- `_reasons_now(now, exclude=())`：列原因时，未划掉、不在冷却、但在 `exclude` 里的位置写「已试满 3 次」；已划掉的写 `_reasons` 里存的原因（没有就写「不可用」），冷却中的写「被限流」，与现有行为一致。
- `current(exclude=())`：把 `exclude` 传给 `_next_available` 与 `_reasons_now`；找不到时照现有规则抛 `NoTokenAvailable` 或 `AllTokensExhausted`（判断是否还有未划掉的 KEY 仍看 `len(self._retired) < len(self._tokens)`，被 `exclude` 排除的 KEY 不算划掉）。
- `live_tokens()`：在锁内遍历 `_tokens`，跳过 `_retired` 的位置，按值去重并保持原顺序，返回元组。
- `retire(token, reason)`：改为按 KEY 值匹配（原来只划掉 `_index` 指向的位置）。在锁内找 `token` 的所有未划掉位置 `indexes`：
  - `indexes` 为空 → 返回 `False`，不改池（已划掉或不在池里）；
  - 否则：先取 `shown = self._index if self._index in indexes else indexes[0]`（必须在移动 `_index` 之前取，否则同值位置相邻时打印会指向另一个位置）；把这些位置全部加入 `_retired`、`_reasons[index] = reason`；若 `_index` 在 `indexes` 里，`_index` 前移到 `(self._index + 1) % len(self._tokens)`（与原来单值场景相同），否则不动；按 `_reason_word(reason)` 用 `shown + 1` 打印一次切换提示（与原来同样两句：有下一个可用位置打印「KEY <shown+1> <原因词>，改用 KEY <下一个+1>」，否则「KEY <shown+1> <原因词>，没有更多 KEY 了」）；返回 `True`。
  理由：`_submit_and_poll` 本地持有 `token` 重试多轮，别的线程可能已移动共享 `_index`；旧语义会静默返回 `False`，额度用完或失效的 KEY 留在池里被反复选中。同值位置是同一把 KEY，与 `cool` 的同值一起冷却一致。

**单独改动**：

- `aistudio.submit`：删 `optional_payload` 参数，提交固定用 `OPTIONAL_PAYLOAD`；`once()` 外面不再套 `_retry`，只发一次请求，`requests.RequestException` 转成 `NetworkError`（消息说明提交失败的原因）。是否为 200、是否带 `jobId` 的判定，以及 `_rejected_from(resp, "提交")` 的构造都不动。
- `aistudio.poll`：状态 `failed` 改抛 `TaskFailed(f"任务失败：{data.get('errorMsg') or '服务没说原因'}")`；「完成但没给地址」「没见过的状态」仍抛 `JobFailed`；其余不动。
- `_finish_document`：去掉 `prefetched`、`failed_urls` 参数及对应分支，每张图都走 `aistudio.fetch_image`；其余不动。
- `run`：去掉 `source_type`、`page_jobs` 的取值与 `model` 的按模式重算；`model` 改为 `getattr(args, "model", aistudio.DEFAULT_MODEL)`（保留原有兜底：直接调 `run` 的老代码可能不给 `model`，此时用 `DEFAULT_MODEL`，即 `PaddleOCR-VL-1.8`）；`convert_one` 调用去掉 `source_type`、`page_jobs` 关键字；捕获表去掉 `FinancialSplitError`。
- `run_web`：`convert_one` 调用去掉 `source_type`、`page_jobs` 关键字。
- `main`：`check_dependencies(REQUIRED)`，不再按模式选依赖清单。
- `doctor.py` 的 `smoke_command`：api 分支去掉 `"--with", "pypdf"`；官网分支不动。

**删除清单**：

- `convert.py`：`FINANCIAL_REQUIRED`、`FINANCIAL_PAGE_ATTEMPTS`、`FINANCIAL_PAGE_RETRY_DELAY`、`FinancialSplitError`、`PageFailed`、`_EmptyPage`、`split_pdf_pages`、`_convert_one_page`、`_convert_single_pages`、`_cache_images`、`_submit_with_pool`（由 `_submit_and_poll` 取代）、`_INSTALL_HINT` 里的 `--with pypdf`；`--source-type`、`--page-jobs` 参数与相关校验、帮助文字；`convert_one` 里 `source_type == "financial"` 的分支、`task_meta` 的 `source_type`/`page_jobs`/`optional_payload`。
- `aistudio.py`：`FINANCIAL_MODEL`、`FINANCIAL_OPTIONAL_PAYLOAD`、`submit` 的 `optional_payload` 参数与相关说明。
- `markdown.py`：`merge_cross_page_tables`、`_cross_page_table_pair`、`_grid_to_html`、`_repeated_header_rows`、`_edge_table`、`_aligned_grids`、`_align_grids`、`_fit_grid`、`_merge_trailing_column`、`_trailing_column_is_overflow`、`_raw_grid`、`_drop_empty_columns`、`_table_element`、`_table_has_image`、`_is_top_most`、`_is_bottom_most`、`_flush_top`、`_flush_bottom`、`_top_anchor`、`_bottom_anchor`、`_content_blocks`、`_EDGE_TOLERANCE_RATIO`、`_EDGE_FALLBACK_RATIO`、`_POSITION_EPSILON`、`_HEADER_LABELS`、`_FOOTER_LABELS`，以及 `_page_geometry`；`parse_jsonl`、`parse_official_json` 不再读 `prunedResult`；`Page` 的 `blocks`、`page_size`、`tables` 字段。`convert.py` 里 `_debug_pages` 不再写 `blocks`、`page_size`。
- 失去使用者的导入：`convert.py` 的 `import hashlib`（只被 `_cache_images` 用）、`import shutil`（只被 `_finish_document` 的 `prefetched` 分支用）、`import tempfile`（只被 `_convert_single_pages` 与财报分支用）、`from contextlib import nullcontext`（只被 `_convert_single_pages` 用）；`markdown.py` 的 `import dataclasses`（只被 `merge_cross_page_tables` 的 `dataclasses.replace` 用；`from dataclasses import dataclass` 保留给 `Page`）。
- docstring 与帮助文字里仍提切页、合并、财报模式、`optional_payload`、`prunedResult`／`page_size` 的句子一并改写：`convert.py` 的 `convert_one`、`_finish_document`、`_debug_pages`、`parse_args` 的 `--debug` 帮助文字，`markdown.py` 的 `parse_official_json` docstring（提到 `prunedResult`、`page_size`、跨页合并），`aistudio.py` 的 `submit` docstring。
- 没有使用者的函数、常量删干净，不留注释掉的代码。

#### 判据 11：错误处理

按来源分类：

- **输入不合法**：
  - 命令行参数：argparse 的 `parser.error` 直接退出（退出码 2），见判据 5。
  - 输入路径：`collect_inputs` 找不到输入或目录里没 PDF 抛 `SystemExit`，`main` 打印消息并返回 2（现有行为）。
  - 运行环境与调用前提：缺依赖 `check_dependencies` 抛 `SystemExit`、缺 token `aistudio.get_tokens` 抛 `SystemExit`，`main` 捕获后返回 2，不进入转换（现有行为）；`doctor.py` 的参数错误由 argparse 退出（退出码 2），各项检查失败返回 `Check(ok=False, ...)`、`doctor.main` 返回 2（不改）。
  - 本地文件读不了、写不了（`OSError`，包括提交时 `open` 文件失败、官网路径的 `OSError`）：原样抛出，`run` 或 `run_web` 的捕获表接住，这份失败，其余继续；不重试（不是 KEY 的问题）。
- **依赖失败**：
  - `SubmitRejected`：按 `classify_rejection` 分到额度、KEY 失效、限流、裸 429、5xx、其它六种，处理顺序见判据 10 第 2 步。5xx 记一次可重试失败；其它（400 等）直接抛出，这份失败。处理完状态：额度、失效的 KEY 被划掉；限流的 KEY 冷却；裸 429 第二次仍未知时划掉；5xx 的 KEY 失败次数加 1，未到 3 次仍留在池里。
  - 提交阶段的 `NetworkError`（超时、连不上，见下「超时」）：记一次可重试失败（同 5xx）。
  - `poll` 的 `TaskFailed`（任务状态 `failed`）：记一次可重试失败，重新提交整份文档。
  - `poll` 的 `SubmitRejected`：轮询被拒；限流或裸 429 已由 `poll` 自己同 KEY 重试最多 3 次、每次 5 秒（成功读一次状态后清零），用完仍抛；额度、KEY 失效等其它拒绝不重试。抛出后这份失败，不换 KEY。
  - `poll`、`fetch_jsonl` 的 `NetworkError`：同 KEY 重试 3 次已在 `_retry` 里做完（`RETRY_ATTEMPTS = 3`、`RETRY_DELAY = 2.0`），抛出后这份失败，不换 KEY。
  - `fetch_jsonl` 的 `JobFailed`（HTTP 非 200）：直接抛出，这份失败。
  - 取图 `NetworkError`（HTTP 非 200 或重试耗尽；`fetch_image` 只抛这一种）：`_finish_document` 现有行为（`fetch_image` 用 `_retry`，`IMAGE_RETRY_ATTEMPTS = 2`、`IMAGE_RETRY_DELAY = 1.0`；捕获表里也接了 `JobFailed`，是既有写法），那张图记为缺失，不失败整份。
  - 服务返回的结果不可用：`JsonlLineError`（结果不是合法 JSON、结构不对）、`EmptyDocument`（清理完没有正文）、`md_utils.OfficialJsonError`（官网结果 JSON 形状不对）直接抛出，这份失败，不重试。
  - `JobFailed`（完成没给地址、没见过的状态）：直接抛出，这份失败，不重试。
  - 官网路径（`backend="official-web"`，只由 `run_web` 或直接调用方使用）：`web_session is None` → `aistudio_web.BrowserError`；浏览器、登录、下载、任务失败 → `aistudio_web.OfficialWebError` 及其子类（`BrowserError`、`LoginRequired`、`TaskFailed`、`DownloadFailed`）。`convert_one` 原样抛出；`run_web` 对单份文档捕获这一族与 `EmptyDocument`、`OfficialJsonError`、`OSError`，记失败继续；启动浏览器或登录阶段抛 `OfficialWebError` 时整批记失败并停止。官网路径不换 KEY、不重试，不经过 `_submit_and_poll`。
- **超时**：
  - 超时不是单独的异常类型：`requests` 的超时（`Timeout`）属于 `RequestException`，在 `submit` 里转成 `NetworkError`；在 `poll`、`fetch_jsonl`、`fetch_image` 里由 `_retry` 同 KEY 重试后仍失败时转成 `NetworkError`。
  - 提交阶段（上传 900 秒、网址提交 60 秒）：`NetworkError` 走可重试失败，换 KEY 重试（见判据 10 第 2、4 步）。
  - 轮询、取结果（轮询 60 秒、取结果 900 秒）：`_retry` 同 KEY 重试 3 次后抛 `NetworkError`，这份失败，不换 KEY。
  - 取图（60 秒）：`fetch_image` 的 `_retry` 按 `IMAGE_RETRY_ATTEMPTS = 2`、`IMAGE_RETRY_DELAY = 1.0` 同图重试，仍失败记为缺图，不失败整份。
  - 没有总超时：轮询循环本身没有总时长上限（现有行为，不改）。
- **内部不变量被破坏**：
  - 没有这类要单独处理的错误。程序内部状态自相矛盾时不做专门处理，按普通异常浮出（现有风格）；`TokenPool` 在池为空时 `current` 抛 `AllTokensExhausted` 沿用现有行为。
- **放弃与汇总**：所有 KEY 可重试失败满 3 次仍失败（或 KEY 全部被划掉、全池限流等待 3 轮仍不可用）时抛出异常；`run` 的现有捕获表把这份记进 `failures`，继续转换其余文档，最后汇总打印失败的份数与原因并返回 1。
- **半成品清理**：重试只在提交与轮询阶段发生，成功后才 `fetch_jsonl` 并写输出；重试期间不写输出目录里的 md 与图片（调试目录里 `task.json`、`raw/*`、`error.txt` 等现有记录照留）。`_finish_document` 写盘失败抛 `OSError`，已写出的图片照现有行为保留、下次重跑重来，不新增回滚逻辑。
- **出错后的状态与判据 9 一致**：出错后要么继续重试（失败次数加 1，KEY 仍可用），要么该 KEY 冷却或划掉，要么抛出结束这份文档。

### 抽象（判据 12）

- 新增 `_submit_and_poll`（`convert.py`）：使用者一处（`convert_one` 的 api 分支）加测试。保留的理由：把「取 KEY、提交、轮询、换 KEY 重试、额度与限流规则」收在一处，`convert_one` 不必展开整段控制流，`_submit_with_pool` 原有的职责也落在这里。
- 新增 `aistudio.TaskFailed(JobFailed)`：使用者是 `poll`（抛出方）、`_submit_and_poll`（只对它做换 KEY 重试）；继承 `JobFailed` 是为了让 `run` 的捕获表不用改、参数仍归「服务端失败」。不另建平行异常体系。
- `TokenPool.current(exclude=())`：新增参数的调用方一处（`_submit_and_poll`），原有调用方不传参不变，加测试。新增这个参数是为了让重试循环跳过已试满的 KEY，而不去动池的私有字段。
- `TokenPool.live_tokens()`：使用者一处（`_submit_and_poll`）加测试。给重试循环判断「所有 KEY 是否试完」用，替代读取池的私有 `_tokens`/`_retired`。
- `TokenPool.retire`：保留，语义改动（从「只划掉 `_index` 指向的位置」改为「按 KEY 值划掉同值的未划掉位置」），见判据 10「KEY 池的改动」。使用者：`_submit_and_poll` 与测试。理由：`_submit_and_poll` 本地持有 `token` 重试多轮，别的线程可能已移动共享 `_index`，旧语义会静默返回 `False`，额度用完或失效的 KEY 留在池里；同值位置是同一把 KEY，与 `cool` 的同值一起冷却一致。
- 现有抽象逐项核对后删除 0 使用者、只服务财报模式的：`merge_cross_page_tables` 及其独占辅助函数、`_page_geometry`、`split_pdf_pages`、`_convert_one_page`、`_convert_single_pages`、`_cache_images`、`PageFailed`、`FinancialSplitError`、`_EmptyPage`、`submit` 的 `optional_payload` 参数、`_submit_with_pool`（被 `_submit_and_poll` 取代）、`FINANCIAL_REQUIRED`、`FINANCIAL_PAGE_ATTEMPTS`、`FINANCIAL_PAGE_RETRY_DELAY`、`FINANCIAL_MODEL`、`FINANCIAL_OPTIONAL_PAYLOAD`。
- 配置项与回调：没有新增配置；`on_progress`、`on_pages` 是现有回调，继续由 `convert_one` 与 `_submit_and_poll` 原样传下去；`backend`、`web_session` 是官网路径现有开关，不改。

### 模型名与 `--doc-type` 的具体改动

- `aistudio.py` 新增：`DOC_TYPE_MODELS = {"financial": "PaddleOCR-VL-1.8", "research": "PP-StructureV3"}`，配一句注释说明两个名字都写死带版本号（官方 MCP 的模型枚举滞后，不问服务有哪些模型）。`DEFAULT_MODEL` 保留名字，值改为 `DOC_TYPE_MODELS["financial"]`（即 `PaddleOCR-VL-1.8`）。删 `FINANCIAL_MODEL`、`FINANCIAL_OPTIONAL_PAYLOAD`。
- `convert.py` 的 `convert_one` 与 `run` 不再有按模式改模型的代码；模型统一在 `parse_args` 里定好一次，整批任务共用。
- `parse_args` 的帮助文字按新参数改写：`--model` 说明默认由 `--doc-type` 决定；新增 `--doc-type` 说明（两个取值与各自模型）；删掉「财报模式固定用…」的说法。
- `--doc-type` 与 `--model` 同时给时，`args.model` 就是 `--model` 的值，`--doc-type` 只留在 Namespace 里不参与选模型。
- SKILL.md 与 README 里出现的模型名一律 `PaddleOCR-VL-1.8` 与 `PP-StructureV3`，不出现 `1.6`。

### 文档与测试同步

按 [文档与测试的同步范围](../issues/06-sync-scope.md) 列出的范围同步，本设计补充两处由本次方案引出的调整：

- `plugin/skills/pdf-to-md/SKILL.md`：
  - `description` 与 `argument-hint` 去掉 `--source-type financial` 的说法与占位，改成 `--doc-type` 的说法。
  - 调用命令行去掉 `--with pypdf`。
  - 参数表：`--model` 默认值改 `PaddleOCR-VL-1.8` 并说明 `--model` 覆盖 `--doc-type`；删 `--source-type`、`--page-jobs` 两行；加 `--doc-type {research,financial}` 一行（默认 `financial`；`financial` 用 `PaddleOCR-VL-1.8`，`research` 用 `PP-StructureV3`）。
  - 删「财报：逐页提交」整节。
  - 调试一节：目录树删掉财报专属条目（`page-*-attempt-*`、`pages/`、`before-merge.jsonl`、`after-merge.jsonl`），`parsed/` 只剩 `pages.jsonl`；删掉「带版面坐标和页面尺寸、拿它重跑跨页表格判断」那句（版面几何解析已删），保留 `text` 是原始 HTML 的说明。
  - 「两个模型怎么挑」：默认模型改 `PaddleOCR-VL-1.8`，按 `--doc-type` 选模型；删掉「财报模式固定用它」「普通模式要换就显式传」的旧说法；表里的模型名版本改 1.8。
  - 「配额与错误」：补上失败换 KEY 重试的规则（适用失败、每个 KEY 3 次、间隔固定 5 秒、所有 KEY 试完仍失败则这份报错其余继续并汇总、失败不换模型）与「轮询、取结果、取图不换 KEY」。
  - 「已知局限」：删财报模式相关条目（逐页提交那一句、只收本地 PDF），普通模式跨页表格那条改成「普通模式下跨页的表格会断成两截」的现有说法。
- `plugin/skills/pdf-to-md/README.md`：测试命令去掉 `--with pypdf`；删「`pypdf` 只有财报单页模式用……」那条。
- `tests/pdf-to-md/test_pdf_to_md.py`：
  - 删 `TestFinancialSinglePage`、`TestSplitPdfPages`、`TestCrossPageTablePair`、`TestMergeCrossPageTables`，以及只测版面几何解析的条目（`TestParseJsonl`、`TestParseOfficialJson` 里读 `blocks`/`page_size`/`tables` 的用例）与只给这些测试用的辅助（如 `make_page`）。
  - 改逐字断言：模型名、参数、错误文案、`task.json` 字段（不再有 `source_type`）、依赖检查、`TestDoctorSmokeCheck` 的 api 命令行（不含 pypdf）。
  - `TestSubmit` 里提交网络重试的用例改为「提交只发一次请求，网络异常抛 `NetworkError`」；`TestPoll` 补 `failed` 状态抛 `TaskFailed`；`TestSubmitWithPool` 改写成 `_submit_and_poll` 的重试用例。
  - `TestTokenPool`：`test_retire_returns_false_when_it_is_not_current` 按新的 `retire` 语义改写（不先 `current` 也能按 KEY 值划掉，已划掉或不在池里再划返回 `False`）；现有 `test_two_threads_retiring_the_same_token_move_once` 仍适用（同值 KEY 两个线程同时划只有一个返回 `True`）；补「同值多个位置一起划掉」「`_index` 已被别的线程移走后 `retire` 仍划掉这把 KEY」「持有 `token` 期间别的线程划掉这把 KEY 后，本线程仍提交一次并走错误分类换 KEY」等用例。
  - 补新行为的用例：`--doc-type` 选模型（默认 `financial` 用 1.8、`research` 用 V3）、`--model` 覆盖、传 `--source-type`/`--page-jobs` 被 argparse 拒绝；换 KEY 重试：提交 5xx 与 `NetworkError` 与轮询 `TaskFailed` 触发、同一个 KEY 连续试 3 次、每次失败等 5 秒（测试里替换 `sleep`，不真等）、3 次后换下一个 KEY、所有 KEY 试完抛最后一次异常、400 不重试、轮询的其它错误不换 KEY、重试不改模型；`TokenPool.current(exclude=...)` 跳过被排除的 KEY 且 `NoTokenAvailable` 的原因里列出「已试满 3 次」、`live_tokens()` 跳过已划掉并按值去重；两个文档共用一个池并发重试时，各自在自己的 KEY 上连续试 3 次，不因别的线程换 KEY 而改换 KEY。
- `plugin/skills/pdf-to-md/scripts/doctor.py`：`smoke_command` 的 api 命令行去掉 `--with pypdf`。
- 文档、注释、测试里不再出现 `PaddleOCR-VL-1.6`、`--source-type`、`--page-jobs`、`FINANCIAL_`、`pypdf`（`docs/superpowers/` 历史文档除外）。

### 版本号

- 按仓库 `CLAUDE.md` 的判据，技能的命令行接口变了（删 `--source-type`、`--page-jobs`，增 `--doc-type`），抬最后一位；`plugin/.claude-plugin/plugin.json` 与 `.claude-plugin/marketplace.json` 两处一致。当前两处都是 `1.45.19`，交付前按当时的版本号抬到 `1.45.20`。

## 留给实施者的

- 常量与函数名字、注释措辞、中文报错的具体字句（保留判据 5 里的错因归类与消息要点即可）。
- 循环里「可重试失败」判断是否拆成一个小函数（若拆，使用者是提交拒绝、裸 429 第二次拒绝两处）。
- 测试的具体组织与用例名；夹具里 `jsonl_line` 的 `pruned` 参数可以随几何解析一起删。
- 文档逐句改写用词（按「文档与测试同步」列出的要点，保持现有写法与语气）。
- 删除后由 `checks/verify.sh` 报出的连带问题（若有）按本次范围修掉。
- 提交与否由用户决定，提交信息不加 AI 署名。
