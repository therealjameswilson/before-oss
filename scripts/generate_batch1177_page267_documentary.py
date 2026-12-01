"""Checkpoint three page 267 careers without projecting later work backward."""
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
from scripts.generate_batch1163_page253_documentary import result
from scripts.generate_batch1166_page256_documentary import assemble

P = "b1177-p267-doc-"
OUT = ROOT / "research/evidence-page267-documentary_batch-1177_2026-11-30.json"


def build(db,started,completed):
    if datetime.fromisoformat(completed)<datetime.fromisoformat(started):
        raise ValueError("Review end must follow its beginning.")
    idx,*_=official()
    docs = [
        dict(idx,key=P+"index",stable_url=idx["stable_url"]+"#page=267",
             archival_identifier="RG 226, Entry A1-224, Boxes 434 and 435",locator="Printed p. 267, rows 13, 28 and 37"),
        source(P+"lasalle-mcu","https://www.usmcu.edu/Portals/218/Always%20Faithful_web.pdf#page=214",
               "Always Faithful: U.S. Marines in World War II",None,"Marine Corps University Press",None,
               "Chapter 21, PDF image 214, identifies Robert LaSalle on the OSS team; no enlistment history",B),
        source(P+"lasalle-army","https://arsof-history.org/pdf/v3n1.pdf#page=47",
               "The Daylight Drops",None,"U.S. Army Special Operations Forces History",None,
               "PDF image 47, note 4 identifies Marine Gunnery Sergeant Robert LaSalle on Union II",B),
        source(P+"laszlo-nfi","https://nfi.hu/en/film-archive/research-education/hungarica-research/hungarians-in-global-film-production/laszlo-aladar-1896-1958.html",
               "László, Aladár (1896–1958)",None,"National Film Institute Hungary – Film Archive",None,
               "Career essay, Hungarian plays and later U.S. film work; confirms spelling, not OSS appointment",B),
        source(P+"laszlo-afi","https://catalog.afi.com/Film/6707-TOPHAT",
               "AFI Catalog: Top Hat (1935)",None,"American Film Institute","1935",
               "History and source-play notes distinguish a source author from a screenwriter or studio employee",B),
        source(P+"laszlo-nys","https://www.archives.nysed.gov/research/motion-picture-division-index?page=1673",
               "Motion Picture Division Index",None,"New York State Archives",None,
               "Indexed 1937 submission lists Laszlo, Aladar in the Motion Picture Division records; not a payroll record",A),
        source(P+"latta-obit","https://www.legacy.com/us/obituaries/dailylocal/name/jane-latta-obituary?id=12599447",
               "Jane Latta obituary",None,"Daily Local News via Legacy","2019-01-09",
               "Opening and career paragraphs; 1934 high-school graduation, subsequent study and wartime OSS photo lab",C),
        source(P+"latta-hg","https://www.usmodernist.org/HG/HG-1946-10.pdf#page=183",
               "Jane Latta and Pennsylvania Dutch Cooking",None,"House & Garden / USModernist archive","1946-10",
               "PDF image 183; Pennsylvania photographer and regional subject, independent identity context",C),
        source(P+"latta-town","https://www.wallacetownship.org/wp-content/uploads/2023/09/MeetingMinutes2008-03-24.pdf#page=3",
               "Historical Commission minutes, March 24, 2008",None,"Wallace Township Historical Commission","2008-03-24",
               "PDF image 3 refers to the Jane Latta photography exhibition; not an earlier job",A),
    ]
    orgs=[
        dict(key=P+"coatesville",canonical_name="Coatesville High School",historical_name="Coatesville High School",
             organization_type="public high school",sector="academia_and_research",city="Coatesville",
             state_or_region="Pennsylvania",country="United States",
             normalization_notes="Use the institution as named for 1934. No employment or later renaming is inferred."),
        dict(key=P+"industrial-art",canonical_name="Philadelphia School of Industrial Arts",
             historical_name="Philadelphia School of Industrial Arts",organization_type="art school",
             sector="academia_and_research",city="Philadelphia",state_or_region="Pennsylvania",country="United States",
             normalization_notes="Name as printed in the obituary. Do not substitute a later university or claim a degree without enrollment evidence."),
    ]
    cases={
        13: ("Robert Lasalle",434,"not_started",0,"high_confidence","requires_archival_review",["Robert LaSalle"],
             "Marine Corps University Press and the Army history independently identify Robert LaSalle, a Marine enlisted man serving on the OSS Union II team. Together with the indexed name this is a strong identification; the wartime references do not date Marine entry, establish a prior posting or provide corroborated civilian work.",
             "Box 434: obtain the Marine muster and signed transfer and civilian career statement. Do not borrow other team members’ prewar jobs.",
             ("lasalle-mcu","lasalle-army"),[]),
        28: ("Aladar Laszlo",434,"not_started",0,"probable","needs_identity_review",None,
             "The National Film Institute and AFI independently corroborate an unusually named playwright whose work was adapted into 1935 films. The New York State Archives records add period documentation for the writer. The civilian index has no identifier linking him to this career. An adaptation does not establish a studio employment contract.",
             "Box 434: verify the signed full name and prior career and check original dated studio contracts or the earliest OSS appointment before claiming an employer.",
             ("laszlo-nys",),[
              result(None,None,"Playwright (candidate)","professional_affiliation","medium",B,
                     "The plays and film adaptations are documented by 1935","documented_prewar",
                     "National Film Institute Hungary and AFI credit the candidate Aladár László as a playwright whose work informed earlier film adaptations.",
                     "The occupation is documented for the writer. His connection to the indexed civilian and any studio job are not independently established.",
                     ("laszlo-nfi","laszlo-afi"),("laszlo-nys",)),
             ]),
        37: ("Jane Latta",435,"not_started",0,"high_confidence","completed",None,
             "The obituary unambiguously names Jane Latta and her wartime OSS photography-lab work. House & Garden independently identifies this uncommon name and the same Lancaster-area photography, and the township confirms the photo exhibit. The CAF-2 index does not itself record a separate pre-OSS job. United Fruit appears in the obituary only after the war.",
             "Box 435: verify the start of the photography-lab appointment and the first civilian work in New York, and obtain school records before asserting an arts degree.",
             ("latta-town",),[
              result("coatesville","Coatesville High School","High-school student","student","medium",C,
                     "Graduation dated 1934 in the obituary","documented_prewar",
                     "Jane Latta’s obituary reports that she graduated from Coatesville High School in 1934.",
                     "The retrospective account provides the graduation year. It does not give the date of enrollment or an employment relationship.",
                     ("latta-obit",),("latta-hg",),end="1934",location=("Coatesville","Pennsylvania","United States")),
              result("industrial-art","Philadelphia School of Industrial Arts","Art-school student","student","medium",C,
                     "Reported following 1934 high-school graduation, before wartime OSS work","documented_prewar",
                     "Her obituary lists attendance at the Philadelphia School of Industrial Arts before describing her wartime career.",
                     "The obituary establishes the earlier study account but not its dates, whether she graduated, or any employer.",
                     ("latta-obit",),("latta-hg",),location=("Philadelphia","Pennsylvania","United States")),
             ]),
    }
    b=assemble(db,started,completed,docs,orgs,cases,prefix=P,page=267,
               reviewer="Before OSS: wartime Marine identity, early film work and documented study without employers inferred")
    urls={d["key"][len(P):]:d["stable_url"] for d in docs}
    for attempt in b["research_attempts"]:
        r=int(attempt["key"].rsplit("-",1)[1])
        context=cases[r][9]
        attempt["rejection_reasons"]=cases[r][7]
        if context:
            attempt["research_notes"]+=" Reviewed context: "+"; ".join(urls[k] for k in context)+"."
    return b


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
