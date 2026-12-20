#!/usr/bin/env python3
"""
eeg_httpd.py — AlienEEG HTTP daemon — v2.0.0
Stdlib only. No pip install required.

Serves:
  GET /health    -> {"status":"ok", ...}
  GET /snapshot  -> one latest block + S1 label
  GET /stream    -> SSE / NDJSON, one block per line + S1 label
  GET /channels  -> channel map + gain + sps
  GET /config    -> daemon config (no secrets)

Every block carries an S1 label. No S1 = no trust.
Synthetic mode MUST be explicit: --synthetic. Real mode never silently
falls back to synthetic. If serial cannot be opened, exit with error.

S1 spec: docs/S1_LABEL_SPEC.md
Bands: Delta 0.5-4, Theta 4-8, Alpha 8-13, Beta 13-30, Gamma 30-45 Hz
"""
import argparse, collections, hashlib, json, math, random, threading, time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlparse

VERSION = "2.0.0"
DEFAULT_MAP = ["Fp1","Fp2","F7","F3","Fz","F4","F8","T7","C3","Cz","C4","T8","P7","P3","Pz","P4","P8","Oz"]
VALID_GAINS = [1,2,4,6,8,12,24]

def sha256_hex(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()

def make_s1(device_id, firmware, sps, gain, channel_map, timestamp, block_index, block_samples, synthetic, prev_hash, block_hash):
    return {
        "schema": "alien_eeg.s1.v1",
        "device_id": device_id,
        "firmware": firmware,
        "sample_rate_hz": int(sps),
        "gain": int(gain),
        "channel_map": list(channel_map),
        "channel_count_used": len(channel_map),
        "channel_count_hw": 24,
        "units": "uV",
        "timestamp_unix": float(timestamp),
        "block_index": int(block_index),
        "block_samples": int(block_samples),
        "synthetic": bool(synthetic),
        "falsifier_status": "not_run",
        "sha256_prev": prev_hash,
        "sha256_block": block_hash,
    }

def validate_s1(s1):
    if not isinstance(s1, dict): return False, "s1 not dict"
    if s1.get("schema") != "alien_eeg.s1.v1": return False, "bad schema"
    if not s1.get("device_id"): return False, "missing device_id"
    if s1.get("channel_count_used") != len(s1.get("channel_map", [])): return False, "channel_map length mismatch"
    if s1.get("units") != "uV": return False, "units must be uV"
    return True, "ok"

class Generator:
    """Generates blocks. Synthetic = clearly labelled test signal. Real = serial reader."""
    def __init__(self, device_id, firmware, sps, gain, channel_map, synthetic, serial_path=None, baud=115200):
        self.device_id=device_id; self.firmware=firmware; self.sps=sps; self.gain=gain
        self.channel_map=channel_map; self.synthetic=synthetic
        self.serial_path=serial_path; self.baud=baud
        self.block_index=0; self.prev_hash="0"*64; self.lock=threading.Lock()
        self.latest=None; self.running=True; self.queue=collections.deque(maxlen=200)
        self._rng=random.Random(12345)
        self._phase=0.0
        self._serial_file=None
        if not synthetic:
            if not serial_path:
                raise SystemExit("ERROR: real mode needs --serial /dev/ttyUSB0 (or use --synthetic for test mode)")
            try:
                # Try pyserial if present, else raw file open (Linux /dev/ttyUSB*)
                try:
                    import serial  # type: ignore
                    self._serial_file = serial.Serial(serial_path, baud, timeout=1)
                except ImportError:
                    self._serial_file = open(serial_path, "rb", buffering=0)
            except Exception as e:
                raise SystemExit(f"ERROR: cannot open serial {serial_path}: {e}. Not falling back to synthetic.")

    def _synthetic_block(self, timestamp):
        # 1 second block at sps. 18 ch. Alpha-ish 10 Hz on occipital, noise elsewhere.
        # Marked synthetic=True in S1. Never use for real claims.
        n=int(self.sps); nch=len(self.channel_map)
        samples=[]
        for i in range(n):
            t=i/self.sps
            row=[]
            for ch in range(nch):
                v = self._rng.gauss(0, 6.0)
                # alpha burst on Oz / Pz
                if self.channel_map[ch] in ("Oz","Pz","P3","P4"):
                    v += 12.0*math.sin(2*math.pi*10.0*(t+self._phase))
                if self.channel_map[ch] in ("Fp1","Fp2"):
                    # occasional blink-like deflection every ~4s
                    if int(self._phase) % 4 == 0 and i < 25:
                        v += 45.0*math.sin(math.pi*i/25.0)
                row.append(round(v, 3))
            samples.append(row)
        self._phase += 1.0
        return samples

    def _real_block(self, timestamp):
        # Real path: read framed lines from serial.
        # Expected line format (one sample per line): "t, v0, v1, ..., v17"
        # If device sends binary frames, replace this parser with your firmware frame parser.
        # This implementation is intentionally strict: malformed lines are dropped, not faked.
        n=int(self.sps); nch=len(self.channel_map)
        samples=[]
        if self._serial_file is None:
            raise RuntimeError("serial not open")
        # Read until we have n samples or timeout
        deadline=time.time()+5.0
        while len(samples) < n and time.time() < deadline:
            try:
                if hasattr(self._serial_file, "readline"):
                    raw=self._serial_file.readline()
                else:
                    raw=self._serial_file.read(256)
                if not raw: continue
                line=raw.decode("utf-8", errors="ignore").strip()
                if not line: continue
                parts=line.split(",")
                if len(parts) != nch+1: continue
                try:
                    vals=[float(x) for x in parts[1:]]
                except ValueError:
                    continue
                samples.append([round(v,3) for v in vals])
            except Exception:
                continue
        if len(samples) < n:
            # Pad with last value is WRONG - instead return what we have and let bridge flag dropout.
            # We keep block_samples = len(samples) so falsifiers see the dropout.
            pass
        return samples

    def next_block(self):
        ts=time.time()
        if self.synthetic:
            samples=self._synthetic_block(ts)
        else:
            samples=self._real_block(ts)
        payload=json.dumps({"samples": samples}, separators=(",",":")).encode()
        block_hash=sha256_hex(payload + self.prev_hash.encode())
        s1=make_s1(self.device_id, self.firmware, self.sps, self.gain, self.channel_map,
                   ts, self.block_index, len(samples), self.synthetic, self.prev_hash, block_hash)
        ok, why=validate_s1(s1)
        if not ok: raise RuntimeError(f"S1 validation failed: {why}")
        block={"s1_label": s1, "samples": samples}
        with self.lock:
            self.latest=block
            self.prev_hash=block_hash
            self.block_index+=1
            self.queue.append(block)
        return block

    def loop(self):
        # Keep latest fresh: generate 1 block per second (sps samples)
        interval=1.0
        while self.running:
            try:
                self.next_block()
            except Exception as e:
                print(f"[eeg_httpd] block error: {e}", flush=True)
            time.sleep(interval)

def make_handler(gen, config):
    class H(BaseHTTPRequestHandler):
        def log_message(self, *a, **k): pass
        def _send_json(self, obj, code=200):
            body=json.dumps(obj).encode()
            self.send_response(code); self.send_header("Content-Type","application/json")
            self.send_header("Content-Length", str(len(body))); self.end_headers(); self.wfile.write(body)
        def do_GET(self):
            p=urlparse(self.path).path
            if p=="/health":
                return self._send_json({"status":"ok","version":VERSION,"synthetic":gen.synthetic,
                    "device_id":gen.device_id,"sps":gen.sps,"gain":gen.gain,
                    "channel_count_used":len(gen.channel_map),"block_index":gen.block_index,
                    "timestamp_unix":time.time()})
            if p=="/channels":
                return self._send_json({"channel_map":gen.channel_map,"gain":gen.gain,"sps":gen.sps,"units":"uV"})
            if p=="/config":
                return self._send_json(config)
            if p=="/snapshot":
                for _ in range(20):
                    with gen.lock:
                        blk=gen.latest
                    if blk is not None: break
                    time.sleep(0.1)
                return self._send_json(blk)
            if p=="/stream":
                self.send_response(200); self.send_header("Content-Type","text/event-stream")
                self.send_header("Cache-Control","no-cache"); self.send_header("Connection","keep-alive"); self.end_headers()
                try:
                    while True:
                        blk=None
                        with gen.lock:
                            if gen.queue: blk=gen.queue.popleft()
                        if blk is None:
                            time.sleep(0.1); continue
                        line=("data: "+json.dumps(blk)+"\n\n").encode()
                        self.wfile.write(line); self.wfile.flush()
                except (BrokenPipeError, ConnectionResetError):
                    pass
                return
            return self._send_json({"error":"not found"}, 404)
    return H

def main():
    ap=argparse.ArgumentParser(description="AlienEEG HTTP daemon v2.0.0")
    ap.add_argument("--port", type=int, default=8123)
    ap.add_argument("--host", default="127.0.0.1")
    ap.add_argument("--synthetic", action="store_true", help="explicit synthetic test mode")
    ap.add_argument("--serial", default=None, help="e.g. /dev/ttyUSB0")
    ap.add_argument("--baud", type=int, default=115200)
    ap.add_argument("--gain", type=int, default=24, choices=VALID_GAINS)
    ap.add_argument("--sps", type=int, default=250)
    ap.add_argument("--device-id", default="alien_eeg_001")
    ap.add_argument("--firmware", default="v1.1")
    ap.add_argument("--channel-map", default=",".join(DEFAULT_MAP), help="comma-separated, length = used channels")
    args=ap.parse_args()
    chmap=[x.strip() for x in args.channel_map.split(",") if x.strip()]
    if not chmap: raise SystemExit("ERROR: empty channel_map")
    if args.synthetic and args.serial:
        print("WARNING: --synthetic with --serial: synthetic wins, serial ignored. Data will be marked synthetic=True.")
    gen=Generator(args.device_id, args.firmware, args.sps, args.gain, chmap, args.synthetic, args.serial, args.baud)
    config={"version":VERSION,"device_id":args.device_id,"firmware":args.firmware,"synthetic":args.synthetic,
            "sps":args.sps,"gain":args.gain,"channel_map":chmap,"serial":args.serial,"baud":args.baud}
    print(f"[eeg_httpd] v{VERSION} listening http://{args.host}:{args.port} synthetic={args.synthetic} sps={args.sps} gain={args.gain} ch={len(chmap)}")
    print(f"[eeg_httpd] S1 enforced. Synthetic={args.synthetic}. If synthetic, ledger must be *_SYNTHETIC.jsonl")
    t=threading.Thread(target=gen.loop, daemon=True); t.start()
    # No prime call here - loop thread is the sole producer.
    # A prime call here would race with the loop and fork the hash chain.
    httpd=ThreadingHTTPServer((args.host, args.port), make_handler(gen, config))
    try: httpd.serve_forever()
    except KeyboardInterrupt: print("\n[eeg_httpd] stopping")

if __name__=="__main__": main()
