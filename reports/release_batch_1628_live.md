# Batch 1628 live release verification

- Public URL: [Before OSS](https://therealjameswilson.github.io/before-oss/)
- Successful [GitHub Pages run 49933329560](https://github.com/therealjameswilson/before-oss/actions/runs/49933329560), December 16, 2026.
- Commit: `1c2d00859fa6d95d6dd9a54c8653a825ad589d14`
- Manifest SHA-256: `4febae4dd6a292f54260662500f4011c2b57a3406256d94aa73d8688731aff6b`
- Live verifier checked 67 assets (224,760,527 bytes), eight core routes, 102 source-register pages, 241 direct profiles, 11 legacy redirects, and 230 original rows (46 each on pages 15, 20, 66, 67 and 189).
- Independent targeted checks located the Box 306 file-unit citation and complete-file review caveat on [Virginia Hall](https://therealjameswilson.github.io/before-oss/people/d66cd8d4-b1c4-5dff-9432-a69a90e7caa4/) and the qualified category on [John G. Bakirdgis](https://therealjameswilson.github.io/before-oss/people/7199f8ea-c7ae-5fbf-bd15-2f736f872436/).

```sh
python3 scripts/verify_deployed_release.py \
  --ref 1c2d00859fa6d95d6dd9a54c8653a825ad589d14 \
  --source-page 15 --source-page 20 --source-page 66 --source-page 67 --source-page 189
```
