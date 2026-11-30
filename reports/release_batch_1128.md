# Batch 1128 release verification

- [Before OSS](https://therealjameswilson.github.io/before-oss/) and
  the [Oil Companies directory](https://therealjameswilson.github.io/before-oss/oil-companies/)
  are live at `63a9e0f441d1993fad73666175281fb2dcad8017`.
- The [GitHub Pages workflow](https://github.com/therealjameswilson/before-oss/actions/runs/46373995167)
  built and deployed successfully. The [separate test workflow](https://github.com/therealjameswilson/before-oss/actions/runs/46373995275)
  tracks the same commit.
- The independent live check matched **67** canonical public assets
  (**160,240,547** bytes) and loaded **8** core routes, **57** source-register
  pages and all **45** revised page-218 profiles. Canonical aggregate and
  profile data cover the earlier citation changes as well. The live
  [Gordon W. Hoopman profile](https://therealjameswilson.github.io/before-oss/people/3458c766-2fe7-56be-b959-0cf648dd556f/)
  separately displayed the August 1942 amendment and no longer included
  the erroneous May 1943 instruction.
- **588** Python tests, **81** browser checks (**30** accessibility checks)
  and a **200-profile** audit passed. Two local production builds matched
  byte for byte. See the [link and redaction report](link_check.md).

See [published coverage](research_batch_1128_page218_closing.md) and the
[next local checkpoint](research_batch_1129_page219_opening.md).
