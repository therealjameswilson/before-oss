"""Open page 275 with documented schooling, service, and petroleum journalism."""
import argparse
from contextlib import closing
from datetime import datetime
import json
from pathlib import Path
import sqlite3

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1061_bundle import sources as official
from scripts.generate_batch1064_opening_bundle import B, ROOT, source
from scripts.generate_batch1138_page228_army import C
from scripts.generate_batch1160_page250_documentary import supplied_organization
from scripts.generate_batch1163_page253_documentary import result
from scripts.generate_batch1166_page256_documentary import assemble

P = "b1185-p275-opening-"
OUT = ROOT / "research/evidence-page275-opening_batch-1185_2026-12-01.json"
REVIEWER = "Before OSS: French and American service, documented schooling and pre-OSS petroleum journalism"
CAA = "https://www.collegeart.org/pdf/caa-news-print-archive/caa-news-01-90.pdf#page=4"
POST = ("https://www.washingtonpost.com/archive/local/1989/09/03/george-levitine-dies-at-73/"
        "3c9614ba-86a5-4d8e-8498-f370efd3fc75/")
LEVY = "https://archiveswest.orbiscascade.org/ark:80444/xv656353"
GUIDE = "https://www.uwyo.edu/ahc/_files/collection_guides/mining-petro2014-economic-geology.pdf#page=86"
BHR = ("https://www.cambridge.org/core/journals/business-history-review/article/"
       "squabbling-sisters-multinational-companies-and-middle-east-oil-prices/4354848B3A339EF041BD95627D9DC571")
NITZE = "https://www.trumanlibrary.gov/library/oral-histories/nitzeph3"


def build(db,started,completed):
    if datetime.fromisoformat(completed)<datetime.fromisoformat(started):
        raise ValueError("Review end must follow its beginning.")
    paired=db.execute("""
        SELECT s.source_page,s.source_row_number,s.box_number,p.display_name,p.person_id
        FROM source_records s JOIN person_source_links l USING(source_record_id)
        JOIN person_entities p USING(person_id)
        WHERE p.possible_duplicate_group='p274-275-george-levetine-levitine-b620'
        ORDER BY s.source_page,s.source_row_number
    """).fetchall()
    if [v[:4] for v in paired]!=[(274,46,448,"George Levetine"),(275,18,449,"George Levitine")] or len({v[4] for v in paired})!=2:
        raise ValueError("Reinspect the independent Levetine and Levitine source records.")
    idx,*_=official()
    docs=[
        dict(idx,key=P+"index",stable_url=idx["stable_url"]+"#page=275",
             archival_identifier="RG 226, Entry A1-224, Boxes 449–450",
             locator="Printed p. 275: George Levitine at row 18 and Walter Levy at row 35"),
        dict(idx,key=P+"index-274",stable_url=idx["stable_url"]+"#page=274",
             locator="Printed p. 274, row 46: different surname spelling, George Levetine"),
        source(P+"caa",CAA,"George Levitine, 1916–1989","Doug Farquhar","CAA News / College Art Association",
               "1990-01","January–February issue, pp. 7–8: Paris schooling and French and American wartime service",B),
        source(P+"post",POST,"George Levitine Dies at 73",None,"The Washington Post","1989-09-03",
               "Biographical paragraph preceding the postwar graduate training: student at outbreak, French Army, U.S. Army and OSS",C),
        dict(source(P+"levy",LEVY,"Walter J. Levy Papers, 1911–1998",None,
                    "University of Wyoming, American Heritage Center / Archives West",None,
                    "Biographical Note; London petroleum journal and Fortune in New York before joining OSS in 1942",B),
             archival_identifier="American Heritage Center collection 08428"),
        source(P+"guide",GUIDE,"Guide to AHC Mining and Petroleum Resources",None,
               "University of Wyoming, American Heritage Center",None,
               "PDF image 86, Walter J. Levy Papers: parallel biographical chronology for the same collection",B),
        source(P+"bhr",BHR,"Squabbling Sisters: Multinational Companies and Middle East Oil Prices","Nuno Luís Madureira",
               "Business History Review / Cambridge University Press","2018-01-30",
               "Section on the OEEC oil-price inquiry; independent identity and wartime petroleum service context",C),
        source(P+"nitze",NITZE,"Paul H. Nitze Oral History Interviews","Paul H. Nitze, interviewed by Richard D. McKinzie",
               "Harry S. Truman Presidential Library","1975-08",
               "Oil division testimony, pp. 317–318; recollection of Levy's postwar federal grade, not a pre-OSS job",C),
    ]
    orgs=[dict(supplied_organization(db,key,oid,name),key=P+key) for key,oid,name in (
        ("french-army","f61aed47-47ad-5e11-82be-3835d1bc4365","French Army"),
        ("us-army","28a26f92-78af-5a1a-9c09-a843eb5975b4","United States Army"),
        ("fortune","84be7b81-cb63-5fef-bb56-6d8289d3126d","Fortune magazine"),
    )]+[
        dict(key=P+"lycee",canonical_name="Lycée Louis-le-Grand",historical_name="Lycée Louis-le-Grand",
             organization_type="secondary school",sector="academia_and_research",city="Paris",country="France",
             normalization_notes="School attended, not a named employer."),
        dict(key=P+"paris-med",canonical_name="École de Médecine (Paris, as reported)",historical_name="École de Médecine",
             organization_type="medical school",sector="academia_and_research",city="Paris",country="France",
             normalization_notes="The source's descriptive name is retained. It does not specify degree, formal affiliation or institutional successor."),
        dict(key=P+"press",canonical_name="Petroleum Press Service",historical_name="Petroleum Press Service",
             organization_type="petroleum trade journal",sector="journalism_and_media",city="London",country="United Kingdom",
             normalization_notes="The archive identifies a trade publication, not an oil producer, refinery, distributor or petroleum operating company."),
    ]
    george=("The name exactly matches the CAA memorial and the Washington Post obituary, which describe "
            "Levitine's distinctive path through France, the two armies and OSS. The neighboring page spells "
            "the surname Levetine and lacks corroborating grade or identifier; that separate profile remains held.")
    walter=("The American Heritage Center identifies full name Walter James Levy, petroleum journalism in London "
            "and New York, and direct OSS entry in 1942. The Business History Review study independently connects "
            "the same economist and collection to OSS. Nitze recalls the same oil specialist and a P-7 grade as "
            "postwar context, not evidence that his first OSS grade or payroll date was the same.")
    cases={
        18:("George Levitine",449,"not_started",0,"high_confidence","requires_archival_review",None,george,
            "Box 449: check French demobilization, U.S. first unit and OSS appointment chronology; compare the different original spelling in Box 448 without assuming a merge.",
            ("index-274",),[
                result("lycee","Lycée Louis-le-Grand","Secondary-school pupil","student","high",B,
                       "Before medical study; exact school years unstated","documented_prewar",
                       "The CAA memorial identifies the Lycée Louis-le-Grand as the school Levitine completed before medical study.",
                       "This is attendance, not a period of employment. Dates of enrollment and completion were not inspected.",
                       ("caa",),location=("Paris",None,"France")),
                result("paris-med","École de Médecine in Paris","Medical student","student","high",B,
                       "Student in Paris up to the outbreak of World War II","documented_prewar",
                       "The CAA memorial says Levitine attended medical school in Paris until the war began; the obituary independently reports medical study at that point.",
                       "Neither source names a medical employer, confirms a degree, or identifies a later professional license.",
                       ("caa","post"),location=("Paris",None,"France")),
                result("french-army","French Army","Military service in France","military_assignment","high",B,
                       "Wartime French service before moving to the United States","documented_prewar",
                       "Both biographical sources place French Army service before his move to the United States and later OSS work.",
                       "Neither source gives a French regiment, rank, or demobilization date.",
                       ("caa","post"),location=(None,None,"France")),
                result("us-army","U.S. Army","U.S. Army service; unit unstated","military_assignment","medium",B,
                       "After moving to the United States; first date and OSS relationship unstated","temporal_relation_uncertain",
                       "Both biographical sources list U.S. Army service and OSS work after his move.",
                       "The accounts do not give his U.S. Army unit, effective induction, OSS start or formal transfer terms; this is not an immediate assignment claim.",
                       ("caa","post"),location=(None,None,"United States")),
            ]),
        35:("Walter Levy",450,"not_started",0,"high_confidence","verified_employer_found",["Walter James Levy","Walter J. Levy"],walter,
            "Box 450 and AHC 08428: seek a first appointment order, Fortune editorial or contract record, and dates for the London post. Do not classify the two publications as oil companies.",
            ("guide","bhr","nitze"),[
                result("fortune","Fortune magazine","Petroleum writer","employment","high",B,
                       "Briefly after his 1941 move to New York; joined OSS in 1942","strongly_date_bounded",
                       "The American Heritage Center records brief petroleum writing work for Fortune after Levy moved to New York and before his documented 1942 OSS entry.",
                       "This is the immediate named affiliation in the archival chronology; exact days and the publisher’s employment or commission terms are unstated. Fortune is a magazine.",
                       ("levy",),("guide","bhr"),field="named",start="1941",immediate=True,
                       location=("New York","New York","United States")),
                result("press","Petroleum Press Service","Work for a petroleum economics journal","employment","high",B,
                       "After leaving Germany in the 1930s; before his 1941 move to New York","documented_prewar",
                       "The archive says Levy moved to London and worked for Petroleum Press Service before emigrating to New York.",
                       "The exact title and dates are unstated. The institution was a publication, not a petroleum operating company.",
                       ("levy",),("guide",),field="named",location=("London",None,"United Kingdom")),
            ]),
    }
    b=assemble(db,started,completed,docs,orgs,cases,prefix=P,reviewer=REVIEWER,page=275)
    for s in b["sources"]:
        s["access_date"]="2026-12-01"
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
