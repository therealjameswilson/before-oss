"""Preserve Arthur D. Kahn's teaching and ADL-linked research without guessing payroll."""

import json

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1061_bundle import sources as official
from scripts.generate_batch1064_opening_bundle import B, ROOT, source
from scripts.generate_batch1138_page228_army import C, DATE

P = "b1148-arthur-kahn-"
PID = "efce65ae-1061-5d8b-a936-8ead04a0506f"
OUT = ROOT / "research/evidence-arthur-d-kahn_batch-1148_2026-11-30.json"
MATCH = ("The index's Arthur D. Kahn and the exact byline on the university-press memoir agree. The author's introduction "
         "describes his own February 1944 application and call to report to OSS; it also identifies earlier Rutgers study "
         "and two years of English teaching. This is a match to an exact named participant's account of entry, not a borrowing "
         "from the other Kahn filings; the indexed row has no protected field or grade to verify independently.")
NEXT = ("Use Box 387 intake and the original references to identify the high school and recruiting dates. "
        "Verify the terms and exact institution of Forster's brief research engagement from a dated contract, personnel or payroll record.")


def ref(tag, **extra):
    return dict(source_key=P+tag, **extra)


def build():
    sources=[
        dict(official()[0],key=P+"index",archival_identifier="RG 226, Entry A1-224, Box 387",
             locator="Printed p. 238/42, Arthur D. Kahn"),
        dict(source(P+"primary","https://www.psupress.org/books/titles/978-0-271-02314-4.html",
                    "Experiment in Occupation: Witness to the Turnabout: Anti-Nazi War to Cold War, 1944–1946",
                    "Arthur D. Kahn","Pennsylvania State University Press","2003",
                    "Introduction, An OSS Recruit Despite Himself, pp. xv–xviii; OSS application, earlier teaching, Rutgers and Forster research",C),
             archival_identifier="DOI 10.5325/j.ctv14gp2b0; ISBN 978-0-271-02314-4"),
        source(P+"jstor","https://www.jstor.org/stable/10.5325/j.ctv14gp2b0",
               "Experiment in Occupation (bibliographic record and table of contents)","Arthur D. Kahn",
               "Pennsylvania State University Press, via JSTOR","2003","Introduction listing and initial paragraphs; same publication, not independent evidence",C),
    ]
    orgs=[
        dict(key=P+"rutgers",organization_id="8bafe2ca-c6ed-5c2f-be6f-f3c88f92e7db",
             canonical_name="Rutgers University",historical_name="Rutgers University",organization_type="university",sector="academia_and_research",
             country="United States",aliases=["Rutgers"],normalization_notes="The institutional name is normalized separately from the source wording."),
        dict(key=P+"adl",canonical_name="Anti-Defamation League of B'nai B'rith",historical_name="Anti-Defamation League of B'nai B'rith",
             aliases=["Anti-Defamation League","ADL"],organization_type="nonprofit organization",
             sector="labor_nonprofit_and_religion",country="United States",
             normalization_notes="The historical organization is named for the research lead; no payroll relationship or successor is inferred."),
    ]
    affiliations,claims=[],[]
    for tag,label,relation,role,conf,basis,statement,timing in (
        ("school",None,"employment","High-school English teacher","high","documented_prewar",
         "Kahn recalls that he taught English at a high school for two years before applying to OSS.",
         "The memoir is specific about the role and duration but does not name the institution or date his teaching. Do not guess the school or payroll employer."),
        ("rutgers","Rutgers University","student","Graduate student","high","documented_prewar",
         "Kahn reports earning a master's degree at Rutgers before the OSS application described in his memoir.",
         "The account places Rutgers in the earlier sequence; degree dates, campus and paid work there are not established."),
        ("adl","Anti-Defamation League","professional_affiliation","Brief research work with Arnold Forster (reported)","medium","probable_immediate",
         "Kahn recalls brief research work for Arnold Forster, whom he identifies with the Anti-Defamation League, around the time of his OSS application.",
         "The same memoir identifies Forster as the person who hired him but does not state the payroll entity, research dates, or whether the engagement continued to OSS intake."),
    ):
        key=P+tag
        pstatus="published" if conf=="high" else "publish_qualified"
        affiliations.append(dict(key=key,person_id=PID,organization_key=key if label else None,organization_name_as_found=label,
                                 role_title=role,occupation=role if tag=="school" else None,
                                 relationship_type=relation,employer_name_status="unnamed" if tag=="school" else None,
                                 date_precision="Sequence and two years of teaching; calendar dates not given" if tag=="school" else "Sequence only; dates not given",
                                 pre_oss_temporal_basis=basis,identity_confidence="high_confidence",claim_confidence=conf,source_quality=C,
                                 publication_status=pstatus,research_notes=timing))
        claims.append(dict(key=key+"-claim",person_id=PID,affiliation_key=key,
                           claim_type="other_pre_oss_affiliation",claim_text=statement,evidence_paraphrase=statement,
                           identity_match_assessment=MATCH,temporal_assessment=timing,match_notes=MATCH,
                           claim_confidence=conf,source_quality=C,publication_status=pstatus,
                           sources=[ref("index",support_type="context_only"),ref("primary"),ref("jstor",support_type="context_only")]))
    return dict(bundle_version=P+"v1",reviewer="Before OSS memoir and employment chronology reviewer",
                sources=[dict(s,access_date=DATE) for s in sources],organizations=orgs,affiliations=affiliations,claims=claims,
                person_updates=[dict(person_id=PID,identity_status="high_confidence",identity_evidence=MATCH,
                                     research_status="needs_temporal_review",manual_review_required=True,
                                     archival_review_priority="high",next_action=NEXT)],
                research_attempts=[dict(key=P+"first-review",person_id=PID,source_adapter="manual_primary_source_review",
                                        attempt_number=1,started_at=DATE+"T09:27:00-05:00",completed_at=DATE+"T09:35:00-05:00",
                                        query_text="Arthur D. Kahn, Arthur David Kahn and Arthur Kahn; OSS, Rutgers, teachers colleges, New Jersey schools, Forster and Anti-Defamation League; index, publisher edition and JSTOR.",
                                        query_variant_type="first_person_dated_applicant_context",outcome="source_reviewed",sources_reviewed=3,
                                        research_notes=MATCH+" The named recruitment contact is not a shop employer; the teacher and researcher statements are distinct.",
                                        rejection_reasons="Do not use family occupations, later academic appointments, a rental shop, or Forster's institutional title alone as a named prior employer.",
                                        next_action=NEXT,research_agent_version=P+"v1")])


if __name__ == "__main__":
    bundle=build()
    EvidenceBundle.model_validate(bundle)
    OUT.write_text(json.dumps(bundle,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
