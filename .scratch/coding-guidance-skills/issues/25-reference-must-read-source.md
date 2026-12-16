# 引用其他技能的内容时强制读取来源，不在 coding-workflow 里抄写

Type: grilling
Status: resolved

## Question

coding-workflow 里哪些地方还在写其他技能的内容？在保留成品确定性的前提下，怎么改成引用？

## Answer

### 规则（2026-12-15，用户）

凡 coding-workflow 让模型使用其他技能的栏目、格式、产物或规则：

1. 写明读哪门技能、哪一节或哪个文件；
2. 要求写产物前读，不凭记忆；
3. 不在 coding-workflow 里重复它的内容；
4. 评测检查两件事：会话记录里确实读了；产出与来源一致。

确定性从「在正文抄一份」改成「读原文 + 评测核对」。

### 本票处理的剩余项

1. **wayfinder 地图完成条件**：图里「地图的 `Not yet specified` 清空」改成「有地图时读它，按 wayfinder 的地图完成条件确认没有待定项」。
2. **wayfinder 产物布局**：产物树里的 `map.md`、`issues/NN-<英文短名>.md` 不再写文件名细节；改成「按仓库 issue tracker 的约定；读写 `.scratch/` 前读 `docs/agents/issue-tracker.md`」。
3. **brainstorming 的硬要求**：第 2 节删掉「它的硬要求是设计获批后调 writing-plans」这句转述；只留「需求环节不通过 brainstorming（需求环节没有设计文档）」。
4. **第三方默认目录**：末尾「不放 `docs/superpowers/`」改成「不放第三方技能的默认目录」；如果保留 `docs/superpowers/` 作为覆盖说明，标注它是第三方默认路径（低）。
5. **非功能整份不适用的表格**：第 2 节不再写三列表格与四个维度；改成「按 `nonfunctional-requirements` 模板的『不适用』一节写；写前读该节」。
6. **language-idioms 的引用**：第 4 节不再写 `references/<language>.md` 与「条目名」的内部路径；改成「按 `language-idioms` 的引用规则写条目名；引用前读该技能」。
7. **六类栏目**：票 24 已处理。
8. **设计技能的不适用表格**：票 20 已按本规则修订。
9. **测评六份文档的文件名**：票 19 已按本规则修订。

### 要改的位置

- SKILL.md:22、69、75、127、135-137、155、165。
- 评测：凡核对上述产物的，改成「读了来源 + 产出与来源一致」。
- 票 19、20 已同步修订；票 18 的「按模板写」、票 22 的「有地图时」按本规则加读取要求。

## Comments