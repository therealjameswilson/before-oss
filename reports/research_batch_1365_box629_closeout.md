# Batch 1365: Box 629 documentary review

Reviewed **18** filings at **230/86/39/01**, printed p. **382**, rows
**6–23**. Rendered columns confirm names, grades, boxes and the literal
`No first n` note. The adjacent Box 630 row **24** is a separate printed
Radaszewski filing with `Extract fr`; its source row and existing link
to the same person were preserved.

## Findings

- **Gregory L. Rabassa.** The [Library of Congress biography](https://blogs.loc.gov/copyright/2022/10/copyright-in-translation-gregory-rabassa/)
  and [Dartmouth profile](https://home.dartmouth.edu/news/2014/04/alumnus-was-gabriel-garcia-marquezs-renowned-translator)
  support an Army pathway and earlier college studies. The matched
  [Army card](https://catalog.archives.gov/id/1263923) specifically
  records **Enlisted Reserve Corps entry on 5 August 1942**, not
  active-duty entry or the first OSS order. No wartime cryptographic
  duties are attributed to the earlier Army intake. The [Dartmouth
  trustee report](https://archive.dartmouthalumnimagazine.com/article/1945/5/1/trustee-meeting)
  records his BA award voted in **April 1945** under wartime academic
  adjustments; neither the class of 1944 nor the degree date fixes
  his last date of pre-service attendance. His Army card's automobile
  occupation code does not identify a job at any particular company
  or cancel the education record.
- **Benjamin Max Racusin.** The rare full name, wartime officer
  status and explicit OSS service in the [obituary](https://www.legacy.com/us/obituaries/legacyremembers/benjamin-racusin-obituary?pid=179097739)
  strongly link him to the indexed first lieutenant. The [Johnsonburg
  local history](https://johnsonburgcommunitytrust.org/blog/johnsonburgsjewishconnection)
  corroborates earlier Alfred University attendance and teaching in
  Oswego. The obituary identifies the work as high-school history and
  political-science teaching and athletic coaching before military
  service. The legal employer is unverified; the [public library's
  1942 school yearbook gallery](https://fultonhistory.com/my%20photo%20albums/Old%20Year%20Books/Oswego%20NY%20Year%20books%20donated%20by%20Oswego%20Public%20Library/Oswego%20High%20School%201942%20Yearbook/index.html)
  did not supply an inspectable faculty page. The obituary separately
  describes his Army athletics assignment in Miami Beach and a later
  posting at Lowry before December 1944 OSS recruitment. The [Air Force
  installation history](https://media.defense.gov/2025/Jun/11/2003736644/-1/-1/0/AIRFORCE_BASES_US%20V1OPT.PDF#page=349)
  confirms **Lowry Field** as the wartime name, not the personal posting.
  No direct transfer or named school employer is asserted.
- **Six other Army cards.** Exact nonshared matches document Army entries
  for Carl H. Raab (**8 October 1942**), Carlo A. Racano (**4 March
  1943**), Melbourne L. Rackett (**23 October 1942**), Simon Rad
  (**19 June 1943**), Edward J. Rada (**27 June 1942**) and Alex Radak
  (**22 March 1943**). Their civilian categories are qualified,
  respectively: student, miscellaneous electrical-equipment manufacture,
  chauffeurs/drivers, general-office clerk, slaughtering/meat preparation,
  and aircraft building. Those categories name no schools or companies.
  The [official Army history](https://arsof-history.org/articles/v4n1_myitkyina_part_1_page_1.html)
  identifies Melbourne L. Rackett in OSS by early 1944, not his first
  OSS order or earlier unit. No matching Army card was found for the
  bounded Gale W. Rablin, Norman E. Rachel or John W. Raczkiewicz checks.
- **John M. Radaszewski.** The two printed rows agree on full indexed
  name, rank and protected field. The Army card agrees on the protected
  field and given names, but shows `RADASZE SKI` rather than
  `Radaszewski`. Removing spacing alone does not restore the missing
  letter. The original identity claim was corrected under its stable
  key; neither the Army date nor an occupation was assigned. Check
  both OSS files and the original Army card image.

## Checkpoint and verification

Added **18** research attempts, **17** affiliations and **18** claims
(**1 high**, **17 qualified medium**). Two existing Rabassa affiliations
and three existing claims were revised under their stable keys. The
batch added **41** net claim-to-source links and **2** organizations.
Batch dispositions: **9** archival review, **6** temporal review,
**2** occupation-only, **1** identity review.

Index coverage is **23,978 / 23,978**. All **23,932** active profiles
have a documented attempt, source inspection and archival assessment.
**805** have a verified employer (**3.3637%**); **2,098** have a verified
affiliation (**8.7665%**). **12,041** remain in archival-review status.
The working database has **15,313** citations and **8,964** distinct
source documents. See the [full coverage and confidence counts](research_coverage.md).
Documented inspection does not establish that a person's research is complete.

SQLite integrity, foreign keys, printed-field and row-mapping preservation,
and idempotent re-import passed. All seven [200-profile audit](profile_audit.md)
checks passed. The Python suite ran **1,267** tests, with the single skipped
private fixture passing separately. Nine public profile projections were
checked directly. The export contains **15,939** public claims, with
**67** verified assets (**193,353,750 bytes**; manifest SHA-256
`abb66e97aa9adb9f8d262a8281dcc7cd9bd9fccc1444c83487fed6565b418270`).
The **69**-artifact public identifier audit found no unexpected full
identifiers. This is a staged export, not a site build or deployment;
the public site remains the [Batch 1360 release](release_batch_1360.md).

Resume from the closed private `batch1365-box629-recheck.sqlite` or
replay the reviewed evidence into a private copy of the Box 628 checkpoint:

```sh
python3 -m oss_research --db "$NEXT_CHECKPOINT" import-reviewed-evidence \
  research/evidence-box629-closeout_batch-1365_2026-12-05.json
```

Next: **Box 630**, **24** printed filings: p. **382**, rows **24–46**,
and p. **383**, row **1**. The first row shares an already reviewed
person entity with Box 629; do not double-count it as a new person.
