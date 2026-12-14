# plan

## 阶段 1：架构设计（全局）

**目的**：判断本层是否适用。本层不适用。

依据：本次需求只给现有技能增加一个参考文件、修改 `SKILL.md` 的 description、增加评测用例。技能的系统边界、模块划分、依赖方向、变化范围、技术与部署约束都不变；新增内容都落在 `plugin/skills/language-idioms/` 与 `evals/language-idioms/` 之内。

## 阶段 2：高层设计（全局）

**目的**：判断本层是否适用。本层不适用。

依据：本次需求不涉及跨组件、跨模块的数据流、通信协议、持久化与事务边界；没有需要设计的新交互。

## 阶段 3：详细设计（Python 参考文件）

**目的**：设计 `references/python.md` 的条目清单——每条的事实、档位、版本条件、官方文档或 PEP 来源；设计 `SKILL.md` description 的改法。

**产出**：`stages/stage-design-3.md` → builder check → 用户批准 → `stages/stage-plan-3.md` → 执行。

## 阶段 4：详细设计（Python 评测用例）

**目的**：调用 `shared-skills:test-case-design`，为 Python 支持出一套完整的测试设计（六份设计文档；按需另加实施方案规格说明），按现有 TP-1、TP-2、TP-3 三条规程的形态组织，期望判定要指向阶段 3 定下的条目名。

**设计依赖**：评测用例的判定期望依赖阶段 3 的条目清单，必须知道条目名与档位。

**产出**：`stages/stage-design-4.md` → builder check → 用户批准 → `stages/stage-plan-4.md` → 执行（按设计稿落成 `evals/language-idioms` 的配置并跑测）。
