import json
import os
import re
import shutil
import stat
import tarfile
import tempfile
import uuid
import zipfile
from pathlib import Path

MAX_FILE = 8 * 1024 * 1024
MAX_TREE = 64 * 1024 * 1024
MAX_FILES = 2000
NAME = re.compile(r"[A-Za-z0-9][A-Za-z0-9_-]{0,63}\Z")
SECRET = re.compile(r"(^\.|(^|[._-])(api[_-]?key|secret|credential|password|token|private[_-]?key)([._-]|$)|\.(pem|key|p12|pfx)$)", re.I)


def identifier(value):
    if not isinstance(value, str) or not NAME.fullmatch(value):
        raise ValueError("Virheellinen tunniste")
    return value


def atomic_json(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, tmp = tempfile.mkstemp(dir=path.parent)
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as f:
            json.dump(value, f, ensure_ascii=False, indent=2)
            f.flush()
            os.fsync(f.fileno())
        os.replace(tmp, path)
    finally:
        if os.path.exists(tmp):
            os.unlink(tmp)


def load(path):
    return json.loads(path.read_text(encoding="utf-8"))


def safe(root, name):
    if not isinstance(name, str) or not name or len(name) > 400 or "\\" in name or ":" in name or any(ord(c)<32 for c in name):
        raise ValueError("Virheellinen polku")
    parts = name.split("/")
    if any(p in ("", ".", "..") or SECRET.search(p) for p in parts):
        raise ValueError("Kielletty polku: " + name)
    root = root.resolve()
    out = root
    for part in parts:
        out = out / part
        if out.is_symlink():
            raise ValueError("Symbolinen linkki kielletty")
        if out.exists():
            s = out.stat()
            if not (stat.S_ISDIR(s.st_mode) or stat.S_ISREG(s.st_mode)):
                raise ValueError("Erikoistiedosto kielletty")
            if stat.S_ISREG(s.st_mode) and s.st_nlink != 1:
                raise ValueError("Kova linkki kielletty")
    return out


def checked_files(root):
    count = total = 0
    for parent, dirs, files in os.walk(root, followlinks=False):
        for d in dirs:
            safe(root, (Path(parent)/d).relative_to(root).as_posix())
            count += 1
            if count > MAX_FILES:
                raise ValueError("Liikaa tiedostoja/kansioita")
        for f in files:
            p = safe(root, (Path(parent)/f).relative_to(root).as_posix())
            count += 1
            size = p.stat().st_size
            total += size
            if count > MAX_FILES or size > MAX_FILE or total > MAX_TREE:
                raise ValueError("Projektin kokoraja ylitetty")
            yield p


def check_tree(root):
    list(checked_files(root))


def put(root, path, data):
    if len(data) > MAX_FILE:
        raise ValueError("Tiedosto liian suuri")
    dest = safe(root, path)
    dest.parent.mkdir(parents=True, exist_ok=True)
    if dest.exists() and not dest.is_file():
        raise ValueError("Kohde ei ole tiedosto")
    dest.write_bytes(data)
    check_tree(root)


def extract(root, archive, dest):
    src = safe(root, archive)
    target = safe(root, dest)
    if target.exists():
        raise ValueError("Purkukansion tulee olla uusi")
    target.mkdir(parents=True)
    total = count = 0

    def member(name, size, directory, reader):
        nonlocal total, count
        count += 1
        total += size
        if count > MAX_FILES or size > MAX_FILE or total > MAX_TREE or size < 0:
            raise ValueError("Arkiston kokoraja")
        p = safe(target, name.rstrip("/"))
        if directory:
            p.mkdir(exist_ok=True, parents=True)
        else:
            if p.exists():
                raise ValueError("Arkistossa päällekkäinen tiedosto")
            with reader() as f:
                data = f.read(MAX_FILE+1)
            if len(data) != size:
                raise ValueError("Virheellinen arkiston jäsen")
            put(target, name, data)

    if zipfile.is_zipfile(src):
        with zipfile.ZipFile(src) as z:
            for i in z.infolist():
                mode = i.external_attr >> 16
                kind = stat.S_IFMT(mode)
                if kind not in (0, stat.S_IFREG, stat.S_IFDIR):
                    raise ValueError("Arkiston linkki/erikoistiedosto")
                member(i.filename, i.file_size, i.is_dir(), lambda: z.open(i))
    else:
        with tarfile.open(src, "r:*") as t:
            for i in t:
                if not (i.isdir() or i.isfile()):
                    raise ValueError("Arkiston linkki/erikoistiedosto")
                member(i.name, i.size, i.isdir(), lambda: t.extractfile(i))
    check_tree(root)


class Project:
    def __init__(self, base, name):
        self.home = base / "projects" / identifier(name)
        self.revisions = self.home / "revisions"
        self.revisions.mkdir(parents=True, exist_ok=True)
        self.pointer = self.home / "current.json"
        if not self.pointer.exists():
            self.commit(self.stage(empty=True), "Alustettu")

    def current(self):
        rev = identifier(load(self.pointer)["revision"])
        p = self.revisions / rev
        if not p.is_dir() or p.is_symlink():
            raise ValueError("Vioittunut versio")
        return p

    def stage(self, empty=False):
        p = Path(tempfile.mkdtemp(prefix="stage-", dir=self.home))
        if not empty:
            check_tree(self.current())
            shutil.copytree(self.current(), p, dirs_exist_ok=True)
        return p

    def commit(self, stage, note):
        check_tree(stage)
        rev = uuid.uuid4().hex
        os.rename(stage, self.revisions / rev)
        atomic_json(self.pointer, {"revision": rev, "note": note})
        return rev

    def restore(self, rev):
        p = self.revisions / identifier(rev)
        if not p.is_dir() or p.is_symlink():
            raise ValueError("Versiota ei löydy")
        check_tree(p)
        atomic_json(self.pointer, {"revision": rev, "note": "Palautettu"})

    def context(self, limit):
        result = []
        used = 0
        for p in sorted(checked_files(self.current())):
            name = p.relative_to(self.current()).as_posix()
            line = f"FILE {name} ({p.stat().st_size} B)"
            # Send only small UTF-8 files; larger files can be read explicitly.
            if p.stat().st_size <= 12000:
                try:
                    line += "\n" + p.read_text(encoding="utf-8")
                except UnicodeError:
                    pass
            if used + len(line) > limit:
                result.append("[Kontekstiraja saavutettu]")
                break
            result.append(line)
            used += len(line)
        return "\n\n".join(result)
