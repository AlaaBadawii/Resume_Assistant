"""Fingerprint an explicit reviewed delta from baseline, without writing Git objects."""

import argparse
import hashlib
import json
import os
from pathlib import Path
import stat
import subprocess


def git(*args):
    return subprocess.check_output(["git", "--no-optional-locks", *args])


def entry(path, source):
    if source == "worktree":
        # Never read through a symlinked ancestor.
        if any(parent.is_symlink() for parent in path.parents):
            raise ValueError("symlinked parent")
        try:
            mode = path.lstat().st_mode
        except FileNotFoundError:
            return None
        if stat.S_ISLNK(mode):
            data, kind = os.fsencode(os.readlink(path)), "120000"
        elif stat.S_ISREG(mode):
            data = path.read_bytes()
            kind = "100755" if mode & stat.S_IXUSR else "100644"
        else:
            raise ValueError("unsupported file type")
    else:
        rows = (git("ls-files", "--stage", "-z", "--", str(path))
                if source == "index" else git("ls-tree", "-z", "HEAD", "--", str(path)))
        if not rows:
            return None
        if rows.count(b"\0") != 1:
            raise ValueError("ambiguous entry")
        meta, name = rows[:-1].split(b"\t", 1)
        kind, middle, last = meta.decode().split()
        if name != os.fsencode(path) or kind not in {"100644", "100755", "120000"}:
            raise ValueError("unsupported entry")
        if source == "index" and last != "0":
            raise ValueError("unmerged entry")
        data = git("cat-file", "blob", middle if source == "index" else last)
    return [kind, hashlib.sha256(data).hexdigest()]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", choices=["worktree", "index", "commit"])
    parser.add_argument("baseline")
    parser.add_argument("paths", nargs="+")
    args = parser.parse_args()
    os.environ["GIT_LITERAL_PATHSPECS"] = "1"
    if git("rev-parse", "--show-prefix").strip():
        parser.error("run at the repository root")
    baseline = git("rev-parse", "--verify", args.baseline + "^{commit}").decode().strip()
    records = []
    for name in sorted(set(args.paths)):
        path = Path(name)
        if path.is_absolute() or str(path) != name or ".." in path.parts or ".git" in path.parts or name == ".":
            parser.error("expected canonical repository-relative file paths")
        records.append([name, entry(path, args.source)])
    payload = json.dumps([baseline, records], ensure_ascii=True, separators=(",", ":"))
    print(hashlib.sha256(payload.encode("ascii")).hexdigest())


if __name__ == "__main__":
    main()
