"""Rebuild the remaining 33 first-pass reviewed outcomes for printed page 189."""

import csv
import json

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1061_bundle import sources as official
from scripts.generate_batch1064_opening_bundle import A, B, ROOT, source
from scripts.generate_batch1091_page181_opening import DATE
from scripts.generate_batch1097_page187_opening import C

P = "b1099-p189-close-"
VERSION = "before-oss-b1099-p189-close-v1"
REVIEWER = "Before OSS page 189 final first-pass reviewer"
OUTPUT = ROOT / "research/evidence-page189-closing_batch-1099_2026-11-29.json"
DECISIONS = ROOT / "research/army_review_decisions_2026-11-29_batch1099_closing.csv"

MATCH = ("The indexed name agrees with a single dated official Army entry on the nonshared private comparison field. "
         "This matches the Army record, not a named workplace or a transfer order.")
NOR = ("Page 189/39 gives Halloran and page 213/16 gives Holloran, both with the same given name and initial and "
       "the same protected field. The Army row uses Holloran. Do not merge or transfer its occupation to Halloran without direct review.")

ARMY = (
    (5, "78bbaede-6635-5357-bdcb-76ed6642018b", "James R. Hall", 306, "7c1f8923-10d3-5507-b8d8-2f1e98a595bd",
     "1942-03-25", "141", 171, "telegraph operator", "James R. and James Hall, March 1942 Army and telegraph work",
     "The field does not name a railroad, telegraph company, or location. Differently initialed Hall records were not attributed."),
    (9, "a20abece-d6f5-59fb-ba0e-e1241808b3ee", "Joseph E. Hall", 306, "68fcb2fb-1bc2-5871-a6eb-051737e489c3",
     "1942-04-24", "795", 175, "electrician’s apprentice", "Joseph E., J. E. Hall, April 1942 Army and electrical apprenticeship",
     "The apprenticeship category names neither a sponsor nor a workplace. The competing Army evidence for Joseph C. Hall belongs to a separate filing."),
    (13, "94e8b631-23e2-567f-85fb-b1a9eae1bd42", "Olaf Hall", 306, "e21452ea-da3c-5f27-835e-bddde4089fec",
     "1942-03-19", "449", 173, "printing and publishing occupation, not elsewhere classified",
     "Olaf Hall, March 1942 Army; earlier printing and publishing, census and regional histories",
     "The printed 4, 6, 8–49 category includes 4–49. It is not an editor or specific printshop claim; the regional namesake lead supplies no wartime bridge."),
    (23, "8dbb22a9-68da-5c6a-9922-a8119ea9e5aa", "William T. Hall", 306, "2bd81aec-c42e-517e-b932-b95088ac2225",
     "1942-07-20", "170", 171, "sales clerk", "William T., W. T. Hall, Army July 1942 and retail employment",
     "The generic sales-clerk category does not identify a store, product or owner. Other William Hall service records remain separate."),
    (32, "05ff2f13-fe16-5fd3-9fd5-73293cf87353", "Donald M. Haller", 307, "60577566-6f03-524b-9408-7c3fa86e3e09",
     "1943-05-19", "903", 174, "aircraft-building occupation, not elsewhere classified",
     "Donald M. and D. M. Haller, May 1943 Army, aircraft production and employment",
     "The printed 5, 7, 9–03 group includes 9–03. It identifies a civilian work category, not an aircraft manufacturer, plant, military air unit, or job title."),
    (42, "74f67d89-b79b-5913-a272-354881396f2a", "Norman L. Hallquist", 307, "cf298e38-7c25-5e0e-93b5-7aa505840769",
     "1943-06-03", "547", None, None, "Norman L. and Norman Hallquist, June 1943 Army, period directories/census and civilian work",
     "The matching Army row’s 5–47 is not established by the reviewed table. Its printed 7, 9–47 category is not interchangeable. Later legal listings do not establish a pre-OSS occupation."),
)

# Source-specific queries and decisions described here were reviewed for this bounded cohort.
# I = another record or plausible lead needs independent identity evidence; A = physical file is the next useful source.
OTHER = """1|7d9adff9-2b38-5b66-8d34-a91bbbce9e0c|Homer W. Hall|305|I|Homer W., H. W. Hall and exact OSS context, wartime and contemporary newspaper sources|Homer E. in the Army and an uninitialed Navy listing do not independently match W. A period newspaper OCR collision was not a clear person entry.
2|46e0894a-74da-59e1-a3c8-2e91ddc08d71|Howard P. Hall|306|I|Howard P. and H. P. Hall; WWII Air Force roster, period newspapers and employment|An Eighth Air Force memorial identifies the exact name but does not give an independent protected match or prior job. A modern commercial listing is not wartime evidence.
3|1b1a796e-4fcc-59d1-9a0d-04c65fab5b0c|James L. Hall|306|I|James L. and J. L. Hall; shipping lists and 1941 Raleigh directory search|A 1941 directory identifies James L. Hall Jr. in insurance, but the index lacks that suffix and any independent geography or service link. A wartime shipping-list namesake is also unlinked.
4|3b99d157-cc53-5084-87aa-cf0a8938a6fb|James M. Hall|306|I|James M., J. M. Hall and general James Hall in OSS sources; earlier work and directories|No return corroborated the M initial and the filing with additional wartime details. Other James Hall people and the later intelligence namesake are not matched.
6|587bd964-2f65-57ba-9b6d-de92219bdcef|John B. Hall|306|I|John B., J. B. Hall, captain, WWII, official roster and CIA Reading Room discovery|The grade and initial require corroboration; similarly named officers in other Navy and Army material do not link a previous employer or independent service detail.
7|5e165e53-3cf7-57bb-8f9d-02a465243a8f|John R. Hall|306|I|John R., J. R. Hall, OSS personnel and earlier civilian employment|Other John Hall biographies lack the same middle initial or independent filing evidence. No migration of a rank, unit or employer from an adjacent John Hall row.
10|7cbdf67b-3df7-578e-98a9-d56a5e3758bd|Kenneth Ray Hall|306|A|Kenneth Ray and Kenneth R. Hall, 1940s, OSS, directories and occupation|Exact-name material from more recent decades cannot be joined to a wartime filing. No pre-OSS institution or employer was assigned.
11|cf008e86-3c5f-530b-ab29-c77dcbcbcc86|Mattie L.D. Hall|306|A|Mattie L.D., L. D., Mattie Hall and early civilian/OSS work, period index discovery|Other Mattie or Matilda Hall entries lack both indexed initials and a wartime link. No given-name expansion or employer is adopted.
14|b0553198-488f-502b-a2d2-db61e57fae79|Robert B. Hall Jr.|306|I|Robert B. Hall Jr., R. B. Hall with and without suffix, corporal, earlier employment and wartime record|Later exact-suffix names do not establish the indexed corporal. No match of the wartime rank and protected field, and no period employer is attributable.
16|808ec753-901a-5994-af76-12e19f79dcd7|Roger W. Hall|306|I|Roger W., R. W. and Roger Hall; WWII OSS biography and earlier job|Other Roger Hall OSS narratives do not securely link the W initial and printed entry to an earlier role. The nearby Roger Davis Halliwell is a different filing.
17|94351cf7-8728-5a0a-ab3f-c27dd9ee1578|Roy C. Hall|306|I|Roy C., R. C. Hall, WWII, earlier occupation and period records|Other wartime Roy Hall entries have different or absent initials. No branch or employer follows from the index format alone.
18|6c1537d4-5f5a-5af8-b1ad-d511b855256c|Ruth M. Hall|306|I|Ruth M., R. M. Hall, wartime civilian employment and Urbana directory|The Urbana directory names Ruth M. Hall in a community-facility role. It supplies no independent wartime bridge to this common-name filing, so the appointment is unassigned.
19|71d778da-d0d1-5f49-a1d2-2a39bcf049a7|Stephen Good Hall|306|A|Stephen Good and Stephen G. Hall, OSS, 1930s–1940s employment and newspapers|No contemporary result verified all three indexed elements alongside a relevant wartime institutional link. Good is retained as printed, not turned into a separate surname.
21|774b5343-4780-54f1-a8a6-92edd4fa2800|Thomas R. Hall|306|I|Thomas R., T. R. Hall and CIA Reading Room/OSS variants, period work|The uninitialed wartime and different-initialed Thomas Hall hits do not confirm this R filing. Do not apply Thomas F. Hall’s Army result to him.
24|7f93814f-8cec-5d66-89fb-83205c44adf1|Earl V. Hallam|307|A|Earl V., E. V. Hallam; historical rosters, press and earlier work|Different given names or initials in military and institutional records are insufficient. The expanded middle-name lead is not adopted.
25|48bd6e02-4b6c-544c-a822-d32dc2b9f948|Eva Hallam|307|I|Eva Hallam, E. Hallam and earlier occupation; 1940 census discovery and university paper|A postwar collegiate cast and a longer-name census lead do not identify this wartime person. Neither gives an independently matched pre-OSS employer.
26|c8b38a8c-57b0-5063-b99b-53077771ca32|Leonard Hallard|307|A|Leonard and L. Hallard, Hallart discovery variant, WWII and CIA/OSS context|No wartime or occupational source independently validates an alternate spelling or provides a dated workplace.
27|53d2ffcc-7d87-5602-a476-0ce33a669b4d|Andrew M. Hallas|307|I|Andrew M., A. M. and Andrew Hallas, OSS/Reading Room and period occupation|A modern exact-surname listing and a document OCR collision are not WWII evidence. No identification from a different middle name or alleged OSS surname alone.
28|442cf19a-5714-5755-b2d7-3f83219e6595|Walter Everett Hallas|307|A|Walter Everett, Walter E. and Walter Hallas; Army/OSS, wartime directories and occupation|The full name appears in the personnel index. No other reviewed result verifies that name alongside an earlier dated role or the wartime filing.
31|7b9a5ec5-aba3-5870-8667-e3ed2f87a323|Elva M. Hallenbeck|307|I|Elva M., E. M. Hallenbeck, Hallenbeck/Halenbeck, 1937–42 employment and Rochester directory|A Rochester entry reads Elva G., not M. Other census or household lists provide no independently matched employer. The G-initial role remains unassigned.
33|cabbec7d-37f5-51a0-8b28-74d093cb568e|Frank R. Halling|307|A|Frank R., F. R. Halling; civilian OSS, CIA context and contemporary company directories|OCR search returns on Frank R. or on Halling without a complete name or appears decades later. The index’s civilian designation does not identify a job.
34|aa92e8bb-2e5a-5ed6-b87b-5d34d734d8d7|John P. Halliwell Jr.|307|I|John P., J. P. Halliwell with and without Junior, WWII Army and earlier work|Modern exact or near-name employment is not wartime attribution. No evidence ties this row to commander Roger Davis Halliwell or any of his appointments.
36|eab98691-81f9-5e47-b16f-0afca70bbe0d|Frederick C. Hallmark|307|A|Frederick C., Fred C. and F. C. Hallmark, WWII official rosters and civilian work|Different middle initials or similarly spelled Hallmann and Hallmark entries lack a bridge. No occupation assigned by analogy.
37|cb155e59-66a0-5cc3-89e1-671faaf28dec|James F. Halloran|307|I|James F., J. F. Halloran, WWII official/OSS records, military and civilian occupation|Wartime Hallorans with different initials or branch references are not a match to this filing. No employer taken from another Halloran.
38|568b9573-74ab-53f4-8c93-ee40968094e2|John Gerald Halloran|307|A|John Gerald, John G. and J. G. Halloran, WWII military records, earlier civilian work|Finds such as John J. Halloran in the military do not corroborate the indexed written-out Gerald. No employer or branch assigned.
39|7c14e6eb-40a8-5e3c-9477-726ccb8163db|Norbert A. Halloran|307|I|Norbert A. Halloran and Holloran, NARA pages 189 and 213, official Army crosswalk and university name discovery|The Army row agrees with Holloran, not Halloran; the two index filings share the protected field. An institutional full-name lead does not independently resolve the two filings or support an earlier job.
41|3df657b1-1a41-52ff-92e8-9803cb3a8947|Laura Jo Hallowell|307|A|Laura Jo, Laura J. and Laura Hallowell, 1940s wartime archive and occupation|Other generations in family-name indexes are not wartime identity evidence. Nothing supports borrowing the other Hallowell filing’s Wesleyan employment."""


def build():
    parts = [dict(item, key=P + slug, access_date=DATE)
             for item, slug in zip(official(), ("index", "army", "tech", "code"), strict=True)]
    parts[0].update(archival_identifier="RG 226, Entry A1-224, Boxes 305–307",
                    locator="Printed PDF p. 189; name and box evidence",
                    rights_notes="Source spellings, boxes, and separate filings remain intact. Protected identifiers remain private.")
    parts.append(dict(parts[0], key=P + "index-variant", archival_identifier="RG 226, Entry A1-224, Box 343",
                      locator="Printed PDF p. 213, row 16; Norbert A. Holloran"))
    parts[3].update(locator="Physical PDF pp. 171, 173, 174, 175; Roman-numbered printed codebook pp. XI, XV, XVI–XVII, XVIII")

    def src(key, url, title, creator, holder, date, locator):
        return dict(source(P + key, url, title, creator, holder, date, locator, C), access_date=DATE)

    parts += [
        src("raleigh", "https://lib.digitalnc.org/nanna/record/25773/files/dirwake_020837_000001.pdf",
            "Hill’s Raleigh (Wake County, N.C.) City Directory, 1941", "Hill Directory Co.", "DigitalNC", "1941",
            "Classified business directory, insurance; James L. Hall Jr. listing; unassigned lead"),
        src("urbana", "https://libsysdigi.library.uiuc.edu/OCA/Books2009-06/johnsonsurbanach/johnsonsurbanach1938love/johnsonsurbanach1938love.pdf",
            "Johnson’s Urbana-Champaign, Illinois city directory", "Johnson Publishing Co.", "University of Illinois Library", "1938",
            "Community Rest Rooms and alphabetical Hall entries; unassigned lead, occupational details only"),
        src("rochester", "https://www.libraryweb.org/rochcitydir/images/1937/1937g-i.pdf",
            "Rochester City Directory, 1937, G–I", None, "Rochester Public Library", "1937",
            "Hallenbeck listing, Elva G.; differing initial, not attributed"),
    ]
    people, attempts, affiliations, claims, decisions = [], [], [], [], []

    def ref(slug, locator=None, support="supports"):
        return dict(source_key=P + slug, locator_override=locator, support_type=support)

    def cite_index(row, box):
        return ref("index", f"Printed PDF p. 189, row {row}, Box {box}", "context_only")

    def record(row, pid, name, box, status, identity, match, search, note, count, action, rejected=None, **updates):
        people.append(dict(person_id=pid, identity_status=identity, identity_evidence=match, research_status=status,
                           next_action=action, archival_review_priority="high",
                           manual_review_required=status != "occupation_only_found", **updates))
        attempts.append(dict(key=P + f"review-{row}", person_id=pid, source_adapter="manual_primary_source_review",
                             query_text=f'Index p. 189/{row}, Box {box}: "{name}"; {search}.',
                             query_variant_type="exact_index_wwii_period_occupation",
                             attempt_number=1, started_at=DATE + "T12:06:00-05:00", completed_at=DATE + "T12:10:00-05:00",
                             outcome="source_reviewed", sources_reviewed=count, candidate_sources_rejected=int(bool(rejected)),
                             rejection_reasons=rejected, research_notes=note, next_action=action, research_agent_version=VERSION))

    def claim(row, pid, box, slug, match, statement, evidence, temporal, refs, *, conf="medium", pub="publish_qualified",
              quality=A, kind="identity", key=None):
        claims.append(dict(key=P + slug, person_id=pid, affiliation_key=key, claim_type=kind, claim_text=statement,
                           evidence_paraphrase=evidence, temporal_assessment=temporal, match_notes=match, identity_match_assessment=match,
                           source_quality=quality, claim_confidence=conf, publication_status=pub,
                           sources=[*refs, cite_index(row, box)]))

    for row, pid, name, box, candidate, stamp, code, page, occupation, search, note in ARMY:
        decisions.append((candidate, "accepted", MATCH if page else MATCH + " The occupation code remains unresolved."))
        timing = "This is the Army entry date only; no duration, named employer, or OSS transfer date is verified."
        refs = [ref("army", f"Army entry {stamp}; protected identifier omitted"), ref("tech", support="context_only")]
        if page is None:
            claim(row, pid, box, f"army-unmapped-{row}", MATCH,
                  "The matched Army entry has no independently verified occupation label.",
                  note, timing, [*refs, ref("code", "Physical p. 174, groups not matching 5–47", "context_only")])
            record(row, pid, name, box, "requires_archival_review", "high_confidence", MATCH, search,
                   note, 4, f"Check Box {box}, original Army entry images, and the dated code supplements for work before service.")
            continue
        slug = f"army-occupation-{row}"
        key = P + slug
        affiliations.append(dict(key=key, person_id=pid, relationship_type="unknown", role_title=occupation,
                                 occupation=occupation, start_date=stamp, end_date=stamp, date_precision="Army-entry observation only",
                                 immediate_pre_oss=False, last_civilian_pre_service=False, pre_oss_temporal_basis="temporal_relation_uncertain",
                                 identity_confidence="high_confidence", claim_confidence="medium", source_quality=A,
                                 publication_status="publish_qualified", research_notes=timing))
        claim(row, pid, box, slug, MATCH, f"The {stamp} Army entry records the civilian category {occupation}.",
              f"The Army row supplies code {code}, interpreted against the printed occupational groups. {note}",
              timing, [*refs, ref("code", f"Physical PDF p. {page}, occupational category {code}")], kind="occupation", key=key)
        record(row, pid, name, box, "occupation_only_found", "high_confidence", MATCH, search,
               note, 4, f"Check Box {box} for the named employer, civilian work period, and earliest OSS orders.")

    period_leads = {
        3: ("raleigh", "Another James L. Hall filing in a 1941 insurance directory is an unassigned lead."),
        18: ("urbana", "A 1938 community-facility staff listing is an unassigned Ruth M. Hall lead."),
        31: ("rochester", "The 1937 Elva G. Hallenbeck listing has a different middle initial."),
    }
    for line in OTHER.splitlines():
        row, pid, name, box, status, search, note = line.split("|")
        row, box = int(row), int(box)
        match = NOR if row == 39 else "This filing has no independent identity bridge to a dated prior workplace."
        action = f"Check Box {box} for independent wartime identity details and earlier civilian or institutional records."
        checked = 1
        if row in period_leads:
            slug, statement = period_leads[row]
            claim(row, pid, box, f"withheld-{row}", match, statement, note,
                  "A prewar observation for a candidate does not establish employment for the listed person.",
                  [ref(slug, support="context_only")], conf="low", pub="withheld_low_confidence", quality=C)
            checked = 2
        if row == 39:
            action = "Compare Box 307 and Box 343 and wartime orders. Keep the two spellings and records separate until direct corroboration."
            checked = 4
            claim(row, pid, box, "halloran-variant-review", NOR,
                  "A second index filing spells this name Holloran; the relationship between the two remains unresolved.",
                  "The separate NARA filings and one official Army candidate justify further review, not a merge.",
                  "This comparison does not establish a civilian role, named school, or date of first OSS service.",
                  [ref("index-variant", "Printed PDF p. 213, row 16, Box 343"), ref("army", support="context_only")],
                  conf="medium", pub="publish_qualified")
            decisions += [
                ("39574afc-a4ba-52e4-9191-8ef4b49968da", "conflicting", NOR),
                ("3ec5cbb4-5168-5f8c-a782-54be8a2e35e9", "plausible", NOR),
            ]
        record(row, pid, name, box, "needs_identity_review" if status == "I" else "requires_archival_review",
               "probable" if row == 39 else "ambiguous" if status == "I" else "unresolved",
               match, search, note, checked, action, rejected=note if status == "I" else None)

    return dict(bundle_version=VERSION, reviewer=REVIEWER, sources=parts, organizations=[],
                affiliations=affiliations, claims=claims, person_updates=people, research_attempts=attempts), decisions


if __name__ == "__main__":
    payload, reviews = build()
    EvidenceBundle.model_validate(payload)
    OUTPUT.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    with DECISIONS.open("w", encoding="utf-8", newline="") as stream:
        writer = csv.writer(stream, lineterminator="\n")
        writer.writerow(("target_type", "target_id", "decision", "rationale", "reviewer", "decision_version"))
        writer.writerows(("candidate_match", cid, decision, rationale, REVIEWER, 1) for cid, decision, rationale in reviews)
