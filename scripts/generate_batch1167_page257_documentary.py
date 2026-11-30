"""Publish page 257 evidence with separate occupational, civilian and military pathways."""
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

P = "b1167-p257-doc-"
OUT = ROOT / "research/evidence-page257-documentary_batch-1167_2026-11-30.json"
BANKS = "https://fraser.stlouisfed.org/title/rand-mcnally-bankers-directory-105/"
DART = "https://archive.dartmouthalumnimagazine.com/article/"


def build(db,started,completed):
    if datetime.fromisoformat(completed)<datetime.fromisoformat(started):
        raise ValueError("Review end must follow its beginning.")
    idx,army,*_=official()
    docs=[
        dict(idx,key=P+"index",stable_url=idx["stable_url"]+"#page=257",
             archival_identifier="RG 226, Entry A1-224, Boxes 417–418",locator="Printed index p. 257"),
        dict(army,key=P+"army",locator="Exact protected-field comparison for the January 1943 Army entry; serial withheld"),
        source(P+"korns","https://www.washingtonpost.com/archive/local/1994/06/10/daniel-zimmerman-dies/cb01fd2a-8de5-40fe-ba80-afa848deb15a/",
               "William Alexander Korns, Capitol Hill Aide",None,"The Washington Post","1994-06-10",
               "Named obituary within the notice: full name, Harvard graduation and wartime OSS service",C),
        source(P+"dartmouth",DART+"1942/8/1/scholarships-announced","Scholarships Announced",None,"Dartmouth Alumni Magazine",
               "1942-08","John A. Koslowski, undergraduate scholarship and baseball captaincy",C),
        source(P+"dartmouth-sports","https://dartmouthsports.com/sports/2016/6/13/211016014",
               "All-Time Game-by-Game Results (1940–59)",None,"Dartmouth College Athletics",None,
               "1942 baseball season; John A. Koslowski ’43, summer team captain",B),
        dict(source(P+"board","https://digitalcollections.hoover.org/internal/media/dispatcher/331573/full#page=63",
                    "OSS board proceedings, May 1944","Office of Strategic Services","Hoover Institution Library & Archives","1944-05",
                    "PDF image 63, section XCVI; record of entry and new assignment; protected fields withheld",A),
             archival_identifier="Hoover digital media item 331573"),
        source(P+"mary","https://www.mccormickandson.com/obituaries/mary-kourembis",
               "Mary Kourembis obituary",None,"McCormick & Son Mortuaries","2014",
               "First career paragraph; Lowell schools, City Hall, federal employment and OSS entry in 1944",C),
        source(P+"war-dept","https://www.archives.gov/research/guide-fed-records/groups/165.html",
               "Records of the War Department General and Special Staffs",None,"National Archives",None,
               "Section 165.1, agency history and statutory creation of the Department of the Army in 1947; not an employment record",B),
        dict(source(P+"entry210","https://www.archives.gov/files/iwg/declassified-records/rg-226-oss/entry-210.pdf#page=145",
                    "Records of the Office of Strategic Services, Entry 210: finding aid",None,"National Archives",None,
                    "PDF image 145, 1943–44 file expressly names Angel Kouyoumdjisky",B),
             archival_identifier="RG 226, Entry 210, WN 15759"),
        source(P+"frus","https://history.state.gov/historicaldocuments/frus1944v03/d219",
               "The Acting Secretary of State to the Ambassador in the Soviet Union, document 219",
               "Edward R. Stettinius Jr.","Office of the Historian, U.S. Department of State","1944-02",
               "Footnote 5, full first name and wartime U.S. mission; corroborates identity, not earlier work",A),
        source(P+"bank32",BANKS+"january-1932-598416/content/fulltext/rmbd_193201_10_foreignbanks",
               "Rand McNally Bankers Directory, January 1932: Foreign Banks and Bankers",None,"FRASER, Federal Reserve Bank of St. Louis",
               "1932-01","Bulgaria listings: Bourgas (Banque Bulgaro-Belge), Plovdiv (Banque de Plovdiv) and Sofia (Banque Franco-Belge et Balkanique)",C),
        source(P+"bank33",BANKS+"january-1933-598418/content/fulltext/rmbd_193301_10_foreignbanks",
               "Rand McNally Bankers Directory, January 1933: Foreign Banks and Bankers",None,"FRASER, Federal Reserve Bank of St. Louis",
               "1933-01","Bulgaria under Sofia and Plovdiv; manager and vice president respectively",C),
        source(P+"bank39",BANKS+"first-1939-edition-598430/content/fulltext/rmbd_1939first_10_foreignbanks",
               "Rand McNally Bankers Directory, first 1939 edition: Selected List of Foreign Banks and Bankers",None,
               "FRASER, Federal Reserve Bank of St. Louis","1939","Bulgaria: Bourgas, Banque Bulgaro-Belge; Sofia, Banque Franco-Bulgare head office",C),
        source(P+"french","https://institutfrancais.bg/fr/journee-portes-ouvertes-de-la-residence-de-france-samedi-24-janvier-2026-entree-libre-lors-de-visites-guidees-bulgare-francais-et-anglais/",
               "Journée « Portes Ouvertes » de la Résidence de France",None,"Institut français de Bulgarie","2026-01",
               "Historical introduction names Angel Kouyoumdjisky as a prewar Bulgarian banker with studies at the Sorbonne",B),
        source(P+"poston","https://digitalcollections.archives.csudh.edu/digital/api/collection/p16855coll4/id/10685/download#page=10",
               "The Light of Learning: Adult & Vocational Training, Education Department",
               "Education Department, Poston","California State University, Dominguez Hills Archives","1945",
               "PDF image 10, Unit II Employees: adult education supervisor",A),
        source(P+"conlin","https://digicoll.lib.berkeley.edu/record/173711/files/cubanc_35_1_01247934ta.pdf#page=7",
               "Adult Education Final Report","David A. Conlin","Bancroft Library, UC Berkeley",None,
               "PDF image 7, Unit II English classes, earlier teaching and supervisory work",A),
    ]
    orgs=[dict(supplied_organization(db,k,oid,n),key=P+k) for k,oid,n in (
        ("army","28a26f92-78af-5a1a-9c09-a843eb5975b4","United States Army"),
        ("war-dept","68b6bdd1-e6c1-5a60-8752-8c7c6ef8f961","United States War Department"),
        ("harvard","e5f0072c-47a7-55f0-9c05-800e8f04a008","Harvard University"),
        ("dartmouth","876621b2-b018-55a7-800e-242fe98b2deb","Dartmouth College"),
        ("lowell-high","2ca523ec-3add-5e10-a98a-6984f0cc9b74","Lowell High School"),
    )]
    for key,n,typ,sector,city,region,country,note in (
        ("lowell","City of Lowell, Massachusetts","municipal government","state_or_local_government","Lowell","Massachusetts","United States",
         "The source says Lowell City Hall but does not name a department or title."),
        ("lowell-school","Lowell Commercial College","commercial school","academia_and_research","Lowell","Massachusetts","United States",
         "Named as attended in the source; not a Lowell City Hall employer."),
        ("plovdiv","Banque de Plovdiv","commercial bank","finance_and_banking","Plovdiv",None,"Bulgaria",
         "Vice presidency is treated as a formal affiliation, not necessarily salaried employment."),
        ("bulgaro-belge","Banque Bulgaro-Belge","commercial bank","finance_and_banking","Bourgas",None,"Bulgaria",
         "The Bourgas listing is not the Sofia Banque Franco-Belge et Balkanique or Banque Franco-Bulgare."),
        ("franco-belge","Banque Franco-Belge et Balkanique","commercial bank","finance_and_banking","Sofia",None,"Bulgaria",
         "Historical Sofia head office named in 1932–33 directories. Do not infer a later renaming from similar bank names."),
        ("franco-bulgare","Banque Franco-Bulgare","commercial bank","finance_and_banking","Sofia",None,"Bulgaria",
         "Historical Sofia organization in the 1939 directory. Retained separately pending corporate-record evidence."),
        ("poston","Poston Unit II Adult Education Program","wartime adult education program","academia_and_research","Poston","Arizona","United States",
         "Education program within the wartime incarceration site; the staff record does not establish the specific payroll entity."),
    ):
        orgs.append(dict(key=P+key,canonical_name=n,historical_name=n,organization_type=typ,sector=sector,city=city,
                         state_or_region=region,country=country,normalization_notes=note))
    cases={
        4: ("William A Korns",417,"not_started",0,"high_confidence","needs_temporal_review",["William Alexander Korns"],
            "A detailed obituary expands the indexed A. and explicitly reports OSS service in Asia. The PA legislative biography of William R. Korns concerns a different person.",
            "Verify Harvard’s degree and the signed first OSS appointment dates and check for an intervening wartime job. No newspaper job is placed before OSS from later retrospective references.",
            (),[
            result("harvard","Harvard University","University student","student","medium",C,
                "Harvard graduation and wartime OSS service are both reported; exact dates are not in the obituary","temporal_relation_uncertain",
                "Korns graduated from Harvard University and served in OSS in Asia during the war, according to his obituary.",
                "The narrative does not give an appointment date or prove the role immediately preceding OSS.",
                ("korns",),location=("Cambridge","Massachusetts","United States")),
        ]),
        15: ("John A Koslowski",417,"not_started",0,"probable","needs_identity_review",[],
            "A contemporary scholarship notice and college sports record name John A. Koslowski at Dartmouth in 1942. Neither supplies a link to the unnumbered OSS folder. Another Koslowski in an OSS list has different initials.",
            "Compare signed full name, earlier locality and service dates; do not transfer postwar teaching or any other person’s war record to the index entry.",
            (),[
            result("dartmouth","Dartmouth College","Undergraduate and collegiate baseball captain","student","medium",C,
                "Documented college activity in 1942; identity and first OSS appointment are not fully verified","temporal_relation_uncertain",
                "A contemporary Dartmouth account documents a scholarship and baseball captaincy for a John A. Koslowski in 1942.",
                "This is a qualified student candidate, not college employment or proof of the indexed person's first OSS date.",
                ("dartmouth","dartmouth-sports"),start="1942",end="1942",location=("Hanover","New Hampshire","United States")),
        ]),
        18: ("Rudolf J Kostelecky",418,"occupation_only_found",1,"confirmed","occupation_only_found",[],
            "The dated OSS survey entry XCVI agrees on the full initialized name and protected field and matches the Army card's precise entry date. The neighboring entries are different people.",
            "Look for an employer named on the signed work record and an Army unit or duty before the first OSS assignment. Do not use the Douglas Aircraft employer from another paragraph.",
            ("army",),[
            result("army","Army","U.S. Army service; pre-transfer unit not stated","military_assignment","confirmed",A,
                "Army entry on January 7 and OSS assignment on September 11, 1943","explicit_immediate",
                "Kostelecky entered the Army on January 7, 1943, and was assigned to OSS in theater on September 11, 1943.",
                "The personnel survey gives exact transition dates but no pre-transfer Army unit. Transport duties given for Bari are already within OSS.",
                ("board",),("army",),start="1943-01-07",end="1943-09-11",immediate=True),
        ]),
        28: ("Mary Kourembis",418,"not_started",0,"high_confidence","documented_prewar_employer_found",[],
            "The exact distinctive name and explicit 1944 OSS employment agree with the indexed identity. The obituary narrates her education, city employment and subsequent federal post in that order.",
            "Request Lowell payroll or personnel records for the job title and obtain the signed federal appointment to resolve the precise component and initial OSS date.",
            (),[
            result("lowell","Lowell City Hall","Municipal employee; title not stated","employment","high",C,
                "Before accepting federal employment and joining OSS in 1944","documented_prewar",
                "Kourembis worked at Lowell City Hall before taking federal employment in Washington.",
                "Named earlier municipal work, not an immediate pre-OSS post or last civilian job; the later federal employment intervened.",
                ("mary",),location=("Lowell","Massachusetts","United States")),
            result("war-dept","Department of the Army","Federal civilian employment; office unspecified","employment","medium",C,
                "Reported before 1944 OSS entry; exact dates and agency appointment unavailable","probable_immediate",
                "The obituary places federal Army-related employment before OSS but uses a later department name.",
                "The wartime War Department is the period organization consistent with that wording, not a verified exact component. The retrospective terminology and date gap keep this qualified.",
                ("mary",),("war-dept",),location=("Washington","District of Columbia","United States")),
            result("lowell-school","Lowell Commercial College","Commercial college student","student","high",C,
                "Completed before the reported sequence of local employment, federal work and OSS","documented_prewar",
                "Kourembis was a graduate of Lowell Commercial College.",
                "The obituary describes schooling, not employment, and gives no completion date.",
                ("mary",),location=("Lowell","Massachusetts","United States")),
            result("lowell-high","Lowell High School","High school student","student","high",C,
                "Completed before the reported municipal and federal work sequence","documented_prewar",
                "Kourembis graduated from Lowell High School.",
                "The obituary establishes education, not employment; graduation year unspecified.",
                ("mary",),location=("Lowell","Massachusetts","United States")),
        ]),
        31: ("Angel N Kouyoumdjisk",418,"not_started",0,"high_confidence","documented_prewar_employer_found",
             ["Angel Kouyoumdjisky","Angelo Kojoumdjisky","Angelo Kouyoumdjisky","Ангел Нисимов Куюмджийски"],
            "The NARA Entry 210 finding aid and contemporary FRUS document identify Angel Kouyoumdjisky with wartime U.S. service. Distinctive spelling variants, Bulgarian banking, and the same forename join the successive financial directories and independent French institutional history.",
            "Request Box 418 and the 1943–44 Entry 210 file for first recruitment, Treasury or Army appointment dates, and any later civilian role. Do not infer the last employer from directory dates.",
            ("entry210","frus"),[
            result("franco-bulgare","Banque Franco-Bulgare","General manager","employment","high",C,
                "Listed in the first 1939 edition","documented_prewar",
                "The 1939 directory lists A. Kouyoumdjisky as general manager of Banque Franco-Bulgare in Sofia.",
                "This is the occupied executive post reported at publication, not a dated end of employment or the immediate role before OSS.",
                ("bank39",),("entry210","french"),location=("Sofia",None,"Bulgaria")),
            result("franco-belge","Banque Franco-Belge et Balkanique","General manager","employment","high",C,
                "Listed in the 1932 and 1933 directory editions","documented_prewar",
                "Both directory editions list Angelo Kouyoumdjisky as general manager at the Sofia head office.",
                "These editions document the position at those observations, not its exact starting or ending date.",
                ("bank32","bank33"),("entry210","french"),location=("Sofia",None,"Bulgaria")),
            result("plovdiv","Banque de Plovdiv","Vice president","professional_affiliation","high",C,
                "Listed in the 1932 and 1933 directory editions","documented_prewar",
                "The 1932 and 1933 directories list Angelo Kouyoumdjisky as a vice president of Banque de Plovdiv.",
                "The formal title is sourced but the directory does not establish a salary or when he joined or left the bank.",
                ("bank32","bank33"),("entry210",),location=("Plovdiv",None,"Bulgaria")),
            result("bulgaro-belge","Banque Bulgaro-Belge","President","professional_affiliation","high",C,
                "Listed in the January 1932 and first 1939 editions","documented_prewar",
                "Both editions list Angelo Kojoumdjisky as president of Banque Bulgaro-Belge in Bourgas.",
                "Directory office is not treated as proof of a salaried appointment or a continuous date range.",
                ("bank32","bank39"),("frus","french"),location=("Bourgas",None,"Bulgaria")),
        ]),
        45: ("Kazue Kozeni",418,"not_started",0,"probable","needs_identity_review",[],
            "Contemporary Poston documents agree on the exact uncommon name and adult education title. Neither identifies an OSS appointment or independently bridges the unnumbered index filing.",
            "Compare signed dossier and original Poston release and appointment records to identify the same person and sequence. Do not assign an Arkansas school or first OSS day from family recollection.",
            (),[
            result("poston","Unit II, Adult Education","Adult education supervisor and English instructor","employment","medium",A,
                "Final report identifies teaching from 1942 and a 1945 staff record confirms Unit II employment","temporal_relation_uncertain",
                "Poston records identify Kazue Kozeni as an adult-education supervisor and English instructor in Unit II.",
                "The staff list identifies employment at the program, not its exact payroll agency; the first OSS date and identity linkage are unverified.",
                ("poston","conlin"),location=("Poston","Arizona","United States")),
        ]),
    }
    return assemble(db,started,completed,docs,orgs,cases,prefix=P,page=257,
                    reviewer="Before OSS: municipal service, Bulgarian banking directories, Army reassignment and qualified education cases")


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--database",type=Path,required=True)
    p.add_argument("--started",required=True)
    p.add_argument("--completed",required=True)
    a=p.parse_args()
    with closing(sqlite3.connect(a.database.resolve().as_uri()+"?mode=ro&immutable=1",uri=True)) as db:
        b=build(db,a.started,a.completed)
    EvidenceBundle.model_validate(b)
    OUT.write_text(json.dumps(b,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
