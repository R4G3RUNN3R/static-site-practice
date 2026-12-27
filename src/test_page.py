import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from page import extract_title, generate_page

class TitleTests(unittest.TestCase):
    def test_title(self):
        self.assertEqual(extract_title("## Ignore\n\n# Actual "), "Actual")
    def test_missing(self):
        with self.assertRaises(ValueError):
            extract_title("## No title")
    def test_code_not_title(self):
        with self.assertRaises(ValueError):
            extract_title("\x60\x60\x60\n# Not real\n\x60\x60\x60")
    def test_template(self):
        with TemporaryDirectory() as d:
            root=Path(d)
            source=root/"source.md"
            template=root/"template"
            destination=root/"sub"/"index.html"
            source.write_text("# <Unsafe>\n\nA **bold** {{ Content }}")
            template.write_text("<title>{{ Title }}</title>{{ Content }}")
            generate_page(source,template,destination)
            self.assertEqual(destination.read_text(),"<title>&lt;Unsafe&gt;</title><div><h1>&lt;Unsafe&gt;</h1><p>A <b>bold</b> {{ Content }}</p></div>")

from page import generate_pages_recursive

class RecursivePageTests(unittest.TestCase):
    def test_nested(self):
        with TemporaryDirectory() as d:
            root=Path(d)
            src=root/"content"
            (src/"sub").mkdir(parents=True)
            (src/"index.md").write_text("# Root")
            (src/"sub"/"index.md").write_text("# Child")
            (src/"sub"/"skip.txt").touch()
            template=root/"template"
            template.write_text("<title>{{ Title }}</title>{{ Content }}")
            dest=root/"generated"
            generate_pages_recursive(src,template,dest)
            self.assertTrue((dest/"index.html").exists())
            self.assertIn("<h1>Child</h1>",(dest/"sub"/"index.html").read_text())
            self.assertFalse((dest/"sub"/"skip.txt").exists())
    def test_collision(self):
        with TemporaryDirectory() as d:
            root=Path(d)
            src,dest=root/"content",root/"dest"
            src.mkdir()
            dest.mkdir()
            (src/"index.md").write_text("# Root")
            (dest/"index.html").write_text("preexisting")
            template=root/"template"
            template.touch()
            with self.assertRaisesRegex(ValueError,"collision"):
                generate_pages_recursive(src,template,dest)

class BasepathTests(unittest.TestCase):
    def test_local_paths_only(self):
        with TemporaryDirectory() as d:
            root=Path(d)
            source=root/"source.md"
            template=root/"template"
            target=root/"out.html"
            source.write_text("# Title\n\n[Local](/local) [External](https://example.org) ![Image](/img.svg)\n\nText href=\"/not-a-link\"")
            template.write_text('<title>{{ Title }}</title><link href="/index.css">{{ Content }}')
            generate_page(source,template,target,"/practice/")
            output=target.read_text()
            self.assertIn('href="/practice/local"',output)
            self.assertIn('href="https://example.org"',output)
            self.assertIn('src="/practice/img.svg"',output)
            self.assertIn('href="/practice/index.css"',output)
            self.assertIn('href="/not-a-link"',output)
    def test_invalid_prefix(self):
        from page import validate_basepath
        for value in ["https://example.org/", "//example.org/", "/../", "/x", '/"script"/']:
            with self.subTest(value=value), self.assertRaises(ValueError):
                validate_basepath(value)
