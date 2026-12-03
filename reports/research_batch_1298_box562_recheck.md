# Batch 1298: Box 562 Army entries and OSS identity evidence

Rechecked **25** original one-log negative dispositions. Ten now
explicitly require archival review, six need identity review,
seven have occupation-only evidence, and two need temporal review.
No new civilian employer was verified.

## Earlier service and wartime evidence

**Marshall H. Noble** entered the **Army Enlisted Reserve Corps on
May 26, 1942**. The [matched Army card](https://catalog.archives.gov/id/1263923)
records reserve entry, not an active-duty date or first unit. The
[Detachment 101 promotions report](https://www.javadc.org/java/docs/1945-03-15%20OSSSU%20Detachment%20101%20Promotions%20and%20Citations%20OCR%20P11_MA.pdf#page=10)
corroborates his identity and later OSS service. The reserve entry
predates the [June 13 creation of OSS](https://www.archives.gov/research/military/ww2/oss/timeline);
no intervening unit or direct OSS transfer is established. Its
civilian category describes automobile manufacturing but does not
name a plant, job title, or last civilian employer.

**Joseph Noia** enlisted in the Army on **October 21, 1942**.
The [wartime roster preserved by UNT](https://digital.library.unt.edu/ark:/67531/metadc2331674/m1/41/)
and [Gaetano and Francesco Rossi's account](https://fitzpatrick.house.gov/_cache/files/a/6/a66c7bb7-275a-49e0-84a2-fd5aa3a09020/7300F8FCFDC32B0973D1A103B2D3A51385F87A1E4B5F0C336B739C527072EEC0.thomas-rossi-story.pdf#page=5)
corroborate the indexed identity and later OSS role. His
enlistment is earlier than the documented 1944 OSS service, but
the first OSS orders and any intervening assignment were not
located. His finished-lumber-products category names no employer.

For **Louis A. Nonni**, the [French Section roster](https://www.libreresistance.com/wp-content/uploads/2018/05/List-Agents.pdf#page=4)
identifies Louis Antoine Nonni with the American OSS, and a
[separate Maquis account](https://www.maquisdelain.org/archives_vdm/LA_VOIX_DU_MAQUIS-158.pdf#page=2)
corroborates his name, lieutenant rank, and July 1944 activity.
This supports the wartime identity, not a predecessor. The
same-initial 1942 Army entry did not have the matching protected
field, and the previously recorded Camp Ritchie roster is not a
dated transfer record. Neither becomes a published earlier role.

## Army civilian categories

Each row below has a matching indexed name and exact nonshared
protected reference. Readings follow the [Army occupation manual](https://catalog.archives.gov/medialive/23/2639/1263923/content/arcmedia/electronic-records/rg-064/asnf/100.1CL_SD.pdf).
The cards do not name any workplace or school.

| Indexed name | Army card date | Civilian category |
| --- | --- | --- |
| Michael F. Noah | September 11, 1942 | Lumberman, raftsman, or woodchopper |
| Marshall H. Noble | May 26, 1942 (reserve entry) | Automobile manufacturing occupation |
| Deane A. Noel | May 1, 1943 | Bookkeeper or cashier, except bank cashier |
| Joseph Noia | October 21, 1942 | Manufacture of miscellaneous finished lumber products |
| Loren A. Nolan | July 28, 1944 | Chemist, assayer, or metallurgist |
| Richard G. Nolan | October 6, 1942 (reserve entry) | Chemist, assayer, or metallurgist |
| Thomas A. Nolan | April 7, 1943 | Author, editor, or reporter |
| Orestes M. Nomico | March 30, 1943 | Student |
| Willard P. Norberg | August 24, 1942 (reserve entry) | Student |

All 25 filings give **Box 562, 230/86/37/06** on
[pages 343–344 of the index](https://www.archives.gov/files/iwg/declassified-records/rg-226-oss/personnel-database.pdf#page=343).
J. S. Noble's initials remain unexpanded. Robert D. Noble, Paul F.
Nolan and Nonni produced no protected match from the shortened-field
comparison; the six-digit references of Maj. Arthur G. Noble and
Maj. William F. Nolan were not padded into Army enlisted fields.
The searchable 1945 Army Register did not supply their concordant
name-and-reference entries; that is not proof they held no commission.

## Working coverage

| Measure | Total |
| --- | ---: |
| Printed rows linked | 23,978 / 23,978 |
| Active profiles with a documented attempt and source inspection | 23,933 / 23,933 |
| Profiles assessed for archival follow-up | 23,933 / 23,933 |
| Logged original-file reviews | 8 |
| Verified employment or self-employment | 790 (3.3009%) |
| Verified affiliation | 1,992 (8.3232%) |
| Requires archival review | 12,483 |
| Negative-protocol dispositions | 584 |
| Negative dispositions with one nonplanned log | 218 |
| Known commissioned within the one-log group | 22 |

A logged inspection is not proof of completed historical research.
[The coverage report](research_coverage.json) gives the exact overall
claim confidence, status, and personnel category counts. The next
all-personnel review starts at **Box 563, page 344, row 21**; the
first known commissioned filing in this queue is **row 41**.

To reproduce from a writable copy of the Batch 1297 checkpoint:

```sh
python3 -m oss_research --db "$CHECKPOINT" import-reviewed-evidence \
  research/evidence-box562-recheck_batch-1298_2026-12-02.json
python3 -m scripts.audit_protocol_dispositions --database "$CHECKPOINT" \
  --single-attempt --limit 25
```

The batch adds **25** research logs, **11** affiliations, **12**
claims (two high and ten medium, including one high-confidence
wartime identity claim), and **49** claim-to-source links. Replay
added no duplicates. SQLite integrity and foreign keys passed;
every printed field and link membership stayed intact. Identity
annotations changed on ten filings. All **960** Python tests passed.
The public website was not rebuilt or redeployed for this batch.
