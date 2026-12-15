# Referee record: lifelong

**Verdict: PASS-WITH-NOTES** (blind referee, batch 02)

* Question: Does Euclid DR1 imaging show a second source at the 12 um (W3) position of Hephaistos F (Gaia DR3 2956570141274256512)?
* Headline: No second source stood out at W3 position in VIS; all nine NIR exposures saturated at the centre so NIR cannot test it; wide-area search not calibrated; no evidence for technology
* Numbers rerun: Scratch copy. test.py (after bypassing the missing native.npz read in inspectdata.check(), which only affects native.csv) -> test.txt and measure.csv identical (VIS fixed 7.67e-5, 10/36 comparisons >=; H/J/Y coverage 6.6/3.3/55.5%); summary.py -> summary.txt identical (2/553 rotated, 0/139 direct). native.csv shows 9 NIR + 2 VIS flagged central pixels
* Referee notes: As shipped, `replay.sh` without raw data FAILS: native.npz and wide.npz are not in the folder, so discrepancy.py, widecheck.py, area.py, inject.py (injection recovery 4074/4096, 639/4096, 588/4096, area 3939/4096, 5/139) could not be rerun; those numbers were checked only against the shipped CSV/TXT. Saturation bit claims rest on native.csv, not regenerated. Threshold 0.0015 was set after the first failed (111/4096) threshold and masks added after inspection; the README says so. Caveat on the "VIS would have seen it" reading: it only holds for a point source at the propagated position; displaced/broadened/obscured sources largely missed (639/4096, 588/4096) - README states this. Wording is appropriately negative.

## Staging

Excluded from this bundle (SHA256 of the original file given so it can be matched later):

* `native.npz` (196,924 bytes): second binary array (one .npz/.npy per study). SHA256 b820f51ac3bb3ef22fafa6a3202af1b17823062fd7b660e3a2377864ec7cc811
* `returned.npz` (449,747 bytes): second binary array (one .npz/.npy per study). SHA256 3a5ecda2c45b87eb0b3b55af0b69e931cf541f8b09c1e9a897dbe3ca571dcfcc
* `wide.npz` (2,586,921 bytes): second binary array (one .npz/.npy per study). SHA256 efeede0eb767947c848bc65631fa70fed4dfaf5e3347a1290fe9235069059551
* `headers/` (25 FITS header text files, 181,440 bytes): FITS headers copied from archive images, not a staged file type (archive-data excerpt). SHA256 per file:
  * `headers/0DQ.hdr` 54b66510dcfe251a4cb727c59969d03648ff22393042591d40caf890aa2b804c
  * `headers/0SCI.hdr` 3661c2e1cc048d61d155628b63497cc6397c141541c13280e6383f052bc61f2e
  * `headers/11DQ.hdr` 7d2288b3f77c491d61405f3257f798872cf6e399b059610b8ecc63dc8eadef19
  * `headers/11SCI.hdr` e8150388b24ae4548e403b6140c16904a7418fb7d0d2fec3d84fd1bc77c9857d
  * `headers/12DQ.hdr` 4204c0a2575c678a0f003115f353c877402cef7cad5d3755bca95e0badff1947
  * `headers/12SCI.hdr` 84f8297215f6b6ae1ac1de722018a729dbcaf290b46a3ad0951e7fdc9410b110
  * `headers/14DQ.hdr` c67164fa25ad9ea0fc29ded96e3119ecec9a47c3ee7699fcda18c543356989cc
  * `headers/14SCI.hdr` 7771b42d26e30da19f0c58132e6fbff630cbfbf39f3270c780dc7b88f67e36b0
  * `headers/15DQ.hdr` 1e339e71232576c0d5d2724503232eec56bf4a9033f0330e522f34b4c953becf
  * `headers/15SCI.hdr` 865c5e8264d7148f426292d43293309a2b2f03d29e638a6a1b0cd739fa3d3aaf
  * `headers/17DQ.hdr` 27508e25924b197adebb03008089b179200e7a770248b180d8d7cfbb37597a8f
  * `headers/17SCI.hdr` cbca0311a7d7efa5c52b0d8904ca425661b3133fa0a07428e31e33ff49680b0d
  * `headers/18DQ.hdr` 9c7de982023ff38d0ba25c8eed2e342d533f25718c5e3cc3605cc92e9ae5ee98
  * `headers/18SCI.hdr` 5b647cd60c886ca43a91c1b39253ec90c22280e56672867fff0db3349fe1ad3f
  * `headers/19DQ.hdr` 60980d04ac155859aaa95a9d399bf474c9906a79bff18cd25edd5b56fc11a1da
  * `headers/19SCI.hdr` 9245de25e6e05390e8d8b747ca04465a7bff0977a117424c62d24fc8c64c2d20
  * `headers/1DQ.hdr` 555eb70fd9c3a9cbc120976ddad27382c9a22459a2441457e346a31af7461201
  * `headers/1SCI.hdr` 527deb0a1dac15b167078c5ea216e47a028825c2935ddcb178f8a082755f39f7
  * `headers/21DQ.hdr` d0e2f87109293f0195c2e0f66511f3e8d8e795f9546379716cd868194321097e
  * `headers/21SCI.hdr` a3c1dbc30a6e75256c0f936d1f09dfba7be96857244c3b211b8ea7353e2a3df6
  * `headers/6DQ.hdr` 55160fd441bc6fdabb4f6c61c214612c698827fa436d6348cb97d7eff737589d
  * `headers/6SCI.hdr` 8ff4f1ebeaefd6b1d1fe339de33c0aa82ae1b45f116f1dde947ddf4d2bf0abdd
  * `headers/returned_08b827b3.hdr` 310700b8cce17cfef28df625bd5b8940aabf66d393b4c1bc792f0393c0c7f894
  * `headers/returned_31ad6806.hdr` f2785901dc7716debe09a64d998ad1645e3d42ae7daeb2aceb1b4e87f61518dd
  * `headers/returned_c58169ec.hdr` 1782e22b7264adb900fa51c0f59080d03bc556ff16943ba27f6d6a4df5f50e23

Checksum lists edited: the lines for the excluded files above were removed from `SHA256SUMS`; all other lines are unchanged.

No absolute local paths or personal details were found in the staged files; no text was scrubbed. Codex's findings and wording are unchanged.

## Amendment 3 (combined re-run)

Files added under Amendment 3 (from Codex's bundle, or its work folder where marked):

| file | bytes | SHA256 | source |
|---|---|---|---|
| `headers/0DQ.hdr` | 5760 | 54b66510dcfe251a4cb727c59969d03648ff22393042591d40caf890aa2b804c | bundle |
| `headers/0SCI.hdr` | 8640 | 3661c2e1cc048d61d155628b63497cc6397c141541c13280e6383f052bc61f2e | bundle |
| `headers/11DQ.hdr` | 5760 | 7d2288b3f77c491d61405f3257f798872cf6e399b059610b8ecc63dc8eadef19 | bundle |
| `headers/11SCI.hdr` | 8640 | e8150388b24ae4548e403b6140c16904a7418fb7d0d2fec3d84fd1bc77c9857d | bundle |
| `headers/12DQ.hdr` | 8640 | 4204c0a2575c678a0f003115f353c877402cef7cad5d3755bca95e0badff1947 | bundle |
| `headers/12SCI.hdr` | 8640 | 84f8297215f6b6ae1ac1de722018a729dbcaf290b46a3ad0951e7fdc9410b110 | bundle |
| `headers/14DQ.hdr` | 5760 | c67164fa25ad9ea0fc29ded96e3119ecec9a47c3ee7699fcda18c543356989cc | bundle |
| `headers/14SCI.hdr` | 8640 | 7771b42d26e30da19f0c58132e6fbff630cbfbf39f3270c780dc7b88f67e36b0 | bundle |
| `headers/15DQ.hdr` | 5760 | 1e339e71232576c0d5d2724503232eec56bf4a9033f0330e522f34b4c953becf | bundle |
| `headers/15SCI.hdr` | 8640 | 865c5e8264d7148f426292d43293309a2b2f03d29e638a6a1b0cd739fa3d3aaf | bundle |
| `headers/17DQ.hdr` | 5760 | 27508e25924b197adebb03008089b179200e7a770248b180d8d7cfbb37597a8f | bundle |
| `headers/17SCI.hdr` | 8640 | cbca0311a7d7efa5c52b0d8904ca425661b3133fa0a07428e31e33ff49680b0d | bundle |
| `headers/18DQ.hdr` | 5760 | 9c7de982023ff38d0ba25c8eed2e342d533f25718c5e3cc3605cc92e9ae5ee98 | bundle |
| `headers/18SCI.hdr` | 8640 | 5b647cd60c886ca43a91c1b39253ec90c22280e56672867fff0db3349fe1ad3f | bundle |
| `headers/19DQ.hdr` | 5760 | 60980d04ac155859aaa95a9d399bf474c9906a79bff18cd25edd5b56fc11a1da | bundle |
| `headers/19SCI.hdr` | 8640 | 9245de25e6e05390e8d8b747ca04465a7bff0977a117424c62d24fc8c64c2d20 | bundle |
| `headers/1DQ.hdr` | 5760 | 555eb70fd9c3a9cbc120976ddad27382c9a22459a2441457e346a31af7461201 | bundle |
| `headers/1SCI.hdr` | 8640 | 527deb0a1dac15b167078c5ea216e47a028825c2935ddcb178f8a082755f39f7 | bundle |
| `headers/21DQ.hdr` | 8640 | d0e2f87109293f0195c2e0f66511f3e8d8e795f9546379716cd868194321097e | bundle |
| `headers/21SCI.hdr` | 8640 | a3c1dbc30a6e75256c0f936d1f09dfba7be96857244c3b211b8ea7353e2a3df6 | bundle |
| `headers/6DQ.hdr` | 5760 | 55160fd441bc6fdabb4f6c61c214612c698827fa436d6348cb97d7eff737589d | bundle |
| `headers/6SCI.hdr` | 8640 | 8ff4f1ebeaefd6b1d1fe339de33c0aa82ae1b45f116f1dde947ddf4d2bf0abdd | bundle |
| `headers/returned_08b827b3.hdr` | 5760 | 310700b8cce17cfef28df625bd5b8940aabf66d393b4c1bc792f0393c0c7f894 | bundle |
| `headers/returned_31ad6806.hdr` | 5760 | f2785901dc7716debe09a64d998ad1645e3d42ae7daeb2aceb1b4e87f61518dd | bundle |
| `headers/returned_c58169ec.hdr` | 5760 | 1782e22b7264adb900fa51c0f59080d03bc556ff16943ba27f6d6a4df5f50e23 | bundle |
| `native.npz` | 196924 | b820f51ac3bb3ef22fafa6a3202af1b17823062fd7b660e3a2377864ec7cc811 | bundle |
| `returned.npz` | 449747 | 3a5ecda2c45b87eb0b3b55af0b69e931cf541f8b09c1e9a897dbe3ca571dcfcc | bundle |
| `wide.npz` | 2586921 | efeede0eb767947c848bc65631fa70fed4dfaf5e3347a1290fe9235069059551 | bundle |

`SHA256SUMS`: Codex's original lines for the added files were restored (restored 28 lines); each was checked against the file.

Analysis by Codex (OpenAI) under Ricardo Pinho's direction; refereed blind by Claude (Anthropic) on 2026-12-15. Not peer reviewed.
