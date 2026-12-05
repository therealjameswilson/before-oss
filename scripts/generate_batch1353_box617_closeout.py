"""Box 617 documentary review: Forest Service employment, seafaring, and Army entry."""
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

DATE, PAGE, BOX, LOCATION = "2026-12-05", 376, 617, "230/86/38/07"
P = "b1353-box617-376-"
OUT = ROOT / f"research/evidence-box617-closeout_batch-1353_{DATE}.json"
U,H = "unresolved","high_confidence"
EARLY,UNCERTAIN = "documented_prewar","temporal_relation_uncertain"
PRANDINI, PRANGE, PRASTALO, PRATER, PRENTICE = 11,12,14,16,31
ARMY = {
    PRANDINI: ("010741","1941-07-01","134","Shipping and receiving clerks"),
    PRANGE: ("110642","1942-06-11","170","Sales clerks"),
    PRATER: ("021042","1942-10-02","056","Photographers"),
}
PADDED = {21,29}
NO_HIT = PADDED | {25}

# These are item-level findings or rejected leads, not completions of physical review.
CASES = {
    9:("Jan Pradzynski",U,ARCHIVE,[],
       "The unnumbered sergeant filing does not link to the museum's Janusz Witold Prądzyński biography; the given name and documented Polish officer career cannot be adopted without a direct bridge.",
       "Find the signed name, grade and Polish or Allied affiliation in the original record.",("janusz",),
       '"Jan Pradzynski" OR "Jan Prądzyński" OSS wartime Polish sergeant; "Janusz Prądzyński" wartime officer'),
    10:("Anne L Prael",U,ARCHIVE,[],
        "The civilian grade and surviving initials do not identify a specific early job. No exact-name wartime appointment could be tied to this filing.",
        "Verify full name and prior work on the signed civilian appointment.",(),
        '"Anne L Prael" OSS WWII Federal occupation; "Anne Prael" OR "Anne L. Prael" Washington 1940 OR 1942'),
    PRANDINI:("Reno Prandini",H,TEMPORAL,[],
        "Full name and exact protected field agree on the July 1941 Army card. It records shipping and receiving clerks, without naming a warehouse, firm or first OSS unit.",
        "Find the individual transfer and earlier employer; do not assume employment by a carrier or education from people of the same surname.",(),
        '"Reno Prandini" WWII Army; "Reno Prandini" 1941 1940 occupation shipping or school'),
    PRANGE:("Arnold L Prange",H,TEMPORAL,[],
        "Full name and exact protected field agree on the June 1942 Army card. Sales clerks is a category, not a particular store. A biographical lead with middle initial E is not linked to this person.",
        "Locate a named store or recorded workplace and a dated OSS transfer.",(),
        '"Arnold L Prange" Army OSS 1942 occupation; "Arnold L. Prange" veteran obituary; "Arnold Prange" Army 1942'),
    13:("Joseph L Prasnjak",U,ARCHIVE,[],
        "The indexed major's full name and earlier service could not be corroborated. Nearby surname spellings in military hits have no shared appointment or original record reference.",
        "Find full signed name, branch and effective date of commission; search earlier roles after identification.",(),
        '"Joseph L Prasnjak" OR "Joseph Prasnjak" OSS major WWII prewar; "Joseph Prasnjak" WWII'),
    PRASTALO:("Branko Prastalo",H,"occupation_only_found",["Branko Praštalo"],
        "The distinctive diacritic name agrees between Torkar's Bari personnel account and Maštruko's identification of a sailor in the group recruited through the New York seafarers' club in 1943. The latter author served in the club and describes the selection. Neither establishes a named ship, employer, or enlistment date.",
        "Seek an original crew list or employment record and the first individual OSS appointment. Do not assign the article's pictured ship or assume formal club membership.",("torkar",),
        '"Branko Prastalo" OR "Branko Praštalo" OSS Bari Yugoslav; "Branko Praštalo" mornar 1943 pomoraca; "Branko Prastalo" ship crew'),
    15:("Joanne R Prater",U,ARCHIVE,[],
        "The unnumbered filing has no corroborated civilian appointment; proximity to Leland Prater is not evidence of a relationship or the same employer.",
        "Find signed full name and job history before matching civil-service or other records.",(),
        '"Joanne R Prater" OSS wartime 1940; "Joanne R. Prater" Office of Strategic Services'),
    PRATER:("Leland J Prater",H,"verified_employer_found",[],
        "An exact Army card agrees by full name and protected field. The Journal of Forestry explicitly connects the same full name, Forest Service senior photography post and wartime OSS photography; the Forest Service confirms his 1942 work.",
        "Locate personnel actions marking his final pre-service appointment and individual Army-to-OSS transfer. Preserve the abbreviated index note Also in B.",
        ("forest-obit",),
        '"Leland J Prater" OSS photographer 1942 Forest Service; "Leland J. Prater" Forest Service retirement 32 years; "Leland Prater" University of California degree'),
    17:("Yolande Y Prather",U,ARCHIVE,[],
        "The CAF-3 filing is not resolved by hits for different forenames or surnames. No exact earlier workplace is established.",
        "Recover both full names and signed civilian appointment before using occupation or employer leads.",(),
        '"Yolande Y Prather" OSS WWII employment; "Yolande Prather" Office of Strategic Services'),
    18:("Antonia Pratt",U,ARCHIVE,[],
        "The printed Antonia form is legible. It is not assumed to be an error for Antonio; no independent identity or connection has been found.",
        "Compare originals for both names before proposing a correction or link.",(),
        '"Antonia Pratt" OSS war; "Antonia Pratt" "Antonio Pratt" 1942'),
    19:("Antonio Pratt",U,ARCHIVE,[],
        "The printed Antonio filing is separate. The performing-arts exact-name occurrence supplies no OSS link; a later artist with a longer name is not accepted as this person.",
        "Verify signed name and individual appointment before assigning a profession or linking the adjacent Antonia filing.",("theater",),
        '"Antonio Pratt" OSS WWII 1943 wartime; "Antonio Pratt" theater 1938 1942'),
    20:("Catherine O Pratt",U,ARCHIVE,[],
        "The unnumbered filing lacks an independent wartime identifier; Catherine Pratt namesakes are unassigned.",
        "Find the expanded middle name and signed appointment before adding earlier work.",(),
        '"Catherine O Pratt" "Office of Strategic Services" wartime; "Catherine O. Pratt" OSS WWII'),
    21:("Davis J Pratt",U,ARCHIVE,[],
        "The padded look-up has no Army hit. A similar name without the correct middle initial and wartime linkage cannot substantiate an employer.",
        "Read the original identifier as printed in the jacket and look for a dated service or employment record.",("army-data",),
        '"Davis J Pratt" WWII OSS 1942; "Davis J. Pratt" military occupation'),
    22:("George O Pratt",U,ARCHIVE,[],
        "No exact-name evidence ties a candidate's career to this unnumbered filing. George T. Pratt's indexed rank cannot be borrowed.",
        "Verify full middle name and appointment independently of the other George filing.",(),
        '"George O Pratt" "Office of Strategic Services"; "George O. Pratt" OSS Army WWII'),
    23:("George T Pratt",U,ARCHIVE,[],
        "Postwar local listings and people with a different suffix do not link an earlier career to the indexed first lieutenant.",
        "Find the signed commission and wartime appointment, and compare the original suffix.",(),
        '"George T Pratt" OSS first lieutenant WWII; "George T. Pratt" Army wartime'),
    24:("Jack C Pratt",U,ARCHIVE,[],
        "The exact initial has no corroborating dated wartime affiliation. Same-name or different-initial military records are not accepted.",
        "Verify the expanded middle name and military or civilian assignment from the source file.",(),
        '"Jack C Pratt" "Office of Strategic Services" WWII 1940; "Jack C. Pratt" OSS wartime'),
    25:("Philip P Pratt",U,ARCHIVE,[],
        "The exact protected field did not match in the pinned Army dataset. T/4 is preserved as printed and not interpreted as a specific civilian trade.",
        "Compare the original identifier and enlistment or assignment record before attributing a job.",("army-data",),
        '"Philip P Pratt" OSS Army T/4 1942; "Philip P. Pratt" WWII technician'),
    26:("Richard G Pratt",U,ARCHIVE,[],
        "Potential same-name hits lack independently corroborated wartime identifiers for this filing.",
        "Find first OSS assignment and full middle name; match earlier employment only after identification.",(),
        '"Richard G Pratt" "Office of Strategic Services" OSS WWII; "Richard G. Pratt" 1940 employment'),
    27:("Barbara S Preble",U,ARCHIVE,[],
        "No reviewed source establishes the specific filed person's wartime appointment and earlier occupation. Same-surname biographies do not corroborate identity.",
        "Obtain signed names and applicant career history from the indexed file.",(),
        '"Barbara S Preble" OSS WWII 1940; "Barbara S. Preble" Office of Strategic Services'),
    28:("Thomas M Preen",U,ARCHIVE,[],
        "A modern namesake directory hit does not identify a wartime individual. No earlier posting tied to this filing was found.",
        "Check full middle name and branch or appointment first; do not assume nationality from a directory.",(),
        '"Thomas M Preen" OSS WWII employment; "Thomas M. Preen" WWII service'),
    29:("William B Prendergast",U,ARCHIVE,[],
        "The padded comparison produced no Army hit. Same and similar names do not substantiate a civilian career for the indexed B initial.",
        "Recover correct military identifier, full name and dated entry before attaching civilian work.",("army-data",),
        '"William B Prendergast" OSS WWII 1942 political scientist; "William B. Prendergast" wartime military 1940'),
    30:("Ruth S Prengel",U,ARCHIVE,[],
        "The Foreign Service Journal's 1965 artist reference is a dated postwar lead, not a link to the indexed wartime filing or earlier art employment.",
        "Find the signed full name and an early dated appointment. Do not use a relative's occupation as evidence.",("prengel",),
        '"Ruth S Prengel" OSS 1940 1941; "Ruth S. Prengel" 1940 OR 1942 OR 1943'),
    PRENTICE:("George Prentice",U,ARCHIVE,[],
        "The Norwich class-of-1937 candidate identifies himself as a U.S. Air Corps major at Brookley Field in 1943. The index only gives Major; the common name and rank do not bridge these records. The Gazette's British Army namesake is not excluded by any branch on the OSS line alone.",
        "Read the original appointment to establish branch and another identifier; do not publish Norwich education or the Brookley assignment from the namesake lead.",("norwich","gazette",),
        '"George Prentice" OSS major WWII; "George Prentice" Norwich 1937 "OSS"; "George Prentice" major British Army'),
}


def check_scope(db, archive):
    rows=db.execute("""SELECT source_row_number,archive_location FROM source_records
        WHERE box_number=? AND source_page=? ORDER BY 1""",(BOX,PAGE)).fetchall()
    if rows!=[(r,LOCATION) for r in CASES] or len(rows)!=23:
        raise ValueError("Box 617 printed row set changed.")
    hits={m["row"]:m for m in compare(db,archive,PAGE,PAGE,True,True)["rows"] if m["row"] in CASES}
    if set(hits)!=set(ARMY)|NO_HIT:
        raise ValueError("Box 617 Army comparison scope changed.")
    for r,m in hits.items():
        basis="seven_digit_zero_padded_lead" if r in PADDED else "exact_eight_digit"
        values=[(v["name_alignment"],v["army_entry_date_code"],v["civilian_occupation_code"],v["private_card_context"]["layout"])
                for v in m["matches"]]
        expected=[("name_agrees",ARMY[r][0],ARMY[r][2],"enlistment")] if r in ARMY else []
        if (m["comparison_basis"],m["shared_identifier"],values)!=(basis,False,expected):
            raise ValueError(f"Box 617 Army result changed at row {r}.")
    pairs=[(18,19),(22,23)]
    for first,second in pairs:
        n,=db.execute("""SELECT count(DISTINCT person_id) FROM source_records JOIN person_source_links USING(source_record_id)
            WHERE source_page=? AND source_row_number IN (?,?)""",(PAGE,first,second)).fetchone()
        if n!=2:
            raise ValueError(f"Box 617 near-name pair changed at {first}/{second}.")


def roles(r):
    records=[]
    if r in ARMY:
        _,day,code,label=ARMY[r]
        basis=UNCERTAIN if r==PRATER else EARLY
        context=("forestry",) if r==PRATER else ()
        records.extend([
            result("army","U.S. Army","U.S. Army enlistment","military_assignment","medium" if r==PRATER else "high",A,
                   "day",basis,f"The linked Army card records enlistment on {day}.",
                   "The card does not establish a personal OSS reporting date or first Army unit.",("army-data","tech"),context,start=day),
            result(None,None,label+" (Army civilian category)","unknown","medium",A,"unknown",basis,
                   f"The linked Army card records civilian occupation category {code}: {label}.",
                   "The military code does not establish a named employer, exact job title or civilian start date.",
                   ("army-data","codes"),("tech",)),
        ])
    if r==PRASTALO:
        records.append(result(None,None,"Sailor","unknown","medium",C,
            "Described as a sailor in the group recruited in 1943; prior work dates are unknown",UNCERTAIN,
            "Maštruko identifies Branko Praštalo as a sailor among the volunteers recruited in 1943.",
            "This documents an occupation at recruitment, not maritime employer, ship, military rank, or a dated prior assignment.",
            ("sailors",),("torkar",)))
    if r==PRATER:
        records.extend([
            result("fs","Forest Service","Senior photographer","employment","high",C,
                "Promoted in 1940; 1942 photographs are attested; exact final civilian work day unknown",EARLY,
                "The Journal of Forestry reports Prater’s promotion to senior photographer in the Forest Service Washington office in 1940. The Forest Service credits photos to him in 1942.",
                "The Forest Service is the last documented civilian employer before Army entry. The exact departure and individual OSS reporting dates are unverified.",
                ("forestry","fs-photos"),("army-data","forest-obit"),start="1940",last=True,
                location=("Washington","District of Columbia","United States"),field="named"),
            result("fs","Forest Service","Forestry employee","employment","high",C,
                "Entered at Berkeley after forestry graduation; before transfer to the Lake States region",EARLY,
                "The retirement notice records Prater’s entry into the Forest Service at Berkeley before his transfer to the Lake States region.",
                "Exact job title, work dates and research station are not given.",("forestry",),("forest-obit",),
                location=("Berkeley","California","United States"),field="named"),
            result("fs","Forest Service","Forest Service employee, Lake States region","employment","high",C,
                "After Berkeley and before the 1940 Washington promotion",EARLY,
                "The retirement notice places Prater in a Lake States Forest Service posting before his 1940 promotion.",
                "No particular duty station, supervisor role, or dates are specified.",("forestry",),("forest-obit",),
                location=(None,None,"United States"),field="named"),
            result("uc","University of California","Forestry student","student","medium",C,
                "Forestry degree before his first Forest Service position; precise year not supplied",EARLY,
                "The retirement notice reports a forestry degree from the University of California.",
                "The notice identifies Berkeley as the initial work location, not expressly as the campus. No university employment is claimed.",
                ("forestry",),location=(None,"California","United States")),
        ])
    return records


def build(db,archive,started,completed):
    if datetime.fromisoformat(completed)<datetime.fromisoformat(started):
        raise ValueError("Completion precedes research.")
    db.execute("PRAGMA temp_store=MEMORY")
    check_scope(db,archive)
    idx,army,tech,codes=official()
    docs=[
        dict(index_doc(idx,P,PAGE,9,BOX),locator="Printed p. 376, rows 9–31; protected fields withheld"),
        dict(army,key=P+"army-data",locator="Box 617 protected-field comparisons; numbers withheld"),
        dict(tech,key=P+"tech",locator="Army entry and civilian classification fields"),
        dict(codes,key=P+"codes",stable_url=codes["stable_url"]+"#page=171",locator="Physical codebook image 171"),
    ]
    def doc(key,url,title,author,repo,date,loc,quality):
        docs.append(source(P+key,url,title,author,repo,date,loc,quality))
    doc("forestry","https://academic.oup.com/jof/article-pdf/65/2/137/63742358/jof_65_2_137.pdf#page=5",
        "Forestry News",None,"Journal of Forestry, Society of American Foresters","1967-02",
        "Volume 65, issue 2, p. 141; Prater's retirement notice, early Forest Service career and wartime OSS photography",C)
    doc("fs-photos","https://research.fs.usda.gov/download/treesearch/66445.pdf#page=82",
        "Celebrating 100 Years of Forest Science: an Abridged History of the Southern Research Station",None,
        "USDA Forest Service, Southern Research Station",None,"Physical image 82; Forest Service credits dated 1942, exact day unstated",A)
    doc("forest-obit","https://nfsl.contentdm.oclc.org/digital/api/collection/p17053coll2/id/30400/download#page=1",
        "In Memoriam: Leland J. Prater",None,"USDA Forest Service, National Forest Service Library",None,
        "Printed p. 30; identifies Prater as a Forest Service photographer",B)
    doc("sailors","https://hrcak.srce.hr/file/308367#page=2",
        "Književnik Louis Adamič i jugoslavenski pomorci u SAD za vrijeme drugog svjetskog rata","Toma Maštruko",
        "Naše more / Hrčak","1982","Vol. 29, no. 3–4, pp. 107–108; club participant identifies sailor and 1943 recruitment group",C)
    doc("torkar","https://www.rutars.net/sr_01_stefan_rutar/sr_2400_kultzadeve/sr_2425_andkbnabor/sr_242524_ozvavmvslo/Torkar-Blaz.pdf#page=113",
        "Ozadje delovanja misij ameriške obveščevalne službe OSS v Sloveniji (1943–1945)","Blaž Torkar",
        "University of Primorska, Faculty of Humanities Koper","2010","Physical image 113, printed p. 102; lists Praštalo in the Yugoslav Section, January 1944",C)
    doc("janusz","https://www.1944.pl/powstancze-biogramy/janusz-pradzynski,36011.html",
        "Janusz Prądzyński",None,"Warsaw Rising Museum",None,"Namesake lead only; different given name and distinct Polish wartime chronology",B)
    doc("theater","https://inet.cultura.gob.ar/media/uploads/site-28/pdf_inet_1936_1943_estrenos.pdf#page=17",
        "Cronología de estrenos — 1938",None,"Instituto Nacional de Estudios de Teatro",None,
        "Physical image 17; Antonio Pratt theater entry, no individual OSS linkage",B)
    doc("prengel","https://afsa.org/sites/default/files/fsj-1965-09-september_0.pdf#page=31",
        "Egyptian Art",None,"The Foreign Service Journal","1965-09","Physical image 31; postwar name occurrence only",C)
    doc("norwich","https://archives.norwich.edu/digital/api/collection/p16663coll2/id/15661/download#page=15",
        "Norwich Record: Maj. George Prentice, ’37, with A. C. in Alabama","George Prentice",
        "Norwich University Archives","1943-09-03","Page 15; candidate's letter, no evidence connecting him to the OSS filing",B)
    doc("gazette","https://www.thegazette.co.uk/London/issue/38696/supplement/4063",
        "Supplement to the London Gazette",None,"The London Gazette","1949-08-23",
        "Issue 38696, p. 4063; British Army namesake entry, identity context only",A)
    orgs=[
        existing_org(db,P+"army",ARMY_ID),
        existing_org(db,P+"fs","de8e210c-cf35-5bfa-84eb-f99f40ba0aeb"),
        existing_org(db,P+"uc","36a6439e-c3b2-54a9-b4a6-77751333ce97"),
    ]
    cases={r:(name,BOX,ARCHIVE,5 if r==PRENTICE else 3,identity,disposition,variants,assessment,
              f"Box 617: {follow}",context,roles(r))
           for r,(name,identity,disposition,variants,assessment,follow,context,_) in CASES.items()}
    out=assemble(db,started,completed,docs,orgs,cases,page=PAGE,prefix=P,reviewer="Before OSS: Box 617 documentary review")
    for d in out["sources"]:
        d["access_date"]=DATE
    for a in out["research_attempts"]:
        r=int(a["key"].rsplit("-",1)[-1])
        a.update(query_text=CASES[r][-1],query_variant_type="box617_documentary_review",
                 research_notes=CASES[r][4],rejection_reasons=CASES[r][4])
    for u in out["person_updates"]:
        u["archival_review_priority"],u["manual_review_required"]=db.execute(
            "SELECT archival_review_priority,manual_review_required FROM person_entities WHERE person_id=?",
            (u["person_id"],)).fetchone()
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
