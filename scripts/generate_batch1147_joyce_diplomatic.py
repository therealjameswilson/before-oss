"""Robert Prather Joyce's State Department assignments and entry into OSS."""

import json

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1061_bundle import sources as official
from scripts.generate_batch1064_opening_bundle import B, ROOT, source
from scripts.generate_batch1138_page228_army import C, DATE

P = "b1147-robert-p-joyce-"
PID = "c028d543-df09-5fe6-8a1e-d8dd33a1135c"
OUT = ROOT / "research/evidence-robert-p-joyce_batch-1147_2026-11-30.json"
MATCH = ("The indexed Robert P. Joyce agrees with Yale's Robert Prather Joyce papers, which explicitly connect that name "
         "with the Foreign Service and OSS. The contemporary Foreign Service Journal byline and posting announcement identify "
         "Robert P. Joyce; John C. Campbell independently identifies the same diplomat and OSS affiliation. The adjacent Richard-variant "
         "Army filing and unrelated Robert P. Joyce namesakes supply no evidence.")
NEXT = ("Check Box 384 intake and Yale MS 1901 for the last consular duty station and exact date of OSS entry. "
        "No original personnel folder or unpublished memoir has been examined.")


def ref(tag, **extra):
    return dict(source_key=P+tag, **extra)


def build():
    index = dict(official()[0],key=P+"index",access_date=DATE,
                 archival_identifier="RG 226, Entry A1-224, Box 384",locator="Printed p. 237/37, Robert P. Joyce")
    sources = [
        index,
        dict(source(P+"yale","https://ead-pdfs.library.yale.edu/3584.pdf#page=4",
                    "Guide to the Robert P. Joyce Papers","Manuscripts and Archives, Yale University Library",
                    "Yale University Library","2025-03-18","MS 1901, p. 4, Biographical / Historical; p. 6, Havana writings",B),
             archival_identifier="MS 1901"),
        source(P+"fsj1938","https://afsa.org/sites/default/files/fsj-1938-02-february_0.pdf#page=26",
               "The American Foreign Service Journal, February 1938","Editorial staff; byline Robert P. Joyce",
               "American Foreign Service Association","1938-02",
               "PDF images 26–27, printed pp. 92–93; Editors’ Column and News from the Department",C),
        source(P+"fsj1941","https://afsa.org/sites/default/files/fsj-1941-01-january_0.pdf",
               "News from the Department, The American Foreign Service Journal","Reginald P. Mitchell",
               "American Foreign Service Association","1941-01","Printed p. 23, Foreign Service Officers, Joyce reassignment",C),
        source(P+"fsj1943","https://afsa.org/sites/default/files/fsj-1943-07-july_0.pdf#page=57",
               "The Foreign Service Journal, July 1943","Editorial staff",
               "American Foreign Service Association","1943-07","Printed p. 387, Visitors, Robert Joyce from Habana",C),
        source(P+"campbell","https://www.trumanlibrary.gov/library/oral-histories/campbell",
               "Oral History Interview with John C. Campbell","John C. Campbell; Richard D. McKinzie",
               "Harry S. Truman Presidential Library and Museum",None,
               "Transcript pp. 138–140, Campbell recalls the Foreign Service officer and wartime OSS; identity context only",B),
        source(P+"koepfli","https://digital.archives.caltech.edu/collections/OralHistories/OH_Koepfli_J/",
               "Joseph Blake Koepfli Oral History Interview","Joseph Blake Koepfli",
               "Caltech Archives",None,"Transcript pp. 75–76, Belgrade post and later OSS service",B),
        dict(source(P+"entry210","https://www.archives.gov/files/iwg/declassified-records/rg-226-oss/entry-210.pdf#page=55",
                    "Records of the Office of Strategic Services, Entry 210","National Archives and Records Administration",
                    "National Archives and Records Administration",None,
                    "PDF image 55, Box 205, WN 08606, letter to Robert Joyce at the American Legation, Switzerland; context only",B),
             archival_identifier="RG 226, Entry 210, Box 205, WN 08606"),
    ]
    org = dict(key=P+"state",organization_id="613feed5-c272-5dde-b6a4-c31ba002c6af",
               canonical_name="United States Department of State",historical_name="Department of State",
               organization_type="federal executive department",sector="federal_government",country="United States",
               aliases=["U.S. Department of State","Foreign Service of the United States"],
               normalization_notes="Foreign Service commissions and overseas posts are modeled as government assignments, not private employment.")
    division = dict(key=P+"division",canonical_name="United States Department of State, Division of Current Information",
                    historical_name="Division of Current Information",aliases=["Division of Current Information, Department of State"],
                    organization_type="federal government division",sector="federal_government",city="Washington",country="United States",
                    normalization_notes="A historical division of the Department of State; kept separate from the broader Foreign Service appointment.")
    affs, claims = [], []
    for tag,label,role,start,end,precision,city,country,statement,timing,refs in (
        ("immediate","Foreign Service","U.S. Foreign Service officer","1928-06","1943-11",
         "Months for Foreign Service entry and resignation for OSS",None,None,
         "Yale's Joyce papers finding aid says he resigned from the U.S. Foreign Service and joined OSS in November 1943.",
         "The finding aid explicitly describes the transition and month. It lists Havana as the last named pre-OSS posting but "
         "does not date the last day at that post. This is not a claim that he transferred directly from Havana.",
         [ref("yale"),ref("campbell",support_type="context_only"),ref("entry210",support_type="context_only")]),
        ("current-information","Division of Current Information","Assigned to the Division of Current Information",
         "1938-02",None,"Documented by February 1938; start and end unknown","Washington","United States",
         "In February 1938 the Foreign Service Journal put Joyce on duty in State's Division of Current Information and carried a Robert P. Joyce departmental byline.",
         "The editorial notice is a dated observation before OSS existed. Preparing news for the journal is not separately marked as paid employment.",
         [ref("fsj1938"),ref("yale",support_type="context_only")]),
        ("belgrade","Foreign Service","Third Secretary and Consul, Belgrade","1938",None,
         "First posted in 1938 according to Yale; departure date not adopted","Belgrade","Yugoslavia",
         "Yale's finding aid places Joyce in Belgrade as Third Secretary and Consul in 1938, before his wartime OSS service.",
         "Campbell and Koepfli recall the posting. Campbell's later evacuation recollection is not used to date departure: a January 1941 "
         "publication already announced the Havana assignment. Belgrade is not marked as immediate.",
         [ref("yale"),ref("campbell",support_type="context_only"),ref("koepfli",support_type="context_only"),ref("fsj1941",support_type="context_only")]),
        ("havana","Foreign Service","Second Secretary, later Consul, Havana","1940",None,
         "Appointment year; arrival, consular change and last day at post not dated","Havana","Cuba",
         "Yale records a Havana appointment from 1940, first as Second Secretary and later as Consul; the January 1941 Foreign Service Journal announced the assignment.",
         "The announcement describes a planned interim stop in Bogotá, not proof of a completed posting. A 1943 notice still associates Joyce "
         "with Havana. Neither gives the end of the Havana appointment.",
         [ref("yale"),ref("fsj1941"),ref("fsj1943",support_type="context_only")]),
    ):
        key=P+tag
        immediate=tag=="immediate"
        quality=C if tag=="current-information" else B
        affs.append(dict(key=key,person_id=PID,organization_key=P+("division" if tag=="current-information" else "state"),organization_name_as_found=label,
                         role_title=role,relationship_type="government_assignment",start_date=start,end_date=end,
                         date_precision=precision,city=city,country=country,immediate_pre_oss=immediate,last_civilian_pre_service=False,
                         pre_oss_temporal_basis="explicit_immediate" if immediate else "documented_prewar",
                         identity_confidence="high_confidence",claim_confidence="high",source_quality=quality,
                         publication_status="published",research_notes=timing))
        claims.append(dict(key=key+"-claim",person_id=PID,affiliation_key=key,
                           claim_type="immediate_pre_oss_affiliation" if immediate else "other_pre_oss_affiliation",
                           claim_text=statement,evidence_paraphrase=statement,identity_match_assessment=MATCH,
                           temporal_assessment=timing,match_notes=MATCH,claim_confidence="high",source_quality=quality,
                           publication_status="published",sources=[ref("index",support_type="context_only"),*refs]))
    return dict(bundle_version=P+"v1",reviewer="Before OSS Foreign Service chronology reviewer",
                sources=[dict(s,access_date=DATE) for s in sources],organizations=[org,division],affiliations=affs,claims=claims,
                person_updates=[dict(person_id=PID,identity_status="high_confidence",identity_evidence=MATCH,
                                     name_variants=["Robert Prather Joyce"],research_status="completed",
                                     manual_review_required=False,archival_review_priority="medium",next_action=NEXT)],
                research_attempts=[dict(key=P+"initial-review",person_id=PID,source_adapter="manual_primary_source_review",
                                        attempt_number=1,started_at=DATE+"T09:02:00-05:00",completed_at=DATE+"T09:06:00-05:00",
                                        query_text="Robert P. Joyce, Robert Joyce, Robert Prather Joyce; Foreign Service, Belgrade, Havana, OSS; Yale, AFSA, NARA, Caltech and Truman Library.",
                                        query_variant_type="verified_diplomatic_chronology",outcome="source_reviewed",sources_reviewed=8,
                                        research_notes="Earlier State Department work and explicit immediate Foreign Service transition. "+MATCH,
                                        rejection_reasons="Do not assign modern namesakes, a proposed temporary posting, or a precise departure from Havana. No private employer is documented.",
                                        next_action=NEXT,research_agent_version=P+"v1")])


if __name__ == "__main__":
    bundle=build()
    EvidenceBundle.model_validate(bundle)
    OUT.write_text(json.dumps(bundle,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
