"""Save reviewed teaching, education and wartime identity evidence for p. 263."""
import argparse
from contextlib import closing
from datetime import datetime
import json
from pathlib import Path
import sqlite3

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1061_bundle import sources as official
from scripts.generate_batch1064_opening_bundle import A, B, ROOT, source
from scripts.generate_batch1138_page228_army import C
from scripts.generate_batch1160_page250_documentary import supplied_organization
from scripts.generate_batch1163_page253_documentary import result
from scripts.generate_batch1166_page256_documentary import assemble

P = "b1173-p263-opening-"
OUT = ROOT / "research/evidence-page263-opening_batch-1173_2026-11-30.json"


def build(db, started, completed):
    if datetime.fromisoformat(completed) < datetime.fromisoformat(started):
        raise ValueError("Review end must follow its beginning.")
    idx,*_ = official()
    docs = [
        dict(idx,key=P+"index",stable_url=idx["stable_url"]+"#page=263",
             archival_identifier="RG 226, Entry A1-224, Boxes 427–428",locator="Printed p. 263; protected fields withheld"),
        source(P+"lalich-obit","https://airforceescape.org/wp-content/uploads/2014/08/July-2001.pdf#page=32",
               "Nick Lalich led a OSS rescue team",None,"Air Forces Escape & Evasion Society, Communications",
               "2001-07","Printed p. 31, prewar industrial arts teaching and Signal Corps recruitment pathway; university name disagrees with institutional record",C),
        dict(source(P+"lalich-1946","https://www.reaganlibrary.gov/public/2022-06/40-302-12010044-OA11518-007-2019.pdf#page=34",
                    "News clippings on Nick Lalich, March 28, 1946",None,"Ronald Reagan Presidential Library",
                    "1946-03-28","PDF image 34; East Technical High School and Ohio University athletics; Kennard job in 1946, not dated to prewar years",C),
             archival_identifier="OA11518-007-2019, PDF image 34"),
        source(P+"lalich-ohio","https://ohiobobcats.com/sports/2021/5/13/information-hall-of-fame-index",
               "Kermit Blosser Ohio Athletics Hall of Fame",None,"Ohio University Athletics",None,
               "Inductee list identifies Nick Lalich, Ohio University class of 1938, men’s basketball",B),
        source(P+"lahmer","https://www.washingtonpost.com/local/obituaries/marilyn-judge-history-teacher/2012/03/27/gIQAZDhmeS_story.html",
               "Marilyn Judge, history teacher",None,"The Washington Post","2012-03-27",
               "Career paragraph names Marilyn Lahmer, her 1944 Smith degree and subsequent OSS work",C),
        dict(source(P+"lallou-board","https://www.archives.gov/files/research/jfk/releases/104-10165-10120.pdf#page=167",
                    "OSS awards board records: Louis Lallou",None,"National Archives, JFK Records Collection",
                    None,"PDF image 167 and following, wartime cooperation; not a civilian work history or proof of formal transfer",A),
             archival_identifier="104-10165-10120"),
    ]
    existing = {"ohio":("7bd87904-7d16-5e3b-9af7-596d7395420b","Ohio University"),
                "smith":("8c458c45-c94a-5e4a-b1a9-693a91d9cb0c","Smith College"),
                "signal":("37fe0e48-9745-5a0a-8e04-6be9bc7c5c91","United States Army Signal Corps")}
    orgs=[dict(supplied_organization(db,k,*v),key=P+k) for k,v in existing.items()]
    orgs.append(dict(key=P+"east",canonical_name="East Technical High School",historical_name="East Technical High School",
                     organization_type="secondary school",sector="academia_and_research",city="Cleveland",
                     state_or_region="Ohio",country="United States",
                     normalization_notes="School named in the 1946 account of his earlier student athletics, not a teaching placement."))
    cases = {
        16: ("Marilyn Lahmer",427,"not_started",0,"high_confidence","completed",["Marilyn Lahmer Judge"],
             "The obituary directly connects the distinctive original name Marilyn Lahmer with wartime OSS civilian work and dates her Smith degree. It does not provide the effective appointment date or a preceding payroll history.",
             "Box 427 and Smith College archives: verify the appointment and graduation chronology, and look for any earlier paid employment. Do not attribute her postwar teaching to the pre-OSS period.",
             (),[
                 result("smith","Smith College","Political science student","student","high",C,
                        "1944 degree; exact OSS employment date unreported","documented_prewar",
                        "The published career notice names Marilyn Lahmer as a 1944 Smith College graduate and links her college French study to later OSS work.",
                        "Smith was an educational affiliation, not an employer. The notice does not exclude an intervening role or give the exact date she reported to OSS.",
                        ("lahmer",),end="1944",location=("Northampton","Massachusetts","United States")),
             ]),
        36: ("Nick A Lalich",428,"not_started",0,"high_confidence","occupation_only_found",["Nick Lalich"],
             "The initialized name and commissioned Army service are independently corroborated in wartime-career coverage and the 1946 clipping. The university identifies its class of 1938 basketball player. The 1946 teaching placement cannot establish the earlier school.",
             "Box 428: compare the original Signal Corps transfer orders and prewar school payroll. Seek district personnel rosters before assigning a specific school. Do not backdate Kennard from its 1946 observation.",
             (),[
                 result("signal","Signal Corps","Army Signal Corps officer","military_assignment","high",C,
                        "WWII prior to OSS recruitment; effective dates not fixed by the notice","explicit_immediate",
                        "A career account describes Lalich entering Army service as a Signal Corps officer and subsequently being recruited into OSS.",
                        "The source describes the branch before recruitment, not the exact unit, order date, or end of military service.",
                        ("lalich-obit",),("lalich-1946",),immediate=True),
                 result(None,None,"Industrial arts teacher","employment","high",C,
                        "Described shortly before U.S. entry into the war; no school or payroll dates named","documented_prewar",
                        "The career account identifies Lalich as an industrial arts teacher in Cleveland before U.S. entry into World War II.",
                        "The prewar school is unnamed. A 1946 interview names Kennard Junior High School only in the present tense; it cannot identify the earlier school.",
                        ("lalich-obit",),("lalich-1946",),field="unnamed",location=("Cleveland","Ohio","United States")),
                 result("ohio","Ohio University","Undergraduate student; basketball player","student","high",B,
                        "Class of 1938; university athletics in 1936–38","documented_prewar",
                        "Ohio University lists Nick Lalich with the class of 1938; the 1946 profile independently documents his basketball years there.",
                        "The later obituary gives Ohio State University, but the institution’s own roster and the near-contemporary clipping support Ohio University. No payroll, precise degree title or later university attendance date is assumed.",
                        ("lalich-ohio","lalich-1946"),("lalich-obit",),end="1938",location=("Athens","Ohio","United States")),
                 result("east","East Technical High School","Secondary school student","student","high",C,
                        "Before his Ohio University years; precise school years not stated","documented_prewar",
                        "A near-contemporary press profile puts Lalich’s basketball at East Technical High School before his Ohio University years.",
                        "Earlier attendance, not a degree or teaching appointment at that school.",
                        ("lalich-1946",),location=("Cleveland","Ohio","United States")),
             ]),
        40: ("Louis Lallou",428,"not_started",0,"high_confidence","requires_archival_review",None,
             "The OSS awards board names Louis Lallou and describes specific wartime assistance, a corroboration of the unusual name in the index. The board’s comments on a group of French participants do not give Lallou’s earlier employer, a dated predecessor role, or a formal employment relationship.",
             "Box 428: identify the earlier civilian position and dates of any independent French affiliation. Distinguish assistance and commendation from formal OSS employment.",
             ("lallou-board",),[]),
    }
    bundle=assemble(db,started,completed,docs,orgs,cases,prefix=P,page=263,
                    reviewer="Before OSS: period press, college and awards-board comparisons")
    return bundle


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--database",type=Path,required=True)
    parser.add_argument("--started",required=True)
    parser.add_argument("--completed",required=True)
    args=parser.parse_args()
    with closing(sqlite3.connect(args.database.resolve().as_uri()+"?mode=ro&immutable=1",uri=True)) as db:
        bundle=build(db,args.started,args.completed)
    EvidenceBundle.model_validate(bundle)
    OUT.write_text(json.dumps(bundle,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
