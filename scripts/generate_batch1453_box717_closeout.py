"""Review Box 717: distinguish dated employment, ownership, study and military postings."""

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
from scripts.generate_batch1451_box715_closeout import PREWAR

BOX, PAGE, DATE, P = 717, 431, "2026-12-06", "b1453-box717-p431-"
OUT = ROOT / f"research/evidence-box717-closeout_batch-1453_{DATE}.json"
FRANK, SKOOG, SKOURAS, SKURLA, SLADEK, SLAPANSKY = 18,19,20,24,29,32
PROBABLE, CONFIRMED = "probable", "confirmed"
FRANK_ID = ("The exact nonshared Army field and name agree. The Army historian places his 79th Infantry Division "
            "and 541st Parachute Infantry Regiment assignments before arrival at an unnamed replacement depot "
            "in Ireland, where OSS recruiters approached him.")
SKOURAS_ID = ("The signed OSS reference, War Department order and contemporary newspaper identify George P. Skouras, "
              "not Spyros or Charles. The Congressional Record reprints an obituary describing his own "
              "Warner duties and later chain, while the 1932 Time report confirms the Warner association and departure.")
SKOURAS_OWNERSHIP = ("The obituary reports that he led the Skouras Circuit after the brothers left Warner in 1931. "
                    "The 1940 AP report independently identifies him as a theater-chain part owner, but neither "
                    "source establishes the employment or ownership end date or last civilian affiliation.")
SKOOG_ID = ("The unusually distinctive name and compatible academic-to-wartime chronology support a probable match. "
            "The National Academy memoir describes Quartermaster General work beginning in 1944, not an OSS appointment. "
            "Those roles are kept separate and no degree or employment claim upgrades the indexed identity.")
SKURLA_ID = ("A college report and three dated fraternity lists align on the exact initialized name and 1941 class. "
             "The service lists give Navy in December 1941, ensign in September 1942 and lieutenant junior grade "
             "in December 1942; no signed OSS linkage or transfer is established.")
SLADEK_ID = ("Two independent memorials agree on the unusual name, earlier studies and Library of Congress specialist "
             "work; the Washington Post then identifies OSS service. Neither dates a direct transfer or rules out "
             "an intervening assignment.")
SLAPANSKY_ID = ("The exact nonshared protected field and uncommon name agree; the Army card adds Jr. "
                "The contemporaneous amateur callbook remains a lead, not proof of radio work. "
                "The civilian field instead describes a printing-trade apprentice grouping.")

ROWS = {
    FRANK:("Frank J Skokoski",CONFIRMED,OCC,OCC,FRANK_ID,"Seek original Army and OSS posting orders and the name of his high school.",("frank",)),
    SKOOG:("Folke K Skoog",PROBABLE,ARCHIVE,ID,SKOOG_ID,"Obtain Quartermaster personnel records and an independent OSS identity bridge; do not infer a transfer.",("skoog","caltech")),
    SKOURAS:("George P Skouras",CONFIRMED,PREWAR,PREWAR,SKOURAS_ID+" "+SKOURAS_OWNERSHIP,
             "Check corporate filings and original OSS appointment papers before selecting his last civilian affiliation.",("time","congress","ap","cia","go5")),
    21:("Emile B Skraly",PROBABLE,ARCHIVE,ID,
        "The uncommon name aligns with the official Nuremberg records, but the authorization is in July 1946, after OSS. It corroborates a possible identity, not a pre-OSS occupation.",
        "Compare the original Nuremberg and OSS personnel files for a shared identifier and an earlier work or appointment statement.",
        ("nuremberg","trial")),
    22:("Stanley J Skuk",H,ARCHIVE,TEMPORAL,"The Army code describes a broad machine-shop grouping. A much later Hawaiian Electric obituary does not identify the wartime employer.","Check the original trade, workplace and service orders rather than backdating the later employer.",("skuk-obit",)),
    23:("Clarence W Skupic",H,ARCHIVE,TEMPORAL,"The Army civilian grouping describes drivers without naming a vehicle or company. A later business directory cannot identify his 1942 employer.","Locate a signed work statement and the first OSS assignment orders.",()),
    SKURLA:("Peter J Skurla",PROBABLE,ARCHIVE,TEMPORAL,SKURLA_ID,"Request original commissioning and posting orders and at least one independent link between Navy service and this OSS filing.",("njit","njit-hall","navy41","navy42s","navy42d")),
    25:("Joseph K Slabicki",U,ARCHIVE,ID,"The comparison-only padded protected search missed; similar names do not supply an identity or employer.","Check the signed identity and original unpadded field before joining another record.",()),
    26:("Stanley J Slabik",U,ARCHIVE,ID,"The comparison-only padded search missed. A compiled paratroop roster gives the exact name without an independent identifier, grade or date. Keep this filing distinct from Slabicki.",
        "Check the signed name and original Army rolls before attributing the unit or earlier work.",("slabik-roster",)),
    27:("Earl H Slack",U,ARCHIVE,ID,"One literal-name Army lead has no protected link. Nothing supports attaching Harold's card or workplace to Earl.","Find the original signed name and independently dated civilian or service records.",()),
    28:("Harold H Slack",H,ARCHIVE,TEMPORAL,"The dated exact Army card identifies the filed person. The civilian code was not reliably decoded and no workplace is attributed.","Check original duty orders and his reported civilian occupation.",()),
    SLADEK:("Gertrude W Sladek",H,VER,VER,SLADEK_ID,"Find the Library of Congress personnel and transfer record and confirm the doctoral and Rome records separately.",("post","svu","prague")),
    30:("Robert R Slager",H,ARCHIVE,TEMPORAL,"The matched reserve card gives the electricians category, not an employer, shop or exact service date.","Identify the workplace and obtain activation and first assignment orders.",()),
    31:("William A Slagg",H,ARCHIVE,TEMPORAL,"The matched reserve card records the student category, not an institution, degree or active-duty date.","Find the original enrolment or work record and activation orders.",()),
    SLAPANSKY:("Rudolph Slapansky",H,ARCHIVE,TEMPORAL,SLAPANSKY_ID,"Find the printing shop or apprenticeship agreement and test the amateur-radio entry with independent records.",("radio",)),
    33:("Katherine J Slappey",U,ARCHIVE,ARCHIVE,"No dated institution or job was independently linked to the initialized name.","Find an original signed name and work or assignment history.",()),
    34:("Wanda G Slasko",U,ARCHIVE,ARCHIVE,"The sparse index row and spelling variants did not identify an earlier workplace.","Request the signed full name, record of earlier work and dated OSS appointment.",()),
}

CARDS = {
    FRANK:("230642","999",ENTRY,None,None),
    22:("090243","878",ENTRY,174,"Machine shop and related occupations, not elsewhere classified"),
    23:("270242","736",ENTRY,174,"Chauffeurs and drivers, including bus, taxi, truck and tractor"),
    28:("020544","010",ENTRY,None,None),
    30:("211142","497",RES,174,"Electricians"),
    31:("081042","992",RES,304,"Student category; school not identified"),
    SLAPANSKY:("171142","798",RES,175,"Apprentices to printing trades"),
}
PADDED = {25,26}
LITERALS = {18:1,22:1,23:1,27:1,28:1,30:1,31:1}


def verify(db,archive):
    rows = db.execute("""SELECT source_page,source_row_number,display_name,coalesce(rank_raw,''),coalesce(notes_raw,''),
        archive_location,last_name,first_name,middle_name_or_initial,suffix,coalesce(serial_number_normalized,'')
        FROM source_records WHERE box_number=? ORDER BY 1,2""",(BOX,)).fetchall()
    assert [tuple(r)[:6] for r in rows]==[(PAGE,n,v[0],"","","230/86/40/07") for n,v in ROWS.items()]
    ids,diag=plan(db,PAGE,PAGE,True)
    selected={k:v["row"] for k,v in diag.items() if v["row"] in ROWS}
    assert len(selected)==9 and set(selected.values())==CARDS.keys() | PADDED
    assert all(not diag[k]["shared_identifier"] and diag[k]["comparison_basis"]==(
        "seven_digit_zero_padded_lead" if r in PADDED else "exact_eight_digit") for k,r in selected.items())
    actual={}
    for card in _verified_scan(archive,ids,ARMY_BULK_SHA256)[0]:
        r=selected.get((card.source_record_id,card.person_id))
        if r is not None:
            assert r not in actual
            actual[r]=(card.alignment,card.entry_date_code,card.occupation_code,card.card_layout)
            if r==SLAPANSKY:
                assert _tokens(card.army_name)[-1]=="JR"
    assert actual=={r:("name_agrees",dt,code,layout) for r,(dt,code,layout,*_) in CARDS.items()}
    counts={}
    for i in range(0,len(rows),12):
        probes={str(r):NameProbe(tuple(_tokens(" ".join(filter(None,(s,f,m,x))))),v,True)
                for _,r,_,_,_,_,s,f,m,x,v in rows[i:i+12]}
        for key,hit in scan_name_leads_bounded(archive,probes).items():
            assert not hit.saturated
            if hit.leads:
                counts[int(key)]=len(hit.leads)
    assert counts==LITERALS


def roles(r):
    out=[]
    if r in CARDS:
        dt,_,layout,page,label=CARDS[r]
        event="Enlisted Reserve Corps entry" if layout==RES else "Army intake"
        timing=("The record is a reserve event and does not date active posting or OSS service." if layout==RES else
                "The February 1942 card precedes formal OSS; it does not establish his first posting or any COI connection." if r==23 else
                "The card dates Army entry, not recruitment or transfer into OSS.")
        out.append(result("army","U.S. Army",f"{event}; first posting not established","military_assignment",
                          "confirmed" if r==FRANK else "high",A,"Dated Army-card event only",EARLY if r==FRANK else OPEN,
                          f"The protected-field match records {event} on {historical_entry_date(dt)}.",
                          timing,("army","tech"),("frank",) if r==FRANK else (),start=historical_entry_date(dt)))
        if label:
            out.append(result(None,None,label,"student" if r==31 else "unknown","medium",A,
                "Civilian category on dated Army card",OPEN,f"The civilian classification indicates {label.lower()}.",
                "This code does not identify an employer, exact job or specific dates of work.",
                ("army",f"code{page}")))
    if r==FRANK:
        out.extend([
            result(None,None,"High school student; school not named","student","high",B,"Completed in 1942",EARLY,
                "The Army history reports that Frank Skokoski finished high school about a week before enlistment in 1942.",
                "The history does not name a school or establish a civilian employer.",("frank",),end="1942"),
            result("army","Army replacement depot in Ireland","At an Army replacement depot when OSS recruiters approached him",
                "military_assignment","high",B,"Debriefed chronology; depot and exact date unidentified","explicit_immediate",
                "The Army history places Skokoski at an unnamed replacement depot in Ireland when OSS recruiters approached him.",
                "The depot follows the 541st posting in the chronology. No formal transfer date or depot name is given.",
                ("frank",),immediate=True),
        ])
    elif r==SKOOG:
        out.extend([
            result("caltech","California Institute of Technology","Doctoral student in biology","student","medium",B,
                "Doctorate dated 1936",EARLY,"The memoir and Caltech dissertation identify Skoog's 1936 Caltech doctorate.",
                "Education, not payroll employment. The botanist's OSS identity remains probable.",("skoog","caltech"),end="1936",
                location=("Pasadena","California","United States")),
            result("berkeley","University of California, Berkeley","National Research Council fellow, Division of Plant Nutrition",
                "professional_affiliation","medium",B,"Fellowship began after the 1936 doctorate",EARLY,
                "The memoir places him at Berkeley on a National Research Council fellowship after his 1936 Caltech doctorate.",
                "The fellowship host is documented; a salaried Berkeley job and the OSS appointment are not.",
                ("skoog",),start="1936",location=("Berkeley","California","United States")),
            result("hawaii","Pineapple Research Station of the University of Hawaii","Visiting scientist on sabbatical from Harvard",
                "professional_affiliation","medium",B,"Six months in 1938; exact appointment terms not stated",EARLY,
                "The memoir identifies a six-month 1938 research visit in Hawaii during Skoog's Harvard appointment.",
                "The visit is distinct from employment at the host institution. The indexed identity is still probable.",
                ("skoog",),start="1938",end="1938",location=(None,"Hawaii Territory","United States")),
        ])
    elif r==SKOURAS:
        out.append(result("warner","Warner Bros.","Theater management executive","employment","high",C,
            "The sale and association are reported in 1928–29; departure reported in 1931",EARLY,
            "Contemporary coverage and the obituary reprinted in the Congressional Record place George Skouras in Warner Bros. theater management before his independent chain.",
            "Sources describe a 1928 sale or a 1929 merger and the group's 1931 departure. No single contract or first day is documented. "
            "Do not assign Spyros's circuit-wide position to George.",("time","congress"),end="1931",field="named"))
    elif r==SLADEK:
        out.extend([
            result("prague-school","German University in Prague","Doctoral study in literature and philosophy","student","high",C,
                "Doctorate reported in 1931",EARLY,"Two memorials identify the German University in Prague and one dates Sladek's doctorate to 1931.",
                "The historical German university is distinct from the Czech university. The doctorate does not establish employment.",
                ("svu","post"),("prague",),end="1931",location=("Prague",None,"Czechoslovakia")),
            result("rome","University of Rome","Student","student","medium",B,"Presence reported in 1934; degree and dates unverified",EARLY,
                "The Czechoslovak Society memorial identifies study at the University of Rome in 1934.",
                "The memorial identifies study, not employment or a degree. The individual institutional record has not been inspected.",
                ("svu",),start="1934",location=("Rome",None,"Italy")),
        ])
    return out


def docs(old):
    idx,army,tech,code=official()
    out=[
        dict(index_doc(idx,P,PAGE,18,BOX),locator="Printed p. 431, rows 18–34; Box 717, 230/86/40/07; protected fields withheld"),
        dict(army,key=P+"army",locator="Box 717 exact protected comparisons; civilian group does not name a workplace"),
        dict(tech,key=P+"tech",locator="PDF images 44–46; separate Army event and civilian occupation fields"),
    ]
    for page in (174,175,304):
        out.append(dict(code,key=P+f"code{page}",stable_url=code["stable_url"]+f"#page={page}",
                        locator=f"PDF image {page}; Army civilian occupation groups"))
    previous={v["key"]:v for b in old for v in b["sources"]}
    for short,key in (("frank","arsof-skokoski-b882"),("skoog","nas-skoog-b882"),("cia","cia-skouras-b882"),
                      ("go5","war-department-go5-b882"),("ap","ttu-skouras-b882"),("post","wapo-sladek-b883"),
                      ("svu","svu-sladek-b883"),("njit","njit-engineering-notes-skurla-b883"),
                      ("njit-hall","njit-hof-skurla-b883"),("navy41","alpha-sigma-phi-skurla-b883")):
        doc=dict(previous[key],key=P+short)
        if short in {"svu","njit","navy41"}:
            doc["stable_url"]+=f"#page={ {'svu':19,'njit':17,'navy41':22}[short]}"
        out.append(doc)
    more=[
        ("time","https://time.com/archive/6748720/business-interregnum-in-hollywood/","Business: Interregnum in Hollywood",
         "TIME","TIME","1932-02-15","Closing paragraphs; names George separately and reports Warner relationship and resignation",C),
        ("congress","https://www.govinfo.gov/content/pkg/GPO-CRECB-1964-pt4/pdf/GPO-CRECB-1964-pt4-11.pdf#page=17",
         "One of the Three Brothers: George P. Skouras, Theater Executive","New York Herald Tribune","Congressional Record, GovInfo",
         "1964-03-17","PDF image 17; obituary reprint and Warner and Skouras Circuit career sequence",C),
        ("caltech","https://thesis.library.caltech.edu/10909/1/Skoog_F_1936.pdf#page=1","Caltech dissertation title leaf for Folke Skoog",
         "Folke Skoog","CaltechTHESIS","1936","Dissertation title leaf and date",A),
        ("prague","https://cuni.cz/UKEN-106.html","History of Charles University","Charles University",
         "Charles University",None,"Institutional history; German and Czech universities and historical naming",B),
        ("navy42s","https://www.alphasigmaphiarchives.org/wp-content/uploads/2017/08/1942_Sep.pdf#page=22",
         "Brothers in the Service: September 1942","Alpha Sigma Phi","Alpha Sigma Phi Archives","1942-09",
         "PDF image 22; Peter J. Skurla, 1941 class, Navy ensign",B),
        ("navy42d","https://www.alphasigmaphiarchives.org/wp-content/uploads/2017/08/1942_Dec.pdf#page=19",
         "Brothers in the Service: December 1942","Alpha Sigma Phi","Alpha Sigma Phi Archives","1942-12",
         "PDF image 19; Peter J. Skurla, 1941 class, lieutenant junior grade, Navy",B),
        ("skuk-obit","https://archives.starbulletin.com/1996/09/18/community/obits.html","Obituaries: Stanley J. Skuk",
         "Honolulu Star-Bulletin","Honolulu Star-Bulletin","1996-09-18","Obituary's retirement-era civilian work; not tied to 1943 entry",C),
        ("radio","https://leehite.org/callbooks/Spring_1940_Radio_Amateur_Callbook.pdf#page=196",
         "Radio Amateur Call Book Magazine, Spring 1940",None,"Radio Amateur Call Book Magazine","1940",
         "PDF image 196; possible amateur listing only, not published as identity or work evidence",C),
        ("nuremberg","https://nuremberg.law.harvard.edu/documents/7361-certificate-listing-occwc-personnel?mode=text",
         "Certificate listing Office of Chief of Counsel for War Crimes personnel authorized to administer oaths",
         "Office of Chief of Counsel for War Crimes","Harvard Law School Library, Nuremberg Trials Project",None,
         "Case 10, document 7361; Skraly civilian entry and 25 July 1946 authorization; protected fields withheld",A),
        ("trial","https://tile.loc.gov/storage-services/service/ll/llmlp/2011525364_NT_war-criminals_Vol-IX/2011525364_NT_war-criminals_Vol-IX.pdf#page=12",
         "Trials of War Criminals Before the Nuernberg Military Tribunals, Volume IX",
         "U.S. Government Printing Office","Library of Congress",None,
         "Foreword, PDF image 12, trial staff acknowledgment; post-OSS context only",A),
        ("slabik-roster","https://www.usairborne.be/Roster/ROSTER-513PIR.pdf#page=56",
         "513th Parachute Infantry Regiment compiled roster",None,"U.S. Airborne during World War II",None,
         "PDF image 56; name-only entry, not independently linked to the OSS filing","D_correlative_or_secondary"),
    ]
    return out+[source(P+k,url,title,author,pub,date,loc,q) for k,url,title,author,pub,date,loc,q in more]


def revise(b,old):
    def add(kind,key,**edits):
        prior,=(v for bundle in old for v in bundle[kind] if v["key"]==key)
        item=dict(prior,**edits)
        b[kind].append(item)
        return item

    def links(*keys,context=()):
        return ([dict(source_key=P+k) for k in keys] +
                [dict(source_key=P+k,support_type="context_only") for k in context])

    add("claims","identity-frank-skokoski-b882",identity_match_assessment=FRANK_ID,match_notes=FRANK_ID,
        sources=links("index","army","frank"))
    add("affiliations","skokoski-541st-b882",organization_key=P+"541st",immediate_pre_oss=False,end_date=None,
        pre_oss_temporal_basis=EARLY,date_precision="August 1943 posting; separate replacement depot precedes recruiting",
        research_notes=FRANK_ID)
    add("claims","immediate-541st-frank-skokoski-b882",claim_type="other_pre_oss_affiliation",
        claim_text="Frank Skokoski was assigned to the 541st Parachute Infantry Regiment before his overseas posting.",
        evidence_excerpt=None,evidence_paraphrase=FRANK_ID,identity_match_assessment=FRANK_ID,match_notes=FRANK_ID,
        temporal_assessment="The regiment was an earlier assignment; a different posting intervened by the time he was recruited.",
        sources=links("frank"))
    add("claims","identity-george-skouras-b882",identity_match_assessment=SKOURAS_ID,match_notes=SKOURAS_ID,
        sources=links("index","cia","go5",context=("time","congress","ap")))
    add("affiliations","skouras-theatre-chain-b882",organization_key=P+"chain",start_date="1931",end_date=None,
        last_civilian_pre_service=False,pre_oss_temporal_basis=EARLY,claim_confidence="high",publication_status="published",
        date_precision="1931 chain formation reported; ownership observed in 1940; no end date",
        research_notes=SKOURAS_OWNERSHIP)
    add("claims","last-civilian-george-skouras-b882",claim_type="other_pre_oss_affiliation",
        claim_text="George Skouras headed his independent theater circuit and was identified as a part owner in 1940.",
        evidence_excerpt=None,evidence_paraphrase=SKOURAS_OWNERSHIP,temporal_assessment=SKOURAS_OWNERSHIP,
        identity_match_assessment=SKOURAS_ID,match_notes=SKOURAS_ID,claim_confidence="high",publication_status="published",
        sources=links("congress","ap",context=("cia",)))
    add("claims","identity-folke-skoog-b882",identity_match_assessment=SKOOG_ID,match_notes=SKOOG_ID,
        sources=links("index","skoog",context=("caltech",)))
    add("affiliations","skoog-johns-hopkins-b882",organization_key=P+"hopkins",last_civilian_pre_service=False,
        pre_oss_temporal_basis=EARLY,date_precision="1941–44 academic post before the memoir's Quartermaster General role",
        research_notes=SKOOG_ID)
    add("claims","johns-hopkins-folke-skoog-b882",claim_type="other_pre_oss_affiliation",
        claim_text="The National Academy memoir identifies a Johns Hopkins faculty appointment before the botanist's 1944 Quartermaster work.",
        evidence_excerpt=None,evidence_paraphrase="The memoir dates the academic appointment 1941–44. It does not identify an OSS appointment or direct civilian-to-OSS transfer.",
        identity_match_assessment=SKOOG_ID,match_notes=SKOOG_ID,temporal_assessment=SKOOG_ID,sources=links("skoog"))
    add("claims","identity-peter-skurla-b883",identity_match_assessment=SKURLA_ID,match_notes=SKURLA_ID,
        sources=links("index","njit","njit-hall","navy41","navy42s","navy42d"))
    add("affiliations","skurla-navy-b883",organization_key=P+"navy",start_date=None,end_date=None,
        role_title="Navy service; ensign and later lieutenant junior grade in fraternity rosters",
        date_precision="December 1941, September 1942 and December 1942 roster snapshots; no commissioning or posting dates",
        research_notes=SKURLA_ID)
    add("claims","navy-peter-skurla-b883",claim_text="The 1941 and 1942 fraternity rosters identify Peter J. Skurla in Navy service.",
        evidence_excerpt=None,evidence_paraphrase=SKURLA_ID,identity_match_assessment=SKURLA_ID,match_notes=SKURLA_ID,
        temporal_assessment="Roster publication dates are not exact commissioning or transfer dates.",
        sources=links("navy41","navy42s","navy42d",context=("njit",)))
    add("claims","identity-gertrude-sladek-b883",identity_match_assessment=SLADEK_ID,match_notes=SLADEK_ID,
        sources=links("index","post","svu"))
    add("affiliations","sladek-library-of-congress-b883",organization_key=P+"loc",immediate_pre_oss=False,
        last_civilian_pre_service=False,pre_oss_temporal_basis=EARLY,date_precision="1940s; earlier than OSS in the obituary narrative",
        research_notes=SLADEK_ID)
    add("claims","immediate-library-congress-gertrude-sladek-b883",claim_type="other_pre_oss_affiliation",
        claim_text="Gertrude Sladek worked at the Library of Congress before the OSS work reported in her obituary.",
        evidence_excerpt=None,evidence_paraphrase="The two memorials corroborate the earlier specialist work in Washington.",
        identity_match_assessment=SLADEK_ID,match_notes=SLADEK_ID,
        temporal_assessment="The sequence is supported. Exact transfer timing, immediate predecessor and last civilian employer are not established.",
        sources=links("post","svu"))


def build(db,archive,started,completed):
    if datetime.fromisoformat(started)>datetime.fromisoformat(completed):
        raise ValueError("Review completion precedes start.")
    db.row_factory=sqlite3.Row
    verify(db,archive)
    old=[load_old(f) for f in ("evidence-page431-skiathitis-skupic-review_batch-882_2026-10-17.json",
                              "evidence-page431-skurla-sliwa-review_batch-883_2026-10-17.json")]
    orgs=[existing_org(db,P+k,oid) for k,oid in (
        ("army",ARMY_ID),("541st","399791b7-cbdd-5545-82d2-56ef91190562"),
        ("caltech","0d0f9ed1-c7cd-5006-a408-18a520a27607"),("berkeley","dd5d0a44-0368-5e91-a5d3-074de36840ed"),
        ("hawaii","54616c70-7882-5b9f-8aa5-877d670cb0d3"),("hopkins","eaf88b32-6153-57ab-8918-940e56a54628"),
        ("warner","d1418ab0-46cc-5833-a40b-caa710f05f98"),("chain","ff97d014-7177-5da0-be68-ce4f20fa9ba8"),
        ("navy","3960fa8e-a551-56cf-8305-b2b9e4961b9d"),("loc","11a2ad2b-e917-5a2a-abe3-9c391b43a51a"),
        ("rome","4d8d7676-b66a-55b9-8180-beeb98993484"))]
    orgs.append(dict(organization(P+"prague-school","German University in Prague","historical university",city="Prague",
                     normalization_notes="Historical German-language university; not conflated with the Czech Charles University."),
                     country="Czechoslovakia"))
    cases={r:(name,BOX,prior,1,identity,status,None,why,f"Box {BOX}: {follow}",refs,roles(r))
           for r,(name,identity,prior,status,why,follow,refs) in ROWS.items()}
    b=assemble(db,started,completed,docs(old),orgs,cases,prefix=P,reviewer="Before OSS: Box 717 documentary review",page=PAGE,access_date=DATE)
    for r,u,a in zip(cases,b["person_updates"],b["research_attempts"],strict=True):
        name,_,_,_,why,_,refs=ROWS[r]
        a.update(query_variant_type="box717_documentary_review",
                 query_text=f'"{name}" ("Office of Strategic Services" OR "OSS" OR wartime) earlier work and affiliation; '
                 "printed index, bounded Army comparison and literal-name review."
                 +(" Documentary references: "+", ".join(refs)+"." if refs else ""),
                 rejection_reasons=why,candidate_sources_rejected=max(0,LITERALS.get(r,0)-int(r in CARDS))
                 +int(r in {21,22,23,26,SLAPANSKY}))
        priority,=db.execute("SELECT archival_review_priority FROM person_entities WHERE person_id=?",(u["person_id"],)).fetchone()
        if priority:
            u["archival_review_priority"]=priority
    revise(b,old)
    return b


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    for name,kind in (("database",Path),("army-zip",Path),("started",str),("completed",str)):
        parser.add_argument("--"+name,type=kind,required=True)
    args=parser.parse_args()
    with closing(sqlite3.connect(args.database.resolve().as_uri()+"?mode=ro&immutable=1",uri=True)) as db:
        bundle=build(db,args.army_zip,args.started,args.completed)
    EvidenceBundle.model_validate(bundle)
    OUT.write_text(json.dumps(bundle,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
