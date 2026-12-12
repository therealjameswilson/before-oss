# Box 830: documentary recheck

Batch 1567, December 12, 2026. The [reviewed evidence](../research/evidence-box830-closeout_batch-1567_2026-12-12.json) and [reproducible generator](../scripts/generate_batch1567_box830_closeout.py) cover 26 filings at 230/86/43/02: p. 499 rows 37–46 and p. 500 rows 1–16. All 26 have a second logged inspection and a specific archival follow-up.

- **Dick W. Whipple** and **Marcel J.A. Whipple**: the concordant Army intake records date the observations of surveyor and general woodworking worker, respectively. They name no employer and do not date the end of any job or entry into OSS.
- **Theodore M. Whicher**: the [October 1943 Morningside bulletin](https://libprod.morningside.edu/omeka/files/original/90f9bb03dae14c81693941cdb23a2a1b.pdf#page=7) identifies the former student, reports his Coast Artillery commission, and announces a planned Camp Haan posting. It does not date his departure from college, arrival at Camp Haan or first OSS placement. The profile retains the documented school and military links but no longer counts as a verified *earlier* affiliation for the default analytic measure.
- **Lafayette Whisonant**: the [Smithsonian finding aid](https://sirismm.si.edu/EADpdfs/NMAH.AC.0618.S04.02.pdf#page=158) lists similar names in two Scurlock Studio boxes. The photograph index supplies neither an independent OSS identity link nor an occupation. These remain archival leads only.
- **Arthur Whitaker**: the [Penn finding aid](https://archives.upenn.edu/collections/finding-aid/upt50w577/) describes Arthur Preston Whitaker's academic career. Neither the finding aid nor the noncorroborating Army literal establishes that the unnumbered OSS filing belongs to him.
- **The Wheeler filings** retain their distinct names, Captain and Civilian grades, and the Navy note. None inherits an Army record solely from shared name and initial.

| Box 830 disposition | Profiles |
| --- | ---: |
| Completed documentary review; earlier sequence unestablished | 1 |
| Occupation only | 2 |
| Needs identity review | 12 |
| Requires archival review | 11 |

Independent replay twice on a separate copy and comparison with the closed export checkpoint verified 10 durable tables, no changed printed fields or row links, and no substantive records changed outside Box 830. SQLite integrity and foreign-key checks passed. The 200-profile stratified audit passed all seven checks, and Python ran 1,841 tests (one skipped, zero failures). The batch adds 26 documented attempts and no verified employer. Verified earlier-affiliation coverage drops by one because of the revised timing evidence.

The local Pages build verified 23,930 direct profiles, 26 profile shards, 11 former-profile redirects and internal links across 26,485 HTML files. The private-identifier scan covered 26,557 public artifacts and found no unexpected identifier matches. All 78 bounded browser tests passed on the Pages base path: nine Box 830 scenarios, 33 core scenarios, six analysis scenarios and 30 axe accessibility checks across desktop, phone and tablet. This is a staged export, not a deployment.

Closed private checkpoint: `batch1567-box830-audited.sqlite`, SHA-256 `1ea973875a68b6c37588ca4c79ea27a41e3dce2b9aa9ef426aae3a3b47458aee`. [Full coverage](research_coverage.md). Next: [Box 831](../research/box831-opening_2026-12-12.md). The hosted dataset still ends at Box 829.
