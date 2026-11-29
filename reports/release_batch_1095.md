# Batch 1095: page 185 research and release audit

All 46 printed page 185 filings remain separate and have a saved first
disposition: eight in the [opening review](research_batch_1095_opening.md)
and 38 in this closing review.

- The [Federal Judicial Center](https://www.fjc.gov/history/judges/gurfein-murray-irwin)
  dates Murray Irwin Gurfein's last documented civilian role, assistant
  district attorney in New York County, to 1938–1942. His prior federal
  prosecutorial office is a separate employer. Year-level dates do not
  establish an immediate transfer from the county to OSS.
- The [French Army Museum](https://www.musee-armee.fr/collections/documentation-et-bibliotheque/fonds-darchives-privees/seconde-guerre-mondiale.html)
  gives André Guillebaud's French Army engineering and signals service
  before his October 1943 BCRA assignment in Algiers. Separate 1944
  sources support the identity through Allied collaboration. Neither
  French assignment is U.S. employment or an inferred OSS accession.
- A French file cross-reference identifies Alain Guillou's wartime
  counterpart among two same-name files; the undated school and bank
  work in an alumni notice remain unassigned. René Guiraud's reported
  Northwestern study and earlier Army entry are qualified while the
  later OSS/SOE relationship is unresolved. The 1940 Wisconsin student
  society listing for Richard L. Guiterman is qualified; it names no
  employer. Edward Leeds Gulick's Aloha Camps work is not added to the
  index's unexpanded Leeds Gulick profile.
- Jean C. Guiet's Harvard study is distinct from his immediate Army
  assignment, and Pierre Guiet's Army acting code names no troupe. The
  Gumm/Carson and Gummers/Gummersheimer name conflicts are retained;
  no occupation is attributed across either. Guion, Gushard, and
  Gustavson were not given pre-OSS jobs from late-dated Army entries.

Page dispositions: 20 `needs_identity_review`, nine
`requires_archival_review`, seven `occupation_only_found`, six
`needs_temporal_review`, two `conflicting_sources`, one
`verified_employer_found` and one `completed`.

## Reproduction and coverage

`python3 -m scripts.generate_batch1095_page185_closing` reproduces 38
attempts, seven affiliations, 11 claims, 39 claim-source links, 17 source
registrations and seven Army review decisions. Repeated imports kept
38 distinct attempts and five accepted plus two conflicting decisions.
All 38 identifiers matched the exact starting rows; SQLite integrity and
foreign-key checks passed. No authenticated Catalog request or physical
personnel-file examination was made. Closing evidence SHA-256:
`fb3d291e13047b3d3f8cae42ab1f0f354d649fbe6ff0f6c9b8d2ad8683dd1616`.

| Measure | Count | Coverage |
| --- | ---: | ---: |
| Printed rows linked | 23,978 of 23,978 | 100% |
| People with a saved attempt | 19,485 of 23,935 | 81.4080% |
| People with verified affiliations | 1,354 of 23,935 | 5.6570% |
| People with verified employer or self-employment evidence | 600 of 23,935 | 2.5068% |
| People assessed for archival follow-up | 18,306 of 23,935 | 76.4821% |

4,450 people have no first attempt; 1,259 are in progress and 10,869
require archival review. There are 713 possible duplicate groups and 610
conflict profiles. In the corpus: 34,867 attempts, 9,049 source
registrations and 5,154 distinct source documents. Claims: 2,071
confirmed, 5,905 high, 3,818 medium, 300 low, 494 conflicting, and two
unresolved. Archival assessment is not physical-file examination.

The public projection contains 23,935 people, 1,535 organizations, 5,533
affiliations, 12,283 public claims and 7,702 public source registrations.
All 67 data assets (152,953,894 bytes) matched the manifest. Manifest SHA-256:
`c61c33b94e1a22467423d31dd48f6865a933d9755c9b5dc2ba14f9707f7c4d90`.

## Validation and publication

348 Python tests, the production build, the stratified 200-profile audit
and 81 browser checks passed, including 30 accessibility checks at three
viewport sizes. Internal links resolved across 25,530 HTML pages, and
53,036 distinct external URLs were inventoried, not all checked live.
The identifier scan found no unexpected matches across 25,602 deployed-form
artifacts, 12,926 normalized identifiers, and 120 format variants.

[GitHub Pages deployment 46279412302](https://github.com/therealjameswilson/before-oss/actions/runs/46279412302)
succeeded from `27b3aac68af3fd2302f2ce9b27513a2b688100e5`. Live verification
matched all 67 assets and opened all 46 page 185 profile pages, eight core
routes, and 52 citation-register pages. The [independent Test workflow](https://github.com/therealjameswilson/before-oss/actions/runs/46279412260)
passed. The [page 186 opening checkpoint](research_batch_1096_opening.md)
is not part of this public snapshot.
