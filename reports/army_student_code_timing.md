# Review queue: student status and Army code chronology

The Box 738 review found a student-status claim based on a
February 1943 Army card and a later explicit code instruction.
The code alone cannot establish the earlier
person's student status. A date mismatch also does not prove
that a person was not a student.

The NARA reference copy includes a [May 1943 manual cover
at image 50](https://catalog.archives.gov/medialive/23/2639/1263923/content/arcmedia/electronic-records/rg-064/asnf/100.1ND_NC.pdf#page=50)
and a separate [November 1945 cover at image 63](https://catalog.archives.gov/medialive/23/2639/1263923/content/arcmedia/electronic-records/rg-064/asnf/100.1ND_NC.pdf#page=63).
The explicit student conversion rule at image 65 belongs to
that November 1945 edition; it must not be cited as May 1943.
Physical page 304 of the compiled code list shows the
replacement of X-92 by 9-92 on a Change 11 page but does not
establish the switchover date for individual cards. May 1943
is a **provisional screening cutoff**, not an effective date
for 992. Later entries are not thereby validated.

The read-only audit found **533** published student affiliations
for **531** people citing [physical page 304 of the compiled
code lists](https://catalog.archives.gov/medialive/23/2639/1263923/content/arcmedia/electronic-records/rg-064/asnf/100.1CL_SD.pdf#page=304)
in the Box 738 checkpoint:

| Recorded evidence date | Affiliations |
| --- | ---: |
| Before May 1943 | 242 |
| In May 1943 | 22 |
| After May 1943 | 189 |
| No unambiguous exact date recovered | 80 |

The audit uses ISO dates in claim evidence, the affiliation
and Army item locator. It does not reinterpret a code,
assert that all dates were verified against the cards,
or change any claims. Start with the 242 earlier entries,
checking each original record, any earlier instruction and
independent education evidence before updating publication
status. The May and undated entries require separate review.
No documented school should be withdrawn merely because a
general codebook also appears among its citations.

Run the audit on a closed checkpoint:

```sh
python3 -m scripts.audit_army_student_timing --database "$CHECKPOINT"
```

Add `--include-review-ids` when preparing a private review
queue. The default output is aggregate only.
