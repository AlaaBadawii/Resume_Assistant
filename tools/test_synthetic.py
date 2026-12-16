"""Harness regressions. No application data or network peers."""
import importlib.util
import os
from pathlib import Path
import subprocess
import sys
from types import SimpleNamespace

import pytest


def test_collection(monkeypatch):
    monkeypatch.setenv('RA_MODE', 'focused')
    monkeypatch.setitem(sys.modules, 'sitecustomize', SimpleNamespace(ACTIVE=True))
    spec = importlib.util.spec_from_file_location('gate', Path(__file__).with_name('synthetic_gate.py'))
    gate = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(gate)
    ids = gate.expected
    gate.validate(ids)
    for bad in [[*gate.PRIVATE, 'unrelated'], ids[1:], ids + ['extra'], ids + ids[:1],
                sorted(set(ids) - {next(iter(gate.PRIVATE))})]:
        with pytest.raises(pytest.UsageError):
            gate.validate(bad)
    full = gate.selected(ids, 'full')
    focus = gate.selected(ids, 'focused')
    assert set(full) == set(ids) - gate.PRIVATE.keys()
    assert set(focus) < set(full)
    assert {Path(i.split('::')[0]).name for i in focus} == gate.FOCUS
    with pytest.raises(pytest.UsageError):
        gate.pytest_collection_finish(SimpleNamespace(items=[SimpleNamespace(nodeid=i) for i in full]))


def test_isolation(tmp_path):
    (tmp_path / 'sitecustomize.py').write_bytes(Path(__file__).with_name('synthetic_guard.py').read_bytes())
    root = tmp_path / 'fixture'
    root.mkdir()
    (root / '.env').write_text('fixture')
    (tmp_path / 'alias').symlink_to(root / '.env')
    subprocess.run([sys.executable, '-B', '-c', """
import os, socket, sys, sitecustomize
assert sitecustomize.ACTIVE
fd = os.open('fixture', os.O_DIRECTORY)
for action in [lambda: open('alias'), lambda: os.open('.env', os.O_RDONLY, dir_fd=fd),
               lambda: open(b'fixture/.env'),
               lambda: sys.audit('socket.sendmsg', None, ('192.0.2.1', 123)),
               lambda: sys.audit('socket.getnameinfo', ('192.0.2.1', 123)),
               lambda: sys.audit('socket.getaddrinfo', 'example.invalid')]:
    try:
        action()
    except PermissionError:
        continue
    raise AssertionError('guard did not reject operation')
os.close(fd)
sys.audit('socket.connect', None, ('::1', 443))
"""], cwd=tmp_path, env=dict(PATH='/usr/bin:/bin', PYTHONPATH=str(tmp_path),
                             RA_ROOT=str(root), PYTHONNOUSERSITE='1'), check=True)
