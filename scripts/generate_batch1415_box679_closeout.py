"""Document Box 679 without confusing sports contracts, coded trades, or wartime dates."""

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
from scripts.generate_batch1064_opening_bundle import B, ROOT, source
from scripts.generate_batch1163_page253_documentary import result
from scripts.generate_batch1166_page256_documentary import assemble
from scripts.generate_batch1270_access_resolutions import index_doc
from scripts.generate_batch1276_box527_recheck import ARCHIVE, C, TEMPORAL, existing_org
from scripts.generate_batch1280_box541_recheck import ARMY_ID
from scripts.generate_batch1388_box652_closeout import A, EARLY, ENTRY, OPEN, RES

DATE, BOX, P = "2026-12-06", 679, "b1415-box679-"
OUT = ROOT / f"research/evidence-box679-closeout_batch-1415_{DATE}.json"
H,U,X,F = "high_confidence","unresolved","conflicting","confirmed"
ID,CONFLICT,PRE,OCC,VERIFIED = ("needs_identity_review","conflicting_sources",
    "documented_prewar_employer_found","occupation_only_found","verified_employer_found")
REVIEWER = "Before OSS: Box 679 original sports contracts, canal-agency chronology and Army crosswalk"
SAURO = ("The NARA archivist explicitly cites the named OSS file (NAID 2185127). The printed name and captain grade are consistent "
         "with the archivist's account; a literal Army intake candidate independently gives the same March 10, 1941 date. "
         "The shorter officer field is not treated as the same as an enlisted field.")
SAVAGE = ("Two institutional memorials name Carleton Norman Savage, his education, geology career and wartime OSS service. "
          "Only the fraternity memorial names the earlier Panama and Colby roles; the historical canal-agency name in that account is not accepted.")
SAVINO = ("The indexed name, grade and unshared protected field agree with the Army file and a roster reproduced in a University of North Texas "
          "oral-history appendix; the La Repubblica account independently reports the same protected field. The wartime rank does not date OSS accession.")
SAVOLDI = ("The distinctive indexed name and suffix agree with the FDR Library record. The NPS history links that wartime person to "
           "the Notre Dame fullback and wrestler; the 1930 Associated Press contract story and 1942 match reporting connect the same college career "
           "and nickname. A different wrestler billed under a similar name is not assumed to be this filer.")

# Exact printed name and grade first; subsequent fields are review decisions.
ROWS = {
 (409,45):("Edward R Saunders","CAF-12",ARCHIVE,U,ID,(),None,
    "Two initialized Army leads have no protected crosswalk or independent connection to this CAF-12 appointment.",
    "Use the signed appointment to identify earlier employment. Do not attach later engineering or military namesakes."),
 (409,46):("G C Saunders","",ARCHIVE,U,ARCHIVE,(),None,
    "An initial-only record with no comparable field or printed grade does not identify a unique person.",
    "Recover the signed given names and a second identifier from the jacket."),
 (410,1):("Jacquelyn Saunders","CAF-2",ARCHIVE,U,ARCHIVE,(),None,
    "The civilian grade and literal name did not produce a linked workplace or historical appointment outside the index.",
    "Compare the signed name with punctuation and given-name variants; do not transfer evidence from adjacent Saunders entries."),
 (410,2):("Joan R Saunders","",ARCHIVE,U,ARCHIVE,(),None,
    "No grade or protected field, and no independent item links the initialized name to a wartime appointment.",
    "Find a signed name and dated job statement before attributing earlier work."),
 (410,3):("Merle L Saunders","MOMM1",ARCHIVE,U,ARCHIVE,(),None,
    "The printed rating is retained exactly. Searches of Navy and other wartime sources disclosed no independently linked earlier posting.",
    "Request the naval personnel jacket or dated muster record; a rating is not a civilian employer."),
 (410,4):("Russell Saunders","T SGT",ARCHIVE,U,ID,(),None,
    "The one literal enlisted candidate lacks a comparable protected field and a corroborating unit or date.",
    "Identify the actual wartime unit and signed service name before assigning a civilian occupation."),
 (410,5):("Tuth T Saunders","CAF-3",ARCHIVE,U,ARCHIVE,(),None,
    "The unusual printed forename Tuth was visually confirmed. Ruth is a search lead only; no separate contemporary source supports the correction or an earlier role.",
    "Verify the given name against the original appointment, retaining the unchanged index spelling."),
 (410,6):("William B Saunders","T-4",ARCHIVE,H,TEMPORAL,("code171",),None,
    "The complete field selects one of seven literal Army leads. The March 1944 card records a residual professional category, not a specific profession.",
    "Find the named earlier workplace and the OSS appointment. Do not assume the late intake establishes their order."),
 (410,7):("Francis A Saur","1ST LT",ARCHIVE,U,ID,(),None,
    "The padded field misses; one literal candidate lacks a corroborating first-lieutenant appointment or other independent link.",
    "Inspect the signed commission and named posting before attributing the candidate's civilian record."),
 (410,8):("Peter Sauro","CAPT",VERIFIED,F,VERIFIED,("sauro","parks","code171"),["Pete Sauro"],SAURO,
    "Find the dated commissioning order and earliest engineer posting in the original file. Keep civilian tree work, intake, and commissioning separate."),
 (410,9):("Frank Sauter","1ST LT",ARCHIVE,U,ID,(),None,
    "Two literal enlisted candidates lack the shorter field or a dated commission. Published later Sauter namesakes establish no identity link.",
    "Seek an original officer file and independent wartime branch evidence."),
 (410,10):("Mary E Sauter","CAF-6",ARCHIVE,U,ARCHIVE,(),None,
    "No comparable Army field or independent civilian appointment was found; the adjacent Sauter record is not corroboration.",
    "Request the signed CAF-6 appointment and employment-history entries."),
 (410,11):("Lucien A Sauvage","CAF-9",ARCHIVE,U,ARCHIVE,(),None,
    "The indexed French-form name has no independent employment match. Modern surname and patent hits lack the initialized wartime identity.",
    "Find the signed name and earlier employment location, then search contemporary institutional and civil registers."),
 (410,12):("Carleton N Savage","P-3",VERIFIED,H,PRE,("kdr","idaho","canal","gao","colby-cat"),["Carleton Norman Savage"],SAVAGE,
    "Find the original Canal Zone appointment in RG 185, a contemporary Colby faculty entry, and the first OSS appointment. Do not substitute a successor agency."),
 (410,13):("Dorothy E Savage","P-1",ARCHIVE,U,ARCHIVE,(),None,
    "The unnumbered civilian grade and exact initialized name do not bridge to earlier employment or nearby Savage profiles.",
    "Find the signed P-1 appointment and an earlier dated institutional record."),
 (410,14):("John W Savage","1ST LT",ARCHIVE,U,ID,(),None,
    "Eleven literal Army leads lack a matching protected field or an independent dated commission for this person.",
    "Use the original commission and signed jacket to choose among the namesakes before researching earlier work."),
 (410,15):("Lamar H Savage","2ND LT",ARCHIVE,U,ARCHIVE,(),None,
    "The padded field and literal name probes miss. No independent source confirmed the commission or earlier workplace.",
    "Confirm the officer number, signed name and first posting in the jacket."),
 (410,16):("Richard R Savage","T-5",ARCHIVE,H,TEMPORAL,("code173",),None,
    "The exact field selects one of two literal leads. August 1942 is reserve entry, not proof of activation, and the bakery-products code does not name a company.",
    "Find activation and posting orders, and a dated bakery-products employer. Do not assign civilian duties more narrowly than the code."),
 (410,17):("Russell W Savage","PVT",ARCHIVE,H,TEMPORAL,("code174",),None,
    "The complete field selects one of three literal leads. The driver group covers several vehicle types and identifies no carrier or shop.",
    "Seek the earlier operator or company and first OSS duty date."),
 (410,18):("Harry M Savaides","",ARCHIVE,U,ARCHIVE,(),None,
    "No printed grade, Army crosswalk or earlier workplace was safely attributable from the exact initialized or variant name.",
    "Use a signed appointment and an independent contemporary institutional source."),
 (410,19):("Charles V Savarese","S SGT",ID,X,CONFLICT,(),None,
    "The complete protected field maps to a materially different surname; the alternate private name and protected identifier are withheld. No bounded literal lead corroborates the printed spelling.",
    "Compare the original signed name, protected field and posting. Do not publish the conflicting card's occupation."),
 (410,20):("George A Savelli","PVT",ARCHIVE,H,TEMPORAL,("code174","savelli-255","savelli-596"),None,
    "The full field and name agree on the Army intake card. Two compiled rosters list the initialized name in different units without a matching field; neither proves this person's sequence.",
    "Find original named unit or transfer orders; withhold both compiled unit attributions and find the earlier driving employer."),
 (410,21):("Geraldine L Saville","",ARCHIVE,U,ARCHIVE,(),None,
    "The unnumbered filing has no branch or independently matched employer; do not infer identity or relationship from Robert Saville's neighboring row.",
    "Request the signed appointment and dated civilian career history."),
 (410,22):("Robert L Saville","1ST LT",ARCHIVE,U,ARCHIVE,(),None,
    "The shorter comparison and bounded literal probe both miss. The printed row has no Hollas note; it belongs to the next row.",
    "Find signed commission and dated unit. Keep the Geraldine Saville and Anthony Savino records separate."),
 (410,23):("Anthony Savino","S SGT",ARCHIVE,U,ID,(),None,
    "The printed Hollas note belongs to this row but has no established meaning. The padded field misses and three literal Army leads lack independent corroboration.",
    "Inspect the original note, signature and posting to determine if Hollas is a reference, name variant, or other annotation; do not adopt it as an alias."),
 (410,24):("Thomas N Savino","T-5",ARCHIVE,F,TEMPORAL,("code174","savino","savino-roster"),None,SAVINO,
    "Identify the earlier route-service employer and an actual Army-to-OSS transfer order; do not copy Anthony Savino's note to this person."),
 (410,25):("Frank A Savio","S SGT",ARCHIVE,H,TEMPORAL,("code172",),None,
    "The literal name and complete field agree. The kitchen-worker category spans multiple settings and names no restaurant or other employer.",
    "Locate a dated employer record and accession orders; keep Savio distinct from Savino."),
 (410,26):("Joseph Savoldi Jr.","",OCC,H,PRE,("ap","nfl","nd","feb42","may42","nps","fdr"),["Joe Savoldi","Jumping Joe Savoldi"],SAVOLDI,
    "Seek a dated final wrestling contract and first OSS appointment. The 1930 Chicago Bears contract is an earlier verified job, not the last civilian employer."),
 (410,27):("Edward A Sawasa","PVT",ID,X,CONFLICT,(),None,
    "The complete field matches a materially different Army surname, and no literal bounded match ties the index spelling to a dated appointment.",
    "Compare the signed original records; do not assign namesake occupations, ancestry or variant spellings."),
}
CARDS = {6:("name_agrees","220344","039",ENTRY),16:("name_agrees","010842","602",RES),
 17:("name_agrees","010243","736",ENTRY),19:("name_conflict","030241","170",ENTRY),
 20:("name_agrees","271142","736",ENTRY),24:("name_agrees","241042","735",ENTRY),
 25:("name_agrees","261042","229",ENTRY),27:("name_conflict","290544","992",ENTRY)}
SHORT = {7,8,9,15,22,23}
LITERALS = {(409,45):2,(410,4):1,(410,6):7,(410,7):1,(410,8):1,(410,9):2,(410,14):11,
            (410,16):2,(410,17):3,(410,20):1,(410,23):3,(410,24):1,(410,25):1}
OCCUPATIONS = {
 16:(173,"Bakery-products manufacturing occupations, not elsewhere classified"),
 17:(174,"Bus, taxi, truck or tractor driver category"),
 20:(174,"Bus, taxi, truck or tractor driver category"),
 24:(174,"Route workers category"),
 25:(172,"Kitchen workers across hotels, restaurants and transport, not elsewhere classified"),
}


def verify(db, archive):
    actual = db.execute("""SELECT source_page,source_row_number,display_name,coalesce(rank_raw,''),
        coalesce(notes_raw,''),archive_location FROM source_records WHERE box_number=? ORDER BY 1,2""",(BOX,)).fetchall()
    assert actual == [(*k,*v[:2],"Hollas" if k==(410,23) else "","230/86/40/01") for k,v in ROWS.items()]
    ids,review = plan(db,409,410,True)
    selected = {k:v["row"] for k,v in review.items() if (v["page"],v["row"]) in ROWS}
    assert set(selected.values())==set(CARDS)|SHORT
    assert all(not review[k]["shared_identifier"] and review[k]["comparison_basis"] ==
               ("seven_digit_zero_padded_lead" if r in SHORT else "exact_eight_digit") for k,r in selected.items())
    found = {}
    for card in _verified_scan(archive,ids,ARMY_BULK_SHA256)[0]:
        if r:=selected.get((card.source_record_id,card.person_id)):
            assert r not in found
            found[r]=(card.alignment,card.entry_date_code,card.occupation_code,card.card_layout)
    assert found==CARDS
    rr = db.execute("""SELECT source_page,source_row_number,last_name,first_name,middle_name_or_initial,suffix,
        coalesce(serial_number_normalized,'') FROM source_records WHERE box_number=? ORDER BY 1,2""",(BOX,)).fetchall()
    literal = {}
    for group in (rr[:15],rr[15:]):
        probes={f"{p}:{r}":NameProbe(tuple(_tokens(" ".join(filter(None,(s,f,m,x))))),field,True)
            for p,r,s,f,m,x,field in group}
        literal.update({tuple(map(int,k.split(":"))):v for k,v in scan_name_leads_bounded(archive,probes).items()})
    assert not any(x.saturated for x in literal.values())
    assert {k:len(v.leads) for k,v in literal.items() if v.leads}==LITERALS
    sauro, = literal[(410,8)].leads
    assert (sauro.entry_code,sauro.birth_year_code,sauro.occupation_code)==("100341","11","068")


def sources(b840,b841):
    idx,army,tech,book=official()
    docs=[dict(index_doc(idx,P,410,1,BOX),locator="Printed p. 410, Box 679, rows 1–27"),
        dict(index_doc(idx,P,409,45,BOX),key=P+"index409",locator="Printed p. 409, Box 679, rows 45–46"),
        dict(army,key=P+"army",locator="Box 679 exact and bounded literal Army comparisons; protected fields withheld"),
        dict(tech,key=P+"tech",locator="PDF images 44–46 and 48: intake and reserve fields")]
    for pg,label in ((171,"residual professional and semiprofessional categories"),(172,"kitchen workers"),
        (173,"bakery products manufacturing"),(174,"route workers and grouped drivers")):
        docs.append(dict(book,key=P+f"code{pg}",stable_url=book["stable_url"]+f"#page={pg}",locator=f"PDF image {pg}: {label}"))
    for k,pointer,old in (("sauro","nara-sauro-simcol-b840",b840),("parks","essex-parks-history-b840",b840),
        ("kdr","kdr-savage-b840",b840),("idaho","idaho-savage-tribute-b840",b840),
        ("savino","repubblica-savino-b841",b841),("nps","nps-savoldi-b841",b841),
        ("fdr","fdr-mcgregor-savoldi-scamporino-b841",b841)):
        doc,=(item for item in old["sources"] if item["key"]==pointer)
        if k=="kdr":
            doc=dict(doc,stable_url=doc["stable_url"]+"#page=17",locator="PDF image 17, Carleton Norman Savage memorial; reported first job and 1943–44 Colby role")
        docs.append(dict(doc,key=P+k))
    extra = (
       ("canal","https://www.archives.gov/research/guide-fed-records/groups/185.html",
        "Records of the Panama Canal","National Archives and Records Administration","National Archives",None,
        "RG 185, sections 185.4 and 185.7: history of the canal organizations and historical personnel records",A),
       ("gao","https://www.gao.gov/products/b-197052-1","United States General Accounting Office decision B-197052",
        "United States General Accounting Office","U.S. Government Accountability Office","1980-04-22",
        "Legislative background; the Panama Canal Commission was a new agency, not the 1940-era employer",A),
       ("colby-cat","https://digitalcommons.colby.edu/catalogs/115/","Colby College Catalogue 1943–1944",
        "Colby College","Colby College Digital Commons","1943","Catalog landing page; underlying PDF inaccessible in this pass; not used to prove employment",B),
       ("savelli-255","https://www.63rdinfdiv.com/files/255th_Infantry_Regiment_Roster2.pdf#page=23",
        "255th Infantry Regiment roster",None,"63rd Infantry Division Association",None,
        "PDF image 23; name-and-grade candidate; underlying posting not matched","D_correlative_or_secondary"),
       ("savelli-596","https://www.517prct.org/documents/xmas1944/christmas_1944_in_france_revised_12_2008.pdf#page=7",
        "Christmas 1944 in France",None,"517th Parachute Regimental Combat Team historical site",None,
        "PDF image 7; 596th Airborne Engineer Company roster; name-only lead","D_correlative_or_secondary"),
       ("savino-roster","https://texashistory.unt.edu/ark:/67531/metadc2331674/m2/1/high_res_d/OH_1303.pdf#page=44",
        "Operation Ginny: oral-history appendix",None,"University of North Texas Libraries",None,
        "PDF image 44; Thomas N. Savino roster entry and grade; corroborating protected field omitted from this profile",B),
       ("ap","https://dailyiowan.lib.uiowa.edu/DI/1930/di1930-11-23.pdf#page=3",
        "Joe Savoldi Signs With Chicago Bears Instead of Packers","Associated Press","The Daily Iowan; University of Iowa Libraries","1930-11-23",
        "Printed p. 3, dispatch dated November 22; identifies the contract and distinguishes the Packers rumor",C),
       ("nfl","https://www.nfl.com/sitemap/html/rosters/1930/chicago-bears",
        "Chicago Bears 1930 roster","National Football League","National Football League",None,
        "1930 roster; Savoldi line corroborates the Chicago team",B),
       ("nd","https://archives.nd.edu/Football/Football-1930.pdf#page=28",
        "Notre Dame Football Review, 1930","University of Notre Dame","University of Notre Dame Archives","1930",
        "PDF image 28, Joe Savoldi feature; student football before professional contract",B),
       ("feb42","https://oregonnews.uoregon.edu/lccn/sn90066132/1942-02-06/ed-1/seq-6.pdf#page=1",
        "Jumping Joe Savoldi Yearns for Football","United Press","Capital Journal; Historic Oregon Newspapers","1942-02-06",
        "Sports page, February 5 dispatch describes a current professional wrestling tour",C),
       ("may42","https://oregonnews.uoregon.edu/lccn/sn99063812/1942-05-19/ed-1/seq-5/",
        "Jumpin Joe Savoldi Stars in Armory Wrestling Card",None,"Evening Herald; Historic Oregon Newspapers","1942-05-19",
        "Printed p. 5, match report, no promoter contract or last employment date stated",C),
    )
    docs.extend(source(P+k,*args) for k,*args in extra)
    return docs


def roles(page,r):
    if page!=410:
        return []
    if r==8:
        return [result("army","United States Army","Army entry","military_assignment","high",A,
            "March 10, 1941; the commission followed at an unspecified date",EARLY,
            "NARA's archivist dates Sauro's Army entry to March 10, 1941, in agreement with the unique literal Army intake lead.",
            "The intake date is not the Corps of Engineers commission date or an OSS date.",("sauro",),("army","tech"),start="1941-03-10")]
    if r==12:
        return [result(None,None,"Geologist, reported early Panama Canal work","employment","medium",B,
            "Fraternity memorial places the work after his 1940 degree and before the 1943–44 Colby role",EARLY,
            "The fraternity memorial describes an early geology job connected to the Panama Canal.",
            "It uses a later agency name. Historical federal sources show the named Commission did not exist in that period; "
            "the actual employing office and precise employment dates are not established.",("kdr",),("canal","gao","idaho"),field="unnamed")]
    if r==26:
        return [
            result("notredame","University of Notre Dame","Student and varsity football player","student","high",B,
                "College career documented through the 1930 season; graduation not asserted",EARLY,
                "The university's 1930 Football Review identifies Joe Savoldi on the Notre Dame varsity.",
                "Participation is an educational and athletic affiliation, not employment by the university.",("nd",),("nps","ap"),end="1930"),
            result("bears","Chicago Bears","Professional football player","employment","high",C,
                "Contract signed November 22, 1930; end date not documented in the reviewed sources",EARLY,
                "The Associated Press reported Savoldi's contract with the Chicago Bears. The NFL roster corroborates his team in 1930.",
                "This is an earlier named employer. Neither source makes it the last civilian role before 1942 recruitment.",
                ("ap","nfl"),("nd","nps"),start="1930-11-22",field="named",location=("Chicago","Illinois","United States")),
        ]
    if r not in OCCUPATIONS and r!=6:
        return []
    _,entry,_,layout=CARDS[r]
    when=historical_entry_date(entry)
    reserve=layout==RES
    items=[result("army","Enlisted Reserve Corps" if reserve else "U.S. Army",
        "Enlisted Reserve Corps entry" if reserve else "Army intake; first posting not dated",
        "military_assignment","high",A,"Entry date on Army card; not an OSS appointment",OPEN,
        f"The matched card records {'reserve entry' if reserve else 'Army intake'} on {when}.",
        "The reserve record does not establish active duty or an OSS transfer." if reserve else "The intake record does not date a named posting or OSS accession.",
        ("army","tech"),("savino-roster",) if r==24 else (),start=when)]
    if r in OCCUPATIONS:
        pg,title=OCCUPATIONS[r]
        items.append(result(None,None,title,"unknown","medium",A,"Civilian category recorded at Army intake",OPEN,
            f"The card records the occupational category: {title}.",
            "It does not name a workplace, employer, particular duties, or date of last civilian work.",("army",f"code{pg}")))
    return items


def update_affiliation(b,old,key,**changes):
    value,=(x for x in old["affiliations"] if x["key"]==key)
    b["affiliations"].append(dict(value,**changes))


def update_claim(b,old,key,refs,**changes):
    value,=(x for x in old["claims"] if x["key"]==key)
    b["claims"].append(dict(value,sources=[dict(source_key=P+k) for k in refs],**changes))


def build(db,archive,started,completed):
    assert datetime.fromisoformat(started)<=datetime.fromisoformat(completed)
    verify(db,archive)
    old40=json.loads((ROOT/"research/evidence-page410-saunders-savino-review_batch-840_2026-10-16.json").read_text())
    old41=json.loads((ROOT/"research/evidence-page410-savino-scanlin-review_batch-841_2026-10-16.json").read_text())
    docs=sources(old40,old41)
    orgs=[existing_org(db,P+k,oid) for k,oid in (
        ("army",ARMY_ID),("colby","e3f2ae84-3910-5194-a88c-4e4513aba883"),("notredame","146e7a57-c7ec-5bcf-8175-86ba48dc46f0"))]
    orgs.append(dict(key=P+"bears",canonical_name="Chicago Bears",historical_name="Chicago Bears",
        organization_type="professional American football team",sector="arts_and_culture",city="Chicago",state_or_region="Illinois",
        country="United States",normalization_notes="1920s/1930s NFL franchise. Do not infer employment from a college roster or conflate with the Chicago Cardinals."))
    def assemble_page(page):
        return assemble(db,started,completed,docs,orgs,{
            r:(n,BOX,prior,6 if r==23 else 2 if r in {24,25,27} else 3 if r==26 else 5,status,terminal,variants,match,
               f"Box {BOX}: {todo}",("army",*refs),roles(p,r))
            for (p,r),(n,_,prior,status,terminal,refs,variants,match,todo) in ROWS.items() if p==page
        },prefix=P,reviewer=REVIEWER,page=page,access_date=DATE)
    b=assemble_page(409)
    post=assemble_page(410)
    for k in ("affiliations","claims","person_updates","research_attempts"):
        b[k].extend(post[k])
    for k,u,a in zip(ROWS,b["person_updates"],b["research_attempts"],strict=True):
        r=ROWS[k]
        a.update(query_variant_type="box679_documentary_review",
            query_text=f"{r[0]}: visually matched p. {k[0]}, exact and literal Army checks, and dated published sources; "+", ".join(r[5]),
            candidate_sources_rejected=int(r[3] in {U,X} or k in {(410,12),(410,20),(410,26)}),rejection_reasons=r[7])
        priority,=db.execute("SELECT archival_review_priority FROM person_entities WHERE person_id=?",
                             (u["person_id"],)).fetchone()
        if priority:
            u["archival_review_priority"]=priority
        if r[3]==X or k==(410,23):
            u["archival_review_priority"]="critical"
        if k in {(410,19),(410,27)}:
            old,claim=(old40,"identity-charles-v-savarese-conflict-b840") if k[1]==19 else (old41,"identity-edward-a-sawasa-conflict-b841")
            update_claim(b,old,claim,("index","army"),claim_text=r[7],evidence_paraphrase=r[7],
                identity_match_assessment=r[7],match_notes=r[7])
    update_affiliation(b,old40,"peter-sauro-army-b840",organization_key=P+"army",start_date=None,
        date_precision="Entered Army March 10, 1941; commissioned later; first-lieutenant promotion May 1, 1943; OSS entry June 29, 1943",
        research_notes="The Corps of Engineers appointment occurred after Army intake. The file-based archival account explicitly dates his OSS entry.")
    update_claim(b,old40,"peter-sauro-army-immediate-b840",("sauro",),identity_match_assessment=SAURO,match_notes=SAURO,
        temporal_assessment="Army intake is March 10, 1941, not the commission or first posting. The archivist explicitly dates OSS entry to June 29, 1943.")
    update_affiliation(b,old40,"carleton-savage-colby-b840",organization_key=P+"colby",start_date=None,end_date=None,
        date_precision="Instructor during 1943–44; precise appointment and departure dates unknown",
        immediate_pre_oss=False,last_civilian_pre_service=False,pre_oss_temporal_basis=EARLY,publication_status="published",
        research_notes="One institutional account places the Colby role before OSS work. The gap and exact last civilian employer are not established.")
    for key in ("carleton-savage-colby-immediate-b840","carleton-savage-colby-last-civilian-b840"):
        removed="last-civilian" in key
        statement = ("The earlier Colby job does not establish the final civilian employer." if removed else
            "Carleton Norman Savage was a Colby College instructor in 1943–44 before OSS employment.")
        update_claim(b,old40,key,("kdr","idaho"),claim_type="last_civilian_pre_service" if removed else "other_pre_oss_affiliation",
            claim_text=statement,evidence_paraphrase=statement,identity_match_assessment=SAVAGE,match_notes=SAVAGE,
            temporal_assessment="The memorial puts OSS employment after the instructorship but does not date departure, accession or exclude an intervening position.",
            publication_status="rejected" if removed else "published")
    update_affiliation(b,old41,"joseph-savoldi-professional-wrestler",immediate_pre_oss=False,pre_oss_temporal_basis=EARLY,
        claim_confidence="high",publication_status="published",
        date_precision="Active in February and May 1942; final match, promotion contract, and exact OSS accession not established",
        research_notes="The contemporary sources document an earlier wrestling occupation. A venue or event promoter does not establish an employer or sustained contract.")
    update_claim(b,old41,"joseph-savoldi-probable-immediate-occupation",("feb42","may42","nps","fdr"),
        claim_type="occupation",claim_text="Contemporary reports document Savoldi as a professional wrestler in early 1942.",
        evidence_paraphrase="February and May 1942 papers cover professional wrestling. An NPS history documents OSS recruitment in 1942.",
        identity_match_assessment=SAVOLDI,match_notes=SAVOLDI,
        temporal_assessment="No final employer, end date, or unbroken sequence to the first OSS appointment is documented.",
        claim_confidence="high",publication_status="published")
    return b


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    for key,typ in (("database",Path),("army-zip",Path),("started",str),("completed",str)):
        p.add_argument(f"--{key}",type=typ,required=True)
    a=p.parse_args()
    with closing(sqlite3.connect(a.database.resolve().as_uri()+"?mode=ro&immutable=1",uri=True)) as db:
        b=build(db,a.army_zip,a.started,a.completed)
    EvidenceBundle.model_validate(b)
    OUT.write_text(json.dumps(b,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
