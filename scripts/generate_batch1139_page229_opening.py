"""Replay the opening documentary reviews on printed page 229."""

import json

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1061_bundle import sources as official
from scripts.generate_batch1064_opening_bundle import A, B, ROOT, organization
from scripts.generate_batch1138_page228_army import C, DATE, material as source

P = "b1139-p229-opening-"
OUTPUT = ROOT / "research/evidence-page229-opening_batch-1139_2026-11-30.json"
HELEN = "3a92d494-c772-5f63-baac-43356729f6cf"
JARMAN = "6e2d37a5-aab4-5827-8eef-8a1cfb286a82"
JASZI_MATCH = (
    "The Washington Post and the Town of Somerset's Town Journal both identify Helen H. Jaszi as an OSS analyst and "
    "describe the same Wisconsin education and New York WPA work preceding her 1942 move to Washington. "
    "The town account names her Heinemann birth family, useful for locating pre-1943 records."
)
JARMAN_MATCH = (
    "The official CIA history ties Fontaine Jarman to OSS and specifically cites his personnel file in Box 370. "
    "The Army history names Lt. Fontaine Jarman Jr. on the same team. The North Carolina medical board's entry "
    "expands the G. and supplies the same Junior suffix but does not date his schooling."
)


def ref(k, **extra):
    return dict(source_key=P+k, **extra)


def build():
    index, _, _, _ = official()
    sources = [dict(index,key=P+"index",access_date=DATE,archival_identifier="RG 226, Entry A1-224, Boxes 370–371",
                    locator="Printed p. 229; names and grades visually compared; row and box noted per claim")]
    docs = (
        ("post","https://www.washingtonpost.com/archive/local/2007/03/16/obituaries/0b5cd001-f9e4-4309-aeb0-2878289b2777/",
         "Obituaries: Helen H. Jaszi",None,"The Washington Post","2007-03-16",
         "Helen H. Jaszi subsection; Carroll, Wisconsin, WPA and 1942 OSS chronology",C),
        ("somerset","https://cms2.revize.com/revize/somerset/Documents/Communications/Town%20Journal/2007/March%202007%20Journal.pdf#page=8",
         "Economist, editor, activist and historian Helen Jaszi",None,"Town Journal, Town of Somerset","2007-03-19",
         "Vol. 51, March 2007, printed pp. 8–9 (physical pp. 8–9); identifies the 1940 move to New York, WPA work and 1942 OSS transition",B),
        ("cia-jarman","https://www.cia.gov/resources/csi/static/Fighting-Doctors-of-OSS.pdf#page=16",
         "The Fighting Doctors of the Office of Strategic Services","Dr. Lester E. Bush; edited by Randy P. Burkett",
         "Studies in Intelligence, Central Intelligence Agency","2018-09",
         "Vol. 62 no. 3, pp. 44–45 and endnote 15, printed p. 48 (physical p. 16); cites Jarman's OSS personnel file in Box 370",A),
        ("army-jarman","https://www.dvidshub.net/news/451316/operation-magpie-liberates-allied-prisoners-china-17-aug-1945",
         "Operation MAGPIE Liberates Allied Prisoners in China","Lori Stewart",
         "U.S. Army Intelligence Center of Excellence / Defense Visual Information Distribution Service","2023-08-14",
         "Team roster paragraph identifies Lt. Fontaine Jarman Jr. in August 1945",A),
        ("medical-board","https://www.ncmedboard.org/images/uploads/minutes_uploads/JANUARY_20-22_1952.pdf#page=19",
         "Board meeting minutes, January 20–22, 1952","North Carolina Board of Medical Examiners",
         "North Carolina Medical Board","1952-01",
         "Physical p. 19; Fontaine Graham Jarman Jr., Medical College of Virginia. No attendance date or employer.",A),
    )
    sources.extend(dict(source(*line),key=P+line[0]) for line in docs)
    orgs = [
        dict(key=P+"wpa",organization_id="86c97558-d99b-52e9-808b-5ed74a87536a",
             canonical_name="Works Progress Administration",historical_name="Works Progress Administration (WPA)",
             organization_type="federal relief and public works agency",sector="federal_government",country="United States",
             aliases=["WPA","Work Projects Administration"],active_dates="1935-1943",
             normalization_notes="Established as the Works Progress Administration in 1935; renamed Work Projects Administration in 1939. The cited period name is retained per affiliation."),
        dict(key=P+"wisconsin",organization_id="8ee65218-102f-5434-96d1-b015ab60f5b2",
             canonical_name="University of Wisconsin",historical_name="University of Wisconsin",
             organization_type="university",sector="academia_and_research",city="Madison",state_or_region="Wisconsin",
             country="United States",aliases=["UW-Madison"],
             normalization_notes="The 1943 institutional name is preserved; employment and student status remain distinct."),
        organization(P+"carroll","Carroll College","college",city="Waukesha",state_or_region="Wisconsin",
                     normalization_notes="The period name from the accounts is retained. This entry documents education only."),
    ]
    affiliations, claims = [], []
    records = (
        ("wpa","Works Progress Administration","Labor economist","employment",None,
         "1940 move to New York and 1942 OSS move; employer tenure endpoints unknown",
         "Helen H. Jaszi was a labor economist for the WPA in New York before moving to Washington for OSS work in 1942.",
         "The Town Journal places the New York move in 1940 and the Washington and OSS move in 1942. The Washington Post names the Works Progress Administration and confirms the sequence.",
         "The WPA role is earlier than her 1942 OSS position. The exact WPA appointment and departure dates and any intervening role are not independently established.",
         "New York","New York"),
        ("wisconsin","University of Wisconsin, Madison","Graduate student in economics","student",None,
         "Before the 1940 New York move; attendance dates unknown",
         "Jaszi did graduate work in economics at the University of Wisconsin in Madison before moving to New York.",
         "The two biographical accounts place graduate economics study before the move. Neither identifies a degree or campus employment.",
         "Education preceded the 1940 move. No exact enrollment term or degree is asserted.","Madison","Wisconsin"),
        ("carroll","Carroll College","Undergraduate student","student",None,
         "Before the 1940 New York move; graduation year unknown",
         "Jaszi earned her undergraduate degree from Carroll College in Waukesha, Wisconsin.",
         "The Town Journal reports a B.A.; the other obituary also confirms graduation from Carroll College.",
         "The two accounts sequence the degree before graduate work and the 1940 move. They do not give a graduation year or a prior job at the college.",
         "Waukesha","Wisconsin"),
    )
    for tag, name, role, relation, start, precision, statement, paraphrase, timing, city, state in records:
        key = P+"role-"+tag
        extra = {"employer_name_status":"named","occupation":role} if relation=="employment" else {}
        affiliations.append(dict(key=key,person_id=HELEN,organization_key=P+tag,organization_name_as_found=name,
                                 role_title=role,relationship_type=relation,start_date=start,date_precision=precision,
                                 city=city,state_or_region=state,country="United States",pre_oss_temporal_basis="documented_prewar",
                                 immediate_pre_oss=False,last_civilian_pre_service=False,claim_confidence="high",
                                 identity_confidence="high_confidence",source_quality=B,publication_status="published",
                                 research_notes=timing,**extra))
        claims.append(dict(key=key+"-claim",person_id=HELEN,affiliation_key=key,claim_type="other_pre_oss_affiliation",
                           claim_text=statement,evidence_paraphrase=paraphrase,identity_match_assessment=JASZI_MATCH,
                           match_notes=JASZI_MATCH,temporal_assessment=timing,source_quality=B,claim_confidence="high",
                           publication_status="published",sources=[ref("post"),ref("somerset"),
                           ref("index",support_type="context_only",locator_override="Printed p. 229/32, Box 371")]))
    people, attempts = [], []
    for row,pid,status,identity,names,query,result,limit,action,n in (
        (32,HELEN,"documented_prewar_employer_found",JASZI_MATCH,["Helen H. Jaszi","Helen Heinemann"],
         "Helen H. Jaszi, Helen Jaszi and Helen Heinemann; civilian OSS, Carroll, Wisconsin and WPA labor-economist chronology.",
         "The two accounts document New York WPA work before her 1942 OSS analyst appointment, and two earlier student affiliations.",
         "Potentially immediate, but the exact WPA departure and OSS accession chronology are not independently documented. Later agencies and employers excluded.",
         "Review Box 371 for the dated WPA separation and OSS appointment; search period WPA employment and university records under Heinemann.",3),
        (22,JARMAN,"requires_archival_review",JARMAN_MATCH,["Fontaine Graham Jarman Jr."],
         "Fontaine G. Jarman, Fontaine Jarman Jr., Fontaine Graham Jarman Jr.; CIA personnel-file citation, Army service and period medical college inquiry.",
         "The official historical accounts verify the indexed wartime identity and file box. The 1952 board minutes name the medical college without dates.",
         "No medical-college attendance or pre-OSS practice dates established; neither postwar licensure nor a similar senior name yields an earlier role.",
         "Review Box 370 for the earliest service and recruitment record, then verify any pre-OSS occupation or education from a dated institutional record.",4),
    ):
        people.append(dict(person_id=pid,identity_status="high_confidence",identity_evidence=identity,name_variants=names,
                           research_status=status,archival_review_priority="medium",manual_review_required=True,next_action=action))
        attempts.append(dict(key=P+f"attempt-{row}",person_id=pid,source_adapter="manual_primary_source_review",
                             attempt_number=1,started_at=DATE+"T05:36:00-05:00",completed_at=DATE+"T05:39:00-05:00",
                             query_text=f"Printed p. 229/{row}: {query}",query_variant_type="documentary_chronology",
                             outcome="source_reviewed",sources_reviewed=n,research_notes=result,rejection_reasons=limit,
                             next_action=action,research_agent_version=P+"v1"))
    return dict(bundle_version=P+"v1",reviewer="Before OSS page 229 opening reviewer",sources=sources,organizations=orgs,
                affiliations=affiliations,claims=claims,person_updates=people,research_attempts=attempts)


if __name__ == "__main__":
    bundle=build()
    EvidenceBundle.model_validate(bundle)
    OUTPUT.write_text(json.dumps(bundle,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
