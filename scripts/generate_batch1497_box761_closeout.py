"""Review 25 Box 761 filings against dated archival and Army evidence."""

import argparse
from collections import Counter
from contextlib import closing
from datetime import datetime
import hashlib
import json
from pathlib import Path
import re
import sqlite3
import subprocess

from oss_research.evidence import EvidenceBundle
from oss_research.sources.army_bulk import ARMY_BULK_SHA256, _tokens, _verified_scan, historical_entry_date
from oss_research.sources.army_name_leads import NameProbe, scan_name_leads_bounded
from scripts.compare_reviewed_army_fields import plan
from scripts.generate_batch1061_bundle import sources as official
from scripts.generate_batch1064_opening_bundle import A, B, ROOT, source
from scripts.generate_batch1138_page228_army import C
from scripts.generate_batch1163_page253_documentary import result
from scripts.generate_batch1166_page256_documentary import assemble
from scripts.generate_batch1276_box527_recheck import ARCHIVE, existing_org
from scripts.generate_batch1388_box652_closeout import EARLY, ENTRY, OPEN, RES
from scripts.generate_batch1433_box697_closeout import H, ID, OCC, U, load_old
from scripts.generate_batch1464_box728_closeout import prior_item

BOX, DATE, P = 761, "2026-12-07", "b1497-box761-"
OUT = ROOT / f"research/evidence-box761-closeout_batch-1497_{DATE}.json"
OLD = (
    "evidence-page457-james-a-sweatte-to-frank-l-sweetser-review_batch-934_2026-10-27.json",
    "evidence-page458-paul-m-sweezy-to-ardeth-g-swoyer-review_batch-935_2026-10-27.json",
)
VER, DOC, CF, CON, AMB, PROB = ("verified_employer_found","documented_prewar_employer_found",
    "conflicting_sources","conflicting","ambiguous","probable")
ROSTER_URL = "https://www.usairborne.be/Roster/ROSTER-501stPIR.pdf"
ROSTER_SHA = "beda59963d35c60b3bdf9f1b7e3731fcb1a6fd6bc03d7bf90d865df99d337bc3"
JOY = ("A biographical notice and the Yale finding aid support the same-name Mount Holyoke graduate. "
       "Neither identifies the unnumbered OSS appointment or whether the 1944 degree was before it.")
SWEET = ("Rauch's archival footnote names the Dr Paul R Sweet folder in this box. The contemporary "
         "press and scholarly interview support Bates teaching but do not give its terminal date. "
         "The other two Sweet filings are not linked to the historian by this evidence.")
WRA = ("The July 21, 1943 War Relocation Authority report list credits Frank L Sweetser. "
       "Densho describes him as assistant director and says he left for the Navy; Dartmouth's December "
       "1943 list names him in Naval Reserve. Dartmouth's August 1942 list separately gives a Coordinator "
       "of Information affiliation. The August 1943 repetition cannot date continuing service there.")
SWEEZY = ("The first filing's exact Army card and the interview document Army entry after Harvard and "
          "before OSS. The Harvard President's records and the 1940 Crimson call him instructor. "
          "His later recollection uses assistant professor; a promotion date has not been independently found.")
SWENSEN = ("The name on the protected-field Army card disagrees with the OSS index. There is also a "
           "literal lead, but neither can establish the identity or the occupational category for John W Swensen.")
SWETISH = ("A separately compiled unit roster agrees on exact initialized name and the original protected "
           "index field. The padded Army comparison agrees on name and dates Army entry February 10, 1940. "
           "The roster does not date an OSS transfer or place the listed unit assignment before OSS.")
JUDITH = ("A 1947 World Bank staff bulletin names Judith Swerdloff and reports prior National Planning "
          "Association work, but does not say whether it predated OSS. A genealogy-derived school stenography "
          "lead is not supported by an inspected original record. Neither fixes the identity of this unnumbered filing.")
SWIFT = ("Swift's first-person institutional account dates OSS entry to November 1944. A family memorial "
         "reports brief Swift and Co. work followed by Navy service. No corporate file, job title, work date, or "
         "independent record of the company relationship was located. The report remains qualified.")

# Row numbers are nonoverlapping across the two pages in this box.
# Page, name, prior identity/status, new identity/status, research outcome, next record.
ROWS = {
 36:(457,"Arabella Sweet",U,ARCHIVE,U,ARCHIVE,"No corroborated pre-OSS work or student affiliation for this unnumbered filing.","Compare signed spelling, work statement and appointment."),
 37:(457,"Arthur P Sweet",H,OCC,H,OCC,"Army entry is April 8, 1943. Retail managers is a broad category, not a store or work end date.","Seek a named retail employer and last work date."),
 38:(457,"Earl P Sweet",H,OCC,H,OCC,"Army entry is May 3, 1943. The nonprocess-manufacturing category does not identify an establishment.","Seek the signed employer and prior work dates."),
 39:(457,"Florence H Sweet",U,ARCHIVE,U,ARCHIVE,"No independently matched early employment or status.","Find a dated work or enrollment record and complete signed name."),
 40:(457,"Joyeuse Sweet",PROB,ARCHIVE,PROB,ARCHIVE,JOY,"Obtain college register and dated OSS appointment; do not infer a job or the pre-OSS sequence from graduation."),
 41:(457,"Paul Sweet",U,ARCHIVE,U,ARCHIVE,"This uninitialized filing is not established as either initialized Paul R Sweet.","Compare signature, branch and dated personnel actions."),
 42:(457,"Paul R Sweet",H,VER,H,DOC,SWEET,"Obtain a Bates contract or staff register and the first government assignment date."),
 43:(457,"Paul R Sweet",U,ARCHIVE,AMB,ID,"The archival citation selects the nearby Dr filing; no bridge supports the unqualified row.","Keep files independent pending comparison of signed names and chronology."),
 44:(457,"Walden E Sweet",U,ARCHIVE,U,ARCHIVE,"No independently corroborated earlier role or employer.","Check signed name and personnel form for employer."),
 45:(457,"Adelaide V Sweetser",U,ARCHIVE,U,ARCHIVE,"No corroborated workplace and no inferred connection to the adjacent Sweetser filing.","Verify signed middle name and initial work declaration."),
 46:(457,"Frank L Sweetser",H,VER,H,VER,WRA,"Find the original COI appointment, first OSS action, signed WRA start/end dates and Navy orders."),
  1:(458,"Paul M Sweezy",H,VER,H,VER,SWEEZY,"Check Harvard term records and initial OSS transfer date; do not copy this biography to row 2."),
  2:(458,"Paul M Sweezy",AMB,ARCHIVE,AMB,ID,"The distinct padded lead misses. The first filing's Army and Harvard evidence is not attributed to this one.","Compare original dated personnel actions and signatures; do not merge by name."),
  3:(458,"William H Sweezy",U,ARCHIVE,U,ID,"The exact protected-field card is absent and no literal name probe linked the filing.","Verify original field type and a second identity marker."),
  4:(458,"Thomas T Sweigart",H,OCC,H,OCC,"The exact 1943 Army card gives students without a school or departure date.","Check enrollment and prior work on the signed form."),
  5:(458,"Mildred M Sweiven",U,ARCHIVE,U,ARCHIVE,"No corroborated employer or institution for this initialized name.","Check exact spelling, signed prior-work declaration and dated appointment."),
  6:(458,"James J Swensen",U,ARCHIVE,U,ARCHIVE,"No accepted independent identity or workplace; neither adjacent spelling supplies one.","Review the original personnel form for dated work and branch."),
  7:(458,"John W Swensen",H,OCC,CON,CF,SWENSEN,"Compare original protected field and signed names; exclude the routemen category pending resolution."),
  8:(458,"Sigurd M Swenson",H,OCC,H,OCC,"The exact wartime reserve card records students; it is not evidence of when school or active service ended or began.","Find graduate or enrollment record and activation orders."),
  9:(458,"Judith Swerdloff",U,ARCHIVE,U,ID,JUDITH,"Seek a signed OSS appointment, original civilian work form and the census image; do not link Bernard Swedloff by spelling."),
 10:(458,"John W Swetish",U,ARCHIVE,H,ARCHIVE,SWETISH,"Find the initial Army unit, original OSS transfer orders and any civilian work statement."),
 11:(458,"Andrew L Swider",H,OCC,H,OCC,"The exact card dates Army entry in February 1943. Radio/phonograph manufacturing is a broad occupational category, not an employer.","Find a named establishment and document the period of work."),
 12:(458,"Gertrude T Swidler",U,ARCHIVE,U,ARCHIVE,"No independent pre-OSS identity marker or employer; relatives' biographies are not evidence.","Verify full signed name, prior work and appointment."),
 13:(458,"Henry R Swierat",H,OCC,H,OCC,"The exact Army card dates accession in November 1943 and names a broad manufacturing category.","Find a named firm without inferring it from the category."),
 14:(458,"Carleton B Swift",H,DOC,H,DOC,SWIFT,"Seek an employment document and Navy accession orders; check whether there was an intervening civilian job."),
}
PIN = {
 37:("name_agrees","1943-04-08","072",ENTRY),
 38:("name_agrees","1943-05-03","963",ENTRY),
  1:("name_agrees","1942-12-16","011",ENTRY),
  4:("name_agrees","1943-03-01","992",ENTRY),
  7:("name_conflict","1942-06-12","935",ENTRY),
  8:("name_agrees","1942-10-12","992",RES),
 10:("name_agrees","1940-02-10","220",ENTRY),
 11:("name_agrees","1943-02-13","699",ENTRY),
 13:("name_agrees","1943-11-17","513",ENTRY),
}
PAD, MISS = {2,10}, {2,3}
HITS = {37:1,38:1,42:4,43:4,1:1,2:1,4:1,7:1,8:1,10:1,11:1,13:1}
OCCS = {
 37:("arthur-p-sweet-row37",934),38:("earl-p-sweet-row38",934),
  1:("paul-m-sweezy-row1",935),4:("thomas-t-sweigart-row4",935),
  8:("sigurd-m-swenson-row8",935),11:("andrew-l-swider-row11",935),13:("henry-r-swierat-row13",935),
}


def verify(db, archive, roster):
    rows = db.execute("""
        SELECT s.source_page,s.source_row_number,s.display_name,coalesce(s.rank_raw,''),coalesce(s.notes_raw,''),
               s.archive_location,p.identity_status,s.source_record_id,p.person_id,s.last_name,s.first_name,
               s.middle_name_or_initial,s.suffix,coalesce(s.serial_number_normalized,'')
        FROM source_records s JOIN person_source_links USING(source_record_id)
        JOIN person_entities p USING(person_id) WHERE s.box_number=? ORDER BY 1,2
    """,(BOX,)).fetchall()
    if len({x[8] for x in rows}) != 25 or [x[:7] for x in rows] != [
        (v[0],r,v[1],"Dr" if r==42 else "","","230/86/41/06",v[2]) for r,v in ROWS.items()
    ]:
        raise ValueError("Box 761 index, distinct entity links or prior identity state changed.")
    pos = {x[7:9]:x[1] for x in rows}
    plans, scoped = {},{}
    for pg in (457,458):
        prepared, info = plan(db,pg,pg,True)
        scoped.update({pos[k]:v for k,v in info.items() if k in pos})
        for k,values in prepared.items():
            for v in values:
                if (v.source_record_id,v.person_id) in pos:
                    plans.setdefault(k,[]).append(v)
    if set(scoped) != set(PIN)|MISS or any(
        v["shared_identifier"] or (v["comparison_basis"]=="seven_digit_zero_padded_lead")!=(r in PAD)
        for r,v in scoped.items()
    ):
        raise ValueError("Box 761 protected comparison plan changed.")
    cards = _verified_scan(archive,plans,ARMY_BULK_SHA256)[0]
    actual = Counter((pos[c.source_record_id,c.person_id],c.alignment,historical_entry_date(c.entry_date_code),
                      c.occupation_code,c.card_layout) for c in cards)
    if actual != Counter((r,*v) for r,v in PIN.items()):
        raise ValueError("Box 761 pinned Army comparisons changed.")
    literal = {}
    for off in range(0,len(rows),24):
        literal.update(scan_name_leads_bounded(archive,{
            x[1]:NameProbe(tuple(_tokens(" ".join(filter(None,x[9:13])))),x[13],True) for x in rows[off:off+24]
        }))
    if any(v.saturated for v in literal.values()) or {r:len(v.leads) for r,v in literal.items() if v.leads} != HITS:
        raise ValueError("Box 761 literal lead counts changed.")
    with roster.open("rb") as fd:
        if hashlib.file_digest(fd,"sha256").hexdigest() != ROSTER_SHA:
            raise ValueError("The independently reviewed roster copy changed.")
    data = subprocess.run(["pdftotext","-f","95","-l","95","-layout",str(roster),"-"],
                          capture_output=True,check=True,text=True).stdout
    printed, = (x[13] for x in rows if x[:2] == (458,10))
    names = [line for line in data.splitlines() if re.search(r"\bSwetish\s+John\s+W\b",line,re.I)]
    if len(names) != 1 or names[0].split()[0] != printed or len(printed) != 7:
        raise ValueError("Swetish roster no longer agrees with the original protected field.")


def build(db,army_archive,roster,started,completed):
    if datetime.fromisoformat(completed)<datetime.fromisoformat(started):
        raise ValueError("Review completion precedes start.")
    verify(db,army_archive,roster)
    old = [load_old(f) for f in OLD]
    idx,army,tech,codes = official()
    docs = [
        dict(idx,key=P+"index",stable_url=idx["stable_url"]+"#page=457",
             archival_identifier="RG 226, Entry A1-224, Box 761",
             locator="Printed p. 457 rows 36–46 and p. 458 rows 1–14; visually checked."),
        dict(idx,key=P+"index-p458",stable_url=idx["stable_url"]+"#page=458",
             archival_identifier="RG 226, Entry A1-224, Box 761",
             locator="Printed p. 458 rows 1–14; visually checked."),
        dict(army,key=P+"army",locator="Box 761 protected-field and bounded literal comparisons."),
        dict(tech,key=P+"tech",locator="PDF images 44–46; month-day-year and reserve accession fields."),
        dict(codes,key=P+"codes",locator="Army civilian occupation code definitions; no employer or end date field."),
    ]
    prior_keys = {
      "yale":"yale-lennig-sweet-papers-b934","joy":"joyeuse-sweet-obituary-b934",
      "rauch":"rauch-paul-sweet-b934","sweet-interview":"historian-paul-sweet-b934",
      "sweet-press":"militant-paul-sweet-b934","densho":"densho-frank-sweetser-b934",
      "dartmouth-dec":"dartmouth-war-directory-b934","sweezy-interview":"sweezy-interview-b935",
      "crimson":"harvard-crimson-sweezy-b935","swift-first-person":"cia-swift-review-b935",
      "swift-memorial":"swift-memorial-b935",
    }
    for key,original in prior_keys.items():
        docs.append(dict(prior_item(old,"sources",original),key=P+key))

    def add(k,url,title,creator,publisher,day,locator,quality):
        docs.append(source(P+k,url,title,creator,publisher,day,locator,quality))

    add("dartmouth-1942","https://archive.dartmouthalumnimagazine.com/article/1942/8/1/washington-war-work",
        "Washington War Work",None,"Dartmouth Alumni Magazine","1942-08",
        "Class of 1934 entries; psychological division of the Office of Coordinator of Information.",B)
    add("dartmouth-1943","https://archive.dartmouthalumnimagazine.com/article/1943/8/1/washington",
        "Washington",None,"Dartmouth Alumni Magazine","1943-08",
        "Class of 1934 entries; repeats older Office Coord Infor label.",B)
    add("coi-history","https://www.archives.gov/research/military/ww2/oss/timeline",
        "OSS timeline","National Archives and Records Administration","National Archives and Records Administration",
        None,"July 1941 and June 1942 entries; creation of COI and establishment of OSS.",A)
    add("wra-report-list","https://digicoll.lib.berkeley.edu/record/181825/files/cubanc_35_2_01227765ta.pdf#page=3",
        "War Relocation Authority Community Analysis report list","War Relocation Authority",
        "Bancroft Library, University of California, Berkeley",None,
        "PDF image 3, printed p. 3; entry 6, Sweetser's July 21, 1943 report.",A)
    add("cornell-wra","https://archives.library.cornell.edu/repositories/2/resources/1298",
        "Guide to the Japanese American relocation centers records, 1935–1953",
        "Cornell University Library","Cornell University Library",None,
        "Collection 3830; Poston records, July–August 1943 correspondence with Sweetser, CAS in Washington.",B)
    add("harvard-appointment","https://www.irwincollier.com/harvard-renewal-of-faculty-instructorship-case-of-paul-sweezy-1940/",
        "Harvard economics faculty correspondence on Paul Sweezy's reappointment",
        "Harvard University, President's Office and Economics Department",
        "Harvard University Archives; transcribed by Irwin Collier","1940",
        "Records of President James B. Conant, Box 154, Economics 1939–1940; faculty instructorship letters.",A)
    add("roster",ROSTER_URL+"#page=95","501st PIR Roster","Dominique Potier and Xavier Van Daele",
        "USAirborne.be",None,"PDF image 95, Swetish entry; compiled roster, not an accession or OSS order.",C)
    add("world-bank","https://documents1.worldbank.org/curated/en/738571468914474006/pdf/621190NEWS0Ban00BOX309620B009-19-47.pdf#page=2",
        "World Bank staff bulletin, September 19, 1947","International Bank for Reconstruction and Development",
        "World Bank Documents and Reports","1947-09-19","PDF image 2, new staff listings and prior affiliations.",A)

    orgs = [prior_item(old,"organizations",k) for k in (
        "bates-college-b934","wra-b934","mount-holyoke-existing-b934","columbia-existing-b934",
        "harvard-existing-b935","army-existing-b935","navy-existing-b935","swift-company-b935")]
    orgs.extend(dict(x,key=P+y) for x,y in ((orgs[5],"army-org"),(orgs[6],"navy-org")))
    orgs.append(existing_org(db,P+"coi","7717ee63-f94b-59b6-a06e-5b0f44350338"))
    refs = {
        40:("yale","joy"),42:("rauch","sweet-interview","sweet-press"),43:("rauch",),
        46:("densho","dartmouth-1942","dartmouth-1943","dartmouth-dec","wra-report-list","cornell-wra","coi-history"),
         1:("harvard-appointment","crimson","sweezy-interview"),2:("index-p458","tech"),
         7:("index-p458","tech","codes"),9:("world-bank",),10:("index-p458","roster","tech"),
        14:("swift-first-person","swift-memorial"),
    }
    by_page = {457:{},458:{}}
    for r,(pg,name,_,before,identity,status,note,follow) in ROWS.items():
        roles = []
        if r in set(OCCS)-{1} or r==10:
            _,day,_,layout = PIN[r]
            reserve = layout==RES
            roles.append(result("army-org","U.S. Army","Reserve accession; activation unknown" if reserve
                       else "Army accession; first posting unknown","military_assignment","high" if r==10 else "medium",
                       A,"Army date only; first posting or OSS transfer not established",EARLY if r==10 else OPEN,
                       f"The Army {'reserve' if reserve else 'accession'} card records {day}.",
                       note,("army","tech"),("roster",) if r==10 else (),start=day))
        if r==46:
            roles.extend([
                result("coi","Office Coord of Infor","Psychological Division, reported","government_assignment","medium",B,
                       "August 1942 publication; exact appointment and departure dates unknown",OPEN,
                       "The August 1942 Dartmouth alumni directory lists Frank L Sweetser in the Coordinator of Information's Psychological Division.",
                       "The later directory repeats the older label. This is not proof of the date or fact of a transfer to OSS.",
                       ("dartmouth-1942",),("dartmouth-1943","coi-history")),
                result("navy-org","Naval Reserve","Lieutenant, junior grade, listed","military_assignment","medium",B,
                       "Listed December 1943; entry date and sequence relative to OSS unknown",OPEN,
                       "The December 1943 Dartmouth war directory lists Sweetser as a Naval Reserve lieutenant, junior grade.",
                       "The directory dates the listing, not his accession or wartime transfer.",
                       ("dartmouth-dec",),("densho","wra-report-list")),
            ])
        by_page[pg][r] = (name,BOX,before,2 if r in {1,2} else 1,identity,status,None,note,
                          "Box 761: "+follow,("army",*refs.get(r,()),*(("tech","codes") if r in OCCS else ())),roles)
    b = assemble(db,started,completed,docs,orgs,by_page[457],prefix=P,page=457,access_date=DATE,
                 reviewer="Before OSS: Box 761 Army, institutional and wartime chronology review")
    second = assemble(db,started,completed,docs,orgs,by_page[458],prefix=P,page=458,access_date=DATE,
                      reviewer=b["reviewer"])
    for field in ("affiliations","claims","person_updates","research_attempts"):
        b[field].extend(second[field])

    def amend(table,key,**values):
        b[table].append(dict(prior_item(old,table,key),**values))

    def cite(*support,context=()):
        return [dict(source_key=P+k) for k in support]+[dict(source_key=P+k,support_type="context_only") for k in context]

    for r,(stem,batch) in OCCS.items():
        name,note = ROWS[r][1],ROWS[r][6]
        timing = f"{PIN[r][1]} dates {'reserve accession' if r==8 else 'Army accession'}, not the end of civilian work or study."
        aff = prior_item(old,"affiliations",f"{stem}-occupation-b{batch}")
        amend("affiliations",aff["key"],end_date=None,pre_oss_temporal_basis=OPEN,
              relationship_type="student" if r in {4,8} else "unknown",employer_name_status=None,
              date_precision=timing,research_notes=timing)
        amend("claims",f"occupation-{stem}-b{batch}",
              claim_text=f"The Army record for {name} records {aff['occupation']} as the civilian category, without naming an employer or school.",
              evidence_excerpt=None,evidence_paraphrase=note,match_notes=note,identity_match_assessment=note,
              temporal_assessment=timing,sources=cite("army","codes",context=("tech",)))
    for r,stem in ((37,"arthur-p-sweet-row37"),(38,"earl-p-sweet-row38")):
        day=PIN[r][1]
        amend("claims",f"identity-{stem}-b934",
              claim_text=f"The exact nonshared Army field for {ROWS[r][1]} supports an accession date of {day}.",
              evidence_excerpt=None,evidence_paraphrase=ROWS[r][6],temporal_assessment="Army date only; month-day-year field order.",
              identity_match_assessment=ROWS[r][6],match_notes=ROWS[r][6],sources=cite("index","army","tech"))
    amend("affiliations","john-w-swensen-row7-occupation-b935",end_date=None,
          identity_confidence=CON,pre_oss_temporal_basis=OPEN,claim_confidence=CON,
          relationship_type="unknown",employer_name_status=None,publication_status="rejected",research_notes=SWENSEN)
    amend("claims","occupation-john-w-swensen-row7-b935",
          claim_text="The earlier occupation attribution to John W Swensen is withdrawn because the name field conflicts.",
          evidence_excerpt=None,evidence_paraphrase=SWENSEN,identity_match_assessment=SWENSEN,
          match_notes=SWENSEN,temporal_assessment="No Army date or civilian category attributable to this filing.",
          claim_confidence=CON,publication_status="rejected",sources=cite("index-p458","army",context=("tech","codes")))
    amend("claims","identity-john-w-swensen-row7-b935",
          claim_text="The printed John W Swensen has a name disagreement with the Army card at the same protected field.",
          evidence_excerpt=None,evidence_paraphrase=SWENSEN,identity_match_assessment=SWENSEN,
          match_notes=SWENSEN,temporal_assessment="The conflict prevents dating this person's entry or civilian work.",
          claim_confidence=CON,publication_status="conflicting",sources=cite("index-p458","army",context=("tech",)))
    amend("affiliations","joyeuse-sweet-mount-holyoke-b934",pre_oss_temporal_basis=OPEN,research_notes=JOY)
    amend("claims","other-joyeuse-sweet-mount-holyoke-b934",
          claim_text="A probable same-name candidate is reported to have graduated from Mount Holyoke in 1944; its place in her OSS chronology is unknown.",
          evidence_excerpt=None,evidence_paraphrase=JOY,match_notes=JOY,identity_match_assessment=JOY,
          temporal_assessment="Graduation year reported; OSS identity and the sequence remain to be verified.",
          sources=cite("joy",context=("yale",)))
    amend("affiliations","paul-r-sweet-bates-b934",last_civilian_pre_service=False,pre_oss_temporal_basis=EARLY,
          date_precision="Pre-OSS teaching reported; dates and intervening employment not established.",research_notes=SWEET)
    amend("claims","last-civilian-paul-r-sweet-bates-b934",claim_type="other_pre_oss_affiliation",
          claim_text="Dr Paul R. Sweet taught German history at Bates College before his documented OSS service; the final civilian employer is not established.",
          evidence_excerpt=None,evidence_paraphrase=SWEET,match_notes=SWEET,identity_match_assessment=SWEET,
          temporal_assessment="Earlier teaching affiliation; date bounds and immediacy are not established.",
          sources=cite("sweet-interview","sweet-press",context=("rauch",)))
    amend("affiliations","frank-l-sweetser-columbia-b934")
    amend("affiliations","frank-l-sweetser-wra-b934",pre_oss_temporal_basis=OPEN,
          date_precision="WRA activity documented in July 1943; end reported in 1943; no dated initial OSS appointment.",
          research_notes=WRA)
    amend("claims","last-civilian-frank-l-sweetser-wra-b934",
          evidence_excerpt=None,evidence_paraphrase=WRA,identity_match_assessment=WRA,match_notes=WRA,
          temporal_assessment="WRA work before Navy entry is reported; the July report supports activity, not an exact end date or OSS date.",
          sources=cite("densho","wra-report-list",context=("cornell-wra","dartmouth-dec","dartmouth-1942")))
    amend("affiliations","paul-sweezy-harvard-b935",role_title="Economics instructor (documented in 1940)",
          date_precision="Instructor title documented in 1940; 1942 departure in interview; terminal faculty rank uncertain.",
          research_notes=SWEEZY)
    amend("claims","last-civilian-paul-sweezy-harvard-b935",
          evidence_excerpt=None,evidence_paraphrase=SWEEZY,identity_match_assessment=SWEEZY,match_notes=SWEEZY,
          temporal_assessment="The 1940 sources document the title then used; the interview dates leaving Harvard in 1942.",
          sources=cite("harvard-appointment","crimson","sweezy-interview",context=("army",)))
    amend("affiliations","carleton-swift-company-b935",occupation=None,pre_oss_temporal_basis="probable_immediate",
          source_quality="D_correlative_or_secondary",date_precision="Family account's undated sequence; employment dates and role unknown.",
          research_notes=SWIFT)
    amend("claims","last-civilian-carleton-swift-company-b935",
          claim_text="A family memorial reports that Carleton B. Swift Jr. worked briefly for Swift and Co. before joining the Navy; no job title or dates are established.",
          evidence_excerpt=None,evidence_paraphrase=SWIFT,identity_match_assessment=SWIFT,match_notes=SWIFT,
          temporal_assessment="Reported pre-Navy sequence; institutional account dates OSS entry, not company work.",
          source_quality="D_correlative_or_secondary",sources=cite("swift-memorial",context=("swift-first-person",)))
    pid = next(u["person_id"] for r,u in zip(ROWS,b["person_updates"],strict=True) if r==10)
    b["claims"].append(dict(key=P+"swetish-identity",person_id=pid,claim_type="identity",
        claim_text="The exact name and protected field in a compiled unit roster corroborate the John W Swetish Army identity.",
        evidence_paraphrase=SWETISH,identity_match_assessment=SWETISH,match_notes=SWETISH,
        temporal_assessment="The Army card dates the 1940 entry but not arrival at the later unit or OSS.",
        claim_confidence="high",source_quality=A,publication_status="published",sources=cite("index-p458","army","roster")))
    for r,u,a in zip(ROWS,b["person_updates"],b["research_attempts"],strict=True):
        pg,name,_,_,_,status,note,_ = ROWS[r]
        priority, = db.execute("SELECT archival_review_priority FROM person_entities WHERE person_id=?",(u["person_id"],)).fetchone()
        u["archival_review_priority"] = "high" if r in {2,7,9,10,14,40,42,43,46} else priority
        a.update(query_text=f'"{name}": Box 761 p. {pg}/{r}; official index, Army comparison, and cited case records.',
                 query_variant_type="box761_documentary_review",rejection_reasons=note,
                 candidate_sources_rejected=int(status in {ID,CF} or r in PAD))
    EvidenceBundle.model_validate(b)
    return b


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    for field in ("database","army-archive","unit-roster"):
        parser.add_argument("--"+field,type=Path,required=True)
    parser.add_argument("--started",required=True)
    parser.add_argument("--completed",required=True)
    parser.add_argument("--output",type=Path,default=OUT)
    args=parser.parse_args()
    with closing(sqlite3.connect(args.database.resolve().as_uri()+"?mode=ro&immutable=1",uri=True)) as db:
        b=build(db,args.army_archive,args.unit_roster,args.started,args.completed)
    args.output.write_text(json.dumps(b,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
