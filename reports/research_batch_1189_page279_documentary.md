# Batch 1189: first page 279 documentary checkpoint (working data)

This stage adds **2 first reviews** and **2 high-confidence claims**
after the [17 first reviews at the Army checkpoint](research_batch_1189_page279_army.md).
The new findings are not in the [current public site](release_batch_1188_page278.md).

- The [Boy Scouts of America's 1941 report](https://texashistory.unt.edu/ark:/67531/metapth1519616/m1/478/)
  lists **Ronald Lippitt** as an assistant director in its Research and
  Statistical Service. The [American Sociological Association memorial](https://www.asanet.org/wp-content/uploads/asa.01.1987.pdf#page=14)
  and a [later handbook](https://link.springer.com/rwe/10.1007/978-3-319-49820-1_15-1)
  corroborate the organization but use different descriptions of his
  title. The original staff list governs the title dated 1941; no
  promotion, departure date, or final civilian job is inferred.
- Elliott Converse's Air University history cites a [1944 Air Transport
  Command order and report](https://tile.loc.gov/storage-services/master/gdc/gdcebookspublic/20/19/66/73/05/2019667305/2019667305.pdf#page=112)
  for **Capt. Oliver J. Lissitzyn**. Its [note on the May 1945
  memorandum](https://tile.loc.gov/storage-services/master/gdc/gdcebookspublic/20/19/66/73/05/2019667305/2019667305.pdf#page=156)
  places that planning work before his OSS assignment. It does not
  identify a civilian employer, state an effective transfer date, or
  show that no other duty intervened.

Page 279 now has **20** profiles with an outcome (including the
previously reviewed Ralph Linton), and **26** still await first review.
Project-wide, **23,978/23,978** original rows are linked,
**23,438/23,933 (97.9317%)** profiles have a first review, **731 (3.0544%)**
have a verified named employer, **1,779 (7.4333%)** have a verified
affiliation, and **22,203 (92.7715%)** have an archival follow-up
assessment. **495** await first review and **1,026** are in progress.
The database records **12,014** citations and **2,112 confirmed**,
**6,844 high**, **4,545 medium**, **535 low**, **513 conflicting**,
and **5 unresolved** claims.

Resume from private `research/backups/batch1189-page279-documentary-working.sqlite`
or replay this review bundle onto a copy of the Army checkpoint:

```sh
python3 -m oss_research --db CHECKPOINT import-reviewed-evidence research/evidence-page279-documentary_batch-1189_2026-12-01.json
```

Neither signed Box 456 dossier was reviewed; compare the signed dates
and any intervening assignments before choosing either person's immediate
pre-OSS affiliation.
