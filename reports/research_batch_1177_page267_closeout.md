# Batch 1177: page 267 closeout

All **46** rows on [page 267](https://www.archives.gov/files/iwg/declassified-records/rg-226-oss/personnel-database.pdf#page=267)
are preserved, representing **45** reviewed profiles. The batch adds
**45** first reviews and **15** cited claims: **3 high**, **12 medium**.
The [working checkpoint](research_batch_1177_page267_checkpoint.md)
is superseded.

## Findings and limits

- **Henri “Henry” Laurent Laussucq**, printed **Henry L. Lassucq** in
  the index, signed a wartime poster **Laussucq**. The spelling is
  legible in the [Musée de l’Armée reproduction](https://www.musee-armee.fr/fileadmin/user_upload/Documents/Communiques_Presse/MA_CP_Une_oeuvre_majeure_entre_dans_les_collections_du_musee_de_l_Armee_.pdf#page=3).
  The [Truman Library](https://www.trumanlibrary.gov/photograph-records/2014-3997)
  connects the artist to OSS, and the
  [Fondation de la France Libre](https://www.france-libre.net/comite-fl-usa/)
  records him as a charter signatory and member of **France Forever’s
  first board in 1940**. The
  [Salmagundi Club](https://salmagundi.org/henri-henry-laurent-laussucq-1882-1975/)
  records his 1927 honorary artist membership; the
  [White House appointment record](https://www.trumanlibrary.gov/calendar/search?page=15)
  notes World War I French Army service. None establishes his last paid
  civilian job or an immediate transfer.
- **Jane Latta** studied at Coatesville High School and the Philadelphia
  School of Industrial Arts before her wartime OSS photo-lab work.
  Her [obituary](https://www.legacy.com/us/obituaries/dailylocal/name/jane-latta-obituary?id=12599447)
  expressly dates her United Fruit career to after the war. **Aladár
  László** remains a plausible playwright match, not a verified studio
  employee; a film adaptation does not establish a contract.
- Both **Reynold W. Larson** rows are preserved. They point to one
  Army Reserve record and contribute one driving-category observation,
  not two. **Clinton B. Laughead Jr.** and **Clinton Langhead** still
  have distinct profiles: the shared field is not used to assign the
  accounting category to either.
- **Edmund J. Laudie** was not assigned a Rochester clerkship: the
  apparent search hit joined unrelated entries. **Charles B. Lascelles
  Jr.** does not inherit the 1933 Walsh Lascelles Co. affiliation
  listed for a Charles B. Lascelles without a suffix. **Joan M. Latno**
  does not inherit an earlier employer from a postwar CIA form.

Page dispositions (profiles): **2 completed**, **9 occupation-only**,
**3 conflicts**, **26 identity referrals**, and **5 archival referrals**.
No physical personnel folder was inspected.

## Coverage

| Measure | Count |
| --- | ---: |
| Linked original rows | 23,978 / 23,978 |
| Active profiles | 23,933 |
| Recorded research attempts, by profile | 22,965 (95.9554%) |
| Verified named employers, by profile | 720 (3.0084%) |
| Verified affiliations, by profile | 1,742 (7.2787%) |
| Archival follow-up assessed | 21,739 (90.8327%) |
| Profiles without a first attempt | 968 |
| Profiles with archival-review disposition | 11,764 |
| Citations / unique documents | 11,759 / 7,110 |

Whole-database claims: **2,105 confirmed**, **6,780 high**, **4,446
medium**, **535 low**, **513 conflicting**, and **5 unresolved**.
The automated 200-profile audit passed its seven structural checks;
the index does not provide a gender stratum, and none was inferred.

## Resume

Use `research/backups/batch1177-page267-final.sqlite` from the active
private workspace. To replay this closeout on a copy of the
[working checkpoint](research_batch_1177_page267_checkpoint.md):

```sh
python3 -m oss_research --db CHECKPOINT import-reviewed-evidence research/evidence-page267-closeout_batch-1177_2026-11-30.json
```

Continue with page 268. An archived first attempt is not a substitute
for the substantial identity, chronology and undigitized-file work
needed on existing profiles.
