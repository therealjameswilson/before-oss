# Batch 1302: Box 566 single-log dispositions

This audit revisited **11** profiles on [printed page 346](https://www.archives.gov/files/iwg/declassified-records/rg-226-oss/personnel-database.pdf#page=346),
all filed at **Box 566, 230/86/37/06**. Each had one nonplanned
research log under a prior negative-protocol disposition. The
printed names, row locations and grades remain unchanged.

## Helen M. Oakley

The full maiden name Helen Margaret Oakley is reported in the
[Duke Ellington Society account](https://ellingtongalaxy.org/wp-content/uploads/2016/04/dess_2001-3_bulletin.pdf#page=8).
Yale's [biographical note](https://ead-pdfs.library.yale.edu/10707.pdf#page=4)
and its [inventory of her wartime papers](https://ead-pdfs.library.yale.edu/10707.pdf#page=17)
connect that jazz producer to the OSS. This supports a high-confidence
match, not a claim to have inspected her original personnel jacket.
The exact auxiliary-prefixed comparison did not return a record.
The printed first-name field contains “Helen M”; the literal
one-token name-band pass therefore excluded it.

- **Master Records, Inc.** Oakley said in her [PBS interview](https://www.pbs.org/wnet/americanmasters/archive/interview/helen-oakley-dance/)
  that she chose a recording job in the Mills office. Ward and Huber
  identify Mills's 1936 venture as Master Records Inc. and the
  sessions she produced. Master and Variety were labels, not two
  separately established employers.
- **Joe Glaser's booking office.** [International Musician, May 1938](https://www.worldradiohistory.com/Archive-All-Music/International-Musician/30s/International-Musician-1938-05.pdf#page=4)
  records her joining to lead promotion. [The Billboard, October 1938](https://www.worldradiohistory.com/Archive-All-Music/Billboard/30s/1938/BB-1938-10-15.pdf#page=5)
  calls her a former publicist for Moe Gale and Joe Glaser. The
  retrospective places a Glaser role after Chick Webb's death in 1939.
  This may reflect a return or a dating error; the checked records
  do not establish which. No subsequent corporate name was substituted.
- **Other work.** Contributions to *Down Beat*, the Chicago Rhythm
  Club, work with Duke Ellington, and freelance publicity and
  record production are recorded separately. The evidence neither
  identifies all of her contracts nor proves a last civilian employer.
- **Reported military predecessor.** The jazz society describes
  Army auxiliary volunteering and Daytona Beach training before OSS.
  The [wartime Army report](https://history.army.mil/portals/143/Images/Publications/catalog/70-57.pdf#page=96)
  confirms training at Daytona Beach, not her individual enrollment.
  The finding is qualified as probable immediate; the signed intake
  date, the applicable WAAC/WAC designation and any intervening
  posting still need verification.

## Other filings

Three exact, nonshared Army matches add occupational categories, not
employers: **Hugh F. Oates** (manager/official not otherwise classified,
September 2, 1942), **William J. Oates Jr.** (chauffeur/driver,
September 1, 1944), and **Roger W. Oberg** (salesperson, August 6, 1942).
Oberg's card is for the Enlisted Reserve Corps; it does not date
active-duty induction. The Army manual's images 171 and 174 and the
relevant parts of the index were visually checked.

A distinctive **Roger B. Oake** was on the Brown faculty by 1940.
A separate Polish school report names Roger B. Oake in 1930–31.
Neither establishes that the work belongs to the unranked OSS
filing. **Robert L. Oakley** and **William R. Oates** also require
identity review. Frank E. Oakes, Ruth P. Oakes, Emma B. Oakley,
and Julian F. Oberg require original-file follow-up.

## Working coverage and replay

| Measure | Total |
| --- | ---: |
| Printed rows linked | 23,978 / 23,978 |
| Active profiles with documented source inspection and archival assessment | 23,933 / 23,933 |
| Logged original-file reviews | 8 |
| Verified employment or self-employment | 792 (3.3092%) |
| Verified affiliation | 1,999 (8.3525%) |
| Requires archival review | 12,502 |
| Negative-protocol dispositions | 527 |
| Negative dispositions with one nonplanned log | 161 |
| Known commissioned within the one-log group | 12 |

Next: **Box 567, page 346, row 33**; the first known commissioned
single-log filing is **page 346, row 34**. A source inspection
does not by itself complete research. Exact confidence and status
breakdowns are in the [coverage report](research_coverage.json).

Replay against a writable copy of the Batch 1301 checkpoint:

```sh
python3 -m oss_research --db "$CHECKPOINT" import-reviewed-evidence \
  research/evidence-box566-recheck_batch-1302_2026-12-03.json
python3 -m scripts.audit_protocol_dispositions --database "$CHECKPOINT" \
  --single-attempt --limit 25
```

The batch adds **11** unique logs, **10** affiliations and claims
(four high and six medium), **30** claim-to-source links and **19**
citation records for **12** newly represented documents. Replay does
not duplicate records. Integrity, foreign keys, immutable index
fields, link membership, identifier redaction and the seven checks
on 200 sampled profiles passed. All **973** Python tests passed. The
[live site snapshot](release_batch_1300.md) remains Batch 1300.
