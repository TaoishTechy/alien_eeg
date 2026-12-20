# CONTEXTUAL INSIGHTS — What EEG Can / Cannot Tell You

> Educational only. Not medical advice. Not diagnosis. Do not use this file to interpret a recording as a health finding.

## 1. The core idea

EEG measures tiny voltage fluctuations at the scalp that reflect summed activity of many neurons, filtered through skull, skin, and electrodes. It is **fast** (millisecond timing) and **blurry in space** (centimeters, not millimeters). That tradeoff is the whole story.

AlienEEG gives you raw voltage vs time, per channel. Everything else — bands, ratios, maps — is derived. Derived is not measured. Treat derived numbers as hypotheses, not facts.

## 2. Bands — what they are, what they are not

Bands used in this repo (do not drift):
- Delta 0.5-4 Hz
- Theta 4-8 Hz
- Alpha 8-13 Hz
- Beta 13-30 Hz
- Gamma 30-45 Hz

### Alpha (8-13 Hz)
- Strongest over occipital / parietal when eyes closed and relaxed.
- Typically suppresses when eyes open or you engage visually.
- **Not:** a calm score, an IQ score, or a meditation grade. Alpha rises and falls with many things: drowsiness, visual input, attention, electrode contact.

### Theta (4-8 Hz)
- Rises with drowsiness, mind-wandering, some memory tasks.
- Frontal theta can rise with effortful focus in some paradigms.
- **Not:** proof of creativity, flow, or ADHD. Theta alone cannot diagnose anything.

### Beta (13-30 Hz)
- Associated with active thinking, muscle tension, alertness.
- Very easily contaminated by EMG (jaw, neck, forehead). A beta spike after you clench your jaw is muscle, not brain.
- **Not:** a focus meter. High beta + high EMG = noisy, not focused.

### Gamma (30-45 Hz)
- Small, fast, easily contaminated by EMG and mains noise.
- In scalp EEG, gamma is the easiest band to fake with muscle.
- **Not:** a consciousness meter. Do not build claims on gamma alone without EMG controls.

### Delta (0.5-4 Hz)
- Dominant in deep sleep. In awake adults, large delta often means movement, sweat drift, or electrode artifact.
- **Not:** a sleep stage by itself. Sleep staging needs EOG + EMG + full montage + trained scorer.

## 3. Common traps

### Trap 1: One number = one state
Alpha / theta ratio, beta / theta ratio, frontal asymmetry — all are **context-dependent**. Same number, different person, different day, different electrodes = different meaning. Never compare your ratio to a stranger's ratio and conclude something about yourself.

### Trap 2: Muscle looks like brain
EMG is 10-100x larger than EEG. Jaw clench, forehead tension, eye movement, neck movement, blinks — all show up. Frontal and temporal channels are most vulnerable. If your gamma jumps when you move, it is EMG until proven otherwise.

### Trap 3: Electrode problems look like brain
A loose electrode looks like huge drift, huge 50/60 Hz hum, or sudden jumps. A dry electrode looks like high impedance + noise. Fix the electrode first, interpret second.

### Trap 4: Eyes and blinks
Blinks create large frontal deflections. They are normal. Do not label every frontal spike as a brain event. Use EOG logic: if Fp1/Fp2 spike together with a blink you felt, it is a blink.

### Trap 5: Correlation is not a channel
If two channels are 99% correlated for the whole session, suspect a short, shared lead, or common reference problem — not telepathy, not synchrony. Check wiring.

### Trap 6: Synthetic data looks too clean
Real EEG is messy. If your trace is too perfect, too smooth, too periodic, check: did you accidentally run --synthetic? Is the ledger marked synthetic? Did a filter over-smooth it? Real > pretty.

## 4. What good practice looks like

1. **Eyes-open / eyes-closed baseline** — 60s each, same posture, no task. This is your control. Without it, you have no comparison.
2. **Event marks** — Write down when you blinked, moved, heard a noise, felt drowsy. A trace without events is hard to interpret.
3. **Replicate** — One session is anecdote. Three sessions, same protocol, same montage = pattern. One session, one spike = noise until replicated.
4. **Look at raw first** — Plot raw uV vs time before you look at band powers. If raw is railed / flat / hum-dominated, band powers are meaningless.
5. **Check falsifiers first** — Read report.json before you read band numbers.
6. **Compare within, not across** — Compare your eyes-closed vs your eyes-open, same day, same electrodes. Do not compare your alpha to a paper's alpha from a different system.

## 5. What AlienEEG is good for

- Learning how EEG works, hands-on
- BCI prototyping (P300, SSVEP, motor imagery) with full raw access
- Sleep / meditation research prototyping (with proper EOG/EMG + caution)
- Long, cheap, multi-channel recordings for personal science
- Teaching: show students what artifact looks like, not just clean textbook traces
- Building a ledger-backed dataset you can actually audit

## 6. What AlienEEG is NOT good for

- Diagnosis of epilepsy, ADHD, anxiety, depression, sleep disorders, concussion, or any condition
- Seizure detection or safety-critical monitoring
- Clinical sleep staging
- Lie detection, emotion reading, mind reading
- Any decision where a wrong reading could harm someone

If you want clinical answers, see a clinician with a medical-grade system.

## 7. A simple honest experiment (try this)

**Eyes-open / eyes-closed alpha test**

1. Sit still, eyes open, look at a fixed point, 60s. Mark event: eyes-open start/end.
2. Eyes closed, relaxed, 60s. Mark event.
3. Do NOT move, clench jaw, or talk.
4. Run falsifiers. If hum / drift fails, fix electrodes and redo.
5. Plot occipital channel (Oz / Pz) alpha power eyes-open vs eyes-closed.
6. Expected in many people: alpha higher eyes-closed. If you do NOT see it, that does NOT mean something is wrong with you — montage, electrodes, drowsiness, and individual differences all matter. Repeat on another day before concluding anything.

This is a learning experiment, not a test.

## 8. Terms to keep straight

- **uV** — microvolts. EEG is tens of uV. EMG is hundreds. Mains hum can be hundreds.
- **SPS** — samples per second. 250 SPS = one sample every 4 ms.
- **Impedance** — how well electrode contacts skin. Lower + balanced = better. High / unbalanced = noise + drift.
- **Reference / Bias** — EEG is differential. Every channel is (electrode - reference), with bias driving common-mode rejection. A bad reference ruins all channels.
- **Montage** — which physical electrode maps to which channel. Wrong montage = wrong brain map.
- **Artifact** — anything in the trace that is not brain: muscle, movement, blink, hum, sweat, electrode pop.
- **Falsifier** — a test that tries to disprove your signal. Pass = no falsifier fired. Not proof of clean brain signal.

## 9. Final rule

If a claim sounds too good — “this band proves you are focused / calm / gifted / ill” — it is too good. EEG is a noisy, context-dependent, artifact-prone window into brain activity. Respect it by checking electrodes, checking falsifiers, replicating, and staying humble about what one trace can say.
