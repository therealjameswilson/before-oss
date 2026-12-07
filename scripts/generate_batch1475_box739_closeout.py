"""Recheck the 16 filings in Box 739 without merging the two Roger Starr rows."""

import argparse
from contextlib import closing
from datetime import datetime
import json
from pathlib import Path
import sqlite3

from oss_research.evidence import EvidenceBundle
from oss_research.sources.army_bulk import ARMY_BULK_SHA256, _tokens, _verified_scan, historical_entry_date
from oss_research.sources.army_name_leads import NameProbe, scan_name_leads_bounded
from scripts.compare_reviewed_army_fields import plan
from scripts.generate_batch1061_bundle import sources as official
from scripts.generate_batch1064_opening_bundle import A, B, ROOT, source
from scripts.generate_batch1138_page228_army import C
from scripts.generate_batch1163_page253_documentary import result
from scripts.generate_batch1166_page256_documentary import assemble
from scripts.generate_batch1270_access_resolutions import index_doc
from scripts.generate_batch1276_box527_recheck import ARCHIVE, existing_org
from scripts.generate_batch1280_box541_recheck import ARMY_ID
from scripts.generate_batch1388_box652_closeout import EARLY, ENTRY, OPEN
from scripts.generate_batch1433_box697_closeout import H, ID, OCC, U, load_old
from scripts.generate_batch1464_box728_closeout import prior_item

BOX, DATE, P = 739, "2026-12-07", "b1475-box739-"
OUT = ROOT / f"research/evidence-box739-closeout_batch-1475_{DATE}.json"
AMB, PRE = "ambiguous", "documented_prewar_employer_found"
JBASE = "b1201-p444-closeout-"
OLD = ("evidence-page444-closeout_batch-1201_2026-12-01.json",
       "evidence-page445-starr-to-stauski-review_batch-909_2026-10-25.json")
LUCY = ("The Presbyterian Historical Society and the 1942 newspaper document the same missionary teacher, "
        "and the named account of OSS missionary Lucy Starling independently links that distinctive name and career to wartime service.")
JOSH = ("The exact, nonshared Army field and name match the index. The contemporary agency notice independently "
        "connects historian Joshua Starr to wartime OSS service. His reported age agrees with the Army birth-year field; "
        "the civilian writing group is corroborative, not an employer or a wartime appointment.")
ROGER = ("Yale's guide lists a 1944 translation by Corporal Roger Starr, and the NARA guide names Roger Starr in its wartime records. "
         "Neither supplies the middle initial or a protected marker distinguishing the identical printed names. The alumni biography cannot identify either filing.")
GEORGE = ("The printed lieutenant colonel and British Army note agree with the Legion biography; the French museum expands R. to Reginald. "
          "The British Gazette identifies George Reginald Starr on the General List. These do not establish employment or a transfer into the U.S. OSS.")
OLIN = ("The exact nonshared Army field agrees with the name. The November 1945 manual and later amended code list do not "
        "establish a student reading for this February 1943 card. Neither student status nor a school is asserted.")
ROY = ("The exact nonshared Army field and compatible name link the card to the index. The card adds Jr., omitted from the printed row. "
       "A broad civilian occupation category does not name a paymaster job, a payroll employer, or dates of civilian work.")
DRIVER = "The nonshared Army field matches the name. The broad driver category does not identify a vehicle, company, or duty assignment."

# Printed position -> name, base identity/status/attempts, revised identity/status, finding, remaining question.
ROWS = {
    32: ("Olin B Starkey", H, ARCHIVE, 1, H, ARCHIVE, OLIN, "Verify dated work or education and the first Army and OSS orders."),
    33: ("Paul L Starks", H, OCC, 1, H, OCC, DRIVER, "Find the signed civilian work history and first Army and OSS postings."),
    34: ("Vastella Starks", U, ARCHIVE, 1, U, ARCHIVE, "The distinctive printed name has no initialized literal Army lead or corroborated prior work.",
         "Obtain the signed full name and documented hiring or transfer history."),
    35: ("Lucy Starling", U, ARCHIVE, 1, H, PRE, LUCY, "Check the 1941–wartime interval and the original OSS appointment; identify any intervening work."),
    36: ("Lloyd L Starman", H, OCC, 1, H, OCC, DRIVER, "Check pre-Army pay or work records and the first Army and OSS orders."),
    37: ("Margaret W Starnes", AMB, ID, 1, AMB, ID, "The prior Army lead differs on the middle initial; no literal initialized lead corroborates an obituary namesake.",
         "Verify signed middle name and branch or hiring authority."),
    38: ("Arthur B Starr", AMB, ID, 1, AMB, ID, "The exact eligible Army comparison missed. A later directory namesake cannot supply a wartime identity.",
         "Read the original identifier and confirm branch, dates and prior employer from the file."),
    39: ("George R Starr", H, PRE, 1, H, PRE, GEORGE, "Check UK file HS 9/1407/1 and this NARA file for the actual inter-Allied linkage, earlier employment end, and assignment dates."),
    40: ("Harold W Starr", AMB, ID, 1, AMB, ID, "The exact name and protected field match one Army card. Two initialized name leads do not independently disambiguate earlier employers.",
         "Obtain a signed first posting or independently linked employer; do not use an unbridged namesake."),
    41: ("Joshua Starr", "probable", ID, 2, H, PRE, JOSH, "Find the original OSS order and verify whether the conference appointment continued until military entry."),
    42: ("Martha J Starr", AMB, ID, 1, AMB, ID, "Previously reviewed directory and Army names lack a corroborating J. and wartime linkage.",
         "Check signed name and appointment before attributing the directory entry."),
    43: ("Natalie D Starr", U, ARCHIVE, 1, U, ARCHIVE, "No initialized literal Army lead; uninitialed institutional leads do not identify this wartime filer.",
         "Verify the signed middle name and any documented pre-service workplace."),
    44: ("Ogden Starr", U, ARCHIVE, 1, U, ARCHIVE, "No literal Army lead; place-name matches for Ogden do not establish a person or prior affiliation.",
         "Check whether Ogden is the signed given name and establish any first appointment."),
    45: ("Roger S Starr", AMB, ID, 1, AMB, ID, ROGER, "Compare both separate physical dossiers; this row has no eligible Army field."),
    46: ("Roger S Starr", AMB, ID, 1, AMB, ID, ROGER, "Compare both dossiers and confirm whether this row's exact Army card belongs to the wartime translator."),
    1: ("Roy C Starr", H, OCC, 1, H, OCC, ROY, "Check the suffix in the signed filing and find pay records or work history before Army intake."),
}
PINS = {32:("020243","992","STARKEY OLIN B"),33:("240943","736","STARKS PAUL L"),
        36:("040542","736","STARMAN LLOYD L"),40:("280344","022","STARR HAROLD W"),
        41:("061143","006","STARR JOSHUA"),46:("080643","006","STARR ROGER S"),
        1:("200143","126","STARR ROY C JR")}
MISS = {38}
LITERAL = {32:1,33:1,36:1,40:2,41:1,45:1,46:1}
REFS = {32:("tech","code304"),33:("tech",),35:("pres","mission","winter","todd"),36:("tech",),
        39:("legion","museum","gazette","balu"),41:("jta","aja","outlook","robison","judaica","tech"),
        45:("yale","rg","alumni"),46:("yale","rg","alumni"),1:("tech","code171")}


def verify(db, archive):
    rows = db.execute("""SELECT s.source_page,s.source_row_number,p.display_name,coalesce(s.rank_raw,''),
      coalesce(s.notes_raw,''),s.archive_location,s.last_name,s.first_name,s.middle_name_or_initial,s.suffix,
      coalesce(s.serial_number_normalized,''),s.source_record_id,p.person_id,p.identity_status
      FROM source_records s JOIN person_source_links l USING(source_record_id)
      JOIN person_entities p USING(person_id) WHERE s.box_number=? ORDER BY 1,2""",(BOX,)).fetchall()
    assert [r[:6] for r in rows] == [
        (445 if n==1 else 444,n,v[0],"Lt. Col" if n==39 else "","Br. Army" if n==39 else "","230/86/41/03")
        for n,v in ROWS.items()]
    assert len({r[-2] for r in rows}) == len(rows) == 16
    assert all(r[-1] == ROWS[r[1]][1] for r in rows)
    plans,diag=plan(db,444,445,True)
    keys={tuple(r[-3:-1]):r[1] for r in rows if tuple(r[-3:-1]) in diag}
    assert set(keys.values())==PINS.keys()|MISS
    assert all(not diag[k]["shared_identifier"] and diag[k]["comparison_basis"]=="exact_eight_digit" for k in keys)
    subset={n:[x for x in g if (x.source_record_id,x.person_id) in keys] for n,g in plans.items()}
    observed={}
    for card in _verified_scan(archive,{n:g for n,g in subset.items() if g},ARMY_BULK_SHA256)[0]:
        r=keys[card.source_record_id,card.person_id]
        assert r not in observed
        observed[r]=(card.entry_date_code,card.occupation_code,card.army_name,card.alignment,card.card_layout)
        if r==41:
            assert card.birth_year_code=="07"
    assert observed=={r:(*v,"name_agrees",ENTRY) for r,v in PINS.items()}
    seen={}
    for offset in range(0,len(rows),12):
        probes={r[1]:NameProbe(tuple(_tokens(" ".join(filter(None,r[6:10])))),r[10],True) for r in rows[offset:offset+12]}
        seen.update({k:(len(h.leads),h.saturated) for k,h in scan_name_leads_bounded(archive,probes).items() if h.leads or h.saturated})
    assert seen=={k:(n,False) for k,n in LITERAL.items()}


def documents(old):
    idx,army,tech,codes=official()
    docs=[dict(index_doc(idx,P,444,32,BOX),locator="Printed p. 444, rows 32–46"),
          dict(index_doc(idx,P,445,1,BOX),key=P+"index-next",locator="Printed p. 445, row 1"),
          dict(army,key=P+"army",locator="Box 739 name/field comparison; protected values withheld"),
          dict(tech,key=P+"tech",locator="PDF images 44–46, card fields; image 65, November 1945 instruction")]
    for page, locator in ((171,"Paymasters, payroll clerks and timekeepers"),(304,"Later amended student category; effective date not established")):
        docs.append(dict(codes,key=P+f"code{page}",stable_url=codes["stable_url"]+f"#page={page}",locator=f"PDF physical p. {page}; {locator}"))
    for key in ("outlook","robison","judaica"):
        docs.append(dict(prior_item(old,"sources",JBASE+key),key=P+key))
    for key,url,title,creator,repo,date,loc,quality in (
        ("pres","https://pcusa.org/historical-society/collections/research-tools/guides-archival-collections/rg-398",
         "Guide to the Lucy Starling Papers","Presbyterian Historical Society","Presbyterian Historical Society",None,
         "RG 398, Biographical Note: appointment and chronology of mission stations",B),
        ("mission","https://cafis.org/files/MRW-1929-1.pdf#page=5","Missionary Review of the World: Lucy Starling's account",
         "Lucy Starling","Missionary Review of the World (CAFIS copy)","1929","January issue, PDF image 5; author and boarding-school role",C),
        ("winter","https://s3.amazonaws.com/omeka-wplarchives/original/e686099221b06e18e4ab4d895c5f4923.pdf#page=2",
         "Winter Park Topics: Lucy Starling notice",None,"Winter Park Library Digital Archives","1942-01-30",
         "Printed p. 2; mission career, earlier music teaching, and Florida appearance",C),
        ("todd","https://www.pritzkermilitary.org/sites/default/files/c5/330_Ann_Todd.pdf#page=3","OSS Operation Black Mail: Ann Todd lecture transcript",
         "Ann Todd","Pritzker Military Museum & Library",None,"Transcript PDF image 3; names missionary Lucy Starling in wartime OSS",C),
        ("jta","https://www.jta.org/archive/dr-joshua-starr-jewish-historian-and-scholar-commits-suicide-was-42",
         "Jewish Telegraphic Agency notice on Joshua Starr","Jewish Telegraphic Agency","Jewish Telegraphic Agency","1949-12-08",
         "Full notice, wartime service and occupation; unrelated personal circumstances omitted",C),
        ("aja","https://www.americanjewisharchives.org/wp-content/uploads/s-aja-concise-dictionary.pdf#page=73",
         "Concise Dictionary of American Jewish Biography",None,"American Jewish Archives",None,
         "PDF image 73, Starr, Joshua entry; year and career",B),
        ("legion","https://branches.britishlegion.org.uk/branches/brussels-branch/history/remembrance/lt-col-george-starr-dso-mc/",
         "Lt Col George Starr DSO MC",None,"Royal British Legion, Brussels Branch",None,
         "Early Years and Escape from Dunkirk; engineering and early British Army assignment",B),
        ("museum","https://mvr.asso.fr/starr/","George Reginald Starr",None,"Musée de la Résistance en ligne / Mémoire Vive",None,
         "Opening biographical paragraphs; full name and earlier engineering work",B),
        ("gazette","https://www.thegazette.co.uk/London/issue/37476/page/1048/data.pdf#page=1","The London Gazette, issue 37476",
         None,"The London Gazette","1946","Printed p. 1048; George Reginald Starr, General List",A),
        ("balu","https://journals.gold.ac.uk/index.php/bjmh/article/download/1426/1539/1685#page=14",
         "Anne-Marie Walters vs. George Starr: Reflections on Gendered Representations within the Special Operations Executive",
         "Raphaële Balu","British Journal for Military History","2020-11",
         "PDF image 14 onward; earlier chronology and UK personnel reference HS 9/1407/1",C),
        ("yale","https://ead-pdfs.library.yale.edu/855.pdf#page=9","Guide to the Walter L. Pforzheimer Papers",None,
         "Beinecke Rare Book and Manuscript Library",None,"GEN MSS 817, box 5, PDF image 9; 1944 item attributed to Corporal Roger Starr",B),
        ("rg","https://www.archives.gov/research/guide-fed-records/groups/226.html","Records of the Office of Strategic Services",
         None,"National Archives and Records Administration",None,"RG 226.22, Roger Starr entry; no middle initial",A),
        ("alumni","https://archives.yalealumnimagazine.com/issues/97_03/starr.html","Roger Starr account",
         "Roger Starr","Yale Alumni Magazine","1997","Issue archive; earlier Yale attendance of a same-name candidate",C),
    ):
        docs.append(source(P+key,url,title,creator,repo,date,loc,quality))
    return docs


def roles(r):
    if r==35:
        return [result("pres-org","Board of Foreign Missions of the Presbyterian Church in the U.S.A.",
                       "Missionary educator; boarding-school principal in Lampang","employment","high",B,
                       "Appointed in 1909; mission chronology through 1941","documented_prewar",
                       "The Board appointed Lucy Starling to the North Siam Mission in 1909. She worked in Chiang Mai, Nan and Lampang; she identified herself as a boarding-school principal in Lampang.",
                       "Her papers place her in Lampang through 1941; a January 1942 newspaper places her in Florida. Neither dates her OSS entry or rules out intervening work.",
                       ("pres","mission","winter"),("todd",),start="1909",end="1941",field="named")]
    if r==39:
        return [result("ghq","GHQ Liaison Regiment (Phantom)","British Army attachment (reported)","military_assignment","medium",B,
                       "After the 1940 evacuation and before SOE selection in April 1942",EARLY,
                       "The Legion's biography places Starr with the GHQ Liaison Regiment before selection for British SOE training.",
                       "The Gazette corroborates a British Army identity, not this unit posting. The prior attachment is not an OSS transfer.",
                       ("legion",),("gazette","balu"),location=(None,None,"United Kingdom"))]
    if r not in PINS or r in (40,46):
        return []
    when=historical_entry_date(PINS[r][0])
    return [result("army-org","U.S. Army","Army intake; first posting not established","military_assignment","high",A,
                   "Dated intake; dates of job departure and OSS appointment unknown",EARLY if r==36 else OPEN,
                   f"The matching Army record dates intake to {when}.","The record does not identify the first unit or the date of OSS service.",
                   ("army","tech"),start=when)]


def revisions(bundle, old):
    def edit(table,key,**changes):
        bundle[table].append(dict(prior_item(old,table,key),**changes))

    def links(*keys):
        return [dict(source_key=P+k,support_type="supports" if i==0 else "context_only") for i,k in enumerate(keys)]

    for j, title, sources, timing in (
        (1,"Research department staff",("outlook","jta","aja"),"The August 1940 item reports his departure from the research department; no start date or OSS transfer is established."),
        (2,"Executive secretary",("outlook","robison","jta","aja"),"The appointment was reported by August 1940. The 1943 research credit cannot establish continuous employment or a final civilian job."),
        (3,"Research student",("judaica","aja","jta"),"Reported student affiliation in 1933–1935, not employment."),
    ):
        key=JBASE+f"41-{j}"
        edit("affiliations",key,role_title=title,identity_confidence=H,claim_confidence="high",publication_status="published",research_notes=timing)
        edit("claims",key+"-claim",identity_match_assessment=JOSH,match_notes=JOSH,temporal_assessment=timing,
             claim_confidence="high",publication_status="published",sources=links(*sources))
    edit("affiliations","roy-c-starr-row1-occupation-b909",relationship_type="unknown",end_date=None,
         pre_oss_temporal_basis=OPEN,date_precision="Code 126 was recorded at Army intake on 1943-01-20; dates of civilian work unknown",
         research_notes=ROY)
    edit("claims","occupation-roy-c-starr-row1-b909",identity_match_assessment=ROY,match_notes=ROY,
         temporal_assessment="Army intake dates the recorded occupational category, not civilian work or an OSS transfer.",
         sources=links("army","code171","tech"))


def build(db,archive,started,completed):
    if datetime.fromisoformat(completed)<datetime.fromisoformat(started):
        raise ValueError("Review completion precedes start.")
    verify(db,archive)
    old=[load_old(n) for n in OLD]
    orgs=[existing_org(db,P+"army-org",ARMY_ID),
          dict(key=P+"pres-org",canonical_name="Board of Foreign Missions of the Presbyterian Church in the U.S.A.",
               historical_name="Board of Foreign Missions of the Presbyterian Church in the U.S.A.",
               organization_type="denominational foreign missions board",sector="labor_nonprofit_and_religion",
               country="United States",normalization_notes="Historical appointing board; North Siam Mission and its school are not substituted as separate employers."),
          dict(key=P+"ghq",canonical_name="GHQ Liaison Regiment (Phantom)",historical_name="GHQ Liaison Regiment",
               organization_type="British Army regiment",sector="military",country="United Kingdom",
               normalization_notes="The British unit named by the Legion; not a U.S. OSS organization.")]
    for key,oid in (("congress","498be34c-66c5-5b1e-8e40-58c1dd2cf703"),
                    ("conference","3fabe8cf-91cd-578e-97d8-6b8881ed6143"),
                    ("school","a76e5a7e-e1ff-5c09-9aca-15ed37ced4db")):
        orgs.append(existing_org(db,JBASE+key,oid))
    docs=documents(old)
    cases={r:(name,BOX,prior,n,identity,status,["Roy C. Starr Jr."] if r==1 else None,
              note,f"Box {BOX}: {action}",("army",*REFS.get(r,())),roles(r))
           for r,(name,_,prior,n,identity,status,note,action) in ROWS.items()}
    params=dict(prefix=P,reviewer="Before OSS: Box 739 documentary and protected Army comparisons",access_date=DATE)
    bundle=assemble(db,started,completed,[d for d in docs if d["key"]!=P+"index-next"],orgs,
                    {r:c for r,c in cases.items() if r!=1},page=444,**params)
    roy=assemble(db,started,completed,[dict(d,key=P+"index") for d in docs if d["key"]==P+"index-next"],[],
                 {1:cases[1]},page=445,**params)
    bundle["sources"].extend(dict(d,access_date=DATE) for d in docs if d["key"]==P+"index-next")
    for table in ("affiliations","claims","person_updates","research_attempts"):
        bundle[table].extend(roy[table])
    for r,u,a in zip(ROWS,bundle["person_updates"],bundle["research_attempts"],strict=True):
        page=445 if r==1 else 444
        a.update(query_text=f'"{ROWS[r][0]}": printed p. {page} row {r}; index, Army and documentary sources as applicable.',
                 query_variant_type="box739_documentary_review",rejection_reasons=ROWS[r][6],
                 candidate_sources_rejected=int(r in (37,38,40,42,43,44,45,46)))
        u["archival_review_priority"],=db.execute("SELECT archival_review_priority FROM person_entities WHERE person_id=?",(u["person_id"],)).fetchone()
    revisions(bundle,old)
    return bundle


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    for field,kind in (("database",Path),("army-zip",Path),("started",str),("completed",str),("output",Path)):
        parser.add_argument("--"+field,type=kind,required=field!="output",default=OUT if field=="output" else None)
    args=parser.parse_args()
    with closing(sqlite3.connect(args.database.resolve().as_uri()+"?mode=ro&immutable=1",uri=True)) as db:
        bundle=build(db,args.army_zip,args.started,args.completed)
    EvidenceBundle.model_validate(bundle)
    args.output.write_text(json.dumps(bundle,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
