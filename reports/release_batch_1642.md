# Batch 1642: Register closeout and Bonnell's airline work

This batch records **33** documentary reviews and **two** cited claims.
It completes the current 1940–41 register queue: **32** indexed people,
**42** locator rows, **44** printed-page references and **39** unique PDF
images. Closing this queue does not close the historical research for
those people. No row was removed, no identity was merged, and no new
original personnel file was examined.

- The January 1920 [Congressional Record](https://www.govinfo.gov/content/pkg/GPO-CRECB-1920-pt2-v59/pdf/GPO-CRECB-1920-pt2-v59-9-2.pdf#page=16)
  names Major Bonnell as manager of **Florida West Indies Airways**.
  The wartime Air Forces account attributes that company's organization
  to Geoffrey H. Bonnell. The management claim replaces the less specific
  organizer-only placement while preserving it in the audit trail.
- The 1920 [Air Service News Letter](https://media.defense.gov/2011/Apr/20/2001330089/-1/-1/0/110420-D-LN615-009.pdf#page=357)
  identifies Geoffrey Bonnell as supervisor of the operating staff of the
  Aeromarine service. The [Aircraft Year Book](https://www.aia-aerospace.org/wp-content/uploads/the-1921-aircraft-year-book.pdf#page=154)
  identifies him by rank and initials at **Aeromarine West Indies Airways**'
  Key West–Havana dedication. The [Smithsonian finding aid](https://sirismm.si.edu/EADpdfs/NASM.XXXX.1183.C.pdf#page=186)
  supplies the normalized full name Geoffrey Harper Bonnell; the
  [profile](https://therealjameswilson.github.io/before-oss/people/a6c2db1a-f89d-5b02-bc1a-28d478c1b5cc/)
  preserves the spelling in the OSS index. Neither airline is established
  as his last civilian employer or immediate affiliation. The later Wall
  Street employer remains unnamed.
- The printed register distinguishes **Director of Classification**
  John Harvey from Interior's Director of Personnel, and distinguishes
  the Patent Office's two Adams examiners. A December 1939
  [Eugene Register-Guard article](https://oregonnews.uoregon.edu/lccn/sn85042472/1939-12-01/ed-1/seq-1/)
  corroborates John L. Wheeler's early Bonneville information appointment,
  not the identity of the OSS filer. The three John L. Sullivan profiles
  remain separate from the Treasury candidate. Register comparisons
  were not published as settled employment.

| Coverage measure | Batch 1642 |
| --- | ---: |
| Printed index rows linked | 23,978 of 23,978 |
| Active profiles with a documented attempt and source inspection | 23,929 of 23,929 |
| Logged attempts | 50,271 |
| People with a verified employer | 944 (3.9450%) |
| People with a verified affiliation | 2,543 (10.6273%) |
| Profiles primarily requiring archival review | 9,459 |
| Profiles with original personnel-file material examined | 9 |
| Citation records / distinct source documents | 21,832 / 12,355 |

See the [coverage and confidence tables](research_coverage.md). Verified
affiliation coverage stayed level because Bonnell already had an accepted
pre-OSS affiliation; this batch adds employer evidence for one person.
The next private queue prioritizes **60** people with supported identities
and unresolved employer evidence, with 20 each from qualified named leads,
government or professional roles, and military or other evidence. A lead
is not a finding.

### Provenance and validation

- 1940 and 1941 register SHA-256:
  `df29a1e964d92a1fe1effa4d9e53e4179fcb63368ff980a795d56b58e6e8c32a`
  and `b130bbb4ef6a07e92c41a84d67fc8d7ff673be7a6a3101b2e909077a1dcd2cf3`.
  Every remaining locator was checked against its original page image.
- Congressional Record p. 1589 (PDF image 16),
  `4a04fd217b7561928fbf240634b46b49330e55e6dc9f96f6657a5e3159a7d92f`;
  Aircraft Year Book plate facing p. 117 (PDF image 154),
  `8ebf9926a8e894473b00fbfdfa9ea0ac780fdecc5352b1173a59a8341ef01016`;
  Register-Guard p. 1,
  `34e1bfc10a93b4069bb79b89a1cc01e06560d9a929ae76f0d346968a45d1da97`.
  All three scans were visually checked. The indexed body text of the
  Air Service newsletter was readable, but the host returned HTTP 403
  to a direct automated request; live direct access is not certified.
- Independent SQLite replays agreed and checked idempotence, integrity,
  foreign keys, preserved source rows and person links, and unchanged
  file-inspection flags, personnel classes and out-of-cohort data.
- The [200-profile audit](profile_audit.md) passed seven checks. The Python
  suite ran 1,887 tests with one skip and no failures.
- The project-path build produced 26,606 pages and verified all 23,929
  active profiles across 26 shards and 12 stable historical redirects.
  The 78 bounded browser checks passed, including nine new regression
  runs and 30 axe checks. All internal links resolve. The separate
  inventory of 65,565 external links is not a full live recheck.
- The service-identifier scan found zero unexpected full matches across
  26,678 artifacts. All 67 manifest assets matched their digests; the
  manifest SHA-256 is
  `d64af6425e9f929d16da22f50252234a29d6afc21139e5cf07585db5cf4baa2a`.
