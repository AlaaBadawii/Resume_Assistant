"""Local recovery v2. Linux, private quiescent storage, single writer."""
import ctypes
from contextlib import contextmanager, ExitStack, nullcontext
import hashlib, json, os, re, stat, subprocess, sys, uuid
from pathlib import Path

BASE = None
MISSION = None
def sha(data):
    return hashlib.sha256(data).hexdigest()

def check(ok):
    if not ok:
        raise ValueError("checkpoint verification failed")

def scan(root, allowed):
    check(root.is_dir() and not root.is_symlink())
    result = {}
    for f in sorted(root.rglob("*")):
        p = f.relative_to(root).as_posix()
        check(not f.is_symlink())
        if f.is_dir():
            continue
        check(p in allowed and f.is_file() and f.stat().st_nlink == 1)
        data = f.read_bytes()
        result[p] = [stat.S_IMODE(f.stat().st_mode), len(data), sha(data)]
    return result

def diff(old, new):
    # Fixed relative labels keep regenerated patches byte stable.
    args = ["git", "--no-pager", "diff", "--no-index", "--binary",
            "--no-ext-diff", "--no-textconv", "--no-renames", "--", "old", "new"]
    import tempfile
    with tempfile.TemporaryDirectory() as tmp:
        import shutil
        shutil.copytree(old, Path(tmp)/"old")
        shutil.copytree(new, Path(tmp)/"new")
        result = subprocess.run(args, cwd=tmp, stdout=subprocess.PIPE)
        check(result.returncode in (0, 1))
        return result.stdout

def transfer(src, dst, files, freeze=False):
    dst.mkdir()
    for p, (mode, length, digest) in files.items():
        f = dst/p
        f.parent.mkdir(parents=True, exist_ok=True)
        data = (src/p).read_bytes()
        check(sha(data)==digest)
        f.write_bytes(data)
        f.chmod(mode & ~0o222 if freeze else mode)

def audit(folder, allowed, base, prev, expected):
    check(not folder.is_symlink())
    names = {"manifest.json", "incremental.patch", "cumulative.patch"}
    check(set(os.listdir(folder)) == names | {"tree"})
    for name in names:
        item = folder / name
        check(not item.is_symlink() and item.is_file() and item.stat().st_nlink == 1)
    raw = (folder/"manifest.json").read_bytes()
    check(sha(raw)==expected)
    m = json.loads(raw)
    check(m["mission"]==MISSION and m["commit"]==BASE and m["charter"]==1)
    check(m["baseline"]==(base[1] if base else BASE))
    check(m["previous"]==(prev[1] if prev else None))
    check(m["feature"] == folder.name or folder.name.startswith(".partial-"))
    files = m["files"]
    check(scan(folder/"tree", allowed)=={p:[v[0]&~0o222,*v[1:]] for p,v in files.items()})
    for label, ref in (("incremental",prev),("cumulative",base)):
        old = ref[0] if ref else folder
        data = (folder/(label+".patch")).read_bytes()
        check(sha(data)==m[label] and data==diff(old/"tree",folder/"tree"))
        check(m[label+"_deleted"]==sorted(set(scan(old/"tree",allowed))-files.keys()))
    return files

def chain(root, allowed, pins):
    check(root.resolve() == root.absolute() and root.is_dir())
    base = prev = None
    for name, digest in pins:
        check(re.fullmatch("[a-z0-9-]+",name))
        folder = root/name
        files = audit(folder, allowed, base, prev, digest)
        prev = (folder,digest)
        base = base or prev
    return base,prev

def _capture(root, work, allowed, pins, name):
    base,prev = chain(root,allowed,pins)
    check(re.fullmatch("[a-z0-9-]+",name) and not (root/name).exists())
    folder = root/(".partial-"+uuid.uuid4().hex)
    folder.mkdir()
    files = scan(work,allowed)
    transfer(work,folder/"tree",files,True)
    m = dict(mission=MISSION,feature=name,charter=1,commit=BASE,files=files,
             baseline=base[1] if base else BASE,previous=prev[1] if prev else None)
    for label,ref in (("incremental",prev),("cumulative",base)):
        old = ref[0] if ref else folder
        data = diff(old/"tree",folder/"tree")
        (folder/(label+".patch")).write_bytes(data)
        m[label] = sha(data)
        m[label+"_deleted"] = sorted(set(scan(old/"tree",allowed))-files.keys())
    raw = json.dumps(m,sort_keys=True,indent=2).encode()
    (folder/"manifest.json").write_bytes(raw)
    digest = sha(raw)
    check(audit(folder,allowed,base,prev,digest)==scan(work,allowed))
    for f in folder.rglob("*"):
        if f.is_dir():
            f.chmod(0o500)
        elif f.parent==folder:
            f.chmod(0o400)
    folder.chmod(0o500)
    rename_new(folder, root/name)
    return digest

DIR = os.O_DIRECTORY | os.O_NOFOLLOW | os.O_RDONLY


def rename_new(src, dst, parent=None):
    """Linux renameat2 with RENAME_NOREPLACE. No unsafe fallback."""
    fd = -100 if parent is None else parent  # AT_FDCWD
    rename = ctypes.CDLL(None, use_errno=True).renameat2
    if rename(fd, os.fsencode(src), fd, os.fsencode(dst), 1):
        err = ctypes.get_errno()
        raise OSError(err, os.strerror(err), dst)


@contextmanager
def directory(parts, start=None, create=False):
    """Never reopen a resolved pathname for a write."""
    with ExitStack() as stack:
        fd = start
        for part in parts:
            if create:
                try:
                    os.mkdir(part, 0o700, dir_fd=fd)
                except FileExistsError:
                    pass
            fd = os.open(part, DIR, dir_fd=fd)
            stack.callback(os.close, fd)
        yield fd


def same(fd, name, parent=None):
    check(os.path.samestat(os.fstat(fd), os.stat(
        name, dir_fd=parent, follow_symlinks=False)))


def write_tree(src, files, stage, validate):
    for name, (mode, length, digest) in files.items():
        validate()
        path = Path(name)
        check(path.parts and not path.is_absolute() and '..' not in path.parts)
        data = (src / path).read_bytes()
        check(len(data) == length and sha(data) == digest)
        with directory(path.parts[:-1], stage, True) as folder:
            validate()
            with directory(path.parts[:-1], stage) as current:
                same(folder, '.', current)
            fd = os.open(path.name, os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW |
                         os.O_WRONLY, 0o600, dir_fd=folder)
            with os.fdopen(fd, 'wb') as out:
                validate()
                same(out.fileno(), path.name, folder)
                out.write(data)
                out.flush()
                os.fchmod(out.fileno(), mode)


def restore(root, allowed, pins, dst):
    _, (folder, digest) = chain(root, allowed, pins)
    raw = (folder / 'manifest.json').read_bytes()
    check(sha(raw) == digest)
    files = json.loads(raw)['files']
    check('..' not in dst.parts and dst.name)
    dst = dst.absolute()
    with directory(dst.parent.parts) as parent:
        info = os.fstat(parent)
        check(info.st_uid in (0, os.geteuid()))
        check(not info.st_mode & 0o022 or info.st_mode & stat.S_ISVTX)
        try:
            os.stat(dst.name, dir_fd=parent, follow_symlinks=False)
        except FileNotFoundError:
            pass
        else:
            raise FileExistsError(dst)
        name = '.restore-' + uuid.uuid4().hex
        os.mkdir(name, 0o700, dir_fd=parent)
        with directory([name], parent) as stage:
            def validate():
                with directory(dst.parent.parts) as current:
                    same(parent, '.', current)
                    same(stage, name, current)

            validate()
            write_tree(folder / 'tree', files, stage, validate)
            # Scan via the pinned parent and verify identity on both sides.
            same(stage, name, parent)
            check(scan(Path('/proc/self/fd') / str(parent) / name, allowed) == files)
            with directory(dst.parent.parts) as current:
                same(parent, '.', current)
                same(stage, name, parent)
                rename_new(name, dst.name, parent)
                same(stage, dst.name, parent)
            with directory(dst.parent.parts) as current:
                same(parent, '.', current)
                same(stage, dst.name, current)


def trusted(root, allowed, ledger, expected):
    """The tip must come from a separate trusted handoff."""
    check(ledger.resolve() == ledger.absolute() and ledger.is_file())
    pins = json.loads(ledger.read_bytes())
    check(pins and pins[-1][1] == expected)
    chain(root, allowed, pins)
    return pins


def publish(root, work, allowed, ledger, expected, name, output):
    """Always recapture. No directory, partial or ledger is adopted on retry."""
    check(re.fullmatch('[a-z0-9-]+', name))
    check(output.parent.resolve() == output.parent.absolute())
    if os.path.lexists(output):
        raise FileExistsError(output)
    if ledger is None:
        check(expected is None and name == "baseline")
        pins = []
    else:
        pins = trusted(root, allowed, ledger, expected)
    candidate = name
    attempt = 0
    while os.path.lexists(root / candidate):
        attempt += 1
        candidate = f'{name}-retry-{attempt}'
    digest = _capture(root, work, allowed, pins, candidate)
    new = pins + [[candidate, digest]]
    temp = output.with_name('.pin-' + uuid.uuid4().hex)
    with temp.open('x') as stream:
        json.dump(new, stream, indent=2)
        stream.flush()
        os.fsync(stream.fileno())
    check(json.loads(temp.read_bytes()) == new)
    chain(root, allowed, new)
    rename_new(temp, output)
    check(trusted(root, allowed, output, digest) == new)
    return candidate, digest


def reviewed_paths(path):
    items = json.loads(path.read_bytes())
    check(isinstance(items, list) and items and len(items) == len(set(items)))
    for name in items:
        p = Path(name)
        check(p.parts and not p.is_absolute() and p.as_posix() == name)
        check(not any(part.startswith('.') or part in {
            'data', 'private', 'output', 'venv', 'checkpoints', 'recovery-v2', '__pycache__'
        } for part in p.parts))
        check(p.suffix in {'.py', '.md', '.toml'} or name in {
            'tools/synthetic_inventory.json', 'LICENSE', 'templates/resume_template.docx',
            'tests/fixtures/planning/historical_priority_plans.json',
            'specs/features/verification-reproducibility/inputs.json',
            'specs/features/verification-reproducibility/environment.json',
            'specs/features/verification-reproducibility/converter.txt',
        })
    return set(items)


def main():
    import argparse
    import tempfile

    global BASE, MISSION
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('action', choices=['baseline', 'capture', 'verify', 'restore'])
    for key in ('workspace', 'storage', 'allow'):
        parser.add_argument('--' + key, required=True, type=Path)
    for key in ('base', 'mission'):
        parser.add_argument('--' + key, required=True)
    for key in ('ledger', 'tip', 'name', 'output'):
        parser.add_argument('--' + key)
    parser.add_argument('--destination', type=Path)
    parser.add_argument('--deleted', action='append', default=[], metavar='PATH')
    args = parser.parse_args()
    deleted = set(args.deleted)
    check(not deleted or args.action == 'capture')
    check(len(deleted) == len(args.deleted))
    os.umask(0o077)
    os.environ['GIT_NO_LAZY_FETCH'] = '1'
    BASE, MISSION = args.base, args.mission
    check(re.fullmatch('[0-9a-f]{40}', BASE) and MISSION.strip())
    work, store = args.workspace.absolute(), args.storage.absolute()
    for p in (work, store):
        check(p.is_dir() and p.resolve() == p)
    tool_root = Path(__file__).resolve().parent
    if tool_root.parts[-2:] == ('tools', 'recovery'):
        check(not store.is_relative_to(tool_root.parents[1]))
    check(not store.is_relative_to(work) and not store.stat().st_mode & 0o077)
    check(store.stat().st_uid == os.geteuid())
    check(not args.allow.resolve().is_relative_to(work))
    allowed = reviewed_paths(args.allow)
    root = store / 'checkpoints'
    if args.ledger:
        check(re.fullmatch(r"([a-zA-Z0-9_-]+/)*[a-zA-Z0-9_-]+[.]json", args.ledger))
    if args.output:
        check(re.fullmatch(r"[a-zA-Z0-9_-]+[.]json", args.output))
    initial = args.action == 'baseline'
    writing = args.action in ('baseline', 'capture')
    check(bool(args.output) == writing and bool(args.name) == (args.action == 'capture'))
    check(bool(args.destination) == (args.action == 'restore'))
    check((args.ledger is None) == initial and (args.tip is None) == initial)
    if args.destination:
        dest = args.destination.absolute()
        if tool_root.parts[-2:] == ('tools', 'recovery'):
            check(not dest.is_relative_to(tool_root.parents[1]))
        check(not dest.is_relative_to(work) and not dest.is_relative_to(root))
    if not initial:
        check(re.fullmatch('[0-9a-f]{64}', args.tip))

    def git(*cmd):
        return subprocess.check_output(['git', '--no-replace-objects', '-C', str(work), *cmd])

    check(Path(os.fsdecode(git('rev-parse', '--show-toplevel').rstrip(b'\n'))) == work)
    check(git('cat-file', '-t', BASE).strip() == b'commit')
    entries = {}
    for row in git('ls-tree', '-rz', BASE).split(b'\0')[:-1]:
        meta, name = row.split(b'\t', 1)
        entries[os.fsdecode(name)] = meta.split()
    ledger = None if initial else store / args.ledger
    if initial:
        root.mkdir(exist_ok=True)
        baseline_paths = allowed
    else:
        pins = trusted(root, allowed, ledger, args.tip)
        first = root / pins[0][0] / 'manifest.json'
        baseline_paths = set(json.loads(first.read_bytes())['files'])
    with (tempfile.TemporaryDirectory(dir=store) if writing else nullcontext()) as tmp:
        tree = Path(tmp) if writing else None
        if not initial:
            original = root / pins[0][0] / 'tree'
        for name in sorted(baseline_paths):
            mode, kind, oid = entries[name]
            check(kind == b'blob' and mode in (b'100644', b'100755'))
            data = git('cat-file', 'blob', oid.decode())
            if initial:
                dst = tree / name
                dst.parent.mkdir(parents=True, exist_ok=True)
                dst.write_bytes(data)
                dst.chmod(int(mode, 8) & 0o777)
            else:
                check((original / name).read_bytes() == data)
        if args.action == 'capture':
            if deleted:
                historical = set()
                for generation, _ in pins:
                    manifest = root / generation / 'manifest.json'
                    historical.update(json.loads(manifest.read_bytes())['files'])
                check(deleted <= historical)
                for name in deleted:
                    src = work / name
                    check(src.resolve() == src)
                    try:
                        src.lstat()
                    except FileNotFoundError:
                        continue
                    raise ValueError('Declared deletion still exists')
            for name in sorted(allowed - deleted):
                src = work / name
                check(src.resolve() == src and src.is_file() and src.stat().st_nlink == 1)
                dst = tree / name
                dst.parent.mkdir(parents=True, exist_ok=True)
                dst.write_bytes(src.read_bytes())
                dst.chmod(stat.S_IMODE(src.stat().st_mode))
        if writing:
            print(*publish(root, tree, allowed, ledger, args.tip,
                           args.name or 'baseline', store / args.output))
        else:
            if args.destination:
                restore(root, allowed, pins, args.destination)
            print(args.tip)


if __name__ == '__main__':
    main()
