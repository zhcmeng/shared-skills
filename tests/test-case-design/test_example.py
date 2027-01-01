#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""技能自带的材料，过不过得了技能自己的规矩。

    python tests/test-case-design/test_example.py

`references/example/` 直接放六份与产出同名的示例 JSON 文件，直接喂给 check_docs.py
要零错零提示；导读 `references/文档示例.md` 按同名小节指向这六份 JSON，
不内嵌 JSON 代码块，文中引用的条目编号都在示例 JSON 里真实存在。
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
from tcd import loader  # noqa: E402

EXAMPLE_DIR = SKILL / "references" / "example"
EXAMPLE_GUIDE = SKILL / "references" / "文档示例.md"

# 与 B5 编号识别边界一致：前缀前不紧邻 ASCII 字母、数字或下划线。
REF_ID_RE = re.compile(r"(?<![A-Za-z0-9_])((?:DEC|TM|TCOV|TC|TP|DATA|ENV)-\d+)")


def guide_sections(text):
    """按二级标题括号里的文件名切导读各节，返回 {文件名: [节正文, ...]}。"""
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


def defined_item_ids(docs):
    """收集六份示例 JSON 里定义的八个条目数组的编号集合。"""
    ids = set()
    for dec in (
        docs[loader.FILE_DECISION]["user_decisions"]
        + docs[loader.FILE_DECISION]["model_decisions"]
    ):
        ids.add(dec["id"])
    for m in docs[loader.FILE_MODEL]["models"]:
        ids.add(m["id"])
    for c in docs[loader.FILE_CASE]["coverage_items"]:
        ids.add(c["id"])
    for c in docs[loader.FILE_CASE]["cases"]:
        ids.add(c["id"])
    for p in docs[loader.FILE_PROC]["procedures"]:
        ids.add(p["id"])
    for d in docs[loader.FILE_DATA]["data_items"]:
        ids.add(d["id"])
    for e in docs[loader.FILE_ENV]["environment_items"]:
        ids.add(e["id"])
    return ids


class ExampleTests(unittest.TestCase):
    def test_example_json_files_pass_check_docs(self):
        """references/example/ 恰好六份同名 JSON，带上 numbering.json 跑 check_docs.py 零错零提示。"""
        self.assertTrue(EXAMPLE_DIR.is_dir(), f"缺示例目录：{EXAMPLE_DIR}")
        names = sorted(p.name for p in EXAMPLE_DIR.iterdir())
        self.assertEqual(names, sorted(loader.SIX_FILES))

        for name in loader.SIX_FILES:
            data = json.loads((EXAMPLE_DIR / name).read_text(encoding="utf-8"))
            self.assertIsInstance(data, dict, f"{name} 不是 JSON 对象")

        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            for name in loader.SIX_FILES:
                shutil.copyfile(EXAMPLE_DIR / name, root / name)
            shutil.copyfile(SKILL / "numbering.json", root / "numbering.json")

            buf = io.StringIO()
            with contextlib.redirect_stdout(buf):
                code = check_docs.main([str(root)])
            out = buf.getvalue()
            self.assertEqual(code, 0, out)
            self.assertIn("机械检查：0 个错误，0 个提示。", out)

    def test_guide_points_to_each_json_without_embedding_json(self):
        """导读六节各指向对应的 example/ JSON 文件，自身不内嵌 JSON 代码块。"""
        text = EXAMPLE_GUIDE.read_text(encoding="utf-8")
        sections = guide_sections(text)
        self.assertEqual(set(sections), set(loader.SIX_FILES))

        for name in loader.SIX_FILES:
            with self.subTest(name=name):
                self.assertEqual(len(sections[name]), 1, f"{name} 节应恰好出现一次")
                body = sections[name][0]
                self.assertIn(f"example/{name}", body)
                self.assertNotIn("```", body, f"{name} 节不应内嵌代码块")

    def test_guide_referenced_ids_exist_in_example_json(self):
        """导读正文与注里引用的条目编号，都在六份示例 JSON 里有定义。"""
        text = EXAMPLE_GUIDE.read_text(encoding="utf-8")
        docs = {
            name: json.loads((EXAMPLE_DIR / name).read_text(encoding="utf-8"))
            for name in loader.SIX_FILES
        }
        defined = defined_item_ids(docs)
        refs = set(REF_ID_RE.findall(text))
        self.assertGreaterEqual(len(refs), 30, "导读引用编号匹配过少，检查正则是否失效")
        missing = sorted(refs - defined)
        self.assertEqual(missing, [], f"导读引用了示例 JSON 中不存在的编号：{missing}")


if __name__ == "__main__":
    unittest.main()
