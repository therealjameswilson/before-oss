# Batch 1266: Audit negative research dispositions and reopen three profiles

Batch 1265 had **1,150** active profiles marked
`no_reliable_result_after_protocol`. This audit counts what their logs
make visible; it does not certify the minimum protocol from adapter
labels, search plans, or free-text summaries.

| Indicator, before individual follow-up | Profiles |
| --- | ---: |
| At least one positive source-inspection count outside a failed or skipped attempt | 1,150 |
| Exactly one logged attempt, excluding planned and budget-skipped entries | 744 |
| At least one recorded candidate-rejection explanation | 1,127 |
| None in the dedicated rejection field | 23 |
| At least one blocked or failed attempt | 33 |
| Dated result from the dedicated CIA adapter | 130 |
| Dated result from the dedicated NARA adapter | 0 |
| Dated result from the dedicated Library of Congress adapter | 388 |
| Has both a recorded archival assessment and a next action | 1,150 |
| Original personnel file marked reviewed | 0 |

These indicators overlap. A blank rejection field can mean there was no
plausible candidate, the explanation is elsewhere, or the case was not
adjudicated. An adapter result is an audit pointer, not proof that a
particular source was inspected. Zero dedicated NARA API results does
not imply there was no official index or archival check. The scoped
cohort includes **149** profiles flagged commissioned, **519** flagged
not commissioned, and **482** with an indeterminate flag.

Three dispositions changed after individual source review:

- **Martin P. Borchert, Box 69:** An [obituary for Martin John Borchert](https://ruebelfuneralhome.com/obits/preview.php?id=238&p=497&search=)
  names his earlier employer, Acme Brick. It spells a different middle
  name and describes an aviation career with no OSS bridge. Acme was
  not assigned to the indexed Captain Martin **P.** Borchert. The Box
  69 dossier is needed for a signed name and wartime assignment.
- **Francis B. Mills, Box 527:** The [National Park Service account](https://www.nps.gov/articles/oss-in-action-the-pacific-and-the-far-east.htm)
  identifies Major Francis Byron Mills as a field artillery officer in
  OSS. A [1949 Senate appointment entry](https://www.govinfo.gov/content/pkg/GPO-CRECB-1949-pt1/pdf/GPO-CRECB-1949-pt1-7-1.pdf#page=67)
  for Francis Byron Mills prints a different service reference from the
  OSS index. Prefix and leading-zero differences do not explain it.
  Name, major rank and Box 527 were checked visually in the index. The
  [obituary](https://www.washingtonpost.com/archive/local/2005/10/01/francis-byron-mills-army-colo/dcfc95fa-c7be-40e1-ac27-0db0fe87f0c5/)
  provides candidate chronology, but his education and prior Army
  career were not assigned to the indexed profile. One cited identity
  conflict was recorded; neither number is reproduced here.
- **Donald J. Morrisey, Box 539:** The previously accepted exact-field
  [Army bulk record](https://catalog.archives.gov/id/1263923) dates the
  recorded Army entry to January 1946. That date does not establish that
  its occupation code describes pre-OSS work. A [cemetery register](https://ballstonspacemetery.org/glossary/m/)
  gives a matching name, but not a bridge to the indexed service
  record or any workplace. His identity confidence is retained and
  his employment chronology is routed to original-file review.

The working checkpoint now records **1,147** negative protocol
dispositions, **698** cases with conflicting sources, and **12,240**
requiring archival review. Within the remaining negative cohort, **22**
have no rejection note and **32** have an access failure. All **23,978**
printed rows remain linked and all **23,933** active profiles have a
documented first inspection. Verified employment remains **781**;
verified affiliation remains **1,951**. No affiliation was added in this
batch. No original A1-224 personnel folder was examined. The public
site remains [Batch 1264](release_batch_1264.md).

The reviewed bundle replays without duplicating any of the three
attempts or the one conflict claim. SQLite integrity and foreign-key
checks, a case-specific protected-field scan, and all **868** Python
tests passed. The full working counts, including the **13,189** citation
records and **8,178** unique source documents, are in the
[coverage report](research_coverage.json).

Audit the latest read-only checkpoint without producing a person list:

```sh
python3 -m scripts.audit_protocol_dispositions --database "$CHECKPOINT" --limit 0
```

Use `--limit 25` for prioritized case IDs and printed locators; use
`--commissioned` only for an explicitly narrowed review. Resolve
case-specific evidence before changing any other status. Start with
the missing rejection notes on pages 327 and 335, distinguishing
rejected candidates from searches that never produced a plausible
one. Record an accessible official alternative where a CIA request
failed, or name the source-access gap as unresolved.

Replay the reviewed changes into a writable copy of Batch 1265:

```sh
python3 -m oss_research --db "$CHECKPOINT" import-reviewed-evidence \
  research/evidence-protocol-followup_batch-1266_2026-12-01.json
```
