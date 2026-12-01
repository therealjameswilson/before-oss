# Batch 1172: page 262 working checkpoint

**21 of 46** printed [page 262](https://www.archives.gov/files/iwg/declassified-records/rg-226-oss/personnel-database.pdf#page=262)
profiles received first manual reviews and **15** new cited claims:
**11 high** and **4 medium**. The public site still shows the independently
[verified page 261 release](release_batch_1171_page261.md).

- **Weston La Barre:** Oscar F. Hoffman’s [War Relocation Authority closing report](https://digicoll.lib.berkeley.edu/nanna/record/176837/files/brk00003362_7a.pdf?registerDownload=1&version=1&withMetadata=0&withWatermark=0#page=1)
  dates his appointment as community analyst at Topaz to **May 12, 1943**,
  and his departure on military furlough to **June 26**. It identifies
  Rutgers as earlier teaching, independently of the
  [Smithsonian finding aid](https://sirismm.si.edu/EADpdfs/NAA.1976-057.pdf#page=4).
  The WRA was his documented civilian employer before furlough; an
  immediate WRA-to-OSS transfer is not established. The Menninger research
  fellowship and Princeton and Yale degrees are not payroll claims.
- **Valerian Lada-Mocarski:** The [January 1927 bankers directory](https://fraser.stlouisfed.org/title/rand-mcnally-bankers-directory-105/january-1927-598441/content/fulltext/rmbd_192701_06_newyork)
  lists him as an assistant treasurer at **J. Henry Schroder Banking
  Corporation**. [A signed letter indexed in the Somary archive](https://archives.jean-monnet.ch/doc/inventaires/pdf/FelixSomary.pdf#page=51)
  independently links him to the corporation in 1932. The roles are not
  conflated with a London firm, later successor, or his last civilian job.
- **Håkon Kyllingmark:** The [Norwegian Parliament’s memorial](https://stortinget.no/globalassets/pdf/referater/stortinget/2003-2004/s031106.pdf#page=1)
  and [career biography](https://stortinget.no/no/Representanter-og-komiteer/Representantene/Representant/?perid=H_AKY)
  identify earlier service in the Hålogaland Air Detachment and work as
  a traveling salesman and commercial agent. No earlier firm is named.
  The [Norwegian defence history](https://www.regjeringen.no/globalassets/departementene/fd/dokumenter/rapport-fra-historikerprosjektet-til-fd.pdf#page=85)
  documents a later OSS-financed Allied assignment, not formal transfer
  into U.S. service.
- **Army comparisons:** Of **18** exact-field returns, **10** agree on
  the name, **3** remain plausible spacing or punctuation leads, and
  **5** are substantive conflicts. Seven matching records support a
  civilian occupation or student category, not a named employer.
  Three other accepted matches provide no securely interpretable specific
  occupation. No occupation was transferred from any of the eight held
  or rejected candidates.

The working database preserves **23,978/23,978** original rows linked to
**23,933** active profiles. **22,716 (94.9150%)** have a recorded attempt;
**718 (3.0000%)** have a verified named employer, **1,718 (7.1784%)** have a
verified affiliation, and **21,513 (89.8884%)** have been assessed for
archival follow-up. **1,217** still have no attempt. Claim totals:
**2,105 confirmed**, **6,744 high**, **4,389 medium**, **535 low**,
**513 conflicting**, **5 unresolved**. Sources: **11,582** citations
across **6,961** distinct documents.

## Resume

Use the validated private backup
`research/backups/batch1172-page262-reviewed-army.sqlite` in the active
workspace. Replay from a copy of the [page 261 closeout backup](research_batch_1171_page261_closeout.md#resume):

```sh
python3 -m oss_research --db CHECKPOINT import-reviewed-evidence research/evidence-page262-opening_batch-1172_2026-11-30.json
python3 -m oss_research --db CHECKPOINT import-reviewed-evidence research/evidence-page262-army_batch-1172_2026-11-30.json
python3 -m oss_research --db CHECKPOINT import-review-decisions research/army_review_decisions_2026-11-30_batch1172_page262_army.csv
```

Continue the **25** remaining first reviews. Next promising lines include
the initialized John F. Kwock in the 1931 Hawaii Guard publication
and the two differently spelled Lacabanne/Ladabanne filings. Do not infer
equivalence from the pronunciation or substitute a later business role.
