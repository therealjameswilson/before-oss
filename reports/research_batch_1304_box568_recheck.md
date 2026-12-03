# Batch 1304: Box 568 single-log dispositions

The audit revisited **25** profiles in **Box 568, 230/86/37/07**
on [printed page 347](https://www.archives.gov/files/iwg/declassified-records/rg-226-oss/personnel-database.pdf#page=347).
Each had one nonplanned log under the previous negative-protocol
disposition. The printed names, ranks, notes, box and location
remain unchanged.

## Justin E. O'Donnell

The [Washington Post obituary](https://www.washingtonpost.com/archive/local/1983/08/26/je-odonnell-dies/cc0b8010-9b3f-45f0-a01c-f4b8017be14f/)
reports Army entry as a private, a commission and Counter-Intelligence
Corps duty in Panama, followed by transfer to OSS. A
[declassified U.S. Senate summary](https://www.archives.gov/files/research/jfk/releases/2022/157-10014-10106.pdf#page=5)
independently identifies prior OSS service. Panama is the
**probable immediate predecessor**, not a signed direct transfer.
The indexed first-lieutenant grade is preserved; the checked
short-field Army comparison offered no protected match.

Two 1935 [Bucknell University Junior College](https://beaconarchives.wilkes.edu/BS1.7.pdf#page=3)
student papers name him as sophomore class president. This is
student status, not employment or an assumption about the modern
institution. Dickinson School of Law graduation is reported,
but its date relative to OSS remains unverified. No civilian
workplace was established.

## Myrl K. O'Donnell

The original nonshared protected field and name match the
**March 31, 1943 Women's Army Auxiliary Corps** entry. The
[Adjutant's Office list](https://www.archives.gov/files/research/jfk/releases/104-10165-10120.pdf#page=105)
names T/3 Myrl O'Donnell, the rank printed in the index. The
underlined middle character was inspected in the image and reads
as K; some OCR renders it L. The exact protected match is
independent of that reading. Neither source supplies her first
OSS appointment or proves a direct transfer. The dated entry is
WAAC, not a backward substitution of the later WAC name.

Civilian code **104** is a general clerical category. It does
not identify an office, employer or work interval.

## Other Army and archival findings

| Filing | Treatment |
| --- | --- |
| John A Oconnor | The exact March 8, 1943 Army match records code 717, pattern/model maker except paper. Workplace and timing relative to OSS are unverified. |
| William H Odonnell | The exact September 16, 1940 Army entry predates COI and OSS. Code 727 is construction or maintenance painter, not an employer. |
| Raymond R Oconnor | The February 13, 1939 candidate requires a restored leading zero. It remains a lead without independent confirmation; no Army posting or civilian category is assigned. |
| Joseph J Oddo | The exact November 18, 1942 Army comparison supports identity. The code 993 remains undefined, not a claim of unemployment. |
| William K Odell | The exact August 7, 1946 Army comparison supports identity, not pre-OSS service or work. |

Army manual images 171 and 174 were checked visually. The original
“CSP” and “also AS” for Edward V Oconnor were not expanded.
M G Odonnell and Marian G Odonnell retain separate filings.
Miyoji Oda's earlier reviewed War Relocation Authority evidence is
context, not employment; the roster could not be reopened during
this pass and does not date the transition into OSS.

## Working coverage

| Measure | Total |
| --- | ---: |
| Printed rows linked | 23,978 / 23,978 |
| Active profiles with documented source inspection and archival assessment | 23,933 / 23,933 |
| Logged original-file reviews | 8 |
| Verified employment or self-employment | 793 (3.3134%) |
| Verified affiliation | 2,005 (8.3776%) |
| Requires archival review | 12,520 |
| Negative-protocol dispositions | 482 |
| Negative dispositions with one nonplanned log | 116 |
| Known commissioned within the one-log group | 4 |

Next: **Box 569, page 347, row 36**; the next known commissioned
single-log filing is **page 348, row 5**. A logged inspection is
not a completed historical protocol. See [exact confidence and
status counts](research_coverage.json).

## Replay

On a writable copy of the Batch 1303 checkpoint:

```sh
python3 -m oss_research --db "$CHECKPOINT" import-reviewed-evidence \
  research/evidence-box568-recheck_batch-1304_2026-12-03.json
python3 -m scripts.audit_protocol_dispositions --database "$CHECKPOINT" \
  --single-attempt --limit 25
```

The import adds **25** unique logs, **9** affiliations and claims
(two high, seven medium), **26** claim-to-source links and **16**
citation records for **9** newly represented documents. Replay
adds no duplicates. Integrity, foreign keys, immutable fields,
link membership, scoped identifier redaction and the seven checks
in the 200-profile audit passed. All **979** Python tests passed. The
[deployed snapshot](release_batch_1300.md) remains on Batch 1300.
