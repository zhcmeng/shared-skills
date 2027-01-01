#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""技能自带的材料，过不过得了技能自己的规矩。

    python tests/test-case-design/test_example.py

`references/文档示例.md` 把六个 JSON 文件的填写示例收在一起，每节一个 `json`
围栏代码块。把它们按二级标题中括号里的文件名还原成六份产出，连同技能目录的
`numbering.json` 一起喂给 check_docs.py，要零错零提示；并校验 `numbering.json`
只为合法的 extra_series 对象。
"""

import contextlib
import io
import json
import re
import shutil
import sys
import tempfile
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
SKILL = HERE.parent.parent / "plugin" / "skills" / "test-case-design"
sys.path.insert(0, str(SKILL / "scripts"))
import check_docs  # noqa: E402
from tcd import loader, vocab  # noqa: E402

EXAMPLE = SKILL / "references" / "文档示例.md"
NUMBERING = SKILL / "numbering.json"

# 二级标题形如 `## 一、决策依据（Decision Basis.json）`，括号里是产出文件名。
BLOCK_RE = re.compile(r"```json\r?\n(.*?)\r?\n```", re.S)


def find_sections(text):
    """按二级标题括号里的文件名切出六节正文，返回 {文件名: [节正文, ...]}。"""
    lines = text.splitlines()
    heading_rows = [i for i, line in enumerate(lines) if line.startswith("## ")]
    sections = {}
    for position, start in enumerate(heading_rows):
        end = (
            heading_rows[position + 1]
            if position + 1 < len(heading_rows)
            else len(lines)
        )
        heading = lines[start]
        for name in loader.SIX_FILES:
            if f"（{name}）" in heading:
                body = "\n".join(lines[start + 1:end])
                sections.setdefault(name, []).append(body)
    return sections


class ExampleTests(unittest.TestCase):
    def test_example_docs_pass_check_docs(self):
        """文档示例的六节 JSON 写成六份产出，喂给 check_docs.py 零错零提示。"""
        text = EXAMPLE.read_text(encoding="utf-8")
        sections = find_sections(text)
        self.assertEqual(set(sections), set(loader.SIX_FILES))

        docs = {}
        for name in loader.SIX_FILES:
            self.assertEqual(
                len(sections[name]), 1, f"{name} 节应恰好出现一次"
            )
            blocks = BLOCK_RE.findall(sections[name][0])
            self.assertEqual(
                len(blocks), 1, f"{name} 节应恰好有一个 json 代码块"
            )
            data = json.loads(blocks[0])
            self.assertIsInstance(data, dict, f"{name} 节不是 JSON 对象")
            docs[name] = data

        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            for name in loader.SIX_FILES:
                (root / name).write_text(
                    json.dumps(docs[name], ensure_ascii=False, indent=2),
                    encoding="utf-8",
                )
            shutil.copyfile(NUMBERING, root / "numbering.json")

            buf = io.StringIO()
            with contextlib.redirect_stdout(buf):
                code = check_docs.main([str(root)])
            out = buf.getvalue()
            self.assertEqual(code, 0, out)
            self.assertIn("机械检查：0 个错误，0 个提示。", out)

            names = sorted(path.name for path in root.iterdir())
            expected = sorted(list(loader.SIX_FILES) + ["numbering.json"])
            self.assertEqual(names, expected)
            self.assertFalse(
                [path.name for path in root.iterdir() if path.suffix == ".md"]
            )

    def test_numbering_config_schema(self):
        """技能自带的 numbering.json 只为合法的 extra_series 对象。"""
        cfg = json.loads(NUMBERING.read_text(encoding="utf-8"))
        self.assertIsInstance(cfg, dict)
        self.assertEqual(set(cfg), {vocab.EXTRA_SERIES_KEY})

        series = cfg[vocab.EXTRA_SERIES_KEY]
        self.assertIsInstance(series, list)
        for item in series:
            self.assertIsInstance(item, str)
            self.assertIsNotNone(
                vocab.EXTRA_PREFIX_RE.fullmatch(item),
                f"extra_series 项不匹配 EXTRA_PREFIX_RE：{item!r}",
            )
            for builtin in vocab.BUILTIN_PREFIXES:
                self.assertFalse(
                    item == builtin or item.startswith(builtin),
                    f"extra_series 项与内建前缀冲突：{item!r} / {builtin!r}",
                )
        self.assertEqual(len(series), len(set(series)))
        self.assertEqual(series, [])


if __name__ == "__main__":
    unittest.main()
