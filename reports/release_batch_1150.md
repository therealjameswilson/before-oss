# Batch 1150 release verification

[Before OSS](https://therealjameswilson.github.io/before-oss/) is live
at `a39c036b6a3f59f9ea457afcc67fa789cf4b3cfa`. The
[GitHub Pages run](https://github.com/therealjameswilson/before-oss/actions/runs/46455035501)
built and deployed it successfully. Independent checks matched **67**
public assets (**163,869,079** bytes), **8** core routes and **59**
source-register routes. All **46** page 240 direct profiles were
checked: **43** changed profiles and **3** previously researched
profiles. The manifest SHA-256 is
`1c59cdba1a1969dd897761456395c2031164abd14c80a9e10b3def0ff3ffb08c`.

| Measure | Published total |
| --- | ---: |
| Printed index rows preserved and linked | 23,978 |
| Active profiles | 23,933 |
| People with saved research attempts | 21,879 (91.4177%) |
| People with verified named employers | 676 (2.8246%) |
| People with broader verified affiliations | 1,583 (6.6143%) |
| Profiles assessed for archival follow-up | 20,600 (86.0736%) |
| Profiles assigned to archival review as research status | 11,498 |
| Profiles without a first review | 2,054 |

**628** Python unit tests, the automated **200-profile** audit and the
local public-asset identifier audit passed. The
[hosted test run](https://github.com/therealjameswilson/before-oss/actions/runs/46455034928)
passed **81** browser checks, including **30** accessibility checks,
and **779** historical-batch test cases. It verified internal links
in **25,689** HTML files, inventoried **53,755** unique external links
without requesting every one, and reported no unexpected identifier
matches across **25,761** built files.

See the [page 240 closeout](research_batch_1150_page240_closing.md)
and its separate [Army review](research_batch_1150_page240_army.md).
The [page 241 opening](research_batch_1151_page241_opening.md)
is not included in this release.
