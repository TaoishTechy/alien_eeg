# VALUE — AlienEEG vs Market

> Prices checked Dec 2026 against manufacturer stores + comparison pages. Prices move. Verify before you buy. All prices USD unless noted.

## Headline

AlienEEG v1.1 board BOM: **$102.85**
Used channels: **18** (24 hardware)
Cost per used channel: **$5.71**
Cost per hardware channel: **$4.29**

That is not a retail price. It is the cost of board parts in the BOM. It excludes PCB fab, assembly, enclosure, electrodes, cap/headband, cables, shipping, taxes, and your time.

Still, the comparison matters because the closest competitors are also boards, not headsets.

## Board-to-board (fairest comparison)

| System | Price | Channels | $ / ch | ADC | SPS | Raw data |
| --- | --- | --- | --- | --- | --- | --- |
| AlienEEG v1.1 BOM | $102.85 | 18 used / 24 HW | $5.71 | 24-bit ADS1299 x3 | 250 | Free, no sub |
| OpenBCI Cyton | $1,249 | 8 | $156.13 | 24-bit ADS1299 | 250 | Free GUI + BrainFlow |
| OpenBCI Cyton + Daisy | $2,499 | 16 | $156.19 | 24-bit ADS1299 | 250 / 125 (16ch) | Free GUI + BrainFlow |
| OpenBCI Ganglion | $624.99 | 4 | $156.25 | 24-bit MCP3912 | 200 | Free GUI + BrainFlow |
| PiEEG-8 | $425 | 8 | $53.13 | 24-bit ADS1299 | 250-16k | Free Python, LSL, OSC |

Notes:
- Cyton board alone needs electrodes / headband / cap - sold separately. A full Cyton system is more than $1,249.
- PiEEG-8 needs a Raspberry Pi (not included). Real cost = $425 + Pi.
- Ganglion needs a dongle for PC use, electrodes sold separately.

Ratios (board BOM vs board price):
- AlienEEG is ~12.1x cheaper than Cyton
- ~24.3x cheaper than Cyton + Daisy
- ~6.1x cheaper than Ganglion
- ~4.1x cheaper than PiEEG-8

## Finished headsets (different job, but what most people compare to)

| System | Price | Channels | $ / ch | Montage | Software cost |
| --- | --- | --- | --- | --- | --- |
| AlienEEG (if you finish it) | $102.85 BOM + extras | 18 | $5.71 BOM | Free | None for raw |
| Emotiv EPOC X | $1,199 headset / $1,599 + 1yr One | 14 | $85.64 / $114.21 | Fixed 14 | $588/yr after yr 1 |
| Neurosity Crown | $1,499 | 8 | $187.38 | Fixed 8 | None for raw / SDK |
| Muse S Athena | $474.99 | 4 | $118.75 | Fixed frontal/temporal | Headband only, no sub required |
| Emotiv Insight | $499 | 5 | $99.80 | Fixed 5 | Check plan for raw export |
| BrainBit | $529 | 4 | $132.25 | Fixed 4 | Check plan |
| g.tec Unicorn Hybrid Black | EUR 1,189 excl VAT/shipping (~$1,531 in one comparison) | 8 | ~EUR 148.63 | Fixed 8 | Paid dev modules extra |

3-year total cost of ownership (hardware + software, before shipping/tax):
- AlienEEG DIY: $102.85 BOM + your extras + $0 software = lowest, but + build time + no warranty
- Crown: $1,499
- Muse S Athena: $474.99
- Insight: $499 + check software tier
- EPOC X: $1,599 + $588 + $588 = $2,775 (if you keep Emotiv One)
- Cyton full system: $1,249 + headband/cap/electrodes = $1,600-$2,250+ realistic

## What the price does NOT tell you

**AlienEEG wins on:**
- Channels per dollar
- Free montage (wire any 10-20 positions)
- Raw 24-bit, no paywall
- Full audit trail (S1 + hash chain + falsifiers)
- Repairable / modifiable

**AlienEEG loses on:**
- Build time, bring-up risk, debugging
- No warranty, no support desk, no finished headset comfort
- No polished app, no cloud analysis
- You are the QA department

**Buy instead if:**
- You want zero build time -> PiEEG-8 (cheapest ready board) or Crown (cleanest finished headset for raw)
- You want meditation / sleep app polish -> Muse S Athena
- You want a large existing BCI ecosystem + paid support -> EPOC X / Cyton

**Build AlienEEG if:**
- You want max channels for min money
- You want to learn how EEG actually works
- You want raw data with no subscription
- You can solder, debug SPI, and read a falsifier report honestly

## Bottom line

On value per channel, AlienEEG is in a different league. On value per hour of your time, a finished headset wins if you cannot build. Both statements are true. Pick based on which cost you care about: money or time.
