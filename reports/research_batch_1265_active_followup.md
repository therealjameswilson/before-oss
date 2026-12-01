# Batch 1265: Adjudicate the three active in-progress profiles

This follow-up records three manual, source-backed review outcomes. It
does not mark their research protocols complete. The independently
verified public site remains [Batch 1264](release_batch_1264.md).

- **Lorenz E. A. Eitner (page 133, row 28; Box 215):** The
  [Princeton memorial](https://paw.princeton.edu/memorial/lorenz-e-eitner-52)
  dates his Duke degree to 1940 and says he then attended Princeton,
  leaving in 1943 for the Army and OSS.
  [Stanford](https://stanfordmag.org/contents/obituaries-5523)
  corroborates his Duke studies before his intelligence work. The new
  earlier Duke student affiliation is not employment; the first Army
  posting still needs orders or a signed chronology.
- **Van Harvey English (page 136, row 42; Box 220):** Dartmouth's
  [October 1946 appointment notice](https://archive.dartmouthalumnimagazine.com/article/1946/10/1/faculty-appointments)
  gives 1936 for his Colorado State College of Education graduation;
  its [November account](https://archive.dartmouthalumnimagazine.com/article/1946/11/1/with-the-faculty)
  gives 1939 and identifies his OSS work from 1942 to 1945. Both
  support the institution and pre-OSS student status, not one exact
  graduation year. Clark graduate geography is separately qualified
  because the notices do not date his enrollment or doctorate.
  Dartmouth's appointment is postwar and is not a pre-OSS employer.
  The [Colorado yearbook collection guide](https://libguides.unco.edu/c.php?g=141125&p=958877)
  was inspected, but its item gateway returned HTTP 403.
- **Eric S. Erickson (page 137, row 18; Box 221):** A
  [Swedish government petroleum study](https://lagen.nu/sou/1947:14)
  identifies the Pennco and Nordbensin import facilities separately
  in the later 1930s. The [1945 committee report](https://www.riksdagen.se/sv/dokument-och-lagar/dokument/utlatande/forsta-kammarens-andra-tillfalliga-utskotts_e61ctfua14/html/)
  names Bensinaktiebolaget Pennco, and the
  [Federal Reserve circular](https://fraser.stlouisfed.org/title/federal-reserve-bank-new-york-circulars-466/45-42-foreign-funds-control-press-release-regarding-general-license-32a-amended-17830/fulltext)
  has four distinct Pennco listings. These records document companies,
  not his posts or start dates. The existing qualified Pennco finding
  is unchanged. Box 221 and Swedish commercial registers remain targets.

| Working SQLite measure | Count |
| --- | ---: |
| Printed rows linked | 23,978 / 23,978 |
| Active profiles first-inspected and assessed for archival follow-up | 23,933 / 23,933 |
| Verified affiliations or statuses | 1,951 |
| Verified employers or self-employment | 781 |
| Active profiles still marked in progress | 0 |
| Requires archival / identity / temporal review | 12,238 / 4,433 / 269 |
| Conflicting sources / complete research status | 697 / 362 |
| Citation records / unique source documents | 13,179 / 8,174 |

The three new cited claims are two high-confidence student affiliations
and one medium-confidence, temporally qualified student affiliation. No
original A1-224 file was inspected. The count labeled archival coverage
means follow-up was assessed, not that the file was retrieved.

To reproduce, import the [reviewed bundle](../research/evidence-active-followup_batch-1265_2026-12-01.json)
into a writable copy of the Batch 1264 checkpoint:

```sh
python3 -m oss_research --db "$CHECKPOINT" import-reviewed-evidence \
  research/evidence-active-followup_batch-1265_2026-12-01.json
```

The original checkpoint was preserved. Reimporting the bundle did not
duplicate any of the three claims or attempts; SQLite quick and
foreign-key checks and all 864 Python tests passed.
