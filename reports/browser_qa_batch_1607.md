# Batch 1607: Production build and browser checks

December 13, 2026. The checks below were run against a staged copy of the audited checkpoint, using the GitHub Pages project base path `/before-oss/`. This is local release QA, not a deployment record.

| Check | Result |
| --- | --- |
| SQLite integrity, foreign keys and scoped two-copy replay | Passed |
| Stratified profile audit | 200 checked; seven structural checks passed |
| Python tests | 92 passed; one nonfatal unclosed-connection warning in the suite |
| Astro checks | 26 files; zero errors and zero warnings |
| Static build | 26,554 HTML pages; 69 public assets copied and size-verified |
| Snapshot parity | 23,930 matching static profiles across 26 shards; 11 former routes preserved |
| Internal links | All links resolve across 26,554 HTML pages |
| Targeted browser tests | 18 passed on phone, tablet and desktop |
| Selected accessibility checks | Five desktop axe tests passed: home, directory, Oil Companies, a profile, and methodology |
| Protected identifier scan | Zero unexpected matches in the generated assets and 26,625 built artifacts |
| Public asset manifest | 67 payload files; 222,468,921 bytes; SHA-256 `22caa90a45fc9631cad8fe4e41455e243ee3222fed0d5fa4fa9898b7c4a4b2b4` |

The initial browser run caught a test assumption that a full name identifies one profile. The corrected regression test verifies both Clark MacGregor profiles exist, selects the one with the original sergeant filing, and confirms that the unranked filing does not inherit the commission. The dataset was not changed to make the test pass.

The link check inventoried 65,320 distinct external URLs; it did not verify all of them live. The [published Oil Companies page](https://therealjameswilson.github.io/before-oss/oil-companies/) returned HTTP 200. The live data still reports 858 verified employers and 2,415 verified affiliations. Batch 1607 has not been deployed.
