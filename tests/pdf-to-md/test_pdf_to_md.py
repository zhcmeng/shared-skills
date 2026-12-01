import argparse
import contextlib
import dataclasses
import io
import json
import os
import subprocess
import sys
import tempfile
import threading
import time
import unittest
from concurrent.futures import Future
from unittest import mock

import requests

# 把 scripts/ 插进 sys.path，照 download-md-images 那份测试的写法
# 测试在仓库根 tests/ 下，脚本还在 plugin/skills/ 里，所以往上两层
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "..", "plugin",
                                "skills", "pdf-to-md", "scripts"))

import aistudio
import aistudio_web
import convert
import doctor
from aistudio import JobFailed, NetworkError, SubmitRejected

import markdown
from markdown import (JsonlLineError, Page, PlaceholderLeftover, allocate_names,
                      assemble, clean_markdown, convert_tables, image_downloads,
                      merge_cross_page_tables, normalize_blank_lines, parse_jsonl,
                      rewrite_image_refs, strip_page_markers,
                      strip_wrapper_tags)


class TestConvertTables(unittest.TestCase):
    def test_simple_table_becomes_pipe_table(self):
        html = ("<table><tr><th>A</th><th>B</th></tr>"
                "<tr><td>1</td><td>2</td></tr></table>")
        out = convert_tables(html)
        self.assertIn("| A", out)
        self.assertIn("| 1", out)
        self.assertNotIn("<table", out)
        self.assertNotIn("<td", out)

    def test_merged_cell_keeps_text_and_row_widths_match(self):
        html = ('<table><tr><th colspan="2">合计</th></tr>'
                '<tr><td>左</td><td>右</td></tr></table>')
        out = convert_tables(html)
        self.assertIn("合计", out)
        self.assertIn("左", out)
        self.assertIn("右", out)
        self.assertNotIn("<table", out)
        widths = {line.count("|") for line in out.splitlines() if line.strip()}
        self.assertEqual(len(widths), 1)

    @staticmethod
    def pipe_cells(out):
        """把管道表格拆成每行的格子；分隔行（只有 - 和 :）跳过。"""
        rows = []
        for line in out.splitlines():
            line = line.strip()
            if not line.startswith("|"):
                continue
            cells = [c.strip() for c in line.strip("|").split("|")]
            if all(set(c) <= set(":-") for c in cells):
                continue
            rows.append(cells)
        return rows

    def test_colspan_expands_to_full_grid(self):
        # 合并两格以上时，被合并的那些列也要占位。只把格子数原样交给
        # tabulate 的话，列数会缩成第一行的格子数，后面的数据全被挤掉。
        html = ('<table><tr><th colspan="3">合计</th></tr>'
                '<tr><td>甲</td><td>乙</td><td>丙</td></tr></table>')
        rows = self.pipe_cells(convert_tables(html))
        self.assertEqual([len(r) for r in rows], [3, 3])
        self.assertEqual(rows[0], ["合计", "", ""])
        self.assertEqual(rows[1], ["甲", "乙", "丙"])

    def test_rowspan_leaves_later_rows_empty_at_that_column(self):
        # 合并单元格的文字只放左上格，下面被它盖住的格子留空；
        # 但那些格子仍要占位，右边的内容不能往左挤。
        html = ('<table><tr><td rowspan="2">合并</td><td>右一</td></tr>'
                '<tr><td>右二</td></tr></table>')
        out = convert_tables(html)
        rows = self.pipe_cells(out)
        self.assertEqual([len(r) for r in rows], [2, 2])
        self.assertEqual(rows[0], ["合并", "右一"])
        self.assertEqual(rows[1], ["", "右二"])
        self.assertEqual(out.count("合并"), 1)

    def test_rowspan_is_consumed_even_when_a_row_runs_out_of_cells(self):
        # 第二行只有一个格子，右边那些被上面 rowspan 盖住的列轮不到写出来；
        # 它们也得算这一行消耗了一层，否则合并会多盖一行，第三行的内容被推右。
        html = ('<table><tr><td>A</td><td>B</td><td rowspan="2">C</td>'
                '<td>D</td></tr>'
                '<tr><td>E</td></tr>'
                '<tr><td>F</td><td>G</td><td>H</td><td>I</td></tr></table>')
        rows = self.pipe_cells(convert_tables(html))
        self.assertEqual(rows[1], ["E", "", "", ""])
        self.assertEqual(rows[2], ["F", "G", "H", "I"])

    def test_rowspan_and_colspan_together_keep_a_sixteen_column_grid(self):
        # 结构照分众 2024 年报第 81 页的权益变动表：表头四行合并得很厉害，
        # 数据行 16 格。展开后每一行都该是 16 列，不能只剩数据行最长的那几列。
        extra = "".join(f'<td rowspan="2">列{i}</td>' for i in range(6, 15))
        html = ('<table>'
                '<tr><td rowspan="4">项目</td><td colspan="15">2024年度</td></tr>'
                '<tr><td colspan="13">归属于母公司所有者权益</td>'
                '<td rowspan="3">少数股东权益</td>'
                '<td rowspan="3">所有者权益合计</td></tr>'
                '<tr><td rowspan="2">股本</td><td colspan="3">其他权益工具</td>'
                + extra + '</tr>'
                '<tr><td>优先股</td><td>永续债</td><td>其他</td></tr>'
                '<tr><td>合计</td>'
                + "".join(f"<td>{i}</td>" for i in range(15)) + '</tr>'
                '</table>')
        rows = self.pipe_cells(convert_tables(html))
        self.assertEqual([len(r) for r in rows], [16] * 5)
        self.assertEqual(rows[0][0], "项目")
        self.assertEqual(rows[0][1], "2024年度")
        # 合并单元格的文字只留左上格，其余留空——不是把文字重复到每一列
        self.assertEqual(rows[0][2], "")
        self.assertEqual(rows[0][15], "")
        self.assertEqual(rows[1][1], "归属于母公司所有者权益")
        self.assertEqual(rows[1][14], "少数股东权益")
        self.assertEqual(rows[1][15], "所有者权益合计")
        self.assertEqual(rows[4][0], "合计")
        self.assertEqual(rows[4][1:], [str(i) for i in range(15)])

    def test_bad_span_value_is_treated_as_one(self):
        html = '<table><tr><td colspan="abc">A</td><td>B</td></tr></table>'
        self.assertEqual(self.pipe_cells(convert_tables(html)), [["A", "B"]])

    def test_cell_with_inner_tags_keeps_only_text(self):
        html = "<table><tr><td><span>粗</span><b>体</b></td></tr></table>"
        out = convert_tables(html)
        self.assertIn("粗体", out)
        self.assertNotIn("<span", out)
        self.assertNotIn("<b>", out)

    def test_pipe_in_cell_is_escaped(self):
        html = "<table><tr><td>a|b</td></tr></table>"
        out = convert_tables(html)
        self.assertIn("a\\|b", out)

    def test_html_outside_table_is_left_alone(self):
        html = "<p>前面</p><table><tr><td>x</td></tr></table><div>后面</div>"
        out = convert_tables(html)
        self.assertIn("<p>前面</p>", out)
        self.assertIn("<div>后面</div>", out)

    def test_nested_table_is_one_span(self):
        html = ("<table><tr><td>外"
                "<table><tr><td>内</td></tr></table>"
                "</td></tr></table>")
        out = convert_tables(html)
        self.assertIn("外", out)
        self.assertIn("内", out)
        self.assertNotIn("<table", out)

    def test_unclosed_table_does_not_swallow_later_tables(self):
        # 正文里冒出一个孤立的 <table（PDF 讲 HTML 时很常见）时，
        # 它自己原样留着，但后面那张格式正常的表格照样要转
        html = ("<p>讲个 <table 标签</p>"
                "<table><tr><th>A</th><th>B</th></tr>"
                "<tr><td>1</td><td>2</td></tr></table>")
        out = convert_tables(html)
        self.assertIn("| A", out)
        self.assertIn("| 1", out)
        self.assertNotIn("<tr>", out)
        self.assertNotIn("<td>", out)

    def test_text_without_table_is_unchanged(self):
        text = "# 标题\n\n正文，里面有个 < 号。\n"
        self.assertEqual(convert_tables(text), text)

    def test_a_char_that_grows_when_lowered_does_not_shift_a_later_table(self):
        # İ（U+0130）lower() 之后是 2 个码位，拿 lower 的下标去切原文就错开一位：
        # 它后面那张表算出来的区间对不上原文，整张表被当成「认不出收尾」原样留成
        # HTML。不报错，只是表没转。
        html = (chr(0x130) + " 开头\n"
                "<table><tr><th>A</th></tr><tr><td>1</td></tr></table>")
        out = convert_tables(html)
        self.assertNotIn("<table", out)
        self.assertIn("| A", out)
        self.assertIn("| 1", out)

    def test_a_char_that_grows_when_lowered_inside_a_table_keeps_later_text(self):
        # 同一个错位的另一头：表内的 İ 让收尾下标多出一位，`</table>` 之后那一个字
        # 被当成表格的一部分切走，正文里就少了它。同样不报错。
        html = "<table><tr><td>" + chr(0x130) + "</td></tr></table>后面"
        out = convert_tables(html)
        self.assertIn("后面", out)

    def test_leftover_placeholder_raises(self):
        with self.assertRaises(PlaceholderLeftover):
            convert_tables("正文里混进了 \x00T0\x00 这种记号")


class TestStripWrapperTags(unittest.TestCase):
    def test_wrapper_tags_are_removed_but_text_stays(self):
        html = '<div style="text-align: center;">中间的话</div>'
        self.assertEqual(strip_wrapper_tags(html), "中间的话")

    def test_all_wrapper_names(self):
        for name in ("div", "span", "center", "html", "body", "p"):
            out = strip_wrapper_tags(f"<{name}>x</{name}>")
            self.assertEqual(out, "x", name)

    def test_attribute_less_unknown_tag_is_dropped(self):
        self.assertEqual(strip_wrapper_tags("前<image>后"), "前后")

    def test_stray_tag_is_only_dropped_whole(self):
        # 残标签只认光秃秃的开标签；带属性的 <image …> 连同收尾那半一起留着，
        # 不能只删收尾的一半、留下个配不平的标签
        html = '<image src="a.png">图</image>'
        self.assertEqual(strip_wrapper_tags(html), html)

    def test_bare_stray_pair_is_dropped_whole(self):
        # 开标签和收尾标签都是光秃秃的，是一对，整对删干净
        self.assertEqual(strip_wrapper_tags("<image>图</image>"), "图")

    def test_lone_stray_closing_tag_is_kept(self):
        # 没有配对的裸开标签，说明它那个开标签带了属性、被上面那条留下了，
        # 这个收尾标签也得留着，不然又剩半个
        self.assertEqual(strip_wrapper_tags("图</image>"), "图</image>")

    def test_text_that_merely_looks_like_a_tag_is_left_alone(self):
        # 认不出来又没属性的，不能一律当残标签删——正文里这些形状很常见，
        # 删了是静默丢内容，比留着一个看得见的标签坏得多
        for text in ("<name>", "List<String>", "x<y>z", "<request> 的内容"):
            self.assertEqual(strip_wrapper_tags(text), text, text)

    def test_table_and_inline_tags_are_kept(self):
        for html in ("<table><tr><td>x</td></tr></table>",
                     "<b>粗</b>", "<img src=\"a.jpg\" width=\"73%\">"):
            self.assertEqual(strip_wrapper_tags(html), html)

    def test_unknown_tag_with_attribute_is_left_alone(self):
        html = '<custom data-x="1">x</custom>'
        self.assertEqual(strip_wrapper_tags(html), html)


class TestStripPageMarkers(unittest.TestCase):
    def test_bare_page_number_line_is_dropped(self):
        self.assertEqual(strip_page_markers("第 3 页"), "")

    def test_page_number_with_total_is_dropped(self):
        for line in ("第 3 页 / 共 10 页", "第 3 页（共 10 页）", "第3页，共10页"):
            self.assertEqual(strip_page_markers(line), "", line)

    def test_dashed_page_number_is_dropped(self):
        self.assertEqual(strip_page_markers("- 12 -"), "")

    def test_english_page_marker_is_dropped(self):
        for line in ("Page 3", "Page 3 of 10", "page 12"):
            self.assertEqual(strip_page_markers(line), "", line)

    def test_marker_left_in_the_middle_of_a_line_is_kept(self):
        # 分不出来那是页码还是正文，宁可不删
        self.assertEqual(strip_page_markers("详见第 3 页"), "详见第 3 页")

    def test_only_the_marker_line_goes(self):
        self.assertEqual(strip_page_markers("正文\n第 3 页\n后文"), "正文\n\n后文")

    def test_a_line_that_merely_starts_with_the_word_page_is_kept(self):
        self.assertEqual(strip_page_markers("Page 3 讲了协议语义"),
                         "Page 3 讲了协议语义")

    def test_normal_text_is_untouched(self):
        text = "# 标题\n\n正文\n\n- 列表项"
        self.assertEqual(strip_page_markers(text), text)


class TestNormalizeBlankLines(unittest.TestCase):
    def test_trailing_spaces_gone(self):
        self.assertEqual(normalize_blank_lines("a   \nb\t\n"), "a\nb")

    def test_three_or_more_newlines_become_two(self):
        self.assertEqual(normalize_blank_lines("a\n\n\n\n\nb"), "a\n\nb")

    def test_two_newlines_are_kept(self):
        self.assertEqual(normalize_blank_lines("a\n\nb"), "a\n\nb")

    def test_leading_and_trailing_blank_lines_stripped(self):
        self.assertEqual(normalize_blank_lines("\n\n  a  \n\n"), "a")


class TestStripWrapperTagsStrayPairing(unittest.TestCase):
    """残标签按位置配对，不按名字。

    一份正文里可能既有光秃秃的 <image>，又有带属性的 <image …></image>；
    按名字收一个「出现过裸开标签」的集合，就会把后者那个 </image> 也删掉，
    剩半个配不平的开标签。
    """

    def test_bare_pair_before_attributed_pair(self):
        text = '<image>a</image> 中 <image src="b.png">c</image>'
        self.assertEqual(strip_wrapper_tags(text),
                         'a 中 <image src="b.png">c</image>')

    def test_attributed_pair_before_bare_pair(self):
        text = '<image src="b.png">c</image> 中 <image>a</image>'
        self.assertEqual(strip_wrapper_tags(text),
                         '<image src="b.png">c</image> 中 a')

    def test_bare_open_without_a_close_is_dropped(self):
        # 实测到的残留形状：光秃秃的开标签，后面压根没有收尾标签
        self.assertEqual(strip_wrapper_tags("<image>没闭合"), "没闭合")

    def test_each_bare_pair_is_dropped_on_its_own(self):
        self.assertEqual(strip_wrapper_tags("<image>a</image><image>b</image>"),
                         "ab")


class TestRewriteImageRefs(unittest.TestCase):
    def setUp(self):
        self.names = {"imgs/img_in_image_box_1_2_3_4.jpg": "img_in_image_box_1_2_3_4.jpg"}

    def resolve(self, src):
        return self.names.get(src)

    def test_img_tag_becomes_markdown(self):
        html = '<img src="imgs/img_in_image_box_1_2_3_4.jpg" alt="Image" width="73%" />'
        out = rewrite_image_refs(html, self.resolve)
        self.assertEqual(out, "![](images/img_in_image_box_1_2_3_4.jpg)")

    def test_markdown_image_is_rewritten_too(self):
        out = rewrite_image_refs("![alt](imgs/img_in_image_box_1_2_3_4.jpg)", self.resolve)
        self.assertEqual(out, "![](images/img_in_image_box_1_2_3_4.jpg)")

    def test_markdown_image_with_title_is_rewritten(self):
        out = rewrite_image_refs('![a](imgs/img_in_image_box_1_2_3_4.jpg "标题")',
                                 self.resolve)
        self.assertEqual(out, "![](images/img_in_image_box_1_2_3_4.jpg)")

    def test_unknown_src_is_left_alone(self):
        html = '<img src="https://example.com/x.png">'
        self.assertEqual(rewrite_image_refs(html, self.resolve), html)

    def test_already_localized_ref_is_left_alone(self):
        md = "![](images/img_in_image_box_1_2_3_4.jpg)"
        self.assertEqual(rewrite_image_refs(md, self.resolve), md)

    def test_no_resolve_callable_still_works(self):
        self.assertEqual(rewrite_image_refs("正文", None), "正文")


def jsonl_line(pages, error_code=0, error_msg="Success", num_pages=None,
               pruned=None):
    """造一行 JSONL。pages 是 [(正文, {图片名: 网址}), …]。

    num_pages 默认跟着项数走（跟实测结果一样）；显式给一个别的数，
    是为了造出「numPages 跟项数对不上」的行——那正是实现容易信错的坑。
    pruned 给了就按页把 prunedResult 附上（版面坐标测试用）。
    """
    results = []
    for i, (text, images) in enumerate(pages):
        item = {"markdown": {"text": text, "images": images}}
        if pruned is not None and i < len(pruned):
            item["prunedResult"] = pruned[i]
        results.append(item)
    return json.dumps({
        "errorCode": error_code,
        "errorMsg": error_msg,
        "logId": "x",
        "result": {
            "dataInfo": {"numPages": len(pages) if num_pages is None else num_pages},
            "layoutParsingResults": results,
        },
    }, ensure_ascii=False)


PREV_TABLE = ("<table><tr><th>项目</th><th>期末余额</th><th>期初余额</th></tr>"
              "<tr><td>资产总计</td><td>1</td><td>2</td></tr></table>")
NEXT_TABLE = ("<table><tr><td>流动负债：</td><td></td><td></td></tr>"
              "<tr><td>负债合计</td><td>3</td><td>4</td></tr></table>")

# 按第 75、76 页实测抄下来的版面：表格贴着页底 / 页顶，页眉和页码都在。
BOTTOM_BLOCKS = (("header", (650, 86, 1081, 108)),
                 ("table", (112, 231, 1081, 1520)),
                 ("number", (1057, 1566, 1081, 1586)))
TOP_BLOCKS = (("header", (650, 86, 1082, 108)),
              ("table", (110, 143, 1082, 1500)),
              ("number", (1057, 1566, 1081, 1586)))


def make_page(text, blocks, size=(1191, 1685), index=0, tables=None):
    """造一页。tables 不给时，把正文里的表和版面里的 table 块按顺序配上。

    数量对不上就不配——这种情况要测什么，由用例自己显式传 tables。
    """
    if tables is None:
        spans = markdown._find_table_spans(text)
        boxes = [box for label, box in blocks if label == "table"]
        if len(spans) == len(boxes):
            tables = tuple((box, text[start:end])
                           for box, (start, end) in zip(boxes, spans))
        else:
            tables = ()
    return Page(index=index, text=text, images={}, blocks=blocks,
                page_size=size, tables=tables)


class TestCrossPageTablePair(unittest.TestCase):
    IGNORED = ("header", "header_image", "footer", "footer_image",
               "number", "footnote", "aside_text")

    def pair(self, prev_blocks=BOTTOM_BLOCKS, next_blocks=TOP_BLOCKS,
             prev_text=PREV_TABLE, next_text=NEXT_TABLE,
             prev_size=(1191, 1685), next_size=(1191, 1685),
             prev_tables=None, next_tables=None):
        prev = make_page(prev_text, prev_blocks, size=prev_size, index=0,
                         tables=prev_tables)
        nxt = make_page(next_text, next_blocks, size=next_size, index=1,
                        tables=next_tables)
        return markdown._cross_page_table_pair(prev, nxt, self.IGNORED)

    def test_a_table_at_the_page_bottom_and_top_is_a_continuation(self):
        self.assertEqual(self.pair(),
                         ((0, len(PREV_TABLE)), (0, len(NEXT_TABLE))))

    def test_a_table_that_stops_mid_page_is_not_a_continuation(self):
        blocks = (("header", (650, 86, 1081, 108)),
                  ("table", (112, 231, 1081, 1200)),
                  ("number", (1057, 1566, 1081, 1586)))
        self.assertIsNone(self.pair(prev_blocks=blocks))

    def test_a_table_that_starts_low_on_the_next_page_is_not(self):
        blocks = (("header", (650, 86, 1082, 108)),
                  ("table", (110, 300, 1082, 1500)),
                  ("number", (1057, 1566, 1081, 1586)))
        self.assertIsNone(self.pair(next_blocks=blocks))

    def test_misaligned_left_or_right_edge_still_merges(self):
        # 左右边缘不再参与判断；列数对上、贴着页边就够了
        for left, right in ((200, 1082), (110, 1150)):
            with self.subTest(left=left, right=right):
                blocks = (("header", (650, 86, 1082, 108)),
                          ("table", (left, 143, right, 1500)),
                          ("number", (1057, 1566, 1081, 1586)))
                self.assertIsNotNone(self.pair(next_blocks=blocks))

    def test_different_page_sizes_still_merge(self):
        # 每页用自己的页高算容差，两页尺寸不必相同
        self.assertIsNotNone(self.pair(next_size=(1000, 1500)))

    def test_missing_anchor_falls_back_to_the_paper_edge(self):
        # 没有页码/页脚时以下纸边为准；没有页眉时以上纸边为准
        no_number = (("header", (650, 86, 1081, 108)),
                     ("table", (112, 231, 1081, 1520)))
        self.assertIsNotNone(self.pair(prev_blocks=no_number))
        no_header = (("table", (110, 143, 1082, 1500)),
                     ("number", (1057, 1566, 1081, 1586)))
        self.assertIsNotNone(self.pair(next_blocks=no_header))

    def test_footer_can_stand_in_for_a_missing_number(self):
        footer = (("header", (650, 86, 1081, 108)),
                  ("table", (112, 231, 1081, 1520)),
                  ("footer", (400, 1580, 800, 1600)))
        self.assertIsNotNone(self.pair(prev_blocks=footer))

    def test_a_page_number_above_the_table_does_not_count(self):
        # 页码在页眉区时，「表底边 >= 页码顶边」会恒成立，页中的表不能被接走
        blocks = (("number", (57, 86, 80, 108)),
                  ("header", (650, 86, 1081, 108)),
                  ("table", (112, 231, 1081, 1200)))
        self.assertIsNone(self.pair(prev_blocks=blocks))

    def test_multiple_page_numbers_use_the_one_below_the_table(self):
        blocks = (("header", (650, 86, 1081, 108)),
                  ("table", (112, 231, 1081, 1400)),
                  ("number", (1057, 1200, 1081, 1220)),
                  ("number", (1057, 1566, 1081, 1586)))
        self.assertIsNone(self.pair(prev_blocks=blocks))

    def test_a_header_below_the_table_does_not_count(self):
        # 表本身没贴页顶；下面那块页眉不能被拿来当页顶参照
        blocks = (("table", (110, 300, 1082, 1500)),
                  ("header", (650, 1520, 1082, 1540)),
                  ("number", (1057, 1566, 1081, 1586)))
        self.assertIsNone(self.pair(next_blocks=blocks))

    def test_different_column_counts_block_the_merge(self):
        two_cols = ("<table><tr><td>流动负债：</td><td></td></tr>"
                    "<tr><td>负债合计</td><td>3</td></tr></table>")
        self.assertIsNone(self.pair(next_text=two_cols))

    def test_a_phantom_empty_column_does_not_block_the_merge(self):
        # 第 74 页实测：每行 4 个 <td>，第 2 列整列为空；有效列数是 3。
        phantom = ("<table><tr><td>流动负债：</td><td></td><td></td><td></td></tr>"
                   "<tr><td>负债合计</td><td></td><td>3</td><td>4</td></tr></table>")
        self.assertIsNotNone(self.pair(next_text=phantom))

    def test_a_trailing_total_cell_does_not_block_the_merge(self):
        # 第 163 页实测：续页多出最右一格，分类行的合计金额落在那里；
        # 这一格其实是最后一列的延续，不是新的一列。
        spill = ("<table><tr><td>流动负债：</td><td></td><td></td><td>5</td></tr>"
                 "<tr><td>负债合计</td><td>3</td><td>4</td><td></td></tr></table>")
        self.assertIsNotNone(self.pair(next_text=spill))

    def test_a_real_extra_column_still_blocks_the_merge(self):
        cases = (
            # 最右两列在同一行都有值，是真多出来的一列
            ("<tr><td>流动负债：</td><td></td><td></td><td>5</td></tr>"
             "<tr><td>负债合计</td><td>3</td><td>4</td><td>6</td></tr>"),
            # 最右一格出现在「名称 + 外币余额 + 合计」三格的行里，不像合计溢出
            ("<tr><td>流动负债：</td><td>9</td><td></td><td>5</td></tr>"
             "<tr><td>负债合计</td><td>3</td><td>4</td><td></td></tr>"),
        )
        for rows in cases:
            with self.subTest(rows=rows):
                self.assertIsNone(
                    self.pair(next_text=f"<table>{rows}</table>"))

    def test_a_paragraph_before_or_after_the_table_blocks_the_merge(self):
        after = (("header", (650, 86, 1081, 108)),
                 ("table", (112, 231, 1081, 1520)),
                 ("text", (112, 1530, 1081, 1550)),
                 ("number", (1057, 1566, 1081, 1586)))
        self.assertIsNone(self.pair(prev_blocks=after))
        before = (("header", (650, 86, 1082, 108)),
                  ("text", (112, 110, 1082, 140)),
                  ("table", (110, 143, 1082, 1500)),
                  ("number", (1057, 1566, 1081, 1586)))
        self.assertIsNone(self.pair(next_blocks=before))

    def test_text_outside_the_table_does_not_block_the_merge(self):
        # 表贴着页边时，页边之外的前后文字不参与判断
        self.assertIsNotNone(self.pair(prev_text=PREV_TABLE + "\n后记"))
        self.assertIsNotNone(self.pair(next_text="前言\n" + NEXT_TABLE))

    def test_content_on_the_far_side_of_the_table_is_allowed(self):
        # 实测第 75 页表格前面有标题、第 76 页表格后面有签名行，都不该挡合并
        self.assertIsNotNone(
            self.pair(prev_text="2、母公司资产负债表\n" + PREV_TABLE))
        self.assertIsNotNone(
            self.pair(next_text=NEXT_TABLE + "\n\n法定代表人：江南春"))

    def test_an_extra_table_block_elsewhere_does_not_block_the_merge(self):
        # 只看页边那张表；别处多一块版面表格、正文里没有，不影响
        blocks = (("header", (650, 86, 1081, 108)),
                  ("table", (112, 231, 1081, 1520)),
                  ("table", (112, 100, 1081, 200)),
                  ("number", (1057, 1566, 1081, 1586)))
        self.assertIsNotNone(self.pair(
            prev_blocks=blocks,
            prev_tables=(((112.0, 231.0, 1081.0, 1520.0), PREV_TABLE),)))

    def test_pages_without_a_page_size_do_not_merge(self):
        self.assertIsNone(self.pair(next_size=None))


HEADER_3COL = "<tr><th>项目</th><th>期末余额</th><th>期初余额</th></tr>"


class TestMergeCrossPageTables(unittest.TestCase):
    IGNORED = {"header", "number"}

    @staticmethod
    def table(*rows):
        return "<table>" + "".join(rows) + "</table>"

    def pages(self, prev_rows, next_rows, next_tail="", prev_tail=""):
        prev = make_page(self.table(*prev_rows) + prev_tail,
                         BOTTOM_BLOCKS, index=0)
        nxt = make_page(self.table(*next_rows) + next_tail,
                        TOP_BLOCKS, index=1)
        return prev, nxt

    def merge(self, pages):
        return merge_cross_page_tables(pages, ignore_labels=self.IGNORED)

    def test_rows_are_appended_and_the_header_appears_once(self):
        prev, nxt = self.pages(
            (HEADER_3COL, "<tr><td>资产总计</td><td>1</td><td>2</td></tr>"),
            ("<tr><td>流动负债：</td><td></td><td></td></tr>",
             "<tr><td>负债合计</td><td>3</td><td>4</td></tr>"),
            "\n\n法定代表人：江南春")
        merged = self.merge([prev, nxt])
        md = clean_markdown(merged[0].text, None)
        self.assertEqual(md.count("| 项目"), 1)
        self.assertIn("| 资产总计", md)
        self.assertIn("| 流动负债：", md)
        self.assertEqual(clean_markdown(merged[1].text, None).strip(),
                         "法定代表人：江南春")

    def test_a_repeated_header_row_is_dropped(self):
        prev, nxt = self.pages(
            (HEADER_3COL, "<tr><td>资产总计</td><td>1</td><td>2</td></tr>"),
            (HEADER_3COL, "<tr><td>流动负债：</td><td></td><td></td></tr>"))
        md = clean_markdown(self.merge([prev, nxt])[0].text, None)
        self.assertEqual(md.count("| 项目"), 1)
        self.assertEqual(md.count("| 流动负债："), 1)
        self.assertIn("| 资产总计", md)

    def test_a_phantom_empty_column_is_dropped_when_merging(self):
        # 不丢这一列的话，接过来的行会比根表多一列，金额整体错位
        phantom = ("<tr><td>流动负债：</td><td></td><td></td><td></td></tr>"
                   "<tr><td>负债合计</td><td></td><td>3</td><td>4</td></tr>")
        prev, nxt = self.pages(
            (HEADER_3COL, "<tr><td>资产总计</td><td>1</td><td>2</td></tr>"),
            (phantom,))
        md = clean_markdown(self.merge([prev, nxt])[0].text, None)
        for text in ("项目", "资产总计", "流动负债：", "负债合计"):
            line = next(line for line in md.splitlines() if text in line)
            self.assertEqual(line.count("|"), 4, line)

    def test_a_trailing_total_cell_is_folded_into_the_last_column(self):
        # 分类行的合计落在最右一格；接进 3 列表时要落回最后一列，不能多一列
        spill = ("<tr><td>流动负债：</td><td></td><td></td><td>5</td></tr>"
                 "<tr><td>负债合计</td><td>3</td><td>4</td><td></td></tr>")
        prev, nxt = self.pages(
            (HEADER_3COL, "<tr><td>资产总计</td><td>1</td><td>2</td></tr>"),
            (spill,))
        md = clean_markdown(self.merge([prev, nxt])[0].text, None)
        for text in ("项目", "资产总计", "流动负债：", "负债合计"):
            line = next(line for line in md.splitlines() if text in line)
            self.assertEqual(line.count("|"), 4, line)
        row = next(line for line in md.splitlines() if "流动负债：" in line)
        self.assertIn("5", row)

    def test_a_repeated_header_with_a_phantom_column_is_dropped(self):
        phantom_header = ("<tr><th>项目</th><th></th><th>期末余额</th>"
                          "<th>期初余额</th></tr>")
        prev, nxt = self.pages(
            (HEADER_3COL, "<tr><td>资产总计</td><td>1</td><td>2</td></tr>"),
            (phantom_header,
             "<tr><td>流动负债：</td><td></td><td></td><td></td></tr>"))
        md = clean_markdown(self.merge([prev, nxt])[0].text, None)
        self.assertEqual(md.count("| 项目"), 1)
        self.assertEqual(md.count("| 流动负债："), 1)

    def test_a_repeated_multi_row_header_is_dropped(self):
        header = ("<tr><th>项目</th><th>期末余额</th><th>期初余额</th></tr>"
                  "<tr><th></th><th>2024年</th><th>2023年</th></tr>")
        prev, nxt = self.pages(
            (header, "<tr><td>资产总计</td><td>1</td><td>2</td></tr>"),
            (header, "<tr><td>流动负债：</td><td></td><td></td></tr>"))
        md = clean_markdown(self.merge([prev, nxt])[0].text, None)
        self.assertEqual(md.count("| 项目"), 1)
        self.assertEqual(md.count("| 期末余额"), 1)
        self.assertEqual(md.count("2024年"), 1)
        self.assertIn("| 流动负债：", md)

    def test_a_data_first_row_is_kept(self):
        prev, nxt = self.pages(
            (HEADER_3COL, "<tr><td>资产总计</td><td>1</td><td>2</td></tr>"),
            ("<tr><td>流动资产合计</td><td>9,657,775,018.21</td>"
             "<td>12,226,744,131.71</td></tr>",))
        md = clean_markdown(self.merge([prev, nxt])[0].text, None)
        self.assertEqual(md.count("| 流动资产合计"), 1)
        self.assertIn("| 资产总计", md)

    def test_a_new_table_header_no_longer_blocks_the_merge(self):
        # 位置和列数对上就接；第一行像不像新表头不再参与判断
        prev, nxt = self.pages(
            (HEADER_3COL, "<tr><td>资产总计</td><td>1</td><td>2</td></tr>"),
            ("<tr><td>项目</td><td>金额</td><td>占比</td></tr>",
             "<tr><td>货币资金</td><td>5</td><td>6</td></tr>"))
        merged = self.merge([prev, nxt])
        self.assertIn("货币资金", clean_markdown(merged[0].text, None))
        self.assertFalse(
            clean_markdown(merged[1].text, None).lstrip().startswith("|"))

    def test_three_pages_form_one_table(self):
        mid_blocks = (("header", (650, 86, 1081, 108)),
                      ("table", (112, 143, 1081, 1520)),
                      ("number", (1057, 1566, 1081, 1586)))
        p1 = make_page(
            self.table(HEADER_3COL,
                       "<tr><td>第一页数据</td><td>1</td><td>2</td></tr>"),
            BOTTOM_BLOCKS, index=0)
        p2 = make_page(
            self.table(HEADER_3COL,
                       "<tr><td>第二页数据</td><td>3</td><td>4</td></tr>"),
            mid_blocks, index=1)
        p3 = make_page(
            self.table(HEADER_3COL,
                       "<tr><td>第三页数据</td><td>5</td><td>6</td></tr>"),
            TOP_BLOCKS, index=2)
        merged = self.merge([p1, p2, p3])
        md = clean_markdown(merged[0].text, None)
        self.assertEqual(md.count("| 项目"), 1)
        for row in ("| 第一页数据", "| 第二页数据", "| 第三页数据"):
            self.assertIn(row, md)

    def test_a_chain_aligns_every_page_to_the_same_columns(self):
        # 实测第 162～165 页：第二页最右多一格合计，第三页中间多一列全空，
        # 第四页回到 3 列。逐对看都能对齐，但根表和第四页的列数不同；
        # 整条链必须统一到一个两边都放得下的列数。
        mid_blocks = (("header", (650, 86, 1081, 108)),
                      ("table", (112, 143, 1081, 1520)),
                      ("number", (1057, 1566, 1081, 1586)))
        p1 = make_page(
            self.table(HEADER_3COL,
                       "<tr><td>第一页</td><td>1</td><td>2</td></tr>"),
            BOTTOM_BLOCKS, index=0)
        p2 = make_page(
            self.table("<tr><td>第二页：</td><td></td><td></td><td>5</td></tr>",
                       "<tr><td>明细二</td><td>3</td><td>4</td><td></td></tr>"),
            mid_blocks, index=1)
        p3 = make_page(
            self.table("<tr><td>第三页：</td><td></td><td></td><td></td></tr>",
                       "<tr><td>明细三</td><td>6</td><td></td><td>7</td></tr>"),
            mid_blocks, index=2)
        p4 = make_page(
            self.table("<tr><td>第四页：</td><td></td><td></td></tr>",
                       "<tr><td>明细四</td><td>8</td><td>9</td></tr>"),
            TOP_BLOCKS, index=3)
        merged = self.merge([p1, p2, p3, p4])
        md = clean_markdown(merged[0].text, None)
        for text in ("第一页", "第二页：", "明细二", "第三页：",
                     "明细三", "第四页：", "明细四"):
            self.assertIn(text, md)
        for page in merged[1:]:
            self.assertEqual(clean_markdown(page.text, None).strip(), "")
        for line in md.splitlines():
            if line.startswith("|"):
                self.assertEqual(line.count("|"), 4, line)

    def test_a_later_page_still_drops_the_root_header(self):
        # 第二页没有重复表头、第三页又重复了原始表头：跟根表比才删得掉
        mid_blocks = (("header", (650, 86, 1081, 108)),
                      ("table", (112, 143, 1081, 1520)),
                      ("number", (1057, 1566, 1081, 1586)))
        p1 = make_page(
            self.table(HEADER_3COL,
                       "<tr><td>第一页数据</td><td>1</td><td>2</td></tr>"),
            BOTTOM_BLOCKS, index=0)
        p2 = make_page(
            self.table("<tr><td>第二页数据</td><td>3</td><td>4</td></tr>"),
            mid_blocks, index=1)
        p3 = make_page(
            self.table(HEADER_3COL,
                       "<tr><td>第三页数据</td><td>5</td><td>6</td></tr>"),
            TOP_BLOCKS, index=2)
        md = clean_markdown(self.merge([p1, p2, p3])[0].text, None)
        self.assertEqual(md.count("| 项目"), 1)
        for row in ("| 第一页数据", "| 第二页数据", "| 第三页数据"):
            self.assertIn(row, md)

    def test_at_most_five_header_rows_are_dropped(self):
        rows = tuple(f"<tr><th>列{i}</th><th>期末{i}</th><th>期初{i}</th></tr>"
                     for i in range(1, 7))
        prev, nxt = self.pages(
            rows + ("<tr><td>资产总计</td><td>1</td><td>2</td></tr>",),
            rows + ("<tr><td>流动负债：</td><td></td><td></td></tr>",))
        md = clean_markdown(self.merge([prev, nxt])[0].text, None)
        self.assertEqual(md.count("| 列5"), 1)
        self.assertEqual(md.count("| 列6"), 2)
        self.assertIn("| 流动负债：", md)

    def test_two_chains_on_one_page_do_not_cross(self):
        a_header = "<tr><th>项目</th><th>余额</th><th>占比</th></tr>"
        b_header = "<tr><th>项目</th><th>数量</th><th>金额</th></tr>"
        mid_blocks = (("header", (650, 86, 1081, 108)),
                      ("table", (112, 143, 1081, 400)),
                      ("table", (112, 800, 1081, 1520)),
                      ("number", (1057, 1566, 1081, 1586)))
        p1 = make_page(
            self.table(a_header, "<tr><td>A1</td><td>1</td><td>2</td></tr>"),
            BOTTOM_BLOCKS, index=0)
        p2 = make_page(
            self.table("<tr><td>A2</td><td>3</td><td>4</td></tr>")
            + "\n\n分隔段\n\n"
            + self.table(b_header, "<tr><td>B1</td><td>5</td><td>6</td></tr>"),
            mid_blocks, index=1)
        p3 = make_page(
            self.table(b_header, "<tr><td>B2</td><td>7</td><td>8</td></tr>")
            + "\n\n结尾\n\n"
            + self.table("<tr><td>C</td><td>9</td><td>10</td></tr>"),
            mid_blocks, index=2)
        merged = self.merge([p1, p2, p3])
        md0 = clean_markdown(merged[0].text, None)
        md1 = clean_markdown(merged[1].text, None)
        md2 = clean_markdown(merged[2].text, None)
        self.assertIn("| A1", md0)
        self.assertIn("| A2", md0)
        self.assertNotIn("| B2", md0)
        self.assertIn("分隔段", md1)
        self.assertIn("| B1", md1)
        self.assertIn("| B2", md1)
        self.assertNotIn("| A2", md1)
        self.assertIn("| C", md2)

    def test_a_table_with_an_image_is_not_merged(self):
        prev, nxt = self.pages(
            (HEADER_3COL, "<tr><td>资产总计</td><td>1</td><td>2</td></tr>"),
            ('<tr><td>流动负债：<img src="imgs/x.jpg"/></td>'
             "<td></td><td></td></tr>",),
            "\n\n法定代表人：江南春")
        merged = self.merge([prev, nxt])
        self.assertNotIn("流动负债", clean_markdown(merged[0].text, None))
        self.assertTrue(
            clean_markdown(merged[1].text, None).lstrip().startswith("|"))

    def test_a_table_with_a_markdown_image_is_not_merged(self):
        prev, nxt = self.pages(
            (HEADER_3COL, "<tr><td>资产总计</td><td>1</td><td>2</td></tr>"),
            ("<tr><td>流动负债：![](imgs/x.jpg)</td><td></td><td></td></tr>",),
            "\n\n法定代表人：江南春")
        merged = self.merge([prev, nxt])
        self.assertNotIn("流动负债", clean_markdown(merged[0].text, None))
        self.assertTrue(
            clean_markdown(merged[1].text, None).lstrip().startswith("|"))

    def test_a_root_table_with_an_image_is_not_merged(self):
        # 接的过程会把格子压成纯文字；上一页那张表带图也会丢，所以两张都查
        prev, nxt = self.pages(
            (HEADER_3COL,
             '<tr><td>资产总计<img src="imgs/x.jpg"/></td><td>1</td><td>2</td></tr>'),
            ("<tr><td>流动负债：</td><td></td><td></td></tr>",))
        merged = self.merge([prev, nxt])
        self.assertNotIn("流动负债", clean_markdown(merged[0].text, None))
        self.assertTrue(
            clean_markdown(merged[1].text, None).lstrip().startswith("|"))

    def test_text_after_the_previous_table_stays_after_the_merged_table(self):
        prev, nxt = self.pages(
            (HEADER_3COL, "<tr><td>资产总计</td><td>1</td><td>2</td></tr>"),
            ("<tr><td>流动负债：</td><td></td><td></td></tr>",),
            prev_tail="\n\n后记")
        md0 = clean_markdown(self.merge([prev, nxt])[0].text, None)
        self.assertIn("| 流动负债：", md0)
        self.assertLess(md0.index("| 流动负债："), md0.index("后记"))

    def test_text_after_the_next_table_is_preserved(self):
        prev, nxt = self.pages(
            (HEADER_3COL, "<tr><td>资产总计</td><td>1</td><td>2</td></tr>"),
            ("<tr><td>流动负债：</td><td></td><td></td></tr>",),
            "\n\n法定代表人：江南春\n\n主管会计工作负责人：孔微微")
        merged = self.merge([prev, nxt])
        self.assertEqual(
            clean_markdown(merged[1].text, None).strip(),
            "法定代表人：江南春\n\n主管会计工作负责人：孔微微")

    def test_the_input_pages_are_not_modified(self):
        prev, nxt = self.pages(
            (HEADER_3COL, "<tr><td>资产总计</td><td>1</td><td>2</td></tr>"),
            ("<tr><td>流动负债：</td><td></td><td></td></tr>",))
        before = (prev.text, nxt.text)
        self.merge([prev, nxt])
        self.assertEqual((prev.text, nxt.text), before)


class TestParseJsonl(unittest.TestCase):
    def test_flat_order_is_line_then_page(self):
        raw = "\n".join([
            jsonl_line([("一", {}), ("二", {})]),
            jsonl_line([("三", {})]),
        ])
        pages = parse_jsonl(raw)
        self.assertEqual([p.text for p in pages], ["一", "二", "三"])
        self.assertEqual([p.index for p in pages], [0, 1, 2])

    def test_page_count_is_not_hardcoded_to_three(self):
        raw = "\n".join([jsonl_line([("一", {})]), jsonl_line([("二", {}), ("三", {})])])
        self.assertEqual(len(parse_jsonl(raw)), 3)

    def test_blank_lines_are_skipped(self):
        raw = jsonl_line([("一", {})]) + "\n\n   \n"
        self.assertEqual(len(parse_jsonl(raw)), 1)

    def test_images_are_collected_per_page(self):
        raw = jsonl_line([("一", {"imgs/a.jpg": "https://x/a.jpg"}),
                          ("二", {"imgs/a.jpg": "https://x/b.jpg"})])
        pages = parse_jsonl(raw)
        self.assertEqual(pages[0].images, {"imgs/a.jpg": "https://x/a.jpg"})
        self.assertEqual(pages[1].images, {"imgs/a.jpg": "https://x/b.jpg"})

    def test_missing_markdown_field_becomes_empty_text(self):
        raw = json.dumps({"errorCode": 0, "result": {"layoutParsingResults": [{}]}})
        pages = parse_jsonl(raw)
        self.assertEqual(pages[0].text, "")
        self.assertEqual(pages[0].images, {})

    def test_empty_result_gives_no_pages(self):
        raw = json.dumps({"errorCode": 0, "result": {}})
        self.assertEqual(parse_jsonl(raw), [])

    def test_line_level_error_raises(self):
        raw = jsonl_line([("一", {})], error_code=10004, error_msg="文件格式不支持")
        with self.assertRaises(JsonlLineError) as ctx:
            parse_jsonl(raw)
        self.assertIn("文件格式不支持", str(ctx.exception))
        self.assertIn("第 1 行", str(ctx.exception))

    def test_page_count_follows_the_items_not_num_pages(self):
        # numPages 是行内标记，靠不住；页数只跟 layoutParsingResults 的项数走
        raw = jsonl_line([("一", {}), ("二", {})], num_pages=9)
        self.assertEqual(len(parse_jsonl(raw)), 2)

    def test_a_smaller_num_pages_does_not_truncate_the_pages(self):
        # 反方向：numPages 比项数小的时候也不许拿它截断
        raw = jsonl_line([("一", {}), ("二", {})], num_pages=1)
        self.assertEqual([p.text for p in parse_jsonl(raw)], ["一", "二"])

    def test_unparsable_line_raises_with_line_number(self):
        # 代理塞回来的 HTML、被截断的半行、任何非 JSON：解析不了也得抛自己的
        # 异常类。上层并发那层只接得住 JsonlLineError，漏出去会让整批跑崩，
        # 而不是只让这一份失败。
        raw = jsonl_line([("一", {})]) + '\n{"errorCode": 0, "result": {"layout'
        with self.assertRaises(JsonlLineError) as ctx:
            parse_jsonl(raw)
        self.assertIn("第 2 行", str(ctx.exception))

    def test_non_object_top_level_raises(self):
        # 合法 JSON、形状不对：网关回 null／[]／裸数字／裸字符串。
        # 这些一样会让 obj.get(...) 抛 AttributeError 漏出去、掀翻整批。
        for raw in ("null", "[]", "123", '"成功"'):
            with self.assertRaises(JsonlLineError) as ctx:
                parse_jsonl(raw)
            self.assertIn("第 1 行", str(ctx.exception), raw)

    def test_result_that_is_not_an_object_raises(self):
        raw = json.dumps({"errorCode": 0, "result": "x"})
        with self.assertRaises(JsonlLineError) as ctx:
            parse_jsonl(raw)
        self.assertIn("result", str(ctx.exception))
        self.assertIn("第 1 行", str(ctx.exception))

    def test_malformed_nested_fields_raise(self):
        cases = [
            {"result": {"layoutParsingResults": "x"}},
            {"result": {"layoutParsingResults": [42]}},
            {"result": {"layoutParsingResults": [{"markdown": "x"}]}},
            {"result": {"layoutParsingResults": [{"markdown": {"images": "x"}}]}},
            {"result": {"layoutParsingResults": [{"markdown": {"text": 42}}]}},
        ]
        for case in cases:
            raw = json.dumps({"errorCode": 0, **case})
            with self.assertRaises(JsonlLineError) as ctx:
                parse_jsonl(raw)
            self.assertIn("第 1 行", str(ctx.exception), case)

    def test_malformed_shape_on_a_later_line_reports_that_line(self):
        raw = jsonl_line([("一", {})]) + "\n" + json.dumps(
            {"errorCode": 0, "result": 5})
        with self.assertRaises(JsonlLineError) as ctx:
            parse_jsonl(raw)
        self.assertIn("第 2 行", str(ctx.exception))

    def test_a_number_too_big_for_python_raises_our_own_error(self):
        # JSON 本身合法，超的是 Python 自己的整数位数上限（4300 位）：json.loads
        # 抛的是裸 ValueError，不在并发那层的捕获表里，一份这样的结果会把整批带走。
        raw = ('{"errorCode": 0, "result": {"layoutParsingResults": [], '
               '"big": ' + "9" * 4301 + "}}")
        with self.assertRaises(JsonlLineError) as ctx:
            parse_jsonl(raw)
        self.assertIn("第 1 行", str(ctx.exception))
        # 这份 JSON 是合法的，报错别一口咬定「不是合法 JSON」——超的是 Python
        # 自己的读法，用户拿到的线索得指对地方
        self.assertIn("数值太大", str(ctx.exception))

    def test_a_deeply_nested_line_raises_our_own_error(self):
        # RecursionError 不是 ValueError 的子类，只放宽成 ValueError 接不住它
        raw = '{"errorCode": 0, "x": ' + "[" * 100000 + "]" * 100000 + "}"
        with self.assertRaises(JsonlLineError) as ctx:
            parse_jsonl(raw)
        self.assertIn("第 1 行", str(ctx.exception))

    def test_input_that_is_not_text_raises_our_own_error(self):
        # 走到这一步该拿到的是 JSONL 正文；给了别的东西（取结果那一步出了岔子）
        # 也不能让 AttributeError 烂在 .splitlines() 上——那一样是掀翻整批。
        for raw in (None, 42, ["一行"]):
            with self.subTest(raw=raw):
                with self.assertRaises(JsonlLineError):
                    parse_jsonl(raw)

    def test_a_falsy_shaped_result_is_a_shape_error_not_an_empty_document(self):
        # {"result": []}：`[]` 是假值，被调用处的 `or {}` 悄悄换成 {}，于是解析出
        # 0 页、报「一页都没解析出来」——用户被引去查自己的 PDF，而真相是服务
        # 换了结构。给了个不是那个形状的值，就得按形状不对报出来。
        raw = json.dumps({"errorCode": 0, "result": []})
        with self.assertRaises(JsonlLineError) as ctx:
            parse_jsonl(raw)
        self.assertIn("result", str(ctx.exception))

    def test_a_falsy_shaped_item_list_is_a_shape_error(self):
        # {"layoutParsingResults": {}}：同一个坑的另一个入口，`{}` 也是假值
        raw = json.dumps({"errorCode": 0,
                          "result": {"layoutParsingResults": {}}})
        with self.assertRaises(JsonlLineError) as ctx:
            parse_jsonl(raw)
        self.assertIn("layoutParsingResults", str(ctx.exception))

    def test_a_bad_item_says_which_item_it_is(self):
        # 一行通常装 3 页。不带序号的话，用户得自己数到第几项才知道是哪一页
        raw = json.dumps({"errorCode": 0, "result": {"layoutParsingResults": [
            {"markdown": {"text": "一"}}, 42]}})
        with self.assertRaises(JsonlLineError) as ctx:
            parse_jsonl(raw)
        self.assertIn("第 1 行", str(ctx.exception))
        self.assertIn("第 2 项", str(ctx.exception))

    def test_blocks_and_page_size_are_read(self):
        table_html = "<table><tr><td>项目</td></tr></table>"
        pruned = {"width": 1191, "height": 1685, "parsing_res_list": [
            {"block_label": "header", "block_bbox": [650, 86, 1081, 108]},
            {"block_label": "table", "block_bbox": [112, 231, 1081, 1520],
             "block_content": table_html}]}
        raw = jsonl_line([("正文", {})], pruned=[pruned])
        page = parse_jsonl(raw)[0]
        self.assertEqual(page.page_size, (1191.0, 1685.0))
        self.assertEqual(page.blocks,
                         (("header", (650.0, 86.0, 1081.0, 108.0)),
                          ("table", (112.0, 231.0, 1081.0, 1520.0))))
        self.assertEqual(page.tables,
                         (((112.0, 231.0, 1081.0, 1520.0), table_html),))

    def test_a_table_block_without_content_is_not_in_tables(self):
        pruned = {"width": 1191, "height": 1685, "parsing_res_list": [
            {"block_label": "table", "block_bbox": [1, 2, 3, 4]}]}
        page = parse_jsonl(jsonl_line([("正文", {})], pruned=[pruned]))[0]
        self.assertEqual(page.blocks, (("table", (1.0, 2.0, 3.0, 4.0)),))
        self.assertEqual(page.tables, ())

    def test_no_pruned_result_gives_empty_geometry(self):
        page = parse_jsonl(jsonl_line([("正文", {})]))[0]
        self.assertEqual(page.blocks, ())
        self.assertIsNone(page.page_size)
        self.assertEqual(page.tables, ())

    def test_malformed_blocks_are_skipped(self):
        table_html = "<table><tr><td>有效</td></tr></table>"
        pruned = {"width": 1191, "height": 1685, "parsing_res_list": [
            {"block_label": "table", "block_bbox": [1, 2, 3]},
            {"block_label": "table", "block_bbox": "x"},
            {"block_label": 7, "block_bbox": [1, 2, 3, 4]},
            {"block_label": "table", "block_bbox": [1, 2, 3, 4],
             "block_content": table_html}]}
        page = parse_jsonl(jsonl_line([("正文", {})], pruned=[pruned]))[0]
        self.assertEqual(page.blocks, (("table", (1.0, 2.0, 3.0, 4.0)),))
        self.assertEqual(page.tables,
                         (((1.0, 2.0, 3.0, 4.0), table_html),))

    def test_a_non_dict_pruned_result_is_treated_as_no_geometry(self):
        # 版面坐标只用来判断跨页表格；服务给坏了不该让一份本来能转的文档失败
        raw = json.dumps({"errorCode": 0, "result": {"layoutParsingResults": [
            {"markdown": {"text": "正文"}, "prunedResult": []}]}})
        page = parse_jsonl(raw)[0]
        self.assertEqual(page.text, "正文")
        self.assertEqual(page.blocks, ())
        self.assertIsNone(page.page_size)
        self.assertEqual(page.tables, ())

    def test_geometry_does_not_change_the_assembled_output(self):
        text = "<table><tr><td>项目</td><td>金额</td></tr></table>"
        with_geometry = parse_jsonl(jsonl_line(
            [(text, {})], pruned=[{"width": 1191, "height": 1685,
                                   "parsing_res_list": []}]))
        without = parse_jsonl(jsonl_line([(text, {})]))
        self.assertEqual(
            assemble(with_geometry, allocate_names(with_geometry)),
            assemble(without, allocate_names(without)))


class TestParseOfficialJson(unittest.TestCase):
    def item(self, text="正文", images=None, width=None, height=None,
             blocks=None):
        pruned = {"parsing_res_list": blocks or []}
        if width is not None:
            pruned["width"] = width
        if height is not None:
            pruned["height"] = height
        return {"markdown": {"text": text, "images": images or {}},
                "prunedResult": pruned}

    def test_a_top_level_list_is_one_page_per_item(self):
        raw = json.dumps([self.item("a"), self.item("b")])
        pages = markdown.parse_official_json(raw)
        self.assertEqual([p.text for p in pages], ["a", "b"])
        self.assertEqual([p.index for p in pages], [0, 1])

    def test_a_layout_parsing_results_object_is_accepted(self):
        raw = json.dumps({"layoutParsingResults": [self.item("a")]})
        pages = markdown.parse_official_json(raw)
        self.assertEqual(len(pages), 1)
        self.assertEqual(pages[0].text, "a")

    def test_images_and_geometry_are_collected(self):
        raw = json.dumps([self.item(
            images={"imgs/a.jpg": "https://example.com/a.jpg"},
            width=1191, height=1685,
            blocks=[{"block_label": "table", "block_bbox": [1, 2, 3, 4],
                     "block_content": "<table><tr><td>x</td></tr></table>"}])])
        page = markdown.parse_official_json(raw)[0]
        self.assertEqual(page.images,
                         {"imgs/a.jpg": "https://example.com/a.jpg"})
        self.assertEqual(page.page_size, (1191.0, 1685.0))
        self.assertEqual(page.blocks, (("table", (1.0, 2.0, 3.0, 4.0)),))
        self.assertEqual(len(page.tables), 1)

    def test_missing_markdown_and_pruned_result_are_tolerated(self):
        raw = json.dumps([{}])
        page = markdown.parse_official_json(raw)[0]
        self.assertEqual(page.text, "")
        self.assertEqual(page.images, {})
        self.assertEqual(page.blocks, ())
        self.assertIsNone(page.page_size)

    def test_downloaded_items_without_width_and_height_still_parse(self):
        raw = json.dumps([self.item("a")])
        self.assertIsNone(markdown.parse_official_json(raw)[0].page_size)

    def test_invalid_json_raises_official_json_error(self):
        with self.assertRaises(markdown.OfficialJsonError):
            markdown.parse_official_json("{not json")

    def test_a_non_list_non_object_top_level_raises(self):
        with self.assertRaises(markdown.OfficialJsonError):
            markdown.parse_official_json("42")

    def test_a_non_object_item_raises(self):
        with self.assertRaises(markdown.OfficialJsonError):
            markdown.parse_official_json(json.dumps([1]))

    def test_an_empty_list_gives_no_pages(self):
        self.assertEqual(markdown.parse_official_json("[]"), [])


class TestOfficialWebPaths(unittest.TestCase):
    def test_profile_and_credentials_live_under_one_directory(self):
        profile = aistudio_web.default_profile_dir()
        cred = aistudio_web.default_credentials_path()
        self.assertTrue(profile.endswith("browser-profile"))
        self.assertTrue(cred.endswith("credentials.json"))
        self.assertEqual(os.path.dirname(profile), os.path.dirname(cred))


class TestLoadCredentials(unittest.TestCase):
    def write(self, data):
        f = tempfile.NamedTemporaryFile("w", suffix=".json", delete=False,
                                        encoding="utf-8")
        self.addCleanup(os.remove, f.name)
        f.write(data)
        f.close()
        return f.name

    def test_a_missing_file_gives_none(self):
        self.assertIsNone(aistudio_web.load_credentials(
            os.path.join(tempfile.gettempdir(), "没有这个文件.json")))

    def test_empty_fields_give_none(self):
        path = self.write('{"username": "", "password": ""}')
        self.assertIsNone(aistudio_web.load_credentials(path))

    def test_a_complete_file_gives_both_fields(self):
        path = self.write('{"username": "u", "password": "p"}')
        self.assertEqual(aistudio_web.load_credentials(path),
                         {"username": "u", "password": "p"})

    def test_bad_json_names_the_path_but_not_the_contents(self):
        path = self.write("{oops")
        with self.assertRaises(aistudio_web.BrowserError) as ctx:
            aistudio_web.load_credentials(path)
        self.assertIn(path, str(ctx.exception))
        self.assertNotIn("oops", str(ctx.exception))


class TestTaskIdFromUrl(unittest.TestCase):
    def test_a_task_url_gives_the_id(self):
        self.assertEqual(
            aistudio_web.task_id_from_url(
                "https://aistudio.baidu.com/paddleocr/task/file/t-abc123"),
            "t-abc123")

    def test_other_urls_give_none(self):
        self.assertIsNone(aistudio_web.task_id_from_url(
            "https://aistudio.baidu.com/paddleocr/task/new"))


class TestPollTask(unittest.TestCase):
    def clock(self):
        state = {"t": 0.0}
        return (lambda: state["t"],
                lambda seconds: state.__setitem__("t", state["t"] + seconds))

    def detail(self, status, extracted=None, total=None, error_code=0,
               error_msg="Success", parsed=None):
        result = {"taskStatus": status}
        if extracted is not None:
            result["extractedPages"] = extracted
        if total is not None:
            result["totalPages"] = total
        if parsed is not None:
            result["parsingResult"] = parsed
        return {"errorCode": error_code, "errorMsg": error_msg,
                "result": result}

    def test_status_five_is_done(self):
        now, tick = self.clock()
        calls = [self.detail(5, 3, 3, parsed="{}")]
        got = aistudio_web.poll_task(
            lambda: calls.pop(0),
            "https://aistudio.baidu.com/paddleocr/task/file/t-1",
            timeout=10, clock=now, sleep=tick)
        self.assertEqual(got["taskStatus"], 5)

    def test_progress_is_reported(self):
        now, tick = self.clock()
        calls = [self.detail(4, 1, 3), self.detail(5, 3, 3)]
        seen = []
        aistudio_web.poll_task(
            lambda: calls.pop(0), "u", timeout=10,
            on_progress=lambda d, t: seen.append((d, t)),
            clock=now, sleep=tick)
        self.assertIn((1, 3), seen)
        self.assertIn((3, 3), seen)

    def test_a_negative_status_fails(self):
        now, tick = self.clock()
        with self.assertRaises(aistudio_web.TaskFailed):
            aistudio_web.poll_task(lambda: self.detail(-5), "u", timeout=10,
                                   clock=now, sleep=tick)

    def test_an_unknown_non_negative_status_keeps_waiting(self):
        now, tick = self.clock()
        calls = [self.detail(3), self.detail(5)]
        got = aistudio_web.poll_task(lambda: calls.pop(0), "u", timeout=10,
                                     clock=now, sleep=tick)
        self.assertEqual(got["taskStatus"], 5)

    def test_a_nonzero_error_code_fails_with_the_server_message(self):
        now, tick = self.clock()
        detail = self.detail(4, error_code=1, error_msg="服务说不行")
        with self.assertRaises(aistudio_web.TaskFailed) as ctx:
            aistudio_web.poll_task(lambda: detail, "u", timeout=10,
                                   clock=now, sleep=tick)
        self.assertIn("服务说不行", str(ctx.exception))

    def test_timeout_names_the_task_url(self):
        now, tick = self.clock()
        with self.assertRaises(aistudio_web.TaskFailed) as ctx:
            aistudio_web.poll_task(lambda: self.detail(4, 1, 3),
                                   "https://example.com/task", timeout=3,
                                   clock=now, sleep=tick)
        self.assertIn("https://example.com/task", str(ctx.exception))


class TestOfficialJsonFromDetail(unittest.TestCase):
    def test_parsing_result_is_returned_verbatim(self):
        # poll_task 返回的是外层 body 里的 result，parsingResult 就在它下面
        detail = {"taskStatus": 5,
                  "parsingResult": '{"layoutParsingResults": []}'}
        self.assertEqual(aistudio_web.official_json_from_detail(detail),
                         '{"layoutParsingResults": []}')

    def test_a_missing_result_raises(self):
        with self.assertRaises(aistudio_web.DownloadFailed):
            aistudio_web.official_json_from_detail({"taskStatus": 5})


class TestDownloadJsonFallback(unittest.TestCase):
    """下载菜单是官网页面上的东西，改版就会坏。

    它坏了不能把整个任务判死：任务详情里有同一份 parsingResult。
    """

    def make(self):
        # 不用 start()：两个测试都把菜单那一步顶掉了，碰不到浏览器。
        return aistudio_web.WebSession(profile_dir="unused")

    def test_a_broken_menu_falls_back_to_the_detail(self):
        session = self.make()
        err = io.StringIO()
        with mock.patch.object(aistudio_web.WebSession, "_download_from_menu",
                               side_effect=aistudio_web.DownloadFailed("菜单改版了")), \
             mock.patch("sys.stderr", err):
            raw = session._download_json(
                {"taskStatus": 5,
                 "parsingResult": '{"layoutParsingResults": []}'},
                "https://example.com/task")
        self.assertEqual(raw, '{"layoutParsingResults": []}')
        self.assertIn("改用任务详情", err.getvalue())

    def test_both_paths_failing_is_still_an_error(self):
        session = self.make()
        with mock.patch.object(aistudio_web.WebSession, "_download_from_menu",
                               side_effect=aistudio_web.DownloadFailed("菜单改版了")), \
             mock.patch("sys.stderr", io.StringIO()), \
             self.assertRaises(aistudio_web.DownloadFailed) as ctx:
            session._download_json({"taskStatus": 5},
                                   "https://example.com/task")
        self.assertIn("parsingResult", str(ctx.exception))


class TestAllocateNames(unittest.TestCase):
    def make(self, pages):
        return [Page(index=i, text="", images=imgs) for i, imgs in enumerate(pages)]

    def test_normal_case_keeps_the_api_name(self):
        pages = self.make([{"imgs/img_in_image_box_1_2_3_4.jpg": "https://x/a"}])
        names = allocate_names(pages)
        self.assertEqual(names[(0, "imgs/img_in_image_box_1_2_3_4.jpg")],
                         "img_in_image_box_1_2_3_4.jpg")

    def test_same_position_on_two_pages_gets_two_files(self):
        # 实测撞过：第 0 页复制一份插到最前，两页的键一字不差
        pages = self.make([
            {"imgs/img_in_image_box_152_136_1048_296.jpg": "https://x/markdown_0/a.jpg"},
            {"imgs/img_in_image_box_152_136_1048_296.jpg": "https://x/markdown_1/a.jpg"},
        ])
        names = allocate_names(pages)
        first = names[(0, "imgs/img_in_image_box_152_136_1048_296.jpg")]
        second = names[(1, "imgs/img_in_image_box_152_136_1048_296.jpg")]
        self.assertEqual(first, "img_in_image_box_152_136_1048_296.jpg")
        self.assertEqual(second, "img_in_image_box_152_136_1048_296-2.jpg")

    def test_third_collision_gets_dash_three(self):
        pages = self.make([
            {"imgs/a.jpg": "https://x/1/a.jpg"},
            {"imgs/a.jpg": "https://x/2/a.jpg"},
            {"imgs/a.jpg": "https://x/3/a.jpg"},
        ])
        names = allocate_names(pages)
        self.assertEqual(names[(2, "imgs/a.jpg")], "a-3.jpg")

    def test_same_url_twice_is_one_file(self):
        pages = self.make([
            {"imgs/a.jpg": "https://x/same"},
            {"imgs/b.jpg": "https://x/same"},
        ])
        names = allocate_names(pages)
        self.assertEqual(names[(0, "imgs/a.jpg")], names[(1, "imgs/b.jpg")])

    def test_two_documents_do_not_share_the_name_table(self):
        one = allocate_names(self.make([{"imgs/a.jpg": "https://x/1"}]))
        two = allocate_names(self.make([{"imgs/a.jpg": "https://x/2"}]))
        self.assertEqual(one[(0, "imgs/a.jpg")], "a.jpg")
        self.assertEqual(two[(0, "imgs/a.jpg")], "a.jpg")

    def test_name_without_extension_still_gets_a_suffix(self):
        pages = self.make([{"imgs/a": "https://x/1"}, {"imgs/a": "https://x/2"}])
        names = allocate_names(pages)
        self.assertEqual(names[(1, "imgs/a")], "a-2")


class TestImageDownloads(unittest.TestCase):
    def test_dedupes_by_url_keeping_order(self):
        pages = [Page(index=0, text="", images={"imgs/a.jpg": "https://x/1",
                                                "imgs/b.jpg": "https://x/2"}),
                 Page(index=1, text="", images={"imgs/c.jpg": "https://x/1"})]
        names = allocate_names(pages)
        self.assertEqual(image_downloads(pages, names),
                         [("a.jpg", "https://x/1"), ("b.jpg", "https://x/2")])

    def test_local_names_come_from_the_name_table_not_the_basename(self):
        # 撞名的两份：查表给出 a.jpg 与 a-2.jpg，而两者的 basename 都是 a.jpg。
        # 不查表、直接取 basename 的写法会在这里露馅。
        pages = [Page(index=0, text="", images={"imgs/a.jpg": "https://x/1"}),
                 Page(index=1, text="", images={"imgs/a.jpg": "https://x/2"})]
        names = allocate_names(pages)
        self.assertEqual(image_downloads(pages, names),
                         [("a.jpg", "https://x/1"), ("a-2.jpg", "https://x/2")])

    def test_same_url_twice_on_one_page_is_one_download(self):
        pages = [Page(index=0, text="", images={"imgs/a.jpg": "https://x/same",
                                                "imgs/b.jpg": "https://x/same"})]
        names = allocate_names(pages)
        self.assertEqual(image_downloads(pages, names),
                         [("a.jpg", "https://x/same")])

    def test_order_is_appearance_order_not_sorted(self):
        # 后出现的那张，网址按字典序反而更靠前——排序实现会露馅
        pages = [Page(index=0, text="", images={"imgs/b.jpg": "https://x/z"}),
                 Page(index=1, text="", images={"imgs/a.jpg": "https://x/a"})]
        names = allocate_names(pages)
        self.assertEqual([url for _, url in image_downloads(pages, names)],
                         ["https://x/z", "https://x/a"])


class TestCleanMarkdown(unittest.TestCase):
    def test_full_pipeline_on_a_sample_page(self):
        raw = ('<div style="text-align: center;">'
               '<img src="imgs/img_in_image_box_1_2_3_4.jpg" alt="Image" width="73%" />'
               '</div>\n\n\n\n正文   \n')
        names = {"imgs/img_in_image_box_1_2_3_4.jpg": "img_in_image_box_1_2_3_4.jpg"}
        out = clean_markdown(raw, names.get)
        self.assertEqual(out, "![](images/img_in_image_box_1_2_3_4.jpg)\n\n正文")

    def test_table_becomes_markdown_then_whitespace_is_normalized(self):
        raw = "<table><tr><th>A</th></tr><tr><td>1</td></tr></table>\n\n\n\n尾"
        out = clean_markdown(raw, None)
        self.assertNotIn("<table", out)
        self.assertIn("| A", out)
        self.assertNotIn("\n\n\n", out)

    def test_page_number_div_is_unwrapped_then_dropped(self):
        # 先拆掉包裹标签，那一行就剩一个光页码，再按页码行删掉
        raw = '<div class="page-number">第 3 页</div>\n正文'
        self.assertEqual(clean_markdown(raw, None), "正文")

    def test_leftover_placeholder_raises(self):
        # 记号从流水线中途注入，这样末检才是唯一能抓住它的地方。
        # 直接喂一个带记号的输入不行——convert_tables 的入口守卫会先拦下，
        # 那样测的是它、不是末检（删掉末检全套仍然全绿）。
        with mock.patch("markdown.strip_page_markers",
                        side_effect=lambda t: t + markdown._PLACEHOLDER.format(7)):
            with self.assertRaises(PlaceholderLeftover):
                clean_markdown("正文", None)


class TestAssemble(unittest.TestCase):
    def test_pages_are_joined_in_order(self):
        pages = [Page(index=0, text="一", images={}),
                 Page(index=1, text="二", images={})]
        self.assertEqual(assemble(pages, {}), "一\n\n二")

    def test_images_are_rewritten_per_page_not_globally(self):
        pages = [
            Page(index=0, text='<img src="imgs/a.jpg">',
                 images={"imgs/a.jpg": "https://x/1"}),
            Page(index=1, text='<img src="imgs/a.jpg">',
                 images={"imgs/a.jpg": "https://x/2"}),
        ]
        names = allocate_names(pages)
        out = assemble(pages, names)
        self.assertEqual(out, "![](images/a.jpg)\n\n![](images/a-2.jpg)")

    def test_bare_filename_ref_resolves_through_the_name_table(self):
        # 正文里用的是裸文件名（不带 imgs/ 前缀），名字表里的 src 带目录。
        # 折 lookup 时若只登记带目录的那一种键，这条就改不动。
        pages = [Page(index=0, text='<img src="img_in_image_box_1_2_3_4.jpg">',
                      images={"imgs/img_in_image_box_1_2_3_4.jpg": "https://x/1"})]
        names = allocate_names(pages)
        self.assertEqual(assemble(pages, names),
                         "![](images/img_in_image_box_1_2_3_4.jpg)")

    def test_empty_page_list_gives_empty_string(self):
        self.assertEqual(assemble([], {}), "")


class FakeResponse:
    def __init__(self, status_code=200, body=None, text=""):
        self.status_code = status_code
        self._body = body
        self.text = text

    def json(self):
        if self._body is None:
            raise ValueError("Expecting value: line 1 column 1 (char 0)")
        return self._body


class BrokenBodyResponse:
    """压缩体坏掉的样子：读 JSON 与读正文都抛 ContentDecodingError。

    它不是 ValueError 的子类，所以 _body_of 与 _rejected_from 那两层
    except 少写一条，它就会原样穿出 submit——Task 12 的捕获表接不住。
    """

    status_code = 200

    def json(self):
        raise requests.exceptions.ContentDecodingError("解不开压缩体")

    @property
    def text(self):
        raise requests.exceptions.ContentDecodingError("解不开压缩体")


class TestGetToken(unittest.TestCase):
    def test_the_env_var_name_is_the_one_the_settings_file_uses(self):
        # 这个名字是跟用户 ~/.claude/settings.json 的约定。改了它不会报错，
        # 只会悄悄读不到用户已经配好的 token——那是最难查的一种坏法。
        self.assertEqual(aistudio.TOKEN_ENV, "PADDLEOCR_MCP_AISTUDIO_ACCESS_TOKEN")

    def test_reads_the_env_var(self):
        with mock.patch.dict(os.environ, {aistudio.TOKEN_ENV: "abc"}, clear=False):
            self.assertEqual(aistudio.get_token(), "abc")

    def test_missing_token_says_where_to_put_it(self):
        with mock.patch.dict(os.environ, {}, clear=True):
            with self.assertRaises(SystemExit) as ctx:
                aistudio.get_token()
        self.assertIn(aistudio.TOKEN_ENV, str(ctx.exception))
        self.assertIn("settings.json", str(ctx.exception))

    def test_reads_several_tokens_in_order(self):
        with mock.patch.dict(os.environ, {aistudio.TOKEN_ENV: "a,b"}, clear=False):
            self.assertEqual(aistudio.get_tokens(), ["a", "b"])

    def test_trims_spaces_and_drops_empty_items(self):
        with mock.patch.dict(os.environ, {aistudio.TOKEN_ENV: " a , , b ,"},
                             clear=False):
            self.assertEqual(aistudio.get_tokens(), ["a", "b"])

    def test_get_token_still_returns_the_first(self):
        with mock.patch.dict(os.environ, {aistudio.TOKEN_ENV: "a,b"}, clear=False):
            self.assertEqual(aistudio.get_token(), "a")

    def test_missing_tokens_mentions_the_comma_syntax(self):
        with mock.patch.dict(os.environ, {}, clear=True):
            with self.assertRaises(SystemExit) as ctx:
                aistudio.get_tokens()
        self.assertIn(aistudio.TOKEN_ENV, str(ctx.exception))
        self.assertIn(",", str(ctx.exception))


class TestTokenPool(unittest.TestCase):
    def test_hands_tokens_out_in_order(self):
        pool = aistudio.TokenPool(["a", "b"])
        self.assertEqual(pool.current(), "a")
        pool.retire("a", SubmitRejected(429, code=12001))
        self.assertEqual(pool.current(), "b")

    def test_retire_returns_false_when_it_is_not_current(self):
        pool = aistudio.TokenPool(["a", "b"])
        self.assertFalse(pool.retire("b", SubmitRejected(429, code=12001)))
        self.assertEqual(pool.current(), "a")

    def test_two_threads_retiring_the_same_token_move_once(self):
        pool = aistudio.TokenPool(["a", "b", "c"])
        moves = []

        def retire():
            moves.append(pool.retire("a", SubmitRejected(429, code=12001)))

        threads = [threading.Thread(target=retire) for _ in range(2)]
        for thread in threads:
            thread.start()
        for thread in threads:
            thread.join()
        self.assertEqual(moves.count(True), 1)
        self.assertEqual(pool.current(), "b")

    def test_all_exhausted_lists_each_key_without_the_value(self):
        pool = aistudio.TokenPool(["secret-a", "secret-b"])
        pool.retire("secret-a", SubmitRejected(403, code=12001))
        pool.retire("secret-b", SubmitRejected(429, code=12001))
        with self.assertRaises(aistudio.AllTokensExhausted) as ctx:
            pool.current()
        text = str(ctx.exception)
        self.assertIn("KEY 1", text)
        self.assertIn("KEY 2", text)
        self.assertNotIn("secret-a", text)
        self.assertNotIn("secret-b", text)

    def test_label_never_shows_the_token(self):
        pool = aistudio.TokenPool(["secret-a"])
        self.assertEqual(pool.label("secret-a"), "KEY 1")
        self.assertNotIn("secret", pool.label("secret-a"))

    def test_rate_limited_token_is_skipped_then_comes_back(self):
        pool = aistudio.TokenPool(["a", "b"])
        self.assertEqual(pool.current(), "a")
        pool.cool("a", 0.01)
        self.assertEqual(pool.current(), "b")
        time.sleep(0.02)
        pool.retire("b", SubmitRejected(403, code=12001))
        self.assertEqual(pool.current(), "a")

    def test_all_tokens_cooling_raises_no_token_available(self):
        pool = aistudio.TokenPool(["a", "b"])
        pool.cool("a", 60)
        pool.cool("b", 60)
        with self.assertRaises(aistudio.NoTokenAvailable) as ctx:
            pool.current()
        text = str(ctx.exception)
        self.assertIn("KEY 1", text)
        self.assertIn("KEY 2", text)
        self.assertIn("限流", text)

    def test_all_tokens_retired_raises_all_exhausted_not_no_token(self):
        pool = aistudio.TokenPool(["a", "b"])
        pool.retire("a", SubmitRejected(403, code=12001))
        pool.retire("b", SubmitRejected(403, code=12001))
        with self.assertRaises(aistudio.AllTokensExhausted):
            pool.current()

    def test_cool_logs_the_switch_without_the_token(self):
        pool = aistudio.TokenPool(["secret-a", "secret-b"])
        self.assertEqual(pool.current(), "secret-a")
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            pool.cool("secret-a", 60)
        self.assertIn("KEY 1 被限流，改用 KEY 2", out.getvalue())
        self.assertNotIn("secret-a", out.getvalue())

    def test_duplicate_tokens_cool_together(self):
        # 同值的两个位置是同一把 KEY，服务按 KEY 限流，要一起冷却；
        # 只冷却第一个位置时，第二个会被无限选中、一直打限流的 KEY。
        pool = aistudio.TokenPool(["a", "a"])
        self.assertEqual(pool.current(), "a")
        pool.cool("a", 60)
        with self.assertRaises(aistudio.NoTokenAvailable):
            pool.current()

    def test_threads_cooling_all_tokens_converge(self):
        pool = aistudio.TokenPool(["a", "b", "c"])
        barrier = threading.Barrier(3)

        def work(token):
            barrier.wait()
            pool.cool(token, 60)
            try:
                pool.current()
            except aistudio.NoTokenAvailable:
                pass

        threads = [threading.Thread(target=work, args=(token,))
                   for token in ("a", "b", "c")]
        for thread in threads:
            thread.start()
        for thread in threads:
            thread.join()
        with self.assertRaises(aistudio.NoTokenAvailable):
            pool.current()


class TestClassifyRejection(unittest.TestCase):
    def test_code_12001_is_quota(self):
        self.assertEqual(aistudio.classify_rejection(
            SubmitRejected(403, code=12001)), aistudio.REJECTION_QUOTA)

    def test_code_12002_is_rate_limited(self):
        self.assertEqual(aistudio.classify_rejection(
            SubmitRejected(429, code=12002)), aistudio.REJECTION_RATE_LIMITED)

    def test_403_without_code_is_key_dead(self):
        self.assertEqual(aistudio.classify_rejection(
            SubmitRejected(403)), aistudio.REJECTION_KEY_DEAD)

    def test_401_is_key_dead(self):
        # 2026-11-05 实测：无效 token 返回 HTTP 401 + code 401
        self.assertEqual(aistudio.classify_rejection(
            SubmitRejected(401, code=401)), aistudio.REJECTION_KEY_DEAD)

    def test_429_without_code_is_unknown(self):
        self.assertEqual(aistudio.classify_rejection(
            SubmitRejected(429)), aistudio.REJECTION_UNKNOWN_429)

    def test_400_is_other(self):
        self.assertEqual(aistudio.classify_rejection(
            SubmitRejected(400, code=10004)), aistudio.REJECTION_OTHER)


class TestSubmit(unittest.TestCase):
    def test_url_goes_in_a_json_body(self):
        captured = {}

        def fake_post(url, **kw):
            captured.update(kw, url=url)
            return FakeResponse(body={"code": 0, "data": {"jobId": "j1"}})

        with mock.patch.object(requests, "post", fake_post):
            job_id = aistudio.submit("https://example.com/a.pdf", "PaddleOCR-VL-1.6", "t")
        self.assertEqual(job_id, "j1")
        self.assertEqual(captured["url"], aistudio.JOB_URL)
        self.assertEqual(captured["json"]["fileUrl"], "https://example.com/a.pdf")
        self.assertEqual(captured["json"]["model"], "PaddleOCR-VL-1.6")
        self.assertEqual(captured["json"]["optionalPayload"],
                         {"useDocOrientationClassify": False,
                          "useDocUnwarping": False,
                          "useChartRecognition": False})

    def test_local_file_goes_as_multipart(self):
        captured = {}

        def fake_post(url, **kw):
            captured.update(kw, url=url)
            return FakeResponse(body={"code": 0, "data": {"jobId": "j2"}})

        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        path = os.path.join(tmp.name, "fixture.pdf")
        with open(path, "wb") as f:
            f.write(b"%PDF-1.4\n")
        with mock.patch.object(requests, "post", fake_post):
            aistudio.submit(path, "PP-StructureV3", "t")
        self.assertNotIn("json", captured)
        self.assertEqual(captured["url"], aistudio.JOB_URL)
        self.assertEqual(captured["data"]["model"], "PP-StructureV3")
        self.assertIn("file", captured["files"])

    def test_a_custom_optional_payload_is_sent_with_a_url(self):
        captured = {}

        def fake_post(url, **kw):
            captured.update(kw)
            return FakeResponse(body={"code": 0, "data": {"jobId": "j1"}})

        payload = {"mergeTables": True, "temperature": 0}
        with mock.patch.object(requests, "post", fake_post):
            aistudio.submit("https://example.com/a.pdf", "PaddleOCR-VL-1.6",
                            "t", optional_payload=payload)
        self.assertEqual(captured["json"]["optionalPayload"], payload)

    def test_a_custom_optional_payload_is_sent_with_a_local_file(self):
        captured = {}

        def fake_post(url, **kw):
            captured.update(kw)
            return FakeResponse(body={"code": 0, "data": {"jobId": "j1"}})

        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        path = os.path.join(tmp.name, "fixture.pdf")
        with open(path, "wb") as f:
            f.write(b"%PDF-1.4\n")
        payload = {"mergeTables": True, "temperature": 0}
        with mock.patch.object(requests, "post", fake_post):
            aistudio.submit(path, "PaddleOCR-VL-1.6", "t",
                            optional_payload=payload)
        self.assertEqual(json.loads(captured["data"]["optionalPayload"]),
                         payload)

    def test_financial_model_and_payload_are_the_verified_ones(self):
        # 这份 optionalPayload 是在第 81 页上实测能拿回完整 16 列的版本，
        # 换掉任何一项都可能又退回 13 列；改之前先重新实测。
        self.assertEqual(aistudio.FINANCIAL_MODEL, "PaddleOCR-VL-1.6")
        self.assertEqual(aistudio.FINANCIAL_OPTIONAL_PAYLOAD, {
            "markdownIgnoreLabels": ["header", "header_image", "footer",
                                     "footer_image", "number", "footnote",
                                     "aside_text"],
            "useDocOrientationClassify": False,
            "useDocUnwarping": False,
            "useLayoutDetection": True,
            "useChartRecognition": False,
            "useSealRecognition": True,
            "useOcrForImageBlock": False,
            "mergeTables": True,
            "relevelTitles": True,
            "layoutShapeMode": "auto",
            "promptLabel": "ocr",
            "repetitionPenalty": 1,
            "temperature": 0,
            "topP": 1,
            "minPixels": 147384,
            "maxPixels": 2822400,
            "layoutNms": True,
            "restructurePages": True,
        })

    def test_missing_local_file_raises_oserror_not_submit_rejected(self):
        # 文件不存在是本机的问题，不是「服务拒了这次提交」，也不该白白重试。
        # 这个形状 Task 12 的捕获表依赖着：它接了 OSError，漏出去就是整批崩。
        def refuse(*a, **k):
            self.fail("这条用例不该发请求")

        with mock.patch.object(requests, "post", refuse):
            with self.assertRaises(OSError):
                aistudio.submit("/no/such/file.pdf", "m", "t")

    def test_endpoint_and_model_are_the_ones_the_service_documents(self):
        # 规格逐字规定了这两处，别顺手统一模型名写法、也别改域名
        self.assertEqual(aistudio.JOB_URL,
                         "https://paddleocr.aistudio-app.com/api/v2/ocr/jobs")
        self.assertEqual(aistudio.DEFAULT_MODEL, "PaddleOCR-VL-1.6")

    def test_http_400_becomes_submit_rejected_with_the_service_wording(self):
        resp = FakeResponse(status_code=400,
                            body={"traceId": "t1", "code": 10004,
                                  "msg": "文件格式不支持"})
        with mock.patch.object(requests, "post", lambda *a, **k: resp):
            with self.assertRaises(SubmitRejected) as ctx:
                aistudio.submit("https://example.com/a.pdf", "m", "t")
        self.assertEqual(ctx.exception.code, 10004)
        self.assertIn("文件格式不支持", str(ctx.exception))

    def test_401_mentions_the_comma_separated_keys(self):
        # 旧版本（1.29.4 及以前）不拆逗号：多个 KEY 写成 "a,b" 时整串被当成
        # 一个 token 发出去，服务只回 401。报错得把最可能的原因说出来。
        resp = FakeResponse(status_code=401,
                            body={"traceId": "t1", "code": 401,
                                  "msg": "Unauthorized"})
        with mock.patch.object(requests, "post", lambda *a, **k: resp):
            with self.assertRaises(SubmitRejected) as ctx:
                aistudio.submit("https://example.com/a.pdf", "m",
                                "key1,key2")
        self.assertIn("逗号", str(ctx.exception))
        self.assertIn("1.29.5", str(ctx.exception))

    def test_non_json_error_body_does_not_crash(self):
        # 网关返回 HTML 错误页时，报出来的该是「服务说了什么」而不是 JSON 解码错
        resp = FakeResponse(status_code=502, text="<html>Bad Gateway</html>")
        with mock.patch.object(requests, "post", lambda *a, **k: resp):
            with self.assertRaises(SubmitRejected) as ctx:
                aistudio.submit("https://example.com/a.pdf", "m", "t")
        self.assertIn("Bad Gateway", str(ctx.exception))

    def test_a_broken_response_body_is_a_rejection_not_a_crash(self):
        with mock.patch.object(requests, "post",
                               lambda *a, **k: BrokenBodyResponse()):
            with self.assertRaises(SubmitRejected) as ctx:
                aistudio.submit("https://example.com/a.pdf", "m", "t")
        self.assertIn("HTTP 200", str(ctx.exception))

    def test_code_nonzero_in_a_200_body_is_also_a_rejection(self):
        # 带上 data/jobId：不带的话「没任务号」那一支先把它拒了，
        # 这条用例就再也抓不到「非 0 的 code 也算拒」这个判断
        resp = FakeResponse(status_code=200,
                            body={"code": 10002, "msg": "文件 URL 无法识别",
                                  "data": {"jobId": "j0"}})
        with mock.patch.object(requests, "post", lambda *a, **k: resp):
            with self.assertRaises(SubmitRejected) as ctx:
                aistudio.submit("https://example.com/a.pdf", "m", "t")
        self.assertIn("文件 URL 无法识别", str(ctx.exception))

    def test_200_with_a_non_json_body_is_a_rejection(self):
        # 网关回了 200 却不是 JSON：不能崩在解码上，也不能让 ValueError 漏出去
        resp = FakeResponse(status_code=200, text="<html>hello</html>")
        with mock.patch.object(requests, "post", lambda *a, **k: resp):
            with self.assertRaises(SubmitRejected) as ctx:
                aistudio.submit("https://example.com/a.pdf", "m", "t")
        self.assertIn("hello", str(ctx.exception))

    def test_200_without_a_job_id_is_a_rejection(self):
        # 说成功却没给任务号——拿不到 jobId 就走不下去，得算提交被拒
        resp = FakeResponse(status_code=200, body={"code": 0, "msg": "Success"})
        with mock.patch.object(requests, "post", lambda *a, **k: resp):
            with self.assertRaises(SubmitRejected) as ctx:
                aistudio.submit("https://example.com/a.pdf", "m", "t")
        self.assertIn("Success", str(ctx.exception))

    def test_network_error_is_retried_then_reported_as_such(self):
        calls = []
        naps = []

        def boom(*a, **k):
            calls.append(1)
            raise requests.ConnectionError("getaddrinfo failed")

        # 盯 sleep，不把 RETRY_DELAY patch 成 0：后者只在 _retry 写成函数体
        # 回落时才起作用，失效时唯一的症状是整套慢几秒，没有断言能发现。
        with mock.patch.object(requests, "post", boom), \
             mock.patch.object(aistudio.time, "sleep", naps.append):
            with self.assertRaises(NetworkError) as ctx:
                aistudio.submit("https://example.com/a.pdf", "m", "t")
        self.assertEqual(len(calls), aistudio.RETRY_ATTEMPTS)
        # 每次失败后睡一觉；最后一次失败直接抛，不再睡
        self.assertEqual(len(naps), aistudio.RETRY_ATTEMPTS - 1)
        self.assertIn("连不上", str(ctx.exception))


class TestPoll(unittest.TestCase):
    def run_poll(self, states, on_progress=None):
        seq = list(states)
        # 把「问一次」和「等一次」按发生顺序记进一条流水。只记睡了几次不够：
        # 「两次询问之间等」和「问完两次、返回前再睡一下」都是睡一次。
        # 也不把 POLL_INTERVAL patch 成 0——那样只在 poll 直接读常量时起作用，
        # 失效时唯一的症状是每条用例真睡几秒，没有断言能发现。
        self.trace = []

        def fake_get(url, **kw):
            self.trace.append("get")
            return FakeResponse(body={"code": 0, "data": seq.pop(0)})

        def note_sleep(seconds):
            self.trace.append(("sleep", seconds))

        with mock.patch.object(requests, "get", fake_get), \
             mock.patch.object(aistudio.time, "sleep", note_sleep):
            return aistudio.poll("j1", "t", on_progress=on_progress)

    def test_asks_the_job_url_with_the_token(self):
        seen = {}

        def fake_get(url, **kw):
            seen["url"] = url
            seen.update(kw)
            return FakeResponse(body={"code": 0, "data": {
                "jobId": "j1", "state": "done",
                "resultUrl": {"jsonUrl": "u"}}})

        with mock.patch.object(requests, "get", fake_get):
            aistudio.poll("j1", "tok")
        self.assertEqual(seen["url"], aistudio.JOB_URL + "/j1")
        self.assertEqual(seen["headers"]["Authorization"], "bearer tok")
        self.assertEqual(seen["timeout"], aistudio.SMALL_TIMEOUT)

    def test_pending_then_done_returns_the_jsonl_url(self):
        url = self.run_poll([
            {"jobId": "j1", "state": "pending"},
            {"jobId": "j1", "state": "done",
             "extractProgress": {"extractedPages": 3, "totalPages": 3},
             "resultUrl": {"jsonUrl": "https://x/r.jsonl"}},
        ])
        self.assertEqual(url, "https://x/r.jsonl")
        # 问 → 等一个 POLL_INTERVAL → 再问；拿到结果就走，不在 done 之后再睡
        self.assertEqual(self.trace,
                         ["get", ("sleep", aistudio.POLL_INTERVAL), "get"])

    def test_running_reports_progress(self):
        seen = []
        self.run_poll([
            {"jobId": "j1", "state": "running",
             "extractProgress": {"extractedPages": 6, "totalPages": 105}},
            {"jobId": "j1", "state": "done", "resultUrl": {"jsonUrl": "u"}},
        ], on_progress=lambda done, total: seen.append((done, total)))
        self.assertEqual(seen, [(6, 105)])

    def test_running_without_extract_progress_does_not_crash(self):
        seen = []
        url = self.run_poll([
            {"jobId": "j1", "state": "running"},
            {"jobId": "j1", "state": "done", "resultUrl": {"jsonUrl": "u"}},
        ], on_progress=lambda done, total: seen.append((done, total)))
        self.assertEqual(url, "u")
        self.assertEqual(seen, [])

    def test_pending_does_not_report_progress(self):
        # 约定的 progress 只在 running 时报。少写 state == "running" 这一半，
        # pending 也带着 extractProgress 时会误报。本机没见过这种响应，但约定
        # 就是约定，钉住它。
        seen = []
        url = self.run_poll([
            {"jobId": "j1", "state": "pending",
             "extractProgress": {"extractedPages": 1, "totalPages": 2}},
            {"jobId": "j1", "state": "done", "resultUrl": {"jsonUrl": "u"}},
        ], on_progress=lambda done, total: seen.append((done, total)))
        self.assertEqual(url, "u")
        self.assertEqual(seen, [])

    def test_running_with_progress_but_no_callback_does_not_crash(self):
        # 同一处守卫的另一半。回调在签名里是可选的，默认就是 None——少写
        # `and on_progress`，没有回调的调用方会当场 TypeError，而正则跑到
        # 一半正好报进度的时候才炸。
        url = self.run_poll([
            {"jobId": "j1", "state": "running",
             "extractProgress": {"extractedPages": 6, "totalPages": 105}},
            {"jobId": "j1", "state": "done", "resultUrl": {"jsonUrl": "u"}},
        ])
        self.assertEqual(url, "u")

    def test_failed_carries_the_service_error_message(self):
        with self.assertRaises(JobFailed) as ctx:
            self.run_poll([{"jobId": "j1", "state": "failed",
                            "errorMsg": "解析失败：文件损坏"}])
        self.assertIn("文件损坏", str(ctx.exception))

    def test_failed_without_a_message_still_says_something(self):
        # 服务没给 errorMsg 时别让报错只有一个冒号。用户拿到的是
        # 「任务失败：」还是「任务失败：服务没说原因」，差别就在这一句。
        with self.assertRaises(JobFailed) as ctx:
            self.run_poll([{"jobId": "j1", "state": "failed"}])
        self.assertIn("服务没说原因", str(ctx.exception))

    def test_done_without_result_url_is_an_error(self):
        with self.assertRaises(JobFailed) as ctx:
            self.run_poll([{"jobId": "j1", "state": "done"}])
        self.assertIn("结果地址", str(ctx.exception))

    def test_unknown_state_is_an_error_not_an_endless_loop(self):
        with self.assertRaises(JobFailed) as ctx:
            self.run_poll([{"jobId": "j1", "state": "queued"}])
        self.assertIn("queued", str(ctx.exception))

    def test_200_with_a_non_json_body_is_an_error_not_a_crash(self):
        # 轮询这条路上网关回了 200 却不是 JSON：同 Task 7，别让 ValueError 漏出去
        resp = FakeResponse(status_code=200, text="<html>hello</html>")
        with mock.patch.object(requests, "get", lambda *a, **k: resp):
            with self.assertRaises(SubmitRejected) as ctx:
                aistudio.poll("j1", "t")
        self.assertIn("hello", str(ctx.exception))
        self.assertIn("轮询", str(ctx.exception))

    def test_200_with_a_nonzero_code_is_a_rejection_not_an_unknown_state(self):
        # submit 那条路早就防着「HTTP 200 但 code 非 0」，Task 7 钉过这是真形状。
        # 轮询这条路少写这一条，服务说「任务不存在」时会被说成
        # 「没见过的任务状态：None」——服务自己写的原因和 traceId 全丢了，
        # 使用者拿到的是一句误导人的诊断。
        resp = FakeResponse(body={"code": 10002, "msg": "任务不存在",
                                  "traceId": "tr-1"})
        with mock.patch.object(requests, "get", lambda *a, **k: resp):
            with self.assertRaises(SubmitRejected) as ctx:
                aistudio.poll("j1", "t")
        self.assertIn("10002", str(ctx.exception))
        self.assertIn("任务不存在", str(ctx.exception))
        self.assertIn("tr-1", str(ctx.exception))
        self.assertIn("轮询", str(ctx.exception))

    def test_a_transient_failure_does_not_kill_the_poll(self):
        # 轮询可能要跑几十分钟，中间抖一下不该让整份白等。循环里若不经过
        # _retry，网络类错误会当场穿出去，这一份就前功尽弃。
        calls = []

        def flaky(url, **kw):
            calls.append(1)
            if len(calls) < 3:
                raise requests.ConnectionError("抖了一下")
            return FakeResponse(body={"code": 0, "data": {
                "jobId": "j1", "state": "done",
                "resultUrl": {"jsonUrl": "u"}}})

        with mock.patch.object(requests, "get", flaky), \
             mock.patch.object(aistudio.time, "sleep", lambda s: None):
            self.assertEqual(aistudio.poll("j1", "t"), "u")
        self.assertEqual(len(calls), 3)

    def test_rate_limited_poll_waits_then_asks_again(self):
        seq = [
            FakeResponse(status_code=429, body={"code": 12002}),
            FakeResponse(body={"code": 0, "data": {
                "state": "done", "resultUrl": {"jsonUrl": "u"}}}),
        ]
        sleeps = []
        with mock.patch.object(requests, "get", lambda *a, **k: seq.pop(0)), \
             mock.patch.object(aistudio.time, "sleep", sleeps.append):
            self.assertEqual(aistudio.poll("j1", "t"), "u")
        self.assertEqual(sleeps, [aistudio.POLL_RATE_LIMIT_WAIT])

    def test_poll_gives_up_after_three_rate_limited_answers(self):
        resp = FakeResponse(status_code=429, body={"code": 12002})
        sleeps = []
        with mock.patch.object(requests, "get", lambda *a, **k: resp), \
             mock.patch.object(aistudio.time, "sleep", sleeps.append):
            with self.assertRaises(SubmitRejected):
                aistudio.poll("j1", "t")
        self.assertEqual(len(sleeps), aistudio.POLL_RATE_LIMIT_ATTEMPTS)

    def test_poll_with_bare_429_waits_like_rate_limit(self):
        seq = [
            FakeResponse(status_code=429, body={}),
            FakeResponse(body={"code": 0, "data": {
                "state": "done", "resultUrl": {"jsonUrl": "u"}}}),
        ]
        sleeps = []
        with mock.patch.object(requests, "get", lambda *a, **k: seq.pop(0)), \
             mock.patch.object(aistudio.time, "sleep", sleeps.append):
            self.assertEqual(aistudio.poll("j1", "t"), "u")
        self.assertEqual(sleeps, [aistudio.POLL_RATE_LIMIT_WAIT])

    def test_quota_rejection_during_poll_raises_without_waiting(self):
        resp = FakeResponse(status_code=403, body={"code": 12001})
        sleeps = []
        with mock.patch.object(requests, "get", lambda *a, **k: resp), \
             mock.patch.object(aistudio.time, "sleep", sleeps.append):
            with self.assertRaises(SubmitRejected):
                aistudio.poll("j1", "t")
        self.assertEqual(sleeps, [])

    def test_poll_limit_count_resets_after_a_successful_answer(self):
        seq = [
            FakeResponse(status_code=429, body={"code": 12002}),
            FakeResponse(body={"code": 0, "data": {"state": "pending"}}),
            FakeResponse(status_code=429, body={"code": 12002}),
            FakeResponse(body={"code": 0, "data": {"state": "pending"}}),
            FakeResponse(status_code=429, body={"code": 12002}),
            FakeResponse(body={"code": 0, "data": {"state": "pending"}}),
            FakeResponse(status_code=429, body={"code": 12002}),
            FakeResponse(body={"code": 0, "data": {
                "state": "done", "resultUrl": {"jsonUrl": "u"}}}),
        ]
        sleeps = []
        with mock.patch.object(requests, "get", lambda *a, **k: seq.pop(0)), \
             mock.patch.object(aistudio.time, "sleep", sleeps.append):
            self.assertEqual(aistudio.poll("j1", "t"), "u")
        self.assertEqual(sleeps.count(aistudio.POLL_RATE_LIMIT_WAIT), 4)


class TestFetch(unittest.TestCase):
    def test_jsonl_is_returned_as_text(self):
        resp = FakeResponse(text='{"errorCode":0}\n')
        resp.content = '{"errorCode":0}\n'.encode("utf-8")
        with mock.patch.object(requests, "get", lambda *a, **k: resp):
            self.assertEqual(aistudio.fetch_jsonl("https://x/r.jsonl"),
                             '{"errorCode":0}\n')

    def test_jsonl_is_decoded_as_utf8_not_by_guessing(self):
        # 对象存储常把 JSONL 当 text/plain 发，requests 对没有 charset 的
        # text/* 一律按 ISO-8859-1 解——中文会静默变成乱码。
        # 这里把 text 摆成乱码那份、content 摆成正确的字节，
        # 用 resp.text 的实现会红。
        raw = '{"errorCode":0,"msg":"文件格式不支持"}\n'.encode("utf-8")
        resp = FakeResponse(text=raw.decode("iso-8859-1"))
        resp.content = raw
        with mock.patch.object(requests, "get", lambda *a, **k: resp):
            self.assertEqual(aistudio.fetch_jsonl("https://x/r.jsonl"),
                             '{"errorCode":0,"msg":"文件格式不支持"}\n')

    def test_jsonl_non_200_is_a_job_failure(self):
        # 状态码不对不是瞬断，重试也没用。这条顺带把那句空口白话钉实：非 200
        # 只问一次。（原来这里挂了个 RETRY_DELAY=0 的补丁，可假响应是「返回」
        # 不是「抛」，_retry 第一轮就返回了，那个补丁从来没被读到。）
        tries = []

        def not_found(url, **kw):
            tries.append(url)
            return FakeResponse(status_code=404, text="gone")

        with mock.patch.object(requests, "get", not_found):
            with self.assertRaises(JobFailed) as ctx:
                aistudio.fetch_jsonl("https://x/r.jsonl")
        self.assertIn("404", str(ctx.exception))
        self.assertEqual(len(tries), 1)

    def test_image_bytes_are_returned(self):
        resp = FakeResponse(body=None, text="")
        resp.content = b"\xff\xd8\xff\xe0jpeg"
        with mock.patch.object(requests, "get", lambda *a, **k: resp):
            self.assertEqual(aistudio.fetch_image("https://x/a.jpg"),
                             b"\xff\xd8\xff\xe0jpeg")

    def test_expired_signature_raises_network_error(self):
        # 签名过期时图床返回 403；上层按「这张取不回来」处理，不中断整批。
        # 403 重试也没用，同样只问一次。
        tries = []

        def expired(url, **kw):
            tries.append(url)
            return FakeResponse(status_code=403, text="expired")

        with mock.patch.object(requests, "get", expired):
            with self.assertRaises(NetworkError) as ctx:
                aistudio.fetch_image("https://x/a.jpg")
        self.assertIn("403", str(ctx.exception))
        self.assertEqual(len(tries), 1)
        # 图床的网址带签名，取错了不会报错，只会取回一张废图或者 403，
        # 所以「地址就是传进去那个」也得钉一句
        self.assertEqual(tries[0], "https://x/a.jpg")

    def test_image_download_uses_a_shorter_retry_budget(self):
        self.assertLess(aistudio.IMAGE_RETRY_ATTEMPTS, aistudio.RETRY_ATTEMPTS)

    def test_image_download_hands_its_own_network_settings_down(self):
        # 上面那条只盯常量的数值。常量摆在那儿不等于取图这条路用上了它：把
        # attempts=/delay=/timeout= 删掉或换掉，上面那条照样绿，而实际行为会
        # 退回默认的 3 次 × 2 秒、900 秒超时——一张图挂住，一个 worker 就白
        # 占十几分钟。这条盯的是 fetch_image 真把它们传下去了。
        tries = []
        naps = []
        seen = {}

        def boom(url, **kw):
            tries.append(1)
            seen.update(kw)
            raise requests.ConnectionError("断了")

        with mock.patch.object(requests, "get", boom), \
             mock.patch.object(aistudio.time, "sleep", naps.append):
            with self.assertRaises(NetworkError) as ctx:
                aistudio.fetch_image("https://x/a.jpg")
        self.assertEqual(len(tries), aistudio.IMAGE_RETRY_ATTEMPTS)
        self.assertEqual(naps, [aistudio.IMAGE_RETRY_DELAY])
        self.assertEqual(seen["timeout"], aistudio.SMALL_TIMEOUT)
        # 重试耗尽的报错要指明是取图这一段，别让使用者以为是取结果
        self.assertIn("取图", str(ctx.exception))

    def test_jsonl_download_rides_out_a_transient_network_failure(self):
        # 加这条用例之前，前面几条给的响应都是一次就成，_retry 这一层整个
        # 没被走到：把它删掉、把标签换成「取图」、把重试次数钉成 1，一条都
        # 不红（现在这三条都红，红的就是这条用例）。少这一层的后果是取结果
        # 时碰上一次瞬断就抛出 requests 自己的异常，而它不在收尾的捕获表里
        # ——一份文件的失败会带走整批。
        tries = []
        naps = []

        def flaky(url, **kw):
            tries.append(url)
            if len(tries) == 1:
                raise requests.ConnectionError("断了")
            resp = FakeResponse(text='{"errorCode":0}\n')
            resp.content = '{"errorCode":0}\n'.encode("utf-8")
            return resp

        with mock.patch.object(requests, "get", flaky), \
             mock.patch.object(aistudio.time, "sleep", naps.append):
            out = aistudio.fetch_jsonl("https://x/r.jsonl")
        self.assertEqual(out, '{"errorCode":0}\n')
        self.assertEqual(len(tries), 2)          # 断一次、成一次
        self.assertEqual(naps, [aistudio.RETRY_DELAY])
        self.assertEqual(tries[0], "https://x/r.jsonl")

    def test_jsonl_gives_up_after_the_full_retry_budget(self):
        tries = []

        def boom(url, **kw):
            tries.append(url)
            raise requests.ConnectionError("断了")

        with mock.patch.object(requests, "get", boom), \
             mock.patch.object(aistudio.time, "sleep", lambda s: None):
            with self.assertRaises(NetworkError) as ctx:
                aistudio.fetch_jsonl("https://x/r.jsonl")
        self.assertEqual(len(tries), aistudio.RETRY_ATTEMPTS)
        # 试满次数仍不通，报错要指明是取结果这一段，别让人以为是取图
        self.assertIn("取结果", str(ctx.exception))

    def test_jsonl_eats_a_byte_order_mark(self):
        # 对象存储偶尔在开头塞 BOM。留着它，第一行的 json.loads 就解不动，
        # 一份本来好好的结果从第一行起整份作废。
        resp = FakeResponse(text="")
        # 显式写出 BOM 的三个字节，别用 '\ufeff' 那种转义：那个字符在编辑器里
        # 是隐形的，一旦在哪一环被吃掉，这条用例就退化成「没有 BOM」，而它
        # 照样绿——测的东西没了，谁也不知道。
        resp.content = b"\xef\xbb\xbf" + '{"errorCode":0}\n'.encode("utf-8")
        with mock.patch.object(requests, "get", lambda *a, **k: resp):
            self.assertEqual(aistudio.fetch_jsonl("https://x/r.jsonl"),
                             '{"errorCode":0}\n')


class TestCheckDependencies(unittest.TestCase):
    def test_nothing_missing_when_all_three_are_installed(self):
        self.assertEqual(convert.missing_dependencies(), [])

    def test_names_what_is_missing(self):
        self.assertEqual(
            convert.missing_dependencies(("requests", "这个包肯定没有")),
            ["这个包肯定没有"])

    def test_missing_dependency_exits_with_the_uv_command_line(self):
        with self.assertRaises(SystemExit) as ctx:
            convert.check_dependencies(("这个包肯定没有",))
        message = str(ctx.exception)
        self.assertIn("这个包肯定没有", message)
        self.assertIn("uv run --with requests --with lxml --with tabulate", message)


class TestOutputDirName(unittest.TestCase):
    def test_local_path_uses_the_file_stem(self):
        self.assertEqual(convert.output_dir_name("/a/b/报告 v2.pdf"), "报告 v2")

    def test_url_drops_query_and_extension(self):
        self.assertEqual(
            convert.output_dir_name("https://x/y/dummy.pdf?authorization=abc"),
            "dummy")

    def test_url_without_pdf_extension(self):
        self.assertEqual(convert.output_dir_name("https://x/y/report"), "report")

    def test_url_with_percent_escapes(self):
        self.assertEqual(convert.output_dir_name("https://x/y/%E6%8A%A5%E5%91%8A.pdf"),
                         "%E6%8A%A5%E5%91%8A")

    def test_trailing_slash_url_falls_back(self):
        self.assertEqual(convert.output_dir_name("https://x/y/"), "y")

    def test_signed_url_with_a_dot_in_the_query_still_drops_the_query(self):
        # 对象存储的签名网址 query 里带点是常态（`?auth=abc.def`）。不剥 query
        # 切出来的是 `a.pdf?auth=abc`——里面那个 `?` 在 Windows 上根本建不出目录。
        self.assertEqual(
            convert.output_dir_name("https://x/y/a.pdf?auth=abc.def"), "a")

    def test_bare_domain_falls_back_to_the_host(self):
        # 路径是空的，`last` 取不出东西，只能退回主机名
        self.assertEqual(convert.output_dir_name("https://x.example.com/"),
                         "x.example")


class TestCollectInputs(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = self.tmp.name

    def write(self, rel, content="%PDF-1.4\n"):
        path = os.path.join(self.root, rel)
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w", encoding="utf-8") as f:
            f.write(content)
        return path

    def test_directory_is_scanned_recursively_for_pdfs_only(self):
        self.write("a.pdf")
        self.write("sub/b.pdf")
        self.write("sub/note.txt")
        tasks = convert.collect_inputs([self.root])
        self.assertEqual(sorted(t.name for t in tasks), ["a", "b"])

    def test_one_file_given_twice_becomes_one_task(self):
        path = self.write("a.pdf")
        self.assertEqual(len(convert.collect_inputs([path, path])), 1)

    def test_a_url_is_passed_through_untouched(self):
        # 网址不能像本地路径那样过一遍 abspath：那会把它拼成本机上的一个相对
        # 路径，交给服务端只会得到「文件不存在」。同一个网址给两次也只算一份。
        url = "https://x/y/a.pdf"
        tasks = convert.collect_inputs([url, url])
        self.assertEqual(len(tasks), 1)
        self.assertEqual(tasks[0].target, url)
        self.assertEqual(tasks[0].name, "a")

    def test_two_urls_differing_only_in_case_are_two_tasks(self):
        # 网址去重比的是字符串本身，不走本地那条 normcase 归一——网址的路径
        # 是分大小写的，归一之后这两条会被当成同一份，悄悄少转一个。
        # （这条只在 Windows 上抓得住：折大小写的是 ntpath 的 normcase，不是
        # 文件系统——macOS 默认卷也不区分大小写，可它走 posixpath，照样抓不住。）
        one = "https://x/y/a.pdf"
        two = "https://x/y/A.pdf"
        tasks = convert.collect_inputs([one, two])
        self.assertEqual([t.target for t in tasks], [one, two])

    def test_same_name_from_two_directories_gets_two_output_dirs(self):
        one = self.write("x/report.pdf")
        two = self.write("y/report.pdf")
        # 改名这一步会往 stderr 说一声，不接住就喷进测试输出里，把
        # 「几条通过几条失败」那一行冲散——照 TestParseArgs 那套接住
        err = io.StringIO()
        with mock.patch.object(sys, "stderr", err):
            tasks = convert.collect_inputs([one, two])
        self.assertEqual(sorted(t.name for t in tasks), ["report", "report-2"])
        self.assertIn("report-2", err.getvalue())

    def test_a_file_named_like_a_url_is_still_a_local_file(self):
        # `startswith("http")` 会把一个真名叫 `http_notes.pdf` 的本地文件认成
        # 网址：路径压根不被 stat，那个字符串被原样当成网址丢给服务端，报回来
        # 的错跟「文件明明在」完全对不上。本地输入一律回绝对路径。
        self.write("http_notes.pdf")
        old = os.getcwd()
        os.chdir(self.root)
        self.addCleanup(os.chdir, old)
        tasks = convert.collect_inputs(["http_notes.pdf"])
        self.assertEqual(tasks[0].target, os.path.abspath("http_notes.pdf"))

    def test_a_directory_named_like_a_pdf_is_not_collected(self):
        # 目录名以 .pdf 结尾时 rglob 会把它一起收进来，交给 submit 必炸。
        # 判据是「是不是文件」，不是「名字像不像」。
        self.write("d/real.pdf")
        os.makedirs(os.path.join(self.root, "d", "weird.pdf"))
        tasks = convert.collect_inputs([os.path.join(self.root, "d")])
        self.assertEqual([t.name for t in tasks], ["real"])

    def test_empty_directory_is_an_error(self):
        with self.assertRaises(SystemExit) as ctx:
            convert.collect_inputs([self.root])
        self.assertIn("没找到", str(ctx.exception))

    def test_missing_path_is_an_error(self):
        with self.assertRaises(SystemExit) as ctx:
            convert.collect_inputs([os.path.join(self.root, "nope.pdf")])
        self.assertIn("找不到", str(ctx.exception))


class TestParseArgs(unittest.TestCase):
    def output(self, name="out"):
        """给一个不存在的输出路径。

        写死相对路径 "out" 是跟工作目录较劲：parse_args 有一句「--output
        已经是个文件就报错」，当前目录下真有叫 out 的文件时，用它的用例会在
        断言之前就抛 SystemExit(2) 出来。实测中招的是 test_defaults；
        test_jobs_must_be_at_least_one 带着 --jobs 0 进去，那个检查排在
        isfile 前面，所以当前不会中——它用同一个路径只为两边写法一致，
        免得将来把两个检查的先后调过来就中招。
        """
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        return os.path.join(tmp.name, name)

    def test_output_is_required(self):
        # 同下面两条：argparse 的 usage 与报错是写 stderr 的，这里要接住，
        # 否则它直接喷进测试输出里，把整套输出弄脏
        err = io.StringIO()
        with mock.patch.object(sys, "stderr", err), \
             self.assertRaises(SystemExit) as ctx:
            convert.parse_args(["a.pdf"])
        self.assertEqual(ctx.exception.code, 2)
        self.assertIn("--output", err.getvalue())

    def test_defaults(self):
        args = convert.parse_args(["a.pdf", "--output", self.output()])
        self.assertEqual(args.model, aistudio.DEFAULT_MODEL)
        self.assertEqual(args.jobs, 4)
        self.assertEqual(args.page_jobs, 4)
        self.assertEqual(args.source_type, "general")
        self.assertFalse(args.force)
        self.assertFalse(args.debug)

    def test_debug_flag_is_accepted(self):
        args = convert.parse_args(["a.pdf", "--output", self.output(),
                                   "--debug"])
        self.assertTrue(args.debug)

    def test_financial_mode_pins_the_model(self):
        args = convert.parse_args(["a.pdf", "--output", self.output(),
                                   "--source-type", "financial"])
        self.assertEqual(args.source_type, "financial")
        self.assertEqual(args.model, aistudio.FINANCIAL_MODEL)

    def test_financial_mode_refuses_a_different_model(self):
        # 财报要固定用 1.6。调用方还带着清单里的 PP-StructureV3 时，
        # 静默换成 1.6 会让人以为跑的是自己指定的那个模型，直接报错更清楚。
        err = io.StringIO()
        with mock.patch.object(sys, "stderr", err), \
             self.assertRaises(SystemExit) as ctx:
            convert.parse_args(["a.pdf", "--output", self.output(),
                                "--source-type", "financial",
                                "--model", "PP-StructureV3"])
        self.assertEqual(ctx.exception.code, 2)
        self.assertIn(aistudio.FINANCIAL_MODEL, err.getvalue())

    def test_page_jobs_must_be_at_least_one(self):
        err = io.StringIO()
        with mock.patch.object(sys, "stderr", err), \
             self.assertRaises(SystemExit) as ctx:
            convert.parse_args(["a.pdf", "--output", self.output(),
                                "--page-jobs", "0"])
        self.assertEqual(ctx.exception.code, 2)
        self.assertIn("page-jobs", err.getvalue())

    def test_jobs_must_be_at_least_one(self):
        # argparse 的 parser.error 是先把消息写进 stderr、再 sys.exit(2)，
        # 异常本身只带退出码，所以消息要去 stderr 里取，不在异常上
        err = io.StringIO()
        with mock.patch.object(sys, "stderr", err), \
             self.assertRaises(SystemExit) as ctx:
            convert.parse_args(["a.pdf", "--output", self.output(), "--jobs", "0"])
        self.assertEqual(ctx.exception.code, 2)
        self.assertIn("jobs", err.getvalue())

    def test_output_must_not_be_an_existing_file(self):
        with tempfile.NamedTemporaryFile(delete=False) as f:
            self.addCleanup(os.remove, f.name)
            err = io.StringIO()
            with mock.patch.object(sys, "stderr", err), \
                 self.assertRaises(SystemExit) as ctx:
                convert.parse_args(["a.pdf", "--output", f.name])
        self.assertEqual(ctx.exception.code, 2)
        self.assertIn("目录", err.getvalue())


class TestWebEntryIsGone(unittest.TestCase):
    def parse(self, *extra):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        return convert.parse_args(
            ["a.pdf", "--output", os.path.join(tmp.name, "out"), *extra])

    def test_web_options_are_not_accepted(self):
        for option, value in (
                ("--backend", "api"),
                ("--browser-profile", "p"),
                ("--browser-channel", "chrome"),
                ("--web-timeout", "60"),
                ("--login-timeout", "30")):
            err = io.StringIO()
            with mock.patch.object(sys, "stderr", err), \
                 self.assertRaises(SystemExit) as ctx:
                self.parse(option, value)
            self.assertEqual(ctx.exception.code, 2)
            self.assertIn(option, err.getvalue())

    def test_no_wait_login_is_not_accepted(self):
        err = io.StringIO()
        with mock.patch.object(sys, "stderr", err), \
             self.assertRaises(SystemExit) as ctx:
            self.parse("--no-wait-login")
        self.assertEqual(ctx.exception.code, 2)
        self.assertIn("--no-wait-login", err.getvalue())

    def test_jobs_defaults_to_four(self):
        self.assertEqual(self.parse().jobs, 4)

    def test_another_model_is_still_accepted(self):
        self.assertEqual(
            self.parse("--model", "PP-StructureV3").model, "PP-StructureV3")


class TestMainDependencies(unittest.TestCase):
    def test_main_checks_only_the_api_dependencies(self):
        """接口方式不需要 playwright；官网那套依赖不该再被查。"""
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        out = os.path.join(tmp.name, "out")
        with mock.patch.object(convert, "check_dependencies") as check, \
             mock.patch.object(convert, "collect_inputs", return_value=[]), \
             mock.patch.object(convert, "run", return_value=0):
            self.assertEqual(convert.main(["--output", out, "a.pdf"]), 0)
        self.assertEqual(check.call_args.args, (convert.REQUIRED,))


class TestAlreadyDone(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = self.tmp.name

    def touch_md(self, name):
        d = os.path.join(self.root, name)
        os.makedirs(d, exist_ok=True)
        with open(os.path.join(d, f"{name}.md"), "w", encoding="utf-8") as f:
            f.write("x")

    def test_missing_md_means_not_done(self):
        self.assertFalse(convert.already_done(self.root, "a"))

    def test_a_leftover_directory_without_the_md_is_not_done(self):
        # 上一趟跑到建目录那一步就断了、md 还没落盘，是常见的中间状态——
        # 目录在、md 不在。判据要是「目录在不在」，这一份就会被当成转过了
        # 跳过，而且屏幕上不会留下任何痕迹：使用者只会发现这份不见了。
        os.makedirs(os.path.join(self.root, "a", "images"), exist_ok=True)
        self.assertFalse(convert.already_done(self.root, "a"))

    def test_existing_md_means_done_regardless_of_source_mtime(self):
        self.touch_md("a")
        self.assertTrue(convert.already_done(self.root, "a"))


class TestSubmitWithPool(unittest.TestCase):
    def setUp(self):
        patcher = mock.patch.object(convert, "UNKNOWN_429_WAIT", 0)
        patcher.start()
        self.addCleanup(patcher.stop)

    def submit(self, responses):
        """按顺序把 responses 交给假 submit。"""
        seq = iter(responses)
        calls = []

        def fake(target, model, token, optional_payload=None):
            calls.append(token)
            item = next(seq)
            if isinstance(item, Exception):
                raise item
            return item

        return fake, calls

    def test_quota_rejection_switches_and_returns_the_new_token(self):
        fake, calls = self.submit([SubmitRejected(403, code=12001), "j1"])
        pool = aistudio.TokenPool(["a", "b"])
        with mock.patch.object(aistudio, "submit", fake):
            self.assertEqual(
                convert._submit_with_pool("x.pdf", "m", pool), ("j1", "b"))
        self.assertEqual(calls, ["a", "b"])

    def test_dead_key_is_switched_too(self):
        # 2026-11-05 实测：无效 token 返回 401 + code 401
        fake, calls = self.submit([SubmitRejected(401, code=401), "j1"])
        pool = aistudio.TokenPool(["a", "b"])
        with mock.patch.object(aistudio, "submit", fake):
            self.assertEqual(
                convert._submit_with_pool("x.pdf", "m", pool), ("j1", "b"))
        self.assertEqual(calls, ["a", "b"])

    def test_rate_limit_switches_to_the_next_key(self):
        fake, calls = self.submit([SubmitRejected(429, code=12002), "j1"])
        pool = aistudio.TokenPool(["a", "b"])
        with mock.patch.object(aistudio, "submit", fake):
            self.assertEqual(
                convert._submit_with_pool("x.pdf", "m", pool), ("j1", "b"))
        self.assertEqual(calls, ["a", "b"])

    def test_rate_limited_key_is_reused_after_cooldown(self):
        clock = iter([0.0, 0.0, 0.0, 10.0, 10.0])
        fake, calls = self.submit([
            SubmitRejected(429, code=12002),
            SubmitRejected(429, code=12002),
            "j1",
        ])
        pool = aistudio.TokenPool(["a", "b"])
        with mock.patch.object(aistudio, "submit", fake), \
             mock.patch.object(aistudio.time, "monotonic",
                               lambda: next(clock)), \
             mock.patch.object(convert.time, "sleep", lambda s: None):
            self.assertEqual(
                convert._submit_with_pool("x.pdf", "m", pool), ("j1", "a"))
        self.assertEqual(calls, ["a", "b", "a"])

    def test_all_keys_rate_limited_waits_three_rounds_then_raises(self):
        fake, calls = self.submit([SubmitRejected(429, code=12002)] * 10)
        pool = aistudio.TokenPool(["a", "b"])
        sleeps = []
        with mock.patch.object(aistudio, "submit", fake), \
             mock.patch.object(convert.time, "sleep", sleeps.append):
            with self.assertRaises(aistudio.AllTokensExhausted) as ctx:
                convert._submit_with_pool("x.pdf", "m", pool)
        self.assertEqual(calls, ["a", "b"])
        self.assertEqual(sleeps, [aistudio.ALL_KEYS_LIMITED_WAIT] * 3)
        self.assertIn("限流", str(ctx.exception))

    def test_one_key_rate_limited_waits_three_rounds_then_raises(self):
        fake, calls = self.submit([SubmitRejected(429, code=12002)] * 10)
        pool = aistudio.TokenPool(["only"])
        sleeps = []
        with mock.patch.object(aistudio, "submit", fake), \
             mock.patch.object(convert.time, "sleep", sleeps.append):
            with self.assertRaises(aistudio.AllTokensExhausted):
                convert._submit_with_pool("x.pdf", "m", pool)
        self.assertEqual(calls, ["only"])
        self.assertEqual(len(sleeps), 3)

    def test_all_keys_retired_raises_without_waiting(self):
        fake, calls = self.submit([
            SubmitRejected(403, code=12001),
            SubmitRejected(403, code=12001),
        ])
        pool = aistudio.TokenPool(["a", "b"])
        sleeps = []
        with mock.patch.object(aistudio, "submit", fake), \
             mock.patch.object(convert.time, "sleep", sleeps.append):
            with self.assertRaises(aistudio.AllTokensExhausted):
                convert._submit_with_pool("x.pdf", "m", pool)
        self.assertEqual(sleeps, [])

    def test_duplicate_key_rate_limited_gives_up_instead_of_looping(self):
        fake, calls = self.submit([SubmitRejected(429, code=12002)] * 10)
        pool = aistudio.TokenPool(["a", "a"])
        sleeps = []
        with mock.patch.object(aistudio, "submit", fake), \
             mock.patch.object(convert.time, "sleep", sleeps.append):
            with self.assertRaises(aistudio.AllTokensExhausted):
                convert._submit_with_pool("x.pdf", "m", pool)
        self.assertEqual(calls, ["a"])
        self.assertEqual(len(sleeps), 3)

    def test_unknown_429_then_rate_limit_switches_key(self):
        fake, calls = self.submit([
            SubmitRejected(429), SubmitRejected(429, code=12002), "j1"])
        pool = aistudio.TokenPool(["a", "b"])
        with mock.patch.object(aistudio, "submit", fake):
            self.assertEqual(
                convert._submit_with_pool("x.pdf", "m", pool), ("j1", "b"))
        self.assertEqual(calls, ["a", "a", "b"])

    def test_threads_each_wait_three_rounds_independently(self):
        def fake(target, model, token, optional_payload=None):
            raise SubmitRejected(429, code=12002)

        pool = aistudio.TokenPool(["a", "b"])
        done = []
        sleeps = []

        def work():
            try:
                convert._submit_with_pool("x.pdf", "m", pool)
            except aistudio.AllTokensExhausted:
                done.append(1)

        with mock.patch.object(aistudio, "submit", fake), \
             mock.patch.object(convert.time, "sleep", sleeps.append):
            threads = [threading.Thread(target=work) for _ in range(3)]
            for thread in threads:
                thread.start()
            for thread in threads:
                thread.join()
        self.assertEqual(len(done), 3)

    def test_unknown_429_is_retried_once_on_the_same_token(self):
        fake, calls = self.submit([SubmitRejected(429), "j1"])
        pool = aistudio.TokenPool(["a", "b"])
        with mock.patch.object(aistudio, "submit", fake):
            self.assertEqual(
                convert._submit_with_pool("x.pdf", "m", pool), ("j1", "a"))
        self.assertEqual(calls, ["a", "a"])

    def test_two_unknown_429s_switch(self):
        fake, calls = self.submit(
            [SubmitRejected(429), SubmitRejected(429), "j1"])
        pool = aistudio.TokenPool(["a", "b"])
        with mock.patch.object(aistudio, "submit", fake):
            self.assertEqual(
                convert._submit_with_pool("x.pdf", "m", pool), ("j1", "b"))
        self.assertEqual(calls, ["a", "a", "b"])

    def test_unknown_429_then_quota_rejection_still_switches(self):
        # 限流层先回 429、5 秒后配额层回 12001 是一条现实序列：
        # 第二次已经明确是额度用完，不能把 KEY 留在池子里。
        fake, calls = self.submit([
            SubmitRejected(429), SubmitRejected(403, code=12001), "j1"])
        pool = aistudio.TokenPool(["a", "b"])
        with mock.patch.object(aistudio, "submit", fake):
            self.assertEqual(
                convert._submit_with_pool("x.pdf", "m", pool), ("j1", "b"))
        self.assertEqual(calls, ["a", "a", "b"])

    def test_unknown_429_then_dead_key_still_switches(self):
        fake, calls = self.submit([
            SubmitRejected(429), SubmitRejected(401, code=401), "j1"])
        pool = aistudio.TokenPool(["a", "b"])
        with mock.patch.object(aistudio, "submit", fake):
            self.assertEqual(
                convert._submit_with_pool("x.pdf", "m", pool), ("j1", "b"))
        self.assertEqual(calls, ["a", "a", "b"])

    def test_other_rejection_is_raised_without_switching(self):
        fake, calls = self.submit([SubmitRejected(400, code=10004)])
        pool = aistudio.TokenPool(["a", "b"])
        with mock.patch.object(aistudio, "submit", fake):
            with self.assertRaises(SubmitRejected):
                convert._submit_with_pool("x.pdf", "m", pool)
        self.assertEqual(calls, ["a"])

    def test_all_keys_gone_raises_all_exhausted(self):
        fake, calls = self.submit([
            SubmitRejected(403, code=12001),
            SubmitRejected(403, code=12001),
        ])
        pool = aistudio.TokenPool(["a", "b"])
        with mock.patch.object(aistudio, "submit", fake):
            with self.assertRaises(aistudio.AllTokensExhausted):
                convert._submit_with_pool("x.pdf", "m", pool)


class TestConvertOne(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = self.tmp.name

    def fake_pipeline(self, pages, fail_images=()):
        """把网络那一段整个换掉，只跑编排和落盘。"""
        # jsonl_line 造的是**一行**（一行里可以有好几页），别把它整个拿去 join
        # ——对字符串做 join 会把它的每个字符拆开，parse_jsonl 第一行就报不是 JSON
        raw = "\n".join(jsonl_line([p]) for p in pages)

        # 四个替身各自把收到的实参记下来：光按名字换掉替身的话实参一律不看，
        # 「位置写反」「传错变量」这类错整套一条不红（实测过）。
        self.calls = []

        def fake_submit(target, model, token, optional_payload=None):
            self.calls.append(("submit", (target, model, token)))
            return "j1"

        def fake_poll(job_id, token, on_progress=None):
            self.calls.append(("poll", (job_id, token)))
            if on_progress:
                on_progress(len(pages), len(pages))
            return "https://x/r.jsonl"

        def fake_fetch_image(url):
            self.calls.append(("fetch_image", (url,)))
            if url in fail_images:
                raise aistudio.NetworkError("图床返回 HTTP 403")
            return b"\xff\xd8\xff\xe0jpeg"

        def fake_fetch_jsonl(url):
            self.calls.append(("fetch_jsonl", (url,)))
            return raw

        return mock.patch.multiple(
            aistudio,
            submit=fake_submit, poll=fake_poll,
            fetch_jsonl=fake_fetch_jsonl, fetch_image=fake_fetch_image)

    def fake_pipeline_raw(self, raw):
        """同 fake_pipeline，但直接给原始 JSONL 正文——造畸形结果时用。"""
        def fake_submit(target, model, token, optional_payload=None):
            return "j1"

        def fake_poll(job_id, token, on_progress=None):
            return "https://x/r.jsonl"

        return mock.patch.multiple(
            aistudio,
            submit=fake_submit, poll=fake_poll,
            fetch_jsonl=lambda url: raw,
            fetch_image=lambda url: b"\xff\xd8\xff\xe0jpeg")

    def test_general_submit_switches_key_and_polls_with_it(self):
        seen = []
        pool = aistudio.TokenPool(["a", "b", "c"])

        def fake_submit(target, model, token, optional_payload=None):
            if token == "a":
                raise SubmitRejected(403, code=12001)
            seen.append(("submit", token))
            # 提交成功后把池子推到第三个 KEY：轮询若跟着池子的当前值走，
            # 就会收到 "c"，而不是提交时用的 "b"。
            pool.retire(token, SubmitRejected(403, code=12001))
            return "j1"

        def fake_poll(job_id, token, on_progress=None):
            seen.append(("poll", token))
            return "http://x/result.jsonl"

        task = convert.Task(target="/tmp/a.pdf", name="a", origin="a")
        with mock.patch.object(aistudio, "submit", fake_submit), \
             mock.patch.object(aistudio, "poll", fake_poll), \
             mock.patch.object(aistudio, "fetch_jsonl", lambda url: "{}"), \
             mock.patch.object(convert.md_utils, "parse_jsonl",
                               lambda raw: [Page(index=0, text="p",
                                                 images={})]):
            convert.convert_one(task, self.root, "m", pool)
        self.assertEqual(seen, [("submit", "b"), ("poll", "b")])

    def test_writes_md_and_images(self):
        task = convert.Task(target="/tmp/a.pdf", name="a", origin="/tmp/a.pdf")
        pages = [("正文一", {}),
                 ('正文二\n\n<img src="imgs/x.jpg">',
                  {"imgs/x.jpg": "https://x/1/x.jpg"})]
        with self.fake_pipeline(pages):
            result = convert.convert_one(task, self.root, "m", "t")
        md = os.path.join(self.root, "a", "a.md")
        self.assertTrue(os.path.isfile(md))
        with open(md, encoding="utf-8") as f:
            # 落盘时正文末尾补一个换行
            self.assertEqual(f.read(), "正文一\n\n正文二\n\n![](images/x.jpg)\n")
        self.assertTrue(os.path.isfile(os.path.join(self.root, "a", "images", "x.jpg")))
        # 只验「文件在」不够：`open(..., "wb")` 本身就会把文件建出来，写不写
        # 字节它都在。实测把这行的下一句去掉之后，往图片里写空字节、写错字节、
        # 只写一半，整套**一条不红**——而 md 里那句 ![](images/x.jpg) 照样
        # 指着它，使用者看到的是一张裂图，屏幕上一点提示都没有。
        with open(os.path.join(self.root, "a", "images", "x.jpg"), "rb") as f:
            self.assertEqual(f.read(), b"\xff\xd8\xff\xe0jpeg")
        self.assertEqual(result.pages, 2)
        self.assertEqual(result.missing_images, [])

    def test_the_four_network_calls_get_the_right_arguments(self):
        # 替身是照名字挂上去的，实参一个不看。实测过三处全绿：把 task.target
        # 写成 task.name（提交一份不存在的文件）、把 model 和 token 对调（拿
        # token 当模型名发出去）、把 poll 的 job_id 和 token 对调（拿别人的
        # 任务号去问状态）。三种都不是当场炸，是安静地做错事。这条把四个调用
        # 的实参逐个钉住。
        task = convert.Task(target="/tmp/a.pdf", name="a", origin="/tmp/a.pdf")
        pages = [('正文\n\n<img src="imgs/x.jpg">',
                  {"imgs/x.jpg": "https://x/1/x.jpg"})]
        with self.fake_pipeline(pages):
            convert.convert_one(task, self.root, "m", "t")
        self.assertEqual(self.calls, [
            ("submit", ("/tmp/a.pdf", "m", "t")),
            ("poll", ("j1", "t")),
            ("fetch_jsonl", ("https://x/r.jsonl",)),
            ("fetch_image", ("https://x/1/x.jpg",)),
        ])

    def test_no_pages_at_all_is_an_error(self):
        task = convert.Task(target="/tmp/a.pdf", name="a", origin="/tmp/a.pdf")
        with self.fake_pipeline([]):
            with self.assertRaises(convert.EmptyDocument) as ctx:
                convert.convert_one(task, self.root, "m", "t")
        self.assertIn("清理完什么都不剩", str(ctx.exception))
        self.assertFalse(os.path.exists(os.path.join(self.root, "a", "a.md")))

    def test_a_result_with_no_usable_text_is_an_error(self):
        # 这两种形状都解析出「1 个空页」，光数页数守不住：放行就会落一个只有换行
        # 的 md、报 1 页、退出码 0。守门问的是「有没有一页带正文」。
        lines = [
            '{"errorCode": 0, "result": {"layoutParsingResults": [{}]}}',
            '{"errorCode": 0, '
            '"result": {"layoutParsingResults": [{"markdown": {}}]}}',
        ]
        for raw in lines:
            with self.subTest(raw=raw):
                task = convert.Task(target="/tmp/a.pdf", name="a",
                                    origin="/tmp/a.pdf")
                with self.fake_pipeline_raw(raw):
                    with self.assertRaises(convert.EmptyDocument):
                        convert.convert_one(task, self.root, "m", "t")
                self.assertFalse(os.path.exists(
                    os.path.join(self.root, "a", "a.md")))

    def test_a_falsy_markdown_field_fails_the_document(self):
        # `{"markdown": []}` 是同一种坏结果（1 个空页），改完 _expect 之后它在解析
        # 那一层就被当成「形状不对」拦下了，轮不到守门。要钉的是这一份**失败、
        # 不落文件**，别把它放行成「退出码 0 加一个空 md」。
        raw = ('{"errorCode": 0, '
               '"result": {"layoutParsingResults": [{"markdown": []}]}}')
        task = convert.Task(target="/tmp/a.pdf", name="a", origin="/tmp/a.pdf")
        with self.fake_pipeline_raw(raw):
            with self.assertRaises(JsonlLineError):
                convert.convert_one(task, self.root, "m", "t")
        self.assertFalse(os.path.exists(os.path.join(self.root, "a", "a.md")))

    def test_a_document_that_only_had_page_numbers_is_an_error(self):
        # 每页正文只剩一个页码标记——那是清理时要删掉的整行（strip_page_markers）。
        # 守门看清理前还是清理后，差别全在这条：看清理前会放行，落一个只有换行的
        # md、报成功；看落盘的那份东西才拦得住。
        task = convert.Task(target="/tmp/a.pdf", name="a", origin="/tmp/a.pdf")
        with self.fake_pipeline([("第 3 页", {}), ("第 4 页", {})]):
            with self.assertRaises(convert.EmptyDocument):
                convert.convert_one(task, self.root, "m", "t")
        self.assertFalse(os.path.exists(os.path.join(self.root, "a", "a.md")))

    def test_a_document_with_some_empty_pages_still_succeeds(self):
        # 反向的一条：守门是「清理完什么都不剩」才算失败，不是「有一页空就失败」。
        # 放宽成后者的话，夹着空白页的文档会被整份判死。
        task = convert.Task(target="/tmp/a.pdf", name="a", origin="/tmp/a.pdf")
        with self.fake_pipeline([("", {}), ("正文", {}), ("", {})]):
            result = convert.convert_one(task, self.root, "m", "t")
        self.assertEqual(result.pages, 3)
        with open(os.path.join(self.root, "a", "a.md"), encoding="utf-8") as f:
            self.assertIn("正文", f.read())

    def test_missing_image_does_not_fail_the_document(self):
        task = convert.Task(target="/tmp/a.pdf", name="a", origin="/tmp/a.pdf")
        pages = [('正文\n\n<img src="imgs/x.jpg">',
                  {"imgs/x.jpg": "https://x/1/x.jpg"})]
        with self.fake_pipeline(pages, fail_images={"https://x/1/x.jpg"}):
            result = convert.convert_one(task, self.root, "m", "t")
        with open(os.path.join(self.root, "a", "a.md"), encoding="utf-8") as f:
            body = f.read()
        # 引用保持原样指向本地名，不加注释、不留远程地址
        self.assertEqual(body, "正文\n\n![](images/x.jpg)\n")
        self.assertEqual(result.missing_images, ["x.jpg"])
        self.assertFalse(os.path.exists(os.path.join(self.root, "a", "images", "x.jpg")))

    def test_md_is_written_with_lf_not_crlf(self):
        """Windows 上默认会写成 CRLF，落盘的 md 必须只有 LF。"""
        task = convert.Task(target="/tmp/a.pdf", name="a", origin="/tmp/a.pdf")
        with self.fake_pipeline([("正文", {})]):
            convert.convert_one(task, self.root, "m", "t")
        with open(os.path.join(self.root, "a", "a.md"), "rb") as f:
            blob = f.read()
        self.assertNotIn(bytes([13]), blob)

    def test_progress_callback_gets_page_counts(self):
        task = convert.Task(target="/tmp/a.pdf", name="a", origin="/tmp/a.pdf")
        seen = []
        with self.fake_pipeline([("一", {}), ("二", {})]):
            convert.convert_one(task, self.root, "m", "t",
                                on_pages=lambda d, t: seen.append((d, t)))
        self.assertEqual(seen, [(2, 2)])

    def debug_runs(self, name="a"):
        """这一次转换留下的调试目录；一次运行只会有一个。"""
        root = os.path.join(self.root, name, "debug")
        runs = sorted(os.listdir(root))
        self.assertEqual(len(runs), 1)
        return os.path.join(root, runs[0])

    def test_debug_keeps_the_raw_result_and_parsed_pages(self):
        task = convert.Task(target="/tmp/a.pdf", name="a", origin="/tmp/a.pdf")
        with self.fake_pipeline([("正文一", {}), ("正文二", {})]):
            convert.convert_one(task, self.root, "m", "t", debug=True)
        debug = self.debug_runs()
        with open(os.path.join(debug, "raw", "result.jsonl"),
                  encoding="utf-8") as f:
            raw = f.read()
        self.assertIn("正文一", raw)
        self.assertIn("正文二", raw)
        with open(os.path.join(debug, "parsed", "pages.jsonl"),
                  encoding="utf-8") as f:
            parsed = [json.loads(line) for line in f]
        self.assertEqual([page["text"] for page in parsed],
                         ["正文一", "正文二"])
        with open(os.path.join(debug, "task.json"), encoding="utf-8") as f:
            task_meta = json.load(f)
        self.assertEqual(task_meta["source_type"], "general")
        self.assertEqual(task_meta["model"], "m")
        with open(os.path.join(debug, "result.json"), encoding="utf-8") as f:
            result_meta = json.load(f)
        self.assertEqual(result_meta["pages"], 2)

    def test_without_debug_no_debug_directory_is_created(self):
        task = convert.Task(target="/tmp/a.pdf", name="a", origin="/tmp/a.pdf")
        with self.fake_pipeline([("正文", {})]):
            convert.convert_one(task, self.root, "m", "t")
        self.assertFalse(os.path.exists(os.path.join(self.root, "a", "debug")))


class TestFinancialSinglePage(unittest.TestCase):
    """财报模式：把 PDF 切成单页逐页提交，再按原页序合起来。"""

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = self.tmp.name
        self.pdf = os.path.join(self.root, "report.pdf")
        self.write_pdf(self.pdf, 3)
        self.out = os.path.join(self.root, "out")
        self.task = convert.Task(target=self.pdf, name="report", origin=self.pdf)

    @staticmethod
    def write_pdf(path, pages):
        from pypdf import PdfWriter
        writer = PdfWriter()
        for _ in range(pages):
            writer.add_blank_page(width=72, height=72)
        with open(path, "wb") as f:
            writer.write(f)

    def fake_api(self, fail_first=(), empty_first=(), fail_always=(),
                 texts=None, pruned=None):
        """按页码造假结果；失败/空结果可以指定只发生一次或每次都发生。

        pruned 是 {页码: prunedResult}，给了就按页附上版面坐标。
        """
        attempts = {}
        seen = []

        def page_no_of(path):
            return int(os.path.basename(path).split("-")[1].split(".")[0])

        def fake_submit(target, model, token, optional_payload=None):
            page = page_no_of(target)
            attempts[page] = attempts.get(page, 0) + 1
            seen.append((page, target, model, optional_payload))
            return f"j{page}"

        def fake_poll(job_id, token, on_progress=None):
            return f"https://x/{job_id}.jsonl"

        def fake_fetch_jsonl(url):
            page = int(url.rsplit("/", 1)[-1].lstrip("j").split(".")[0])
            if page in fail_always or (page in fail_first
                                       and attempts[page] == 1):
                raise aistudio.JobFailed("服务说这一页失败")
            if page in empty_first and attempts[page] == 1:
                return ""
            text, images = (texts or {}).get(page, (f"正文{page}", {}))
            geometry = None
            if pruned is not None:
                geometry = [pruned.get(page, {})]
            return jsonl_line([(text, images)], pruned=geometry)

        patcher = mock.patch.multiple(
            aistudio,
            submit=fake_submit, poll=fake_poll,
            fetch_jsonl=fake_fetch_jsonl,
            fetch_image=lambda url: b"img")
        patcher.start()
        self.addCleanup(patcher.stop)
        return seen, attempts

    def md_path(self):
        return os.path.join(self.out, "report", "report.md")

    def debug_runs(self):
        """这一次转换留下的调试目录；一次运行只会有一个。"""
        root = os.path.join(self.out, "report", "debug")
        runs = sorted(os.listdir(root))
        self.assertEqual(len(runs), 1)
        return os.path.join(root, runs[0])

    def read_md(self):
        with open(self.md_path(), encoding="utf-8") as f:
            return f.read()

    def convert(self, **kw):
        return convert.convert_one(self.task, self.out, "m", "t",
                                   source_type="financial", page_jobs=1, **kw)

    def test_each_page_is_submitted_alone_and_merged_in_order(self):
        seen, _ = self.fake_api()
        with mock.patch.object(convert.time, "sleep", lambda *_: None):
            result = self.convert()
        self.assertEqual(result.pages, 3)
        self.assertEqual([s[0] for s in seen], [1, 2, 3])
        for page, target, model, payload in seen:
            # 提交的是切出来的单页临时文件，不是整本 PDF
            self.assertTrue(target.endswith(f"page-{page:04d}.pdf"))
            self.assertNotEqual(os.path.abspath(target),
                                os.path.abspath(self.pdf))
            # 模型不看调用方给的值，财报固定用 1.6
            self.assertEqual(model, aistudio.FINANCIAL_MODEL)
            self.assertIs(payload, aistudio.FINANCIAL_OPTIONAL_PAYLOAD)
        self.assertEqual(self.read_md(), "正文1\n\n正文2\n\n正文3\n")

    def test_quota_rejection_switches_key_and_polls_with_it(self):
        seen = []
        pool = aistudio.TokenPool(["a", "b", "c"])

        def fake_submit(target, model, token, optional_payload=None):
            if token == "a":
                raise SubmitRejected(403, code=12001)
            seen.append(("submit", token))
            # 提交成功后把池子推到第三个 KEY：轮询若跟着池子的当前值走，
            # 就会收到 "c"，而不是提交时用的 "b"。
            pool.retire(token, SubmitRejected(403, code=12001))
            return "j1"

        def fake_poll(job_id, token, on_progress=None):
            seen.append(("poll", token))
            return "http://x/result.jsonl"

        with mock.patch.object(aistudio, "submit", fake_submit), \
             mock.patch.object(aistudio, "poll", fake_poll), \
             mock.patch.object(aistudio, "fetch_jsonl", lambda url: "{}"), \
             mock.patch.object(convert.md_utils, "parse_jsonl",
                               lambda raw: [Page(index=0, text="p",
                                                 images={})]):
            pages = convert._convert_one_page("x.pdf", 1, "m", pool)
        self.assertEqual(seen, [("submit", "b"), ("poll", "b")])
        self.assertEqual(pages[0].text, "p")

    def test_a_failed_page_is_retried_then_succeeds(self):
        _, attempts = self.fake_api(fail_first={2})
        with mock.patch.object(convert.time, "sleep", lambda *_: None):
            result = self.convert()
        self.assertEqual(result.pages, 3)
        self.assertEqual(attempts[2], 2)
        self.assertIn("正文2", self.read_md())

    def test_an_empty_page_result_is_retried(self):
        _, attempts = self.fake_api(empty_first={2})
        with mock.patch.object(convert.time, "sleep", lambda *_: None):
            result = self.convert()
        self.assertEqual(result.pages, 3)
        self.assertEqual(attempts[2], 2)

    def test_a_page_that_keeps_failing_is_named_in_the_error(self):
        _, attempts = self.fake_api(fail_always={2})
        with mock.patch.object(convert.time, "sleep", lambda *_: None), \
             self.assertRaises(convert.PageFailed) as ctx:
            self.convert()
        self.assertIn("第 2 页", str(ctx.exception))
        self.assertEqual(attempts[2], convert.FINANCIAL_PAGE_ATTEMPTS)
        self.assertFalse(os.path.exists(self.md_path()))

    def test_images_from_different_pages_are_downloaded_and_rewritten(self):
        texts = {
            1: ('图一\n\n<img src="imgs/x.jpg">',
                {"imgs/x.jpg": "https://x/1.jpg"}),
            3: ('图三\n\n<img src="imgs/y.jpg">',
                {"imgs/y.jpg": "https://x/2.jpg"}),
        }
        self.fake_api(texts=texts)
        with mock.patch.object(convert.time, "sleep", lambda *_: None):
            self.convert()
        body = self.read_md()
        self.assertIn("![](images/x.jpg)", body)
        self.assertIn("![](images/y.jpg)", body)
        for name in ("x.jpg", "y.jpg"):
            self.assertTrue(os.path.isfile(
                os.path.join(self.out, "report", "images", name)))

    @staticmethod
    def pruned_result(blocks, size=(1191, 1685), table_html=None):
        return {"width": size[0], "height": size[1],
                "parsing_res_list": [
                    {"block_label": label, "block_bbox": list(box),
                     **({"block_content": table_html}
                        if label == "table" and table_html is not None else {})}
                    for label, box in blocks]}

    def two_table_pages(self):
        self.write_pdf(self.pdf, 2)
        prev_text = ("<table><tr><th>项目</th><th>期末余额</th><th>期初余额</th></tr>"
                     "<tr><td>资产总计</td><td>1</td><td>2</td></tr></table>")
        next_text = ("<table><tr><td>流动负债：</td><td></td><td></td></tr>"
                     "<tr><td>负债合计</td><td>3</td><td>4</td></tr></table>"
                     "\n\n法定代表人：江南春")
        return {1: (prev_text, {}), 2: (next_text, {})}

    def test_pages_whose_tables_line_up_are_stitched(self):
        texts = self.two_table_pages()
        self.fake_api(texts=texts,
                      pruned={1: self.pruned_result(
                                  BOTTOM_BLOCKS, table_html=texts[1][0]),
                              2: self.pruned_result(
                                  TOP_BLOCKS, table_html=texts[2][0])})
        with mock.patch.object(convert.time, "sleep", lambda *_: None):
            self.convert()
        body = self.read_md()
        self.assertEqual(body.count("| 项目"), 1)
        self.assertIn("| 流动负债：", body)
        self.assertIn("法定代表人：江南春", body)
        separators = [line for line in body.splitlines()
                      if line.startswith("|:")]
        self.assertEqual(len(separators), 1)

    def test_pages_without_geometry_stay_split(self):
        texts = self.two_table_pages()
        self.fake_api(texts=texts)
        with mock.patch.object(convert.time, "sleep", lambda *_: None):
            self.convert()
        body = self.read_md()
        self.assertIn("| 项目", body)
        self.assertIn("| 流动负债：", body)
        separators = [line for line in body.splitlines()
                      if line.startswith("|:")]
        self.assertEqual(len(separators), 2)

    def test_debug_keeps_split_pages_and_per_page_results(self):
        self.fake_api()
        with mock.patch.object(convert.time, "sleep", lambda *_: None):
            self.convert(debug=True)
        debug = self.debug_runs()
        for page in (1, 2, 3):
            self.assertTrue(os.path.isfile(
                os.path.join(debug, "pages", f"page-{page:04d}.pdf")))
            with open(os.path.join(
                    debug, "raw", f"page-{page:04d}-attempt-1.jsonl"),
                    encoding="utf-8") as f:
                self.assertIn(f"正文{page}", f.read())
        with open(os.path.join(debug, "parsed", "before-merge.jsonl"),
                  encoding="utf-8") as f:
            parsed = [json.loads(line) for line in f]
        self.assertEqual([page["index"] for page in parsed], [0, 1, 2])

    def test_debug_records_pages_before_and_after_the_merge(self):
        texts = self.two_table_pages()
        self.fake_api(texts=texts,
                      pruned={1: self.pruned_result(
                                  BOTTOM_BLOCKS, table_html=texts[1][0]),
                              2: self.pruned_result(
                                  TOP_BLOCKS, table_html=texts[2][0])})
        with mock.patch.object(convert.time, "sleep", lambda *_: None):
            self.convert(debug=True)
        debug = self.debug_runs()
        with open(os.path.join(debug, "parsed", "before-merge.jsonl"),
                  encoding="utf-8") as f:
            before = [json.loads(line) for line in f]
        with open(os.path.join(debug, "parsed", "after-merge.jsonl"),
                  encoding="utf-8") as f:
            after = [json.loads(line) for line in f]
        self.assertEqual(before[0]["text"].count("<table>"), 1)
        self.assertEqual(before[1]["text"].count("<table>"), 1)
        self.assertEqual(after[0]["text"].count("<table>"), 1)
        self.assertNotIn("<table>", after[1]["text"])

    def test_debug_records_the_image_mapping(self):
        self.fake_api(texts={
            1: ('图\n\n<img src="imgs/x.jpg">',
                {"imgs/x.jpg": "https://x/1.jpg"}),
        })
        with mock.patch.object(convert.time, "sleep", lambda *_: None):
            self.convert(debug=True)
        with open(os.path.join(self.debug_runs(), "images.json"),
                  encoding="utf-8") as f:
            images = json.load(f)
        self.assertEqual(images, [{"local": "x.jpg",
                                   "url": "https://x/1.jpg",
                                   "status": "ok"}])

    def test_a_failed_page_leaves_debug_artifacts(self):
        self.fake_api(fail_always={2})
        with mock.patch.object(convert.time, "sleep", lambda *_: None), \
             self.assertRaises(convert.PageFailed):
            self.convert(debug=True)
        debug = self.debug_runs()
        with open(os.path.join(debug, "error.txt"), encoding="utf-8") as f:
            self.assertIn("第 2 页", f.read())
        self.assertTrue(os.path.isfile(
            os.path.join(debug, "pages", "page-0002.pdf")))
        with open(os.path.join(debug, "raw", "page-0002-attempt-1.json"),
                  encoding="utf-8") as f:
            attempt = json.load(f)
        self.assertEqual(attempt["page"], 2)
        self.assertEqual(attempt["attempt"], 1)
        self.assertIn("服务说这一页失败", attempt["error"])

    def test_a_url_is_rejected_in_financial_mode(self):
        # 单页切分要有本地文件；不偷偷去下载一份，也不把整本网址提交上去
        task = convert.Task(target="https://example.com/a.pdf",
                            name="a", origin="https://example.com/a.pdf")
        with self.assertRaises(convert.FinancialSplitError) as ctx:
            convert.convert_one(task, self.out, "m", "t",
                                source_type="financial", page_jobs=1)
        self.assertIn("本地", str(ctx.exception))


class TestSplitPdfPages(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = self.tmp.name

    def test_each_page_becomes_a_one_page_pdf(self):
        from pypdf import PdfReader, PdfWriter
        src = os.path.join(self.root, "three.pdf")
        writer = PdfWriter()
        for _ in range(3):
            writer.add_blank_page(width=72, height=72)
        with open(src, "wb") as f:
            writer.write(f)

        paths = convert.split_pdf_pages(src, self.root)
        self.assertEqual(len(paths), 3)
        for i, path in enumerate(paths, 1):
            self.assertTrue(path.endswith(f"page-{i:04d}.pdf"))
            self.assertEqual(len(PdfReader(path).pages), 1)

    def test_a_pdf_without_pages_is_an_error(self):
        from pypdf import PdfWriter
        src = os.path.join(self.root, "empty.pdf")
        with open(src, "wb") as f:
            PdfWriter().write(f)
        with self.assertRaises(convert.FinancialSplitError):
            convert.split_pdf_pages(src, self.root)


class TestFormatDuration(unittest.TestCase):
    def test_seconds(self):
        self.assertEqual(convert.format_duration(9), "0:09")

    def test_minutes(self):
        self.assertEqual(convert.format_duration(125), "2:05")

    def test_hours(self):
        self.assertEqual(convert.format_duration(3725), "1:02:05")


class TestDisplayWidth(unittest.TestCase):
    def test_wide_characters_take_two_columns(self):
        # 清行时按它算要打多少空格才能把上一行整个盖掉。中日韩字符按一格
        # 算的话，中文文件名那一行会被清得短一截，上一行的尾巴就留在屏幕上。
        self.assertEqual(convert._display_width("abc"), 3)
        self.assertEqual(convert._display_width("中文"), 4)
        self.assertEqual(convert._display_width("a中"), 3)
        # 全角形式的西文字母（Ｆ 这一类）也算两格，别只认中日韩那几个区
        self.assertEqual(convert._display_width("Ａ"), 2)


class TestProgress(unittest.TestCase):
    def make(self, total=2):
        buf = io.StringIO()
        return buf, convert.Progress(total, stream=buf)

    def test_a_result_does_not_carry_a_note(self):
        # Result.note 从来没有谁赋过值，done_line 里那一支永远走不到。「缺图」
        # 已经有 missing_images 一条通道，再开第二条就是把同一件事做两遍。
        self.assertNotIn("note",
                         {f.name for f in dataclasses.fields(convert.Result)})

    def test_a_worker_thread_waits_for_the_lock_before_redrawing(self):
        """好几个任务同时想改那一行动态进度，谁也不能插到别人中间。

        不等的话，主线程正迭代 `inflight` 的半路会有别的线程往里塞东西——
        `add` 塞的是**新键**，那是 `RuntimeError: dictionary changed size
        during iteration`，而且是在屏幕上乱串字符之后才炸。

        本用例的 `TracedLock` 盯的是 `pages` 那条路（名字已在册，只改已有键、
        不改长度，引不出那个 RuntimeError），验的是「谁都得先拿锁」这件事本身。
        两个形状都走 `self.lock`，锁没了、漏了或者换成了各自的锁，这条就红。
        """
        buf, p = self.make()
        p.add("a")
        real_lock = p.lock
        entered = threading.Event()
        done = []

        class TracedLock:
            """真锁外面套一层，只为在「准备抢锁」那一刻报个信。

            信在 acquire() **之前**报，所以等到信就说明这个线程下一步必然
            是抢锁——否则只能靠 sleep 猜它走到哪儿了。
            """

            def __enter__(self):
                entered.set()
                real_lock.acquire()
                return self

            def __exit__(self, *exc):
                real_lock.release()
                return False

        p.lock = TracedLock()

        def worker():
            p.pages("a", 1, 2)
            done.append(1)

        # 主线程直接拿真锁（不走 TracedLock），于是那个信只可能是工作线程报的
        real_lock.acquire()
        try:
            thread = threading.Thread(target=worker, daemon=True)
            thread.start()
            # 信是在 acquire() **之前**报的，所以等到信就说明工作线程已经站在
            # 抢锁那一格上了；锁在主线程手里，它过不去。下面两条断言因此是
            # **必然**成立的，不用 sleep 去等——等出来的只是让测试变慢。
            self.assertTrue(entered.wait(5), "工作线程没走到抢锁那一步")
            self.assertEqual(done, [])
            self.assertEqual(p.inflight["a"], (None, None))
        finally:
            real_lock.release()
        thread.join(timeout=5)
        self.assertEqual(done, [1])
        self.assertIn("1/2 页", buf.getvalue())   # 放行之后照画不误

    def test_done_line_names_the_file_pages_and_time(self):
        buf, p = self.make()
        p.add("a")
        p.done_line(convert.Result(name="a", pages=105, seconds=84.9,
                                   missing_images=[]))
        text = buf.getvalue()
        self.assertIn("a", text)
        self.assertIn("105 页", text)
        self.assertIn("1:24", text)

    def test_done_line_mentions_missing_images(self):
        buf, p = self.make()
        p.done_line(convert.Result(name="a", pages=1, seconds=1.0,
                                   missing_images=["x.jpg", "y.jpg"]))
        self.assertIn("缺 2 张图", buf.getvalue())

    def test_skipped_lines_are_reported(self):
        buf, p = self.make()
        p.note("跳过 a（已经转过）")
        self.assertIn("跳过 a", buf.getvalue())


class TestRun(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = self.tmp.name
        # run() 的进度行走在 stderr 上、末尾那两段汇总走在 stdout 上。不接住的话
        # 它们会混进测试运行输出里，而且没法断言。unittest 自己的报告不受影响：
        # runner 在构造时就把真正的 stderr 存下来了，这里换的是模块属性。
        self.out = io.StringIO()
        for name in ("stdout", "stderr"):
            patcher = mock.patch("sys." + name, self.out)
            patcher.start()
            self.addCleanup(patcher.stop)
        # run() 一开头会去拿 token；测试里不发请求，直接换掉
        patcher = mock.patch.object(aistudio, "get_tokens", lambda: ["t"])
        patcher.start()
        self.addCleanup(patcher.stop)

    def args(self, **kw):
        base = dict(output=self.root, model="m", force=False, jobs=2,
                    source_type="general", page_jobs=2)
        base.update(kw)
        return argparse.Namespace(**base)

    def test_successful_run_exits_zero(self):
        tasks = [convert.Task(target="/tmp/a.pdf", name="a", origin="a")]
        with mock.patch.object(convert, "convert_one",
                              lambda *a, **k: convert.Result("a", 1, 0.1, [])):
            self.assertEqual(convert.run(tasks, self.args()), 0)
        # 那一行动态进度是这东西唯一的存在理由，完成数不累加它就永远显示 0
        self.assertIn("1/1 完成", self.out.getvalue())

    def test_reads_all_tokens_from_the_environment(self):
        seen = {}

        def fake(task, out, model, pool, **kw):
            seen["pool"] = pool
            return convert.Result("a", 1, 0.1, [])

        tasks = [convert.Task(target="/tmp/a.pdf", name="a", origin="a")]
        with mock.patch.object(aistudio, "get_tokens", lambda: ["a", "b"]), \
             mock.patch.object(convert, "convert_one", fake):
            convert.run(tasks, self.args())
        self.assertEqual(seen["pool"].current(), "a")

    def test_all_tokens_exhausted_fails_only_that_file(self):
        tasks = [convert.Task(target="/tmp/a.pdf", name="a", origin="a"),
                 convert.Task(target="/tmp/b.pdf", name="b", origin="b")]

        def fake(task, out, model, pool, **kw):
            if task.name == "a":
                raise aistudio.AllTokensExhausted(
                    {0: SubmitRejected(403, code=12001)})
            return convert.Result("b", 1, 0.1, [])

        with mock.patch.object(convert, "convert_one", fake):
            self.assertEqual(convert.run(tasks, self.args()), 1)
        self.assertIn("1/2 完成", self.out.getvalue())

    def test_financial_run_hands_the_fixed_model_and_page_jobs_down(self):
        seen = {}

        def fake(task, out, model, token, **kw):
            seen.update(model=model, **kw)
            return convert.Result("a", 1, 0.1, [])

        tasks = [convert.Task(target="/tmp/a.pdf", name="a", origin="a")]
        with mock.patch.object(convert, "convert_one", fake):
            self.assertEqual(convert.run(
                tasks, self.args(source_type="financial", page_jobs=3)), 0)
        self.assertEqual(seen["model"], aistudio.FINANCIAL_MODEL)
        self.assertEqual(seen["source_type"], "financial")
        self.assertEqual(seen["page_jobs"], 3)

    def test_page_progress_reaches_the_progress_line(self):
        """工作线程报上来的页数得真走到那行动态进度行上。

        `work()` 里那根线（`on_pages=lambda d, t, n=task.name:
        progress.pages(n, d, t)`）少接、接错名字、把 d/t 写反，屏幕上就永远只有
        「进行中 a …」，看不到「21/194 页」——用户拿不到「跑到哪儿了」这个唯一
        的进度信息，而且不报错。

        夹具里的 `name` 与 `origin` 特意不同（`collect_inputs` 造出来的也是这样：
        `origin` 是绝对路径、`name` 是目录名）。两个取同一个值时，「挂错名字」那个
        形状（`n=task.origin`）恰好吃不到——它挂上去的键跟对的键一模一样。
        """
        tasks = [convert.Task(target="/tmp/a.pdf", name="a",
                              origin="/tmp/a.pdf")]

        def fake(task, out_root, model, token, on_pages=None, **kw):
            on_pages(21, 194)
            return convert.Result("a", 194, 0.1, [])

        with mock.patch.object(convert, "convert_one", fake):
            self.assertEqual(convert.run(tasks, self.args()), 0)
        self.assertIn("a 21/194 页", self.out.getvalue())

    def test_a_failing_file_does_not_stop_the_others(self):
        tasks = [convert.Task(target="/tmp/a.pdf", name="a", origin="a"),
                 convert.Task(target="/tmp/b.pdf", name="b", origin="b")]

        def flaky(task, *a, **k):
            if task.name == "a":
                raise aistudio.JobFailed("解析失败：文件损坏")
            return convert.Result("b", 1, 0.1, [])

        with mock.patch.object(convert, "convert_one", flaky):
            self.assertEqual(convert.run(tasks, self.args()), 1)
        # 末尾那段汇总得点名是哪一份、为什么——只返回 1 不够，用户要的是线索。
        # 缩进两个空格才钉得住汇总里那行：进度行的 note 也会打同一句话，
        # 不缩进、前面还带「失败」两个字。
        text = self.out.getvalue()
        self.assertIn("1 份失败", text)
        self.assertIn("\n  a：解析失败：文件损坏", text)
        self.assertIn("失败 1", text)      # 动态进度行里也记了这一笔

    def test_a_local_error_only_fails_that_one_file(self):
        # 本机的问题（源文件读不出来、盘写满了）不是服务那边的事，但也只该
        # 让这一份失败。捕获表里少写 OSError，一份读不出来的文件就把整批带走。
        tasks = [convert.Task(target="/tmp/a.pdf", name="a", origin="a"),
                 convert.Task(target="/tmp/b.pdf", name="b", origin="b")]
        got = []

        def flaky(task, *a, **k):
            if task.name == "a":
                raise OSError("读不出来")
            got.append(task.name)
            return convert.Result("b", 1, 0.1, [])

        with mock.patch.object(convert, "convert_one", flaky):
            self.assertEqual(convert.run(tasks, self.args()), 1)
        self.assertEqual(got, ["b"])      # 另一份照跑完了
        self.assertIn("\n  a：读不出来", self.out.getvalue())

    def test_every_listed_failure_keeps_the_batch_alive(self):
        # run() 那张捕获表列了八种「只该让这一份失败」的异常。少写哪一种，
        # 哪一种就会穿出去把整批带走——一条一条地试，别只挑一个有代表性的。
        cases = [aistudio.SubmitRejected(500, msg="x"),
                 aistudio.JobFailed("x"),
                 aistudio.NetworkError("x"),
                 convert.EmptyDocument("x"),
                 JsonlLineError("x"),
                 OSError("x"),
                 convert.PageFailed(2, aistudio.JobFailed("x")),
                 convert.FinancialSplitError("x")]
        for exc in cases:
            with self.subTest(exc=type(exc).__name__):
                tasks = [convert.Task(target="/tmp/a.pdf", name="a", origin="a"),
                         convert.Task(target="/tmp/b.pdf", name="b", origin="b")]

                def flaky(task, *a, _exc=exc, **k):
                    if task.name == "a":
                        raise _exc
                    return convert.Result("b", 1, 0.1, [])

                with mock.patch.object(convert, "convert_one", flaky):
                    self.assertEqual(convert.run(tasks, self.args()), 1)

    def test_missing_images_are_named_at_the_end(self):
        tasks = [convert.Task(target="/tmp/a.pdf", name="a", origin="a")]
        with mock.patch.object(convert, "convert_one",
                               lambda *a, **k: convert.Result(
                                   "a", 1, 0.1, ["x.jpg", "y.jpg"])):
            self.assertEqual(convert.run(tasks, self.args()), 0)
        text = self.out.getvalue()
        self.assertIn("有图没取回来", text)
        self.assertIn("\n  a：x.jpg、y.jpg", text)

    def test_completions_are_reported_as_they_finish_not_in_submission_order(self):
        """谁先转完谁先报——那一行动态进度条的全部价值就在这儿。

        这条得让两头都真起来：假池子给的是当场就算完的 Future，而
        `as_completed` 对一堆**已经完成**的 Future 是随便挑着吐的（实测三次
        跑出三种序），那种假池子上「按提交序」和「按完成序」根本看不出差别。
        这里让提交序和完成序**相反**（先提交的最慢），并且拿主线程自己的
        报账动作当闸门——每报完一个才放行下一个——于是不用 sleep 也是确定的。
        """
        submitted = ["slow", "mid", "fast"]       # 提交序：最慢的排在最前
        finished = ["fast", "mid", "slow"]        # 完成序：正好倒过来
        tasks = [convert.Task(target=f"/tmp/{n}.pdf", name=n, origin=n)
                 for n in submitted]
        futures = {n: Future() for n in submitted}
        gate = threading.Semaphore(0)
        reported = []

        class GatedPool:
            """交出去的是没完成的 Future，由 feeder 线程按指定顺序完成。"""

            def __init__(self, max_workers=None):
                pass

            def __enter__(self):
                return self

            def __exit__(self, *exc):
                return False

            def submit(self, fn, *a, **k):
                return futures[a[0].name]

        def feeder():
            for name in finished:
                futures[name].set_result(convert.Result(name, 1, 0.1, []))
                # 等主线程把这一个报出来，再放行下一个。超时只是兜底：
                # 正确实现下这个等待是零长度的，真等满说明主线程卡住了。
                gate.acquire(timeout=5)

        real_done_line = convert.Progress.done_line

        def spy(progress, result):
            reported.append(result.name)
            real_done_line(progress, result)
            gate.release()

        thread = threading.Thread(target=feeder, daemon=True)
        with mock.patch.object(convert, "ThreadPoolExecutor", GatedPool), \
             mock.patch.object(convert.Progress, "done_line", spy):
            thread.start()
            convert.run(tasks, self.args(jobs=3))
        thread.join(timeout=5)
        # 换成「按提交序遍历 futures」，主线程会卡在第一份（最慢的、还没完成）
        # 上，直到它完成才一次把三行全吐出来——屏幕上就是长时间不动、然后三行
        # 一起蹦出来。
        self.assertEqual(reported, finished)

    def test_jobs_is_passed_to_the_pool(self):
        """--jobs 得真传下去；不传的话这个开关就是个摆设。"""
        seen = {}

        class RecordingPool:
            def __init__(self, max_workers=None):
                seen["max_workers"] = max_workers

            def __enter__(self):
                return self

            def __exit__(self, *exc):
                return False

            def submit(self, fn, *a, **k):
                # 真 Future、当场算完：这样 as_completed 不用跟着一起 mock
                future = Future()
                try:
                    future.set_result(fn(*a, **k))
                except BaseException as exc:
                    future.set_exception(exc)
                return future

        tasks = [convert.Task(target="/tmp/a.pdf", name="a", origin="a")]
        with mock.patch.object(convert, "ThreadPoolExecutor", RecordingPool), \
             mock.patch.object(convert, "convert_one",
                               lambda *a, **k: convert.Result("a", 1, 0.1, [])):
            convert.run(tasks, self.args(jobs=3))
        self.assertEqual(seen["max_workers"], 3)

    def test_already_converted_files_are_skipped_unless_forced(self):
        os.makedirs(os.path.join(self.root, "a"))
        with open(os.path.join(self.root, "a", "a.md"), "w", encoding="utf-8") as f:
            f.write("x")
        tasks = [convert.Task(target="/tmp/a.pdf", name="a", origin="a")]
        calls = []
        with mock.patch.object(convert, "convert_one",
                              lambda *a, **k: calls.append(1)):
            convert.run(tasks, self.args())
            self.assertEqual(calls, [])
            # 跳过得说出来。用户看到「什么都没发生」会以为工具坏了
            self.assertIn("跳过 a", self.out.getvalue())
            self.assertIn("跳过 1", self.out.getvalue())

        def counted(*a, **k):
            calls.append(1)
            return convert.Result("a", 1, 0.1, [])

        with mock.patch.object(convert, "convert_one", counted):
            convert.run(tasks, self.args(force=True))
        # 加了 --force 就得真去转
        self.assertEqual(len(calls), 1)

    def test_an_all_skipped_run_never_asks_for_a_token(self):
        # 全都已经转过时那一趟根本不用 token。真去拿的话，手里没有 token 的人
        # 会被一句「环境里没有 …」挡回来——他要的只是确认「都转过了」。
        os.makedirs(os.path.join(self.root, "a"), exist_ok=True)
        with open(os.path.join(self.root, "a", "a.md"), "w",
                  encoding="utf-8") as f:
            f.write("x")
        tasks = [convert.Task(target="/tmp/a.pdf", name="a", origin="a")]

        def boom():
            raise AssertionError("全跳过的一趟不该去拿 token")

        with mock.patch.object(aistudio, "get_tokens", boom):
            self.assertEqual(convert.run(tasks, self.args()), 0)
        self.assertIn("跳过 a", self.out.getvalue())


class TestRunWeb(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.out = io.StringIO()
        for name in ("stdout", "stderr"):
            p = mock.patch("sys." + name, self.out)
            p.start()
            self.addCleanup(p.stop)

    def args(self, **kw):
        base = dict(output=self.tmp.name, backend="official-web",
                    source_type="general", jobs=1, page_jobs=1,
                    model=aistudio.DEFAULT_MODEL, force=False, debug=False,
                    browser_profile=None, browser_channel=None,
                    web_timeout=60, login_timeout=30, no_wait_login=False)
        base.update(kw)
        return argparse.Namespace(**base)

    class FakeSession:
        def __init__(self, **kw):
            self.kw = kw
            self.logged_in = False

        def __enter__(self):
            return self

        def __exit__(self, *exc):
            return False

        def ensure_login(self):
            self.logged_in = True

        def close(self):
            pass

    def test_a_failing_file_does_not_stop_the_next_one(self):
        tasks = [convert.Task("/tmp/a.pdf", "a", "a"),
                 convert.Task("/tmp/b.pdf", "b", "b")]

        def fake(task, *a, **k):
            if task.name == "a":
                raise aistudio_web.TaskFailed("坏了")
            return convert.Result("b", 1, 0.1, [])

        with mock.patch.object(aistudio_web, "WebSession", self.FakeSession), \
             mock.patch.object(convert, "convert_one", fake):
            self.assertEqual(convert.run_web(tasks, self.args()), 1)
        self.assertIn("\n  a：坏了", self.out.getvalue())

    def test_web_does_not_fetch_the_api_token(self):
        tasks = [convert.Task("/tmp/a.pdf", "a", "a")]
        with mock.patch.object(aistudio, "get_tokens",
                               side_effect=AssertionError("不该拿 token")), \
             mock.patch.object(aistudio, "get_token",
                               side_effect=AssertionError("不该拿 token")), \
             mock.patch.object(aistudio_web, "WebSession", self.FakeSession), \
             mock.patch.object(convert, "convert_one",
                               lambda *a, **k: convert.Result("a", 1, 0.1, [])):
            self.assertEqual(convert.run_web(tasks, self.args()), 0)

    def test_one_browser_serves_the_whole_batch(self):
        made = []

        class Counting(self.FakeSession):
            def __init__(self, **kw):
                made.append(kw)
                super().__init__(**kw)

        tasks = [convert.Task("/tmp/a.pdf", "a", "a"),
                 convert.Task("/tmp/b.pdf", "b", "b")]
        with mock.patch.object(aistudio_web, "WebSession", Counting), \
             mock.patch.object(convert, "convert_one",
                               lambda *a, **k: convert.Result("x", 1, 0.1, [])):
            self.assertEqual(convert.run_web(tasks, self.args()), 0)
        self.assertEqual(len(made), 1)

    def test_no_wait_login_reaches_the_session(self):
        made = []

        class Counting(self.FakeSession):
            def __init__(self, **kw):
                made.append(kw)
                super().__init__(**kw)

        tasks = [convert.Task("/tmp/a.pdf", "a", "a")]
        with mock.patch.object(aistudio_web, "WebSession", Counting), \
             mock.patch.object(convert, "convert_one",
                               lambda *a, **k: convert.Result("a", 1, 0.1, [])):
            convert.run_web(tasks, self.args(no_wait_login=True))
        self.assertFalse(made[0]["allow_manual_login"])


class TestConvertOneWeb(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.out = os.path.join(self.tmp.name, "out")
        os.makedirs(self.out)

    def test_the_official_json_is_parsed_and_written(self):
        task = convert.Task("/tmp/a.pdf", "a", "a")
        outcome = aistudio_web.WebOutcome(
            json_text=json.dumps([{
                "markdown": {"text": "# 正文", "images": {}},
                "prunedResult": {}}]),
            task_id="t-1", task_url="https://x/t-1",
            detail={"result": {"taskStatus": 5}})

        class Session:
            profile_dir = "p"

            def parse(self, target, name, on_progress, debug_dir):
                return outcome

            def snapshot(self, debug_dir):
                pass

        result = convert.convert_one(
            task, self.out, aistudio.DEFAULT_MODEL, None,
            backend="official-web", web_session=Session(), debug=True)
        self.assertEqual(result.pages, 1)
        md = os.path.join(self.out, "a", "a.md")
        with open(md, encoding="utf-8") as f:
            self.assertIn("正文", f.read())

        debug_root = os.path.join(self.out, "a", "debug")
        run_dir = os.path.join(debug_root, os.listdir(debug_root)[0])
        self.assertTrue(os.path.isfile(
            os.path.join(run_dir, "raw", "official.json")))
        self.assertTrue(os.path.isfile(
            os.path.join(run_dir, "raw", "task-detail.json")))
        with open(os.path.join(run_dir, "web", "task.json"),
                  encoding="utf-8") as f:
            self.assertIn("t-1", f.read())


class TestUtf8WhenRedirected(unittest.TestCase):
    """被重定向时中文按 UTF-8 出去，挂在真控制台上则一个字节都不动。

    本机的标准流接的是管道时，Python 取的是区域编码 cp936：中文落成 GBK
    字节，而接住它的一方（Claude Code 的任务窗口、编辑器里的输出面板）一律
    按 UTF-8 解，屏幕上就是「���」。真控制台不切：那里的编码是 Python 按
    终端挑好的（Windows 上走 WriteConsoleW，本来就是 UTF-8），换掉只会花屏。
    """

    class FakeStream:
        """够用的假流：isatty 说什么、reconfigure 被怎么调，都记下来。"""

        def __init__(self, encoding="cp936", tty=False):
            self.encoding = encoding
            self.tty = tty
            self.calls = []

        def isatty(self):
            return self.tty

        def reconfigure(self, **kwargs):
            self.calls.append(kwargs)

    def test_a_redirected_stream_is_switched_to_utf8(self):
        stream = self.FakeStream(encoding="cp936")
        convert.prefer_utf8(stream)
        self.assertEqual(stream.calls, [{"encoding": "utf-8"}])

    def test_a_real_console_is_left_alone(self):
        stream = self.FakeStream(encoding="cp936", tty=True)
        convert.prefer_utf8(stream)
        self.assertEqual(stream.calls, [])

    def test_a_stream_already_reading_utf8_is_left_alone(self):
        for encoding in ("utf-8", "UTF-8", "utf8"):
            with self.subTest(encoding=encoding):
                stream = self.FakeStream(encoding=encoding)
                convert.prefer_utf8(stream)
                self.assertEqual(stream.calls, [])

    def test_a_stream_that_cannot_be_reconfigured_is_left_alone(self):
        # StringIO 这类没有 reconfigure 的流：不认得就放过，不是报错
        convert.prefer_utf8(io.StringIO())

    def test_main_sends_both_streams_through_it(self):
        """接上 main 才算数——函数写得再对，没人调它照样乱码。"""
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        out = os.path.join(tmp.name, "out")
        err = io.StringIO()
        with mock.patch.object(convert, "prefer_utf8") as prefer, \
             mock.patch.object(convert, "check_dependencies",
                               side_effect=SystemExit("缺依赖：lxml")), \
             mock.patch("sys.stderr", err):
            convert.main(["--output", out, "a.pdf"])
        self.assertEqual([call.args[0] for call in prefer.call_args_list],
                         [sys.stdout, err])

    def test_a_real_run_puts_utf8_bytes_on_a_pipe(self):
        """真的开一个子进程跑一遍，它吐出来的字节按 UTF-8 解得开、认得中文。

        上面几条验的是那个函数怎么反应，这条验的是**到手上的字节**：函数
        写对了但漏在某个出口上（比如没接进 main），只有这条会红。

        PYTHONIOENCODING 特意设成 gbk——本机管道上默认就是它，别的机器上
        不设的话管道编码本来就是 UTF-8，这条测试在那台机器上什么都验不到。
        """
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        pdf = os.path.join(tmp.name, "报告.pdf")
        with open(pdf, "wb") as f:
            f.write(b"%PDF-1.4\n")
        out = os.path.join(tmp.name, "out")
        os.makedirs(os.path.join(out, "报告"))
        # 输出目录里已经有那份 md：整趟进来就是「跳过」，不用 token、不碰网络
        with open(os.path.join(out, "报告", "报告.md"), "w",
                  encoding="utf-8") as f:
            f.write("# 已经转过\n")
        proc = subprocess.run(
            [sys.executable, os.path.abspath(convert.__file__),
             pdf, "--output", out],
            capture_output=True, env=dict(os.environ, PYTHONIOENCODING="gbk"))
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertIn("跳过", proc.stderr.decode("utf-8"))


class TestDoctorChecks(unittest.TestCase):
    """体检的逐项检查：每一项都得能单独判不通过，并说清怎么修。"""

    def test_missing_uv_is_reported_with_how_to_get_it(self):
        with mock.patch.object(doctor, "_find_uv", return_value=None):
            check = doctor.check_uv()
        self.assertFalse(check.ok)
        self.assertIn("uv", check.detail)
        self.assertIn("uv", check.fix)

    def test_uv_found_on_path_passes(self):
        with mock.patch.object(doctor, "_find_uv", return_value=r"C:\bin\uv.exe"):
            self.assertTrue(doctor.check_uv().ok)

    def test_missing_token_points_at_settings_json(self):
        with mock.patch.dict(os.environ, {}, clear=True):
            check = doctor.check_token()
        self.assertFalse(check.ok)
        self.assertIn(doctor.TOKEN_ENV, check.detail)
        self.assertIn("settings.json", check.fix)

    def test_token_present_passes(self):
        with mock.patch.dict(os.environ, {doctor.TOKEN_ENV: "x" * 40}):
            self.assertTrue(doctor.check_token().ok)

    def test_two_tokens_pass_and_report_the_count(self):
        with mock.patch.dict(os.environ, {doctor.TOKEN_ENV: "a,b"}, clear=False):
            check = doctor.check_token()
        self.assertTrue(check.ok)
        self.assertIn("2", check.detail)

    def test_empty_items_are_ignored(self):
        with mock.patch.dict(os.environ, {doctor.TOKEN_ENV: "a,, ,b"}, clear=False):
            check = doctor.check_token()
        self.assertTrue(check.ok)
        self.assertIn("2", check.detail)

    def test_an_empty_token_counts_as_missing(self):
        # 设成空串和没设是一回事，转换那边也一样读不出来
        with mock.patch.dict(os.environ, {doctor.TOKEN_ENV: ""}):
            self.assertFalse(doctor.check_token().ok)

    def test_whitespace_around_the_token_is_pointed_out(self):
        """复制粘贴时首尾带空白是常事，它会一路带到 Authorization 头上。

        这里只提醒、不算不通过：服务那边收不收得下不好说，让真转那一步
        自己说了算。体检不该替服务下结论。
        """
        with mock.patch.dict(os.environ, {doctor.TOKEN_ENV: " abcdef \n"}):
            check = doctor.check_token()
        self.assertTrue(check.ok)
        self.assertIn("空白", check.detail)

    def test_the_token_name_is_the_one_aistudio_reads(self):
        """doctor 只用标准库，所以这个名字是照抄的一份，抄错了就永远报「没配」。"""
        self.assertEqual(doctor.TOKEN_ENV, aistudio.TOKEN_ENV)

    def test_a_writable_output_dir_passes(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.assertTrue(doctor.check_output_dir(tmp.name).ok)

    def test_an_output_dir_that_is_a_file_fails(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        path = os.path.join(tmp.name, "已经是个文件")
        with open(path, "w", encoding="utf-8") as f:
            f.write("x")
        check = doctor.check_output_dir(path)
        self.assertFalse(check.ok)
        self.assertIn("文件", check.detail)

    def test_an_output_dir_that_does_not_exist_yet_is_probed_at_its_parent(self):
        """还没建的输出目录是常态——转换时会自己建。

        所以探的是最近那个已经存在的上级，并且**不能顺手把它建出来**：
        路径写错了的时候，体检不该在盘上留下一个空目录。
        """
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        path = os.path.join(tmp.name, "还没建", "再一层")
        check = doctor.check_output_dir(path)
        self.assertTrue(check.ok, check.detail)
        self.assertIn(tmp.name, check.detail)
        self.assertFalse(os.path.exists(path))

    def test_an_unwritable_output_dir_reports_the_path_and_the_reason(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        with mock.patch.object(doctor, "_probe_writable",
                               side_effect=OSError("拒绝访问")):
            check = doctor.check_output_dir(tmp.name)
        self.assertFalse(check.ok)
        self.assertIn(tmp.name, check.detail)
        self.assertIn("拒绝访问", check.detail)

    def test_the_browser_paths_are_the_ones_aistudio_web_uses(self):
        """doctor 不能 import aistudio_web（那个模块带着 requests）。

        这两条路径是照抄的一份，抄错了体检就会去看一个跟转换无关的目录。
        """
        self.assertEqual(doctor.default_profile_dir(),
                         aistudio_web.default_profile_dir())
        self.assertEqual(doctor.default_credentials_path(),
                         aistudio_web.default_credentials_path())

    def test_a_writable_profile_dir_passes(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        check = doctor.check_profile_dir(tmp.name)
        self.assertTrue(check.ok, check.detail)

    def test_a_missing_profile_dir_is_probed_at_its_parent(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        path = os.path.join(tmp.name, "还没建", "browser-profile")
        check = doctor.check_profile_dir(path)
        self.assertTrue(check.ok, check.detail)
        self.assertIn(tmp.name, check.detail)
        self.assertFalse(os.path.exists(path))

    def test_a_profile_dir_that_is_a_file_fails(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        path = os.path.join(tmp.name, "已经是个文件")
        with open(path, "w", encoding="utf-8") as f:
            f.write("x")
        check = doctor.check_profile_dir(path)
        self.assertFalse(check.ok)
        self.assertIn(path, check.detail)

    def test_an_unwritable_profile_dir_reports_the_path_and_the_reason(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        with mock.patch.object(doctor, "_probe_writable",
                               side_effect=OSError("拒绝访问")):
            check = doctor.check_profile_dir(tmp.name)
        self.assertFalse(check.ok)
        self.assertIn(tmp.name, check.detail)
        self.assertIn("拒绝访问", check.detail)

    def test_missing_credentials_are_fine_and_explain_manual_login(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        check = doctor.check_credentials(os.path.join(tmp.name, "没有.json"))
        self.assertTrue(check.ok, check.detail)
        self.assertIn("手动登录", check.detail)

    def test_filled_credentials_pass(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        path = os.path.join(tmp.name, "credentials.json")
        with open(path, "w", encoding="utf-8") as f:
            json.dump({"username": "someone", "password": "secret"}, f)
        check = doctor.check_credentials(path)
        self.assertTrue(check.ok, check.detail)

    def test_broken_credentials_json_names_the_file_but_not_its_contents(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        path = os.path.join(tmp.name, "credentials.json")
        with open(path, "w", encoding="utf-8") as f:
            f.write('{"username": "secret-user", "password":')
        check = doctor.check_credentials(path)
        self.assertFalse(check.ok)
        self.assertIn(path, check.detail)
        self.assertNotIn("secret-user", check.detail)

    def test_credentials_with_only_one_field_fail(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        path = os.path.join(tmp.name, "credentials.json")
        with open(path, "w", encoding="utf-8") as f:
            json.dump({"username": "someone", "password": ""}, f)
        check = doctor.check_credentials(path)
        self.assertFalse(check.ok)
        self.assertIn(path, check.detail)

    def test_empty_credentials_count_as_not_filled_yet(self):
        """模板文件就是这样：两个字段都在，但都是空的。

        这跟没有凭据文件是一回事，转换那边会走手动登录，不该判成不通过。
        """
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        path = os.path.join(tmp.name, "credentials.json")
        with open(path, "w", encoding="utf-8") as f:
            json.dump({"username": "", "password": ""}, f)
        check = doctor.check_credentials(path)
        self.assertTrue(check.ok, check.detail)
        self.assertIn("手动登录", check.detail)

    def test_non_string_credentials_fail(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        path = os.path.join(tmp.name, "credentials.json")
        with open(path, "w", encoding="utf-8") as f:
            json.dump({"username": 1, "password": "secret"}, f)
        check = doctor.check_credentials(path)
        self.assertFalse(check.ok)
        self.assertIn(path, check.detail)


class TestDoctorSmokeCheck(unittest.TestCase):
    """最后那一项：真转一份内置样例，看盘上落下什么。"""

    def _runner(self, returncode=0, text="校验标记：DOCTOR-SAMPLE-8642\n",
                stdout="", stderr="", exc=None, write=True):
        """顶掉真子进程：按命令行里的 --output 落一份产物出来。"""
        def run(cmd, timeout):
            out_dir = cmd[cmd.index("--output") + 1]
            if write:
                target = os.path.join(out_dir, "doctor-sample")
                os.makedirs(target, exist_ok=True)
                with open(os.path.join(target, "doctor-sample.md"), "w",
                          encoding="utf-8") as f:
                    f.write(text)
            if exc is not None:
                raise exc
            return subprocess.CompletedProcess(cmd, returncode, stdout, stderr)
        return run

    def test_the_official_web_command_is_the_one_the_skill_documents(self):
        """残留的官网命令：入口已移除，这里只钉住这个函数当前的样子。"""
        cmd = doctor.smoke_command("official-web", "OUT")
        self.assertEqual(cmd[:1], ["uv"])
        for package in ("requests", "lxml", "tabulate", "playwright"):
            self.assertIn(package, cmd)
        self.assertNotIn("pypdf", cmd)
        self.assertEqual(cmd[cmd.index("--backend") + 1], "official-web")
        self.assertIn("--no-wait-login", cmd)
        self.assertEqual(cmd[cmd.index("--output") + 1], "OUT")
        self.assertTrue(cmd[cmd.index("python") + 1].endswith("convert.py"))

    def test_the_api_command_keeps_the_old_arguments(self):
        cmd = doctor.smoke_command("api", "OUT")
        self.assertEqual(cmd[:1], ["uv"])
        for package in ("requests", "lxml", "tabulate", "pypdf"):
            self.assertIn(package, cmd)
        self.assertNotIn("playwright", cmd)
        self.assertNotIn("--backend", cmd)
        self.assertNotIn("--no-wait-login", cmd)

    def test_the_web_smoke_allows_time_for_the_browser(self):
        seen = {}

        def run(cmd, timeout):
            seen["timeout"] = timeout
            return subprocess.CompletedProcess(cmd, 1, "", "没登录")

        doctor.check_smoke("official-web", runner=run)
        self.assertGreaterEqual(seen["timeout"], 600)

    def test_the_api_smoke_keeps_the_shorter_timeout(self):
        seen = {}

        def run(cmd, timeout):
            seen["timeout"] = timeout
            return subprocess.CompletedProcess(cmd, 1, "", "没 token")

        doctor.check_smoke("api", runner=run)
        self.assertEqual(seen["timeout"], doctor.SMOKE_TIMEOUT)

    def test_a_good_run_reports_how_long_it_took(self):
        check = doctor.check_smoke(runner=self._runner())
        self.assertTrue(check.ok, check.detail)
        self.assertIn("秒", check.detail)

    def test_the_artifact_decides_not_the_exit_code(self):
        """退出码是 0、盘上却什么都没有，照样算不过。

        体检要回答的是「能不能转出东西来」，不是「命令有没有报错」。
        """
        check = doctor.check_smoke(runner=self._runner(write=False))
        self.assertFalse(check.ok)

    def test_text_without_the_marker_is_a_failure(self):
        check = doctor.check_smoke(runner=self._runner(text="# 别的东西\n"))
        self.assertFalse(check.ok)
        self.assertIn(doctor.SAMPLE_MARKER, check.detail)

    def test_a_nonzero_exit_carries_the_service_words_through(self):
        """服务说什么就转述什么，别自己编解释。"""
        check = doctor.check_smoke(runner=self._runner(
            returncode=1, write=False,
            stdout="1 份失败：\n  x.pdf：服务拒了这次提交：HTTP 401  未授权\n"))
        self.assertFalse(check.ok)
        self.assertIn("服务拒了这次提交：HTTP 401", check.detail)

    def test_a_timeout_is_a_failure_not_a_hang(self):
        check = doctor.check_smoke(runner=self._runner(
            exc=subprocess.TimeoutExpired("uv", doctor.SMOKE_TIMEOUT)))
        self.assertFalse(check.ok)
        self.assertIn("超时", check.detail)
        self.assertIn("服务", check.fix)
        self.assertNotIn("浏览器", check.fix)

    def test_a_missing_sample_file_says_the_install_is_incomplete(self):
        # 只拷了 scripts/ 没拷 assets/：这不是环境问题，是装得不全
        with mock.patch.object(doctor, "SAMPLE_PDF",
                               os.path.join("没有", "这个文件.pdf")):
            check = doctor.check_smoke(runner=self._runner())
        self.assertFalse(check.ok)
        self.assertIn("样例", check.detail)


class TestDoctorArgs(unittest.TestCase):
    def test_backend_is_not_accepted(self):
        err = io.StringIO()
        with mock.patch.object(sys, "stderr", err), \
             self.assertRaises(SystemExit) as ctx:
            doctor.parse_args(["--backend", "api"])
        self.assertEqual(ctx.exception.code, 2)
        self.assertIn("--backend", err.getvalue())


class TestDoctorMain(unittest.TestCase):
    """整份报告与退出码。"""

    def setUp(self):
        out = io.StringIO()
        patcher = mock.patch("sys.stdout", out)
        patcher.start()
        self.addCleanup(patcher.stop)
        self.out = out

    def _patch(self, uv=True, credential=True, token=True, smoke=True):
        """把各项顶掉，返回按名字取用的 mock——已经 start，退出时自动停。"""
        results = {
            "check_uv": ("uv 在 PATH 上", uv, "找不到 uv。", "装一个 uv。"),
            "check_profile_dir": ("浏览器配置目录能写", credential,
                                  "配置目录写不进去。", "换一个目录。"),
            "check_credentials": ("凭据文件", credential,
                                  "凭据文件坏了。", "改一下文件。"),
            "check_token": ("token 环境变量在", token,
                            "环境里没有它。", "去 settings.json 里配。"),
            "check_smoke": ("真转一份内置 1 页 PDF", smoke,
                            "服务说不行。", ""),
        }
        mocks = {}
        for target, (name, ok, detail, fix) in results.items():
            patcher = mock.patch.object(
                doctor, target,
                return_value=doctor.Check(name, ok, "" if ok else detail, fix))
            mocks[target.removeprefix("check_")] = patcher.start()
            self.addCleanup(patcher.stop)
        return mocks

    def _run_main(self, argv, **flags):
        self._patch(**flags)
        return doctor.main(argv)

    def test_all_green_says_this_machine_can_convert(self):
        self.assertEqual(self._run_main([]), 0)
        text = self.out.getvalue()
        self.assertIn("能转", text)
        # 样例转出来的东西落在哪，是跑体检的人会问的第一件事
        self.assertIn("临时目录", text)

    def test_the_token_check_runs_and_the_browser_checks_do_not(self):
        mocks = self._patch()
        self.assertEqual(doctor.main([]), 0)
        self.assertEqual(mocks["token"].call_count, 1)
        self.assertEqual(mocks["profile_dir"].call_count, 0)
        self.assertEqual(mocks["credentials"].call_count, 0)

    def test_a_missing_token_stops_with_exit_2(self):
        mocks = self._patch(token=False)
        self.assertEqual(doctor.main([]), 2)
        self.assertEqual(mocks["token"].call_count, 1)
        self.assertIn("环境里没有它。", self.out.getvalue())

    def test_the_smoke_step_always_gets_the_api_backend(self):
        mocks = self._patch()
        doctor.main([])
        self.assertEqual(mocks["smoke"].call_args.args, ("api",))

    def test_anything_red_says_it_cannot_and_exits_2(self):
        self.assertEqual(self._run_main([], smoke=False), 2)
        self.assertIn("服务说不行。", self.out.getvalue())

    def test_a_local_failure_stops_before_the_smoke_step(self):
        """本地就没配好时不去花配额——这条钉的正是白花配额那件事。"""
        mocks = self._patch(token=False)
        self.assertEqual(doctor.main([]), 2)
        self.assertEqual(mocks["smoke"].call_count, 0)
        self.assertIn("没跑", self.out.getvalue())

    def test_every_local_check_runs_so_all_the_problems_show_at_once(self):
        """本机那几项一次全跑完：让人修一个跑一次太折腾。"""
        mocks = self._patch(uv=False, token=False)
        self.assertEqual(doctor.main([]), 2)
        self.assertEqual(mocks["uv"].call_count, 1)
        self.assertEqual(mocks["token"].call_count, 1)
        self.assertEqual(mocks["profile_dir"].call_count, 0)
        self.assertEqual(mocks["credentials"].call_count, 0)
        text = self.out.getvalue()
        self.assertIn("找不到 uv。", text)
        self.assertIn("环境里没有它。", text)

    def test_the_output_dir_is_probed_only_when_one_is_given(self):
        path = tempfile.TemporaryDirectory()
        self.addCleanup(path.cleanup)
        probe = mock.patch.object(doctor, "check_output_dir",
                                  return_value=doctor.Check("输出目录能写", True, ""))
        started = probe.start()
        self.addCleanup(probe.stop)
        self._run_main([])
        self.assertEqual(started.call_count, 0)
        self._run_main(["--output", path.name])
        self.assertEqual(started.call_count, 1)

    def test_an_empty_machine_gets_a_report_not_a_traceback(self):
        """在一台什么都没装的机器上跑：没有 uv，连 requests 都没有。

        这条同时钉两件事：doctor 只用标准库（`-S` 下 import requests 会直接
        炸出栈来），以及它把问题说成人话。PATH 指到一个不存在的目录，等于
        这台机器上没有 uv。
        """
        env = {k: v for k, v in os.environ.items() if k != doctor.TOKEN_ENV}
        env["PATH"] = os.path.join(tempfile.gettempdir(), "体检-这里没有-uv")
        env["PYTHONIOENCODING"] = "gbk"      # 本机管道上的默认编码

        def run(*argv):
            return subprocess.run(
                [sys.executable, "-S", os.path.abspath(doctor.__file__), *argv],
                capture_output=True, env=env, timeout=120)

        proc = run()
        text = proc.stdout.decode("utf-8")
        self.assertEqual(proc.returncode, 2,
                         text + proc.stderr.decode("utf-8", "replace"))
        self.assertIn("uv", text)
        self.assertIn(doctor.TOKEN_ENV, text)
        self.assertNotIn("浏览器配置目录", text)


class TestMain(unittest.TestCase):
    def test_an_environment_problem_becomes_exit_2(self):
        """缺依赖、目录里没有 PDF、缺 token 都走这条路。

        它们抛的都是带字符串的 SystemExit；main 负责把它印出来并回一个
        退出码 2，好让调用方分得清「用法/环境不对」和「有文件没转成」。
        """
        err = io.StringIO()
        # --output 得指向一个不存在的路径：parse_args 见它已经是个文件就会
        # 直接 SystemExit(2) 出来，那条断言根本轮不到。
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        out = os.path.join(tmp.name, "out")
        with mock.patch.object(convert, "check_dependencies",
                               side_effect=SystemExit("缺依赖：lxml")), \
             mock.patch("sys.stderr", err):
            self.assertEqual(convert.main(["--output", out, "a.pdf"]), 2)
        self.assertIn("缺依赖：lxml", err.getvalue())


if __name__ == "__main__":
    unittest.main()
