# Batch 1320 public snapshot

Built from the closed private Batch 1320 checkpoint after the [Box 584 review](research_batch_1320_box584_closeout.md). The checked-in snapshot does not require a private database at build time or runtime.

| Measure | Batch 1300 | Batch 1320 |
| --- | ---: | ---: |
| Printed index rows | 23,978 | 23,978 |
| Active profiles | 23,933 | 23,933 |
| Profiles with documented source inspections | 23,933 | 23,933 |
| Profiles with verified employers or self-employment | 791 | 798 |
| Profiles with verified affiliations | 1,996 | 2,036 |
| Profiles in archival-review status | 12,489 | 12,436 |
| Public claims including qualified or conflicting evidence | 14,826 | 15,113 |

The export verifier matched **67 public assets** and **185,466,731 bytes** to the manifest. The manifest SHA-256 is `9fa6e47f383998bcc4f0f24d30aeb1e8f9139976a711756b9dad6122474dab4f`. The identifier audit scanned **69 staged artifacts** and found **zero unexpected full-identifier matches**. The repository includes release tests for the exact coverage counts and selected profile distinctions.

The [GitHub Pages workflow](https://github.com/therealjameswilson/before-oss/actions/workflows/deploy-pages.yml) handles the hosted build and deployment. Export checks alone are not evidence that the new version is live.
