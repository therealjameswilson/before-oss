"""Open p. 143 with documented Fellers/Fenn careers and guarded Army matches."""
import argparse
from contextlib import closing
import csv
import json
from pathlib import Path
import sqlite3

from oss_research.evidence import EvidenceBundle
from oss_research.sources.army_bulk import ARMY_BULK_RECORDS, ARMY_BULK_SHA256
from scripts.army_page_review import ARMY, RESERVE, Case, MultipleConflict, build_exact_page
from scripts.count_army_name_candidates import literal_name_prefix
from scripts.generate_batch1064_opening_bundle import A, B, ROOT, source
from scripts.generate_batch1138_page228_army import C
from scripts.generate_batch1160_page250_documentary import supplied_organization
from scripts.generate_batch1163_page253_documentary import result
from scripts.generate_batch1166_page256_documentary import assemble
from scripts.list_source_inspection_gaps import select_gaps


PAGE, DATE, P = 143, "2026-12-01", "b1254-p143-open-"
REVIEWER = "Before OSS: p. 143 opening, Fellers’s assignments and Charles Fenn’s employment"
OUT = ROOT / "research/evidence-page143-opening_batch-1254_2026-12-01.json"
CSV = ROOT / "research/army_review_decisions_2026-12-01_batch1254_page143_opening.csv"
I, R, W, F = "needs_identity_review", "requires_archival_review", "in_progress", "candidate_found"
US = (None,None,"United States")
DC = ("Washington","District of Columbia","United States")
HOLD_EXACT = {
    41:(156,6,"The literal name and nonshared indexed field agree, but the card is a June 1946 technician entry after the OSS ceased. There are six D. candidates among 156 literal names; no earlier date, role or code is transferable without independent corroboration."),
    44:(317,28,"The literal name and field agree, but 28 of 317 literal Army names give C. The reserve-entry card and later Sergeant filing lack a dated corroborating unit or locality; the civilian code is withheld."),
}
EXACT = {
    6:Case("Arcadio C Felix",231,"230442","027",occupation="Social and welfare workers",image=171,
           extra="The only literal name gives C.; the dated Army card gives no agency or employer."),
    12:Case("Lorenzie D Felmlee",231,"250940","977",occupation="Glaziers",image=175,
            extra="The distinctive name and exact field agree. The category has no firm, industry assignment or worksite."),
    16:Case("Jaime P Feltman",231,"200842","503",occupation="Aircraft construction occupations, not elsewhere classified",image=174,
            extra="The Army category is not a named manufacturer or narrow trade."),
    22:Case("Howard Fener",231,"160743","698",occupation="Radio and phonograph manufacturing occupations",image=174,
            extra="The record does not establish the instrument made, work task or firm."),
    26:Case("Clem R Fennell",231,"020745","992",occupation="Student",image=304,
            extra="This late Army entry does not date school attendance or the first OSS assignment."),
    34:Case("Albert Fenza",232,"011042","221",occupation="Bartenders",image=172,
            extra="The October 1942 private entry is distinct from the printed corporal grade; the category gives no establishment."),
    36:Case("Burdette Ferch",232,"070542","999",
            extra="The exact record agrees on the distinctive name but the residual civilian field yields no specific occupation or employer."),
    37:Case("John Ference",232,"091045","992",
            extra="The October 1945 entry postdates OSS’s operational closure. No earlier education or employer is inferred for the indexed person."),
    38:Case("Jack R Fereva",232,"270142","225",occupation="Housekeepers, stewards and hostesses",image=172,
            extra="This is a grouped civilian category; the record does not specify which role or employer."),
    39:Case("Harry J Fergadiotis",232,"070242","781",occupation="Motor-vehicle mechanics and repair workers",image=175,
            extra="The near-contemporary title is a broad trade classification rather than a garage or company."),
    40:Case("Billy P Ferguson",232,"250442","703",occupation="Aircraft construction occupations, not elsewhere classified",image=174,
            extra="One of fifteen literal names gives P.; the agreement rests on the nonshared exact field, not on another Ferguson’s name."),
    41:Case("Charles D Ferguson",232,"030646","590",extra="Post-OSS record; no work category attributed."),
    44:Case("James C Ferguson",232,"160942","081",layout=RESERVE,
            extra="The common-name match is not sufficient to assign a civilian occupation."),
}
MIXED = {4:MultipleConflict("Dennis A Felio",231,
    (("280443","999",ARMY),("130543","736",ARMY)),
    "Compare the two original Army cards, the signed A. and earliest OSS posting; do not select the other name’s occupation.",
    agreeing_records=(("280443","999",ARMY),))}
HOLDS = {
    13:("Klaus W Fels",231,W,R,
        "The exact Army field and literal name both yielded no match. An apparently related name in 1940 campus materials does not independently identify this filing or establish pre-OSS work.",
        "Find signed full W., earlier locality and dated appointment, then compare any campus or workplace original.",()),
    25:("William P Fenn",231,F,I,
        "None of the nine literal Army names gives P. A scholarly article identifies a same-name missionary educator and art collector in wartime China, but the sources inspected give no independent OSS crosswalk. Charles Henry Fenn’s press and military biography is separate.",
        "Verify signed full P. and wartime assignment, then compare the 1940 news pointer, mission files and university appointments rather than borrowing Charles Fenn’s biography.",("william-fenn",)),
    35:("David M Ferber",232,W,I,
        "Neither of the two literal Army names gives M. No dated position for the unnumbered filing is independently corroborated.",
        "Verify signed M., first duty and location, then check dated career evidence.",()),
    43:("Harold Ditmars Ferguson",232,W,I,
        "The compound full name lacks a literal Army card or a verified wartime crosswalk. Occupational leads for a geologist have not established an identity or date relative to OSS.",
        "Compare signed full name and early posting before assigning any geological survey, mining or oil-company career.",()),
}
PRESS = {8:1,25:2,37:1,41:5,44:5}
NDL = "https://ndlsearch.ndl.go.jp/rnavi/occupation/MMA_23"
HOOVER = "https://oac.cdlib.org/findaid/ark:/13030/tf3s200303"
FRUS = "https://history.state.gov/historicaldocuments/frus1942v04/d80"
BERGIN = "https://www.cia.gov/resources/csi/static/oss-ho-chi-minh.pdf#page=3"
IRISH = "https://www.irishtimes.com/news/odyssey-which-ended-in-west-cork-1.1145645"
WILLIAM = ("https://www.academia.edu/64333408/For_William_Fenn_s_Elegant_Enjoyment_"
           "Western_Patronage_in_Wartime_China_1937_1949_and_the_Discovery_of_Modern_Chinese_Art")


def documents(db,b,started,completed):
    docs=list(b["sources"])
    for k,url,title,author,publisher,date,locator,quality in (
        ("fellers-hoover",HOOVER,"Bonner Frank Fellers papers, 1904–1997: finding aid",None,
         "Hoover Institution Library & Archives / Online Archive of California",None,
         "Biographical chronology, West Point, Army schools, Philippine staff and Africa service",B),
        ("fellers-ndl",NDL,"Papers of Brigadier General Bonner F. Fellers",None,"National Diet Library / MacArthur Memorial Archives",None,
         "Biographical note and Series I; earlier assignments, Cairo and 1942 War Department/OSS chronology",A),
        ("fellers-frus",FRUS,"The Minister in Egypt (Kirk) to the Secretary of State","Alexander C. Kirk",
         "Office of the Historian, Foreign Relations of the United States","1942-04-06",
         "FRUS 1942 IV, doc. 80, Cairo cable and note 2 identify Colonel Bonner F. Fellers as military attaché",A),
        ("fellers-iguchi","https://doi.org/10.4189/shes.8.147",
         "International environment and intelligence: Bonner Fellers’ years in Cairo as American Military Attaché","Haruo Iguchi",
         "Journal of Human Environmental Studies, vol. 8, no. 2 / J-STAGE","2010",
         "Pp. 147–153; opening and archival study of Fellers’s Cairo military-attaché years",C),
        ("fenn-bergin",BERGIN,"Old Man Ho: The OSS Role in Ho Chi Minh’s Rise to Political Power","Bob Bergin",
         "Studies in Intelligence, vol. 62, no. 2 / CIA Center for the Study of Intelligence","2018-06",
         "Image 3, printed p. 9; Associated Press employment in 1941, prior reporting and OSS role",C),
        ("fenn-irish",IRISH,"Odyssey which ended in west Cork: Charles Fenn obituary",None,"The Irish Times",
         "2004-06-19","Early career paragraphs; Cunard, textile sales, freelance assignment by Friday, AP reporting, and OSS recruitment and commission in 1943",C),
        ("william-fenn",WILLIAM,"For William Fenn’s Elegant Enjoyment: Western Patronage in Wartime China (1937–1949) and the ‘Discovery’ of Modern Chinese Art",
         "Amanda S. Wangwright","Spencer Museum of Art Register, vol. VIII, no. 5 (author’s deposited copy)","2019",
         "Pp. 22–39, at p. 22; a same-name missionary educator and collection donor, with no secure link to the indexed William P. Fenn",C),
    ):
        docs.append(source(P+k,url,title,author,publisher,date,locator,quality))
    orgs=[dict(supplied_organization(db,k,oid,n),key=P+k) for k,oid,n in (
        ("army-us","28a26f92-78af-5a1a-9c09-a843eb5975b4","United States Army"),
        ("west-point","a6458663-2447-50ce-aa34-4a72ffa79348","United States Military Academy"),
        ("mid","edf9db38-2c00-52b0-b1d0-6e4f6781ea59","Military Intelligence Division (G-2), United States Army"),
        ("ap","1cce547e-7a64-51d8-a283-fe048078dc74","Associated Press"),
        ("friday","15a41ddd-749d-5ab4-8ae6-66fb07a48dd9","Friday Magazine"),
    )]
    for key,name,kind,sector,country,city,note in (
        ("cunard","Cunard Line","shipping line","business_and_industry","United Kingdom",None,
         "Obituary’s historical name; no modern successor or separate ship operator inferred."),
        ("coast-school","United States Army Coast Artillery School","military school","military","United States",None,
         "The Hoover chronology uses Coast and Artillery School; retained on the affiliation."),
        ("staff-school","Command and General Staff School (Fort Leavenworth)","military school","military","United States","Fort Leavenworth",
         "Historical school distinct from later reorganizations; attendance does not name a civilian employer."),
        ("cairo","Office of the U.S. Military Attaché, Cairo","military attaché office","military","Egypt","Cairo",
         "Historical post described by FRUS; no claim of separate civilian employment with the diplomatic mission."),
    ):
        orgs.append(dict(key=P+key,canonical_name=name,historical_name=name,organization_type=kind,
                         sector=sector,country=country,city=city,normalization_notes=note))
    cases={r:(n,box,old,1,"ambiguous" if s==I else "unresolved",s,None,m,
              f"Compare original filing: {f}",("army",*ctx),[]) for r,(n,box,old,s,m,f,ctx) in HOLDS.items()}
    cases[8]=("Bonner F Fellers",231,F,1,"high_confidence","occupation_only_found",["Bonner Frank Fellers"],
        "The exact distinctive name and F. match the Hoover and National Diet Library papers. Their chronologies and the contemporaneous April 1942 Cairo dispatch corroborate Army rank, location and career; the Japanese archive identifies a later OSS assignment.",
        "Box 231: verify dated orders after the Cairo posting and the separate OSS attachment; do not infer a particular transition day or a civilian employer.",
        ("fellers-hoover","fellers-ndl","fellers-frus","fellers-iguchi"),[
            result("west-point","United States Military Academy, West Point","Military academy cadet","student","high",B,
                   "Graduation documented in 1918","documented_prewar","Fellers graduated from the U.S. Military Academy at West Point in 1918.",
                   "The academy is an educational affiliation, not civilian employment.",("fellers-hoover","fellers-ndl"),location=("West Point","New York","United States")),
            result("coast-school","Coast and Artillery School","Military school student","student","high",B,
                   "Graduation reported in 1920","documented_prewar","The Hoover chronology reports Fellers’s graduation from the Army’s coast artillery school in 1920.",
                   "The course provides pre-OSS training context, not a civilian job or later OSS rank.",("fellers-hoover",),location=US),
            result("staff-school","Command and General Staff School","Military school student","student","high",B,
                   "Graduation documented in 1935","documented_prewar","Fellers graduated from the Command and General Staff School at Fort Leavenworth in 1935.",
                   "Documented military education precedes the Philippine assignment.",("fellers-hoover","fellers-ndl"),location=("Fort Leavenworth","Kansas","United States")),
            result("army-us","General Douglas MacArthur’s staff in the Philippines","Military staff member and liaison","military_assignment","high",B,
                   "Mid-1930s; documented in February 1936, Hoover chronology gives 1935–1938","documented_prewar",
                   "Fellers served on MacArthur’s Philippine staff and liaised with Philippine President Manuel Quezon before World War II.",
                   "The two archives do not provide identical precision for the beginning; the date of the initial posting is not fixed.",("fellers-hoover","fellers-ndl"),location=(None,None,"Philippines")),
            result("cairo","United States Military Attaché, Cairo","Military attaché and observer","military_assignment","high",A,
                   "Cairo appointment reported October 1940; directly documented April 1942","documented_prewar",
                   "Fellers was the U.S. military attaché in Cairo and reported on British operations in North Africa.",
                   "The archive and diplomatic dispatch establish the earlier role, not a direct Cairo-to-OSS transfer.",("fellers-frus","fellers-ndl","fellers-iguchi"),("fellers-hoover",),location=("Cairo",None,"Egypt")),
            result("mid","War Department Army Intelligence","Reported Army intelligence appointment in Washington","military_assignment","medium",A,
                   "The National Diet Library groups the War Department and OSS assignments from July 1942; transfer date unknown","probable_immediate",
                   "The National Diet Library’s chronology places Fellers in War Department Army intelligence after Cairo and lists an OSS assignment before his Southwest Pacific posting.",
                   "The summary does not give the two appointment orders or exclude overlapping detail. It supports a likely Army intelligence predecessor, not an immediate transfer flag.",("fellers-ndl",),("fellers-hoover","fellers-frus"),location=DC),
        ])
    cases[24]=("Charles Henry Fenn",231,W,1,"high_confidence","documented_prewar_employer_found",["Charles Fenn"],
        "Bergin independently identifies Charles Fenn, the British-born AP photographer, as the wartime OSS officer. The obituary gives the same distinctive overseas career, reporting employers, 1943 wartime recruitment and subsequent Marine commission. Neither source concerns William P. Fenn.",
        "Box 231: verify the last AP assignment and exact recruiting and commission dates, then check Friday’s commission and the earlier unnamed textile employer. The cover commission is not treated as an earlier civilian employer or a pre-recruitment post.",
        ("fenn-bergin","fenn-irish"),[
            result("cunard","Cunard Line","Bellboy and later shipboard steward","employment","medium",C,
                   "Six years from age 17; stewarding reported in 1929","documented_prewar",
                   "The obituary describes Fenn’s early career aboard Cunard Line ships, first as a bellboy and later in stewarding.",
                   "Reported from his recollections; exact start, promotion dates and formal shipboard rank are not independently verified.",("fenn-irish",),field="named"),
            result(None,None,"Textile salesman","employment","medium",C,
                   "Reported for five years after leaving ship work; exact dates unknown","documented_prewar",
                   "The obituary reports textile sales work after Fenn moved to the United States.",
                   "No employing firm or exact dates were given. The work is not taken as evidence of a specific mill or retailer.",("fenn-irish",),field="unnamed",location=US),
            result("friday","Friday","Freelance photographer on assignment","professional_affiliation","medium",C,
                   "Sent to China in 1941 before Associated Press reporting","documented_prewar",
                   "Friday assigned the freelance photographer to report from China in 1941 before he was taken on by Associated Press.",
                   "A documented assignment, not evidence of salaried employment or an exclusive contract.",("fenn-irish",),("fenn-bergin",),location=(None,None,"China")),
            result("ap","Associated Press","News photographer and correspondent","employment","high",C,
                   "Joined AP in 1941; reported from overseas before returning to the United States in 1943","strongly_date_bounded",
                   "Associated Press employed Fenn as a photographer and correspondent before OSS recruited him after his return to the United States in 1943.",
                   "Both accounts agree on AP and the sequence. This is his last documented civilian employer before the reported Marine commission; no day of resignation or exact immediate OSS transfer is asserted.",("fenn-bergin","fenn-irish"),last=True,field="named"),
        ])
    extra=assemble(db,started,completed,docs,orgs,cases,prefix=P,reviewer=REVIEWER,page=PAGE)
    b["sources"]=extra.pop("sources")
    for key,items in extra.items():
        if isinstance(items,list):
            b.setdefault(key,[]).extend(items)
    return b


def build(db,compare,census,context,started,completed):
    pin=(ARMY_BULK_SHA256,ARMY_BULK_RECORDS)
    if (census["payload_sha256"],census["army_records_audited"],census["source_page"])!=(*pin,PAGE) or (
        context["payload_sha256"],context["army_records_audited"])!=pin:
        raise ValueError("Recheck pinned source data.")
    printed=db.execute("SELECT source_row_number,last_name,first_name FROM source_records WHERE source_page=?",(PAGE,)).fetchall()
    counts=census["counts_by_printed_row"]
    if len(printed)!=46 or {str(r) for r,_,_ in printed}!=counts.keys():
        raise ValueError("Recheck exact census coverage.")
    chosen=EXACT.keys()|MIXED.keys()|HOLDS.keys()|{8,24}
    pending=select_gaps(db,page=PAGE,limit=46)
    if pending["people_matching"]!=44 or not chosen <= {x["row_in_page"] for x in pending["people"]}:
        raise ValueError("Recheck the first-inspection groups.")
    groups=context["matches_by_printed_row"]
    if {int(k) for k in groups}!={4,6,8,12,16,22,24,25,34,36,40} or any(
        len(v)!=sum(counts[k].values()) for k,v in groups.items()):
        raise ValueError("Recheck literal-name groups.")
    if counts["8"] or counts["13"] or counts["24"] or counts["43"] or (
        sum(counts["25"].values()),counts["25"].get("middle_agrees",0),sum(counts["35"].values()),counts["35"].get("middle_agrees",0)
    )!=(9,0,2,0):
        raise ValueError("Recheck comparisons for the documentary cases.")
    neg=[v for v in compare["rows"] if v["row"]==13 and v["comparison_basis"]=="exact_eight_digit" and not v["matches"]]
    if len(neg)!=1:
        raise ValueError("Recheck Klaus Fels's exact-field comparison.")
    press=dict(db.execute("""SELECT s.source_row_number,COUNT(*) FROM candidate_matches c
       JOIN person_source_links USING(person_id) JOIN source_records s USING(source_record_id)
       WHERE source_page=143 AND source_row_number IN (8,25,37,41,44)
       AND candidate_type='source' AND match_assessment='unreviewed' GROUP BY 1"""))
    if press!=PRESS:
        raise ValueError("Recheck retained press pointers; no uninspected item is used as evidence.")
    eligible={str(r) for r,s,g in printed if literal_name_prefix(s,g) is not None}
    legacy=dict(census,counts_by_printed_row={r:counts[r] for r in eligible})
    b,decisions=build_exact_page(db,comparison=compare,census=legacy,page=PAGE,prefix=P,cases=EXACT,
        reviewer=REVIEWER,access_date=DATE,started=started,completed=completed,review_after_loc_discovery=True,multiple_conflicts=MIXED)
    for r,(total,middle,notes) in HOLD_EXACT.items():
        seen=counts[str(r)]
        if (sum(seen.values()),seen.get("middle_agrees"))!=(total,middle):
            raise ValueError(f"Recheck namesakes at {PAGE}/{r}.")
        i=sorted(EXACT).index(r)
        key,_,_=decisions[i]
        attempt,=[a for a in b["research_attempts"] if a["key"]==P+f"attempt-{r}"]
        update,=[u for u in b["person_updates"] if u["person_id"]==attempt["person_id"]]
        action="Box 232: verify signed full name, unit, distinct period locality and first assignment before using a civilian category."
        decisions[i]=(key,"plausible",notes)
        update.update(identity_status="ambiguous",identity_evidence=notes,research_status=I,
                      archival_review_priority="high",next_action=action)
        attempt.update(research_notes=notes,rejection_reasons="No work attributed from the held comparison.",next_action=action)
    b=documents(db,b,started,completed)
    for entry in b["sources"]:
        entry["access_date"]=DATE
    for attempt in b["research_attempts"]:
        r=int(attempt["key"].rsplit("-",1)[1])
        if r in HOLDS:
            attempt["rejection_reasons"]=HOLDS[r][4]
        if r in PRESS:
            attempt["research_notes"]+=" Saved newspaper pointers were not counted as inspected."
    if (len(b["research_attempts"]),len(b["claims"]),len(decisions))!=(20,19,15):
        raise ValueError("Recheck batch inspection, evidence and decision totals.")
    return b,decisions


if __name__=="__main__":
    cli=argparse.ArgumentParser(description=__doc__)
    for flag in ("database","comparison","name-census","context"):
        cli.add_argument("--"+flag,type=Path,required=True)
    for flag in ("started","completed"):
        cli.add_argument("--"+flag,required=True)
    args=cli.parse_args()
    with closing(sqlite3.connect(args.database.resolve().as_uri()+"?mode=ro&immutable=1",uri=True)) as db:
        b,decisions=build(db,json.loads(args.comparison.read_text()),json.loads(args.name_census.read_text()),
                          json.loads(args.context.read_text()),args.started,args.completed)
    EvidenceBundle.model_validate(b)
    OUT.write_text(json.dumps(b,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    with CSV.open("w",encoding="utf-8",newline="") as stream:
        writer=csv.writer(stream,lineterminator="\n")
        writer.writerow(("target_type","target_id","decision","rationale","reviewer","decision_version"))
        writer.writerows(("candidate_match",cid,status,note,REVIEWER,b["bundle_version"]) for cid,status,note in decisions)
