from pathlib import Path
from shutil import copy2, rmtree

def _copy_contents(source, destination):
    for path in sorted(source.iterdir()):
        if path.is_symlink():
            raise ValueError(f"Symlinks are not supported: {path}")
        target = destination / path.name
        if path.is_dir():
            target.mkdir()
            _copy_contents(path,target)
        elif path.is_file():
            copy2(path,target)
            print(f"Copied {path.name}")
        else:
            raise ValueError("Unsupported filesystem entry")

def copy_static(source, destination):
    source, destination = Path(source), Path(destination)
    if source.is_symlink() or destination.is_symlink():
        raise ValueError("Symlink root refused")
    src, dst = source.resolve(), destination.resolve()
    if not src.is_dir() or src == dst or src in dst.parents or dst in src.parents:
        raise ValueError("Unsafe copy roots")
    if destination.exists():
        if not destination.is_dir():
            raise ValueError("Destination must be a directory")
        rmtree(destination)
    destination.mkdir(parents=True)
    _copy_contents(source,destination)
