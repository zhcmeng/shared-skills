# 上游技能版本管不管

Type: grilling
Status: resolved

## Question

skill-upper 技能没有版本号，tag 下的内容又与 main 不一样。hook 要不要判断本机那份是不是声明配套的版本？

## Answer

- 不判断。hook 只看 `~/.claude/skills/skill-upper/` 在不在。
- 后果：上游 skill 升级不会被 hook 发现。被拦的只有这些：CLI 版本与声明不一致、CLI 找不到或版本认不出、声明读不到、技能目录缺。
- 因此声明文件里不写上游 commit 与内容哈希，也不需要状态文件。
