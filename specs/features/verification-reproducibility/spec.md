# verification-reproducibility · A1
Parent M0/M1. See requirements.md and validation.md. Accepted local A0
mission/autonomous-personal-readiness-1-a0 at af30936f7d78781ee4a0fa640cdfa4fc621e6a0f,
predecessor f8856a2c7a67b9b7a83057de42f6cd296b852be024cf1168c1ab38520586827d.
The December 12 audit A08 found a missing fixed parent breaks publication
fixtures. The historical baseline wrapper depended on temporary setup.

1. R1 Pass tmp_path explicitly through project and replacement helpers.
2. R2 Build a standard-library export and guarded pytest process. Check
   collection identities before selection. Limit export to reviewed paths.
3. R3 Inspect python-docx signature and explicit XML parenting in builders.
4. R4 Validate focused cases then one broad run, compare historical evidence,
   bind the final source to the checkpoint, review and restore. Keep local only.

Tasks 1–4 implemented for local review. See validation.md. tools/synthetic.py
exports inputs, synthetic_guard.py runs via sitecustomize and synthetic_gate.py
checks collection. No independent review in this batch.

Extend the existing runner. Derive initial identities by collection only on
the verified A1 input set. Review changes separately from execution. Compare
collection and selection before running and reconcile reports at finish.
Exercise guard and inventory failures independently. Run focused and full
in private storage, sanitize publication copies and verify recovery.
