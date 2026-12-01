# Batch 1227: Page 129 opening

Sixteen profiles received their first documented source inspection.
The batch compared all **13** exact Army hits on the page, added
**25** citation records (**21** newly counted distinct documents), and
stored **12** findings: **9** high-confidence claims, **2** qualified
medium-confidence claims, and **1** medium-confidence claim held
from publication. It did not add a verified named employer.

- **Reginald Dussaq:** the [Beaumont account](https://www.beaumont-union.co.uk/WW2.html)
  places his Army enlistment and subsequent OSS secondment after
  Princeton attendance. His matched Army record dates the
  enlistment to February 4, 1943, and the
  [Princeton memorial](https://cst.princeton.edu/sites/g/files/toruqf6481/files/media/mapping_princeton_0.pdf#page=14)
  gives the Class of 1944. Neither source shows graduation,
  employment by Princeton, or a precise OSS transfer date.
- **René A. Dussaq:** the [1945 general order](https://valor.militarytimes.com/recipient/recipient-22077/)
  matches the filed rank and protected field and independently
  establishes his OSS service. A [1940 newspaper notice](https://digitize.gp.lib.mi.us/history/newspapers/gpreview/1940-44/40/1940-03-07.pdf#page=12)
  documents earlier undersea photography and a lecture engagement.
  His lecture host is not treated as his employer. The
  [Camp Croft history](https://www.schistory.net/campcroft/people/dussaq.html)
  reports a March 1941 Army entry, while the
  [Airedale study](https://www.academia.edu/33477933/El_enigma_del_mito_y_la_historia_Basque_code_talkers_en_la_Segunda_Guerra_Mundial_La_OSS_y_el_Servicio_Vasco_de_Informaci%C3%B3n_la_Organizaci%C3%B3n_Airedale)
  gives March 4, 1942. Both dates remain visible; no last Army unit
  or precise transfer date is asserted.
- **Irving Dwork:** the [National Archives finding aid](https://www.archives.gov/research/holocaust/finding-aid/civilian/rg-200)
  links Irving and Charles Irving Dwork to the OSS research files.
  A [scholarly bibliography](https://www.academia.edu/36873956/Ivan_G_Marcus_Review_of_European_Jewry_and_the_First_Crusade_by_Robert_Chazan_Speculum_vol_64_no_3_July_1989_685_688)
  and university dissertation list date his USC doctoral work to
  1941. The Army category for authors, editors, and reporters does
  not specify an employer or an exact occupation within the group.
- **Bernard Duval** has linked French dossier and OSS mission leads,
  but the French inventory does not establish an earlier job or
  entry date. **Elisha Dyer’s** [Harris Upham lead](https://paw.princeton.edu/memorial/elisha-dyer-29)
  is held for identity review; the memorial does not independently
  tie the alumnus to the unnumbered OSS filing.
- The **Alfio and Alfred D’Urso** and the **two Albert Duryee**
  originals remain separate. An Army comparison for one filing
  was not transferred to the other.

| Measure | Working SQLite checkpoint |
| --- | ---: |
| Printed index rows preserved and linked | 23,978 / 23,978 |
| Active profiles with a recorded attempt | 23,933 / 23,933 |
| Profiles with a documented source inspection | 23,111 |
| Profiles still lacking a first documented inspection | 822 |
| Uninspected profiles on page 129 | 30 |
| Profiles with verified named employers | 761 |
| Profiles with verified affiliations or status | 1,872 |
| Profiles assessed for archival follow-up | 23,158 |

See the [coverage report](research_coverage.md) for all research
statuses and claim confidence counts. A first inspection is not
a completed archival biography. No physical personnel folder was
opened. All **854** Python tests, SQLite integrity and foreign-key
checks, and the page's protected-field scan passed. The website was
not rebuilt or deployed.

Resume from the private Batch 1227 database as `CHECKPOINT`:

```sh
python3 -m scripts.list_source_inspection_gaps --database "$CHECKPOINT" --page 129 --limit 30
```
