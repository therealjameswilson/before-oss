"""Save initial page 260 cases with diplomatic, research and academic evidence."""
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

P = "b1170-p260-open-"
OUT = ROOT / "research/evidence-page260-opening_batch-1170_2026-11-30.json"


def build(db, started, completed):
    if datetime.fromisoformat(completed) < datetime.fromisoformat(started):
        raise ValueError("Review end must follow its beginning.")
    idx,*_ = official()
    docs = [
        dict(idx,key=P+"index",stable_url=idx["stable_url"]+"#page=260",archival_identifier="RG 226, Entry A1-224, Boxes 423–424",locator="Printed p. 260"),
        source(P+"tolts","https://www.demoscope.ru/weekly/2017/0733/nauka04.php","Новые страницы биографии Евгения Кулишера",
               "Mark Tolts","Demoscope Weekly, Higher School of Economics Institute of Demography","2017-06",
               "Sections on university study, Kyiv, Berlin, emigration and U.S. employment; notes 37–39, 51–53 and 64–68",C),
        source(P+"ilo-publication","https://iucat.iu.edu/ius/3191845","The Displacement of Population in Europe",
               "Eugene M. Kulischer","International Labour Office, bibliographic record at Indiana University Libraries","1943",
               "Named author and Montreal imprint; the catalog entry does not by itself establish a contract",B),
        source(P+"nypl","https://nyplorg-data-archives.s3.amazonaws.com/uploads/collection/generated_finding_aids/mss922.pdf#page=80",
               "Guide to the Emergency Committee in Aid of Displaced Foreign Scholars records",None,"New York Public Library",None,
               "PDF image 80, Kulischer, Eugene Michel, 1934 and 1941–1944; committee correspondence is not employment",B),
        source(P+"usni","https://www.usni.org/magazines/proceedings/1936/september/book-reviews","Maritime Neutrality to 1780: contemporary book review",
               None,"United States Naval Institute, Proceedings","1936-09",
               "Review of Kulsrud’s book explicitly describes his then-current University of Louisville faculty appointment",C),
        source(P+"pinkett","https://www.archives.gov/files/about/history/harold-pinkett-transcript.pdf#page=10","Harold Pinkett oral history transcript",
               "Harold Pinkett","National Archives",None,"PDF image 10, Kulsrud’s records work; does not establish the 1942 chronology",B),
        dict(source(P+"frus1941","https://history.state.gov/historicaldocuments/frus1941v05/d388",
                    "Memorandum of Conversation, by the Assistant Chief of the Division of Far Eastern Affairs (Smyth)",
                    "Smyth, U.S. Department of State","Office of the Historian, U.S. Department of State","1941-12-01",
                    "Document 388, opening paragraph; identifies Colonel Kunjara as the Thai Minister’s military attaché in Washington",A),
             archival_identifier="FRUS 1941, The Far East, vol. V, doc. 388"),
        source(P+"nps","https://www.nps.gov/parkhistory/online_books/oss/chap9.pdf#page=24","OSS Training in the National Parks and Service Abroad in World War II, chapter 9",
               "John Whiteclay Chambers II","National Park Service","2008","PDF image 24, printed p. 402; names Kharb Kunjara as the legation’s air attaché in the spring 1942 narrative",B),
        source(P+"thai-mfa","https://image.mfa.go.th/mfa/0/4OJCTby7gE/Books/Thai_Foreign_Policy_1932-1946_Charivat.pdf#page=322",
               "Thai Foreign Policy 1932–1946","Charivat Santaputra","Thailand Ministry of Foreign Affairs, digital edition",None,
               "PDF image 322, Free Thai movement section; military attaché Colonel Kharb Kunjara",B),
    ]
    orgs=[dict(supplied_organization(db,"louisville","f8a92acc-6581-53a1-99eb-d79144caaade","University of Louisville"),key=P+"louisville")]
    for k,n,typ,sector,city,region,country,note in (
        ("ilo","International Labour Office","international secretariat","labor_nonprofit_and_religion","Montreal","Quebec","Canada","Historical wartime office of the International Labour Organization; Montreal is the headquarters, not presumed to be his sole work location."),
        ("berlin","University of Berlin","university","academia_and_research","Berlin",None,"Germany","Historical English form used for the 1920s–1930s institution, not renamed in evidence to a modern successor."),
        ("kyiv","Saint Vladimir University (Kyiv)","university","academia_and_research","Kyiv",None,None,"Historical institutional name recorded for the period of political transition; the affiliation does not imply a salaried post."),
        ("petersburg","University of Saint Petersburg","university","academia_and_research","Saint Petersburg",None,"Russian Empire","Earlier student affiliation. Do not conflate this with a later and disputed claim that he taught there."),
        ("legation","Thai Legation in Washington","diplomatic mission","federal_government","Washington","District of Columbia","United States","Historical Thai Legation; geographical location is the U.S., but the appointment was Thai, not American military service."),
    ):
        orgs.append(dict(key=P+k,canonical_name=n,historical_name=n,organization_type=typ,sector=sector,city=city,
                         state_or_region=region,country=country,normalization_notes=note))
    cases={
        41:("Eugene M Kulischer",423,"not_started",0,"high_confidence","verified_employer_found",
             ["Eugene Michel Kulischer","Evgenii Mikhailovich Kulisher","Евгений Михайлович Кулишер"],
             "Tolts documents the exact demographer’s transition to OSS in 1943. The initialized name and contemporary International Labour Office title match the author, and NYPL records affirm the full name and wartime academic chronology. Earlier roles of his brothers are not assigned to him.",
             "Box 423: verify the starting appointment and department, precise pay and dates at the International Labour Office, and contemporaneous faculty papers for any disputed tenure.",("nypl",),[
            result("ilo","Международное бюро труда","Migration researcher","employment","high",C,
                   "Engaged in early 1942; Tolts’s account makes OSS the next workplace in 1943","explicit_immediate",
                   "Kulischer worked for the International Labour Office on wartime European migration before taking an OSS position in 1943.",
                   "Tolts explicitly describes temporary staff work, followed by OSS. The 1943 Montreal publication corroborates the project and author, not a precise date of departure or every workplace location.",
                   ("tolts",),("ilo-publication",),start="1942",immediate=True,field="named"),
            result("berlin","Берлинский университет","University teacher","employment","high",C,
                   "From 1921; dismissal dated 1933 by Tolts and 1934 in earlier self-reported chronology","documented_prewar",
                   "Tolts identifies Kulischer as a teacher at the University of Berlin starting in 1921, and places the loss of the post in 1933.",
                   "The account reports an earlier self-stated end date of 1934. The post itself is documented, but the dataset does not silently fix the end year.",
                   ("tolts",),start="1921",location=("Berlin",None,"Germany"),field="named"),
            result("kyiv","Киевский университет св. Владимира","Privatdozent in criminal law","professional_affiliation","high",C,
                   "University approved lectures in November 1918; listed by January 1919","documented_prewar",
                   "The Kyiv university records cited by Tolts list Kulischer in criminal law as a Privatdozent by January 1919.",
                   "The documentation establishes an appointment to lecture, not a salary or an exact appointment end date.",
                   ("tolts",),location=("Kyiv",None,None)),
            result("petersburg","Петербургский университет","Student in mathematics and law","student","high",C,
                   "Early education before his later teaching posts; terms not reconstructed","documented_prewar",
                   "Tolts’s examination of academic records places Kulischer at Saint Petersburg University, first in physics and mathematics and then in law.",
                   "The stronger documentary record is for study. The separate report of teaching at Petrograd could not be verified and is not published as a job.",
                   ("tolts",),location=("Saint Petersburg",None,"Russian Empire")),
        ]),
        44:("Carl J Kulsrud",423,"not_started",0,"probable","needs_identity_review",[],
             "The contemporaneous USNI review gives the distinctive exact name and role. An Archives oral history describes later related federal records work but does not identify this unnumbered OSS filing.",
             "Box 423: confirm the disposition of faculty work, any intervening Soil Conservation Service activity and the first OSS assignment. Check dated university and signed personnel records before assigning immediate employment.",("pinkett",),[
            result("louisville","University of Louisville","Assistant professor of history and political science","employment","medium",C,
                   "In post by September 1936; departure date unknown","documented_prewar",
                   "The September 1936 Proceedings review identifies Carl J. Kulsrud as an assistant professor of history and political science at the University of Louisville.",
                   "The faculty post is explicitly dated for the candidate. The link from this scholar to the specific OSS filing is qualified.",
                   ("usni",),("pinkett",),location=("Louisville","Kentucky","United States"),field="named"),
        ]),
        46:("Kharb KunJara",424,"not_started",0,"high_confidence","completed",["Kharb Kunjara","Khap Khunchon","Mom Luang Kharb Kunjara"],
             "The 1941 diplomatic memorandum identifies the military attaché Colonel Kunjara. The NPS history and Thai foreign-policy reference connect his distinctive full name and diplomatic role with the later U.S. wartime liaison. The index capitalization is retained.",
             "Box 424: confirm first formal relationship with OSS and whether changes to his Thai appointment occurred; the evidence does not establish a U.S. payroll or a civilian employer.",("thai-mfa",),[
            result("legation","Thai Minister’s Military Attaché","Thai military attaché; also described as air attaché","government_assignment","high",A,
                   "In post in Washington on 1 December 1941; still identified as air attaché in March 1942","documented_prewar",
                   "The State Department’s December 1941 memorandum identifies Colonel Kunjara as the Thai military attaché; the National Park Service history later names him as air attaché at the legation.",
                   "The office is documented before the OSS relationship. The records do not establish a formal transfer, whether the appointments overlapped, or employment by the United States.",
                   ("frus1941","nps"),("thai-mfa",),location=("Washington","District of Columbia","United States")),
        ]),
    }
    return assemble(db,started,completed,docs,orgs,cases,prefix=P,page=260,
                    reviewer="Before OSS: the International Labour Office, Thai Legation and qualified Louisville case")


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
