"""Fail closed on a changed private test inventory, even for focused runs."""
import importlib.metadata
import json
import os
from pathlib import Path
import sys
import sysconfig

import pytest
import sitecustomize

PRIVATE = {
    'tests/test_evidence.py::test_evidence_ids_are_deterministic': 'Real source evidence IDs',
    'tests/test_evidence.py::test_catalog_pydantic_round_trip': 'Real catalog and section counts',
    'tests/test_extractor.py::test_extraction_does_not_modify_source': 'Canonical source bytes',
    'tests/test_extractor.py::test_numbering_resolution_from_numbering_xml': 'Master numbering definitions',
    'tests/test_section_detector.py::test_master_resume_top_level_section_count': 'Master heading layout',
    'tests/test_section_detector.py::test_unclassified_blocks_for_preamble': 'Master preamble span',
    'tests/test_template.py::test_master_resume_untouched': 'Canonical document digest',
}
FOCUS = {'test_pipeline_and_ui.py', 'test_resume_generation.py', 'test_cover_letter.py',
         'test_docx_renderer.py', 'test_publication.py', 'test_extractor.py', 'test_structural_fidelity.py',
         'test_nested_integrity.py', 'test_inline_coverage.py', 'test_urllib_transport.py'}


def pytest_configure(config):
    if not sitecustomize.ACTIVE:
        raise pytest.UsageError('Missing isolation guard')
    import resume_assistant
    if not Path(resume_assistant.__file__).resolve().is_relative_to(Path.cwd() / 'src'):
        raise pytest.UsageError('Unexpected application origin')
    for event, args in [('socket.getaddrinfo', ('example.invalid',)),
                        ('socket.connect', (None, ('192.0.2.1', 443))),
                        *[('open', (p,)) for p in sitecustomize.blocked]]:
        with pytest.raises(PermissionError):
            sys.audit(event, *args)
    report = dict(python=sys.version, mode=os.environ['RA_MODE'], exclusions=PRIVATE,
                  packages={d.name: d.version for d in importlib.metadata.distributions(
                      path=[sysconfig.get_path("purelib")])})
    Path('../environment.json').write_text(json.dumps(report, indent=2, sort_keys=True))


inventory = json.loads(Path(__file__).with_name('synthetic_inventory.json').read_bytes())
expected = inventory['tests']
results = dict(collected=[], selected=[], exclusions=PRIVATE, passed=[], failures=[],
               skips=[], warnings=[], mode=os.environ['RA_MODE'])


def validate(ids):
    if (not ids or len(ids) != len(set(ids)) or sorted(ids) != expected
            or len(PRIVATE) != 7 or not PRIVATE.keys() <= set(ids)):
        raise pytest.UsageError('Review collection differences against synthetic_inventory.json')


def selected(ids, mode):
    return [i for i in ids if i not in PRIVATE and
            (mode == 'full' or Path(i.split('::')[0]).name in FOCUS)]


@pytest.hookimpl(tryfirst=True)
def pytest_collection_modifyitems(config, items):
    ids = results['collected'] = [item.nodeid for item in items]
    validate(ids)
    keep = set(selected(ids, results['mode']))
    results['outside_focus'] = sorted(set(ids) - keep - PRIVATE.keys())
    config.hook.pytest_deselected(items=[i for i in items if i.nodeid not in keep])
    items[:] = [i for i in items if i.nodeid in keep]


def pytest_collection_finish(session):
    ids = results['selected'] = [i.nodeid for i in session.items]
    if not ids or sorted(ids) != selected(expected, results['mode']):
        raise pytest.UsageError('Unexpected selection')


def pytest_runtest_logreport(report):
    if report.failed or report.skipped:
        results['failures' if report.failed else 'skips'].append(
            [report.nodeid, report.when, str(report.longrepr)[-500:]])
    elif report.when == 'call':
        results['passed'].append(report.nodeid)


def pytest_collectreport(report):
    if report.failed or report.skipped:
        pytest_runtest_logreport(report)


def pytest_warning_recorded(warning_message, when, nodeid, location):
    results['warnings'].append([nodeid, when, warning_message.category.__name__,
                                str(warning_message.message)[:500]])


def pytest_sessionfinish(session, exitstatus):
    results['complete'] = (exitstatus == 0 and not results['failures']
                           and not results['skips'] and bool(results['selected'])
                           and sorted(results['passed']) == selected(expected, results['mode']))
    Path('../results.json').write_text(json.dumps(results, indent=2))
