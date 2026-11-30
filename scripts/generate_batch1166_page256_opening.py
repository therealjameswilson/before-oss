"""Document Konomi’s newspaper work and Koren’s academic and government roles."""
import argparse
from contextlib import closing
from datetime import datetime
import json
from pathlib import Path
import sqlite3

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1061_bundle import sources as official
from scripts.generate_batch1064_opening_bundle import A, B, ROOT, source
from scripts.generate_batch1138_page228_army import C, DATE
from scripts.generate_batch1160_page250_documentary import supplied_organization
from scripts.generate_batch1163_page253_documentary import result

P = "b1166-p256-opening-"
OUT = ROOT / "research/evidence-page256-opening_batch-1166_2026-11-30.json"
REVIEWER = "Before OSS: archival review of Ujinobu Konomi and William Koren, Jr."
TANAKA = "https://digicoll.lib.berkeley.edu/record/171843/files/cubanc6714_b313w01_0095.pdf#page=9"
PC = "https://downloads.densho.org/ddr-pc-52/ddr-pc-52-32-mezzanine-a2769e5651.pdf#page=8"
SENATE = "https://www.govinfo.gov/content/pkg/GPO-CRECB-1948-pt2/pdf/GPO-CRECB-1948-pt2-16.pdf#page=65"


def build(db, started, completed):
    if datetime.fromisoformat(completed)<datetime.fromisoformat(started):
        raise ValueError("Review end must follow its beginning.")
    idx,*_=official()
    docs = [
        dict(idx,key=P+"index",stable_url=idx["stable_url"]+"#page=256",
             archival_identifier="RG 226, Entry A1-224, Boxes 416–417",locator="Printed p. 256, rows 11 and 41"),
        dict(source(P+"tanaka",TANAKA,"Togo Tanaka: prewar Japanese-language newspaper staff","Togo Tanaka",
                    "Bancroft Library, University of California, Berkeley",None,
                    "Typed chapter III, p. 9; employment in the Kashu Mainichi and Rafu Shimpo, USC graduation and departure for New York",B),
             archival_identifier="Japanese American Evacuation and Resettlement Study, BANC MSS 67/14 c, document 0095"),
        dict(source(P+"memoir",PC,"Moshi Moshi","Jin Konomi","Pacific Citizen / Densho Digital Repository",
                    "1980-09-19","Issue of September 19, p. 8; author recalls jobs at the two named Los Angeles papers",C),
             archival_identifier="ddr-pc-52-32"),
        source(P+"byline","https://digicoll.lib.berkeley.edu/record/115047/files/jan_19370809.pdf#page=3",
               "The Strange Story of Takeo Arishima","Ujinobu Konomi","The Japanese American News / University of California, Berkeley",
               "1937-08-09","Page E-4; published with full name as byline, not payroll evidence",C),
        source(P+"oss-memoir","https://www.pacificcitizen.org/1980/06/charles-kamayatsu-remembered-plus-the-jacl-convention-ahead/",
               "Remembrances of Joe Koide","Jin Konomi","Pacific Citizen",
               "1980-06-27","Original issue pp. 1, 8; the author describes his own membership in the 1944 OSS team",C),
        source(P+"koren-sfhs","https://www.societyforfrenchhistoricalstudies.net/william-koren-jr",
               "William Koren, Jr.",None,"Society for French Historical Studies",None,
               "Memorial biography, early teaching and transition into the Coordinator of Information then wartime government work",B),
        source(P+"senate",SENATE,"Congressional Record, Senate, March 12, 1948",
               "United States Congress","Government Printing Office / GovInfo","1948-03-12",
               "Printed pp. 2672–2673; professional service résumé for William Koren, Jr.",A),
        dict(source(P+"perlman","https://assets.cambridge.org/97813165/11817/excerpt/9781316511817_excerpt.pdf",
                    "Contesting France: Intelligence and US Foreign Policy in the Early Cold War, Introduction",
                    "Susan McCall Perlman","Cambridge University Press","2023",
                    "Introduction and note 1; Koren and his October 30, 1944 OSS report",C),
             archival_identifier="Underlying record: RG 226, Intelligence Reports, Box 1162, File 102671"),
    ]
    existing = {
        "rafu":("5aea30dc-42b3-5244-a175-c4e9730a3567","Rafu Shimpo"),
        "usc":("3a1936cb-bf94-5240-a045-2377eae7ed4d","University of Southern California"),
        "princeton":("ad6bb38c-850a-50e4-b092-d33163c93875","Princeton University"),
        "harvard":("45ddf347-21c6-59f5-a8ae-517418adf941","Harvard University"),
        "wells":("1b69207d-49be-5c1b-be71-9f777cd86772","Wells College"),
        "fpa":("a454df0d-8adb-50ba-81cf-b4da2bbfae73","Foreign Policy Association"),
        "coi":("0b83aa42-d805-5c8a-bf39-fdf29c36b719","Office of the Coordinator of Information"),
        "state":("4d2fbb5f-218d-5445-b7b3-4c2fd22f0286","United States Department of State"),
    }
    orgs = [dict(supplied_organization(db,k,*v),key=P+k) for k,v in existing.items()]
    for k,n,city,note in (
        ("kashu","Kashu Mainichi","Los Angeles","Distinct historical Japanese-language California daily, not Rafu Shimpo."),
        ("jan","The Japanese American News","San Francisco","Historical publication venue shown in the byline. No employment relation is inferred."),
    ):
        orgs.append(dict(key=P+k,canonical_name=n,historical_name=n,organization_type="newspaper",sector="journalism_and_media",
                         city=city,state_or_region="California",country="United States",normalization_notes=note))
    cases = {
        11: ("3927dd3c-9321-56e5-9c38-542dd096c9e9","Ujinobu Konomi",416,["Jin Konomi"],
             "Tanaka and the signed 1937 byline spell out Ujinobu Konomi. The same unusually specific sequence of Japanese-section newspaper jobs appears in Jin Konomi’s own column, and his separate first-person recollection confirms his later OSS work.",
             "Box 416: identify a post-1939 New York employer and first OSS effective date. Do not treat the Los Angeles work as the immediate predecessor.",
             ("oss-memoir",),[
            result("rafu","Rafu Shimpo","Japanese-section editorial staff","employment","high",B,
                "1930s before leaving Los Angeles; final day unknown","documented_prewar",
                "Konomi moved from Kashu Mainichi to editorial work on the Japanese section of Rafu Shimpo.",
                "Both Tanaka and Konomi describe this second paper. Tanaka reports that he left the Los Angeles newspaper scene in 1939. Neither source establishes the job held immediately before the wartime assignment.",
                ("tanaka","memoir"),field="named",location=("Los Angeles","California","United States")),
            result("kashu","Kashu Mainichi","Japanese-section reporter and editorial worker","employment","high",B,
                "Earlier 1930s employment, before Rafu Shimpo","documented_prewar",
                "Konomi worked first at Kashu Mainichi in its Japanese section, combining reporting and editorial work.",
                "His signed reminiscence and Tanaka’s manuscript agree on the first newspaper. Exact start and end dates are not asserted.",
                ("tanaka","memoir"),field="named",location=("Los Angeles","California","United States")),
            result("jan","The Japanese American News","Contributing author","professional_affiliation","high",C,
                "August 9, 1937 issue","documented_prewar",
                "The Japanese American News printed an article by Ujinobu Konomi in its August 9, 1937 issue.",
                "The signed byline proves publication but not employment by this separate newspaper.",
                ("byline",),start="1937-08-09",end="1937-08-09"),
            result("usc","University of Southern California","Student","student","high",B,
                "Graduation reported before wartime service; year not established","documented_prewar",
                "Tanaka records that Konomi graduated from the University of Southern California.",
                "The source identifies university study, not employment or an exact degree year.",
                ("tanaka",)),
        ]),
        41: ("9a1ac8e7-e06a-53b9-9ce7-3ceec58b36ff","William Koren",417,["William Koren, Jr."],
             "The congressional résumé, the Society’s memorial and the historian’s citation of his 1944 OSS report link the same career. The index omits Jr.; the documented wartime history distinguishes this person from the earlier Princeton namesake.",
             "Box 417: verify whether the June 1942 transition went directly from COI to OSS or was interrupted by a State Department assignment. Request the first OSS day, military detail and the precise Wells appointment dates.",
             ("perlman",),[
            result("coi","Office of Coordinator of Information","Assistant to the director of research","government_assignment","high",A,
                "1941–1942; exact transfer day and initial OSS attachment unknown","documented_prewar",
                "Koren served on the research staff of the Coordinator of Information in 1941–42.",
                "The federal résumé and memorial agree on this predecessor agency. Neither proves a direct personal transfer into OSS or dates his first attachment.",
                ("senate","koren-sfhs"),("perlman",),start="1941",end="1942",location=("Washington","District of Columbia","United States")),
            result("state","Department of State","Divisional assistant","government_assignment","medium",A,
                "1942–43; sequence relative to first OSS attachment uncertain","temporal_relation_uncertain",
                "The 1948 federal résumé records a 1942–43 State Department assignment as divisional assistant.",
                "The 1944 report places him in OSS by then, but does not establish that no earlier OSS appointment preceded or overlapped the State Department work.",
                ("senate",),("perlman",),start="1942",end="1943"),
            result("princeton","Princeton University","History instructor","employment","high",A,
                "Documented 1935–36 and 1939–41","documented_prewar",
                "Koren taught history at Princeton in 1935–36 and again in 1939–41.",
                "The federal résumé gives both teaching periods; the memorial independently documents the latter one. Do not use a single continuous date range.",
                ("senate","koren-sfhs"),field="named",location=("Princeton","New Jersey","United States")),
            result("harvard","Harvard University","Assistant professor of history","employment","high",A,
                "1937–38","documented_prewar",
                "The federal résumé names Harvard as the employer for Koren’s assistant professorship in history.",
                "This is a separately documented teaching appointment, not an inference from his earlier graduate study.",
                ("senate",),start="1937",end="1938",field="named"),
            result("wells","Wells College","Assistant professor of history and government","employment","medium",A,
                "Listed beginning in 1941; no end date or relation to the COI appointment shown","documented_prewar",
                "The federal résumé lists a 1941 appointment in history and government at Wells College.",
                "The résumé does not show whether his time there overlapped government recruitment, and the memorial only specifies departure from Princeton. It is not marked the last civilian job.",
                ("senate",),("koren-sfhs",),start="1941",field="named"),
            result("fpa","Foreign Policy Association","Research staff member","employment","high",A,
                "1934–35","documented_prewar",
                "The 1948 federal résumé lists Koren as a member of the Foreign Policy Association’s research staff.",
                "The earlier research work is dated separately from teaching and wartime assignments.",
                ("senate",),start="1934",end="1935",field="named"),
        ]),
    }
    affiliations,claims,updates,attempts = [],[],[],[]
    for row,(pid,name,box,variants,match,follow,extra,records) in cases.items():
        found = db.execute("""
            SELECT p.person_id,p.display_name,s.box_number,p.research_status,p.research_attempt_number
            FROM source_records s JOIN person_source_links l USING(source_record_id)
            JOIN person_entities p USING(person_id) WHERE s.source_page=256 AND s.source_row_number=?
        """,(row,)).fetchone()
        if found!=(pid,name,box,"not_started",0):
            raise ValueError(f"Recheck p. 256/{row}.")
        keys = {"index",*extra}
        for j,d in enumerate(records,1):
            key=P+f"{row}-{j}"
            keys.update((*d["support"],*d["context"]))
            city,region,country=d["location"]
            visible="published" if d["grade"]=="high" else "publish_qualified"
            affiliations.append(dict(key=key,person_id=pid,organization_key=P+d["org"],organization_name_as_found=d["as_found"],
                employer_name_status=d["field"],role_title=d["role"],relationship_type=d["kind"],start_date=d["start"],
                end_date=d["end"],date_precision=d["precision"],city=city,state_or_region=region,country=country,
                pre_oss_temporal_basis=d["basis"],identity_confidence="high_confidence",
                claim_confidence=d["grade"],source_quality=d["quality"],publication_status=visible,research_notes=d["timing"]))
            claims.append(dict(key=key+"-claim",person_id=pid,affiliation_key=key,claim_type="other_pre_oss_affiliation",
                claim_text=d["statement"],evidence_paraphrase=d["statement"],identity_match_assessment=match,match_notes=match,
                temporal_assessment=d["timing"],source_quality=d["quality"],claim_confidence=d["grade"],publication_status=visible,
                sources=[dict(source_key=P+k) for k in d["support"]]+[dict(source_key=P+k,support_type="context_only") for k in d["context"]]))
        updates.append(dict(person_id=pid,identity_status="high_confidence",identity_evidence=match,name_variants=variants,
            research_status="documented_prewar_employer_found",manual_review_required=True,archival_review_priority="medium",next_action=follow))
        attempts.append(dict(key=P+f"attempt-{row}",person_id=pid,source_adapter="manual_primary_source_review",
            attempt_number=1,started_at=started,completed_at=completed,
            query_text=f"{name}: exact and variant names; official records, employment, wartime chronology and institutional sources.",
            query_variant_type="institutional_and_temporal_review",outcome="source_reviewed",sources_reviewed=len(keys),
            research_notes=match,rejection_reasons="Later and/or overlapping service does not establish an immediate prior affiliation.",
            next_action=follow,research_agent_version=P+"v1"))
    return dict(bundle_version=P+"v1",reviewer=REVIEWER,sources=[dict(d,access_date=DATE) for d in docs],
                organizations=orgs,affiliations=affiliations,claims=claims,person_updates=updates,research_attempts=attempts)


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--database",type=Path,required=True)
    parser.add_argument("--started",required=True)
    parser.add_argument("--completed",required=True)
    args=parser.parse_args()
    with closing(sqlite3.connect(args.database.resolve().as_uri()+"?mode=ro&immutable=1",uri=True)) as db:
        b=build(db,args.started,args.completed)
    EvidenceBundle.model_validate(b)
    OUT.write_text(json.dumps(b,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
