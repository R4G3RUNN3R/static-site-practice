from pathlib import Path
from html import escape
import re

from blocks import markdown_to_blocks, block_to_block_type, BlockType, markdown_to_html_node

def extract_title(markdown):
    for block in markdown_to_blocks(markdown):
        if block_to_block_type(block) == BlockType.HEADING and block.startswith("# "):
            return block.splitlines()[0][2:].strip()
    raise ValueError("No level-one heading")

def validate_basepath(basepath):
    if not re.fullmatch(r"/(?:[A-Za-z0-9_-]+/)*", basepath):
        raise ValueError("Base path must be a safe relative directory, such as /site/")
    return basepath

def generate_page(from_path, template_path, dest_path, basepath="/"):
    basepath = validate_basepath(basepath)
    source, template_file, dest = map(Path,(from_path,template_path,dest_path))
    print(f"Generating {source.name} -> {dest.name}")
    markdown = source.read_text(encoding="utf-8")
    template = template_file.read_text(encoding="utf-8")
    title = escape(extract_title(markdown), quote=False)
    content = markdown_to_html_node(markdown).to_html()
    fields = {"Title": title, "Content": content}
    for key in fields:
        if "{{ " + key + " }}" not in template:
            raise ValueError(f"Missing template field: {key}")
    page = re.sub(r"\{\{ (Title|Content) \}\}", lambda m: fields[m.group(1)], template)
    # Rewrite only actual attribute syntax outside text; escaping ensures input markup cannot create attributes.
    page = re.sub(r'(<[^>]+?\s(?:href|src)=")/(?!/)', lambda m: m.group(1) + basepath, page)
    dest.parent.mkdir(parents=True,exist_ok=True)
    dest.write_text(page,encoding="utf-8")

def generate_pages_recursive(dir_path_content, template_path, dest_dir_path, basepath='/'):
    source, template, dest = map(Path,(dir_path_content,template_path,dest_dir_path))
    if source.is_symlink() or dest.is_symlink() or template.is_symlink():
        raise ValueError("Symlink refused")
    src_real,dst_real=source.resolve(),dest.resolve()
    if src_real==dst_real or src_real in dst_real.parents or dst_real in src_real.parents:
        raise ValueError("Overlapping content/output directory")
    for entry in sorted(source.iterdir()):
        if entry.is_symlink():
            raise ValueError(f"Symlink refused: {entry.name}")
        if entry.is_dir():
            generate_pages_recursive(entry,template,dest/entry.name,basepath)
        elif entry.is_file() and entry.suffix.lower()==".md":
            target=dest/entry.with_suffix(".html").name
            if target.exists() or target.is_symlink():
                raise ValueError(f"Output collision: {target.name}")
            generate_page(entry,template,target,basepath)
