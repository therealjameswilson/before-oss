# Batch 1633 live verification

- [Before OSS](https://therealjameswilson.github.io/before-oss/) deployed successfully in [Pages run 49946539300](https://github.com/therealjameswilson/before-oss/actions/runs/49946539300), commit `a2b8365c84c8666ebf4f1533a4afb8574bc901e4`.
- The independent live audit matched 67 assets (225,197,205 bytes), eight core routes, 103 source-register pages, 242 direct profiles, 12 former-profile redirects and all 230 rows on PDF pages 97, 141, 161, 200 and 353. Manifest SHA-256: `70c760f1cf9832e36135b054ac149b849d9f027e05ad9a8f4dc987588279e6a0`.
- Live profile spot-checks confirmed Owen's preflight training, Craig's Yale teaching and Gard's Klamath Falls posting. Public coverage is 23,978 linked rows, 23,929 active profiles, 933 people with verified employers and 2,529 with verified affiliations. There are 50,055 documented attempts, 9,464 chiefly archival dispositions and eight original personnel files examined. These are different measures; the latter is not a count of source inspections.
- Local build: all 23,929 profiles and 12 redirects matched the public snapshot, 26,598 HTML routes passed internal links and 26,670 artifacts passed the protected identifier scan. All 81 browser release checks, including 30 axe checks, passed, as did three additional desktop regressions for Batch 1632. The separate [GitHub Test workflow](https://github.com/therealjameswilson/before-oss/actions/runs/49946539265) is independently tracked.

```bash
python3 scripts/verify_deployed_release.py \
  --ref a2b8365c84c8666ebf4f1533a4afb8574bc901e4 \
  --source-page 97 --source-page 141 --source-page 161 --source-page 200 --source-page 353
```
