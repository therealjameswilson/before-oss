# Batch 1424 public snapshot

This snapshot covers documentary reviews **1418–1424**, through
Box 688. It adds Carl E. Schorske's 1940 Harvard teaching
assistantship and Robert H. Schubel's 1941 safety-engineering job,
among other earlier employment, education and military evidence.
See the [Box 687 audit](research_batch_1423_box687_closeout.md)
and [Box 688 audit](research_batch_1424_box688_closeout.md).

| Measure | Batch 1417 | Batch 1424 |
| --- | ---: | ---: |
| Printed source rows | 23,978 | 23,978 |
| Active profiles | 23,931 | 23,930 |
| Profiles with an attempt and a source inspection | 23,931 | 23,930 |
| Profiles with a verified named employer | 819 | 821 |
| Profiles with a verified affiliation | 2,199 | 2,217 |
| Profiles with primary archival status | 11,539 | 11,436 |

One reviewed duplicate linkage accounts for the change in active
profile count. The two original rows are retained and the superseded
profile URL redirects. Index, attempt, source-inspection and
archival-assessment coverage are **100%**. Verified named-employer
coverage is **3.4308%** and verified affiliation coverage is
**9.2645%**. See [confidence and status counts](research_coverage.md).

## Build verification

The staged `/before-oss` site has **26,267** HTML routes, including
**23,930** direct profiles in **26** shards and **11** legacy
redirects. No routes from the preceding staged build were removed.
All internal links resolve. The check inventoried **55,776** external
URLs, not all fetched. **67** manifest assets match (**203,157,454**
bytes). The protected-identifier scan reported no unexpected
matches in **26,339** files. Manifest SHA-256:
`c79bb8b2b0153b1488efca81196924ced37bc45d444e51d0401716f53460bd52`.

The initial local build exhausted scratch space. After removing two
reproducible build copies, the local static build completed; unchanged
public inputs were hard-linked into the tested output instead of
requiring a second physical copy. The byte verifier checks that output.
GitHub Pages uses the normal copy-based build. Two local builds
produced the same path-and-content tree SHA-256:
`a16a5c77cda09fe2b232372ff92111e286209dc2b87644e8db102b9969ddb9bd`.

The Python suite ran **1,514** tests with one checkpoint-specific
skip; the affected file passed separately on the populated database.
All **81** bounded browser checks passed across desktop, phone and
tablet: **12** Box 688 checks, **33** core interactions, **6** analysis
checks and **30** axe checks. Type checks and the automated 200-profile
audit passed. The source index has no gender field; that manual
demographic stratum is not inferred from names.

## Deployment

The [GitHub Pages workflow](https://github.com/therealjameswilson/before-oss/actions/runs/47623411058)
successfully deployed [commit `d69adcf`](https://github.com/therealjameswilson/before-oss/commit/d69adcf05062c462238205d3ffef694c1c9fb5df).
Independent HTTPS verification matched all **67** manifest assets
and checked **8** core routes, **84** source-register pages, **238**
direct profiles and **11** legacy redirects. The direct check covers
all **230** printed rows on pp. **411–415** plus legacy targets and
explicit evidence selections. The live Schubel profile displayed
the May 1941 safety-engineering claim. The
[Oil Companies page](https://therealjameswilson.github.io/before-oss/oil-companies/)
was included among the verified routes. The Pages workflow passed
with GitHub's advisory about older Actions being run on Node.js 24.

The separate [hosted Test workflow](https://github.com/therealjameswilson/before-oss/actions/runs/47623411103)
also passed: core pipeline, manifest, bounded browser suite,
re-ingestion of the official PDF, historical batch tests, and
public-identifier redaction.
