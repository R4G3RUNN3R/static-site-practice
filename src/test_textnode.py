import unittest
from textnode import TextNode, TextType

class TextNodeTests(unittest.TestCase):
    def test_equal_defaults(self):
        self.assertEqual(TextNode("cloud", TextType.TEXT), TextNode("cloud", TextType.TEXT, None))
    def test_type_differs(self):
        self.assertNotEqual(TextNode("cloud", TextType.TEXT), TextNode("cloud", TextType.BOLD))
    def test_url_differs(self):
        self.assertNotEqual(TextNode("anchor", TextType.LINK, "https://example.org"), TextNode("anchor", TextType.LINK, "https://example.com"))
    def test_text_differs(self):
        self.assertNotEqual(TextNode("red", TextType.TEXT), TextNode("blue", TextType.TEXT))
    def test_other_type(self):
        self.assertNotEqual(TextNode("word", TextType.TEXT), "word")
    def test_repr(self):
        self.assertEqual(repr(TextNode("word", TextType.ITALIC)), "TextNode(word, italic, None)")

from textnode import text_node_to_html_node

class ConversionTests(unittest.TestCase):
    def test_all_text_tags(self):
        for kind, tag in [(TextType.TEXT,None),(TextType.BOLD,"b"),(TextType.ITALIC,"i"),(TextType.CODE,"code")]:
            with self.subTest(kind=kind):
                converted = text_node_to_html_node(TextNode("signal",kind))
                self.assertEqual((converted.tag,converted.value),(tag,"signal"))
    def test_link(self):
        self.assertEqual(text_node_to_html_node(TextNode("Guide", TextType.LINK, "/guide")).to_html(), '<a href="/guide">Guide</a>')
    def test_image(self):
        self.assertEqual(text_node_to_html_node(TextNode("Sky", TextType.IMAGE, "/sky.png")).to_html(), '<img src="/sky.png" alt="Sky">')
    def test_unsafe_url(self):
        with self.assertRaises(ValueError):
            text_node_to_html_node(TextNode("bad", TextType.LINK, "javascript:alert(1)"))
    def test_unsupported(self):
        with self.assertRaises(ValueError):
            text_node_to_html_node(TextNode("bad", "random"))
