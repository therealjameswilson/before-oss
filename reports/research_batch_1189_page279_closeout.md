# Batch 1189: page 279 closeout

All **46** [original rows](https://www.archives.gov/files/iwg/declassified-records/rg-226-oss/personnel-database.pdf#page=279)
are preserved as separate profiles. Page 279 now has a recorded outcome
for each profile. The [Army review](research_batch_1189_page279_army.md),
[documentary review](research_batch_1189_page279_documentary.md), and
closeout together record **45 first reviews** and **15 cited claims**:
**6 high**, **9 qualified medium**. Ralph Linton's previous documented
outcome is unchanged.

- The [State Department biographical record](https://www.nixonlibrary.gov/sites/default/files/virtuallibrary/documents/whsfreturned/WHSF_Box_20/WHSF20-09.pdf#page=29)
  places **Raymond Everett Lisle** at City College of New York as a
  history instructor beginning in 1930 and in the Navy from 1941.
  The institutional teaching dates overlap the naval dates. No last
  teaching day, leave period, or effective OSS order was inferred.
  Brooklyn Law School teaching began after the war.
- The [Copyright Office catalog](https://upload.wikimedia.org/wikipedia/commons/6/6d/Catalog_of_Copyright_Entries_1941_Books_New_Series_Vol_38_Pt_1_%28IA_catalogofcopyri38lib%29.pdf#page=84)
  identifies **Alexander S. Lipsett** as the author of a 1941
  publication. The [OSS Labor Section finding aid](https://www.archives.gov/files/iwg/declassified-records/rg-226-oss/entry-210.pdf#page=131)
  identifies him as executive director of the Public and Labor
  Relations Service Bureau. Its file window overlaps his OSS reporting.
  The role is shown with uncertain timing, not as an established
  immediate affiliation or last civilian employer. The publisher is
  not treated as an employer.
- The [1941 Boy Scouts annual report](https://texashistory.unt.edu/ark:/67531/metapth1519616/m1/478/)
  supplies **Ronald Lippitt's** research assistant director title.
  [Air University Press](https://tile.loc.gov/storage-services/master/gdc/gdcebookspublic/20/19/66/73/05/2019667305/2019667305.pdf#page=156)
  places **Captain Oliver J. Lissitzyn's** wartime planning work before
  OSS, without proving a civilian job or immediate predecessor.
- **Nicholas F. Lipanovich** is mentioned in a June 1944 report named
  in the [director's microfilm list](https://www.archives.gov/files/iwg/declassified-records/rg-226-oss/directors-microfilm-roll-list.pdf#page=173).
  The cross-reference is a useful pull lead, not an affiliation.
- The three **Page/Paige K. Linton** originals retain separate grades
  and profiles. A matching Army field for the ungraded Paige does not
  overcome the different given names; the driving category is withheld.
  **Harold A. Lipton's** two concordant Reserve cards support one
  qualified legal-occupation category, not an employing institution.

Page dispositions: **24 identity referrals**, **11 occupation or
non-employer affiliations**, **7 archival referrals**, **2 newly
documented earlier employers**, **1 earlier verified-employer outcome**,
and **1 conflict**. No onsite personnel dossier was inspected.

| Measure | Count |
| --- | ---: |
| Linked index rows | 23,978 / 23,978 (100%) |
| Active profiles | 23,933 |
| First review recorded | 23,464 (98.0404%) |
| Verified named employer | 732 (3.0585%) |
| Verified affiliation | 1,781 (7.4416%) |
| Assessed for archival follow-up | 22,227 (92.8718%) |
| Awaiting first review | 469 |
| In progress | 1,026 |
| Archival-review disposition | 11,849 |
| Possible duplicate groups | 717 |
| Citations / distinct evidence documents | 12,024 / 7,295 |

Whole-database claims: **2,112 confirmed**, **6,847 high**, **4,546
medium**, **535 low**, **513 conflicting**, and **5 unresolved**.
SQLite integrity, foreign keys, **786 Python tests**, the 200-profile
structural audit, and **81 browser checks** passed, including **30
axe accessibility checks**. All **23,933** direct profiles matched the
public data; internal links resolved across **25,877** HTML pages.
The link check inventoried **54,387** distinct external URLs; it did
not fetch every one. All **67** manifest assets matched locally, and
the privacy audit found no unexpected full protected identifiers in
**25,949** released artifacts.

## Resume

Use private `research/backups/batch1189-page279-final.sqlite`, or replay
the final bundle onto a copy of the
[first documentary checkpoint](research_batch_1189_page279_documentary.md):

```sh
python3 -m oss_research --db CHECKPOINT import-reviewed-evidence research/evidence-page279-closeout_batch-1189_2026-12-01.json
```

Page 280 has 45 profiles awaiting their first review. Continue using
row-specific evidence; keep cross-page variants and shared fields
separately visible pending signed documentation.
