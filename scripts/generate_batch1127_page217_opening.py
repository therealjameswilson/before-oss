"""Cite the page 217 opening and verify the Hoshide linkage before replay."""

import argparse
import csv
import json
import sqlite3
from pathlib import Path

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1061_bundle import sources as official
from scripts.generate_batch1064_opening_bundle import A, B, ROOT, source
from scripts.generate_batch1117_page207_hoshide import PERSON as HOSHIDE, build as prior

DATE = "2026-11-30"
P = "b1127-p217-opening-"
VERSION = P + "v1"
REVIEWER = "Before OSS page 217 opening reviewer"
OUTPUT = ROOT / "research/evidence-page217-opening_batch-1127_2026-11-30.json"
DECISIONS = ROOT / "research/review_decisions_2026-11-30_batch1127_page217_opening.csv"
VARIANT = "a8085c7a-7238-53e9-b86a-418542206445"
HOSTLER = "37e20e40-9e54-5959-a620-c7adf930279d"
ARMY = ("8ec68f5d-1097-5b2b-8a42-7d036eaf67db", "8c9cada9-4fd6-5cc1-925d-d4688b177743")
LINK = ("The two index rows bear the same protected service identifier and link to the same Army enlistment record. "
        "The Army's Hoshide, Hideo agrees with the Box 350 filing, the editor's name in wartime mastheads, and his "
        "first-person OSS account. The Box 332 filing reverses the name order and prints Hoshicle; both rows are preserved.")
HOSHIDE_NEXT = ("Compare the Box 332 and Box 350 personnel files for the OSS recruitment, appointment and reporting dates. "
                "Check the camp newspapers' records for terms of appointment before classifying any as an employer.")
HOSTLER_ID = ("The Box 350 entry uses the same distinctive full name and middle initial as a wartime OSS record that's "
              "preserved in the CIA Reading Room. The Air Force Aid Society and SDSU biographies give the Army Air Forces "
              "service and OSS career of the same officer.")
HOSTLER_NEXT = "Check Box 350 for the formal transfer order and the unit, if any, immediately below branch level."


def verify_link(db):
    with sqlite3.connect(db.resolve().as_uri() + "?mode=ro&immutable=1", uri=True) as conn:
        identifiers = conn.execute("""SELECT serial_number_normalized FROM source_records
          WHERE (source_page=207 AND source_row_number=2) OR (source_page=217 AND source_row_number=6)""").fetchall()
        if len(identifiers) != 2 or not identifiers[0][0] or identifiers[0] != identifiers[1]:
            raise ValueError("The two index records do not share a protected identifier.")
        if conn.execute("SELECT count(*) FROM source_records WHERE serial_number_normalized=?",
                        identifiers[0]).fetchone()[0] != 2:
            raise ValueError("Other index rows share the protected identifier; reassess the merge.")
        candidates = conn.execute("""SELECT person_id, json_extract(evidence_json,'$.army_name'),
          json_extract(evidence_json,'$.bulk_record_ordinal'), json_extract(evidence_json,'$.private_identifier_agreement')
          FROM candidate_matches WHERE candidate_match_id IN (?,?)""", ARMY).fetchall()
        if (len(candidates) != 2 or {record[0] for record in candidates} != {HOSHIDE, VARIANT}
            or candidates[0][1:] != candidates[1][1:] or candidates[0][1] != "HOSHIDE HIDEO"
            or not candidates[0][2] or candidates[0][3] != 1):
            raise ValueError("The same Army record did not substantiate both index rows.")


def build():
    old = prior()
    older = old["bundle_version"].removesuffix("v1")
    index, *_ = official()
    src = [dict(index, key=P+"index", access_date=DATE, archival_identifier="RG 226, Entry A1-224, Box 350",
                locator="Printed p. 217/6 and /9; protected identifiers omitted")]
    materials = (
        ("interview", "https://ddr.densho.org/interviews/ddr-densho-1000-184-1/",
         "Hideo Hoshide Interview I", "Hideo Hoshide, interviewed by Tom Ikeda", "Densho Digital Repository", "2006-01",
         "Interview navigation, segments 20–21, 41–44, 49–52 and 55–56", B),
        ("tulean", "https://ddr.densho.org/media/ddr-densho-1000/ddr-densho-1000-184-44-transcript-55875221a9.htm",
         "Hideo Hoshide Interview I, segment 44", "Hideo Hoshide, interviewed by Tom Ikeda", "Densho Digital Repository", "2006-01",
         "Densho Visual History Collection, ddr-densho-1000-184-44; Hoshide's account of his sports editorship", B),
        ("pinedale", "https://ddr.densho.org/media/ddr-densho-1000/ddr-densho-1000-184-41-transcript-31855d67cc.htm",
         "Hideo Hoshide Interview I, segment 41", "Hideo Hoshide, interviewed by Tom Ikeda", "Densho Digital Repository", "2006-01",
         "Densho Visual History Collection, ddr-densho-1000-184-41; his account of starting work on the camp newspaper", B),
        ("hostler-aid", "https://afas.org/wp-content/uploads/2017/08/HOS-HOSTLERBIO.pdf",
         "General Henry H. Arnold Honor Society: Ambassador Charles W. Hostler", "Air Force Aid Society", "Air Force Aid Society", None,
         "p. 1, opening paragraph; rank, branch and November 1943 recruitment stated together", B),
        ("hostler-sdsu", "https://business.sdsu.edu/centers-institutes/hostler/charles-hostler",
         "About Charles W. Hostler", "Fowler College of Business", "San Diego State University", None,
         "Biographical opening; January 1942 graduation, initial Army Air Force commission and OSS service", B),
        ("hostler-oss", "https://www.cia.gov/readingroom/docs/BISHOP%2C%20ROBERT%20%20%20VOL.%202_0008.pdf",
         "Robert Bishop papers, volume 2: OSS investigative records", "Office of Strategic Services", "CIA FOIA Electronic Reading Room", "1945",
         "Witness and interview materials in the 1945 inquiry, listing Charles W. Hostler as an OSS and Air Corps officer", A),
    )
    src.extend(dict(source(P+k,u,t,a,r,d,l,q), access_date=DATE) for k,u,t,a,r,d,l,q in materials)
    people = [
        dict(person_id=HOSHIDE, identity_status="high_confidence", identity_evidence=LINK,
             name_variants=["Hideo Hoshide", "Hoshicle Hideo"], research_status="documented_prewar_employer_found",
             manual_review_required=True, archival_review_priority="high", next_action=HOSHIDE_NEXT),
        dict(person_id=HOSTLER, identity_status="high_confidence", identity_evidence=HOSTLER_ID,
             research_status="completed", personnel_category="commissioned_army_officer", commissioned_officer=True,
             manual_review_required=False, archival_review_priority="low", next_action=HOSTLER_NEXT),
    ]
    attempts = [
        dict(key=P+"duplicate-review", person_id=HOSHIDE, source_adapter="manual_primary_source_review",
             query_text="Printed p. 217/6 and p. 207/2: Hideo Hoshide and Hoshicle Hideo; OSS; official Army records; Courier and camp newspapers; Densho oral history.",
             query_variant_type="verified_cross_page_identity", attempt_number=2,
             started_at=DATE+"T01:28:00-05:00", completed_at=DATE+"T01:36:00-05:00",
             outcome="source_reviewed", sources_reviewed=10, research_notes=LINK, next_action=HOSHIDE_NEXT,
             research_agent_version=VERSION),
        dict(key=P+"hostler-review", person_id=HOSTLER, source_adapter="manual_primary_source_review",
             query_text="Charles W. Hostler; OSS; CIA Reading Room; Army Air Forces November 1943; SDSU and UCLA; early employment.",
             query_variant_type="official_oss_record_and_documented_military_recruitment", attempt_number=1,
             started_at=DATE+"T01:29:00-05:00", completed_at=DATE+"T01:36:00-05:00",
             outcome="source_reviewed", sources_reviewed=4, research_notes=HOSTLER_ID, next_action=HOSTLER_NEXT,
             research_agent_version=VERSION),
    ]
    orgs = old["organizations"] + [
        dict(key=P+k, canonical_name=n, historical_name=n, organization_type="incarceration-center newspaper",
             sector="journalism_and_media", city=c, state_or_region="California", country="United States")
        for k,n,c in (("logger","Pinedale Logger","Pinedale"),("dispatch","Tulean Dispatch","Tule Lake"))
    ] + [
        dict(key=P+"aaf", organization_id="50fac628-225d-5afe-a83a-88220e3d6f42",
             canonical_name="United States Army Air Forces", historical_name="United States Army Air Forces",
             aliases=["U.S. Army Air Forces", "Army Air Forces"], organization_type="military air service",
             sector="military", country="United States", active_dates="1941-1947",
             normalization_notes="Historical wartime name preserved; not replaced by the modern U.S. Air Force."),
        dict(key=P+"ucla", organization_id="bc75e59c-1f1e-5523-a553-f33cc0e88e44",
             canonical_name="University of California, Los Angeles", historical_name="University of California at Los Angeles",
             aliases=["UCLA", "University of California at Los Angeles"], organization_type="university",
             sector="academia_and_research", city="Los Angeles", state_or_region="California", country="United States",
             normalization_notes="Student and employment relationships are modeled separately; the historical University of California at Los Angeles wording is preserved in the affiliation."),
    ]
    aff, claims = old["affiliations"], old["claims"]
    by_key = {item["key"]: item for item in claims}
    for item in claims:
        item["identity_match_assessment"] = item["match_notes"] = LINK
    by_key[older+"identity"]["sources"].append(dict(source_key=P+"index"))
    by_key[older+"identity"].update(claim_text="The two index filings resolve to the documented name Hideo Hoshide.",
        evidence_paraphrase=LINK, temporal_assessment="The cross-file linkage does not establish an OSS appointment date.")
    timing = ("May and September 1944 mastheads establish two editorial roles during incarceration. Densho's first-person account "
              "describes OSS recruitment discussions before the move to Minidoka and actual reporting later. "
              "This does not establish the last role before OSS, continuous tenure, pay or the employer of record.")
    next(item for item in aff if item["key"] == older+"camp-editorial").update(
        research_notes=timing, pre_oss_temporal_basis="temporal_relation_uncertain")
    camp_claim = by_key[older+"camp-editorial-claim"]
    camp_claim.update(evidence_paraphrase=timing, temporal_assessment=timing)
    camp_claim["sources"].append(dict(source_key=P+"interview", support_type="context_only"))

    def add(k, person, org, as_found, role, relation, time, quality, statement, caveat, refs, **kw):
        certainty = "high"
        immediate = kw.get("immediate_pre_oss", False)
        identity = LINK if person == HOSHIDE else HOSTLER_ID
        aff.append(dict(key=P+k, person_id=person, organization_key=P+org, organization_name_as_found=as_found,
                        role_title=role, relationship_type=relation, pre_oss_temporal_basis=time,
                        identity_confidence="high_confidence", source_quality=quality, claim_confidence=certainty,
                        publication_status="published", research_notes=caveat, **kw))
        claims.append(dict(key=P+k+"-claim", affiliation_key=P+k, person_id=person,
                           claim_type="immediate_pre_oss_affiliation" if immediate else "other_pre_oss_affiliation",
                           claim_text=statement, evidence_paraphrase=caveat, identity_match_assessment=identity,
                           temporal_assessment=caveat, source_quality=quality, claim_confidence=certainty,
                           publication_status="published", match_notes=identity,
                           sources=[dict(source_key=P+x, support_type="supports" if y else "context_only") for x,y in refs]))

    add("pinedale-editorial", HOSHIDE, "logger", "Pinedale Logger", "Newspaper staff", "professional_affiliation",
        "documented_prewar", B, "Hoshide worked on the Pinedale Logger while confined at the Pinedale Assembly Center.",
        "Hoshide placed this role before his transfer to Tule Lake and before OSS recruitment discussions. No payroll or exact dates are established.",
        (("pinedale", True), ("interview", True), ("index", False)), city="Pinedale", state_or_region="California",
        country="United States", date_precision="Sequence documented; individual tenure dates unknown")
    add("tulean-editorial", HOSHIDE, "dispatch", "Tulean Dispatch", "Sports editor", "professional_affiliation",
        "documented_prewar", B, "Hoshide was a sports editor for the Tulean Dispatch during his incarceration at Tule Lake.",
        "His first-person account places the work after Pinedale and before Minidoka. It describes the work, not its employment or pay terms.",
        (("tulean", True), ("interview", True), ("index", False)), city="Tule Lake", state_or_region="California",
        country="United States", date_precision="Sequence documented; individual tenure dates unknown")
    add("aaf-predecessor", HOSTLER, "aaf", "Army Air Force", "Commissioned officer; captain at recruitment",
        "military_assignment", "explicit_immediate", B,
        "The OSS recruited Charles W. Hostler in November 1943 while he was a captain in the U.S. Army Air Forces.",
        "SDSU dates graduation and entry into the Army Air Force to early 1942. The Air Force Aid Society identifies his branch and rank at the November 1943 recruitment; a wartime OSS record corroborates the later OSS and Air Corps association. The formal effective date and pre-OSS unit are not established.",
        (("hostler-aid", True), ("hostler-sdsu", True), ("hostler-oss", False), ("index", False)),
        country="United States", immediate_pre_oss=True,
        date_precision="Entered in early 1942; in branch at November 1943 recruitment, not discharge dates")
    add("ucla-student", HOSTLER, "ucla", "University of California, Los Angeles", "Student", "student",
        "documented_prewar", B, "Hostler attended the University of California, Los Angeles and graduated in January 1942.",
        "The institutional biography places graduation before his wartime commission. It does not establish employment by UCLA.",
        (("hostler-sdsu", True), ("index", False)), end_date="1942-01", date_precision="Graduation month only",
        city="Los Angeles", state_or_region="California", country="United States")
    return dict(bundle_version=VERSION, reviewer=REVIEWER, sources=old["sources"]+src, organizations=orgs,
                affiliations=aff, claims=claims, person_updates=people, research_attempts=attempts)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--db", required=True, type=Path, help="Checkpoint with official Army candidates for both index rows")
    args = parser.parse_args()
    verify_link(args.db)
    bundle = build()
    EvidenceBundle.model_validate(bundle)
    OUTPUT.write_text(json.dumps(bundle, ensure_ascii=False, indent=2)+"\n", encoding="utf-8")
    with DECISIONS.open("w", encoding="utf-8", newline="") as stream:
        writer = csv.writer(stream, lineterminator="\n")
        writer.writerow(("target_type", "target_id", "decision", "rationale", "reviewer", "decision_version"))
        writer.writerow(("candidate_match", ARMY[1], "accepted", LINK, REVIEWER, VERSION))
        writer.writerow(("person_entity", VARIANT, "merge_into:"+HOSHIDE, LINK, REVIEWER, VERSION))
        correction = json.dumps(dict(expected="Hoshicle Hideo", replacement="Hideo Hoshide"), separators=(",", ":"))
        writer.writerow(("person_entity", HOSHIDE, "display_name:"+correction, LINK, REVIEWER, VERSION))
