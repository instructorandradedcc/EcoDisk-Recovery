"""Read-only inspection and non-overwriting verified backup."""
import hashlib
import os
import stat
from pathlib import Path

def is_link(st):
    return stat.S_ISLNK(st.st_mode) or bool(
        getattr(st, "st_file_attributes", 0) & 0x400)

def root_path(path):
    path = Path(path).absolute()
    for part in (path, *path.parents):
        if is_link(part.lstat()):
            raise ValueError(f"Link or reparse point: {part}")
    if not path.is_dir():
        raise ValueError("Source must be a directory")
    return path.resolve(strict=True)

def walk(root, errors, skipped):
    stack = [root]
    while stack:
        directory = stack.pop()
        try:
            with os.scandir(directory) as entries:
                for entry in entries:
                    path = Path(entry.path)
                    try:
                        st = entry.stat(follow_symlinks=False)
                        if is_link(st):
                            skipped.append(str(path.relative_to(root)))
                        elif stat.S_ISDIR(st.st_mode):
                            stack.append(path)
                        elif stat.S_ISREG(st.st_mode):
                            yield path, st
                    except OSError as e:
                        errors.append(str(e))
        except OSError as e:
            errors.append(str(e))

def digest(path):
    before = path.lstat()
    if is_link(before) or not stat.S_ISREG(before.st_mode):
        raise ValueError("Not a regular file")
    h = hashlib.sha256()
    with path.open("rb") as f:
        for block in iter(lambda: f.read(1024 * 1024), b""):
            h.update(block)
    after = path.lstat()
    if (before.st_size, before.st_mtime_ns, before.st_ino) != (
        after.st_size, after.st_mtime_ns, after.st_ino):
        raise ValueError("File changed during hashing")
    return h.hexdigest()

def inventory(source):
    root = root_path(source)
    errors, skipped = [], []
    files = [{"path": str(p.relative_to(root)), "bytes": st.st_size}
             for p, st in walk(root, errors, skipped)]
    return {"files": files, "bytes": sum(x["bytes"] for x in files),
            "skipped": skipped, "errors": errors}

def duplicates(source):
    root = root_path(source)
    errors, skipped, sizes, groups = [], [], {}, {}
    for p, st in walk(root, errors, skipped):
        sizes.setdefault(st.st_size, []).append(p)
    for size, paths in sizes.items():
        if len(paths) < 2:
            continue
        for p in paths:
            try:
                groups.setdefault((size, digest(p)), []).append(
                    str(p.relative_to(root)))
            except (OSError, ValueError) as e:
                errors.append(f"{p}: {e}")
    return {"groups": [{"bytes_each": size, "sha256": h, "paths": paths}
                       for (size, h), paths in groups.items() if len(paths) > 1],
            "skipped": skipped, "errors": errors,
            "note": "Candidates only; hard links may share physical storage."}

def backup(source, destination):
    root = root_path(source)
    dest = Path(destination).absolute()
    parent = root_path(dest.parent)
    dest = parent / dest.name
    if dest == root or root in dest.parents or dest in root.parents:
        raise ValueError("Source and destination must be separate")
    dest.mkdir(exist_ok=False)
    errors, skipped, verified = [], [], []
    for p, st in walk(root, errors, skipped):
        relative = p.relative_to(root)
        target = dest / relative
        try:
            expected = digest(p)
            target.parent.mkdir(parents=True, exist_ok=True)
            with p.open("rb") as src, target.open("xb") as dst:
                for block in iter(lambda: src.read(1024 * 1024), b""):
                    dst.write(block)
            if digest(target) != expected or digest(p) != expected:
                raise ValueError("Verification failed; inspect destination")
            verified.append({"path": str(relative), "sha256": expected,
                             "bytes": st.st_size})
        except (OSError, ValueError) as e:
            errors.append(f"{relative}: {e}")
    return {"verified": verified, "skipped": skipped, "errors": errors,
            "note": "Incomplete copies remain for inspection; no automatic deletion."}
