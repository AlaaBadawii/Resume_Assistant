import json
from pathlib import Path

import pytest
import checkpoint as c


@pytest.fixture
def setup(tmp_path, monkeypatch):
    monkeypatch.setattr(c, "BASE", "0" * 40)
    monkeypatch.setattr(c, "MISSION", "synthetic")
    root, work = tmp_path / 'store', tmp_path / 'work'
    root.mkdir()
    work.mkdir()
    (work / 'sub').mkdir()
    (work / 'sub/a').write_bytes(b'first')
    (work / 'sub/a').chmod(0o700)
    (work / 'b').write_bytes(b'\0binary')
    allowed = {'sub/a', 'b'}
    digest = c._capture(root, work, allowed, [], 'baseline')
    ledger = tmp_path / 'pins'
    ledger.write_text(json.dumps([['baseline', digest]]))
    return root, work, allowed, ledger, digest, 'next', tmp_path / 'next.json'


def restore(s, dst):
    root, _, allowed, ledger, digest, *_ = s
    c.restore(root, allowed, c.trusted(root, allowed, ledger, digest), dst)


def test_normal(setup, tmp_path):
    dst = tmp_path / 'new'
    restore(setup, dst)
    assert c.scan(dst, setup[2]) == c.scan(setup[1], setup[2])


@pytest.mark.parametrize('kind', ['existing', 'link', 'dangling', 'ancestor', 'parent', 'dotdot'])
def test_bad_paths(setup, tmp_path, kind):
    outside = tmp_path / 'outside'
    outside.mkdir()
    dst = tmp_path / 'new'
    if kind == 'existing':
        dst.mkdir()
    elif kind == 'dotdot':
        dst = outside / '..' / 'new'
    else:
        dst.symlink_to(outside if kind != 'dangling' else outside / 'missing')
        if kind == 'ancestor':
            (outside / 'sub').mkdir()
            dst = dst / 'sub' / 'new'
        elif kind == 'parent':
            dst = dst / 'new'
    with pytest.raises((ValueError, OSError)):
        restore(setup, dst)
    assert not any(p.is_file() or p.name == 'new' for p in outside.rglob('*'))
    if kind == 'existing':
        assert not list(dst.iterdir())


@pytest.mark.parametrize('race', ['parent', 'stage', 'leaf', 'empty'])
def test_replacement(setup, tmp_path, monkeypatch, race):
    parent, outside = tmp_path / 'parent', tmp_path / 'outside'
    parent.mkdir()
    outside.mkdir()
    dst = parent / 'new'
    original = c.write_tree

    def replace(src, files, stage, validate):
        if race in ('parent', 'stage'):
            path = parent if race == 'parent' else next(parent.glob('.restore-*'))
            path.rename(tmp_path / 'moved')
            path.symlink_to(outside)
        original(src, files, stage, validate)
        if race == 'leaf':
            dst.symlink_to(outside)
        if race == 'empty':
            dst.mkdir()

    monkeypatch.setattr(c, 'write_tree', replace)
    with pytest.raises((OSError, ValueError)):
        restore(setup, dst)
    assert not list(outside.iterdir())
    if race in ('parent', 'stage'):
        assert not any(f.is_file() for f in (tmp_path / 'moved').rglob('*'))
    if race == 'empty':
        assert not list(dst.iterdir())


def test_restore_interrupted(setup, tmp_path, monkeypatch):
    with monkeypatch.context() as m:
        m.setattr(c, 'write_tree', lambda *a: pytest.fail('interrupt'))
        with pytest.raises(pytest.fail.Exception):
            restore(setup, tmp_path / 'new')
    assert not (tmp_path / 'new').exists()
    restore(setup, tmp_path / 'new')


@pytest.mark.parametrize('boundary', ['partial', 'complete', 'prepin', 'postpin'])
def test_interrupt(setup, monkeypatch, boundary):
    root, work, allowed, ledger, digest, _, output = setup
    (work / 'b').write_bytes(b'new')
    rename = c.rename_new

    def stop(src, dst, parent=None):
        pin = dst == output
        if boundary == ('prepin' if pin else 'partial'):
            raise InterruptedError
        rename(src, dst, parent)
        if boundary == ('postpin' if pin else 'complete'):
            raise InterruptedError

    with monkeypatch.context() as m:
        m.setattr(c, 'rename_new', stop)
        with pytest.raises(InterruptedError):
            c.publish(*setup)
    c.trusted(root, allowed, ledger, digest)
    if boundary == 'postpin':
        assert output.exists()
        with pytest.raises(FileExistsError):
            c.publish(*setup)
        with pytest.raises(ValueError):
            c.trusted(root, allowed, output, digest)
        setup = (*setup[:-1], output.with_suffix('.fresh'))
    else:
        assert not output.exists()
    preserved = {p: p.read_bytes() for p in root.rglob('*') if p.is_file()}
    (work / 'b').write_bytes(b'reviewed')
    name, tip = c.publish(*setup)
    assert name == ('next' if boundary == 'partial' else 'next-retry-1')
    assert (root / name / 'tree/b').read_bytes() == b'reviewed'
    assert all(p.read_bytes() == data for p, data in preserved.items())
    assert c.trusted(root, allowed, setup[-1], tip)[-1] == [name, tip]


@pytest.mark.parametrize('target', ['tree/b', 'manifest.json', 'incremental.patch'])
def test_corruption_before_pin(setup, monkeypatch, target):
    root = setup[0]
    original = c._capture

    def corrupt(*args):
        digest = original(*args)
        f = root / 'next' / target
        f.chmod(0o600)
        f.write_bytes(b'corrupt')
        return digest

    with monkeypatch.context() as m:
        m.setattr(c, '_capture', corrupt)
        with pytest.raises(ValueError):
            c.publish(*setup)
    assert not setup[-1].exists()
    assert c.publish(*setup)[0] == 'next-retry-1'
    assert (root / 'next' / target).read_bytes() == b'corrupt'


def test_foreign_entries(setup):
    root = setup[0]
    (root / 'next').symlink_to(root / 'missing')
    (root / 'next-retry-1').write_text('untrusted')
    assert c.publish(*setup)[0] == 'next-retry-2'
    assert (root / 'next').is_symlink()
    assert (root / 'next-retry-1').read_text() == 'untrusted'


def test_bad_predecessor(setup):
    with pytest.raises(ValueError):
        c.publish(*setup[:4], '0' * 64, *setup[5:])
    assert not setup[-1].exists()
    assert not (setup[0] / 'next').exists()


def test_pin_race(setup, monkeypatch):
    rename = c.rename_new

    def race(src, dst, parent=None):
        if dst == setup[-1]:
            dst.write_bytes(b'unexpected')
        rename(src, dst, parent)

    monkeypatch.setattr(c, 'rename_new', race)
    with pytest.raises(FileExistsError):
        c.publish(*setup)
    assert setup[-1].read_bytes() == b'unexpected'


def test_changed_ledger_after_publish(setup):
    root, _, allowed, ledger, digest, _, output = setup
    _, tip = c.publish(*setup)
    output.write_bytes(ledger.read_bytes())
    with pytest.raises(ValueError):
        c.trusted(root, allowed, output, tip)
    c.trusted(root, allowed, ledger, digest)


def test_substituted_snapshot(setup):
    root, _, allowed, _, _, _, output = setup
    name, tip = c.publish(*setup)
    (root / name).rename(root / 'saved')
    (root / name).symlink_to(root / 'saved')
    with pytest.raises(ValueError):
        c.trusted(root, allowed, output, tip)


def test_standalone(tmp_path):
    """Run just the copied file under isolated Python, no parent modules."""
    import shutil
    import subprocess
    import sys

    work = tmp_path / 'unrelated checkout'
    work.mkdir()
    store = tmp_path / 'private store'
    store.mkdir(mode=0o700)
    script = tmp_path / 'standalone.py'
    shutil.copyfile(c.__file__, script)
    env = dict(PATH='/usr/bin:/bin', HOME=str(tmp_path), GIT_CONFIG_NOSYSTEM='1',
               GIT_AUTHOR_NAME='Fixture', GIT_AUTHOR_EMAIL='fixture@example.invalid',
               GIT_COMMITTER_NAME='Fixture', GIT_COMMITTER_EMAIL='fixture@example.invalid')

    def git(*args, data=b''):
        return subprocess.check_output(['git', *args], env=env, cwd=work, input=data).strip()

    git('init', '-q')
    blob = git('hash-object', '-w', '--stdin', data=b'first')
    tree = git('mktree', data=b'100644 blob ' + blob + b'\tfile.py\n')
    base = git('commit-tree', tree, '-m', 'synthetic').decode()
    allow = tmp_path / 'reviewed.json'
    allow.write_text('["file.py"]')
    (work / '.env').write_text('excluded fixture')
    (work / 'file.py').write_text('second')
    (work / 'unlisted.py').write_text('excluded fixture')

    def run(*args, fail=False, commit=base):
        cmd = [sys.executable, '-I', '-B', script, '--workspace', work,
               '--storage', store, '--allow', allow, '--base', commit,
               '--mission', 'demo', *args]
        result = subprocess.run(cmd, env=env, cwd=tmp_path, capture_output=True)
        assert (result.returncode != 0) == fail, result.stderr
        return result.stdout.decode().strip().split()

    run('baseline', '--output', 'a.json', commit='0'*40, fail=True)
    _, tip = run('baseline', '--output', 'a.json')
    prior = ['--ledger', 'a.json', '--tip', tip]
    run('verify', fail=True)
    run('verify', *prior, '--storage', work, fail=True)
    run('verify', *prior, '--mission', 'wrong', fail=True)
    run('verify', '--ledger', 'missing.json', '--tip', tip, fail=True)
    run('verify', '--ledger', 'a.json', '--tip', '0'*64, fail=True)
    run('verify', *prior, commit='0'*40, fail=True)
    for bad in ['.env', '../file.py', 'data/private/file.py', 'pins.json']:
        allow.write_text(json.dumps(['file.py', bad]))
        run('capture', *prior, '--name', 'bad', '--output', 'bad.json', fail=True)
        assert not (store / 'bad.json').exists()
    allow.write_text('["file.py"]')
    _, second = run('capture', *prior, '--name', 'second', '--output', 'b.json')
    (work / 'file.py').write_text('third')
    _, third = run('capture', '--ledger', 'b.json', '--tip', second,
                   '--name', 'third', '--output', 'c.json')
    final = ['--ledger', 'c.json', '--tip', third]
    assert run('verify', *final) == [third]
    root = store / 'checkpoints' / 'third'
    assert (root / 'incremental.patch').read_bytes() != (root / 'cumulative.patch').read_bytes()
    run('restore', *final, '--destination', work / 'bad', fail=True)
    dst = tmp_path / 'proof'
    run('restore', *final, '--destination', dst)
    assert list(dst.iterdir()) == [dst / 'file.py']
    assert (dst / 'file.py').read_text() == 'third'
    allow.write_text('["file.py","added.py"]')
    added = work / 'added.py'
    added.write_bytes(b'new')
    def capture(label, prior, *options, fail=False):
        return run('capture', *prior, '--name', label, '--output', label + '.json',
                   *options, fail=fail)

    deleted = ['--deleted', 'file.py']
    capture('drop', final, *deleted, fail=True)
    capture('drop', final, '--deleted', 'unknown.py', fail=True)
    (work / 'file.py').rename(work / 'saved')
    capture('drop', final, fail=True)
    _, drop = capture('drop', final, *deleted)
    dropped = ['--ledger', 'drop.json', '--tip', drop]
    added.write_bytes(b'edited')
    _, later = capture('later', dropped, *deleted)
    for label, incremental in [('drop', ['file.py']), ('later', [])]:
        folder = store / 'checkpoints' / label
        manifest = json.loads((folder / 'manifest.json').read_bytes())
        assert manifest['incremental_deleted'] == incremental
        assert manifest['cumulative_deleted'] == ['file.py']
        assert b'deleted file mode' in (folder / 'cumulative.patch').read_bytes()
        assert (b'deleted file mode' in (folder / 'incremental.patch').read_bytes()) == bool(incremental)
    current = ['--ledger', 'later.json', '--tip', later]
    recovered = tmp_path / 'after'
    run('restore', *current, '--destination', recovered)
    assert not (recovered / 'file.py').exists()
    assert (recovered / 'added.py').read_bytes() == b'edited'
    (work / 'saved').rename(work / 'file.py')
    capture('back', current)
    root.chmod(0o700)
    (root / 'manifest.json').rename(tmp_path / 'missing')
    run('verify', *final, fail=True)
