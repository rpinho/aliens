# Referee record: lifehresolve

**Verdict: PASS-WITH-NOTES** (blind clean-room referee, appeal round 2026-12-15)

* Question: Do 1999/2000 2MASS Ks images show a centroid shift toward the hypothesized fixed location?
* Headline: Measured shift +0.062″/−0.001″ vs a 0.12×sep trigger; 30% injections recovered 302/308 and 66/68 with 5/308 and 0/68 false triggers
* Numbers rerun: run.py, run.py --local, target.py, window.py, check.py (catalog-WCS loop skipped): all outputs hash-match, including the regenerated excluded localcontrols.csv
* Referee notes: The constraint is at 2.16 μm in 1999–2000, not at W2 in 2014–24 (stated). "Independent" images share pipeline and optical reference (stated). The fixed location (0.4696″, from lifehlow) is not the same as lifehposition's R_eff (0.371″)

## Referee detail

- **Question:** in 2MASS Ks (Dec 1999 north, Sep 2000 south), is the target's centroid shifted toward a hypothesized fixed source 0.4696″ ahead of the Gaia 2016 position?
- **Rerun:** run.py, run.py --local, target.py and window.py reproduced every output, including localcontrols.csv (excluded but regenerated with the matching hash). The stress part of check.py reproduced stress.csv; I skipped its catalog-WCS loop because queries/ was excluded.
- **README numbers verified:**
  - Signed shifts +0.0291 and −0.0006 of separation, i.e. +0.062″ and −0.001″.
  - Moments +0.057″ and +0.027″.
  - 30% gate: 302/308 and 66/68 recovered, 5/308 and 0/68 nulls.
  - 20%: 66.9% and 69.1%; 25%: 93.2% and 88.2%.
  - 50% invalid (8.1% losses).
  - Correlations |ρ| ≤ 0.175.
  - Swap recovery 97.8–98.5%; sign-flip 0.7–1.7%.
  - CPAPIR local false-trigger rates 14.0%, 18.0% and 5.31%.
  - JWST windows and flux floors (1.48 mJy, 0.22 mJy noise).
- **Caveats:**
  - This is a 2.16 μm, 1999–2000 constraint under a same-brightness assumption. It says nothing directly about the 2014–24 W2 excess (stated).
  - The two images share 2MASS processing and reference frame.
  - The hypothesized location comes from lifehlow and differs from lifehposition's R_eff.
  - Archive non-detections are search records, not proof of absence (stated).

## Staging

Staged from Codex's working folder `src/` under the release rules. Absolute local paths were replaced with `<local>`.

Left out of the staged copy the referee saw (sha256 where a file):

- `.git/`: excluded dir (vendored/cache/git/raw)  
- `localcontrols.csv`: over 500 KB 3434926 dca001e7afd74c6b3cdf512afc7a565f2aeea48316ba1b8fe8b48a386b20d104
- `queries/C051016_MBDS_212_CH4`: type excluded (noext) 6325 e08337c8606d84a14dff336016fff3192e20fda2a1027f886df2804b8d6ef4f3
- `queries/C051016_MBDS_212_H`: type excluded (noext) 6245 fe9e1df70d723e2f17ada055acbacd2a841e28e9c6eeb9ad11c0c1bdae2f7902
- `queries/C070104_MBDS2_078scan48_J`: type excluded (noext) 6402 a68ee7f73c58c74efd7d5c73c50c607902ca1874f83edc24304fc0e87cdcd3e2
- `queries/LAS`: type excluded (noext) 6266 cdb58b655b73fedb90868305cd7ea489417b19983ab6f6f5b9815bc2c6a34ac4
- `queries/LAS.url`: type excluded (.url) 110 472480d1b7bad4d6452a2801225d67b05627eb1c592dd513b307f248a7709a06
- `queries/VHS`: type excluded (noext) 6154 ee31818eefbad7635ff88ef03fddb162e97fe2151d498f1642f9f2d12b40340e
- `queries/VHS.url`: type excluded (.url) 110 4656b29e99e8fc090d9596554ae233ce9f5753f988f73ad6acd30f8e9edcd232
- `queries/back`: type excluded (noext) 11 ef5106f051653074e42316e898d38436976df6bfca1889e0758a840d92b8fbd5
- `queries/back.url`: type excluded (.url) 228 6ff2fd81f84d1b5cafcc01ee2c287d626a1fda1ba8c21e75a1c078fb7e0774b6
- `queries/cadc`: type excluded (noext) 146 984a288411dd557e21afe38dce25f9d6e25ce067874dc6a4071249505fb8ef6c
- `queries/cadc.url`: type excluded (.url) 245 2479da2a92deb21936cf6dbffd11e32115843f50f37074241d345f464469a744
- `queries/cadc_orion`: type excluded (noext) 956 cad0b02a97bfe698148676335b0be2f356555783839abae0c7105e7625f8f47b
- `queries/cadc_orion.url`: type excluded (.url) 240 3612d9b1ba495e3f6cb94390349dadf11b60b8bf1cf7564125c9a8cd3bf2a3a6
- `queries/cfht`: type excluded (noext) 7730 92c5b9dd3db6b41ff465f1987c1f1a4e47aa869936fee9d10519896994bfc5ca
- `queries/cfht.url`: type excluded (.url) 246 87436469fc0ced76f6f716c049559dcf698202f31800fd913e029c23e1e6cc5d
- `queries/cpapir`: type excluded (noext) 7165 950440a3d1bef3e197b4fd0221205efc54b92dd132f858f6c4a2545880055b74
- `queries/cpapir.url`: type excluded (.url) 246 34e43364c0703e70d69442596080be99c5037db7d43cd74586533b9e551df481
- `queries/esa`: type excluded (noext) 728 652f85ae188ca533fd14ca2444b4e10a785d58b1f39eb98f3949e8745f7e2a5c
- `queries/esa.url`: type excluded (.url) 273 8c79b83b88629c60f0aa3967c373ffc07115a54f02a673987a10e1dccfe52ae5
- `queries/eso`: type excluded (noext) 43 803df35bfb25f37ca63cac5912d742013895ccdedc1edf698767934bd566b01f
- `queries/eso.url`: type excluded (.url) 227 eff3cdc12e853796f156803f6a6bdd6ada0c9f5d6b12aa5f7fc28468687f89e8
- `queries/eso_near`: type excluded (noext) 43 28b725d4901b2650d9d4a9ced97cc2444d12bd126efc37ac039617c4f0eb6d5a
- `queries/eso_near.url`: type excluded (.url) 212 ed77be16a3626a32c90ab53f641d3563638597eb6509c8b85459d9fb2075dc96
- `queries/eso_orion`: type excluded (noext) 144 ca2852f7a02d4bbd98257dc870d014cb55da0dfb7a364772bb10284343f99cdd
- `queries/eso_orion.url`: type excluded (.url) 222 7c8196925a3c892e273c80b5c317aae65c1da8bf99a4621d1e38ad4a55feef3a
- `queries/euclid`: type excluded (noext) 31 2a139cf40930d8e0bfeb460a09b2b7d44fc9766eb2fe68242c354bc566276d39
- `queries/euclid.url`: type excluded (.url) 235 526e44a93d09584d6a2ecaa7441ff095246a8d84e7533fc8bb3a6051442d21a9
- `queries/euclid_alt`: type excluded (noext) 17 c6b8525b713e9879f96d60318449b538a61483b7a7fc2ae906fd2a4706b909fd
- `queries/euclid_alt.url`: type excluded (.url) 149 5998cc3bca6c5bfe83150a10d857bb64f82db2c7b606c3c3688b65b4ff18411e
- `queries/euclid_orion`: type excluded (noext) 31 2a139cf40930d8e0bfeb460a09b2b7d44fc9766eb2fe68242c354bc566276d39
- `queries/euclid_orion.url`: type excluded (.url) 230 7de0434667d0245c7af77d076bcf749d141fd307a6425dce32810daa34503d1f
- `queries/field`: type excluded (noext) 181962 97fcf82caa3bba47f7cf9a7d96cde838beaa4730103c862ad9dbc88585f69eae
- `queries/field.url`: type excluded (.url) 134 38a06af3e6b8b752b3660a7f99b4f04dc7abe8da33f6ccdc965de7233017551d
- `queries/gemini.url`: type excluded (.url) 76 214176c7d6f16b218423b6851171a3456b32c14c6e5dfb2f58b10f1a40a62353
- `queries/hi0380009.fits.gz`: type excluded (.gz) 1470550 a6c33f5d71f0c34087e3e2f082e95efe6123ee0bfd77fa33349583fd9626e857
- `queries/hi0380009.fits.url`: type excluded (.url) 98 04821fc7d5dcc1d2bcdcff7f8ae4fd412287d2cf8dca3c3475b5c83e24e05a4a
- `queries/hi0420009.fits.gz`: type excluded (.gz) 1432265 399efac6dbb34b7b10815d5392674a3b19bda6db2302c6ffeb53bb06263f20c8
- `queries/hi0420009.fits.url`: type excluded (.url) 98 f6746f85db690b385a46bea33d96ec3a88faef71d1e1b17dd62352967922ec1a
- `queries/hi0420021.fits.gz`: type excluded (.gz) 1430290 4df4b6a61ce100bce16cd1f41d5da053dceb81e077f708927feaec0b674001e8
- `queries/hi0420021.fits.url`: type excluded (.url) 98 11d34023cdf1d11fbf12899f32429e2a257b1843d20cfea5cefebc098fb163ae
- `queries/hst`: type excluded (noext) 4 4faf10a245e3e66fcd73082bd500d87983f8ee368448e7de0b5a82c7b423fa41
- `queries/hst.url`: type excluded (.url) 247 ae49175c28b359c2b92922bd8f006e1f13b977a8892aef7abdf2d93da088b74b
- `queries/irsa`: type excluded (noext) 11792 66843d561be622d8aac094392fe2a7b3ed3fe09a5560cd2bd9de3a5aa180a1ce
- `queries/irsa.url`: type excluded (.url) 240 7b39cf740c90c11dc8cd22f0a90a217144beedf30f1649f4ecdb4c4d0ebe0449
- `queries/ji0380009.fits.gz`: type excluded (.gz) 1536348 bdf803a116eb176d664323b9764457c4eacd04100a25dd6da91837c8ac288405
- `queries/ji0380009.fits.url`: type excluded (.url) 98 20195f8b808a7279d2e1aadf5af1c76c931a356b236d886f461d269d8476d000
- `queries/ji0420009.fits.gz`: type excluded (.gz) 1544055 67a8dc66fe494678032136bfe134ce9a5beb05ee75b967b23fd56bae9e536e31
- `queries/ji0420009.fits.url`: type excluded (.url) 98 bf278632f8e2925c7856ac807a14c3a0b1bfc90a9cc04a2aabe677a484fb552b
- `queries/ji0420021.fits.gz`: type excluded (.gz) 1546385 8bc3e58db76431b8061bed73b3d0c965d48b425b5d3099eb4a789980510a6685
- `queries/ji0420021.fits.url`: type excluded (.url) 98 a5ba33c8e297ce0eff4a84de18fe6934a04e4733ccaeefdbd9c573c099a8b14a
- `queries/ki0380009.fits.gz`: type excluded (.gz) 1471060 4bc06835421a889812b568f1789f3fa3085e25d41cbda86e898fde0ee000b040
- `queries/ki0380009.fits.url`: type excluded (.url) 98 3b1abc8f1be0c988f5813a0a3ee52572592ad051864c03cf4fb2576c1784b136
- `queries/ki0420009.fits.gz`: type excluded (.gz) 1470193 3d1b9cbb84375d494404cb63e975729dcd17b4ff14eb06889f1d8de53b1ee499
- `queries/ki0420009.fits.url`: type excluded (.url) 98 2b240379d0ccbbc979a21b25f56c2b43c2fd274fba221a0e41cc96de3ea979ad
- `queries/ki0420021.fits.gz`: type excluded (.gz) 1471347 0560a528850e0a389457467cf6d8b0e61f0cfa6db0b99ebc03d1e834b8e3756a
- `queries/ki0420021.fits.url`: type excluded (.url) 98 9925469a55a9d9982935b4fe2d564b11c320372428f407051fc59a99e88f5254
- `queries/mast`: type excluded (noext) 0 e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855
- `queries/mast.url`: type excluded (.url) 317 d7de152d32cf0da032d1b0033441f26616ef4f61dbda9e6f385e49cf0c44fca1
- `queries/nirc`: type excluded (noext) 13 bf3bca60f2d31542b8e9a5f1a9db74a5abf1270d74b3224a636ed2ee46fcb0d9
- `queries/nirc.url`: type excluded (.url) 193 0cd2d9383a80c4c6802b7896488c2e733a0d8837fd379f5083a164e85036528e
- `queries/nirc2`: type excluded (noext) 13 bf3bca60f2d31542b8e9a5f1a9db74a5abf1270d74b3224a636ed2ee46fcb0d9
- `queries/nirc2.url`: type excluded (.url) 194 da21d88461ad6f1a0a4d1c646dca5cfe287ed6ca299f4b92f57cca6dee017d49
- `queries/nirspec`: type excluded (noext) 13 bf3bca60f2d31542b8e9a5f1a9db74a5abf1270d74b3224a636ed2ee46fcb0d9
- `queries/nirspec.url`: type excluded (.url) 196 7367b917be5dd27009744a5df6a0d9c3633d1d0a6b45c5ca2ded807a3111d7c7
- `queries/nisp`: type excluded (noext) 4 4faf10a245e3e66fcd73082bd500d87983f8ee368448e7de0b5a82c7b423fa41
- `queries/nisp.url`: type excluded (.url) 233 683788bdda5a8f69fc37697ee73c9159dac6a64916772f9751cdb74414cffd2c
- `queries/orionkoa`: type excluded (noext) 142 97eb02208d23c0866a4a71d964d73c3573546048621aa409a1ae9bdbde5e3381
- `queries/orionkoa.url`: type excluded (.url) 185 e6411846c9bd3b08b35f92b40e521a0c5824a34b9f4349a8dcdc77213091316f
- `queries/osiris`: type excluded (noext) 13 bf3bca60f2d31542b8e9a5f1a9db74a5abf1270d74b3224a636ed2ee46fcb0d9
- `queries/osiris.url`: type excluded (.url) 195 bbcff41326ca58e81cdf9e4f3b2359af589bc9c35ffa0be8a35e0d0671b6059b
- `queries/twomass`: type excluded (noext) 20477 033b144557ce58ca2dc9798dd69cf35e556ada14cfedc6cb2f0fa57c5faf7537
- `queries/twomass.url`: type excluded (.url) 116 d14452c93ee81d01c3b0d33b83f00cd7ff383ff2820365ad65a29efa5596ffd3
- `queries/ukidss.url`: type excluded (.url) 117 1319b188d1a248435d87b307984fd528321e543bdc43919fc5165cdab7c2ccf7
- `queries/vista.url`: type excluded (.url) 120 177aa56b4747ed22a152818e964ef75daf9b606898575617fe5476b5c708992b

`SHA256SUMS`: 75 lines removed for files not published here, 0 lines updated for files changed by the path scrub.

Analysis by Codex (OpenAI) under Ricardo Pinho's direction; refereed blind by Claude (Anthropic) on 2026-12-15. Not peer reviewed.
