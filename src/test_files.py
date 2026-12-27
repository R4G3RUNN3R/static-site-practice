import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from files import copy_static

class CopyTests(unittest.TestCase):
    def test_recursive_cleanup(self):
        with TemporaryDirectory() as d:
            source, dest=Path(d)/"src",Path(d)/"dst"
            (source/"nested").mkdir(parents=True)
            (source/"nested"/"file").write_bytes(b"example")
            dest.mkdir()
            (dest/"old").touch()
            copy_static(source,dest)
            self.assertFalse((dest/"old").exists())
            self.assertEqual((dest/"nested"/"file").read_bytes(),b"example")
    def test_overlap_rejected(self):
        with TemporaryDirectory() as d:
            with self.assertRaises(ValueError):
                copy_static(Path(d),Path(d)/"nested")
    def test_symlink_refused(self):
        with TemporaryDirectory() as d:
            root=Path(d)
            src=root/"src"
            src.mkdir()
            outside=root/"outside"
            outside.write_text("secret")
            (src/"link").symlink_to(outside)
            with self.assertRaises(ValueError):
                copy_static(src,root/"dst")
