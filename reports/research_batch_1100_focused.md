# Batch 1100 — page 190 focused checkpoint

Saved 19 earlier-work and identity reviews on 2026-11-29: printed PDF
page 190 rows 4, 5, 8, 9, 11, 16–20, 22, 24–27, 30, 37, 39 and 40.
Together with the [opening reviews](research_batch_1100_opening.md), 21
of 46 printed page 190 filings now have a disposition. This checkpoint
does not change the live Batch 1099 release.

## Evidence decisions

- **Captain John Hamilton / Sterling Hayden.** The introduction to
  [NARA personnel file 2175283](https://catalog.archives.gov/id/2175283)
  explicitly identifies the service name and the two boxes, 308 and 320.
  Printed p. 190/39 matches that name, grade and reserve branch; printed
  p. 199/12 names Sterling W Hayden. The documented identity link preserves
  both immutable rows and the existing Hayden person ID. It does not
  extend to John F. Hamilton, a separate Army filing. The
  [Marine Corps Museum biography](https://www.usmcmuseum.com/uploads/6/0/3/6/60364049/john_hamilton.pdf)
  names the earlier Paramount Pictures contract, corroborated by AFI’s
  [Virginia](https://catalog.afi.com/Film/26977-VIRGINIA) and
  [Bahama Passage](https://catalog.afi.com/Film/26608-BAHAMA-PASSAGE)
  production records. The earlier studio contract is separate from
  his Marine Corps Reserve affiliation and not labeled his last civilian
  employment. Hayden already counted as having verified employer evidence.
- **John B. Hamblet.** The [wartime roster](https://digitalcollections.hoover.org/internal/media/dispatcher/331574/full)
  identifies him by the B initial, captioned Captain at Algiers; the
  index gives Major. In his [2006 interview](https://cdm16998.contentdm.oclc.org/digital/api/collection/p16998coll27/id/5896/download)
  the physician describes study at McGill, then internship and residency,
  active duty in October 1942 and recruitment from Army medical service
  in 1943. Student status is not employment, and he does not name the
  civilian training hospital. John P. Hamblet remains separately
  unresolved; neither the shared rank in the index nor the box
  establishes another filing for the same man.
- **Harry W. Halterman.** The [1938 Senate record](https://www.govinfo.gov/content/pkg/GPO-CRECB-1938-pt6-v83/pdf/GPO-CRECB-1938-pt6-v83-10.pdf)
  documents Harry Warren Halterman in the Infantry before the war. No
  exact military-to-OSS transition or civilian employer is asserted.
- **Herbert L. Hamaguchi.** The Army crosswalk and the [language-school
  registry](https://www.javadc.org/MISLS%20Registry%2002-02-03.pdf#page=24)
  independently corroborate the H-initial version on the nonshared
  protected comparison field. L is retained as printed in the index.
  March 1943 student status is not a named civilian school, and the
  subsequent military roster is not an OSS assignment order.
- Three other Army rows yield qualified, unnamed student observations;
  three give broad cabinetmaking, metalwork, and acting categories.
  The 000 and 999 values yield no attributed occupation and the April
  1946 Army entry is too late to establish pre-OSS employment. Two
  surname variations remain probable, and the protected-field match to
  a wholly different name for Rockford W. Hamed was rejected. The
  Hambeurg and Hamburg filings are still separate: the same box and
  similar spellings without a second corroborator do not warrant merging.

## Evidence and database QA

Visually checked the name and box columns of p. 190, the Hayden name on
p. 199, and the relevant Army codebook pages. Two scratch imports left
19 unique attempts, 14 decisions, 12 affiliations, 21 claims, 67
claim-source links, four organization references, and 16 source
registrations. The working database contains the same 19 dispositions,
with both Hayden/Hamilton rows recoverable and attached to one person.
SQLite integrity and foreign keys passed, and the checkpoint files contain
no full protected identifier from the page. All 383 Python tests passed.
No authenticated NARA Catalog API request was made.

Of 23,934 active people, 19,686 (82.2512%) have a saved attempt, 608
(2.5403%) have verified employer evidence, 1,371 (5.7283%) have verified
affiliation evidence, and 18,501 (77.3001%) have an archival assessment,
not necessarily physical file examination. All 23,978 source rows
remain linked. There are 35,069 saved attempts, 4,248 unstarted and
1,259 in progress, 10,922 requiring archival review, 713 possible
duplicate groups, and 620 profiles with conflict signals.

Page 190 outcomes: 25 unstarted, nine require archival review, five
need identity review, three have occupation-only findings, three have
verified employer status, and one has conflicting sources. The working
database has 9,195 source registrations and 5,249 distinct documents;
2,074 confirmed, 5,932 high, 3,886 medium, 313 low, 504 conflicting, and
three unresolved claims.

- Evidence JSON SHA-256: `c1c231fb40f2007a60734e8e5678ff56941ec606646956ebced5b176501804d2`
- [Sanitized review decisions](../research/army_and_identity_review_decisions_2026-11-29_batch1100_focused.csv),
  SHA-256: `4b81175382545ea8ade430df701c3cc9f049259373c9bf58d4bf8fe251757f38`

Resume with the 25 remaining page 190 filings. Ernest Joseph Hamburger
appears by exact full name in the NYPL Emergency Committee in Aid of
Displaced Foreign Scholars finding aid (MssCol 922, non-grantee series).
Consult the file for earlier employment and a second wartime corroborator;
the non-grantee listing is not employment, funding received, or the final
identity link. Check period sources for the other Hamilton filings without
borrowing the Hayden biography.
