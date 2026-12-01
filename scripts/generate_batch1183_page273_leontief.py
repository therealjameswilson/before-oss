"""Checkpoint Leontief's documented, sometimes overlapping pre-OSS roles."""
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

P = "b1183-p273-leontief-"
OUT = ROOT / "research/evidence-page273-leontief_batch-1183_2026-11-30.json"
REVIEWER = "Before OSS: Leontief's documented international and concurrent American appointments"


def build(db,started,completed):
    if datetime.fromisoformat(completed)<datetime.fromisoformat(started):
        raise ValueError("Review end must follow its beginning.")
    idx,*_=official()
    docs=[
        dict(idx,key=P+"index",stable_url=idx["stable_url"]+"#page=273",
             archival_identifier="RG 226, A1-224, Box 446",locator="Printed p. 273/29: Wassily W. Leontief"),
        source(P+"harvard","https://news.harvard.edu/gazette/story/2002/11/faculty-of-arts-and-sciences-memorial-minute-3/",
               "Faculty of Arts and Sciences memorial minute: Wassily W. Leontief","Harvard Faculty of Arts and Sciences",
               "Harvard Gazette","2002-11","Opening biographical paragraphs: named economics department appointment",B),
        source(P+"harvard-date","https://www.harvard.edu/about/history/nobel-laureates/economic-sciences/",
               "Laureates in Economic Science","Harvard University","Harvard University",None,
               "Wassily W. Leontief subsection: dates joining the economics department to 1933",B),
        dict(source(P+"nber","https://www.nber.org/system/files/chapters/c4295/c4295.pdf#page=14",
                    "Report of the Directors of Research for the Year 1933","National Bureau of Economic Research",
                    "National Bureau of Economic Research","1934-02","PDF image 14: 1931–32 research associate before joining Harvard",A),
             archival_identifier="NBER chapter c4295"),
        source(P+"bls","https://www.bls.gov/opub/mlr/2001/06/art3full.pdf#page=3",
               "The Leontief–BLS partnership: a new framework for measurement","Martin C. Kohli","Monthly Labor Review / U.S. Bureau of Labor Statistics",
               "2001-06","PDF image 3, ‘The BLS-produced table for 1939’: agency hire in 1941",B),
        source(P+"marsh","https://www.bls.gov/opub/mlr/2005/06/art4full.pdf#page=4","BLS and the Marshall Plan: the forgotten story",
               "Solidelle F. Wasser and Michael L. Dolfman","Monthly Labor Review / U.S. Bureau of Labor Statistics","2005-06",
               "PDF image 4, 1941 Bureau staff unit based at Harvard under Leontief",B),
        source(P+"bollard","https://kclpure.kcl.ac.uk/ws/portalfiles/portal/128186764/The_Economics_of_the_Second_World_War_Seventy_Five_Years_On_.pdf#page=99",
               "Economists at war","Alan Bollard","CEPR / King’s College London Research Portal","2020",
               "Printed p. 89, PDF image 99: on leave from Harvard when joining OSS",C),
        dict(source(P+"memo","https://www.irwincollier.com/harvard-appointment-leontief-economics-instructor-1932/",
                    "Kenneth B. Murdock to A. Lawrence Lowell, 23 February 1932","Kenneth B. Murdock",
                    "Harvard University Archives; transcription by Irwin Collier","1932-02-23",
                    "Recommendation letter; economic research at Kiel, railway planning in China, and NBER appointment",A),
             archival_identifier="Harvard University Archives, UAI.5.160, Box 301, Folder 676"),
        source(P+"auto","https://mail.copsmodels.com/webhelp/viewhar/hc_leontief2.htm",
               "Short Autobiography of Leontief","Wassily Leontief","Centre of Policy Studies (transcription)",None,
               "Early appointments: Kiel institute, interrupted in 1929 by a railway ministry assignment in China",C),
        source(P+"kiel","https://www.ifw-kiel.de/fileadmin/Dateiverwaltung/Media/Communication_Center/Documents/WWC-Chronik_100.pdf#page=16",
               "Der Weltwirtschaftliche Club: institutional chronicle",None,"Kiel Institute for the World Economy",None,
               "PDF image 16: Leontief's research with the department and early institute staff",B),
    ]
    orgs=[dict(supplied_organization(db,k,oid,name),key=P+k) for k,oid,name in (
        ("harvard","45ddf347-21c6-59f5-a8ae-517418adf941","Harvard University"),
        ("nber","1abbcabe-dcf5-51dd-85d3-82e44b0291e4","National Bureau of Economic Research"),
        ("bls","6466f24f-1665-5a13-8219-44c5c641eb15","U.S. Bureau of Labor Statistics"),
    )]+[
        dict(key=P+"kiel",canonical_name="Institut für Seeverkehr und Weltwirtschaft (Kiel)",
             historical_name="Institut für Seeverkehr und Weltwirtschaft",
             aliases=["Institute for World Economics at the University of Kiel"],organization_type="university-associated economics research institute",
             sector="academia_and_research",city="Kiel",country="Germany",
             normalization_notes="Period institute name from its institutional history. Do not substitute the university's name or the present-day institute name for this appointment."),
        dict(key=P+"china",canonical_name="Ministry of Railroads (China)",historical_name="Ministry of Railroads",
             organization_type="historical government ministry",sector="federal_government",country="China",
             normalization_notes="English name used in Leontief's autobiographical account for the 1929 assignment. No original-language title or successor is assumed."),
    ]
    match=("Harvard's faculty minute gives the complete indexed name Wassily W. Leontief and dates his economics "
           "appointments; Bollard explicitly identifies the same Harvard economist with OSS. The contemporaneous "
           "NBER report and Harvard recommendation independently tie the earlier jobs to him.")
    cases={29:("Wassily W Leontief",446,"not_started",0,"high_confidence","documented_prewar_employer_found",
        ["Wassily W. Leontief","Wassily Leontieff"],match,
        "Box 446: obtain the signed first OSS appointment and earlier employment chronology. Check whether and how the BLS hire overlapped the Harvard leave; record neither as the exclusive predecessor without orders.",
        ("harvard-date","memo"),[
            result("harvard","Harvard University","Economics faculty member","employment","high",B,
                "Early 1930s; on leave when he joined OSS; exact leave date unverified","documented_prewar",
                "Harvard documents Leontief's faculty appointment; Bollard reports that he was on leave from Harvard on joining OSS.",
                "Harvard references and contemporary evidence differ between 1932 and 1933 for the start. The BLS also hired him in 1941; neither a permanent university departure nor a unique last employer is established.",
                ("harvard","nber","bollard"),("harvard-date","memo","bls"),field="named",
                location=("Cambridge","Massachusetts","United States")),
            result("bls","Bureau of Labor Statistics","Economist directing the Bureau's Harvard-based research unit",
                "employment","high",B,"Hired in 1941; exact end date before OSS not established","documented_prewar",
                "The Bureau's history states that it hired Leontief in 1941 and set up a research unit under his direction at Harvard.",
                "The federal hire predates OSS formation but was separate from his Harvard appointment. The sources do not establish which role was last or a Bureau-to-OSS transfer.",
                ("bls","marsh"),("bollard",),field="named",start="1941",location=("Cambridge","Massachusetts","United States")),
            result("nber","National Bureau of Economic Research","Research associate","employment","high",A,
                "1931–32 research year, before joining Harvard","documented_prewar",
                "NBER's 1933 annual report names Leontief as a research associate for 1931–32 before he joined Harvard's staff.",
                "The research-year attribution does not give signed first and last days. This is a named earlier employer, not the last before OSS.",
                ("nber","memo"),("harvard",),field="named",start="1931",end="1932",location=("New York",None,"United States")),
            result("kiel","Institute for World Economics at the University of Kiel","Research staff member","employment","high",B,
                "Late 1920s to about 1930, interrupted by the China assignment","documented_prewar",
                "Leontief's memoir, the Harvard recommendation and the institute's own history document his research at the Kiel institute.",
                "Accounts differ on whether his Kiel start was in 1927 or 1928. Do not assume attendance or service continuously through his China assignment.",
                ("auto","memo","kiel"),field="named",end="1930",location=("Kiel",None,"Germany")),
            result("china","Ministry of Railroads","Adviser on railway economic planning","government_assignment","high",C,
                "A year from 1929 by his account; exact dates unverified","documented_prewar",
                "Leontief names the Chinese railway ministry as the institution he advised; Harvard's 1932 letter confirms his earlier rail-planning role in China.",
                "Neither source establishes the pay arrangement, contract or exact ministry title in Chinese.",
                ("auto","memo"),start="1929",location=(None,None,"China")),
        ])}
    bundle=assemble(db,started,completed,docs,orgs,cases,prefix=P,page=273,reviewer=REVIEWER)
    attempt,=bundle["research_attempts"]
    attempt.update(query_text="Wassily W. Leontief / Wassily Leontieff: OSS, Harvard appointment chronology, NBER annual report, Bureau of Labor Statistics, Kiel and railway ministry.",
                   rejection_reasons="Do not infer a sole last employer from overlapping Harvard and BLS roles, or a research contract where only an advisory relationship is documented.")
    return bundle


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--database",type=Path,required=True)
    parser.add_argument("--started",required=True)
    parser.add_argument("--completed",required=True)
    args=parser.parse_args()
    with closing(sqlite3.connect(args.database.resolve().as_uri()+"?mode=ro&immutable=1",uri=True)) as db:
        bundle=build(db,args.started,args.completed)
    EvidenceBundle.model_validate(bundle)
    OUT.write_text(json.dumps(bundle,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
