"""Reproduce source-reviewed opening cases for printed index page 178."""
import csv
import json

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1061_bundle import sources as official_sources
from scripts.generate_batch1064_opening_bundle import A, B, ROOT, source
from scripts.generate_batch1078_gilboy_bundle import C
from scripts.generate_batch1087_opening_bundle import DATE, MATCH

P = "b1088-p178-opening-"
REVIEWER = "Before OSS page 178 opening reviewer"
OUTPUT = ROOT / "research/evidence-page178-graninger-grant-gravdal-opening_batch-1088_2026-11-29.json"
DECISIONS = ROOT / "research/army_review_decisions_2026-11-29_batch1088_opening.csv"
GRANINGER = "48bff616-2f73-59e9-9f06-fb5ac3e32980"
GRAVDAL = "ae7e1408-9747-5af4-8286-65269948372c"
LAWSON = "13ef6972-e78c-5d39-9be6-0321ca2f6c7c"
GRANINGER_MATCH = (
    "The distinctive name and middle initial agree with State Magazine's OSS veteran, and the contemporary obituary and OSS Society "
    "notice give his full name. The protected field independently matches his Army entry; it is not reproduced."
)
GRAVDAL_MATCH = (
    "The distinctive indexed name and nonshared protected field match the Army entry. The contemporary OSS Awards and Decorations Board "
    "lists him in Unit Rype, corroborated by the documented unit roster. No naval occupation is inferred from the Norwegian register lead."
)
LAWSON_MATCH = (
    "The distinctive hyphenated surname and given name match the War Office's Auxiliary Territorial Service commission and the officer "
    "working with OSS staff in Ruth Keble's SOE recollection. The British index note corroborates the national service context; the "
    "ATS commissioning grade is not the rank shown in the separate OSS index."
)

ARMY = (
    (3, GRANINGER, "Fernleigh R. Graninger", 287, "381c595e-eaa9-5ccd-8ca8-876a602ab298", "1944-09-01", "044", 171,
     "commercial artist", "Army's later broad occupational category is not a specific employer or a substitute for the documented WPA job."),
    (7, "c6c385ca-719b-5061-84a3-e971f10f4cc1", "George H. Grant", 287, "9275888f-455a-5a39-9d2b-700e319aabde", "1942-12-03", "992", 304,
     "student", "The common name requires the nonshared protected match. The entry names no school and does not authorize linking an uncorroborated military or university namesake."),
    (8, "97dd8de9-9f99-5378-8ea8-1f901d3357bb", "Hamilton L. Grant", 287, "01403209-357f-527c-a35b-fb2bee7bc555", "1943-01-14", "992", 304,
     "student", "The Army category does not identify an institution, a curriculum or a particular educational program."),
    (12, "1028a523-b35d-5f0b-a3e5-82ecc623b8f6", "Merlyn A. Grant", 287, "ea56ace0-978f-5bd3-b10d-6f1d7d6cad63", "1943-05-24", "992", 304,
     "student", "The student entry does not name a school. Do not substitute Merlyn E. or other people with the same unusual given name."),
    (14, "b930c67f-d27e-5d5d-a8e8-5ff58772dc0a", "Robert L. Grant", 287, "8c999302-7c4d-5867-800c-0621fd3c15b0", "1943-01-02", "131", 171,
     "express messenger or railway mail clerk", "The record supplies neither a specific carrier nor an employer. The protected comparison is not a common-name merge."),
    (18, "d4daba8c-345e-52b1-9980-51c5dc152f53", "Gus W. Grantham", 288, "8d4e27e1-e6ff-573a-8beb-cbc6a1efdff2", "1942-08-20", "306", 172,
     "general farmer", "The code names no farm and does not distinguish an owner, tenant, paid worker, or other relationship."),
    (25, GRAVDAL, "Asmund Gravdal", 288, "aeff77ba-aa01-534f-aa3b-536955e06609", "1942-09-09", "770", 174,
     "fireman, excluding process firemen", "The code does not establish an industry, vessel, or employer; no modern Norwegian namesake is used."),
    (36, "a636bb62-9b63-5959-aa7a-4beba17d24d5", "Bernell W. Gray", 288, "c1335a12-0d86-5b04-aac2-e6f4bd1ba2e9", "1942-08-25", "105", 171,
     "general office clerk", "The entry names no organization. Do not attach an uncorroborated W-initial or Bernell variant listing."),
    (38, "4e0a09ee-a363-51b3-af14-b3adcd946aa0", "Cornelius L. Gray", 288, "1ff9050e-7953-577c-889a-35dfbff963fa", "1942-12-09", "992", 304,
     "student", "The Army entry names no institution. The indexed grade does not identify his education or precise OSS attachment date."),
    (39, "6406b568-2e9f-50e9-8121-c96a4efe45a5", "Donald L. Gray", 288, "2b41799e-f711-5f59-b9d6-3c19c6b52ea6", "1943-01-19", "992", 304,
     "student", "Do not substitute the biography of a Donald Gray without a concordant protected field or independently matching wartime identifiers."),
)


def build_bundle():
    sources = [dict(item, key=P + slug, access_date=DATE) for item, slug in
               zip(official_sources(), ("index", "army", "tech", "code"), strict=True)]
    sources[0].update(archival_identifier="RG 226, Entry A1-224, Boxes 287–288", locator="Printed PDF p. 178",
                      rights_notes="Protected fields are withheld.")
    sources[1].update(locator="ASNEF.FIN.DAT; compared privately against indexed protected fields")
    sources[3].update(locator="Code No. 30, physical PDF pp. 171–174 and 304",
                      rights_notes="Army occupational grouping gives no employer or dated career interval.")
    sources += [dict(source(P + slug, *metadata), access_date=DATE) for slug, *metadata in (
        ("state", "https://2009-2017.state.gov/documents/organization/141056.pdf",
         "Obituaries: Fernleigh R. Graninger", "United States Department of State", "State Magazine", "2010-05",
         "Printed p. 44; confirms wartime OSS service and 1946 (post-OSS) State appointment", B),
        ("post", "https://www.washingtonpost.com/archive/local/2009/12/31/obituaries/77ec7825-47db-4d16-afe8-f151d0f09919/",
         "Obituaries: Fernleigh Rocksworth Graninger", None, "The Washington Post", "2009-12-30",
         "Graninger entry; McKinley Tech, 1930s WPA draftsman, later wartime OSS", C),
        ("society", "https://www.ossreborn.com/files/OSS_Sum10_Final.pdf",
         "In Memoriam: Fernleigh Rocksworth Graninger", None, "The OSS Society Journal", "2010",
         "Summer 2010, after printed p. 68; reproduces the same WPA description, not an independent earlier job source", B),
        ("awards", "https://www.archives.gov/files/research/jfk/releases/104-10165-10120.pdf",
         "OSS Awards and Decorations Board: SO Branch", "Office of Strategic Services", "National Archives and Records Administration", None,
         "Agency release 104-10165-10120; SO Branch-3, Bronze Star continuation, T/5 Asmund Gravdal", A),
        ("rype", "https://ossog.info/norway/norso_01.html", "Norwegian Operational Group: Operation Rype", "Art Frizzell",
         "Office of Strategic Services Operational Groups", None, "Roster lists T/5 Asmund Gravdal; narrative based on identified NARA reports", C),
        ("gazette", "https://www.thegazette.co.uk/London/issue/36053/supplement/2727/data.pdf",
         "War Office: Auxiliary Territorial Service commissions", "War Office", "The London Gazette", "1943-06-15",
         "Supplement 36053, p. 2727, Women's Forces; Lady Virginia Grant Lawson", A),
        ("keble", "https://secret-ww2.net/content/uploads/2024/05/Ruth-Kebles-War-SOE-external.pdf", "Captain Ruth Keble’s War",
         "Ruth Keble; with family editorial notes", "Secret WW2", None, "Section 3, Creating the War Room for F Section; the ATS team", C),
    )]
    orgs = [
        dict(key="wpa", organization_id="86c97558-d99b-52e9-808b-5ed74a87536a", canonical_name="Works Progress Administration",
             historical_name="Works Progress Administration (WPA)", aliases=["WPA"], organization_type="federal relief and public works agency",
             sector="federal_government", country="United States", active_dates="1935-1943",
             normalization_notes="Existing historical federal-agency record reused."),
        dict(key="army", organization_id="0c4e35ec-7297-5e38-a871-3742b6eac546", canonical_name="United States Army",
             historical_name="United States Army", aliases=["U.S. Army"], organization_type="military service",
             sector="military", country="United States",
             normalization_notes="Army service is modeled as a military assignment, never as civilian employment."),
        dict(key="ats", canonical_name="Auxiliary Territorial Service", historical_name="Auxiliary Territorial Service",
             aliases=["ATS"], organization_type="British Army women's service", sector="military", country="United Kingdom",
             normalization_notes="The ATS is modeled as military service. Its personnel could serve in SOE without ceasing to hold an ATS commission."),
    ]
    affiliations, claims, updates, attempts = [], [], [], []

    def ref(k, locator=None, *, context=False):
        return dict(source_key=P + k, locator_override=locator, support_type="context_only" if context else "supports")

    def record(row, pid, name, box, status, match, note, query, count, action=None, variants=None):
        action = action or f"Compare Box {box} with the original service and earlier appointment, school or employment files."
        updates.append(dict(person_id=pid, identity_status="high_confidence", identity_evidence=match, research_status=status,
                            manual_review_required=status == "needs_temporal_review", archival_review_priority="high",
                            next_action=action, name_variants=variants))
        attempts.append(dict(key=P + f"review-{row}", person_id=pid, source_adapter="manual_primary_source_review",
                             query_text=f'Index p. 178/{row}: "{name}" with OSS and earlier work; {query}.',
                             query_variant_type="named_archival_and_prior_employment_review",
                             started_at=DATE + "T06:50:30-05:00", completed_at=DATE + "T06:56:00-05:00",
                             outcome="source_reviewed", sources_reviewed=count, research_notes=note,
                             next_action=action, attempt_number=1, research_agent_version="before-oss-b1088-page178-opening-v1"))

    def add(key, pid, org, as_found, role, kind, precision, sentence, evidence, match, timing, refs, *, date=None,
            confidence="medium", quality=A, basis="temporal_relation_uncertain"):
        common = dict(key=P + key, person_id=pid, source_quality=quality, claim_confidence=confidence,
                      publication_status="published" if confidence == "high" else "publish_qualified")
        affiliations.append(dict(common, identity_confidence="high_confidence", organization_key=org,
                                 organization_name_as_found=as_found, role_title=role, occupation=role if not org else None,
                                 relationship_type=kind, employer_name_status="named" if kind == "employment" else None,
                                 start_date=date, end_date=date if not org else None, date_precision=precision,
                                 pre_oss_temporal_basis=basis, research_notes=timing))
        claims.append(dict(common, affiliation_key=common["key"], claim_type="other_pre_oss_affiliation" if kind != "unknown" else "occupation",
                           claim_text=sentence, evidence_paraphrase=evidence, identity_match_assessment=match,
                           match_notes=match, temporal_assessment=timing, sources=refs))

    for row, pid, name, box, _cid, date, code, page, role, note in ARMY:
        match = GRANINGER_MATCH if row == 3 else GRAVDAL_MATCH if row == 25 else MATCH
        add(f"army-{row}", pid, None, None, role, "student" if role == "student" else "unknown",
            "Army-entry observation only", f"The {date} Army entry records the civilian category: {role}.",
            f"Army occupation group {code}. {note}", match,
            "The date belongs to the Army record, not the activity or any OSS recruitment order.",
            [ref("army", f"Army entry {date}; protected field withheld"),
             ref("code", f"Physical PDF p. {page}, category {code}"), ref("tech", context=True),
             ref("index", f"Printed PDF p. 178 row {row}, Box {box}", context=True)], date=date)
        if row not in (3, 25):
            record(row, pid, name, box, "occupation_only_found", match, note,
                   f"Army date and codebook correspondence, name variants, and independent records for {role}", 4)

    add("wpa", GRANINGER, "wpa", "Works Progress Administration", "statistical draftsman", "employment",
        "1930s according to the obituary; no appointment or departure day supplied",
        "Fernleigh Graninger worked as a statistical draftsman for the Works Progress Administration in the 1930s.",
        "The Washington Post obituary explicitly reports the employer and position, and the OSS Society reproduces the same account. "
        "State Magazine independently confirms the OSS identity; its State Department appointment was after the war.",
        GRANINGER_MATCH, "This is earlier civilian federal employment, not a proven direct transfer or the last civilian job.",
        [ref("post"), ref("society", context=True), ref("state", context=True),
         ref("index", "Printed PDF p. 178 row 3, Box 287", context=True)],
        confidence="high", quality=C, basis="documented_prewar")
    record(3, GRANINGER, "Fernleigh R. Graninger", 287, "documented_prewar_employer_found", GRANINGER_MATCH,
           "WPA statistical draftsman is the named earlier job. The dated Army category is a separate observation and later State employment is outside scope.",
           "Fernleigh Rocksworth Graninger, WPA, State Magazine, OSS Society and Army categories", 7,
           "Compare Box 287 and WPA appointment or transfer records to establish the end date and any intervening post.",
           ["Fernleigh Rocksworth Graninger", "Fernleigh R. “Red” Graninger"])
    add("army-service", GRAVDAL, "army", "Army", "Army service", "military_assignment",
        "Documented Army entry on September 9, 1942; first OSS orders not examined",
        "Asmund Gravdal entered the U.S. Army in September 1942, before his documented 1945 participation in the OSS's Unit Rype.",
        "The Army file records a September 1942 entry. The OSS board record and the unit roster document his wartime Rype assignment.",
        GRAVDAL_MATCH, "The records establish the two dated points but not his exact previous unit or transfer to OSS.",
        [ref("army", "Army entry September 9, 1942; protected field withheld"), ref("awards"), ref("rype"),
         ref("index", "Printed PDF p. 178 row 25, Box 288", context=True)], date="1942-09-09", confidence="high")
    record(25, GRAVDAL, "Asmund Gravdal", 288, "needs_temporal_review", GRAVDAL_MATCH,
           "The Army branch and early occupational category are documented. The Norwegian war-sailor catalogue could not be inspected and no ship or previous unit is assigned.",
           "Asmund and Aasmund Gravdal, U.S. Army, OSS award opinions and Rype roster",
           6, "Compare Box 288, the U.S. Army assignment history and the original Norwegian maritime register before naming a ship, employer or immediate unit.")
    add("ats", LAWSON, "ats", "Auxiliary Territorial Service", "commissioned ATS officer", "military_assignment",
        "Commission notice published June 15, 1943; start of OSS-related work unknown",
        "Virginia Grant-Lawson held a British Auxiliary Territorial Service commission during the war and served on an SOE War Room team alongside OSS officers.",
        "The War Office notice lists her commission. Keble remembers her as one of the ATS officers who came to the team from other intelligence work.",
        LAWSON_MATCH, "Working alongside OSS is not evidence of an OSS appointment or a direct transfer. The start dates of the other intelligence duty and joint work remain open.",
        [ref("gazette"), ref("keble"), ref("index", "Printed PDF p. 178 row 19, Box 288", context=True)])
    record(19, LAWSON, "Virginia Grant-Lawson", 288, "needs_temporal_review", LAWSON_MATCH,
           "ATS commission and joint War Room work verified as wartime affiliations; a prior unit, civilian employer, and OSS appointment date are not established.",
           "Lady Virginia Grant Lawson, London Gazette women officers, Ruth Keble and SOE War Room", 3,
           "Compare Box 288 and the British War Office commission and posting files to establish whether the ATS assignment was earlier or concurrent.",
           ["Lady Virginia Grant Lawson"])
    return dict(bundle_version="batch-1088-page178-opening-v1", reviewer=REVIEWER, sources=sources,
                organizations=orgs, affiliations=affiliations, claims=claims, person_updates=updates, research_attempts=attempts)


if __name__ == "__main__":
    bundle = build_bundle()
    EvidenceBundle.model_validate(bundle)
    OUTPUT.write_text(json.dumps(bundle, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    with DECISIONS.open("w", encoding="utf-8", newline="") as stream:
        writer = csv.writer(stream, lineterminator="\n")
        writer.writerow(("target_type", "target_id", "decision", "rationale", "reviewer", "decision_version"))
        for row in ARMY:
            writer.writerow(("candidate_match", row[4], "accepted",
                             GRANINGER_MATCH if row[0] == 3 else GRAVDAL_MATCH if row[0] == 25 else MATCH,
                             REVIEWER, "army-page178-opening-v1"))
