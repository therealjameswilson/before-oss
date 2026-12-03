"""Box 564: documented civilian and military pathways into OSS."""
import argparse
from contextlib import closing
from datetime import datetime
import json
from pathlib import Path
import sqlite3
from zipfile import ZipFile

from oss_research.evidence import EvidenceBundle
from oss_research.sources.army_bulk import (
    ARMY_BULK_MEMBER, ARMY_BULK_RECORDS, ARMY_BULK_SHA256, PRINTED_BASIS,
    _eligible_rows, _verified_scan, historical_entry_date,
)
from scripts.audit_protocol_dispositions import audit_dispositions
from scripts.compare_reviewed_army_fields import compare
from scripts.count_army_name_candidates import count_candidate_prefixes
from scripts.generate_batch1061_bundle import sources as official
from scripts.generate_batch1064_opening_bundle import A, ROOT, source
from scripts.generate_batch1163_page253_documentary import result
from scripts.generate_batch1166_page256_documentary import assemble
from scripts.generate_batch1270_access_resolutions import TIMELINE, index_doc
from scripts.generate_batch1276_box527_recheck import ARCHIVE, C, HQ, IDENTITY, OCCUPATION, OLD, TEMPORAL, Case, existing_org
from scripts.generate_batch1286_box547_recheck import REGISTER

DATE = "2026-12-02"
OUT = ROOT / f"research/evidence-box564-recheck_batch-1300_{DATE}.json"
PAGE, BOX, P = 345, 564, "b1300-p345-"
LOCATION = "230/86/37/06"
NORTH, NOTTOLI, NOVAK = 6, 22, 25
ARMY_ID = "28a26f92-78af-5a1a-9c09-a843eb5975b4"
USNR_ID = "1b90fcf6-604d-588b-8a30-7bb08c930c6f"
ROUTE = "https://classic.circushistory.org/History/RBBB1942.htm"
APRIL = "https://www.worldradiohistory.com/Archive-All-Music/Billboard/40s/1942/Billboard%201942-04-18.pdf#page=56"
JANUARY = "https://www.worldradiohistory.com/Archive-All-Music/Billboard/40s/1943/Billboard%201943-01-23.pdf#page=36"
RETRO = "https://www.worldradiohistory.com/Archive-All-Music/Billboard/50s/1950/Billboard%201950-05-06.pdf#page=86"
NPS = "https://www.nps.gov/articles/oss-in-action-the-mediterranean-and-european-theaters.htm"
INTERVIEW = "https://digitalcollections.hoover.org/internal/media/dispatcher/331573/full#page=13"
INTERVIEW_ROSTER = "https://digitalcollections.hoover.org/internal/media/dispatcher/331574/full#page=14"
MATAF = "https://media.defense.gov/2017/Dec/28/2001861687/-1/-1/0/T_0043_STCLAIR_TWELFTH_AIR_FORCE.PDF#page=58"
SPRINGFIELD = "https://cdm16122.contentdm.oclc.org/digital/api/collection/p16122coll3/id/11134/download#page=5"
DIRECTORY = "https://ldsgenealogy.com/OH/books/Euclid-City-Directory-Vol-V-1956-part-46.htm"

CASES = {
    NORTH: Case("Henry R North",(0,2,2),"high_confidence","verified_employer_found",
        "The National Park Service's wartime account gives OSS Lieutenant Henry Ringling North, matching the index initial, rank and agency. The contemporary circus records and trade press identify that full name independently. The Navy commission reference and precise effective date were not verified.",
        "Request the original Naval Reserve commission and first OSS orders to identify the specific training or posting immediately before the assignment.",("route","circus-april","circus-january","north-retro","nps")),
    7: Case("Robert G North",(3,2,48),"ambiguous",IDENTITY,
        "The print reads Capt. This six-digit field is not an ordinary Army enlisted number. Three literal candidates align on G, two omit it and the searchable 1945 register does not corroborate the name and reference.",
        "Retrieve the signed commission and branch-specific reference before using any namesake's employer.",("register","hq")),
    10: Case("Clara H Norton",(0,0,0),"unresolved",ARCHIVE,
        "Caf-4 is the printed grade, not a department or occupation. Exact and variant civilian leads do not establish the wartime appointment and earlier employer.",
        "Request the signed civilian application, dated appointment and preceding employment."),
    11: Case("Edna V Norton",(1,1,1),"ambiguous",IDENTITY,
        "The unranked filing retains its printed prefixed reference. The eligible as-printed Army comparison yielded no match and does not establish branch. One literal V candidate, one missing and one differing initial supply no second identifier.",
        "Determine what the signed field identifies and obtain the original appointment and earlier workplace."),
    13: Case("James E Norton",(12,3,134),"ambiguous",IDENTITY,
        "The print reads 2nd lt. Padding the seven-digit reference returned no hit. The Army register OCR and namesake searches do not supply a concordant person and field. Twelve name-band entries align on E without an independent match.",
        "Check signed commission, branch and two corroborating facts beyond the common name.",("register","hq")),
    20: Case("Barbara A Notman",(0,0,0),"unresolved",ARCHIVE,
        "P-2 identifies a printed grade only. Namesakes and modern results lack a link to the wartime appointment and earlier work.",
        "Obtain the signed middle name and civilian work history from the original application."),
    NOTTOLI: Case("Leroi G Nottoli",(0,0,0),"confirmed",TEMPORAL,
        "The OSS examination board interview at Caserta uses Leroy G. Nottoli and matches the indexed lieutenant grade and protected reference, allowing a printed leading zero. The interview explicitly names A-2 Section, MATAF, as the source of the OSS assignment. The overseas movement dates are internally inconsistent as read and are not used to date earlier postings.",
        "Request original Army entry, OCS and A-2 orders and the first OSS appointment to resolve overseas dates and find signed pre-Army work history.",("interview","interview-roster","mataf")),
    24: Case("Francis J Novak",(6,1,3),"ambiguous",IDENTITY,
        "The 1st Lt filing has a six-digit reference. Six Army name-band entries align on J; the searchable 1945 register does not establish a match to the protected field. None justifies a branch, unit or workplace.",
        "Check commission and first dated posting; verify military branch and exact identity before choosing a same-name candidate.",("register","hq")),
    27: Case("Leonard Nover",(0,0,0),"ambiguous",IDENTITY,
        "The index reads Leonard Nover and 1st Lt. The padded field returned no hit, and the 1943 Springfield College bulletin names a wartime lieutenant Leo Nover without the index's full name or protected-field bridge.",
        "Compare full signed name, commission and first dated posting; do not expand Leo to Leonard without documentation.",("springfield","register","hq")),
    30: Case("Irene M Nowak",(0,0,0),"unresolved",ARCHIVE,
        "Caf-5 is not an employer. Variant Nowak and Novak leads lacked independent corroboration of the middle name, OSS appointment and earlier job.",
        "Request signed name and documented prior civilian employer."),
    35: Case("Leonard M Nowicki",(1,0,2),"ambiguous",IDENTITY,
        "The exact protected field had no Army hit. The literal name band includes one middle-initial-compatible and two incompatible records. A same-name Wisconsin lead does not bridge the indexed sergeant to a dated predecessor.",
        "Compare signed full name and protected field with original wartime posting and earlier work."),
}
# Name, literal band, date, code, manual image, category and Army card layout.
CARDS = {
    5: ("Steve F Norsic Jr.",(1,0,0),"110242","781",175,"Motor-vehicle mechanic or repairer","enlistment"),
    12: ("Irving M Norton",(1,0,2),"210940","025",171,"Pharmacist","enlistment"),
    14: ("William A Norton",(10,6,132),"011242","105",171,"General office clerk","enlisted_reserve_corps"),
    17: ("William A Notbohm",(1,0,0),"300642","105",171,"General office clerk","enlisted_reserve_corps"),
    NOVAK: ("John J Novak",(29,31,93),"120743","958",None,None,"enlistment"),
    36: ("Chester S Nowik",(1,0,2),"310842","134",171,"Shipping or receiving clerk","enlisted_reserve_corps"),
    38: ("Robert P Noyes",(1,1,13),"230643","992",304,"Student","enlistment"),
}
PADDED, NO_HIT, EARLY = {13,27}, {35}, {5,12}


def validate_baseline(db, archive):
    selected={r["source_row_number"] for r in audit_dispositions(db,limit=500,single_attempt=True)["people"]
              if (r["source_page"],r["box_number"])==(PAGE,BOX)}
    if selected!=CASES.keys()|CARDS.keys():
        raise ValueError("Recheck the original Box 564 one-log dispositions.")
    rows={r["row"]:r for r in compare(db,archive,PAGE,PAGE,True,True)["rows"] if r["row"] in selected}
    if rows.keys()!=CARDS.keys()|PADDED|NO_HIT:
        raise ValueError("Recheck protected-field eligibility.")
    for r,f in rows.items():
        basis="seven_digit_zero_padded_lead" if r in PADDED else "exact_eight_digit"
        hits=[(m["name_alignment"],m["army_entry_date_code"],m["civilian_occupation_code"],m["private_card_context"]["layout"])
              for m in f["matches"]]
        expected=[("name_agrees",*CARDS[r][2:4],CARDS[r][6])] if r in CARDS else []
        if f["shared_identifier"] or f["comparison_basis"]!=basis or hits!=expected:
            raise ValueError(f"Recheck protected comparison at row {r}.")
    old_factory=db.row_factory
    try:
        db.row_factory=sqlite3.Row
        prefixed,_=_eligible_rows(db,source_page=PAGE,row_start=11,row_end=11,include_waac_prefix=True)
    finally:
        db.row_factory=old_factory
    refs=[row for group in prefixed.values() for row in group]
    if len(refs)!=1 or refs[0].comparison_basis!=PRINTED_BASIS or refs[0].shared_identifier:
        raise ValueError("Recheck Edna V. Norton's exact prefixed-field eligibility.")
    hits,_,_,_=_verified_scan(archive,prefixed,ARMY_BULK_SHA256)
    if hits:
        raise ValueError("Recheck Edna V. Norton's prefixed-field comparison.")
    ranks={5:"Sgt",6:"Lt",7:"Capt",10:"Caf-4",13:"2nd lt",20:"P-2",22:"2nd Lt",24:"1st Lt",
           25:"T-5",27:"1st Lt",30:"Caf-5",35:"Sgt"}
    names=[]
    for r,l,f,m,loc,rank in db.execute("""SELECT source_row_number,last_name,first_name,middle_name_or_initial,
       archive_location,rank_raw FROM source_records WHERE box_number=? AND source_page=?""",(BOX,PAGE)):
        if r in selected:
            if loc!=LOCATION or r in ranks and rank!=ranks[r]:
                raise ValueError(f"Recheck the printed field at row {r}.")
            names.append((r,l,f,m))
    with ZipFile(archive) as z,z.open(ARMY_BULK_MEMBER) as f:
        bands,n,sha=count_candidate_prefixes(names,f)
    if (n,sha)!=(ARMY_BULK_RECORDS,ARMY_BULK_SHA256) or bands.keys()!=selected:
        raise ValueError("Recheck pinned corpus and name-band selection.")
    for r,b in bands.items():
        observed=b["middle_agrees"]+b["middle_not_required"],b["middle_absent"],b["middle_differs"]
        if observed!=(CARDS[r][1] if r in CARDS else CASES[r].counts):
            raise ValueError(f"Recheck literal name band at row {r}.")


def build(db,archive,started,completed):
    if datetime.fromisoformat(completed)<datetime.fromisoformat(started):
        raise ValueError("End precedes start.")
    db.execute("PRAGMA temp_store=MEMORY")
    validate_baseline(db,archive)
    idx,army,tech,codes=official()
    p=P
    docs=[
        dict(index_doc(idx,p,PAGE,5,BOX),locator=f"Printed p. {PAGE}; Box {BOX}, {LOCATION}"),
        dict(army,key=p+"army",locator="Pinned 9,200,232-entry Army extract; protected references and literal name band"),
        dict(tech,key=p+"tech",locator="Images 44–46; Army enlistment and Enlisted Reserve Corps cards"),
        source(p+"timeline",TIMELINE,"Office of Strategic Services: Timeline",None,"National Archives",
               None,"Formal OSS establishment in June 1942",A),
        source(p+"hq",HQ,"OSS HQ & HQ DET: Personnel Lists and Card Files","Office of Strategic Services","National Archives",
               None,"Box 100; locators only, not signed applications",A),
        source(p+"register",REGISTER,"Official Army Register for 1945","Adjutant General, War Department","Government Printing Office",
               "1945","Searchable text, limited coverage; absence is not proof of no commission",A),
    ]
    for k,url,title,creator,repo,date,locator,quality in (
        ("route",ROUTE,"Ringling Bros. and Barnum & Bailey Combined Shows: Route, Personnel and Statistics for 1942",
         "Ringling Bros. - Barnum & Bailey Combined Shows, Inc.","Circus Historical Society, from Circus World Museum's Parkinson Library","1942",
         "Officer list: Henry Ringling North, vice president and assistant to the president",A),
        ("circus-april",APRIL,"The Billboard, April 18, 1942: Ringling-Barnum opening",
         None,"The Billboard (World Radio History scan)","1942-04-18","PDF image 56; contemporary corporate officer credits",C),
        ("circus-january",JANUARY,"The Billboard: Robert Ringling Heads RB",
         None,"The Billboard (World Radio History scan)","1943-01-23","PDF image and printed p. 36; January 16 dispatch reports that Henry had left the circus",C),
        ("north-retro",RETRO,"John and Henry North Inherited Ability to Run Ringling-Barnum",
         None,"The Billboard (World Radio History scan)","1950-05-06","PDF image and printed p. 86; prewar roles and January 1943 Naval Reserve call-up followed by reported April OSS assignment",C),
        ("nps",NPS,"OSS in Action: The Mediterranean and European Theaters",
         "John Whiteclay Chambers II","National Park Service",None,"Historical account identifies OSS Lieutenant Henry Ringling North",A),
        ("interview",INTERVIEW,"OSS examination board interviews at Caserta","Office of Strategic Services",
         "Hoover Institution Library & Archives","1944-05","PDF image 13, printed p. 13, interview XLIV; exact officer reference, Army entry and explicit assignment from A-2 Section, MATAF",A),
        ("interview-roster",INTERVIEW_ROSTER,"Index of OSS examination board interviews",
         "Office of Strategic Services","Hoover Institution Library & Archives",None,"PDF image 14, entry 391; Leroy G. Nottoli, second lieutenant, interview XLIV",A),
        ("mataf",MATAF,"Twelfth Air Force study: Mediterranean theater reorganization",
         None,"U.S. Air Force historical collection",None,"PDF image 58; expands MATAF and locates it within Mediterranean Allied Air Forces, not an individual roster",A),
        ("springfield",SPRINGFIELD,"Springfield College Bulletin, November 1943",
         "Springfield College","Springfield College archives","1943-11","Printed p. 5; a wartime lieutenant Leo Nover, protected link unestablished",C),
        ("euclid",DIRECTORY,"Euclid City Directory, Volume V",
         None,"LDS Genealogy directory transcription","1956","Part 46; later Steve F. Norsic Jr. trade entry, not a wartime employer",C),
    ):
        docs.append(source(p+k,url,title,creator,repo,date,locator,quality))
    for img in sorted({c[4] for c in CARDS.values() if c[4]}):
        docs.append(dict(codes,key=p+f"code-{img}",stable_url=codes["stable_url"]+f"#page={img}",
                         locator=f"PDF image {img}; verified civilian occupation category"))
    orgs=[
        existing_org(db,p+"army-org",ARMY_ID),existing_org(db,p+"usnr",USNR_ID),
        dict(key=p+"circus",canonical_name="Ringling Bros. and Barnum & Bailey Combined Shows, Inc.",
             historical_name="Ringling Bros. - Barnum & Bailey Combined Shows, Inc.",organization_type="circus company",
             sector="arts_and_culture",country="United States",aliases=["Ringling-Barnum Circus","Ringling Bros. and Barnum & Bailey Circus"],
             normalization_notes="Corporate officer heading from the 1942 route book. No modern successor substituted."),
        dict(key=p+"billboard",canonical_name="The Billboard",historical_name="The Billboard",organization_type="trade publication",
             sector="journalism_and_media",city="Cincinnati",state_or_region="Ohio",country="United States",
             normalization_notes="Historical Cincinnati office named in the source; no modern corporate publisher substituted."),
        dict(key=p+"mataf-a2",canonical_name="Mediterranean Allied Tactical Air Force, A-2 Section",
             historical_name="A-2 Section, MATAF",aliases=["A-2 Section, MATAF"],
             organization_type="Allied military staff section",sector="military",
             normalization_notes="Specific A-2 staff section; not merged with the parent Allied air command or the U.S. Twelfth Air Force."),
    ]
    cases={r:(c.name,BOX,OLD,2,c.identity,c.status,None,c.assessment,f"Box {BOX}: {c.follow}",("army",*c.refs),[])
           for r,c in CASES.items()}
    north_roles=[
        result("circus","Ringling Bros. - Barnum & Bailey Combined Shows, Inc.","Vice president and assistant to the president",
               "employment","high",A,"Vice presidency reported from fall 1937; documented in 1942; departure reported January 16, 1943",
               "strongly_date_bounded",
               "The 1942 route book lists Henry Ringling North as vice president and assistant to the president. A January 1943 trade report says he had left.",
               "The contemporary officer list and departure report, plus the January 1943 naval call-up in the later account, support this as his last documented civilian employer. It did not directly precede the documented OSS assignment.",
               ("route","circus-april","circus-january"),("north-retro","nps"),start="1937",end="1943-01",last=True,field="named"),
        result("usnr","Naval Reserve","Called to active naval duty","military_assignment","medium",C,
               "Called to duty January 1943; reported OSS assignment after training in April 1943","probable_immediate",
               "The trade history reports North's January 1943 Navy Reserve call-up and later assignment to the OSS Secret Intelligence Branch after training.",
               "The service is documented before OSS. The specific training station, duty just before transfer, and signed effective date remain unverified.",
               ("north-retro",),("nps","circus-january"),start="1943-01",immediate=True),
        result("billboard","The Billboard (Cincinnati office)","Worked at the Cincinnati office","employment","medium",C,
               "Mid-1930s, between Marion newspaper work and the 1937 circus appointment","documented_prewar",
               "The trade journal's retrospective describes North working in its Cincinnati office before returning to the circus in 1937.",
               "The publisher is named, but his exact title and work dates there are not given. It was an earlier job, not the final civilian employer.",
               ("north-retro",),location=("Cincinnati","Ohio","United States"),field="named"),
        result(None,None,"Printer's apprentice in Marion","employment","medium",C,
               "Reported from 1936, for approximately six months","documented_prewar",
               "The trade history reports that North spent about six months learning newspaper printing in Marion under publisher David B. Lindsey.",
               "The story names the publisher but not the newspaper or employing company. No corresponding masthead or payroll record was verified.",
               ("north-retro",),start="1936",location=("Marion","Indiana","United States"),field="unnamed"),
    ]
    nottoli_roles=[
        result("mataf-a2","A-2 Section, MATAF","A-2 staff assignment; specific prior title not stated","military_assignment","confirmed",A,
               "Immediately before reported OSS assignment in April 1944; A-2 start unverified","explicit_immediate",
               "Nottoli told the OSS board that he was assigned to OSS from A-2 Section, MATAF.",
               "Direct statement of the predecessor. The interview lists incompatible dates for his overseas movements; no corrected date or rank has been inferred.",
               ("interview",),("interview-roster","mataf"),immediate=True),
        result("army-org","Army","Army entry","military_assignment","high",A,
               "Army entry reported November 1940; commissioning through OCS reported May 1943","documented_prewar",
               "The first-person OSS interview reports Army entry in November 1940 and commissioning through Officer Candidate School in May 1943.",
               "This records earlier military service. The interview does not identify the first Army unit, first civilian employer or exact dates of intelligence schooling.",
               ("interview",),("interview-roster",),start="1940-11"),
    ]
    for r,variants,roles in ((NORTH,["Henry Ringling North"],north_roles),(NOTTOLI,["Leroy G. Nottoli"],nottoli_roles)):
        case=list(cases[r]);case[6]=variants;case[-1]=roles;cases[r]=tuple(case)
    for r,(name,_,entry,code,img,label,layout) in CARDS.items():
        day=historical_entry_date(entry)
        early=r in EARLY
        card="Army Enlisted Reserve Corps entry" if layout=="enlisted_reserve_corps" else "Army enlistment"
        match=f"The indexed name and exact nonshared protected field match the {day} {card} record."
        refs=["army","tech","timeline"]
        follow=f"Box {BOX}: verify the actual predecessor, first OSS orders, and named civilian employer or school from signed records."
        if r==NOVAK:
            match+=" The reviewed official tables do not support a reliable reading of the exact code 958; no trade or employer is inferred."
            cases[r]=(name,BOX,OLD,2,"high_confidence",ARCHIVE,None,match,follow,tuple(refs),[])
            continue
        extra=("euclid",) if r==5 else ()
        if extra:
            match+=" The later Euclid directory is not used to date wartime employment."
        basis="documented_prewar" if early else "temporal_relation_uncertain"
        timing=("The civilian category appears at Army entry before formal OSS creation; it identifies no employer or exact work dates."
                if early else "The card names no employer or school and does not establish when the category applied relative to the person's first OSS appointment.")
        roles=[result(None,None,f"{label} (Army civilian category)","student" if code=="992" else "unknown",
                      "medium",A,f"Recorded {day}",basis,f"The matched card records civilian category {code}: {label.lower()}.",
                      timing,("army",f"code-{img}"),("tech","timeline",*extra))]
        if early:
            roles.insert(0,result("army-org","United States Army","Army enlistment","military_assignment","high",A,
                       f"Army entry {day}; first unit and duration unknown","documented_prewar",
                       f"The exact-match Army card records enlistment on {day}, before the Office of Strategic Services was formally established.",
                       "No unit, intervening posting, individual appointment date, or direct OSS transfer is evidenced by the entry card.",
                       ("army",),("tech","timeline"),start=day,location=(None,None,"United States")))
        cases[r]=(name,BOX,OLD,2,"high_confidence",TEMPORAL if early else OCCUPATION,None,match,follow,tuple(refs+[f"code-{img}",*extra]),roles)
    out=assemble(db,started,completed,docs,orgs,cases,page=PAGE,prefix=P,reviewer="Before OSS: Box 564 documentary review")
    out["bundle_version"]="b1300-box564-v1"
    for doc in out["sources"]:
        doc["access_date"]=DATE
    for a in out["research_attempts"]:
        r=int(a["key"].rsplit("-",1)[-1])
        n=CARDS[r][1] if r in CARDS else CASES[r].counts
        a.update(query_text=f"{cases[r][0]}: original index, Army and register comparison, exact-name OSS and earlier-work source review.",
                 query_variant_type="single_log_disposition_manual_revisit",
                 research_notes=f"Literal Army name band: {n[0]} compatible or initial not required, {n[1]} missing initial, {n[2]} differing initial. Records, not people.",
                 rejection_reasons=cases[r][7] if r in CASES or r==NOVAK else "The coded category is not a named employer.")
    for u in out["person_updates"]:
        old,=db.execute("SELECT archival_review_priority FROM person_entities WHERE person_id=?",(u["person_id"],)).fetchone()
        if old in {"high","critical"}:
            u["archival_review_priority"]=old
        if u["name_variants"]==["Henry Ringling North"]:
            u["personnel_category"]="commissioned_naval_officer"
            u["commissioned_officer"]=True
        if u["name_variants"]==["Leroy G. Nottoli"]:
            u["personnel_category"]="commissioned_army_officer"
            u["commissioned_officer"]=True
    return out


if __name__=="__main__":
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--database",type=Path,required=True)
    cli.add_argument("--army-zip",type=Path,required=True)
    cli.add_argument("--started",required=True)
    cli.add_argument("--completed",required=True)
    args=cli.parse_args()
    with closing(sqlite3.connect(args.database.resolve().as_uri()+"?mode=ro&immutable=1",uri=True)) as db:
        bundle=build(db,args.army_zip,args.started,args.completed)
    EvidenceBundle.model_validate(bundle)
    OUT.write_text(json.dumps(bundle,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
