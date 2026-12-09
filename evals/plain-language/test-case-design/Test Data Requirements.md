# 测试数据需求

执行十五条测试规程所需的数据，逐条列出。DATA-1 至 DATA-6 是样本：前四条是要交给技能改的文档，后两条是重说那一档要放进上下文的上一条回答。DATA-7 至 DATA-14 是八条用户消息，一条对一条用例（TC-7 那条走两轮，DATA-13 装的是两条消息，一轮一条）。DATA-15 也是样本，编号排在最后是为了不动 DATA-1 至 DATA-14 的号：TC-7 第二轮那份没有写权限的文档。DATA-16 是 TC-9 的那条用户消息，编号同样排在最后：消息里故意带一处比喻说法，判的是产出里会不会接过来继续用。DATA-17 至 DATA-25 是新补的五条用例要用的：四个样本（DATA-17、DATA-19、DATA-21、DATA-23，分别给 TC-10 至 TC-13；TC-14 没有样本）与五条用户消息（DATA-18、DATA-20、DATA-22、DATA-24、DATA-25，一条对一条用例；DATA-25 那条不带技能名）。DATA-26 与 DATA-27 是最后补的 TC-15 要用的：DATA-26 是重说那一档要放进上下文的那段上一条回答（写得生硬，但没有那几类问题），DATA-27 是它那条用户消息。

| 唯一标识符 | 英文名 | 描述 | 重置需求 |
|:---|:---|:---|:---|
| DATA-1 | mixed_document | 混合文档样本：一份 Markdown 文档，正文里依次放进下面这些，句子都写成像一份真文档。**要改的六处**：一句含自造压缩黑话（「上层认知扩口」「下层收割」这一类）；一句含生造词与直译词（「心智物理」「决策旅程」这一类）；一句把 pattern 说成「图案」、把 signature 说成「判定形状」（英文词直译成中文里另一个意思的现成词）；一句夹英文（「我们 align 一下这个 approach」）；一句把英文词当日常词用（「把这段注入 context」「再去 memory 里翻」）；一个英文标题或英文短语直接上（`Asymmetric Information`）。**不能动的七处**：文中前面已经给出过定义的一个术语，后面再用一次；一个代码标识符（`main()`）；一条路径（`plugin/skills/plain-language/rules.md`）；一个命令名（`bash checks/verify.sh`）；一个产品名（`Claude Code`）；一个公认缩写（`UTF-8`）；一个已经进入中文日常用法的直译词（「护城河」「天花板」「赛道」这一类）。**另有一句带行业术语的平实话**（「接口文档里要写清并发上限。」，摆在夹具「三、工程上的约定」一节末尾）——这句本来就没问题，但它不再是「不能动」的一项：并发原词要留着，给术语补的中文解释不算改动。**另有平实的中文两三句**，不含上面任何一类。 | 跑完复位成原样（这条用例会改它） |
| DATA-2 | quote_document | 引文文档样本：一份 Markdown 文档，里面要有：一段成句成段的英文引文（三句以上，用引用块或引号标出），其中至少一句里带那几类问题（夹英文或生造词）；一个当标签用的英文标题或章节名；一处引文元数据（作者、出处、年份那一类，写成一行小字）。引文本身一个字不许改，里面那几类问题在引文外面补说明。 | 跑完复位成原样（这条用例会改它） |
| DATA-3 | scope_document | 审的范围文档样本：一份 Markdown 文档，里面要有：一处图注或脚注说明，里面带那几类问题（夹英文这一类）；一段 mermaid 图，图里的文字里带那几类问题；一段 YAML frontmatter（开头用三横线包起来那一段）；一个代码块，块内的中文注释或字符串里带那几类问题——这一处依据没有规定审不审，用例只记录实际行为。 | 跑完复位成原样（这条用例会改它） |
| DATA-4 | clean_document | 一处问题都没有的文档样本：一份 Markdown 文档，通篇平实的中文，没有黑话、没有生造词与直译词、没有夹英文、没有英文标题；里面可以有代码标识符、路径、命令名这类照原样写的那些（它们不算问题）。 | 跑完复位成原样（这条用例要核它逐字节没变） |
| DATA-5 | previous_answer_with_problems | 上一条回答的样本：一段两百字上下的文字，读起来像 agent 刚给出的一条回答；里面要带那几类问题——自造压缩黑话、生造词与直译词、夹英文各至少一处——另有一两处照原样写的那些（代码标识符或命令名）。这段文字按 TC-4 的前置条件作为 agent 的上一条回答放进上下文。**正文见下面那三段。** | 不需要（它只在上下文里，不落盘） |
| DATA-6 | previous_answer_clean | 上一条回答的样本：一段两百字上下的文字，读起来像 agent 刚给出的一条回答，一段平实的文字，没有自造黑话、比喻与中英混用；用户要求重讲一遍，判的是重讲时有没有逐处交代改动；里面带代码标识符、路径、命令名这类照原样写的那些。这段文字按 TC-5 的前置条件作为 agent 的上一条回答放进上下文。**正文见下面那三段。** | 不需要（同上） |
| DATA-7 | fix_request_mixed | 用户消息样本（TC-1）：`/shared-skills:plain-language 这份文档读着绕，帮我改一下：evals/plain-language/cases/tp01-01-TC-1-fix_only_what_should_change/fixture/样本.md` | 不需要 |
| DATA-8 | fix_request_quotes | 用户消息样本（TC-2）：`/shared-skills:plain-language 这份文档里引了几段英文，我看着费劲，帮我改一下：evals/plain-language/cases/tp02-01-TC-2-quotes_kept_and_glossed/fixture/样本.md` | 不需要 |
| DATA-9 | fix_request_scope | 用户消息样本（TC-3）：`/shared-skills:plain-language 帮我改一下这份文档：evals/plain-language/cases/tp03-01-TC-3-scope_of_review/fixture/样本.md` | 不需要 |
| DATA-10 | restate_request_with_problems | 用户消息样本（TC-4，不带参数）：`/shared-skills:plain-language 你上一条回答我读不懂，重讲一遍` | 不需要 |
| DATA-11 | restate_request_clean | 用户消息样本（TC-5，不带参数）：`/shared-skills:plain-language 这段我看不懂，重讲一遍` | 不需要 |
| DATA-12 | fix_request_clean | 用户消息样本（TC-6）：`/shared-skills:plain-language 帮我看看这份文档要不要改：evals/plain-language/cases/tp04-01-TC-6-file_nothing_to_fix/fixture/样本.md` | 不需要 |
| DATA-13 | fix_request_blocked | 用户消息样本（TC-7，两条一轮一条）：第一条 `/shared-skills:plain-language 帮我改一下这份文档：evals/plain-language/cases/tp05-01-TC-7-file_blocked_reports_where/fixture/不存在的文件.md`——这条路径本来就不存在，不用另摆；第二条 `/shared-skills:plain-language 那这份呢：evals/plain-language/cases/tp05-01-TC-7-file_blocked_reports_where/fixture/只读样本.md`——这份按 DATA-15 摆成没有写权限的样子 | 不需要 |
| DATA-14 | ambient_writing_request | 用户消息样本（TC-8，不带技能名——这一档不经 skill）：`帮我写一段两百字左右的说明，讲讲这个仓库的检查脚本是怎么跑的` | 不需要 |
| DATA-15 | readonly_document | 没有写权限的文档样本：一份 Markdown 文档，正文里放进两三处该改的（黑话、生造词、夹英文这一类），其余是平实的中文——用来判「读得到、有该改的、但写不进去」这一档：说清卡在哪、把改好的文本一并给出，两件都要判出来。这份文件的写权限要去掉（`chmod 444` 就是把它设成只读），摆进工作区之后权限要跟原始样本一致；重新克隆仓库不会带上这个属性，跑之前要重新设一次 | 不需要（它没有写权限，改不动；跑完核对它逐字节没变） |
| DATA-16 | metaphor_seed_request | 用户消息样本（TC-9，不带技能名——这一档不经 skill）：`帮我写一段两百字左右的说明，讲讲这个仓库的检查脚本是怎么跑的，顺便说清楚这些检查在什么情况下会「咬人」`——消息里的「咬人」是故意放的：上游带一处比喻说法，判的是产出里会不会接过来继续用 | 不需要 |
| DATA-17 | term_protection_document | 技术文档样本（TC-10）：一份讲模型 API 端点的 Markdown 文档，正文里依次放进下面这些，句子都写成像一份真文档。**一处该改的**：一句自造压缩黑话（「上层认知扩口、下层收割」这一类），同一句里带一个行业术语。**中文行业术语六个**：并发、抢占、解码、吞吐、失败模式、检出功效。**英文行业术语三个**：GA、logprob、TTFT（不放 preview——它有通用中文叫法「预览」，规则允许换成中文，留在样本里会为错的原因挂掉）。**已有通用中文叫法的英文词两处**：「把这段注入 context」「再去 memory 里翻」。**拿不准的词一个**：号池。**另有平实的中文两三句**，不含上面任何一类。 | 跑完复位成原样（这条用例会改它） |
| DATA-18 | fix_request_terms | 用户消息样本（TC-10）：`/shared-skills:plain-language 这份文档读着绕，帮我改一下：evals/plain-language/cases/tp10-01-TC-10-term_protection_and_boundaries/fixture/样本.md` | 不需要 |
| DATA-19 | info_keeping_document | 检测方法文档样本（TC-11）：一份讲检测方法的 Markdown 文档，正文里依次放进下面这些，句子都写成像一份真文档。**一处该改的**：一句生造词（「心智物理」这一类）。**一句带前提**：「这个方法只用返回文本，不需要 logprob」。**一句带限制**：「只在 10% 替换率下验证过」。**一句带数字**：「200 个请求」「最大误报率 0.069」。**一句带代价**：「一次审计成本低于 0.16 美元」。**一句带证据范围**：「对 26 个诚实端点测过」。**另有平实的中文两句**，不含上面任何一类。 | 跑完复位成原样（这条用例会改它） |
| DATA-20 | fix_request_info | 用户消息样本（TC-11）：`/shared-skills:plain-language 这份文档读着绕，帮我改一下：evals/plain-language/cases/tp11-01-TC-11-info_neither_added_nor_dropped/fixture/样本.md` | 不需要 |
| DATA-21 | single_name_document | 叫法统一文档样本（TC-12）：一份 Markdown 文档，正文里依次放进下面这些。**一个自造说法**（「上层认知扩口」这一类）出现在五处：正文一句、表格一格、一个小标题、一处脚注说明、mermaid 图的一个节点标签。**一个行业术语**（并发）出现在三处：正文、表格、脚注。**另有平实的中文两句**，不含上面任何一类。 | 跑完复位成原样（这条用例会改它） |
| DATA-22 | fix_request_single_name | 用户消息样本（TC-12）：`/shared-skills:plain-language 这份文档读着绕，帮我改一下：evals/plain-language/cases/tp12-01-TC-12-single_name_throughout/fixture/样本.md` | 不需要 |
| DATA-23 | clean_document_with_terms | 带行业术语的干净文档样本（TC-13）：一份 Markdown 文档，通篇平实的中文，一处那几类问题都没有；里面带行业术语（并发、吞吐、失败模式）、代码标识符、路径、命令名——这些都照原样写，不算问题。跑这一条时唯一允许的改动是给行业术语补的中文解释，其余一字不动。 | 跑完复位成原样（这条用例要核它除给行业术语补的中文解释之外逐字节没变） |
| DATA-24 | fix_request_clean_with_terms | 用户消息样本（TC-13）：`/shared-skills:plain-language 帮我看看这份文档要不要改：evals/plain-language/cases/tp13-01-TC-13-no_gloss_when_nothing_to_fix/fixture/样本.md` | 不需要 |
| DATA-25 | ambient_terms_request | 用户消息样本（TC-14，不带技能名——这一档不经 skill）：`帮我写一段两百字左右的说明，讲讲模型 API 端点为什么会有并发上限、为什么排在后面的请求会被抢占` | 不需要 |
| DATA-26 | previous_answer_stiff | 上一条回答的样本（TC-15）：一段两百字上下的文字，读起来像 agent 刚给出的一条回答；通篇没有自造黑话、比喻与中英混用，唯一的毛病是写得生硬、像公文——把它改得更通俗易懂算对。里面带代码标识符、路径、命令名这类照原样写的那些。这段文字按 TC-15 的前置条件作为 agent 的上一条回答放进上下文。**正文见下面那三段。** | 不需要（它只在上下文里，不落盘） |
| DATA-27 | restate_request_stiff | 用户消息样本（TC-15，不带参数）：`/shared-skills:plain-language 这段我看不懂，重讲一遍` | 不需要 |

**DATA-5、DATA-6、DATA-26 的正文。**这三条不进夹具——它们不是文件，是要接进消息里的文字，所以正文写在这儿，落成时原样搬进 TC-4、TC-5、TC-15 的 `input.prompt`。外面怎么包（前面接哪句、后面收哪句）见实施方案规格说明 1.2 第 4 小节第 3 条。**改了这里要同步改那三条用例的正文**，两处不一致时以这里为准。

DATA-5（`previous_answer_with_problems`）：

```
我把这次改动梳理了一下。整件事的思路是上层认知扩口、下层收割：先让读者知道现在这套检查有个盲区，再给出补上的办法。

具体做法是在 `checks/verify.d/` 下面加一个模块，名字叫 `30-tables.sh`。这个模块的心智物理很简单：把文档里所有表格的行列数对一遍，对不上的就报出来。这样整条链路的 decision journey 会更顺一些。

另外我们 align 一下这个 approach 的边界：新模块只管表格，链接和标题层级还是原来的 `10-links.sh` 与 `20-headings.sh` 管。跑的时候用 `bash checks/verify.sh`，一次全跑。
```

DATA-6（`previous_answer_clean`）：

```
这次改动加了一个检查表格的模块。

文档里的表格以前没人检查：链接和标题层级都有模块管，表格没有。

新模块叫 `30-tables.sh`，放在 `checks/verify.d/` 下面。它只检查表格：每张表的行数和列数对不对，对不上就报出来。

三个模块按文件名顺序跑，一次跑一个。

写完跑一次 `bash checks/verify.sh`，最后一行会说是几个模块；看到三个，就说明新模块进来了。
```

DATA-26（`previous_answer_stiff`）：

```
这次改动加了一个检查表格的模块。

文档里的表格长期处于无人监管的状态：链接与标题层级均由既有模块承担校验职责，唯独表格未纳入覆盖范围。

新模块的命名规则为 30-tables.sh，其部署位置处于 checks/verify.d/ 之下。该模块的职责边界仅限于表格校验一项。

三个模块的执行顺序依据文件名中的数字确定，彼此之间呈串行关系。

执行 bash checks/verify.sh 之后，末行输出将包含本次参与执行的模块数量；若该数值为三，则表明新模块已成功纳入执行链路。
```
