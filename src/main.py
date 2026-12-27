import sys
from pathlib import Path
from tempfile import TemporaryDirectory
from files import copy_static
from page import generate_pages_recursive, validate_basepath
from shutil import rmtree

ROOT = Path(__file__).resolve().parent.parent

def main():
    basepath = validate_basepath(sys.argv[1] if len(sys.argv)>1 else "/")
    destination = ROOT / "docs"
    if destination.is_symlink():
        raise ValueError("Symlink destination refused")
    # Build in an isolated sibling staging location; preserve previous output if parsing fails.
    with TemporaryDirectory(prefix=".build-", dir=ROOT) as scratch:
        stage = Path(scratch)/"site"
        copy_static(ROOT/"static",stage)
        generate_pages_recursive(ROOT/"content", ROOT/"template.html", stage,basepath)
        (stage/".nojekyll").touch()
        backup = Path(scratch)/"previous"
        if destination.exists():
            destination.rename(backup)
        try:
            stage.rename(destination)
        except Exception:
            if backup.exists():
                backup.rename(destination)
            raise

if __name__ == "__main__":
    main()
