# 与 0.16.0 适配计划的衔接

Type: grilling
Status: resolved

## Question

test-case-design 现在锁的是 v0.14.0、本机是 v0.16.0，这份适配要不要并进本图？机制引入的声明文件由谁在什么时候更新？文档里「读之前先跑 `skill-up --version` 对一下」那几处要不要改？

## Answer

- 不并进本图。适配已有自己的地图与四阶段计划（`.scratch/skill-up-test-case-design-adaptation/`），三张票已解决，四个阶段都还没开始。
- 衔接方式：适配阶段 2 改版本锁定时要一并改 `compat.env`。实施时在那份计划的阶段 2 文件清单里补上这一项。
- 加一道提交前检查：`compat.env`、README 散文、usage-notes 顶部、`tests/test-case-design/test_example.py` 里的 `VENDOR_PIN`，四处版本必须一致，不一致拦住提交。
- 文档里「读之前先跑 `skill-up --version` 对一下」那几处不改：机制上线后那句话仍成立，而且那两份文档正被适配阶段 2 改。
- 另记一条事实：适配计划引用的证据目录 `.tmp/research/skill-up-version-diff/` 现在不在盘上。实施适配前要确认它是不是被清掉了。
