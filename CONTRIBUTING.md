# CONTRIBUTING - AlienEEG

Small, testable PRs win.

## Rules
1. S1 is sacred. Any change to S1, ledger format, or falsifiers must include tests + CHANGELOG entry.
2. No silent synthetic. Synthetic data must always be flagged synthetic: true and use *_SYNTHETIC.jsonl.
3. Never edit a ledger to hide a failure. Fix electrodes / wiring, re-record.
4. Stdlib-first. Core pipeline stays stdlib-only. Optional analysis can use numpy / scipy / mne, but recording must not require them.
5. Bands are fixed: Delta 0.5-4, Theta 4-8, Alpha 8-13, Beta 13-30, Gamma 30-45. Do not drift them.
6. No medical claims. Do not add diagnosis, treatment, or clinical interpretation. Educational only.

## How to contribute
- Fork, branch feature/short-name, make one change, add a test in CI if it touches pipeline.
- Run: python3 -m py_compile eeg_*.py + synthetic end-to-end (see USAGE.md section 2).
- Open PR with: what changed, why, synthetic test output, and falsifier report if you touched signal code.

## Good first issues
- Better EDF+ export (annotations, exact timestamps)
- Impedance check from ADS1299 lead-off
- Live plot (optional, separate script, not in core)
- More falsifiers: sweat drift, electrode pop, blink detector
- Hardware: enclosure, cap mount, shielding notes

## Code style
- Python 3.9+, clear names, no magic numbers without a comment.
- Every new falsifier must have: name, threshold, rationale, and a synthetic test that triggers it.
