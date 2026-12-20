# BOM - AlienEEG v1.1

> Board BOM: $102.85 - see BOM.csv for line-by-line.
> This is board parts only.

## What IS in $102.85
- 3x ADS1299 (the main cost)
- MCU (BLE + USB capable)
- Passives, regulators, crystal, connectors, SPI / I2C parts
- PCB-related board parts as listed in BOM.csv

## What is NOT in $102.85
- PCB fabrication
- Assembly / soldering / your time
- Enclosure / case
- Electrodes, cap, headband, gel / saline
- Cables, battery, charger
- Shipping, taxes, import fees

## How to use BOM.csv
- Columns: qty, reference, value / part, supplier, unit_price_usd, total_usd, notes
- Totals must sum to $102.85. If you substitute a part, update the CSV and note it in your build log.
- If a part is out of stock, do NOT substitute a different ADS1299 variant without checking pinout + SPI + gain table.

## Realistic all-in estimate (example, not a promise)
- Board BOM: $102.85
- PCB fab (small batch): $15-$40
- Electrodes + cap/headband: $30-$150 depending on wet/dry
- Battery + charger + enclosure + cables: $25-$60
- Realistic DIY total: ~$175-$350 before shipping/tax, plus your time.

That is still far below a $1,249 Cyton board alone, or a $1,499 Crown headset, but it is NOT $102.85 out-the-door. Be honest about that when you share the project.
