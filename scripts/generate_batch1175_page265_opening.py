"""Record sourced teaching and two European archival referrals on page 265."""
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

P = "b1175-p265-opening-"
OUT = ROOT / "research/evidence-page265-opening_batch-1175_2026-11-30.json"


def build(db, start, end):
    if datetime.fromisoformat(end) < datetime.fromisoformat(start):
        raise ValueError("Review end must follow its beginning.")
    idx, *_ = official()
    docs = [
        dict(idx,key=P+"index",stable_url=idx["stable_url"]+"#page=265",
             archival_identifier="RG 226, Entry A1-224, Boxes 431–432",locator="Printed p. 265; reviewed rows 24, 36 and 45"),
        source(P+"bard","https://www.bard.edu/library/archive/newspapers/students/Bardian/1940/BA40_10_18.pdf#page=2",
               "Langsam on War",None,"The Bardian / Bard College Library","1940-10-18",
               "PDF image 2, campus lecture identifies the speaker as Professor Walter Consuelo Langsam of Union College",C),
        source(P+"review","https://academic.oup.com/ahr/article-abstract/44/4/852/68678",
               "An Imperial Understatement","Walter Consuelo Langsam","The American Historical Review","1939-07",
               "Volume 44(4), p. 852. Title/byline metadata gives the author's Union College affiliation",C),
        source(P+"augustana","https://collections.carli.illinois.edu/digital/api/collection/aug_observer/id/15086/download#page=1",
               "Dr. Walter C. Langsam Scheduled To Be Commencement Speaker",None,"Augustana Observer / CARLI Digital Collections","1963-05-08",
               "Volume 61(27), front page; Columbia and Union faculty work, and two years of wartime OSS service",C),
        source(P+"witze","https://www.airandspaceforces.com/app/uploads/2024/09/AFmag_1971_08.pdf#page=56",
               "Tribute to Dr. Walter C. Langsam","Claude Witze","Air Force Magazine","1971-08",
               "PDF image 56; former pupil recalls his Columbia College faculty role in 1930 and explicitly names his subsequent OSS service",C),
        source(P+"notice","https://www.herbwalker.com/obituaries/walter-langsam",
               "Dr. Walter Consuelo Langsam obituary",None,"Walker Funeral Homes, published obituary copy","1985-08",
               "Career paragraph; dates teaching at Columbia 1927–1938 and Union 1938–1945, Columbia doctorate 1930",C),
        source(P+"gettysburg","https://www.gettysburg.edu/about-the-college/college-history/college-presidents/langsam",
               "Walter Consuelo Langsam",None,"Gettysburg College",None,
               "Full name and historical specialization; context only",B),
        source(P+"langballe","https://slaegtsbibliotek.dk/2023/932362.pdf#page=119",
               "Modstandsarbejdet Landet over: Randers account",None,"Danskernes Historie Online digital copy",None,
               "PDF image 119, calls the candidate a physician in Randers and dates local resistance leadership to wartime",C),
        source(P+"white","https://bibliotek.dk/materiale/den-hvide-brigade_aage-svendstorp/work-of:870970-basis:04680227",
               "Den hvide Brigade: danske Lægers Modstand", "Aage Svendstorp (editor)","Bibliotek.dk national catalogue","1945",
               "Contents identify Mogens Langballe's contribution as a physician author; the contents are not a dated employment statement",B),
        dict(source(P+"french-res","https://www.museedelaresistanceenligne.org/musee/doc/pdf/ressource_source/SHDGR_16P_L.pdf#page=267",
                    "Répertoire des dossiers individuels de résistants: L",None,"Service historique de la Défense / Musée de la Résistance en ligne",None,
                    "PDF image 267, Ernest Jean Baptiste Lannebere, Bayonne; birth year differs from the second finding aid",A),
             archival_identifier="SHD GR 16 P 33693"),
        dict(source(P+"french-ac","https://www.museedelaresistanceenligne.org/musee/doc/pdf/ressource_source/249.pdf#page=1014",
                    "Répertoire des dossiers individuels, AC 21 P",None,"Service historique de la Défense / Musée de la Résistance en ligne",None,
                    "PDF image 1014, same full name and Bayonne, but different birth year; name index only",A),
             archival_identifier="SHD AC 21 P 585757"),
    ]
    orgs=[
        dict(supplied_organization(db,"columbia","87e3d52a-9ace-512a-9677-e966b7fbd5e5","Columbia University"),key=P+"columbia"),
        dict(key=P+"union",canonical_name="Union College",historical_name="Union College",
             organization_type="college",sector="academia_and_research",city="Schenectady",state_or_region="New York",country="United States",
             normalization_notes="The Schenectady college named in contemporary sources; not similarly named institutions elsewhere."),
    ]
    cases = {
        24: ("Mogens Langballe",431,"not_started",0,"probable","needs_identity_review",None,
            "A Danish resistance history and a national catalogue entry corroborate a physician and wartime participant of this uncommon name. Neither gives a precise employer or independent link to the unnumbered OSS filing; wartime physician status alone does not establish when he began paid work.",
            "Box 431: compare the signed full name and first association with the Randers papers; consult the original 1945 contributions and contemporary medical directory for a dated employer.",
            ("langballe","white"),[]),
        36: ("Walter C Langsam",431,"not_started",0,"high_confidence","documented_prewar_employer_found",["Walter Consuelo Langsam"],
            "The 1940 Bard newspaper gives the uncommon full name and exact Union College faculty role. The Augustana account and the former student's published recollection independently identify Walter C. Langsam as an OSS participant and professor at Columbia and Union. Gettysburg independently expands the name.",
            "Box 431: find the effective OSS appointment, any leave from Union College, and whether any other work intervened. The overlapping wartime faculty dates do not establish an immediate transfer.",
            ("gettysburg","review"),[
                result("columbia","Columbia College, Columbia University","Professor of history","employment","high",C,
                    "1927–1938 in obituary; former student corroborates that he taught by 1930","documented_prewar",
                    "A former student recalls taking modern European history with Langsam at Columbia College. The obituary dates the Columbia appointment to 1927–1938.",
                    "These are earlier teaching dates, not the end of his entire civilian career. Columbia College is part of Columbia University.",
                    ("witze","notice"),("augustana",),start="1927",end="1938",field="named",location=("New York","New York","United States")),
                result("union","Union College","Professor of history","employment","high",C,
                    "At Union by 1938–1940; wartime tenure and OSS may overlap","documented_prewar",
                    "The Bardian identified the lecturer as Professor Walter Consuelo Langsam of Union College in October 1940. Its attribution agrees with his 1939 journal byline.",
                    "The obituary dates the beginning to 1938 and reports teaching through 1945. Separate wartime OSS service may overlap; do not treat 1945 as the date of transfer or the end of a last civilian job before OSS.",
                    ("bard","review","notice"),("augustana",),start="1938",field="named",location=("Schenectady","New York","United States")),
                result("columbia","Columbia University","Doctoral student","student","high",C,
                    "Doctoral degree received in 1930","documented_prewar",
                    "His career obituary reports that he earned a doctorate from Columbia University in 1930.",
                    "Degree year does not establish when his studies began or the duration of simultaneous faculty work.",
                    ("notice",),("witze",),end="1930",location=("New York","New York","United States")),
            ]),
        45: ("Ernest Lannebere",432,"not_started",0,"ambiguous","needs_identity_review",None,
            "Two French military archive finding aids give the same expanded name, Bayonne, and day and month, but record birth years ten years apart. Neither verifies the unnumbered OSS filing or a pre-OSS occupation. The discrepancy could be clerical, but neither chronology is adopted.",
            "Box 432: compare original signed name, date, occupation and first Allied appointment against both SHD dossiers; retain both references without choosing a birth year.",
            ("french-res","french-ac"),[]),
    }
    b=assemble(db,start,end,docs,orgs,cases,prefix=P,page=265,
               reviewer="Before OSS: contemporary teaching evidence and cautious cross-archive referrals")
    sources={d["key"][len(P):]:d["stable_url"] for d in docs}
    for attempt in b["research_attempts"]:
        r=int(attempt["key"].rsplit("-",1)[1])
        attempt["research_notes"]+=" Reviewed context: "+"; ".join(sources[k] for k in cases[r][9])+"."
        if r!=36:
            attempt["rejection_reasons"]=cases[r][7]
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
