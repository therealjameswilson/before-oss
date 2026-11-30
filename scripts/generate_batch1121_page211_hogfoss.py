"""Replay Adolph Hogfoss's earlier Army service and separate civilian code."""

import csv
import json

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1061_bundle import sources as official
from scripts.generate_batch1064_opening_bundle import A, ROOT, source
from scripts.generate_batch1114_page204_opening import C, DATE

P = "b1121-p211-hogfoss-"
VERSION = P + "v1"
OUTPUT = ROOT / "research/evidence-page211-adolph-hogfoss_batch-1121_2026-11-29.json"
DECISIONS = ROOT / "research/army_review_decisions_2026-11-29_batch1121_page211_hogfoss.csv"
PERSON = "ad6dacdc-1eee-5b32-bb0c-be9332d56a4f"
CANDIDATE = "c48b1d37-5842-54d9-9218-168c60069381"
IDENTITY = ("The nonshared protected field and full name agree with Adolph I. Hogfoss in the Army record "
            "and the North Dakota state roster. The CIA-held 1975 clippings identify the same distinctive "
            "name with wartime OSS service. The protected field is not reproduced.")
OCCUPATION_NOTE = ("The Army's April 1941 observation records a civilian occupational category for "
                   "secondary-school teachers and principals, not a particular grade, school or employer. "
                   "A local newspaper documents seed-company work in 1954, not before OSS.")
ARMY_NOTE = ("The official roster records entry in April 1941 and separation that October, and a separate "
             "return to service in January 1943. It does not identify the Army unit or exact handoff into OSS. "
             "The earlier 1941 enlistment is secure; it is not marked as the immediate predecessor.")
NEXT = ("Review Box 340 for the exact OSS assignment date and previous military unit. "
        "Check independently dated school records for any named civilian employer.")


def build():
    sources = [dict(s, key=P+k, access_date=DATE)
               for s, k in zip(official(), ("index", "army", "tech", "codes"), strict=True)]
    sources[0].update(archival_identifier="RG 226, Entry A1-224, Box 340",
                      locator="Printed p. 211/38; Adolph Hogfoss",
                      rights_notes="Original indexed name preserved; protected fields excluded.")
    sources[1]["locator"] = "ASNEF.FIN.DAT; nonshared protected comparison dated April 23, 1941"
    sources[3]["locator"] = "Physical p. 171, civilian occupation code 0-31"
    materials = (
        ("roster", "https://www.veterans.nd.gov/sites/www/files/documents/resource/H.pdf#page=114",
         "North Dakota World War II veterans roster, H", None, "North Dakota Department of Veterans Affairs",
         None, "PDF image 114, Adolph I. Hogfoss; dates of enlistment and separation, protected field excluded", A),
        ("norway", "https://www.cia.gov/readingroom/docs/CIA-RDP79M00467A000200100009-0.pdf",
         "CIA Director Reminisces about Wartime in Norway", "Aftenposten",
         "CIA Reading Room, English translation of Aftenposten", "1975-10-13",
         "English translation, recollection of Hogfoss and other veterans; CIA-RDP79M00467A000200100009-0", C),
        ("press", "https://www.cia.gov/readingroom/docs/CIA-RDP88-01315R000400070073-4.pdf",
         "Press coverage of Colby's wartime reunion", None, "CIA Reading Room", "1975",
         "Press clippings naming Adolph Hogfoss with William Colby; CIA-RDP88-01315R000400070073-4", C),
        ("1954", "https://pctribune.com/wp-content/uploads/2024/05/Pope-County-Tribune-Eedition-5-20-24.pdf",
         "Pope County Tribune, May 20, 2024", None, "Pope County Tribune", "2024-05-20",
         "Starbuck local history column, heading From May 20, 1954; names later seed-company job without hiring date", C),
    )
    sources.extend(dict(source(P+k, url, title, author, publisher, day, loc, q), access_date=DATE)
                   for k, url, title, author, publisher, day, loc, q in materials)

    def ref(key, support="context_only"):
        return dict(source_key=P+key, support_type=support)

    occ_refs = [ref("index"), ref("army", "supports"), ref("codes", "supports"), ref("tech"), ref("roster"), ref("1954")]
    army_refs = [ref("index"), ref("roster", "supports"), ref("army", "supports"), ref("norway"), ref("press")]
    org = dict(key=P+"us-army", organization_id="24cec6d5-c3cc-5dc4-b8c9-10ef805535e9",
               canonical_name="United States Army", historical_name="United States Army",
               aliases=["U.S. Army", "Army of the United States"], organization_type="military branch",
               sector="military", country="United States",
               normalization_notes="Military assignment remains distinct from civilian employment.")
    affiliations = [
        dict(key=P+"occupation", person_id=PERSON, role_title="Secondary-school teacher or principal",
             occupation="Secondary-school teacher or principal", relationship_type="unknown",
             start_date="1941-04-23", end_date="1941-04-23", date_precision="One dated Army-entry observation only",
             pre_oss_temporal_basis="documented_prewar", identity_confidence="confirmed", claim_confidence="high",
             publication_status="publish_qualified", source_quality=A, research_notes=OCCUPATION_NOTE),
        dict(key=P+"service", person_id=PERSON, organization_key=P+"us-army", organization_name_as_found="AUS",
             role_title="Private; initial period of service", relationship_type="military_assignment",
             start_date="1941-04-23", end_date="1941-10-08", date_precision="Dates of entry and separation in state roster",
             pre_oss_temporal_basis="documented_prewar", identity_confidence="confirmed", claim_confidence="confirmed",
             publication_status="published", source_quality=A, country="United States", research_notes=ARMY_NOTE),
    ]
    claims = [
        dict(key=P+key+"-claim", affiliation_key=P+key, person_id=PERSON, claim_type=kind,
             claim_text=text, evidence_paraphrase=note, identity_match_assessment=IDENTITY, temporal_assessment=note,
             source_quality=A, claim_confidence=confidence, publication_status=pub, match_notes=IDENTITY, sources=refs)
        for key, kind, text, note, confidence, pub, refs in (
            ("occupation", "occupation", "The April 23, 1941 Army entry records the civilian category for secondary-school teachers and principals.",
             OCCUPATION_NOTE, "high", "publish_qualified", occ_refs),
            ("service", "other_pre_oss_affiliation", "The state roster records Adolph Hogfoss's initial U.S. Army service from April 23 to October 8, 1941.",
             ARMY_NOTE, "confirmed", "published", army_refs),
        )
    ]
    return dict(bundle_version=VERSION, reviewer="Before OSS page 211 archival reviewer", sources=sources,
                organizations=[org], affiliations=affiliations, claims=claims,
                person_updates=[dict(person_id=PERSON, identity_status="confirmed", identity_evidence=IDENTITY,
                                     name_variants=["Adolph I. Hogfoss"], personnel_category="enlisted_army_personnel",
                                     commissioned_officer=False, research_status="occupation_only_found",
                                     archival_review_priority="high", manual_review_required=True, next_action=NEXT)],
                research_attempts=[dict(key=P+"attempt", person_id=PERSON, source_adapter="manual_primary_source_review",
                                        query_text=('Printed p. 211/38: "Adolph Hogfoss", "Adolph I. Hogfoss"; official '
                                                    'Army crosswalk and occupation code, North Dakota roster, OSS coverage and dated local employment notice.'),
                                        query_variant_type="page211_army_service_and_civilian_occupation", attempt_number=1,
                                        started_at=DATE+"T23:16:00-05:00", completed_at=DATE+"T23:19:00-05:00",
                                        outcome="source_reviewed", sources_reviewed=len(sources), candidate_sources_rejected=1,
                                        rejection_reasons="A 1954 job notice does not establish its starting date or pre-OSS employment.",
                                        research_notes=ARMY_NOTE+" "+OCCUPATION_NOTE, next_action=NEXT, research_agent_version=VERSION)])


if __name__ == "__main__":
    bundle = build()
    EvidenceBundle.model_validate(bundle)
    OUTPUT.write_text(json.dumps(bundle, ensure_ascii=False, indent=2)+"\n", encoding="utf-8")
    with DECISIONS.open("w", encoding="utf-8", newline="") as stream:
        writer = csv.writer(stream, lineterminator="\n")
        writer.writerow(("target_type","target_id","decision","rationale","reviewer","decision_version"))
        writer.writerow(("candidate_match",CANDIDATE,"accepted",IDENTITY,bundle["reviewer"],VERSION))
