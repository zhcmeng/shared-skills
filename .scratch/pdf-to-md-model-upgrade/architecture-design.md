# 架构设计

Status: frozen

## 适用性

本层不适用。依据：本需求改的是 `plugin/skills/pdf-to-md/` 技能内的脚本、文档与它的测试；脚本仍是本机命令行程序调 AI Studio 云端接口，不外扩系统边界；仍是原来的几个脚本（`aistudio.py`、`convert.py`、`markdown.py`、`doctor.py`），不新增、不拆分模块；删掉 pypdf 依赖只是少一个财报模式用的第三方包，不改变脚本之间的调用方向；不新增技术，不改安装与交付方式（仍随插件分发、`uv run` 运行）。
