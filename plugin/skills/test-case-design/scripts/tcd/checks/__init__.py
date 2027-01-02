"""机械检查子包：默认检查的命令入口与各域检查子模块。"""

from pathlib import Path
from typing import Optional, Sequence

from .. import loader, report
from . import (
    _rules,
    coverage,
    cross,
    decisions,
    directory,
    legacy,
    model_boundary,
    model_common,
    model_combo,
    model_equiv,
    model_scenario,
    model_state,
    model_table,
    model_tree,
    numbering_check,
    schema,
    text,
)


def cmd_check(
    root: Path,
    legacy_keywords: Optional[Sequence[str]] = None,
    base: Optional[str] = None,
    json_report: Optional[Path] = None,
) -> int:
    """默认机械检查：读入、可选读基线、按序跑各检查、打印并可选写 JSON 报告。"""
    try:
        docs = loader.load(root)
    except loader.InputError as exc:
        report.emit(str(exc))
        return report.EXIT_USAGE
    baseline = None
    if base is not None:
        try:
            baseline = decisions._baseline_model_decisions(root, base)
        except loader.InputError as exc:
            report.emit(str(exc))
            return report.EXIT_USAGE
    rep = report.Report()
    directory.run(root, rep)
    try:
        schema.run(docs, rep)
        numbering_check.run(root, rep)
        decisions.run(docs, rep, baseline)
        text.run(docs, rep)
        model_common.run(docs, rep)
        model_state.run(docs, rep)
        model_table.run(docs, rep)
        model_tree.run(docs, rep)
        model_equiv.run(docs, rep)
        model_combo.run(docs, rep)
        model_boundary.run(docs, rep)
        model_scenario.run(docs, rep)
        coverage.run(docs, rep)
        cross.run(docs, rep)
        if legacy_keywords:
            legacy.run(docs, legacy_keywords, rep)
    except loader.InputError as exc:
        report.emit(str(exc))
        return report.EXIT_USAGE
    report.emit(rep.format_text())
    if json_report is not None:
        try:
            report.write_json(json_report, rep.to_json())
        except OSError as exc:
            report.emit(f"写不了报告文件：{json_report}（{exc}）")
            return report.EXIT_USAGE
    return rep.exit_code()


def cmd_rules() -> int:
    """打印完整规则、词表与阈值，返回成功退出码。"""
    report.emit(_rules.rules_text())
    return report.EXIT_OK
