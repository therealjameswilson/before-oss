# Live verification: Batch 1578

On December 12, 2026, [GitHub Pages](https://github.com/therealjameswilson/before-oss/actions/runs/48999713927) successfully deployed the [audited Box 840 snapshot](release_batch_1578.md), commit `450add70c4a8b647b16d54c001ba40ec6f1bc7f4`.

An independent public-HTTPS verification matched all **67** manifest assets (**219,923,453** bytes) to the release commit. Manifest SHA-256: `ddf307ebc5cdcd733194632c73eaa4289f5d9db5bebc38ed216b84cada125355`. It matched all **184** printed rows on PDF pp. 503–506 to the site and checked **195** direct profile routes, **11** former-profile redirects, **8** core routes, and **96** source-register pages. A separate request returned HTTP 200 for the [Oil Companies directory](https://therealjameswilson.github.io/before-oss/oil-companies/).

The public snapshot contains **23,978** linked source rows, **23,930** active profiles, **48,957** documented attempts, **858** verified-employer profiles and **2,415** verified-affiliation profiles. The follow-on Box 841 correction is local only.

The separate [hosted test workflow](https://github.com/therealjameswilson/before-oss/actions/runs/48999713932) passed for the same commit. The Pages workflow emitted a non-blocking action runtime deprecation notice.

```sh
python3 scripts/verify_deployed_release.py \
  --ref 450add70c4a8b647b16d54c001ba40ec6f1bc7f4 \
  --source-page 503 --source-page 504 --source-page 505 --source-page 506
```
