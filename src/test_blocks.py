import unittest
from blocks import markdown_to_blocks

class BlockSplitTests(unittest.TestCase):
    def test_multiple(self):
        self.assertEqual(markdown_to_blocks("\n# Sky\n\n\nA line\nanother line\n \n- first\n- second\n"), ["# Sky","A line\nanother line","- first\n- second"])
    def test_empty(self):
        self.assertEqual(markdown_to_blocks("\n \n\n "), [])
    def test_whitespace(self):
        self.assertEqual(markdown_to_blocks("  hello  "), ["hello"])
    def test_fence_blank(self):
        md = "\x60\x60\x60\nalpha\n\nbeta\n\x60\x60\x60"
        self.assertEqual(markdown_to_blocks(md), [md])

from blocks import BlockType, block_to_block_type

class BlockTypeTests(unittest.TestCase):
    def test_types(self):
        for raw, kind in [
            ("# heading",BlockType.HEADING),("###### six",BlockType.HEADING),
            ("\x60\x60\x60\nliteral\n\x60\x60\x60",BlockType.CODE),
            (">a\n> b",BlockType.QUOTE),("- one\n- two",BlockType.UNORDERED_LIST),
            ("1. one\n2. two",BlockType.ORDERED_LIST),("ordinary",BlockType.PARAGRAPH)
        ]:
            with self.subTest(raw=raw):
                self.assertEqual(block_to_block_type(raw),kind)
    def test_invalid(self):
        for raw in ["", "####### seven", "#no space", "2. first", "1. first\n3. second", "- first\nordinary", ">quote\nordinary", "\x60\x60\x60not fence"]:
            with self.subTest(raw=raw):
                self.assertEqual(block_to_block_type(raw),BlockType.PARAGRAPH)

from blocks import markdown_to_html_node

class DocumentTests(unittest.TestCase):
    def test_document(self):
        md = "# Sky\n\nA **bright** day\nunder clouds.\n\n- one\n- _two_\n\n1. three\n2. four\n\n> Look\n> up"
        self.assertEqual(markdown_to_html_node(md).to_html(),"<div><h1>Sky</h1><p>A <b>bright</b> day under clouds.</p><ul><li>one</li><li><i>two</i></li></ul><ol><li>three</li><li>four</li></ol><blockquote>Look up</blockquote></div>")
    def test_code_preserved_and_escaped(self):
        md = "\x60\x60\x60\n<code> _literal_\n\nnext\n\x60\x60\x60"
        self.assertEqual(markdown_to_html_node(md).to_html(),"<div><pre><code>&lt;code&gt; _literal_\n\nnext\n</code></pre></div>")
    def test_image_and_link(self):
        self.assertEqual(markdown_to_html_node("![Star](/star.svg) [Map](/map)").to_html(),'<div><p><img src="/star.svg" alt="Star"> <a href="/map">Map</a></p></div>')
    def test_raw_markup_escaped(self):
        self.assertEqual(markdown_to_html_node("<script>alert(1)</script>").to_html(),"<div><p>&lt;script&gt;alert(1)&lt;/script&gt;</p></div>")
    def test_empty(self):
        self.assertEqual(markdown_to_html_node("").to_html(),"<div></div>")
