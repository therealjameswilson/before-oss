"""Review the Landsberg variants and the Friedrich Lammerhird archival lead."""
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

P = "b1174-p264-open-"
OUT = ROOT / "research/evidence-page264-opening_batch-1174_2026-11-30.json"
I, R = "needs_identity_review", "requires_archival_review"


def build(db, started, completed):
    if datetime.fromisoformat(completed) < datetime.fromisoformat(started):
        raise ValueError("Review end must follow its beginning.")
    pair = db.execute("""
        SELECT s.source_row_number,p.person_id,p.possible_duplicate_group,s.rank_raw
        FROM source_records s JOIN person_source_links l USING(source_record_id)
        JOIN person_entities p USING(person_id)
        WHERE s.source_page=264 AND s.source_row_number IN (36,46) ORDER BY 1
    """).fetchall()
    if len(pair)!=2 or pair[0][1]==pair[1][1] or not pair[0][2] or pair[0][2]!=pair[1][2] or tuple(r[3] for r in pair)!=(None,"1st Lt"):
        raise ValueError("Recheck the distinct Landesberg and Landsberg filings.")
    idx, *_ = official()
    docs = [
        dict(idx,key=P+"index",stable_url=idx["stable_url"]+"#page=264",
             archival_identifier="RG 226, Entry A1-224, Boxes 429–430",locator="Printed p. 264; both Hans spellings, separate source rows"),
        source(P+"rff","https://www.resources.org/archives/catching-up-with-hans-landsberg/",
               "Catching Up With Hans Landsberg",None,"Resources for the Future","2000",
               "Opening career paragraph; London schooling, National Bureau research, Columbia degree and later U.S. Army OSS assignment",B),
        source(P+"nber","https://www.nber.org/system/files/chapters/c5424/c5424.pdf#page=25",
               "The Output of Agriculture",None,"National Bureau of Economic Research",
               None,"Printed p. 102, note 20; identifies Landsberg as of the National Bureau and references the 1942 Barger–Landsberg study",B),
        source(P+"lat","https://www.latimes.com/archives/la-xpm-2001-oct-23-me-60629-story.html",
               "Hans Landsberg, 88; Economist, Expert in Energy Data Analysis",None,"Los Angeles Times",
               "2001-10-23","Career paragraphs; London and Columbia degrees and then OSS service in Italy",C),
        dict(source(P+"darmstadter","https://econpapers.repec.org/article/saeenejou/v_3a24_3ay_3a2003_3ai_3a4_3ap_3a1-16.htm",
                    "Hans H. Landsberg and Sam H. Schurr: Reflections and Appreciation","Joel Darmstadter",
                    "The Energy Journal; metadata indexed in EconPapers","2003","Journal vol. 24 no. 4 pp. 1–16; publication metadata directly corroborates the middle initial",C),
             archival_identifier="DOI 10.5547/ISSN0195-6574-EJ-Vol24-No4-1"),
        source(P+"doew","https://www.doew.at/erinnern/biographien/spanienarchiv-online/spanienfreiwillige-l/landesberg-hans-dr",
               "Spanienarchiv online: Landesberg, Hans, Dr.",None,"Dokumentationsarchiv des österreichischen Widerstandes",
               None,"Index entry on a physician of the same first name and surname; no independent link to the unnumbered OSS filing",B),
        dict(source(P+"lammer-oss","https://www.archives.gov/files/research/jfk/releases/104-10165-10120.pdf#page=119",
                    "OSS Board proceedings on awards and decorations",None,"National Archives and Records Administration",
                    None,"PDF image 119, lists Friedrich Lammerhird and civilian wartime status",A),
             archival_identifier="104-10165-10120"),
        dict(source(P+"lammer-216","https://www.archives.gov/iwg/declassified-records/rg-226-oss/entry-216.html",
                    "Records of the Office of Strategic Services: Entry 216",None,"National Archives and Records Administration",
                    None,"WN 26483, wartime context and independently indexed Frederick Lammerhirt spelling",A),
             archival_identifier="RG 226, Entry 216, WN 26483"),
        source(P+"lammer-german","https://www.historischerverein-landsberg.de/.cm4all/mediadb/LGBL_Archiv/2003_Landsberger_Geschichtsbl%C3%A4tter.pdf#page=104",
               "Landsberger Geschichtsblätter: review of Berta Hutter’s Falsches Zeugnis",None,"Historischer Verein Landsberg",
               "2003","PDF image 104, historical review uses Fritz/Friedrich Lämmerhirt; 1946 local appearance is not an earlier work record",C),
        source(P+"lammer-journal","https://pbc.gda.pl/Content/81589/Nr_036.pdf#page=25",
               "Digitized periodical, 1942, issue 36",None,"Pomeranian Digital Library",
               "1942","PDF image 25, contemporary entry for a Fritz Lämmerhirt in Bergisch Gladbach; linkage to OSS not established",C),
    ]
    existing = {
        "nber-org": ("d14332e0-69b3-55de-bfaf-df1b4e9f2cc2","National Bureau of Economic Research"),
        "columbia": ("87e3d52a-9ace-512a-9677-e966b7fbd5e5","Columbia University"),
    }
    organizations = [dict(supplied_organization(db,k,*v),key=P+k) for k,v in existing.items()]
    organizations.append(dict(key=P+"lse",canonical_name="London School of Economics and Political Science",
        historical_name="London School of Economics",aliases=["London School of Economics","LSE"],
        organization_type="university institution",sector="academia_and_research",city="London",
        country="United Kingdom",normalization_notes="Period biography's shorter name retained in the affiliation; university study is not employment."))
    cases = {
        22: ("Friedrich Lammerhird",429,"not_started",0,"high_confidence",R,["Frederick Lammerhirt","Friedrich Lämmerhirt","Fritz Lämmerhirt"],
             "An OSS award-board record uses the indexed spelling; the related RG 226 files use Frederick Lammerhirt and the local history uses Friedrich or Fritz Lämmerhirt for the same wartime assignment. This corroborates the rare wartime identity. A 1942 periodical names a Fritz Lämmerhirt in Bergisch Gladbach without independent matching details, so the entry is not adopted as his pre-OSS employment.",
             "Box 429: compare identity and employment statements in the personnel file and RG 226 Entry 216, WN 26483. Check the 1942 namesake only after the place and approximate age are established.",
             ("lammer-oss","lammer-216","lammer-german","lammer-journal"),[]),
        36: ("Hans H Landesberg",430,"not_started",0,"ambiguous",I,None,
             "The rendered source distinctly prints Landesberg here and Landsberg at the later, ranked row. The institutional career account supports the other spelling and military status; it does not bridge this unnumbered filing. An Austrian archive separately indexes a physician named Hans Landesberg, but the unnumbered row does not identify that physician either.",
             "Box 430: compare both signed dossiers before merging. Do not transfer the other filing’s employer, university or service rank.",
             ("rff","darmstadter","doew"),[]),
        46: ("Hans H Landsberg",430,"not_started",0,"high_confidence","documented_prewar_employer_found",["Hans H. Landsberg"],
             "The Resources for the Future account names the economist and specifically documents U.S. Army officer service in OSS. The Los Angeles Times independently confirms his two degrees and wartime OSS role; the Energy Journal title corroborates the H. The dated research is consistent with the National Bureau’s account. The differently spelled and unnumbered index row is not merged.",
             "Box 430: obtain Army entry and OSS effective dates and check whether the National Bureau was the last civilian employer; inspect both original filings for any identity cross-reference.",
             ("darmstadter","lat"),[
            result("nber-org","National Bureau of Economic Research","Economic researcher","employment","high",B,
                "Earlier research; the Barger–Landsberg National Bureau study appeared in 1942","documented_prewar",
                "Resources for the Future identifies Landsberg as a member of the National Bureau’s research staff before his Army and OSS service. The National Bureau independently identifies him with its agricultural research.",
                "Publication dates the research output, not the end of employment or an immediate transfer. No employment by Columbia is inferred.",
                ("rff","nber"),("lat",),field="named",location=("New York","New York","United States")),
            result("lse","London School of Economics","Economics student","student","high",B,
                "Bachelor’s degree received in 1936","documented_prewar",
                "The Resources for the Future biography dates Landsberg’s London School of Economics degree to 1936.",
                "The separately published obituary confirms the degree institution. This is education rather than a university employer.",
                ("rff","lat"),end="1936",location=("London",None,"United Kingdom")),
            result("columbia","Columbia University","Graduate student in economics","student","high",B,
                "Master’s degree earned before his documented OSS wartime service; exact year unverified","documented_prewar",
                "Landsberg earned a master’s degree in economics from Columbia University before his wartime OSS assignment.",
                "The institutional profile and newspaper obituary independently place the university degree earlier than OSS. Neither establishes paid employment at Columbia.",
                ("rff","lat"),location=("New York","New York","United States")),
        ]),
    }
    bundle = assemble(db,started,completed,docs,organizations,cases,prefix=P,page=264,
                      reviewer="Before OSS: named research employment and separate archived identities")
    urls = {d["key"][len(P):]:d["stable_url"] for d in docs}
    for entry in bundle["research_attempts"]:
        r = int(entry["key"].rsplit("-",1)[-1])
        entry["research_notes"] += " Reviewed context: " + "; ".join(urls[k] for k in cases[r][9]) + "."
        if r!=46:
            entry["rejection_reasons"] = cases[r][7]
    return bundle


if __name__=="__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--database",type=Path,required=True)
    parser.add_argument("--started",required=True)
    parser.add_argument("--completed",required=True)
    args = parser.parse_args()
    with closing(sqlite3.connect(args.database.resolve().as_uri()+"?mode=ro&immutable=1",uri=True)) as db:
        bundle = build(db,args.started,args.completed)
    EvidenceBundle.model_validate(bundle)
    OUT.write_text(json.dumps(bundle,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
