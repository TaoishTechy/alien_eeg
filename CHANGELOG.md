# CHANGELOG

## v2.0.0 - 2026-12-20
- Pipeline v2.0.0: eeg_httpd.py, eeg_ledger_bridge.py, eeg_falsifiers.py
- S1 labels enforced everywhere. No S1 = dropped.
- Synthetic mode must be explicit (--synthetic). No silent fallback.
- Ledger: hash chain, verify, CSV + EDF+ export, synthetic/real mixing guard.
- Falsifiers: flatline, rail, drift, hum 50/60, jitter/dropout, high correlation, EMG proxy, synthetic leakage.
- Build Guide v1.1: BOM reconciled to $102.85, 18 used / 24 HW channels.

## v1.1 - Build Guide
- Revised BOM $102.85, corrected board size, gain, noise targets.
- Fixed band ranges: Alpha 8-13 Hz, Gamma 30-45 Hz.

## v1.0 - Initial
- 18-channel concept, 3x ADS1299, 250 SPS, BLE + USB.
