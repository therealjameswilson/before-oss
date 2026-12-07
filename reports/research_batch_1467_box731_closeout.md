# Batch 1467: Box 731 documentary closeout

Reviewed **29** indexed filings at **230/86/41/02**: printed
p. 439, rows 38–46, and p. 440, rows 4–22 and 26. Both
spans and the Box 732 interleaving were checked in serial-safe
PDF crops. The two John P Spauldling rows stay separate; only
one prints **1st Lt**. The adjacent Deforest Spencer rows in
Boxes 731 and 732 remain distinct index records already linked
to the same person by the matching protected field.

## Findings

- **Ephraim Speiser.** The [Penn finding aid](https://archives.upenn.edu/collections/finding-aid/upt50s742/)
  and [1926 bulletin](https://www.jta.org/archive/dr-ephraim-a-speiser-who-was-among-recipients)
  support the Guggenheim fellowship as research funding, not an
  employer. Penn dates the assistant professorship to 1928 and
  the promotion to professor to 1931, with a later chairmanship
  whose start date is not given. Penn remains the last documented
  civilian employer. The probable direct transition to OSS is
  separately qualified; no appointment or leave date is inferred.
  The bulletin announces a planned Baghdad post, not its actual
  commencement. Francis E Speizer remains separately unresolved.
- **Robert Dent Spaur.** The [memorial biography](https://memorial.fieldsofhonor.com/case/27663-spaur-robert-dent)
  reports Green River Distillery employment and college attendance
  before the Army entry dated 5 February 1943. The Army card gives
  student as the civilian category. Neither record names a school
  or establishes which role came last. The named distillery is
  published as a qualified earlier employer, without inferring
  a plant, title, legal owner or successor. The
  [National Park Service history](https://home.nps.gov/articles/oss-in-action-the-mediterranean-and-european-theaters.htm)
  corroborates wartime identity, not the civilian work or
  effective OSS transfer.
- Twelve exact-field and three padded comparison-only checks
  yielded six exact name agreements, two materially different
  names and seven misses. Neither George Spadero nor Joe G
  Speigler is assigned the different Army name's history. Samuel
  I Spector's card shows a reserve event, not active-duty entry.
  The five other Army cards date intake but not civilian tenure
  or the first military posting. Charles F Spalding's namesake
  remains an unconfirmed lead, and eleven literal John C Sparks
  candidates do not establish identity.

## Coverage and checks

**29** additional documented reviews, **45,931** total.
Staged: **23,978** linked printed rows; **23,930** active
profiles with a logged source inspection and archival assessment;
**827** with verified employment or self-employment (**3.4559%**);
**2,278** with verified affiliations (**9.5194%**); **10,781**
primarily awaiting archival review; **17,605** citations and
**9,996** distinct source document keys. A logged inspection
does not show that the complete protocol or original file
examination was performed. See [research coverage](research_coverage.md).

Cohort outcomes: **one** verified employer, **one** documented
earlier employer, **five** occupation-only, **12** identity
review, **two** source conflicts, and **eight** principally
archival review. Eight identities are high confidence, two
conflicting, and 19 unresolved.

SQLite integrity and foreign keys passed on the baseline, final
checkpoint, independent replay and export input. The reusable
[checkpoint audit](../scripts/audit_reviewed_checkpoint.py)
compared stable fields in nine tables. Nine identity annotations
changed, including Spencer's linked Box 732 row; printed fields
and row mappings did not change. The 200-profile structural
audit and **1,702** Python tests passed. All **96** browser
checks passed across desktop, phone and tablet, including
**30** accessibility checks and the targeted Batch 900 regressions.

The type-checked candidate contains **26,335** HTML files.
All **23,930** direct profiles match **26** shards and **11**
legacy redirects. Two routes were added and none were lost.
All internal links resolve. The site now labels medium-confidence
affiliations as qualified leads and does not treat a standalone
occupation code as documented civilian employment. The
**67** manifest assets verified. The identifier audit found no
unexpected matches in **26,407** build artifacts. Manifest SHA-256:
`10087482119a1f4361e019858810558513796b27342d1daa38d7baa93f588425`.

Resume from `research/backups/batch1467-box731-audited.sqlite`.
Batch 1467 is staged. [Batch 1466](release_batch_1466.md) remains
the live release. Next: [Box 732](../research/box732-opening_2026-12-07.md),
**23** filings.
