"""Recheck Box 715, preserving the difference between employment, credits, and military assignment."""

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
from scripts.generate_batch1388_box652_closeout import EARLY, ENTRY, OPEN, RES
from scripts.generate_batch1433_box697_closeout import H, ID, OCC, U, VER, load_old

BOX, PAGE, DATE, P = 715, 430, "2026-12-06", "b1451-box715-p430-"
OUT = ROOT / f"research/evidence-box715-closeout_batch-1451_{DATE}.json"
SINGLAUB, SIODMAK, SIORIS, SIRAGUSA, SIRICO = 11, 18, 19, 22, 23
PREWAR = "documented_prewar_employer_found"
SIODMAK_ID = ("The distinctive Curt Siodmak name on the index matches the institutional record of Kurt/Curt Siodmak's "
              "screenwriting and OSS service, and the AFI catalogs agree on the credited working name.")
SINGLAUB_ID = ("The index name and middle initial match the Army's account of his departure from UCLA, commission, "
              "and November 1943 OSS recruitment. His own interview identifies the unit from which he was approached.")
SIORIS_ID = ("The index prints Aristole; the exact nonshared protected field, surname, and middle initial match "
             "the Army card, which spells the given name Aristotle. Preserve both forms; the card does not name a brokerage.")
SIRAGUSA_ID = ("The distinctive indexed name agrees with the Justice Department-held Illinois report and the DEA Museum's "
              "account of his two agencies, while a NARA-held memorandum dates his OSS assignment. The Navy commission and "
              "Bureau detachment dates remain unverified.")
FBN_NARRATIVE = ("The Illinois report and DEA Museum describe the 1939 transfer to the Bureau. This is his last "
                 "documented civilian agency before wartime OSS/naval service, not a demonstrated direct transfer or a "
                 "dated end to Bureau employment.")

ROWS = {
    5: ("Nick A Sineveck",1,H,ARCHIVE,TEMPORAL,"The exact Army comparison records a welding and flame-cutting category. It does not name an employer or date the first COI or OSS role.","Find the named shop and first orders or appointment.",()),
    6: ("David Sing",1,H,ARCHIVE,TEMPORAL,"The exact Army card records student status but not a school, education level, employer, or OSS appointment.","Find the school or work history and verify the timing of the first assignment.",()),
    7: ("Irving Singer",1,U,ARCHIVE,ID,"Multiple literal Army leads have no protected linkage. Neither the name alone nor a later biography identifies this filing's earlier work.","Compare a signed name and at least two corroborating identifiers before assigning an occupation.",()),
    8: ("Loren A Singer",1,H,ARCHIVE,TEMPORAL,"The exact Army card records student status and Army intake. A matching obituary chronology describes high school before Army entry and Yale training after OSS selection; Yale was not the pre-service employer or school.","Obtain the original high-school or career record and the first dated OSS appointment.",("loren",)),
    9: ("Martin Singer",1,H,ARCHIVE,TEMPORAL,"The exact Army card records a broad professional occupational grouping without identifying any profession or employer. Martin R Singer is a separate filing.","Find the specified profession, workplace, and first service orders.",()),
    10: ("Martin R Singer",1,U,ARCHIVE,ID,"The additional middle initial is preserved. No independent documentary identifier links this filing with Martin Singer or establishes a dated role.","Find a signed full name and first assignment; do not copy the other Martin Singer's card.",()),
    SINGLAUB: ("John K Singlaub",2,H,VER,VER,SINGLAUB_ID,"Locate the original posting and transfer orders; do not infer a UCLA degree or civilian employment.",("army-tribute","singlaub-interview","singlaub-army")),
    12: ("Ada L Singleton",1,U,ARCHIVE,ARCHIVE,"The initialized, unranked filing does not corroborate a named civilian employer in the reviewed sources.","Request the signed work statement and earliest appointment.",()),
    13: ("Henry E Singleton",1,U,ARCHIVE,ID,"A literal Army lead lacks an independent identifier. Later business biographies do not document this filing's pre-OSS work.","Check the original identifying field and obtain independent service and work records.",()),
    14: ("Ira C Singleton",1,U,ARCHIVE,ARCHIVE,"The padded protected comparison failed. No reliable dated employer or earlier assignment was connected to the initialized name.","Request the signed name, dated work history and first appointment.",()),
    15: ("Louis J Singleton",1,H,ARCHIVE,TEMPORAL,"The exact Army comparison documents the motor-vehicle mechanic and repair grouping, not a named garage or military specialty.","Locate the employer and original first assignment or transfer orders.",()),
    16: ("Zella L Singleton",1,U,ARCHIVE,ARCHIVE,"The distinctive indexed name alone does not tie a documented workplace to this wartime filing.","Find the signed name and dated civilian or wartime appointment.",()),
    17: ("Helene V Sinnott",1,U,ARCHIVE,ARCHIVE,"Similar given-name spellings do not establish an identity or employment. The indexed spelling is preserved.","Retrieve the signed name and work statement and verify the first appointment.",()),
    SIODMAK: ("Curt Siodmak",1,H,OCC,PREWAR,SIODMAK_ID,"Find a studio contract and OSS appointment to establish the last civilian and immediate predecessors; do not conflate film credits with contracts.",("filmportal","kinemathek","universal-wolf","universal-invisible","rko-afi","siodmak-interview")),
    SIORIS: ("Aristole J Sioris",1,H,ARCHIVE,TEMPORAL,SIORIS_ID,"Look for the original occupation statement, any named brokerage and dated service/assignment orders.",()),
    20: ("John J Sipos",1,U,ARCHIVE,ID,"The literal Army lead cannot be tied to this initialized filing through another identifier or dated work evidence.","Check the signed full name and original military and civilian history.",()),
    21: ("Sterling E Sippola",1,H,ARCHIVE,TEMPORAL,"The exact card is an Enlisted Reserve Corps event. Its civilian power-station category does not name a utility or date active service.","Identify the plant and check activation and OSS assignment orders.",()),
    SIRAGUSA: ("Charles Siragusa",1,H,VER,VER,SIRAGUSA_ID,"Seek Navy commission and federal detachment records to determine the immediate pre-OSS status.",("illinois","dea","cia")),
    SIRICO: ("Angelo Sirico",1,H,ARCHIVE,TEMPORAL,"The nonshared exact Army card agrees with the name and dates intake. Its miscellaneous civilian code cannot identify an actionable trade or a workplace. The wartime citation corroborates the indexed name and T/5 grade, not intake rank or earlier work.","Find the signed civilian employment statement and dated first service orders.",("sirico-award","code175")),
    24: ("Anne Sirotenko",1,U,ARCHIVE,ARCHIVE,"No dated workplace in the reviewed name and spelling searches is securely linked to this filing.","Verify signed spelling and the original prior-work and acceptance statements.",()),
    25: ("Anthony Sirtaut",3,H,ARCHIVE,TEMPORAL,"The exact Army card records a general-office clerk grouping. A later banking-period reference does not prove the 1943 employer, industry, or continuity of employment.","Find the office name in a dated record and check first military and OSS orders.",()),
    26: ("Fidencio Sisneros",1,H,ARCHIVE,TEMPORAL,"The exact Army card records the general-farm-hands grouping. The card does not name a farm, landowner, or employer.","Obtain the original occupation statement and dated Army and OSS assignment orders.",()),
    27: ("Yvette Sisselman",1,U,ARCHIVE,ARCHIVE,"A later same-name biographical lead did not establish a protected or independently corroborated OSS linkage and pre-OSS workplace.","Retrieve the signed work statement and the first appointment; do not copy later biographical details.",()),
}

# Identifiers are compared in memory, never included in the generator or evidence.
CARDS = {
    5: ("150941","685",ENTRY,174,"Welders and flame cutters","unknown"),
    6: ("050343","992",ENTRY,304,"Student category; school not identified","student"),
    8: ("220243","992",ENTRY,304,"Student category; school not identified","student"),
    9: ("250942","039",ENTRY,171,"Professional occupations, not elsewhere classified","unknown"),
    15: ("300343","781",ENTRY,175,"Motor-vehicle mechanics and repair workers","unknown"),
    SIORIS: ("260243","165",ENTRY,171,"Stock and bond sales","unknown"),
    21: ("280742","551",RES,174,"Power station operators","unknown"),
    SIRICO: ("271042","789",ENTRY,None,None,None),
    25: ("140443","105",ENTRY,171,"General office clerks","unknown"),
    26: ("100744","316",ENTRY,172,"Farm hands, general farms","unknown"),
}
LITERALS = {6:1,7:16,8:1,9:4,13:1,15:1,20:1,21:1,22:2,23:1,25:1,26:1}
PADDED = {14}


def verify(db, archive):
    rows = db.execute("""SELECT source_page,source_row_number,display_name,coalesce(rank_raw,''),coalesce(notes_raw,''),
        archive_location,last_name,first_name,middle_name_or_initial,suffix,coalesce(serial_number_normalized,'')
        FROM source_records WHERE box_number=? ORDER BY 1,2""",(BOX,)).fetchall()
    assert [tuple(row)[:6] for row in rows]==[
        (PAGE,r,d[0],{23:"T/5",25:"PFC"}.get(r,""),"","230/86/40/07") for r,d in ROWS.items()]
    ids, diag = plan(db,PAGE,PAGE,True)
    selected = {key:row["row"] for key,row in diag.items() if row["row"] in ROWS}
    assert len(selected)==11 and set(selected.values())==CARDS.keys() | PADDED
    assert all(not diag[k]["shared_identifier"] and diag[k]["comparison_basis"]==(
        "seven_digit_zero_padded_lead" if r in PADDED else "exact_eight_digit") for k,r in selected.items())
    observed = {}
    for card in _verified_scan(archive,ids,ARMY_BULK_SHA256)[0]:
        r = selected.get((card.source_record_id,card.person_id))
        if r:
            assert r not in observed
            observed[r] = (card.alignment,card.entry_date_code,card.occupation_code,card.card_layout)
            if r==SIORIS:
                assert tuple(_tokens(card.army_name))==("SIORIS","ARISTOTLE","J")
    assert observed == {r:("name_conflict" if r==SIORIS else "name_agrees",dt,code,layout)
                        for r,(dt,code,layout,*_) in CARDS.items()}
    counts = {}
    for i in range(0,len(rows),12):
        probes = {str(r):NameProbe(tuple(_tokens(" ".join(filter(None,(s,f,m,x))))),v,True)
                  for _,r,_,_,_,_,s,f,m,x,v in rows[i:i+12]}
        for k,hits in scan_name_leads_bounded(archive,probes).items():
            assert not hits.saturated
            if hits.leads:
                counts[int(k)] = len(hits.leads)
    assert counts==LITERALS


def roles(r):
    if r==SINGLAUB:
        return [
            result("ucla","University of California in Los Angeles","Student and Army ROTC participant","student","high",B,
                   "Departure year recorded; no degree or start year established",EARLY,
                   "John K Singlaub left UCLA in 1943. The published interview's introduction identifies him as a UCLA Army ROTC participant.",
                   "Education, not employment; the Army chronology puts his commission, training and OSS recruitment after study.",
                   ("army-tribute","singlaub-interview"),end="1943",location=("Los Angeles","California","United States")),
            result("army","U.S. Army Reserve","Infantry second lieutenant, U.S. Army Reserve","military_assignment","high",B,
                   "Commission year; original orders not inspected",EARLY,
                   "Army history dates Singlaub's Army Reserve commission as an infantry second lieutenant to 1943.",
                   "Commission and training preceded the November 1943 recruitment. Neither event dates arrival at the later regiment.",
                   ("army-tribute",),("singlaub-interview","singlaub-army"),start="1943"),
        ]
    if r==SIODMAK:
        return [
            result("elstree","British International Studios","Temporary studio position; title not documented","employment","high",B,
                   "Year of hire; end date and duties not reported",EARLY,
                   "The German Film Institute reports that Curt Siodmak obtained a temporary job at British International Studios in Elstree in 1933.",
                   "The named studio job precedes his 1943 OSS service by roughly a decade; it is not the immediate or last civilian employer.",
                   ("filmportal",),("kinemathek",),start="1933",location=("Elstree","Hertfordshire","United Kingdom"),field="named"),
            result("gaumont","Gaumont-British","Commissioned writer, The Tunnel","professional_affiliation","high",B,
                   "Film released in 1935; commission date not stated",EARLY,
                   "The German Film Institute reports that Michael Balcon of Gaumont-British commissioned Siodmak to adapt The Tunnel.",
                   "Writing for a film does not establish payroll employment. The film appeared in 1935, before OSS service.",
                   ("filmportal",),("kinemathek",)),
            result("universal","Universal Pictures Company, Inc.","Screen credits for The Invisible Man Returns and The Wolf Man",
                   "professional_affiliation","high",B,"Release years, not a continuous contract",EARLY,
                   "AFI credits Siodmak with writing work on Universal's 1940 The Invisible Man Returns and 1941 The Wolf Man.",
                   "The credits predate OSS but establish neither payroll status nor continuous tenure with the studio.",
                   ("universal-invisible","universal-wolf"),("filmportal",),location=(None,None,"United States")),
        ]
    if r==SIRAGUSA:
        return [result("nyu","New York University","Student; B.S. in Education reported","student","medium",A,
            "Degree year and attendance dates not supplied",EARLY,
            "The Illinois commission's retrospective places Siragusa's New York University degree before his entry into government service.",
            "Likely before entry into INS in 1935; no registrar record or exact academic dates were inspected. Attendance is not employment.",
            ("illinois",),("dea",),location=("New York","New York","United States"))]
    if r not in CARDS:
        return []
    dt,_,layout,page,label,kind = CARDS[r]
    date = historical_entry_date(dt)
    event = "Enlisted Reserve Corps entry" if layout==RES else "Army intake"
    timing = ("This Army event predates the formal June 1942 OSS formation; it does not establish his relation to the earlier COI."
              if r==5 else "This is a reserve record, not a date of activation, permanent posting or OSS transfer."
              if layout==RES else "The dated Army event is not proof of the first posting or a date of OSS recruitment or transfer.")
    out = [result("army","U.S. Army",f"{event}; first posting not established","military_assignment","high",A,
                  "Army card event only",OPEN,f"The name-and-reference linked card dates the {event} event to {date}.",
                  timing,("army","tech"),("chronology",) if r==5 else ("sirico-award",) if r==SIRICO else (),start=date)]
    if label:
        out.append(result(None,None,label,kind,"medium",A,"Civilian category on a dated Army card",OPEN,
            f"The Army classification table identifies this civilian category as {label.rstrip('.').lower()}.",
            "This is a student classification only; no school, degree or employer is named."
            if kind=="student" else "This broad civilian category establishes no named workplace, exact duties, or military specialty.",
            ("army",f"code{page}"),("loren",) if r==8 else ()))
    return out


def docs():
    idx,army,tech,code = official()
    out = [
        dict(index_doc(idx,P,PAGE,5,BOX),locator="Printed p. 430, rows 5–27; 230/86/40/07; protected fields withheld"),
        dict(army,key=P+"army",locator="Box 715 protected comparison: nine exact name agreements and one one-letter variant"),
        dict(tech,key=P+"tech",locator="PDF images 44–46; separate Army event and civilian classification fields"),
    ]
    for page in (171,172,174,175,304):
        out.append(dict(code,key=P+f"code{page}",stable_url=code["stable_url"]+f"#page={page}",
                        locator=f"PDF image {page}; visually verified civilian occupation table"))
    rows = [
        ("chronology","https://www.archives.gov/research/military/ww2/oss","OSS Records","National Archives","National Archives",None,"History section; COI and formal OSS formation",A),
        ("army-tribute","https://arsof-history.org/pdf/v19n1_2022_roundup.pdf#page=102","John Kirk Singlaub: In Memoriam",
         "U.S. Army Special Operations Command History Office","Veritas, vol. 19, no. 1","2022","Singlaub memorandum/tribute; UCLA, Army Reserve commission and OSS recruitment sequence",B),
        ("singlaub-interview","https://www.defensemedianetwork.com/stories/interview-with-maj-gen-john-k-singlaub-u-s-army-ret/",
         "Interview with Maj. Gen. John K. Singlaub, U.S. Army (Ret.)","Dwight Jon Zimmerman; John K. Singlaub, interview subject",
         "Defense Media Network","2012-07-20","Introduction and opening career questions; UCLA ROTC, 515th Parachute Infantry Regiment, and recruiting approach",C),
        ("singlaub-army","https://arsof-history.org/icons/singlaub.html","John K. Singlaub","U.S. Army Special Operations Command History Office",
         "U.S. Army Special Operations Command History Office",None,"Official biography; November 1943 OSS recruitment",B),
        ("filmportal","https://www.filmportal.de/person/kurt-siodmak_daeeac741bda452fb9ba2786e2da1ab3",
         "Kurt Siodmak","DFF – Deutsches Filminstitut & Filmmuseum","filmportal.de",None,
         "Biografie; 1933 Elstree job, Gaumont-British commission, RKO writing, OSS service",B),
        ("kinemathek","https://www.deutsche-kinemathek.de/en/collections-archives/digital-collection/personal-papers-and-company-archives/curt-siodmak",
         "Curt Siodmak","Deutsche Kinemathek","Deutsche Kinemathek",None,"Personal papers finding aid; Kurt/Curt variant and film career",B),
        ("universal-wolf","https://catalog.afi.com/Film/27080-THE-WOLF-MAN","The Wolf Man","American Film Institute","AFI Catalog",None,
         "1941 film record; writing credit and production company",B),
        ("universal-invisible","https://catalog.afi.com/Catalog/moviedetails/4677","The Invisible Man Returns","American Film Institute","AFI Catalog",None,
         "1940 film record; writing credit and production company",B),
        ("rko-afi","https://catalog.afi.com/Film/510-I-WALKED-WITH-A-ZOMBIE","I Walked with a Zombie","American Film Institute","AFI Catalog",None,
         "1943 film record; 1942 production timing, writing credits and production company",B),
        ("siodmak-interview","https://sfmagazines.com/?p=5592","Curt Siodmak interview","Curt Siodmak, interview subject","SF Magazines",None,
         "Recollection about earliest Hollywood projects; no dated personnel contract or precise arrival chronology",C),
        ("illinois","https://www.ojp.gov/pdffiles1/Digitization/89442NCJRS.pdf#page=17","Illinois Legislative Investigating Commission: 1982 Annual Report",
         "Illinois Legislative Investigating Commission","National Criminal Justice Reference Service, U.S. Department of Justice","1983-03",
         "NCJRS 89442, PDF image 17; New York University degree and 1935 and 1939 agency dates",A),
        ("dea","https://museum.dea.gov/sites/default/files/2021-09/Standing%20in%20the%20Shadows%2010152014--Accessible.pdf#page=17",
         "Standing in the Shadows","DEA Museum","Drug Enforcement Administration Museum",None,"PDF image 17; INS, Federal Bureau of Narcotics and OSS/naval career sequence",B),
        ("cia","https://www.archives.gov/files/research/mlk/releases/2025/0721/00404988_house_select_committee_on_104-10062-10101.pdf#page=3",
         "CIA memorandum in the House Select Committee on Assassinations records","Central Intelligence Agency","National Archives",
         None,"104-10062-10101, image 3; March 17, 1944 OSS assignment. Earlier Rome reference is tentative.",A),
        ("loren","https://www.ossreborn.com/files/OSS_Sum10_Final.pdf#page=74","In Memoriam: Loren Adelson Singer",
         None,"The OSS Society Journal","2010","Summer/Fall issue, printed p. 73; high school, Army entry, Yale instruction after OSS selection",C),
        ("sirico-award","https://valor.militarytimes.com/recipient/recipient-112300/","Angelo Sirico: Silver Star",
         "U.S. Army, award citation","Military Times Hall of Valor",None,
         "1944 wartime citation transcription corroborates name and grade; not a source for earlier employment",C),
    ]
    return out+[source(P+k,url,title,creator,pub,dt,loc,q) for k,url,title,creator,pub,dt,loc,q in rows]


def revise(b, old):
    def add(kind,key,**edits):
        previous, = (x for bundle in old for x in bundle[kind] if x["key"]==key)
        item = dict(previous,**edits)
        b[kind].append(item)
        return item

    def links(*keys,context=()):
        return ([dict(source_key=P+k) for k in keys]+
                [dict(source_key=P+k,support_type="context_only") for k in context])

    add("claims","identity-aristole-sioris-b880",identity_match_assessment=SIORIS_ID,
        match_notes=SIORIS_ID,sources=links("index","army"))
    add("claims","identity-john-singlaub-batch010",identity_match_assessment=SINGLAUB_ID,
        match_notes=SINGLAUB_ID,sources=links("index","army-tribute","singlaub-interview"))
    add("affiliations","john-singlaub-515th-pir",organization_key=P+"515th",end_date=None,
        date_precision="Recruitment month documented; original posting and transfer orders not inspected",
        research_notes="Singlaub identifies his earlier regiment; Army history dates OSS recruitment to November 1943, not an official end of posting.")
    add("claims","claim-singlaub-immediate-515th-pir",identity_match_assessment=SINGLAUB_ID,match_notes=SINGLAUB_ID,
        evidence_paraphrase="Singlaub's interview identifies the 515th Parachute Infantry Regiment as his posting when approached.",
        temporal_assessment="Army history dates OSS recruitment to November 1943. The original posting and transfer orders were not inspected.",
        sources=links("singlaub-interview","singlaub-army",context=("army-tribute",)))
    add("claims","identity-curt-siodmak-b880",identity_match_assessment=SIODMAK_ID,match_notes=SIODMAK_ID,
        sources=links("index","filmportal","kinemathek",context=("rko-afi",)))
    add("affiliations","siodmak-rko-b880",organization_key=P+"rko",role_title="Screenwriter, I Walked with a Zombie",
        start_date="1942",end_date=None,date_precision="1942 production; release in 1943, no contract dates",
        research_notes="The 1942 screenwriting work and 1943 film release are distinct. Neither a salaried position nor a direct transition to OSS is established.")
    for key in ("rko-curt-siodmak-b880","occupation-curt-siodmak-b880"):
        add("claims",key,identity_match_assessment=SIODMAK_ID,match_notes=SIODMAK_ID,
            evidence_paraphrase="Filmportal and AFI identify Siodmak as a screenwriter of the RKO film I Walked with a Zombie.",
            temporal_assessment="Production dates to 1942 and release dates to 1943; neither dates the end of a studio contract or the first OSS assignment.",
            sources=links("rko-afi","filmportal"))
    add("claims","identity-charles-siragusa-b880",identity_match_assessment=SIRAGUSA_ID,match_notes=SIRAGUSA_ID,
        sources=links("index","illinois","dea","cia"))
    add("affiliations","siragusa-fbn-b880",organization_key=P+"fbn",start_date="1939",end_date=None,
        immediate_pre_oss=False,last_civilian_pre_service=True,pre_oss_temporal_basis=EARLY,
        date_precision="1939 transfer stated; wartime end or detachment date not established",research_notes=FBN_NARRATIVE)
    add("claims","immediate-fbn-charles-siragusa-b880",claim_type="other_pre_oss_affiliation",
        claim_text="Charles Siragusa transferred to the Federal Bureau of Narcotics in 1939.",
        evidence_paraphrase="The DEA Museum and Illinois commission both date the agency transfer to 1939.",
        temporal_assessment=FBN_NARRATIVE,identity_match_assessment=SIRAGUSA_ID,match_notes=SIRAGUSA_ID,
        sources=links("illinois","dea",context=("cia",)))
    add("claims","last-civilian-fbn-charles-siragusa-b880",claim_text="The Federal Bureau of Narcotics is Siragusa's last documented civilian employer before wartime OSS/naval service.",
        evidence_paraphrase="After four years with INS, Siragusa joined the Bureau in 1939, before assignment to OSS in March 1944.",
        temporal_assessment=FBN_NARRATIVE,identity_match_assessment=SIRAGUSA_ID,match_notes=SIRAGUSA_ID,
        sources=links("illinois","dea",context=("cia",)))
    add("affiliations","siragusa-ins-b880",organization_key=P+"ins",start_date="1935",end_date="1939",
        date_precision="Year of entry and year of transfer",research_notes="The Illinois commission dates entry to 1935 and transfer in 1939. INS job title not established.")
    add("claims","ins-charles-siragusa-b880",claim_text="Charles Siragusa worked for the Immigration and Naturalization Service from 1935 until his Bureau transfer in 1939.",
        evidence_paraphrase="The Illinois commission dates his first federal employment to 1935 and his transfer to 1939.",
        temporal_assessment="This is earlier government employment; no INS-to-OSS transfer occurred in the reviewed chronology.",
        identity_match_assessment=SIRAGUSA_ID,match_notes=SIRAGUSA_ID,sources=links("illinois","dea"))


def build(db,archive,started,completed):
    if datetime.fromisoformat(started)>datetime.fromisoformat(completed):
        raise ValueError("Review completion precedes its start.")
    db.row_factory=sqlite3.Row
    verify(db,archive)
    old = [load_old(name) for name in (
        "evidence-page430-sincek-sirico-review_batch-880_2026-10-17.json",
        "evidence_official-pathways_batch-010_2026-07-29.json")]
    orgs = [existing_org(db,P+k,o) for k,o in (
        ("army",ARMY_ID),("ucla","bc75e59c-1f1e-5523-a553-f33cc0e88e44"),
        ("nyu","54f70fa3-cf82-5149-84fb-72372b2e348a"),("fbn","d84eaf5d-9387-50dc-9f2b-29506097711d"),
        ("ins","6f571be8-de10-5f99-a9a9-a56f976d6465"),("rko","f6d29d24-522a-579d-9392-6c424f791ff6"),
        ("515th","52e3477c-dbd1-5b59-b548-fadfcc2c6000"))]
    orgs.extend([
        dict(organization(P+"elstree","British International Studios (Elstree)","motion picture studio","journalism_and_media",
             city="Elstree",state_or_region="Hertfordshire",normalization_notes="Studio name from the German Film Institute; precise payroll entity and subsequent ownership not inferred."),
             historical_name="British International Studios",country="United Kingdom"),
        dict(organization(P+"gaumont","Gaumont-British","film production company","journalism_and_media",
             normalization_notes="Name as documented in the film biography; not merged with similarly named producers."),country="United Kingdom"),
        organization(P+"universal","Universal Pictures Company, Inc.","motion picture studio","journalism_and_media",
             normalization_notes="Historical production company from AFI; no successor relationship used to replace the credited company."),
    ])
    cases = {r:(name,BOX,prior,n,identity,status,None,why,f"Box {BOX}: {follow}",refs,roles(r))
             for r,(name,n,identity,prior,status,why,follow,refs) in ROWS.items()}
    b = assemble(db,started,completed,docs(),orgs,cases,prefix=P,reviewer="Before OSS: Box 715 documentary review",page=PAGE,access_date=DATE)
    for r,u,a in zip(cases,b["person_updates"],b["research_attempts"],strict=True):
        name,_,_,_,_,why,_,refs = ROWS[r]
        a.update(query_variant_type="box715_documentary_review",
                 query_text=f'"{name}" ("Office of Strategic Services" OR "OSS" OR "Army") wartime employer OR occupation; '
                 "printed index, protected Army comparison and bounded literal-name review."
                 +(" Documentary references: "+", ".join(refs)+"." if refs else ""),
                 rejection_reasons=why,candidate_sources_rejected=max(0,LITERALS.get(r,0)-int(r in CARDS))
                     +int(r in {SIODMAK,25,27}))
        if r==SIODMAK:
            a["rejection_reasons"] += " The interview's early Paramount memory is not enough to reconcile film dates and arrival chronology or verify employment."
        if r==SIRAGUSA:
            a["rejection_reasons"] += " A tentative early Rome reference is not an assignment; the commission documents a later, postwar Rome posting."
        priority, = db.execute("SELECT archival_review_priority FROM person_entities WHERE person_id=?",(u["person_id"],)).fetchone()
        if priority:
            u["archival_review_priority"] = priority
    revise(b,old)
    return b


if __name__=="__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for name,kind in (("database",Path),("army-zip",Path),("started",str),("completed",str)):
        parser.add_argument("--"+name,type=kind,required=True)
    args = parser.parse_args()
    with closing(sqlite3.connect(args.database.resolve().as_uri()+"?mode=ro&immutable=1",uri=True)) as db:
        bundle = build(db,args.army_zip,args.started,args.completed)
    EvidenceBundle.model_validate(bundle)
    OUT.write_text(json.dumps(bundle,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
