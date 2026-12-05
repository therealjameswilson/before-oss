"""Box 623: resolve Provensen, document Pruden's earlier service, and correct Prunier's chronology."""
from __future__ import annotations

import argparse
from contextlib import closing
from datetime import datetime
import json
from pathlib import Path
import sqlite3

from oss_research.evidence import EvidenceBundle
from scripts.compare_reviewed_army_fields import compare
from scripts.generate_batch1061_bundle import sources as official
from scripts.generate_batch1064_opening_bundle import A, B, ROOT, source
from scripts.generate_batch1163_page253_documentary import result
from scripts.generate_batch1166_page256_documentary import assemble
from scripts.generate_batch1270_access_resolutions import index_doc
from scripts.generate_batch1276_box527_recheck import ARCHIVE, C, TEMPORAL, existing_org
from scripts.generate_batch1280_box541_recheck import ARMY_ID

DATE, PAGE, BOX, LOC = "2026-12-05", 379, 623, "230/86/38/07"
PREFIX = "b1359-box623-"
OUT = ROOT / f"research/evidence-box623-closeout_batch-1359_{DATE}.json"
OLD = ROOT / "research/evidence-page379-prosnik-psilopoulos-review_batch-778_2026-10-13.json"
REVIEWER = "Before OSS: Box 623 documentary review"
U,H,CONF = "unresolved","high_confidence","confirmed"
EARLY,UNCERTAIN = "documented_prewar","temporal_relation_uncertain"
EMP,OCC = "documented_prewar_employer_found","occupation_only_found"
ALICE,CHARLES,PALMIRO,KNOX,HENRY,VIRGINIA = 6,7,8,13,17,20
NOTES = {ALICE:"Extract fr",18:"French"}
STANDARD,ERC = "enlistment","enlisted_reserve_corps"
ARMY = {
    5:("280342","1942-03-28","419","Skilled occupations in textile manufacture, not elsewhere classified",173,STANDARD),
    PALMIRO:("140341","1941-03-14","044","Commercial artists",171,STANDARD),
    9:("050542","1942-05-05","306","General farmers",172,STANDARD),
    15:("221042","1942-10-22","126","Paymasters, payroll clerks and timekeepers",171,STANDARD),
    HENRY:("240842","1942-08-24","902","Unskilled occupations in manufacture of automobiles, not elsewhere classified",174,ERC),
    21:("200642","1942-06-20","226","Cooks, except private family",172,STANDARD),
}
BEFORE_OSS = {5,PALMIRO,9,HENRY}
SHORT = {2,CHARLES,10,11}
STATUS = {r:TEMPORAL for r in ARMY} | {ALICE:EMP,KNOX:EMP,HENRY:OCC}
IDS = dict.fromkeys((*ARMY,CHARLES,KNOX,VIRGINIA),H) | {ALICE:CONF,HENRY:CONF}
CONTEXT = {2:("army-data",),ALICE:("roster","design","katz","pw","nccil","wapo-alice"),
           CHARLES:("army-data","charles-obituary"),10:("army-data",),11:("army-data",),
           KNOX:("division","knox-bmv","knox-guard","worthington"),
           HENRY:("prunier-interview","prunier-nps","prunier-cbs","prunier-boston"),
           18:("fr-resistance",),VIRGINIA:("afsa","pryor-obituary")}
CASES = {
    2:("Walter R Prosser","second lieutenant Army work 1940",
       "The shortened-field Army comparison gave no match and is not an officer roster. Checked name and rank leads do not establish an earlier occupation or assignment.",
       "Read original officer orders and the signed name, then compare dated employment and service evidence."),
    3:("Willie R Prostov","William Prostov wartime work 1940",
       "The printed spelling and alternate given-name search did not yield corroborated adult identity or employment.",
       "Check the signed spelling, full name and wartime appointment before accepting alternate spellings."),
    4:("George Prott","OSS George Prott civilian work 1940",
       "The unnumbered filing and checked namesakes lack a common dated identifying event.",
       "Find signed full name, original appointment and dated work history."),
    5:("Leonard S Prout","Army 1942 textile manufacturing employer",
       "The exact Army card gives March 1942 entry and a skilled textile manufacturing category, not a named mill or exact duties.",
       "Find a signed work statement and first OSS posting."),
    ALICE:("Alice R Provensen","Alice Twitchell Walter Lantz Presentation Branch SP-8",
       "The September 1945 Presentation Branch roster identifies Alice Provensen at exactly the indexed SP-8 grade. Scholarly and trade accounts connect the illustrator to the branch and place Walter Lantz animation work earlier. The birth name is documented as Alice Twitchell, without expanding the printed R. Extract fr remains literal.",
       "Seek the dated OSS appointment and the studio departure record before calling the studio the direct predecessor."),
    CHARLES:("Charles Provenzano","Charles Louis Calogero Provenzano Navy OSS Specialist",
       "The same unusual name, Navy specialist grade and explicit OSS service in the obituary support the identity. It reports Navy service but neither enlistment nor OSS transfer dates. Its description of a later antiques business cannot establish prewar work.",
       "Find the Navy enlistment and first OSS duty orders. Keep this filing separate from Palmiro Provenzano."),
    PALMIRO:("Palmiro P Provenzano","Army 1941 commercial artist earlier studio",
       "The exact March 1941 Army card names the commercial artists category, not an employer. The nearby Charles filing is separate; a shared surname and creative field do not establish a connection.",
       "Confirm the named studio or other workplace and individual OSS chronology."),
    9:("Charles N Province","Army 1942 general farmer earlier employment",
       "The exact May 1942 Army card has a general farmers category. It does not show farm ownership, self-employment or a named agricultural employer.",
       "Locate dated farm evidence and the first OSS order."),
    10:("Earl B Provost","Navy SK1C storekeeper WWII occupation",
        "The printed Navy grade and shortened protected field do not identify earlier civilian work, and a comparison to the Army enlistment file produced no short-field lead.",
        "Use Navy service records and the signed prior-employment statement; do not infer a shop from the military rate."),
    11:("Edward A Provost","WWII Army Navy occupation 1940",
        "The short-field Army comparison gave no hit and independent name leads do not establish this person's identity or work.",
        "Verify the original protected field, branch, and signed full name."),
    12:("John S Pruden","1940 occupation dated original office",
        "No reviewed independent evidence links the unnumbered filing to an earlier job. The adjacent Knox Pruden is not proof of family or professional association.",
        "Use dated paperwork and the signed full name to distinguish namesakes."),
    KNOX:("Knox P Pruden","74th Brigade Ohio 37th Division Assistant Adjutant General 1941",
          "The 1941 division yearbook names Major Knox P. Pruden as assistant adjutant general and lists earlier infantry service and schools. It complements the Ohio auditor and National Guard command records; later OSS and Army transfer dates remain unresolved.",
          "Read the original Army and OSS orders. Do not assume the state auditor role was immediately prior to OSS."),
    14:("George Prudhomme","Prudhomme Prud homme wartime 1940 work",
         "Core name and punctuation variants do not distinguish the filing from unlinked civilian and service namesakes.",
         "Confirm the signed surname, original assignment and prior occupation."),
    15:("James B Pruett","October 1942 Army paymaster payroll occupation",
         "The exact Army card supplies a date and a payroll-related category but names no prior employer or dated OSS transfer.",
         "Find the employing firm and prior duties with a dated record, plus original orders."),
    16:("William A Pruett","World War II 1940 employment OSS",
         "The unnumbered filing does not distinguish this person from others with the same name or connect him to the adjacent Pruett.",
         "Find an original signed full name and independent service and occupation corroboration."),
    HENRY:("Henry A Prunier","Army Enlisted Reserve 1942 Assumption Berkeley 1943 cryptology Missouri",
          "The 1942 matched record is a reserve card. Prunier said the Army let him finish his junior year at Assumption and later sent him to Berkeley; the CBS account dates his Assumption attendance to 1942. His own account places Berkeley before Missouri cryptology training and an OSS order, without establishing the exact transfer date. His reported family-business work followed the war.",
          "Corroborate college dates and the effective order. Keep the reserve record, education, and immediate Army training separate."),
    18:("Leonard B Prus","Leonard Prus Léon Prus French captain wartime",
         "The clipped context is limited to the printed French notation and captain rank. The French archival discovery does not establish a corroborated identity, nationality or earlier employing organization.",
         "Read the original rank and service orders and determine what the French annotation denotes."),
    19:("Delbert A Pryor","major 1940 1942 World War II prior occupation",
         "A rank and name are insufficient to assign a wartime posting or earlier career to this filing.",
         "Check dated major orders, complete signed name and the prior service history."),
    VIRGINIA:("Virginia Pryor","Ceylon Virginia Pryor March 1944 prior employment",
              "The Foreign Service Journal roster and an independent obituary agree on her OSS service in Ceylon. Neither supplies a named employer or appointment before OSS; her postwar CIA role cannot be projected backward.",
              "Find the signed pre-appointment career statement and initial wartime personnel action."),
    21:("Edward S Przybyla","June 1942 Army cooks prewar employer",
         "The exact June 1942 Army card records cooks except private family. No restaurant, hotel, or other workplace is documented.",
         "Read the pre-Army employment history and establish the transfer date without assuming the civilian employer."),
}


def check_scope(db,archive):
    rows=db.execute("""SELECT source_page,source_row_number,display_name,archive_location,notes_raw
                        FROM source_records WHERE box_number=? ORDER BY 1,2""",(BOX,)).fetchall()
    if rows!=[(PAGE,r,x[0],LOC,NOTES.get(r)) for r,x in CASES.items()] or len(rows)!=20:
        raise ValueError("Box 623 printed scope or notes changed.")
    check={m["row"]:m for m in compare(db,archive,PAGE,PAGE,True,True)["rows"] if m["row"] in CASES}
    if set(check)!=set(ARMY)|SHORT:
        raise ValueError("Box 623 protected Army comparison coverage changed.")
    for r,m in check.items():
        match_basis="seven_digit_zero_padded_lead" if r in SHORT else "exact_eight_digit"
        if (m["comparison_basis"],m["shared_identifier"])!=(match_basis,False):
            raise ValueError(f"Review match basis at row {r}.")
        expected=[("name_agrees",ARMY[r][0],ARMY[r][2],ARMY[r][5])] if r in ARMY else []
        actual=[(v["name_alignment"],v["army_entry_date_code"],v["civilian_occupation_code"],
                 v["private_card_context"]["layout"]) for v in m["matches"]]
        if actual!=expected:
            raise ValueError(f"Review Army fields at row {r}.")


def roles(r):
    out=[]
    if r in ARMY:
        _,day,code,label,img,layout=ARMY[r]
        reserve=layout==ERC
        basis=EARLY if r in BEFORE_OSS else UNCERTAIN
        title="Enlisted Reserve Corps record" if reserve else "U.S. Army enlistment"
        out.extend([
            result("army","Enlisted Reserve Corps, U.S. Army" if reserve else "U.S. Army",
                   title,"military_assignment","high" if r in BEFORE_OSS else "medium",A,
                   "Day recorded on Army card",basis,
                   f"The matched {'Enlisted Reserve Corps' if reserve else 'Army enlistment'} card is dated {day}.",
                   "The reserve date does not establish active-duty activation or an OSS transfer." if reserve else
                   "The Army date is not an individual first OSS order.",("army-data","tech"),start=day),
            result(None,None,label+" (Army civilian category)","unknown","medium",A,
                   "Recorded at Army intake; work dates unknown",basis,
                   f"The matched Army card records civilian occupation category {code}: {label}.",
                   "No firm, specific duties, ownership or last civilian job can be inferred from this broad category.",
                   ("army-data",f"code-{img}"),("tech",)),
        ])
    if r==ALICE:
        out.append(result("lantz","Walter Lantz Studios","Animation artist","employment","high",C,
            "Animation work reported from 1942; independently at the studio in 1943; exact departure unknown",EARLY,
            "Publishers Weekly reports that Alice Twitchell began animation work at Walter Lantz Studios in 1942. The National Center for Children’s Illustrated Literature places her at the studio in 1943.",
            "The records place her at Lantz before the documented OSS role but do not date the end of employment, or prove she went directly to OSS.",
            ("pw","nccil"),("wapo-alice","roster","design"),start="1942",field="named",
            location=("Los Angeles","California","United States")))
        for k,name,city,state,refs in (
            ("saic","Art Institute of Chicago","Chicago","Illinois",("pw","wapo-alice")),
            ("ucla","University of California at Los Angeles","Los Angeles","California",("pw","wapo-alice")),
            ("league","Art Students League","New York","New York",("pw",)),
        ):
            out.append(result(k,name,"Art student","student","medium",C,
                "Student training before the 1942 studio work; exact dates and graduation unstated",EARLY,
                f"The retrospective account identifies {name} in Alice Twitchell's art training before she began at Lantz.",
                "Education is not employment. The institution name as reported is retained.",refs,("roster",),
                location=(city,state,"United States")))
    if r==CHARLES:
        out.append(result("navy","US Navy","Navy specialist","military_assignment","medium",C,
            "Wartime; Navy and OSS dates and sequence not stated",UNCERTAIN,
            "The obituary describes Charles Louis Provenzano as serving in the Navy and OSS as Specialist, First Class during World War II.",
            "This is branch and identity evidence, not a dated transfer or separate civilian employer.",("charles-obituary",)))
    if r==KNOX:
        out.extend([
            result("division","Thirty-Seventh Division","Major; Assistant Adjutant General","military_assignment","high",C,
                "Title in the 1941 division volume; promotion to major dated February 1941",EARLY,
                "The 1941 Thirty-Seventh Division history identifies Pruden as a major and an assistant adjutant general.",
                "The role is documented by the caption in the 37th Division volume; generic duties text above it says 38th. Not a dated first OSS order.",
                ("division",),("knox-guard","worthington"),location=("Camp Shelby","Mississippi","United States")),
            result(None,None,"Enlisted infantry service","military_assignment","high",C,
                "Dates reported in the contemporary service biography; regiment not identified",EARLY,
                "The 1941 unit history lists Pruden in enlisted infantry grades from September 1917 to February 1919.",
                "The record gives the branch and period, but not a named regiment or first civilian appointment.",
                ("division",),("knox-guard",),start="1917-09-18",end="1919-02-15"),
        ])
        for k,name,city in (("ohio-state","Ohio State University","Columbus"),("sidney","Sidney, Ohio, High School","Sidney")):
            out.append(result(k,name,"Student","student","medium",C,
                "Attendance recorded retrospectively by 1941; actual dates and graduation unstated",EARLY,
                f"The division history names {name} among Pruden's earlier schools.",
                "No degree, years of enrollment, or employment by the school is asserted.",("division",),
                location=(city,"Ohio","United States")))
    if r==HENRY:
        out.extend([
            result("berkeley","University of California, Berkeley","Army Specialized Training Program language student",
                "student","high",B,"Reported at Berkeley in 1943; left in 1944 before cryptology training",EARLY,
                "Prunier recalled Army Specialized Training Program language study at Berkeley before his Missouri cryptology training. The National Park Service separately documents his year of language study at Berkeley.",
                "This was Army training, not university employment. Initial OSS contact there was not accession.",
                ("prunier-interview","prunier-nps"),("prunier-cbs","army-data"),end="1944",
                location=("Berkeley","California","United States")),
            result("assumption-prep","Assumption Preparatory School","Preparatory student","student","medium",C,
                "Before enrollment in Assumption College; years unstated",EARLY,
                "Prunier's account and the Worcester obituary identify his earlier attendance at Assumption Preparatory School.",
                "Preparatory schooling is separate from the college and Army training.",("prunier-interview","prunier-obituary"),
                location=("Worcester","Massachusetts","United States")),
        ])
    return out


def documents(db,original):
    idx,army,tech,codes=official()
    docs=[
        dict(index_doc(idx,PREFIX,PAGE,2,BOX),locator="Printed p. 379, rows 2–21; protected fields withheld"),
        dict(army,key=PREFIX+"army-data",locator="Box 623 protected exact matches and comparison-only short leads"),
        dict(tech,key=PREFIX+"tech",locator="Physical images 44–47; enlistment and E.R.C. card descriptions"),
    ]
    docs.extend(dict(codes,key=PREFIX+f"code-{i}",stable_url=codes["stable_url"]+f"#page={i}",
                     locator=f"Physical codebook image {i}") for i in sorted({v[4] for v in ARMY.values()}))
    def doc(key,url,title,author,repo,date,locator,quality):
        docs.append(source(PREFIX+key,url,title,author,repo,date,locator,quality))
    doc("roster","https://wartimearchive.com/document/oss-liquidation-files-oss-liquidation-presentation-branch",
        "Roster of Presentation Branch Personnel","Office of Strategic Services, Presentation Branch",
        "The Wartime Archive, public page previews","1945-09-25",
        "PDF image 2 (dated memo) and image 4 (printed p. 2; Alice Provensen, SP-8, illustrative draftsman)",A)
    doc("design","https://manifold.umn.edu/read/assembly-by-design/section/f817d608-5dc0-4f0e-97c4-b1d509717392",
        "Staging the World","Olga Touloumi","University of Minnesota Press, Assembly by Design","2024",
        "Presentation Branch artists; note 19",C)
    doc("katz","https://arccadigest.org/arts-war-visual-presentation-national-intelligence/",
        "The Arts of War: Visual Presentation and National Intelligence","Barry M. Katz","arcCA Digest","2005",
        "OSS visual personnel, illustrator Alice Provensen",C)
    doc("pw","https://www.publishersweekly.com/pw/by-topic/childrens/childrens-industry-news/article/76747-obituary-alice-provensen.html",
        "Obituary: Alice Provensen","Shannon Maughan","Publishers Weekly","2018-05-01",
        "Opening biography: Alice Twitchell, art training, 1942 Lantz animation and subsequent OSS graphics",C)
    doc("nccil","https://www.nccil.org/artists/alice-and-martin-provensen","Alice and Martin Provensen",None,
        "National Center for Children's Illustrated Literature",None,"Biography, 1943 employment at Walter Lantz Studio",B)
    doc("wapo-alice","https://www.washingtonpost.com/local/obituaries/alice-provensen-caldecott-medal-winning-illustrator-of-childrens-books-dies-at-99/2018/05/02/a2e1b6ba-4e22-11e8-84a0-458a1aa9ac0a_story.html",
        "Alice Provensen, Caldecott Medal-winning illustrator of children’s books, dies at 99","Harrison Smith",
        "The Washington Post","2018-05-02","Biographical paragraphs on training and Walter Lantz studio employment",C)
    doc("division","https://worldwartwoveterans.org/wp-content/uploads/2022/02/Pictorial-history-Thirty-Seventh-Division-United-States-Army-1.pdf#page=22",
        "Pictorial History, Thirty-Seventh Division, United States Army, 1940–1941",None,
        "Digitized contemporary division yearbook, World War Two Veterans","1941",
        "Printed p. 17, PDF image 22: Knox P. Pruden portrait caption and military and educational history",C)
    doc("worthington","https://www.worthingtonmemory.org/news/worthington-news/1944-06-29/knox-pruden-home-after-27-months-overseas",
        "Knox Pruden Home After 27 Months Overseas",None,"Worthington News; Worthington Memory","1944-06-29",
        "Catalogue description of p. 1 article; wartime context only",B)
    doc("prunier-interview","https://historynet.com/ho-giap-and-oss-agent-henry-prunier/",
        "Ho, Giap and OSS Agent Henry Prunier","Claude G. Berube","Vietnam/HistoryNet","2011-05-24",
        "First-person recollections about 1942 reserve entry, Assumption, Berkeley, Missouri and OSS order",C)
    doc("prunier-nps","https://www.nps.gov/articles/oss-in-action-the-pacific-and-the-far-east.htm",
        "OSS in Action: The Pacific and the Far East","John Whiteclay Chambers II","National Park Service",None,
        "The Deer Team; Prunier’s Berkeley language training and August 2008 interview in note 116",B)
    doc("prunier-cbs","https://www.cbsnews.com/boston/news/89-year-old-army-vet-finally-gets-college-degree-from-assumption/",
        "89-Year-Old Army Vet Graduates From Assumption College",None,"CBS Boston","2011-05-13",
        "College attendance, late degree and postwar family business; comments from the college president",C)
    doc("prunier-obituary","https://www.legacy.com/us/obituaries/telegram/name/henry-prunier-obituary?id=11871292",
        "Henry A. Prunier obituary",None,"Worcester Telegram & Gazette","2013-03",
        "Early schools, wartime Army and OSS service",C)
    doc("pryor-obituary","https://www.washingtonpost.com/archive/local/1989/08/25/obituaries/6c7db877-f65b-4fc6-8594-9f367d3871a2/",
        "Virginia Pryor, CIA Employee",None,"The Washington Post","1989-08-25",
        "Virginia Pryor entry; Ceylon OSS corroboration only, no prior employer",C)
    doc("fr-resistance","https://www.servicehistorique.sga.defense.gouv.fr/sites/default/files/2023-09/SHDGR_REP_6YF_Lettre%20P_PABAN_%C3%A0_PYTAVIE_complet.pdf#page=120",
        "GR 6 YF, dossiers individuels, letter P",None,"Service historique de la Défense",None,
        "French inventory discovery only; no verified Leonard B. Prus link",A)
    aliases={"ohio-ag-pruden-b778":"knox-bmv","ohio-guard-pruden-b778":"knox-guard","boston-prunier-b778":"prunier-boston",
             "brooks-provenzano-b778":"charles-obituary","afsa-pryor-b778":"afsa"}
    docs.extend(dict(s,key=PREFIX+aliases[s["key"]]) for s in original["sources"] if s["key"] in aliases)
    orgs=[
        existing_org(db,PREFIX+"army",ARMY_ID),
        existing_org(db,PREFIX+"navy","3960fa8e-a551-56cf-8305-b2b9e4961b9d"),
        existing_org(db,PREFIX+"ucla","bc75e59c-1f1e-5523-a553-f33cc0e88e44"),
        existing_org(db,PREFIX+"berkeley","dd5d0a44-0368-5e91-a5d3-074de36840ed"),
        existing_org(db,PREFIX+"ohio-state","de52c90c-62bc-532e-a99e-a7d9ca019c09"),
    ]
    for k,official_name,found,kind,sector,city,state in [
        ("lantz","Walter Lantz Productions","Walter Lantz Studios","animation studio","arts_and_culture","Los Angeles","California"),
        ("saic","School of the Art Institute of Chicago","Art Institute of Chicago","art school","academia_and_research","Chicago","Illinois"),
        ("league","Art Students League of New York","Art Students League","art school","academia_and_research","New York","New York"),
        ("division","37th Division, United States Army","Thirty-Seventh Division","army division","military","Camp Shelby","Mississippi"),
        ("sidney","Sidney High School (Ohio)","Sidney, Ohio, High School","school","academia_and_research","Sidney","Ohio"),
        ("assumption-prep","Assumption Preparatory School","Assumption Preparatory School","preparatory school",
         "academia_and_research","Worcester","Massachusetts"),
    ]:
        orgs.append(dict(key=PREFIX+k,canonical_name=official_name,historical_name=found,organization_type=kind,
                         sector=sector,city=city,state_or_region=state,country="United States"))
    return docs,orgs


def add_revisions(out,old):
    roles_to_update={
        "henry-prunier-assumption-b778":(
            "Attendance into the wartime mobilization period, reported around 1942–43; exact final term unknown.",
            "His interview places finishing the junior year after reserve enlistment and before Berkeley in 1943; CBS dates the attendance to 1942. Neither warrants the former 1944 endpoint.",
            ("prunier-interview","prunier-cbs")),
        "henry-prunier-us-army-b778":(
            "Missouri cryptology training after Berkeley in 1944, before the OSS order; exact transfer date unknown.",
            "Prunier recalled the OSS order just before a scheduled infantry posting. The 1942 reserve date and 1945 overseas departure do not date that transfer.",
            ("prunier-interview","prunier-nps")),
    }
    used=set()
    for k,(precision,timing,refs) in roles_to_update.items():
        a=next(a for a in old["affiliations"] if a["key"]==k)
        c=next(c for c in old["claims"] if c.get("affiliation_key")==k)
        out["organizations"].extend(q for q in old["organizations"] if q["key"]==a["organization_key"])
        used.update(s["source_key"] for s in c["sources"])
        out["affiliations"].append(dict(a,end_date=None,date_precision=precision,research_notes=timing))
        out["claims"].append(dict(c,temporal_assessment=timing,
            sources=[*c["sources"],*[dict(source_key=PREFIX+x) for x in refs]]))
    c=next(c for c in old["claims"] if c["claim_type"]=="identity" and "Virginia Pryor" in c["claim_text"])
    used.update(s["source_key"] for s in c["sources"])
    out["claims"].append(dict(c,claim_text="A Foreign Service Journal roster and independent obituary link indexed Virginia Pryor to OSS service in Ceylon.",
        evidence_paraphrase="The roster includes her in the contingent that sailed in March 1944. The obituary independently identifies OSS work in Ceylon.",
        identity_match_assessment="The exact full name and corroborating wartime OSS destination bridge the two biographical sources to the indexed filing.",
        temporal_assessment="The overseas assignment is documented, but earlier work and initial appointment remain undated.",
        sources=[*c["sources"],dict(source_key=PREFIX+"pryor-obituary")]))
    out["sources"].extend(dict(s,access_date=DATE) for s in old["sources"] if s["key"] in used)
    a=next(a for a in out["research_attempts"] if a["key"].endswith(f"-attempt-{ALICE}"))
    out["claims"].append(dict(key=PREFIX+"alice-identity",person_id=a["person_id"],claim_type="identity",
        claim_text="The OSS Presentation Branch roster identifies indexed Alice R Provensen as Alice Provensen, an SP-8 illustrative draftsman.",
        evidence_paraphrase="The roster lists the distinctive name and exactly the same SP-8 grade. Two histories and the trade obituary identify the later illustrator as working on OSS graphics.",
        identity_match_assessment="The exact surname, given name, and rare grade match the official dated roster. No expansion of the index initial is asserted.",
        temporal_assessment="The dated roster shows service by September 1945, while the trade biography describes service in 1944. It is not the first appointment order.",
        match_notes="The designation is copied from the record. The title refers to OSS work, not a previous employer.",
        source_quality=A,claim_confidence=CONF,publication_status="published",
        sources=[dict(source_key=PREFIX+x) for x in ("index","roster","design","pw")]))


def build(db,archive,started,completed):
    if datetime.fromisoformat(completed)<datetime.fromisoformat(started):
        raise ValueError("Completion precedes research.")
    db.execute("PRAGMA temp_store=MEMORY")
    check_scope(db,archive)
    original=json.loads(OLD.read_text(encoding="utf-8"))
    docs,orgs=documents(db,original)
    rows={r:(name,BOX,EMP if r==KNOX else OCC if r==HENRY else ARCHIVE,2,IDS.get(r,U),
             STATUS.get(r,ARCHIVE),["Alice Twitchell","Alice Twitchell Provensen"] if r==ALICE else None,
             note,f"Box 623: {follow}",CONTEXT.get(r,()),roles(r)) for r,(name,_,note,follow) in CASES.items()}
    out=assemble(db,started,completed,docs,orgs,rows,prefix=PREFIX,reviewer=REVIEWER,page=PAGE)
    for d in out["sources"]:
        d["access_date"]=DATE
    for a in out["research_attempts"]:
        r=int(a["key"].rsplit("-",1)[-1])
        name,query,note,_=CASES[r]
        a.update(query_text=f'Research focus: "{name}"; OSS, {query}',
                 query_variant_type="box623_documentary_review",research_notes=note,rejection_reasons=note)
    for u in out["person_updates"]:
        u["archival_review_priority"],u["manual_review_required"]=db.execute(
            "SELECT archival_review_priority,manual_review_required FROM person_entities WHERE person_id=?",
            (u["person_id"],)).fetchone()
    add_revisions(out,original)
    return out


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--database",type=Path,required=True)
    parser.add_argument("--army-zip",type=Path,required=True)
    parser.add_argument("--started",required=True)
    parser.add_argument("--completed",required=True)
    args=parser.parse_args()
    with closing(sqlite3.connect(args.database.resolve().as_uri()+"?mode=ro&immutable=1",uri=True)) as db:
        bundle=build(db,args.army_zip,args.started,args.completed)
    EvidenceBundle.model_validate(bundle)
    OUT.write_text(json.dumps(bundle,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
