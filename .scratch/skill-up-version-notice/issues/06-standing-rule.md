# 常驻规则

Type: grilling
Status: resolved

## Question

要不要在 `plugin/rules/` 下加一条常驻规则，说明 skill-up 的版本由声明管着？

## Answer

- 不加。检查和提示都由 PreToolUse hook 完成，规则不参与；规则靠模型自觉，hook 是确定的。
- 也不加盯升级命令的 hook。模型把 skill-up 装成别的版本后，下一次跑评测会被跑之前的检查拦住，并给出装回声明版本的命令。
- 规则最初的来历：wayfinder 第一轮我提议「hook 检测加一条全局规则说明发现后怎么做」，用户按建议接受；后来规则的用途收窄成「别让模型自己把 skill-up 升到最新」。2026-12-07 用户质疑为什么需要规则，改为不加。
