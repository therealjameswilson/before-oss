"""Document Jorgensen's Shanghai schooling separately from Army induction."""

import json

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1061_bundle import sources as official
from scripts.generate_batch1064_opening_bundle import B, ROOT, source
from scripts.generate_batch1138_page228_army import C, DATE

P = "b1147-lorents-jorgensen-"
PID = "568a6a29-3f8d-5261-a274-cb0a8a04a397"
OUT = ROOT / "research/evidence-lorents-r-jorgensen_batch-1147_2026-11-30.json"
MATCH = ("The unusual indexed Lorents R. Jorgensen agrees with the 2007 notice and its Lorents Rene expansion in the Rappahannock Record. "
         "Ken Ringle's interview names Lorents Jorgensen, explicitly identifies his wartime OSS service, and matches both locality and "
         "later career context independently reported in the notices. No comparison with a full military service identifier is claimed.")
NEXT = ("Read the Box 383 application and original induction record for dates, rank or unit and any last civilian workplace. "
        "Check the Pagoda yearbooks in Yale's China American Schools Collection for school years and use enrollment evidence for the unnamed New England college.")


def ref(tag, **extra):
    return dict(source_key=P+tag, **extra)


def build():
    idx=dict(official()[0],key=P+"index",locator="Printed p. 237/12, Lorents R. Jorgensen",
             archival_identifier="RG 226, Entry A1-224, Box 383")
    documents=[
        idx,
        source(P+"interview","https://www.washingtonpost.com/archive/lifestyle/2000/10/27/lasting-lessons-from-long-ago-china/12f6e743-c035-4d8a-9136-60aa58ec3db7/",
               "Lasting Lessons From Long-Ago China","Ken Ringle","The Washington Post","2000-10-27",
               "Reunion report naming interviewed pupils, the unnamed shared college and the separately reported Army and OSS chronology",C),
        source(P+"notice","https://www.legacy.com/us/obituaries/washingtonpost/name/lorents-jorgensen-obituary?id=5600168",
               "Lorents Jorgensen obituary",None,"The Washington Post, hosted by Legacy","2007",
               "Notice identifies Lorents R. Jorgensen and later career; corroboration only",C),
        source(P+"record","https://www.rappahannockrecord.net/archives/2007/8-23-07_B1-10.pdf",
               "Lorents R. Jorgensen",None,"Rappahannock Record","2007-08-23",
               "Section B death notice, spelling of full name; corroboration only",C),
        source(P+"yearbooks","https://ead-pdfs.library.yale.edu/5402.pdf#page=9",
               "Guide to the China American Schools Collection","Yale Divinity Library","Yale University Library",None,
               "PDF p. 9, Pagoda yearbooks, 1937–1941; checklist for follow-up, not proof of attendance",B),
    ]
    organizations=[
        dict(key=P+"school",organization_id="aad127b6-e828-5fa7-adf3-9c9de8cfd2fb",
             canonical_name="Shanghai American School",historical_name="Shanghai American School",aliases=[],
             organization_type="school",sector="academia_and_research",country="Republic of China",
             normalization_notes="Historical source wording retained."),
        dict(key=P+"army",organization_id="d302194c-74c0-5a52-9835-94c9b414540c",
             canonical_name="United States Army",historical_name="U.S. Army",aliases=["United States Army"],
             organization_type="military service",sector="military",country="United States",
             normalization_notes="A branch-level organization only; no unit or command is inferred from the source."),
    ]
    affs,claims=[],[]
    for tag,label,role,relation,confidence,timing,statement,notes,city,country in (
        ("school","Shanghai-American School","Student","student","high","documented_prewar",
         "A reunion report based on interviews with Jorgensen and classmates documents his attendance at Shanghai American School before the war.",
         "The source recalls Shanghai schooling and puts the class reunion in historical context. It does not establish his enrollment or graduation days, or employment at the school.",
         "Shanghai","Republic of China"),
        ("college",None,"College student (institution not identified)","student","medium","documented_prewar",
         "The same report describes Jorgensen attending a college in New England before Army induction but does not name the school.",
         "The report gives the order of college and Army induction but no enrollment date, degree or evidence this was his last civilian affiliation.",
         None,"United States"),
        ("army","Army","Army induction (reported), unit and grade unknown","military_assignment","medium","probable_immediate",
         "The reunion account reports Army induction before Jorgensen's OSS service.",
         "The account gives the sequence but does not identify the unit, grade, induction or transfer date, or exclude other assignments. Do not mark as an established immediate predecessor.",
         None,"United States"),
    ):
        key=P+tag
        status="published" if confidence=="high" else "publish_qualified"
        affs.append(dict(key=key,person_id=PID,organization_key=key if label else None,organization_name_as_found=label,
                         role_title=role,relationship_type=relation,city=city,country=country,
                         date_precision="Prewar affiliation; dates not established" if tag=="school" else "Sequence only; dates not established",
                         pre_oss_temporal_basis=timing,identity_confidence="high_confidence",claim_confidence=confidence,
                         publication_status=status,source_quality=C,research_notes=notes))
        claims.append(dict(key=key+"-claim",person_id=PID,affiliation_key=key,claim_type="other_pre_oss_affiliation",
                           claim_text=statement,evidence_paraphrase=statement,identity_match_assessment=MATCH,temporal_assessment=notes,
                           match_notes=MATCH,claim_confidence=confidence,source_quality=C,publication_status=status,
                           sources=[ref("interview"), *[ref(x,support_type="context_only") for x in ("index","notice","record")]]))
    return dict(bundle_version=P+"v1",reviewer="Before OSS Shanghai and military chronology reviewer",
                sources=[dict(s,access_date=DATE) for s in documents],organizations=organizations,affiliations=affs,claims=claims,
                person_updates=[dict(person_id=PID,identity_status="high_confidence",identity_evidence=MATCH,
                                     name_variants=["Lorents Rene Jorgensen"],research_status="needs_temporal_review",
                                     manual_review_required=True,archival_review_priority="high",next_action=NEXT)],
                research_attempts=[dict(key=P+"initial-review",person_id=PID,source_adapter="manual_primary_source_review",
                                        attempt_number=1,started_at=DATE+"T09:02:00-05:00",completed_at=DATE+"T09:10:00-05:00",
                                        query_text="Lorents R. Jorgensen, Lorents Rene Jorgensen and Lorentz or Jørgensen variants; OSS, Army, Shanghai American School, reunions, yearbooks and pre-service employment.",
                                        query_variant_type="cross_identified_student_and_service_sequence",outcome="source_reviewed",sources_reviewed=5,
                                        research_notes=MATCH+" The student and Army records are not civilian employers.",
                                        rejection_reasons="No postwar CIA work, relative's employer, or namesake's maritime career is adopted. Neither institution of college enrollment nor the last status before OSS is identified.",
                                        next_action=NEXT,research_agent_version=P+"v1")])


if __name__ == "__main__":
    bundle=build()
    EvidenceBundle.model_validate(bundle)
    OUT.write_text(json.dumps(bundle,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
