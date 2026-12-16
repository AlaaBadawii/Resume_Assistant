Verify both generators, rendering errors and page-count agreement.

AC1 Writer profile check counts only unique page children of the referenced
tree and requires matching parent, object offset and content. Empty, truncated,
wrong parent, length, duplicate, count mismatch, fake page and zero-page fixtures
fail. Initial independent review corrupted a real Writer compressed page without
detection. Added stream length checks and bounded Flate decompression. Both
reviewer and implementer reproduced rejection on the two-page synthetic
Writer sample. Unsupported page structures fail closed. This checks converter
output, not arbitrary PDF compliance or visual semantics.
AC2 Real letter CLI export and a separate two-page Writer conversion produced
private mode-0600 results. Existing timeout, missing converter, first launch,
multi-tier, DOCX and prior-PDF preservation cases are retained. The renewed
technical review resolved the stream finding.
### Local evidence · a7
Ran the verification baseline commands with --focused and then full.
298 focused and 1638 full passes from 1645 collected.
Seven named private exclusions, no skips, failures or warnings. Both exit 0.
Shared inputs.json SHA-256 9fbe7b2b84ab64991f0fc94cd434898ccb933f633e26128eaa085d3fb39716c5.
Private execution records and verified recovery identities are in the mission handoff.
Synthetic technical evidence only. No private evaluation or owner acceptance.

