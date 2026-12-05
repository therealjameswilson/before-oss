"""Produce the reviewed two-page Box 653 cohort and supersede a namesake claim."""
import argparse
from contextlib import closing
from datetime import datetime
import json
from pathlib import Path
import sqlite3

from oss_research.evidence import EvidenceBundle
from oss_research.sources.army_bulk import ARMY_BULK_SHA256, _verified_scan, historical_entry_date
from scripts.compare_reviewed_army_fields import plan
from scripts.generate_batch1061_bundle import sources as official
from scripts.generate_batch1064_opening_bundle import ROOT, source
from scripts.generate_batch1270_access_resolutions import index_doc
from scripts.generate_batch1276_box527_recheck import C, existing_org
from scripts.generate_batch1388_box652_closeout import A, B, ARCHIVE, EARLY, ENTRY, OCC, OPEN, TEMPORAL, result, assemble
from scripts.generate_batch1280_box541_recheck import ARMY_ID

DATE, BOX, P = "2026-12-05", 653, "b1389-box653-"
OUT = ROOT / f"research/evidence-box653-closeout_batch-1389_{DATE}.json"
REVIEWER = "Before OSS: Box 653 documentary review"
U, H, F = "unresolved", "high_confidence", "confirmed"
I = "needs_identity_review"
FRED, CORNELIA, STUART, SVERRE, WILLY, RODD = (397,3), (396,41), (396,43), (396,39), (396,36), (396,46)
FRED_ID = ("The exact nonshared protected field links the indexed corporal to the Army's 1943 card for Fred J. Rodell, "
           "born in Germany in 1920. The Holocaust Museum Houston identifies the German-born 1920 Fred Rodell as "
           "Alfred Rosenfeld and reports his 1943 draft and wartime intelligence service. The independently documented "
           "Philadelphia-born Yale professor was born in 1907 and is a different person.")
CORNELIA_ID = ("The unusually specific name matches the April 1946 Dartmouth account and Cornelia Rockwell O'Neill's "
               "published obituary, both of which identify wartime OSS service. The family account independently identifies "
               "her pre-service schools and role, not the official name of the employing office.")
SVERRE_ID = ("The exact nonshared protected field agrees on surname and middle initial; the Army card reads SVBRRE. "
             "Its 1920 Norway nativity agrees with the Norwegian archive's exact initialized name and documented "
             "Rogne/Rockne variants. The original Box 653 personnel jacket remains unexamined.")
NO_HIT = {(396,33),(396,46),(397,2),(397,5),(397,7)}
# After the entry date: occupation code, nativity code, birth year, and Army card spelling.
CARDS = {
    (396,34):("name_conflict","070442","688","32","17","ROCK MER E W",174,"Mechanical treatment of metals, not elsewhere classified"),
    (396,35):("name_agrees","170241","999","32","18","ROCK STEVE A",None,None),
    (396,38):("name_agrees","170341","175","O9","08","ROCKMAN ABRAHAM H",171,"Salespersons"),
    SVERRE:("name_conflict","070942","948","M4","20","ROCKNE SVBRRE B",174,"Sailors and deckhands, except U.S. Navy"),
    STUART:("name_agrees","111044","993","23","17","ROCKWELL STUART W",None,None),
    (396,45):("name_agrees","090243","056","34","23","RODBELL OSCAR",171,"Photographers"),
    FRED:("name_agrees","100243","627","N1","20","RODELL FRED/ J",173,"Fabrication of textile products, not elsewhere classified"),
}
# Name, printed grade, old status, prior attempts, new identity and research status, notes, next step, source checks.
ROWS = {
    (396,33):("Jacob A Rock","T-5",ARCHIVE,2,U,ARCHIVE,"Exact checked Army field did not match. Shortened name leads supply no independent identifier.","Verify protected field and signed work history.",()),
    (396,34):("Merle W Rock","Cpl",ARCHIVE,2,F,OCC,"The exact nonshared field matches the Army card with damaged given name MER E. Its April 1942 entry predates OSS; it does not identify a particular metalworking trade or employer.","Check signed name and earlier workplace.",()),
    (396,35):("Steve A Rock","Pfc",ARCHIVE,2,F,TEMPORAL,"The exact February 1941 Army card predates OSS; its nonspecific civilian category names no trade or employer.","Find dated unit and civilian work histories.",()),
    WILLY:("Willy H Rocker","S/Lt",ARCHIVE,2,"probable",I,"The French archive indexes Willy Rocker and an archival compilation associates the rare name with wartime OSS. Neither supplies the H. in this index, a signed match, or an employer before the wartime assignment.","Compare SHD GR 16 P 516548 and signed OSS appointment; retain the French note without inferring citizenship or a prior unit.",("rocker-shd","rocker-study")),
    (396,37):("Alice E Rockett","Caf-5",ARCHIVE,2,U,ARCHIVE,"No dated workplace or signed appointment links the CAF-5 filing to a candidate. Grade alone does not identify a wartime employer.","Find the signed CAF appointment and prior work statement.",()),
    (396,38):("Abraham H Rockman","Cpl",ARCHIVE,4,F,OCC,"The exact March 1941 Army match predates OSS and records a sales category without a store, trade, or firm.","Find a signed, dated employer and the unit before OSS.",()),
    SVERRE:("Sverre B Rockne","T-5",ARCHIVE,2,F,TEMPORAL,SVERRE_ID,"Verify when he left the merchant fleet and locate initial Army and OSS orders; do not infer the contractual shipowner.",("rockne-register","rockne-ship","rockne-inquiry")),
    (396,40):("Lee C Rocksien","1st Lt",ARCHIVE,2,U,ARCHIVE,"No second identifier bridges the unusual name to a precisely dated civilian employer or unit.","Request signed commission and earlier job or posting.",()),
    CORNELIA:("Cornelia Rockwell","Caf-6",ARCHIVE,2,H,TEMPORAL,CORNELIA_ID,"Verify the legal name and payroll office of the student exchange program and the signed date of transfer.",("cornelia-alumni","cornelia-family","cornelia-obit","rg229")),
    (396,42):("Dorothy Rockwell","",ARCHIVE,2,U,ARCHIVE,"The unranked filing has no corroborating identifier; adjacent Cornelia and Stuart filings supply neither kinship nor work.","Obtain signed name and independent pre-OSS employment evidence.",()),
    STUART:("Stuart W Rockwell","Pfc","completed",2,F,"completed","Distinctive name, Army card, first-person accounts and contemporary Foreign Service announcements identify the same diplomat. These sources distinguish his pre-draft Panama post from later Army and OSS work.","Original orders could identify the precise initial unit and transfer date.",("stuart-oral","stuart-loc","stuart-1941","stuart-1942")),
    (396,44):("Laura W Rockwood","P-2",ARCHIVE,2,U,ARCHIVE,"No attributable contemporaneous appointment or named company was located; the grade does not specify the prior work.","Find signed name and dated agency or civilian personnel records.",()),
    (396,45):("Oscar Rodbell","T-5",ARCHIVE,2,F,TEMPORAL,"The exact February 1943 Army card gives a photography category without studio or employer. No start of OSS duty was established.","Identify the studio or client, if recorded, and first transfer orders.",()),
    RODD:("John B Rodd","Capt","conflicting_sources",2,"conflicting","conflicting_sources","The short padded comparison failed and the protected field is shared. A differently named officer or generic captain listing does not resolve the existing conflict.","Request signed original orders and distinct Army career identifiers.",()),
    (397,1):("Ann Rodefeld","",ARCHIVE,2,U,ARCHIVE,"The unranked name supplies no signed bridge to a dated institution; nearby spellings are not documented aliases.","Verify complete name and dated earlier work.",()),
    (397,2):("James A Rodeghiero","Pvt",ARCHIVE,2,U,ARCHIVE,"Exact protected-field comparison was negative; a same-name lead does not show the same man or his employer.","Compare signed enlistment, protected field and service record.",()),
    FRED:("Fred Rodell","Cpl","verified_employer_found",4,F,OCC,FRED_ID,"Identify the unnamed New York restaurant and dates; look for work intervening before the February 1943 draft and the first unit.",("fred-museum","fred-oss-roster","fred-yale")),
    (397,4):("Agnes L Rodenberg","Caf-3",ARCHIVE,2,U,ARCHIVE,"No independent dated match links the indexed CAF-3 to an earlier institution or employer.","Find original signed appointment and women's federal personnel records.",()),
    (397,5):("Robert R Rodenberg","1st Lt",ARCHIVE,2,U,ARCHIVE,"The padded comparison for the short officer field is negative, which does not disprove commissioned service.","Compare Army officer roster and signed commission.",()),
    (397,6):("Gertrude S Roderick","Caf-3",ARCHIVE,2,U,ARCHIVE,"No inspected result distinguishes this initialized CAF entry from namesakes or identifies an earlier employer.","Verify signed name, place, and relevant personnel statement.",()),
    (397,7):("John P Roderick","Sgt",ARCHIVE,2,U,ARCHIVE,"The exact Army comparison found no entry, not a finding of no Army service.","Compare original protected field and earlier duty orders.",()),
    (397,8):("Robert W Roderick","",ARCHIVE,2,U,ARCHIVE,"A Robert Roderick collection reference without W. or equivalent identification does not establish a match.","Compare signed full name and a second contextual identifier.",()),
    (397,9):("James C Rodes","1st Lt",ARCHIVE,2,U,ARCHIVE,"The rank and initialized name alone do not corroborate possible wartime records of similar names.","Seek the signed commission and pre-OSS posting.",()),
    (397,10):("Robert E Rodes","Maj",ARCHIVE,2,"probable",I,"A scholarly account ties the postwar Moroccan businessman to OSS, but the first name and initial do not bridge his archived papers to this major's protected field. The Civil War general is a namesake. The trade association is postwar evidence.","Check signed wartime orders and the Truman papers; do not project the postwar trade association into the wartime record.",("rodes-truman","rodes-study")),
}


def roles(k):
    if k == CORNELIA:
        return [
            result(None,"Institute of International Affairs","Student exchange program worker","professional_affiliation","medium",C,
                   "July 1942 start reported; transfer estimate not an exact date","explicit_immediate",
                   "A family account says Cornelia Rockwell worked on student exchanges in Washington beginning in July 1942 and transferred to OSS. A 1946 account also places Inter-American Affairs before OSS.",
                   "The printed Institute of International Affairs and Inter-American Affairs references do not settle the precise employing institution. RG 229 identifies the similarly named coordinator's office but does not list Rockwell's own appointment.",
                   ("cornelia-family","cornelia-alumni"),("rg229",),start="1942-07",location=("Washington","District of Columbia","United States"),immediate=True),
            result("smith","Smith College","Student","student","high",C,"Attendance for one year; dates not given",EARLY,
                   "Cornelia Rockwell attended Smith College before the University of Minnesota.",
                   "The sources report attendance, not employment or a Smith degree.",("cornelia-family","cornelia-obit")),
            result("minnesota","University of Minnesota","Languages student","student","high",C,"Degree reported in June 1942",EARLY,
                   "Cornelia Rockwell studied languages at the University of Minnesota and reportedly graduated in June 1942.",
                   "The family account provides the degree date and the obituary corroborates attendance. Neither reports university employment.",
                   ("cornelia-family","cornelia-obit"),end="1942-06"),
        ]
    roles = []
    if k == SVERRE:
        roles.append(result("merchant","Norwegian merchant fleet","Merchant seafarer aboard M/S Pleasantville","professional_affiliation","high",B,
                     "Crew agreement 28 May to 8 June 1942",EARLY,
                     "The Norwegian seafarer register identifies Sverre B. Rogne (Rockne) as crew on the M/S Pleasantville between 28 May and 8 June 1942.",
                     "This voyage predates OSS and his Army enlistment. The register does not name a contractual employer or show this was his last civilian assignment.",
                     ("rockne-register","rockne-ship"),("rockne-inquiry","army","nativity"),start="1942-05-28",end="1942-06-08"))
    if k == FRED:
        roles.append(result(None,None,"Restaurant porter","employment","high",B,"After arrival in New York; definitely before 1943 draft",EARLY,
                     "Holocaust Museum Houston reports that Fred Rodell worked as a restaurant porter in New York after arriving in the United States.",
                     "The restaurant, exact employment dates and whether this was his last job before service are unknown. The separate Army textile-category observation does not name an employer.",
                     ("fred-museum",),("army",),location=("New York","New York","United States"),field="unnamed"))
    if k not in CARDS or k == STUART:
        return roles
    _,entry,code,_,_,_,page,label=CARDS[k]
    earlier=k in {(396,34),(396,35),(396,38)}
    confidence,basis=("high",EARLY) if earlier else ("medium",OPEN)
    time=historical_entry_date(entry)
    roles.append(result("army","U.S. Army","Army entry (unit unknown)","military_assignment",confidence,A,
                 "Date on Army enlistment card",basis,f"The exact matched Army card records entry on {time}.",
                 "Army intake is not a named first posting, last pre-OSS unit or date of transfer to OSS.",("army","tech"),start=time))
    if label:
        roles.append(result(None,None,label+" (Army civilian category)","unknown",confidence,A,
                     "Civilian category recorded at Army entry",basis,f"The matched Army card records civilian category {code}: {label}.",
                     "The card does not name an employer, show the exact duties, or date this civilian work.",("army",f"code{page}")))
    return roles


def verify(db, archive):
    rows=db.execute("""SELECT source_page,source_row_number,s.display_name,coalesce(rank_raw,''),coalesce(notes_raw,''),archive_location
        FROM source_records s JOIN person_source_links USING(source_record_id) WHERE box_number=653""").fetchall()
    assert len(rows)==len(ROWS)==24 and {(p,r) for p,r,*_ in rows}==ROWS.keys()
    for p,r,name,rank,note,loc in rows:
        assert (name,rank,note,loc)==(*ROWS[p,r][:2],"French" if (p,r)==WILLY else "","230/86/39/05")
    keys, rec=plan(db,396,397,True)
    selected={k:(d["page"],d["row"]) for k,d in rec.items() if (d["page"],d["row"]) in ROWS}
    assert set(selected.values())==set(CARDS)|NO_HIT
    for k,row in selected.items():
        assert rec[k]["shared_identifier"]==(row==RODD)
    hits={}
    for a in _verified_scan(archive,keys,ARMY_BULK_SHA256)[0]:
        row=selected.get((a.source_record_id,a.person_id))
        if row:
            assert row not in hits and a.card_layout==ENTRY
            hits[row]=(a.alignment,a.entry_date_code,a.occupation_code,a.nativity_code,a.birth_year_code,a.army_name)
    assert hits=={k:v[:6] for k,v in CARDS.items()}


def docs():
    idx,army,tech,code=official()
    sources=[
        dict(index_doc(idx,P,396,33,BOX), locator="Printed p. 396, rows 33–46; Box 653; protected fields withheld"),
        dict(index_doc(idx,P,397,1,BOX),key=P+"index397",locator="Printed p. 397, rows 1–10; Box 653; protected fields withheld"),
        dict(army,key=P+"army",locator="Box 653 exact/comparison-only Army checks; protected fields withheld"),
        dict(tech,key=P+"tech",locator="Physical images 45–46; Army intake date and civilian field layouts"),
        dict(code,key=P+"nativity",stable_url=code["stable_url"]+"#page=159",
             locator="Physical image 159; TM 12-310 country code table, Germany N1 and Norway M4"),
    ]
    sources += [dict(code,key=P+f"code{i}",stable_url=code["stable_url"]+f"#page={i}",locator=f"Physical image {i}; civilian category table") for i in (171,173,174)]
    for key,url,title,creator,repo,date,loc,grade in [
        ("fred-museum","https://hmh.mwmdigital.com/survivor/143/","Fred Rodell: survivor biography",None,"Holocaust Museum Houston",None,"Names Alfred Rosenfeld; gives birth, immigration, restaurant work and 1943 draft",B),
        ("fred-oss-roster","https://rijo.hier-im-netz.de/pdf_2/EN_BY_JU_soldiers.pdf#page=16","Allied soldiers and resistance fighters from Nuremberg and Fürth",None,"Rijo Research",None,"Physical image 16, entry 151, Fred Rodell (Rosenfeld), OSS",C),
        ("fred-yale","https://library.haverford.edu/finding-aids/files/827.1.pdf#page=5","Fred Rodell Papers: Biographical/Historical note",None,"Haverford College Libraries",None,"Collection 827.1, physical image 5; documents the different Philadelphia-born law professor",B),
        ("cornelia-family","https://lims.minneapolismn.gov/download/Agenda/1263/2025/PLAN11707_103514thAveSE_StaffReportwithattachments.pdf#page=308","Morse family history: Cornelia (Rockwell) O'Neill",None,"City of Minneapolis, PLAN11707 staff report attachments",None,"Printed p. 252, physical image 308; education, Washington student exchanges and explicit transfer to OSS",C),
        ("cornelia-alumni","https://archive.dartmouthalumnimagazine.com/article/1946/4/1/1931","Dartmouth Alumni Magazine class notes: 1931","Charles Kendall O'Neill, letter","Dartmouth Alumni Magazine","1946-04","Contemporary letter names Cornelia Rockwell, Smith, Minnesota, Inter-American Affairs and OSS",C),
        ("cornelia-obit","https://www.legacy.com/us/obituaries/nytimes/name/cornelia-o-neill-obituary?id=29079588","Cornelia Rockwell O'Neill obituary",None,"The New York Times via Legacy.com","2008-06","Biographical paragraphs on Smith, Minnesota and OSS",C),
        ("rg229","https://www.archives.gov/research/foreign-policy/related-records/rg-229.html","Records of the Office of Inter-American Affairs",None,"National Archives",None,"RG 229, administrative history; names of the coordinator's office, not personal employment",A),
        ("rockne-register","https://krigsseilerregisteret.no/en/sjofolk/657504","Sverre B. Rogne (Rockne): Seafarer register",None,"Norwegian Centre for War Sailor History",None,"Seafarer 657504; Oslo and 1920 birth, archived names and ship assignments",B),
        ("rockne-ship","https://www.krigsseilerregisteret.no/skip/22663","M/S Pleasantville: crew register",None,"Norwegian Centre for War Sailor History",None,"Ship 22663; named crew agreement beginning 28 May and ending 8 June 1942",B),
        ("rockne-inquiry","https://krigsseilerregisteret.no/forlis/221313","M/S Pleasantville inquiry: 8 June 1942",None,"Norwegian Centre for War Sailor History",None,"Norwegian maritime inquiry transcription, named crew",A),
        ("rocker-shd","https://www.museedelaresistanceenligne.org/musee/doc/pdf/ressource_source/SHDGR_16P_R.pdf#page=413","Dossiers administratifs de résistantes et résistants, Lettre R",None,"Service historique de la Défense",None,"Physical image 413; GR 16 P 516548, Willy Rocker",A),
        ("rocker-study","https://www.resistance-brest.net/IMG/pdf/infiltrations_en_francedec2024.pdf#page=160","Historique des infiltrations en France, wartime archive compilation",None,"Résistance Brest", "2024-12","Physical image 160; rare name in wartime OSS roster context, not a settled pre-OSS role",C),
        ("rodes-truman","https://www.archives.gov/research/accessions/2013-quarter-2","Accessions and Openings, 2nd Quarter FY 2013",None,"National Archives",None,"Truman Library entry for Robert Rodes, papers dated 1949–1967",A),
        ("rodes-study","https://www.academia.edu/38117242/The_Journal_of_North_African_Studies_Publication_details_including_instructions_for_authors_and_subscription_information_Networking_for_independence_the_Moroccan_nationalist_movement_and_its_global_campaign_against_French_colonialism","Networking for independence: the Moroccan nationalist movement and its global campaign against French colonialism","David Stenner","Journal of North African Studies","2012","DOI 10.1080/13629387.2012.680281; economic networks section identifies postwar Robert E. Rodes, not the precise wartime commission",C),
        ("stuart-oral","https://www.trumanlibrary.gov/library/oral-histories/rockwell","Stuart W. Rockwell Oral History Interview","Richard D. McKinzie, interviewer","Harry S. Truman Presidential Library", "1976","Printed pp. 1–5, college, Panama, draft and later OSS service",A),
        ("stuart-loc","https://tile.loc.gov/storage-services/service/mss/mfdip/2004/2004roc01/2004roc01.pdf#page=2","Interview with Stuart W. Rockwell",None,"Library of Congress / ADST",None,"Image 2, 1940 exams, 1941 Foreign Service entry, Panama vice consul",A),
        ("stuart-1941","https://afsa.org/sites/default/files/fsj-1941-03-march_0.pdf#page=41","The Foreign Service Journal: new appointments",None,"American Foreign Service Association","1941-03","Image 41; initialized name and Harvard 1935–1939",C),
        ("stuart-1942","https://afsa.org/sites/default/files/fsj-1942-05-may_0.pdf#page=44","The Foreign Service Journal: changes in the Foreign Service",None,"American Foreign Service Association","1942-05","Image 44; Stuart W. Rockwell designated third secretary and vice consul in Panama",C),
    ]:
        sources.append(source(P+key,url,title,creator,repo,date,loc,grade))
    return sources


def revise(bundle):
    base=ROOT/"research"
    fred=json.loads((base/"evidence-page397-rodefeld-rodnick-review_batch-814_2026-10-15.json").read_text())
    target="fred-rodell-yale-law-b814"
    prev=next(a for a in fred["affiliations"] if a["key"]==target)
    reason="Rejected namesake attribution. The 1920 Germany Army card agrees with the Holocaust Museum Houston's Alfred Rosenfeld/Fred Rodell, not the Philadelphia-born Yale professor."
    bundle["affiliations"].append(dict(prev,last_civilian_pre_service=False,publication_status="rejected",claim_confidence="unresolved",research_notes=reason))
    for key in ("identity-fred-rodell-b814","last-civilian-fred-rodell-yale-b814"):
        c=next(c for c in fred["claims"] if c["key"]==key)
        bundle["claims"].append(dict(c,claim_text=reason,evidence_paraphrase=reason,identity_match_assessment=FRED_ID,
            match_notes=reason,publication_status="rejected",claim_confidence="unresolved",
            sources=[dict(source_key=P+s,support_type=t) for s,t in (("fred-museum","contradicts"),("fred-yale","contradicts"),("army","contradicts"),("nativity","context_only"),("index397","context_only"))]))
    stuart=json.loads((base/"evidence-page396-rocca-rodd-review_batch-813_2026-10-15.json").read_text())
    for suffix,fields,note,links in [
        ("army",dict(start_date="1944-10-11",end_date=None,date_precision="Army intake dated; first OSS orders not inspected"),
         "The Army card dates Rockwell's 11 October 1944 intake. He describes joining OSS after being drafted; there is no verified end date for his pre-OSS Army assignment or specific first unit.",("army","stuart-oral")),
        ("state",dict(start_date="1941",end_date="1944",role_title="Vice consul and, from 1942, third secretary in Panama",
         date_precision="Entered 1941; dual title documented May 1942; left Panama in 1944",city="Panama City",country="Panama"),
         "Rockwell entered the Foreign Service in 1941 and began as a vice consul in Panama. A contemporary 1942 notice adds third secretary. He returned from Panama in 1944 before being drafted.",("stuart-loc","stuart-1942","stuart-oral")),
        ("harvard",dict(start_date="1935",end_date="1939",date_precision="College attendance 1935–1939, A.B."),
         "The March 1941 Foreign Service Journal records his Harvard attendance in 1935–1939 and A.B.; Rockwell recalled studying French and Spanish. This was not employment.",("stuart-1941","stuart-oral")),
    ]:
        key=f"stuart-rockwell-{suffix}-b813"
        a=next(a for a in stuart["affiliations"] if a["key"]==key)
        c=next(c for c in stuart["claims"] if c.get("affiliation_key")==key)
        bundle["affiliations"].append(dict(a,**fields,research_notes=note))
        bundle["claims"].append(dict(c,claim_text=note,evidence_paraphrase=note,temporal_assessment=note,
            sources=[dict(source_key=P+s) for s in links]))


def build(db, archive, started, completed):
    assert datetime.fromisoformat(started)<=datetime.fromisoformat(completed)
    verify(db,archive)
    orgs=[existing_org(db,P+k,i) for k,i in [
        ("army",ARMY_ID),("smith","8c458c45-c94a-5e4a-b1a9-693a91d9cb0c"),
        ("minnesota","a7d41a87-9f88-51a4-9eb3-fb8de0ce10a1"),
    ]]
    orgs.extend(existing_org(db,k,i) for k,i in [
        ("yale-law-b814","779938ea-1d26-5c1f-81a8-9155c71c0a64"),
        ("us-army-b813","28a26f92-78af-5a1a-9c09-a843eb5975b4"),
        ("state-department-b813","4d2fbb5f-218d-5445-b7b3-4c2fd22f0286"),
        ("harvard-b813","45ddf347-21c6-59f5-a8ae-517418adf941"),
    ])
    orgs.append(dict(key=P+"merchant",canonical_name="Norwegian merchant fleet",historical_name="Norwegian merchant fleet",
                organization_type="merchant marine",sector="business_and_industry",country="Norway",
                normalization_notes="Aggregate civilian fleet affiliation. The named vessel does not establish a contractual employer or government appointment."))
    bundle=None
    for page in (396,397):
        cases={}
        aliases={FRED:["Alfred Rosenfeld"],SVERRE:["Sverre B. Rogne"],CORNELIA:["Cornelia Rockwell O'Neill"]}
        for k,(name,_,before,n,identity,status,match,follow,refs) in ROWS.items():
            if page!=k[0]:
                continue
            variants=aliases.get(k)
            if variants:
                (old,)=db.execute("""SELECT person_entities.name_variants_json FROM person_entities JOIN person_source_links USING(person_id)
                        JOIN source_records USING(source_record_id) WHERE source_page=? AND source_row_number=?""",k).fetchone()
                variants=sorted(set(variants)|set(json.loads(old)))
            cases[k[1]]=(name,BOX,before,n,identity,status,variants,match,"Box 653: "+follow,
                        (*refs,"army") if k in CARDS or k in NO_HIT else refs,roles(k))
        assembled=assemble(db,started,completed,docs(),orgs,cases,prefix=P,reviewer=REVIEWER,page=page)
        for attempt in assembled["research_attempts"]:
            row=int(attempt["key"].rsplit("-",1)[1])
            attempt.update(key=P+f"attempt-{page}-{row}",query_variant_type="box653_documentary_review",
                query_text=f"{cases[row][0]}: printed Box 653 index; "+("; ".join(cases[row][9]) or "prior candidate and identity review"),
                rejection_reasons=cases[row][7],candidate_sources_rejected=int((page,row) in {FRED,RODD,(397,10)}))
        if page == 397:
            for claim in assembled["claims"]:
                for citation in claim["sources"]:
                    if citation["source_key"] == P+"index":
                        citation["source_key"] = P+"index397"
        for u in assembled["person_updates"]:
            u["archival_review_priority"],u["manual_review_required"]=db.execute(
               "SELECT archival_review_priority,manual_review_required FROM person_entities WHERE person_id=?",(u["person_id"],)).fetchone()
        if bundle is None:
            bundle=assembled
        else:
            for field in ("affiliations","claims","person_updates","research_attempts"):
                bundle[field]+=assembled[field]
    for d in bundle["sources"]:
        d["access_date"]=DATE
    revise(bundle)
    pid=next(a["person_id"] for a in bundle["research_attempts"] if a["key"]==P+"attempt-397-3")
    bundle["claims"].append(dict(key=P+"fred-correct-identity",person_id=pid,claim_type="identity",
        claim_text="The indexed Fred Rodell matches Alfred Rosenfeld, the German-born 1920 Army inductee. He was not the Yale law professor.",
        evidence_paraphrase=FRED_ID,identity_match_assessment=FRED_ID,temporal_assessment="The Army card and museum biography agree on the 1943 Army intake year.",
        match_notes=FRED_ID,source_quality=A,claim_confidence="confirmed",publication_status="published",
        sources=[dict(source_key=P+k,support_type=t) for k,t in (("index397","supports"),("army","supports"),("fred-museum","supports"),("fred-oss-roster","supports"),("nativity","context_only"),("fred-yale","context_only"))]))
    return bundle


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--database",type=Path,required=True)
    parser.add_argument("--army-zip",type=Path,required=True)
    parser.add_argument("--started",required=True)
    parser.add_argument("--completed",required=True)
    args=parser.parse_args()
    with closing(sqlite3.connect(args.database.resolve().as_uri()+"?mode=ro&immutable=1",uri=True)) as db:
        data=build(db,args.army_zip,args.started,args.completed)
    EvidenceBundle.model_validate(data)
    OUT.write_text(json.dumps(data,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
