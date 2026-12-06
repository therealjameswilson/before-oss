"""Replay the Box 661 documentary review without preserving protected Army fields."""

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
from scripts.generate_batch1388_box652_closeout import A, B, EARLY, ENTRY, OCC, OPEN, RES

DATE, BOX, P = "2026-12-05", 661, "b1397-box661-"
OUT = ROOT / f"research/evidence-box661-closeout_batch-1397_{DATE}.json"
REVIEWER = "Before OSS: Box 661 documentary review"
U, H, F, PR, ID, X, DONE, FOUND = (
    "unresolved","high_confidence","confirmed","probable","needs_identity_review",
    "conflicting_sources","completed","verified_employer_found"
)
ROSHER, ROSHOLT, JOSEPH, DONALD, CHESTER, BARBARA, HARRY, ANDREW, OSCAR, ANTHONY, BEECHER, DARRELL = (
    (400,r) for r in (30,31,33,34,35,36,37,38,39,43,45,46)
)
EDWARD, HARLOW, HENRY, MICHAEL, OTTO, ROBERT, VICTOR = ((401,r) for r in (2,3,4,8,11,12,14))
CARDS = {
    DONALD:("260942","583","ROSINE DONALD G",ENTRY,178,"Mechanics and repairmen, not elsewhere classified"),
    ANDREW:("060642","105","ROSKOS ANDREW JR",RES,171,"General office clerk category"),
    OSCAR:("310742","446","ROSNER OSCAR H",ENTRY,173,"Lithographer category"),
    BEECHER:("050243","204","ROSS BEECHER B",ENTRY,172,"Housemen and yardmen"),
    HENRY:("271142","993","ROSS HENRY H",RES,None,None),
    MICHAEL:("230143","993","ROSS MICHAEL J",ENTRY,None,None),
    OTTO:("240641","127","ROSS OTTO H",ENTRY,171,"Post office clerk category"),
    ROBERT:("140842","175","ROSS ROBERT T",ENTRY,171,"Salesperson category"),
    VICTOR:("160343","097","ROSS VICTOR H",ENTRY,171,"Managers and officials, not elsewhere classified"),
}
MISMATCHES = {
    JOSEPH:("280439","465","RUBIN SHELTON W",ENTRY),
    CHESTER:("250442","677","TOOKE LOREINE W",ENTRY),
    ANTHONY:("010343","891","GUAETTE CARMELO A",ENTRY),
}
PADDED = {JOSEPH,HARRY,(400,41),DARRELL,(401,15)}
MISS = {HARRY,(400,40),(400,41),DARRELL,EDWARD,HARLOW,(401,13),(401,15)}
ROSHOLT_MATCH = ("Wisconsin and Missouri archive finding aids converge on the distinctive name, Shanghai journalism, "
                 "San Francisco work and wartime Air Forces history. Rosholt’s own annotated photograph "
                 "documents a conflicting date for his earlier China Press work, not a second person.")
HARRY_MATCH = ("A signed 1939 publication and a university periodical name Rositzke at the University of Rochester. "
               "The 1943 university roster and later NARA roster confirm Army and OSS service. The only literal Army "
               "name hit agrees with the New York birth state, 1911 birth cohort, and college teaching; "
               "the officer field in the OSS index is not treated as an enlisted-number match.")
BARBARA_MATCH = ("The 1943 city directory names Barbara Rositzke as a Rochester film assistant. The later obituary "
                 "corroborates the distinctive name and that B can stand for Bourgeoise. Neither source "
                 "bridges the directory entry directly to the OSS jacket or dates her entry into OSS.")
ROWS = {
    ROSHER:("Douglas A Rosher","MAJ",H,ARCHIVE,3,ARCHIVE,
            "The named NPS photograph caption and Whitney finding aid support the military identity, not a dated prior workplace or a pre-OSS order. The short field is not compared as an enlisted number.",
            "Request the Army officer record and earlier transfer orders; keep the 1944 posting as a lead only.",("nps-rosher","whitney")),
    ROSHOLT:("Malcolm L Rosholt","CAPT",H,DONE,3,TEMPORAL,ROSHOLT_MATCH,
             "Inspect the 1940 photograph’s caption history, press payroll dates, and the 1942 commission and OSS transfer orders.",("uwsp","mo","caption","airmuseum")),
    (400,32):("Martha Rosi","",U,ARCHIVE,3,ARCHIVE,
              "Exact and variant-name searches did not establish a signed wartime appointment or earlier workplace. No literal Army name hit was returned.",
              "Request her signed name, any initials or alternate spelling, and civilian appointment history.",("army",)),
    JOSEPH:("Joseph M Rosia","T SGT",U,ARCHIVE,3,ID,
            "The short field returns a different name only after padding; the literal initialized name does not appear in the Army comparison.",
            "Compare the unaltered printed field with the jacket and signed earlier service papers.",("army",)),
    DONALD:("Donald G Rosine","S SGT",F,ARCHIVE,3,TEMPORAL,
            "The exact field and initialized name match September 1942 Army entry with a broad mechanic and repair category.",
            "Identify the workshop or civilian employer and exact transfer date.",("army","code178")),
    CHESTER:("Chester J Rosinski","T-5",U,ARCHIVE,3,X,
             "The exact nonshared field retrieves a different name. Three literal Army name cards disagree on the field; one differs by one digit. These are competing records, not an attributed occupation.",
             "Check the original field and signed personnel jacket before selecting any of the Army records.",("army",)),
    BARBARA:("Barbara B Rositzke","",PR,DONE,3,TEMPORAL,BARBARA_MATCH,
             "Request the film bureau hiring record and OSS appointment date; preserve the 1943 position as qualified and undated relative to OSS.",("directory","post")),
    HARRY:("Harry A Rositzke","CAPT",H,DONE,3,FOUND,HARRY_MATCH,
           "Find the first commissioned posting and transfer order, plus contracts for the earlier Harvard and Omaha teaching.",("ur42","ur43","language","post","lat","army","oss-roster")),
    ANDREW:("Andrew Roskos","CPL",F,ARCHIVE,5,OCC,
            "The exact nonshared field and matching name with Jr. support a June 1942 Enlisted Reserve Corps record and general office-clerk category. Reserve entry is not activation.",
            "Locate paid civilian work and active-duty assignment dates; keep Jr. as an Army variant.",("army","code171")),
    OSCAR:("Oscar H Rosner","T SGT",F,ARCHIVE,3,TEMPORAL,
           "The exact field and name match July 1942 Army intake and a lithographer category. No shop or transfer date is specified.",
           "Request the named printing employer and military orders preceding OSS.",("army","code173")),
    (400,40):("Bruno J Rospenda","PVT",U,ARCHIVE,3,ID,
              "The exact field and initialized-name Army checks do not match; a similar surname in cemetery and index results supplies no prior employer.",
              "Verify the signed spelling and branch before making another role attribution.",("army",)),
    (400,41):("Adrion N Ross","CAPT",U,ARCHIVE,3,ARCHIVE,
              "Neither literal Army name nor padded field yields a corroborated record. A captain’s rank alone does not identify an earlier unit.",
              "Check the service register and commission, then request any transfer order.",("army",)),
    (400,42):("Alfred J Ross","SGT",U,ARCHIVE,3,ID,
              "Five initialized-name cards differ in chronology. The nine-digit printed field is not reduced to a comparable number.",
              "Check the unmodified printed field and two independent identifiers against the jacket.",("army",)),
    ANTHONY:("Anthony E Ross","T-4",U,ARCHIVE,3,X,
             "The exact nonshared field retrieves a different name. A literal Anthony E. Ross card differs by one digit and postdates the exact-field card.",
             "Review both original cards and the signed OSS jacket; do not attribute the mechanic category.",("army",)),
    (400,44):("Barbara Ross","CAF-3",U,ARCHIVE,3,ARCHIVE,
              "A broader Army name search found an alternate middle initial but no direct link to the civilian CAF-3 filing. This is not the Barbara B. Rositzke filing.",
              "Identify full signed name and appointment paperwork; do not borrow a similarly named civilian’s job.",("army",)),
    BEECHER:("Beecher B Ross","T-5",F,ARCHIVE,3,TEMPORAL,
             "Exact field and name support a February 1943 Army entry. The domestic-service category does not name a workplace or sequence the transition to OSS.",
             "Find a signed occupational statement and exact transfer order.",("army","code172")),
    DARRELL:("Darrell E Ross","1ST LT",U,ARCHIVE,3,ID,
             "An exact-name enlisted card is not a field match and is not bridged to the indexed officer identity.",
             "Compare commissioning papers and dated endorsements before attributing the enlisted card’s job category.",("army",)),
    (401,1):("E P Ross","P-1",U,ARCHIVE,3,ARCHIVE,
             "Initials and a civilian grade do not safely disambiguate the visible period names. No unique earlier employer or full name was established.",
             "Request the signed appointment and expand initials only from that record.",()),
    EDWARD:("Edward J Ross","T-5",U,ARCHIVE,3,ID,
            "The exact field did not match. Eleven literal name cards remain nonmatching and cannot be assigned by initials alone.",
            "Use the signed full name and original protected field to resolve the common-name cluster.",("army",)),
    HARLOW:("Harlow N Ross","1/SGT",U,ARCHIVE,3,ID,
            "No exact field or initialized-name Army match was found; accessible period search results did not establish a civilian workplace.",
            "Check the original service record and possible field transcription.",("army",)),
    HENRY:("Henry H Ross","PVT",F,ARCHIVE,3,TEMPORAL,
           "Exact name and field match an Enlisted Reserve Corps record dated November 1942. No specific civilian role is supported by the intake code.",
           "Find call-to-active-duty papers and prior civilian employment separately.",("army",)),
    (401,5):("James E Ross","PFC MC",U,ARCHIVE,3,ARCHIVE,
             "Army enlisted name matches would not resolve this Marine Corps grade; no comparable field or matching dated posting was found.",
             "Check Marine muster rolls and signed full identity before making any civilian claim.",()),
    (401,6):("Lonella B Ross","CAF-4",U,ARCHIVE,3,ARCHIVE,
             "No literal initialized Army name or independently corroborated earlier civilian work was located.",
             "Use the civilian appointment and signed employment history.",("army",)),
    (401,7):("Martin B Ross","CPL",U,ARCHIVE,3,ARCHIVE,
             "The literal initialized name is absent from the checked Army intake names; no verified branch or earlier employer was found.",
             "Request the signed name, branch and original appointment file.",("army",)),
    MICHAEL:("Michael J Ross","CPL",F,ARCHIVE,3,TEMPORAL,
             "The matching field selects the January 1943 card among multiple literal-name Army entries. The civilian code does not support a named occupation.",
             "Find the pre-OSS transfer date and signed civilian workplace history.",("army",)),
    (401,9):("Muriel I Ross","",U,ARCHIVE,3,ARCHIVE,
             "No literal initialized-name Army card or inspected period source links an earlier employer to the ungraded filing.",
             "Request the signed full name and appointment; keep namesakes separate.",("army",)),
    (401,10):("Murray Ross","CAPT",U,ARCHIVE,3,ID,
              "Three exact-name Army enlisted cards do not identify the captain: the short officer field is not comparable, and no commission linked one candidate.",
              "Search the officer register and original orders with a birth year or earlier posting.",("army",)),
    OTTO:("Otto H Ross","T SGT",F,ARCHIVE,3,OCC,
          "Exact name and field match June 1941 Army intake and a post-office-clerk category. No employer or station is identified in that field.",
          "Locate a postal appointment or directory rather than assigning a government employer from the job category.",("army","code171")),
    ROBERT:("Robert T Ross","S SGT",F,ARCHIVE,3,TEMPORAL,
            "The August 1942 card agrees on field and name. Its sales category does not specify business, employer or the date he left it.",
            "Verify a named civilian appointment and dated Army-to-OSS sequence.",("army","code171")),
    (401,13):("Stanley Ross","PVT",U,ARCHIVE,3,ID,
              "The exact field did not retrieve a match. A broad common-name Army search exceeded the bounded lead limit and cannot be used to select a person.",
              "Obtain a middle name, birth cohort or signed field before narrowing the Army search.",("army",)),
    VICTOR:("Victor H Ross","Cpl",F,ARCHIVE,3,TEMPORAL,
            "The exact nonshared field and initialized name match a March 1943 entry and a residual managers and officials category, without naming a workplace.",
            "Find a contemporary job record and the actual Army-to-OSS transition.",("army","code171")),
    (401,15):("Walter M Ross","LT COL",U,ARCHIVE,3,ID,
              "The padded field missed. A single initialized-name enlisted card does not establish identity with the lieutenant colonel.",
              "Find commissioning and promotion records and compare the non-enlisted field to the jacket.",("army",)),
}


def verify(db, archive):
    printed = db.execute("""SELECT source_page,source_row_number,display_name,coalesce(rank_raw,''),
        coalesce(notes_raw,''),archive_location FROM source_records WHERE box_number=? ORDER BY 1,2""",(BOX,)).fetchall()
    assert printed == [(*k,*v[:2],"","230/86/39/06") for k,v in ROWS.items()]
    index, review = plan(db,400,401,True)
    eligible = {k:r for k,r in review.items() if (r["page"],r["row"]) in ROWS}
    assert {(r["page"],r["row"]) for r in eligible.values()}==set(CARDS)|set(MISMATCHES)|MISS
    assert {(r["page"],r["row"]) for r in eligible.values() if r["comparison_basis"]=="seven_digit_zero_padded_lead"}==PADDED
    assert not any(v["shared_identifier"] for v in eligible.values())
    observed = {}
    for c in _verified_scan(archive,index,ARMY_BULK_SHA256)[0]:
        v = eligible.get((c.source_record_id,c.person_id))
        if v:
            k = v["page"],v["row"]
            assert k not in observed
            observed[k] = c.alignment,c.entry_date_code,c.occupation_code,c.army_name,c.card_layout
    assert observed == ({k:("name_agrees",*v[:4]) for k,v in CARDS.items()}
                        | {k:("name_conflict",*v) for k,v in MISMATCHES.items()})
    for page,expected in ((400,(0,0,0,0,1,3,0,1,1,1,0,0,5,1,1,1,1)),
                          (401,(11,0,4,0,0,8,0,3,1,11,1,1))):
        probes = {}
        for r,last,first,mi,suffix,field in db.execute("""SELECT source_row_number,last_name,first_name,
            middle_name_or_initial,suffix,serial_number_normalized
            FROM source_records WHERE box_number=? AND source_page=? ORDER BY 1""",(BOX,page)):
            if page==401 and r in (1,5,13):
                continue
            probes[r] = NameProbe(tuple(_tokens(" ".join(filter(None,(last,first,mi,suffix))))),
                                  field or "",page==401 or bool(mi or suffix))
        hits = scan_name_leads(archive,probes)
        assert tuple(len(hits[r]) for r in probes)==expected
        if page==400:
            h, = hits[HARRY[1]]
            assert (h.entry_code,h.occupation_code,h.nativity_code,h.birth_year_code)==("290742","011","23","11")
            assert min(h.digit_differences for h in hits[CHESTER[1]])==1
            assert hits[ANTHONY[1]][0].digit_differences==1


def documents():
    idx,army,tech,code = official()
    docs = [dict(index_doc(idx,P,page,row,BOX),key=P+f"index{page}",
                 locator=f"Printed p. {page}, rows {span}; Box 661")
            for page,row,span in ((400,30,"30–46"),(401,1,"1–15"))]
    docs += [dict(army,key=P+"army",locator="Exact-field and bounded name comparisons; protected fields withheld"),
             dict(tech,key=P+"tech",locator="Images 45–46; Army entry and Enlisted Reserve Corps fields")]
    docs += [dict(code,key=P+f"code{i}",stable_url=code["stable_url"]+f"#page={i}",
                  locator=f"Physical image {i}; civilian occupation groups") for i in (171,172,173,178)]
    for key,url,title,author,repo,date,locator,quality in (
        ("uwsp","https://cdm17556.contentdm.oclc.org/digital/api/collection/findingaids/id/867/download#page=2","Guide to the Malcolm Rosholt Publications, 1850–1995",None,"University of Wisconsin–Stevens Point University Archives",None,"Collection 70, pp. 2–3; early jobs, college, China Press and military chronology",B),
        ("mo","https://files.shsmo.org/manuscripts/kansas-city/K0389.pdf#page=1","Malcolm Leviatt Rosholt Papers, K0389",None,"State Historical Society of Missouri Research Center–Kansas City",None,"Item K0389, introductory biography, p. 1; 1937 return, 1941 China News Service and 1942 commission",B),
        ("caption","https://hpcbristol.net/visual/ro-s001","Malcolm Rosholt working at The China Press, summer 1940","Malcolm Rosholt","University of Bristol, Historical Photographs of China","1940 (date given in caption)","Ro-s001; Rosholt’s typed verso caption; date conflicts with standard chronology",A),
        ("mill","https://cdm17556.contentdm.oclc.org/digital/api/collection/verticalfiles/id/3164/download#page=1","Story of a map","Malcolm Rosholt","University of Wisconsin–Stevens Point vertical files",None,"Clipping: history of his grandfather’s mill; contextual",C),
        ("nrhp","https://npgallery.nps.gov/NRHP/GetAsset/NRHP/10000232_text#page=11","National Register nomination: John Gilbert Rosholt House",None,"National Park Service","2010","10000232, Section 8, pp. 3–6; separate businesses, not a payroll record",A),
        ("airmuseum","https://www.nationalmuseum.af.mil/Visit/Museum-Exhibits/Fact-Sheets/Display/Article/196654/AFmuseum/china-operations/","China Operations",None,"National Museum of the United States Air Force",None,"China Air Task Force and March 1943 organization of the Fourteenth Air Force; context only",A),
        ("language","https://www.cambridge.org/core/journals/language/article/abs/vowellength-in-general-american-speech/06A9F913DF238E9F5895B5F17DF764C5","Vowel-Length in General American Speech","Harry A. Rositzke","Language / Linguistic Society of America","1939-06","Vol. 15, issue 2, pp. 99–109; Rochester author affiliation; date of original print issue",C),
        ("ur42","https://www.lib.rochester.edu/IN/RBSCP/Databases/Attachments/Reviews/1942/20-4/1942_April.pdf#page=9","University of Rochester Review, April 1942",None,"University of Rochester","1942-04","Vol. 20, no. 4, PDF image 9; Harry A. Rositzke identified as English instructor",B),
        ("ur43","https://www.lib.rochester.edu/IN/RBSCP/Databases/Attachments/Reviews/1943/22-2/1943_December.pdf#page=12","University of Rochester Review, December 1943",None,"University of Rochester","1943-12","Vol. 22, no. 2, printed p. 12; faculty and staff service roll names Rositzke as a lieutenant",B),
        ("post","https://www.washingtonpost.com/archive/local/2002/11/07/harry-rositzke-dies/955c40af-92e7-495b-8264-3ba89c50e90f/","Harry Rositzke Dies","Bart Barnes","The Washington Post","2002-11-07","Biographical and career paragraphs; earlier academic posts and wartime context",C),
        ("lat","https://www.latimes.com/archives/la-xpm-2002-nov-09-me-rositzke9-story.html","Harry Rositzke, 91; Ran CIA Spies Against USSR","Bart Barnes","Los Angeles Times","2002-11-09","Syndicated account of academic career; not independent corroboration",C),
        ("directory","https://www.libraryweb.org/rochcitydir/images/1943/1943q-r.pdf#page=39","Rochester City Directory, 1943: Q–R",None,"Central Library of Rochester and Monroe County","1943","Print p. 728; film assistant entry, address neither retained nor republished",C),
        ("oss-roster","https://www.archives.gov/files/research/jfk/releases/104-10165-10120.pdf","OSS Battle Participation and Recognition rosters","Office of Strategic Services","National Archives and Records Administration","1945","104-10165-10120, named Capt. Harry A. Rositzke entry; wartime service only",A),
        ("nps-rosher","https://www.nps.gov/goga/learn/historyculture/upload/17975fa-Don-DeNevi-Research-and-Manuscript-Collection-Autosaved.pdf","Don DeNevi Research and Manuscript Collection, 1885–1980",None,"Golden Gate National Recreation Area, National Park Service",None,"Finding aid p. 116, item .0865; January 1944 photograph caption",A),
        ("whitney","https://assets.cengage.com/gale/psm/8362000C.pdf#page=15","Guide to Papers of Major General Courtney Whitney, USA, 1942–1947",None,"MacArthur Memorial Archives; Gale",None,"Guide p. 14, Major Douglas A. Rosher folder pointer",B),
    ):
        docs.append(source(P+key,url,title,author,repo,date,locator,quality))
    return docs


def roles(k):
    if k==ROSHOLT:
        return [
            result(None,None,"Work at his grandfather’s sawmill","unknown","high",B,"At age fourteen; exact dates unknown",EARLY,
                "The Wisconsin finding aid describes Rosholt working at his grandfather’s custom sawmill as a youth.",
                "The mill history supports the workplace context, not legal ownership or pay arrangements during his work.",
                ("uwsp",),("mill","nrhp"),location=("Rosholt","Wisconsin","United States")),
            result(None,None,"Sawmill worker","employment","high",B,"One spring after high school, before college",EARLY,
                "The finding aid records one spring of sawmill work at Eagle River, Wisconsin.",
                "It does not identify the employer or exact year. This is a separate earlier job, not the family mill.",
                ("uwsp",),location=("Eagle River","Wisconsin","United States"),field="unnamed"),
            result("spokane","Spokane College","Student","student","high",B,"Before transfer to St. Olaf College",EARLY,
                "Both archival biographies place Rosholt at Spokane College before his transfer.",
                "No attendance dates, campus identifier or employment are documented.",
                ("uwsp","mo")),
            result("st-olaf","St. Olaf College","Student; bachelor’s degree","student","high",B,"Graduated in 1931",EARLY,
                "The Wisconsin finding aid identifies St. Olaf as his degree institution in 1931.",
                "This earlier affiliation is education, not an employer.",
                ("uwsp","mo"),end="1931",location=("Northfield","Minnesota","United States")),
            result("aaf","U.S. Army Air Force","Commissioned first lieutenant","military_assignment","medium",B,
                "Commission in 1942; early posting and transfer dates unknown",OPEN,
                "Rosholt received an Army Air Forces commission as a first lieutenant in 1942.",
                "The commission is distinct from the Fourteenth Air Force liaison assignment and is not identified as an immediate OSS predecessor.",
                ("uwsp","mo"),start="1942"),
        ]
    if k==HARRY:
        return [
            result("hamburg","University of Hamburg","Experimental phonetics fellow","student","medium",C,
                "Fellowship and study in 1935–1936",EARLY,
                "The obituary documents experimental phonetics study on a fellowship at the University of Hamburg.",
                "The fellowship is study, not evidence of a Hamburg payroll or teaching appointment.",
                ("post",),("lat",),start="1935",end="1936",location=("Hamburg","Hamburg","Germany")),
            result("harvard","Harvard University","Teaching; title not established","employment","medium",C,
                "Within a combined 1936–1942 teaching span",EARLY,
                "The published obituary identifies Harvard as one of Rositzke’s pre-service teaching employers.",
                "The combined date range covers three universities. It is not the date range of the individual Harvard appointment.",
                ("post",),("lat",),field="named"),
            result("omaha","University of Omaha","Teaching; title not established","employment","medium",C,
                "Within a combined 1936–1942 teaching span",EARLY,
                "The published obituary identifies the University of Omaha as one of Rositzke’s pre-service teaching employers.",
                "Neither precise years nor rank were established; retain the wartime-era institutional name.",
                ("post",),("lat",),field="named"),
            result("army","U.S. Army","Army entry; unit unknown","military_assignment","medium",A,
                "Army intake dated July 29, 1942; later university roster lists a lieutenant",OPEN,
                "The strongly supported name candidate records a July 29, 1942 Army entry; the university reported Rositzke as a lieutenant in 1943.",
                "The dates and branch support an Army pathway, not a dated OSS transfer or preceding unit.",
                ("army","ur43"),("language","post"),start="1942-07-29"),
        ]
    if k not in CARDS:
        return []
    raw,code,_,layout,page,label = CARDS[k]
    date = historical_entry_date(raw)
    preformal = k in {ANDREW,OTTO}
    grade,basis = ("high",EARLY) if preformal else ("medium",OPEN)
    title = "Enlisted Reserve Corps entry" if layout==RES else "Army entry (unit unknown)"
    vals = [result("army","U.S. Army",title,"military_assignment",grade,A,"Recorded entry date",basis,
                   f"The matching Army record dates entry to {date}.",
                   "Reserve entry is not active-duty activation; no OSS transfer date is given." if layout==RES
                   else "The Army entry does not establish the first unit or effective OSS transfer date.",
                   ("army","tech"),start=date)]
    if label:
        vals.append(result(None,None,label,"unknown",grade,A,"Civilian category at Army intake",basis,
                    f"The fitting Army card gives civilian category {code}: {label}.",
                    "The classification does not identify a specific employer, occupation dates or a particular posting.",
                    ("army",f"code{page}")))
    return vals


def revise(db,b,key,org_key,name,statement,timing,support,context=(),**updates):
    q = db.execute("SELECT * FROM affiliations WHERE affiliation_id=?",(_stable_id("affiliation",key),))
    existing = dict(zip((c[0] for c in q.description),q.fetchone(),strict=True))
    existing.update(updates)
    for col in ("affiliation_id","organization_id","created_at","updated_at"):
        existing.pop(col)
    b["affiliations"].append(dict(existing,key=key,organization_key=P+org_key,research_notes=timing))
    b["claims"].append(dict(key=key.replace("-b821","-claim-b821"),person_id=existing["person_id"],affiliation_key=key,
        claim_type="last_civilian_pre_service" if existing["last_civilian_pre_service"] else "other_pre_oss_affiliation",
        claim_text=statement,evidence_paraphrase=statement,
        identity_match_assessment=name,match_notes=name,temporal_assessment=timing,source_quality=existing["source_quality"],
        claim_confidence=existing["claim_confidence"],publication_status=existing["publication_status"],
        sources=[dict(source_key=P+s) for s in support]+[dict(source_key=P+s,support_type="context_only") for s in context]))


def build(db,archive,started,completed):
    assert datetime.fromisoformat(started)<=datetime.fromisoformat(completed)
    verify(db,archive)
    docs = documents()
    orgs = [existing_org(db,P+k,oid) for k,oid in (
        ("army",ARMY_ID),("harvard","45ddf347-21c6-59f5-a8ae-517418adf941"),
        ("st-olaf","e69bd0ad-fe68-59a9-a495-d65c4d03ba8f"),("aaf","50fac628-225d-5afe-a83a-88220e3d6f42"),
    )]
    for k,aid in (("press","malcolm-rosholt-china-press-b821"),("china-news","malcolm-rosholt-china-news-b821"),
                  ("fourteenth","malcolm-rosholt-fourteenth-af-b821"),("rochester","harry-rositzke-rochester-b821")):
        oid, = db.execute("SELECT organization_id FROM affiliations WHERE affiliation_id=?",(_stable_id("affiliation",aid),)).fetchone()
        orgs.append(existing_org(db,P+k,oid))
    for k,name,kind,city,region,country,note in (
        ("spokane","Spokane College","college",None,None,"United States","The name as recorded by both finding aids; no modern successor asserted."),
        ("hamburg","University of Hamburg","university","Hamburg","Hamburg","Germany","Fellowship and study do not establish a payroll relationship."),
        ("omaha","University of Omaha","university","Omaha","Nebraska","United States","Historic name as given in the obituary; not replaced by a modern name."),
    ):
        orgs.append(dict(key=P+k,canonical_name=name,historical_name=name,organization_type=kind,
                         sector="academia_and_research",city=city,state_or_region=region,country=country,normalization_notes=note))
    b,ids = None,{}
    leads = {JOSEPH,CHESTER,ANTHONY,DARRELL,(401,10),(401,15)}
    for page in (400,401):
        cases = {r:(name,BOX,old,n,identity,status,["Andrew Roskos Jr."] if (pg,r)==ANDREW else None,
                    match,f"Box 661: {follow}",refs,roles((pg,r)))
                 for (pg,r),(name,_,identity,old,n,status,match,follow,refs) in ROWS.items() if pg==page}
        bb = assemble(db,started,completed,docs,orgs,cases,prefix=P,reviewer=REVIEWER,page=page,access_date=DATE)
        for att in bb["research_attempts"]:
            r = int(att["key"].rsplit("-",1)[1])
            ids[page,r] = att["person_id"]
            att.update(key=f"{P}attempt-{page}-{r}",query_variant_type="box661_documentary_review",
                       query_text=f"{cases[r][0]}: initialized name, documented variants, wartime indexes and earlier work; "
                                  + ("; ".join(cases[r][9]) or "ambiguous institution and archival context checks"),
                       candidate_sources_rejected=int((page,r) in leads or (page,r) in {(400,42),(400,44),EDWARD,(401,13)}),
                       rejection_reasons=cases[r][7])
        if b is None:
            b = bb
        else:
            for field in ("research_attempts","person_updates","affiliations","claims"):
                b[field].extend(bb[field])
    revise(db,b,"malcolm-rosholt-china-press-b821","press",ROSHOLT_MATCH,
           "Malcolm Rosholt worked as a journalist for The China Press in Shanghai beginning in 1931.",
           "Institutional biographies place his first Shanghai period in 1931–1937. His separately documented 1940 caption prevents fixing the final end date.",
           ("uwsp","mo"),("caption",),end_date=None,date_precision="From 1931; first documented period to 1937, 1940 caption disputed")
    revise(db,b,"malcolm-rosholt-china-news-b821","china-news",ROSHOLT_MATCH,
           "China News Service was Rosholt’s last documented civilian employer before his 1942 commission.",
           "Both archival biographies place the San Francisco work in 1941 and the Army Air Forces commission in 1942. The later OSS effective date is unknown.",
           ("uwsp","mo"))
    revise(db,b,"malcolm-rosholt-fourteenth-af-b821","fourteenth",ROSHOLT_MATCH,
           "Rosholt served as a Fourteenth Air Force liaison officer in China during World War II.",
           "The Fourteenth Air Force was not formed until March 1943. A 1942 commission cannot establish membership in that unit in 1942, and the OSS sequence is still unverified.",
           ("uwsp","mo"),("airmuseum","caption"),start_date=None,
           date_precision="No earlier than March 1943; exact attachment dates and OSS sequence unknown")
    revise(db,b,"harry-rositzke-rochester-b821","rochester",HARRY_MATCH,
           "Harry Rositzke was an English instructor at the University of Rochester, his last documented civilian employer before wartime military service.",
           "A 1939 period article gives the affiliation, the April 1942 university review identifies his title, and its December 1943 roster places him in the Army. The sources do not fix his initial appointment date.",
           ("language","ur42","ur43","post"),("army","oss-roster"),role_title="English instructor",
           date_precision="Affiliated by 1939, named as instructor in April 1942; exact appointment dates unknown")
    revise(db,b,"barbara-rositzke-rochester-b821","rochester",BARBARA_MATCH,
           "A 1943 Rochester directory probably identifies Barbara Rositzke as a film assistant at the University of Rochester news bureau.",
           "An annual directory supplies a workplace observation, not an employment end date or proof that the role preceded OSS. The earlier unspecific prewar label is removed.",
           ("directory",),("post",),end_date=None,pre_oss_temporal_basis=OPEN,
           date_precision="Listed in 1943; dates relative to OSS unknown")
    for k in sorted(leads):
        pg,r = k
        match,follow = ROWS[k][6:8]
        conflict = k in {CHESTER,ANTHONY}
        b["claims"].append(dict(key=f"{P}identity-{pg}-{r}",person_id=ids[k],claim_type="identity",
            claim_text=match,evidence_paraphrase=match,identity_match_assessment=match,match_notes=follow,
            temporal_assessment="The file comparison cannot attribute a civilian occupation or earlier posting.",
            source_quality=A,claim_confidence="conflicting" if conflict else "low",
            publication_status="conflicting" if conflict else "withheld_low_confidence",
            sources=[dict(source_key=P+f"index{pg}",locator_override=f"Printed p. {pg}, row {r}"),
                     dict(source_key=P+"army")]))
    b["claims"].append(dict(key=P+"china-press-date-conflict",person_id=ids[ROSHOLT],
        affiliation_key="malcolm-rosholt-china-press-b821",claim_type="other_pre_oss_affiliation",
        claim_text="Rosholt’s own China Press photograph caption gives summer 1940, in tension with finding aids that end his Shanghai residence in 1937.",
        evidence_paraphrase="The verso caption places him on the China Press night desk in summer 1940. The archival career narratives place his U.S. return in 1937, followed by lectures and San Francisco work.",
        identity_match_assessment=ROSHOLT_MATCH,match_notes="The dispute concerns whether the later caption date is accurate or indicates a separate return.",
        temporal_assessment="Earlier employment is established. No continuous service through 1940 or separate rehire is established.",
        source_quality=A,claim_confidence="conflicting",publication_status="conflicting",
        sources=[dict(source_key=P+"caption"),dict(source_key=P+"uwsp",support_type="contradicts"),
                 dict(source_key=P+"mo",support_type="contradicts")]))
    return b


if __name__=="__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--database",type=Path,required=True)
    parser.add_argument("--army-zip",type=Path,required=True)
    parser.add_argument("--started",required=True)
    parser.add_argument("--completed",required=True)
    args = parser.parse_args()
    with closing(sqlite3.connect(args.database.resolve().as_uri()+"?mode=ro&immutable=1",uri=True)) as db:
        b = build(db,args.army_zip,args.started,args.completed)
    EvidenceBundle.model_validate(b)
    OUT.write_text(json.dumps(b,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
