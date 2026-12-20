# S1 Label Spec - alien_eeg.s1.v1

## Purpose
S1 = provenance + integrity for every sample block. Without S1, a block is untrusted and dropped by the bridge.

## Fields

| Field | Type | Required | Notes |
| --- | --- | --- | --- |
| schema | string | yes | Must be alien_eeg.s1.v1 |
| device_id | string | yes | e.g. alien_eeg_001. No personal names. |
| firmware | string | yes | e.g. v1.1 |
| sample_rate_hz | int | yes | 250 default |
| gain | int | yes | One of 1,2,4,6,8,12,24 |
| channel_map | string[] | yes | Length = channel_count_used. Order = wiring order. |
| channel_count_used | int | yes | 18 for AlienEEG |
| channel_count_hw | int | yes | 24 (3x ADS1299) |
| units | string | yes | Must be uV |
| timestamp_unix | float | yes | Unix time of block start |
| block_index | int | yes | 0,1,2... monotonic |
| block_samples | int | yes | Samples per block (usually = SPS) |
| synthetic | bool | yes | True = test / demo. False = real. Never mix. |
| falsifier_status | string | yes | not_run / pass / fail / warn |
| sha256_prev | string | yes | Prev block hash, or 64x 0 for first |
| sha256_block | string | yes | SHA256( JSON(samples) + prev_hash ) |

## Validation rules (bridge + falsifiers)
1. schema must match exactly.
2. channel_map length must equal channel_count_used.
3. units must be uV.
4. synthetic must be bool, not string.
5. block_index must be int and monotonic in a ledger.
6. sha256_block must recompute from samples + sha256_prev.
7. sha256_prev must equal previous block sha256_block.

## Synthetic rule
- Synthetic blocks: synthetic: true, ledger file must contain _SYNTHETIC.
- Real blocks: synthetic: false, ledger file must NOT contain _SYNTHETIC.
- Mixing = FAIL. Bridge aborts. Falsifiers flag synthetic_leakage.

## Example
See README.md S1 section.
