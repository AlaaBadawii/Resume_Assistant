# D02 validation · correction NOT RUN

[B2 evidence](../compact-document-usability/validation.md) records four
failures against the original title. Implementation and fix validation are
pending owner approval of [requirements](requirements.md) and [tasks](spec.md).

Use synthetic rows, paragraphs and injected responses only. Inspect initial
and repair payloads locally. Add these cases to the relevant test modules.

| Trace | Reproduction and required regression result |
|---|---|
| D02-R01 / D02-AC1 | Synthetic `Example.ai Fundamentals` becomes `Fundamentals` in the current scrubber. Test both drafting paths, title-only and mixed records. Under the proposed policy require whole-record exclusion and a safe warning whenever the title would change. |
| D02-R02 / D02-AC2 | Include plain titles, compound technology names, adjacent courses, multiline credential cells, completed and ongoing study. Verify identity, issuer, dates, status, evidence ordering and unchanged safe siblings through JSON and rendered text. |
| D02-R03 / D02-AC3 | Include actual URL shapes, synthetic email and phone markers, mixed content and all-unsafe input. Inspect alias eligibility, supplemental resume-only scope, repair requests and diagnostics. Require zero calls on empty safe input and no leakage. |

```sh
.venv/bin/python -m pytest -q tests/test_resume_generation.py tests/test_cover_letter.py tests/test_extraction_privacy.py
```

Exit requires all three criteria and [synthetic gates](../../engineering/verification-baseline.md).
Record branch, baseline, paths, commands, counts, exclusions, warnings and
deviations per the [handoff](../../engineering/phase-b-handoff.md).
Keep the original four failures open for authorized B2 retest and owner review.
