from html import escape
import re

class HTMLNode:
    def __init__(self, tag=None, value=None, children=None, props=None):
        self.tag = tag
        self.value = value
        self.children = children
        self.props = props

    def to_html(self):
        raise NotImplementedError

    def props_to_html(self):
        attrs = []
        for key, value in (self.props or {}).items():
            if not re.fullmatch(r"[A-Za-z_:][A-Za-z0-9_.:-]*", key) or key.lower().startswith("on"):
                raise ValueError(f"Unsafe attribute: {key}")
            attrs.append(f' {key}="{escape(str(value), quote=True)}"')
        return "".join(attrs)

    def __repr__(self):
        return f"HTMLNode(tag={self.tag!r}, value={self.value!r}, children={self.children!r}, props={self.props!r})"

class LeafNode(HTMLNode):
    def __init__(self, tag, value, props=None):
        super().__init__(tag=tag, value=value, props=props)

    def to_html(self):
        if self.value is None:
            raise ValueError("Leaf needs text")
        body = escape(self.value, quote=False)
        if self.tag is None:
            return body
        if self.tag not in {"span", "div", "pre", "p", "b", "i", "code", "a", "img", "h1", "h2", "h3", "h4", "h5", "h6", "li", "blockquote"}:
            raise ValueError(f"Unsupported leaf tag: {self.tag}")
        if self.tag == "img":
            return f"<img{self.props_to_html()}>"
        return f"<{self.tag}{self.props_to_html()}>{body}</{self.tag}>"

    def __repr__(self):
        return f"LeafNode(tag={self.tag!r}, value={self.value!r}, props={self.props!r})"

class ParentNode(HTMLNode):
    def __init__(self, tag, children, props=None):
        super().__init__(tag=tag, children=children, props=props)

    def to_html(self):
        if not self.tag:
            raise ValueError("Parent needs tag")
        if not self.children:
            raise ValueError("Parent needs children")
        if self.tag not in {"div", "span", "p", "b", "i", "pre", "code", "blockquote", "ol", "ul", "li", "h1", "h2", "h3", "h4", "h5", "h6"}:
            raise ValueError(f"Unsupported parent tag: {self.tag}")
        body = "".join(child.to_html() for child in self.children)
        return f"<{self.tag}{self.props_to_html()}>{body}</{self.tag}>"
