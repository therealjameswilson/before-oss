# Batch 1634 live verification

- [Before OSS](https://therealjameswilson.github.io/before-oss/) deployed in [Pages run 49949437928](https://github.com/therealjameswilson/before-oss/actions/runs/49949437928), commit `595b0f3d3c6db9aeb2872191a3e24d324bdaf6e2`. The independent [GitHub Test run](https://github.com/therealjameswilson/before-oss/actions/runs/49949437816) also passed.
- The deployed audit matched 67 assets (225,312,131 bytes), eight core routes, 103 source-register pages, 239 direct profiles, 12 former-profile redirects and all 230 original-index rows on pages 149, 160, 436, 462 and 496. Manifest SHA-256: `a90da1b98b335f43400408f7785ffa0d16144d0c6571ec58c5eab9b995e51f96`.
- Manually spot-checked the public Taylor, Flues and Galenson profiles and the separate oil-company category (still 21 people). The live aggregate records 936 people with verified employers, 2,531 with verified affiliations, and 9,463 chiefly needing archival review. The private checkpoint records 50,074 research attempts and eight original personnel-file examinations.
- Local QA matched all 23,929 profile routes and 12 redirects; 26,599 HTML files passed internal links. All 81 bounded browser checks passed on desktop, phone and tablet, including 30 axe checks. The 200-profile data audit passed seven checks. The independent scan of 26,671 built artifacts found zero unexpected protected-identifier hits. The 65,530 external URLs were inventoried, not all fetched.

```bash
python3 scripts/verify_deployed_release.py \
  --ref 595b0f3d3c6db9aeb2872191a3e24d324bdaf6e2 \
  --source-page 149 --source-page 160 --source-page 436 --source-page 462 --source-page 496
```
