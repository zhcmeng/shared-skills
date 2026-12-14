# 阶段 3 实施计划：导出表头

Goal：导出文件第一行写表头，字段依次为文件名、类型、大小、归档路径、处理结果。

Architecture：单模块改动，`lib/exporter.erl`。

Tech Stack：Erlang/OTP 29。

Spec：stages/stage-design-3.md

Global Constraints：表头行以换行符结尾；数据行格式不变；不引入依赖。

Review Focus：表头字段顺序与写入时机。

## 任务 1：写表头

Files：`lib/exporter.erl`
Interfaces：`export/2` 的调用方式与返回值不变
- [ ] 在模块顶部加表头常量
- [ ] 导出时先写表头行

## 任务 2：补一条导出冒烟检查

Files：`lib/exporter.erl`
Interfaces：无新增对外接口
- [ ] 导出后读回第一行，断言等于表头
