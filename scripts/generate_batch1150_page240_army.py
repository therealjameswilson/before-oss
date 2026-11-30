"""Reviewed Army comparison and Kanazawa's documented Amache-to-Army sequence."""
import argparse
import csv
import json
import sqlite3
from contextlib import closing
from pathlib import Path

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1061_bundle import sources as official
from scripts.generate_batch1064_opening_bundle import A, B, ROOT, source
from scripts.generate_batch1138_page228_army import C, DATE

P = "b1150-p240-army-"
OUT = ROOT / "research/evidence-page240-army_batch-1150_2026-11-30.json"
DECISIONS = ROOT / "research/army_review_decisions_2026-11-30_batch1150_page240.csv"
H, T, I, X = "high_confidence", "needs_temporal_review", "needs_identity_review", "conflicting_sources"

# A negative comparison is not a completed case. The 11 number searches
# without hits remain in the ordinary page-research queue.
CASES = (
    (1, 389, "cb806273-9b90-5ee3-b8dc-2665303da215", "fa4d8e75-df64-54e9-9bc8-7ce708f11878", "probable", I,
     "William Kammerer and William L. Kammerer; apprenticeship, period directories and service",
     "The matching protected field reaches William L. Kammerer, but the OSS version has no initial. The Army file contains 14 entries with the same first and last names. Keep the February 1943 apprentice category as a lead, not evidence for a particular William or firm.",
     "Compare the signed middle name, original field and pre-service work declaration.", ()),
    (4, 389, "736a5374-c154-53ca-9197-c786f533de1b", "75de1d2a-08c5-57c9-8637-98bb451695a3", H, T,
     "Demetrios G. Kamvouris; Army, Greek Battalion, original OSS roster and merchant service",
     "One Army entry agrees with the distinctive full indexed name, middle initial and nonshared protected field. A separate OSS Group VI roster gives the same initialized name. The 1943 occupation excludes the U.S. Navy; neither ship, employer nor Coast Guard service is identified.",
     "Check the personnel jacket, merchant crew agreements and induction-to-OSS duty orders for exact dates and a named workplace.", ("greek",)),
    (7, 389, "5a88351f-9946-5f54-8871-961cd4ea3a61", "681bfa98-ccc5-5870-b1eb-c2755daea3b3", H, T,
     "Damianos P. Kanatas, Damianos Kanatas; period occupations, service and Greek name discovery",
     "The unique Army entry agrees with the uncommon first name, surname, P. initial and exact nonshared field. The civilian code covers janitors and sextons without choosing either or naming an employer. Similar Damianos and Kanatas name hits do not establish an earlier position or an OSS unit.",
     "Check the work declaration and signed intake for employer and timing, without assuming a church, school or service unit.", ()),
    (8, 389, "b63c6ffb-5921-5203-9dd8-b04136372272", "c8ff9379-600e-5e3d-8309-5c77bf869739", H, T,
     "James E. Kanazawa, James Einobe Kanazawa; Army, MIS Language School, Amache and wartime newspapers",
     "The OSS index and Army entry agree on exact name, initial and nonshared protected field. The language-school registry independently expands E. to Einobe and agrees on the protected field. Contemporary Amache reporting identifies the same December Camp Savage route. The Army category does not establish a named civilian employer.",
     "Check the original OSS posting order and any pre-incarceration work declaration in Box 389. Seek Amache appointment or compensation files separately; block representation is not proof of payroll employment.",
     ("registry", "pioneer", "citizen")),
    (11, 389, "8535dd48-e131-558d-a28a-5a5120fcd1e5", "778cd17a-3eb8-5923-a2a5-90d0e86c80a6", H, T,
     "Julian Kane; Army, wartime student and regional directories",
     "Only one Army entry agrees on first and last name, and its exact nonshared field matches the index. The November 1942 student code does not identify a school. Later same-name theater or professional material does not connect a named institution to this filing.",
     "Find the school, the civilian work declaration and the date of first OSS duty in the Box 389 record.", ()),
    (12, 389, "5e38ec6b-bad0-5bd1-a2c7-3cacebd8c773", "2f51befc-861b-58e3-8a7b-d034c8569560", H, T,
     "Charles N. Kanes; Army, January Athens roster, wartime OSS filing and civilian payroll capacities",
     "The Army entry is the sole match to the initialized name and agrees with the nonshared field. The January OSS table and April memorandum independently identify Charles N. Kanes. His later OSS radio duty is not his March 1943 civilian payroll/timekeeping category and the two dated Army and OSS grades are not conflated.",
     "Identify the civilian employer and trace orders from Army entry to OSS. Retain the original index grade as printed.", ("athens", "kanes")),
    (13, 389, "8a1b4ca9-21bb-558b-b694-1bb387800945", "bea89a8d-ec35-5078-b553-813ef4e2dca7", "conflicting", X,
     "Hans M. Kang and Han M. Kang as separately recorded; Army and OSS, Korean name variants",
     "The protected field reaches Han M. Kang while the printed OSS index says Hans M. Kang. The added letter is not a mere spacing difference. Neither spelling is adopted as the other's alias, and no evidence links the candidate's student category or a relative to the indexed person.",
     "Compare the signed spelling and service field in Box 389 and a dated personnel document before resolving the candidate.", ()),
    (14, 389, "62278b7e-c9f9-5afa-bd69-846ffa44904b", "737e620a-f299-5c41-a2c4-b9ce08cb2e11", H, T,
     "James C. Kang; Army, wartime student record, and education discovery",
     "The only Army entry matching the initialized name agrees on the exact nonshared field. Its November 1942 code records student status, not a named school. Other Kang entries and uninitialed names do not demonstrate a family relationship or shared work.",
     "Check the original school and civilian employment declaration and subsequent orders in Box 389.", ()),
    (18, 389, "0ca4ab5e-b040-509e-9773-7fc8a6b38827", "df8df9d7-6b2a-5bc9-9e49-1d38ba536ae8", H, T,
     "Rufus D. Kannon, Rufus Kannon; service and student/education discovery",
     "The Army entry agrees on the only compatible initialized name and exact nonshared field. The June 1943 code describes student status, not a school or occupation. Later names without the initial and wartime identity evidence do not supply that school.",
     "Locate the school and original intake date through the Box 389 duty and employment forms.", ()),
    (23, 390, "340a8537-45e2-5ea5-afe7-e1d763961590", "c7153b20-b9f5-575b-adaa-6b1c75abbea1", H, T,
     "George E. Kanter, George Kanter; Army and early manufacturing occupation",
     "The Army file has a different-middle-initial George Kanter but just one E. entry. That E. entry agrees with the exact nonshared protected field. Its manufacturing foreman code does not name a factory or product.",
     "Compare the signed employment declaration and original worksite, then date the OSS transfer.", ()),
    (24, 390, "de2a9f86-d217-5d6d-adfb-2d9af6244592", "e572324f-5bbc-59ff-b0bc-83138051aab5", H, T,
     "Richard T. Kanter, Richard Kanter; prior official source attempts; Army and period automobile works",
     "Of three Richard Kanter Army records, the T. entry alone matches the initialized name and exact nonshared field. Occupational code 9-02 is the residual automobile manufacturing category, not an aircraft category or a named employer. The Henry Ford photo shows Robert Kanter, not Richard T. Kanter.",
     "Check Box 390 and wartime production employment declarations. Do not attribute Ford, an auto trade specialty or an OSS transfer date.", ("henryford",)),
    (29, 390, "3d73d481-dffb-508e-b7b4-af1cd2c91fa9", "a72513ca-6722-5672-898d-2e7483b79278", H, T,
     "Stephen J. Kapitan; Army and period drafting and employer discovery",
     "The only J. entry agrees on the exact nonshared field and is distinct from another middle initial. The dated category describes drafting without identifying a firm or a drafting specialty; Kapitan names without the J. corroboration remain separate.",
     "Inspect the pre-service work statement for the employer and drafting specialty and date the first OSS posting.", ()),
    (33, 390, "44adc4ec-e5c0-5f50-8a30-81212568c295", "be87070b-994e-5ae2-adcf-6972befa5c0d", "probable", I,
     "Hyman Kaplan, H. Kaplan; Army comparison, 1918 government printing and 1946 city directory leads",
     "The exact field matches one Army Hyman Kaplan, but the bulk file includes 20 entries with that first and last name. A World War I clerk and a postwar directory candidate do not independently identify the OSS person. The sales category remains a lead only.",
     "Check the signed name, date or geographical identifiers and pre-service work declaration in Box 390.", ("war18",)),
    (35, 390, "0be40a08-4b92-5782-82ee-1147dfb34412", "92cf18e3-0907-5346-8c5a-d82c1cec91ac", "conflicting", X,
     "Jacob Kaplan without a middle initial, separately indexed Jacob J. Kaplan; Army and wartime archive discovery",
     "The matching protected field reaches a substantively different name, William P. Callahan. The Army file has 25 Jacob Kaplan name entries independent of that field. Do not silently alter the printed row, infer an alias, copy the separate Jacob J. filing or assign an occupation.",
     "Read the original Box 390 intake against both Kaplan filings and check whether the field is a transcription error or belongs to a different person.", ()),
    (40, 390, "5138a625-ea84-5304-95ad-769fa982463a", "1b928337-cc8c-5e8b-89aa-8b3708035ebb", H, "occupation_only_found",
     "Percy Kaplan; Army, Decision Magazine correspondence and prewar purchasing employment",
     "One Army entry agrees on the exact nonshared field and first and last names. It records Private in March 1942; the printed Staff Sergeant grade is not an entry grade. Yale's undated correspondence item does not establish the identity, chronology or employment by the magazine.",
     "Seek the employer in Box 390 and compare the original Yale correspondence against other signed wartime evidence before assigning the magazine lead.", ("yale",)),
)
OBSERVATIONS = {
    4: ("1943-04-16", "748", 174, "Sailor or deckhand, except U.S. Navy"),
    7: ("1942-11-24", "284", 172, "Janitor or sexton"),
    8: ("1942-12-12", "097", 171, "Manager or official, not elsewhere classified"),
    11: ("1942-11-28", "992", 304, "Student"),
    12: ("1943-03-02", "126", 171, "Paymaster, payroll clerk, or timekeeper"),
    14: ("1942-11-18", "992", 304, "Student"),
    18: ("1943-06-11", "992", 304, "Student"),
    23: ("1942-12-03", "591", 175, "Manufacturing foreman"),
    24: ("1942-08-07", "902", 174, "Automobile manufacturing occupation, not elsewhere classified"),
    29: ("1942-11-30", "048", 171, "Draftsman"),
    40: ("1942-03-02", "091", 171, "Purchasing agent or buyer, not elsewhere classified"),
}


def build():
    def src(tag, *args, **extra):
        return dict(source(P + tag, *args), **extra)

    idx, army, tech, codes = official()
    docs = [
        dict(idx, key=P+"index", stable_url=idx["stable_url"].split("#")[0]+"#page=240",
             locator="Printed p. 240; rows cited individually", archival_identifier="RG 226, Entry A1-224, Boxes 389–391"),
        dict(army, key=P+"army", locator="Pinned ASNEF.FIN.DAT; exact fields and compatible names compared separately; identifiers withheld"),
        dict(tech, key=P+"tech", locator="PDF images 44–46; entry date, grade and civilian occupation fields"),
        dict(codes, key=P+"codes", locator="PDF images 171–175; see also image 304 for Student code 9-92, TM 12-310, Change 11"),
        src("greek", "https://www.elia.org.gr/userfiles/pdf_archieve/1944%209-1544%20Date%20Estimated%2C%20OSS%20Missions%2C%20SOE%2C%20Train%20Sabotage%2C%20Katerini%2C%20Tsirmulas%2C%20226-99-45-5%20%28Admin%29.pdf",
            "Group VI personnel roster", "Office of Strategic Services", "NARA RG 226, digitized by ELIA", "1944",
            "Group VI named personnel list, Demetrios G. Kamvouris; folder date estimated by host", A,
            archival_identifier="RG 226, Entry 99, Box 45, Folder 5"),
        src("athens", "https://www.elia.org.gr/userfiles/pdf_archieve/1945%201-1845%20OSS%20Base%2C%20OSS%20Agents%2C%20%5B7%20pgs%5D%20226-211%20WN22856%20%28Admin%29.pdf#page=3",
            "SI personnel in Greece as of 1 January 1945", "Office of Strategic Services", "NARA RG 226, digitized by ELIA",
            "1945-01-01", "PDF image 3; Charles N. Kanes; later OSS grade only", A, archival_identifier="RG 226, Entry 211, WN 22856"),
        src("kanes", "https://www.elia.org.gr/userfiles/pdf_archieve/1945%204-1645%20Peloponnesus%2C%20Kalamata%2C%20Meligalas%2C%20OSS%20Missions%2C%20Helot%2C%20Gibson%2C%20Fatseas%2C%20%5B7%20pgs%5D%20226-190-Folder%2062%20%28Admin%29.pdf#page=1",
            "OSS memorandum forwarding the report of Sgt. Charles N. Kanes", "Lewis Leary, Office of Strategic Services",
            "NARA RG 226, digitized by ELIA", "1945-04-16", "PDF image 1; reports OSS wartime role, not prior civilian work", A,
            archival_identifier="RG 226, Entry 190, Folder 62"),
        src("registry", "https://java-us.org/wp-content/uploads/2023/09/8.pdf",
            "Military Intelligence Service registry, merged alphabetical edition", None, "Japanese American Veterans Association",
            None, "Row 3235, James Einobe Kanazawa; Sav42-12 entry; personal field not reproduced", B),
        src("pioneer", "https://tile.loc.gov/storage-services/service/sgp/sgpbatches/batch_dlc_clarendon_ver01/data/sn83025522/00237288713/1945022101/0463.pdf",
            "Food for Thought: reprint of 'Selfish? We're Thankful'", "Hanai Imai (1942 editorial); Roy Yoshida (1945 column)",
            "Granada Pioneer, Library of Congress digitization", "1945-02-21",
            "Printed p. 2, column reprinting the Dec. 16, 1942 editorial; scan 0463", C, archival_identifier="LCCN sn83025522"),
        src("citizen", "https://pacificcitizen.org/wp-content/uploads/archives-menu/Vol.015_%2331_Dec_31_1942.pdf",
            "In Parting", None, "Pacific Citizen", "1942-12-31", "Vol. 15 no. 31; Amache block representation and departure for Camp Savage", C),
        src("yale", "https://ead-pdfs.library.yale.edu/3036.pdf", "Decision Magazine papers", "Manuscripts and Archives",
            "Yale University Library", None, "MS 176, box 1 folder 6, microfilm reel 1U, undated Percy Kaplan entry; lead only", B),
        src("war18", "https://www.govinfo.gov/content/pkg/SERIALSET-07584_00_00-082-1655-0000/pdf/SERIALSET-07584_00_00-082-1655-0000.pdf",
            "Deferred classification, War Department", "War Department", "U.S. Congressional Serial Set, GPO",
            "1918", "Printed p. 31; earlier Hyman Kaplan is not attributed to OSS person", A),
        src("henryford", "https://www.thehenryford.org/collections/explore/artifact/68725",
            "Ford Service Department Men Confront UAW Organizers during the Battle of the Overpass",
            "James E. (Scotty) Kilpatrick", "The Henry Ford", "1937-05-26",
            "THF94846; Robert Kanter is identified; rejected as a source for Richard T. Kanter", B),
    ]
    orgs = [
        dict(key=P+"amache", organization_id="341e8dba-dc32-572b-bee0-86aad239f8cd", canonical_name="Granada Relocation Center (Amache)",
             historical_name="Granada Relocation Center", aliases=["Amache"], organization_type="federal wartime incarceration center",
             sector="federal_government", city="Granada", state_or_region="Colorado", country="United States", active_dates="1942-1945",
             normalization_notes="Amache was a War Relocation Authority incarceration site, not an employer by virtue of a person's detention. The Granada Pioneer was the camp newspaper, not an alias for the site. A documented representative role is distinct from confinement and does not by itself establish pay."),
        dict(key=P+"misls", organization_id="939e34d7-609e-50bb-b0b4-c967399c81a1",
             canonical_name="Military Intelligence Service Language School", historical_name="Military Intelligence Service Language School",
             aliases=["MIS Language School","MISLS","Camp Savage language school"], organization_type="United States Army military language school",
             sector="military", city="Savage", state_or_region="Minnesota", country="United States",
             active_dates="1942-1946 under the reviewed wartime registry",
             normalization_notes="Camp Savage class notations distinguish June and December 1942 and are retained separately from later Fort Snelling classes and operational assignments. A class notation is not independently proof of a graduation date."),
    ]
    people, attempts, decisions, aff, claims = [], [], [], [], []
    for row, box, pid, cid, identity, status, query, note, next_step, extra in CASES:
        action = f"Box {box}. {next_step}"
        updated = dict(person_id=pid, identity_status=identity, identity_evidence=note, research_status=status,
                       next_action=action, manual_review_required=True, archival_review_priority="medium" if identity==H else "high")
        if row == 8:
            updated["name_variants"] = ["James E. Kanazawa", "James Einobe Kanazawa"]
        people.append(updated)
        attempts.append(dict(key=P+f"attempt-{row}", person_id=pid, source_adapter="manual_primary_source_review",
                             attempt_number=15 if row==24 else 1, started_at=DATE+"T10:31:00-05:00", completed_at=DATE+"T10:37:00-05:00",
                             query_text=f"Printed p. 240/{row}, Box {box}: {query}. Number-free exact/compatible Army comparison.",
                             query_variant_type="date_name_census_and_exact_identity_field", outcome="source_reviewed",
                             sources_reviewed=4+len(extra), research_notes=note, rejection_reasons=note, next_action=action,
                             research_agent_version=P+"v1"))
        decisions.append((cid, {H:"accepted","probable":"probable","conflicting":"conflicting"}[identity], note))
        if row not in OBSERVATIONS:
            continue
        date, code, page, role = OBSERVATIONS[row]
        student = code == "992"
        early = date < "1942-06-13"
        conf, visibility = ("high","published") if early else ("medium","publish_qualified")
        timing = ({4: "The April 1943 Army entry precedes the later OSS roster; neither establishes his first OSS assignment.",
                   8: "This is the civilian field in the December Army entry, not a payroll record. The contemporary newspaper proves block representation, but the two sources do not equate the broad code with that role.",
                   12: "The March 1943 entry precedes the separately documented January 1945 OSS service, not necessarily the first posting date.",
                   40: "The March 1942 observation predates formal OSS creation."}.get(
                       row, "OSS was already in existence on the date of this Army observation. The individual OSS start date has not been established."))
        key = P+f"observation-{row}"
        aff.append(dict(key=key, person_id=pid, role_title=role, occupation=None if student else role,
                        relationship_type="student" if student else "unknown", end_date=date,
                        date_precision="Dated Army-entry observation; not a start date or duration",
                        pre_oss_temporal_basis="documented_prewar" if early else "temporal_relation_uncertain",
                        identity_confidence=H, claim_confidence=conf, source_quality=A, publication_status=visibility,
                        research_notes=timing))
        stmt = f"The Army entry dated {date} records {'student status' if student else 'the civilian category: '+role}."
        claims.append(dict(key=key+"-claim", person_id=pid, affiliation_key=key,
                           claim_type="other_pre_oss_affiliation" if student else "occupation", claim_text=stmt, evidence_paraphrase=stmt,
                           identity_match_assessment=note, match_notes=note, temporal_assessment=timing, claim_confidence=conf,
                           source_quality=A, publication_status=visibility,
                           sources=[dict(source_key=P+"index", support_type="context_only", locator_override=f"Printed p. 240/{row}, Box {box}"),
                                    dict(source_key=P+"army", locator_override=f"Exact record dated {date}; private field withheld"),
                                    dict(source_key=P+"tech", support_type="context_only"),
                                    dict(source_key=P+"codes", locator_override=f"PDF image {page}; civilian category {code}"),
                                    *[dict(source_key=P+s, support_type="context_only") for s in extra]]))

    kan = CASES[3]
    for tag, kind, role, start, end, place, region, timing, stmt, support in (
        ("amache", "professional_affiliation", "Block representative during incarceration", None, "1942-12", "Granada", "Colorado",
         "The newspaper describes him in that role before he left Amache for Camp Savage in December 1942. It does not establish his start date or a salary and does not treat detention as voluntary affiliation. His individual OSS entry date has not been established.",
         "While incarcerated at Amache, James E. Kanazawa was a block representative before he left for Army language training in December 1942.",
         ("citizen", "pioneer")),
        ("misls", "military_assignment", "Army language trainee at Camp Savage", "1942-12", None, "Savage", "Minnesota",
         "Contemporary coverage gives the destination and the registry gives the December 1942 class marker. Neither supplies a graduation or transfer date, so this is not marked as his immediate pre-OSS posting.",
         "Kanazawa enlisted in the Army in December 1942 and left Amache for the Military Intelligence Service Language School at Camp Savage.",
         ("registry", "army", "citizen", "pioneer")),
    ):
        key = P+tag
        aff.append(dict(key=key, person_id=kan[2], organization_key=key,
                        organization_name_as_found="Block 11G, Amache" if tag=="amache" else "Camp Savage",
                        role_title=role, relationship_type=kind, start_date=start, end_date=end, city=place, state_or_region=region,
                        country="United States", date_precision="Month of reported departure and Army entry",
                        pre_oss_temporal_basis="strongly_date_bounded", identity_confidence=H, claim_confidence="high",
                        source_quality=C if tag=="amache" else B, publication_status="published", research_notes=timing))
        claims.append(dict(key=key+"-claim", person_id=kan[2], affiliation_key=key, claim_type="other_pre_oss_affiliation",
                           claim_text=stmt, evidence_paraphrase=stmt, identity_match_assessment=kan[7], match_notes=kan[7],
                           temporal_assessment=timing, source_quality=C if tag=="amache" else B, claim_confidence="high",
                           publication_status="published", sources=[dict(source_key=P+s) for s in support]))

    return dict(bundle_version=P+"v1", reviewer="Before OSS archival reviewer", sources=[dict(s, access_date=DATE) for s in docs],
                organizations=orgs, affiliations=aff, claims=claims, person_updates=people, research_attempts=attempts), decisions


def validate_candidate_targets(db, cases=CASES):
    for row, box, pid, cid, *_ in cases:
        found = db.execute("""
            SELECT r.source_row_number, r.box_number, l.person_id
            FROM source_records r JOIN person_source_links l USING(source_record_id)
            JOIN candidate_matches c USING(person_id)
            WHERE r.source_page=240 AND c.candidate_match_id=? AND c.candidate_label LIKE 'Army bulk%'
            """, (cid,)).fetchall()
        if [(row, box, pid)] != [(r, int(b), p) for r, b, p in found]:
            raise ValueError(f"Army candidate target does not match printed page 240 row {row}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--database", type=Path, required=True, help="Private SQLite checkpoint with Army candidate matches")
    args = parser.parse_args()
    with closing(sqlite3.connect(args.database.resolve().as_uri()+"?mode=ro", uri=True)) as db:
        validate_candidate_targets(db)
    bundle, decisions = build()
    EvidenceBundle.model_validate(bundle)
    OUT.write_text(json.dumps(bundle, ensure_ascii=False, indent=2)+"\n", encoding="utf-8")
    with DECISIONS.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.writer(handle, lineterminator="\n")
        writer.writerow(("target_type","target_id","decision","rationale","reviewer","decision_version"))
        for cid, decision, note in decisions:
            writer.writerow(("candidate_match",cid,decision,note,bundle["reviewer"],bundle["bundle_version"]))
