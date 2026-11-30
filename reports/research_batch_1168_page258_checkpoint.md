# Batch 1168: page 258 working checkpoint

This checkpoint adds **20** first reviews and **20** cited claims, and
one follow-up to an existing, separately sourced profile. On
[printed page 258](https://www.archives.gov/files/iwg/declassified-records/rg-226-oss/personnel-database.pdf#page=258),
**22 of 46** rows now link to reviewed profiles, including the two
previously resolved David Krech and Isadore Krechevsky alias rows.
Twenty-four rows on this page still await a first review. The latest
working database is not part of the page 257 public data release.

## Historical findings and limits

- **Richard Krautheimer:** [Vassar’s institutional history](https://vcencyclopedia.vassar.edu/faculty/prominent-faculty/richard-krautheimer/),
  [Deutsche Biographie](https://www.deutsche-biographie.de/gnd120309521.html?language=de)
  and the [NYU Institute of Fine Arts memorial](https://www.ifa.nyu.edu/assets/pdfs/alumni_newsletter1996.pdf#page=5)
  establish **Vassar College** as his active teaching affiliation before
  OSS and the **University of Louisville** as an earlier employer.
  Vassar describes a special assignment in 1943; the German biography
  dates the OSS role from 1942. Neither the first day nor a departure
  from Vassar is assumed. His earlier **University of Marburg**
  teaching is a professional affiliation; the title alone does not
  prove a salary.
- **Annemarie E. Krause:** The [1928–1929 University of Illinois register](https://libsysdigi.library.uiuc.edu/OCA/Books2010-02/annualregister/annualregister192829univ/annualregister192829univ.pdf#page=43)
  names an assistant in geology, and an [Andrews University profile](https://www.andrews.edu/library/car/cardigital/Periodicals/Focus_AU/1979/1979-03.pdf#page=18)
  describes wartime federal geographical research without specifying
  the agency. The early named job remains qualified until a document
  bridges it to the indexed person.
- **Poonperm Krairiksh:** The printed Free Thai annotation and the
  Thai-language institutional research support the identity. A
  [Chiang Mai University thesis](https://archive.lib.cmu.ac.th/full/T/2562/hist90920askmpa_ch4.pdf#page=3)
  describes economics studies in the United States without a confirmed
  institution or date relative to OSS. No school or earlier employer
  is assigned. Postwar banking and royal posts are not used.

The pinned Army files yielded **18** exact-field hits from **25**
comparisons, after scanning **9,200,232** records. Sixteen documented a
civilian occupation or student category, one was a contextual comparison
for David Krech without a new employer, and one was a spacing-only
name variant (Leroy P. Kramer) retained for corroboration instead of
accepted or rejected outright. Both Krech and Krechevsky original
rows remain intact and share the prior reviewed profile.

The database now has **22,580 / 23,933 (94.3467%)** profiles with
documented attempts, **710** verified named employers, **1,691**
verified affiliations, and **21,345** assessed for archival follow-up.
**1,353** await a first attempt. Claims in the working database are
**2,102** confirmed, **6,691** high, **4,343** medium, **535** low,
**512** conflicting and **5** unresolved, with **11,433** citations
across **6,845** source documents.

## Resume

Use the private `research/backups/batch1168-page258-reviewed-army.sqlite`
checkpoint in the active research workspace. To replay it, start with
the closed page 257 backup and import, in order:

```sh
python3 -m oss_research --db CHECKPOINT import-reviewed-evidence research/evidence-page258-opening_batch-1168_2026-11-30.json
python3 -m oss_research --db CHECKPOINT import-reviewed-evidence research/evidence-page258-army_batch-1168_2026-11-30.json
python3 -m oss_research --db CHECKPOINT import-review-decisions research/army_review_decisions_2026-11-30_batch1168_page258_army.csv
```

Next: review the remaining page 258 rows, without duplicating already
documented claims. A [November 1944 Sentinel notice](https://www.idaillinois.org/digital/api/collection/p16614coll14/id/50315/download#page=1)
gives two schools and a wartime posting for a Benjamin A. Krasniansky.
Corroborate them against the signed dossier or institutional records;
the exact Army field returned no result. Look separately for Hilda
Krech’s own pre-OSS history; a postwar finding aid does not establish it.
