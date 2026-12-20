#!/usr/bin/env python3
"""
eeg_falsifiers.py — AlienEEG falsifier suite — v2.0.0
Stdlib only.

Tries to DISPROVE your signal. Pass = no falsifier fired.
Pass does NOT mean clean brain signal. It means no falsifier fired.

Checks (per channel + global):
  flatline, rail/clipping, dropout/jitter, drift, hum_50, hum_60,
  high_correlation (short/shared lead), emg_burst, synthetic_leakage,
  s1_invalid, hash_chain (via bridge verify — this file checks S1 fields only)

Usage:
  python3 eeg_falsifiers.py --ledger ./data/ledger.jsonl --report ./data/report.json
  python3 eeg_falsifiers.py --ledger ./data/ledger_SYNTHETIC.jsonl --report ./data/report.json --allow-synthetic
"""
import argparse, json, math, sys
from collections import defaultdict

VERSION="2.0.0"
BANDS={"delta":(0.5,4),"theta":(4,8),"alpha":(8,13),"beta":(13,30),"gamma":(30,45)}

def mean(x): return sum(x)/len(x) if x else 0.0
def stdev(x):
    if len(x)<2: return 0.0
    m=mean(x); return math.sqrt(sum((v-m)**2 for v in x)/len(x))
def goertzel(samples, sps, freq):
    # Power at freq via Goertzel. samples = list[float]
    if not samples: return 0.0
    n=len(samples); k=int(0.5 + n*freq/sps); w=2*math.pi*k/n
    cw=math.cos(w); coeff=2*cw; s0=s1=s2=0.0
    for v in samples:
        s0=v+coeff*s1-s2; s2=s1; s1=s0
    power=s1*s1+s2*s2-coeff*s1*s2
    return power/(n*n) if n else 0.0

def load(path):
    blocks=[]
    with open(path,"r",encoding="utf-8") as f:
        for line in f:
            if line.strip(): blocks.append(json.loads(line))
    return blocks

def run(blocks, allow_synthetic=False):
    if not blocks:
        return {"version":VERSION,"overall":"FAIL","reason":"no blocks","checks":[]}
    s1_0=blocks[0]["s1_label"]; chmap=s1_0["channel_map"]; sps=s1_0["sample_rate_hz"]; nch=len(chmap)
    # Flatten per channel
    per_ch=[[] for _ in range(nch)]
    timestamps=[]
    for b in blocks:
        timestamps.append(b["s1_label"]["timestamp_unix"])
        for row in b["samples"]:
            for c in range(nch):
                per_ch[c].append(float(row[c]))
    checks=[]
    def add(name, channel, status, detail, value=None):
        checks.append({"check":name,"channel":channel,"status":status,"detail":detail,"value":value})

    # Global: synthetic leakage
    synth_vals=set(b["s1_label"].get("synthetic") for b in blocks)
    if len(synth_vals)>1:
        add("synthetic_leakage","ALL","FAIL","mixed synthetic + real in one ledger")
    elif True in synth_vals and not allow_synthetic:
        add("synthetic_leakage","ALL","FAIL","ledger is synthetic - do not claim as real. Re-run with --allow-synthetic for test reports.")
    elif True in synth_vals and allow_synthetic:
        add("synthetic_leakage","ALL","PASS","synthetic correctly flagged, test mode")
    else:
        add("synthetic_leakage","ALL","PASS","all real, no synthetic flag")

    # Global: S1 + timestamp jitter
    for i,b in enumerate(blocks):
        s1=b["s1_label"]
        if s1.get("schema")!="alien_eeg.s1.v1":
            add("s1_invalid","ALL","FAIL",f"block {i} bad schema"); break
    else:
        add("s1_invalid","ALL","PASS","all blocks have valid S1 schema")
    if len(timestamps)>=2:
        diffs=[timestamps[i+1]-timestamps[i] for i in range(len(timestamps)-1)]
        # Expect ~1.0s per block (sps samples)
        jitter=stdev(diffs) if diffs else 0
        bad=sum(1 for d in diffs if abs(d-1.0)>0.25)
        add("dropout_jitter","ALL","FAIL" if bad>0 else "PASS",f"block interval jitter stdev={jitter:.3f}s bad_intervals={bad}/{len(diffs)}", value=jitter)

    # Per-channel
    for ci,ch in enumerate(chmap):
        x=per_ch[ci]; sd=stdev(x); mx=max(x) if x else 0; mn=min(x) if x else 0
        # flatline: stdev near zero OR >99% identical
        uniq=len(set(round(v,2) for v in x[:2000]))
        if sd < 0.1 or uniq < 5:
            add("flatline",ch,"FAIL",f"stdev={sd:.3f} uV uniq_first2000={uniq}", value=sd)
        else:
            add("flatline",ch,"PASS",f"stdev={sd:.2f} uV", value=sd)
        # rail: near ADC limits +-500 uV in our scaling, or >95% at same extreme
        rail_frac=sum(1 for v in x if abs(v)>=490)/len(x) if x else 0
        if rail_frac>0.01:
            add("rail",ch,"FAIL",f"railed {rail_frac*100:.1f}% samples", value=rail_frac)
        else:
            add("rail",ch,"PASS",f"railed {rail_frac*100:.2f}%", value=rail_frac)
        # drift: first vs last 10s mean diff
        if len(x)>sps*20:
            first=mean(x[:sps*10]); last=mean(x[-sps*10:])
            drift=abs(last-first)
            add("drift",ch,"FAIL" if drift>100 else "PASS",f"mean shift first10s vs last10s = {drift:.1f} uV", value=drift)
        # hum: Goertzel 50/60 on first 10s, compare to total power proxy
        seg=x[:sps*10]
        p50=goertzel(seg,sps,50.0); p60=goertzel(seg,sps,60.0); p10=goertzel(seg,sps,10.0)
        hum=max(p50,p60); hum_ratio=hum/(p10+1e-9)
        # Fail only if hum is BOTH large in absolute terms AND dominant vs alpha.
        # Ratio alone false-fires on channels with almost no alpha (e.g. F4/C4 in synthetic).
        # Real hum is tens of uV -> Goertzel power >> 2.0. Synthetic noise hum here is <0.5.
        is_hum = (hum>2.0 and hum_ratio>5.0)
        add("hum_50_60",ch,"FAIL" if is_hum else "PASS",f"hum={hum:.2f} hum/alpha={hum_ratio:.2f} (50Hz={p50:.2f} 60Hz={p60:.2f} 10Hz={p10:.2f})", value=hum_ratio)
        # EMG burst: high-frequency energy proxy - stdev of diff (derivative)
        diffs=[x[i+1]-x[i] for i in range(min(len(x)-1, sps*10))]
        dsd=stdev(diffs) if diffs else 0
        add("emg_burst_proxy",ch,"WARN" if dsd>25 else "PASS",f"diff stdev first10s={dsd:.1f} uV (high = possible EMG/movement)", value=dsd)

    # Correlation: pairwise, first 10s, warn if >0.95 (possible short)
    for i in range(nch):
        for j in range(i+1, nch):
            a=per_ch[i][:sps*10]; b=per_ch[j][:sps*10]
            if len(a)<100: continue
            ma, mb=mean(a), mean(b); sa, sb=stdev(a), stdev(b)
            if sa==0 or sb==0: continue
            corr=sum((a[k]-ma)*(b[k]-mb) for k in range(len(a)))/(len(a)*sa*sb)
            if abs(corr)>0.95:
                add("high_correlation",f"{chmap[i]}-{chmap[j]}","FAIL",f"corr={corr:.3f} - possible short / shared lead", value=corr)
    # If no high corr found, add one PASS
    if not any(c["check"]=="high_correlation" for c in checks):
        add("high_correlation","ALL","PASS","no pair >0.95 in first 10s")

    fails=[c for c in checks if c["status"]=="FAIL"]
    warns=[c for c in checks if c["status"]=="WARN"]
    overall="FAIL" if fails else "PASS"
    return {"version":VERSION,"overall":overall,"summary":{"total_checks":len(checks),"fail":len(fails),"warn":len(warns),"pass":len(checks)-len(fails)-len(warns)},
            "channel_map":chmap,"sample_rate_hz":sps,"blocks":len(blocks),"bands":BANDS,
            "checks":checks,
            "interpretation":"PASS = no falsifier fired. It does NOT mean clean brain signal. Read raw trace, check electrodes, replicate."}

def main():
    ap=argparse.ArgumentParser(description="AlienEEG falsifiers v2.0.0")
    ap.add_argument("--ledger", required=True)
    ap.add_argument("--report", default="./data/report.json")
    ap.add_argument("--allow-synthetic", action="store_true")
    a=ap.parse_args()
    try: blocks=load(a.ledger)
    except FileNotFoundError: print(f"ERROR: ledger not found {a.ledger}"); return 1
    report=run(blocks, allow_synthetic=a.allow_synthetic)
    with open(a.report,"w",encoding="utf-8") as f: json.dump(report,f,indent=2)
    print(f"[falsifiers] v{VERSION} overall={report['overall']} fail={report['summary']['fail']} warn={report['summary']['warn']} pass={report['summary']['pass']} -> {a.report}")
    for c in report["checks"]:
        if c["status"] in ("FAIL","WARN"):
            print(f"  {c['status']:4} {c['check']:20} {c['channel']:12} {c['detail']}")
    if report["overall"]=="FAIL":
        print("Do not trust this recording as-is. Fix electrodes / environment / wiring, re-record. Do not edit ledger.")
    return 0 if report["overall"]=="PASS" else 2

if __name__=="__main__": sys.exit(main())
