"""Review early civilian work, refugee assistance and Army chronology on page 284."""
import argparse
from contextlib import closing
from datetime import datetime
import json
from pathlib import Path
import sqlite3

from oss_research.evidence import EvidenceBundle
from oss_research.sources.army_bulk import ARMY_BULK_RECORDS, ARMY_BULK_SHA256
from scripts.generate_batch1061_bundle import sources as official
from scripts.generate_batch1064_opening_bundle import A, B, ROOT, source
from scripts.generate_batch1138_page228_army import C
from scripts.generate_batch1160_page250_documentary import supplied_organization
from scripts.generate_batch1163_page253_documentary import result
from scripts.generate_batch1166_page256_documentary import assemble

P="b1194-p284-doc-"
OUT=ROOT/"research/evidence-page284-documentary_batch-1194_2026-12-01.json"
OAC="https://oac.cdlib.org/findaid/ark:/13030/kt1h4nd95j"
PIRKER="https://www.uibk.ac.at/media/filer_public/7d/ca/7dcacd69-c231-4c79-b667-a26d0b366c63/der_sommer_des_europaischen_widerstands.pdf#page=2"
WIS="https://www.uwrf.edu/alumni/distinguished-alumni-recipients"


def build(db,comparison,started,completed):
    if datetime.fromisoformat(completed)<datetime.fromisoformat(started):
        raise ValueError("Review end must follow its beginning.")
    if (comparison["payload_sha256"],comparison["source_records_scanned"])!=(ARMY_BULK_SHA256,ARMY_BULK_RECORDS):
        raise ValueError("Use the verified, pinned Army comparison.")
    hits={r["row"]:r for r in comparison["rows"] if r["page"]==284 and r["row"] in {13,15,33}}
    if set(hits)!={13,15,33}:
        raise ValueError("Recheck both direct comparisons and the padded nonmatch.")
    for row,when in [(13,"240742"),(15,"051142")]:
        a=hits[row]
        m,=a["matches"]
        if (a["comparison_basis"],a["shared_identifier"],m["name_alignment"],m["army_entry_date_code"])!=(
            "exact_eight_digit",False,"name_agrees",when
        ):
            raise ValueError(f"Recheck identity and date at p. 284/{row}.")
    if hits[33]["comparison_basis"]!="seven_digit_zero_padded_lead" or hits[33]["matches"]:
        raise ValueError("Recheck Luberg's padded nonmatch.")
    idx,army,*_=official()
    docs=[
        dict(idx,key=P+"index",stable_url=idx["stable_url"]+"#page=284",
             archival_identifier="RG 226, Entry A1-224, Boxes 464–465",locator="Printed p. 284, rows 13, 15, and 33"),
        dict(army,key=P+"army",locator="Matched Pardee Lowe (24 July 1942) and Dyno Lowenstein (5 November 1942) Army enlistment cards; protected fields withheld"),
        dict(source(P+"hoover",OAC,"Pardee Lowe papers: collection guide","Hoover Institution Library & Archives",
                    "Online Archive of California",None,
                    "Biographical note; named secretary work, 1930 and 1932 schooling, research and military entry. Box 436: trading company; boxes 328–329 and 449: early research",B),
             archival_identifier="OAC ark:/13030/kt1h4nd95j"),
        source(P+"pirker",PIRKER,"Der Sommer des europäischen Widerstands","Peter Pirker","taz; copy hosted by the University of Innsbruck",None,
               "PDF image 2, opening biographical paragraphs: Army before 1943 application, Emergency Rescue Committee and 1933 school",C),
        dict(source(P+"nara-oss","https://www.archives.gov/files/publications/ref-info-papers/rip115.pdf#page=59",
                    "Records of the Office of Strategic Services: Research Guide","National Archives and Records Administration",
                    "National Archives and Records Administration",None,
                    "PDF image 59, credits Dyno Lowenstein with an OSS record written in August 1945; identity corroboration only",A),
             archival_identifier="Reference Information Paper 115"),
        source(P+"wis",WIS,"Distinguished Alumni Recipients: LeRoy Luberg",
               "University of Wisconsin–River Falls","University of Wisconsin–River Falls",None,
               "1967 award entry; quotes 1927 campus newspaper and identifies Madison principal, 1930 graduation and wartime OSS major",B),
    ]
    existing={
        "army":("28a26f92-78af-5a1a-9c09-a843eb5975b4","United States Army"),
        "stanford":("63b7b9f4-ee2a-51b3-b83a-d483901bdc38","Stanford University"),
        "hbs":("1ca6993a-4960-5d85-870f-9b70ccbe93ab","Harvard Business School"),
        "ipr":("b7b7e9f6-50fa-56a8-8fad-a6eec01b7cac","Institute of Pacific Relations"),
    }
    orgs=[dict(supplied_organization(db,k,*v),key=P+k) for k,v in existing.items()]
    for k,name,kind,sector,city,region,country,note in (
        ("wah","Wah Chang Trading Corporation","trading company","business_and_industry","New York","New York","United States",
         "Corporate form as named in the collection guide; do not conflate it with similarly named postwar manufacturers."),
        ("erc","Emergency Rescue Committee","refugee aid committee","labor_nonprofit_and_religion",None,None,None,
         "Historical name, not a modern successor. Recorded as affiliation without asserting compensation."),
        ("school","Karl-Marx-Schule (Berlin-Neukölln)","secondary school","academia_and_research","Berlin",None,"Germany",
         "Maintain the period name of the separate school; not an employing institution."),
        ("west","West Junior High School (Madison, Wisconsin)","public school","academia_and_research","Madison","Wisconsin","United States",
         "Historical school name in the university biography; no campus or successor inferred."),
    ):
        orgs.append(dict(key=P+k,canonical_name=name,historical_name=name,organization_type=kind,sector=sector,
                         city=city,state_or_region=region,country=country,normalization_notes=note))
    cases={
        13:("Pardee Lowe",464,"not_started",0,"high_confidence","verified_employer_found",None,
            "The distinctive literal name and exact nonshared protected field agree in the Army and printed OSS index. The dated Army card agrees with the Hoover finding aid’s 1942 military entry and catalogue of earlier jobs. No direct OSS recruitment date is documented by the finding aid.",
            "Box 464 and Hoover box 436: obtain the full trading-company appointment and its end date. Verify when the Army made its first assignment to or through OSS, rather than treating military entry as OSS entry.",
            ("army",),[
                result("wah","Wah Chang Trading Corporation","Secretary to the company president","employment","high",B,
                       "After work on the 1939 exposition and before Army entry in July 1942; actual dates not established","documented_prewar",
                       "The Hoover collection guide identifies Lowe working in New York as secretary to the president of Wah Chang Trading Corporation before he volunteered for military service in 1942.",
                       "This is the last civilian employer identified before his dated entry, not necessarily the immediate affiliation before OSS. The guide identifies the corporate role and its predecessor sequence without exact start or end dates.",
                       ("hoover",),("army","index"),field="named",last=True,location=("New York","New York","United States")),
                result(None,None,"Research assistant to Richard T. LaPiere","professional_affiliation","high",B,
                       "1932–1935","documented_prewar",
                       "The collection guide dates Lowe’s service as research assistant to Stanford professor Richard T. LaPiere from 1932 to 1935.",
                       "The guide identifies the person and work but does not establish Stanford as employer or name a separate payroll organization.",
                       ("hoover",),start="1932",end="1935"),
                result("ipr","Institute of Pacific Relations","Funded research project participant","professional_affiliation","high",B,
                       "Project funding ended in late 1936; conference work also reported later","documented_prewar",
                       "The guide identifies a research project funded by the Institute of Pacific Relations, with funding ending in late 1936.",
                       "Project funding and conference support do not establish a paid staff appointment or a national section.",
                       ("hoover",),end="1936"),
                result("stanford","Stanford University","Undergraduate student, BA awarded 1930","student","high",B,
                       "Degree awarded in 1930","documented_prewar",
                       "The collection guide records Lowe’s 1930 undergraduate degree at Stanford.",
                       "The degree does not establish employment by Stanford or pay for later research.",
                       ("hoover",),end="1930"),
                result("hbs","Harvard Business School","Graduate student, MBA awarded 1932","student","high",B,
                       "Degree awarded in 1932","documented_prewar",
                       "The collection guide records Lowe’s Harvard Business School MBA in 1932.",
                       "Education, not employment. No salary or appointment is inferred.",
                       ("hoover",),end="1932"),
            ]),
        15:("Dyno Lowenstein",464,"not_started",0,"high_confidence","occupation_only_found",["Dyno Löwenstein"],
            "The distinctive name and exact field agree in the Army and the printed index. Pirker reports his Army work and cites the May 1943 OSS application; a National Archives guide identifies the same distinctive name in wartime OSS records. The umlaut is an attested variant, not a correction of the original.",
            "Box 464: verify first unit and commission, date of the OSS transfer, and a named civilian employer before Army entry. Do not infer a paid role from refugee assistance or a job from listed interests.",
            ("army",),[
                result("army","US Army","Army prisoner-of-war interviewer","military_assignment","high",C,
                       "Army entry in November 1942; doing this work before the May 1943 OSS application","documented_prewar",
                       "Pirker documents that Löwenstein had been interviewing prisoners for the Army for several months before his May 1943 OSS application.",
                       "Army and application dates are separate. No transfer order, effective date, or civilian employer is shown.",
                       ("pirker",),("army","nara-oss"),end="1943-05"),
                result("erc","Emergency Rescue Committee","Refugee-assistance work","professional_affiliation","high",C,
                       "During exile in southern France; before arrival in the United States in May 1941","documented_prewar",
                       "Pirker describes Löwenstein helping refugees for the Emergency Rescue Committee in southern France before his departure for the United States.",
                       "The account establishes affiliation, not a salary, paid appointment or precise start date.",
                       ("pirker",),end="1941-05",location=(None,None,"France")),
                result("school","Karl-Marx-Schule in Neukölln","Secondary-school student","student","high",C,
                       "Completed secondary school in 1933","documented_prewar",
                       "Pirker records that Löwenstein completed school at the Karl-Marx-Schule in Neukölln in 1933.",
                       "This is student status; do not infer school employment.",
                       ("pirker",),end="1933",location=("Berlin",None,"Germany")),
            ]),
        33:("Leroy E Luberg",465,"not_started",0,"high_confidence","documented_prewar_employer_found",["LeRoy Luberg"],
            "The university biography links the distinctive name to Army entry as a private and subsequent OSS rank of major, the grade printed in Box 465. The seven-digit padded comparison returned no Army card and is not used as corroboration.",
            "Box 465 and Madison school records: verify the appointment span and whether there was another civilian role before the wartime Army entry. Do not backdate the documented 1946 university position.",
            (),[
                result("west","West Junior High School in Madison","Principal","employment","high",B,
                       "After the 1927 course and before his 1930 return to college","documented_prewar",
                       "The University of Wisconsin–River Falls alumni account records Luberg becoming principal at Madison’s West Junior High School after his 1927 course.",
                       "This is documented earlier work. The university’s postwar appointment is not the earlier employer, and no last civilian position is asserted.",
                       ("wis",),("index",),field="named",location=("Madison","Wisconsin","United States")),
                result("army","Army","Army entrant, private","military_assignment","high",B,
                       "Wartime entry preceding his documented service as an OSS major","documented_prewar",
                       "The university biography describes entry in the Army as a private before Luberg served as a major in OSS.",
                       "This establishes the sequence of broad affiliations, not the initial unit, enlistment day, or a direct transfer.",
                       ("wis",),("index",)),
            ]),
    }
    b=assemble(db,started,completed,docs,orgs,cases,prefix=P,page=284,
               reviewer="Before OSS: matched Army entries, archival career notes and the university record")
    for d in b["sources"]:
        d["access_date"]="2026-12-01"
    return b


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    for label in ("database","comparison"):
        p.add_argument("--"+label,type=Path,required=True)
    p.add_argument("--started",required=True)
    p.add_argument("--completed",required=True)
    a=p.parse_args()
    with closing(sqlite3.connect(a.database.resolve().as_uri()+"?mode=ro&immutable=1",uri=True)) as db:
        b=build(db,json.loads(a.comparison.read_text()),a.started,a.completed)
    EvidenceBundle.model_validate(b)
    OUT.write_text(json.dumps(b,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
