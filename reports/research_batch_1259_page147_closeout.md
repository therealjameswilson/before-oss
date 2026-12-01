# Batch 1259: Page 147 first-inspection closeout

This checkpoint records **27** first inspections. All **46** profiles
on printed page 147 now have a documented first source inspection.
No new employment, military-assignment or student claim is attached
to an indexed person in this batch.

- **Thomas L. Fisher (Box 237):** The [June 1944 Senate
  record](https://www.congress.gov/78/crecb/1944/06/05/GPO-CRECB-1944-pt4-18-1.pdf#page=46)
  identifies Thomas Legate Fisher 2d in the Coast Artillery Corps.
  The [1947 Senate record](https://www.govinfo.gov/content/pkg/GPO-CRECB-1947-pt3/pdf/GPO-CRECB-1947-pt3-1.pdf#page=41)
  dates his temporary major's rank from June 11, 1944. The printed OSS
  grade agrees, but the index lacks a service identifier, full middle
  name, suffix and branch. Neither Senate record establishes an OSS
  transfer; the two same-initial enlisted Army cards were not used
  to establish his earlier service.
- **Rita Ann Fisher (Box 237):** The [December 1941 fraternity
  journal](https://wiki.kkg.org/images/b/b2/THE_KEY_VOL_58_NO_4_DEC_1941.pdf#page=98)
  records an exact-name initiate at Indiana University. There is no
  independent tie to the indexed person and this is not paid work.
- **Robert W. Fitzhugh and Richard J. Fitzsimmons (Box 238):**
  Literal Army cards are retained as leads. Fitzhugh's shortened
  field does not establish a match, and Fitzsimmons's naval rating
  is not corroborated by the same-initial enlisted Army cards.
- **Lorena Fitzwater (Box 238):** A [1951 Maryland archival
  index](https://msa.maryland.gov/megafile/msa/stagser/s1800/s1851/000000/000003/pdf/mdsa_s1851_3.pdf#page=165)
  has the same name with an additional middle initial. It cannot
  establish an OSS identity or earlier work.

Saved newspaper pointers were not counted as inspected, no variant
was silently substituted, and no original A1-224 dossier was examined.

| Measure | Working SQLite checkpoint |
| --- | ---: |
| Printed rows preserved and linked | 23,978 / 23,978 |
| Active profiles with a recorded attempt | 23,933 / 23,933 |
| Active profiles with a documented first inspection | 23,840 / 23,933 |
| First-inspection gaps overall / page 147 | 93 / 0 |
| Profiles with verified employment or self-employment | 780 |
| Profiles with verified affiliation or status | 1,945 |
| Profiles assessed for archival follow-up | 23,849 |
| Citation records / unique source documents | 13,122 / 8,136 |

All **862** Python tests passed. Reimporting the evidence preserved
exactly **27** distinct first inspections. SQLite integrity, foreign
keys, and protected-field checks passed.

The [coverage report](research_coverage.md) gives exact claim-confidence
and research-status counts. A first inspection is not a completed
research protocol. The public site was not rebuilt or deployed with this
checkpoint.

Resume from the private Batch 1259 SQLite checkpoint:

```sh
python3 -m scripts.list_source_inspection_gaps --database "$CHECKPOINT" --page 148 --limit 46
```
