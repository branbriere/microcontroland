# Incidents and corrections log

[Français](registre-incidents.md) · **English**

This log records the technical incidents that affect the data, and the corrections. Raw files are never modified: this log explains them, it does not replace them. Times are in UTC (Paris time = UTC + 2 in October 2026). A cause is written as established only if it has been verified; otherwise it is marked "not established".

Opened on 19 October 2026. To report an incident or an error: open an issue on the repository.

## Incidents

### INC-001 — Missing region responses, 16 October 2026
- **Period:** ticks 169 to 190 (16 Oct, from 21:00 UTC the day before to 18:00 UTC).
- **Observed in the data:** 43 `null` region-hours in `quotidien/2026-10-16.json`, spread across all six regions. At ticks 180, 182 and 184 (08:00, 10:00 and 12:00 UTC), no region responded. No missing hour (`heuresManquantes` empty); `paquetsPerdus` = 0 in the last hour.
- **Cause:** not established.

### INC-002 — Gateway internet connection lost, 16 October 2026
- **Period:** roughly 15:00 to 17:50 UTC (home internet router failure).
- **Effect:** newspaper edition 8 was built at 18:00 UTC without a connection, then published after the gateway was restarted (website commit at 21:15 UTC). The raw file for 16 Oct, generated at 18:00:05 UTC, was published at 21:16 UTC. The country runs on local radio: no hour is missing from that day's file.
- **Cause:** failure of the internet router, observed by the author.

### INC-003 — Barrage region silent, 16-17 October 2026
- **Period:** from tick 189 (16 Oct, 17:00 UTC) to tick 215 (17 Oct, 19:00 UTC), i.e. 27 consecutive hours. Irregular responses before (ticks 180 to 187). Back at tick 216 (17 Oct, 20:00 UTC), after a manual restart of the board.
- **Observed in the data:** Barrage is `null` for 24 hours out of 24 in `quotidien/2026-10-17.json`. During this period the gateway counts only 5 regions: a word stays shared only if those 5 regions agree. Shared words go from 7 (16 Oct) to 6 (17 Oct).
- **Cause:** not established (the gateway no longer received responses from the board; whether it was off or its messages were lost is unknown).
- **For the studies:** missing responses can delay the stages that depend on the number of shared words.

## Corrections

### COR-001 — Whitened bit rate of the Eye, 29 November 2026

- **Files:** `oeil/README.md` and `oeil/README.en.md` (published on 29 Nov 2026 around 15:10 UTC).
- **Error:** the rate after whitening was given as "~115 whitened bits/s". This was wrong by a factor of 8.
- **Correct value:** the sketch (`Oeil_Solo-v0.1.7.ino`) condenses each block of 8,192 raw bits into 256 bits with SHA-256, a ratio of 32. In `oeil/releves/releve-2026-11-29-1534.jsonl`, the median gap between two blocks (`ms` field) is 17.8 s: 458 raw bits per second, hence **about 14.3 whitened bits per second**.
- **Method:** rate = number of blocks × bits per block ÷ time between the first and last block of one series. The published runs z (+1.17) uses the NIST SP 800-22 runs test formula; the exact Wald-Wolfowitz formula gives +1.16. The difference comes from the formula and changes nothing.
- **Effect:** none on the records or the tests. Both READMEs are corrected on 6 Dec 2026 with a pointer here, and `oeil/SHA256SUMS` is updated for them.
- **Found by:** Claude on 29 Nov 2026, while preparing the Eye's Wi-Fi upload; confirmed by an external audit note forwarded by Bran on 6 Dec 2026.
