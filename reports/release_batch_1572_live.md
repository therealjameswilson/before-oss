# Live verification: Batch 1572

On December 12, 2026, the [GitHub Pages workflow](https://github.com/therealjameswilson/before-oss/actions/runs/48991281823) successfully deployed the audited [Before OSS snapshot](https://therealjameswilson.github.io/before-oss/) through Box 835, commit `18dbb99e1c8af80a03530126e4d6eb2adf3f0af1`.

An independent verifier matched all **67 manifest-listed public assets** (**219,591,617 bytes**) to that Git commit. Manifest SHA-256: `31a7170112300875bd25b1eea4132505cb15f30ea758667d86e6bb01f038cce4`. All 46 printed rows on each of PDF pages 499–503 had a public representation. The verifier checked **241** direct profile routes, **11** former-profile redirects, **8** core routes and **96** source-register pages. A separate request returned HTTP 200 for the [Oil Companies directory](https://therealjameswilson.github.io/before-oss/oil-companies/).

The published snapshot includes **48,805** documented attempts, **854** verified-employer profiles and **2,411** verified earlier affiliation profiles. The separate [hosted QA run](https://github.com/therealjameswilson/before-oss/actions/runs/48991281801) completed successfully for the same commit; the [local checks](release_batch_1572.md) passed before publishing. The [Wigner temporal correction](research_batch_1573_wigner_temporal_correction.md) is staged separately and not in this release.

```sh
python3 scripts/verify_deployed_release.py \
  --ref 18dbb99e1c8af80a03530126e4d6eb2adf3f0af1 \
  --source-page 499 --source-page 500 --source-page 501 \
  --source-page 502 --source-page 503
```
