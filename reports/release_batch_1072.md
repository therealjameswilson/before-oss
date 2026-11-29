# Batch 1072: page 162 research and release audit

Reviewed November 29, 2026 (America/New_York). All 46 printed rows on page
162 remain distinct, each with a saved disposition: 27 identity reviews,
nine archival reviews, six occupation-only results, three conflicts, and
one pre-existing earlier employer result. The release adds 45 first attempts:
43 in the main bundle and the two [opening reviews](research_batch_1072_opening.md).
John W. Gardner's existing evidence was not overwritten.

- The [wartime OSS directory](https://digitalcollections.hoover.org/internal/media/dispatcher/331574/full)
  names John Ryland Garnett and Francis M. Gardulski. [Garnett's obituary](https://www.washingtonpost.com/archive/local/2000/02/13/john-ryland-garnett-84/3ed3b1e5-ed14-440d-8c13-9dff4613d4ce/)
  corroborates the wartime identity and reports a 1936 University of
  Virginia degree in French. Navy service and the date of transfer
  remain distinct; the obituary does not establish that his 1940s
  Agriculture Department work preceded wartime service.
- The original prints **Garduluski**. The Army and OSS records use
  **Gardulski**. The protected Army linkage and wartime roster together
  support the variant and the civilian mechanic/repair occupation
  category, not a particular workplace or specialty.
- The [French defense inventories](https://museedelaresistanceenligne.org/musee/doc/pdf/ressource_source/196.pdf)
  and the [archive-based museum exhibit](https://museedelaresistanceenligne.org/media11552-Dossier-de-demande-du-titre-de-dport-rsistant-de-Jean-Giovanangeli)
  establish strong identity evidence for Henri Félix Garoute. The Wi-Wi
  network was linked to OSS. His membership is not evidence of a job
  or assignment before OSS, and no prior role is assigned.
- Thirteen Army candidates received saved decisions: seven accepted,
  three retained for identity review, and three conflicting without
  transferred evidence. Six entries support qualified occupational
  categories. The accepted code 999 does not establish an occupation
  or unemployment. No inference was made from the displaced identifier
  in Robert E. Gardner's printed rank field.
- The review used exact-name historical and occupational discovery,
  separate official-domain checks, and targeted archival follow-up.
  No authenticated NARA Catalog API queries were used.

## Reproduction and coverage

`python3 -m scripts.generate_batch1072_page162_bundle` recreates 43
first attempts and updates, eight affiliations, nine claims, nine source
registrations, 35 claim-source links, 13 candidate decisions and two
reused organizations. SHA-256:
`5caa11e4ca75288aee0d6dbff639f192b243de26b3a69a0464ab5f1af88e7e6a`.
Two disposable replays and the canonical import passed integrity and
foreign-key checks.

| Measure | Count | Coverage |
| --- | ---: | ---: |
| Linked index rows | 23,978 of 23,978 | 100% |
| People with a saved attempt | 18,444 of 23,935 | 77.0587% |
| People with a verified affiliation | 1,294 of 23,935 | 5.4063% |
| People with a verified identified employer | 576 of 23,935 | 2.4065% |
| People assessed for archival follow-up | 17,309 of 23,935 | 72.3167% |

There are 5,491 not started, 1,262 in progress and 10,661 requiring
archival review. The database holds 33,820 attempts and 8,611
citations across 4,882 distinct sources. Claim confidence: 2,058
confirmed, 5,788 high, 3,519 medium, 288 low, 480 conflicting,
and two unresolved. An archival assessment is not a physical file review.

## Validation

- All 210 Python tests and the seven automated 200-profile gates passed.
  The audit does not infer gender from names.
- The projection has 23,935 profiles, 1,468 organizations, 5,133
  published affiliations, 7,285 source registrations and 11,841 claims.
  All 67 public assets (148,249,134 bytes) matched manifest SHA-256
  `dc56e2f9060e05463374e7ed56d4ceee0d8eb9782d6b7870daa139ff6fd493a6`.
- The static build produced 25,460 HTML files, with all 23,935 profiles
  matching the 26 public shards. All 81 bounded browser checks passed,
  including 12 batch checks and 30 accessibility checks. Internal links
  resolved; 52,767 external URLs were inventoried, not all checked live.
- The privacy scan checked 25,532 artifacts against 12,926 protected
  identifiers and 120 format variants. It found zero unexpected matches.

## Publication

- The [GitHub Pages deployment](https://github.com/therealjameswilson/before-oss/actions/runs/46235613290)
  succeeded from commit `c5f05a3e2ad3b51d6198c2990b99d08d964b3242`.
  Independent live verification matched all 67 public assets, eight core
  routes, 49 source-register pages and all 45 changed profiles.
- The [independent GitHub Test run](https://github.com/therealjameswilson/before-oss/actions/runs/46235613266)
  passed.
- [Deployed coverage](https://github.com/therealjameswilson/before-oss/blob/c5f05a3e2ad3b51d6198c2990b99d08d964b3242/reports/research_coverage.md)
  is pinned to the release. The [Batch 1073 opening checkpoint](research_batch_1073_opening.md)
  records the two later saved reviews in the working database.
