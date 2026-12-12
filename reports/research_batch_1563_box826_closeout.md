# Box 826: documentary recheck

Batch 1563, December 12, 2026. Visually compared 28 printed filings (p. 497, rows 13–40, location 230/86/43/01). All retain separate source rows and all 28 active people received a second attempted-review record. Use the [structured evidence](../research/evidence-box826-closeout_batch-1563_2026-12-12.json) and [generator](../scripts/generate_batch1563_box826_closeout.py) to replay the change from the Box 825 checkpoint.

- [Winifred G. Wells in the 1942 Wellesley yearbook](https://fileserver-az.core.ac.uk/download/pdf/217002905.pdf#page=114) and [Winifred Wells Pickin's obituary](https://www.dawsonfuneralhome.com/memorials/winifred-pickin/1889405) agree on Newell, West Virginia, and the 1942 class year. The obituary documents wartime OSS work. Wellesley is recorded as education; neither source proves an immediate handoff, civilian employer, or exact OSS start.
- The protected Army field for **John H. Wennberg** matches an electronic card reading **Henry**, not John H. The prior occupational attribution is withdrawn; the conflict remains visible. A similar but less conclusive name discrepancy leaves **Luther J.G. Wenner** probable pending the original card.
- **Wilford J. Werber** and **Leon I. Werbin** have independently dated Army entry before OSS was established; no immediate transfer, unit, studio or employer is inferred. **Irving Wenger**'s student category does not identify a school, and **Carl G. Wenner**'s broader teaching category identifies no school or exact role.
- The two **Robert J. Wentworth** filings remain separate; the identical literals establish neither a duplicate nor an earlier career. The independent [WerBell memo](https://www.archives.gov/files/research/jfk/releases/104-10256-10058.pdf#page=1) repeats a retrospective OSS start month; it cannot establish an exact preceding unit or Army end date. WerBell's documented civilian employers remain unchanged.

| Box 826 disposition | Profiles |
| --- | ---: |
| Requires archival review | 10 |
| Needs identity review | 12 |
| Occupation only | 3 |
| Conflicting sources | 1 |
| Verified employer (already documented) | 1 |
| Completed documented affiliation, no verified employer | 1 |

Independent import and replay agree on ten durable tables, all indexed source fields and links, and all checked records outside this box. The 200-profile stratified audit passed all seven checks; generated public data passed the protected-identifier scan with zero unexpected matches. The [coverage report](research_coverage.md) gives the full confidence and research-status distributions. This batch adds 3 verified affiliation profiles, no verified employer profiles, and 28 documented attempts. The checkpoint is `batch1563-box826-audited.sqlite`, SHA-256 `65c4fc225aa7b3cb6206991b07fcbb4b47ebd38670f2b1d3ddd8c4fdf8a705bd`.

The rebuilt private pull list contains 23,392 **source rows**. It is broader than the 9,911 **profiles** chiefly classified as requiring archival review. Eight active profiles currently have a personnel file marked reviewed; all 23,930 profiles have been *assessed* for archival review. To reproduce the private exports, run `python3 -m oss_research --db PATH_TO_WRITABLE_CHECKPOINT_COPY export-derived` from this checkout.

The staged static build generated 26,481 HTML pages. All internal links resolve; external URLs were inventoried, not all rechecked. The 23,930 profiles match the public data with 11 former profile routes retained. The built assets contained zero protected-identifier matches. The four changed or disambiguated profile routes were checked directly. Python ran 1,824 tests (1 skipped, 0 failures); the browser release suite passed 87 checks across desktop, phone and tablet, including 30 accessibility checks.

This is a private checkpoint, not a new GitHub Pages deployment. Continue with [Box 827](../research/box827-opening_2026-12-12.md).
