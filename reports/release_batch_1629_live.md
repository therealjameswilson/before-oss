# Batch 1629 live release verification

- [Before OSS](https://therealjameswilson.github.io/before-oss/) deployed in [GitHub Pages run 49935794935](https://github.com/therealjameswilson/before-oss/actions/runs/49935794935) on December 16, 2026.
- Commit `7d7f9ac563d8c4da82869a64ed1a127016d6cbd8`; manifest SHA-256 `a07887c493668c465156d52a57b3ef971f66ccdabb5b42e6fecd88990ce64719`.
- Live checks matched 67 assets (224,859,285 bytes), eight core routes, 102 source-register pages, 240 direct profiles, 12 former-profile redirects, and all 230 printed rows on pages 12, 14, 109, 115 and 306.
- Live stats show 23,978 original rows, 23,929 active profiles, and 926 people with verified pre-OSS employment or self-employment. The [original Sol Deull link](https://therealjameswilson.github.io/before-oss/people/827318f1-fe04-5175-a8f1-9d055c52c5b5/) redirects to the [canonical Deull profile](https://therealjameswilson.github.io/before-oss/people/a5ecef68-b8c1-5727-a4c5-0fcb9d233aea/).

```sh
python3 scripts/verify_deployed_release.py \
  --ref 7d7f9ac563d8c4da82869a64ed1a127016d6cbd8 \
  --source-page 12 --source-page 14 --source-page 109 --source-page 115 --source-page 306
```
