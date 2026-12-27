from textnode import TextNode, TextType

def split_nodes_delimiter(old_nodes: list[TextNode], delimiter: str, text_type: TextType) -> list[TextNode]:
    if not delimiter:
        raise ValueError("Empty delimiter")
    result = []
    for node in old_nodes:
        if node.text_type != TextType.TEXT:
            result.append(node)
            continue
        pieces = node.text.split(delimiter)
        if len(pieces) % 2 == 0:
            raise ValueError(f"Unclosed delimiter {delimiter!r}")
        result.extend(TextNode(piece, text_type if i % 2 else TextType.TEXT) for i,piece in enumerate(pieces) if piece)
    return result

import re

IMAGE_PATTERN = re.compile(r"!\[([^\[\]\n]*)\]\(([^()\s]+)\)")
LINK_PATTERN = re.compile(r"(?<!!)\[([^\[\]\n]*)\]\(([^()\s]+)\)")

def extract_markdown_images(text):
    return IMAGE_PATTERN.findall(text)

def extract_markdown_links(text):
    return LINK_PATTERN.findall(text)

def _split_linklike(old_nodes, pattern, kind):
    result = []
    for node in old_nodes:
        if node.text_type != TextType.TEXT:
            result.append(node)
            continue
        cursor = 0
        for match in pattern.finditer(node.text):
            if match.start() > cursor:
                result.append(TextNode(node.text[cursor:match.start()], TextType.TEXT))
            result.append(TextNode(match.group(1),kind,match.group(2)))
            cursor = match.end()
        if cursor < len(node.text):
            result.append(TextNode(node.text[cursor:],TextType.TEXT))
    return result

def split_nodes_image(old_nodes: list[TextNode]) -> list[TextNode]:
    return _split_linklike(old_nodes, IMAGE_PATTERN, TextType.IMAGE)

def split_nodes_link(old_nodes: list[TextNode]) -> list[TextNode]:
    return _split_linklike(old_nodes, LINK_PATTERN, TextType.LINK)

def text_to_textnodes(text):
    nodes = split_nodes_delimiter([TextNode(text, TextType.TEXT)], "`", TextType.CODE)
    nodes = split_nodes_image(nodes)
    nodes = split_nodes_link(nodes)
    nodes = split_nodes_delimiter(nodes, "**", TextType.BOLD)
    return split_nodes_delimiter(nodes, "_", TextType.ITALIC)
