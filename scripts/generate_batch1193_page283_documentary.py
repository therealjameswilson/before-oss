"""Checkpoint sourced educational and civilian history for three page 283 originals."""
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

P = "b1193-p283-doc-"
OUT = ROOT / "research/evidence-page283-documentary_batch-1193_2026-12-01.json"
LOC = "https://tile.loc.gov/storage-services/service/gdc/scd0002/0014/00142142284/00142142284.pdf#page=368"
FRASER = ("https://fraser.stlouisfed.org/title/proceedings-white-house-conference-children-a-democracy-"
          "washington-dc-january-18-20-1940-including-general-report-adopted-conference-8539/fulltext")
PAA = ("https://higherlogicdownload.s3.amazonaws.com/POPULATIONASSOCIATION/"
       "3e04a602-09fe-49d8-93e4-1dd0069a7f14/UploadedImages/Past_President_Interviews/10_Frank_Lorimer1.pdf#page=13")
PUP = "https://press.princeton.edu/books/ebook/9780691200446/digging-up-armageddon"
CHICAGO = "https://oi-idb-static.uchicago.edu/multimedia/100319/Finding%20Aid%20-%20Khorsabad%20%282015.07.23%29.pdf#page=3"


def build(db, started, completed):
    if datetime.fromisoformat(completed)<datetime.fromisoformat(started):
        raise ValueError("Review end must follow its beginning.")
    idx,*_=official()
    docs = [
        dict(idx,key=P+"index",stable_url=idx["stable_url"]+"#page=283",
             archival_identifier="RG 226, Entry A1-224, Boxes 462–463",locator="Printed p. 283, rows 3, 16, and 32"),
        source(P+"lorbeer-obit","https://www.legacy.com/us/obituaries/tampabaytimes/name/arnold-lorbeer-obituary?id=7490674",
               "Arnold Lorbeer obituary",None,"Tampa Bay Times","2012-04",
               "Career opening: 1931 academy graduation, 1935 Wesleyan graduate study and Army major in OSS",C),
        source(P+"rainbow","https://www.deltataudeltaarchive.com/wp-content/uploads/2011/11/1932-SPRING_VOL-55_NO-3.pdf#page=62",
               "The Rainbow, Spring 1932",None,"Delta Tau Delta","1932",
               "PDF image 62, Wesleyan chapter news identifies Arnold Lorbeer in the class of 1935",C),
        source(P+"fraser",FRASER,"Proceedings of the White House Conference on Children in a Democracy",
               "Children’s Bureau","Federal Reserve Bank of St. Louis, FRASER","1940",
               "Bureau Publication 266, p. 106, participant listing for Frank Lorimer with both named roles",A),
        source(P+"loc",LOC,"Annual Report of the Librarian of Congress, 1938","Library of Congress","Library of Congress","1938",
               "PDF image 368, ‘The Reading Rooms’: directed the National Resources Committee technical staff",A),
        source(P+"paa",PAA,"Frank Lorimer: Interview Notes About Him","Population Association of America, compiler",
               "Population Association of America",None,
               "PDF images 3–4 and 13; colleague interviews discuss prewar studies and teaching; Étienne van de Walle names wartime OSS",B),
        source(P+"nyc","https://www.nyc.gov/assets/planning/download/pdf/about/cpc/19400529.pdf#page=2",
               "New York City Planning Commission proceedings","New York City Planning Commission","City of New York","1940-05-29",
               "PDF image 2, p. 318; identifies Frank Lorimer with American University",A),
        dict(source(P+"cline",PUP,"Digging Up Armageddon: The Search for the Lost City of Solomon","Eric H. Cline","Princeton University Press","2020",
                    "Chapter XVI, pp. 291–292 and note 9 (p. 368): May 1942 leave request, OSS service and the named folder in Entry 224",C),
             archival_identifier="ISBN 9780691200446; RG 226, Entry 224, Box 463, named Gordon Loud folder"),
        source(P+"khorsabad",CHICAGO,"Guide to the Records of the Khorsabad Expedition","Oriental Institute",
               "University of Chicago","2015-07-23",
               "Printed pp. 2–3, identifies Kenneth Gordon Loud, 1929 Institute arrival and field-director seasons through 1934",B),
    ]
    existing = {
        "american":("71e7ed15-d006-5679-ad70-cbfa0b1f14c5","American University"),
        "uchicago":("f2c878b0-ee44-573d-ab30-7e4282bc85e5","University of Chicago"),
        "wesleyan":("5c5be7ce-b123-5389-9904-e6eb76c98cfe","Wesleyan University"),
    }
    orgs = [dict(supplied_organization(db,k,*v),key=P+k) for k,v in existing.items()]
    for k,label,kind,sector,notes in (
        ("paa","Population Association of America","learned society","academia_and_research",
         "The 1940 proceedings identify a secretaryship, not a salary."),
        ("nrc","National Resources Committee","federal committee","federal_government",
         "Use the historical name in the 1938 report; not the National Research Council or a later successor."),
        ("oriental","Oriental Institute of the University of Chicago","university research institute","academia_and_research",
         "Historical institute name, maintained separately from its parent university."),
    ):
        org = dict(key=P+k,canonical_name=label,historical_name=label,organization_type=kind,
                   sector=sector,country="United States",normalization_notes=notes)
        if k=="oriental":
            org["parent_organization_id"] = existing["uchicago"][0]
            org.update(city="Chicago",state_or_region="Illinois")
        orgs.append(org)
    studies, earlier = "occupation_only_found", "documented_prewar_employer_found"
    cases = {
        3: ("Arnold Lorbeer",462,"not_started",0,"high_confidence",studies,None,
            "The obituary identifies Arnold Lorbeer as an Army major in OSS, consistent with the printed distinctive name and major grade. The Wesleyan chapter record independently attests college attendance under the same name.",
            "Box 462: verify military and OSS appointment dates and the employer before Army entry. Newspapers and chapter records support schooling, not paid work.",
            (),[
                result("wesleyan","Wesleyan University","University student","student","high",C,
                       "Contemporary chapter record in 1932; master’s degree reported in 1935","documented_prewar",
                       "A contemporary chapter report identifies Arnold Lorbeer at Wesleyan, and his obituary reports a master’s degree there in 1935.",
                       "Education only; the chapter roster does not establish the date or award of an undergraduate degree.",
                       ("rainbow","lorbeer-obit"),("index",),end="1935",location=("Middletown","Connecticut","United States")),
            ]),
        16: ("Frank Lorimer",463,"not_started",0,"high_confidence",earlier,None,
             "The Population Association’s biographical compilation identifies Frank Lorimer’s wartime OSS and prewar demography. Independent official proceedings and Library of Congress reporting corroborate his name and the documented earlier roles. No later Foreign Economic Administration work is backdated.",
             "Box 463: find initial OSS appointment, any intervening wartime organization, and dates of American University leave or renewed appointment.",
             (),[
                 result("american","Graduate School, American University","Professor of population studies","employment","high",A,
                        "Documented in January 1940; start and end not established","documented_prewar",
                        "The January 1940 White House conference proceedings identify Frank Lorimer as professor of population studies at American University.",
                        "The 1940 New York Planning Commission also lists his university affiliation. Neither record establishes his last civilian job or exact departure.",
                        ("fraser",),("nyc","paa"),field="named",location=("Washington","District of Columbia","United States")),
                 result("paa","Population Association of America","Secretary","professional_affiliation","high",A,
                        "Documented January 1940; exact appointment span not established","documented_prewar",
                        "The conference participant listing identifies Frank Lorimer as secretary of the Population Association of America.",
                        "This is a named professional office. The evidence does not establish an employment relationship or a salary.",
                        ("fraser",),("paa",)),
                 result("nrc","National Resources Committee, Committee on Population Problems","Director of technical staff","government_assignment","high",A,
                        "Documented in the 1938 report; exact appointment span unknown","documented_prewar",
                        "The Librarian of Congress identifies Lorimer as director of the technical staff for the National Resources Committee study of changing population.",
                        "This is a documented government assignment; the report does not settle the terms of his appointment, payroll, or the role immediately before OSS.",
                        ("loc",),("paa",),location=("Washington","District of Columbia","United States")),
             ]),
        32: ("Gordon Loud",463,"not_started",0,"high_confidence",earlier,["Kenneth Gordon Loud"],
             "Cline connects the field archaeologist to OSS and cites the named personnel folder in the exact indexed box. The University of Chicago finding aid documents the full name and separate excavation career.",
             "Box 463 and Chicago archives: confirm effective leave and whether first federal service was in the Coordinator of Information or the OSS. The May 1942 request is not an effective date. Do not backdate the postwar Atlantic Refining offer.",
             (),[
                 result("oriental","Oriental Institute, University of Chicago","Archaeological site director","employment","high",B,
                        "Joined in 1929, led Khorsabad and Megiddo excavations, requested leave in May 1942","documented_prewar",
                        "The Chicago finding aid dates Loud’s arrival to 1929 and lists him as Khorsabad site director through the 1934 season, followed by Megiddo. Cline documents his 1942 leave.",
                        "The Institute is the historical employer. A leave request is not a departure date or a gap-free transfer order; the book describes the Atlantic Refining offer as the war came to an end, not before OSS.",
                        ("khorsabad","cline"),("index",),start="1929",field="named"),
             ]),
    }
    b = assemble(db,started,completed,docs,orgs,cases,prefix=P,page=283,
                 reviewer="Before OSS: 1940 government publications, university records, and archival scholarship")
    for d in b["sources"]:
        d["access_date"] = "2026-12-01"
    return b


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--database",type=Path,required=True)
    parser.add_argument("--started",required=True)
    parser.add_argument("--completed",required=True)
    a = parser.parse_args()
    with closing(sqlite3.connect(a.database.resolve().as_uri()+"?mode=ro&immutable=1",uri=True)) as db:
        b = build(db,a.started,a.completed)
    EvidenceBundle.model_validate(b)
    OUT.write_text(json.dumps(b,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
