"""Run from a Git checkout with the project venv. No arbitrary pytest arguments."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[1]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--focused', action='store_true')
    args = parser.parse_args()
    if sys.prefix == sys.base_prefix or sys.version_info[:2] != (3, 12):
        parser.error('Use the project Python 3.12 virtual environment')
    os.umask(0o077)
    run = Path(tempfile.mkdtemp(prefix='ra-synthetic-')).resolve()
    print('Evidence directory', run, flush=True)
    tree = run / 'tree'
    for name in ('tree/output', 'guard', 'tmp', 'home', 'cache', 'config'):
        (run / name).mkdir(parents=True)
    paths = subprocess.check_output(
        ['git', 'ls-files', '--cached', '--others', '--exclude-standard', '-z', '--', 'src', 'tests'], cwd=ROOT
    ).decode().split('\0')
    inputs = {p for p in paths if p.endswith('.py')}
    inputs.update(('main.py', 'pyproject.toml', '.gitignore',
                   'templates/resume_template.docx',
                   'tests/fixtures/planning/historical_priority_plans.json'))
    hashes = {}
    inputs.update({'tools/synthetic.py', 'tools/synthetic_gate.py', 'tools/synthetic_guard.py'})
    inventory = 'tools/synthetic_inventory.json'
    source = ROOT / inventory
    if source.resolve() != source or source.stat().st_nlink != 1:
        raise ValueError('Unsafe inventory')
    reviewed = source.read_bytes()
    if sorted(inputs) != json.loads(reviewed)['inputs']:
        raise ValueError('Review verification input inventory before running')
    for p in sorted(inputs | {inventory}):
        src = ROOT / p
        if src.resolve() != src or not src.is_file() or src.stat().st_nlink != 1:
            raise ValueError('Missing or unsafe verification input')
        data = reviewed if p == inventory else src.read_bytes()
        hashes[p] = hashlib.sha256(data).hexdigest()
        dest = tree / p
        if p == 'tools/synthetic_guard.py':
            dest = run / 'guard/sitecustomize.py'
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_bytes(data)
    (run / 'inputs.json').write_text(json.dumps(hashes, indent=2))
    env = dict(PATH='/usr/bin:/bin', LANG='C.UTF-8', HOME=str(run / 'home'),
               TMPDIR=str(run / 'tmp'), XDG_CACHE_HOME=str(run / 'cache'),
               XDG_CONFIG_HOME=str(run / 'config'), HF_HUB_OFFLINE='1',
               GRADIO_ANALYTICS_ENABLED='False', LLM_PROVIDER='responses',
               PYTHONNOUSERSITE='1', PYTHONDONTWRITEBYTECODE='1',
               PYTEST_DISABLE_PLUGIN_AUTOLOAD='1', RA_ROOT=str(ROOT),
               RA_MODE='focused' if args.focused else 'full',
               PYTHONPATH=os.pathsep.join(map(str, (run / 'guard', tree / 'src', tree))))
    converter = subprocess.check_output(['soffice', '--version'], cwd=tree,
                                        env=env, text=True, timeout=30)
    (run / 'converter.txt').write_text(converter)
    status = subprocess.call([sys.executable, '-B', '-m', 'pytest', '-p', 'no:cacheprovider',
                            '-p', 'tools.synthetic_gate', '-q', 'tests'], cwd=tree, env=env)
    result = run / 'results.json'
    report = json.loads(result.read_bytes()) if result.exists() else {}
    if status == 0 and not report.get('complete'):
        status = 1
    report.update(exit_status=status, inputs=hashes, converter=converter.strip())
    result.write_text(json.dumps(report, indent=2))
    return status


if __name__ == '__main__':
    sys.exit(main())
