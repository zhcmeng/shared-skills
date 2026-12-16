# 删掉正文对三份设计技能前置的转述

Type: grilling
Status: resolved

## Question

`SKILL.md` 第 115 行写“三份技能的前置只检查 `Status`，冻结即满足”。“三份技能”指代不明，而且与三份设计技能的前置原文不符。怎么改？

## Answer

### 决定（2026-12-15，用户：基于票 23）

按票 23 的原则，正文只留图里没有的规则；三份设计技能的前置由它们各自的原文定义，coding-workflow 不转述。删掉“三份技能的前置只检查 `Status`，冻结即满足”这半句，只留“结论文档不是设计，没有设计内容可供检查或落地”。

### 理由

- [architecture-design/SKILL.md:12](../../../plugin/skills/architecture-design/SKILL.md#L12) 的前置只检查两份需求文档 `ready`，不检查任何设计文档。
- [high-level-design/SKILL.md:12](../../../plugin/skills/high-level-design/SKILL.md#L12) 的前置是两份需求 `ready` 加 `architecture-design.md` 为 `frozen`。
- [detailed-design/SKILL.md:12](../../../plugin/skills/detailed-design/SKILL.md#L12) 的前置是两份需求 `ready` 加两份全局设计文档都为 `frozen`。
- 原句无论怎么点名都不准确：三份技能不都检查设计文档的 Status，也不只检查 Status。
- 不适用层的结论文档冻结后，下游技能按原文检查 `Status` 自然通过，不需要在正文另写一句。

### 要改的位置

- `SKILL.md` 第 115 行：删掉“；三份技能的前置只检查 `Status`，冻结即满足”，保留“结论文档不是设计，没有设计内容可供检查或落地”。

## Comments