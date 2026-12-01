# Batch 1264: First source inspections complete across the index

This checkpoint adds the final **3** first inspections to the active
profile queue. A replayable log now records a positive source-inspection
count for every active profile. This is not proof that every profile has
passed the multi-source research protocol, that every previous job is
known, or that the original personnel folders have been consulted.

- **Ward McCabe:** His [signed
  letter](https://digitalarchives.episcopalarchives.org/the_witness/pdf/2002_Watermarked/Witness_20020501.pdf#page=3)
  says he began FBI work in 1936. He describes the tenure and overseas
  wartime service separately in a [1949
  letter](https://digitalarchives.episcopalarchives.org/the_witness/pdf/1949_Watermarked/Witness_19490120.pdf#page=23).
  An independent [May 1946
  report](https://digitalarchives.episcopalarchives.org/the_witness/pdf/1946_Watermarked/Witness_19460516.pdf#page=14)
  corroborates FBI work and associates the distinctive name with wartime
  intelligence work in China, although it expands the agency name
  imprecisely. The FBI is documented as an earlier employer, not the
  immediate predecessor to OSS. An unresolved conflict over the
  printed service field keeps this profile out of default verified counts.
- **William W. McCabe:** A January 1943 Army card agrees on his name
  after accounting for surname spacing, but the corresponding protected
  field is shared with Ward McCabe. The filings remain distinct. Neither
  the disputed Army occupation nor Ward's FBI employer was assigned to
  William.
- **Curtis B. McCammon:** The exact-field October 1942 Reserve card
  gives P. rather than the printed B. No student status, school or
  civilian employer is borrowed from the disputed card.

All three cases retain specific follow-up actions for Box 497. No
original A1-224 dossier was examined, and full service fields were not
copied into the research bundle or report.

| Measure | Working SQLite checkpoint |
| --- | ---: |
| Printed rows preserved and linked | 23,978 / 23,978 |
| Active profiles with a recorded research attempt | 23,933 / 23,933 |
| Active profiles with a documented first inspection | 23,933 / 23,933 |
| First-inspection gaps | 0 |
| Profiles with verified employment or self-employment | 781 |
| Profiles with verified affiliation or status | 1,950 |
| Profiles assessed for archival follow-up | 23,933 / 23,933 |
| Citation records / unique source documents | 13,168 / 8,169 |

All **862** Python tests, SQLite integrity and foreign-key checks,
import replay, the all-profile inspection query, and protected-field
checks passed.

The [coverage report](research_coverage.md) gives exact dispositions and
claim-confidence totals. In particular, **12,236** profiles have
`requires_archival_review` status and **4,433** have
`needs_identity_review` status. These include many genuine evidence
gaps, not simply missing log entries. Subsequent work must audit protocol
completion, resolve accessible priority cases, and release an updated
public snapshot; this checkpoint was not deployed.

Confirm the first-inspection milestone against the private Batch 1264
checkpoint:

```sh
python3 -m scripts.list_source_inspection_gaps --database "$CHECKPOINT" --limit 0
```
