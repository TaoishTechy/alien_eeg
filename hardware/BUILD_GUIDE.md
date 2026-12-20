# BUILD GUIDE - AlienEEG v1.1 (Summary)

> Full illustrated guide is a separate release asset: AlienEEG_18CH_Revised_Build_Guide_v1.1.pdf
> This file is the checklist version. Follow the PDF for schematics / layout.

## Specs to verify (do not drift)
- 18 used / 24 HW channels, 3x ADS1299, 24-bit, 250 SPS, gain 24 default
- Board 80 x 55 mm target, BLE + USB, ~22h runtime target
- Noise target at gain 24: ~1 uVpp / ~0.25 uVrms - verify per build, do not claim without measuring

## Build order
1. PCB - Order from BOM.csv + gerbers in release. Check ADS1299 footprint, SPI routing, analog/digital ground split.
2. Power - Regulators, decoupling, battery connector polarity. Measure rails with no chips powered if possible.
3. ADS1299 x3 - Solder, check SPI: each chip responds, config registers read back.
4. MCU - Flash firmware v1.1, test USB serial first, then BLE.
5. Bring-up - Run eeg_httpd.py --synthetic first (software), then real mode with shorted inputs (ADC chain), then electrodes on phantom / resistor, then on head.
6. Verify - Record 30s, run bridge --verify + falsifiers. If falsifiers fail, fix hardware, do not edit ledger.

## Wiring / montage
- Default map: Fp1,Fp2,F7,F3,Fz,F4,F8,T7,C3,Cz,C4,T8,P7,P3,Pz,P4,P8,Oz
- Reference + bias: place per PDF. Bad reference = bad all channels.
- Keep electrode leads short, twisted where possible, away from mains cables.

## Common build failures
- Solder bridge on ADS1299 (fine pitch) -> one chip dead / all channels flat
- Wrong gain table -> rail / too small signal
- SPI clock too fast / wrong mode -> garbage / no response
- Power noise -> 50/60 Hz hum dominates
- Battery polarity reversed -> damage. Double-check before first power.

## Safety
- Protected cell only. Correct polarity. Never charge unattended.
- No exposed wiring near skin. Enclose board before wearing.
- Stop if skin irritation, pain, or rash.
- Research / education only. Not a medical device.
