"""Two sourced opening reviews for printed page 214."""

import csv
import json

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1061_bundle import sources as official
from scripts.generate_batch1064_opening_bundle import A, ROOT, source
from scripts.generate_batch1114_page204_opening import B, C

DATE = "2026-11-30"
P = "b1124-p214-opening-"
VERSION = P+"v1"
OUTPUT = ROOT/"research/evidence-page214-opening_batch-1124_2026-11-30.json"
DECISIONS = ROOT/"research/army_review_decisions_2026-11-30_batch1124_page214_opening.csv"
HOLT = "c2c7d59e-3fc3-5736-af5b-3ca4deb4bc0e"
HOMOLA = "348d1b3d-2723-5dcc-b6ce-43a08c4bed65"
CANDIDATE = "81e9f1bc-3acc-5be8-b13c-2de3281640db"
REVIEWER = "Before OSS page 214 opening reviewer"
HOLT_ID = ("Cornell's description of Claire Holt's papers names her wartime OSS research analyst post and her earlier "
           "background in dance journalism and Indonesian research. Gouda independently identifies the OSS Southeast Asia "
           "analyst and the same distinctive prior experience. These details support the unnumbered Box 344 identification.")
HOLT_TIME = ("The Cornell archival biography describes reporting and dance criticism at The New York World before "
             "the 1930 journey to Indonesia. It does not state exact employment dates or identify the newspaper "
             "as the immediate pre-OSS role.")
HOLT_NEXT = ("Review Box 344 for the first OSS appointment and dated assistantship documentation. Do not attach "
             "Margaret Mead or a particular institution as an immediate predecessor without evidence of the dates and relationship.")
HOMOLA_ID = ("The wartime personnel citations name T Sgt Aldrich F. Homola, matching the distinctive indexed name "
             "and grade. A nonshared protected Army comparison independently agrees on the name and identifier.")
HOMOLA_TIME = ("The institutional award concerns work with OSS, not work before OSS. The Army row is dated "
               "May 13, 1946, after OSS ended. Its civilian category is not backdated or used to assign an earlier employer.")
HOMOLA_NEXT = ("Review Box 345 for first wartime induction and any civilian job. Keep the May 1946 Army entry "
               "separate from his initial wartime service.")


def build():
    index,army,*_=official()
    sources = [
        dict(index,key=P+"index",access_date=DATE,archival_identifier="RG 226, Entry A1-224, Boxes 344–345",
             locator="Printed p. 214/3 and p. 214/32; protected fields withheld"),
        dict(army,key=P+"army",access_date=DATE,locator="ASNEF.FIN.DAT, May 13, 1946 comparison; identity only"),
        dict(source(P+"cornell","https://rare.library.cornell.edu/asian-history-culture/holt/",
                    "The Claire Holt Papers","Cornell University Library","Cornell University Library",None,
                    "Claire Holt Biography; newspaper, Indonesia work and OSS role",B),access_date=DATE,
             archival_identifier="Claire Holt Papers, 14-27-2648"),
        dict(source(P+"gouda","https://www.academia.edu/128057368/American_Visions_of_the_Netherlands_East_Indies_Indonesia",
                    "American Visions of the Netherlands East Indies/Indonesia","Frances Gouda and Thijs Brocades Zaalberg",
                    "Amsterdam University Press; author-shared reproduction","2002",
                    "Printed pp. 115–116; OSS Southeast Asia specialists and earlier New York dance criticism",C),access_date=DATE),
        dict(source(P+"awards","https://www.archives.gov/files/research/jfk/releases/104-10165-10120.pdf",
                    "OSS personnel citations","Office of Strategic Services","National Archives JFK Assassination Records Collection",
                    "1945","Personnel Citations, T Sgt Aldrich F. Homola; protected fields and unrelated facts omitted",A),
             access_date=DATE,document_number="104-10165-10120"),
    ]
    org=dict(key=P+"world",canonical_name="The New York World",historical_name="The New York World",
             aliases=["New York World"],organization_type="newspaper",sector="journalism_and_media",
             city="New York",state_or_region="New York",country="United States",
             normalization_notes="The historical newspaper is retained separately from the later New York World-Telegram.")
    people, attempts = [], []
    for row,pid,name,identity,status,note,timing,action,refs in (
        (3,HOLT,"Claire Holt","high_confidence","documented_prewar_employer_found",HOLT_ID,HOLT_TIME,HOLT_NEXT,
         ("index","cornell","gouda")),
        (32,HOMOLA,"T/Sgt. Aldrich F. Homola","confirmed","requires_archival_review",HOMOLA_ID,HOMOLA_TIME,HOMOLA_NEXT,
         ("index","army","awards")),
    ):
        people.append(dict(person_id=pid,identity_status=identity,identity_evidence=note,research_status=status,
                           next_action=action,manual_review_required=True,archival_review_priority="medium" if row==3 else "high"))
        attempts.append(dict(key=P+f"attempt-{row}",person_id=pid,source_adapter="manual_primary_source_review",
                             query_text=f'Printed p. 214/{row}: "{name}"; earlier roles and wartime cross-check; reviewed {", ".join(refs)}.',
                             query_variant_type="page214_opening_employer_and_wartime_identity",attempt_number=1,
                             started_at=DATE+"T00:26:50-05:00",completed_at=DATE+"T00:31:30-05:00",
                             outcome="source_reviewed",sources_reviewed=len(refs),research_notes=note+" "+timing,
                             next_action=action,research_agent_version=VERSION))
    key=P+"newspaper"
    aff=dict(key=key,person_id=HOLT,organization_key=org["key"],organization_name_as_found="The New York World",
             role_title="Reporter and dance reviewer",relationship_type="employment",employer_name_status="named",
             date_precision="Before 1930 in archival biography; exact dates not stated",
             city="New York",state_or_region="New York",country="United States",pre_oss_temporal_basis="documented_prewar",
             identity_confidence="high_confidence",claim_confidence="high",source_quality=B,publication_status="published",
             research_notes=HOLT_TIME)

    def link(key,support="supports"):
        return dict(source_key=P+key,support_type=support)

    claims=[
        dict(key=key+"-claim",affiliation_key=key,person_id=HOLT,claim_type="other_pre_oss_affiliation",
             claim_text="Claire Holt worked as a reporter and dance reviewer for The New York World before her 1930 trip to Indonesia.",
             evidence_paraphrase=HOLT_TIME,identity_match_assessment=HOLT_ID,temporal_assessment=HOLT_TIME,source_quality=B,
             claim_confidence="high",publication_status="published",match_notes=HOLT_ID,
             sources=[link("cornell"),link("gouda","context_only"),link("index","context_only")]),
        dict(key=P+"homola-identity",person_id=HOMOLA,claim_type="identity",
             claim_text="The wartime OSS citations identify Technical Sergeant Aldrich F. Homola.",
             evidence_paraphrase=HOMOLA_TIME,identity_match_assessment=HOMOLA_ID,temporal_assessment=HOMOLA_TIME,source_quality=A,
             claim_confidence="confirmed",publication_status="published",match_notes=HOMOLA_ID,
             sources=[link("awards"),link("index","context_only"),link("army","context_only")]),
    ]
    return dict(bundle_version=VERSION,reviewer=REVIEWER,sources=sources,organizations=[org],
                person_updates=people,research_attempts=attempts,affiliations=[aff],claims=claims)


if __name__=="__main__":
    bundle=build()
    EvidenceBundle.model_validate(bundle)
    OUTPUT.write_text(json.dumps(bundle,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    with DECISIONS.open("w",encoding="utf-8",newline="") as stream:
        writer=csv.writer(stream,lineterminator="\n")
        writer.writerow(("target_type","target_id","decision","rationale","reviewer","decision_version"))
        writer.writerow(("candidate_match",CANDIDATE,"accepted",HOMOLA_ID+" "+HOMOLA_TIME,REVIEWER,VERSION))
