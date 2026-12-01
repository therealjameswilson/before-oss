# Batch 1248: Page 139 closeout

This checkpoint records the last **24** first source inspections on
page 139 and adds **6** cited findings (**2 high**, **4 medium**).
All **46** printed rows and **46** active profiles on the page
have a documented source inspection. This does not close their
outstanding identity, timing or archival questions.

- **Hettie Lee Ewing:** Contemporary issues of *Word and Work*
  place her in [Shizuoka in 1932](https://therestorationmovement.com/_journals/ww/1932/1932-06-WW.pdf#page=16)
  and report her [departure from Japan for religious work in
  Honolulu](https://www.therestorationmovement.com/_journals/ww/1940/1940-11-WW.pdf#page=11)
  in 1940. A [1944 *Pacific Citizen* article](https://pacificcitizen.org/wp-content/uploads/archives-menu/Vol.019_%2308_Aug_26_1944.pdf#page=6)
  identifies her as a former Japan missionary and housemother in
  a Washington cooperative household and describes an OSS-connected
  former missionary in that group. The member’s named civic role
  is not an established prior job. The other housemother and the
  War Relocation Authority jobs of other residents are not assigned
  to Ewing. Neither a payroll employer nor an immediate move to OSS
  is asserted.
- **Melvin M. Fagen:** The [YIVO finding aid](https://archives.yivo.org/?id=34394&p=collections/findingaid&q=)
  describes an American Jewish Committee staff member of the
  exact full name in 1934–1936. The [August 1942 personnel
  memorandum](https://fraser.stlouisfed.org/archival-collection/diaries-henry-morgenthau-jr-6880/volume-562-635144/content/fulltext/morgenthau-diaries-0814)
  and [March 1943 State Department telegram](https://history.state.gov/historicaldocuments/frus1943v02/d680)
  document a Melvin Fagen in two Board of Economic Warfare roles.
  An [RG 226 item](https://www.archives.gov/research/holocaust/finding-aid/military/rg-226-3g.html)
  names the same man in related work in 1946 but is not an OSS
  appointment. The attribution to the unnumbered filing remains
  qualified, and no timing relative to an OSS appointment is
  inferred from the two BEW records.
- **Holds:** Neither the Coward-McCann editor’s career nor a
  same-name Army record was assigned to Ernestine Evans without a
  crosswalk. The Heinz production worker’s job is not attributed
  to the unnumbered Margaret Evans filing. Donald E. and Donald F.
  Ewing remain separate, with their respective candidates distinguished
  by the printed middle initial. Nine selected Library of Congress
  pages returned HTTP 403 and did not count as inspected. No original
  A1-224 personnel dossier was reviewed.

| Measure | Working SQLite checkpoint |
| --- | ---: |
| Printed rows preserved and linked | 23,978 / 23,978 |
| Active profiles with a recorded attempt | 23,933 / 23,933 |
| Active profiles with a documented first inspection | 23,587 / 23,933 |
| First-inspection gaps overall / on page 139 / on page 140 | 346 / 0 / 43 |
| Profiles with a verified named employer | 773 |
| Profiles with verified affiliation or status | 1,923 |
| Profiles assessed for archival follow-up | 23,604 |
| Citation records / unique source documents | 12,991 / 8,042 |

All **860** tests passed. Replay, protected-field checks and
citation checks also passed. Exact confidence and status totals
are in the [coverage report](research_coverage.md). The working
checkpoint was not built or redeployed to the public site. The
page 140 name and Army-field comparisons were completed and
verified against the pinned bulk source.

With the private Batch 1248 checkpoint selected:

```sh
python3 -m scripts.list_source_inspection_gaps --database "$CHECKPOINT" --page 140 --limit 46
```
