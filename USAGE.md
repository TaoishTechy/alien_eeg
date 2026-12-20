# USAGE — AlienEEG

> Start here if you want to build, run, record, and verify. README is the pitch. This is the checklist.

## 0. What you need

**Minimum to run software (no hardware):**
- Python 3.9+
- This repo
- A terminal

**Minimum to record real EEG:**
- AlienEEG board (v1.1 build, see hardware/BUILD_GUIDE.md)
- Electrodes + cap / headband / your own headset
- Electrode gel / saline if using wet electrodes
- USB cable + charged protected cell
- A computer with USB / BLE

**Recommended:**
- Impedance meter / impedance check in software
- Spare electrodes, alcohol wipes, cotton swabs
- Notebook for session notes (subject code, montage, conditions)

## 1. Install

```bash
git clone https://github.com/TaoishTechy/alien_eeg.git
cd alien_eeg
python3 --version  # 3.9+
# Core pipeline is stdlib-only. No pip install required.
# Optional: numpy / scipy / mne for analysis (not required for recording)
# pip install -r requirements.txt
```

Check the scripts parse:

```bash
python3 -m py_compile eeg_httpd.py eeg_ledger_bridge.py eeg_falsifiers.py
python3 eeg_httpd.py --help
python3 eeg_ledger_bridge.py --help
python3 eeg_falsifiers.py --help
```

## 2. Synthetic test (do this first, every time you update)

```bash
# Terminal 1
python3 eeg_httpd.py --synthetic --port 8123

# Terminal 2
curl http://127.0.0.1:8123/health
curl http://127.0.0.1:8123/snapshot | head -c 1000

# Terminal 3 - 30s synthetic recording
python3 eeg_ledger_bridge.py --url http://127.0.0.1:8123/stream --out ./data/ledger_SYNTHETIC.jsonl --duration 30

# Falsifiers - synthetic should be flagged as synthetic, not as real
python3 eeg_falsifiers.py --ledger ./data/ledger_SYNTHETIC.jsonl --report ./data/report_SYNTHETIC.json
cat ./data/report_SYNTHETIC.json
```

If synthetic fails, do not go to hardware. Fix software first.

## 3. Hardware check (before you put it on a head)

1. Visual: no solder bridges, no cracked traces, correct polarity on battery connector.
2. Power off: measure resistance across power rails - should NOT be a short.
3. Power on, no electrodes: daemon should start, ` /health ` should return `ok`, channels should show noise / rail, not flat zero.
4. Short test (with care): short inputs per BUILD_GUIDE - you should see near-zero, low-noise trace. This proves the ADC chain, not the electrodes.
5. Electrode check: place electrodes on a test resistor / phantom if you have one. Do NOT test on a person until steps 1-4 pass.

## 4. Real recording

### 4.1 Prep

- Clean skin with alcohol wipe, let dry.
- Apply electrodes per your montage. Write down the montage - exactly which label went where.
- Use the SAME channel_map in the daemon as your physical wiring. If you wired Fp1 to CH0, the map must say Fp1 at index 0.
- Check impedance. Aim for low and balanced. If one channel is 10x the others, reseat it.

### 4.2 Start

```bash
# Terminal 1 - REAL mode. No --synthetic.
python3 eeg_httpd.py --port 8123 --serial /dev/ttyUSB0 --baud 115200 --gain 24 --sps 250 --device-id alien_eeg_001

# Terminal 2 - REAL ledger. No _SYNTHETIC in the name.
python3 eeg_ledger_bridge.py --url http://127.0.0.1:8123/stream --out ./data/ledger.jsonl

# Terminal 2 alternative - fixed duration
python3 eeg_ledger_bridge.py --url http://127.0.0.1:8123/stream --out ./data/ledger.jsonl --duration 300
```

Watch the first 30 seconds live:
- All channels moving, none flatlined?
- No channel railed at + / - full scale?
- 50/60 Hz hum not dominating? (check falsifier report after)
- Eye blinks visible in frontal channels? Good sign.
- Jaw clench shows as burst in temporal channels? That is EMG, not brain - note it.

### 4.3 Session notes (do this every time)

Create `data/session_YYYY-MM-DD_HHMM_NOTES.md`:

```
Subject code: S01 (no names in ledger)
Montage / channel_map: [...]
Electrodes: wet Ag/AgCl / dry / saline
Impedance notes: ...
Conditions: eyes open / eyes closed / task
Events: [timestamp, what happened]
Issues: [loose electrode, movement, phone nearby]
```

Ledger holds samples. Notes hold meaning. One without the other is weak.

### 4.4 Stop

- Ctrl+C the bridge first (it flushes + finalizes hash chain)
- Then Ctrl+C the daemon
- Verify immediately (next section). Do not wait a week.

## 5. Verify - every recording

```bash
# 1. Verify hash chain - any edit breaks this
python3 eeg_ledger_bridge.py --verify --ledger ./data/ledger.jsonl

# 2. Run falsifiers
python3 eeg_falsifiers.py --ledger ./data/ledger.jsonl --report ./data/report.json
cat ./data/report.json

# 3. Export for analysis
python3 eeg_ledger_bridge.py --export-csv ./data/ledger.jsonl --csv ./data/recording.csv
python3 eeg_ledger_bridge.py --export-edf ./data/ledger.jsonl --edf ./data/recording.edf
```

**Do not trust a recording where:**
- `verify` fails
- `synthetic: true` appears in a real ledger
- Any channel is flat for the whole session
- Any channel is railed for >1% of samples
- Falsifier report says `FAIL` and you cannot explain why

Fix the electrodes / wiring / environment, re-record. Do not edit the ledger to hide it.

## 6. HTTP API

Daemon runs on port 8123 by default.

| Endpoint | What it does |
| --- | --- |
| `GET /health` | `{"status":"ok", "synthetic":bool, "sps":250, ...}` |
| `GET /snapshot` | One latest block, with S1 label |
| `GET /stream` | Server-sent events, one JSON block per line, with S1 label |
| `GET /channels` | Channel map + gain + SPS |
| `GET /config` | Current daemon config (no secrets) |

Example:

```bash
curl http://127.0.0.1:8123/health
curl http://127.0.0.1:8123/channels
```

## 7. Montages

Default 18-channel map in code:

```
["Fp1","Fp2","F7","F3","Fz","F4","F8","T7","C3","Cz","C4","T8","P7","P3","Pz","P4","P8","Oz"]
```

You can pass a custom map:

```bash
python3 eeg_httpd.py --synthetic --channel-map Fp1,Fp2,F3,F4,C3,C4,P3,P4,O1,O2,Fz,Cz,Pz,Oz,T7,T8,P7,P8
```

Rule: **channel_map length must equal channel_count_used.** If you change wiring, change the map. If you change the map, write it in session notes.

## 8. Troubleshooting

| Symptom | Check first |
| --- | --- |
| Daemon exits, serial not found | Cable, port name, permissions (dialout / uucp group on Linux), baud |
| All channels flat zero | Power, SPI, ADS1299 config, S1 gain / SPS mismatch |
| One channel flat | That electrode, that wire, that ADS1299 input |
| All channels railed | Gain too high, DC offset, short, reference / bias disconnected |
| Huge 50/60 Hz hum | Reference + bias, ground, mains nearby, cable routing, shielding |
| Dropouts / jitter | USB / BLE link, buffer size, CPU load, cable |
| Ledger verify fails | File was edited / truncated / mixed synthetic + real - do not mix |
| Falsifier: high correlation | Shared lead / short between channels, common reference problem |

## 9. Data hygiene

- Never mix synthetic and real in one ledger.
- Never edit `ledger.jsonl` by hand. Export a copy, edit the copy.
- Keep raw ledger + report + session notes together.
- Back up raw ledger before any analysis.
- Strip names / identifiers before sharing. EEG is biometric.

## 10. What NOT to do

- Do not claim a recording proves a diagnosis.
- Do not use this to drive a vehicle, machine, or medical decision.
- Do not wear while charging unless your build is explicitly tested for it.
- Do not share a ledger with names in the filename.
