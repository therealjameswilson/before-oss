# Batch 1273: Revisit 24 page-75 dispositions

The page's **24** single-log negative dispositions received a second
documented outcome. **Sixteen** need an original file, **seven** are
in identity review, and **one** now has a qualified student finding.
No earlier employer, date of first OSS work, or immediate transfer
was established. No original personnel jacket or HQ card was inspected.

## Cerreta: the card gives a category, not a college

An exact, nonshared name-and-reference comparison in the
[Army merged file](https://catalog.archives.gov/id/1263923) identifies
**Florindo V. Cerreta's November 16, 1942** Enlisted Reserve Corps
record. The [amended Army codebook](https://catalog.archives.gov/medialive/23/2639/1263923/content/arcmedia/electronic-records/rg-064/asnf/100.1CL_SD.pdf#page=304),
image 304, printed p. 284, crosses out an earlier student entry and
prints **9-92** next to the student category. The page image was
checked. This resolves an earlier uncertainty about the code, not
about his enrollment or first OSS date.

The finding is medium confidence and explicitly qualified: student
was the Army's civilian category at the record date. No institution,
term, degree, salary or employment is inferred. OSS already existed
in November 1942. The [Fordham yearbook collection](https://www.library.fordham.edu/digital/collection/YEARBOOK)
did not yield a dated enrollment record under his name; its search
is not proof he did not attend. The [University of Iowa vertical-file guide](https://www.lib.uiowa.edu/scua/archives/guides/rg01.15.03.c.htm)
lists a Cerreta file, not its contents. Box 115 and Fordham's original
academic records remain the routes to pre-service work and education.

## Cerin and Chadwick: keep the corroboration limits visible

The literal full-name census returned two **Elmer Cerin** records.
The full records were identical, including the protected field,
and are **one July 1942 observation**, not two independent witnesses.
The card gives a Washington, D.C. residence code and a broad
professional category. The Army classification is **not** legal
specialty or a federal agency. The OSS index row has no protected
field with which to connect the card.

Cerin's [first-person 1971 Senate testimony](https://www.govinfo.gov/content/pkg/GPO-CRECB-1971-pt14/pdf/GPO-CRECB-1971-pt14-5-1.pdf#page=54)
reports a Johns Hopkins degree and a law degree at Michigan without
dating them. The [obituary](https://www.washingtonpost.com/archive/local/1995/07/28/former-dc-tax-official-william-b-hartlage-dies-65ab1943-ddc6-4f2b-95d3-b7d8d84c4729/)
places him in Washington from the 1930s and describes broadly dated
federal work but supplies no early named agency or reliable starting
date. The 1936 Hopkins scan under **Elmer Cherinsky** was visible in
search-indexed text only; the publisher scan could not be opened.
The scan and the previously logged 1941 name-change notice are leads,
not an accepted degree date, an index alias, or an employer.
The original court order, degree ledger and Box 115 are the next steps.

The [OSS HQ finding aid](https://www.archives.gov/files/iwg/declassified-records/rg-226-oss/personnel-folder-list.pdf#page=3)
places **Lewis P. Chadwick** first in the roll 17 officer-card range,
UD-WX1567, Box 100. That is a precise card request. It still does
not prove that the September 1942 Army reserve name lead and the
indexed officer are the same person. Check the first roll image and
the signed Box 115 jacket before using the reserve record.

## Archived follow-up packet

RG 226, Entry A1-224, [printed page 75](https://www.archives.gov/files/iwg/declassified-records/rg-226-oss/personnel-database.pdf#page=75).
The name and rank cells were inspected with the protected column
off-frame. The recorded archival location is **230/86/28/05** for all
24 rows in this packet. Printed names remain unchanged.

| Box | Rows | Follow-up |
| --- | --- | --- |
| 114 | 1, 4 | Florence M Cederrberg: signed spelling and employer; Robert F Cell: signed field and branch, not a merge with Cello. |
| 115 | 6, 8–11, 13, 16, 18, 20–21, 24–25, 27, 33–35, 38–39, 41 | Request each jacket separately. In particular, verify the forename behind Dr. Cerik, order Chadwick's HQ card, and reconcile Cerin's legal names. The two Louis A. Cerutti leads remain separate. Rufus Chadwick's 1946 record cannot establish his earlier career. |
| 116 | 42, 44, 46 | Susan A Chalmers: compare signed identifiers with the auxiliary-grade candidate; Louis Chamard: confirm national service before expanding S/Lt; John R Chamberlain: distinguish the journalist from the military and civilian namesakes. |

The full replay bundle contains each name, row, inspected sources
and remaining research question. Four printed fields were eligible
for exact comparison in the pinned **9,200,232-record** Army file.
Only the Cerreta record matched. No short field was arbitrarily
expanded. Name-only matches do not establish a posting or employer.

## Coverage and replay

| Measure | Working checkpoint |
| --- | ---: |
| Printed rows linked | 23,978 / 23,978 |
| Active profiles with documented first inspection | 23,933 / 23,933 |
| Active profiles with an archival assessment | 23,933 / 23,933 |
| Active profiles with a logged original file review | 8 |
| Verified employment or self-employment | 783 |
| Verified affiliation | 1,959 |
| Requires archival review | 12,306 |
| Negative-protocol dispositions | 1,048 |
| Negative dispositions with one nonplanned log | 682 |
| Known commissioned within that one-log group | 90 |

One medium-confidence student claim was added. Verified-employer
and verified-affiliation profile counts are unchanged. Full status
and confidence counts are in the [coverage report](research_coverage.json).
The public release remains [Batch 1264](release_batch_1264.md).

Apply to a writable Batch 1272 copy:

```sh
python3 -m oss_research --db "$CHECKPOINT" import-reviewed-evidence \
  research/evidence-page75-recheck_batch-1273_2026-12-01.json
python3 -m scripts.audit_protocol_dispositions --database "$CHECKPOINT" \
  --single-attempt --limit 25
```

One log can document several searches. The filter is a way to
prioritize audit work, not a verdict about the old protocol.
The next all-personnel selection starts on page 76, Box 116.
The focused commissioned review still starts on page 322, Box 527.

Replay left **24** unique new attempt logs and **one** claim. The
saved checkpoint passed SQLite integrity and foreign-key checks.
None of the seven populated protected fields appeared in the new
artifacts. All **883** Python tests passed. No site rebuild or
deployment was run for this batch.
