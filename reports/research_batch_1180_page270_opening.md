# Batch 1180: page 270 opening checkpoint

This checkpoint has **1 first review** and **3 cited claims**: one
confirmed, one high, and one medium. **45** profiles on page 270 still
await their first review. It is not part of the page 269 public release.

The [released FBI file](https://vault.fbi.gov/William%20J%20Donovan%20/William%20J%20Donovan%20Part%2003)
summarizes **Duncan Chaplin Lee's** War Department records and dates his
employment with **Donovan, Leisure, Newton, and Lumbard** from
September 1939 to July 1, 1942. Use the period spelling supported by
the department record, Lee's statement and independent
[New York court history](https://www.nycourts.gov/courts/ad1/centennial/Bios/omcgivern2.shtml),
not the Irvine name in the later [Yale finding aid](https://ead-pdfs.library.yale.edu/5674.pdf#page=4).

Lee's statement describes his part-time **Russian War Relief**
general-counsel and board work as an arrangement through the law firm,
not a separate verified salary or employer. A
[CIA historical review](https://www.cia.gov/resources/csi/static/Intel-Officers-Bookshelf-58.2.pdf#page=12)
dates his **Coordinator of Information** appointment to spring 1942,
whereas Yale describes a direct move from private practice to the
newly created OSS. Keep the government predecessor qualified and seek
the effective appointment and commissioning orders in Box 441. The
different dates could reflect overlapping work or retrospective naming.

The working database has **23,056/23,933 (96.3356%)** with a recorded
research attempt, **724 (3.0251%)** with a verified named employer,
**1,751 (7.3163%)** with a verified affiliation, and **21,819 (91.1670%)**
assessed for archival follow-up. **877** still have no first attempt
overall. All **23,978** original index rows remain linked.
The two targeted regression tests and the SQLite integrity and foreign-key
checks passed; reimport left the claim and attempt counts unchanged.

Use the private `research/backups/batch1180-page270-working.sqlite`,
or replay the checkpoint on a copy of the page 269 final database:

```sh
python3 -m oss_research --db CHECKPOINT import-reviewed-evidence research/evidence-page270-duncan-lee_batch-1180_2026-11-30.json
```

The pinned preliminary Army comparison for page 270 saw **18** exact
field rows, **16** with candidates, and **6** separate short-field
comparisons. These counts are discovery, not identity decisions or first
reviews. The literal-name census is also saved for disambiguation.
