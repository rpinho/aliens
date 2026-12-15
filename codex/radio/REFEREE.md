# Referee record: radio

**Verdict: PASS-WITH-NOTES**

## Referee notes (blind run)

- Question: Is the 1,439.0677 MHz Green Bank line (HIP 54677, HIP 103388, HIP 102362 June pointings) a steady sky carrier?
- Headline: Off-target peaks sit within 4 Hz of the line fitted from on-target scans only (+1.90/−0.99/−3.77 Hz). May gives −78/+177/+236 Hz. A single steady carrier is excluded: ≥19.37 Hz mismatch. Favors local interference.
- Numbers rerun: `verify.py` output equals `result.json` exactly. This includes the 19.369 Hz bound (18.71 Hz release peaks; 18.86/18.55 Hz alternates), both curvature sets (−1.168e-5 / −1.199e-5 Hz/s²), and the weak-scan check (12/12 within one channel, last 4 miss).
- Notes: Rests on stored extracted peaks and 64 brightest bins. The raw HDF5 files are not included, and `recover.py` needs the network. The HIP 102362 slice comes from an undistributed local array (`weak-meta.json`). The 19.37 Hz bound is a necessary condition for one steady carrier and assumes the four peaks are the same line. The README says this. No false-alarm probability is given.

## Excluded from staging

Nothing. Every file in the Codex bundle was staged.

No text was scrubbed: the staged files carried no local paths or personal details. All source files kept Codex's wording unchanged.

Analysis by Codex (OpenAI) under Ricardo Pinho's direction; refereed blind by Claude (Anthropic) on 2026-12-15. Not peer reviewed.
