# Referee report: ir_nullsed

**Final verdict (Amendment 3): PASS-WITH-NOTES** (see the Amendment 3 section below; the earlier verdict is kept for the record).

**Verdict: FAIL**

**Question.** Can an ordinary reddened single star, or a stellar pair, reproduce Hestia-2's SPHEREx rise (D5/D3 and D6/D3) while still matching its Gaia BP−RP and 2MASS J−Ks colours?

**Headline.** The tested reddened single stars miss the infrared rise once they must match the optical and near-IR anchors. Only 889 of 74,340 models fit the three SPHEREx ratios alone, and all of those need E(B−V) ≥ 0.70 and miss an anchor by ≥ 0.717 mag. No claim of technology or physical association is made.

**Numbers rerun.** `replay.sh` stops at its first step, the input-hash check: `FileNotFoundError: raw/ckm10_10000.fits`. Of 108 hashed inputs, 14 are present and match. The other 94 are missing: every ATLAS9 `raw/ck*.fits` file and `raw/vega.fits`. So `physics.py`, `binary.py`, `audit.py` and `tests.py` cannot run. Not rerun. I did read the shipped tables, `holdout_single.csv`, `single_gate.csv`, `binary_gate.csv`, `secondary.csv` and `toy_mixtures.csv`, and they agree with the README: 4,008 models and 1.861/2.324 quotients; 6,564 and 1.392/1.661; Planck 661 and 1.807; 889/74,340 with E(B−V) 0.70 and anchor error 0.717; 4,014 vs 4,008 models within 1e-6; 15 of 30 mixtures feasible; recovery 95.85% and 4.04%; 94 and 85 controls with zero flags.

**Referee notes.** (1) The claim cannot be recomputed from this folder. The README says the replay "uses only bundled files", but the stellar-atmosphere grid and the Vega reference are missing. The ATLAS9 and Vega download steps are not in `get.py`, per `SOURCES.md` and the README. (2) The tables are internally consistent. The anchor-relevance caveat is stated in the README. If the missing inputs were restored, I'd expect a PASS-WITH-NOTES, but I can't confirm that. (3) The README's own caveats should stay: results depend on whether the 2000 to 2012 optical and 2MASS anchors describe the 2025 to 2026 SPHEREx state, and the companion test clears its margin by only 0.081 mag. (4) The smooth/aperture method recovers 4.04% of ratio-1 injections, so it is insensitive there.

## Amendment 1 restage

The first blind pass gave **FAIL (headline not reproducible here)**: `binary.py open` runs and leaves binary.json/holdout_binary.csv byte-identical. `physics.py field/open`, `audit.py` and 3 of 5 `tests.py` FAIL: field.csv, raw/vega.fits and the ATLAS9 `raw/ck*.fits` grids (most files in SOURCE_SHA256.txt) are not shipped, so the single-star model grids, 94-control gate and 74,340-model scan cannot be rerun. Checked by hand from shipped outputs: holdout_single.csv (4008 models, 1.861/2.324; extended 6564, 1.392/1.661), secondary.csv (4014; unrestricted 74,340 with 889 fitting, min E(B−V) 0.70, min anchor error 0.717), single_gate.csv (94 stars, 0 positive). Target ratios D4/D5/D6 to D3 = 1.185/1.776/2.125 were independently recomputed from ir_broad/object.csv and agree.

That failure was caused only by staging leaving out a file the claim rests on, so `field.csv` was restaged from Codex's bundle (one result file, under 5 MB; study under the 10 MB cap) and the study was refereed blind again, once. The verdict above is from that second pass.

It stays a FAIL: the remaining missing inputs are FITS reference/archive files (and, for lifeanchor, an npz over 5 MB), which the staging rules exclude and Amendment 1 does not cover.

## What was excluded from staging and why

| file | bytes | sha256 | reason |
|---|---:|---|---|
| `raw/ckm10_10000.fits` | 69120 | `67d549c119fa74f7e5c38f5010df8f8a8911e9d88421eb7d2c663a281e93263f` | raw/archive data (.fits) |
| `raw/ckm10_11000.fits` | 69120 | `e6caedd7cadea4aa51c7b31847eb19805ea9a70df384b97f2c648cf8c430a0be` | raw/archive data (.fits) |
| `raw/ckm10_12000.fits` | 69120 | `da9f72b3bb378c1672d8819e9f7f987f6aefb3ca05fb5b83383bed88474c8eef` | raw/archive data (.fits) |
| `raw/ckm10_14000.fits` | 69120 | `3faceb21a4b15ad21162de91837eb51202069b858858a444b2b196ed7bf52866` | raw/archive data (.fits) |
| `raw/ckm10_16000.fits` | 69120 | `9d14a2626ea2812d66fadfe7f77b753644162852474eb1d40b57ea28e4ffd55b` | raw/archive data (.fits) |
| `raw/ckm10_18000.fits` | 69120 | `3878439f3c79fcb75e34461442e9e12222c72276f5270ae8a5dc1204eb452139` | raw/archive data (.fits) |
| `raw/ckm10_20000.fits` | 69120 | `796c0dcfd890d14a07e2bc542750dbabe2932249c97d97b377c02a5d40c14027` | raw/archive data (.fits) |
| `raw/ckm10_25000.fits` | 69120 | `7b390eab1d25ca7f279bb6efef0aea969b40f23ba67ca20d6365826318c7db89` | raw/archive data (.fits) |
| `raw/ckm10_30000.fits` | 69120 | `422e4fcd13b1fdd280a5be1c21abd646d8a3cf0a9777252362f24e59fd71c6e6` | raw/archive data (.fits) |
| `raw/ckm10_3500.fits` | 69120 | `d7e97746933a38faa8152c245c8546fd6fd1f0186cb254b2d496621933763ffd` | raw/archive data (.fits) |
| `raw/ckm10_3750.fits` | 69120 | `d1535c6335d55742ffb147f9ab98d2ae4a717b33e1ad96a013be3104b64f53f6` | raw/archive data (.fits) |
| `raw/ckm10_4000.fits` | 69120 | `0480fe7bb718df1e10063dfad06e428e5af30440d54c7323061c37939a47908b` | raw/archive data (.fits) |
| `raw/ckm10_4250.fits` | 69120 | `51cf10a63ddad7ca6123d872aed33290e0cfc222460d83b25883de83ac8bedab` | raw/archive data (.fits) |
| `raw/ckm10_4500.fits` | 69120 | `50b64021aa61ce443a22e234175f16019770af7e6f4ba60f47d8127a35ccee9a` | raw/archive data (.fits) |
| `raw/ckm10_4750.fits` | 69120 | `dd423cd4cf7f93206b522d54a8745c4f9cd22b7023718b75577facd4d8f92869` | raw/archive data (.fits) |
| `raw/ckm10_5000.fits` | 69120 | `2fcfb4181873faae6838f33fef66be4e95e9d8c0716b8a351b3057b5ff411025` | raw/archive data (.fits) |
| `raw/ckm10_5250.fits` | 69120 | `92dde27529def2ccd11a7e80e1c40caf006798f127dcba2a2add45189617d8e7` | raw/archive data (.fits) |
| `raw/ckm10_5500.fits` | 69120 | `025b8e4aed1439319be171b241b0b27621ccdf1c44218fcaf0d9c949fb528287` | raw/archive data (.fits) |
| `raw/ckm10_5750.fits` | 69120 | `165b5a27ba6b63cf7dcbb05aca6bf55a7eb9941dfd2a26d0b027a9d76752ad73` | raw/archive data (.fits) |
| `raw/ckm10_6000.fits` | 69120 | `deb5b70004d7a6708d4da73dbcf6cbd6b8748c01926490c24e9b112e7cd38997` | raw/archive data (.fits) |
| `raw/ckm10_6250.fits` | 69120 | `d20aa3fb86d6115b0e86fd39cc951bf11c0392853f7d67d7f442462e46c1d79b` | raw/archive data (.fits) |
| `raw/ckm10_6500.fits` | 69120 | `23f0379a4931b03d59e8b0ea99243108a3315abed709023c5f270602e0073c5d` | raw/archive data (.fits) |
| `raw/ckm10_6750.fits` | 69120 | `b6722b14bc84df2ef744d7adfb4588a8b9799d55bbd5a1f94db0515716a289c4` | raw/archive data (.fits) |
| `raw/ckm10_7000.fits` | 69120 | `2ade83d47d3c85509189a275359616e22b19504839b8f858af9c5f38e5c3fcd6` | raw/archive data (.fits) |
| `raw/ckm10_7250.fits` | 69120 | `b69bac6b6f139f5602f679abc99df3b5c55444573c3317e8d26f329a2125a1d6` | raw/archive data (.fits) |
| `raw/ckm10_7500.fits` | 69120 | `c1968cd2826e0eac4ffe39fd9a730d7049cefe1395e3c94991be79e18204c730` | raw/archive data (.fits) |
| `raw/ckm10_7750.fits` | 69120 | `43516d40298515e5a255466f1f45f549237d5335b2a28d27b45dced9345970f3` | raw/archive data (.fits) |
| `raw/ckm10_8000.fits` | 69120 | `2115c06e2bd0cb306954c2e441d5257484e6918dc836ca71df3c489966315ce6` | raw/archive data (.fits) |
| `raw/ckm10_8500.fits` | 69120 | `1c4e15789c6dc4a0e47b892e96c2ad7a79bf1a1a672ec3b6d3f6f7a5c3f1fdf8` | raw/archive data (.fits) |
| `raw/ckm10_9000.fits` | 69120 | `2ae10cadf06535080e02fa51f6d50448cc6c911e5e89b3bc5e164792b547aa19` | raw/archive data (.fits) |
| `raw/ckm10_9500.fits` | 69120 | `732af8b45026c6f0fc6554f56014491a067aae08154c5dfbb7833bd374d4c5f9` | raw/archive data (.fits) |
| `raw/ckp00_10000.fits` | 69120 | `6c1fbee0d652d071b2e5f352598753b34dd71d684e6adff66f2fec4646b7b50d` | raw/archive data (.fits) |
| `raw/ckp00_11000.fits` | 69120 | `7e9d8edb30b71f6241eaedf1bb439b7f163e608e6f713eaa38ed95a7726e7684` | raw/archive data (.fits) |
| `raw/ckp00_12000.fits` | 69120 | `26bd62252067b007187bdc545c8e941b3d37e3b5cd03358931eb749a8fdf98d3` | raw/archive data (.fits) |
| `raw/ckp00_14000.fits` | 69120 | `769aba1ef7b66285f4ec1bab571e6a9199d8c5116d25544901419a591a7b1b7c` | raw/archive data (.fits) |
| `raw/ckp00_16000.fits` | 69120 | `eaafbf715c590b4d470dbc6d6d86facd6d8bd45d137db0f210fddc2c4b12444a` | raw/archive data (.fits) |
| `raw/ckp00_18000.fits` | 69120 | `9502b9853c0f05f93515a0467d33fa2e20189a6d7b3c4e864ba37a9944596a72` | raw/archive data (.fits) |
| `raw/ckp00_20000.fits` | 69120 | `9ddda643af3867817d0b71e0764cdb4535f72ac9bd2f8e8b032d5d28b51446b2` | raw/archive data (.fits) |
| `raw/ckp00_25000.fits` | 69120 | `13f528d9aa8968baddcff72a013949dad5294766faad231dfba4454a2e70a9df` | raw/archive data (.fits) |
| `raw/ckp00_30000.fits` | 69120 | `f266edb8ff252a93723b283163918f9b48df76065dcaf17a4b92b4c4fdb9b4fd` | raw/archive data (.fits) |
| `raw/ckp00_3500.fits` | 69120 | `21947bfde2cc8bdbda4a92f4ba9b8654b76b048f1140a400264415998a63290d` | raw/archive data (.fits) |
| `raw/ckp00_3750.fits` | 69120 | `3d8798501620b8e07715ec3e04aa590cbd052d77265a90e5988b0912705a749b` | raw/archive data (.fits) |
| `raw/ckp00_4000.fits` | 69120 | `9015ecd2129b7467db5e46ed4909b8b990f650328635855fd4bc4a2bbff1f948` | raw/archive data (.fits) |
| `raw/ckp00_4250.fits` | 69120 | `1ba4619b038d78268d9196fab5a7a571688a2c2c0cb491415f94c0d98772d789` | raw/archive data (.fits) |
| `raw/ckp00_4500.fits` | 69120 | `a1b405f4ddbbfaa76bce9d72262df75a1d39a25dc48c2769f46f4fe0b4c725af` | raw/archive data (.fits) |
| `raw/ckp00_4750.fits` | 69120 | `bad44ba513e6f957d70c6b114fbf7460e2e075274c3fae02eadf69793b7a06e0` | raw/archive data (.fits) |
| `raw/ckp00_5000.fits` | 69120 | `c89b206bb254360ff10cabfd0f6bab333e630129feafae6ad34f7300a93c5da5` | raw/archive data (.fits) |
| `raw/ckp00_5250.fits` | 69120 | `a64cb9e01d34527cbe6722157420f162773c53f929a2812e410abb204c4b51ef` | raw/archive data (.fits) |
| `raw/ckp00_5500.fits` | 69120 | `41dfc5930fd13336ab0b41bd9505baf3c78e0aa57a92af3d34b9eab724da96bf` | raw/archive data (.fits) |
| `raw/ckp00_5750.fits` | 69120 | `ebee9553c6e35d6cb529ebf783cc0501169861af3493f947141bc6c925ff3b94` | raw/archive data (.fits) |
| `raw/ckp00_6000.fits` | 69120 | `d8465b2ee70276f64ab32e8797dea8734f0d0c91b1f9cd8d643d66c5bd652a19` | raw/archive data (.fits) |
| `raw/ckp00_6250.fits` | 69120 | `9240b010a43fc05a30b15fce70b9e44dc70061ea6e290ecf4fa985508f45e571` | raw/archive data (.fits) |
| `raw/ckp00_6500.fits` | 69120 | `40898a828d1752938684f7907c741ecd641562e7196ef7a26b42309c988d44bb` | raw/archive data (.fits) |
| `raw/ckp00_6750.fits` | 69120 | `6319b393d140ce059eeb8d9ecc3be008dfea664fee2bfb5e63a11e21e0c995a6` | raw/archive data (.fits) |
| `raw/ckp00_7000.fits` | 69120 | `b0e753298a4d1fb957dd96f529554c997fd498e95f7449c670dfc089e336562d` | raw/archive data (.fits) |
| `raw/ckp00_7250.fits` | 69120 | `0f5767ecca56595876fa52533bc9c0a58f1667295f044ec3dc1308974cf17552` | raw/archive data (.fits) |
| `raw/ckp00_7500.fits` | 69120 | `533d1523139f48982091604bec8da4a4656f96b3630113c048edea6b92fb6b79` | raw/archive data (.fits) |
| `raw/ckp00_7750.fits` | 69120 | `4eab1287eda3bd476142187c87b72e8801e2a984f2e7a026d19394f08eea897e` | raw/archive data (.fits) |
| `raw/ckp00_8000.fits` | 69120 | `ad1e8854fad7db30839cba1d184edb84afacc41ac2b321f6e173b3249cd13f4f` | raw/archive data (.fits) |
| `raw/ckp00_8500.fits` | 69120 | `d2430a19d8fa3bd6d688d36b8a16a4e3c8174e7aa9faf3d4eca2d2404e963035` | raw/archive data (.fits) |
| `raw/ckp00_9000.fits` | 69120 | `d8fe7295837fd238a9753c57ef575029b6dda35ab802c47db54cdda98cd95fc3` | raw/archive data (.fits) |
| `raw/ckp00_9500.fits` | 69120 | `f1bb39ee8b393f404e9c71a5ca77e21ba9793843568cb3a58a3ff7d7e4bd2e64` | raw/archive data (.fits) |
| `raw/ckp05_10000.fits` | 69120 | `5b829f23bf939a0db4e1aee80947e86cfe72eb1594819691b0d74b45f27c0003` | raw/archive data (.fits) |
| `raw/ckp05_11000.fits` | 69120 | `b74bcec4acf54118a7e5b329c852bcb311426569dd1737d437bbe96b2b6a69b7` | raw/archive data (.fits) |
| `raw/ckp05_12000.fits` | 69120 | `b4602cc5b5d846a81bc0e696d2144faee9c1ccc4971f6bcbf93a710f10d83aa3` | raw/archive data (.fits) |
| `raw/ckp05_14000.fits` | 69120 | `666e956c0ef48bb150159bc9f72dfa127bc44f8b625f7e3caae83c40d911faa1` | raw/archive data (.fits) |
| `raw/ckp05_16000.fits` | 69120 | `6af1ac8e0ba99cb80cac4fc2ff59356895fb1aef996c419ef13e801ce7da8183` | raw/archive data (.fits) |
| `raw/ckp05_18000.fits` | 69120 | `c63452d545c43515d897b235fc55b9ebd07dc7913ad8fc11ed69e7d341db57c8` | raw/archive data (.fits) |
| `raw/ckp05_20000.fits` | 69120 | `7ac6ba934d39d54f27617274b3f0b87c7b1ca211ccfdce5e7b4f7624a5b49870` | raw/archive data (.fits) |
| `raw/ckp05_25000.fits` | 69120 | `21f6dec48d506558520ade423bbdcfcc0810c5c7370cfe49626734361a60fcae` | raw/archive data (.fits) |
| `raw/ckp05_30000.fits` | 69120 | `bb654a8aac48b5346da0520d0e21c722e1f639bd6500f220ec449d23bf8b4df8` | raw/archive data (.fits) |
| `raw/ckp05_3500.fits` | 69120 | `d35d15c4d1ca1d27a5de57bfcf4bc2b6bb6b9c686501f39af99ad3b87aa50032` | raw/archive data (.fits) |
| `raw/ckp05_3750.fits` | 69120 | `f83c9c81cf4fcf970f637b88192e84a60d9b08dff26739a56d4cc61f3299f581` | raw/archive data (.fits) |
| `raw/ckp05_4000.fits` | 69120 | `6a3ee9c3a696665e8708d440832269955af75f61c8221257a8a850a569b9a2ad` | raw/archive data (.fits) |
| `raw/ckp05_4250.fits` | 69120 | `f09b38ca3177ab1610dc19d7ac7b731ade94c1414d1f5d5989cfc43738c6f179` | raw/archive data (.fits) |
| `raw/ckp05_4500.fits` | 69120 | `e89f09d8f34060c530561803c1f1bb0ca0058042709481b4a2e5671f4013a770` | raw/archive data (.fits) |
| `raw/ckp05_4750.fits` | 69120 | `775a88220171b884fee294fd4cd7df4929ba96a93221bed3ba33427cb1af67d0` | raw/archive data (.fits) |
| `raw/ckp05_5000.fits` | 69120 | `2c4be3d6b5fcaa366f1ba83e4c28d495633ec88242000b0eaa9d467b4f508f51` | raw/archive data (.fits) |
| `raw/ckp05_5250.fits` | 69120 | `150c390fa9a37de3e7ac5620ea3aae90982eaa2678926c29cb31472d5f818967` | raw/archive data (.fits) |
| `raw/ckp05_5500.fits` | 69120 | `abf2c5545d756d74c632fd8c6943d1df01c85d1fd3707432d054b1a31ff6c58e` | raw/archive data (.fits) |
| `raw/ckp05_5750.fits` | 69120 | `3ae336432c0475fc6b9226fcec3f7426c79fe9186f662b266bd290fb57cd8063` | raw/archive data (.fits) |
| `raw/ckp05_6000.fits` | 69120 | `853bad46498b936be9f1f2b9fad290fc944bfe7e9db6ca000a32dedeb54a217c` | raw/archive data (.fits) |
| `raw/ckp05_6250.fits` | 69120 | `2d81bed081ac07f8aae151e485fd30387744cd8f6ecb4f4f12fbeacc72523f79` | raw/archive data (.fits) |
| `raw/ckp05_6500.fits` | 69120 | `1d660a80f9f50b950774630342d031a681ba35cab638df7ee57cc16930ff2e18` | raw/archive data (.fits) |
| `raw/ckp05_6750.fits` | 69120 | `b31067a2cd8fa68962aa101edda5be05f4a44b0ca29c80132eec5570ea64eaf6` | raw/archive data (.fits) |
| `raw/ckp05_7000.fits` | 69120 | `feb3c72a7878cb0ccf9ed754c199e6423eb3f430ad7f344904e2d2a3ac14ebd8` | raw/archive data (.fits) |
| `raw/ckp05_7250.fits` | 69120 | `e5c80f5045ac27ffd8802e466043b00f2bf6c69800dbfa82bb41971114d40e5b` | raw/archive data (.fits) |
| `raw/ckp05_7500.fits` | 69120 | `77d96cc197abd8a2cfb2aebe18ef480afaf64b5b281c60f442a36e6533487c0c` | raw/archive data (.fits) |
| `raw/ckp05_7750.fits` | 69120 | `f79e5423d55ffebc487899c08186f27b4847003a0c9c0ae8d16ced3805e8bdcc` | raw/archive data (.fits) |
| `raw/ckp05_8000.fits` | 69120 | `dc619562315fb19581fd2cb8374cecc21a71e85adaa3f11842a72e26c14d0a25` | raw/archive data (.fits) |
| `raw/ckp05_8500.fits` | 69120 | `312d98198e1e9c47cfa82a65a035b3d41bc8188988781f89d9ff74453c244eb2` | raw/archive data (.fits) |
| `raw/ckp05_9000.fits` | 69120 | `8c540f524fe446b48c3a0e5e263773fb80703dfff8eb23d9d56b96bd3912113d` | raw/archive data (.fits) |
| `raw/ckp05_9500.fits` | 69120 | `c4bb681e42ea40b69e45d7fa27a3dd7e92979efebf738c7f3f990f80a57f6464` | raw/archive data (.fits) |
| `raw/vega.fits` | 288000 | `60aebf5c193223f69061cd176d6309730c3210051fffad0dd6ad44475199ceaa` | raw/archive data (.fits) |

Scrub: no local paths, hostnames or personal details were found, so no file text was changed.

Not included here: the referee's batch-level tables. Reruns were done on copies; staged files were not modified by the referee.

## Amendment 3 (combined re-run)

**Amendment 3 verdict (final): PASS-WITH-NOTES.** This replaces the earlier FAIL above, which was only for missing inputs.

- Question: Can an ordinary reddened single star (ATLAS9/Planck, G23 extinction) explain the SPHEREx D5/D3 and D6/D3 infrared rise of Gaia DR3 5628404318169472 given Gaia/2MASS anchors?
- Headline: Tested reddened stars miss the IR rise when anchored to optical/NIR colors (D5/D3 x1.861, D6/D3 x2.324 above stellar max; 889/74340 unanchored combos fit but all need E(B-V)>=0.70 and miss anchors by >=0.717 mag)
- Numbers rerun: Reran replay.sh in scratch copy (3 s; SOURCE_SHA256 OK; tests 5/5 OK); regenerated single/binary/holdout/secondary/gate CSVs byte-identical to shipped; README numbers (4008 models, 1.861/2.324, 6564, 1.392/1.661, 889, E>=0.7, 0.717) match
- Referee notes: Conditional on historical anchors being valid for later IR epoch (stated); SPHEREx 106 input points are taken from earlier package not re-extracted from images; shared models/extinction laws; unanchored shape-only fits can mimic rise; binary margin only 0.081 mag; 30% D3 depression not detected; wording appropriately hedged, no alien claim

The study was refereed again blind, once, from inside the combined folder (all 80 studies side by side, so `../<sibling>` paths resolve), with the inputs below added. Full table: `../REFEREE_BATCH.md`.

Files added under Amendment 3 (from Codex's bundle, or its work folder where marked):

| file | bytes | SHA256 | source |
|---|---|---|---|
| `raw/ckm10_10000.fits` | 69120 | 67d549c119fa74f7e5c38f5010df8f8a8911e9d88421eb7d2c663a281e93263f | bundle |
| `raw/ckm10_11000.fits` | 69120 | e6caedd7cadea4aa51c7b31847eb19805ea9a70df384b97f2c648cf8c430a0be | bundle |
| `raw/ckm10_12000.fits` | 69120 | da9f72b3bb378c1672d8819e9f7f987f6aefb3ca05fb5b83383bed88474c8eef | bundle |
| `raw/ckm10_14000.fits` | 69120 | 3faceb21a4b15ad21162de91837eb51202069b858858a444b2b196ed7bf52866 | bundle |
| `raw/ckm10_16000.fits` | 69120 | 9d14a2626ea2812d66fadfe7f77b753644162852474eb1d40b57ea28e4ffd55b | bundle |
| `raw/ckm10_18000.fits` | 69120 | 3878439f3c79fcb75e34461442e9e12222c72276f5270ae8a5dc1204eb452139 | bundle |
| `raw/ckm10_20000.fits` | 69120 | 796c0dcfd890d14a07e2bc542750dbabe2932249c97d97b377c02a5d40c14027 | bundle |
| `raw/ckm10_25000.fits` | 69120 | 7b390eab1d25ca7f279bb6efef0aea969b40f23ba67ca20d6365826318c7db89 | bundle |
| `raw/ckm10_30000.fits` | 69120 | 422e4fcd13b1fdd280a5be1c21abd646d8a3cf0a9777252362f24e59fd71c6e6 | bundle |
| `raw/ckm10_3500.fits` | 69120 | d7e97746933a38faa8152c245c8546fd6fd1f0186cb254b2d496621933763ffd | bundle |
| `raw/ckm10_3750.fits` | 69120 | d1535c6335d55742ffb147f9ab98d2ae4a717b33e1ad96a013be3104b64f53f6 | bundle |
| `raw/ckm10_4000.fits` | 69120 | 0480fe7bb718df1e10063dfad06e428e5af30440d54c7323061c37939a47908b | bundle |
| `raw/ckm10_4250.fits` | 69120 | 51cf10a63ddad7ca6123d872aed33290e0cfc222460d83b25883de83ac8bedab | bundle |
| `raw/ckm10_4500.fits` | 69120 | 50b64021aa61ce443a22e234175f16019770af7e6f4ba60f47d8127a35ccee9a | bundle |
| `raw/ckm10_4750.fits` | 69120 | dd423cd4cf7f93206b522d54a8745c4f9cd22b7023718b75577facd4d8f92869 | bundle |
| `raw/ckm10_5000.fits` | 69120 | 2fcfb4181873faae6838f33fef66be4e95e9d8c0716b8a351b3057b5ff411025 | bundle |
| `raw/ckm10_5250.fits` | 69120 | 92dde27529def2ccd11a7e80e1c40caf006798f127dcba2a2add45189617d8e7 | bundle |
| `raw/ckm10_5500.fits` | 69120 | 025b8e4aed1439319be171b241b0b27621ccdf1c44218fcaf0d9c949fb528287 | bundle |
| `raw/ckm10_5750.fits` | 69120 | 165b5a27ba6b63cf7dcbb05aca6bf55a7eb9941dfd2a26d0b027a9d76752ad73 | bundle |
| `raw/ckm10_6000.fits` | 69120 | deb5b70004d7a6708d4da73dbcf6cbd6b8748c01926490c24e9b112e7cd38997 | bundle |
| `raw/ckm10_6250.fits` | 69120 | d20aa3fb86d6115b0e86fd39cc951bf11c0392853f7d67d7f442462e46c1d79b | bundle |
| `raw/ckm10_6500.fits` | 69120 | 23f0379a4931b03d59e8b0ea99243108a3315abed709023c5f270602e0073c5d | bundle |
| `raw/ckm10_6750.fits` | 69120 | b6722b14bc84df2ef744d7adfb4588a8b9799d55bbd5a1f94db0515716a289c4 | bundle |
| `raw/ckm10_7000.fits` | 69120 | 2ade83d47d3c85509189a275359616e22b19504839b8f858af9c5f38e5c3fcd6 | bundle |
| `raw/ckm10_7250.fits` | 69120 | b69bac6b6f139f5602f679abc99df3b5c55444573c3317e8d26f329a2125a1d6 | bundle |
| `raw/ckm10_7500.fits` | 69120 | c1968cd2826e0eac4ffe39fd9a730d7049cefe1395e3c94991be79e18204c730 | bundle |
| `raw/ckm10_7750.fits` | 69120 | 43516d40298515e5a255466f1f45f549237d5335b2a28d27b45dced9345970f3 | bundle |
| `raw/ckm10_8000.fits` | 69120 | 2115c06e2bd0cb306954c2e441d5257484e6918dc836ca71df3c489966315ce6 | bundle |
| `raw/ckm10_8500.fits` | 69120 | 1c4e15789c6dc4a0e47b892e96c2ad7a79bf1a1a672ec3b6d3f6f7a5c3f1fdf8 | bundle |
| `raw/ckm10_9000.fits` | 69120 | 2ae10cadf06535080e02fa51f6d50448cc6c911e5e89b3bc5e164792b547aa19 | bundle |
| `raw/ckm10_9500.fits` | 69120 | 732af8b45026c6f0fc6554f56014491a067aae08154c5dfbb7833bd374d4c5f9 | bundle |
| `raw/ckp00_10000.fits` | 69120 | 6c1fbee0d652d071b2e5f352598753b34dd71d684e6adff66f2fec4646b7b50d | bundle |
| `raw/ckp00_11000.fits` | 69120 | 7e9d8edb30b71f6241eaedf1bb439b7f163e608e6f713eaa38ed95a7726e7684 | bundle |
| `raw/ckp00_12000.fits` | 69120 | 26bd62252067b007187bdc545c8e941b3d37e3b5cd03358931eb749a8fdf98d3 | bundle |
| `raw/ckp00_14000.fits` | 69120 | 769aba1ef7b66285f4ec1bab571e6a9199d8c5116d25544901419a591a7b1b7c | bundle |
| `raw/ckp00_16000.fits` | 69120 | eaafbf715c590b4d470dbc6d6d86facd6d8bd45d137db0f210fddc2c4b12444a | bundle |
| `raw/ckp00_18000.fits` | 69120 | 9502b9853c0f05f93515a0467d33fa2e20189a6d7b3c4e864ba37a9944596a72 | bundle |
| `raw/ckp00_20000.fits` | 69120 | 9ddda643af3867817d0b71e0764cdb4535f72ac9bd2f8e8b032d5d28b51446b2 | bundle |
| `raw/ckp00_25000.fits` | 69120 | 13f528d9aa8968baddcff72a013949dad5294766faad231dfba4454a2e70a9df | bundle |
| `raw/ckp00_30000.fits` | 69120 | f266edb8ff252a93723b283163918f9b48df76065dcaf17a4b92b4c4fdb9b4fd | bundle |
| `raw/ckp00_3500.fits` | 69120 | 21947bfde2cc8bdbda4a92f4ba9b8654b76b048f1140a400264415998a63290d | bundle |
| `raw/ckp00_3750.fits` | 69120 | 3d8798501620b8e07715ec3e04aa590cbd052d77265a90e5988b0912705a749b | bundle |
| `raw/ckp00_4000.fits` | 69120 | 9015ecd2129b7467db5e46ed4909b8b990f650328635855fd4bc4a2bbff1f948 | bundle |
| `raw/ckp00_4250.fits` | 69120 | 1ba4619b038d78268d9196fab5a7a571688a2c2c0cb491415f94c0d98772d789 | bundle |
| `raw/ckp00_4500.fits` | 69120 | a1b405f4ddbbfaa76bce9d72262df75a1d39a25dc48c2769f46f4fe0b4c725af | bundle |
| `raw/ckp00_4750.fits` | 69120 | bad44ba513e6f957d70c6b114fbf7460e2e075274c3fae02eadf69793b7a06e0 | bundle |
| `raw/ckp00_5000.fits` | 69120 | c89b206bb254360ff10cabfd0f6bab333e630129feafae6ad34f7300a93c5da5 | bundle |
| `raw/ckp00_5250.fits` | 69120 | a64cb9e01d34527cbe6722157420f162773c53f929a2812e410abb204c4b51ef | bundle |
| `raw/ckp00_5500.fits` | 69120 | 41dfc5930fd13336ab0b41bd9505baf3c78e0aa57a92af3d34b9eab724da96bf | bundle |
| `raw/ckp00_5750.fits` | 69120 | ebee9553c6e35d6cb529ebf783cc0501169861af3493f947141bc6c925ff3b94 | bundle |
| `raw/ckp00_6000.fits` | 69120 | d8465b2ee70276f64ab32e8797dea8734f0d0c91b1f9cd8d643d66c5bd652a19 | bundle |
| `raw/ckp00_6250.fits` | 69120 | 9240b010a43fc05a30b15fce70b9e44dc70061ea6e290ecf4fa985508f45e571 | bundle |
| `raw/ckp00_6500.fits` | 69120 | 40898a828d1752938684f7907c741ecd641562e7196ef7a26b42309c988d44bb | bundle |
| `raw/ckp00_6750.fits` | 69120 | 6319b393d140ce059eeb8d9ecc3be008dfea664fee2bfb5e63a11e21e0c995a6 | bundle |
| `raw/ckp00_7000.fits` | 69120 | b0e753298a4d1fb957dd96f529554c997fd498e95f7449c670dfc089e336562d | bundle |
| `raw/ckp00_7250.fits` | 69120 | 0f5767ecca56595876fa52533bc9c0a58f1667295f044ec3dc1308974cf17552 | bundle |
| `raw/ckp00_7500.fits` | 69120 | 533d1523139f48982091604bec8da4a4656f96b3630113c048edea6b92fb6b79 | bundle |
| `raw/ckp00_7750.fits` | 69120 | 4eab1287eda3bd476142187c87b72e8801e2a984f2e7a026d19394f08eea897e | bundle |
| `raw/ckp00_8000.fits` | 69120 | ad1e8854fad7db30839cba1d184edb84afacc41ac2b321f6e173b3249cd13f4f | bundle |
| `raw/ckp00_8500.fits` | 69120 | d2430a19d8fa3bd6d688d36b8a16a4e3c8174e7aa9faf3d4eca2d2404e963035 | bundle |
| `raw/ckp00_9000.fits` | 69120 | d8fe7295837fd238a9753c57ef575029b6dda35ab802c47db54cdda98cd95fc3 | bundle |
| `raw/ckp00_9500.fits` | 69120 | f1bb39ee8b393f404e9c71a5ca77e21ba9793843568cb3a58a3ff7d7e4bd2e64 | bundle |
| `raw/ckp05_10000.fits` | 69120 | 5b829f23bf939a0db4e1aee80947e86cfe72eb1594819691b0d74b45f27c0003 | bundle |
| `raw/ckp05_11000.fits` | 69120 | b74bcec4acf54118a7e5b329c852bcb311426569dd1737d437bbe96b2b6a69b7 | bundle |
| `raw/ckp05_12000.fits` | 69120 | b4602cc5b5d846a81bc0e696d2144faee9c1ccc4971f6bcbf93a710f10d83aa3 | bundle |
| `raw/ckp05_14000.fits` | 69120 | 666e956c0ef48bb150159bc9f72dfa127bc44f8b625f7e3caae83c40d911faa1 | bundle |
| `raw/ckp05_16000.fits` | 69120 | 6af1ac8e0ba99cb80cac4fc2ff59356895fb1aef996c419ef13e801ce7da8183 | bundle |
| `raw/ckp05_18000.fits` | 69120 | c63452d545c43515d897b235fc55b9ebd07dc7913ad8fc11ed69e7d341db57c8 | bundle |
| `raw/ckp05_20000.fits` | 69120 | 7ac6ba934d39d54f27617274b3f0b87c7b1ca211ccfdce5e7b4f7624a5b49870 | bundle |
| `raw/ckp05_25000.fits` | 69120 | 21f6dec48d506558520ade423bbdcfcc0810c5c7370cfe49626734361a60fcae | bundle |
| `raw/ckp05_30000.fits` | 69120 | bb654a8aac48b5346da0520d0e21c722e1f639bd6500f220ec449d23bf8b4df8 | bundle |
| `raw/ckp05_3500.fits` | 69120 | d35d15c4d1ca1d27a5de57bfcf4bc2b6bb6b9c686501f39af99ad3b87aa50032 | bundle |
| `raw/ckp05_3750.fits` | 69120 | f83c9c81cf4fcf970f637b88192e84a60d9b08dff26739a56d4cc61f3299f581 | bundle |
| `raw/ckp05_4000.fits` | 69120 | 6a3ee9c3a696665e8708d440832269955af75f61c8221257a8a850a569b9a2ad | bundle |
| `raw/ckp05_4250.fits` | 69120 | f09b38ca3177ab1610dc19d7ac7b731ade94c1414d1f5d5989cfc43738c6f179 | bundle |
| `raw/ckp05_4500.fits` | 69120 | e89f09d8f34060c530561803c1f1bb0ca0058042709481b4a2e5671f4013a770 | bundle |
| `raw/ckp05_4750.fits` | 69120 | 775a88220171b884fee294fd4cd7df4929ba96a93221bed3ba33427cb1af67d0 | bundle |
| `raw/ckp05_5000.fits` | 69120 | 2c4be3d6b5fcaa366f1ba83e4c28d495633ec88242000b0eaa9d467b4f508f51 | bundle |
| `raw/ckp05_5250.fits` | 69120 | 150c390fa9a37de3e7ac5620ea3aae90982eaa2678926c29cb31472d5f818967 | bundle |
| `raw/ckp05_5500.fits` | 69120 | abf2c5545d756d74c632fd8c6943d1df01c85d1fd3707432d054b1a31ff6c58e | bundle |
| `raw/ckp05_5750.fits` | 69120 | 3ae336432c0475fc6b9226fcec3f7426c79fe9186f662b266bd290fb57cd8063 | bundle |
| `raw/ckp05_6000.fits` | 69120 | 853bad46498b936be9f1f2b9fad290fc944bfe7e9db6ca000a32dedeb54a217c | bundle |
| `raw/ckp05_6250.fits` | 69120 | 2d81bed081ac07f8aae151e485fd30387744cd8f6ecb4f4f12fbeacc72523f79 | bundle |
| `raw/ckp05_6500.fits` | 69120 | 1d660a80f9f50b950774630342d031a681ba35cab638df7ee57cc16930ff2e18 | bundle |
| `raw/ckp05_6750.fits` | 69120 | b31067a2cd8fa68962aa101edda5be05f4a44b0ca29c80132eec5570ea64eaf6 | bundle |
| `raw/ckp05_7000.fits` | 69120 | feb3c72a7878cb0ccf9ed754c199e6423eb3f430ad7f344904e2d2a3ac14ebd8 | bundle |
| `raw/ckp05_7250.fits` | 69120 | e5c80f5045ac27ffd8802e466043b00f2bf6c69800dbfa82bb41971114d40e5b | bundle |
| `raw/ckp05_7500.fits` | 69120 | 77d96cc197abd8a2cfb2aebe18ef480afaf64b5b281c60f442a36e6533487c0c | bundle |
| `raw/ckp05_7750.fits` | 69120 | f79e5423d55ffebc487899c08186f27b4847003a0c9c0ae8d16ced3805e8bdcc | bundle |
| `raw/ckp05_8000.fits` | 69120 | dc619562315fb19581fd2cb8374cecc21a71e85adaa3f11842a72e26c14d0a25 | bundle |
| `raw/ckp05_8500.fits` | 69120 | 312d98198e1e9c47cfa82a65a035b3d41bc8188988781f89d9ff74453c244eb2 | bundle |
| `raw/ckp05_9000.fits` | 69120 | 8c540f524fe446b48c3a0e5e263773fb80703dfff8eb23d9d56b96bd3912113d | bundle |
| `raw/ckp05_9500.fits` | 69120 | c4bb681e42ea40b69e45d7fa27a3dd7e92979efebf738c7f3f990f80a57f6464 | bundle |
| `raw/vega.fits` | 288000 | 60aebf5c193223f69061cd176d6309730c3210051fffad0dd6ad44475199ceaa | bundle |

`raw/vega.fits` (CALSPEC alpha_lyr_stis_011, 288000 bytes, sha256 60aebf5c193223f69061cd176d6309730c3210051fffad0dd6ad44475199ceaa) is left out of this repository and the Zenodo archive from 2026-12-15: its FITS header carries its author's local file path. The same file, with that hash, downloads from https://archive.stsci.edu/hlsps/reference-atlases/cdbs/calspec/alpha_lyr_stis_011.fits.

Analysis by Codex (OpenAI) under Ricardo Pinho's direction; refereed blind by Claude (Anthropic) on 2026-12-15. Not peer reviewed.
