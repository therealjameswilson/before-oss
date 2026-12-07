"""Build the reviewed Box 743 evidence without exporting protected comparison fields."""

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
from scripts.generate_batch1388_box652_closeout import EARLY, ENTRY, OPEN, RES
from scripts.generate_batch1433_box697_closeout import H, ID, OCC, U, load_old
from scripts.generate_batch1464_box728_closeout import prior_item

BOX, DATE, P = 743, "2026-12-07", "b1479-box743-"
OUT = ROOT / f"research/evidence-box743-closeout_batch-1479_{DATE}.json"
ORIGINAL = ("evidence-page446-steele-to-steiker-review_batch-911_2026-10-25.json",
            "evidence-page446-steimack-to-steinhope-review_batch-912_2026-10-25.json",
            "evidence-page447-steininger-to-stenzel-review_batch-913_2026-10-25.json")
CONF, PROB, AMB = "confirmed", "probable", "ambiguous"
DONE = "completed"
FINDING_AID = "https://lamoth.libraryhost.com/?id=67&p=collections%2Ffindingaid&rootcontentid=4825"
TIRE_URL = "https://lamoth.libraryhost.com/?id=367&p=digitallibrary%2Fdigitalcontent"
COURSE_URL = "https://lamoth.libraryhost.com/?id=409&p=digitallibrary%2Fdigitalcontent"
QST = "https://www.worldradiohistory.com/Archive-DX/QST/40s/QST-1943-12.pdf"
STEINITZ = ("A nonshared protected field links indexed Bernard K. Steinitz to Army-record Bernd K. Steinitz. "
            "The museum's collection links Bernd Karl Steinitz and Bernd Stevens, and the original 1943 "
            "course certificate names Bernd Steinitz in Chattanooga before the dated Army intake.")
TIRE = ("The original caption identifies Bernard Steinetz as a tire inspector. Johnson Tire Company modifies "
        "the other inspector, Edwin Oyler; the caption does not name Steinitz's employer or give the issue date.")
ELIOT = ("The exact protected field, full name and compatible birth year support the Army link. The Penn "
         "finding aid names OSS, earlier military duties and NDRC research; the National Academy memoir independently "
         "corroborates his studies and wartime Army service.")
NDRC = ("Penn places the research after the 1942 degree and before the Army Air Forces work dated 1943. "
        "The Army intake record is dated December 28, 1942; it does not date the Air Forces posting. "
        "The approximate six-month duration does not support precise start or end dates, or identify the paymaster.")
STELLO = ("The rare initialized name matches the 1943 author and profile, which document real earlier workplaces. "
          "The unnumbered OSS filing has no independently matched branch, appointment or other personal identifier. "
          "These are qualified candidate roles, not verified OSS history or evidence of the first OSS date.")
STEMNOCK = ("A padded comparison and literal initialized name point to one 1940 Army candidate. This is not an "
           "exact comparison. The separate Leonard V. Stamnock filing on p. 443 has no matching field to compare; "
           "no publication attaches this Army candidate or his occupation to either filing.")

# Indexed name, prior identity/status/attempts, review identity/status, assessment and handoff.
ROWS = {
    446: {
        16: ("Armand D Steholm", H, OCC, 3, H, OCC,
             "The nonshared Army card gives Stenholm and matches the given name and initial. The January 1943 card's warehouse-related category identifies no employer.",
             "Read the signed work history and the first duty and OSS orders."),
        17: ("Jerome E Steholm", U, ARCHIVE, 1, U, ARCHIVE,
             "The exact and initialized comparisons missed. The adjacent Armand filing is distinct and provides no evidence of Jerome's work or service.",
             "Verify the original name, field and work history independently of the adjacent Steholm."),
        24: ("Theodore Steimack", H, OCC, 1, H, OCC,
             "The exact nonshared comparison matches the Army card under Theodore Stelmack; a county veterans register independently corroborates that spelling and Army service. Mechanical metalwork does not name a mill.",
             "Read Johnstown period work records and signed service papers for an employer and any pre-OSS unit."),
        46: ("Edwards G Steinhope", U, ARCHIVE, 1, U, ARCHIVE,
             "The padded comparison missed. Edward and Edwards spellings were searched; no independent document supports a correction or identifies a dated workplace.",
             "Read the signed original spelling and locate a dated employment or assignment record."),
    },
    447: {
        1: ("Irene H Steininger", U, ARCHIVE, 1, U, ARCHIVE,
            "No dated wartime work record corroborates the initialized index name. Same-surname civilian and family listings do not identify this filing.",
            "Verify the signed full name and original employment or appointment papers."),
        2: ("Bernard K Steinitz", CONF, DONE, 1, CONF, DONE, STEINITZ,
            "Find a dated original with the tire inspection employer and the signed order that starts OSS duty."),
        3: ("L J Steinlein", U, ARCHIVE, 1, U, ARCHIVE,
            "Only initials are printed. Neither an initialized Army match nor an external source identifies the full name or a prior affiliation.",
            "Read the signed full name and first wartime order before expanding either initial."),
        4: ("Robert J Steinmetz", U, ARCHIVE, 1, U, ID,
            "Three literal Army candidates have materially different entry details. None has two independent identifiers linking him to the unnumbered OSS filing.",
            "Establish full middle name plus a period unit, geography or signed service identifier before selecting a candidate."),
        5: ("Elizabeth Steinway", U, ARCHIVE, 1, U, ARCHIVE,
            "The surname matches a prominent family and company, but neither the family history nor wartime piano production links this person to the business.",
            "Find a signed appointment and an independent period workplace reference; do not infer family employment."),
        6: ("Bernard Steinzor", H, OCC, 1, H, OCC,
            "The nonshared Army card matches this filing and reports the theatrical occupation category in June 1942. Later psychology publishing and archival leads do not identify a 1942 employer or his OSS posting.",
            "Check original work or theater records and OSS orders before connecting the later academic career."),
        7: ("Richard Steinzor", U, ARCHIVE, 1, U, ARCHIVE,
            "No initialized Army or wartime institutional link was established. The adjacent Bernard card and later similar names are not evidence for this separate filing.",
            "Verify the full signed name and seek an independently dated occupation record."),
        8: ("Eliot Stellar", CONF, DONE, 1, CONF, DONE, ELIOT,
            "Verify the Army Air Forces posting and OSS appointment orders and the NDRC project contract or appointment records."),
        9: ("Charles C Stelle", U, ARCHIVE, 1, U, ID,
            "Two Charles Stelle Army candidates surfaced on relaxation of the initials. The postwar State Department record establishes a same-name diplomatic career, not a wartime bridge to the indexed captain.",
            "Check the captain's branch, full middle name and original 1940s posting before using the diplomatic records."),
        10: ("Jean C Stellhorn", PROB, OCC, 1, PROB, OCC,
             "The 1943 San Diego image prints the rare initialized name and waiter, not an employer. There is no independent appointment or chronology tying the entry to this filing.",
             "Check the wartime appointment and corroborate the directory identity; determine a named workplace if possible."),
        11: ("John L Stelling", H, OCC, 1, H, OCC,
             "The exact nonshared comparison matches the November 1942 Enlisted Reserve Corps card. The accounting category does not name a firm, and Reserve entry does not date active reporting.",
             "Find payroll or professional-directory evidence and date the call to active duty."),
        12: ("Karl H Stello", U, ARCHIVE, 1, PROB, ID, STELLO,
             "Corroborate the radio specialist's identity and timing in signed OSS orders and federal service records."),
        13: ("Chester R Stelman", U, ARCHIVE, 1, U, ID,
             "The padded comparison missed. One literal Army name lead lacks a second file-specific marker; his work or service cannot be attributed to this filing.",
             "Compare signed full name, original field and contemporary posting or workplace."),
        14: ("Helmut A Steltermann", U, ARCHIVE, 1, U, ARCHIVE,
             "The padded comparison missed; later same-name references provide neither dated early work nor a wartime identity bridge.",
             "Find a service order and independently corroborate his signed name and pre-service work."),
        15: ("Charles H Stember", U, ARCHIVE, 1, U, ID,
             "One initialized Army lead lacks a matching protected field or second identifier. The survey-research inventory points to later scholarship, not documented pre-OSS work.",
             "Verify both the Army and research candidates before attributing their earlier work."),
        16: ("Morton Stemberg", U, ARCHIVE, 1, U, ARCHIVE,
             "No initialized Army result or document supports expanding Stemberg to Sternberg; the other surname's biographies do not identify this person.",
             "Check the print against the signed personnel file and seek a dated first appointment."),
        17: ("Reba A Stemmermann", U, ARCHIVE, 1, U, ARCHIVE,
             "The literal comparison and wartime name searches did not locate a source corroborating the index identity or earlier occupation.",
             "Find a full signed name and a dated employer or unit from the personnel file."),
        18: ("Leonard V Stemnock", AMB, ID, 1, AMB, ID, STEMNOCK,
             "Compare both original dossiers, signed spelling and full middle names before assigning the Army card."),
        19: ("Marcel Stempher", U, ARCHIVE, 1, U, ARCHIVE,
             "The surfaced Stempfer spelling appears in a separate European wartime register. It lacks a link to this OSS filing, which does not identify nationality or rank.",
             "Check the signed spelling and agency or service history without treating the alternate spelling as a correction."),
        20: ("Robert R Stengel", H, OCC, 1, H, OCC,
             "The exact nonshared Army card dates intake in January 1943. The printing-and-publishing category names no employer, and malformed grade P53 remains uninterpreted.",
             "Seek a dated newspaper, publisher or printing-shop employment record and original service orders."),
        21: ("Alex D Stenhous", U, ARCHIVE, 3, U, ARCHIVE,
             "The exact and initialized comparisons missed, as did the expanded Army Stenhouse lookup. Unrelated contemporary names and modern namesakes do not identify the wartime record.",
             "Read the signed name, original protected field and dated work or service history."),
        22: ("Mark D Stenson", U, ARCHIVE, 1, U, ID,
             "The padded comparison missed. The single literal April 1941 Army lead has no corroborated protected field or second identifier.",
             "Verify the original field and link the work or service chronology independently."),
    },
}

PINS = {
    (446,16):("080143","788","name_conflict",ENTRY),
    (446,24):("140742","688","name_conflict",ENTRY),
    (447,2):("160743","457","name_conflict",ENTRY),
    (447,6):("130642","002","name_agrees",ENTRY),
    (447,8):("281242","992","name_agrees",ENTRY),
    (447,11):("101142","001","name_agrees",RES),
    (447,18):("261140","721","name_agrees",ENTRY),
    (447,20):("110143","649","name_agrees",ENTRY),
}
PADDED = {(446,46),(447,13),(447,14),(447,18),(447,22)}
MISSES = (PADDED-{(447,18)})|{(446,17),(447,21)}
LITERAL = {(447,4):3, **{(447,r):1 for r in (6,8,11,13,15,18,20,22)}}
VARIANTS = {
    "armand": (("STENHOLM","ARMAND","D"),True,1),
    "theodore": (("STELMACK","THEODORE"),True,1),
    "bernd": (("STEINITZ","BERND","K"),True,1),
    "stelle": (("STELLE","CHARLES"),False,2),
    "stenhouse": (("STENHOUSE","ALEX"),False,0),
}
RANKS = {(447,2):"Sgt",(447,9):"Capt"}
ARCH_LOC = "230/86/41/04"
CONTEXT = {
    (446,16):("b911codes","tech"),(446,24):("b912codes","cambria","tech"),
    (447,2):("b913codes","lamoth","tire","course","kqed","tech"),
    (447,6):("b913codes","chicago","tech"),(447,8):("b913codes","upenn","nas","ndrc","tech","oss"),
    (447,9):("frus",),(447,10):("sd",),(447,11):("b913codes","tech"),(447,12):("qst","qst-cap"),
    (447,15):("norc",),(447,18):("index-other",),(447,19):("stempfer",),(447,20):("b913codes","tech"),
}


def verify(db, archive):
    rows = db.execute("""SELECT s.source_page,s.source_row_number,p.display_name,coalesce(s.rank_raw,''),
       coalesce(s.notes_raw,''),s.archive_location,s.source_record_id,p.person_id,p.identity_status,
       s.last_name,s.first_name,s.middle_name_or_initial,s.suffix,coalesce(s.serial_number_normalized,'')
       FROM source_records s JOIN person_source_links l USING(source_record_id)
       JOIN person_entities p USING(person_id) WHERE s.box_number=? ORDER BY 1,2""",(BOX,)).fetchall()
    expected = [(page,r,v[0],RANKS.get((page,r),""),"",ARCH_LOC)
                for page,group in ROWS.items() for r,v in group.items()]
    assert [x[:6] for x in rows] == expected
    assert len({x[7] for x in rows})==len(rows)==26
    assert all(x[8]==ROWS[x[0]][x[1]][1] for x in rows)
    plans,diag=plan(db,446,447,True)
    keys={x[6:8]:x[:2] for x in rows if x[6:8] in diag}
    assert set(keys.values())==PINS.keys()|MISSES
    assert all(not diag[k]["shared_identifier"] for k in keys)
    assert {v for k,v in keys.items() if diag[k]["comparison_basis"]=="seven_digit_zero_padded_lead"}==PADDED
    selected={k:[x for x in v if (x.source_record_id,x.person_id) in keys] for k,v in plans.items()}
    observed={}
    aliases={(446,16):"STENHOLM ARMAND D",(446,24):"STELMACK THEODORE",(447,2):"STEINITZ BERND K"}
    for c in _verified_scan(archive,{k:v for k,v in selected.items() if v},ARMY_BULK_SHA256)[0]:
        r=keys[c.source_record_id,c.person_id]
        assert r not in observed
        observed[r]=(c.entry_date_code,c.occupation_code,c.alignment,c.card_layout)
        if r in aliases:
            assert c.army_name==aliases[r]
    assert observed==PINS
    leads={}
    for i in (0,24):
        lead_batch={f"{x[0]}/{x[1]}":NameProbe(tuple(_tokens(" ".join(filter(None,x[9:13])))),x[13],True)
                    for x in rows[i:i+24]}
        leads.update(scan_name_leads_bounded(archive,lead_batch))
    assert not any(x.saturated for x in leads.values())
    assert {k:len(v.leads) for k,v in leads.items() if v.leads}=={f"{p}/{r}":n for (p,r),n in LITERAL.items()}
    variants=scan_name_leads_bounded(archive,{k:NameProbe(t,"",exact) for k,(t,exact,_) in VARIANTS.items()})
    assert all(not v.saturated and len(v.leads)==VARIANTS[k][2] for k,v in variants.items())


def documents(old, page, prefix):
    idx,army,tech,_=official()
    docs=[
        dict(index_doc(idx,prefix,page,min(ROWS[page]),BOX),
             locator=f"Printed p. {page}, "+("rows 16, 17, 24, and 46" if page==446 else "rows 1–22")),
        dict(army,key=prefix+"army",locator="Box 743 bounded literal and comparison bands; protected values withheld"),
        dict(tech,key=prefix+"tech",locator="Physical PDF images 44–46, intake category, dates and civilian occupation"),
    ]
    for label, key in (("b911codes","army-codes-b911"),("b912codes","army-codes-b912"),("b913codes","army-codes-b913")):
        d=prior_item(old,"sources",key)
        docs.append(dict(d,key=prefix+label))
    if page==446:
        docs.append(source(prefix+"cambria",
                    "https://genindex.cclsys.org/Veterans_Grave_Registration_Index/VA_Records_Book_Alpha_Sort_Combined.pdf#page=1307",
                    "Cambria County veterans grave registration index",None,"Cambria County Library System",None,
                    "PDF image 1307, Theodore Stelmack, wartime Army service; does not date a workplace",B))
        return docs
    docs.append(dict(index_doc(idx,prefix,443,1,736),key=prefix+"index-other",
                     locator="Printed p. 443, the separate Leonard V. Stamnock filing at Box 736"))
    for label,url,title,creator,publisher,date,locator,grade in (
        ("lamoth",FINDING_AID,"Bernd Stevens (Steinitz) Collection",None,"Los Angeles Museum of the Holocaust",None,
         "RG-42; biographical note, alternate names, Army training then OSS; clipping catalog notes",B),
        ("tire",TIRE_URL,"Tired Tires",None,"Chattanooga News-Free Press; Los Angeles Museum of the Holocaust digital copy",None,
         "RG-42.02.15, original single-page clipping, photo caption; exact date not preserved in crop",C),
        ("course",COURSE_URL,"Senior course in life saving and water safety","American National Red Cross",
         "Los Angeles Museum of the Holocaust","1943-06-21","RG-42.02.21, original certificate front, image 1",A),
        ("kqed","https://www.kqed.org/news/11751151/jackie-speier-presents-congressional-gold-medal-to-former-spy-twice-captured-by-the-nazis",
         "Jackie Speier presents Congressional Gold Medal to former OSS member",None,"KQED","2019-05-30",
         "Opening paragraphs identify Bernd Stevens as born Bernd Steinitz and document OSS recognition",C),
        ("upenn","https://archives.upenn.edu/wp-content/uploads/2017/03/upt50s824.pdf#page=5",
         "Guide to the Eliot Stellar Papers","J. M. Duffin","University of Pennsylvania Archives","1992-07",
         "UPT 50 S824, physical image 5, biographical note on research and wartime service",B),
        ("nas","https://www.nasonline.org/wp-content/uploads/2024/06/stellar-eliot.pdf#page=4",
         "Eliot Stellar: biographical memoir","Jay Schulkin","National Academy of Sciences","1996",
         "Physical image 4, Harvard, Brown and wartime Army service; does not independently date the OSS transfer",B),
        ("ndrc","https://www.archives.gov/research/guide-fed-records/groups/227.html",
         "Records of the Office of Scientific Research and Development","National Archives and Records Administration",
         "National Archives and Records Administration",None,"Section 227.5, official Committee name and place in OSRD",A),
        ("oss","https://www.archives.gov/research/guide-fed-records/groups/226.html","Records of the Office of Strategic Services",
         "National Archives and Records Administration","National Archives and Records Administration",None,
         "Section 226.1, OSS dissolution effective October 1, 1945",A),
        ("sd","https://www.sandiego.gov/sites/default/files/1943_part_3.pdf#page=38",
         "San Diego city directory, 1943",None,"San Diego Public Library digital copy","1943",
         "Physical PDF p. 38, printed p. 851, Jean C Stellhorn; occupation only",C),
        ("qst",QST+"#page=112","Meet the Authors: T/Sgt. Karl H. Stello",None,"QST / American Radio Relay League","1943-12",
         "Printed p. 110, physical PDF p. 112; named workplaces, Civil Air Patrol, and leave",C),
        ("qst-cap",QST+"#page=22","Radio in the Civil Air Patrol","Karl H. Stello","QST / American Radio Relay League","1943-12",
         "Printed p. 20, physical PDF p. 22, byline and unit footnote; affiliation only",C),
        ("frus","https://history.state.gov/historicaldocuments/frus1947v07/index","Foreign Relations of the United States, 1947, The Far East: China",
         None,"U.S. Department of State, Office of the Historian","1947","Name index, Charles C. Stelle; postwar identity lead only",A),
        ("chicago","https://bmrc.lib.uchicago.edu/portal/view/?id=BMRC.UOC.BURGESS.xml","Ernest Watson Burgess Papers",
         None,"University of Chicago Special Collections",None,"Box 139, folder 3, Bernard Steinzor; 1945 reference, not a 1942 employer",B),
        ("norc","https://norc.org/content/dam/norc-org/pdfs/NORCSocRes_1941_1964.pdf#page=61",
         "NORC Social Research, 1941–1964: an inventory",None,"National Opinion Research Center",None,
         "Physical PDF p. 61, Charles H. Stember's listed later work; no wartime appointment",B),
        ("stempfer","https://www.malgre-nous.eu/qui-peut-donner-des-nouvelles-de/","Qui peut donner des nouvelles de ?",
         None,"Association des Déportés du Travail et Incorporés de Force",None,
         "Marcel Stempfer listing; variant discovery only, not linked to the OSS index",C),
    ):
        docs.append(source(prefix+label,url,title,creator,publisher,date,locator,grade))
    return docs


def organizations(db):
    ndrc=existing_org(db,P+"ndrc-org","8f786c80-ea6f-5cc0-9ee7-38d63198e45a")
    ndrc.update(canonical_name="National Defense Research Committee",historical_name="National Defense Research Committee",
                aliases=["NDRC","National Defense Research Council"],
                normalization_notes="Official name established by NARA Record Group 227, §227.5. Penn's finding aid uses Council; preserved as found.")
    naval=existing_org(db,P+"academy","d1e7fccc-f680-5645-91ad-76f8cc53be0b")
    naval["normalization_notes"]=("Preserve individual relationships: Reginald Thorlin was a student; the Stello candidate's "
                                  "trade profile describes work in the supply department, not attendance.")
    return [ndrc,naval,
            existing_org(db,P+"army-org",ARMY_ID),
            existing_org(db,P+"cap","2fb52acb-7a3b-52df-b5dd-ea88f3f16576"),
            existing_org(db,P+"red-cross","08dc57ba-b5cb-549c-99cd-5e0ced0edb1e"),
            dict(key=P+"nbstandards",canonical_name="National Bureau of Standards",historical_name="National Bureau of Standards",
                 organization_type="federal standards laboratory",sector="federal_government",country="United States",
                 normalization_notes="Use the period name printed in QST, not a modern successor."),
            dict(key=P+"columbia-tech",canonical_name="Columbia Tech (Washington, D.C.)",historical_name="Columbia Tech",
                 organization_type="technical school",sector="academia_and_research",city="Washington",state_or_region="District of Columbia",
                 country="United States",normalization_notes="Contemporary abbreviated institutional name; no modern institution substituted.")]


def roles(page,r):
    if (page,r)==(447,2):
        return [result("red-cross","The American National Red Cross","Senior life-saving and water-safety course participant",
                 "student","confirmed",A,"Course completion June 21, 1943; start date unstated",EARLY,
                 "The original card records completion of the senior life-saving and water-safety course in Chattanooga on June 21, 1943.",
                 "The certificate predates the July 1943 Army intake; it records training, not employment, membership, or military posting.",
                 ("course",),("lamoth","army"),end="1943-06-21",location=("Chattanooga","Tennessee","United States"))]
    if (page,r)==(447,12):
        pre="Earlier in the contemporary profile; the candidate-to-filing bridge and OSS entry date are missing."
        return [
            result("academy","U.S. Naval Academy","Supply department worker","employment","medium",C,
                   "Earlier than CAP entry, reported in December 1943; dates unstated",OPEN,
                   "QST's Karl H. Stello profile describes earlier supply-department work at the Naval Academy in Annapolis.",
                   pre+" This is an employment lead, not student status or a verified last employer.",("qst",),("qst-cap",),
                   location=("Annapolis","Maryland","United States"),field="named"),
            result("nbstandards","National Bureau of Standards","Aircraft accessories section worker","employment","medium",C,
                   "Earlier than CAP entry; reported on leave in December 1943",OPEN,
                   "QST reports subsequent work in the Bureau of Standards' aircraft accessories section and says Stello was on leave.",
                   pre+" Leave does not establish resignation or the final civilian job.",("qst",),("qst-cap",),field="named"),
            result("columbia-tech","Columbia Tech","Evening radio instructor","professional_affiliation","medium",C,
                   "Teaching reported in December 1943; dates and pay status unstated",OPEN,
                   "QST reports evening radio teaching at Columbia Tech in Washington.",
                   pre+" No contract or compensation is stated.",("qst",),location=("Washington","District of Columbia","United States")),
            result("cap","Civil Air Patrol","Technical sergeant, Civil Air Patrol","professional_affiliation","medium",C,
                   "By December 1943; article describes membership beginning about a year earlier",OPEN,
                   "His 1943 publication and its companion profile place Karl H. Stello in the Civil Air Patrol.",
                   "The trade journal records CAP affiliation, not an Army posting, employment contract, or transfer into OSS.",
                   ("qst-cap","qst")),
        ]
    if (page,r) in {(446,16),(446,24),(447,6),(447,11),(447,20)}:
        date=historical_entry_date(PINS[page,r][0])
        if (page,r)==(447,11):
            return [result("army-org","Enlisted Reserve Corps","Enlisted Reserve Corps intake","military_assignment","high",A,
                           "Reserve card dated; active duty reporting date unknown",OPEN,
                           f"The matching Enlisted Reserve Corps card is dated {date}.",
                           "Reserve intake does not establish active duty, an assigned unit or an OSS transfer.",
                           ("army","tech"),start=date)]
        context=("cambria",) if (page,r)==(446,24) else ()
        return [result("army-org","U.S. Army","Army intake; first posting not established","military_assignment","high",A,
                       "Dated Army intake; relation to OSS entry not established",OPEN,
                       f"The matched Army intake card is dated {date}.",
                       "This dates the Army card, not a civilian work end date, the initial posting or first OSS assignment.",
                       ("army","tech"),context,start=date)]
    return []


OCCUPATIONS = {
    (446,16):("armand-d-steholm",911,"b911codes","employment"),
    (446,24):("theodore-steimack",912,"b912codes","employment"),
    (447,2):("bernard-k-steinitz",913,"b913codes","employment"),
    (447,6):("bernard-steinzor",913,"b913codes","employment"),
    (447,8):("eliot-stellar",913,"b913codes","student"),
    (447,11):("john-l-stelling",913,"b913codes","employment"),
    (447,20):("robert-r-stengel",913,"b913codes","employment"),
}


def revise(b,old,page,prefix):
    def edit(table,key,**changes):
        b[table].append(dict(prior_item(old,table,key),**changes))
    def links(*keys):
        return [dict(source_key=prefix+k,support_type="supports" if i==0 else "context_only") for i,k in enumerate(keys)]

    for (p,r),(stem,no,code,kind) in OCCUPATIONS.items():
        if p!=page:
            continue
        when=historical_entry_date(PINS[p,r][0])
        note=ROWS[p][r][6]
        edit("affiliations",f"{stem}-occupation-b{no}",relationship_type="student" if kind=="student" else "unknown",
             end_date=None,date_precision=f"Army card dated {when}; civilian dates and employer unstated",research_notes=note)
        edit("claims",f"occupation-{stem}-b{no}",evidence_excerpt=None,
             temporal_assessment="The Army card's date is not the end of a civilian job or education, or an OSS appointment date.",
             sources=links("army",code,"tech"))
    if page!=447:
        return
    edit("affiliations","bernd-steinitz-johnson-tire-b913",organization_key=None,organization_name_as_found=None,
         employer_name_status="unnamed",date_precision="Undated wartime clipping; historical employer unknown",research_notes=TIRE)
    edit("claims","other-bernd-steinitz-johnson-tire-b913",claim_text="An undated wartime clipping identifies Bernard Steinetz as a tire inspector in Chattanooga; it does not identify his employer.",
         evidence_excerpt=None,evidence_paraphrase=TIRE,identity_match_assessment=STEINITZ,
         match_notes="The clipping is filed within the museum's Bernd Steinitz collection and the rubber-industry code provides compatible context.",
         temporal_assessment="The clipping's crop carries no issue date. The pre-OSS sequence and last civilian employer are not established.",
         sources=links("tire","lamoth","course","army"))
    edit("affiliations","bernd-steinitz-us-army-b913",organization_key=P+"army-org",
         role_title="U.S. Army service before OSS training",end_date=None,
         date_precision="Army intake July 16, 1943; OSS transfer and exact training dates not stated",
         research_notes="The museum biography records Army training before OSS training, but not the effective date of first attachment.")
    edit("claims","immediate-bernd-steinitz-army-b913",evidence_excerpt=None,identity_match_assessment=STEINITZ,
         temporal_assessment="The Army card dates intake; the museum report provides sequence but not the effective transfer date.",
         sources=[dict(source_key=prefix+k) for k in ("lamoth","army")]+[dict(source_key=prefix+"kqed",support_type="context_only")])
    edit("affiliations","eliot-stellar-ndrc-b913",organization_key=P+"ndrc-org",
         start_date=None,end_date=None,date_precision="After his 1942 degree and before Air Forces duties dated 1943; approximate interval",
         pre_oss_temporal_basis=EARLY,research_notes=NDRC)
    edit("claims","other-eliot-stellar-ndrc-b913",
         claim_text="After his master's degree Eliot Stellar did research for the National Defense Research Committee before his Army Air Forces duties.",
         evidence_excerpt=None,evidence_paraphrase=NDRC,identity_match_assessment=ELIOT,
         temporal_assessment="Government research assignment. Appointment dates, payroll institution, and last civilian employment are unproven.",
         sources=links("upenn","ndrc","army","nas"))
    # Preserve the previous organization and its stable identifier; the role title carries the wartime branch.
    prior=prior_item(old,"affiliations","eliot-stellar-usaaf-b913")
    edit("affiliations","eliot-stellar-usaaf-b913",organization_key=P+prior["organization_key"],
         role_title="Classification Psychologist, U.S. Army Air Forces",start_date="1943",end_date=None,
         date_precision="Classification duties dated 1943–1944; exact OSS transfer not stated",
         claim_confidence="high",
         research_notes="Penn reports Air Forces classification work before OSS from 1944. Its February 1946 end date is after OSS dissolution; any successor-agency service is unverified.")
    edit("claims","immediate-eliot-stellar-usaaf-b913",claim_confidence="high",
         claim_text="The Penn archive places Eliot Stellar's Army Air Forces classification work immediately before his OSS psychology duties in 1944.",
         evidence_excerpt=None,identity_match_assessment=ELIOT,match_notes=ELIOT,
         temporal_assessment="The Army card dates intake in December 1942, not classification duty. Do not extend OSS service beyond its October 1945 dissolution based on an ambiguous 1946 demobilization date.",
         sources=links("upenn","nas","army","oss"))
    edit("affiliations","jean-stellhorn-waiter-b913",end_date=None,employer_name_status="unnamed",
         date_precision="Occupation listed in the 1943 directory; employment dates unknown",research_notes=ROWS[447][10][6])
    edit("claims","occupation-jean-stellhorn-b913",evidence_excerpt=None,
         evidence_paraphrase="The rendered 1943 directory entry names Jean C. Stellhorn as a waiter, without giving a workplace.",
         temporal_assessment="Directory issue date only; neither service entry nor last civilian employer is established.",sources=links("sd","index"))


def build(db, archive, started, completed):
    if datetime.fromisoformat(completed)<datetime.fromisoformat(started):
        raise ValueError("Review completion precedes start.")
    verify(db,archive)
    old=[load_old(f) for f in ORIGINAL]
    orgs=organizations(db)
    # Retain the specific Army Air Forces organization already linked in the prior bundle.
    air_key=prior_item(old,"affiliations","eliot-stellar-usaaf-b913")["organization_key"]
    air_id,=db.execute("""SELECT a.organization_id FROM affiliations a
         JOIN person_entities p USING(person_id)
         WHERE p.display_name='Eliot Stellar' AND a.relationship_type='military_assignment'""").fetchone()
    orgs.append(existing_org(db,P+air_key,air_id))
    base={}
    for page, rows in ROWS.items():
        prefix=f"{P}p{page}-"
        cases={r:(v[0],BOX,v[2],v[3],v[4],v[5],None,v[6],f"Box {BOX}: {v[7]}",
                  ("army",*CONTEXT.get((page,r),())),roles(page,r)) for r,v in rows.items()}
        # assemble uses one prefix for document and organization keys. Remap
        # organization references after assembly so both pages share stable IDs.
        b=assemble(db,started,completed,documents(old,page,prefix),[],cases,prefix=prefix,page=page,access_date=DATE,
                   reviewer="Before OSS Box 743: original and institutional sources, field comparisons and variant review")
        for a in b["affiliations"]:
            if a["organization_key"]:
                a["organization_key"]=P+a["organization_key"][len(prefix):]
        for r,u,a in zip(rows,b["person_updates"],b["research_attempts"],strict=True):
            name=rows[r][0]
            a.update(query_text=f'"{name}": printed p. {page} row {r}; literal Army and contextual document review; '
                     "protected comparison, spelling variants and external source checks where available.",
                     query_variant_type="box743_documentary_review",rejection_reasons=rows[r][6],
                     candidate_sources_rejected=int((page,r) in {
                         (446,17),(446,46),(447,2),(447,4),(447,5),(447,6),(447,7),(447,9),
                         (447,13),(447,15),(447,16),(447,18),(447,19),(447,21),(447,22)}))
            u["archival_review_priority"],=db.execute("SELECT archival_review_priority FROM person_entities WHERE person_id=?",
                                                       (u["person_id"],)).fetchone()
            if u["identity_status"] in (PROB,AMB):
                u["archival_review_priority"]="high"
            if (page,r) in OCCUPATIONS:
                # The earlier codebook reading is carried forward with its original date.
                a["sources_reviewed"]-=1
        for doc in b["sources"]:
            suffix=doc["key"][len(prefix):]
            if suffix in ("b911codes","b912codes","b913codes"):
                doc["access_date"]=prior_item(old,"sources","army-codes-"+suffix[:4])["access_date"]
        revise(b,old,page,prefix)
        for k,v in b.items():
            if isinstance(v,list):
                base.setdefault(k,[]).extend(v)
            else:
                base[k]=v
    base.update(bundle_version=P+"v1",organizations=orgs)
    EvidenceBundle.model_validate(base)
    return base


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    for field,kind in (("database",Path),("army-zip",Path),("started",str),("completed",str),("output",Path)):
        parser.add_argument("--"+field,type=kind,required=field!="output",default=OUT if field=="output" else None)
    args=parser.parse_args()
    with closing(sqlite3.connect(args.database.resolve().as_uri()+"?mode=ro&immutable=1",uri=True)) as db:
        bundle=build(db,args.army_zip,args.started,args.completed)
    args.output.write_text(json.dumps(bundle,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
