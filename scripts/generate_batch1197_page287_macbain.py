"""Use the contemporaneous regatta program to identify MacBain's university role."""
import argparse
from contextlib import closing
from datetime import datetime
import json
from pathlib import Path
import sqlite3

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1061_bundle import sources as official
from scripts.generate_batch1064_opening_bundle import A, B, ROOT, source
from scripts.generate_batch1160_page250_documentary import supplied_organization
from scripts.generate_batch1163_page253_documentary import result
from scripts.generate_batch1166_page256_documentary import assemble

P="b1197-p287-macbain-"
OUT=ROOT/"research/evidence-page287-macbain_batch-1197_2026-12-01.json"
REGATTA="https://exhibits.archives.marist.edu/files/original/c6e896a2efa97415f9274119f122bbe2333a904f.pdf#page=12"


def build(db,started,completed):
    if datetime.fromisoformat(completed)<datetime.fromisoformat(started):
        raise ValueError("Review end must follow its beginning.")
    index,*_=official()
    docs=[
        dict(index,key=P+"index",stable_url=index["stable_url"]+"#page=287",
             archival_identifier="RG 226, Entry A1-224, Box 470",locator="Printed p. 287, row 32; Alastair Macbain"),
        source(P+"regatta",REGATTA,"Poughkeepsie Regatta 1940: official program","Board of Stewards",
               "Board of Stewards; Marist University Archives and Special Collections", "1940",
               "Cover dates the program; PDF image 12, ‘The Coaches,’ upper-left Columbia entry names Alastair MacBain as Glendon’s assistant and Columbia ’29",B),
        source(P+"historic","https://www.rothschilddesign.com/hp/documents/Macbain_Farm_Nomination_report.pdf#page=7",
               "MacBain Farm nomination report",None,"Historic preservation nomination report",None,
               "PDF images 7–8; names crew coaching with 1939 press and distinguishes his university studies and OSS service from Gavin’s history",B),
        source(P+"cia","https://www.cia.gov/stories/story/hollywood-and-the-office-of-strategic-services/",
               "Hollywood and the Office of Strategic Services","Central Intelligence Agency","Central Intelligence Agency",None,
               "Cloak and Dagger paragraphs; identifies Alastair MacBain and Corey Ford as former OSS members",A),
        source(P+"rowing","https://exhibits.archives.marist.edu/files/original/50fa4b2d031d2b28f19e204494c2a36a11dd6bdf.pdf#page=24",
               "Columbia University crew team stats by year",None,"Marist University Archives and Special Collections",None,
               "PDF images 22–24; separates Alastair’s earlier Columbia crew appearances from Gavin’s later entries",B),
    ]
    orgs=[dict(supplied_organization(db,"columbia","87e3d52a-9ace-512a-9677-e966b7fbd5e5","Columbia University"),key=P+"columbia")]
    cases={32:("Alastair Macbain",470,"not_started",0,"high_confidence","documented_prewar_employer_found",["Alastair MacBain"],
        "The distinctive full name matches the university program, the historic nomination and CIA's direct identification of MacBain as an OSS member. The rowing and nomination records distinguish Alastair from Gavin K. on the next original line. Capitalization as indexed is preserved.",
        "Box 470 and Columbia payroll or athletics records: verify exact coaching tenure, end date, any wartime appointment before OSS and dated writing commissions. Do not attach Alastair's coaching or OSS source evidence to the Gavin K. filing.",(),[
            result("columbia","Columbia","Assistant crew coach","employment","high",B,
                   "Documented by the 1940 Poughkeepsie Regatta program; the nomination also cites 1939 press","documented_prewar",
                   "The 1940 official regatta program names Alastair MacBain as Hubert Glendon's assistant at Columbia. A historical nomination independently describes his Columbia crew-coaching work.",
                   "This was documented earlier work, not a proved last civilian job or immediate transfer. Exact appointment, payroll and end dates are not established.",
                   ("regatta","historic"),("cia","index"),location=("New York","New York","United States"),field="named"),
            result("columbia","Columbia ’29","Student and crew member","student","high",B,
                   "Columbia class of 1929; exact attendance dates unstated","documented_prewar",
                   "The program gives MacBain's Columbia class as 1929 and records his earlier rowing. The historic report identifies him as a graduate.",
                   "The class marker and earlier crew role are education and athletic participation, separate from his later coaching work.",
                   ("regatta","historic","rowing"),end="1929",location=("New York","New York","United States")),
        ])}
    bundle=assemble(db,started,completed,docs,orgs,cases,prefix=P,page=287,
                    reviewer="Before OSS: contemporaneous 1940 regatta program and separate official OSS identity evidence")
    for document in bundle["sources"]:
        document["access_date"]="2026-12-01"
    bundle["research_attempts"][0]["query_text"]=("Alastair MacBain / Alastair Macbain; official OSS context, Columbia regatta and crew records, "
        "prewar coaching and bylines; distinction from Gavin K. Macbain.")
    return bundle


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--database",type=Path,required=True)
    p.add_argument("--started",required=True)
    p.add_argument("--completed",required=True)
    a=p.parse_args()
    with closing(sqlite3.connect(a.database.resolve().as_uri()+"?mode=ro&immutable=1",uri=True)) as db:
        bundle=build(db,a.started,a.completed)
    EvidenceBundle.model_validate(bundle)
    OUT.write_text(json.dumps(bundle,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
