Inspect pages and compare normalized visible text and bounds.

AC1–2 · Local Writer to PDFium inspection. Reopened 12 DOCX files and
compared paragraph text in order with all 15 rendered pages. NFKC text
including case and punctuation matched after whitespace and list bullet
normalization. Private punctuation.py checked every saved raster against
freshly decoded pixels. visual.json identifies inputs, outputs and probes.

| Case | A4 pages | Letter pages | Finding |
|---|---|---|---|
| Compact and full, each | 1 | 1 | Same short body, generous white space |
| Letter with long body | 1 | 1 | Greeting, paragraphs, closing and local signature separate |
| Long compact | 1 | 1 | Tier 0, hanging bullets align |
| Stress compact | 1 | 2 | Tier 2, warning only on Letter, certifications together on page two |
| Stress full | 2 | 2 | Project continues before experience, education and certifications |

Resume counts matched the pipeline. Inspected every page visually.
Centered identity, bold titles and ruled section headings remained distinct.
Skills preceded projects and experience. No overlap, clipped text, detached
section headings or empty pages seen. Minimum alphanumeric edge clearance
24 pt. Tier 2 is dense but decipherable, with 8 pt minimum versus 8.5 pt
otherwise. Sparse final page is a reason to review fit manually.
The fragment “Original synthetic dates: 20” already occurs in draft JSON
from the test_pipeline_and_ui.py 80-character stub. Full-long uses 2021-2024
and preserves it. Repetitive letter prose is also injected. Neither sample
establishes factual quality. Independent technical review passed with those
limits. No layout change. Other viewers, print and personal usability pending.

Reuse of A8 runs below after rehashing unchanged inputs. No A9 pytest rerun.
### Local evidence · a9
Ran the verification baseline commands with --focused and then full.
299 focused and 1639 full passes from 1646 collected.
Seven named private exclusions, no skips, failures or warnings. Both exit 0.
Shared inputs.json SHA-256 0dc5979720672f727ba0691db7fa8644ec62bc69f33d3241ff8c251f0a7ba1b6.
Private execution records and verified recovery identities are in the mission handoff.
Synthetic technical evidence only. No private evaluation or owner acceptance.

