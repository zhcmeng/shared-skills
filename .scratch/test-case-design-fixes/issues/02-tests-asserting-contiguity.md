# 测试里断言六类连号的用例怎么办

Type: grilling
Status: resolved

## Question

`tests/test-case-design/test_check_docs.py` 第 321 行有一条用例「覆盖项跳号」：删掉 `| TCOV-2 |` 后期望 1 处错误「编号不是从 1 起连续」。六类放宽之后，这条用例会失败，`bash checks/verify.sh --changed` 过不了。

用户的要求里写着「其余检查一律不动」和「`bash checks/verify.sh --changed` 通过」。测试断言的是检查器的行为，不是检查器里的其它检查。

要定的事：这条用例怎么办；要不要补一条 DEC 跳号仍报错的用例。

建议：按新行为改——六类跳号的用例改成期望 0 处错误，另补一条 DEC 跳号仍报「编号不是从 1 起连续」的用例。

备选：保留旧用例不改、另加新用例（`verify.sh` 会红）；不改测试，`verify.sh` 保持红。

## Answer

测试跟实际需求走。需求写的是六类容忍空号、DEC 保持 1 起连号，测试就照这个行为断言：

- 六类跳号的用例改成期望 0 处错误。
- DEC 跳号仍要报「编号不是从 1 起连续」，补一条用例断言它。
