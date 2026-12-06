# Batch 1448: Box 712 documentary review

Reviewed all **28** Box 712 filings,
[p. 428, rows 10–37](https://www.archives.gov/files/iwg/declassified-records/rg-226-oss/personnel-database.pdf#page=428),
Norman Silverman through Semeon Simollari at `230/86/40/06`.
Raw and normalized source data and row-to-person membership
are unchanged. Eleven resolution annotations changed.

## Documentary decisions

- **Semeon Simollari:** The [May 1944 personnel-board minutes,
  printed p. 64, entry XCV](https://digitalcollections.hoover.org/internal/media/dispatcher/331573/full#page=63)
  match the protected field, spell his given name Simeon and
  date his OSS assignment to **August 27, 1943**. The
  [congressional recognition notice](https://lynch.house.gov/2019/5/rep-lynch-presents-oss-congressional-gold-medal-us-army-private-semeon-sam-simollari)
  independently describes recruitment from the Army. The
  Army bulk card records **May 25, 1943**, while the board
  records **June 12, 1943** for Army entry. The two dates and
  citations are separate from the confirmed Army-to-OSS claim;
  no unverified induction-versus-activation explanation is
  asserted. The [cooks classification](https://catalog.archives.gov/medialive/23/2639/1263923/content/arcmedia/electronic-records/rg-064/asnf/100.1CL_SD.pdf#page=172)
  does not name a workplace. No earlier unit or civilian
  employer is established. The postwar business and the
  notice's uncertain birth year are excluded.
- **James U Simmons:** The [15th Infantry Regiment Association
  register, PDF image 12](https://www.15thinfantry.org/documents/interments/Interments-15thInfantry-ABMC.pdf#page=12)
  matches his full indexed name and protected field. It connects
  him to a wartime regiment without dating the posting or
  establishing its relationship to OSS. The padded Army
  comparison did not retrieve a card.
- **Clarence E Simms:** The exact August 1941 Army card
  documents a [textiles grouping](https://catalog.archives.gov/medialive/23/2639/1263923/content/arcmedia/electronic-records/rg-064/asnf/100.1CL_SD.pdf#page=173),
  not a named plant. The [Bataan biography](https://bataanproject.com/simms-pvt-clarence-e/)
  gives a different protected field and entry date. Its
  account of work for Booster Produce Company does not apply
  to the indexed Clarence E Simms.
- **Army comparisons:** **13** exact nonshared comparisons gave
  **10** name agreements, **1** discrepancy (Mario J Silvestri)
  and **2** misses; all **3** padded comparisons missed.
  Seventeen filings yielded bounded literal-name results.
  The exact agreements support dated events and **9** broad
  civilian or student categories. Rene Simard's January 1941
  intake predates COI and OSS; the civilian field could not
  be interpreted reliably. Frank G Simeone's [metal-stamping
  classification](https://catalog.archives.gov/medialive/23/2639/1263923/content/arcmedia/electronic-records/rg-064/asnf/100.1CL_SD.pdf#page=304)
  does not identify a metalworks. No date or occupation is
  assigned from Silvestri's disputed card.

## Coverage and reproducibility

Added **28** attempts, **19** affiliations, **20** claims
(**9** high, **10** medium, **1** conflicting), **17** citations
and **7** distinct documents. Revised one prior affiliation
and five claims; one high claim became confirmed. The import
replayed without increasing counts. SQLite integrity, foreign
keys and the automated 200-profile audit passed.

Box 712 dispositions: **11** temporal reviews, **9** identity
reviews, **7** primary archival reviews and **1** existing
identity conflict. Cumulative: **45,391** attempts, **17,197**
citations, **9,861** documents and **11,064** profiles with
primary archival-review status. All **23,978** index rows are
linked. All **23,930** active profiles have a logged attempt,
first source check and archival assessment. **824** (**3.4434%**)
have a verified named employer and **2,251** (**9.4066%**) a
verified affiliation. An assessment does not complete the
research protocol. See the [coverage tables](research_coverage.md).

## Public projection

The staged Pages-base build has **26,311** HTML files
(**26,310** directory routes plus 404). No routes were lost;
the 15th Infantry Regiment page and one source-register page
were added. All **23,930** profiles match **26** public shards;
the **11** legacy redirects and all internal links resolve.
The **55,963** external links were inventoried, not all fetched.
Static type checking, all **1,613** Python tests and all **108**
selected browser checks passed, including **30** axe checks on
phone, tablet and desktop.

All **67** manifest assets match (**207,536,942** bytes).
The independent privacy scan found **0** unexpected identifier
matches in **26,383** artifacts. Manifest SHA-256:
`5150b0fb00e1c8bfadd8ad0bcf28d71acd6cfaa37e84e05a6a35f28a46023cb0`.
The build initially ran out of scratch space; removing only
reproducible staging copies allowed a clean full build. This
batch has not been deployed. The [Batch 1445
release](release_batch_1445.md) is still public.

Replay on a private copy of the audited Batch 1447 checkpoint:

```sh
python3 -m oss_research --db "$NEXT_CHECKPOINT" import-reviewed-evidence \
  research/evidence-box712-closeout_batch-1448_2026-12-06.json
python3 -m oss_research --db "$NEXT_CHECKPOINT" audit-profiles --sample-size 200
python3 -m oss_research --db "$NEXT_CHECKPOINT" coverage-report
```

Next: [Box 713](../research/box713-opening_2026-12-06.md), **32** filings.
