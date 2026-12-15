# 需求文档的栏目名改得更通俗

Type: grilling
Status: resolved

## Question

用户读需求文档时觉得「输入边界」这样的栏目标题费解，要求改得更通俗。要定夺：哪些栏目标题要改、各改成什么名字。

牵动：`requirements-doc` 模板的八个栏目标题；`requirements-doc/SKILL.md` 与 `coding-workflow/SKILL.md` 里提到核对维度时的用词；评测静态检查的栏目标题（评测同步已定另开测评阶段，本轮不动）。

## Answer

2026-12-15 用户答问：

- 调整范围：两份文档的栏目标题都过一遍，改成直白的说法。
- 标题与内容要匹配，不能张冠李戴；有必要就新增栏目：「输入边界」改名「输入与取值范围」，只写输入（来源、形态、取值范围）；新增「改动项与改动边界」一栏（放在「输入与取值范围」之后、「正常结果」之前），写改动对象与边界约束。
- 其余：`requirements.md` 的「验收口径」改名「怎么算做完」；Status、范围内、范围外、触发条件、正常结果、异常结果与 `nonfunctional-requirements.md` 的六个标题不动。

落到 `.scratch/requirements-doc-format/requirements.md`。
