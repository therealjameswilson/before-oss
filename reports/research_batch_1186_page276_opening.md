# Batch 1186: page 276 working checkpoint

This unpublished checkpoint records **1 first review**, **1 follow-up**
and **7 high-confidence claims**. All **46** printed page 276 rows stay
linked. **44** profiles on the page still await a first review.

- **Wilmarth Sheldon Lewis:** The [Yale finding aid](https://ead-pdfs.library.yale.edu/11095.pdf#page=94)
  dates his appointment in Research and Analysis to October 1941,
  although it uses the later OSS name in the description. The [NARA
  record group guide](https://www.archives.gov/research/guide-fed-records/groups/226.html)
  identifies the 1941 parent as the Office of the Coordinator of
  Information and dates the OSS reorganization to June 1942. The
  predecessor office is recorded as an immediate government assignment
  on strongly date-bounded evidence. A named [Society nomination](https://digirepo.nlm.nih.gov/ext/mm/2933155RX288/PDF/2933155RX288.pdf#page=41)
  records chairing the Library of Congress Librarian’s Council and
  receiving his Yale degree. Neither is recorded as employment.
- **Jean L’Herminier:** The [French Resistance museum](https://museedelaresistanceenligne.org/media10194-Le-commandant-LHerminier-promu-commandeur-de-la-Lgion-dhonneur)
  identifies his exact name and French naval grade from a 1943 decree,
  and dates his naval education and earlier commands. The [French
  Senate report](https://www.senat.fr/rap/l01-049/l01-049_mono.html)
  explicitly records his Casabianca command in 1942. The Allied context
  accords with the original captain entry; the evidence does not
  establish that he was hired, assigned to OSS, or transferred from a
  specific posting. All three naval commands remain earlier assignments.

Working totals: **23,978/23,978** linked original rows, **23,284/23,933
(97.2883%)** attempted profiles, **729 (3.0460%)** verified named
employers, **1,765 (7.3748%)** verified affiliations, **22,063
(92.1865%)** assessed for archival follow-up, and **649** awaiting a
first attempt. There are **2,107 confirmed**, **6,831 high**, **4,505
medium**, **535 low**, **513 conflicting**, and **5 unresolved** claims.
Two checkpoint tests, the SQLite integrity check, and the foreign-key
check passed.

The pinned Army scan found nine already-checkpointed candidates in
15 eligible exact-field originals: seven aligned by name, one with a
middle disagreement, and one with a substantive name conflict. Six
exact and five cautiously padded short-field comparisons yielded no
candidate. The literal-name census processed all 46 printed entries.
None of these results alone changes identity or establishes a job.

Resume from private `research/backups/batch1186-page276-opening.sqlite`.
Alternatively, import the checkpoint on a copy of the page 275 final
database and rerun the pinned comparison as needed:

```sh
python3 -m oss_research --db CHECKPOINT import-reviewed-evidence research/evidence-page276-opening_batch-1186_2026-12-01.json
python3 -m oss_research --db CHECKPOINT army-bulk-match --file PINNED_ARMY_ZIP --source-page 276 --max-candidates 20
```
