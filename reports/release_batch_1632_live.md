# Batch 1632 live verification

- [Before OSS](https://therealjameswilson.github.io/before-oss/) is serving [Pages run 49943858989](https://github.com/therealjameswilson/before-oss/actions/runs/49943858989), commit `8c3465e4535ea2bb3493017675626013c7a02fee`.
- The independent deployment audit matched 67 assets (225,070,967 bytes), eight core routes, 103 source-register pages, 195 directly opened profiles, 12 former-profile redirects and all 184 indexed rows on PDF pages 99, 152, 188 and 301. Manifest SHA-256: `818db940865509ed5a4f9eda90840b8949ab9de1c21e1520b4014bd5ea748347`.
- All 78 local release browser checks passed, including phone and tablet sizes, accessibility and the repository base path. Local built files also passed the internal-link and independent service-number audits.
- The public snapshot includes 23,978 index rows, 23,929 active profiles, 50,040 attempts, 931 people with verified employment or self-employment, 2,526 with verified affiliations and 9,465 chiefly needing archival review. Eight original OSS personnel files have been examined; checks of related records do not count as personnel-file examinations.
- [Erwin May](https://therealjameswilson.github.io/before-oss/people/7f270962-a2f6-5652-ba53-f91fcc9ddcba/) now has separate Bureau of Customs employment and Treasury detail evidence. [John W. Halderman](https://therealjameswilson.github.io/before-oss/people/053a2007-1902-5cd7-9576-2e0016ef5f6f/) now has documented State Department work and earlier Astoria legal practice. Neither profile claims a verified immediate transfer date.

```bash
python3 scripts/verify_deployed_release.py \
  --ref 8c3465e4535ea2bb3493017675626013c7a02fee \
  --source-page 99 --source-page 152 --source-page 188 --source-page 301
```
