from enum import Enum

class TextType(Enum):
    TEXT = "text"
    BOLD = "bold"
    ITALIC = "italic"
    CODE = "code"
    LINK = "link"
    IMAGE = "image"

class TextNode:
    def __init__(self, text, text_type, url=None):
        self.text = text
        self.text_type = text_type
        self.url = url

    def __eq__(self, other):
        if not isinstance(other, TextNode):
            return NotImplemented
        return (self.text, self.text_type, self.url) == (other.text, other.text_type, other.url)

    def __repr__(self):
        return f"TextNode({self.text}, {self.text_type.value}, {self.url})"

from htmlnode import LeafNode
from urllib.parse import urlsplit

def check_url(url):
    if not isinstance(url, str) or not url or any(ch.isspace() or ord(ch) < 32 or ch == "\\" for ch in url):
        raise ValueError("Invalid URL")
    parsed = urlsplit(url)
    if parsed.scheme and parsed.scheme.lower() not in {"https", "http", "mailto"}:
        raise ValueError("Unsafe URL scheme")
    if url.startswith("//"):
        raise ValueError("Protocol-relative URL is not allowed")
    return url

def text_node_to_html_node(text_node: TextNode) -> LeafNode:
    tags = {TextType.TEXT: None, TextType.BOLD: "b", TextType.ITALIC: "i", TextType.CODE: "code"}
    kind = text_node.text_type
    if kind in tags:
        return LeafNode(tags[kind], text_node.text)
    if kind == TextType.LINK:
        return LeafNode("a", text_node.text, {"href": check_url(text_node.url)})
    if kind == TextType.IMAGE:
        return LeafNode("img", "", {"src": check_url(text_node.url), "alt": text_node.text})
    raise ValueError("Unsupported text type")
