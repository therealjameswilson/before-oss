# Batch 1627 live release verification

- Public URL: [Before OSS](https://therealjameswilson.github.io/before-oss/)
- Successful [GitHub Pages run 49930006497](https://github.com/therealjameswilson/before-oss/actions/runs/49930006497), December 16, 2026.
- Commit: `5c73a4ce306f794e59d4583f7e8268b0603531d2`
- Public manifest SHA-256: `40ddbf45410a507d6fedff64f5d2afc0ffbca6f395d89839e7bb715a55bf6727`
- Verified against the deployed host: 67 assets (224,719,416 bytes); 8 core routes; 102 source-register pages; 149 direct profiles; 11 legacy redirects; 46 rows each on source pages 12, 127 and 395.
- Deployed `stats.json`: 23,978 printed rows, 23,930 active person entities, and 926 people with verified pre-OSS employment or self-employment.

Replay from the published checkout:

```sh
python3 scripts/verify_deployed_release.py \
  --ref 5c73a4ce306f794e59d4583f7e8268b0603531d2 \
  --source-page 12 --source-page 127 --source-page 395
```
