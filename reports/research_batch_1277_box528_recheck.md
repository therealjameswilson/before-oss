# Batch 1277: Minisini's earlier career and the Box 528 review

The **12** single-log negative dispositions in Box 528 received another
documented source inspection. One now has a verified earlier employer,
five need identity review, and six need an original file. Six additional
profiles in the box gained qualified civilian categories from their
matching Army entries. No individual personnel jacket was inspected.

## The index's Eugeneis Minisini and the Italian admiral

The printed index name **Eugeneis Minisini** remains unchanged.
**Eugenio Minisini** is a documented variant, not an editorial correction
to the source. The [OSS Director's roll list](https://www.archives.gov/files/iwg/declassified-records/rg-226-oss/directors-microfilm-roll-list.pdf#page=209)
identifies Admiral Minisini in wartime correspondence, and its
[later entries](https://www.archives.gov/files/iwg/declassified-records/rg-226-oss/directors-microfilm-roll-list.pdf#page=219)
identify the Italian delegation and Navy liaison. The
[Italian Navy account](https://www.marina.difesa.it/media-cultura/editoria/notiziario/Documents/2015/agosto/36.pdf#page=2)
supplies the full name, corresponding role, the October 2, 1943
departure for the United States and the posting in Newport. The rare
surname, documented naval title and specific wartime delegation
support a high-confidence identity.

- **Silurificio Italiano, president.** Roberta Lucidi's
  [archive-based account of the reorganization](https://www.societaitalianastoriamilitare.org/quaderni/quad%201995.pdf#page=172)
  places him in company leadership in 1934. The
  [Italian Navy article](https://www.marina.difesa.it/media-cultura/editoria/notiziario/Documents/2015/agosto/36.pdf#page=1)
  independently names him company president. This is a verified
  previously held position, not a direct OSS transfer.
- **Silurificio Italiano, technical consultant.** Lucidi's
  [May 1943 account](https://www.societaitalianastoriamilitare.org/quaderni/quad%201995.pdf#page=194)
  dates the board meeting replacing him to May 26 and says he stayed
  on as a consultant. This is a distinct role; neither payment terms
  nor its precise end before any OSS appointment are established.
- **U.S. Navy Torpedo School, Newport.** The Italian Navy account
  places him at the head of a visiting Italian technical delegation.
  The U.S. Navy was the host, not a verified civilian employer or
  evidence of a U.S. military commission. The placement is qualified
  because the earliest OSS appointment remains unknown.

Request both the Box 528 jacket and RG 226, Entry 180, Roll 114 and
related liaison correspondence. The documents may distinguish OSS
assistance or oversight from a formal assignment and fix the sequence.

## Exact Army entries: what their civilian fields can say

The [pinned Army file](https://catalog.archives.gov/id/1263923) yielded
six exact name-and-reference matches without a shared protected field
for people already in archival review. The relevant manual pages were
visually checked. The date is the Army entry date; none of these rows
gives the date of first OSS work, an employer, or a school.

| Person | Army entry | Civilian category |
| --- | --- | --- |
| Thomas G. Minas | September 8, 1942 | Waiter, except private household |
| Harold E. Miner | July 26, 1943 | Author, editor, or reporter |
| Orin P. Minnis | May 1, 1945 | General industry clerk |
| Samuel Mirasole | September 19, 1942 | Machine-shop or related work, not elsewhere classified |
| Walter J. Mirbach | May 13, 1943 | General office clerk |
| Peter G. Mirkine | September 13, 1943 | Student |

Do not substitute any of the individual occupations for Miner’s broad
Army category. The [Mirasole obituary](https://www.kunsakfh.com/obituaries/salvatoresam-mirasole)
does not date the brewery job to before the war. The
[Denver Public Library roster](https://history.denverlibrary.org/sites/history/files/10th_mountain_index_0.pdf#page=629)
documents Mirkine in the 10th Mountain Division, but gives no school or
order of assignments.

## Remaining original-file questions

[Printed page 323](https://www.archives.gov/files/iwg/declassified-records/rg-226-oss/personnel-database.pdf#page=323),
RG 226, Entry A1-224, Box 528, location **230/86/37/01**.
The selected name and grade cells were visually checked, with protected
fields outside the rendered crop.

- **Felix A. Mirando:** The [FTC proceeding](https://www.ftc.gov/system/files/documents/commission_decision_volumes/volume-4/vol4.pdf#page=360),
  [1941 company-linked patent filing](https://patents.google.com/patent/US2281783A/en),
  and [later junior obituary](https://www.legacy.com/us/obituaries/providence/name/felix-mirando-obituary?id=10028300)
  distinguish a family company and two plausible names. They do not
  identify the indexed aviation ordnance grade. Request the signed
  name and naval muster entry before assigning the company.
- **George Mintz:** A [1940 New Jersey bulletin](https://dspace.njstatelib.org/server/api/core/bitstreams/8fe13ec2-71d9-4189-9f63-a0e2ab942d88/content#page=7)
  refers to a same-name retailer, not a verified prior role for this
  lieutenant. Compare full name, appointment and branch.
- **Miller G Minor:** The printed order is verified. An exploratory
  leading-zero comparison returned a different name; this is not a
  conflict on an exact service reference. Pull the signed original.

All cases have separate next actions. The [HQ surname spans](https://www.archives.gov/files/iwg/declassified-records/rg-226-oss/personnel-folder-list.pdf#page=3)
give Army enlisted roll 9, officer roll 19, or naval officer roll 23
where appropriate, not a confirmation that an individual card survives.

## Checkpoint and replay

| Measure | Working total |
| --- | ---: |
| Printed rows linked | 23,978 / 23,978 |
| Active profiles with documented source inspection | 23,933 / 23,933 |
| Active profiles assessed for archival follow-up | 23,933 / 23,933 |
| Active profiles with a logged original-file review | 8 |
| Verified employment or self-employment | 785 |
| Verified affiliation | 1,962 |
| Requires archival review | 12,333 |
| Negative-protocol dispositions | 981 |
| Negative dispositions with one nonplanned log | 615 |
| Known commissioned within that one-log group | 82 |

Apply to a writable Batch 1276 checkpoint:

```sh
python3 -m oss_research --db "$CHECKPOINT" import-reviewed-evidence \
  research/evidence-box528-recheck_batch-1277_2026-12-01.json
python3 -m scripts.audit_protocol_dispositions --database "$CHECKPOINT" \
  --single-attempt --limit 25
```

The [coverage report](research_coverage.json) gives the complete
status and confidence counts. A source inspection does not mean that the
person's research protocol or original-file review is complete.

Replay left **18** unique attempt logs and **nine** claims (two high,
seven medium). No entity was merged; no printed value or link membership
changed. None of the thirteen populated protected values appeared in the
new artifacts. SQLite integrity checks, foreign-key checks, and all
**895** Python tests passed. The next all-personnel selection begins at
page 323, Box 529, row 43; the next commissioned selection begins at
page 331, Box 540, row 2. The public site was not rebuilt or redeployed.
