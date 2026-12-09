"""Forward exercise of the documented skill using real Git and local-only fixtures."""

import hashlib
import os
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory

SCOPE = Path(__file__).resolve().parents[3] / ".agents/skills/push/scripts/scope.py"


def exercise(root, reject_first):
    repo, remote = root / "work", root / "remote.git"
    repo.mkdir()
    env = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}
    env.update(GIT_CONFIG_NOSYSTEM="1", GIT_CONFIG_GLOBAL=os.devnull,
               GIT_OPTIONAL_LOCKS="0", GIT_ALLOW_PROTOCOL="file")

    def run(*args, check=True):
        return subprocess.run(args, cwd=repo, env=env, capture_output=True, check=check)

    def git(*args):
        return run("git", *args).stdout

    def tip():
        return git("rev-parse", "HEAD").decode().strip()

    def snapshot():
        return {p.relative_to(root): hashlib.sha256(p.read_bytes()).digest()
                for p in root.rglob("*") if p.is_file()}

    git("init", "--bare", "-b", "main", str(remote))
    git("init", "-b", "main")
    git("config", "user.name", "Synthetic Reviewer")
    git("config", "user.email", "review@example.invalid")
    for path in ["feature", "owner", "obsolete"]:
        (repo / path).write_text("baseline\n")
    git("add", "--", "feature", "owner", "obsolete")
    git("commit", "-m", "Create synthetic baseline")
    baseline = tip()
    git("remote", "add", "origin", str(remote))
    git("push", "origin", "main")
    git("switch", "-c", "feature/example")
    paths = ["feature", "new file", "obsolete"]
    (repo / "owner").write_text("independent owner edit\n")
    (repo / "feature").write_text("tested change\n")
    (repo / "new file").write_text("new evidence\n")
    (repo / "obsolete").unlink()

    def fingerprint(source):
        return run(sys.executable, str(SCOPE), source, baseline, *paths).stdout

    reviewed = tested = fingerprint("worktree")
    expected = {os.fsencode(p) for p in paths}
    marker = b"DISALLOWED_SYNTHETIC_CONTENT"

    def history_clean():
        for row in git("rev-list", "--objects", "HEAD", "--not", baseline).splitlines():
            oid = row.split(b" ", 1)[0].decode()
            if git("cat-file", "-t", oid).strip() == b"blob":
                if marker in git("cat-file", "blob", oid):
                    return False
        return True

    def gate():
        modified = set(git("diff", "--name-only", "-z", "HEAD").split(b"\0")[:-1])
        new = set(git("ls-files", "-o", "--exclude-standard", "-z").split(b"\0")[:-1])
        return (tip() == baseline and not git("diff", "--cached", "--name-only")
                and modified | new == expected | {b"owner"}
                and fingerprint("worktree") == reviewed == tested
                and all(marker not in (repo / p).read_bytes() for p in paths if (repo / p).exists())
                and history_clean())

    before = snapshot()
    assert gate() and snapshot() == before  # Preflight leaves repository and remote byte-identical.
    (repo / "unexpected").touch()
    assert not gate()
    (repo / "unexpected").unlink()
    # Drift in a reviewed new file, including mode-only drift.
    new = repo / "new file"
    new.chmod(0o755)
    assert not gate()
    new.chmod(0o644)
    new.write_text("untested revision\n")
    assert not gate()
    reviewed = fingerprint("worktree")
    assert not gate()  # Reviewed revised bytes, stale test evidence.
    new.write_bytes(marker)
    reviewed = tested = fingerprint("worktree")
    assert not gate()  # Privacy block even with matching evidence.
    new.write_text("new evidence\n")
    reviewed = tested = fingerprint("worktree")
    assert gate()
    git("--literal-pathspecs", "add", "--", *paths)
    assert set(git("diff", "--cached", "--name-only", "-z").split(b"\0")[:-1]) == expected
    assert fingerprint("index") == reviewed
    git("commit", "-m", "Update synthetic feature and replace obsolete evidence")
    commit = tip()
    assert fingerprint("commit") == reviewed and history_clean()
    ref = "refs/heads/feature/example"
    if reject_first:
        hook = remote / "hooks/pre-receive"
        hook.write_text("#!/bin/sh\nexit 1\n")
        hook.chmod(0o755)
        assert run("git", "push", "origin", f"{commit}:{ref}", check=False).returncode
        assert tip() == commit and not git("ls-remote", "origin", ref)
        hook.unlink()  # Simulate remote administrator resolving the synthetic rejection.

    def publish_existing():
        assert tip() == commit and fingerprint("commit") == reviewed and history_clean()
        prior = git("ls-remote", "origin", ref)
        if not prior:
            git("push", "--no-follow-tags", "origin", f"{commit}:{ref}")
        assert git("ls-remote", "origin", ref).split()[0].decode() == commit
        assert git("ls-remote", "origin", "refs/heads/main").split()[0].decode() == baseline
        return bool(prior)

    assert not publish_existing() and publish_existing()
    assert tip() == commit and git("rev-list", "--count", baseline + "..HEAD").strip() == b"1"
    assert git("status", "--porcelain=v1") == b" M owner\n"
    (repo / "past").write_bytes(marker)
    git("add", "past")
    git("commit", "-m", "Synthetic held intermediate")
    git("rm", "past")
    git("commit", "-m", "Remove fixture marker from tip")
    assert not history_clean()  # Deleted blob still blocks outgoing history.
    print("PASS: handoff, preflight, scope, evidence, privacy, stage, commit, rejection, retry and read-back")


if __name__ == "__main__":
    for reject_first in (False, True):
        with TemporaryDirectory() as tmp:
            exercise(Path(tmp), reject_first)
