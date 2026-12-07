"""Review the Box 734 cohort without moving or collapsing any index row."""

import argparse
from contextlib import closing
from datetime import datetime
import json
from pathlib import Path
import sqlite3

from oss_research.evidence import EvidenceBundle, _stable_id
from oss_research.sources.army_bulk import ARMY_BULK_SHA256, _tokens, _verified_scan, historical_entry_date
from oss_research.sources.army_name_leads import NameProbe, scan_name_leads_bounded
from scripts.compare_reviewed_army_fields import plan
from scripts.generate_batch1061_bundle import sources as official
from scripts.generate_batch1064_opening_bundle import A, B, ROOT, source
from scripts.generate_batch1163_page253_documentary import result
from scripts.generate_batch1166_page256_documentary import assemble
from scripts.generate_batch1270_access_resolutions import index_doc
from scripts.generate_batch1276_box527_recheck import ARCHIVE, C, existing_org
from scripts.generate_batch1280_box541_recheck import ARMY_ID
from scripts.generate_batch1388_box652_closeout import EARLY, ENTRY, OPEN, RES
from scripts.generate_batch1433_box697_closeout import H, ID, OCC, U, load_old
from scripts.generate_batch1464_box728_closeout import prior_item

BOX, DATE, P = 734, "2026-12-07", "b1470-box734-"
OUT = ROOT / f"research/evidence-box734-closeout_batch-1470_{DATE}.json"
CONFLICT, PREWAR, VERIFIED = "conflicting_sources", "documented_prewar_employer_found", "verified_employer_found"
TEMPORAL, CONFIRMED = "needs_temporal_review", "confirmed"
SPORBORG = ("The index's British Army note, Gazette full name and rank, and NARA decoration file identify Henry Nathan Sporborg. "
            "Slaughter and May and the Ministry of Economic Warfare precede his British SOE service; the OSS evidence documents Allied liaison, not OSS induction.")
SPRINGER = ("Castro's Marine Fisheries Review history and the Mote biography place the same Stewart Springer at Bass Biological Laboratory, "
            "Florida Marine Products and Shark Industries. Castro identifies him in a joint wartime project involving OSS; this does not supply a dated hiring action.")
SPRECHER = ("The museum interview and Barrett's biographical account identify Drexel Andreas Sprecher, the NLRB trial attorney "
            "who joined the Army and transferred to OSS in Algiers in 1944.")
SPRINGSTEEN = ("The distinctive full name, Army finance work and OSS service agree across the Library of Congress interview and the Indiana Historical Society guide. "
               "The guide documents student attendance and job papers, not an earlier university job.")
SPLAWSKI = ("Rows 39 and 40 carry the same nonshared protected field and link to one existing profile for Chester J Splawski. "
            "Both match one October 1941 Army intake; the second printed grade neither creates another enlistment nor dates his promotion.")
SQUATRITO = ("Exact protected fields support Rosario F Squatrito's index, Army and official wartime identity. A later account names a die-cutting employer; "
             "the contemporary Army card instead gives a longshore work category. Neither establishes the date or sequence of both civilian jobs.")

# Printed row, display name, prior queue status, identity, new queue status, decision, case-specific next action.
ROWS = {
    (441,36):("Joel T Spivey",OCC,H,OCC,"The nonshared exact field supports the June 1942 bartender category; a second literal card is not an employer or a second assignment.","Find a dated bar or restaurant employer and the first Army posting."),
    (441,37):("Price C Spivey",ARCHIVE,U,ID,"One literal Army return without a second independent marker is not this Price Spivey's confirmed file.","Compare the signed name and dated workplace or duty posting."),
    (441,38):("Robert D Splain",ARCHIVE,U,ID,"The padded comparison missed. The literal name gives no independent work or service bridge.","Compare signed protected field and a dated second identifier."),
    (441,40):("Chester J Splawski",OCC,H,OCC,SPLAWSKI,"Request both separately indexed records. Look for a named transport employer and a subsequent dated posting."),
    (441,41):("William Spoeleof",ARCHIVE,U,ARCHIVE,"The printed spelling and LT are verified but do not establish branch, earlier assignment or employer.","Check signed spelling, full forenames and branch or commissioning orders."),
    (441,42):("Evalea Spoesser",ARCHIVE,U,ARCHIVE,"The distinctive printed name is preserved without attributing a dated career from a name alone.","Find signed hiring papers and earlier employment particulars."),
    (441,43):("Carlton W Spohn",ARCHIVE,U,ID,"The earlier Coast Guard candidate lacks independently matching middle name or service details for this index row.","Compare branch, signed middle name and earliest dated posting."),
    (441,44):("John Spondike",OCC,H,OCC,"An exact nonshared Army card records a student category, which does not name a school or establish an academic term.","Check the school, dates and first duty assignment in the original file."),
    (441,45):("Chester L Spooner",CONFLICT,"conflicting",CONFLICT,"The exact protected comparison returns the materially different name Peter Messinger. The literal Spooner candidate does not resolve which protected reference is correct.","Compare the signed file and corrected protected field before accepting any intake, occupation or identity."),
    (441,46):("Henry N Sporborg",VERIFIED,CONFIRMED,VERIFIED,SPORBORG,"Seek dated firm departure and Ministry posting; do not mistake liaison or a U.S. decoration for U.S. OSS employment."),
    (442,1):("Leland M Spore",ARCHIVE,U,ARCHIVE,"The original initials and spelling supply no independently dated prior role.","Check full middle name and signed occupation on the original papers."),
    (442,2):("Edith W Spradley",ARCHIVE,U,ARCHIVE,"No corroborating work identifier was found in the reviewed index and earlier institutional work.","Check signed given and middle names and the earliest civil-service or private employment."),
    (442,3):("Jack H Spradlin",OCC,H,OCC,"The exact nonshared Army field corroborates the metal finishing category but does not name a workplace.","Compare plant or contractor documents and date the first duty assignment."),
    (442,4):("Albert I Spratt",OCC,H,OCC,"The exact nonshared card adds Jr to the index name and records a printing clerk grouping, not a newspaper or employer.","Verify the suffix and locate a printing or publishing employer independently."),
    (442,5):("Roland G Spratt",OCC,H,OCC,"The exact Army comparison identifies a clerical category, not a department or named employer.","Find the employing office and verify the first military posting."),
    (442,6):("Drexel A Sprecher",VERIFIED,CONFIRMED,VERIFIED,SPRECHER,"Find the 1944 transfer order and the effective date; keep government law work and study distinct."),
    (442,7):("Robert F Spreen",OCC,H,OCC,"The nonshared exact card identifies the accountant and auditor category, not a firm or certifying body.","Seek signed work history to identify a firm or agency and independent first assignment."),
    (442,8):("Rudolph Spreier",ARCHIVE,U,ID,"The comparison-only padded field missed and does not authorize adopting a different spelling or workplace.","Verify the signed spelling and original field before accepting candidates."),
    (442,9):("Chester F Sprimont",ARCHIVE,U,ARCHIVE,"The printed full given name and initial do not independently link a dated job or service record.","Check the signed middle name and dated work or duty evidence."),
    (442,10):("William W Spring",ARCHIVE,U,ID,"The common name and middle initial do not resolve a particular military or civilian identity.","Require two independent dated identifiers beyond the name."),
    (442,11):("Elsie S Springer",ARCHIVE,U,ARCHIVE,"The neighboring Springer entries provide no corroboration for Elsie S Springer's role.","Look for a signed application or dated appointment, not another Springer biography."),
    (442,12):("Stewart Springer",PREWAR,H,PREWAR,SPRINGER,"Locate a hiring record or dated first project assignment to resolve the exact transition from Shark Industries."),
    (442,13):("L P Springs",ARCHIVE,U,ID,"The printed initial-only name cannot be expanded from an uncorroborated namesake.","Use the signed full names and independently dated work or service."),
    (442,14):("Robert B Springsteen",VERIFIED,CONFIRMED,VERIFIED,SPRINGSTEEN,"Compare dated military orders and the Indiana Historical Society scrapbook's job papers with the oral testimony."),
    (442,15):("Harold A Sprinkle",ARCHIVE,U,ID,"The prior namesake military memorial lacks a dated second link to this indexed man.","Check the middle name, first posting, and pre-service occupation."),
    (442,16):("J M Sprouse",ARCHIVE,U,ID,"The two printed initials do not establish a full name or earlier career.","Request signed forenames and verified dated work or military branch."),
    (442,17):("Michael Sproveri",ARCHIVE,U,ID,"The exact field did not return an Army match. A previously recorded roster lead does not establish prior work or a confirmed identity.","Find the signed protected field and contemporaneous corroboration of rank or original posting."),
    (442,18):("Donald W Sprung",ARCHIVE,U,ID,"The exact field missed, so the case does not inherit a dated assignment from an uncorroborated name match.","Verify the original field and request a dated work or duty record."),
    (442,19):("Edwin A Sprunger",ARCHIVE,U,ARCHIVE,"The printed middle initial does not corroborate a named employer or earlier branch.","Check full signed name and contemporaneous employment or assignment papers."),
    (442,20):("Lester J Spry",ARCHIVE,U,ARCHIVE,"The printed name is recoverable, but a dated work role is not independently linked.","Check signed hiring or enlistment papers and a second identifying marker."),
    (442,21):("Enrico Squadra",TEMPORAL,H,TEMPORAL,"The 1943 federal listing supports a script-editing assignment in the Office of War Information. It neither dates the end of that assignment nor links this man to Squadrito or Squatrito.","Request a dated OWI personnel action and the first OSS assignment."),
    (442,22):("Nicholas C Squadrito",OCC,H,OCC,"The exact nonshared Army card supports the waiter category and the February 1941 intake. It does not name a restaurant.","Find contemporary civilian employer evidence; do not transfer Rosario Squatrito's job."),
    (442,23):("Rosario F Squatrito",CONFLICT,CONFIRMED,CONFLICT,SQUATRITO,"Compare contemporary company or union records and signed civilian work history. Preserve both leads while their dates and relationship remain unclear."),
    (442,24):("Phillip I Squillacioti",OCC,H,OCC,"The nonshared field, surname and middle initial support the Philip spelling variant. The card is a reserve event, and its purchasing category names no firm.","Seek the original signed forename, purchasing employer and dated activation."),
    (442,25):("Emerson T Squire",OCC,H,OCC,"The exact nonshared field supports a social and welfare worker category. No organization is named and the Emerson Squires filing remains distinct.","Find the employer and dated posting; compare the signed surname without merging by similarity."),
    (442,26):("Loren D Squire",ARCHIVE,U,ID,"The exact field missed. The printed grade is M/Sgt, but the grade cannot by itself link a dated earlier post or employer.","Compare the original field and service orders. Do not use the Emerson Squire finding."),
}

CARDS = {
    (441,36):("260642","221",ENTRY,"SPIVEY JOEL T","joel-t-spivey",903,"Bartenders",172),
    (441,40):("201041","736",ENTRY,"SPLAWSKI CHESTER J","chester-j-splawski",903,"Chauffeurs and drivers, bus, taxi, truck, and tractor",174),
    (441,44):("020443","992",ENTRY,"SPONDIKE JOHN","john-spondike",903,"Students",304),
    (442,3):("280942","677",ENTRY,"SPRADLIN JACK H","jack-h-spradlin",904,"Filers, grinders, buffers, and polishers (metal)",174),
    (442,4):("030641","110",ENTRY,"SPRATT ALBERT I JR","albert-i-spratt",904,"Printing and publishing clerks, not elsewhere classified",172),
    (442,5):("290443","137",ENTRY,"SPRATT ROLAND G","roland-g-spratt",904,"Stenographers and typists",172),
    (442,7):("090442","001",ENTRY,"SPREEN ROBERT F","robert-f-spreen",904,"Accountants and auditors",170),
    (442,22):("250241","227",ENTRY,"SQUADRITO NICHOLAS C","nicholas-c-squadrito",904,"Waiters and waitresses, except private family",172),
    (442,23):("261042","747",ENTRY,"SQUATRITO ROSARIO F","rosario-f-squatrito",904,"Longshoremen and stevedores",174),
    (442,24):("040942","091",RES,"SQUILLACIOTI PHILIP I","phillip-i-squillacioti",905,"Purchasing agents and buyers, not elsewhere classified",171),
    (442,25):("090442","027",ENTRY,"SQUIRE EMERSON T","emerson-t-squire",905,"Social and welfare workers",170),
}
OTHER = (441,45)
PADDED = {(441,38),(442,6),(442,8),(442,14)}
MISSES = PADDED | {(442,17),(442,18),(442,26)}
LITERAL = dict.fromkeys(((441,36),(441,37),(441,38),(441,40),(441,44),(441,45),
                         (442,3),(442,5),(442,6),(442,7),(442,14),(442,22),(442,23),(442,25)),1)
LITERAL.update({(441,36):2,(441,44):2})
RANKS = {(441,40):"T/Sgt",(441,41):"LT",(442,7):"T/Sgt",(442,14):"Lt",(442,17):"T/4",
         (442,23):"T/5",(442,24):"T/5",(442,26):"M/Sgt"}


def verify(db, archive):
    rows = db.execute("""SELECT s.source_page,s.source_row_number,p.display_name,coalesce(s.rank_raw,''),
            coalesce(s.notes_raw,''),s.archive_location,s.last_name,s.first_name,s.middle_name_or_initial,
            s.suffix,coalesce(s.serial_number_normalized,''),s.source_record_id,p.person_id
            FROM source_records s JOIN person_source_links l USING(source_record_id) JOIN person_entities p USING(person_id)
            WHERE s.box_number=? ORDER BY 1,2""",(BOX,)).fetchall()
    assert [tuple(v)[:6] for v in rows] == [
        (*key,value[0],RANKS.get(key,""),"Br. Army" if key==(441,46) else "","230/86/41/02") for key,value in ROWS.items()
    ]
    assert len(rows)==len({r[-1] for r in rows})==36
    compare_row = next(r for r in rows if tuple(r[:2])==(441,40))
    previous = db.execute("""SELECT s.serial_number_normalized,l.person_id,s.box_number FROM source_records s
        JOIN person_source_links l USING(source_record_id) WHERE s.source_page=441 AND s.source_row_number=39""").fetchone()
    assert tuple(previous)==(compare_row[-3],compare_row[-1],733) and compare_row[-3]
    plans,diags = plan(db,441,442,True)
    ids = {tuple(r[-2:]):tuple(r[:2]) for r in rows if tuple(r[-2:]) in diags}
    assert set(ids.values())==set(CARDS)|MISSES|{OTHER}
    for ids_key, key in ids.items():
        assert not diags[ids_key]["shared_identifier"]
        assert diags[ids_key]["comparison_basis"]==("seven_digit_zero_padded_lead" if key in PADDED else "exact_eight_digit")
    observed = {}
    for item in _verified_scan(archive,plans,ARMY_BULK_SHA256)[0]:
        if (key:=ids.get((item.source_record_id,item.person_id))) is not None:
            assert key not in observed
            observed[key]=(item.entry_date_code,item.occupation_code,item.card_layout,item.army_name,item.alignment)
    assert observed==({k:(*v[:4],"name_conflict" if k==(442,24) else "name_agrees") for k,v in CARDS.items()}
                      |{OTHER:("200242","635",ENTRY,"MESSINGER PETER","name_conflict")})
    literal={}
    for start in range(0,len(rows),12):
        probes={(*row[:2],):NameProbe(tuple(_tokens(" ".join(filter(None,row[6:10])))),row[-3],True)
                for row in rows[start:start+12]}
        literal.update({k:(len(h.leads),h.saturated) for k,h in scan_name_leads_bounded(archive,probes).items()
                        if h.leads or h.saturated})
    assert literal=={k:(n,False) for k,n in LITERAL.items()}


OLD_SOURCES = {
    "nara":"nara-sporborg-decoration-b903","gazette":"gazette-sporborg-b903","ports":"portsmouth-sporborg-b903",
    "jackson":"jackson-sprecher-b904","ushmm":"ushmm-sprecher-b904","mote":"mote-springer-b904",
    "loc":"loc-springsteen-b904","ihs":"ihs-springsteen-b904","war":"loc-nuremberg-squatrito-b904",
    "press":"repubblica-squatrito-b904","register":"govinfo-owi-b904",
}
CASTRO = "https://spo.nmfs.noaa.gov/sites/default/files/pdf-content/mfr7541.pdf"
ODNB = "https://doi.org/10.1093/ref:odnb/31711"


def documents(old):
    idx,army,technical,codes=official()
    docs=[dict(index_doc(idx,P,441,36,BOX),locator="Box 734; printed p. 441, rows 36–38 and 40–46; p. 442, rows 1–26. Protected fields withheld."),
          dict(army,key=P+"army",locator="Box 734 exact and bounded comparison-only leads; protected fields withheld."),
          dict(technical,key=P+"technical",locator="PDF images 44–46; enlistment and reserve card layouts.")]
    docs.extend(dict(codes,key=P+f"code{n}",stable_url=codes["stable_url"]+f"#page={n}",
                     locator=f"PDF image {n}; historical Army civilian occupation codes.") for n in (170,171,172,174,304))
    docs.extend(dict(prior_item(old,"sources",key),key=P+k) for k,key in OLD_SOURCES.items())
    for doc in docs:
        if doc["key"]==P+"ihs":
            doc.update(archival_identifier="M 0884; Box 1",author_creator="Paul Brockman",
                       publication_record_date="2006-09",locator="Guide p. 2; business degree and description of 1940–1942 job papers")
        if doc["key"]==P+"mote":
            doc.update(title="Life History Notes on Stewart Springer",author_creator="George H. Burgess",
                       locator="Stewart Springer: Discovering Sharks, printed pp. 4–5; career chronology")
    docs.extend([
        source(P+"foot",ODNB,"Sporborg, Henry Nathan (1905–1985), banker and intelligence officer","M. R. D. Foot",
               "Oxford Dictionary of National Biography","2004-09-23","Public extract; law practice and early wartime appointments",C),
        source(P+"castro",CASTRO+"#page=18","Historical Knowledge of Sharks: Ancient Science, Earliest American Encounters and American Science, Fisheries, and Utilization",
               "José I. Castro","Marine Fisheries Review / NOAA","2013","Printed pp. 17–21; Bass Laboratory, both commercial firms and the wartime project",C),
        source(P+"acs","https://doi.org/10.1021/ie50410a022","Vitamin A in Shark Liver Oils","Stewart Springer and Price M. French",
               "Industrial & Engineering Chemistry","1944-02","Vol. 36 no. 2, pp. 190–191; contemporary authorship; affiliation reproduced in Castro",C),
        dict(source(P+"transcript","https://tile.loc.gov/storage-services/service/vhp/0234/023487/sr0001.xml",
                    "Robert B. Springsteen interview, Part 1 transcript","Robert B. Springsteen",
                    "Veterans History Project, Library of Congress","2004",
                    "Part 1; civilian work after graduation, Army war-bond duty, fiscal course and first OSS reporting date",B),
             archival_identifier="AFC/2001/001/23487; sr0001.xml"),
    ])
    return docs


def orgs(db):
    def hist(k,n,s,t,city,region,country,notes):
        return dict(key=P+k,canonical_name=n,historical_name=n,sector=s,organization_type=t,city=city,state_or_region=region,
                    country=country,normalization_notes=notes)
    return [
        existing_org(db,P+"army-org",ARMY_ID),
        existing_org(db,P+"lse","ea227c05-abaf-5521-8a6e-1e6cbceeabf6"),
        existing_org(db,P+"wisconsin","887835f0-4cc0-571a-80db-c01301e96130"),
        existing_org(db,P+"law","3d1888ab-d78e-5a6c-a6f9-b517448ae986"),
        hist("mew","Ministry of Economic Warfare","federal_government","wartime ministry","London",None,"United Kingdom","British wartime ministry. The link to SOE is institutional, not a U.S. OSS appointment."),
        hist("marine","Florida Marine Products","business_and_industry","commercial fishery","Islamorada","Florida","United States","Commercial fishery; separate from Shark Industries and petroleum employers."),
        hist("shark","Shark Industries, Inc.","business_and_industry","commercial fishery","Hialeah","Florida","United States","Commercial fishery; the documented 1944 Borden acquisition does not rename the earlier employer."),
        hist("plant","Indianapolis Activated Sludge Plant","state_or_local_government","municipal wastewater facility",
             "Indianapolis","Indiana","United States","The biography names the facility; employing department and hire dates not given."),
        hist("valpo","Valparaiso University","academia_and_research","university","Valparaiso","Indiana","United States","IHS documents prewar student status separately from employment after military service."),
        hist("warbond","U.S. Army war bond division (Chicago)","military","Army finance office",
             "Chicago","Illinois","United States","Descriptive name from Springsteen's interview; formal unit title and numbered designation unverified."),
    ]


def roles(key):
    if key==(441,46):
        return [
            result("mew","Ministry of Economic Warfare","Wartime government work","government_assignment","high",C,
                   "Early in the war, before move to SOE; exact dates unknown",EARLY,
                   "Foot and Venner place Sporborg at the Ministry of Economic Warfare before he moved to SOE.",
                   "No position title or effective date is documented for the ministry assignment.",("foot","ports"),location=("London",None,"United Kingdom")),
        ]
    if key==(442,6):
        return [
            result("wisconsin","University of Wisconsin","Undergraduate student","student","high",B,
                   "Degree in 1934 as reported by Barrett; attendance interval not fixed",EARLY,
                   "The museum records study at Wisconsin and Barrett reports a 1934 graduation.",
                   "Educational affiliation only.",("ushmm","jackson"),end="1934"),
            result("lse","London School of Economics","Student","student","high",B,
                   "One academic year after Wisconsin and before Harvard",EARLY,
                   "Barrett places a year at the London School of Economics after Sprecher's Wisconsin degree.",
                   "This is study and not employment.",("jackson","ushmm"),location=("London",None,"United Kingdom")),
            result("law","Harvard Law School","Law student","student","high",B,
                   "Law degree by 1938; dates of attendance not used here",EARLY,
                   "The museum and Barrett place Harvard Law School before NLRB employment beginning in 1938.",
                   "A law degree and moot court participation do not make the law school an employer.",("ushmm","jackson"),end="1938"),
        ]
    if key==(442,12):
        return [
            result("plant","Indianapolis Activated Sludge Plant","Chemistry technician","employment","high",C,
                   "About one year before the move to Biloxi in 1929",EARLY,
                   "Burgess gives the plant name and job; Castro corroborates the year of chemistry-technician work before the move to Biloxi.",
                   "This earlier workplace does not bear on the exact OSS transition.",("mote",),("castro",),location=("Indianapolis","Indiana","United States")),
            result("marine","Florida Marine Products","Manager","employment","high",C,
                   "Began in 1940; operation lasted about one year in the Mote account",EARLY,
                   "Castro and the Mote biography place Springer in charge of Florida Marine Products after his 1940 move from the Bass lab.",
                   "This earlier employer is not presented as the immediate OSS predecessor.",("castro","mote"),start="1940",location=("Islamorada","Florida","United States")),
            result("shark","Shark Industries","Assistant manager","employment","high",C,
                   "After Florida Marine Products and before wartime government project; exact employment dates unknown",EARLY,
                   "The Mote biography places Springer at Shark Industries before he was called to the wartime project. Castro and the 1944 article corroborate his association.",
                   "The date of the first OSS project appointment is unknown, and the later publication affiliation does not settle the departure date.",
                   ("mote","castro"),("acs",),location=(None,"Florida","United States")),
        ]
    if key==(442,14):
        return [
            result("valpo","Valparaiso University","Undergraduate student in business","student","high",B,
                   "Student from 1936 to 1940 according to the finding aid",EARLY,
                   "The Indiana Historical Society finding aid documents attendance from 1936 to 1940 and a business degree in 1940.",
                   "Postwar work at Valparaiso University does not establish employment before Army service.",("ihs",),start="1936",end="1940",location=("Valparaiso","Indiana","United States")),
            result("warbond","war bond division in Chicago","Temporary Army war-bond duty","military_assignment","high",B,
                   "After commissioning and before advanced fiscal instruction; exact dates unknown",EARLY,
                   "Springsteen recalls temporary assignment to the Army war-bond division in Chicago after commissioning.",
                   "He returned to Duke for further Army fiscal instruction before he reported to OSS.",("transcript",),("ihs",),location=("Chicago","Illinois","United States")),
        ]
    if key not in CARDS or key==(441,40):
        return []
    date,_,layout,*_=CARDS[key]
    when=historical_entry_date(date)
    reserve = layout==RES
    return [result("army-org","U.S. Army","Enlisted reserve record; activation not established" if reserve else "Army intake; first posting not established",
                   "military_assignment","high",A,"Dated Army-card event; exact duty dates unknown",
                   EARLY if key in {(442,4),(442,22)} else OPEN,
                   f"The reviewed card dates {'a reserve event' if reserve else 'Army intake'} to {when}.",
                   "This record establishes neither first active duty nor the date of OSS appointment.",("army","technical"),start=when)]


def revise(b,old,db):
    def add(table,key,**changes):
        values=prior_item(old,table,key)
        if table=="affiliations" and "organization_key" not in changes:
            org,=db.execute("SELECT organization_id FROM affiliations WHERE affiliation_id=?",(_stable_id("affiliation",key),)).fetchone()
            if org:
                linked=P+"retained-"+org
                if not any(o["key"]==linked for o in b["organizations"]):
                    b["organizations"].append(existing_org(db,linked,org))
                changes["organization_key"]=linked
        b[table].append(dict(values,**changes))

    def links(*keys):
        return [dict(source_key=P+k) for k in keys]

    for key,(raw,_,layout,_,slug,batch,label,page) in CARDS.items():
        if key==(441,40):  # Supplement the shared profile's review; do not reapply an older version of its occupation.
            continue
        when=historical_entry_date(raw)
        timing=f"The {when} date belongs to the Army {'reserve event' if layout==RES else 'intake'}, not to a civilian job or its end."
        add("affiliations",f"{slug}-occupation-b{batch}",start_date=None,end_date=None,organization_key=None,
            immediate_pre_oss=False,last_civilian_pre_service=False,pre_oss_temporal_basis=OPEN,
            research_notes=timing,date_precision=f"Army card dated {when}; civilian dates unknown")
        add("claims",f"occupation-{slug}-b{batch}",claim_text=f"The {when} Army record gives the civilian category {label.lower()}.",
            evidence_excerpt=None,evidence_paraphrase="The reviewed Army card and historical classification list establish the category, not a specific employer.",
            identity_match_assessment=ROWS[key][4],match_notes=ROWS[key][4],temporal_assessment=timing,sources=links("army",f"code{page}"))
    note="An OSS decoration record identifies Sporborg as SOE Vice-Chief in a British liaison capacity. It does not document any U.S. OSS appointment."
    add("affiliations","henry-sporborg-soe-b903",start_date="1940",immediate_pre_oss=False,pre_oss_temporal_basis=OPEN,
        date_precision="SOE work from 1940; OSS relationship is Allied liaison",research_notes=note)
    add("claims","immediate-henry-sporborg-soe-b903",claim_type="other_pre_oss_affiliation",claim_text=note,
        evidence_excerpt=None,evidence_paraphrase=note,identity_match_assessment=SPORBORG,
        temporal_assessment="British SOE service and OSS liaison; no transition into OSS employment established.",
        match_notes=SPORBORG,sources=links("nara","foot","ports","gazette"))
    note="Foot identifies Sporborg as a partner from 1935 and places his firm practice before early-war government service. No precise date of leaving the firm is documented."
    add("affiliations","henry-sporborg-slaughter-may-b903",start_date="1935",end_date=None,claim_confidence="high",publication_status="published",
        source_quality=C,date_precision="Partner by 1935, before early-war Ministry of Economic Warfare work",research_notes=note)
    add("claims","last-civilian-henry-sporborg-slaughter-may-b903",claim_text="Sporborg was a partner at Slaughter and May before his wartime government work.",
        evidence_excerpt=None,evidence_paraphrase=note,identity_match_assessment=SPORBORG,match_notes=SPORBORG,
        source_quality=C,claim_confidence="high",publication_status="published",
        temporal_assessment=note,sources=links("foot","ports"))
    note="Barrett identifies the Army Inspector General's Department assignment from 1942, followed by work in North Africa and a 1944 transfer to OSS in Algiers. No transfer order date is given."
    add("affiliations","drexel-sprecher-us-army-b904",role_title="Enlisted soldier, including Inspector General's Department duty",
        date_precision="Army service from 1942; OSS transfer in 1944, precise date unknown",research_notes=note)
    add("claims","immediate-drexel-sprecher-army-b904",claim_text=note,evidence_excerpt=None,evidence_paraphrase=note,
        identity_match_assessment=SPRECHER,match_notes=SPRECHER,temporal_assessment=note,sources=links("jackson","ushmm"))
    note="Springsteen describes temporary war-bond duty, an advanced Army fiscal course at Duke University, then reporting to OSS in Washington on April 20, 1944. Training at Duke is not civilian employment or a discharge from the Army."
    add("affiliations","robert-springsteen-us-army-b904",date_precision="Army entry May 1942; reported to OSS April 20, 1944",
        role_title="Army finance officer; advanced fiscal instruction at Duke University",research_notes=note)
    add("claims","immediate-robert-springsteen-army-b904",claim_text=note,evidence_excerpt=None,evidence_paraphrase=note,
        identity_match_assessment=SPRINGSTEEN,match_notes=SPRINGSTEEN,
        temporal_assessment="April 20 is the reported first day at OSS, not a date of Army separation.",sources=links("transcript","ihs"))
    note="The reported employment and Army occupation may refer to different jobs. Their order and the last civilian employer are not independently established."
    add("affiliations","rosario-squatrito-superior-die-b904",end_date=None,last_civilian_pre_service=False,pre_oss_temporal_basis=OPEN,
        date_precision="Reported before Army service; tenure unverified",research_notes=note)
    add("claims","last-civilian-rosario-squatrito-b904",claim_type="other_pre_oss_affiliation",evidence_excerpt=None,
        claim_text="A later account names Superior Die Cutting as a civilian employer; the last job before enlistment remains unsettled.",
        evidence_paraphrase=note,identity_match_assessment=SQUATRITO,temporal_assessment=note,match_notes=note,sources=links("press","army"))
    add("affiliations","enrico-squadra-owi-b904",end_date=None,date_precision="Listed in 1943; start and end dates unknown",
        start_date=None,research_notes=ROWS[(442,21)][4])
    add("claims","other-enrico-squadra-owi-b904",evidence_excerpt=None,temporal_assessment=ROWS[(442,21)][4],sources=links("register"))


def build(db,archive,started,completed):
    if datetime.fromisoformat(started)>datetime.fromisoformat(completed):
        raise ValueError("Review completion precedes start.")
    db.row_factory=sqlite3.Row
    verify(db,archive)
    old=[load_old(n) for n in (
        "evidence-page441-spiro-to-sporborg-review_batch-903_2026-10-25.json",
        "evidence-page442-spore-to-squatrito-review_batch-904_2026-10-25.json",
        "evidence-page442-squillacioti-to-st-sauveur-review_batch-905_2026-10-25.json")]
    extra={(441,46):("foot","ports","nara","gazette"),(442,6):("jackson","ushmm"),(442,12):("castro","acs","mote"),
           (442,14):("loc","ihs","transcript"),(442,21):("register",),(442,23):("war","press")}
    variants={(441,46):["Harry Sporborg","Henry Nathan Sporborg"],(442,6):["Drexel Andreas Sprecher"],
              (442,4):["Albert I Spratt Jr"],(442,24):["Philip I Squillacioti"]}
    docs, organizations=documents(old),orgs(db)
    bundles=[]
    for page in (441,442):
        cases={k[1]:(name,BOX,{(441,40):2,(442,3):16}.get(k,1),identity,status,match,follow,k)
               for k,(name,prior,identity,status,match,follow) in ROWS.items() if k[0]==page}
        prepared={r:(name,BOX,ROWS[k][1],n,identity,status,variants.get(k),match,f"Box {BOX}: {follow}",
                     ("army",*extra.get(k,())),roles(k)) for r,(name,_,n,identity,status,match,follow,k) in cases.items()}
        page_bundle=assemble(db,started,completed,docs,organizations,prepared,prefix=P,
                             reviewer="Before OSS: Box 734 documentary and career chronology review",page=page,access_date=DATE)
        for r,u,a in zip(cases,page_bundle["person_updates"],page_bundle["research_attempts"],strict=True):
            name,_,_,_,_,match,_,k=cases[r]
            a.update(query_variant_type="box734_documentary_review",
                     query_text=f'"{name}": printed p. {page} row {r}; Army comparisons and review of prior work, service, and identity evidence.',
                     rejection_reasons=match,candidate_sources_rejected=max(0,LITERAL.get(k,0)-int(k in CARDS))+int(k==OTHER))
            u["archival_review_priority"],=db.execute("SELECT archival_review_priority FROM person_entities WHERE person_id=?",(u["person_id"],)).fetchone()
        bundles.append(page_bundle)
    b,second=bundles
    for k in ("affiliations","claims","person_updates","research_attempts"):
        b[k].extend(second[k])
    revise(b,old,db)
    return b


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    for field,kind in (("database",Path),("army-zip",Path),("started",str),("completed",str),("output",Path)):
        parser.add_argument("--"+field,type=kind,required=field!="output",default=OUT if field=="output" else None)
    args=parser.parse_args()
    with closing(sqlite3.connect(args.database.resolve().as_uri()+"?mode=ro&immutable=1",uri=True)) as db:
        bundle=build(db,args.army_zip,args.started,args.completed)
    EvidenceBundle.model_validate(bundle)
    args.output.write_text(json.dumps(bundle,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
