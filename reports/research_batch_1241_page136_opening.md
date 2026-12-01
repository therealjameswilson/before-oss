# Batch 1241: Page 136 opening

This checkpoint adds **22** first source inspections, **10** cited
findings (**three** high and **seven** medium), and **11** citation
records (**eight** newly counted unique documents). The **12** exact-field
decisions accept nine matches for the reported Army categories, retain
two plausible candidates, and reject one substantively different name.
Five short-field comparisons were exploratory and returned no matches.

- **Roderick Morrison Engert:** His exact-field February 1944 Army entry
  gives a student category. The [published obituary](https://www.legacy.com/us/obituaries/washingtonpost/name/roderick-engert-obituary?id=1644117)
  independently identifies his full name, birth year and wartime
  Army/OSS service, and names Harrow School. [Army historical
  credits](https://achh.army.mil/history/book-wwii-civilaffairs-preface/)
  corroborate his later identity. School attendance is a qualified
  finding with no exact dates. The Army record does not name a school;
  neither source establishes a last civilian employer or the role
  immediately before OSS.
- **Pre-formation occupational records:** The Army entries record
  Frederick A. Emke under general woodworking, Richard C. Emswiler
  under knit-goods manufacturing, and Don Y. Eng under mechanics or
  repair work. The [NARA codebook](https://catalog.archives.gov/medialive/23/2639/1263923/content/arcmedia/electronic-records/rg-064/asnf/100.1CL_SD.pdf)
  and card dates support the categories; no employer is named.
- **Identity safeguards:** The two Emond/Enond originals and the two
  Engl/England originals remain distinct. AFI and UCLA credit people
  named Guy Endore and Samuel G. Engel in film, but no independently
  corroborated wartime evidence ties those careers to these filings.
  None of the seven saved newspaper pages opened. They did not
  count as inspected. No original indexed personnel file was reviewed.

| Measure | Working SQLite checkpoint |
| --- | ---: |
| Printed index rows preserved and linked | 23,978 / 23,978 |
| Active profiles with a recorded attempt | 23,933 / 23,933 |
| Active profiles with a documented source inspection | 23,429 / 23,933 |
| Profiles still lacking a first inspection | 504 |
| Remaining first inspections on page 136 | 21 |
| Profiles with a verified named employer | 769 |
| Profiles with verified affiliations or status | 1,913 |
| Profiles assessed for archival follow-up | 23,451 |
| Citation records / unique source documents | 12,890 / 7,964 |

All **855** Python tests passed. SQLite integrity, foreign keys,
citations, school classification and full protected-field exclusions
also passed. Status and confidence totals are in the
[coverage report](research_coverage.md). This checkpoint was not rebuilt
for the public site or deployed.

Resume with the private Batch 1241 database:

```sh
python3 -m scripts.list_source_inspection_gaps --database "$CHECKPOINT" --page 136 --limit 46
```

For the next pass, the [Fondation Auschwitz bulletin](https://www.auschwitz.be/images/_bulletin_trimestriel/dt54-55.pdf#page=59)
and [Geppert’s scholarly chapter](https://www.academia.edu/332272/_Dear_Adolf_Locating_Love_in_Nazi_Germany)
both link Willy Eucker to William C. Emker and place his recruitment
after exile in North Africa. Trace their shared reliance on the
autobiography before rating the separate
earlier roles or deciding whether any was immediate.
