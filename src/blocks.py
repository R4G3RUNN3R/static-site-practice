def markdown_to_blocks(markdown):
    blocks, pending = [], []
    in_code = False
    for line in markdown.splitlines():
        if line.startswith("\x60\x60\x60"):
            in_code = not in_code
        if not line.strip() and not in_code:
            if pending:
                blocks.append("\n".join(pending).strip())
                pending = []
        else:
            pending.append(line)
    if pending:
        blocks.append("\n".join(pending).strip())
    return [block for block in blocks if block]

from enum import Enum
import re

class BlockType(Enum):
    PARAGRAPH = "paragraph"
    HEADING = "heading"
    CODE = "code"
    QUOTE = "quote"
    UNORDERED_LIST = "unordered_list"
    ORDERED_LIST = "ordered_list"

def block_to_block_type(block):
    lines = block.splitlines()
    if not lines:
        return BlockType.PARAGRAPH
    if re.match(r"^#{1,6} ", block):
        return BlockType.HEADING
    if len(lines) >= 2 and lines[0] == lines[-1] == "\x60\x60\x60":
        return BlockType.CODE
    if all(line.startswith(">") for line in lines):
        return BlockType.QUOTE
    if all(line.startswith("- ") for line in lines):
        return BlockType.UNORDERED_LIST
    if all(line.startswith(f"{i}. ") for i,line in enumerate(lines,1)):
        return BlockType.ORDERED_LIST
    return BlockType.PARAGRAPH

from htmlnode import ParentNode, LeafNode
from inline import text_to_textnodes
from textnode import text_node_to_html_node

def text_to_children(text):
    return [text_node_to_html_node(node) for node in text_to_textnodes(text)] or [LeafNode(None, "")]

def _block_to_html(block):
    kind = block_to_block_type(block)
    if kind == BlockType.HEADING:
        prefix, text = block.split(" ",1)
        return ParentNode(f"h{len(prefix)}", text_to_children(text))
    if kind == BlockType.CODE:
        value = "\n".join(block.splitlines()[1:-1]) + "\n"
        return ParentNode("pre",[LeafNode("code",value)])
    if kind == BlockType.QUOTE:
        value = " ".join(line[1:].strip() for line in block.splitlines())
        return ParentNode("blockquote",text_to_children(value))
    if kind in {BlockType.UNORDERED_LIST, BlockType.ORDERED_LIST}:
        tag = "ul" if kind == BlockType.UNORDERED_LIST else "ol"
        items = [ParentNode("li", text_to_children(line.split(" ",1)[1])) for line in block.splitlines()]
        return ParentNode(tag, items)
    return ParentNode("p",text_to_children(" ".join(line.strip() for line in block.splitlines())))

def markdown_to_html_node(markdown):
    return ParentNode("div", [_block_to_html(block) for block in markdown_to_blocks(markdown)] or [LeafNode(None,"")])
