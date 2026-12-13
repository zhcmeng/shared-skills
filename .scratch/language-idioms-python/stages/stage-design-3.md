# 阶段 3 详细设计：Python 参考文件

本设计对应 `.scratch/language-idioms-python/requirements.md` 的「范围内」前两条：新增 `plugin/skills/language-idioms/references/python.md`，更新 `SKILL.md` 的 description。评测用例归阶段 4，本文不设计。

## 1. 设计范围

设计对象是 `plugin/skills/language-idioms/references/python.md` 的完整内容，以及 `plugin/skills/language-idioms/SKILL.md` 的一行 description。

需求与上层设计的依据：

- `requirements.md`：Status `ready`。核对基准 CPython 3.13，覆盖 3.11 及以上，只覆盖 CPython，内容分三层。
- `nonfunctional-requirements.md`：Status `ready`，结论为不涉及。
- `architecture-design.md`、`high-level-design.md`：Status `frozen`，两层的结论都是不适用；本设计不改变技能结构、模块边界或依赖方向。

## 2. 上层约束的承接

架构层与高层层均判不适用，与本设计有关的约束只有需求文档里的三条：格式与 `erlang.md` 一致、事实来源限官方文档与 PEP、核对基准 CPython 3.13。逐条承接如下：

- 格式：第 3 节定义文档结构，与 `references/erlang.md` 相同。
- 来源：第 10 节定义取舍流程；每条条目的来源记录在本文档里，`python.md` 正文不写 URL（与 `erlang.md` 一致），验收时按本文档追溯。
- 版本：每条条目的「版本条件」字段承接；文件头写明核对版本与复核要求。

本设计不改动任何全局设计文档。

## 3. 文档接口

`python.md` 的对外形态，即模型读取时看到的结构：

- 路径：`plugin/skills/language-idioms/references/python.md`。
- 文件头：`# Python` 标题，下一段写核对版本、复核要求、分组说明，措辞同 `erlang.md`：
  「按 CPython 3.13.7 核对；带版本条件的条目保留版本条件；覆盖 3.11 及以上；其他版本使用前需复核。条目按组排列，每组对应 `SKILL.md` 三档判据的一档；转述或引用条目时保留它所在组的档位。」
- 条目目录：一段「**条目目录**（按组；条目名就是各节标题）」，每组一行，列出该组全部条目名，用全角竖线「｜」分隔（条目名内部可能含顿号与分号，不能用这两者分隔）。
- 四个组标题，与 `erlang.md` 逐字一致：
  - `## 第一档 A：会出错或丢数据`
  - `## 第一档 B：只是性能退化`
  - `## 第二档：默认做法`
  - `## 第三档：设计时考虑`
- 每条：`### 条目名`，正文固定三段「事实：」「判据：」「后果：」，可带代码块。版本条件不单独成行：版本条件不是「无」时，作为「事实」段的第一句写出版本范围（例如「3.12 起……」）。

`SKILL.md` 的改动只有 description 一行，见第 12 节。

## 4. 条目字段与输入输出契约

每条条目由五个字段组成：

- **条目名**：中文描述式，句子里带机制事实；做法同 `erlang.md`（例如「guard 里出错只返回 false，不抛异常」）。条目名是设计与实施计划引用判据时的定位符，必须稳定；同一机制只用一个名字。
- **事实**：机制事实，必须有官方文档或 PEP 原文支撑。写清「会发生什么」，不写建议。
- **判据**：用祈使句给出明确的写法选择，不写「注意」「尽量」。语气与所在档位对应：第一档 A 用明确的强制或禁止表述（「禁止」「必须」「一律」「不要」等，或用祈使句直接给出正确写法）；第一档 B 用「默认……；有实测依据时例外」；第二档用「默认……」；第三档用「考虑……」。不要求判据以固定词开头。
- **后果**：违反判据后会发生什么，与档位对应（出错、性能退化、偏离惯例、设计代价）。
- **版本条件**：该条生效或变化的版本范围；没有就是「无」。`python.md` 里并入「事实」段第一句，不单独成行。

`python.md` 正文不写来源字段；来源只记录在本设计文档里，供验收与后续复核追溯。

## 5. 错误表达

文档没有运行时错误。内容层面的错误按以下方式处理：

- 事实找不到官方文档或 PEP 原文支撑：不写进 `python.md`；本设计里也不列。
- 事实只有本机实测、没有官方原文：不作为条目；若机制组合值得保留，事实以官方原文为界，实测部分不写。
- 来源链接在本设计里给出；实施时发现链接失效，按「核对状态」回查官方文档，查不到就删除该条并在实施记录里说明。

## 6. 并发安全

不适用。文档是只读的静态内容，没有共享状态。

## 7. 接口宽度

- 条目总数：第一档 A 86 条，第一档 B 9 条，第二档 14 条，第三档 18 条，合计 127 条。
- 条目目录每行长度不做硬性限制；单条条目名控制在一句话内，不写成段落。
- 「公开符号 20 个」等面向代码模块的宽度定义不适用于本文档。

## 8. 数据结构

条目的数据结构固定为第 4 节的五个字段，不允许增加字段。分组结构固定为三个档位、四个组（第一档分 A、B）。组内条目按主题排列，顺序为：

1. 作用域与闭包
2. 可变性与拷贝
3. 迭代与生成器
4. 比较与 hash
5. 异常
6. 数值
7. 序列
8. 运行时与并发
9. 标准库（datetime、decimal、json、re、导入系统、编码与文件 IO、路径）

条目目录与正文使用同一顺序。同一主题内以「条目清单」的排列顺序为准；个别条目（如资源管理与 dataclass）在清单里靠近它们的主题段。

## 9. 状态与转换

无状态。文档不随运行变化。

## 10. 算法与判断顺序

条目从候选到定稿按以下顺序判断：

1. **有官方原文**：机制事实必须能在 CPython 官方文档或 PEP 里找到直接陈述。找不到的不写。
2. **定档**：按违反后的后果定档。会出错、崩溃、静默走错分支、丢数据或有稳定性风险 → 第一档 A；只是性能退化 → 第一档 B；不出错但不符合官方惯例 → 第二档；只提供机制事实与代价、是否采用由设计决定 → 第三档。
3. **合并同机制**：同一机制分散在多个候选里时合并为一条，事实写全。例如 `datetime.now()` 与 `utcnow()` 合并；`gc.disable()` 与 `gc.collect()` 重入合并。
4. **删低判据价值**：纯版本公告、与写法判断无关的条目删除（PEP 684、PEP 669、worker 数、`re.PatternError` 改名等）。
5. **判据可执行**：每条判据必须能落到一个具体写法选择上；只陈述事实、没有可执行判据的候选不进条目。

## 11. 错误处理

见第 5 节。本设计不涉及其他错误来源。

## 12. 模块内部抽象

无。产物是 Markdown 文档，不声明接口、回调或类型参数，没有配置项，也没有预留扩展点。

## 13. 非功能约束的详细层应对

`nonfunctional-requirements.md` 的结论是本需求不涉及非功能约束，本层无对应手段。

## 14. 模式名与设计手法

条目正文出现的「缓存」「惰性求值」「工厂函数」是对语言机制或文档事实的描述，不是本设计采用的设计手法。本设计不把任何模式名当作要求。

## 15. 层级分界

本设计的产品就是语言判据清单，条目的事实与判据是设计产物本身，不属于「设计文档越界写语言规则」：判据 15 约束的是设计文档引用语言规则时应写条目名，而本需求的产出物正是这些条目。格式与档位定义引用 `SKILL.md` 和 `references/erlang.md`，不重新定义。不越界写架构、高层或需求内容。

## 附：`SKILL.md` 的改动

只改 frontmatter 的 description 一行：

改前：

```
description: 当要按目标语言的机制事实与惯例写代码、判断某种写法会不会出错或只是性能退化时使用；当前语言：Erlang（OTP 29）。
```

改后：

```
description: 当要按目标语言的机制事实与惯例写代码、判断某种写法会不会出错或只是性能退化时使用；当前语言：Erlang（OTP 29）、Python（3.13）。
```

正文「怎么用」一节不改：它已写明按项目目标语言读 `references/<language>.md`。

---

# 条目清单

以下逐条给出设计定稿。每条列为：版本条件、事实、判据、后果、来源。`python.md` 正文按此写成三段式；来源只在本设计里保留。

## 第一档 A：会出错或丢数据

### 函数内任何位置给名字赋值，整个函数内该名字都是局部变量，赋值前读取抛 UnboundLocalError

- 版本条件：无
- 事实：名字是否局部由整个代码块的绑定操作决定；块内任何位置给某名字赋值，块内所有使用都指向当前块的局部绑定。函数作用域中在绑定之前使用该名字抛 `UnboundLocalError`（`NameError` 的子类），即使外层存在同名全局变量。
- 判据：禁止在函数里先读取一个稍后被赋值的同名变量；要读写外层同名变量，声明 `global` 或 `nonlocal`，或者换一个名字。
- 后果：运行时抛 `UnboundLocalError`。
- 来源：[Language Reference 4.2.2 Resolution of names](https://docs.python.org/3.13/reference/executionmodel.html#resolution-of-names)；[Programming FAQ](https://docs.python.org/3.13/faq/programming.html#faq-unboundlocalerror)

### 在函数内修改全局变量必须声明 global，漏写时静默创建同名局部变量

- 版本条件：无
- 事实：`global` 让列出的名字绑定到顶层命名空间；没有 `global` 时，函数内对名字赋值创建局部变量。`global` 作用于整个当前作用域，在声明之前使用或赋值同一名字抛 `SyntaxError`；只引用全局变量不需要声明。
- 判据：要修改模块级状态时在函数体开头声明 `global`；只读全局名不声明。
- 后果：漏写 `global` 时全局变量不变、函数内多出一个同名局部变量，属于静默错误；声明在使用之后则编译期 `SyntaxError`。
- 来源：[Language Reference 4.2.2](https://docs.python.org/3.13/reference/executionmodel.html#resolution-of-names)；[7.12 The global statement](https://docs.python.org/3.13/reference/simple_stmts.html#the-global-statement)

### nonlocal 只能绑定已存在的外层函数变量，找不到时编译期抛 SyntaxError

- 版本条件：3.12 起类型参数禁止被 `nonlocal` 重绑定（PEP 695）
- 事实：`nonlocal` 使名字指代最近外层函数作用域中先前绑定的变量；外层函数作用域里不存在该名字时编译期抛 `SyntaxError`。`nonlocal` 不能绑定模块级名字。
- 判据：嵌套函数修改外层函数的局部变量用 `nonlocal`；修改模块级变量用 `global`，不要指望 `nonlocal` 越过函数边界。
- 后果：作用域写错直接编译失败；用 `global` 代替 `nonlocal` 会改到全局变量而不是外层局部变量，静默改变程序状态。
- 来源：[Language Reference 7.13 The nonlocal statement](https://docs.python.org/3.13/reference/simple_stmts.html#the-nonlocal-statement)

### 闭包按变量捕获而不是按值，循环中创建的闭包都读到最后一次迭代的值

- 版本条件：无
- 事实：内层函数引用外层作用域的名字，调用时才解析当前绑定；循环里创建的多个 lambda 或普通函数共享同一个循环变量，循环结束后都看到最后一次迭代的值。改变外层变量后，已创建的闭包结果随之改变。
- 判据：循环中创建闭包时用默认参数绑定当前值（`lambda n=x: n**2`），或用工厂函数把值包进独立作用域。
- 后果：所有闭包返回同一个最终值，不报错。
- 来源：[Programming FAQ](https://docs.python.org/3.13/faq/programming.html#why-do-lambdas-defined-in-a-loop-with-different-values-all-return-the-same-result)

### 类块作用域不延伸到方法和 comprehension，类体里的 comprehension 引用类变量抛 NameError

- 版本条件：3.12 起 annotation scope 可以访问外层类作用域（PEP 695）；3.13 起类型参数默认值也使用 annotation scope（PEP 696）
- 事实：类定义块中定义的名字只在该类块内可见；方法体、comprehension 和生成器表达式是独立代码块，看不到类作用域里的名字，类体顶层直接引用则可以。
- 判据：类体里的 comprehension 不要直接引用类属性；把值先赋给类体局部变量，或把逻辑移入方法、显式传参。
- 后果：`NameError`。
- 来源：[Language Reference 4.2.2 Resolution of names](https://docs.python.org/3.13/reference/executionmodel.html#resolution-of-names)、[4.2.3 Annotation scopes](https://docs.python.org/3.13/reference/executionmodel.html#annotation-scopes)

### 3.13 起 locals() 在函数内返回独立快照，修改返回值不再影响局部变量

- 版本条件：3.13 起（PEP 667）；3.13 前行为依赖实现且不可靠
- 事实：3.13 起 `locals()` 在函数、生成器、协程、comprehension 等优化作用域返回当前局部变量的独立快照；修改快照不影响局部变量。未显式传命名空间的 `exec()`/`eval()` 同样面向独立快照执行。
- 判据：禁止用 `locals()` 的返回值修改局部变量；动态执行代码时显式传入一个 dict 作为命名空间。
- 后果：修改静默不生效，代码看似执行、变量没变。
- 来源：[What's New in Python 3.13](https://docs.python.org/3.13/whatsnew/3.13.html#whatsnew313-locals-semantics)；[PEP 667](https://peps.python.org/pep-0667/)

### 默认参数在 def 执行时求值一次，可变默认值被所有调用共享

- 版本条件：无
- 事实：默认值表达式在函数定义时求值一次并保存在函数对象里，之后每次调用复用同一个对象。可变默认值在前一次调用中被修改后，下一次调用会看到这些修改。
- 判据：默认值写 `None`，在函数体内判断并创建新的容器；确实要做缓存时才使用可变默认值。
- 后果：跨调用状态泄漏，不报错。
- 来源：[Programming FAQ](https://docs.python.org/3.13/faq/programming.html#why-are-default-values-shared-between-objects)；[Tutorial 4.9.1](https://docs.python.org/3.13/tutorial/controlflow.html#default-argument-values)

### 赋值不复制对象，原地修改通过两个名字都可见

- 版本条件：无
- 事实：赋值只在目标名字和对象之间建立绑定，`y = x` 不复制。对象可变时，通过任一名字修改内容，另一个名字看到修改。
- 判据：需要独立副本时显式复制（`copy.copy`、`copy.deepcopy`、`list.copy()`、`dict.copy()`、`s[:]`）。
- 后果：修改「副本」时原件一起变，静默的数据串扰。
- 来源：[copy 模块文档](https://docs.python.org/3.13/library/copy.html)；[Programming FAQ](https://docs.python.org/3.13/faq/programming.html#why-did-changing-list-y-also-change-list-x)

### 浅拷贝只复制外层容器，深拷贝递归复制但会原样返回模块、函数和类

- 版本条件：3.13 新增 `copy.replace()`，其他行为无变化
- 事实：浅拷贝新建复合对象后，向其中插入原对象各元素的引用；深拷贝递归复制元素，用 memo 处理递归引用。`module`、函数、类等类型不复制，函数和类「复制」时原样返回。`list.copy()`、`dict.copy()`、`set.copy()`、`sequence[:]` 都是浅拷贝。
- 判据：嵌套可变结构需要独立副本时用 `deepcopy`；只是复制外层时用浅拷贝，并清楚内层仍共享。
- 后果：把浅拷贝当深拷贝使用，修改内层对象会同时改到「副本」，不报错。
- 来源：[copy 模块文档](https://docs.python.org/3.13/library/copy.html)；[Programming FAQ](https://docs.python.org/3.13/faq/programming.html#how-do-i-copy-an-object-in-python)

### 列表乘法只重复元素引用，[[]] * 3 的三个元素是同一个列表

- 版本条件：无
- 事实：`s * n` 把 `s` 的元素引用重复 n 次，不复制元素；`n < 0` 视为 0。元素是可变对象时，所有位置共享同一对象。官方文档明确称这一点「often haunts new Python programmers」。
- 判据：嵌套结构用 `[[] for _ in range(n)]` 或逐个创建，不要用 `*` 复制含可变元素的列表。
- 后果：修改其中一行，所有行同时变化，静默。
- 来源：[Built-in Types Common Sequence Operations](https://docs.python.org/3.13/builtins/stdtypes.html#common-sequence-operations)；[Programming FAQ](https://docs.python.org/3.13/faq/programming.html#how-do-i-create-a-multidimensional-list)

### 定义 __eq__ 不定义 __hash__ 会让实例不可 hash，可变对象不能作 dict 键

- 版本条件：无
- 事实：类定义 `__eq__` 但没有定义 `__hash__` 时，`__hash__` 被隐式设为 `None`，实例调用 `hash()` 或用作 dict 键、set 元素时抛 `TypeError`。可变对象若实现 `__eq__` 就不应实现 `__hash__`，因为修改后 hash 变化会把键放进错误的桶。`list`、`dict`、`set` 不可 hash；`tuple` 只有元素全 hashable 才可 hash。
- 判据：值相等的不可变类同时定义 `__eq__` 与 `__hash__`；可变的值类型不要作 dict 键或 set 元素；复合键用元素全 hashable 的 tuple。
- 后果：实例作为键时抛 `TypeError`；强行给可变对象定义 hash，对象修改后键再也找不到。
- 来源：[Data Model object.__hash__](https://docs.python.org/3.13/reference/datamodel.html#object.__hash__)；[glossary hashable](https://docs.python.org/3.13/glossary.html#term-hashable)

### += 对可变对象原地修改，tuple 内 list 的 += 先修改再抛 TypeError

- 版本条件：无
- 事实：增强赋值尽可能原地执行；`a_list += [1]` 原地修改列表，而 `some_tuple += (...)` 创建新对象。对 `t[0] += [1]`（t 是 tuple、t[0] 是 list）：先原地改掉列表，再向 `t[0]` 写回结果时因 tuple 不可赋值抛 `TypeError`，此时列表修改已经发生。
- 判据：不要在 tuple 容器里对可变元素做增强赋值；需要修改时先把 list 取出，或改用 list 作容器。
- 后果：抛 `TypeError` 的同时数据已被修改，异常处理中看到的对象状态与预期不符。
- 来源：[Language Reference 7.2.1 Augmented assignment](https://docs.python.org/3.13/reference/simple_stmts.html#augmented-assignment-statements)

### 迭代器是一次性的，耗尽后再迭代得到空结果

- 版本条件：无（free-threaded CPython 自 3.13 起不保证迭代器操作的线程安全）
- 事实：容器每次 `iter()` 或用于 `for` 都产生新的迭代器；迭代器的 `__iter__` 返回自身，`__next__` 耗尽后继续抛 `StopIteration`。对已耗尽的迭代器再次调用 `iter()` 返回同一个对象，后续遍历看起来像空容器。
- 判据：结果需要多次遍历时先 `list()` 物化；把迭代器当一次性数据流设计。
- 后果：第二次遍历静默得到空结果，漏数据处理。
- 来源：[Built-in Types Iterator Types](https://docs.python.org/3.13/builtins/stdtypes.html#iterator-types)

### 生成器函数调用只创建对象，第一次 next 才执行；生成器内泄漏的 StopIteration 从 3.7 起转为 RuntimeError

- 版本条件：PEP 479 自 3.7 起默认；3.13 起 `close()` 返回生成器 return 的值
- 事实：生成器函数体在首次 `next()` 时开始执行，在 `yield` 处挂起并保留局部状态；生成器对象只能迭代一次。即将冒出生成器帧的 `StopIteration` 被替换为 `RuntimeError`。
- 判据：用 `return` 结束生成器，不要在生成器内 `raise StopIteration`；需要重复遍历时先物化。
- 后果：生成器内裸 `next()` 耗尽或误 `raise StopIteration` 会变成 `RuntimeError`；第二次遍历为空。
- 来源：[Data Model 3.2.8.3 Generator functions](https://docs.python.org/3.13/reference/datamodel.html#generator-functions)；[Generator-iterator methods](https://docs.python.org/3.13/reference/expressions.html#generator-iterator-methods)；[PEP 479](https://peps.python.org/pep-0479/)

### 迭代 dict 时增删条目可能抛 RuntimeError，也可能静默漏掉条目

- 版本条件：3.12 起补充了 tracing 下迭代 `locals()` 的场景
- 事实：官方文档明确写道：在迭代 dict 视图的同时增加或删除条目，可能抛 `RuntimeError`，也可能无法遍历到所有条目。
- 判据：迭代前用 `list(d)`、`list(d.items())` 或 `d.copy()` 取快照；删除时先收集键再统一删除。
- 后果：运行时 `RuntimeError`，或静默漏项。
- 来源：[Built-in Types Dictionary view objects](https://docs.python.org/3.13/builtins/stdtypes.html#dict-views)；[What's New in Python 3.12](https://docs.python.org/3.13/whatsnew/3.12.html)

### 迭代 list 时增删元素不报错，迭代器按下标前进会跳过元素

- 版本条件：无
- 事实：可变序列的正向与反向迭代器按下标访问元素，底层序列被修改时下标仍继续前进，只在遇到 `IndexError`/`StopIteration` 时终止；删除当前元素前后的元素会导致跳过。
- 判据：迭代中增删元素时遍历 `list(xs)` 副本，或用 comprehension 构建新列表。
- 后果：部分元素被跳过，不报错，静默漏处理。
- 来源：[Built-in Types Common Sequence Operations](https://docs.python.org/3.13/builtins/stdtypes.html#common-sequence-operations)；[Tutorial 4.2](https://docs.python.org/3.13/tutorial/controlflow.html#for-statements)

### zip 与 map 返回一次性迭代器，zip 默认在最短输入耗尽时静默截断

- 版本条件：`zip(strict=)` 自 3.10 起
- 事实：`zip()` 返回元组迭代器，默认在最短的可迭代对象耗尽时停止；`map()` 多输入时同样以最短为准；两者遍历一次后耗尽。`zip(strict=True)` 在长度不一致时抛 `ValueError`。官方文档明确警告：不用 `strict=True` 时，长度不一致的 bug 会被静默。
- 判据：假定等长时使用 `zip(..., strict=True)`；结果需要多次遍历时先 `list()`。
- 后果：默认行为静默丢弃较长输入的多余元素，数据不完整。
- 来源：[Built-in Functions zip](https://docs.python.org/3.13/builtins/functions.html#zip)、[map](https://docs.python.org/3.13/builtins/functions.html#map)

### is 比较对象身份、== 比较值；None 一律用 is / is not，if x 不能代替 if x is not None

- 版本条件：无
- 事实：`x is y` 当且仅当 x 与 y 是同一个对象；`==` 调用类型的比较方法。`None` 和 `NotImplemented` 是单例，语言参考与 PEP 8 都要求单例比较用 `is` / `is not`。PEP 8 同时警告：真正想表达 `x is not None` 时不要写 `if x`，因为空容器、空字符串、0 可能是假值。
- 判据：禁止用 `is` 比较数字、字符串、容器内容；`None` 写 `is None`；语义是「非 None」时必须写 `if x is not None`，语义是「有内容/真值」时才写 `if x`。
- 后果：值相等但对象不同时 `is` 为 False，静默走错分支；`if x` 把假值当成 None。
- 来源：[Language Reference 6.10.1](https://docs.python.org/3.13/reference/expressions.html#value-comparisons)、[6.10.3 Identity comparisons](https://docs.python.org/3.13/reference/expressions.html#identity-comparisons)；[PEP 8](https://peps.python.org/pep-0008/#programming-recommendations)

### CPython 缓存 -5 到 256 的整数、可能驻留字符串，但语言不保证相同字面量共享对象

- 版本条件：无（CPython 实现细节，语言规范不承诺）
- 事实：CPython 为 -5 到 256 的整数保存对象数组，在该范围创建 int 会返回现有对象；名字通常被自动驻留，`sys.intern()` 可显式驻留字符串。但语言参考明确：相同值的字面量多次求值，可能得到同一个对象，也可能得到不同对象。
- 判据：禁止依赖 `is` 判断值相等；需要减少字符串比较开销时使用 `sys.intern`，而不是假设字面量自动驻留。
- 后果：小整数或字面量场景下 `is` 偶然为 True，换一个值或构造方式后变成 False。
- 来源：[C API PyLong_FromLong](https://docs.python.org/3.13/c-api/long.html#c.PyLong_FromLong)；[Language Reference 6.2.2 Literals](https://docs.python.org/3.13/reference/expressions.html#literals)；[sys.intern](https://docs.python.org/3.13/library/sys.html#sys.intern)

### NaN 不等于自身，容器对同一 NaN 对象按身份短路，dict 中以 NaN 为键的查找依赖对象身份

- 版本条件：无
- 事实：`float('NaN')` 与任何数（包括自己）的有序比较都为 False，`x == x` 为 False。内建容器通常假定相同对象等于自身，比较容器时绕过相等测试；这使同一个 NaN 对象作 dict 键可以查到，用另一个同值 NaN 对象作键查不到。
- 判据：用 `math.isnan` / `Decimal.is_nan()` 检测 NaN；不要用 `==`、`!=`、`in` 判断 NaN；dict 键避免使用 NaN。
- 后果：NaN 相等比较永远为 False，去重和查找静默失败。
- 来源：[Language Reference 6.10.1 Value comparisons](https://docs.python.org/3.13/reference/expressions.html#value-comparisons)

### bool 是 int 的子类，True 与 1、False 与 0 是同一个 dict 键

- 版本条件：3.12 起对 bool 使用 `~` 弃用，3.16 起报错
- 事实：`bool` 是 `int` 的子类；`True == 1`、`hash(True) == hash(1)`，dict 中 `1` 与 `True` 指向同一条目。官方文档明确说依赖这一点被 discouraged。
- 判据：禁止把 `True`/`False` 与 `1`/`0` 当作不同的 dict 键或 set 元素混用；需要整数语义时显式转换。
- 后果：`{1: 'a', True: 'b'}` 实际只有一个键，后写覆盖前值，静默。
- 来源：[Built-in Types Boolean Type](https://docs.python.org/3.13/builtins/stdtypes.html#boolean-type-bool)；[Mapping Types dict](https://docs.python.org/3.13/builtins/stdtypes.html#typesmapping)

### except 子句按书写顺序匹配第一个，父类在前会截获子类异常

- 版本条件：无
- 事实：异常发生时按顺序检查 except 子句，第一个匹配的生效；匹配条件是异常对象的类或其非虚基类与 except 表达式一致。无表达式的 except 必须放在最后。
- 判据：具体异常写在前面、一般异常写在后面；不要把父类 handler 放在子类 handler 之前。
- 后果：子类异常被父类分支吃掉，具体的处理逻辑永远不执行。
- 来源：[Language Reference 8.4.1 except clause](https://docs.python.org/3.13/reference/compound_stmts.html#except-clause)

### 裸 except 捕获 BaseException，会吞掉 SystemExit、KeyboardInterrupt 与 GeneratorExit

- 版本条件：无
- 事实：裸 `except:` 等价于 `except BaseException:`；`SystemExit`、`KeyboardInterrupt`、`GeneratorExit` 直接继承 `BaseException`。PEP 8 明确说裸 except 会捕获这些异常，使程序难以用 Ctrl-C 中断，并可能掩盖其它问题。
- 判据：禁止裸 except；兜底写 `except Exception`；清理逻辑用 `try/finally` 或 `with`；自定义异常继承 `Exception`。
- 后果：Ctrl-C 和 `sys.exit()` 被吞掉；真正的错误被掩盖。
- 来源：[Built-in Exceptions Base classes](https://docs.python.org/3.13/builtins/exceptions.html#base-classes)；[PEP 8](https://peps.python.org/pep-0008/)

### except 的 as 目标在块结束时被删除，块外引用得到 NameError 或 UnboundLocalError

- 版本条件：无
- 事实：`except E as N:` 在块结束时相当于执行 `finally: del N`；官方解释是异常对象带 traceback 会与栈帧形成引用环。函数内块外引用 N 时抛 `UnboundLocalError`。
- 判据：需要在 except 块外保留异常时写 `except E as e: saved = e`，或保存字符串/属性。
- 后果：块外引用抛 `NameError`/`UnboundLocalError`；日志里拿不到异常对象。
- 来源：[Language Reference 8.4.1 except clause](https://docs.python.org/3.13/reference/compound_stmts.html#except-clause)

### finally 里的 return、break、continue 会丢弃正在传播的异常，finally 的 return 还会覆盖 try 的 return

- 版本条件：3.8 起 finally 中 `continue` 合法
- 事实：未处理的异常先被暂存，finally 执行完后重抛；如果 finally 执行 `return`、`break` 或 `continue`，暂存的异常被丢弃。函数返回值由最后执行的 return 决定，因此 finally 中的 return 总是胜出。
- 判据：禁止在 finally 中写 return/break/continue；finally 只做清理。
- 后果：异常被静默吞掉，调用方看到「正常返回」。
- 来源：[Language Reference 8.4.4 finally clause](https://docs.python.org/3.13/reference/compound_stmts.html#finally-clause)

### except* 处理异常组，不能与 except 混用，块内禁止 return/break/continue

- 版本条件：3.11 引入（PEP 654）；3.12 与 3.11.4 起修正了单异常重新抛出的包装行为
- 事实：`except*` 只处理 `BaseExceptionGroup` 实例；同一个 `try` 中不能混用 `except` 与 `except*`；`except*` 块内禁止 `break`、`continue`、`return`；匹配到的非异常组异常会被包装成 `ExceptionGroup`。
- 判据：处理并发/批量错误用 `except*`；块内只做记录与局部处理，控制流放到块外或 finally。
- 后果：混用与块内 return 是编译期 `SyntaxError`；未匹配异常仍会向外抛。
- 来源：[Language Reference 8.4.2 except* clause](https://docs.python.org/3.13/reference/compound_stmts.html#except-star-clause)；[PEP 654](https://peps.python.org/pep-0654/)

### int / int 的真除法返回 float，// 向下取整，% 的结果与除数同号

- 版本条件：Python 3 起 `/` 即真除法
- 事实：整数与整数做 `/` 返回 float；`//` 对 int 返回 int，结果是数学除法后应用 floor，负数向负无穷取整（`-1 // 2 == -1`）；`%` 的结果符号与第二操作数一致（或为零），`divmod` 与 `//`、`%` 一致。
- 判据：负数取整/取模不要按 C 的截断语义推断；需要向零截断用 `math.trunc` 或 `int()`。
- 后果：结果与直觉差一或符号相反，不报错。
- 来源：[Language Reference 6.7 Binary arithmetic](https://docs.python.org/3.13/reference/expressions.html#binary-arithmetic-operations)；[Programming FAQ](https://docs.python.org/3.13/faq/programming.html#why-does-22-10-return-3)

### 浮点数不能精确表示大多数十进制小数，不要用 == 比较浮点结果

- 版本条件：无
- 事实：float 是二进制浮点，大多数十进制小数无法精确表示；`0.1 + 0.1 + 0.1 == 0.3` 为 False，预先 `round` 也不能修复。官方给出 `math.isclose()` 用于比较不精确值。
- 判据：禁止用 `==`/`!=` 比较浮点运算结果；用 `math.isclose`、整数化或 `Decimal`。
- 后果：数学上相等的计算结果被判为不等，分支静默走错。
- 来源：[Tutorial 15 Floating-Point Arithmetic](https://docs.python.org/3.13/tutorial/floatingpoint.html)

### round 在恰好平分时向偶数舍入，浮点输入还可能给出与十进制直觉不符的结果

- 版本条件：无
- 事实：`round()` 在距离两个倍数相等时向偶数舍入（`round(0.5) == 0`、`round(2.5) == 2`）；由于浮点表示误差，`round(2.675, 2)` 得到 `2.67`，官方明确说这不是 bug。
- 判据：不要用 `round` 实现商业口径的「四舍五入」；金额和精度要求用 `Decimal.quantize` 并显式指定舍入模式。
- 后果：金额差一分、统计值偏差，不报错。
- 来源：[Built-in Functions round](https://docs.python.org/3.13/builtins/functions.html#round)；[Tutorial 15](https://docs.python.org/3.13/tutorial/floatingpoint.html)

### 从 float 构造 Decimal 会带入二进制误差，Decimal 与 float 混用算术抛 TypeError、比较为 False

- 版本条件：无
- 事实：`Decimal('3.14')` 保存十进制 3.14，`Decimal(3.14)` 得到 float 3.14 的精确二进制展开。`Decimal` 与 `float` 做算术抛 `TypeError`；比较是精确比较，`Decimal('0.1') == 0.1` 为 False。
- 判据：金额、比率等十进制值从字符串或整数构造，禁止从 float 构造或与 float 混合运算；必须转换 float 时用 `Decimal.from_float()` 明示语义。
- 后果：以为得到 0.1，实际得到长串二进制近似值；相等比较静默为 False；混合算术运行时抛 `TypeError`。
- 来源：[decimal 模块 Decimal](https://docs.python.org/3.13/library/decimal.html#decimal.Decimal)；[Mixed-type comparisons](https://docs.python.org/3.13/library/decimal.html#decimal.Decimal)

### int 与 str 的十进制转换默认限制 4300 位，超限抛 ValueError

- 版本条件：3.11 起
- 事实：CPython 对 int 与 str 的十进制转换设置全局长度限制以缓解拒绝服务攻击；十六进制、八进制、二进制转换不受限；默认上限是 4300 位，超限抛 `ValueError`。
- 判据：处理超长整数的日志、JSON、序列化前评估位数，或显式调整限制；内部数据优先用 2 的幂进制。
- 后果：原本能运行的整数转字符串在 3.11+ 抛 `ValueError`。
- 来源：[What's New in Python 3.11](https://docs.python.org/3.13/whatsnew/3.11.html)；[Built-in Types Integer string conversion](https://docs.python.org/3.13/builtins/stdtypes.html#int-max-str-digits)

### int(float) 向零截断而非舍入，float(int) 超出范围抛 OverflowError

- 版本条件：无
- 事实：`int(float)` 丢弃小数部分（向零截断），与 `round`、`math.floor` 不同；`float(int)` 超出 float 范围时抛 `OverflowError`。
- 判据：不要把 `int()` 当舍入函数；需要舍入用 `round`，需要向负无穷/正无穷取整用 `math.floor`/`math.ceil`。
- 后果：`int(float)` 与 `round` 结果不同，静默差一。
- 来源：[Built-in Types Numeric Types](https://docs.python.org/3.13/builtins/stdtypes.html#typesnumeric)；[Built-in Functions int](https://docs.python.org/3.13/builtins/functions.html#int)

### list.sort 原地修改并返回 None，sorted 返回新列表

- 版本条件：无
- 事实：`list.sort()` 原地排序并返回 `None`；`sorted(iterable)` 返回新的排序列表。标准库中原地修改对象的方法都返回 `None`。
- 判据：需要新列表用 `sorted()`；永远不要使用 `sort()` 的返回值。
- 后果：变量变成 `None`，后续操作抛 `TypeError`；或误以为排序没生效而重复排序。
- 来源：[Built-in Types list.sort](https://docs.python.org/3.13/builtins/stdtypes.html#list.sort)；[Built-in Functions sorted](https://docs.python.org/3.13/builtins/functions.html#sorted)

### 排序过程中比较或 key 抛异常会让列表停留在部分修改状态

- 版本条件：无
- 事实：`list.sort()` 不抑制异常；任何比较操作失败时整个排序失败，列表「will likely be left in a partially modified state」。
- 判据：保证 key 与比较对所有元素都能执行；排序前保留副本以便失败回滚。
- 后果：排序失败后列表既不是原序也不是有序，数据状态不一致。
- 来源：[Built-in Types list.sort](https://docs.python.org/3.13/builtins/stdtypes.html#list.sort)

### 切片越界会静默截断到合法范围，步长为 0 抛 ValueError

- 版本条件：无
- 事实：切片的 i、j 小于 -len 按 0 处理，大于 len 按 len 处理；i >= j 得到空序列，这些情况都不报错。步长不能为 0（抛 `ValueError: slice step cannot be zero`）。
- 判据：依赖越界切片做边界截断是安全的，但不要假设切片一定返回非空；步长由变量计算时要保证非零。
- 后果：越界切片静默变短或为空；步长为 0 抛 `ValueError`。
- 来源：[Built-in Types Common Sequence Operations](https://docs.python.org/3.13/builtins/stdtypes.html#common-sequence-operations)

### 协程函数只创建协程对象，没 await 或调度时函数体不执行

- 版本条件：无
- 事实：调用 `async def` 函数只得到协程对象；既不 `await` 也不 `asyncio.create_task()` 调度时，协程体不会运行。asyncio 会发出 `RuntimeWarning: coroutine was never awaited`。
- 判据：禁止把 `coro()` 单独写一行当作启动了任务；要么 `await coro()`，要么 `asyncio.create_task(coro())` 并保存返回的 Task。
- 后果：协程体静默不执行，主流程照常继续。
- 来源：[Developing with asyncio](https://docs.python.org/3.13/library/asyncio-dev.html#detect-never-awaited-coroutines)

### Task 只被事件循环弱引用，没保存强引用会在完成前被 GC

- 版本条件：无
- 事实：事件循环只保留对 Task 的弱引用；没有被其他对象引用的 Task 可能在完成之前的任何时刻被垃圾回收。文档要求保存 Task 的引用。
- 判据：默认用 `asyncio.TaskGroup` 管理一组相关任务；fire-and-forget 任务必须把 Task 存进集合，并在完成回调里移除。
- 后果：后台任务中途消失，结果和异常都不出现，也没有任何报错。
- 来源：[asyncio Task documentation](https://docs.python.org/3.13/library/asyncio-task.html#asyncio.create_task)

### asyncio.run 不能在已有事件循环运行的同一线程里调用

- 版本条件：无
- 事实：`asyncio.run()` 文档明确写明，同一线程中另一个 asyncio 事件循环正在运行时不能调用它；`asyncio.Runner.run()` 有相同的限制。
- 判据：禁止在协程内部或已运行循环的线程里调用 `asyncio.run()`；嵌套场景直接 `await` 子协程，或把入口放到另一个线程/进程。
- 后果：嵌套的 `asyncio.run()` 直接失败，程序在调用处中断。
- 来源：[asyncio runners](https://docs.python.org/3.13/library/asyncio-runner.html#asyncio.run)

### asyncio.run() 作为程序入口只调用一次，循环关闭后不再使用 asyncio 对象

- 版本条件：无
- 事实：官方建议把 `asyncio.run()` 作为主入口并且只调用一次；函数返回时关闭事件循环并 finalize 异步生成器。此后在已关闭的循环上创建 Task 抛 `RuntimeError: Event loop is closed`，旧循环的 asyncio 对象不应再使用。
- 判据：禁止在循环关闭后使用 asyncio 对象；需要在同一进程多次执行异步逻辑时用 `asyncio.Runner` 复用循环，而不是反复调用 `run()`。
- 后果：循环关闭后再使用旧循环抛 `RuntimeError`，不会得到可用的执行结果。
- 来源：[asyncio.run()](https://docs.python.org/3.13/library/asyncio-runner.html#asyncio.run)

### asyncio 对象几乎都不是线程安全的，跨线程必须走线程安全入口

- 版本条件：无
- 事实：事件循环在它所在的线程里执行所有回调和 Task；asyncio 的绝大多数对象不是线程安全的。从其他 OS 线程调度回调必须用 `loop.call_soon_threadsafe()`，调度协程必须用 `asyncio.run_coroutine_threadsafe()`。
- 判据：禁止从其他线程直接调用 `loop.call_soon()`、`task.cancel()` 等；跨线程一律走线程安全入口。
- 后果：事件循环内部状态出现竞态；debug 模式下表现为异常，生产模式下表现为偶发错误或挂起。
- 来源：[Developing with asyncio](https://docs.python.org/3.13/library/asyncio-dev.html#concurrency-and-multithreading)

### 信号处理只在主线程，事件循环的 add_signal_handler 同此限制

- 版本条件：asyncio 的信号处理只支持 Unix
- 事实：Python 信号处理函数总在主线程执行；`loop.add_signal_handler()` 在非主线程调用会失败，Unix 之外不支持。
- 判据：禁止在子线程安装信号处理；信号处理统一在主线程完成，需要通知工作线程时由信号处理函数设置标志或写入线程安全队列。
- 后果：子线程安装信号处理失败，或信号到达后工作线程得不到通知。
- 来源：[signal § General rule](https://docs.python.org/3.13/library/signal.html)；[Unix signals in asyncio](https://docs.python.org/3.13/library/asyncio-eventloop.html#unix-signals)

### Task 和 Future 的异常没人取回时只在 GC 时记一条日志

- 版本条件：无
- 事实：`Future.set_exception()` 设置了异常但对象从未被 await 时，异常不会传播到用户代码；asyncio 在对象被垃圾回收时记录一条「Task exception was never retrieved」日志。
- 判据：禁止创建任务后不消费结果；用 `await`、`TaskGroup`、`gather(return_exceptions=...)`，或显式检查 `task.exception()`。
- 后果：失败只出现在日志里，业务逻辑当作成功继续。
- 来源：[Developing with asyncio](https://docs.python.org/3.13/library/asyncio-dev.html#detect-never-retrieved-exceptions)

### 异步生成器提前退出要显式关闭，同一个异步生成器不能被并发迭代或边迭代边关闭

- 版本条件：无
- 事实：异步生成器在 `async for` 中提前退出时，清理代码可能推迟到依赖的任务完成之后，或推迟到事件循环关闭时由垃圾回收钩子调用，顺序与预期不同。同一个异步生成器可能在前一个 `__anext__`/`athrow`/`aclose` 尚未结束时被重入，导致状态不一致。
- 判据：默认用 `contextlib.aclosing()` 包住异步生成器，或在 `finally` 中显式 `await agen.aclose()`；禁止从多个 Task 同时消费同一个异步生成器。
- 后果：清理代码在错误时机运行；并发消费运行时报错、生成器内部状态损坏。
- 来源：[Developing with asyncio](https://docs.python.org/3.13/library/asyncio-dev.html#close-asynchronous-generators-explicitly)、[Avoid concurrent iteration and closure](https://docs.python.org/3.13/library/asyncio-dev.html#avoid-concurrent-iteration-and-closure-of-the-same-generator)

### 子线程里的未捕获异常不会传播到主线程

- 版本条件：`threading.excepthook()` 自 3.8 起
- 事实：`Thread.run()` 抛出的未捕获异常由 `threading.excepthook()` 处理；默认打印到 `sys.stderr`，然后线程退出，其他线程继续运行；`SystemExit` 被静默忽略。
- 判据：禁止把子线程的异常当作主流程能感知的失败；线程入口用 `try/except` 捕获，并通过队列、`Future`、`Event` 回传给管理线程。
- 后果：主线程继续运行，失败只留在 stderr。
- 来源：[threading.excepthook](https://docs.python.org/3.13/library/threading.html#threading.excepthook)

### daemon 线程在解释器退出时被突然停止，资源可能不释放

- 版本条件：无
- 事实：daemon 线程在 shutdown 时被突然停止；它们的资源（打开的文件、数据库事务等）可能不会被正确释放。
- 判据：禁止用 daemon 线程承担需要清理的工作；daemon 只放可随时丢弃的辅助任务。
- 后果：文件未 flush、事务未提交或回滚、锁未释放。
- 来源：[threading.Thread.daemon](https://docs.python.org/3.13/library/threading.html#threading.Thread.daemon)

### 非 daemon 线程不结束，进程就不会退出

- 版本条件：无
- 事实：解释器在最后一条非 daemon 线程结束时才退出；主线程退出后，只要还有存活的非 daemon 线程，进程继续等待。
- 判据：禁止留下无法结束的非 daemon 线程；每个非 daemon 线程都必须有停止信号并 join；只有可随时丢弃的辅助任务才设 daemon。
- 后果：线程泄漏时进程无法退出，表现为程序挂住。
- 来源：[threading § Thread-based parallelism](https://docs.python.org/3.13/library/threading.html)

### 可导入模块的入口逻辑必须放进 __main__ 保护，spawn 子进程会重新导入主模块

- 版本条件：无（spawn 自 3.4 起可用于所有 POSIX 平台；Windows 和 macOS 默认 spawn）
- 事实：模块被导入时 `__name__` 是模块名，顶层入口逻辑会被执行；作为脚本、`-m`、交互式运行时 `__name__` 是 `'__main__'`。spawn 启动的子进程会重新导入主模块；模块顶层直接创建 `Process`/`Pool` 会在 spawn 下失败或递归创建进程。
- 判据：入口逻辑一律放进 `if __name__ == '__main__':` 或 `main()` 函数；禁止在模块顶层直接创建 `Process`、`Pool`、`Manager`，禁止在库模块顶层启动服务、开进程。
- 后果：模块被导入或子进程重新导入时启动服务、重复创建进程，产生重复副作用。
- 来源：[__main__](https://docs.python.org/3.13/library/__main__.html#name-main)；[multiprocessing Safe importing of main module](https://docs.python.org/3.13/library/multiprocessing.html#safe-importing-of-main-module)

### Process 的参数在 spawn/forkserver 下必须可 pickle，target 必须定义在可导入模块里

- 版本条件：无（fork 启动方式不重新导入模块，不受此限制）
- 事实：使用 `spawn` 与 `forkserver` 启动方式时，所有传给 `Process` 的参数必须可 pickle；target 必须定义在可导入模块中，子进程才能在 unpickling 时加载它。在 REPL 或局部作用域定义的 callable 会让子进程以未捕获的 `AttributeError` 退出。使用 `fork` 时不重新导入模块，这两个限制不成立，但 fork 只在部分平台可用。
- 判据：禁止依赖 fork 例外；默认按可 pickle 设计（跨平台要求），target 放模块顶层，参数用可 pickle 的类型；不要传局部函数、lambda、REPL 中定义的函数。
- 后果：spawn/forkserver 下子进程启动即退出，父进程只看到非零 exitcode。
- 来源：[multiprocessing § All start methods](https://docs.python.org/3.13/library/multiprocessing.html#all-start-methods)

### 内建类型的单次操作看似原子，并发修改语义从未被保证

- 版本条件：该表述来自 3.13 free-threading howto；对 GIL 构建同样成立
- 事实：GIL 让一次只有一个线程执行 Python 字节码；free-threaded 构建里的 dict、list、set 用内部锁防止并发修改。但官方明确说明：Python 历史上从未保证这些内建类型并发修改的具体行为，内部锁只是对当前实现的描述，不是保证。
- 判据：禁止把「有 GIL」当作共享可变状态的同步方案；读-改-写、先检查再修改等复合操作一律用自己的锁保护。
- 后果：结果依赖线程切换时序，出现丢更新、重复处理等竞态，难以复现。
- 来源：[Python experimental support for free threading § Thread safety](https://docs.python.org/3.13/howto/free-threading-python.html#thread-safety)

### free-threaded 构建下跨线程共享同一个迭代器或 frame 可能重复、丢元素或崩溃

- 版本条件：仅 free-threaded 构建（3.13 起实验性）
- 事实：free-threaded 构建中多线程共享同一个迭代器对象通常不安全，迭代时可能看到重复或缺失的元素，也可能使解释器崩溃；从其他线程访问 frame 对象不安全，`sys._current_frames()` 在 free-threaded 构建中通常不安全。
- 判据：禁止跨线程共享迭代器；每个线程使用独立迭代器，或先把迭代结果转成列表再只读共享。禁止在 free-threaded 构建中跨线程使用 frame 对象。
- 后果：数据处理结果错误，或解释器崩溃。
- 来源：[free-threading howto § Iterators](https://docs.python.org/3.13/howto/free-threading-python.html#iterators)、[§ Frame objects](https://docs.python.org/3.13/howto/free-threading-python.html#frame-objects)

### 没确认程序不产生循环引用就关闭 gc，或回收过程中重入 gc.collect，行为不可靠

- 版本条件：无
- 事实：Python 的内存回收由引用计数加循环垃圾回收器完成，`gc` 模块控制的是循环收集器。文档写明：只有在确定程序不会创建引用循环时才可以 `gc.disable()`。`gc.collect()` 在解释器已经处于一次回收过程中被再次调用时，效果未定义。
- 判据：禁止为了消除 GC 停顿而默认关闭 gc；确需关闭时先证明目标进程不产生引用环。禁止在析构器、弱引用回调、GC 回调里调用 `gc.collect()`。
- 后果：带引用环的对象长期驻留，内存持续上涨；重入回收行为不可预期。
- 来源：[gc 模块文档](https://docs.python.org/3.13/library/gc.html)；[gc.collect](https://docs.python.org/3.13/library/gc.html#gc.collect)

### 不是所有对象都能被弱引用，list、dict、int、str 等内建类型不支持

- 版本条件：不同版本支持弱引用的类型随扩展类型增加而扩大
- 事实：可被弱引用的对象包括类实例、Python 写的函数、实例方法、`weakref.ref` 对象等；list、dict、int、str 等内建类型不能被弱引用，`weakref.ref()` 抛 `TypeError`。
- 判据：禁止对 list、dict、int、str 等内建类型创建弱引用；需要可弱引用的容器时用自定义包装类，或改用具名缓存。
- 后果：`TypeError: cannot create weak reference to 'list' object`。
- 来源：[weakref § Weak References](https://docs.python.org/3.13/library/weakref.html#weak-references)

### 解释器关闭时不依赖 __del__ 与对象析构做清理

- 版本条件：无
- 事实：解释器退出时，仍存在的对象不保证调用 `__del__()`；关闭期间模块属性可能已置为 `None`，析构代码可能出错。
- 判据：禁止把资源释放交给 `__del__`；用 `with`、`contextlib.ExitStack`、`try/finally` 或 `weakref.finalize` 显式释放资源。
- 后果：文件未 flush、连接未关闭、临时文件残留。
- 来源：[Data Model § object.__del__](https://docs.python.org/3.13/reference/datamodel.html#object.__del__)

### 资源管理必须用 with 保证异常路径释放，不要成对调用 acquire/release

- 版本条件：`contextlib.ExitStack` 自 3.3 起
- 事实：`with` 保证进入时调用 `__enter__`、退出（包括异常退出）时调用 `__exit__`；文件、锁、socket、`decimal.localcontext()`、`open` 返回的对象都支持上下文管理器协议。
- 判据：禁止成对调用 acquire/release 或 open/close 而不覆盖异常路径；用 `with`，需要动态数量时用 `contextlib.ExitStack`。
- 后果：异常路径上漏掉关闭逻辑，文件句柄与锁泄漏。
- 来源：[Tutorial § 8.5 The with statement](https://docs.python.org/3.13/tutorial/errors.html#defining-clean-up-actions)；[contextlib](https://docs.python.org/3.13/library/contextlib.html)

### naive 与 aware datetime 混用会静默判不相等，排序和减法直接抛 TypeError

- 版本条件：相等比较自 3.3 起返回 False 而非抛错；排序与减法仍抛 `TypeError`
- 事实：`datetime` 对象 `d` 为 aware 的条件是 `d.tzinfo is not None` 且 `d.tzinfo.utcoffset(d)` 不返回 `None`，否则为 naive。相等比较中 naive 与 aware 永远不相等；排序比较和减法在两者混用时抛 `TypeError`。
- 判据：禁止在同一比较、排序、减法或字典键集合里混用 naive 与 aware；统一用 aware UTC 存储，在输入输出边界显式转换。
- 后果：`==` 静默返回 False，按时间去重、查找、断言悄悄失效；`sorted()` 或减法运行时抛 `TypeError`。
- 来源：[datetime Aware and Naive Objects](https://docs.python.org/3.13/library/datetime.html#aware-and-naive-objects)

### datetime.now() 不带参数返回本地 naive 时间，utcnow() 与 utcfromtimestamp() 返回 naive UTC 且 3.12 起弃用

- 版本条件：`utcnow()`/`utcfromtimestamp()` 自 3.12 起弃用；`datetime.UTC` 别名自 3.11 起
- 事实：`datetime.now(tz=None)` 返回本地 naive 对象；传 `tz` 才带时区。`utcnow()` 返回 naive UTC，许多 datetime 方法把 naive 对象当作本地时间处理；两者自 3.12 起弃用。
- 判据：要时间戳或跨时区数据时写 `datetime.now(timezone.utc)`（3.11 起可用 `datetime.UTC`）；禁止用 `utcnow()` / `utcfromtimestamp()` 表示 UTC；无参 `now()` 只用于纯本地展示。
- 后果：把返回值当 UTC 用时实际是本地时间；对 `utcnow()` 结果调用 `timestamp()`/`astimezone()` 会相差一个时区偏移，且不报错。
- 来源：[datetime.now](https://docs.python.org/3.13/library/datetime.html#datetime.datetime.now)、[datetime.utcnow](https://docs.python.org/3.13/library/datetime.html#datetime.datetime.utcnow)；[What's New in Python 3.12](https://docs.python.org/3.13/whatsnew/3.12.html#deprecated)

### naive datetime 的 timestamp() 按本地时间解释，且受平台范围限制

- 版本条件：`timestamp()` 自 3.3 起
- 事实：`datetime.timestamp()` 对 naive 实例假定它表示本地时间，依赖平台函数转换，可能对久远过去或未来抛 `OverflowError` 或 `OSError`。文档明确说没有方法能直接把表示 UTC 的 naive 实例转成 POSIX 时间戳。
- 判据：禁止对 naive UTC 直接调用 `timestamp()`；统一用 aware UTC 后调用，或与 epoch 相减。
- 后果：naive UTC 被按本地时区解释，时间戳偏移一个时区；Windows 上 1970 年之前可能直接抛 `OSError`。
- 来源：[datetime.timestamp](https://docs.python.org/3.13/library/datetime.html#datetime.datetime.timestamp)

### strftime 的格式码与输出依赖平台 C 库和当前 locale

- 版本条件：无（`%:z` 自 3.12 起新增，整体平台差异始终存在）
- 事实：`strftime()` 调用平台 C 库的实现，支持的格式码集合因平台而异，对不支持格式符的处理方式也不同；输出还依赖当前 locale，字段顺序会变。
- 判据：机器可读、跨平台、需要稳定字节的场景禁止用 `strftime()` 生成，改用 `isoformat()` 或显式字段拼接；`strftime()` 只用于人看的展示。
- 后果：同一格式串在 Windows 与 Linux 输出不同或抛 `ValueError`；locale 变化后输出变空或乱码。
- 来源：[datetime strftime() and strptime() Behavior](https://docs.python.org/3.13/library/datetime.html#strftime-and-strptime-behavior)

### 夏令时重复时段用 fold 消歧，但同区 fold 不同的 aware 时间仍可比较相等

- 版本条件：`fold` 自 3.6 起（PEP 495）
- 事实：`fold` 区分重复时段（0 较早、1 较晚）；同一 `tzinfo` 的两个 aware 对象比较时忽略 `fold`，只比较墙上时间，所以 `fold=0` 与 `fold=1` 的两个对象可判相等，而它们的 `utcoffset()` 与 `timestamp()` 不同。
- 判据：涉及本地时间的调度、去重、排序默认转成 aware UTC 再比较；需要区分重复时段时显式设置并检查 `fold`，不要依赖 `==`。
- 后果：两个实际相差一小时的时刻被判为相等，按时间去重会丢掉一个。
- 来源：[datetime.fold](https://docs.python.org/3.13/library/datetime.html#datetime.datetime.fold)；[PEP 495](https://peps.python.org/pep-0495/)

### strptime 缺年份时用 1900 作默认年，2 月 29 日解析失败（3.13 起另有弃用警告）

- 版本条件：3.13 起发 `DeprecationWarning`；3.15 起可能变成错误或改默认年
- 事实：格式串不含年份时默认年设为 1900，而 1900 不是闰年，解析 `02/29` 抛异常；3.13 起同一路径额外发 `DeprecationWarning`。
- 判据：禁止用不含年份的格式解析月日；补一个闰年或完整年份再解析。
- 后果：闰日数据解析失败；升级后出现弃用警告。
- 来源：[datetime strftime/strptime Behavior](https://docs.python.org/3.13/library/datetime.html#strftime-and-strptime-behavior)

### Decimal 不可变，所有运算返回新对象，忽略返回值等于没算

- 版本条件：无
- 事实：Decimal 实例不可变；算术、`quantize()`、`to_integral_*()`、`normalize()` 都返回新的 Decimal，原对象不变。
- 判据：禁止把 Decimal 当可变对象用；每次运算都必须接收并使用返回值。
- 后果：写成 `d.quantize(Decimal('0.01'))` 而不赋值时，舍入根本没有发生，结果静默错误。
- 来源：[decimal 模块 Decimal](https://docs.python.org/3.13/library/decimal.html#decimal.Decimal)

### decimal 默认上下文 prec=28、ROUND_HALF_EVEN，且上下文按线程独立

- 版本条件：无（`localcontext()` 自 3.11 起支持关键字参数设置上下文属性）
- 事实：默认上下文为 `prec=28`、`rounding=ROUND_HALF_EVEN`；构造 Decimal 时保留输入全部有效数字，只有算术运算按当前上下文精度与舍入模式舍入。每个线程有独立的当前上下文。
- 判据：库代码禁止修改全局 `getcontext()`；需要特定精度或舍入时用 `with localcontext(...)` 包住，金额结果用 `quantize()` 显式定标。
- 后果：同样的表达式在不同线程或第三方库改过上下文后得到不同舍入结果，且不报错。
- 来源：[decimal Context](https://docs.python.org/3.13/library/decimal.html#decimal.Context)

### JSON 对象的键必须是字符串，非字符串键会被静默转成字符串

- 版本条件：无
- 事实：JSON 键始终是 `str`；Python 字典转 JSON 时所有键都会转成字符串。默认允许的键类型只有 `str`、`int`、`float`、`bool`、`None`；其他类型在 `skipkeys=False` 时抛 `TypeError`。`loads(dumps(x))` 可能与 `x` 不相等。
- 判据：默认只用字符串键；需要保留键类型时显式编码；禁止用 tuple 等非基本类型作键。
- 后果：`{1: 'a'}` 往返后变成 `{'1': 'a'}`，键类型静默改变；tuple 键运行时抛 `TypeError`。
- 来源：[json](https://docs.python.org/3.13/library/json.html#json.dump)

### JSON 数字默认解析为 float，精确十进制要用 parse_float=Decimal

- 版本条件：无
- 事实：JSON 没有十进制数类型；`json.loads()` 对带小数点或指数的数字默认调用 `float(num_str)`，整数默认 `int`。文档在互操作一节提醒：很多消费端把数字解析成 IEEE 754 double，受范围与精度限制。
- 判据：金额、汇率、高精度度量禁止用 JSON 浮点直接往返；解码时传 `parse_float=Decimal`，编码时把 Decimal 显式转成字符串。
- 后果：十进制值被二进制浮点近似，跨系统后末位漂移；超大整数在按 double 解析的消费端静默丢精度。
- 来源：[json.parse_float](https://docs.python.org/3.13/library/json.html#json.loads)；[Standard Compliance and Interoperability](https://docs.python.org/3.13/library/json.html#standard-compliance-and-interoperability)

### JSON 默认允许 NaN 和 Infinity，输出不符合 JSON 规范

- 版本条件：无
- 事实：RFC 不允许无穷或 NaN，但本模块默认 `allow_nan=True`，把 `float('nan')`、`float('inf')` 输出为 `NaN`、`Infinity`，解码端默认接受这三个字面量。
- 判据：与其他系统交换 JSON 时默认设 `allow_nan=False`，并在编码前显式处理非有限值。
- 后果：严格 JSON 解析器和其他语言默认解析器会拒绝，跨系统链路中断。
- 来源：[json Infinite and NaN Number Values](https://docs.python.org/3.13/library/json.html#infinite-and-nan-number-values)

### datetime、Decimal、set 等类型默认不可 JSON 序列化，需显式转换或 default

- 版本条件：无
- 事实：默认编码器只处理字典、列表、元组、字符串、整数、浮点、布尔和 `None`；其他对象在 `default=None` 时抛 `TypeError`。
- 判据：在序列化边界显式转换 `datetime`、`Decimal`、`set`、`bytes` 等类型；需要统一协议时提供 `default` 并写明格式；禁止用 `str(obj)` 一把梭。
- 后果：运行时抛 `TypeError`；用 `str()` 兜底则语义在消费端静默改变。
- 来源：[json.default](https://docs.python.org/3.13/library/json.html#json.JSONEncoder.default)

### 不可信 JSON 可能耗尽 CPU 和内存，官方要求限制解析规模

- 版本条件：无
- 事实：json 模块文档顶部 Warning 明确说：解析不可信来源的 JSON 要谨慎，恶意 JSON 字符串可能让解码器消耗大量 CPU 和内存，建议限制待解析数据的规模。
- 判据：对外部输入设大小上限（字节数、嵌套深度、元素个数），在解析前拒绝超限输入；不要把无界网络输入直接交给 `json.loads()`。
- 后果：单个恶意请求即可占满 CPU 或内存，造成服务不可用。
- 来源：[json 模块文档](https://docs.python.org/3.13/library/json.html)

### re.match 只从字符串开头匹配，re.search 才扫描任意位置

- 版本条件：无
- 事实：`re.match` 只在字符串开头尝试匹配，即使启用 `MULTILINE` 也只在整串开头匹配；`re.search` 扫描字符串返回第一个匹配；`re.fullmatch` 要求整个字符串匹配。
- 判据：判断包含或在任意位置出现用 `search`；校验整个字符串用 `fullmatch`；只有明确要前缀匹配时才用 `match`。
- 后果：把 `match` 当 `search` 用会静默返回 `None`，校验分支被跳过。
- 来源：[re.match](https://docs.python.org/3.13/library/re.html#re.match)；[search() vs. match()](https://docs.python.org/3.13/library/re.html#search-vs-match)

### 正则表达式应写原始字符串，3.12 起无效转义发 SyntaxWarning

- 版本条件：3.12 起无效转义由 `DeprecationWarning` 改为 `SyntaxWarning`，未来将改为 `SyntaxError`
- 事实：反斜杠在正则和 Python 字符串字面量里都有转义含义；`r"\n"` 是两个字符，`"\n"` 是换行符。普通字符串里的无效转义自 3.12 起发 `SyntaxWarning`。
- 判据：所有正则模式默认写 `r"..."`；需要匹配字面反斜杠时写 `r"\\"`。
- 后果：`"\b"` 被解释成退格符而不是单词边界，正则静默匹配错内容；未来版本直接 `SyntaxError`。
- 来源：[re Raw String Notation](https://docs.python.org/3.13/library/re.html#raw-string-notation)；[What's New in Python 3.12](https://docs.python.org/3.13/whatsnew/3.12.html#other-language-changes)

### 量词默认贪婪，加 ? 才是非贪婪

- 版本条件：占有量词与原子组自 3.11 起
- 事实：`*`、`+`、`?`、`{m,n}` 默认尽可能多匹配；量词后加 `?` 变为非贪婪。`<.*>` 对 `'<a> b <c>'` 匹配整串，`<.*?>` 只匹配 `'<a>'`。
- 判据：匹配成对分隔符时默认用非贪婪量词或否定字符类（如 `[^>]*`），不要用贪婪 `.*` 再靠回溯补救。
- 后果：贪婪 `.*` 静默吞掉超出预期的内容，分组提取和替换结果错误。
- 来源：[re Regular Expression Syntax](https://docs.python.org/3.13/library/re.html#re-syntax)

### re.LOCALE 只对 bytes 模式有效，str 模式使用会抛 ValueError

- 版本条件：无
- 事实：`re.LOCALE` 标志使字符类匹配依赖当前 locale，只能用于 bytes 模式；对 str 模式使用该标志时抛 `ValueError: cannot use LOCALE flag with a str pattern`。
- 判据：禁止对 str 模式使用 `re.LOCALE`；大小写不敏感匹配用 `re.IGNORECASE` 等 Unicode 标志；只有处理 bytes 且确实需要 locale 相关语义时才用 `LOCALE`。
- 后果：对 str 模式使用该标志直接抛 `ValueError`。
- 来源：[re § Module contents](https://docs.python.org/3.13/library/re.html#re.LOCALE)

### 回溯正则的嵌套量词在不可信或长输入上可能指数级回溯，形成拒绝服务风险

- 版本条件：原子组 `(?>...)` 与占有量词 `*+`、`++`、`?+`、`{m,n}+` 自 3.11 起
- 事实：re 使用回溯匹配；嵌套量词（如 `(a+)+$`）在长输入上可能触发灾难性回溯。官方文档没有给出最坏时间复杂度承诺，只提供原子组与占有量词来禁止回溯。
- 判据：禁止在不可信或长输入上使用可能灾难性回溯的嵌套量词；处理此类输入时用原子组/占有量词、改写模式，或用专门的正则引擎。
- 后果：单次匹配的 CPU 时间随输入长度指数增长，进程被拖住，构成拒绝服务风险。
- 来源：[re § Atomic grouping](https://docs.python.org/3.13/library/re.html#atomic-grouping)；[re § Possessive quantifiers](https://docs.python.org/3.13/library/re.html#possessive-quantifiers)

### 模块首次导入后进入 sys.modules 缓存，删除缓存项再导入会得到不同模块对象

- 版本条件：无
- 事实：导入搜索首先检查 `sys.modules`；删除某个键会使缓存失效，但可能不销毁模块对象；若仍持有旧引用再导入，会得到两个不同的模块对象。
- 判据：禁止用 `del sys.modules[name]` 实现热重载；需要重新执行模块代码时用 `importlib.reload()`。
- 后果：同一模块出现两个实例，模块级状态各有一份；`isinstance`、枚举比较、插件注册静默失效。
- 来源：[The import system § The module cache](https://docs.python.org/3.13/reference/import.html#the-module-cache)；[sys.modules](https://docs.python.org/3.13/library/sys.html#sys.modules)

### 循环导入时一方拿到的是尚未执行完的模块对象

- 版本条件：无
- 事实：导入系统在执行模块代码之前就把模块放进 `sys.modules`；循环导入时，先执行的一方从缓存拿到的是尚未执行完的模块，只有已经执行到的名字可见，访问尚未定义的属性抛 `AttributeError`。
- 判据：默认消除循环依赖；确实需要时把 import 移到函数内部，或把共享部分抽到第三个模块；禁止在模块顶层访问循环对方尚未定义的名字。
- 后果：导入期抛 `AttributeError: partially initialized module ...`，而且是否出错取决于哪个模块先被导入。
- 来源：[The import system § Loading](https://docs.python.org/3.13/reference/import.html#loading)

### sys.path 按顺序搜索，脚本目录或当前目录排在最前，会遮蔽同名标准库模块

- 版本条件：`-P` 与 `PYTHONSAFEPATH` 自 3.11 起
- 事实：程序启动时，`python -m module` 把当前工作目录插到 `sys.path` 最前，`python script.py` 插入脚本所在目录，`python -c` 和交互式解释器插入空串；路径型 finder 按 `sys.path` 顺序查找，脚本旁的 `json.py` 会先于标准库的 `json` 被找到。
- 判据：禁止把自己的模块命名成标准库或常用第三方包的名字；生产与 CI 默认用 `-P` 或 `PYTHONSAFEPATH=1` 运行。
- 后果：同名本地文件静默替换标准库模块，代码行为与文档不符。
- 来源：[sys.path](https://docs.python.org/3.13/library/sys.html#sys.path)；[What's New in Python 3.11](https://docs.python.org/3.13/whatsnew/3.11.html#other-language-changes)

### from module import * 会把名字全部灌进当前命名空间，可能静默覆盖已有名字

- 版本条件：无
- 事实：`from module import *` 把模块中所有不以下划线开头的名字导入当前命名空间，可能覆盖已有名字；在函数内使用会抛 `SyntaxError`。PEP 8 明确建议避免这种写法。
- 判据：禁止 `from module import *`；显式导入需要的名字或 `import module`。只允许在包 `__init__.py` 导出接口或交互式会话中使用。
- 后果：名字冲突静默覆盖，来源难以追踪。
- 来源：[PEP 8 § Imports](https://peps.python.org/pep-0008/#imports)；[Language Reference 7.11 The import statement](https://docs.python.org/3.13/reference/simple_stmts.html#import)

### 相对导入只能在包内使用，直接运行包内脚本会因没有父包而失败

- 版本条件：无（PEP 328 / PEP 366）
- 事实：相对导入基于当前模块的 `__name__` / `__package__` 解析；主模块没有包信息（直接运行文件时 `__name__` 为 `__main__`、`__package__` 为 `None`），相对导入会被当作顶层模块解析而失败。
- 判据：包内模块默认用相对导入；程序入口用 `python -m package.module` 启动，不要直接用 `python package/module.py` 运行带相对导入的模块。
- 后果：直接运行脚本时抛 `ImportError: attempted relative import with no known parent package`。
- 来源：[The import system § Package Relative Imports](https://docs.python.org/3.13/reference/import.html#package-relative-imports)；[PEP 366](https://peps.python.org/pep-0366/)

### 包内模块用 python -m 运行，直接运行文件路径会丢失包信息

- 版本条件：无
- 事实：`python -m package.module` 按模块名导入后运行，设置 `__package__`，相对导入可用，并且当前工作目录被加入 `sys.path`；`python package/module.py` 把文件当主模块执行，没有包信息。
- 判据：禁止直接运行带相对导入的包内模块；包内模块用 `-m` 运行，直接运行文件只用于单文件脚本。
- 后果：带相对导入的包内模块直接运行时 `ImportError`。
- 来源：[Command line and environment § -m](https://docs.python.org/3.13/using/cmdline.html#cmdoption-m)；[runpy](https://docs.python.org/3.13/library/runpy.html)

### 缺 __init__.py 不必然报错，3.3 起会按命名空间包处理并可能合并多个目录

- 版本条件：命名空间包自 3.3 起（PEP 420）
- 事实：常规包是含 `__init__.py` 的目录；命名空间包不使用 `__init__.py`，可以由 `sys.path` 上多个不同位置的同名目录组成，`__path__` 是动态计算的可迭代对象。
- 判据：默认使用带 `__init__.py` 的常规包，除非明确要跨目录拆分同一个包；不要依赖「忘了 `__init__.py` 会报错」来发现打包错误。
- 后果：漏掉 `__init__.py` 时导入不一定失败，而是静默变成命名空间包，多个同名目录被合并，包内容取决于 `sys.path` 上的目录组合。
- 来源：[The import system § Namespace packages](https://docs.python.org/3.13/reference/import.html#namespace-packages)；[PEP 420](https://peps.python.org/pep-0420/)

### open() 不写 encoding 时默认用 locale 编码，3.13 仍是 locale 相关

- 版本条件：`locale.getencoding()` 自 3.11 起；PEP 686 的 UTF-8 默认从 3.15 起生效
- 事实：文本模式下不指定 `encoding` 时，默认编码在 UTF-8 模式下为 UTF-8，否则为 `locale.getencoding()`（Windows 上是 ANSI code page，Unix 上是当前 locale 编码）；解码失败抛 `UnicodeDecodeError`。
- 判据：所有文本文件读写默认显式写 `encoding="utf-8"`；确实要跟随 locale 时写 `encoding="locale"` 并说明理由；二进制数据用 `'rb'/'wb'`。
- 后果：同一份 UTF-8 文件在 Windows 中文环境按 cp936 解码，得到乱码或 `UnicodeDecodeError`；3.15 后行为再变一次。
- 来源：[io.TextIOWrapper](https://docs.python.org/3.13/library/io.html#io.TextIOWrapper)；[open()](https://docs.python.org/3.13/library/functions.html#open)；[PEP 686](https://peps.python.org/pep-0686/)

### 文本模式的 newline=None 会转换换行符，读写后的字节与原文不同

- 版本条件：无
- 事实：读取时 `newline=None` 把 `\n`、`\r`、`\r\n` 都转换成 `\n`；写入时把 `\n` 转换成系统默认行分隔符（Windows 上是 `\r\n`）。`newline=''` 或 `'\n'` 不转换。
- 判据：跨平台文本交换默认写 `newline='\n'` 或 `newline=''`；需要字节级一致、校验和或二进制格式时用 `'rb'/'wb'`。
- 后果：Windows 上写出的文件多出 `\r`，文件大小、哈希、按字节比较都变化。
- 来源：[open()](https://docs.python.org/3.13/library/functions.html#open)；[io.TextIOWrapper](https://docs.python.org/3.13/library/io.html#io.TextIOWrapper)

### os.path.join 遇到绝对路径段会丢弃前面所有段，Windows 的 c:foo 是驱动器相对路径

- 版本条件：无
- 事实：若某段是绝对路径，则前面所有段被忽略；Windows 上 `os.path.join('c:', 'foo')` 表示 C: 盘当前目录下的相对路径 `c:foo`，不是 `c:\foo`。
- 判据：禁止用字符串拼接或手写分隔符构造路径；用 `os.path.join()` 或 `pathlib`，并显式检查输入段是否可能以绝对路径或驱动器开头。
- 后果：用户传入 `/etc/passwd` 或 `d:\bar` 时，拼接结果静默丢弃程序设定的基目录，读写落到完全不同的位置。
- 来源：[os.path.join](https://docs.python.org/3.13/library/os.path.html#os.path.join)

### Path 的平台 flavour 固定为运行平台，WindowsPath/PosixPath 不能在另一平台实例化

- 版本条件：3.13 起抛 `pathlib.UnsupportedOperation`（此前是 `NotImplementedError`）
- 事实：`Path` / `PurePath` 在实例化时按运行平台选择 flavour；在 POSIX 上实例化 `WindowsPath`（或在 Windows 上实例化 `PosixPath`）会失败。要操作另一平台的路径字符串用 `PurePosixPath` / `PureWindowsPath`。
- 判据：默认用 `Path` 处理本机路径；要解析或生成另一平台路径时用 `PureWindowsPath` / `PurePosixPath`，不要直接构造 `WindowsPath` / `PosixPath`。
- 后果：代码在开发机正常、部署到另一平台后在构造路径时抛异常；跨 flavour 排序抛 `TypeError`。
- 来源：[pathlib Pure paths](https://docs.python.org/3.13/library/pathlib.html#pure-paths)；[What's New in Python 3.13](https://docs.python.org/3.13/whatsnew/3.13.html#pathlib)

### Path 对象与字符串用 + 拼接抛 TypeError，组合路径用 / 或显式 str()

- 版本条件：无
- 事实：`Path` 实现 `os.PathLike`，`/` 运算符用于组合路径；`Path` 与 `str` 之间不支持 `+`，直接拼接抛 `TypeError`。`os` 系列函数与内置 `open` 接受 path-like 对象。
- 判据：禁止用 `+` 拼接 Path 与 str；组合路径用 `/`，需要字符串（拼接进 SQL、日志、第三方 API）时显式 `str(path)`。
- 后果：`TypeError: unsupported operand type(s) for +: 'PosixPath' and 'str'`。
- 来源：[pathlib § Basic use](https://docs.python.org/3.13/library/pathlib.html#basic-use)

### ~ 只有 expanduser 才展开，路径函数不会自动处理

- 版本条件：无
- 事实：`~` 和 `~user` 只由 `os.path.expanduser()`（以及 `Path.expanduser()`）展开；`open()`、`os.path.exists()` 等不会展开 `~`，会把它当作普通目录名。
- 判据：禁止假设路径函数会展开 `~`；处理用户输入的路径前先 `expanduser()`。
- 后果：`open('~/data.txt')` 抛 `FileNotFoundError`。
- 来源：[os.path.expanduser](https://docs.python.org/3.13/library/os.path.html#os.path.expanduser)

### os.path.commonprefix 按字符比较，可能返回无效路径，应使用 commonpath

- 版本条件：无
- 事实：`os.path.commonprefix()` 返回所有字符串按字符逐个比较的最长公共前缀，不按路径组件比较；官方 Warning 明确说它可能返回无效路径，应改用 `os.path.commonpath()`。
- 判据：禁止用 `commonprefix()` 计算目录公共前缀或做路径包含判断；用 `commonpath()`，并处理不同驱动器、绝对与相对混合时的 `ValueError`。
- 后果：得到 `'/usr/l'` 这类不是任何输入目录的路径，后续操作落在错误位置。
- 来源：[os.path.commonprefix](https://docs.python.org/3.13/library/os.path.html#os.path.commonprefix)

### dataclass 字段直接赋可变默认值，类定义时抛 ValueError

- 版本条件：3.11 起判定范围扩为所有 unhashable 对象
- 事实：`x: list = []` 在类定义时抛 `ValueError`；正确写法是 `field(default_factory=list)`。
- 判据：禁止给 dataclass 字段直接赋可变默认值；用 `default_factory`。
- 后果：类定义即崩溃。
- 来源：[dataclasses Mutable default values](https://docs.python.org/3.13/library/dataclasses.html#mutable-default-values)

### 3.13 起 Path.glob('**') 同时返回文件和目录，不再只返回目录

- 版本条件：3.13 起变化；3.12 及更早只返回目录
- 事实：3.13 修改了 `Path.glob()` 与 `Path.rglob()` 的行为：模式以 `**` 结尾时返回文件和目录两者；要保留只匹配目录的旧行为可在模式末尾加斜杠。
- 判据：遍历目录树时显式写出意图：只要目录就用 `**/` 或过滤 `p.is_dir()`；升级到 3.13 时检查依赖 `glob('**')` 结果的代码。
- 后果：升级后原本只处理目录的循环开始收到文件，多处理了文件且不报错。
- 来源：[What's New in Python 3.13](https://docs.python.org/3.13/whatsnew/3.13.html#pathlib)；[Path.glob](https://docs.python.org/3.13/library/pathlib.html#pathlib.Path.glob)

## 第一档 B：只是性能退化

### 循环内用 += 拼字符串是平方级开销，用 join 一次拼接

- 版本条件：无（CPython 对 refcount 为 1 的 `str +=` 有原地扩展优化，属于实现细节，语言不承诺）
- 事实：字符串不可变，`s += part` 一般创建新字符串并复制旧内容；n 次拼接的总复制量与总长度成平方关系。官方 FAQ 推荐用 `''.join(parts)` 处理大量文本。
- 判据：默认用 `''.join(parts)` 或先收集到 list 再一次拼接；有实测依据证明 `+=` 在特定循环中不退化时例外。
- 后果：文本量增大时耗时按平方增长。
- 来源：[Programming FAQ § How do I concatenate strings?](https://docs.python.org/3.13/faq/programming.html#how-do-i-concatenate-strings)

### 成员测试在 list 上逐元素比较，在 set/dict 上是 hash 查找

- 版本条件：无
- 事实：`set` 与 `dict` 的成员测试按 hash 查找，键必须可 hash；`list` 的成员测试逐个元素比较，不经过 hash。官方教程把成员测试列为 set 的基本用途。
- 判据：默认把只做成员测试的数据放 set 或 dict；元素少、需要顺序且要切片的场景保留 list。
- 后果：热路径上的 `in` 检查作用在 list 上时，耗时随元素个数线性增长。
- 来源：[Tutorial § 5.4 Sets](https://docs.python.org/3.13/tutorial/datastructures.html#sets)；[Built-in Types set](https://docs.python.org/3.13/builtins/stdtypes.html#set-types-set-frozenset)

### 从 list 头部 pop(0) 或 insert(0) 是线性开销，两端频繁操作改用 deque

- 版本条件：无
- 事实：`list` 为快速定长操作优化，`pop(0)`、`insert(0, v)` 需要移动 O(n) 个元素；`collections.deque` 在两端 append/pop 都是 O(1)，中间操作慢。
- 判据：默认用 `deque` 做队列或需要两端操作的序列；需要随机访问和中间插入时才用 list。
- 后果：队列元素增多时入队出队耗时按线性增长。
- 来源：[collections.deque](https://docs.python.org/3.13/library/collections.html#collections.deque)

### try 本身几乎零开销，异常被抛出和捕获的代价很高，不要用异常做常规控制流

- 版本条件：3.11 起进入 try 块几乎无开销（零成本异常）
- 事实：3.11 起不抛异常的 `try` 语句开销几乎被消除；但抛出并捕获异常仍然昂贵，官方文档明确说明这一点。
- 判据：默认用提前检查、哨兵值或 `dict.get()` 处理可预期分支；异常只用于真正的异常情况。
- 后果：热路径上大量抛出/捕获异常时耗时显著上升。
- 来源：[What's New in Python 3.11 § Zero-cost exceptions](https://docs.python.org/3.13/whatsnew/3.11.html#interpreter-improvements)；[Language Reference 8.4](https://docs.python.org/3.13/reference/compound_stmts.html#the-try-statement)

### 模块级 re 函数每次都查缓存，热路径上显式 compile 并复用 Pattern

- 版本条件：无
- 事实：`re.compile()` 与模块级匹配函数共享最近编译模式的缓存；编译后的 `Pattern` 对象可直接调用 `match`、`search` 等方法。模块级函数每次调用按模式串查找一次缓存。
- 判据：默认在模块级 `re.compile()` 一次并复用；一次性匹配可以用模块级函数。
- 后果：高频匹配时多付每次的缓存查找与参数处理开销。
- 来源：[re § Module contents](https://docs.python.org/3.13/library/re.html#re.compile)

### GIL 下 CPU 密集的多线程不加速，CPU 密集用 multiprocessing

- 版本条件：free-threaded 构建（3.13 实验性）不适用此条
- 事实：由于 GIL，同一时刻只有一个线程执行 Python 字节码（部分性能库会释放 GIL）；多线程适合 I/O 等待并发，CPU 密集任务不会随线程数加速。free-threaded 构建没有 GIL，本条不适用。
- 判据：默认用线程处理 I/O 并发、用 `multiprocessing` 或 `concurrent.futures.ProcessPoolExecutor` 处理 CPU 密集；有实测依据证明库内释放 GIL 时用线程。
- 后果：CPU 密集多线程耗时不降甚至因切换变慢。
- 来源：[threading § Thread-based parallelism](https://docs.python.org/3.13/library/threading.html)；[concurrent.futures.ProcessPoolExecutor](https://docs.python.org/3.13/library/concurrent.futures.html#concurrent.futures.ProcessPoolExecutor)

### 协程里直接调用阻塞函数会卡住整个事件循环，阻塞调用放 executor

- 版本条件：无
- 事实：asyncio 在单线程事件循环中运行所有 Task；协程里直接调用 CPU 密集函数或同步 I/O 会阻塞事件循环，期间其他 Task 全部停摆。官方建议用 `loop.run_in_executor()`（或 `asyncio.to_thread()`）执行阻塞代码。
- 判据：默认把任何已知会阻塞的调用放进 executor；只有确定调用不阻塞事件循环时才直接调用。
- 后果：并发连接的响应延迟串行累加，超时与心跳异常。
- 来源：[Developing with asyncio § Running Blocking Code](https://docs.python.org/3.13/library/asyncio-dev.html#running-blocking-code)

### 日志 handler 同步写输出，在事件循环里会阻塞其他协程

- 版本条件：无
- 事实：logging 模块是同步的，handler 的 `emit()` 在调用线程里直接写输出；在协程或定时器中记录日志（尤其是写文件、写网络）会阻塞事件循环。
- 判据：默认不在事件循环内做重度日志 IO；需要时用 `QueueHandler` / `QueueListener` 把日志移出事件循环线程。
- 后果：日志落盘或网络慢时，事件循环被阻塞，其他协程延迟。
- 来源：[logging.handlers.QueueHandler](https://docs.python.org/3.13/library/logging.handlers.html#logging.handlers.QueueHandler)；[Developing with asyncio § Logging](https://docs.python.org/3.13/library/asyncio-dev.html#logging)

## 第二档：默认做法

### 参数按对象引用传递，函数内重绑定形参不影响调用方

- 版本条件：无
- 事实：调用时把实参对象的引用绑定给形参（官方 FAQ 称 call by object reference）；函数内对形参重新赋值只改变本地绑定，不改变调用方的变量。对形参指向的可变对象原地修改时，调用方可见。
- 判据：默认通过返回值传出结果；需要原地修改时明确文档化，并接受可变对象。不要指望给形参赋值能改到调用方。
- 后果：调用方看不到期望的修改，不报错。
- 来源：[Programming FAQ § How do I write a function with output parameters?](https://docs.python.org/3.13/faq/programming.html#how-do-i-write-a-function-with-output-parameters-call-by-reference)

### 转换异常时用 raise ... from 保留因果链，不需要时显式 raise ... from None

- 版本条件：无
- 事实：`raise NewError(...) from err` 设置 `__cause__`，traceback 显示「The above exception was the direct cause」；`from None` 设置 `__suppress_context__`，隐藏原异常；两者都不写时原异常作为 `__context__` 隐式附带。
- 判据：默认在 except 块内抛新异常时写 `raise ... from e`；有意隐藏底层异常时写 `from None`。
- 后果：丢失「哪个底层错误导致」的信息，排错只能看到最外层异常。
- 来源：[Language Reference 8.4.3 The raise statement](https://docs.python.org/3.13/reference/compound_stmts.html#the-raise-statement)

### 管理一组相关任务默认用 asyncio.TaskGroup，不要裸用 gather

- 版本条件：3.11 引入
- 事实：`TaskGroup` 提供结构化并发：块内任一任务失败时取消同组其余任务，所有异常以 `ExceptionGroup` 抛出；`gather()` 中一个任务失败不会自动取消其他任务。
- 判据：默认用 `async with asyncio.TaskGroup() as tg` 管理相关任务；`gather(return_exceptions=True)` 只用于需要逐项收集结果、允许全部跑完的场景。
- 后果：gather 的部分失败场景下其余任务继续运行，资源释放与错误归并需要手写；失败细节可能被忽略。
- 来源：[asyncio Task Groups](https://docs.python.org/3.13/library/asyncio-task.html#task-groups)

### 模块级可变状态是进程内单例，跨模块共享时默认改为显式传参

- 版本条件：无
- 事实：模块首次导入后进入 `sys.modules`，同一模块在进程内只有一个实例，所有导入方看到同一份模块级变量。
- 判据：默认把配置与状态作为参数传递，或封装成对象；确需模块级共享时集中在一处定义，并只对其只读访问。
- 后果：多处修改同一个全局对象，修改顺序与可见性难以推理，测试之间互相污染。
- 来源：[The import system § The module cache](https://docs.python.org/3.13/reference/import.html#the-module-cache)；[Programming FAQ § How do I share global variables across modules?](https://docs.python.org/3.13/faq/programming.html#how-do-i-share-global-variables-across-modules)

### json.dumps 默认 ensure_ascii=True，非 ASCII 字符被转义

- 版本条件：无
- 事实：`ensure_ascii=True`（默认）时所有非 ASCII 字符输出为 `\uXXXX` 转义序列；设 `False` 时按 UTF-8 原样输出。
- 判据：默认在输出 json 时设 `ensure_ascii=False` 并显式写 `encoding='utf-8'`；只喂给机器或需要纯 ASCII 通道时保留默认。
- 后果：中文、emoji 等变成转义序列，人类可读性变差，输出体积变大。
- 来源：[json.dump § ensure_ascii](https://docs.python.org/3.13/library/json.html#json.dump)

### 库模块导入时只做定义，不做 IO、网络、进程启动

- 版本条件：无
- 事实：模块顶层语句在首次导入时执行，并且只执行一次；导入方无法预知或取消这些副作用。
- 判据：默认把可执行动作放进函数或 `if __name__ == '__main__'`；库模块导入时只定义函数、类与常量。
- 后果：导入即触发网络请求、写文件或启动进程；测试与工具链在收集模块时出现意外行为。
- 来源：[Tutorial § 6. Modules](https://docs.python.org/3.13/tutorial/modules.html)

### 开发与 CI 开启 EncodingWarning 找出未声明编码的文本 IO

- 版本条件：3.10 起（PEP 597）
- 事实：`-X warn_default_encoding` 或环境变量 `PYTHONWARNDEFAULTENCODING=1` 让未显式指定 `encoding` 的文本 IO 发出 `EncodingWarning`。
- 判据：默认在开发与 CI 中开启，把发现的每一处补上 `encoding`。
- 后果：默认编码相关的故障（乱码、跨平台不一致）留到部署环境才暴露。
- 来源：[PEP 597](https://peps.python.org/pep-0597/)；[io.text_encoding](https://docs.python.org/3.13/library/io.html#io.text_encoding)

### codecs.open 从 3.11 起弃用，统一用内置 open

- 版本条件：3.11 起弃用
- 事实：`codecs.open()` 的官方建议是改用内置 `open()`；内置 `open` 支持 `encoding`、`newline` 与错误处理策略。
- 判据：默认用 `open(path, mode, encoding=...)`；需要特殊编码处理时用 `errors=` 参数。
- 后果：继续使用弃用 API，后续版本移除后需要返工。
- 来源：[codecs § open](https://docs.python.org/3.13/library/codecs.html#codecs.open)

### 字符串插值默认用 f-string

- 版本条件：3.12 起 PEP 701 放宽语法（可复用引号、多行表达式）；3.14 起（PEP 750）可用 t-string
- 事实：f-string 在运行时求值嵌入表达式，支持格式说明符；`%` 与 `str.format()` 也能完成插值。
- 判据：默认用 f-string；需要延迟求值（日志、模板）时用 `string.Template` 或 `%` 风格的惰性参数，不要把 f-string 传给 logging。
- 后果：写法不统一；日志场景用 f-string 会提前求值，即使日志级别关闭也付出格式化开销。
- 来源：[Lexical analysis § Formatted string literals](https://docs.python.org/3.13/reference/lexical_analysis.html#formatted-string-literals)；[PEP 498](https://peps.python.org/pep-0498/)

### 路径操作默认用 pathlib.Path，os.path 用于遗留接口

- 版本条件：3.12 起 pathlib 增加 `walk()`、`glob` 改进；3.13 起更多类型支持 `os.PathLike`
- 事实：`Path` 提供面向对象的路径组合、判断、遍历与读写方法；`os.path` 提供等价的函数式接口，两者可互操作。
- 判据：默认用 `Path` 做路径组合与文件系统操作；只在需要 `os.path` 特有函数或保持遗留代码风格时用 `os.path`。
- 后果：路径以字符串在函数间传递，拼接与平台差异由调用方各自处理。
- 来源：[pathlib](https://docs.python.org/3.13/library/pathlib.html)

### 数据载体默认用 dataclass 或 NamedTuple，不要手写样板类

- 版本条件：3.10 起 `slots=True`、`kw_only=True`、`match_args`；3.11 起 `slots=True` 相关限制修正
- 事实：`@dataclass` 自动生成 `__init__`、`__repr__`、`__eq__` 等；`NamedTuple` 生成不可变的 tuple 子类；普通类需要手写这些方法。
- 判据：默认用 dataclass 表示可变记录、用 NamedTuple 表示不可变记录、用普通 dict 表示临时结构；需要自定义初始化或大量方法时用普通类。
- 后果：手写样板方法容易漏、容易与字段不一致。
- 来源：[dataclasses](https://docs.python.org/3.13/library/dataclasses.html)；[typing.NamedTuple](https://docs.python.org/3.13/library/typing.html#typing.NamedTuple)

### 简单映射与过滤默认用推导式，map/filter 留给已存在的函数

- 版本条件：无
- 事实：list/set/dict comprehension 与生成器表达式能表达映射和过滤；`map`/`filter` 需要配合 lambda 才能表达任意表达式。官方教程的表述是列表推导比 map 加 lambda 更易读。
- 判据：默认用推导式；已有具名函数、或要组合 `functools.reduce` 时用函数式写法。
- 后果：lambda 与推导式混用，写法不统一；多行 lambda 无法表达。
- 来源：[Tutorial § 5.1.3 List Comprehensions](https://docs.python.org/3.13/tutorial/datastructures.html#list-comprehensions)；[Functional Programming HOWTO](https://docs.python.org/3.13/howto/functional.html)

### 性能敏感代码先测量再优化，用 profile / cProfile 定位热点

- 版本条件：无
- 事实：官方提供 `profile`、`cProfile` 与 `timeit` 测量函数调用耗时与代码片段执行时间。
- 判据：默认先用 `timeit` 比较候选写法、用 `cProfile` 找热点，再改代码；不要凭直觉优化。
- 后果：优化了不占时间的位置，真正热点仍在。
- 来源：[The Python Profilers](https://docs.python.org/3.13/library/profile.html)；[timeit](https://docs.python.org/3.13/library/timeit.html)

## 第三档：设计时考虑

### 循环变量在循环结束后仍然存在

- 版本条件：无
- 事实：`for` 循环不给循环变量建立独立作用域；循环结束后变量保留最后一次迭代的值，空循环时保留循环前的值（或未定义）。
- 判据：考虑是否在循环后依赖循环变量；需要保留时显式赋值，不需要时不必清理。
- 后果：循环之后的代码可能读到意料之外的值。
- 来源：[Tutorial § 4.2 for Statements](https://docs.python.org/3.13/tutorial/controlflow.html#for-statements)

### 比较链按短路求值；除 == 与 != 外，不同类型比较抛 TypeError

- 版本条件：无
- 事实：`a < b < c` 等价于 `a < b and b < c`，中间操作数只求值一次；除 `==`/`!=` 外，不同类型之间的有序比较抛 `TypeError`（如 `1 < '2'`）。
- 判据：考虑利用比较链表达区间判断；设计跨类型比较时要显式转换，不要依赖 Python 2 式的混合比较。
- 后果：混合类型排序或比较在运行时抛 `TypeError`。
- 来源：[Language Reference 6.10.1 Value comparisons](https://docs.python.org/3.13/reference/expressions.html#value-comparisons)

### sorted 与 list.sort 是稳定排序

- 版本条件：无
- 事实：两种排序都保证稳定：相等元素的相对顺序保持不变。
- 判据：设计多级排序时可以利用稳定性：先按次关键字排序，再按主关键字排序。
- 后果：依赖稳定性的多级排序写法在换成不稳定实现时会出错（当前 CPython 行为稳定）。
- 来源：[Sorting HOWTO](https://docs.python.org/3.13/howto/sorting.html#sort-stability-and-complex-sorts)

### 3.12 起 sum() 对 float 使用 Neumaier 补偿求和，精度变高但速度有变化

- 版本条件：3.12 起
- 事实：`sum()` 对浮点数改用 Neumaier 补偿求和，减少累加误差，但比朴素逐项相加慢；对整数的行为与速度不变。
- 判据：考虑用 `sum()` 做浮点累加；对精度有严格要求的场景改用 `math.fsum()`，对性能极敏感且已验证误差可接受的场景才自行累加。
- 后果：升级到 3.12 后浮点求和速度变化；自行累加与 `sum()` 结果可能不同。
- 来源：[What's New in Python 3.12 § sum()](https://docs.python.org/3.13/whatsnew/3.12.html#sum)

### free-threaded 构建是实验性选项，默认不启用，单线程性能约有明显开销

- 版本条件：3.13 起实验性（PEP 703）
- 事实：free-threaded 构建（`python3.13t`）可以同时执行多个线程的 Python 代码；它不是默认构建，单线程性能相比常规构建有约 40% 的开销，官方不建议在生产环境依赖。
- 判据：设计并发方案时把常规 GIL 构建作为默认目标；确需多核 Python 线程时评估 free-threaded 构建并做基准测试。
- 后果：按 free-threaded 设计、部署到常规构建时多线程不并行；按常规构建设计、切到 free-threaded 时单线程性能下降。
- 来源：[Python experimental support for free threading](https://docs.python.org/3.13/howto/free-threading-python.html)；[PEP 703](https://peps.python.org/pep-0703/)

### 未声明 Py_MOD_GIL_NOT_USED 的 C 扩展会自动重新启用 GIL

- 版本条件：3.13 起（PEP 703）
- 事实：free-threaded 构建中，导入未声明支持 free-threading（`Py_mod_gil` 槽未设为 `Py_MOD_GIL_NOT_USED`）的 C 扩展时，解释器会重新启用 GIL，并发出 `RuntimeWarning`。
- 判据：设计依赖 free-threaded 的应用时，逐个核对 C 扩展是否声明支持；否则性能退回 GIL 模式。
- 后果：多线程并行静默失效，只留下一条警告。
- 来源：[free-threading howto § C API extensions](https://docs.python.org/3.13/howto/free-threading-python.html#c-api-extensions)；[PEP 703](https://peps.python.org/pep-0703/)

### JIT 编译器是实验性的，3.13 默认禁用

- 版本条件：3.13 起（PEP 744）
- 事实：3.13 引入实验性的 copy-and-patch JIT；默认构建不启用，需要专门的构建配置，官方明确不建议在生产环境依赖。
- 判据：设计性能方案时以常规解释执行为基准；评估 JIT 时按实验性特性处理，做独立基准，不进入生产承诺。
- 后果：把 JIT 当默认加速手段会导致预期落空。
- 来源：[What's New in Python 3.13 § JIT](https://docs.python.org/3.13/whatsnew/3.13.html#experimental-jit-compiler)；[PEP 744](https://peps.python.org/pep-0744/)

### 内存管理是引用计数加循环垃圾回收，两者分别处理不同对象

- 版本条件：无（free-threaded 构建下循环回收需要暂停所有线程，行为与开销不同）
- 事实：对象在引用计数归零时立即释放；循环引用由 `gc` 模块的循环收集器定期回收，收集器作用范围可配置（`gc.set_threshold`、`gc.freeze`）。
- 判据：设计内存敏感程序时考虑循环引用的累积与 GC 停顿；需要确定性释放时用 `with`/`finalize`，不要依赖 GC。
- 后果：大量循环引用导致内存高于预期；GC 停顿出现在请求处理中。
- 来源：[gc 模块文档](https://docs.python.org/3.13/library/gc.html)；[Data Model § Garbage collection](https://docs.python.org/3.13/reference/datamodel.html#objects-values-and-types)

### 弱引用适合缓存、观察者登记与打破循环引用

- 版本条件：无
- 事实：`weakref.ref` 不增加引用计数，对象被回收后引用返回 `None`（或调用回调）；`WeakValueDictionary`、`WeakSet`、`WeakKeyDictionary` 提供弱引用容器。
- 判据：设计缓存与观察者列表时考虑弱引用，避免被观察对象无法释放；普通所有权关系仍用强引用。
- 后果：缓存持有全部对象导致内存不释放；过早使用弱引用导致对象被回收、缓存命中失败。
- 来源：[weakref 模块文档](https://docs.python.org/3.13/library/weakref.html)

### weakref.finalize 比 __del__ 更适合做清理

- 版本条件：无
- 事实：`weakref.finalize(obj, func, ...)` 在对象被回收时调用 `func`，不持有对象的强引用；可以用 `atexit` 注册在解释器退出时执行，比 `__del__` 可控。
- 判据：设计需要「对象消失时清理外部资源」的机制时优先用 `finalize`；`__del__` 只用于调试或无法避免的场景。
- 后果：用 `__del__` 时清理时机不可控，解释器关闭时可能不执行。
- 来源：[weakref.finalize](https://docs.python.org/3.13/library/weakref.html#weakref.finalize)

### multiprocessing 队列传递的是 pickle 副本，不是共享对象

- 版本条件：无
- 事实：通过 `Queue`/`Pipe` 发送的对象在发送端 pickle、接收端 unpickle，接收方拿到的是副本；对副本的修改不反映到发送方；`Value`/`Array` 才是共享内存（仍受锁保护）。
- 判据：设计多进程数据流时按消息传递建模；需要共享状态时用 `Value`/`Array`/`Manager` 并明确同步方式。
- 后果：以为对方看到了修改，实际各自持有副本，逻辑静默错误。
- 来源：[multiprocessing § Exchanging objects between processes](https://docs.python.org/3.13/library/multiprocessing.html#exchanging-objects-between-processes)

### multiprocessing 默认启动方式随平台而异，spawn 与 fork 语义不同

- 版本条件：3.14 起 POSIX 默认从 fork 改为 forkserver
- 事实：Windows 与 macOS 默认 `spawn`；Linux 等 POSIX 平台在 3.13 及更早默认 `fork`；3.14 起 POSIX 默认 `forkserver`。fork 复制父进程状态，spawn 启动全新解释器并重新导入主模块。
- 判据：设计跨平台多进程程序时显式指定 `mp_context` 或 `set_start_method`；不要在依赖 fork 继承状态的代码上假设平台默认值。
- 后果：平台或版本变化后，子进程拿不到父进程的状态，或重新导入主模块触发副作用。
- 来源：[multiprocessing § Contexts and start methods（3.13）](https://docs.python.org/3.13/library/multiprocessing.html#contexts-and-start-methods)；[Contexts and start methods（3.14）](https://docs.python.org/3.14/library/multiprocessing.html#contexts-and-start-methods)

### threading.Lock 只提供互斥，复杂同步需要 Condition/Semaphore/Event

- 版本条件：无
- 事实：`Lock` 是最基本的互斥原语，支持 `with`；`RLock` 允许同一线程重入；`Condition` 用于等待条件、`Semaphore` 限流、`Event` 广播标志。
- 判据：设计同步方案时按场景选原语：互斥用 Lock，等待状态变化用 Condition，限量用 Semaphore，一次性通知用 Event。
- 后果：用 Lock 硬凑条件等待，出现忙等、死锁或丢失唤醒。
- 来源：[threading § Lock objects](https://docs.python.org/3.13/library/threading.html#lock-objects)

### 选择并发模型按任务类型划分：I/O 密集用线程或 asyncio，CPU 密集用进程

- 版本条件：free-threaded 构建下 CPU 密集可考虑线程（实验性）
- 事实：线程适合 I/O 等待与阻塞调用；asyncio 适合大量并发连接与显式异步 IO；多进程绕过 GIL，适合 CPU 密集。
- 判据：设计并发架构时先分类任务（I/O 等待、CPU 计算、混合），再选模型；混合负载拆成进程池加线程/协程的组合。
- 后果：选错模型导致不加速或复杂度上升。
- 来源：[Concurrency](https://docs.python.org/3.13/library/concurrency.html)；[threading](https://docs.python.org/3.13/library/threading.html)

### dataclass、NamedTuple、dict 的取舍

- 版本条件：无
- 事实：`dict` 适合动态键与临时数据；`NamedTuple` 提供字段名、不可变与 tuple 接口；`dataclass` 提供可配置的初始化、比较、可变字段与继承。
- 判据：设计数据载体时按「结构固定程度、是否需要不可变、是否需要序列化兼容」选择；对性能极敏感且只需行为像 tuple 时考虑 NamedTuple。
- 后果：用 dict 表示固定结构导致键名拼写错误不被检查；用 dataclass 表示需要 dict 协议的数据时转换成本上升。
- 来源：[dataclasses](https://docs.python.org/3.13/library/dataclasses.html)；[typing.NamedTuple](https://docs.python.org/3.13/library/typing.html#typing.NamedTuple)

### __slots__ 降低实例内存与属性访问开销，但限制动态属性

- 版本条件：3.10 起 dataclass 支持 `slots=True`；3.11 起修正 `slots=True` 的相关缺陷
- 事实：定义 `__slots__` 的类不为实例创建 `__dict__`，实例内存更小、属性访问更快；实例不能添加未声明的属性，`__slots__` 与多继承、弱引用（无 `__weakref__` 槽时）有交互限制。
- 判据：设计大量实例的数据结构时评估 `__slots__`；需要动态属性、`vars()`、`__dict__` 的类不要加。
- 后果：加 `__slots__` 的类在需要动态属性时抛 `AttributeError`。
- 来源：[Data Model § __slots__](https://docs.python.org/3.13/reference/datamodel.html#slots)；[dataclasses § slots](https://docs.python.org/3.13/library/dataclasses.html#dataclasses.dataclass)

### 生成器是惰性求值，副作用与异常推迟到迭代时发生

- 版本条件：无
- 事实：生成器函数调用只创建对象，函数体在第一次 `next()` 时执行；生成器内的副作用与异常都发生在消费元素时。
- 判据：设计接口时明确返回迭代器还是列表；需要立即执行并暴露错误时返回列表，需要流式处理时返回生成器并在文档中写明惰性。
- 后果：调用方以为已执行，实际什么都没发生；错误在远处才出现。
- 来源：[Data Model § Generator functions](https://docs.python.org/3.13/reference/datamodel.html#generator-functions)

### 类型注解不做运行时类型检查

- 版本条件：无（PEP 526）
- 事实：注解在定义时求值（`from __future__ import annotations` 或 3.14 起默认延迟求值），运行时不检查赋值类型；类型检查依赖外部工具。
- 判据：设计公共接口时用注解表达契约并配类型检查工具；不要指望注解在运行时拦截错误类型。
- 后果：注解与运行时行为不一致时没有任何报错。
- 来源：[PEP 526](https://peps.python.org/pep-0526/)；[annotations 文档](https://docs.python.org/3.13/library/typing.html#annotations)

---

# 文件头与条目目录拟稿

`python.md` 开头按 `erlang.md` 的形态写成：

```markdown
# Python

按 CPython 3.13.7 核对；带版本条件的条目保留版本条件；覆盖 3.11 及以上；其他版本使用前需复核。条目按组排列，每组对应 `SKILL.md` 三档判据的一档；转述或引用条目时保留它所在组的档位。

**条目目录**（按组；条目名就是各节标题）

- **第一档 A**：<A 档全部条目名，顿号分隔>
- **第一档 B**：<B 档全部条目名，顿号分隔>
- **第二档**：<第二档全部条目名，顿号分隔>
- **第三档**：<第三档全部条目名，顿号分隔>
```

条目目录中的条目名直接从第 6 节各 `###` 标题复制，不另起措辞。

# 实施顺序

1. 新建 `plugin/skills/language-idioms/references/python.md`，写入文件头与目录，按第 6 节顺序写入四个组。
2. 修改 `plugin/skills/language-idioms/SKILL.md` 的 description（第 12 节）。
3. 核对结构：四个组标题与 `erlang.md` 逐字一致；每条三段齐全；条目名与目录一一对应。
4. 按需求验收口径跑 `bash checks/verify.sh --changed`，再抬插件版本号（`plugin/.claude-plugin/plugin.json` 与 `.claude-plugin/marketplace.json` 一致，抬中间位）。
