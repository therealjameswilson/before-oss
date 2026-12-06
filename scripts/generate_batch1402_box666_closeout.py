"""Review all 28 Box 666 filings, separating identifier conflicts from biography."""

import argparse
from contextlib import closing
from datetime import datetime
import json
from pathlib import Path
import sqlite3

from oss_research.evidence import EvidenceBundle, _stable_id
from oss_research.sources.army_bulk import ARMY_BULK_SHA256, _tokens, _verified_scan, historical_entry_date
from oss_research.sources.army_name_leads import NameProbe, scan_name_leads
from scripts.compare_reviewed_army_fields import plan
from scripts.generate_batch1061_bundle import sources as official
from scripts.generate_batch1064_opening_bundle import ROOT, source
from scripts.generate_batch1163_page253_documentary import result
from scripts.generate_batch1166_page256_documentary import assemble
from scripts.generate_batch1270_access_resolutions import index_doc
from scripts.generate_batch1276_box527_recheck import ARCHIVE, C, TEMPORAL, existing_org
from scripts.generate_batch1280_box541_recheck import ARMY_ID
from scripts.generate_batch1388_box652_closeout import A, B, EARLY, ENTRY, OPEN
from scripts.generate_batch1399_box663_closeout import revise

DATE, BOX, P = "2026-12-05", 666, "b1402-box666-"
OUT = ROOT / f"research/evidence-box666-closeout_batch-1402_{DATE}.json"
REVIEWER = "Before OSS: Box 666 broadcasting, student pathways and Army Register"
U, F, H, PR, X = "unresolved", "confirmed", "high_confidence", "probable", "conflicting"
CONFLICT, DOC, OCC, DONE = "conflicting_sources", "documented_prewar_employer_found", "occupation_only_found", "completed"
FERD, GEORGE, VITO, MEL, RICHARD, WALLACE, RUHAT, RUMPH, DONALD, STEFAN, SCOTT = (24,25,29,31,32,33,34,38,41,43,45)
ARTHUR, HORACE = 1,2
RUMPH_ID = ("The 1949 Official Army Register and Congressional Record identify Osborne Romeo Rumph, "
            "with wartime promotion to Major consistent with this filing. The complete name and dated Army career support the "
            "match independently of the shorter printed identifier, which is not treated as a verified field.")
STEFAN_ID = ("The uncommon name, full middle name, German birth cohort, Army rank context and independent wartime OSS biography "
             "link Stefan Jean Rundt to the earlier NBC staff member. The exact printed Army field matches a different name. "
             "The separate one-digit-different Army card is consistent with the cohort but does not resolve the field error.")
SCOTT_ID = ("The full name in the Dartmouth memorial and Columbia archival account, the August 1943 Army captain listing, "
            "and a 1945 OSS order for Major Scott F. Runkle establish the same Army officer and OSS person.")
RICHARD_ID = ("Yale's biography and finding aid tie Richard Francis Ruggles to OSS economic work after Harvard. "
              "The full name and wartime profession are consistent with the professional grade in the index.")
MEL_ID = ("The contemporary article names Melville J. Ruggles as coauthor and a cemetery transcription later lists this unusual "
          "name and Navy lieutenant grade. A Navy reserve file or signed OSS personnel record has not verified that they are the same person.")

# Box 666 spans p. 403 rows 22–46 and p. 404 rows 1–3; row numbers are disjoint.
ROWS = {
 22: ("Gilbert J Ruest","CAPT",ARCHIVE,4,H,ARCHIVE,"CIA and contemporaneous Army evidence retained from the earlier review identify the wartime officer, not an earlier civilian employer.","Request civilian work history and earlier Army appointment dates.",("ruest-cia",)),
 23: ("David F Ruf","M SGT",ARCHIVE,4,U,ARCHIVE,"Seven-digit comparison and literal name miss; the Army bulk file does not settle the grade or civilian pathway.","Inspect original field, branch and civilian occupation statement.",()),
 FERD: ("Ferdinand M Ruff","PVT",CONFLICT,3,X,CONFLICT,"The exact Army field agrees on surname and given name but not the middle initial. No authenticated variant bridges the discrepancy.","Compare both original signatures and the commission or enlistment record.",()),
 GEORGE: ("George P Ruff","SGT",ARCHIVE,3,F,TEMPORAL,"Exact unshared field and complete initialized name distinguish the April 1943 intake from another literal-name card. The civilian code indicates student status, not a school or job.","Identify the school, any simultaneous employment and date of OSS appointment.",("code304",)),
 26: ("Frank J Ruffina","PHM1C",ARCHIVE,3,U,ARCHIVE,"A comparison-only short field and the literal Army spelling miss. This does not test a naval pharmacist's mate record.","Request Navy muster, duty station and signed civilian employment statement.",()),
 27: ("John M Ruffing","T-4",ARCHIVE,3,U,ARCHIVE,"The comparison-only shorter field produces a different middle initial and the literal initialized name misses. Neither justifies a linked Army career.","Check original field and spelling; do not pad or amend the index.",()),
 28: ("Ruth O Rugenstein","",ARCHIVE,3,U,ARCHIVE,"No literal Army match or identity-linked dated earlier appointment was found in the bounded check.","Request signed name and the prior employment section of the application.",()),
 VITO: ("Vito V Ruggiero","T-5",ARCHIVE,3,F,TEMPORAL,"The exact field selects the October 1942 card from two literal matches. Its packing and bottling category names no employer or industry.","Look for the named shop or factory and first duty assignment.",("code174",)),
 30: ("Carolyn B Ruggles","",ARCHIVE,3,U,ARCHIVE,"The initials and ungraded filing do not identify a workplace or establish a tie to other Ruggles entries.","Check signed full name, wartime appointment and earlier work history.",()),
 MEL: ("Melville J Ruggles","LT NR",OCC,3,PR,OCC,MEL_ID,"Find Navy Reserve appointments, OSS accession and any dated paid research role. A byline is not an employer.",("mel-paper","mel-memorial")),
 RICHARD: ("Richard F Ruggles","P-5",DONE,3,H,DONE,RICHARD_ID,"Seek original OSS start and any independently documented paid work before 1942; the Harvard instructorship is postwar.",("yale-obit","yale-guide")),
 WALLACE: ("Wallace B Ruggles","",ARCHIVE,3,U,ARCHIVE,"A literal Army card lacks an indexed field for direct comparison; the ungraded filing gives no other independent identity marker.","Find an original Army or civilian appointment before assigning the nominal card.",()),
 RUHAT: ("John F Ruhat","PFC",CONFLICT,3,X,CONFLICT,"The exact unshared Army field returns a different surname, and the literal name comparison does not corroborate that alternate spelling.","Obtain the signed indexes and initial Army and OSS orders before attributing the other person's career.",()),
 35: ("Paul V Ruhl","2D LT",ARCHIVE,3,U,ARCHIVE,"The comparison-only shorter field and literal Army name miss. The absence does not exclude a commission.","Check commission and personal identifiers independently, then dated civilian history.",()),
 36: ("Teresa A Rullan","",ARCHIVE,3,U,ARCHIVE,"No literal Army or separately corroborated prior role bridges the ungraded personal filing.","Inspect signed spelling, any documented variants and dated prior employment.",()),
 37: ("George R Rummey","LT NR",ARCHIVE,3,U,ARCHIVE,"An unnumbered naval-grade entry cannot be attached to a civilian history by the literal Army comparison.","Request Navy Reserve register, commission and original personnel jacket.",()),
 RUMPH: ("Osborne R Rumph","MAJ",ARCHIVE,3,H,TEMPORAL,RUMPH_ID,"Look for the 1935 first posting, 1942 appointment and original OSS transfer. Do not use the postwar Finance appointment to infer his earlier unit.",("register","senate")),
 39: ("James E Rumple","BM2C",ARCHIVE,3,U,ARCHIVE,"The shorter-field and literal Army checks miss. The bulk file does not cover Navy ordinary assignments.","Request the Navy muster and earlier civilian application, not a same-name Army biography.",()),
 40: ("Elvira L Rumthun","",ARCHIVE,3,U,ARCHIVE,"No literal Army match or dated employment source was corroborated for this ungraded entry.","Request signed full name and earlier employment history.",()),
 DONALD: ("Donald L Rundquist","PFC",ARCHIVE,5,F,TEMPORAL,"The exact field and name agree on April 1942 intake. The civilian card distinguishes a general mechanics and repair category, not a specific employer or specialty.","Find named civilian workplace and intervening military postings.",("code175",)),
 42: ("Carlotta J Rundstrom","",ARCHIVE,3,U,ARCHIVE,"The bounded literal check and available chronology did not establish an earlier workplace.","Look for original spelling, job duties and reporting organization.",()),
 STEFAN: ("Stefan J Rundt","M SGT",CONFLICT,3,H,DOC,STEFAN_ID,"Pull original Army and OSS paperwork to resolve the printed-field conflict and independently establish NBC end date and first OSS date.",("broadcasting","burke","traussnig","berlin","lackner")),
 44: ("Dorothy E Runge","CAF-5",ARCHIVE,3,U,ARCHIVE,"The same initials and CAF grade in another nearby filing do not establish the same person, nor do they identify this filer’s employment.","Request separate signed CAF applications for Runge and Runyon; do not link them without evidence.",()),
 SCOTT: ("Scott F Runkle","MAJ",DONE,3,H,DONE,SCOTT_ID,"Request the first Army and OSS orders to resolve the handoff date; student evidence is not employment.",("runkle-obit","reid","war-directory","oss-order","sciences")),
 46: ("Dorothy E Runyon","CAF-5",ARCHIVE,3,U,ARCHIVE,"The literal Army check does not corroborate this civilian-grade filing; neighboring Dorothy E. Runge is not treated as a variant.","Inspect signed application and employment history independently.",()),
 ARTHUR: ("Arthur A Ruozzi","T-5",ARCHIVE,3,F,TEMPORAL,"The exact Army field and literal name date the March 1943 intake. The broad driver category does not identify an employer or type of vehicle.","Find the civilian firm or self-employed status and first posting, if documented.",("code174",)),
 HORACE: ("Horace E Rupert Jr.","CPL",CONFLICT,3,X,CONFLICT,"The exact printed field and name disagree. A literal-name Army lead differs by one digit and is not independent proof of a printing error or a civilian occupation.","Request both original jackets and corroborate suffix, Army field and earlier dates before attribution.",()),
 3: ("Norma Rupert","",ARCHIVE,3,U,ARCHIVE,"The ungraded filing does not establish a family relationship, military service or an earlier employer.","Get signed identity and appointment; keep the separately indexed Rupert individuals distinct.",()),
}
CARDS={
    GEORGE: ("190443","992","24","85",304,"Student category"),
    VITO: ("061042","768","21","23",174,"Packing, filling, labeling, marking or bottling category"),
    DONALD: ("170442","983","21","96",175,"Mechanics and repair workers, not elsewhere classified"),
    ARTHUR: ("050343","736","24","13",174,"Chauffeurs and bus, taxi, truck or tractor drivers category"),
}
DISAGREEMENTS={
    FERD: ("middle_disagreement","060444","446",ENTRY,"09","22"),
    27: ("middle_disagreement","161239","000",ENTRY,"40","53"),
    RUHAT: ("name_conflict","190843","513",ENTRY,"23","22"),
    STEFAN: ("name_conflict","020443","024",ENTRY,"09","13"),
    HORACE: ("name_conflict","230743","118",ENTRY,"09","32"),
}
SHORT={23,26,27,35,RUMPH,39}
MISSES=SHORT-{27}


def verify(db,archive):
    printed=db.execute("""SELECT source_page,source_row_number,display_name,coalesce(rank_raw,''),coalesce(notes_raw,''),archive_location
        FROM source_records WHERE box_number=? ORDER BY 1,2""",(BOX,)).fetchall()
    assert printed==[(403 if r>=22 else 404,r,*v[:2],"","230/86/39/07") for r,v in ROWS.items()]
    index,review=plan(db,403,404,True)
    selected={k:v for k,v in review.items() if (v["page"],v["row"]) in {(x[0],x[1]) for x in printed}}
    assert {v["row"] for v in selected.values()}==set(CARDS)|set(DISAGREEMENTS)|MISSES
    assert {v["row"] for v in selected.values() if v["comparison_basis"]!="exact_eight_digit"}==SHORT
    assert not any(v["shared_identifier"] for v in selected.values())
    found={}
    for c in _verified_scan(archive,index,ARMY_BULK_SHA256)[0]:
        if v:=selected.get((c.source_record_id,c.person_id)):
            row=v["row"]
            assert row not in found
            found[row]=(c.alignment,c.entry_date_code,c.occupation_code,c.card_layout,c.birth_year_code,c.nativity_code)
    assert found==DISAGREEMENTS|{r:("name_agrees",date,occ,ENTRY,year,where) for r,(date,occ,year,where,_,_) in CARDS.items()}
    probes={}
    for row,last,first,mi,suffix,field in db.execute("""SELECT source_row_number,last_name,first_name,middle_name_or_initial,suffix,
        serial_number_normalized FROM source_records WHERE box_number=? ORDER BY source_page,source_row_number""",(BOX,)):
        probes[row]=NameProbe(tuple(_tokens(" ".join(filter(None,(last,first,mi,suffix))))),field or "",True)
    keys=list(probes)
    hits={}
    for chunk in (keys[:24],keys[24:]):
        hits.update(scan_name_leads(archive,{str(r):probes[r] for r in chunk}))
    assert {int(k):len(v) for k,v in hits.items() if v}=={GEORGE:2,VITO:2,WALLACE:1,DONALD:1,STEFAN:1,ARTHUR:1,HORACE:1}
    for r,expected in ((STEFAN,("150443","10","068",1)),(HORACE,("130544","21","048",1))):
        hit,=hits[str(r)]
        assert (hit.entry_code,hit.birth_year_code,hit.occupation_code,hit.digit_differences)==expected


def documents():
    idx,army,tech,code=official()
    docs=[dict(index_doc(idx,P,pg,lo,BOX),key=P+f"index{pg}",locator=f"Printed p. {pg}, rows {lo}–{hi}; Box 666")
          for pg,lo,hi in ((403,22,46),(404,1,3))]
    docs += [dict(docs[0],key=P+"index"),dict(army,key=P+"army",locator="Exact protected fields, shorter comparisons and bounded literal names; no private fields reproduced"),
             dict(tech,key=P+"tech",locator="Physical images 45–46: entry and civilian occupation field layouts")]
    for pg,label in ((174,"packing, filling and ordinary driver categories"),(175,"mechanics and repair workers not elsewhere classified"),(304,"student category")):
        docs.append(dict(code,key=P+f"code{pg}",stable_url=code["stable_url"]+f"#page={pg}",locator=f"Physical image {pg}: {label}"))
    for k,url,title,by,repo,date,locator,quality in (
        ("broadcasting","https://www.worldradiohistory.com/Archive-All-BC/Broadcasting-Magazine/BC-1941/1941-06-30-BC.pdf#page=18",
         "Broadcasting, June 30, 1941",None,"Broadcasting / World Radio History","1941-06-30","PDF image 18; NBC listening staff at Bellmore",C),
        ("burke","https://userpages.umbc.edu/~burke/whatossblack.pdf#page=14","What OSS Black Chamber? What Yardley? What ‘Dr.’ Friedman? Ah, Grombach? Or Donovan’s Folly","Colin Burke",
         "University of Maryland, Baltimore County faculty site",None,"PDF image 14; full name, earlier banking, NBC-era work and COI rejection",C),
        ("traussnig","https://dokumen.pub/militrischer-widerstand-von-auen-sterreicher-in-us-armee-und-kriegsgeheimdienst-im-zweiten-weltkrieg-9783205203438-9783205200864.html",
         "Militärischer Widerstand von außen","Florian Traussnig","Böhlau Verlag","2016","Printed pp. 243–244; wartime Army and OSS identity",C),
        ("berlin","https://www.berlin.de/ba-charlottenburg-wilmersdorf/ueber-den-bezirk/geschichte/stolpersteine/artikel.180031.php",
         "Biografischer Eintrag zur Familie Rundt",None,"Bezirksamt Charlottenburg-Wilmersdorf",None,"Memorial biography; independently documents the German birth cohort and 1932 move to the United States",B),
        ("lackner","https://www.vandenhoeck-ruprecht-verlage.com/media/pdf/8a/27/42/LP_978-3-205-21009-2.pdf#page=19",
         "Camp Ritchie und seine Österreicher","Robert Lackner","Böhlau Verlag",None,"PDF image 19, note 45; birth cohort and schooling",C),
        ("register","https://archive.org/details/officialarmyregi1949unit/page/n952/mode/1up",
         "Official Army Register, 1 January 1949","U.S. Department of the Army","Government Printing Office / Internet Archive","1949-01-01",
         "Volume I, digital image 953; Osborne Romeo Rumph, dates of enlisted and warrant service and wartime appointments",A),
        ("senate","https://www.govinfo.gov/content/pkg/GPO-CRECB-1949-pt1/pdf/GPO-CRECB-1949-pt1-7-1.pdf#page=76",
         "Congressional Record, 81st Congress, first session","U.S. Congress","U.S. Government Publishing Office","1949",
         "PDF image 76; Osborne Romeo Rumph, Army nomination and matching wartime grade; postwar listing",A),
        ("runkle-obit","https://archive.dartmouthalumnimagazine.com/article/1993/9/1/deaths","Deaths: Scott Frederick Runkle",
         None,"Dartmouth Alumni Magazine","1993-09","Class of 1938; Culver, Dartmouth, Sorbonne, Bradley's staff and later OSS service",B),
        ("war-directory","https://archive.dartmouthalumnimagazine.com/article/1943/8/1/dartmouth-war-directory",
         "Dartmouth War Directory",None,"Dartmouth Alumni Magazine","1943-08","Class roster; Runkle, Scott F., listed as Army captain",C),
        ("reid","https://reidhall.globalcenters.columbia.edu/content/wartime-refuge-1939-1947","Wartime Refuge (1939–1947)",
         None,"Columbia Global Centers, Reid Hall",None,"‘Liberation of Paris’; original letter and biographical discussion, including 1936–1937 studies",B),
        ("sciences","https://www.sciencespo.fr/en/about/history/","History",None,"Sciences Po",None,"1872–1945: period institutional name before reorganization",B),
        ("oss-order","https://www.archives.gov/files/research/jfk/releases/104-10165-10120.pdf#page=49",
         "Wartime order naming Major Scott F. Runkle","Office of Strategic Services","National Archives and Records Administration","1945",
         "NARA 104-10165-10120, PDF image 49; name and wartime grade only",A),
        ("yale-obit","https://economics.yale.edu/news/010323/richard-ruggles-noted-economic-statistician-dies",
         "Richard Ruggles, Noted Economic Statistician, Dies",None,"Yale Department of Economics","2001-03-23",
         "Biographical paragraphs; degrees in 1939, 1941, 1942 and subsequent move into OSS",B),
        ("yale-guide","https://ead-pdfs.library.yale.edu/3570.pdf#page=4","Guide to the Richard Ruggles Papers",None,
         "Yale University Library",None,"PDF image 4; Biographical / Historical",B),
        ("mel-paper","https://www.jstor.org/stable/125198","The Eastward Course of Soviet Industry and the War",
         "Mose L. Harvey and Melville J. Ruggles","The Russian Review / JSTOR","1942-04",
         "Volume 1, no. 2, pp. 10–26; credited authors; no employer in the issue contents",C),
        ("mel-memorial","https://www.interment.net/united-states/virginia/arlington-county/arlington-national-cemetery/records.php?page=3277",
         "Arlington National Cemetery transcription",None,"Interment.net",None,"Melville J. Ruggles; name and Navy lieutenant rank", "D_correlative_or_secondary"),
    ):
        docs.append(source(P+k,url,title,by,repo,date,locator,quality))
    previous=ROOT/"research/evidence-page403-ruble-ruf-review_batch-826_2026-10-15.json"
    prior=json.loads(previous.read_text())
    ruest=next(c for c in prior["claims"] if c["key"]=="identity-gilbert-ruest-b826")
    cia=next(s for s in prior["sources"] if s["key"] in {x["source_key"] for x in ruest["sources"]} and "cia.gov" in s["stable_url"])
    docs.append(dict(cia,key=P+"ruest-cia"))
    return docs


def roles(r):
    if r in CARDS:
        raw,occ,_,_,pg,label=CARDS[r]
        date=historical_entry_date(raw)
        basis=EARLY if r==DONALD else OPEN
        return [
            result("army","U.S. Army","Army entry; first unit unknown","military_assignment","high",A,"Exact-match Army intake date",basis,
                f"The exact unshared field and agreeing name date Army intake to {date}.",
                "The card is not an OSS transfer order and does not identify the first unit.",("army","tech"),start=date),
            result(None,None,label,"student" if r==GEORGE else "unknown","medium",A,"Civilian category recorded at intake",basis,
                f"The Army intake records civilian category {occ}: {label}.",
                "This is an intake category, not a named workplace, school or documented exact civilian job.",("army",f"code{pg}")),
        ]
    if r==STEFAN:
        return [
            result("nbc","NBC","Member of the NBC listening staff","employment","high",C,"Documented June 30, 1941; hire and departure dates unknown",EARLY,
                "The June 1941 trade notice identifies Stefan Rundt on NBC’s listening staff at Bellmore, Long Island.",
                "The notice establishes earlier NBC work, not the last civilian employer or the immediate route into OSS. Consideration for COI work was not an appointment.",
                ("broadcasting","burke"),("traussnig","berlin"),field="named",location=("Bellmore","New York","United States")),
            result(None,None,"International banking","employment","medium",C,"Earlier than the reported work in American news; employers and dates unspecified",EARLY,
                "Burke’s study reports work in international banking before Rundt became an American newsman.",
                "The study does not name a bank, place or exact title. Do not infer a specific firm.",("burke",),("berlin",),field="unnamed"),
        ]
    if r==RUMPH:
        return [
            result("army","U.S. Army","Enlisted personnel; unit not established","military_assignment","high",A,"Enlisted service August 1935 to May 1942",EARLY,
                "The Army Register records enlisted service from August 15, 1935, through May 14, 1942.",
                "The register gives the service interval but not an appropriate pre-OSS unit or civilian employer.",("register",),("senate",),start="1935-08-15",end="1942-05-14"),
            result("army","U.S. Army","Warrant officer; unit not established","military_assignment","high",A,"May–September 1942",OPEN,
                "The Army Register records warrant service from May 15 to September 18, 1942.",
                "The appointment is dated; because OSS start is not, the role is not labeled the immediate predecessor.",
                ("register",),("senate",),start="1942-05-15",end="1942-09-18"),
        ]
    if r==SCOTT:
        return [
            result("culver","Culver Military Academy","Pupil","student","high",B,"Before Dartmouth; dates and diploma not given",EARLY,
                "The Dartmouth memorial reports that Runkle entered Dartmouth from Culver Military Academy.",
                "The institution is not a civilian employer and attendance does not establish a military assignment.",("runkle-obit",)),
            result("dartmouth","Dartmouth College","French student","student","high",B,"Class of 1938 memorial; enrolled during 1936–1937 study in Paris",EARLY,
                "The alumni memorial identifies a French major at Dartmouth; Columbia also describes Runkle as a Dartmouth student.",
                "No Dartmouth employment or date of first enrollment is inferred.",("runkle-obit","reid"),location=("Hanover","New Hampshire","United States")),
            result("elsp","Sciences Po","Student","student","high",B,"1936–1937",EARLY,
                "Columbia's Reid Hall account dates Runkle’s studies at Sciences Po to 1936–1937 while he was a Dartmouth student.",
                "The period name differs from the postwar institutions. This is kept separate from the Sorbonne study noted by Dartmouth.",
                ("reid",),("sciences",),start="1936",end="1937",location=("Paris",None,"France")),
        ]
    return []


def identity_claim(key,pid,pg,r,match,status,grade,refs,*,kind="identity",quality=A):
    return dict(key=key,person_id=pid,claim_type=kind,claim_text=match,
        evidence_paraphrase=match,identity_match_assessment=ROWS[r][6],match_notes=ROWS[r][7],
        temporal_assessment="No employer or exact OSS entry date inferred from this identity assessment.",
        source_quality=quality,claim_confidence=grade,publication_status=status,
        sources=[dict(source_key=P+f"index{pg}",locator_override=f"Printed p. {pg}, row {r}")]+[dict(source_key=P+s) for s in refs])


def build(db,path,started,completed):
    assert datetime.fromisoformat(started)<=datetime.fromisoformat(completed)
    verify(db,path)
    known={"army":ARMY_ID,"nbc":"f8b54577-fc09-5c6a-9b36-d68aee691c07",
           "culver":"ad9157ec-8054-55cd-a423-0db7c07efd1c","dartmouth":"876621b2-b018-55a7-800e-242fe98b2deb"}
    # A source correction must not repoint a historical organization link or
    # make its existing public route disappear. Alias consolidation is separate.
    for key,affiliation in (("ruggles-harvard","richard-ruggles-harvard-b827"),("runkle-army","scott-runkle-army-b827")):
        known[key],=db.execute("SELECT organization_id FROM affiliations WHERE affiliation_id=?",
                               (_stable_id("affiliation",affiliation),)).fetchone()
    orgs=[existing_org(db,P+k,v) for k,v in known.items()]
    orgs.append(dict(key=P+"elsp",canonical_name="École libre des sciences politiques (Sciences Po)",
        historical_name="École libre des sciences politiques",aliases=["Sciences Po","ELSP"],organization_type="school",
        sector="academia_and_research",city="Paris",country="France",active_dates="1872–1945",
        normalization_notes="Use the institutional name current in 1936–1937; successor institutions were established in 1945."))
    docs=documents()
    ids={}
    variants={RUMPH:["Osborne Romeo Rumph"],STEFAN:["Stefan Jean Rundt"],RICHARD:["Richard Francis Ruggles"],SCOTT:["Scott Frederick Runkle"]}
    rejected=set(DISAGREEMENTS)|{GEORGE,VITO,WALLACE,RUMPH,RICHARD}
    b=None
    for pg in (403,404):
        cases={r:(name,BOX,old,n,i,status,variants.get(r),match,"Box 666: "+follow,("army",*refs),roles(r))
            for r,(name,_,old,n,i,status,match,follow,refs) in ROWS.items() if (r>=22)==(pg==403)}
        # The common assembler supplies a generic index key; use the correct page for each review.
        page_docs=[dict(docs[1 if pg==404 else 0],key=P+"index")]+[d for d in docs if d["key"]!=P+"index"]
        got=assemble(db,started,completed,page_docs,orgs,cases,prefix=P,reviewer=REVIEWER,page=pg,access_date=DATE)
        for a in got["research_attempts"]:
            r=int(a["key"].rsplit("-",1)[1]); ids[r]=a["person_id"]
            a.update(key=f"{P}attempt-{pg}-{r}",query_variant_type="box666_documentary_review",
                query_text=f"{cases[r][0]}: exact field, bounded nominal Army check, earlier work and chronological cues; "+"; ".join(cases[r][9]),
                candidate_sources_rejected=int(r in rejected),rejection_reasons=ROWS[r][6])
        if b is None:
            b=got
        else:
            for field in ("research_attempts","person_updates","affiliations","claims"):
                b[field].extend(got[field])
    revise(db,b,"richard-ruggles-harvard-b827","immediate-richard-ruggles-harvard-b827","ruggles-harvard",RICHARD_ID,
        "Ruggles completed his Harvard economics education with a doctorate in 1942 and then joined OSS.",
        "Yale records a 1939 bachelor’s and 1941 master’s. Its 1946 Harvard instructorship is postwar and does not establish an earlier paid role.",
        ("yale-obit","yale-guide"),prefix=P,role_title="Economics student; BA, MA and PhD",
        end_date="1942",date_precision="BA 1939; MA 1941; PhD 1942, before OSS")
    revise(db,b,"scott-runkle-army-b827","immediate-scott-runkle-army-b827","runkle-army",SCOTT_ID,
        "Dartmouth identifies Runkle on General Omar Bradley’s Army staff before his later OSS work.",
        "The contemporary directory and Columbia account date Army service in 1943 and 1944; an OSS order names him in 1945. The exact handoff is not documented.",
        ("runkle-obit","war-directory"),("reid","oss-order"),prefix=P,role_title="Army officer on General Omar Bradley’s staff",
        end_date=None,date_precision="Army documented 1943–1944; in OSS by 1945; transfer date unverified")
    for r,key,refs in (
        (FERD,"conflict-ferdinand-ruff-b827",("army",)),
        (RUHAT,"conflict-john-ruhat-b827",("army",)),
        (STEFAN,"conflict-stefan-rundt-b827",("army","berlin","traussnig")),
        (HORACE,"conflict-horace-rupert-b828",("army",)),
    ):
        b["claims"].append(identity_claim(key,ids[r],403 if r>=22 else 404,r,ROWS[r][6],"conflicting","conflicting",refs))
    for r in (27,WALLACE,STEFAN,HORACE):
        b["claims"].append(identity_claim(P+f"unaccepted-army-{r}",ids[r],403 if r>=22 else 404,r,ROWS[r][6],"withheld_low_confidence","low",("army",)))
    for r,refs,q in ((RUMPH,("register","senate"),A),(STEFAN,("broadcasting","burke","berlin","traussnig","lackner"),C)):
        b["claims"].append(identity_claim(P+f"identity-{r}",ids[r],403,r,ROWS[r][6],"published","high",refs,quality=q))
    paper=identity_claim("occupation-melville-ruggles-b827",ids[MEL],403,MEL,
        "An April 1942 article credits Melville J. Ruggles as coauthor of research on Soviet industry.",
        "publish_qualified","medium",("mel-paper","mel-memorial"),kind="occupation",quality=C)
    paper["temporal_assessment"]="The byline dates this publishing activity to April 1942 and establishes no salaried role."
    paper["sources"][-1]["support_type"]="context_only"
    b["claims"].append(paper)
    for u in b["person_updates"]:
        if u["person_id"] in {ids[r] for r in (FERD,RUHAT,STEFAN,HORACE)}:
            u.update(archival_review_priority="critical")
    return b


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
