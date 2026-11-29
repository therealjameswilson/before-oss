"""Reproduce the 35 closing research dispositions for index page 179."""
import csv
import json

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1061_bundle import sources as official_sources
from scripts.generate_batch1064_opening_bundle import A, ROOT, source
from scripts.generate_batch1089_opening_bundle import DATE, MATCH

P = "b1089-p179-close-"
REVIEWER = "Before OSS page 179 closing reviewer"
OUTPUT = ROOT / "research/evidence-page179-gray-through-greenbaum_batch-1089_2026-11-29.json"
DECISIONS = ROOT / "research/army_review_decisions_2026-11-29_batch1089.csv"
GRDICH = "2f318e61-37ae-5ab1-afde-68ffcc5fe1a4"
GRECO = "b7a683ba-8ff6-5e2d-9d27-00b12357b923"
HOWARD_MATCH = (
    "Given name and surname agree and the private concordance is nonshared. The Army name omits rather than "
    "contradicts the indexed W. The original protected-field comparison and shortened name support this one "
    "Army-entry observation; do not expand W or adopt a different Howard Green biography."
)
ARMY = (
    (13, "0fca10da-6b8c-5cf1-934c-9aa1c1676a54", "Louis L. Greco", 289, "064078d4-5633-56fb-a78c-fea864a183c8",
     "1943-04-23", "827", 173, "fabrication of textile products, not elsewhere classified", MATCH,
     "The official grouping names neither a garment trade nor a firm. Similar Grieco results are not established spelling variants."),
    (27, "d8ed19c3-f08b-5f46-9913-1171e7683895", "Howard W. Green", 289, "56b84371-7776-5aa5-a23e-451f0368f2af",
     "1942-05-06", "736", 174, "chauffeur or driver, bus, taxi, truck or tractor", HOWARD_MATCH,
     "The grouping does not say which vehicle he drove, who employed him, or whether he worked independently. No longer forename or middle name is inferred."),
    (35, "d7e3c15e-ab54-54aa-9443-eb3be8a38254", "Louis Green", 290, "63fa81b6-a1a0-58e3-9b1f-646747086285",
     "1941-04-15", "134", 171, "shipping or receiving clerk", MATCH,
     "The Army entry names no shipping firm. The airborne casualty named Louis Fred Green is not tied to this indexed T/5 by name alone."),
    (46, "675c791e-c14f-5e43-a348-de948e1ff789", "Henry L. Greenbaum", 290, "2c474405-1e88-5838-a880-616096ea122b",
     "1941-10-09", "101", 171, "bookkeeper or non-bank cashier", MATCH,
     "This category names no bank or employer. The surname-range folder in the Ravdin papers does not identify this person or an employer."),
)

# Counts include the printed index; only opened or privately compared documents
# are counted as reviewed. Search suggestions alone are not reviewed documents.
CASES = """3|4925089c-606a-5cdb-ac42-7a90d1766757|Samuel Gray|289|1|identity|Samuel Gray and S. Gray in wartime agencies, military registers and civilian occupations|The short name is common. No dated press or official record connects the indexed protected field with a workplace or service posting. A name-only military hit is not a match.
4|f57869f8-30b8-5a88-97c3-67b88f35a983|Woodrow W. Gray|289|1|identity|Woodrow W. Gray, Woodrow Gray, wartime rosters, locally indexed enlistments and earlier civilian work|Several uncorroborated veteran or burial results were surfaced. The index's T-5 grade does not identify which service record is his. A county newspaper discovery did not open and is not evidence.
5|63cc30ea-9aa6-5fea-b1ca-81e5ce6e4a7c|Audrey B. Grayson|289|1|archive|Audrey B. Grayson, Audrey Grayson, wartime civilian records, government and office employment|Present-day nonprofit or directory matches do not establish the B-initial wartime identity. No named workplace or institutional entry was corroborated.
6|f31f7e3d-3bd3-5ca8-8887-341ac62577d4|J. R. Grayson|289|1|archive|J. R. Grayson, Grayson J R, wartime personnel and directories; tested John as search variant only|The indexed given name is an initial. Unexpanded matching initials and hits for names beginning with J do not establish the full name or employer. Do not assign John.
10|68270d61-82cd-5bd7-9d0c-7645d33b892d|Ruth J. Greathouse|289|1|archive|Ruth J. Greathouse, Ruth Greathouse, wartime military or civilian appointments and earlier work|The genealogy lead is not an independently verified wartime crosswalk. Navy and other official results with different surnames or initials do not identify the Box 289 filing.
11|79d5f7b1-1233-5193-8232-5b2c7ec7b21a|Elinore C. Grecay|289|1|archive|Elinore and Eleanor Grecay, C initial, wartime agencies and earlier occupation|The printed form is Elinore C. Grecay. Do not reduce either given name or surname to the adjacent Eleanor Greco. No dated employer or independent identification was found.
15|5580a04e-8aa7-5905-b862-735cde6f5c3b|Max Greemo|289|1|archive|Max Greemo, Gremo and reversed name, wartime OSS and historic directories|The printed double e is preserved. No workplace or archival cross-reference anchors the shorter spelling or suggests a documented alias.
17|29c22e42-cac0-5c69-8292-0b40335c77c1|Arline N. Green|289|1|identity|Arline N. Green, Arline and Arlene Green, city directories and federal appointments|The printed Arline is not silently normalized to Arlene. The directory and obituary discovery did not corroborate the N-initial wartime filing or a dated workplace.
18|db863848-d257-534f-b68b-a9b3d1622005|Arthur W. Green|289|1|identity|Arthur W. Green and Arthur Green, wartime personnel, government office and period work|No record examined connects a dated employer or distinct military unit to the indexed protected field. A shared name with a historian or later official is insufficient.
20|51791935-d646-5835-b530-dfd80185fab9|Charles S. Green|289|1|identity|Charles S. Green, Charles Green, wartime OSS and employment or directory checks|Middle-initial and army or civilian appointment discovery did not identify a concordant wartime role. Different Charles Greens and publications that discuss OSS without identifying this person are not evidence.
23|c5f9cb5f-4c7a-583b-bc28-18b0abb78367|Elizabeth A. Green|289|1|identity|Elizabeth A. Green, Elizabeth Green, civilians in wartime agencies and period occupations|Wartime and later public results with the shorter name do not provide both the A initial and an independent appointment or file connection. No named employer is accepted.
24|ab8569d5-cb5b-586d-8a2e-0973753ffc5a|Francis X. Green|289|1|archive|Francis X. Green and Francis Xavier search form, wartime rank, federal directory and prior work|The printed X is retained. No checked service or trade record ties the proposed middle-name expansion to the filing. Similar naval or regional names do not establish a workplace.
25|4785b31b-ebd5-5ef2-a1d1-0eaac811aad2|George Green|289|1|identity|George Green and G. Green in official OSS, wartime government or employment records|No middle initial or branch is printed. Broad government and book results fail to distinguish the uninitialed filing from many namesakes. No civilian or military predecessor is assigned.
26|798281b4-5087-5c67-997c-e4dae0d1ca76|Helen Green|289|1|identity|Helen Green, wartime women in OSS and federal service, institutional and employment discovery|A museum finding-aid discovery for the artist Helen Green Blumenschein does not document the indexed person or her appointment; the old link now redirects. Earlier photo captions are not a WWII crosswalk.
28|88d1f52b-a4d4-5002-ada9-930be59b2abb|J. H. Green|289|1|archive|J. H. Green and Green J H, wartime officials, directories and prior employment|Initials-only filing and no corroborating grade. No evidence identifies a particular expansion of J or a name-bearing appointment. Keep separate from other J-initial Greens on this page.
31|0a612ec9-e91e-5d0c-aa09-05c38c174595|James L. Green|290|1|identity|James L. Green, James Green, wartime OSS, military and civilian occupations|Undifferentiated Army and uninitialed matches do not identify the L-initial filing or its earlier job. Do not borrow the occupational observation of James C. Green.
32|c1d5fa23-bf68-56bb-b648-cea535d5a5a3|James P. Green|290|1|identity|James P. Green and James Green, wartime rosters and period civilian appointments|A common-name publication or service lead does not match the privately held field or a wartime unit. Do not collapse the separately indexed James P., James L. and James C. entries.
33|20b8e3d3-23ea-5c7b-a58b-38144abe6ead|Joseph J. Green|290|1|identity|Joseph J. Green, Joseph Green, WWII directories, military and employment records|No inspectable record links the protected identifier and J initial to an earlier employer. Results for different initials, or those with surname and given name only, remain unassigned.
34|bc378933-5203-5f10-9973-7cad644ca57f|Julian T. Green|290|2|identity|Julian T. Green, Julian and Julien Green, official federal and French biographical records and earlier employment|The French government's biographical collection identifies novelist and wartime broadcaster Julien Green as Julian Hartridge Green. That middle name does not agree with the index T. No alternate T use or independent OSS identification was located; his Voice of America activity is not transferred.
36|a89ec9a2-c31a-5eaf-a7d6-9993fd10751d|Mary Catherin Green|290|1|archive|Mary Catherin and Mary Catherine Green, wartime office records, regional directories and employment|The PDF ends the given-name field with Catherin. Neither the longer spelling nor a biographical match is established by discovery. Keep separate from Mary Louise Green.
37|87c93987-f3d5-59bc-bf8d-132873973cbe|Mary Louise Green|290|1|identity|Mary Louise Green and Mary L. Green, wartime agencies, contemporary press and earlier workplaces|Neither common-name civic references nor postwar sources prove an earlier employer for the Box 290 filing. Do not transfer facts from Mary Catherin Green.
38|03ece3f5-75c0-5d5e-9cf1-eaeabce613cc|Robert H. Green|290|2|identity|Robert H. Green, naval lieutenant commander, USNR, Navy register and earlier civilian work|Only this printed entry says USNR. Neither entry gives a protected field. The July 1941 commissioned-officer register does not corroborate the H-initial reserve identity. Do not transfer even the Reserve note to the next entry or use the R-initial ensign as a match.
39|06658c4d-ab6e-5d71-bc1a-013cac8dff80|Robert H. Green|290|2|identity|Robert H. Green, lieutenant commander without branch note, Navy register and earlier occupation|The preceding listing has an extra USNR note not printed on this row. The same name, rank and box are insufficient to resolve the two filings. Uncorroborated Navy or private-sector candidates remain separate.
40|49d4d5d5-3f1d-5ebb-a447-f10b230d9d84|Roderick L. Green|290|1|identity|Roderick L. Green, Roderick Green, military and civil-service discovery, prior occupation|Press and service discovery did not tie an L-initial name to wartime OSS and a dated workplace. No family-tree identity is used.
41|0d49dd08-11a9-5c12-8b6d-f7151b96cc9c|Ruby K. Green|290|1|archive|Ruby K. Green, Ruby Green, wartime government and period newspaper or directory occupation|The K initial is necessary to distinguish other Ruby Greens. No identified appointment or named employer accompanies the original filing in the sources checked.
42|8acc76fc-df55-52df-92c9-73b1137d3b14|Theodore Cha Green|290|1|archive|Theodore Cha Green, Theodore Green and possible Charles expansion; wartime records and occupation|Preserve Cha exactly; the full middle or second given name is unknown. No checked document establishes Charles or another expansion, or an earlier job.
43|060a657d-7b9c-57ff-9053-9c8aa50479c9|William C. Green|290|1|identity|William C. Green and William Green, wartime rosters and civilian occupations|The common name is not enough to attach a service record or trade. Some wartime results refer to William C. Gray or a different Green; neither is corroborating evidence.
44|5b5d4dc1-3714-58e0-9319-6802eef33bfc|William L. Green|290|1|identity|William L. Green and William Green, wartime roster discovery and named work searches|No distinctive wartime source or employer was tied to the L-initial filing and its protected field. Similar names with other initials remain separate.
45|604949e5-e7cc-5abd-88c5-742b6bac8610|William Roy Green|290|1|identity|William Roy Green, William R. Green and first-lieutenant Army searches, pre-service employment|Family, directory and military-name leads do not independently establish that this full name and indexed first-lieutenant grade name the same person and predecessor. Compare the original protected field privately before adopting any lead."""

LEADS = {
    4: "Potential period paper, not opened: https://www.gradycountyok.com/DocumentCenter/View/406/1942?bidId=",
    26: "Museum discovery only: https://nmartmuseum.org/content/uploads/2021/10/Blumenschein-Family-Papers.pdf",
    34: "French government, Portraits de France, p. 187: https://www.vie-publique.fr/files/rapport/pdf/279007.pdf",
    35: "Unassigned Louis Fred Green lead: https://www.uswarmemorials.org/html/people_details.php?PeopleID=31874",
    38: "Official July 1941 active Navy and Marine Corps register scan: https://www.ibiblio.org/hyperwar/USN/ref/BuPers/USN-USMC-1941.pdf",
    39: "Same July 1941 register; does not cover the full wartime Naval Reserve.",
    46: "Name-range finding-aid result only: https://archives.upenn.edu/collections/finding-aid/upt50r252/",
}


def build_bundle():
    sources = [dict(item, key=P + slug, access_date=DATE) for item, slug in
               zip(official_sources(), ("index", "army", "tech", "code"), strict=True)]
    sources[0].update(archival_identifier="RG 226, Entry A1-224, Boxes 289–290",
                      locator="Printed PDF p. 179", rights_notes="Printed names and grades visually checked; protected fields withheld.")
    sources[3].update(locator="Code No. 30, physical PDF pp. 171, 173 and 174")
    sources += [dict(source(P + slug, *metadata), access_date=DATE) for slug, *metadata in (
        ("board-index", "https://digitalcollections.hoover.org/internal/media/dispatcher/331574/full#page=8",
         "Alphabetical roster, OSS Personnel Board interviews", "Office of Strategic Services Personnel Board",
         "Hoover Institution Library & Archives, Stanford University", "1944",
         "Millard Preston Goodfellow papers, HIA-GOODFELLOW-4-A-9-10-7, physical p. 8, civilian entry",
         A),
        ("106-roster", "https://106thinfdivassn.org/roster106/rosterg.html", "106th Infantry Division roster: G",
         "Jim West", "106th Infantry Division Association", None,
         "G alphabetical section, Henry Grdich; 422nd Infantry, 2nd Battalion; protected field not reproduced",
         "D_correlative_or_secondary"),
    )]
    affiliations, claims, updates, attempts = [], [], [], []

    def ref(slug, locator=None, *, context=False):
        return dict(source_key=P + slug, locator_override=locator,
                    support_type="context_only" if context else "supports")

    def index(row, box):
        return ref("index", f"Printed PDF p. 179 row {row}, Box {box}", context=True)

    def record(row, pid, name, box, status, identity, match, note, query, count, *, rejected=None, next_action=None):
        action = next_action or f"Compare original Box {box} personnel documents for independently dated prior assignments and civilian work."
        notes = " ".join(filter(None, (note, LEADS.get(row))))
        updates.append(dict(person_id=pid, identity_status=identity, identity_evidence=match,
                            research_status=status, manual_review_required=identity != "high_confidence",
                            archival_review_priority="high", next_action=action))
        attempts.append(dict(key=P + f"review-{row}", person_id=pid, source_adapter="manual_primary_source_review",
                             query_text=f'Index p. 179/{row}: "{name}" and earlier work; {query}.',
                             query_variant_type="exact_variant_period_archival_employment_review",
                             started_at=DATE + "T07:43:30-05:00", completed_at=DATE + "T07:49:45-05:00",
                             outcome="source_reviewed", sources_reviewed=count, candidate_sources_rejected=int(bool(rejected)),
                             rejection_reasons=rejected, research_notes=notes, next_action=action,
                             attempt_number=1, research_agent_version="before-oss-b1089-p179-close-v1"))

    for row, pid, name, box, _, date, code, page, role, match, note in ARMY:
        key = P + f"army-{row}"
        common = dict(key=key, person_id=pid, source_quality=A, claim_confidence="medium",
                      publication_status="publish_qualified")
        timing = "The Army-entry date bounds the occupation observation, not a job interval or OSS appointment."
        affiliations.append(dict(common, identity_confidence="high_confidence", role_title=role, occupation=role,
                                 relationship_type="unknown", start_date=date, end_date=date, date_precision="Army-entry observation only",
                                 pre_oss_temporal_basis="temporal_relation_uncertain", research_notes=timing))
        claims.append(dict(common, affiliation_key=key, claim_type="occupation",
                           claim_text=f"The {date} Army entry records the civilian category: {role}.",
                           evidence_paraphrase=f"Army occupation group {code}. {note}", identity_match_assessment=match,
                           match_notes=match, temporal_assessment=timing,
                           sources=[ref("army", f"Army entry {date}; protected fields withheld"),
                                    ref("code", f"Physical PDF p. {page}; group {code}"), ref("tech", context=True), index(row, box)]))
        record(row, pid, name, box, "occupation_only_found", "high_confidence", match, note,
               f"war and earlier work discovery, official Army crosswalk and code {code}", 4,
               rejected="The candidate's name does not provide a crosswalk: " + LEADS[row] if row in (35, 46) else None)

    for row, pid, name, slug, quality, candidate, limitation, action in (
        (8, GRDICH, "Henry Grdich", "106-roster", "D_correlative_or_secondary",
         "The 106th Infantry Division Association roster names a Henry Grdich in 2nd Battalion, 422nd Infantry.",
         "The uncommon exact name and WWII context are promising, but the OSS index has no grade or protected field to compare. "
         "The compiled division roster gives no OSS appointment, earlier employer, or date establishing sequence.",
         "Compare the Box 289 OSS file with the 422nd Infantry morning reports or original personnel orders. Obtain the appointment date before assigning a military predecessor."),
        (12, GRECO, "Eleanor Greco", "board-index", A,
         "The OSS Personnel Board's alphabetical roster appears to list Eleanor Greco as a civilian in its Algiers interview register.",
         "The named roster is a promising corroboration of the indexed filing. The original underlying interview page was not accessible. "
         "An undated occupational premise, a similar name or an unrelated newspaper biography is not enough to identify earlier work.",
         "Request the Algiers proceedings, printed p. 24 section VIII, and compare Box 289 for identity, OSS date and named civilian employer."),
    ):
        claims.append(dict(key=P + f"lead-{row}", person_id=pid, source_quality=quality, claim_confidence="low",
                           publication_status="withheld_low_confidence", claim_type="identity", claim_text=candidate,
                           evidence_paraphrase=candidate, identity_match_assessment=limitation, match_notes=limitation,
                           temporal_assessment="The records do not establish whether any external role preceded OSS.",
                           sources=[ref(slug), index(row, 289)]))
        record(row, pid, name, 289, "requires_archival_review", "probable", limitation, candidate + " " + limitation,
               f"exact and variant name, wartime rosters, civilian employer discovery; {slug}", 3 if row == 12 else 2,
               rejected=("The Shamokin obituary's modern same-name result is not linked to the civilian interview roster."
                         " https://www.legacy.com/us/obituaries/newsitem/name/eleanor-greco-obituary?id=16752322") if row == 12 else None,
               next_action=action)

    for case in CASES.splitlines():
        row, pid, name, box, count, status, query, note = case.split("|", 7)
        row = int(row)
        action = (
            "Compare the two original Box 290 folders and the corresponding Naval Reserve officer records, preserving the one-sided USNR note."
            if row in (38, 39) else None
        )
        record(row, pid, name, int(box), "requires_archival_review" if status == "archive" else "needs_identity_review",
               "ambiguous" if row in (38, 39) else "unresolved",
               "No corroborated crosswalk to an earlier assignment or named occupation.", note, query, int(count), next_action=action,
               rejected=note if row in (34, 38, 39) else None)
    return dict(bundle_version="batch-1089-page179-close-v1", reviewer=REVIEWER, sources=sources, organizations=[],
                affiliations=affiliations, claims=claims, person_updates=updates, research_attempts=attempts)


if __name__ == "__main__":
    data = build_bundle()
    EvidenceBundle.model_validate(data)
    OUTPUT.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    with DECISIONS.open("w", encoding="utf-8", newline="") as stream:
        writer = csv.writer(stream, lineterminator="\n")
        writer.writerow(("target_type", "target_id", "decision", "rationale", "reviewer", "decision_version"))
        for row in ARMY:
            writer.writerow(("candidate_match", row[4], "accepted", row[9], REVIEWER, "army-page179-close-v1"))
