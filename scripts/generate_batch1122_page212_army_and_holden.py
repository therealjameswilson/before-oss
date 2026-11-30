"""Replay 12 protected Army comparisons and a sourced Holden review."""

import csv
import json

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1061_bundle import sources as official
from scripts.generate_batch1064_opening_bundle import A, ROOT, source
from scripts.generate_batch1114_page204_opening import C, DATE
from scripts.generate_batch1115_page205_army import EXACT, OBSERVATION

P = "b1122-p212-army-holden-"
VERSION = P + "v1"
REVIEWER = "Before OSS page 212 service and government-assignment reviewer"
OUTPUT = ROOT / "research/evidence-page212-army-and-holden_batch-1122_2026-11-29.json"
DECISIONS = ROOT / "research/army_review_decisions_2026-11-29_batch1122_page212.csv"
HOLDEN = "c148cb33-28e8-5a02-913f-059f7f17459c"

# Printed row, immutable profile, public name, staged candidate, Army entry
# date, code, physical codebook page, label. Nonpublic values are never output.
ROWS = """3|60f8034b-603e-5aee-8382-db0b35c936a8|James C. Hoke|57f02bd3-0df5-546c-bde8-ea9e31b9daf4|1942-03-04|134|171|Shipping or receiving clerk
9|2634a92a-48b8-5f4f-a3e3-a65a6423ef96|Robert G. Holborow|5529b5cf-b18b-598f-9273-7961cae5192e|1943-04-26|266|172|Police officer or detective in public service
15|bab1a96f-115c-5424-b370-a2b046f69fc2|William R. Holcomb|4be7a8d6-2a89-58e3-98c0-e5eff73439bd|1943-06-25|992||Student (institution not named)
16|f3d55bab-cc0c-5357-bda9-41211db2922d|Arthur F. Holden|ac7b7c18-616a-592e-bc39-2ee8066b27cc|1943-03-16|992||
22|6505376f-b171-5012-b616-7a59310b0d3d|Barney E. Holder|36878c6f-c606-5a62-be81-55fde63ba6ab|1943-01-11|525|174|Skilled carpenter
23|71188979-f995-583a-a7d7-bf1f3dff431c|Davis C. Holder|f44844f4-9a4f-5a98-aa05-4c000d491ce4|1944-04-15|064|171|Surveyor
24|54a8fc30-5f81-5206-bffe-f0b79e08d78f|Edwin E. Holder|3ae715fa-1b3a-56a9-8e46-42aa289aed54|1945-11-06|590||
26|714f59d5-b960-5a11-9c14-abe4bbfeb194|Jean B. Holl|b7ef2497-005d-52b1-b60c-69053fd60ed3|1942-11-02|226|172|Cook, except private-family work
31|30b699f7-403f-5e40-b7bb-a90ae94074df|Edwin L. Holland|6ad934ae-8345-563d-ac6d-ecc347ed98aa|1943-06-01|525|174|Skilled carpenter
33|80a6c648-0ae2-5199-859f-004f57e9c12a|George W. Holland Jr.|eab93520-e98b-591a-b295-f2cdfdef0e73|1943-08-28|227|172|Waiter or waitress, except private-family work
39|615ab204-0c40-56fd-bbe9-e9b6190c5d1c|Sam Holland|d5d1a775-04f0-5863-8165-4b4ac7310d37|1942-12-01|138||
40|fa35d0f3-abcf-5de7-8497-0901849c8838|Tearance L. Holland|3478bbb8-462f-55c4-ae4d-5cfc7d948c95|1943-02-25|737||"""

HOLDS = {
    16: ("The protected comparison reads Francis A. Holden, while the printed line is Arthur F. Holden. "
         "Adjacent line 17 independently indexes Francis A. Holden without a protected field. "
         "Neither a transposition nor a shared identity is established; the entries remain separate."),
    24: ("Name and protected field agree, but the Army entry is from November 1945, after OSS dissolution. "
         "The entry is an identity clue only and does not date earlier civilian work; category 590 is not assigned."),
    39: ("The protected comparator names Samuel B. Holland, not Sam Holland without a middle initial. "
         "Neither the nickname expansion nor the added middle initial is independently corroborated. "
         "Other Army Sam Holland records do not bridge the difference."),
    40: ("The printed name is Tearance L. Holland, whereas the Army comparator has Terrance L. Holland. "
         "No independent source proves that spelling bridge. No Army occupation or corrected index name is assigned."),
}
EDU = ("The June 1943 entry postdates the May 1943 instruction assigning code 992 to student records. "
       "This is a dated student observation without a named institution or an individualized OSS date.")
GREN_IDENTITY = (
    "A 1947 trade notice names Grenville R. Holden with both OPA and OSS in Washington. "
    "The contemporary newspaper independently names Grenville R. Holden in an OPA role; "
    "the roster reprinted in the Congressional Record gives the distinctive expanded name Grenville Ross Holden."
)
GREN_OPM = ("A roster covering 1940–41 names Holden as chief of the Aluminum and Magnesium Section. "
            "A separate historical study identifies him as the agency's aluminum consultant in 1941. "
            "The evidence dates an appointment observation, not an exact term or move into OSS.")
GREN_OPA = ("A newspaper dated February 19, 1942 describes Holden as special assistant to OPA Administrator "
            "Leon Henderson. It does not date his hiring, departure, or move to OSS. A 1947 report names both "
            "wartime agencies and gives a separate postwar position, not pre-OSS private employment.")

MATERIALS = (
    ("congress", "https://www.congress.gov/78/crecb/1943/09/20/GPO-CRECB-1943-pt6-6.pdf",
     "Congressional Record, House, September 20, 1943", "United States Congress", "Congress.gov",
     "1943-09-20", "Exhibit B, roster item for Grenville Ross Holden; printed positions date to 1940–41", A),
    ("foard", "https://newspapers.swco.ttu.edu/server/api/core/bitstreams/e8fff05d-25b9-4995-b9bb-14ed1a9e1426/content",
     "The Foard County News, February 19, 1942", None, "Southwest Collection, Texas Tech University Libraries",
     "1942-02-19", "West Texas Chamber of Commerce report about farm-vehicle tire quotas", C),
    ("heinl", "https://www.worldradiohistory.com/Archive-Heinl-Letter/40s/HEINL-REPORT-1947-10.pdf",
     "Heinl Radio News Service, October 1, 1947", "Heinl Radio News Service", "World Radio History",
     "1947-10-01", "Notice on Holden's election to the Electronic Tubes board; names previous OPA and OSS work", C),
    ("opm-study", "https://3015391970.clvaw-cdnwnd.com/de19756191d762fa6a60b97cfa511f0c/200000201-aa7bdaa7c1/From%20Warfare%20to%20Welfare-5.pdf?ph=3015391970",
     "From Warfare to Welfare: Business-Government Relations in the Aluminium Industry",
     "Mats Ingulstad (chapter); Hans Otto Frøland and Mats Ingulstad (editors)", "Akademika Publishing",
     "2012", "U.S. aluminium chapter, discussion of the 1941 Truman Committee hearings", C),
    ("96th", "https://worldwartwoveterans.org/wp-content/uploads/2020/12/96-medals-sm.pdf",
     "96th Infantry Division honors and awards", None, "World War Two Veterans digitization",
     None, "Company L entry names First Sergeant William L. Holborow, not Robert G.", C),
)


def build():
    sources = [dict(s, key=P+k, access_date=DATE) for s, k in
               zip(official(), ("index", "army", "tech", "codes"), strict=True)]
    sources[0].update(archival_identifier="RG 226, Entry A1-224, Boxes 341–342",
                      locator="Printed p. 212; protected values omitted")
    sources[1]["locator"] = "ASNEF.FIN.DAT; date and coded civilian information for p. 212 comparators"
    sources[3]["locator"] = "Physical pp. 171–174; civilian categories and skill-level key"
    sources.extend(dict(source(P+k, url, title, author, repo, date, locator, quality), access_date=DATE)
                   for k,url,title,author,repo,date,locator,quality in MATERIALS)
    people, attempts, affiliations, claims, decisions = [], [], [], [], []

    def ref(key, loc=None, supports=False):
        return dict(source_key=P+key, support_type="supports" if supports else "context_only",
                    locator_override=loc)

    def attempt(row, pid, name, source_count, note, action, refs, rejected=0):
        attempts.append(dict(key=P+f"attempt-{row}", person_id=pid, source_adapter="manual_primary_source_review",
                             query_text=f'Printed p. 212/{row}: "{name}"; reviewed {refs}.',
                             query_variant_type="page212_bounded_archival_review", attempt_number=1,
                             started_at=DATE+"T23:52:30-05:00", completed_at=DATE+"T23:57:00-05:00",
                             outcome="source_reviewed", sources_reviewed=source_count,
                             candidate_sources_rejected=rejected, rejection_reasons=note if rejected else None,
                             next_action=action, research_notes=note, research_agent_version=VERSION))

    for line in ROWS.splitlines():
        row, pid, name, candidate, day, code, page, role = line.split("|")
        row = int(row)
        box = 341 if row < 29 else 342
        conflict = row in (16,39,40)
        student = row == 15
        ident = "ambiguous" if conflict else "high_confidence"
        note = HOLDS.get(row, EDU if student else OBSERVATION)
        if row == 9:
            note += (" The 96th Division honors list gives First Sergeant William L. Holborow; "
                     "that differently named listing is not used to assign this sergeant to that division.")
        status = ("needs_identity_review" if conflict else "needs_temporal_review" if student
                  else "occupation_only_found" if role else "requires_archival_review")
        action = {
            9: "Find earlier police department and verify unit before connecting Army grade to the OSS index.",
            16: "Compare both Holden jackets and the original service card before resolving the name discrepancy.",
            24: "Look for independent evidence dated before the original OSS assignment.",
            39: "Confirm whether the indexed name expands to Samuel B. in an independently dated record.",
            40: "Check the original signature and service record before accepting a spelling variant.",
        }.get(row, "Identify the dated first OSS appointment and earlier employer or institution from original records.")
        action = f"Review Box {box}. {action}"
        people.append(dict(person_id=pid, identity_status=ident, identity_evidence=note if conflict else EXACT,
                           research_status=status, manual_review_required=True,
                           archival_review_priority="high" if conflict or not role else "medium", next_action=action))
        refs = [ref("index", f"p. 212/{row}, Box {box}"), ref("army", f"Entry of {day}; protected values omitted", not conflict),
                ref("tech", "Physical p. 65; TM 12-305 §11(b)(3)" if student else None, student)]
        if page:
            refs.append(ref("codes", f"Physical p. {page}, category {code}; p. 173 skill-level key where applicable", True))
        if row == 9:
            refs.append(ref("96th"))
        attempt(row,pid,name,len(refs),note,action,"index, Army comparator and coding guidance"+("; 96th Division list" if row == 9 else ""),
                rejected=int(row == 9))
        decisions.append((candidate, "conflicting" if conflict else "accepted", note))
        if not role:
            continue
        key = P+f"affiliation-{row}"
        affiliations.append(dict(key=key, person_id=pid, role_title=role, occupation=None if student else role,
                                 relationship_type="student" if student else "unknown",
                                 start_date=day, end_date=day, date_precision="One dated Army-entry observation only",
                                 pre_oss_temporal_basis="temporal_relation_uncertain", identity_confidence=ident,
                                 claim_confidence="high", publication_status="publish_qualified",
                                 source_quality=A, research_notes=note))
        claims.append(dict(key=P+f"claim-{row}", affiliation_key=key, person_id=pid,
                           claim_type="other_pre_oss_affiliation" if student else "occupation",
                           claim_text=f"The Army entry dated {day} records the civilian category: {role}.",
                           evidence_paraphrase=note, identity_match_assessment=EXACT, temporal_assessment=EDU if student else OBSERVATION,
                           source_quality=A, claim_confidence="high", publication_status="publish_qualified", match_notes=EXACT,
                           sources=refs))

    organizations = [
        dict(key=P+"opm", organization_id="68d72760-88d8-5d06-a8b2-598b571bb6a8",
             canonical_name="U.S. Office of Production Management", historical_name="Office of Production Management",
             aliases=["OPM"], organization_type="federal wartime agency", sector="federal_government",
             city="Washington", state_or_region="District of Columbia", country="United States", active_dates="1941–1942",
             normalization_notes="Reuses the existing historical agency. It was superseded by the War Production Board in January 1942."),
        dict(key=P+"opa", organization_id="22df26e9-7191-58a7-a228-6a6cc8dfa4f1",
             canonical_name="Office of Price Administration", historical_name="Office of Price Administration",
             aliases=["OPA"], organization_type="federal wartime agency", sector="federal_government",
             city="Washington", state_or_region="District of Columbia", country="United States", active_dates="1941-1947",
             normalization_notes="Existing canonical organization reused. Government service is not converted into private employment."),
    ]
    action = "Review Box 341 for exact OPA dates and the first OSS appointment; do not infer a direct transfer or use postwar work as an earlier employer."
    people.append(dict(person_id=HOLDEN, identity_status="high_confidence", identity_evidence=GREN_IDENTITY,
                       name_variants=["Grenville R. Holden","Grenville Ross Holden"],
                       research_status="needs_temporal_review", manual_review_required=True,
                       archival_review_priority="medium", next_action=action))
    attempt(19,HOLDEN,"Grenville Holden / Grenville R. Holden / Grenville Ross Holden",5,
            GREN_OPM+" "+GREN_OPA,action,"index, Congressional Record, Texas newspaper, trade notice and OPM hearing study",1)
    for key, title, label, day, precision, note, supports, quality in (
        ("opm", "Chief of the Aluminum and Magnesium Section", "Office of Production Management", "1941",
         "1941 appointment observation; tenure not given", GREN_OPM, ("congress","opm-study"), A),
        ("opa", "Special assistant to the administrator", "Office of Price Administration", "1942-02-19",
         "Dated newspaper observation only; tenure not given", GREN_OPA, ("foard",), C),
    ):
        aid = P+f"holden-{key}"
        affiliations.append(dict(key=aid, person_id=HOLDEN, organization_key=P+key, organization_name_as_found=label,
                                 role_title=title, relationship_type="government_assignment", start_date=day, end_date=day,
                                 date_precision=precision, city="Washington", state_or_region="District of Columbia", country="United States",
                                 pre_oss_temporal_basis="documented_prewar", identity_confidence="high_confidence",
                                 claim_confidence="high", publication_status="published", source_quality=quality, research_notes=note))
        claims.append(dict(key=aid+"-claim", affiliation_key=aid, person_id=HOLDEN,
                           claim_type="other_pre_oss_affiliation", claim_text=f"Grenville Holden served at the {label} as {title.lower()}.",
                           evidence_paraphrase=note, identity_match_assessment=GREN_IDENTITY, temporal_assessment=note,
                           source_quality=quality, claim_confidence="high", publication_status="published",
                           match_notes=GREN_IDENTITY, sources=[ref(k,supports=True) for k in supports]+[ref("index"),ref("heinl")]))
    return dict(bundle_version=VERSION, reviewer=REVIEWER, sources=sources, organizations=organizations,
                person_updates=people, affiliations=affiliations, claims=claims, research_attempts=attempts), decisions


if __name__ == "__main__":
    bundle, decisions = build()
    EvidenceBundle.model_validate(bundle)
    OUTPUT.write_text(json.dumps(bundle,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    with DECISIONS.open("w",encoding="utf-8",newline="") as stream:
        writer=csv.writer(stream,lineterminator="\n")
        writer.writerow(("target_type","target_id","decision","rationale","reviewer","decision_version"))
        writer.writerows(("candidate_match",cid,decision,reason,REVIEWER,VERSION) for cid,decision,reason in decisions)
