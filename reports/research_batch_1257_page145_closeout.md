# Batch 1257: Page 145 closeout

This checkpoint records the final **28** first source inspections on
page 145 and **4** cited findings (**2 high**, **2 medium**). All **46**
printed rows and linked active profiles on the page have a documented
first inspection. This is not a claim that their prehistories are complete.

- **Joan D. Filley:** The [obituary](https://www.dignitymemorial.com/obituaries/greenwich-ct/joan-cox-6595317)
  reports wartime employment at Sikorsky Aircraft and drafting training,
  followed by OSS work in India. The [school alumni
  magazine](https://www.ethelwalker.org/wp-content/uploads/2020/06/SundialSpring16.pdf#page=67)
  independently identifies Joan Filley Cox, class of 1936. Her reported
  Smith and Barnard attendance are educational affiliations, not employers.
  The [company archive](https://sikorskyarchives.com/wp-content/uploads/archives-newsletters/NEWS-2013-01.pdf#page=3)
  shows that the wartime division name changed in 1943; the exact plant,
  payroll entity, first OSS date, and whether she transferred directly
  remain unverified.
- **Stephen D. Finale:** The [1945 OSS
  roster](https://www.archives.gov/files/research/jfk/releases/104-10165-10120.pdf#page=2)
  names him as Technician Fifth Grade; the index prints Technician Fourth
  Grade. The scan did not securely corroborate the protected field and dates
  wartime OSS activity, not his previous work. A later legal career is not
  evidence of a pre-service practice.
- **Other holds:** Ira C. Fieldsteel’s reported 1937 legal education was not
  adopted without an original record or corroborated wartime match. A
  [Tuscan archive account](https://www.consiglio.regione.toscana.it/upload/eda/pubblicazioni/pub4094.pdf#page=125)
  names the wartime commander Filippo Papa, but does not establish that
  he is the person in the OSS filing with different name order and spelling.
  The saved newspaper pointers were not counted as inspected. No original
  A1-224 dossier was examined.

| Measure | Working SQLite checkpoint |
| --- | ---: |
| Printed rows preserved and linked | 23,978 / 23,978 |
| Active profiles with a recorded attempt | 23,933 / 23,933 |
| Active profiles with a documented first inspection | 23,794 / 23,933 |
| First-inspection gaps overall / page 145 / page 147 | 139 / 0 / 46 |
| First-inspection gaps among classified commissioned officers | 9 |
| Profiles with verified employment or self-employment | 779 |
| Profiles with verified affiliation or status | 1,942 |
| Profiles assessed for archival follow-up | 23,805 |
| Citation records / unique source documents | 13,102 / 8,121 |

All **862** Python tests passed. Import replay, SQLite integrity,
foreign keys, claim-level citations, and protected-field checks passed.
The [coverage report](research_coverage.md) gives the exact confidence
and research-status totals. The public site was not rebuilt or deployed.

Resume with the private Batch 1257 checkpoint:

```sh
python3 -m scripts.list_source_inspection_gaps --database "$CHECKPOINT" --page 147 --limit 46
```
