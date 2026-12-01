"""Checkpoint Ernest/Ernst Lemberger's documented and qualified earlier roles."""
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

P = "b1182-p272-lemberger-"
OUT = ROOT / "research/evidence-page272-lemberger_batch-1182_2026-11-30.json"
LOCAL = "https://www.ladepeche.fr/article/2014/10/23/1977463-ernst-lemberger-resistant-et-ambassadeur.html"
ZEIT = "https://www.zeit.de/2025/36/besatzung-oesterreich-sowjetunion-karl-renner-vergewaltigung/seite-2"


def build(db,started,completed):
    if datetime.fromisoformat(completed)<datetime.fromisoformat(started):
        raise ValueError("Review end must follow its beginning.")
    idx,*_ = official()
    docs = [
        dict(idx,key=P+"index",stable_url=idx["stable_url"]+"#page=272",
             archival_identifier="RG 226, Entry A1-224, Box 444",locator="Printed p. 272, row 22, Ernest Lemberger"),
        dict(source(P+"frus","https://history.state.gov/historicaldocuments/frus1945v03/d386",
                    "Foreign Relations of the United States, 1945, volume III, document 386",None,
                    "U.S. Department of State, Office of the Historian","1945",
                    "Editorial note 7: identifies Jean Lambert as Ernst Lemberger",A),
             archival_identifier="FRUS 1945, vol. III, doc. 386, n. 7"),
        source(P+"austria","https://www.bmeia.gv.at/fileadmin/user_upload/Zentrale/Publikationen/5307_10_Wildner_1945_Kern_end.pdf#page=182",
               "Heinrich Wildner: 1945, biographical register",None,"Austrian Federal Ministry for European and International Affairs",
               None,"PDF image 182, entry for Ernst Lemberger and French Resistance under Jean Lambert",B),
        source(P+"pirker","https://www.doew.at/cms/download/40g47/jb2014_pirker.pdf#page=3",
               "Dokumente zu Leo Hillmans Kampf gegen den Nationalsozialismus","Peter Pirker",
               "Documentation Centre of Austrian Resistance, Jahrbuch 2014","2014",
               "PDF image 3, note 10; wartime OSS collaboration dated February 1945, not payroll or first appointment",C),
        source(P+"local",LOCAL,"Ernst Lemberger, résistant et ambassadeur",None,"La Dépêche du Midi","2014-10-23",
               "Opening biographical paragraphs and local witness account; mine work from 1941, then local Resistance",C),
        source(P+"zeit",ZEIT,"Wer war dieser Ernst Lemberger?",None,"DIE ZEIT","2025",
               "Second page, biographical paragraphs on the early legal office, reported Legion service, and coal mining",C),
    ]
    orgs = [
        dict(supplied_organization(db,"legion","1a41cf2e-f9b1-554e-b5d9-db1dc4193761","French Foreign Legion"),key=P+"legion"),
        dict(supplied_organization(db,"resistance","bfd3056a-78bb-5827-a68a-c0fd2144b1db","French Resistance"),key=P+"resistance"),
    ]
    cases = {
        22: ("Ernest Lemberger",444,"not_started",0,"high_confidence","occupation_only_found",["Ernst Lemberger","Jean Lambert"],
             "The distinctive surname and equivalent Ernest/Ernst given names match Pirker's account of wartime OSS collaboration and the same Resistance participant in Austrian and U.S. official accounts. The government records also associate the historically documented name Jean Lambert. No role is assigned from an art-market namesake.",
             "Box 444: look for dates, signed engagement and prior work; identify the mine and legal practice from period employment records; compare French military or Resistance orders without presuming OSS payroll or a date of first contact.",
             ("frus","pirker"),[
                 result(None,None,"Legal trainee","employment","medium",C,
                        "Early 1930s; the exact end of the office work is not independently corroborated","documented_prewar",
                        "DIE ZEIT reports that Lemberger worked as a trainee at a legal practice that represented social-democratic trade unions.",
                        "The account does not name the firm. The office-work and exile dates overlap in the account; no precise separation or uninterrupted location is assigned.",
                        ("zeit",),("frus",),field="unnamed"),
                 result("legion","französische Fremdenlegion","French Foreign Legion service (reported)",
                        "military_assignment","medium",C,
                        "After the outbreak of the Second World War and before the 1941 mine work, as reported","documented_prewar",
                        "DIE ZEIT reports Foreign Legion service early in the war, before Lemberger's work at Carmaux.",
                        "No enlistment document, unit, rank, payroll or exact separation date was inspected. This is a qualified earlier military affiliation, not an immediate OSS transfer.",
                        ("zeit",),("frus",)),
                 result(None,None,"Coal miner","employment","high",C,
                        "Carmaux from 1941; one account extends the work into 1943","documented_prewar",
                        "The Carmaux local history reports Lemberger was hired in a mine in 1941; DIE ZEIT identifies the work as coal mining.",
                        "The 1941 date predates OSS formation. No source pins the mine operator, payroll name or exact final day. This is documented earlier employment with no named employer.",
                        ("local","zeit"),("austria","pirker"),start="1941",field="unnamed",location=("Carmaux",None,"France")),
                 result("resistance","französische Widerstandsbewegung","Resistance participant in Carmaux",
                        "professional_affiliation","high",B,
                        "Documented in wartime Carmaux; the exact relationship to any first OSS appointment is not established",
                        "temporal_relation_uncertain",
                        "The Austrian historical register and the Carmaux account associate Lemberger with the French Resistance under the name Jean Lambert.",
                        "The local account places this after mine hiring and before the first cited 1945 OSS collaboration; no exact OSS recruiting or transfer chronology is known. This is not civilian payroll.",
                        ("austria","local"),("frus","pirker"),location=("Carmaux",None,"France")),
             ]),
    }
    b=assemble(db,started,completed,docs,orgs,cases,prefix=P,page=272,
               reviewer="Before OSS: official identity, earlier legal and mining work and qualified wartime chronology")
    a,=b["research_attempts"]
    a.update(query_text="Ernest/Ernst Lemberger and Jean Lambert: original index, Austrian and US archival context, Carmaux employment, and early legal and Legion chronology.",
             research_notes=a["research_notes"]+f" Reviewed the Carmaux account ({LOCAL}) and the early legal and military chronology ({ZEIT}).",
             rejection_reasons="The 1945 contact does not establish an OSS appointment; the sources do not name the mine or law firm. The art-market namesake was not independently linked.")
    return b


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
