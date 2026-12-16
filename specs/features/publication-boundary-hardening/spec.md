Reuse PrivateOutput for directory-relative exclusive reservation and atomic
writes, private_input for stable reads. Verify the reserved generation identity
across both envelopes and before commit. Keep trusted project root and POSIX
contract. Test real extraction, replacement, reads and CLI failure paths.
