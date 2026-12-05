# Batch 1389: Box 653 documentary review

Checked all **24** Box 653 filings at `230/86/39/05` against the printed
index: p. **396**, rows **33–46**, and p. **397**, rows **1–10**. The
index spellings, ranks and notes are unchanged, including the literal
`S/Lt` and `French` note for Willy H. Rocker. No rows or person links
were added, removed or merged.

## Evidence and corrections

- **Fred Rodell.** The indexed corporal's exact protected-field match
  identifies a February 1943 Army intake for Fred J. Rodell, born in
  Germany in 1920. [Holocaust Museum Houston](https://hmh.mwmdigital.com/survivor/143/)
  identifies him as **Alfred Rosenfeld**, documents his 1943 draft and
  describes an earlier job as a restaurant porter in New York. The
  [wartime roster compilation](https://rijo.hier-im-netz.de/pdf_2/EN_BY_JU_soldiers.pdf#page=16)
  ties Rodell/Rosenfeld to OSS. [Haverford's finding aid](https://library.haverford.edu/finding-aids/files/827.1.pdf#page=5)
  describes the different, Philadelphia-born Yale law professor. The
  earlier Yale affiliation and identity attribution are rejected under
  their stable IDs and excluded from public data. The restaurant is
  unnamed, and neither the museum nor the separate Army textile category
  establishes the last civilian job before the draft.
- **Cornelia Rockwell.** An [April 1946 account](https://archive.dartmouthalumnimagazine.com/article/1946/4/1/1931)
  names Cornelia and places Inter-American Affairs before OSS. The
  [family history](https://lims.minneapolismn.gov/download/Agenda/1263/2025/PLAN11707_103514thAveSE_StaffReportwithattachments.pdf#page=308)
  describes student-exchange work in Washington beginning in July 1942
  and an explicit transfer to OSS. Its name, “Institute of
  International Affairs,” does not settle the legal or payroll entity,
  so the immediate program affiliation is qualified and not counted as
  a named employer. Smith College and the University of Minnesota are
  earlier **student** affiliations, not workplaces.
- **Sverre B. Rockne.** The exact Army record's Norway and 1920 fields
  support the match to the [Norwegian seafarer register](https://krigsseilerregisteret.no/en/sjofolk/657504),
  which preserves the variant Rogne. The [ship register](https://www.krigsseilerregisteret.no/skip/22663)
  places him on the civilian *M/S Pleasantville* from 28 May to 8 June
  1942, before OSS and before his September Army intake. The vessel is
  not treated as evidence of a named employer or final civilian role.
- **Stuart W. Rockwell.** His [Foreign Service interview](https://tile.loc.gov/storage-services/service/mss/mfdip/2004/2004roc01/2004roc01.pdf#page=2)
  dates his entry to 1941; the [May 1942 journal](https://afsa.org/sites/default/files/fsj-1942-05-may_0.pdf#page=44)
  documents a dual designation as third secretary and vice consul in
  Panama. His [Truman Library interview](https://www.trumanlibrary.gov/library/oral-histories/rockwell)
  places the Panama post before his draft; the card dates Army intake to
  11 October 1944. The first OSS duty date was not established.
- Seven exact Army field matches include five usable civilian
  categories. Merle W. Rock has a metalworking category, Abraham H.
  Rockman a sales category and Oscar Rodbell a photography category;
  none identifies a firm. The French archive and wartime literature
  suggest a match to Willy Rocker without proving earlier employment.
  Robert E. Rodes's trade work in Morocco is documented after the
  war; it is not pre-OSS evidence. John B. Rodd's identity conflict is
  unchanged.

## Checkpoint

Added **24** reviewed attempts and **17** new claims (**1 confirmed**,
**9 high**, **7 medium**). Two earlier Fred Rodell claims were rejected;
three Stuart Rockwell claims were updated. Net change: **15** public
claims. Box outcomes: **13** archival-review, **4** temporal-review,
**3** occupation-only, **2** identity-review, **1** conflicting and
**1** completed. The original personnel jackets were not examined.

All **23,978** printed rows link to **23,932** active profiles. All
profiles have a documented attempt, source inspection and archival
assessment; **11,853** remain in archival-review status. The working
totals are **43,938** attempts, **15,879** citations to **9,262**
distinct source documents, **810** verified named-employer profiles
(**3.3846%**) and **2,150** verified-affiliation profiles (**8.9838%**).
The decline in the employer count is the Rodell correction. See the
[coverage report](research_coverage.md) for full status and confidence counts.

SQLite integrity, foreign keys, immutability of printed fields and
record-to-person links, repeat import, the 200-profile audit and 24
targeted staged profiles passed. The Python suite ran **1,389** tests;
the one database-dependent case passed separately against the private
checkpoint. The staged release contains **16,365** public claims. Its
manifest matched **67** assets (**197,319,441 bytes**) and redaction
found no unexpected full service numbers across **69** artifacts.
Manifest SHA-256:
`5c5ef2ea7cf738219851b9c5e5f22d352f6fa2697ebaf70edb7a2abd5d176eda`.

Replay the [evidence bundle](../research/evidence-box653-closeout_batch-1389_2026-12-05.json)
against a private copy of the preceding checkpoint:

```sh
python3 -m oss_research --db "$NEXT_CHECKPOINT" import-reviewed-evidence \
  research/evidence-box653-closeout_batch-1389_2026-12-05.json
```

Next: **Box 654**, **20** filings on printed p. **397**, rows **11–30**.
