# 机械检查全部收给脚本一次查完

Type: grilling
Status: open
Blocked by: 03

## Question

「把机械能判定的检查全部收给脚本一次查完」的具体边界与形态：哪些全部收进脚本、一次运行怎么组织和输出、子代理还碰不碰机械检查、原有 `review_prep.py` 的 `prefilter` / `scan-legacy` / `diff` 怎么处置、脚本文件怎么组织。处理前先读 `map.md` Notes、票 03（格式基线）与票 05（编号自管）。

### 已确认的子决策（用户已在 Q3 及后续拍板，不需再问）

1. **尽可能把机械能判定的都收进脚本，不限于最初四类**（用户在 Q3 原话：「尽可能的纳入脚本，除了上面你列出来的」——即不止所列四类，凡是能机械判定的都要收）。
2. **「一次查完」**：机械检查由一条命令、一次运行查完，输出一份统一结果：全部机械问题清单（写明哪个 JSON、哪个条目编号/字段位置、什么问题、期望怎么改）、退出码（沿用现行语义：0 无机械错误、1 有机械错误、2 用法/输入/环境错误）。主流程不再分几步跑多个检查命令（现行第 6 步「先 `check_docs.py` 再 `--rules` 再 `scan-legacy` 再 `diff` 再 `prefilter`」那套串行检查链废弃）。`--rules` 保留：打出脚本会拒绝什么的完整规则清单（从检查同一份常量/词表取，不写两份）。
3. **收进脚本的机械检查范围（结合票 03 格式汇总，作为脚本实现清单的依据）**：
   - 原 `check_docs.py` 中适用于 JSON 的全部机械检查（栏目/字段非空与必填、写死取值枚举、禁用词表——原「必须照写的几个词」右列与「六份里不许出现的东西」左列及 `LEAKED` 泄露词——作用在 JSON 字符串值上，注意「具体环境名 `WSL2`/`Docker`/`本机 Windows`」原豁免决策依据那份，现豁免 `Decision Basis.json`；英文名形制与唯一性、重复定义、编号引用完整/无悬空、字符问题如非 BMP 或 `FE0F` 等现有脚本已查项，逐项迁移到 JSON 字段上）。
   - 编号检查（票 05：直接在脚本内读 JSON `id` 字段查重复、连号、空号容忍、`DEC` 1 起连号、引用悬空等，不再调外部 `numbering.py check`）。
   - 覆盖率重算与达标判定（原 `review-criteria.md` 第 7 条及 `覆盖率与完成准则.md` 口径）：`T` 按所选技术与档位公式从**结构化模型元素**数出并与覆盖项清单核对（不可行剔除口径按技术规则），`N` 从 `coverage_map` 推导（`tc_refs` 非空且非不可行计 N；`infeasible_reason` 非空算不可行），`C = N÷T`（一位小数、整数不写 `.0`、半位取偶与原口径一致）；与模型 `strategy` 声明的完成准则比，低于要求且缺口中有 `tc_refs` 为空的未覆盖 `TCOV` 时报机械不符合并列出缺口编号。结果写在脚本输出报告里，**不写进六个 JSON**（JSON 没有覆盖率自检键）；原 SKILL.md 里「清覆盖率表、写覆盖率表、表内六栏数值自洽、覆盖率数值复核名额、覆盖率补写名额」整段机制删除。
   - 基于 JSON 结构的引用与一致性检查：
     - `models[].transitions[].from`/`to` 都在 `states` 里；`rules[].conditions`/`actions` 的键都在条件桩/动作桩 `id` 里、值都在桩 `values`（`"-"` 豁免）里；`boundaries[].class_id` 在边界 `classes[].id` 里；`scenarios[].step_ids` 在 `steps[].id` 里、`steps[].actor` 在 `actors[].id` 里；组合 `constraints[].forbid`/`base_values` 的参数名与取值在 `parameters` 定义里。
     - 覆盖项与模型元素双向核对：每个可导出模型元素（未被 `excluded_reason` 排除的）至少被一个 `TCOV` 的 `trace_refs.element_ids` 指向；每个 `TCOV` 的 `trace_refs` 指向的 `tm_ref` 与 `element_ids` 真实存在。
     - `coverage_map` 与 `coverage_items` 一一对应（每条 TCOV 一行、无多余无重复）、`tc_refs` 无悬空 `TC` 编号；不可行 TCOV 在 `coverage_map.tc_refs` 为空数组（`infeasible_reason` 非空时）。
     - 未引用的 `DATA`/`ENV` 编号：`DATA`/`ENV` 在清单里定义了但没有任何 `TC`/`TP` 的 `data_refs`/`env_refs` 引用（含 `TC.preconditions`/`TP.startup` 文本里的显式编号引用，具体判定口径在设计阶段统一：以 `data_refs`/`env_refs` 字段为准或含文本正则，选定一种写死）——脚本报出。
     - 显式前置依赖顺序：每条 `TC` 的 `pre_tc_refs` 里的用例在同一 `TP` 的 `ordered_tc_refs` 中必须排在它前面（或位于 `tp_refs` 声明的前序规程中，具体规则设计定死；凡违反脚本能机械判的排序就报）；`TP.tp_refs` 引用的规程编号存在。
     - `DEC` 格式与分块：`id` 跨 `user_decisions` + `model_decisions` 合并后为 1 起连续整数编号（`DEC-1..DEC-N`，排序后连号）；`user_decisions` 每条 `source` 必须为 `用户给的`；`model_decisions` 每条 `source` 必须为 `技能定的` 或 `从测试项推的`；栏位非空；**`model_decisions` 只增不改**用 git diff 判（旧 `DEC` 编号条目内容字段不得被删改，新增允许；`user_decisions` 按现行规则允许用户直接改）。注意：git diff 类检查需要提交/基线可读，在非 git 仓库或无提交时的行为在设计阶段写清（例如与第 6 步 git 前提联动）。
     - 模糊词词表：预期结果（`expected` 字段）命中 `适当`、`尽量`、`合理地`、`当成答案` 等模糊词（列入脚本词表，`--rules` 打出；词表外的语义含糊归语义子代理组 1）。
     - 固定转述字样：`input` 字段开头命中 `用户提出：`、`用户说：` 等固定转述词表（脚本词表，`--rules` 打出；非固定形式转述归语义子代理组 3）。
     - `variant` 与 `strategy` 技术/档位声明一致；`technique` 与 `model_form`/`techniques` 对应合理；`coverage_map` 与 `TC` 引用双向一致（`TC` 无 TCOV 反向字段，唯一对应关系在 `coverage_map`）。
   - 旧口径残留扫描（`scan-legacy`）也归入脚本体系（具体调用形态见下面待确认子问题 2）。
4. **子代理不再做任何机械检查**：语义子代理（含整体审查与复审子代理）不重算覆盖率、不核对编号/格式/枚举/悬空引用、不报 `--rules` 列出的机械项；派单硬边界写明。
5. **覆盖率主控制也不自算**：`T/N/C` 与达标判断全部由脚本给出，主控制只按脚本报告列出的缺口回第 4 步补用例或按不可行项处理并记 `DEC`（不可行理由成不成立由语义组 5 审）。

### 待确认子问题（按顺序一次问一个，每题给推荐答案）

1. **原 `review_prep.py prefilter` 八段候选预筛的去留**：
   - 背景：原 `prefilter` 输出八段候选文本（如指代词候选、数值字面量与依据差异候选、前置条件引用候选等），只是线索不是报错，专门服务旧 `criteria-checker` 派单。
   - 推荐：**废弃独立的 `prefilter` 环节和 `prefilter.txt`**。新语义判据已重写，且每个判据组子代理已拿到脚本筛好的适用条目清单与明确材料路径（测试依据、源码目录），候选提示混进去会让子代理花注意力核对跟本组无关的线索。`review_prep.py` 随之取消或只保留必要子命令（见子问题 3），其中可用的机械扫描逻辑合并进 `check_docs.py`。
2. **`scan-legacy` 旧口径残留扫描在一次查完里怎么调**：
   - 背景：现行是 `python scripts/review_prep.py scan-legacy <产出目录> --keyword <词>...`，关键词由主流程从本次改掉的旧词汇总，命中行须改到 `未命中`。
   - 推荐：并入唯一检查脚本 `check_docs.py` 的检查命令，作为可选参数 `--legacy-keyword <词>`（可多次传，每个非空）：传了关键词就扫描六个 JSON 字符串值（或含键名——推荐只扫字符串值与文本内容，避开英文键名误伤），命中算机械问题计入退出码 1（报告位置到文件与条目 id），修到零命中才算机械零错；本次没有改掉的旧口径词时不传、不扫。关键词来源：主控制从本次改动（或 git diff 删除内容）中挑出的旧词，主控制判断哪些算旧口径词（挑选词不算机械判定）。
3. **脚本文件与命令组织（检查、取号、复审材料/对账命令怎么摆）**：
   - 推荐：只保留两个入口脚本（或一个脚本多子命令，倾向一个文件内多子命令 + 默认检查命令，减少文件间交叉 import）——具体建议保留文件名 `scripts/check_docs.py`（外部测试与文档引用这个名字最多）并重组，**删除 `scripts/review_prep.py`**（其需要保留的功能并入 `check_docs.py`）：
     - `python check_docs.py <产出目录>`：默认一次查完所有机械检查，输出统一报告文本，退 0/1/2；支持 `--legacy-keyword` 与 `--json-report <文件路径>`（可选把机器可读结果写文件供后续对账脚本读，同时 stdout 仍给人可读报告——可选参数，设计定）。
     - `python check_docs.py --rules`：输出全部机械检查规则与词表（从同一常量取）。
     - `python check_docs.py issue <产出目录> <前缀> --count <n>` 与 `overview <产出目录>`：取代原 `numbering.py issue/overview`（票 05），按六个 JSON 现有 `id` 发号。
     - 审核辅助子命令（供第 6 步主控制调用，材料写进临时工作目录，不放进产出目录）：
       a) `prep-review`：生成各判据组 brief 文件（从 `references/review-criteria.md` 按节抽出该组判据原文 + 脚本按该组适用条件筛出的条目编号清单 + 材料路径清单，以及豁免 `DEC` 清单等机械预备材料）；
       b) `reconcile`：读各组 brief 的应审编号清单与报告文件末尾「已核对条目」编号清单做差集对账，报告缺报告、差集非空（漏审条目）的组，退出码非 0 表示未审全；
       c) `diff <产出目录> --base <提交> --head <提交>`：用 `git -C <产出目录>` 生成 `FIX_BASE..HEAD` 的六个 JSON diff 文件并列出变更涉及的条目编号清单，写进指定输出文件供复审子代理读取（主控制不手写易错的 git diff 命令）。
     - 用例目录名输出：可以加 `names <产出目录>` 子命令按规则直接算出全部用例目录名清单写到 stdout/文件（不存进六个 JSON），或在 `prep-review`/落成交接材料中输出；推荐保留 `names` 子命令供落成前调用。
   - 请用户对「`review_prep.py` 删除、功能并入 `check_docs.py` 多子命令」与上面各子命令划分拍板（也可按「脚本内部模块怎么拆不影响外部口径，设计阶段自行决定」只保留外部子命令契约——推荐外部只约定子命令与输入输出契约，内部代码结构交详细设计）。
