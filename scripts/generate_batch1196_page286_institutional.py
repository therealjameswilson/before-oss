"""Add institutional, first-person and qualified affiliation evidence on page 286."""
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

P="b1196-p286-institutional-"
OUT=ROOT/"research/evidence-page286-institutional_batch-1196_2026-12-01.json"


def build(db,started,completed):
    if datetime.fromisoformat(completed)<datetime.fromisoformat(started):
        raise ValueError("Review end must follow its beginning.")
    index,*_=official()
    docs=[
        dict(index,key=P+"index",stable_url=index["stable_url"]+"#page=286",
             archival_identifier="RG 226, Entry A1-224, Boxes 467–468",locator="Printed p. 286, rows 3, 12 and 31; original spellings retained"),
        dict(source(P+"oss-order","https://documents2.theblackvault.com/documents-5/OSS/Hayden_Sterling_Hamilton_John_Capt.pdf#page=67",
               "OSS Personnel Assignment Order No. 23", "Office of Strategic Services, European Theater of Operations",
               "National Archives; copy hosted by The Black Vault", "1945-06-07",
               "PDF image 67, item 9, separately lists Nita Lussier and Bette Lussier; effective 16 May 1945",A),
             archival_identifier="RG 226, John Hamilton / Sterling Hayden dossier, Personnel Assignment Order No. 23"),
        source(P+"memoir","https://www.everand.com/book/362571120/Intrepid-Woman-Betty-Lussier-s-Secret-War-1942-1945",
               "Intrepid Woman: Betty Lussier’s Secret War, 1942–1945", "Betty Lussier", "Naval Institute Press", "2010",
               "Opening chapter in public excerpt; author separately identifies Nita as a 1940 freshman and describes her work in exchange for room and board",B),
        source(P+"ata","https://www.ata-ferry-pilots.org/index.php/tag-list-women-pilots","Women Pilots: Betty Ann Lussier",
               None,"Air Transport Auxiliary historical register",None,
               "Biographical entry reports Nita’s Royal Canadian Air Force Women’s Division as a lead; not an enlistment record",C),
        source(P+"duke","https://mcarchives.duke.edu/richard-s-lyman-papers","Richard S. Lyman Papers", "Duke Medical Center Archives",
               "Duke University",None,"Biographical chronology: medical studies, Leningrad research, Peking appointment, Duke chair and wartime OSS", B),
        source(P+"rose","https://pure.psu.edu/en/publications/racial-experiments-in-psychiatrys-provinces-richard-s-lyman-and-h/",
               "Racial experiments in psychiatry’s provinces: Richard S. Lyman and his colleagues in China and the American South, 1932–51",
               "Anne C. Rose","History of Psychiatry; scholarly text hosted by Penn State", "2012",
               "China and Duke sections; Duke appointment in 1940 and off-campus work for OSS in 1944–45, note 54",C),
        dict(source(P+"italy","https://www.istitutocampanoresistenza.it/sito/wp-content/uploads/2021/10/Rg-226.pdf#page=11",
               "Inventory of copies from Records of the Office of Strategic Services, Record Group 226", None,
               "Istituto Campano per la Storia della Resistenza",None,
               "PDF image 11; Box 14, folder 111, dated 22 January 1943 visit to Giuseppe Lupis. Inventory only; signed report not examined",B),
             archival_identifier="RG 226, Italy, Box 14, Folder 111; copy inventory, Istituto Campano"),
        source(P+"consul","https://www.centrostudisea.it/index.php/ammentu/article/download/9/11#page=11",
               "Ammentu: study of Ugo Mameli and Silvio Mastio", "Lorenzo Di Biase", "Centro Studi SEA", "2011",
               "PDF image 11, quotes the Italian Consul General's report naming the Mazzini Society secretary; supporting archival reference on image 12", C),
        source(P+"anpi","https://palermo.anpi.it/2014/03/03/operazione-husky-1943-in-sicilia/","Operazione Husky: 1943 in Sicilia",None,
               "Associazione Nazionale Partigiani d’Italia, Palermo", "2014-03-03",
               "Discusses OSS contacts with Giuseppe Lupis and identifies Il Mondo; contact does not establish appointment",C),
    ]
    orgs=[dict(supplied_organization(db,key,oid,name),key=P+key) for key,oid,name in (
        ("maryland","57b220a8-e7c0-53d8-8565-a287d3bc6bd7","University of Maryland"),
        ("duke-org","9b16d4bc-f90d-511c-b531-b39122733efe","Duke University"),
        ("peking","c6c6115f-4488-5af8-9849-291756307597","Peking Union Medical College"),
        ("mazzini","115cb200-0dbe-5c75-ba9d-fb06e074ae01","Mazzini Society"),
    )]
    orgs.extend([
        dict(key=P+"jh",canonical_name="Johns Hopkins University School of Medicine",
             historical_name="Johns Hopkins University School of Medicine",organization_type="medical school",
             sector="academia_and_research",city="Baltimore",state_or_region="Maryland",country="United States",
             normalization_notes="Professional school, distinct from the university or hospital as employers."),
        dict(key=P+"pavlov",canonical_name="Institute of Experimental Medicine (Leningrad)",historical_name="Institute of Experimental Medicine",
             organization_type="research institute",sector="academia_and_research",city="Leningrad",country="Soviet Union",
             normalization_notes="Period name and city; no employment contract or successor is inferred from documented work with Pavlov."),
    ])
    cases={
        3:("Guiseppe Lupis",467,"not_started",0,"probable","needs_identity_review",None,
           "The printed Guiseppe reverses two letters of the documented Giuseppe. The distinctive surname and the dated visit to Giuseppe Lupis in the separate OSS record inventory are meaningful corroboration, but the ungraded printed original and finding aid do not prove appointment or signed identity. The original spelling is retained.",
           "Box 467 and RG 226 Italy Box 14, Folder 111: examine the full January 1943 contact report and signed personnel records. Compare the society role with the contemporary consular report; verify the start of any paid Il Mondo work separately.",("anpi",),[
               result("mazzini","Mazzini Society","Secretary (possible identity match)","professional_affiliation","medium",C,
                      "Recorded in an August 1941 consular report","documented_prewar",
                      "A contemporary consular report quoted in Ammentu identifies Giuseppe Lupis as secretary of the Mazzini Society. The match to the differently spelled OSS index entry is probable, not confirmed.",
                      "The report predates OSS but does not establish a paid role. The 1943 contact does not prove an appointment or make this an immediate pre-OSS affiliation.",
                      ("consul",),("italy","index"),location=("New York","New York","United States")),
           ]),
        12:("Nita Lussier",467,"not_started",0,"confirmed","occupation_only_found",None,
            "A 1945 OSS assignment order names Nita and Bette Lussier as separate civilians, in that order's own spelling. The unique Nita entry agrees with the index. An eyewitness memoir identifies Nita separately for her earlier education and work; Betty's education and wartime assignments are not inherited.",
            "Box 467: verify any Royal Canadian Air Force Women’s Division service and its chronology against an independent personnel record. Identify the household employer or other student job if a contemporary source survives.",("ata",),[
                result("maryland","University of Maryland","Undergraduate freshman","student","high",B,
                       "Entered in 1940","documented_prewar",
                       "Betty Lussier recalls Nita beginning as a freshman at the University of Maryland's College Park campus in 1940.",
                       "The author was there with Nita. Student status does not establish a degree or university employment.",
                       ("memoir",),("oss-order","index"),start="1940",location=("College Park","Maryland","United States")),
                result(None,None,"Household worker in exchange for room and board","employment","high",B,
                       "During early study at College Park; duration and dates unstated","documented_prewar",
                       "The memoir describes Nita doing household work for a university family in exchange for room and board.",
                       "The family is not named and the compensation was in kind. The school is not the employer, and the memoir does not establish that this was her last job.",
                       ("memoir",),("oss-order",),field="unnamed",location=("College Park","Maryland","United States")),
            ]),
        31:("Richard S Lyman",468,"not_started",0,"high_confidence","documented_prewar_employer_found",None,
            "Duke's archives and Anne C. Rose independently connect the exact name and initial to the 1940 chair appointment and wartime OSS work. The preceding Richard Lyman filing has no initial and a conflicting protected comparison, so it stays a separate profile with none of the university evidence transferred.",
            "Box 468 and Duke’s wartime correspondence: establish the earliest OSS appointment and whether the Duke chair continued alongside any assignment. Do not assign the preceding Richard Lyman dossier or count institutional research funding as salary.",(),[
                result("duke-org","Duke University","Professor of neuropsychiatry and founding chair of psychiatry","employment","high",B,
                       "Began in 1940, before the documented 1944–45 OSS work","documented_prewar",
                       "Duke's archive records Lyman as founding chair of psychiatry in 1940, before the wartime OSS work documented in his papers.",
                       "He retained the chair during the wartime period. The sources do not prove a clean departure or an immediate transfer; this is documented earlier work.",
                       ("duke","rose"),("index",),start="1940",field="named",location=("Durham","North Carolina","United States")),
                result("peking","Peiking Union Medical College","Professor","employment","high",B,
                       "Appointed in 1932","documented_prewar",
                       "Duke's archive dates Lyman's professorial appointment at Peking Union Medical College to 1932; Rose separately documents his work there in the 1930s.",
                       "This predates the 1940 Duke appointment and the documented OSS work. The original duration is not asserted.",
                       ("duke","rose"),start="1932",field="named",location=("Beijing",None,"China")),
                result("pavlov","Institute of Experimental Medicine","Physiology research collaborator","professional_affiliation","high",B,
                       "After medical graduation in 1921 and before his 1932 appointment","documented_prewar",
                       "Duke's account identifies Lyman working with Ivan Pavlov in the Institute of Experimental Medicine’s Department of Physiology in Leningrad.",
                       "The source does not name a payroll employer or establish his exact tenure in the collaboration.",
                       ("duke",),location=("Leningrad",None,"Soviet Union")),
                result("jh","Johns Hopkins University School of Medicine","Medical student, graduated in 1921","student","high",B,
                       "Graduated in 1921","documented_prewar",
                       "Duke’s archive records Lyman’s 1921 graduation from Johns Hopkins University School of Medicine.",
                       "Graduation is not employment by Johns Hopkins, and no student dates beyond graduation are asserted.",
                       ("duke",),end="1921",location=("Baltimore","Maryland","United States")),
            ]),
    }
    bundle=assemble(db,started,completed,docs,orgs,cases,prefix=P,page=286,
                    reviewer="Before OSS: separate OSS orders, institutional archives and qualified transposed-name evidence")
    for document in bundle["sources"]:
        document["access_date"]="2026-12-01"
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
