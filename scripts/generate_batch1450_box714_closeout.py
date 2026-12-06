"""Review Box 714: retain dated civilian work, source conflicts and distinct index spellings."""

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
from scripts.generate_batch1064_opening_bundle import A, B, ROOT, organization, source
from scripts.generate_batch1163_page253_documentary import result
from scripts.generate_batch1166_page256_documentary import assemble
from scripts.generate_batch1270_access_resolutions import index_doc
from scripts.generate_batch1276_box527_recheck import ARCHIVE, C, TEMPORAL, existing_org
from scripts.generate_batch1280_box541_recheck import ARMY_ID
from scripts.generate_batch1388_box652_closeout import EARLY, ENTRY, OPEN
from scripts.generate_batch1433_box697_closeout import H, ID, OCC, U, VER, load_old

BOX, DATE, PREFIX = 714, "2026-12-06", "b1450-box714-"
OUT = ROOT / f"research/evidence-box714-closeout_batch-1450_{DATE}.json"
LEE, DEURELL, RONALD, WENDEL, PERCY, SINAI = ((429,r) for r in (28,31,37,40,42,46))
LEE_ID = ("The Theatre Guild and Museum notices identify the same stage designer. Nakamura cites an OSS history "
          "listing Lee Simonson as a contracted consultant. Neither the dates of that contract nor an immediate "
          "employer or exclusive paid arrangement with either arts organization is documented here.")
SINAI_ID = ("The Yale finding aid and Michigan institutional history agree on his distinctive name and faculty career. "
            "Clemente directly connects that public health professor to the OSS Research and Analysis staff. "
            "No protected index field or individually dated transfer order is available.")
SINAI_TIMING = ("Yale and Michigan distinguish the 1924 instructor appointment from the 1932 professorship. "
                "His faculty career predates OSS and continued while he did OSS work, but the sources do not date his first "
                "OSS appointment or establish a transfer out of the university or an exclusive last civilian role.")
RONALD_ID = ("The state roster and bulk Army card agree with the indexed name and protected field. The roster "
             "identifies Troop E, 101st Cavalry, but its enlistment and separation columns do not prove the duration "
             "of that particular posting or date a transfer to OSS.")
RONALD_DATES = ("The state roster gives October 8, 1940 in the Enlist Date column. The exact bulk Army card gives "
                "January 27, 1941 as its entry event. No original order identifies whether these are separate "
                "administrative events, so neither source is used to settle the first enlistment date.")
WENDEL_ID = ("The nonshared protected field, surname and middle initial agree; the Army form has Wendell with "
             "two Ls. The card's birth year matches the obituary, which also describes Army service and legal "
             "education. DePauw corroborates the named graduate and year. Retain Wendel as the indexed spelling.")
DEURELL_ID = ("The protected field and uncommon given and family names agree, but the Army card has middle initial "
              "O where the OSS index has C. The card is dated May 1946, after formal OSS ended. Neither the "
              "conflicting initial nor the card's civilian field establishes earlier employment or service.")

ROWS = {
    (429,24):("Rose A Simons",2,U,ARCHIVE,ARCHIVE,"No independently identified earlier job is linked to the initialized filing; adjacent Serena A is separate.","Locate the signed name and prior work statement.",()),
    (429,25):("Serena A Simons",2,U,ARCHIVE,ARCHIVE,"No dated earlier affiliation was linked to this name; the Rose A filing is not corroboration.","Verify the full signed name and last workplace before appointment.",()),
    (429,26):("Erik Simonsen",2,H,ARCHIVE,TEMPORAL,"The exact Army entry supplies the hotel-clerk grouping, not a hotel, nationality or first OSS posting.","Find the named hotel and a dated first assignment.",()),
    (429,27):("Richard M Simonsen",2,U,ARCHIVE,ARCHIVE,"The initialized name was not independently tied to dated pre-OSS work. Erik Simonsen's matching card belongs to a different filing.","Locate a signed employment statement and independent wartime identifiers.",()),
    LEE:("Lee Simonson",2,H,OCC,OCC,LEE_ID,"Check Theatre Guild correspondence and contracts and the first signed OSS consulting record before assigning a last employer.",("lee-ucla","lee-nypl","moma-1933","moma-1934","guild-yale")),
    (429,29):("Collins Simpson",2,U,ARCHIVE,ID,"The nearby Collis Simpson card does not identify the unnumbered Collins filing or justify silently changing the name.","Check signatures and original records in both filings before considering linkage.",()),
    (429,30):("Collis Simpson",4,H,ARCHIVE,TEMPORAL,"The exact Army comparison supports the manufacturing foremen grouping, not a named factory. No result connects the separate Collins Simpson filing.","Find the factory and actual duties, then compare earlier orders separately.",()),
    DEURELL:("Deurell C Simpson",2,H,ARCHIVE,TEMPORAL,DEURELL_ID,"Inspect the original Army form and earlier service orders; preserve the printed C.",("dissolution",)),
    (429,32):("Elliot H Simpson",2,U,ARCHIVE,ARCHIVE,"No reliable earlier workplace was linked to the exact or variant spelling. Do not expand the initialized name from a namesake.","Obtain a signed full name and prior role.",()),
    (429,33):("Maurice W Simpson",2,H,ARCHIVE,TEMPORAL,"The exact November 1942 event records a meat-cutter grouping outside slaughtering and packing houses. It does not identify a shop.","Obtain the signed workplace and first service orders.",()),
    (429,34):("Robert C Simpson",2,U,ARCHIVE,ID,"Nineteen literal Army results do not independently identify this initialized filing. Keep Robert I separate.","Obtain two corroborating identifiers and dated work or service records.",()),
    (429,35):("Robert I Simpson",2,U,ARCHIVE,ID,"The single literal Army lead has no protected or independent record bridge. Robert C is separate.","Verify the full middle name and original branch and appointment.",()),
    (429,36):("Roger E Simpson",2,U,ARCHIVE,ARCHIVE,"No dated earlier role is securely linked to the exact initialized name.","Check full signed name and a dated work or service statement.",()),
    RONALD:("Ronald S Simpson",2,H,ARCHIVE,TEMPORAL,RONALD_ID+" "+RONALD_DATES,"Find the original enlistment, state and federal orders and a named civilian insurance firm; no continuous unit posting is inferred.",("ny-roster","chronology")),
    (429,38):("Stephen H Simpson",2,U,ARCHIVE,ID,"Preserve the printed LT CMD. A literal Army result does not establish identity, naval branch or earlier work for the person in this filing.","Seek a signed commissioning or personnel record and corroborating identifiers.",()),
    (429,39):("Vivian V Simpson",2,U,ARCHIVE,ID,"Maryland's account of the same-name lawyer does not connect her career to Box 714. The printed folder se note is incomplete and has no stated destination.","Ask the archive to interpret the clipped note and compare the signed identity and early work history.",("vivian",)),
    WENDEL:("Wendel K. Simpson",2,H,ARCHIVE,TEMPORAL,WENDEL_ID,"Identify any actual prewar law workplace and first Army and OSS duties; do not import the postwar insurance association role.",("wendell-obit","depauw")),
    (429,41):("Albert T Sims",2,U,ARCHIVE,ID,"One literal Army result lacks an independent identifier bridge and does not establish earlier work.","Confirm the complete signed name and original civil or military affiliation.",()),
    PERCY:("Percy E Sims",2,H,ARCHIVE,TEMPORAL,"The exact Army record dates January 1946, after the dissolution of formal OSS. It identifies the person but supplies neither pre-OSS work nor the first wartime posting.","Locate the wartime orders and previous work history.",("dissolution",)),
    (429,43):("Ralph Y Sims",2,U,ARCHIVE,ARCHIVE,"No corroborated prior workplace was identified for the printed initialized name.","Recover the full signed identity and wartime appointment.",()),
    (429,44):("William P Sims",2,H,ARCHIVE,TEMPORAL,"The exact July 1940 entry predates COI and formal OSS. The beverage-production grouping does not distinguish a beverage or name a manufacturer.","Find a dated employer or plant record and initial posting.",("chronology",)),
    (429,45):("Marie L Sinaguglia",2,U,ARCHIVE,ID,"The Rochester directory's same-name secretary does not identify the OSS filing or explicitly name an employer.","Check the signed workplace and full name before using the directory occupation.",("marie",)),
    SINAI:("Nathan Sinai",2,H,VER,VER,SINAI_ID+" "+SINAI_TIMING,"Check the original Stockton annual report and Michigan appointment and leave records; locate the first OSS appointment before defining the immediate predecessor.",("sinai-yale","sinai-stockton","sinai-michigan","sinai-clemente","sinai-um")),
    (430,1):("William A Sincek",1,H,ARCHIVE,TEMPORAL,"The exact April 1943 Army card supplies a student grouping, not a school, employment or OSS transfer date.","Find a signed enrollment or work record and first duty orders.",()),
    (430,2):("Howard A Sinclair",1,H,ARCHIVE,TEMPORAL,"The exact April 1941 event predates COI and formal OSS and lists a general farm labor grouping. No farm or owner is named.","Locate the signed work history, actual farm and first posting.",("chronology",)),
    (430,3):("Marjorie P Sinclair",1,U,ARCHIVE,ARCHIVE,"No dated employer is corroborated for this initialized name. Literary namesakes do not supply an identity bridge.","Retrieve the full signed name, job and first appointment.",()),
    (430,4):("Thomas L Sinclair",1,U,ARCHIVE,ID,"A literal Army name hit does not corroborate the unnumbered filing or earlier workplace.","Find at least two independent matching identifiers and a dated work statement.",()),
}

CARDS = {
    (429,26):("131042","107",171,"Hotel clerks, not elsewhere classified","unknown"),
    (429,30):("100443","591",175,"Manufacturing foremen","unknown"),
    (429,33):("021142","558",174,"Meatcutters, except in slaughtering and packing houses","unknown"),
    RONALD:("270141","157",171,"Insurance salesmen","unknown"),
    PERCY:("130146","499",None,None,None),
    (429,44):("290740","403",173,"Beverage production occupations","unknown"),
    (430,1):("070443","992",304,"Student category; school not identified","student"),
    (430,2):("010441","316",172,"Farm hands, general farms","unknown"),
}
DIFFERENCES = {DEURELL:("middle_disagreement","010546","060",ENTRY),
               WENDEL:("name_conflict","240243","022",ENTRY)}
LITERALS = {(429,26):1,(429,30):1,(429,33):1,(429,34):19,(429,35):1,RONALD:1,(429,38):1,
            (429,41):1,PERCY:1,(429,44):2,(430,1):1,(430,2):1,(430,4):1}
VARIANTS = ["Simpson, Wendel K.","Wendell K. Simpson","Wendell Kohl Simpson"]


def verify(db, archive):
    rows = db.execute("""SELECT source_page,source_row_number,display_name,coalesce(rank_raw,''),coalesce(notes_raw,''),
        archive_location,last_name,first_name,middle_name_or_initial,suffix,coalesce(serial_number_normalized,'')
        FROM source_records WHERE box_number=? ORDER BY 1,2""",(BOX,)).fetchall()
    assert [tuple(row)[:6] for row in rows]==[
        (pg,r,d[0],{(429,38):"LT CMD",WENDEL:"T/5"}.get((pg,r),""),
         "folder se" if (pg,r)==(429,39) else "","230/86/40/06") for (pg,r),d in ROWS.items()]
    ids,diag = plan(db,429,430,True)
    selected = {k:(v["page"],v["row"]) for k,v in diag.items() if (v["page"],v["row"]) in ROWS}
    assert len(selected)==10 and set(selected.values())==CARDS.keys() | DIFFERENCES.keys()
    assert all(not diag[k]["shared_identifier"] and diag[k]["comparison_basis"]=="exact_eight_digit" for k in selected)
    observed = {}
    for card in _verified_scan(archive,ids,ARMY_BULK_SHA256)[0]:
        pos = selected.get((card.source_record_id,card.person_id))
        if pos:
            assert pos not in observed
            observed[pos] = (card.alignment,card.entry_date_code,card.occupation_code,card.card_layout)
            if pos==WENDEL:
                assert card.army_name=="SIMPSON WENDELL K" and card.birth_year_code=="15"
    assert observed=={**{pos:("name_agrees",dt,code,ENTRY) for pos,(dt,code,*_) in CARDS.items()},**DIFFERENCES}
    counts = {}
    for i in range(0,len(rows),12):
        probes = {f"{pg}:{r}":NameProbe(tuple(_tokens(" ".join(filter(None,(s,f,m,x))))),v,True)
                  for pg,r,_,_,_,_,s,f,m,x,v in rows[i:i+12]}
        for k,hits in scan_name_leads_bounded(archive,probes).items():
            assert not hits.saturated
            if hits.leads:
                counts[tuple(map(int,k.split(":")))] = len(hits.leads)
    assert counts==LITERALS


def roles(pos):
    if pos==LEE:
        return [result("moma","The Museum of Modern Art","Director, Exhibition of International Theatre Art",
            "professional_affiliation","high",A,"Documented preparation in November 1933 and scheduled exhibition January–February 1934",
            EARLY,"MoMA's press releases name Simonson as director of the exhibition at the museum and date its opening to January 16, 1934.",
            "The releases establish a dated exhibition role, not a salaried post, employment contract or immediate OSS predecessor.",
            ("moma-1933","moma-1934"),("lee-nypl",),start="1933-11",end="1934-02",location=("New York","New York","United States"))]
    if pos==SINAI:
        return [
            result("stockton","Division of Sanitation, Stockton","Director, Division of Sanitation","government_assignment","high",B,
                   "1916–1921, years in Yale biographical note",EARLY,
                   "The Nathan Sinai Papers' biographical note dates his directorship of Stockton's Division of Sanitation to 1916–1921.",
                   "An earlier municipal appointment distinct from his later city health officer role.",("sinai-yale",),
                   start="1916",end="1921",location=("Stockton","California","United States")),
            result("stockton","Stockton","City health officer","government_assignment","high",B,
                   "1921–1923, years in Yale biographical note",EARLY,
                   "Yale dates his Stockton health officer appointment to 1921–1923 and inventories the city's 1922 health department report.",
                   "The report is an archival retrieval lead, not an inspected personnel record. The municipal role predates Michigan.",
                   ("sinai-yale",),("sinai-stockton",),start="1921",end="1923",location=("Stockton","California","United States")),
            result("michigan","University of Michigan","Instructor, then assistant and associate professor of hygiene and public health",
                   "employment","high",B,"Instructor 1924–1927; assistant 1927–1929; associate 1929–1932",EARLY,
                   "Yale dates the three faculty stages, and Michigan corroborates his 1924 instructor appointment and promotion to professor in 1932.",
                   "This is the earlier part of his documented faculty employment, not an OSS appointment or a student affiliation.",
                   ("sinai-yale","sinai-michigan"),start="1924",end="1932",location=("Ann Arbor","Michigan","United States")),
        ]
    if pos==WENDEL:
        return [
            result("depauw","DePauw University","Student, class of 1937","student","high",B,
                   "Class year 1937; first term not established",EARLY,
                   "DePauw's Rector directory lists Wendell Simpson in the class of 1937, corroborating the obituary.",
                   "A dated class association is not paid work or evidence of a later employer.",("depauw","wendell-obit"),end="1937",
                   location=("Greencastle","Indiana","United States")),
            result("northwestern","Northwestern University","Law student; degree reported in 1941","student","medium",C,
                   "Obituary dates the degree to 1941; not checked against the original commencement roll",EARLY,
                   "The obituary reports a 1941 law degree from Northwestern University; the Army's later civilian category is consistent with legal training.",
                   "The Army card corroborates legal background but does not independently identify the law school or a practice.",
                   ("wendell-obit",),("army","code171"),end="1941"),
            result("army","U.S. Army","Army intake; initial posting not established","military_assignment","high",A,
                   "Dated Army card only",OPEN,"The nonshared protected comparison retrieves a February 24, 1943 Army event under Wendell K Simpson.",
                   "The dated event is not the first OSS assignment and does not establish the T/5 grade at that event.",
                   ("army","tech"),("wendell-obit",),start="1943-02-24"),
            result(None,None,"Lawyers and judges","unknown","medium",A,"Civilian grouping on the dated Army card",OPEN,
                   "The Army manual gives the lawyers and judges grouping. The obituary corroborates a law degree before that card event.",
                   "The group identifies neither a firm nor whether he practiced law or held a judgeship.",("army","code171"),("wendell-obit",)),
        ]
    if pos not in CARDS or pos==PERCY:
        return []
    dt,_,page,label,kind = CARDS[pos]
    date = historical_entry_date(dt)
    early = pos in {RONALD,(429,44),(430,2)}
    basis = EARLY if early else OPEN
    context = ("chronology",) if early else ()
    out = []
    if pos!=RONALD:
        out.append(result("army","U.S. Army","Army intake; initial posting not established","military_assignment","high",A,
            "Dated card event only",basis,f"The matching Army card records its dated event as {date}.",
            "The recorded event precedes both COI and formal OSS. It does not identify a transfer date."
            if early else "An Army event date does not establish the first permanent posting or OSS recruitment.",
            ("army","tech"),context,start=date))
    out.append(result(None,None,label,kind,"medium",A,"Civilian classification on the dated Army card",basis,
        f"The Army manual gives the civilian category as {label}.",
        "No institution, degree or workplace is named." if kind=="student" else
        "The broad classification cannot identify a named workplace, specific duties, or military specialty.",
        ("army",f"code{page}")))
    return out


def docs(pg,p,old):
    idx,army,tech,code = official()
    first,last = (24,46) if pg==429 else (1,4)
    out = [dict(index_doc(idx,p,pg,first,BOX),locator=f"Printed p. {pg}, rows {first}–{last}; location 230/86/40/06"),
           dict(army,key=p+"army",locator="Protected Box 714 field comparison; full values withheld"),
           dict(tech,key=p+"tech",locator="PDF images 44–46; Army card date and civilian field layouts"),
           source(p+"chronology","https://www.archives.gov/research/military/ww2/oss","OSS Records",
                  "National Archives","National Archives",None,"History section; COI and formal OSS formation dates",A)]
    for page in ((171,173,174,175) if pg==429 else (172,304)):
        out.append(dict(code,key=p+f"code{page}",stable_url=code["stable_url"]+f"#page={page}",
                        locator=f"PDF image {page}; wartime civilian occupation group table"))
    if pg==430:
        return out
    prior = {s["key"]:s for b in old for s in b["sources"]}
    for alias,key in (
        ("lee-ucla","lee-simonson-ucla-b879"),("lee-nypl","lee-simonson-nypl-b879"),
        ("sinai-clemente","nathan-sinai-clemente-b879"),("sinai-michigan","nathan-sinai-michigan-b879"),
        ("ny-roster","ronald-simpson-ny-military-b879"),("wendell-obit","wendell-simpson-obituary-rejected-b879"),
        ("marie","marie-sinaguglia-directory-rejected-b879"),
    ):
        item = dict(prior[key],key=p+alias)
        if alias=="lee-ucla":
            item["stable_url"]="https://escholarship.org/content/qt1411b7d9/qt1411b7d9.pdf#page=48"
        if alias=="wendell-obit":
            item["rights_notes"]="Citation and brief project paraphrase of education and wartime service only. Postwar work and personal details are omitted."
        out.append(item)
    for alias,url,title,creator,publisher,dt,locator,quality in (
        ("dissolution","https://history.state.gov/historicaldocuments/frus1945-50Intel/d15",
         "President Truman to the Secretary of State","Harry S. Truman","Office of the Historian, Department of State",
         "1945-09-20","Document 15 and note: OSS reorganization took effect October 1, 1945",A),
        ("moma-1933","https://www.moma.org/momaorg/shared/pdfs/docs/press_archives/152/releases/MOMA_1933-34_0019_1933-11-22.pdf#page=1",
         "Press release on the Exhibition of International Theatre Art","The Museum of Modern Art","MoMA Press Archives",
         "1933-11-22","Original single-page release; opening paragraph names two distinct directing roles",A),
        ("moma-1934","https://www.moma.org/momaorg/shared/pdfs/docs/press_archives/158/releases/MOMA_1933-34_0025_1934-01-13.pdf#page=1",
         "Exhibit of International Theatre Art to Open","The Museum of Modern Art","MoMA Press Archives",
         "1934-01-13","Single-page opening announcement, exhibition direction and planned January 16–February 26 run",A),
        ("guild-yale","https://ead-pdfs.library.yale.edu/1590.pdf#page=206","Theatre Guild Archive",
         "Beinecke Rare Book and Manuscript Library","Yale University Library",None,
         "PDF image 206, box 210 folders 5283–5286; Lee Simonson correspondence, not inspected contracts",B),
        ("sinai-yale","https://ead-pdfs.library.yale.edu/3854.pdf#page=4","Nathan Sinai Papers",
         "Manuscripts and Archives","Yale University Library",None,"MS 760, printed p. 4; biographical chronology of Stockton and Michigan appointments",B),
        ("sinai-stockton","https://ead-pdfs.library.yale.edu/3854.pdf#page=12","Nathan Sinai Papers: City of Stockton Health Department",
         "Manuscripts and Archives","Yale University Library",None,"MS 760, box 3, Series IV, PDF image 12; 1922 annual report listed, not inspected",B),
        ("sinai-um","https://deepblue.lib.umich.edu/bitstream/handle/2027.42/89591/Dept_Medical_Care_Organization-50_Years.pdf#page=3",
         "Department of Medical Care Organization: 50 Years","University of Michigan","University of Michigan",None,
         "PDF image 3; institutional academic chronology and public health faculty context",B),
        ("depauw","https://www.depauw.edu/about/history-traditions/the-rector-scholarship/rector-directory/1930s/",
         "Rector Directory: 1930s","DePauw University","DePauw University",None,"Listed graduate Wendell Simpson, class of 1937",B),
        ("vivian","https://msa.maryland.gov/msa/educ/exhibits/womenshallfame/html/simpson.html","Vivian V. Simpson",
         "Maryland State Archives","Maryland Women's Hall of Fame",None,"Candidate biography of Maryland lawyer; no tie to the indexed OSS filing",B),
    ):
        out.append(source(p+alias,url,title,creator,publisher,dt,locator,quality))
    return out


def revise(b,p,old):
    def add(kind,key,**edits):
        prev, = (x for bundle in old for x in bundle[kind] if x["key"]==key)
        item = dict(prev,**edits)
        b[kind].append(item)
        return item

    def links(*keys,context=()):
        return ([dict(source_key=p+k) for k in keys]+[dict(source_key=p+k,support_type="context_only") for k in context])

    add("affiliations","lee-simonson-theatre-guild-b879",organization_key=p+"guild",
        role_title="Founding member, designer and Theatre Guild director",
        date_precision="Founding affiliation from 1919; director by November 1933; exact tenure unknown",
        research_notes="NYPL records his founding membership and design work. The original MoMA release independently names him as a Guild director. The sources do not establish salary or resignation.")
    add("claims","identity-lee-simonson-b879",identity_match_assessment=LEE_ID,match_notes=LEE_ID,
        evidence_excerpt=None,sources=links("index","lee-ucla","lee-nypl",context=("moma-1933","guild-yale")))
    add("claims","affiliation-lee-simonson-theatre-guild-b879",affiliation_key="lee-simonson-theatre-guild-b879",
        claim_text="Lee Simonson was a founding member and designer of the Theatre Guild and was identified as one of its directors in 1933.",
        evidence_excerpt=None,evidence_paraphrase="The NYPL finding aid identifies his founding membership and scene and costume design. Both contemporary MoMA notices identify him as a Guild director.",
        identity_match_assessment=LEE_ID,match_notes=LEE_ID,
        temporal_assessment="Dated prewar positions; the Guild's terms of employment and the exact pre-OSS predecessor were not established.",
        sources=links("lee-nypl","moma-1933","moma-1934",context=("guild-yale","lee-ucla")))
    add("affiliations","nathan-sinai-michigan-b879",organization_key=p+"michigan",start_date="1932",
        immediate_pre_oss=False,last_civilian_pre_service=False,pre_oss_temporal_basis=EARLY,
        date_precision="Full professorship began in 1932; continuing academic duties during OSS work are documented",research_notes=SINAI_TIMING)
    add("claims","identity-nathan-sinai-b879",identity_match_assessment=SINAI_ID,match_notes=SINAI_ID,
        evidence_excerpt=None,temporal_assessment=SINAI_TIMING,sources=links("index","sinai-yale","sinai-clemente","sinai-michigan"))
    add("claims","employment-nathan-sinai-michigan-b879",affiliation_key="nathan-sinai-michigan-b879",
        claim_type="other_pre_oss_affiliation",claim_text="Nathan Sinai's University of Michigan professorship began in 1932 and continued during his wartime OSS work.",
        identity_match_assessment=SINAI_ID,match_notes=SINAI_ID,temporal_assessment=SINAI_TIMING,
        sources=links("sinai-yale","sinai-michigan","sinai-clemente",context=("sinai-um",)))
    add("affiliations","ronald-simpson-101st-cavalry-b879",organization_key=p+"cavalry",start_date=None,end_date=None,
        date_precision="Roster gives enlistment and separation dates, not dated orders to or from Troop E",
        research_notes=RONALD_ID+" "+RONALD_DATES)
    ronald = add("claims","identity-ronald-simpson-b879",identity_match_assessment=RONALD_ID,match_notes=RONALD_ID,
        temporal_assessment="Exact cross-record identity match notwithstanding different recorded entry dates.",
        sources=links("index","army","ny-roster"))
    add("claims","affiliation-ronald-simpson-101st-b879",affiliation_key="ronald-simpson-101st-cavalry-b879",
        claim_text="The New York State wartime roster records Ronald S Simpson in Troop E, 101st Cavalry.",
        identity_match_assessment=RONALD_ID,match_notes=RONALD_ID,
        temporal_assessment=RONALD_DATES,sources=links("ny-roster",context=("index","army")))
    b["claims"].append(dict(key=p+"ronald-entry-dates",person_id=ronald["person_id"],claim_type="other_pre_oss_affiliation",
        claim_text="The Army card and state roster record different entry dates for Ronald S Simpson.",
        evidence_paraphrase=RONALD_DATES,temporal_assessment=RONALD_DATES,identity_match_assessment=RONALD_ID,
        match_notes="No single enlistment day or continuous troop posting is selected from these dates.",
        source_quality=A,claim_confidence="conflicting",publication_status="conflicting",sources=links("army","ny-roster")))
    add("claims","identity-deurell-simpson-b879",identity_match_assessment=DEURELL_ID,match_notes=DEURELL_ID,
        temporal_assessment="The compared event is after formal OSS; no earlier role is inferred.",
        sources=links("index","army",context=("dissolution",)))
    add("claims","identity-percy-sims-b879",temporal_assessment="The exact January 1946 Army event corroborates identity but postdates OSS. It is not an earlier posting.",
        match_notes="The dated event and associated civilian code are not used for pre-OSS chronology.",
        sources=links("index","army",context=("dissolution",)))
    add("claims","identity-wendel-simpson-b879",claim_text="The Wendel K. Simpson filing is a high-confidence match to Army records under Wendell K. Simpson.",
        evidence_paraphrase=WENDEL_ID,identity_match_assessment=WENDEL_ID,match_notes=WENDEL_ID,
        temporal_assessment="The February 1943 Army date is distinct from his 1937 and 1941 education; no OSS entry date is established.",
        sources=links("index","army","depauw","wendell-obit"))
    add("claims","rejected-wendell-simpson-obituary-b879",
        claim_text="Wendell Kohl Simpson's obituary corroborates the birth year, wartime Army service and earlier education.",
        evidence_paraphrase="The protected Army match, consistent birth year, legal background and DePauw class record now support identifying this biography. No earlier named employer is established.",
        identity_match_assessment=WENDEL_ID,match_notes="The historically printed spelling is preserved. The postwar insurance-association career is outside scope.",
        temporal_assessment="Class of 1937 and reported law degree in 1941 are earlier education, not employment dates.",
        claim_confidence="high",publication_status="published",source_quality=C,
        sources=links("army","wendell-obit","depauw",context=("index",)))


def build(db,archive,started,completed):
    if datetime.fromisoformat(started)>datetime.fromisoformat(completed):
        raise ValueError("Review completion precedes its start.")
    db.row_factory = sqlite3.Row
    verify(db,archive)
    old = [load_old(x) for x in ("evidence-page429-simons-sinai-review_batch-879_2026-10-17.json",
                                 "evidence-page430-sincek-sirico-review_batch-880_2026-10-17.json")]
    fields = ("sources","organizations","affiliations","claims","person_updates","research_attempts")
    reviewer="Before OSS: Box 714 documentary review"
    out=dict(bundle_version=PREFIX+"v1",reviewer=reviewer,**{k:[] for k in fields})
    for pg in (429,430):
        p=PREFIX+f"p{pg}-"
        orgs=[existing_org(db,p+"army",ARMY_ID)]
        if pg==429:
            orgs.extend(existing_org(db,p+k,oid) for k,oid in (
                ("moma","4795362a-180f-5c70-9348-c40c798204b1"),("guild","eadd1f54-c556-5c2a-9d04-ee2fd3408a27"),
                ("michigan","4ee8a858-3cd1-5a2d-94a7-0d3c7a3fdb3a"),("cavalry","0f438fe6-32e1-5825-b35c-271e4d52adae"),
                ("northwestern","010d3e98-f501-58c2-a2ad-ba0dc45aaf81")))
            orgs.extend([
                organization(p+"stockton","City of Stockton","municipal government","state_or_local_government",
                             city="Stockton",state_or_region="California",
                             normalization_notes="Municipal posts are recorded separately; the Division of Sanitation wording is preserved as found."),
                organization(p+"depauw","DePauw University","university",city="Greencastle",state_or_region="Indiana"),
            ])
        cases={r:(name,BOX,prior,n,identity,status,VARIANTS if (pg,r)==WENDEL else None,why,f"Box {BOX}: {follow}",
                  (*refs,"army"),roles((pg,r)))
               for (g,r),(name,n,identity,prior,status,why,follow,refs) in ROWS.items() if g==pg}
        b=assemble(db,started,completed,docs(pg,p,old),orgs,cases,prefix=p,reviewer=reviewer,page=pg,access_date=DATE)
        for r,u,a in zip(cases,b["person_updates"],b["research_attempts"],strict=True):
            pos=(pg,r)
            name,_,_,_,_,why,_,refs=ROWS[pos]
            a.update(query_variant_type="box714_documentary_review",
                     query_text=f'"{name}" ("Office of Strategic Services" OR "OSS" OR "Army") wartime occupation OR employer; '
                     "printed index, protected Army comparison and bounded literal-name review."
                     +(" Documentary references: "+", ".join(refs)+"." if refs else ""),
                     rejection_reasons=why,candidate_sources_rejected=LITERALS.get(pos,0)-int(pos in CARDS)+int(pos in {DEURELL,(429,39),(429,45)}))
            priority, = db.execute("SELECT archival_review_priority FROM person_entities WHERE person_id=?",(u["person_id"],)).fetchone()
            if priority:
                u["archival_review_priority"]=priority
        if pg==429:
            revise(b,p,old)
        for key in fields:
            out[key].extend(b[key])
    return out


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    for name,kind in (("database",Path),("army-zip",Path),("started",str),("completed",str)):
        parser.add_argument("--"+name,type=kind,required=True)
    args=parser.parse_args()
    with closing(sqlite3.connect(args.database.resolve().as_uri()+"?mode=ro&immutable=1",uri=True)) as db:
        bundle=build(db,args.army_zip,args.started,args.completed)
    EvidenceBundle.model_validate(bundle)
    OUT.write_text(json.dumps(bundle,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
