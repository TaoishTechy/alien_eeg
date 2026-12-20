# AlienEEG - 18-Channel Open EEG System

<img width="2048" height="1152" alt="image" src="https://github.com/user-attachments/assets/1bf3659c-f1ad-4816-b32f-2e3126a4fffb" />


> **TaoishTechy/alien_eeg** - Open, buildable, auditable EEG.
> 18 used channels (24 hardware) | 3x ADS1299 | 24-bit | 250 SPS | BLE + USB | ~$102.85 board BOM
>
> **Research and education only. Not a medical device. Not for diagnosis, treatment, or clinical decisions.**

![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)
![Python: 3.9+](https://img.shields.io/badge/Python-3.9+-blue.svg)
![Channels: 18 used / 24 HW](https://img.shields.io/badge/Channels-18%20used%20%2F%2024%20HW-purple.svg)
![Build Guide: v1.1](https://img.shields.io/badge/Build%20Guide-v1.1-orange.svg)
![Pipeline: v2.0.0](https://img.shields.io/badge/Pipeline-v2.0.0-teal.svg)

## What this is

AlienEEG is a DIY 18-channel EEG system designed to be **buildable for ~$100 in board parts**, with every sample carrying an **S1 label** so you can prove what it is, where it came from, and whether it passed falsification.

No closed app. No subscription for raw data. No hidden DSP. You get:

- Raw 24-bit samples, straight from the ADS1299s
- A local HTTP daemon for live viewing + API
- An append-only hashed ledger so recordings cannot be silently edited
- A falsifier suite that tries to *disprove* your signal before you trust it

If you already have your own headset / electrodes, you can use this board + pipeline with them. The board is the amplifier + digitizer. The headset is the mount.

## Quick specs

| Attribute | AlienEEG v1.1 |
| --- | --- |
| Used channels | 18 |
| Hardware channels | 24 (3x ADS1299, 8 ch each) |
| ADC | 24-bit, TI ADS1299 |
| Sample rate | 250 SPS (default) |
| Gain | 24x default (1, 2, 4, 6, 8, 12, 24 selectable) |
| Noise (gain 24) | ~1 uVpp / ~0.25 uVrms (target, verify per build) |
| Board size | 80 x 55 mm (target) |
| Interface | USB (serial) + BLE |
| Battery runtime | ~22 h (target, cell dependent) |
| Montage | Free - any 10-20 positions you wire |
| Electrodes | Wet / dry / saline, your choice (not in BOM) |
| Software | Python stdlib only for core pipeline |
| Output | JSON, CSV, EDF+, JSONL ledger |
| Board BOM | $102.85 (board parts only, see hardware/BOM.csv) |

**Band reference used in code + docs (do not drift):**
- Delta: 0.5-4 Hz
- Theta: 4-8 Hz
- Alpha: 8-13 Hz
- Beta: 13-30 Hz
- Gamma: 30-45 Hz

## Value vs market

Board BOM is not out-the-door cost. It excludes PCB fab, assembly, enclosure, electrodes, cap/headband, cables, shipping, and taxes. Still, board-to-board the gap is large. Full breakdown in VALUE.md.

| System | Price (USD, Dec 2026 check) | Channels | $ / used channel |
| --- | --- | --- | --- |
| **AlienEEG v1.1 BOM** | **$102.85** | **18 used / 24 HW** | **$5.71** |
| OpenBCI Cyton (board) | $1,249 | 8 | $156.13 |
| OpenBCI Cyton + Daisy (board) | $2,499 | 16 | $156.19 |
| OpenBCI Ganglion (board) | $624.99 | 4 | $156.25 |
| PiEEG-8 (shield, Pi not included) | $425 | 8 | $53.13 |
| Emotiv EPOC X (headset only) | $1,199 | 14 | $85.64 |
| Neurosity Crown | $1,499 | 8 | $187.38 |
| Muse S Athena | $474.99 | 4 | $118.75 |
| Emotiv Insight | $499 | 5 | $99.80 |
| BrainBit | $529 | 4 | $132.25 |

EPOC X with Emotiv One is $1,599 for year 1, then $588/yr - 3-year total ~$2,775. Crown is $1,499 one-time with no subscription for raw access. AlienEEG has no subscription for raw data.

## Repo layout

```
alien_eeg/
├── README.md
├── USAGE.md
├── CONTEXTUAL_INSIGHTS.md
├── VALUE.md
├── CHANGELOG.md
├── CONTRIBUTING.md
├── SECURITY.md
├── LICENSE
├── requirements.txt
├── eeg_httpd.py
├── eeg_ledger_bridge.py
├── eeg_falsifiers.py
├── hardware/
│   ├── BOM.csv
│   ├── BOM.md
│   └── BUILD_GUIDE.md
├── docs/
│   └── S1_LABEL_SPEC.md
└── .github/workflows/ci.yml
```

## S1 labels - the one rule

**Every sample block that leaves the board must carry an S1 label. No S1 = no trust. No S1 = dropped.**

```json
{
  "s1_label": {
    "schema": "alien_eeg.s1.v1",
    "device_id": "alien_eeg_001",
    "firmware": "v1.1",
    "sample_rate_hz": 250,
    "gain": 24,
    "channel_map": ["Fp1","Fp2","F7","F3","Fz","F4","F8","T7","C3","Cz","C4","T8","P7","P3","Pz","P4","P8","Oz"],
    "channel_count_used": 18,
    "channel_count_hw": 24,
    "units": "uV",
    "timestamp_unix": 1790000000.123,
    "block_index": 42,
    "block_samples": 250,
    "synthetic": false,
    "falsifier_status": "pass",
    "sha256_prev": "...",
    "sha256_block": "..."
  }
}
```

See docs/S1_LABEL_SPEC.md. eeg_ledger_bridge.py rejects any block without a valid S1 label. eeg_falsifiers.py updates falsifier_status - it never edits samples.

**Synthetic data is always marked.** Test / demo mode sets `"synthetic": true` and the ledger file is named `*_SYNTHETIC.jsonl`. Synthetic and real data are never mixed in one ledger.

## Architecture

```
Electrodes (your headset / cap)
  -> 3x ADS1299 (24 HW ch, 18 used) - SPI
  -> 24-bit @ 250 SPS
  -> MCU + BLE / USB
  -> framed packets + S1 label
  -> eeg_httpd.py (port 8123, stdlib only)
  -> eeg_ledger_bridge.py (hash chain, append-only)
  -> ledger.jsonl + recording.csv / recording.edf
  -> eeg_falsifiers.py (flatline, rail, hum, drift, etc.)
  -> You - read the falsifiers before you believe the plot
```

No cloud required. Everything runs locally by default.

## Quickstart - 60 seconds, synthetic mode

```bash
git clone https://github.com/TaoishTechy/alien_eeg.git
cd alien_eeg
python3 eeg_httpd.py --synthetic --port 8123
# in another terminal:
python3 eeg_ledger_bridge.py --url http://127.0.0.1:8123/stream --out ./data/ledger_SYNTHETIC.jsonl --duration 30
python3 eeg_falsifiers.py --ledger ./data/ledger_SYNTHETIC.jsonl --report ./data/report.json
curl http://127.0.0.1:8123/health
```

See USAGE.md for real-hardware mode, recording checklists, and verification.

## Real-hardware mode

```bash
python3 eeg_httpd.py --port 8123 --serial /dev/ttyUSB0 --baud 115200 --gain 24 --sps 250
python3 eeg_ledger_bridge.py --url http://127.0.0.1:8123/stream --out ./data/ledger.jsonl
```

If the daemon cannot open the serial port, it exits with a clear error - it does NOT silently fall back to synthetic. You must pass --synthetic explicitly to get synthetic data.

## Falsifiers - trust, but verify

eeg_falsifiers.py does not prove your EEG is real. It tries to prove it is NOT:

- Flatline / dead channel
- Rail / clipping / ADC saturation
- Excess 50 / 60 Hz hum
- Drift / DC offset jump
- Dropouts / duplicate timestamps / jitter
- Improbable cross-channel correlation (short / shared lead)
- EMG / movement burst contamination
- Impedance out of range (if present)
- Synthetic-data leakage (synthetic flag in a real ledger)

A `pass` means: no falsifier fired. It does not mean: this is clean brain signal. Read the report, look at the raw trace, and re-check electrodes first.

## Safety + limits

- Research / education only. Not a medical device. Do not use for diagnosis, seizure detection, sleep staging for clinical use, or any safety-critical decision.
- Do not use while driving, operating machinery, or where a misreading could cause harm.
- Skin + electrodes: stop if you get irritation, pain, or rash. Clean electrodes per manufacturer guidance. Do not use broken / exposed wiring near skin.
- Battery / charging: use a protected cell, correct polarity, never charge unattended. Do not wear the board while charging unless your build is explicitly designed and tested for it.
- This system does not interpret your brain for you. All interpretations in CONTEXTUAL_INSIGHTS.md are educational, not medical.
- Privacy: EEG is sensitive biometric data. Recordings stay local by default. If you share a ledger, you are sharing biometric data - strip identifiers, get consent, think twice.

## Contributing

See CONTRIBUTING.md. Small, testable PRs win. Any change to S1, ledger format, or falsifiers must include tests + a CHANGELOG entry.

## License

MIT - see LICENSE. Hardware docs in this repo are shared under the same MIT terms unless a file says otherwise. Build at your own risk.

## Acknowledgements

Built on open EEG work from the wider community - OpenBCI, PiEEG, BrainFlow, and the many DIY EEG builders who published schematics, failures, and fixes. AlienEEG aims to be the cheapest honest 18-channel path, not a clone of any one of them.
