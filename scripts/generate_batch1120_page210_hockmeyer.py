"""Replay Victor Hockmeyer's earlier textile-company affiliation with dated limits."""

import json

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1061_bundle import sources as official
from scripts.generate_batch1064_opening_bundle import A, ROOT, source
from scripts.generate_batch1114_page204_opening import B, C, DATE

P="b1120-p210-hockmeyer-"
VERSION=P+"v1"
OUTPUT=ROOT/"research/evidence-page210-victor-hockmeyer_batch-1120_2026-11-29.json"
PERSON="8fbc01c2-ac84-535f-b888-ab9bd68d04d8"
IDENTITY=("The unusual Victor F. Hockmeyer index name agrees with the 1946 textile-company directory. "
          "The released CIA case log records a request concerning the OSS service of Victor Fuller Hockmeyer; "
          "it corroborates the full name, but is not itself a personnel appointment.")
NOTE=("The industrial history places Victor in Hockmeyer Brothers before recounting the 1936 mill purchase. "
      "The 1946 directory corroborates the exact name and firm but does not make his later presidency a pre-OSS title. "
      "The date he entered OSS and his last civilian appointment are not established.")
NEXT="Review Box 338 for first OSS appointment, exact mill title and whether any intervening service or employment preceded OSS."


def build():
    index,*_=official()
    sources=[
        dict(index,key=P+"index",access_date=DATE,archival_identifier="RG 226, Entry A1-224, Box 338",
             locator="Printed p. 210/24; Victor F. Hockmeyer"),
        dict(source(P+"industrial","https://lowelllandtrust.org/wp-content/uploads/2016/11/Changing_Course_A_History_of_River_Meadow_Brook_Final.pdf",
                    "Changing Course: A History of River Meadow Brook",None,"Lowell Parks and Conservation Trust",
                    None,"Section Waterhead Corduroy Mills; entry into firm and 1936 mill purchase",B),access_date=DATE),
        dict(source(P+"lowell","https://ldsgenealogy.com/MA/books/Lowell-MA-City-Directory-1946-part-48.htm",
                    "Lowell City Directory, 1946",None,"Lowell city directory; digitized transcription",
                    "1946","Alphabetical business entry, Hockmeyer Bros Inc, Waterhead Mills Department",C),access_date=DATE),
        dict(source(P+"foia","https://www.cia.gov/readingroom/docs/FOIA%20CASE%20LOG%20CALENDER%20YE%5B16111550%5D.pdf",
                    "CIA Freedom of Information Act case log","Central Intelligence Agency","CIA Reading Room",
                    None,"Hockmeyer, Victor Fuller; see also FOIA request F-2001-01210; request metadata only",A),access_date=DATE),
    ]
    organizations=[dict(key=P+"firm",canonical_name="Hockmeyer Brothers, Inc.",historical_name="Hockmeyer Brothers, Inc.",
                        aliases=["Hockmeyer Bros Inc"],organization_type="textile manufacturer",sector="business_and_industry",
                        city="Lowell",state_or_region="Massachusetts",country="United States",
                        normalization_notes="Waterhead Mills was the factory/department. Do not merge this corporation with the separately described Vertipile business.")]
    refs=[dict(source_key=P+k,support_type="context_only" if k=="index" else "supports")
          for k in ("index","industrial","lowell","foia")]
    link=P+"textile"
    return dict(bundle_version=VERSION,reviewer="Before OSS page 210 archival reviewer",sources=sources,organizations=organizations,
                person_updates=[dict(person_id=PERSON,identity_status="high_confidence",identity_evidence=IDENTITY,
                                     name_variants=["Victor Fuller Hockmeyer"],research_status="documented_prewar_employer_found",
                                     manual_review_required=True,archival_review_priority="high",next_action=NEXT)],
                research_attempts=[dict(key=P+"attempt",person_id=PERSON,source_adapter="manual_primary_source_review",
                                        query_text='Printed p. 210/24: "Victor F. Hockmeyer" and "Victor Fuller Hockmeyer"; CIA case log, dated Lowell directory, and industrial history.',
                                        query_variant_type="page210_corporate_identity_and_chronology",attempt_number=1,
                                        started_at=DATE+"T22:44:20-05:00",completed_at=DATE+"T22:46:22-05:00",
                                        outcome="source_reviewed",sources_reviewed=len(sources),research_notes=NOTE,
                                        next_action=NEXT,research_agent_version=VERSION)],
                affiliations=[dict(key=link,person_id=PERSON,organization_key=P+"firm",
                                   organization_name_as_found="Hockmeyer Brothers, Inc.",role_title="Textile company work; earlier title unverified",
                                   relationship_type="employment",date_precision="Company history places him at the firm by the 1936 mill purchase; hiring and end dates unknown",
                                   pre_oss_temporal_basis="documented_prewar",identity_confidence="high_confidence",
                                   claim_confidence="high",publication_status="published",source_quality=B,research_notes=NOTE,
                                   city="Lowell",state_or_region="Massachusetts",country="United States")],
                claims=[dict(key=P+"textile-claim",person_id=PERSON,affiliation_key=link,claim_type="other_pre_oss_affiliation",
                             claim_text="Lowell's industrial history places Victor Hockmeyer at the textile company Hockmeyer Brothers, Inc. by its 1936 mill purchase.",
                             evidence_paraphrase=NOTE,identity_match_assessment=IDENTITY,temporal_assessment=NOTE,
                             source_quality=B,claim_confidence="high",publication_status="published",match_notes=IDENTITY,sources=refs)])


if __name__=="__main__":
    bundle=build()
    EvidenceBundle.model_validate(bundle)
    OUTPUT.write_text(json.dumps(bundle,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
