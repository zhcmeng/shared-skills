# 差距 8：落成对账（验收侧）

Type: grilling
Status: open
Blocked by: 05

## Question

对应 `../context/ideal-review-and-gaps.md` 差距 8：现行落成只看 unittest 全绿；没有 TC→测试方法映射、方法有无断言、行覆盖未命中清单；`verify-git-scope.md` §4/§5 记着补漏后 10 个文件进规程清单 19→29、unittest 只增 6 项 676→682、仍有防御分支自述未测。本票定落成对账的验收要点与归属（票 05 子问题 3 已列落成对账的位置与两类测试项；票 05 的 `## Answer` 是本票输入）。

要定的子问题：

1. **映射与断言**：每条 TC 必须映射到测试文件::方法；映射方法必须存在且有断言（assert、self.assert*、assertRaises）；映射到的测试文件必须属于某 TP 的 `test_files`（范围对账与落成对账交叉咬合）；不允许用「test_xx 断言通过」这类元用例糊弄。
2. **行覆盖**：全量跑 unittest 与行覆盖统计；未命中行必须补测或写 `accepted_uncovered` 并给理由；防无限豁免（例如只允许标防御性/不可达且有 DEC）。
3. **两类测试项**：代码测试项走 `landing-map.json` + `landing-check`（或票 05 定的形式）；技能/规则类测试项对应 `cases/*.yaml` 与 `judge.criteria`（复用 `skill-upper` 落地方案的「识别号与位置对应」表，不另建 landing-map）。
4. **归属与门禁**：落成对账放 `coding-workflow` 测评阶段（或共享脚本/参考文件）；是硬门禁还是汇报项；失败退出码与停止动作。
5. **落成完成判据**：unittest 全绿 + 映射/断言/行覆盖通过；失败的类（如 LAND-001 未映射、LAND-002 无断言、LAND-003 不存在、LAND-TEST-001 unittest 失败、LAND-COV-001 行覆盖未命中）与报告格式。

处理时必读：`../context/verify-git-scope.md` §4、§5；`../context/ideal-review-and-gaps.md` 差距 8；`plugin/skills/coding-workflow/SKILL.md` 测评节（212–216 行附近）；票 05 子问题 3。

## Comments

### 2026-12-29 建票分析（未拍板）

- **现状**：落成完成 = unittest 全绿（`verify-git-scope.md` §4/§5）；没有映射、断言检查与行覆盖清单；原会话补漏靠 `sys.settrace` 未命中行统计（L17276/L17290），10 个文件进规程清单但 unittest 只增 6 项（676→682，L18084 自述仍有防御分支未测）。
- **可选做法**：票 05 子问题 3 已列落成对账的两类测试项、`landing-map.json`、行覆盖证据、`accepted_uncovered` 等；本票补验收清单与失败类。
- **推荐**：按票 05 的结论实施；验收点：每条 TC 有映射到有断言的方法、映射文件在 TP.test_files 内、行覆盖未命中需补测或写理由、unittest 失败报错；两类测试项各自骨架（见上）。
- **与已有票的关系**：票 05 子问题 3 同一议题；本票补验收要点与失败清单，票 05 关闭后确认。
