# 调试跑与正式批次的目录分开，验收失败修完新开批次

Type: grilling
Status: resolved

## Question

调试跑产物放哪？正式验收中途失败后，重新跑三遍是在原目录追加还是新开批次？

## Answer

2026-12-14 与用户确认：

1. 调试跑放 `runs/<yyyy-MM-dd-HHmm>-debug/`，与正式批次同级，保留可查、不进 git。不能和正式批次共用目录，因为同目录下 `--iteration 0` 会接着往后追加 `iteration-N`。
2. 正式验收落 `runs/<yyyy-MM-dd-HHmm>/iteration-1..3`；任一遍失败停下，修完重新跑三遍时新开一个时间戳目录，保留原失败批次。这样每个正式批次目录只对应一份最终版本的连续三遍。
