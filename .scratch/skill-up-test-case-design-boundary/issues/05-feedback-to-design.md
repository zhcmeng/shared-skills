# 跑测结果与设计文档之间的回灌边界

Type: grilling
Status: open
Blocked by: （无）

## Question

跑测失败或落成时发现设计问题时，哪些归 `skill-upper`（Step 8 改被测技能、改用例判据），哪些要回 `test-case-design` 改六份设计文档（它的回走自检、覆盖率、重排规程）？目前 `test-case-design` 的回走只处理覆盖率不够；`skill-upper` 的 Step 8 只讲改被测技能，landing 的偏差记录写第七份。要定：

1. 「跑测失败」的分类与去向：技能缺陷（改被测技能）、评测配置错误（改用例／判据）、设计缺陷（用例设计、覆盖项不足、规程顺序等，回设计文档）各自由谁判、怎么落回文档；
2. 判定后发现是设计缺陷时，由 `skill-upper` 直接回改 `test-case-design` 的文档，还是停止并让用户再走 `test-case-design`？`test-case-design` 里已有的「回走」规则要不要扩到跑测结果；
3. 偏差（落成摆法造成的偏离）与设计缺陷（文档本身要改）在记录上怎么分开，是否要在两侧文档里写明。
