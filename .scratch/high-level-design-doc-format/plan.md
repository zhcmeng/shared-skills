# 阶段计划：high-level-design 产出文档表格化

## 目标

按 `.scratch/high-level-design-doc-format/requirements.md` 与用户 2026-12-14 确认的形态（Q1–Q4 全部按推荐），把 high-level-design 技能产出的 `high-level-design.md` 改成表格化并配时序图的形态。

## 阶段

### 阶段 1：架构设计（全局）

目的：本层不适用。依据：本次改动是技能参考文件（模板、判据）与评测配置的文本修改，不改变本仓库的系统边界、模块划分、依赖方向、变化范围、技术与部署约束。

不适用分支：当前会话写 `architecture-design.md`（只写结论与依据）→ 用户确认 → Status: frozen。

### 阶段 2：高层设计（全局）

目的：本层不适用。依据：本次改动不涉及跨组件数据流、通信协议、持久化与事务边界；改的是技能材料与评测配置的文本。

不适用分支：当前会话写 `high-level-design.md`（只写结论与依据）→ 用户确认 → Status: frozen。

### 阶段 3：详细设计（技能材料的改法）

目的：适用。本次改动的设计问题集中在：九个内容栏目各给哪些表格列名、每个跨组件场景的时序图画到什么粒度、不适用层结论文档的两个骨架长什么样、判据 14 条里哪几条补形态要求、文件头总则怎么写。执行时另产出一份按新形态写的范例 `.scratch/high-level-design-doc-format/sample-high-level-design.md`，供用户核对形态。

走法：`superpowers:brainstorming` + `shared-skills:detailed-design` + `shared-skills:language-idioms` → builder check → 用户批准 → `stages/stage-design-3.md` → `superpowers:writing-plans` → 执行。

### 阶段 4：测评

目的：适用。按 `shared-skills:test-case-design` 核对并补充 `evals/high-level-design/test-case-design/` 的测评设计文档，加上产出形态的覆盖项与用例，覆盖率维持 100%。核对时一并订正现网文档的数字（开头句、覆盖率说明、DEC 记录）与 TC-6 夹具的场景覆盖。

走法：设计文档经用户确认后执行；跑测验证形态判据能判出符合与不符合。
