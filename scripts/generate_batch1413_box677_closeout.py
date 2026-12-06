"""Replay Box 677 documentary decisions without retaining protected Army fields."""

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
from scripts.generate_batch1388_box652_closeout import A, EARLY, ENTRY, OPEN
from scripts.generate_batch1412_box676_closeout import PAIR, PAIR_BASIS

DATE, BOX = "2026-12-05", 677
P = "b1413-box677-"
OUT = ROOT / f"research/evidence-box677-closeout_batch-1413_{DATE}.json"
PREVIOUS = ROOT / "research/evidence-page409-santulli-sarris-review_batch-838_2026-10-16.json"
H, U, X = "high_confidence", "unresolved", "conflicting"
ID, CONFLICT, OCC, PRE = ("needs_identity_review", "conflicting_sources",
                         "occupation_only_found", "documented_prewar_employer_found")
SARGENT = ("Bowdoin identifies Clyde Bailey Sargent at Cheeloo in 1936. An archival guide to Hoover's holdings "
           "independently identifies Clyde Sargent as a Cheeloo professor in Chengtu in 1941. The National "
           "Institute of Korean History identifies Clyde B. Sargent as an OSS officer; the NARA index prints captain.")
SARGENT_TIME = ("Cheeloo employment is documented in 1936 and the professorship in 1941. The researched 1943 "
                "recruitment chronology does not date departure from Cheeloo, show continuous employment, "
                "or exclude an intervening civilian or military affiliation.")
SAPP = ("The index's Julia S. Sapp agrees with the aviation name and initial in the official congressional roster. "
        "The Texas Woman's University archive and the 1947 Ninety-Nines roster independently corroborate the aviation record. "
        "None supplies an independent identifier from the OSS jacket.")
SAPIERZA = ("The same unshared protected field and exact first name and initial appear with Sapierza in the OSS "
            "index and Sapienza on the Army card. The surname differs by one letter; neither spelling is substituted for the other.")
SARDELLA = ("The full protected field, initialized name and private grade agree with the Company B roster. "
            "The Army entry card independently agrees on the name and field.")

# Earlier profiles with a supported occupation, organization, or archival status are not
# counted as bare discoveries. Printed ranks and rows remain immutable.
ROWS = {
    (408,42): ("Idilia Santini","SP-7",ARCHIVE,U,ARCHIVE,(),None,
        "The unnumbered SP-7 entry is the only attributable contemporary match in the reviewed sources.",
        "Find a signed appointment and compare original language, name variants, and previous employer."),
    (408,43): ("Joseph Santora","PFC",ARCHIVE,H,TEMPORAL,("code174",),None,
        "The complete unshared field selects one of four literal Army leads. The coded packing category does not select a factory or a later namesake's workplace.",
        "Find the named workplace and first OSS appointment. Do not conflate Santora, Santoro, and veterans with different initials or service periods."),
    (408,44): ("Charles J Santoro","CSP P A",ARCHIVE,U,ID,(),None,
        "The shorter protected-field test found no Army card. A single literal Army lead is not a branch- or assignment-level match for this unusual grade.",
        "Check the signed grade and branch in the jacket; compare original Navy or other appropriate personnel material rather than assigning the Army lead."),
    (408,45): ("Joseph A Santry","2ND LT",ARCHIVE,U,ID,(),None,
        "The padded field misses and two literal Army leads do not independently establish the commission.",
        "Find the original commission and a dated posting before attributing civilian work."),
    (408,46): ("Anthony Santucci","CPL",ID,X,CONFLICT,(),None,
        "The exact field belongs to a substantially different name. One of five literal names is one digit away; neither that coincidence nor the shared wartime branch validates an employer.",
        "Compare the signed jacket and candidate accession history; preserve the exact conflict and withhold the near card's occupational details."),
    (409,1): ("Anthony Santulli","T-5",ID,X,CONFLICT,(),None,
        "The exact field belongs to a different name. The lone literal Army lead is one digit away, but no independent record bridges the two fields.",
        "Compare the jacket and a second dated military record; keep the literal candidate's occupation private."),
    (409,2): ("Alfred N Sanzari","SGT",OCC,H,OCC,("tribute","company","peer-index"),None,
        "The Congressional Record names Alfred N. Sanzari as an OSS veteran, and company oral history supports earlier sheet-metal work. "
        "The exact Army field belongs to a different name; the one-digit-away literal lead is not accepted. "+PAIR_BASIS,
        "Compare both jackets and the literal Army lead. Find the named prewar sheet-metal employer without transferring roles to Sangari."),
    (409,3): ("James W Saper","SP P 1C",ARCHIVE,U,ARCHIVE,("aggie",),None,
        "No literal Army match or padded field match. The 1946 Texas A&M newspaper lead does not corroborate the indexed initialized name and grade together.",
        "Obtain the specialist appointment and original service history before associating naval or civilian employment."),
    (409,4): ("Alfred J Sapierza","T-5",ARCHIVE,H,TEMPORAL,("code173",),["Alfred J Sapienza"],
        SAPIERZA,"Find the signed spelling, named fur-goods workplace and transfer date; the civilian category identifies no firm."),
    (409,5): ("Michael S Sapna","SGT",ID,X,CONFLICT,(),None,
        "The exact field belongs to a different person. The single initialized literal lead is one digit away but lacks a separate dated service bridge.",
        "Inspect the original jacket and independent service papers; the similarly surnamed cemetery record is not corroboration."),
    (409,6): ("Alphonse F Saporito","PVT",ARCHIVE,U,ID,(),None,
        "One initialized Army lead lacks a comparable field or independent posting. Do not borrow Vincent's card from the adjacent entry.",
        "Request a signed identity and a service or institutional bridge before assigning earlier work."),
    (409,7): ("Vincent J Saporito","T-4",ARCHIVE,H,TEMPORAL,("code174",),None,
        "The complete field selects one of two literal Army names on the May 1943 card. Railroad brakeman is a category, not the name of a railroad.",
        "Find the rail employer and dates of the first assignment and OSS accession."),
    (409,8): ("Albert B Sapp","CAF-5",ARCHIVE,U,ID,(),None,
        "One literal Army lead does not identify the holder of the civilian CAF-5 appointment. The adjacent Julia Sapp filing supplies no identity bridge.",
        "Review the signed civilian appointment and dated earlier employment; keep the Sapp profiles separate."),
    (409,9): ("Julia S Sapp","CAF-5",TEMPORAL,H,TEMPORAL,("wasp4","wasp3","congress","nines","wasp44"),["Julia Sapp Bower","Julia S Bower"],
        SAPP,"Find trainee intake or transfer papers and the initial OSS appointment. Neither training nor the 1944 staff role is classified as preceding OSS without that evidence."),
    (409,10): ("Albert J Saputo","",ARCHIVE,U,ID,(),None,
        "One initialized Army lead lacks a comparable protected field, a printed grade, and independent OSS context.",
        "Confirm identity with a signed jacket and contemporaneous posting rather than attaching later namesake records."),
    (409,11): ("Albert Saraceno","T-5",ARCHIVE,H,TEMPORAL,("code174",),None,
        "The complete field and name agree on January 1943 Army intake. The coded welding category does not identify a shop. Similar surnames and a different given name in published leads cannot establish employment.",
        "Find a dated employer record, specific welding work and first OSS appointment."),
    (409,12): ("Edgar G Sarbo","S SGT",ARCHIVE,H,ARCHIVE,("code171",),None,
        "The full field and initialized name date Army entry to February 1941. The retail manager category does not identify a shop or the firm operating it.",
        "Find a named retail business and the unit between Army entry and OSS."),
    (409,13): ("Joe J Sardella","PVT",ARCHIVE,H,TEMPORAL,("code174","505","505-corrob"),None,
        SARDELLA,"Find a dated Company B assignment and OSS orders; establish whether the military unit preceded OSS and name the earlier metalworking employer."),
    (409,14): ("Robert E Sare","S SGT",ARCHIVE,H,ARCHIVE,("code174",),None,
        "The complete field and literal name agree on January 1941 Army intake. The category includes attendants at either filling stations or parking lots, not necessarily an oil-company employee.",
        "Find a dated workplace with the operating employer and earliest Army posting. Do not count this code as oil-company employment."),
    (409,15): ("Donald H Sarem","CPL",ARCHIVE,H,TEMPORAL,("code171",),None,
        "The complete field and name agree on November 1942 Army intake. The shipping and receiving code names no organization.",
        "Find the original posting and earlier warehouse, shipper, or other employer; no firm is established."),
    (409,16): ("Clyde B Sargent","CAPT",PRE,H,PRE,("hoover","bowdoin","donga","korean"),None,
        SARGENT,"Ask for the 1941 letter extracts and Cheeloo departure date, plus OSS appointment and 1944 commissioning orders; keep the last-employer and direct-transfer questions open."),
    (409,17): ("Christopher T Saris","T SGT",ARCHIVE,U,ID,(),None,
        "The exact field misses. The single literal Army candidate differs in two digits, and the broader unit search provides no independent personal record identifying this filing.",
        "Compare the original numerical field and an individual unit document; do not accept a country, assignment or employer by name association."),
    (409,18): ("Jacques Sarlie","1ST LT",ARCHIVE,H,ARCHIVE,("time60","time57","smithsonian"),None,
        "The rare full name and wartime officer context fit the existing identity assessment. No padded or literal Army card matched. The documented investment and art-market activity is postwar, not an earlier job.",
        "Find commissioning and entry papers, including the original officer field; do not project the later investment occupation backward."),
    (409,19): ("Rudolf Sarlie","S SGT",ARCHIVE,U,ARCHIVE,("copyright",),None,
        "Neither exact field nor literal Army search locates a card. The official copyright volume attributes revisions to a Rudolf Sarlie in 1950 but does not bridge the wartime identity or show pre-OSS work.",
        "Examine the original jacket for earlier dated work and an independent wartime identifier. Keep Jacques and Rudolf separate."),
}
CARDS = {
    (408,43):("name_agrees","160443","768"),
    (408,46):("name_conflict","130346","341"),
    (409,1):("name_conflict","120443","115"),
    (409,2):("name_conflict","220742","803"),
    (409,4):("name_conflict","021142","421"),
    (409,5):("name_conflict","130842","833"),
    (409,7):("name_agrees","110543","538"),
    (409,11):("name_agrees","160143","685"),
    (409,12):("name_agrees","140241","072"),
    (409,13):("name_agrees","170443","480"),
    (409,14):("name_agrees","300141","760"),
    (409,15):("name_agrees","021142","134"),
}
EXACT_MISSES = {(409,17),(409,19)}
SHORT_MISSES = {(408,44),(408,45),(409,3),(409,18)}
LITERALS = {(408,43):4,(408,44):1,(408,45):2,(408,46):5,(409,1):1,(409,2):1,(409,5):1,
    (409,6):1,(409,7):2,(409,8):1,(409,10):1,(409,11):1,(409,12):1,(409,13):1,
    (409,14):1,(409,15):1,(409,17):1}
NEAR = {(408,46):[1,7,7,7,7],(409,1):[1],(409,2):[1],(409,5):[1],(409,17):[2]}
OCCUPATIONS = {
    (408,43):(174,"Packing, filling, labeling, marking or bottling category"),
    (409,4):(173,"Furriers and fur-goods fabrication category"),
    (409,7):(174,"Railroad brakemen category"),
    (409,11):(174,"Welders and flame cutters category"),
    (409,12):(171,"Retail managers category"),
    (409,13):(174,"Tinsmiths, coppersmiths and sheet-metal workers category"),
    (409,14):(174,"Filling station or parking lot attendants category"),
    (409,15):(171,"Shipping and receiving clerks category"),
}


def verify(db, archive):
    printed = db.execute("""SELECT source_page,source_row_number,display_name,coalesce(rank_raw,''),
        coalesce(notes_raw,''),archive_location FROM source_records WHERE box_number=? ORDER BY 1,2""", (BOX,)).fetchall()
    assert printed == [(*k,*v[:2],"","230/86/40/01") for k,v in ROWS.items()]
    indexed, review = plan(db,408,409,True)
    look = {k:(v["page"],v["row"]) for k,v in review.items() if (v["page"],v["row"]) in ROWS}
    assert set(look.values()) == set(CARDS) | EXACT_MISSES | SHORT_MISSES
    assert all(not review[k]["shared_identifier"] and
        review[k]["comparison_basis"] == ("seven_digit_zero_padded_lead" if r in SHORT_MISSES else "exact_eight_digit")
        for k,r in look.items())
    read = {}
    for card in _verified_scan(archive,indexed,ARMY_BULK_SHA256)[0]:
        if r := look.get((card.source_record_id,card.person_id)):
            assert r not in read and card.card_layout == ENTRY
            read[r] = (card.alignment,card.entry_date_code,card.occupation_code)
            if r == (409,4):
                assert tuple(_tokens(card.army_name)) == ("SAPIENZA","ALFRED","J")
    assert read == CARDS
    probes = {f"{p}:{r}":NameProbe(tuple(_tokens(" ".join(filter(None,(last,first,mi,suffix))))),f or "",True)
        for p,r,last,first,mi,suffix,f in db.execute("""SELECT source_page,source_row_number,last_name,first_name,
        middle_name_or_initial,suffix,serial_number_normalized FROM source_records WHERE box_number=?""",(BOX,))}
    leads = scan_name_leads_bounded(archive,probes)
    assert {k:sorted(a.digit_differences for a in leads[f"{k[0]}:{k[1]}"].leads) for k in NEAR} == NEAR
    assert {k:len(leads[f"{k[0]}:{k[1]}"].leads) for k in ROWS if leads[f"{k[0]}:{k[1]}"].leads} == LITERALS
    assert not any(v.saturated for v in leads.values())


def documents(old):
    idx,army,tech,code = official()
    docs = [dict(index_doc(idx,P,p,r,BOX), key=P+f"index-{p}",
                 locator=f"Printed p. {p}, Box 677, rows {span}")
            for p,r,span in ((408,42,"42–46"),(409,1,"1–19"))]
    docs.extend([
        dict(index_doc(idx,P,408,30,676),key=P+"peer-index",locator="Printed p. 408, Box 676, row 30"),
        dict(army,key=P+"army",locator="Box 677 exact, shorter comparison, and bounded literal checks; protected fields withheld"),
        dict(tech,key=P+"tech",locator="PDF images 44–46; Army entry and civilian occupation field"),
    ])
    for pg,label in ((171,"retail managers and shipping and receiving clerks"),(173,"fur-goods fabrication"),
                     (174,"packing, railroad brakemen, welding, sheet metal, and filling station or parking lot attendants")):
        docs.append(dict(code,key=P+f"code{pg}",stable_url=code["stable_url"]+f"#page={pg}",locator=f"PDF image {pg}: {label}"))
    current_sources = (
      ("hoover","https://tile.loc.gov/storage-services/service/gdc/gdclccn/81/00/63/06/81006306/81006306.pdf#page=102",
       "The Russian Empire and Soviet Union: A Guide to Manuscripts and Archival Materials in the United States",
       "Steven A. Grant and John H. Brown","Kennan Institute / G. K. Hall; Library of Congress digital copy","1981",
       "Printed p. 86, PDF image 102, entry 655: Clyde Sargent, extracts from letters, Hoover Institution Archives",B),
      ("korean","https://contents.history.go.kr/mphoto/imsi/imsi_period03_03.do?lang=en",
       "Executives of the Second Force of the Korean Independence Army and American OSS officers",
       "National Institute of Korean History","National Institute of Korean History","1945-09-30",
       "Dated photograph caption identifies Clyde B. Sargent; identity context only",A),
      ("wasp3","https://twu.edu/library/womans-collection/collections/women-airforce-service-pilots-official-archive/research/training-classes/wafs--wasp-class-of-1943/wasp-class-43-w-3/",
       "WASP Class 43-W-3",None,"Texas Woman's University, Woman's Collection",None,"Trainees list: Bower, Julia Sapp",B),
      ("wasp4","https://twu.edu/library/womans-collection/collections/women-airforce-service-pilots-official-archive/research/training-classes/wafs--wasp-class-of-1943/wasp-class-43-w-4/",
       "WASP Class 43-W-4",None,"Texas Woman's University, Woman's Collection",None,
       "Graduates list: Bower, Julia Sapp; class graduation August 7, 1943",B),
      ("congress","https://www.govinfo.gov/link/crec/155/E/1457#page=1","Women Airforce Service Pilots Congressional Gold Medal roster",
       "U.S. House of Representatives","Congressional Record / Government Publishing Office","2009-06-17",
       "Extensions of Remarks, E1457, class 43–4: Julia S. Bower (Sapp)",A),
      ("505","https://ww2-airborne.us/units/505/rosters/505_roster_b.html","505th Parachute Infantry Regiment: Company B roster",
       None,"World War II Airborne",None,"Alphabetical Company B entry for Joe J. Sardella; date of duty not stated","D_correlative_or_secondary"),
      ("505-corrob","https://usairborne.be/Roster/ROSTER-505PIR.pdf#page=57","505th Parachute Infantry Regiment roster",
       None,"US Airborne",None,"PDF image 57, Joe Sardella, Company B; underlying sources may overlap","D_correlative_or_secondary"),
      ("aggie","https://newspaper.library.tamu.edu/lccn/sn84009780/1946-05-15/ed-1/seq-4/","The Texas Aggie",
       None,"Texas A&M University Libraries","1946-05-15","Image 4, former-student notes; unbridged Saper lead",C),
      ("time60","https://time.com/archive/6809415/art-how-to-break-records/","Art: How to Break Records",
       None,"TIME","1960-10-24","Opening paragraph: Army officer in France at war end; later collecting",C),
      ("time57","https://content.time.com/time/subscriber/article/0%2C33009%2C809305%2C00.html","Corporations: International Intrigue",
       None,"TIME","1957-03-25","Opening account of Jacques Sarlie's contemporary investment work; postwar only",C),
      ("smithsonian","https://sirismm.si.edu/EADpdfs/AAA.perlgall.pdf#page=83","Perls Galleries records finding aid",
       None,"Smithsonian Institution, Archives of American Art",None,
       "Series 1, Box 35, Folder 40: Sarlie, Jacques, 1948–1961; postwar only",B),
      ("copyright","https://upload.wikimedia.org/wikipedia/commons/d/d2/Catalog_of_Copyright_Entries_1950_Dramas_Etc._Jan-Dec_3D_Ser_Vol_4_Pts_3-4_%28IA_catalogofcopyrig3434libr%29.pdf#page=170",
       "Catalog of Copyright Entries 1950: Dramas and Works Prepared for Oral Delivery",
       "U.S. Copyright Office","Library of Congress; public scan of the official printed record","1950",
       "PDF image 170, Rudolf Sarlie, The Passing Years, revision registration; postwar lead only",A),
    )
    docs.extend(source(P+key,*args) for key,*args in current_sources)
    for alias,key in (("tribute","sanzari-congressional-record-b838"),("company","sanzari-family-history-b838"),
        ("bowdoin","bowdoin-clyde-sargent-b838"),("donga","donga-clyde-sargent-b838"),
        ("nines","ninety-nines-julia-sapp-b838"),("wasp44","twu-julia-sapp-b838")):
        prior, = (s for s in old["sources"] if s["key"] == key)
        docs.append(dict(prior,key=P+alias))
    return docs


def roles(k):
    if k == (409,9):
        return [result("wasp","Women Airforce Service Pilots","Civilian flight trainee, Class 43-W-4",
            "government_assignment","medium",B,"Class graduated August 7, 1943; individual intake date not established",OPEN,
            "Texas Woman's University's official aviation archive lists Julia Sapp Bower among the Class 43-W-4 graduates. "
            "It also lists her among Class 43-W-3 trainees, without dating a transfer between classes.",
            "This records civilian federal aviation training, not a commissioned military rank or earlier employer. "
            "The OSS appointment date is unknown; the sequence is unresolved.",
            ("wasp3","wasp4","congress"),("nines",),location=(None,"Texas","United States"))]
    if k not in OCCUPATIONS:
        return []
    p,title = OCCUPATIONS[k]
    start = historical_entry_date(CARDS[k][1])
    basis = EARLY if start < "1942-06" else OPEN
    items = [result("army","U.S. Army","Army intake; first posting not dated","military_assignment","high",A,
        "Army intake date; not the date of first posting or OSS appointment",basis,
        f"The attributable Army intake card dates entry to {start}.",
        "The intake record does not date a particular posting or the OSS appointment.",("army","tech"),start=start),
        result(None,None,title,"unknown","medium",A,"Civilian category recorded at Army intake",basis,
        f"The attributable card records the civilian occupation category: {title}.",
        "The category does not name an employer or prove individual duties, dates of work, or the last civilian position.",
        ("army",f"code{p}"))]
    if k == (409,13):
        items.append(result("505b","Company B, 505th Parachute Infantry Regiment","Private, Company B (wartime roster)",
            "military_assignment","medium","D_correlative_or_secondary","Wartime roster; individual assignment dates not established",
            OPEN,"A compiled roster lists Joe J. Sardella in Company B; the protected field agrees with the index and Army card.",
            "The date of this duty and its relation to OSS are unknown. The two compilations may share their source.",
            ("505",),("505-corrob","army")))
    return items


def build(db, archive, started, completed):
    assert datetime.fromisoformat(started) <= datetime.fromisoformat(completed)
    verify(db,archive)
    old = json.loads(PREVIOUS.read_text())
    docs = documents(old)
    orgs = [existing_org(db,P+k,oid) for k,oid in (
        ("army",ARMY_ID),("wasp","3f41f82b-05b2-5601-ae79-200c51eef9aa"),
        ("cheeloo","07a3c50f-891a-5f45-a925-87b21ba82626"))]
    orgs.append(dict(key=P+"505b",canonical_name="Company B, 505th Parachute Infantry Regiment",
        historical_name="Company B, 505th Parachute Infantry Regiment",organization_type="Army infantry company",sector="military",
        country="United States",normalization_notes="Do not collapse company membership into regiment or division-level appointment dates."))
    common = dict(bundle_version=P+"v1",reviewer="Before OSS: Box 677 crosswalk, aviation and academic review",
                  sources=[dict(d,access_date=DATE) for d in docs],organizations=orgs,
                  affiliations=[],claims=[],person_updates=[],research_attempts=[])
    people = {}
    for page in (408,409):
        cases = {r:(name,BOX,prior,6 if (p,r)==(409,2) else 5,identity,status,variants,match,
                    f"Box {BOX}: {todo}",("army",*refs),roles((p,r)))
                 for (p,r),(name,_,prior,identity,status,refs,variants,match,todo) in ROWS.items() if p==page}
        b = assemble(db,started,completed,docs,orgs,cases,prefix=f"{P}{page}-",reviewer=common["reviewer"],page=page,access_date=DATE)
        for key in ("affiliations","claims","person_updates","research_attempts"):
            common[key].extend(b[key])
        for k,u,a in zip(((page,r) for r in cases),b["person_updates"],b["research_attempts"],strict=True):
            row = ROWS[k]
            people[k] = a["person_id"]
            a.update(query_variant_type="box677_documentary_review",
                query_text=f"{row[0]}: visual index, eligible Army fields and literal names; applicable saved prior institution and OSS searches; "+", ".join(row[5]),
                candidate_sources_rejected=int(k in {(408,44),(408,45),(408,46),(409,1),(409,2),(409,3),(409,5),(409,6),
                    (409,8),(409,10),(409,17),(409,18),(409,19)}),rejection_reasons=row[7])
            if row[3] == X or k == (409,2):
                u["archival_review_priority"] = "critical"
            if k == (409,2):
                u["possible_duplicate_group"] = PAIR
    for a in common["affiliations"]:
        if a["organization_key"] is not None:
            a["organization_key"] = P+a["organization_key"].removeprefix(P+"408-").removeprefix(P+"409-")
    for c in common["claims"]:
        for ref in c["sources"]:
            key = ref["source_key"]
            for page in (408,409):
                if key.startswith(f"{P}{page}-"):
                    suffix = key.removeprefix(f"{P}{page}-")
                    ref["source_key"] = P+(f"index-{page}" if suffix=="index" else suffix)
    for k in ((408,46),(409,1),(409,5)):
        match = ROWS[k][7]
        common["claims"].append(dict(key=f"{P}conflict-{k[0]}-{k[1]}",person_id=people[k],claim_type="identity",
            claim_text=match,evidence_paraphrase=match,identity_match_assessment=match,match_notes=match,
            temporal_assessment="A conflicting field does not establish any earlier job or posting.",source_quality=A,
            claim_confidence=X,publication_status=X,sources=[dict(source_key=P+f"index-{k[0]}"),dict(source_key=P+"army")]))
    # Replace the previous affiliation and both linked public assertions in place.
    # Retain the superseded last-employer assertion as an explicit non-public decision.
    prior, = (a for a in old["affiliations"] if a["key"] == "clyde-sargent-cheeloo-b838")
    common["affiliations"].append(dict(prior,organization_key=P+"cheeloo",
        role_title="Professor",occupation="University professor",
        date_precision="Documented in 1936 and 1941; exact start and departure dates unknown",start_date=None,end_date=None,
        city=None,state_or_region=None,immediate_pre_oss=False,last_civilian_pre_service=False,
        pre_oss_temporal_basis=EARLY,publication_status="published",research_notes=SARGENT_TIME))
    for k in ("clyde-b-sargent-cheeloo-immediate-b838","clyde-b-sargent-cheeloo-last-civilian-b838"):
        prior_claim, = (c for c in old["claims"] if c["key"] == k)
        superseded = "last-civilian" in k
        new = "An earlier employer is documented; the final civilian employer is not established." if superseded else (
            "Clyde B. Sargent worked at Cheeloo University before joining OSS. An archival guide identifies him as its professor in Chengtu in 1941.")
        common["claims"].append(dict(prior_claim,claim_type=prior_claim["claim_type"] if superseded else "other_pre_oss_affiliation",
            claim_text=new,evidence_paraphrase=new,identity_match_assessment=SARGENT,match_notes=SARGENT,
            temporal_assessment=SARGENT_TIME,publication_status="rejected" if superseded else "published",
            sources=[dict(source_key=P+key,support_type="context_only" if key=="korean" else "supports")
                     for key in ("hoover","bowdoin","donga","korean")]))
    staff, = (a for a in old["affiliations"] if a["key"] == "julia-sapp-central-flying-b838")
    staff_org = existing_org(db,P+"staff",db.execute("""SELECT organization_id FROM affiliations
        WHERE person_id=? AND role_title='WASP Staff Executive'""",(people[(409,9)],)).fetchone()[0])
    common["organizations"].append(staff_org)
    common["affiliations"].append(dict(staff,organization_key=P+"staff",end_date=None,
        date_precision="Role attested on December 7, 1944; appointment, departure and OSS entry dates unknown"))
    staff_claim, = (c for c in old["claims"] if c["key"] == "julia-s-sapp-central-flying-affiliation-b838")
    common["claims"].append(dict(staff_claim,identity_match_assessment=SAPP,
        match_notes="The graduation program attests to the role on one date, not its duration. Treat it as a civilian aviation-program staff role.",
        sources=[dict(source_key=P+"wasp44"),dict(source_key=P+"congress",support_type="context_only")]))
    return common


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    for name,typ in (("database",Path),("army-zip",Path),("started",str),("completed",str)):
        p.add_argument(f"--{name}",type=typ,required=True)
    args = p.parse_args()
    with closing(sqlite3.connect(args.database.resolve().as_uri()+"?mode=ro&immutable=1",uri=True)) as db:
        batch = build(db,args.army_zip,args.started,args.completed)
    EvidenceBundle.model_validate(batch)
    OUT.write_text(json.dumps(batch,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
