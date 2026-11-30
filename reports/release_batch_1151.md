# Batch 1151 release verification

[Before OSS](https://therealjameswilson.github.io/before-oss/) is live
at `8d511ffcde3d216a66e286a6c6740b371b027ee0`. The
[GitHub Pages run](https://github.com/therealjameswilson/before-oss/actions/runs/46463528146)
built and deployed successfully. The read-only live check matched
**67** public assets (**164,257,392** bytes), **8** core routes and
**60** source-register pages. It enumerated **46** distinct printed
page 241 rows in the verified public projection and opened every
one of the **46** corresponding direct profile routes.

Manifest SHA-256: `6fd2321c264faed8bfe374e0da67f9c31bbef4acb4b20fcf74d001ccc4306964`.

| Measure | Published total |
| --- | ---: |
| Original index rows preserved and linked | 23,978 |
| Active profiles | 23,933 |
| Profiles with saved research attempts | 21,879 (91.4177%) |
| People with a verified named employer | 679 (2.8371%) |
| People with broader verified affiliations | 1,590 (6.6435%) |
| People assessed for archival follow-up | 20,645 (86.2616%) |
| Archival review as research status | 11,511 |
| Profiles without a first attempt | 2,054 |

The [Oil Companies category](https://therealjameswilson.github.io/before-oss/oil-companies/)
still lists **17** people. Page 241 shows the qualified American
Super Market observation separately from verified named employers.

**637** local Python tests, the **200-profile** automated audit, and
the local generated-file redaction check passed. The
[hosted test run](https://github.com/therealjameswilson/before-oss/actions/runs/46463528395)
passed **84** browser checks, including **15** on the new batch and
**30** accessibility checks, and **787** historical-batch cases.
All internal links resolved in **25,697** HTML files; the inventory
of **53,783** external URLs does not assert that each was requested.
No unexpected identifiers were found in **25,769** built files.

See the [page 241 closeout](research_batch_1151_page241_closing.md).
The [page 242 opening reviews](research_batch_1152_page242_opening.md)
are not included in this release.
