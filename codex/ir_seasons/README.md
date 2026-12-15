# Can we claim the excess grew?

**No.** D5/D4 changed by +5.7–6.5%, below the required 10%. D6/D4 changed by +13.4–15.3%, but some ordinary comparison stars had equally large or larger changes. This result concerns the variation of two ratios over time. A broad long-wavelength excess is present in all three seasons.

The two outer seasons are MJD <61000 and ≥61200. See PLAN.md and AMENDMENT.md. The first test stopped at 3,080/4,096 recoveries. The revised model shares a smooth per-band spectrum across seasons, allowing a vertical shift. Of 96 field references, 94 were eligible. The revised test recovered 3,991/4,096 artificial 25% color increases, with zero flags in 4,096 draws each for random, noisy and scrambled controls. The common model can suppress real changes in spectral shape. The artificial signals are added to ratios and omit detector calibration errors. A fixed 4500 K plus 70 times 800 K model sampled at these wavelengths produced under 0.2% apparent variation. Other shapes, changes in calibration or a varying blend can give different results.

Run `python3 -B replay.py` with NumPy (tested with 2.5.5). The comparison selection and measurements are from ir_broad. No geographic or physical association follows from the colors.
