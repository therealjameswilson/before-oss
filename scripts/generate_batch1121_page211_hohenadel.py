"""Save a verified appointment for an Elsa Hohenadel candidate, not a verified identity."""

import json

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1061_bundle import sources as official
from scripts.generate_batch1064_opening_bundle import A, ROOT, source
from scripts.generate_batch1114_page204_opening import B, C, DATE

P = "b1121-p211-hohenadel-"
VERSION = P+"v1"
PERSON = "6e8f18f1-8534-5618-a79d-23bdb1fab827"
OUTPUT = ROOT/"research/evidence-page211-elsa-hohenadel-lead_batch-1121_2026-11-29.json"
IDENTITY = ("The board minutes expand the distinctive corresponding name to Elsa Louise Hohenadel, and "
            "the city directory independently names an Elsa Hohenadel at the university. Neither source "
            "links her to the unnumbered OSS filing. The official paid appointment is secure for the "
            "university employee; the link to the indexed person remains a candidate.")
NOTE = ("The University of Illinois board minutes record a paid part-time appointment in German for a "
        "four-month term beginning October 1937. The 1938 city directory corroborates university assistance. "
        "Appointment term is not tenure proven through the last month and does not establish a later OSS transition.")
NEXT = ("Review Box 340 for the complete name and Illinois education or university service; "
        "do not treat the candidate as the indexed person before independent corroboration.")


def build():
    sources = [dict(official()[0],key=P+"index",access_date=DATE,
                    locator="Printed p. 211/45, Elsa L. Hohenadel",
                    archival_identifier="RG 226, Entry A1-224, Box 340",
                    rights_notes="Original name retained; no protected field available for this line.")]
    sources.extend(dict(source(P+k,url,title,author,publisher,day,loc,q),access_date=DATE)
                   for k,url,title,author,publisher,day,loc,q in (
                       ("minutes","https://www.trustees.uillinois.edu/trustees/minutes/1937/1937-10-15-uibot.pdf",
                        "University of Illinois Board of Trustees minutes, October 15, 1937",
                        "University of Illinois Board of Trustees","University of Illinois","1937-10-15",
                        "Appointments reported; Elsa Louise Hohenadel, Assistant in German",A),
                       ("directory","https://libsysdigi.library.uiuc.edu/OCA/Books2009-06/johnsonsurbanach/johnsonsurbanach1938love/johnsonsurbanach1938love.pdf",
                        "Johnson's Urbana-Champaign city directory, 1938",None,"University of Illinois Library",
                        "1938","Alphabetical Hohenadel entry; occupational field only, no address retained",C),
                       ("degree","https://www.trustees.uillinois.edu/trustees/minutes/1936/1936-06-29-uibot.pdf",
                        "University of Illinois Board of Trustees minutes, June 29, 1936",
                        "University of Illinois Board of Trustees","University of Illinois","1936-06-29",
                        "Academic honors in German for Elsa Louise Hohenadel; education is not employment",B),
                   ))
    refs = [dict(source_key=P+k,support_type="supports" if k in ("minutes","directory") else "context_only")
            for k in ("index","minutes","directory","degree")]
    link = P+"appointment"
    org = dict(key=P+"illinois",organization_id="190e4f75-64f8-5ea9-aac2-b620b3a8f195",
               canonical_name="University of Illinois",historical_name="University of Illinois",
               aliases=[],organization_type="university",sector="academia_and_research",
               city="Urbana",state_or_region="Illinois",country="United States")
    return dict(bundle_version=VERSION,reviewer="Before OSS page 211 university-record reviewer",
                sources=sources,organizations=[org],
                person_updates=[dict(person_id=PERSON,identity_status="probable",identity_evidence=IDENTITY,
                                     research_status="needs_identity_review",next_action=NEXT,
                                     manual_review_required=True,archival_review_priority="high")],
                research_attempts=[dict(key=P+"attempt",person_id=PERSON,source_adapter="manual_primary_source_review",
                                        query_text=('Printed p. 211/45: "Elsa L. Hohenadel", "Elsa Louise Hohenadel", '
                                                    '"Elsa Hohenadel"; reviewed University of Illinois minutes and city directory.'),
                                        query_variant_type="page211_paid_appointment_candidate",attempt_number=1,
                                        started_at=DATE+"T23:30:03-05:00",completed_at=DATE+"T23:32:00-05:00",
                                        outcome="candidate_found",sources_reviewed=4,
                                        research_notes=IDENTITY+" "+NOTE,next_action=NEXT,research_agent_version=VERSION)],
                affiliations=[dict(key=link,person_id=PERSON,organization_key=P+"illinois",
                                   organization_name_as_found="University of Illinois",role_title="Assistant in German",
                                   relationship_type="employment",employer_name_status="named",start_date="1937-10",
                                   date_precision="Month of appointment; planned four-month term",
                                   pre_oss_temporal_basis="documented_prewar",identity_confidence="probable",
                                   claim_confidence="medium",publication_status="needs_review",source_quality=A,
                                   research_notes=NOTE)],
                claims=[dict(key=P+"appointment-claim",affiliation_key=link,person_id=PERSON,
                             claim_type="other_pre_oss_affiliation",
                             claim_text="A person named Elsa Louise Hohenadel was appointed a paid assistant in German at the University of Illinois in 1937.",
                             evidence_paraphrase=NOTE,identity_match_assessment=IDENTITY,temporal_assessment=NOTE,
                             source_quality=A,claim_confidence="medium",publication_status="needs_review",
                             match_notes=IDENTITY,sources=refs)])


if __name__=="__main__":
    bundle=build()
    EvidenceBundle.model_validate(bundle)
    OUTPUT.write_text(json.dumps(bundle,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
