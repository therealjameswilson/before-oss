"""Reproduce the first reviewed page 177 evidence and private identity decisions."""
import csv
import json

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1061_bundle import sources as official_sources
from scripts.generate_batch1064_opening_bundle import A, B, ROOT, organization, source

DATE = "2026-11-29"
P = "b1087-p177-opening-"
REVIEWER = "Before OSS page 177 opening reviewer"
OUTPUT = ROOT / "research/evidence-page177-goulet-grace-opening_batch-1087_2026-11-29.json"
DECISIONS = ROOT / "research/army_review_decisions_2026-11-29_batch1087_opening.csv"
GRACE = "53deb535-5eda-545c-88fc-de4988750960"
GRACE_MATCH = (
    "The index's Virginia Grace filing matches the short and full names used in the American School archives, "
    "where the institutional bio establishes both the 1944 OSS Greek Affairs assignment and the State Department "
    "pathway. Sara A. Immerwahr's account and the Agora's historical records corroborate the identity and chronology. "
    "The independent OSS personnel file should be checked for exact orders and transfer dates."
)
MATCH = "A nonshared protected field and the indexed name agree with the Army entry; the full field is withheld."
GO_M = "A nonshared protected field, name and F initial agree. The Army entry has an additional J initial, not expanded or substituted for the printed name."
ARMY = (
    (2, "15a6a54a-7bb7-503d-8df4-2becd5eeaa3f", "George F. Goulet", 285, "729f1912-e8ca-5ce0-8dad-4fdcafc14011",
     "1944-01-14", "736", 174, "chauffeur or bus, taxi, truck or tractor driver", GO_M,
     "No specific vehicle, firm or assignment is named. Shorter-name service leads were not sufficient to corroborate civilian work."),
    (3, "c7ca841d-3767-5b70-be17-fe1bc8d1e6db", "Jacques Gourevitch", 285, "901d7efa-23f7-51d3-895e-a978d88f2c51",
     "1943-12-13", "452", 173, "industrial chemical production", MATCH,
     "The category does not identify a plant, product, professional specialty or industrial employer; do not transfer any Gourevitch family member's career."),
    (8, "7f97ec02-e15a-55ec-a01b-608796e49d5b", "Anthony Governale", 285, "93816275-1541-5588-b22d-bdbb326e7a53",
     "1942-03-02", "999", None, None, MATCH,
     "Code 999 is undifferentiated and cannot establish civilian work. The DPAA's listing for Nicholas J. Governale is a different given name, not corroboration."),
    (13, "1c7c3f92-6b99-56f3-9c84-3507d977557b", "Harry A. Grace", 286, "ccd4d579-bf30-5431-be27-47de892a87bc",
     "1942-11-04", "992", 304, "student", MATCH,
     "The Army category does not name a school. The Harry I. Grace Navy loss record has a different middle initial and is not assigned."),
    (18, "75778646-0833-540d-8abc-4c7f1d58fdb5", "Robert F. Graf", 286, "adfcc452-edac-552c-a817-aca60c10caae",
     "1945-12-13", "283", None, None, MATCH,
     "The Army entry is dated after the wartime OSS was dissolved and is accepted for identity only; do not back-project the occupation code."),
    (36, "a59317eb-2de1-5993-a586-9b34046cc915", "Carl D. Gramlich", 287, "d2b1f7cc-28f0-5106-a80a-48f9391803c2",
     "1945-04-11", "001", 170, "accountant or auditor", MATCH,
     "The category does not name a firm or establish either specific title. The April 1945 observation does not prove the category preceded his OSS service."),
    (37, "1605c5b2-80c2-5066-acc9-ff6accd6832c", "Christ N. Grammas", 287, "cdefd60b-0a75-5f46-babe-e8ca04cce8ca",
     "1942-10-26", "405", 173, "confectionery production", MATCH,
     "The category identifies no confectioner, manufacturer, shop, or specific duties. Keep the given name Christ; do not change it to Chris or Christopher."),
)


def build_bundle():
    sources = [dict(item, key=P + slug, access_date=DATE) for item, slug in
               zip(official_sources(), ("index", "army", "tech", "code"), strict=True)]
    sources[0].update(archival_identifier="RG 226, Entry A1-224, Boxes 285–287", locator="Printed PDF p. 177",
                      rights_notes="Protected identifiers are not reproduced.")
    sources[1].update(locator="ASNEF.FIN.DAT; checked against protected fields in private")
    sources[3].update(locator="Code No. 30 and amended student category, physical PDF pp. 170–174 and 304",
                      rights_notes="Army occupation categories are observations, not named employers or transfer orders.")
    sources += [dict(source(P + k, *args), access_date=DATE) for k, *args in (
        ("brown2", "https://webhelper.brown.edu/joukowsky/Breaking_Ground/bios/Grace_Virginia.pdf#page=2",
         "Biography of Virginia Grace", "Sara A. Immerwahr", "Breaking Ground: Women in Old World Archaeology, Brown University",
         None, "PDF pp. 2–3; museum work, teaching and arrival at the Agora", B),
        ("brown6", "https://webhelper.brown.edu/joukowsky/Breaking_Ground/bios/Grace_Virginia.pdf#page=6",
         "Biography of Virginia Grace", "Sara A. Immerwahr", "Breaking Ground: Women in Old World Archaeology, Brown University",
         None, "PDF p. 6; Foreign Service, loan to an unnamed contractor, and 1944 OSS service", B),
        ("room", "https://www.ascsa.edu.gr/news/newsDetails/virginia-grace-room",
         "Virginia Grace Honored in New Student Center", "Mark L. Lawall; includes a tribute by Carolyn G. Koehler",
         "American School of Classical Studies at Athens", "2020", "Life narrative; departure from Athens and State Department/OSS chronology", B),
        ("archive", "https://www.ascsa.edu.gr/archives/virginia-grace-finding-aid/",
         "Virginia Grace Papers", "Tania Panagou", "American School of Classical Studies at Athens", "2007",
         "Biographical note; 1932 Agora fellowship, wartime State Department and OSS work", B),
        ("gold", "https://www.ascsa.edu.gr/uploads/media/Newsletter_Spring_1990.pdf#page=1",
         "AIA Gold Medal Awarded to Virginia Grace", "Carolyn G. Koehler and Philippa Matheson",
         "American School of Classical Studies at Athens Newsletter", "1990",
         "Spring 1990, no. 25, pp. 1 and 3; Metropolitan Museum and Brearley roles", B),
        ("agora", "https://www.ascsa.edu.gr/uploads/media/WomenInTheAthenianAgora.pdf",
         "Women in the Athenian Agora", "Susan I. Rotroff and Robert D. Lamberton",
         "American School of Classical Studies at Athens", "2006", "Printed pp. 46, 49–50; photograph and account of the Agora records staff", B),
    )]
    orgs = [
        organization("met", "The Metropolitan Museum of Art", "art museum", "arts_and_culture", city="New York", state_or_region="New York"),
        organization("brearley", "The Brearley School", "school", city="New York", state_or_region="New York"),
        dict(key="school", organization_id="29abce5d-fe96-5ed8-beb4-93560d4604cb", canonical_name="American School of Classical Studies at Athens",
             historical_name="American School of Classical Studies", aliases=["American School of Classical Studies in Greece"],
             organization_type="archaeological research and educational institution", sector="academia_and_research", city="Athens",
             country="Greece", normalization_notes="Existing canonical organization reused; attendance and excavation participation are not labeled employment."),
        dict(key="state", organization_id="4d2fbb5f-218d-5445-b7b3-4c2fd22f0286", canonical_name="United States Department of State",
             historical_name="Department of State", aliases=["U.S. Department of State"], organization_type="federal executive department",
             sector="federal_government", city="Washington", state_or_region="District of Columbia", country="United States",
             normalization_notes="Government assignments remain distinct from private employment."),
    ]
    affs, claims, updates, attempts = [], [], [], []

    def ref(slug, locator=None, *, context=False):
        return dict(source_key=P + slug, locator_override=locator, support_type="context_only" if context else "supports")

    def record(row, pid, name, box, status, identity, match, note, query, count, action=None, variants=None):
        action = action or f"Compare Box {box} with separately dated employment and OSS assignment records."
        updates.append(dict(person_id=pid, identity_status=identity, identity_evidence=match, research_status=status,
                            manual_review_required=status in ("needs_identity_review", "needs_temporal_review"),
                            archival_review_priority="high", next_action=action, name_variants=variants))
        attempts.append(dict(key=P + f"review-{row}", person_id=pid, source_adapter="manual_primary_source_review",
                             query_text=f'Index p. 177/{row}: "{name}" with WWII OSS and prior occupation; {query}.',
                             query_variant_type="named_period_and_archival_employment_review", started_at=DATE + "T06:33:40-05:00",
                             completed_at=DATE + "T06:38:30-05:00", outcome="source_reviewed", sources_reviewed=count,
                             research_notes=note, next_action=action, attempt_number=1, research_agent_version="before-oss-b1087-page177-opening-v1"))

    for row, pid, name, box, _cid, date, code, page, role, match, note in ARMY:
        if role:
            key = P + f"army-{row}"
            student = role == "student"
            timing = "The Army-entry date is an observation, not a date range for employment or education or evidence of the immediate OSS predecessor."
            common = dict(key=key, person_id=pid, source_quality=A, claim_confidence="medium", publication_status="publish_qualified")
            affs.append(dict(common, identity_confidence="high_confidence", relationship_type="student" if student else "unknown",
                             role_title=role, occupation=role, start_date=date, end_date=date, date_precision="Army-entry observation only",
                             pre_oss_temporal_basis="temporal_relation_uncertain", research_notes=timing))
            claims.append(dict(common, affiliation_key=key, claim_type="other_pre_oss_affiliation" if student else "occupation",
                               claim_text=f"The {date} Army entry records the civilian category: {role}.",
                               evidence_paraphrase=f"Army occupation group {code}. {note}", identity_match_assessment=match,
                               temporal_assessment=timing, match_notes=match, sources=[
                                   ref("army", f"Army entry {date}; protected field withheld"),
                                   ref("code", f"Physical PDF p. {page}, category {code}"), ref("tech", context=True),
                                   ref("index", f"Printed PDF p. 177 row {row}, Box {box}", context=True)]))
        status = "occupation_only_found" if role else "requires_archival_review" if row == 8 else "needs_temporal_review"
        record(row, pid, name, box, status, "high_confidence", match, note,
               f"official Army and codebook comparison; name variants, {'service and period work' if not role else role}", 4 if role else 3)

    def grace_claim(slug, organization_key, as_found, role, relation, precision, wording, evidence, timing, refs, *, confidence="high", city=None, country=None):
        common = dict(key=P + slug, person_id=GRACE, source_quality=B, claim_confidence=confidence,
                      publication_status="published" if confidence == "high" else "publish_qualified")
        affs.append(dict(common, identity_confidence="high_confidence", organization_key=organization_key, organization_name_as_found=as_found,
                         role_title=role, relationship_type=relation, employer_name_status="named" if relation == "employment" else None,
                         city=city, country=country, date_precision=precision, pre_oss_temporal_basis="documented_prewar", research_notes=timing))
        claims.append(dict(common, affiliation_key=common["key"], claim_type="other_pre_oss_affiliation", claim_text=wording,
                           evidence_paraphrase=evidence, identity_match_assessment=GRACE_MATCH, match_notes=GRACE_MATCH,
                           temporal_assessment=timing, sources=[*refs, ref("index", "Printed PDF p. 177 row 15, Box 286", context=True)]))

    grace_claim("met", "met", "Metropolitan Museum of Art", "Prints and Drawings staff", "employment",
                "Briefly after the 1922 graduation and before the documented 1923 trip",
                "Virginia Grace worked briefly in Prints and Drawings at the Metropolitan Museum of Art.",
                "The award profile and Immerwahr's biography both name the department and museum; no formal job title is given.",
                "Earlier civilian employment, many years before the wartime government and OSS roles.", [ref("gold"), ref("brown2")],
                city="New York", country="United States")
    grace_claim("brearley", "brearley", "Brearley", "mathematics teacher", "employment",
                "One semester in the 1920s; precise semester unknown",
                "Virginia Grace taught mathematics at the Brearley School before returning to graduate study.",
                "Immerwahr gives a semester; the American School's award profile independently describes her hiring and subject.",
                "This is a documented teaching position, separate from her own earlier attendance and not the immediate predecessor to service.",
                [ref("gold"), ref("brown2")], city="New York", country="United States")
    grace_claim("agora-role", "school", "Agora Excavations", "Agora Fellow and records staff member", "professional_affiliation",
                "Joined in 1932; documented before the 1940 departure from Athens",
                "Virginia Grace joined the Agora Excavations as a fellow and worked on the records staff.",
                "The archives and the Agora publication document the fellowship and cataloguing work; they do not establish a salaried contract.",
                "The 1932 entry is prior to OSS service. The departure date does not mean that the long-lived affiliation ended.",
                [ref("archive"), ref("agora"), ref("brown2")], city="Athens", country="Greece")
    grace_claim("state-role", "state", "State Department", "Foreign Service clerk", "government_assignment",
                "World War II, before the documented 1944 OSS assignment",
                "Virginia Grace worked as a U.S. State Department Foreign Service clerk before her 1944 OSS assignment.",
                "Immerwahr records the clerkship first in Cairo. The American School tribute also describes State Department work in Ankara and Cairo.",
                "This is an earlier government assignment. The sources do not establish a direct State Department-to-OSS transfer or exact order dates.",
                [ref("room"), ref("brown6"), ref("archive")])
    grace_claim("eritrea", None, None, "temporary assignment to unnamed War Department contractor", "government_assignment",
                "Reported after transfer to Asmara and before 1944 OSS service; exact interval unknown",
                "One biographical account reports that Virginia Grace was lent to an unnamed War Department contractor in Asmara.",
                "Immerwahr's account, informed by conversations with Grace, places the loan before the January 1944 OSS assignment. The separate tribute corroborates the evacuation to Eritrea, not the loan.",
                "Keep the contractor unnamed and do not assert a direct transfer or a private employer. An appointment or loan document is needed.",
                [ref("brown6"), ref("room", context=True)], confidence="medium", city="Asmara", country="Eritrea")
    record(15, GRACE, "Virginia Grace", 286, "documented_prewar_employer_found", "high_confidence", GRACE_MATCH,
           "Earlier museum and school jobs, fellowship, and State Department service established. One account reports an interim loan to a contractor; no employer, final civilian role or immediate predecessor assigned on that basis.",
           "Virginia Randolph Grace; Agora excavation archives, award profile, Brown biography, and wartime State Department chronology", 7,
           "Compare Box 286 and Virginia Grace Papers wartime correspondence with original government and contractor assignment records.",
           ["Virginia Randolph Grace", "Virginia R. Grace"])
    record(4, "851387f3-b852-5651-a2d9-5adcebdd5162", "Naomi S. Gourevitch", 285, "needs_identity_review", "unresolved",
           "A matching full-name candidate lacks an independent link to the indexed person.",
           "The FDR Library's War Refugee Board finding aid names Naomi Slutzky Gourevitch. It is a name index, not an appointment or payroll record. "
           "Physical PDF p. 39: https://www.fdrlibrary.org/documents/356632/390886/findingaid_warrefugeeboard.pdf/1262ee25-a36c-4bd9-a6ed-093b2dc82157#page=39",
           "Naomi Gourevitch, Naomi Slutzky Gourevitch, War Refugee Board finding aid and period civilian work", 2,
           "Compare Box 285 and the FDR Library's War Refugee Board correspondence before assigning the full name or a job.")
    record(29, "d2dbcd94-b007-5b40-9e96-6e1c755d4022", "Philip L. Graham", 286, "needs_identity_review", "unresolved",
           "The publisher's full name and Army career are documented, but no independent evidence connects those records to this index filing.",
           "The Library of Congress finding aid describes Philip L. Graham's Lend-Lease and Army papers (https://findingaids.loc.gov/repositories/19/archival_objects/2943965); "
           "GWU and the Congressional Record support his military history. No credible OSS crosswalk was found. The Washington Post role is postwar.",
           "Philip Leslie Graham, Supreme Court clerkship, Lend-Lease, Army Air Forces and OSS cross-reference", 4,
           "Inspect Box 286 and compare wartime military and Lend-Lease files in the Graham family papers before assigning those positions.")
    return dict(bundle_version="batch-1087-page177-opening-v1", reviewer=REVIEWER, sources=sources, organizations=orgs,
                affiliations=affs, claims=claims, person_updates=updates, research_attempts=attempts)


if __name__ == "__main__":
    bundle = build_bundle()
    EvidenceBundle.model_validate(bundle)
    OUTPUT.write_text(json.dumps(bundle, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    with DECISIONS.open("w", encoding="utf-8", newline="") as stream:
        writer = csv.writer(stream, lineterminator="\n")
        writer.writerow(("target_type", "target_id", "decision", "rationale", "reviewer", "decision_version"))
        for row in ARMY:
            writer.writerow(("candidate_match", row[4], "accepted", row[10], REVIEWER, "army-page177-opening-v1"))
