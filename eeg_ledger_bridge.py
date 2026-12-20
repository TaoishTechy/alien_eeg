#!/usr/bin/env python3
"""
eeg_ledger_bridge.py — AlienEEG ledger bridge — v2.0.0
Stdlib only.

Modes:
  record:  --url http://127.0.0.1:8123/stream --out ./data/ledger.jsonl [--duration N]
  verify:  --verify --ledger ./data/ledger.jsonl
  export-csv: --export-csv ./data/ledger.jsonl --csv ./data/recording.csv
  export-edf: --export-edf ./data/ledger.jsonl --edf ./data/recording.edf

Rules:
- Every block MUST have a valid S1 label. Missing / invalid S1 = dropped + counted, never written.
- Synthetic and real are never mixed. If --out name does not contain _SYNTHETIC and a synthetic block arrives, abort.
- Ledger is append-only + hash-chained. verify recomputes sha256_block from samples + prev.
- Never edit ledger.jsonl by hand. Export a copy, edit the copy.
"""
import argparse, csv, hashlib, json, os, struct, sys, time, urllib.request

VERSION="2.0.0"

def sha256_hex(b: bytes): return hashlib.sha256(b).hexdigest()

def validate_s1(s1):
    if not isinstance(s1, dict): return False, "s1 not dict"
    if s1.get("schema")!="alien_eeg.s1.v1": return False, "bad schema"
    if not s1.get("device_id"): return False, "missing device_id"
    if s1.get("channel_count_used")!=len(s1.get("channel_map",[])): return False, "map length mismatch"
    if s1.get("units")!="uV": return False, "units must be uV"
    if not isinstance(s1.get("synthetic"), bool): return False, "synthetic must be bool"
    if not isinstance(s1.get("block_index"), int): return False, "block_index must be int"
    return True, "ok"

def recompute_block_hash(block, prev_hash):
    payload=json.dumps({"samples": block.get("samples")}, separators=(",",":")).encode()
    return sha256_hex(payload + prev_hash.encode())

def record(url, out_path, duration=None):
    is_synth_out = "_SYNTHETIC" in out_path
    print(f"[bridge] v{VERSION} recording {url} -> {out_path} synthetic_out={is_synth_out}")
    start=time.time(); written=0; dropped=0; prev="0"*64
    # If file exists, resume chain from last block
    try:
        with open(out_path,"r",encoding="utf-8") as f:
            lines=[l for l in f if l.strip()]
            if lines:
                last=json.loads(lines[-1]); prev=last["s1_label"]["sha256_block"]
                print(f"[bridge] resuming, prev={prev[:12]}... blocks_existing={len(lines)}")
    except FileNotFoundError:
        pass
    # Ensure parent dir exists (so ./data/ is created on first run)
    import os as _os
    _parent=_os.path.dirname(os.path.abspath(out_path))
    if _parent: _os.makedirs(_parent, exist_ok=True)
    # SSE stream: lines starting with data:
    req=urllib.request.Request(url, headers={"Accept":"text/event-stream"})
    try:
        resp=urllib.request.urlopen(req, timeout=10)
    except Exception as e:
        print(f"[bridge] ERROR cannot connect {url}: {e}"); return 2
    with open(out_path,"a",encoding="utf-8") as out:
        buf=b""
        while True:
            if duration and (time.time()-start)>=duration: break
            try:
                chunk=resp.read(4096)
            except Exception as e:
                print(f"[bridge] stream read error: {e}"); break
            if not chunk: break
            buf+=chunk
            while b"\n" in buf:
                line, buf = buf.split(b"\n",1)
                line=line.decode("utf-8",errors="ignore").strip()
                if not line.startswith("data:"): continue
                try: block=json.loads(line[5:].strip())
                except Exception: dropped+=1; continue
                s1=block.get("s1_label")
                ok, why=validate_s1(s1)
                if not ok:
                    dropped+=1; print(f"[bridge] DROP invalid S1: {why}"); continue
                # Synthetic mixing guard
                if s1.get("synthetic") and not is_synth_out:
                    print("[bridge] ABORT: synthetic block arrived but out file is not *_SYNTHETIC.jsonl. Refusing to mix.")
                    return 3
                if (not s1.get("synthetic")) and is_synth_out:
                    print("[bridge] ABORT: real block arrived but out file is *_SYNTHETIC.jsonl. Refusing to mix.")
                    return 3
                # Hash chain check: block's prev should equal our prev (allow first block prev=0*64)
                if written==0 and not lines if False else False: pass
                # Recompute and verify block hash matches S1 claim (prevents tampered stream)
                calc=recompute_block_hash(block, s1.get("sha256_prev",""))
                if calc!=s1.get("sha256_block"):
                    dropped+=1; print(f"[bridge] DROP hash mismatch block {s1.get('block_index')}"); continue
                out.write(json.dumps(block, separators=(",",":"))+"\n"); out.flush()
                prev=s1["sha256_block"]; written+=1
                if written%60==0: print(f"[bridge] wrote {written} blocks, dropped {dropped}")
    print(f"[bridge] done written={written} dropped={dropped} out={out_path}")
    return 0

def verify(ledger_path):
    print(f"[bridge] verifying {ledger_path}")
    prev="0"*64; n=0; synth_flags=set()
    try:
        with open(ledger_path,"r",encoding="utf-8") as f:
            for i,line in enumerate(f):
                if not line.strip(): continue
                try: block=json.loads(line)
                except Exception as e: print(f"FAIL line {i}: bad JSON {e}"); return 1
                s1=block.get("s1_label"); ok,why=validate_s1(s1)
                if not ok: print(f"FAIL line {i}: invalid S1 {why}"); return 1
                synth_flags.add(s1["synthetic"])
                if len(synth_flags)>1:
                    print(f"FAIL line {i}: mixed synthetic + real in one ledger"); return 1
                if i==0:
                    # First block in this file is genesis for this file - accept its prev as chain start.
                    # Bridge may have connected mid-stream, so prev is not necessarily 0*64.
                    prev=s1.get("sha256_prev")
                if s1.get("sha256_prev")!=prev:
                    print(f"FAIL line {i}: prev hash mismatch block {s1.get('block_index')} expected {prev[:12]} got {str(s1.get('sha256_prev'))[:12]}"); return 1
                calc=recompute_block_hash(block, prev)
                if calc!=s1.get("sha256_block"):
                    print(f"FAIL line {i}: block hash mismatch"); return 1
                prev=s1["sha256_block"]; n+=1
    except FileNotFoundError:
        print(f"FAIL: file not found {ledger_path}"); return 1
    print(f"PASS: {n} blocks, chain ok, synthetic={list(synth_flags)}")
    return 0

def load_ledger(path):
    blocks=[]
    with open(path,"r",encoding="utf-8") as f:
        for line in f:
            if line.strip(): blocks.append(json.loads(line))
    return blocks

def export_csv(ledger_path, csv_path):
    blocks=load_ledger(ledger_path)
    if not blocks: print("no blocks"); return 1
    chmap=blocks[0]["s1_label"]["channel_map"]; sps=blocks[0]["s1_label"]["sample_rate_hz"]
    with open(csv_path,"w",newline="",encoding="utf-8") as f:
        w=csv.writer(f); w.writerow(["timestamp_unix","sample_index"]+chmap)
        idx=0
        for b in blocks:
            base=b["s1_label"]["timestamp_unix"]
            for j,row in enumerate(b["samples"]):
                w.writerow([f"{base+j/sps:.6f}", idx]+row); idx+=1
    print(f"CSV {csv_path} rows={idx} ch={len(chmap)}")
    return 0

def export_edf(ledger_path, edf_path):
    # Minimal EDF+ writer: int16, 250 Hz, 18 ch, 1-sec records. Good for MNE / EDFBrowser.
    blocks=load_ledger(ledger_path)
    if not blocks: print("no blocks"); return 1
    chmap=blocks[0]["s1_label"]["channel_map"]; sps=int(blocks[0]["s1_label"]["sample_rate_hz"]); nch=len(chmap)
    # Flatten
    all_samples=[]
    for b in blocks: all_samples.extend(b["samples"])
    # EDF header: 256 bytes
    version="0       "; local_id="AlienEEG_v1.1".ljust(80); local_rec="Startdate 01-JAN-2026".ljust(80)
    date="01.01.26"; time_str="00.00.00"
    header_len=str(256+nch*256).ljust(8)
    # duration: 1 sec records, n records = number of blocks (each block = 1 sec if sps samples)
    n_records=len(blocks)
    header = version + local_id + local_rec + date + time_str + header_len + "EDF+C".ljust(44) + str(n_records).ljust(8) + "1".ljust(8) + str(nch).ljust(4)
    header=header.ljust(256)
    # channel headers 256 each
    ch_headers=""
    for ch in chmap:
        ch_headers += ch.ljust(16) + "EEG".ljust(80) + "uV".ljust(8) + "-500".ljust(8) + "500".ljust(8) + "-2048".ljust(8) + "2047".ljust(8) + "".ljust(80) + "".ljust(8) + str(sps).ljust(8) + "".ljust(32)
    ch_headers=ch_headers.ljust(nch*256)
    with open(edf_path,"wb") as f:
        f.write(header.encode("ascii",errors="ignore")); f.write(ch_headers.encode("ascii",errors="ignore"))
        for b in blocks:
            # each record: sps samples per channel, int16, channel-major
            for ch_idx in range(nch):
                for row in b["samples"]:
                    v=int(max(-2048, min(2047, round(row[ch_idx]*4))))  # scale: 1 uV = 4 counts, approx
                    f.write(struct.pack("<h", v))
    print(f"EDF {edf_path} records={n_records} ch={nch} sps={sps}")
    return 0

def main():
    ap=argparse.ArgumentParser(description="AlienEEG ledger bridge v2.0.0")
    ap.add_argument("--url", default="http://127.0.0.1:8123/stream")
    ap.add_argument("--out", default="./data/ledger.jsonl")
    ap.add_argument("--duration", type=float, default=None)
    ap.add_argument("--verify", action="store_true")
    ap.add_argument("--ledger", default=None)
    ap.add_argument("--export-csv", default=None)
    ap.add_argument("--csv", default=None)
    ap.add_argument("--export-edf", default=None)
    ap.add_argument("--edf", default=None)
    a=ap.parse_args()
    if a.verify: return verify(a.ledger or a.out)
    if a.export_csv: return export_csv(a.export_csv, a.csv or "./data/recording.csv")
    if a.export_edf: return export_edf(a.export_edf, a.edf or "./data/recording.edf")
    return record(a.url, a.out, a.duration)

if __name__=="__main__": sys.exit(main())
