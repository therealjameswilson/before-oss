# Live verification: Batch 1566

**December 12, 2026:** the [Before OSS public site](https://therealjameswilson.github.io/before-oss/) now serves the reviewed snapshot through Box 829. The [GitHub Pages deployment](https://github.com/therealjameswilson/before-oss/actions/runs/48982446624) completed successfully for commit `d4d678e192773f9694c48d91dbc3a9cd6ec3014d`.

Independent live reads matched the manifest committed at that SHA:

- 67 assets, 219,401,940 total bytes, SHA-256 `37c1fd6215deedee53e091d1da11a32604e343b94a4f0daef65f221245106f72` for the manifest.
- All 46 printed rows on each of PDF index pages 494–499 were represented in the public profile data.
- 284 direct profile routes, 11 former profile routes, 8 core routes, and 95 source-register pages were verified.
- The [Oil Companies page](https://therealjameswilson.github.io/before-oss/oil-companies/) is reachable and the 19-profile set passed local browser and live route checks.

The [release report](release_batch_1566.md) records local Python, browser, profile, privacy, and internal-link checks. The separate [hosted test run](https://github.com/therealjameswilson/before-oss/actions/runs/48982446634) was executing its browser suite at the time of live verification. Its result is separate from Pages deployment.

```sh
python3 scripts/verify_deployed_release.py \
  --ref d4d678e192773f9694c48d91dbc3a9cd6ec3014d \
  --source-page 494 --source-page 495 --source-page 496 \
  --source-page 497 --source-page 498 --source-page 499
```
