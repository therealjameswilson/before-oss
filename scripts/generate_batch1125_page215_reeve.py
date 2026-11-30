"""Replay Reeve Hoover's sourced civilian and Army chronology."""

import json

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1061_bundle import sources as official
from scripts.generate_batch1064_opening_bundle import A, B, ROOT, source

DATE = "2026-11-30"
P = "b1125-p215-reeve-"
PERSON = "118c41e5-dd24-5d7a-9d6b-b9978eeccb9a"
OUTPUT = ROOT / "research/evidence-page215-reeve-hoover_batch-1125_2026-11-30.json"
IDENTITY = ("The Yale obituary expands the name to Arthur Reeve Hoover and places him in the OSS in Washington "
            "in January 1944. Its wartime Army and major chronology independently agrees with the March 1944 "
            "OSS order naming Major Reeve Hoover, Cavalry. The uncommon indexed name and service agree.")
ACTION = ("Check Box 347 for an exact transfer order and the type and conclusion of the investment-firm relationship. "
          "Do not designate a last civilian employer from overlapping business, board and investment roles.")


def build():
    index, *_ = official()
    sources = [
        dict(index, key=P+"index", access_date=DATE, archival_identifier="RG 226, Entry A1-224, Box 347",
             locator="Printed p. 215/29"),
        dict(source(P+"yale","https://www.mindmapchannel.com/Obit/Yale%20Obit%201951-52.pdf",
                    "Obituary Record of Graduates of the Undergraduate Schools Deceased During the Year Ending June 30, 1952",
                    "Yale University","Yale University; digitized copy","1952",
                    "Printed p. 198, scanned PDF p. 198, Arthur Reeve Hoover; employment and wartime appointments",B),
             access_date=DATE),
        dict(source(P+"order","https://www.cia.gov/readingroom/docs/CIA-RDP13X00001R000100140007-2.pdf",
                    "Personnel Changes and Appointments for the Month of March 1944",
                    "Office of Strategic Services","CIA FOIA Electronic Reading Room","1944-03",
                    "Special Order 44, supplement 1, March 11; Major Reeve Hoover, Cavalry",A),
             access_date=DATE,document_number="CIA-RDP13X00001R000100140007-2"),
    ]
    rows = [
        ("columbia","Columbia Title Insurance Co.","title insurer","finance_and_banking","Worked for the title insurer; role not stated",
         "employment",None,None,"The obituary places work for the insurer before the 1922–26 mortgage partnership; "
         "it does not specify a job title or exact dates.",False),
        ("mortgage","Hoover & Davidson, Inc.","mortgage business","finance_and_banking","Partner",
         "professional_affiliation","1922","1926","The obituary documents a partnership in real-estate mortgages. "
         "It does not state whether the partnership constituted salaried employment.",False),
        ("clarke","Clarke, Sinsabaugh & Co.","investment counsel firm","finance_and_banking","Investment counsel affiliation",
         "professional_affiliation","1936","1942","The obituary describes an association with the investment counsel firm, "
         "not a stated job title or salary. The scanned page confirms the spelling Sinsabaugh.",False),
        ("dominion","Dominion Minerals, Inc.","minerals company","business_and_industry","Vice president and director",
         "professional_affiliation","1939","1939","The obituary dates the corporate role to 1939 without fixing "
         "the length of tenure or establishing a payment relationship.",False),
        ("armored","Armored School, Fort Knox","military school","military","Senior instructor in combat intelligence, Tactics Department",
         "military_assignment",None,None,"The obituary places this assignment after duty ending in November 1943 and directly "
         "before the reported OSS assignment in January 1944. Exact transfer day is not stated.",True),
    ]
    orgs, affiliations, claims = [], [], []
    for key, name, kind, sector, title, relationship, start, end, timing, immediate in rows:
        full = P+key
        orgs.append(dict(key=full,canonical_name=name,historical_name=name,organization_type=kind,sector=sector,
                         **({"country":"United States","state_or_region":"Kentucky"} if immediate else {})))
        affiliations.append(dict(key=full,person_id=PERSON,organization_key=full,organization_name_as_found=name,
                                 role_title=title,relationship_type=relationship,start_date=start,end_date=end,
                                 date_precision="Army chronology bounded by months; exact dates unstated" if immediate else
                                 ("Year range or observed year from the alumni record" if start else "Approximate sequence only"),
                                 immediate_pre_oss=immediate,last_civilian_pre_service=False,
                                 pre_oss_temporal_basis="strongly_date_bounded" if immediate else "documented_prewar",
                                 identity_confidence="high_confidence",claim_confidence="high",source_quality=B,
                                 publication_status="published",research_notes=timing,
                                 **({"employer_name_status":"named"} if relationship=="employment" else {})))
        claims.append(dict(key=full+"-claim",person_id=PERSON,affiliation_key=full,
                           claim_type="immediate_pre_oss_affiliation" if immediate else "other_pre_oss_affiliation",
                           claim_text=f"{title} — {name}. {timing}",evidence_paraphrase=timing,
                           identity_match_assessment=IDENTITY,temporal_assessment=timing,match_notes=IDENTITY,
                           source_quality=B,claim_confidence="high",publication_status="published",
                           sources=[dict(source_key=P+k,support_type="supports" if k=="yale" else "context_only")
                                    for k in ("yale","order","index")]))
    update = dict(person_id=PERSON,identity_status="high_confidence",identity_evidence=IDENTITY,
                  research_status="verified_employer_found",next_action=ACTION,manual_review_required=True,
                  archival_review_priority="medium",name_variants=["Arthur Reeve Hoover"])
    attempt = dict(key=P+"attempt",person_id=PERSON,source_adapter="manual_primary_source_review",
                   query_text='"Reeve Hoover" OSS / cavalry / 1940–44 work; expanded Arthur Reeve Hoover; original Yale leaf and OSS order.',
                   query_variant_type="page215_oss_order_and_obituary",attempt_number=1,
                   started_at=DATE+"T00:47:15-05:00",completed_at=DATE+"T00:51:30-05:00",
                   outcome="source_reviewed",sources_reviewed=3,research_notes=IDENTITY+" "+ACTION,next_action=ACTION,
                   research_agent_version=P+"v1")
    return dict(bundle_version=P+"v1",reviewer="Before OSS page 215 opening reviewer",sources=sources,
                organizations=orgs,person_updates=[update],research_attempts=[attempt],affiliations=affiliations,claims=claims)


if __name__ == "__main__":
    bundle = build()
    EvidenceBundle.model_validate(bundle)
    OUTPUT.write_text(json.dumps(bundle,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
