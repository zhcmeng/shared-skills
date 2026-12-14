# 阶段 2 设计：nonfunctional-requirements

## 意图与目标

让负责需求对话的模型既知道该核对哪些非功能约束，也知道确认后的答案写进 `nonfunctional-requirements.md` 的哪个栏目。原名 `requirement-clarification` 容易让人以为它也核对功能需求；新名 `nonfunctional-requirements` 直接说明范围。

本阶段交付改名后的技能、非功能约束文档模板、同步后的使用说明，以及评测设计与运行配置。依据：[阶段 2 总表](../plan.md#L72)、[需求前置的缺口](../issues/05-requirement-gap.md#L24)、[确认新增文档及其状态](../issues/07-confirm-documents-and-statuses.md#L87)。

## 不做

- 不改变 18 条问题、默认提问方式或用户答不出时的处理；不把技能改成自行发问、主持流程或写文件的角色。技能提供清单、模板和判据，实际动作由主持需求对话的模型执行。
- 不核对功能需求、功能范围或输入边界，不修改 `requirements-doc` 或第三方技能。
- 不提前修改 `coding-workflow.md`。把两门需求技能接入需求环节、只问缺项以及何时退回补需求，都按[确定 coding-workflow.md 的改动](../issues/09-coding-workflow-changes.md#L67)留到阶段 7.1。

## 考虑过的做法

| 做法 | 取舍 |
| --- | --- |
| 改名，清单与模板分别保存在同一技能的 `references/` 下（已选） | 新名说明技能只管非功能约束；清单用来核对，模板用来记录，两份文件可以分别读取。旧命令不再可用，使用说明明确给出新命令。 |
| 保留旧名，只补模板 | 旧命令还能用，但技能名仍不能区分功能需求与非功能约束，不符合已定的改名决定。 |
| 把清单和模板合成一份 | 确认问题和记录答案共用一个文件，但容易把具体问题带进输出文档，也不符合两份文件分开的决定。 |

## 已定的做法

### 改名与说明

1. 把 `plugin/skills/requirement-clarification/` 迁到 `plugin/skills/nonfunctional-requirements/`，把 `SKILL.md` 的 `name` 改成 `nonfunctional-requirements`。保留现有 `description` 和触发语，不给旧名保留入口或别名。
2. 同步更新仓库根 `README.md` 的技能表和技能目录里的 `README.md`。两处都说明技能提供清单和模板、文档由主持方写；技能目录的说明还要更新文件树、链接和手动调用命令 `/shared-skills:nonfunctional-requirements`。历史决策和已归档评测说明里的旧名不改。

### 清单与主持方的分工

1. 将 `references/checklist.md` 原样迁入新目录，内容逐字节一致。它仍是五类 18 条问题的唯一来源。
2. `SKILL.md` 指向清单和模板，说明二者分别用于核对约束和整理文档；将原来「只提供清单」的表述改成「提供清单和模板，不写文档」。主持方有自己的规则时仍以其规则为准；没有另行规则时，由主持方按现有默认做法筛选适用项并逐条问，全部有答案才算完成。手动调用时，当前会话的模型担任主持方。
3. 保留现有答不出时的处理：先根据业务事实引导一次，不给默认数字或常见档位；仍无法确定时指出缺项，停止追问其余条目，说明需求不完整、不应进入开发或测试；用户后续补上时从原处继续，不要求重新调用技能。

### 模板

新增 `references/nonfunctional-requirements-template.md`，一级标题为 `# nonfunctional-requirements.md 模板`，下面只放六个二级栏目标题，按以下顺序：

1. `Status`
2. 数据规模
3. 性能上限
4. 并发与超时
5. 资源边界
6. 失败与重试

`Status` 是文档状态栏，不算第六类约束。模板不写具体问题、示例、状态值或默认约束。栏目固定，不代表其下每条问题都适用；主持方按已确认的适用约束填写内容，按所在流程维护 `Status`。没有状态上下文时不猜、不预填。

### 验收

- 确认新目录、技能名和当前使用说明一致，无旧入口；同目录下清单与模板均可从 `SKILL.md` 找到；以改名前的 Git 版本为基准核对清单逐字节不变；模板有规定的六个标题，不复制问题、不预填值。
- 行为评测覆盖：有主持方规则时依其规则办；无额外规则时筛选后逐条问；答不出时先引导、再停止，补足后能继续；整理文档时使用正确栏目，不把功能需求混入、不编造上限或状态，技能不擅自写文件。
- 用 `shared-skills:test-case-design` 产出六份设计文档和实施方案规格说明，放在 `evals/nonfunctional-requirements/test-case-design/`，终检零错。由 `skill-upper` 落成 `eval.yaml`、`cases/`、`fixtures/` 并运行评测，评测文件不进插件目录。评测配置的 `pass_threshold` 设为 `1.0`；同一批完整用例跑三遍，每遍每条用例的每条判据都通过才算通过，`FAIL` 或 `ERROR` 均不能计为通过。
- 运行 `bash C:/Study/shared-skills/checks/verify.sh --changed`，确认执行了 `70-version-consistency` 和 `90-test-case-design`，再运行 `bash C:/Study/shared-skills/checks/verify.sh test-case-design`；两条命令都必须通过，不能把跳过检查当作通过。版本号按仓库同批交付规则处理，不在本设计阶段改版本。

测试夹具的业务示例和用例标识不改变这里规定的行为，由实施者决定。
