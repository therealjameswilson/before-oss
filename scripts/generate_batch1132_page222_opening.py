"""Replay Jacob Coleman Hurewitz's first documented review."""

import csv
import json

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1061_bundle import sources as official
from scripts.generate_batch1064_opening_bundle import A, B, ROOT, organization, source
from scripts.generate_batch1114_page204_opening import C

DATE = "2026-11-30"
P = "b1132-p222-opening-"
PERSON = "8f40ccea-3be6-5175-a5c3-de961774a37e"
OUTPUT = ROOT / "research/evidence-page222-opening_batch-1132_2026-11-30.json"
DECISIONS = ROOT / "research/army_review_decisions_2026-11-30_batch1132_page222_opening.csv"
MATCH = (
    "Columbia identifies the rare full name Jacob Coleman Hurewitz and his wartime Near East Section "
    "service. The exact Army name and nonshared protected field agree with the printed index, and the "
    "scholarship based on his own account connects Army service to the later OSS posting."
)


def build():
    index, army, _, _ = official()
    sources = [dict(index,key=P+"index",access_date=DATE,
                    archival_identifier="RG 226, Entry A1-224, Box 358",locator="Printed p. 222, row 1"),
               dict(army,key=P+"army",access_date=DATE,locator="Army entry, December 26, 1942; protected fields omitted.")]
    materials = (
        ("columbia","https://www.columbia.edu/cu/mei/hurewitz.shtml","In Memoriam: J.C. Hurewitz, 1914–2008",
         "Middle East Institute","Columbia University","2008",
         "Biographical paragraphs on graduate study from 1936, wartime OSS service and later university teaching.",B),
        ("khalil","https://escholarship.org/content/qt0t00c8pw/qt0t00c8pw_noSplash_21b5adc559a8085febfafe359eac169e.pdf",
         "At the Crossroads of Empire: The United States, the Middle East, and the Politics of Knowledge, 1902–2002",
         "Osamah Feisal Khalil","University of California, Berkeley / eScholarship","2011",
         "Chapter 4, note 20; cites J.C. Hurewitz, The Education of J.C. Hurewitz, pp. 69–73.",C),
        ("senel","https://islamansiklopedisi.org.tr/hurewitz-jacob-coleman","Hurewitz, Jacob Coleman","Muzaffer Şenel",
         "TDV İslâm Ansiklopedisi","2020",
         "Opening biography separates Columbia doctoral work, Signal Corps and OSS service, and 1950 faculty appointment.",C),
    )
    sources.extend(dict(source(P+k,u,t,c,h,d,l,q),access_date=DATE) for k,u,t,c,h,d,l,q in materials)
    columbia = dict(key=P+"columbia-org",organization_id="87e3d52a-9ace-512a-9677-e966b7fbd5e5",
                    canonical_name="Columbia University",historical_name="Columbia University",
                    organization_type="university",sector="academia_and_research",city="New York",
                    state_or_region="New York",country="United States",
                    normalization_notes="Existing historical institution reused.")
    signal = organization(P+"signal","U.S. Army Signal Corps","military branch","military",
                          organization_id="c9b8be66-eb31-5474-b91a-69b2e08cabe2",
                          aliases=["United States Army Signal Corps","Army Signal Corps"],
                          normalization_notes="The historical branch name in the scholarly source is preserved. It is modeled as a military assignment, not a civilian employer.")
    signal["historical_name"] = "Army Signal Corps"
    affiliations, claims = [], []
    for key,org,found,role,kind,quality,start,precision,statement,evidence,timing,support,context in (
        ("study","columbia-org","Columbia","Graduate student in history","student",B,"1936",
         "Graduate study began in 1936; qualifying exam in spring 1942",
         "Jacob Coleman Hurewitz was a Columbia University history graduate student before entering OSS.",
         "Columbia dates the start of graduate study to 1936. Khalil documents his doctoral qualifying examination in spring 1942.",
         "The sources distinguish graduate enrollment from university teaching that began in 1950. No early payroll role or immediate predecessor is inferred.",
         ("columbia","khalil"),("senel",)),
        ("corps","signal","Army Signal Corps","Army Signal Corps serviceman","military_assignment",C,"1942-12-26",
         "Exact Army entry date; Signal Corps branch documented in the historical accounts",
         "Hurewitz was drafted into the U.S. Army Signal Corps before his recruitment into OSS.",
         "Khalil follows Hurewitz's own account from qualifying exam and training to Army induction and later recruitment. Şenel also identifies the Signal Corps service.",
         "This is an earlier military assignment. Neither a dated transfer order nor an uninterrupted interval to OSS is established.",
         ("khalil","senel","army"),("columbia",)),
    ):
        affiliations.append(dict(key=P+key,person_id=PERSON,organization_key=P+org,organization_name_as_found=found,
                                 role_title=role,relationship_type=kind,start_date=start,date_precision=precision,
                                 pre_oss_temporal_basis="documented_prewar",identity_confidence="confirmed",
                                 claim_confidence="high",source_quality=quality,publication_status="published",research_notes=timing))
        claims.append(dict(key=P+key+"-claim",person_id=PERSON,affiliation_key=P+key,
                           claim_type="other_pre_oss_affiliation",claim_text=statement,evidence_paraphrase=evidence,
                           identity_match_assessment=MATCH,temporal_assessment=timing,match_notes=MATCH,
                           claim_confidence="high",source_quality=quality,publication_status="published",
                           sources=[dict(source_key=P+"index",support_type="context_only"),
                                    *(dict(source_key=P+x) for x in support),
                                    *(dict(source_key=P+x,support_type="context_only") for x in context)]))
    action = "Review Box 358 and Hurewitz's personal papers for the exact OSS entry date and any separately documented civilian employer."
    updates = [dict(person_id=PERSON,identity_status="confirmed",identity_evidence=MATCH,
                    name_variants=["Jacob Coleman Hurewitz","J. C. Hurewitz"],research_status="needs_temporal_review",
                    next_action=action,manual_review_required=True,archival_review_priority="medium")]
    attempts = [dict(key=P+"attempt",person_id=PERSON,source_adapter="manual_primary_source_review",attempt_number=1,
                     started_at=DATE+"T03:24:00-05:00",completed_at=DATE+"T03:31:00-05:00",
                     query_text="Printed p. 222/1: Jacob C. / Jacob Coleman Hurewitz; Columbia study and pre-OSS Army Signal Corps; official Army entry comparison.",
                     query_variant_type="academic_and_military_chronology",outcome="source_reviewed",sources_reviewed=5,
                     research_notes="Documented earlier graduate enrollment and Army Signal Corps service, neither a civilian employer.",
                     rejection_reasons="A journal byline in December 1942 is not proof of employment. Columbia's faculty career began in 1950 and is not projected back.",
                     next_action=action,research_agent_version=P+"v1")]
    return dict(bundle_version=P+"v1",reviewer="Before OSS page 222 opening reviewer",sources=sources,
                organizations=[columbia,signal],affiliations=affiliations,claims=claims,person_updates=updates,research_attempts=attempts)


if __name__ == "__main__":
    data = build()
    EvidenceBundle.model_validate(data)
    OUTPUT.write_text(json.dumps(data,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    with DECISIONS.open("w",encoding="utf-8",newline="") as stream:
        writer = csv.writer(stream,lineterminator="\n")
        writer.writerow(("target_type","target_id","decision","rationale","reviewer","decision_version"))
        writer.writerow(("candidate_match","ff36dc90-3c2b-5d67-852b-18b3442d3e61","accepted",MATCH,
                         "Before OSS page 222 opening reviewer",P+"v1"))
