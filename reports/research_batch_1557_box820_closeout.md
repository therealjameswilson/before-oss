# Batch 1557: Box 820 documentary review

Reviewed all **33** printed filings at **230/86/43/01**:
p. 492 rows **41–46** and p. 493 rows **1–23, 25–27 and 32**.
The protected comparison returned **7** agreeing Army cards
and **4** misses (**2** exact and **2** padded). A separate
literal-name search returned leads for **15** filings; none
was capped. The checks did not merge any rows or people or
alter the interleaved Box 821 filings.

- **Erwin H Watts:** the [published study's manuscript](https://pure-oai.bham.ac.uk/ws/files/40535063/Nolte_Shear_and_Yelvington.From_Ethnographic_Knowledge_to_Anthropological_Intelligence.Revised_version_resubmitted_12_April_2017_.pdf#page=22)
  expressly cites the Box 820 personnel file in note 55;
  the [American Field Service roster](https://the-afs-archive.org/grouping/france-1940)
  independently names Erwin Hoy Watts as an ambulance
  driver in France. The AFS stint was volunteer service,
  not verified paid employment or a direct transfer to OSS.
- **Robert Wauchope:** the [scholarly obituary](https://www.cambridge.org/core/services/aop-cambridge-core/content/view/B46488AE02F872074BF0B6A1B6CA5958/S0002731600079476a.pdf/obituary_robert_wauchope_19091979.pdf#page=6)
  puts his leave from Tulane before his Naval Reserve
  commission and subsequent OSS assignment. Tulane is
  the last documented civilian employer; the Navy
  affiliation is the immediate predecessor. Separate
  claims cover the University of Georgia and UNC.
- **Meredith Weatherby:** the [Ceylon Government Gazette](https://diglib.natlib.lk/bitstream/handle/123456789/28775/031_1943-JANUARY-JUNE_9088_I_E.pdf?isAllowed=y&sequence=1#page=2)
  documents recognition as vice consul in Colombo in
  February 1943 after the earlier Osaka posting. The
  [Foreign Service Journal](https://afsa.org/sites/default/files/fsj-1946-08-august_0.pdf#page=25)
  dates his resignation for Army service to early 1943.
  Neither is an exact reporting or OSS transfer date.
- **James P Watts Jr. and Gerald Weathers:** concordant
  Army records date earlier branch-level entry to 1940.
  Six Army occupational observations no longer carry
  civilian work end dates derived from card dates. The
  November 1945 observation for Charlton A Weaver
  corroborates identity, not an earlier assignment.
- **Unresolved leads:** the Wayne University candidate
  is not adopted as Robert Silas Wattles without a
  wartime bridge. The Richard Watts Jr. OWI/newspaper
  candidate and the undated Edrie C Way teaching lead
  are not assigned as pre-OSS jobs.

Box outcomes: **14** identity review, **11** chiefly
archival, **6** occupation-only and **2** retained
verified-employer queue statuses. Queue labels describe
the workflow; a named civilian government affiliation
does not become employment in the employer analytics.

## Verification and continuation

The bundle reproduced byte for byte. Reimport did
not duplicate attempts. Independent imports and the
export input agreed across **10** tables, all six
outside-box comparisons passed, and SQLite integrity
and foreign-key checks passed. All **1,820** Python tests
passed on rerun after temporary disk cleanup. The
**200-profile** structural audit passed. The staged data
passed the scoped positive and negative profile checks;
all **67** manifest assets verified and **69** public
artifacts contained zero unexpected protected identifiers.

[Coverage](research_coverage.md): **23,978** printed
rows linked to **23,930** active profiles. Each active
profile has a documented source inspection and has
been assessed for archival need. That does not mean
the full research protocol or physical file inspection
is complete. **48,368** documented attempts, **847**
verified-employer profiles (**3.5395%**), **2,387**
verified-affiliation profiles (**9.9749%**), **9,990**
chiefly archival profiles, **19,448** citations and
**10,808** distinct source documents.

Claims attached to affiliations meeting the employer
analytics' named-employment or self-employment criterion,
before the confidence or publication filters: **112**
confirmed, **1,212** high, **423** medium, **13** low,
**8** conflicting and **2** unresolved.

The checkpoint and public-data staging are local; the
last confirmed Pages release is [Batch 1554](release_batch_1554.md),
through Box 817. No Pages deployment was attempted here.

Resume from `research/backups/batch1557-box820-audited.sqlite`.
SHA-256: `3983e4a9785a3fc55f6ec5fc9b0f0bc9de2be4b7dfa77bb7da13cfd38ba1a59e`.
Next: [Box 821](../research/box821-opening_2026-12-07.md).

```sh
python3 -m oss_research --db PATH_TO_PRIOR_CHECKPOINT_COPY import-reviewed-evidence \
  research/evidence-box820-closeout_batch-1557_2026-12-07.json
```
