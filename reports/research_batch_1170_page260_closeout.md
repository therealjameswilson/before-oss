# Batch 1170: page 260 closeout

All **46** entries on [printed page 260](https://www.archives.gov/files/iwg/declassified-records/rg-226-oss/personnel-database.pdf#page=260)
have a saved review. The full batch adds **46** first reviews, one follow-up,
and **25** cited claims. Printed variants and possible duplicate rows remain
separate where the underlying evidence does not support a merge.

## Findings and limits

- **Virginia Josephine Kuch:** The [December 1942 Cranford newspaper](https://www.digifind-it.com/cranford/data/newspapers/citizen-and-chronicle/1942/1942-12-31.pdf#page=1)
  names **Linde Air Products Company** in Newark before her October entry into
  the Women’s Army Auxiliary Corps. The printed layout was checked directly.
  Her [1936 school record](https://www.digifind-it.com/Cranford/data/yearbooks/1936.pdf#page=26)
  and later wartime rank coverage identify the technical-sergeant filing.
  Linde is not replaced by the later Union Carbide employment or classified
  as an oil company. The exact first OSS date and the other Kuch filing
  remain unresolved; a bounded A-prefix Army comparison did not link them.
- **Joseph Krush:** His [interview](https://www.inquirer.com/philly/columnists/stu_bykofsky/joe-krush-camden-wayne-illustrator-100-nazi-war-crimes-trials-nuremberg-un-united-nations-stu-bykofsky-20180517.html)
  and [unit roster](https://ghostarmy.org/roster/Joseph-P-J-Krush/) support
  an Army-to-OSS route. His earlier commercial-art occupation names no
  company. Art-school study is not an employment claim.
- **Eugene Kulischer:** [Mark Tolts’s research](https://www.demoscope.ru/weekly/2017/0733/nauka04.php)
  names the **International Labour Office** as the employer before OSS.
  Berlin and Kyiv teaching, earlier study and the disputed Berlin end year
  are preserved separately.
- **Kharb Kunjara:** A [1941 State Department record](https://history.state.gov/historicaldocuments/frus1941v05/d388)
  documents his assignment as the Thai Legation’s military attaché. This
  does not establish American employment or an exact later transfer.
- **Other cases:** [Wilkes records](https://omeka.wilkes.edu/omeka/files/original/83949a0331ade3f5b7c8bdb1c4b2b719.pdf#page=3)
  corroborate Eleanor Krute’s wartime civilian OSS work but do not give a
  pre-OSS employer. Joseph Kubuchka does not inherit Joseph Kubachka’s
  candidate school or Army record. Neither of two Army returns was adopted
  for George S. Kruly without independent matching evidence.

## Recorded coverage

| Measure | Count |
| --- | ---: |
| Linked original index rows | 23,978 / 23,978 |
| Active person profiles | 23,933 |
| Profiles with a documented attempt | 22,695 (94.8272%) |
| Profiles with a verified named employer | 715 (2.9875%) |
| Profiles with a verified affiliation | 1,707 (7.1324%) |
| Profiles assessed for archival follow-up | 21,450 (89.6252%) |
| Profiles awaiting a first review | 1,238 |
| Profiles with research status requiring archival review | 11,704 |
| Citations / unique source documents | 11,526 / 6,917 |

Claims: **2,105** confirmed, **6,720** high, **4,370** medium, **535** low,
**513** conflicting, **5** unresolved. See the [coverage report](research_coverage.md)
for the exact research-status distribution. An archival assessment is not an
inspection of physical records.

## Resume

Use `research/backups/batch1170-page260-closed.sqlite` in the private active
workspace. To replay from the [reviewed checkpoint](research_batch_1170_page260_checkpoint.md):

```sh
python3 -m oss_research --db CHECKPOINT import-reviewed-evidence research/evidence-page260-documentary_batch-1170_2026-11-30.json
python3 -m oss_research --db CHECKPOINT import-reviewed-evidence research/evidence-page260-closeout_batch-1170_2026-11-30.json
```

Page 261 has initial Library of Congress queries on record. Those are not
substitutes for manual source review or terminal outcomes.
