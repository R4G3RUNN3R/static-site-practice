import unittest
from htmlnode import HTMLNode

class HTMLNodeTests(unittest.TestCase):
    def test_no_props(self):
        self.assertEqual(HTMLNode().props_to_html(), "")
    def test_links(self):
        self.assertEqual(HTMLNode(props={"href": "/guide", "target": "_blank"}).props_to_html(), ' href="/guide" target="_blank"')
    def test_escape_quotes(self):
        self.assertEqual(HTMLNode(props={"title": 'a "quote" & text'}).props_to_html(), ' title="a &quot;quote&quot; &amp; text"')
    def test_invalid_key(self):
        with self.assertRaises(ValueError):
            HTMLNode(props={"bad key": "x"}).props_to_html()
    def test_abstract_render(self):
        with self.assertRaises(NotImplementedError):
            HTMLNode().to_html()

from htmlnode import LeafNode

class LeafNodeTests(unittest.TestCase):
    def test_paragraph(self):
        self.assertEqual(LeafNode("p", "Hello").to_html(), "<p>Hello</p>")
    def test_missing_text(self):
        with self.assertRaises(ValueError):
            LeafNode("p", None).to_html()
    def test_plain_escaped(self):
        self.assertEqual(LeafNode(None, "<script>").to_html(), "&lt;script&gt;")
    def test_anchor(self):
        self.assertEqual(LeafNode("a", "Guide", {"href": "/guide"}).to_html(), '<a href="/guide">Guide</a>')
    def test_empty(self):
        self.assertEqual(LeafNode("p", "").to_html(), "<p></p>")

from htmlnode import ParentNode

class ParentNodeTests(unittest.TestCase):
    def test_nested(self):
        node = ParentNode("div", [ParentNode("p", [LeafNode("b", "Bright"), LeafNode(None, " sky")])])
        self.assertEqual(node.to_html(), "<div><p><b>Bright</b> sky</p></div>")
    def test_missing_tag(self):
        with self.assertRaisesRegex(ValueError, "tag"):
            ParentNode(None, [LeafNode(None, "x")]).to_html()
    def test_missing_children(self):
        with self.assertRaisesRegex(ValueError, "children"):
            ParentNode("div", None).to_html()
    def test_empty_children(self):
        with self.assertRaisesRegex(ValueError, "children"):
            ParentNode("div", []).to_html()
    def test_multiple_and_props(self):
        node = ParentNode("div", [LeafNode("span", "a"), LeafNode("span", "b")], {"class": "group"})
        self.assertEqual(node.to_html(), '<div class="group"><span>a</span><span>b</span></div>')
