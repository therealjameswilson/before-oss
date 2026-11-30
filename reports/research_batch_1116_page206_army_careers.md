# Batch 1116 — page 206 Army and career checkpoint

This checkpoint saves **20** first reviews. It accepts **19** unique,
exact-name Army comparisons supported by a nonshared protected field.
The 19 comparisons yield **14** dated occupations, **2** unnamed student
observations, and **3** identity-only outcomes. Single-date observations
are not tenure intervals; an observation after OSS was established is
not assumed to predate the individual's OSS service.

- **Henry K. Heuser (row 16):** a [University of Minnesota publication](https://conservancy.umn.edu/server/api/core/bitstreams/bcc62bb4-81ed-4e9a-af12-2b747a55b60b/content)
  places Heinrich Heuser on its business school staff in 1939. [Wolfgang
  Stolper's March 1941 letter](https://www.irwincollier.com/harvard-wolfgang-stolpers-describes-his-training-in-letter-to-hobart-college-1941/)
  identifies H. K. Heuser as a Fletcher professor. The [obituary](https://www.washingtonpost.com/archive/local/1995/04/21/yugoslav-leader-dissident-milovan-djilas-dies-at-83/f113db8a-6d63-4b88-ab1b-3830cbb45e99/)
  identifies Henry K. Heuser, the same trade book, both schools, and OSS.
  [Harvard's 1939–40 report](https://www.irwincollier.com/harvard-international-trade-and-commerical-policy-haberler-harris-leontief-1940/)
  records teaching; it does not establish the terms of an employment
  appointment. The academic evidence uses both given names, but the
  index separately files Heinrich K. and 2nd Lt. Henry K. in Box 331.
  The two profiles remain separate, and the named jobs are not copied
  to the Heinrich profile.
- **Hamilton Heyl (row 24):** a [1939 NBC staff bulletin](https://www.worldradiohistory.com/Archive-Station-Albums/Networks/NBC-Transmitter/NBC-Transmitter-1939-Jan.pdf)
  records a move from the Mail Room to Duplicating. A 1942 Army entry
  describes a general industrial clerk; it does not establish that NBC
  was still his employer.
- **Date-sensitive student code:** the May 1943 technical instructions
  and occupation key support interpreting 992 for Charles E. Hetzel and
  John T. Hickmott Jr. The same code is not interpreted as student
  status for the three 1942 entries for Robert O. Hess, Rolf E. Hessler,
  and Winston R. Hewitt without contemporaneous instructions.
- **Withheld links:** Reed W. Hickok from a released record does not
  resolve the indexed Reed M. Hickok. A roster lacking Hickmott's
  suffix, a discordant Marine entry for Sam H. Hicks, and postwar
  faculty and art references do not establish additional wartime roles.

No job in this checkpoint is designated immediate or last civilian
before service. The database gained **25** claims and **3** named
employment claims across **2** people. SQL integrity and foreign-key
checks and all **540** Python tests passed. No site code or live data
changed. The previously published Batch 1115 manifest, home page, and
Oil Companies route were rechecked on the public host.

## Working totals

- Index: **23,978/23,978** linked source rows; **23,934** active person
  entities; **715** possible duplicate groups.
- Research attempts: **20,412/23,934 (85.2845%)**. **3,522** await
  first review, **24** of them on page 206.
- Verified named employer: **639/23,934 (2.6698%)**. Verified
  affiliation: **1,453/23,934 (6.0709%)**.
- Assessed for archival follow-up: **19,176/23,934 (80.1203%)**;
  **11,142** have `requires_archival_review` as their current research
  status. Assessed does not mean the file has been examined.
- Citations: **9,816** across **5,723** source documents.
- Named employment claims: **76 confirmed**, **770 high**, **282
  medium**, **2 low**, **1 conflicting**, **0 unresolved**; these are
  stored claims, not individual people. See [coverage](research_coverage.md)
  for the complete current status distribution.

Resume from protected backup `batch1116-page206-army.sqlite`. To rebuild
this checkpoint from the prior page 206 opening backup:

```bash
python3 -m oss_research --db /absolute/path/to/working.sqlite import-reviewed-evidence research/evidence-page206-army-careers_batch-1116_2026-11-29.json
python3 -m oss_research --db /absolute/path/to/working.sqlite import-review-decisions research/army_review_decisions_2026-11-29_batch1116_page206_army.csv
python3 -m oss_research --db /absolute/path/to/working.sqlite coverage-report
```
