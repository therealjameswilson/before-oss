# Batch 1388: Box 652 documentary review

Reviewed all **30** filings on printed page **396**, rows **3–32**, at
`230/86/39/05`. The printed name, rank, box and location columns were
checked against the page image; full service numbers were kept private.
Alfred Roch's `Capt` is printed in the middle-initial column, with an
empty rank cell. The raw fields and separately corrected normalized
rank remain unchanged.

## What the sources establish

- **Raymond G. Rocca** analyzed Italian broadcasts for the FCC's federal
  broadcast monitoring service before OSS. The
  [agency biography](https://www.archives.gov/files/research/jfk/releases/2018/104-10150-10011.pdf#page=50)
  places the two appointments in May 1942 and April 1944; the
  [1975 interview summary](https://www.archives.gov/files/research/jfk/releases/2018/104-10150-10011.pdf#page=2)
  puts them in April 1942 and around September 1943. Both support the
  sequence, but neither settles the end date or excludes an intervening
  assignment. The service was initially the Foreign Broadcast Monitoring
  Service, renamed the Foreign Broadcast Intelligence Service in July
  1942 ([historical agency description](https://www.govinfo.gov/content/pkg/GOVPUB-S-PURL-LPS659/pdf/GOVPUB-S-PURL-LPS659.pdf#page=253)).
  Earlier Berkeley degrees and doctoral study are recorded as education,
  not university employment or a documented doctorate.
- **Colonel Henson L. Robinson** was a career Army field artillery
  officer. The [NPS archival study](https://irma.nps.gov/DataStore/FileSource/Get/2205578?filename=Chambers_2008_OSSTrainingintheNationalParksandServiceAbroadinWWII.pdf#page=74)
  links the exact name and rank to later OSS service. A cited wartime
  order and a [1946 Army journal listing](https://tradocfcoeccafcoepfwprod.blob.core.usgovcloudapi.net/fires-bulletin-archive/1946/SEP_1946/SEP_1946_FULL_EDITION.pdf#page=46)
  corroborate identity. The first named domestic headquarters and
  training assignments were **within** OSS; his last pre-OSS unit
  and transfer date are unknown.
- **Ten** matching Army intake records give **nine** civilian categories.
  James R. Robinson's category concerns fire-department work and John W.
  Robinson Jr.'s concerns mechanics and repairs; neither names an employer.
  James C. Robinson's 1940 intake predates OSS, but his civilian entry
  is nonspecific. The seven later enlistment or reserve dates are not
  proof of when the person entered OSS or of a direct transfer. A
  protected-field match supports the printed Phillip against Army
  Philip and the printed Anthony A. Rocco against Army Anthony A. Rocca;
  the spellings are variants, not silent changes or new merges. Phillip's
  card names no school. Vincent M. Rocca's sales category does not
  establish a store or a civilian broadcast job.
- **Roy M. Robinson's** intake category is residual mineral extraction,
  not the separate petroleum-production code. The later Union Oil lead
  is unlinked and did not place him on the oil-company list.
- The [Confracourt dossier listing](https://mairie-confracourt.fr/histoire/)
  is a lead for Alfred Roch, not a confirmed match; the dossier itself
  could not be retrieved during this review. The
  [French resistance register](https://www.museedelaresistanceenligne.org/musee/doc/pdf/ressource_source/SHDGR_16P_R.pdf#page=398)
  lists Robert Lionel Rochard, but the rankless OSS entry gives no
  independent link to that name or service. Neither French career was
  assigned to an indexed person. The original Box 652 jackets were not
  examined.

## Checkpoint and verification

Added **30** documented attempts, **22** affiliations, **23** public
claims (**9 high**, **14 medium**), and **19** citation records covering
**9** additional distinct source documents. Box outcomes: **16**
archival-review, **10** temporal-review, **2** occupation-only, and
**2** identity-review. No source row, printed value or row-to-person
link was added or removed. The import refreshed identity evidence
on **12** links and raised one identity status.

All **23,978** printed rows remain linked to **23,932** active profiles.
There are **43,914** documented attempts, **15,853** citations to
**9,245** distinct source documents, and **11,861** profiles requiring
archival review. **2,145** profiles have verified affiliations (**8.9629%**)
and **811** have verified named employers (**3.3888%**). See
[coverage and confidence counts](research_coverage.md). Logged
inspection and archival assessment are not a completed prehistory.

SQLite integrity, foreign keys, repeat import, the stratified
200-profile audit and all **30** staged profiles passed. The Python
suite ran **1,383** cases: **1,382** passed directly, and the one
database-dependent case passed separately against the private checkpoint.
The public projection contains **16,350** published claims; manifest
verification covered **67** assets (**197,175,835 bytes**), and the
redaction audit found no unexpected full service numbers in **69**
artifacts. Manifest SHA-256:
`90a878819ce97c105d753784a79000d13b10b7cdef02e117af5aa94ac89a4cce`.

Batch 1388 was staged, not deployed. Live Batch 1382 still reports
**811** verified-employer profiles, **2,137** verified-affiliation
profiles and **16,267** published claims.

Replay the [evidence bundle](../research/evidence-box652-closeout_batch-1388_2026-12-05.json)
into a private copy of the preceding checkpoint:

```sh
python3 -m oss_research --db "$NEXT_CHECKPOINT" import-reviewed-evidence \
  research/evidence-box652-closeout_batch-1388_2026-12-05.json
```

Next: Box **653**, **24** filings on printed p. **396** rows **33–46**
and p. **397** rows **1–10**.
