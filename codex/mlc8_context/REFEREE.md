# Referee record: mlc8_context

**Verdict: PASS-WITH-NOTES** (blind referee, batch 02)

* Question: Is MLc8's frequency/timing context consistent with the published UCLA interference interpretation, and is there a stationary line near 1725 MHz (2025 memo)?
* Headline: Interference was already the published interpretation; transmitter unknown; no stationary line at 1725 MHz stands out (static sums 0.006/0.747/0.850; max 5.03, matched or beaten by 11/16 and 11/18 comparison windows); drifting control recovered (158.58)
* Numbers rerun: Scratch copy: epochs.py -> EPOCHS.txt identical (channel spacing 2.8355 Hz, mid error 0.414 Hz vs 38.40 Hz opposite sign, 6141 Hz short of 1725 MHz, 2048 recovery 2045/2/1/1 in MEMO). Read ROUNDS.txt: 0 kHz row 0.0063/0.7465/0.8499, max 5.0271 (scan 37); positive control 158.5808 at -30 kHz; largest other window 5.8742
* Referee notes: compare.py cannot run (needs spectra.npy, not shipped), so MEMO.txt was not regenerated; rounds.py needs the 176 MiB round.npz (absent), so ROUNDS.txt and the "11 of 16 / 11 of 18" counts were not regenerated. As shipped `verify.sh` fails immediately: LOCAL_SHA is an empty file (shasum error); the working checksum list is `SHA` (all OK). The 1725 MHz null was prompted by the memo, exploratory, and window maxima have no probability calibration (stated). Wording does not claim a source. Note README quotes 158.58 (ROUNDS) while MEMO.txt lists 158.498 for the same scan at nominal slopes - different search grids, not an error.

## Staging

Excluded from this bundle (SHA256 of the original file given so it can be matched later):

* `spectra.npy` (12,583,040 bytes): binary array over 5 MB. SHA256 39eb305940d0a1376040200180b1de83cb47d9ed7176d9577c26cd7dac695f75

Checksum lists edited: the lines for the excluded files above were removed from `LOCAL_SHA`; all other lines are unchanged.

`LOCAL_SHA` listed only `spectra.npy`, so it is now empty.

No absolute local paths or personal details were found in the staged files; no text was scrubbed. Codex's findings and wording are unchanged.

## Amendment 3 (combined re-run)

Files added under Amendment 3 (from Codex's bundle, or its work folder where marked):

| file | bytes | SHA256 | source |
|---|---|---|---|
| `spectra.npy` | 12583040 | 39eb305940d0a1376040200180b1de83cb47d9ed7176d9577c26cd7dac695f75 | bundle |

Analysis by Codex (OpenAI) under Ricardo Pinho's direction; refereed blind by Claude (Anthropic) on 2026-12-15. Not peer reviewed.
