# Batch 1644: A Rochester teacher and Danish merchant crew

This batch records **15** second-pass reviews and adds **five** cited claim
versions: **three high confidence** and **two qualified medium**. One person
newly meets the verified-employer threshold. No index rows, personnel
classifications, identity links, or original-file review flags changed.

- **Hubert E. Coyer:** The [1930 Polaris yearbook](https://www.libraryweb.org/~digitized/yearbooks/Marshall/1930_John_Marshall_Polaris.pdf#page=14)
  names Coyer as health education faculty and lists him as the 1929 soccer
  coach. The [1931 Rochester directory](https://www.libraryweb.org/rochcitydir/images/1931/1931c.pdf#page=66)
  names Hubert E. Coyer as a teacher at John Marshall High School. The
  [U.S. Office of Education bibliography](https://www.govinfo.gov/content/pkg/GOVPUB-I16-6e5bb98372b48e9c6943b1ad8ee4b82b/html/GOVPUB-I16-6e5bb98372b48e9c6943b1ad8ee4b82b.htm)
  identifies his 1933 soccer thesis as University of Buffalo graduate work
  (entry 1774 and institutional index). The [Denver Public Library military index](https://history.denverlibrary.org/sites/history/files/10th%20Mountain%20Division%20Name%20Index%20%281%29.pdf#page=189)
  matches the OSS entry’s officer number. The teaching claim is verified as
  earlier work, not as his proven last civilian employer.
- **Leif Bangsbøll:** The [Danish WW2 Pilots biography](https://www.danishww2pilots.dk/profiles/?id=240)
  reports a 1936 sign-on as a mess-room boy aboard the East Asiatic Company’s
  *Canada* and two 1940 tanker engagements. The [Norwegian seafarer register](https://krigsseilerregisteret.no/skip/412015)
  and [NOAA vessel history](https://nmssanctuaries.blob.core.windows.net/sanctuaries-prod/media/archive/protect/ppw/pdfs/c_o_stillman.pdf#page=6)
  identify Panama Transport Company as owner of *Esso Balboa* and *C.O. Stillman*,
  respectively. They are not Bangsbøll’s employment agreements. The East
  Asiatic employment lead and Panama Transport crew affiliation are both
  qualified. The latter does not add him to the Oil Companies category.
- **Herbert Auerbach:** The [National WWII Museum interview annotation](https://www.ww2online.org/view/herbert-auerbach)
  identifies Sullivan High School in Chicago as part of his education,
  not as an employer.
- **Temporal exclusions:** [Aserinsky’s own account](https://www.semel.ucla.edu/wp-content/uploads/2026/01/96-rem-discovery-aserinsky.pdf#page=1)
  places his Department of Employment Security supervision after his
  Army service. The [Ovid Bell Press successor’s history](https://www.walsworth.com/blog/the-history-of-walsworths-print-operation-in-fulton-missouri)
  describes Ovid H. Bell’s named work at the press after his wartime service.
  Neither entry is treated as prewar employment. An acting or dance credit,
  a program’s sponsor, a civic office, and a research fellowship likewise
  did not become employer claims merely through association.

| Coverage measure | Batch 1644 |
| --- | ---: |
| Indexed source rows linked | 23,978 of 23,978 |
| Profiles with a documented attempt and source inspection | 23,929 of 23,929 |
| Logged research attempts | 50,308 |
| Profiles with verified employment or self-employment | 951 (3.9743%) |
| Profiles with a verified affiliation | 2,546 (10.6398%) |
| Profiles primarily requiring archival review | 9,458 |
| Profiles for which original personnel-file material was examined | 9 |
| Citation records / distinct source documents | 21,947 / 12,422 |

See the [coverage report](research_coverage.md) for all status and confidence
counts. A recorded source inspection is not a completed historical protocol.
The private follow-up cohort has **23** outstanding profiles: **15** military
or other anchors, **seven** government or professional anchors, and **one**
qualified named lead.

### Evidence and replay checks

- Three image pages of *The Polaris* (printed 10, 64 and 74) were visually
  inspected, as was the opening page of Aserinsky’s article (printed 213).
  Source-copy SHA-256s: *Polaris* `e454f38c0d50ff0c076dea95e6c027d753bea8eb2c8b3390a0220e78a8394432`;
  Aserinsky `7893c10127c6c078c00b929afb81522166ee430ab36510993924039fce4169a2`;
  Denver name index `64702ced63e9db3766020c4ff077c4c28de65b370f00cb7e677dce6909bfcaf5`.
- Two independent replays agreed, including repeat imports, SQLite integrity,
  foreign keys, protected tables, and out-of-cohort records. One older
  affiliation was superseded through review decisions, not deleted.
- The Python suite ran 1,887 tests with one skip and no failures; the
  200-profile audit passed all seven checks. The production build rendered
  26,611 pages, including all 23,929 active profiles and all 12 stable former
  profile routes. Every internal link resolved; 65,586 distinct external
  URLs were inventoried, not all checked live.
- The public identifier scan covered 26,683 artifacts with zero unexpected
  full-identifier matches. The public manifest verified all 67 assets
  (226,177,463 bytes), SHA-256
  `553f58abc46416bea444db156ca36df06d1857a38f30fc911ea0194383834712`.
- All 81 bounded browser tests passed, including 30 axe checks across
  desktop, phone and tablet. The new regressions keep teacher and student
  claims separate, exclude an unproven tanker employer from the oil list,
  and prevent Bell’s postwar job from appearing as a prewar employer.
