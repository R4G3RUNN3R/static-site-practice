import unittest
from inline import split_nodes_delimiter
from textnode import TextNode, TextType

class DelimiterTests(unittest.TestCase):
    def test_bold(self):
        self.assertEqual(split_nodes_delimiter([TextNode("a **b** c", TextType.TEXT)], "**", TextType.BOLD), [TextNode("a ",TextType.TEXT),TextNode("b",TextType.BOLD),TextNode(" c",TextType.TEXT)])
    def test_preserve_typed(self):
        code = TextNode("**literal**",TextType.CODE)
        self.assertEqual(split_nodes_delimiter([code],"**",TextType.BOLD),[code])
    def test_unclosed(self):
        with self.assertRaisesRegex(ValueError,"Unclosed"):
            split_nodes_delimiter([TextNode("a _b",TextType.TEXT)],"_",TextType.ITALIC)
    def test_two(self):
        self.assertEqual(split_nodes_delimiter([TextNode("`a` `b`",TextType.TEXT)],"`",TextType.CODE),[TextNode("a",TextType.CODE),TextNode(" ",TextType.TEXT),TextNode("b",TextType.CODE)])
    def test_empty(self):
        self.assertEqual(split_nodes_delimiter([],"_",TextType.ITALIC),[])

from inline import extract_markdown_images, extract_markdown_links

class ExtractionTests(unittest.TestCase):
    def test_separate_images(self):
        self.assertEqual(extract_markdown_images("![Cloud](/cloud.png) [Guide](/guide) ![](/star.svg)"), [("Cloud","/cloud.png"),("","/star.svg")])
    def test_separate_links(self):
        self.assertEqual(extract_markdown_links("![Cloud](/cloud.png) [Guide](/guide) [Home](/)"),[("Guide","/guide"),("Home","/")])
    def test_invalid(self):
        self.assertEqual(extract_markdown_links("[missing]("),[])
    def test_no_matches(self):
        self.assertEqual(extract_markdown_images("no images"),[])
    def test_multiple(self):
        self.assertEqual(extract_markdown_links("[a](https://example.org) [b](#section)"),[("a","https://example.org"),("b","#section")])

from inline import split_nodes_image, split_nodes_link

class LinkSplitTests(unittest.TestCase):
    def test_image_adjacent(self):
        self.assertEqual(split_nodes_image([TextNode("![a](/a)![b](/b)", TextType.TEXT)]), [TextNode("a",TextType.IMAGE,"/a"),TextNode("b",TextType.IMAGE,"/b")])
    def test_link_repeated(self):
        self.assertEqual(split_nodes_link([TextNode("[a](/a) and [a](/a)",TextType.TEXT)]), [TextNode("a",TextType.LINK,"/a"),TextNode(" and ",TextType.TEXT),TextNode("a",TextType.LINK,"/a")])
    def test_no_matching_kind(self):
        node=TextNode("![a](/a)",TextType.TEXT)
        self.assertEqual(split_nodes_link([node]),[node])
    def test_typed_node_kept(self):
        node=TextNode("[code](/a)",TextType.CODE)
        self.assertEqual(split_nodes_link([node]),[node])
    def test_boundaries_preserved(self):
        self.assertEqual(split_nodes_image([TextNode("a ![x](/x) z",TextType.TEXT)]),[TextNode("a ",TextType.TEXT),TextNode("x",TextType.IMAGE,"/x"),TextNode(" z",TextType.TEXT)])

from inline import text_to_textnodes

class CompositionTests(unittest.TestCase):
    def test_mixed(self):
        self.assertEqual(text_to_textnodes("a **bold** _italic_ `code` ![star](/star.svg) [map](/map)"), [TextNode("a ",TextType.TEXT),TextNode("bold",TextType.BOLD),TextNode(" ",TextType.TEXT),TextNode("italic",TextType.ITALIC),TextNode(" ",TextType.TEXT),TextNode("code",TextType.CODE),TextNode(" ",TextType.TEXT),TextNode("star",TextType.IMAGE,"/star.svg"),TextNode(" ",TextType.TEXT),TextNode("map",TextType.LINK,"/map")])
    def test_code_protected(self):
        self.assertEqual(text_to_textnodes("`**unclosed`"),[TextNode("**unclosed",TextType.CODE)])
    def test_urls_with_underscore(self):
        self.assertEqual(text_to_textnodes("[entry](/my_page)"),[TextNode("entry",TextType.LINK,"/my_page")])
    def test_no_markup(self):
        self.assertEqual(text_to_textnodes("plain"),[TextNode("plain",TextType.TEXT)])
    def test_empty(self):
        self.assertEqual(text_to_textnodes(""),[])
