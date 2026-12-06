"""Review Box 709 with separate index rows and explicit occupational limits."""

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
from scripts.generate_batch1163_page253_documentary import result
from scripts.generate_batch1166_page256_documentary import assemble
from scripts.generate_batch1270_access_resolutions import index_doc
from scripts.generate_batch1276_box527_recheck import ARCHIVE, C, TEMPORAL, existing_org
from scripts.generate_batch1280_box541_recheck import ARMY_ID
from scripts.generate_batch1388_box652_closeout import EARLY, ENTRY, OPEN
from scripts.generate_batch1433_box697_closeout import AMB, H, ID, OCC, POSS, U, VER, load_old

BOX, DATE, PREFIX = 709, "2026-12-06", "b1445-box709-"
OUT = ROOT / f"research/evidence-box709-closeout_batch-1445_{DATE}.json"
CONFLICT = "conflicting_sources"
SICHEL = ("The four-part name matches Sichel's memoir and the exact, nonshared Army comparison independently identifies this filing. "
          "The adjacent shorter-name filing has a different protected field. The documented later commission makes two filings plausible but does not prove their linkage.")
SICKLER = ("The awards review identifies an OSS X-2 lieutenant named Richard C. Sickler. Pablo León Aguinaga cites a Box 709 "
           "personnel record for this lieutenant; named sources link him to Ricardo Sicre, an earlier Osterley Home Guard Training School instructor. "
           "There are two identical printed names in that same box, and neither the award review nor the published citation distinguishes them.")
SIDERIS = ("Both printed filings say ‘see also’ and share a protected field. The Army card names Gus Sideris rather than Constant Sideropoulos. "
           "The cross-reference does not specify the relationship; do not declare a legal alias, merge the rows, or transfer the Army event or occupation between them.")
SIDLEY = ("The rare exact name, the 1943 Washington reporting that places her in the same context as a named OSS employee, "
          "and a later NARA request log naming both strengthen the probable match. The log is not the released personnel record. "
          "The newspaper names her occupation but not her agency or when she entered OSS.")
SICURANZA = ("The T/5 filing has an exact matching Army card, but the protected field also appears on the separate James Securanza filing. "
             "Do not attribute the card date or occupational record publicly until the original jackets clarify the relationship.")

ROWS = {
    (426,33):("Paul Siapicas",4,"confirmed",ARCHIVE,TEMPORAL,"The name and protected field agree with the Army enlistment card. A wartime OSS document independently identifies Siapicas in service; the intake dates a distinct event and does not name his earlier workplace.","Locate the signed workplace and personal Army-to-OSS orders.",("elia",)),
    (426,35):("Bruce E Sibley",5,H,ARCHIVE,TEMPORAL,"The exact Army record records semiskilled automobile manufacturing as a broad civilian classification. It does not name a plant, establish a specific trade, or give his first OSS date.","Check the named employer, precise occupation and signed assignment orders.",()),
    (426,36):("Mina L Sibley",4,U,ARCHIVE,ARCHIVE,"No independent early employment record is linked to the initialized filing. The adjacent Sibley entries do not identify her employer.","Request signed work history, complete name and appointment.",()),
    (426,37):("Virginia M Sibley",4,U,ARCHIVE,ARCHIVE,"No earlier employment is independently linked; retain this filing separately from Mina L Sibley and the adjacent Bruce E Sibley.","Confirm the signed name, employer and appointment.",()),
    (426,38):("Geraldine P Sica",4,U,ARCHIVE,ARCHIVE,"No independent source links the initialized name to a dated early workplace.","Check the signed name and employment statement; do not infer military status from the index.",()),
    (426,39):("Frank Siccone",4,U,ARCHIVE,ID,"The plausible Army candidate relies on padding the printed field and is not accepted as the same person. A literal name hit does not independently establish identity.","Compare the original identifier and additional signed biographical details before assigning any Army or occupational history.",()),
    (426,40):("Peter M F Sichel",2,H,VER,VER,SICHEL,"Confirm the unnamed New York shoe wholesaler, Army-processing dates and the earliest actual OSS appointment. Review both index jackets before considering any consolidation.",("cia","robinson","own","acq","anderson","telegraph","other-sichel")),
    (426,41):("Peter M Sichel",1,AMB,ID,ID,"The protected fields differ, the padded comparison did not match, and no inspected record documents both identifiers as the same person. Do not assign either of the fuller-name filing's civilian jobs here.","Check both jackets and compare the enlistment and officer commission papers.",("cia","other-sichel")),
    (426,42):("Michael J Sicilian",4,H,ARCHIVE,OCC,"The exact intake event predates the formation of COI and OSS and carries the broad civilian grouping Lawyers and judges. It does not distinguish lawyer from judge or name a firm.","Find the original work statement and first permanent military posting and OSS assignment.",("nara-chronology",)),
    (426,43):("Richard C Sickler",4,AMB,ID,ID,SICKLER,"Request both jackets, including the August 1945 Record of Service with OSS, and compare first appointments and Army/foreign identifiers. The padded check did not identify this filing.",("awards","leon","marco","piera","exhibition")),
    (426,44):("Richard C Sickler",4,H,ID,ID,SICKLER+" An Army card matches this row alone but does not explicitly link it to that lieutenant.","Compare Army and OSS orders across both jackets. Do not derive an actual publisher or the lieutenant's earlier employer from the card's occupational grouping.",("awards","leon","marco","piera","exhibition")),
    (426,45):("Paul H Sickor",4,U,ARCHIVE,ID,"The eligible exact Army comparison found no match. That is not evidence of no military service or earlier work.","Inspect the original field and issuing authority and request the earlier occupational section.",()),
    (426,46):("James P Sicuranza",4,H,ID,ID,SICURANZA,"Retrieve the Sicuranza and Securanza jackets and compare signatures, appointments and the printed T/5 grade.",()),
    (427,1):("David K Sidbury",2,U,ARCHIVE,ID,"The padded field did not establish an Army identity or recover a civilian workplace.","Check original rank, identifying field, signed work history and appointment.",()),
    (427,2):("Hall A Siddall",2,U,ARCHIVE,ARCHIVE,"No reliable independent document connects the initialized name to a dated employer.","Confirm the full signed name, branch or civilian status and employment statement.",()),
    (427,3):("Paul Sideman",2,U,ARCHIVE,ID,"The single bounded literal Army result was not corroborated. No earlier employer is assigned.","Compare signed name, wartime personnel identifiers and previous work.",()),
    (427,4):("Edward F Sidenius",2,U,ARCHIVE,ID,"The literal name candidate is not joined by an eligible exact field match. The padded check found none.","Verify the signed name and original numeric field before accepting any Army or workplace detail.",()),
    (427,5):("Gus Sideris",2,H,CONFLICT,CONFLICT,SIDERIS,"Pull both cross-referenced files; compare underlying forms for a documented alias or other reason for the link.",("other-sideris",)),
    (427,6):("Constant Sideropoulos",2,"conflicting",CONFLICT,CONFLICT,SIDERIS,"Inspect both printed cross-reference jackets and original name and service fields. Reject automatic linkage to the Army card under Gus Sideris.",("other-sideris",)),
    (427,7):("Steve Sidianoff",2,AMB,ARCHIVE,ARCHIVE,"The indexed name lacks independent corroboration for a dated civilian post. Alternate transliterations are leads, not name corrections.","Inspect the signed spelling, service authority or citizenship where recorded, and first appointment.",()),
    (427,8):("Rosemary Sidley",2,POSS,ARCHIVE,TEMPORAL,SIDLEY,"Use the NARA request log as a pointer to the released material, and verify the employing agency, hiring date and sequence against Box 709.",("ap","iowan","foia")),
}

# Date and occupation codes only. Protected field values live in the private DB.
CARDS = {
    (426,33):("171042","227",172,"Waiters and waitresses, except private family"),
    (426,35):("281043","702",174,"Semiskilled automobile manufacturing, not elsewhere classified"),
    (426,40):("210942","138",171,"Stock clerks"),
    (426,42):("150141","022",171,"Lawyers and judges"),
    (426,44):("151242","006",170,"Authors, editors, and reporters"),
}
WITHHELD = {
    (426,39):("name_agrees","081242","727",ENTRY),
    (426,46):("name_agrees","301042","295",ENTRY),
    (427,5):("name_agrees","120243","621",ENTRY),
    (427,6):("name_conflict","120243","621",ENTRY),
}
PADDED = {(426,39),(426,41),(426,43),(427,1),(427,4)}
SHARED = {(426,46),(427,5),(427,6)}
MISSES = {(426,41),(426,43),(426,45),(427,1),(427,4)}
LITERALS = {(426,r) for r in (33,35,39,40,42,43,44,46)} | {(427,r) for r in (3,4,5)}


def verify(db, archive):
    raw = db.execute("""SELECT source_page,source_row_number,display_name,coalesce(rank_raw,''),coalesce(notes_raw,''),
        archive_location,last_name,first_name,middle_name_or_initial,suffix,coalesce(serial_number_normalized,'')
        FROM source_records WHERE box_number=? ORDER BY 1,2""",(BOX,)).fetchall()
    assert [tuple(row)[:6] for row in raw] == [
        (pg,r,info[0],"T/5" if (pg,r)==(426,46) else "",
         "see also" if pg==427 and r in (5,6) else "","230/86/40/06")
        for (pg,r),info in ROWS.items()]
    ids, diag = plan(db,426,427,True)
    selected = {k:(v["page"],v["row"]) for k,v in diag.items() if (v["page"],v["row"]) in ROWS}
    assert len(selected)==len(set(selected.values()))
    assert set(selected.values()) == CARDS.keys() | WITHHELD.keys() | MISSES
    assert all(diag[k]["shared_identifier"]==(r in SHARED)
               and diag[k]["comparison_basis"]==("seven_digit_zero_padded_lead" if r in PADDED else "exact_eight_digit")
               for k,r in selected.items())
    seen = {}
    for card in _verified_scan(archive,ids,ARMY_BULK_SHA256)[0]:
        r = selected.get((card.source_record_id,card.person_id))
        if r:
            assert r not in seen
            seen[r] = (card.alignment,card.entry_date_code,card.occupation_code,card.card_layout)
    assert seen == {**{r:("name_agrees",dt,code,ENTRY) for r,(dt,code,_,_) in CARDS.items()},**WITHHELD}
    counts = set()
    for i in range(0,len(raw),12):
        probes = {f"{pg}:{r}":NameProbe(tuple(_tokens(" ".join(filter(None,(s,f,m,x))))),v,True)
                  for pg,r,_,_,_,_,s,f,m,x,v in raw[i:i+12]}
        for k,hits in scan_name_leads_bounded(archive,probes).items():
            assert not hits.saturated and len(hits.leads)<=1
            if hits.leads:
                counts.add(tuple(map(int,k.split(":"))))
    assert counts==LITERALS


def roles(pos):
    out = []
    if pos in CARDS:
        date,_,page,label = CARDS[pos]
        day = historical_entry_date(date)
        basis = EARLY if pos==(426,42) else OPEN
        timing = ("This dated entry precedes the formation of COI and OSS; unit and individual transfer remain unverified."
                  if basis==EARLY else "The card gives an Army intake date, not the date of volunteering, a first unit, or an OSS transfer.")
        out += [
            result("army","U.S. Army","Army intake; initial posting not established","military_assignment","high",A,
                   "Dated Army card event only",basis,f"The matching Army record dates intake to {day}.",timing,
                   ("army","tech"),("nara-chronology",) if basis==EARLY else (),start=day),
        ]
        # For Sichel the direct occupational account below supersedes using the code as a separate affiliation.
        if pos!=(426,40):
            out.append(result(None,None,label,"unknown","medium",A,"Civilian grouping on the dated Army card",basis,
                f"The wartime occupational manual identifies the card's group as {label}.",
                "This is not the name of a workplace, exact civilian duties, professional credentials, or a military specialty.",
                ("army",f"code{page}")))
    if pos==(426,40):
        out.extend([result(None,None,"Stock clerk for a shoe wholesaler","employment","high",C,
            "Reported in New York in 1941 before volunteering; exact departure and firm name unknown",
            "strongly_date_bounded",
            "Anderson's interview-based history reports stock work for a wholesale shoe distributor. The Telegraph also reports work at a shoe-supply business after the move to New York and before he volunteered.",
            "This is the latest civilian job found, not the earlier Bordeaux apprenticeship. The exact Army match independently supplies the stock-clerk group, not a firm name or last day on the payroll.",
            ("anderson","telegraph"),("army","code171","cia","own"),start="1941",last=True,
            location=("New York","New York","United States"),field="unnamed"),
            result(None,None,"Farm hand in the French Pyrenees","unknown","medium",C,
                "Reported between leaving internment and departing France in 1941",EARLY,
                "The Telegraph's account describes farm work in the Pyrenees before Sichel departed for the United States.",
                "No farm name, employment terms, or precise dates are supplied. Sichel's publisher independently locates him in the Pyrenees.",
                ("telegraph",),("memoir",),location=(None,None,"France"))])
    if pos==(427,8):
        out.append(result(None,None,"Government stenographer (agency unconfirmed)","government_assignment","medium",C,
            "Reported in July 1943 as work in the preceding months",OPEN,
            "A contemporary Associated Press report describes Sidley as a government stenographer.",
            "The wording does not identify the agency or establish that this was before rather than within her OSS association.",
            ("ap",),("iowan","foia"),location=("Washington","District of Columbia","United States")))
    return out


def docs(pg,p,old):
    idx,army,tech,code = official()
    bounds = "row 33 and rows 35–46" if pg==426 else "rows 1–8"
    out = [dict(index_doc(idx,p,pg,33 if pg==426 else 1,BOX),locator=f"Printed p. {pg}, {bounds}; location 230/86/40/06"),
           dict(army,key=p+"army",locator="Box 709 name and protected field comparisons; protected values withheld"),
           dict(tech,key=p+"tech",locator="PDF images 44–46; dated intake and civilian grouping, not branch of employment")]
    if pg==426:
        for page in (170,171,172,174):
            out.append(dict(code,key=p+f"code{page}",stable_url=code["stable_url"]+f"#page={page}",
                            locator=f"PDF image {page}; civilian occupation group table"))
        out.append(dict(index_doc(idx,p,426,41,BOX),key=p+"other-sichel",
                        locator="Printed p. 426, adjacent Peter M. F. and Peter M. rows; no joint identification stated"))
        prev = {x["key"]:x for b in old for x in b["sources"]}
        out.append(dict(prev["jancis-robinson-peter-sichel-mr-fixit-2009"],key=p+"robinson"))
        records = [
            ("nara-chronology","https://www.archives.gov/research/military/ww2/oss","OSS Records", "National Archives","National Archives",None,
             "Organizational history: COI established July 1941; formal OSS created June 1942",A),
            ("cia","https://www.cia.gov/resources/csi/static/Intel-Officers-Bookshelf-60.4.pdf#page=19",
             "Intelligence Officer's Bookshelf: review of The Secrets of My Life","Hayden Peake","CIA Center for the Study of Intelligence","2016-12",
             "Printed p. 61, PDF image 19; separates volunteering, Medical Corps assignment, and recruiting interview",B),
            ("own","https://blog.archwaypublishing.com/secrets-of-my-life-peter-sichel/",
             "The Secrets of My Life: author's account","Peter M. F. Sichel","Archway Publishing","2016-03-08",
             "Author's paragraph on Bordeaux and move to New York; it does not name his U.S. employer",B),
            ("memoir","https://www.archwaypublishing.com/en/bookstore/bookdetails/451123-The-Secrets-of-My-Life",
             "The Secrets of My Life: publisher description","Archway Publishing","Archway Publishing","2016-01-07",
             "About the Book: establishes time in the Pyrenees before the United States; does not itself mention the farm duties",B),
            ("acq","https://www.prweb.com/releases/cia_officer_turned_wine_personality_pens_the_secrets_of_his_life/prweb13310583.htm",
             "CIA officer-turned-wine personality pens the secrets of his life","Archway Publishing","PRWeb","2016-04-04",
             "Publisher-hosted first-person quotations: Bordeaux cellar training and apprenticeship before the German Army arrived",C),
            ("anderson","https://www.everand.com/book/769810071/The-Quiet-Americans-Four-CIA-Spies-at-the-Dawn-of-the-Cold-War-a-Tragedy-in-Three-Acts",
             "The Quiet Americans","Scott Anderson","Doubleday / authorized Everand excerpt","2020",
             "Opening historical overview; stock work for an unnamed wholesale shoe distributor",C),
            ("telegraph","https://www.yahoo.com/news/peter-sichel-refugee-nazis-made-162129368.html",
             "Peter Sichel, refugee from the Nazis who made Blue Nun the must-have table wine of the 1970s",
             "Telegraph Obituaries","The Telegraph / syndicated by Yahoo News","2025-03-06",
             "Early career paragraphs: farm work in the Pyrenees, then New York shoe-supply company and decision to volunteer",C),
            ("elia","https://www.elia.org.gr/userfiles/pdf_archieve/1944%209-1544%20Date%20Estimated%2C%20OSS%20Missions%2C%20SOE%20Train%20Sabotage%2C%20Katerini%2C%20Tsirmulas%2C%20226-99-45-5%20%28Admin%29.pdf#page=17",
             "OSS operational group records, Greece", "Office of Strategic Services","Hellenic Literary and Historical Archive","1944",
             "PDF image 17; original wartime roster names Cpl Paul Siapicas; identity context, not civilian employment",A),
            ("awards","https://www.archives.gov/files/research/jfk/releases/104-10165-10120.pdf#page=181",
             "X-2 Branch: Bronze Star Medal recommendations","Office of Strategic Services","National Archives",None,
             "PDF image 181, manuscript p. 10; 2d Lt Richard C. Sickler, approval and X-2 context; no identifier bridge to either Box 709 row",A),
            ("leon","https://historiadelpresente.com/wp-content/uploads/2026/11/Pablo-Leon-Aguinaga-1.pdf#page=20",
             "Wall Street, la banca española y el franquismo hasta 1959: protagonistas, redes y estrategias","Pablo León Aguinaga","Historia del Presente","2026",
             "PDF image 20, note 45; cites Sickler's Record of Service with OSS, August 3, 1945, RG 226 Entry A 224 Box 709; original file not inspected",C),
            ("marco","https://purehost.bath.ac.uk/ws/portalfiles/portal/164018080/Transnational_Soldiers.pdf#page=21",
             "Transnational Soldiers and Guerrilla Warfare from the Spanish Civil War to the Second World War",
             "Jorge Marco","War in History / University of Bath repository","2020",
             "PDF images 21–22; archival study identifies Ricardo Sicre as an earlier instructor at Osterley Home Guard Training School",C),
            ("piera","https://www.inclusion.gob.es/gl/web/cartaespana/w/ricardo-sicre-el-espia-practico",
             "Ricardo Sicre, el espía práctico","Carlos Piera","Carta España / Spanish Ministry of Inclusion, Social Security and Migration",None,
             "Paragraphs on London and U.S. recruitment; Home Guard instruction and Richard Sickler name, not a Box 709 row identifier",C),
            ("exhibition","https://www.cia.gov/static/Official-OSS-Exhibition-Catalogue.pdf#page=10",
             "Office of Strategic Services: Official Exhibition Catalogue","CIA Museum","Central Intelligence Agency",None,
             "PDF image 10, Betty Lussier profile; names Ricardo Sicre, his Loyalist background and wartime X-2 association",B),
        ]
    else:
        out.append(dict(index_doc(idx,p,427,5,BOX),key=p+"other-sideris",
                        locator="Printed p. 427, rows 5–6; ‘see also’ on both filings"))
        records = [
            ("ap","https://newspapers.swco.ttu.edu/server/api/core/bitstreams/a39c56eb-cc2e-43fb-92c3-426946e05a58/content#page=1",
             "Big Spring Daily Herald: Associated Press Washington report","Associated Press",
             "Big Spring Daily Herald / Texas Tech Southwest Collection","1943-07-15",
             "Front page, Washington dateline; distinguishes Sidley's stenography from Chandler's specified OSS agency",C),
            ("iowan","https://dailyiowan.lib.uiowa.edu/DI/1943/di1943-07-18.pdf#page=3",
             "The Daily Iowan: July 18, 1943, Washington news item",None,"University of Iowa Libraries","1943-07-18",
             "Printed p. 3, ‘Heiress Slain’; original newspaper identifies Sidley and the OSS association of Chandler, not her employer",C),
            ("foia","https://www.governmentattic.org/5docs/ChmIssaNARA_2011.pdf#page=92",
             "NARA request dispositions supplied to Congress","National Archives","National Archives (Government Attic copy)","2011",
             "PDF image 92, case 28432; OSS records requested for Chandler and Sidley; granted in full, contents not attached",A),
        ]
    out.extend(source(p+k,url,title,author,pub,date,locator,q) for k,url,title,author,pub,date,locator,q in records)
    return out


def revise(bundle,pg,p,old):
    def add(kind,key,**edits):
        item, = (x for b in old for x in b[kind] if x["key"]==key)
        bundle[kind].append(dict(item,**edits))

    def links(*keys,context=(),contradicts=()):
        return ([dict(source_key=p+k) for k in keys]
                +[dict(source_key=p+k,support_type="context_only") for k in context]
                +[dict(source_key=p+k,support_type="contradicts") for k in contradicts])

    if pg==426:
        add("affiliations","peter-sichel-h-sichel-sohne-apprentice",end_date=None,last_civilian_pre_service=False,
            pre_oss_temporal_basis=EARLY,date_precision="Reported around the outbreak of war in 1939; end date not established",
            research_notes="Sichel describes training in Bordeaux at the French branch of the family wine business. The branch's exact legal name is unverified. "
                           "He later worked for an unnamed American shoe wholesaler; this is earlier, not his last civilian job.")
        add("claims","peter-sichel-h-sichel-sohne-last-civilian",claim_type="other_pre_oss_affiliation",
            claim_text="Peter M. F. Sichel was a wine-trade apprentice at the Bordeaux branch of his family's firm around the start of the war.",
            evidence_excerpt=None,evidence_paraphrase="The interview-based profile places Sichel in the Bordeaux branch at the start of the war. "
            "Sichel separately described practical wine-cellar training there before the German Army arrived.",
            identity_match_assessment=SICHEL,match_notes=SICHEL,
            temporal_assessment="The short apprenticeship predates his 1941 move and subsequent shoe-wholesaler job in New York.",
            sources=links("robinson","acq",context=("own","anderson","telegraph")))
        add("affiliations","peter-sichel-army-medical-corps",start_date=None,
            date_precision="Medical Corps assignment before OSS recruitment as recounted; exact posting and transfer dates unresolved",
            research_notes="Volunteering after Pearl Harbor is not the exact date of a Medical Corps posting. "
                           "The September 1942 Army card records a distinct dated event without identifying that posting.")
        add("claims","peter-sichel-army-immediate",identity_match_assessment=SICHEL,match_notes=SICHEL,
            evidence_paraphrase="A CIA review of Sichel's memoir describes a Medical Corps assignment followed by the recruiting interview.",
            temporal_assessment="The memoir review supplies the reported sequence. The September 1942 card dates Army intake, not the assignment or interview.",
            sources=links("cia",context=("index","army")))
        add("claims","peter-sichel-mf-identity-distinct-row",identity_match_assessment=SICHEL,match_notes=SICHEL,
            evidence_paraphrase="The index and exact Army comparison agree on the fuller name. Sichel's own published account gives the same four-part name.",
            temporal_assessment="Neither the dated card nor the first-person account identifies the adjacent filing or precisely dates an OSS transfer.",
            sources=links("index","army","own",context=("cia","other-sichel")))
        add("claims","peter-sichel-adjacent-row-ambiguity",
            evidence_paraphrase="The adjacent Box 709 rows carry different protected fields. The shorter row was not independently matched.",
            identity_match_assessment="The documented later commission makes duplicate filing plausible, but there is no direct bridge between the fields.",
            match_notes="Keep both filings and profiles distinct; neither civilian job nor Army Medical Corps assignment is copied.",
            sources=links("other-sichel",context=("army","cia")))
        for r in (43,44):
            add("claims",f"identity-conflict-richard-sickler-row{r}-b873",
                evidence_paraphrase=SICKLER,identity_match_assessment=SICKLER,match_notes=SICKLER,
                temporal_assessment="The candidate's Osterley work precedes recruitment. Do not attribute it to either indexed person pending a row-level link.",
                sources=links("index","awards","leon",context=("army","marco","piera","exhibition")))
    else:
        for key in ("identity-gus-sideris-b874","identity-conflict-constant-sideropoulos-b874"):
            add("claims",key,identity_match_assessment=SIDERIS,match_notes=SIDERIS,evidence_paraphrase=SIDERIS,
                temporal_assessment="A shared field and cross-reference do not establish the chronology, occupation, or employer of either filing.",
                sources=links("other-sideris",context=("army",)) if key=="identity-gus-sideris-b874"
                else links("other-sideris",contradicts=("army",)))
        add("claims","identity-rosemary-sidley-b874",identity_match_assessment=SIDLEY,match_notes=SIDLEY,
            evidence_paraphrase="The press names Sidley as a government stenographer in wartime Washington. The archives request log separately names her in an OSS-records request.",
            temporal_assessment="No direct review of the granted case or Box 709 establishes the agency and relationship to her initial OSS date.",
            sources=links("index","ap","foia",context=("iowan",)))


def build(db,archive,started,completed):
    if datetime.fromisoformat(started)>datetime.fromisoformat(completed):
        raise ValueError("Review completion precedes start.")
    db.row_factory = sqlite3.Row
    verify(db,archive)
    old = [load_old(k) for k in (
        "evidence_official-pathways_batch-009_2026-07-29.json",
        "evidence-employment-transitions-and-terminal-reviews_batch-044_2026-07-30.json",
        "evidence-page426-shurman-sicuranza-review_batch-873_2026-10-17.json",
        "evidence-page427-sidbury-sienkiewicz-review_batch-874_2026-10-17.json",
    )]
    fields = ("sources","organizations","affiliations","claims","person_updates","research_attempts")
    reviewer = "Before OSS: Box 709 documentary review"
    out = dict(bundle_version=PREFIX+"v1",reviewer=reviewer,**{k:[] for k in fields})
    for pg in (426,427):
        p = PREFIX+f"p{pg}-"
        orgs = [existing_org(db,p+"army",ARMY_ID)] if pg==426 else []
        if pg==426:
            orgs.extend(existing_org(db,key,oid) for key,oid in (
                ("us-army-medical-corps","684d8dc3-57fe-51f0-88a2-084514015c8f"),
                ("h-sichel-sohne","4a2bbc87-8991-5e85-820c-a5f7eed4d5eb"),
            ))
        cases = {r:(name,BOX,prior,n,identity,status,None,why,f"Box {BOX}: {follow}",(*refs,"army"),roles((g,r)))
                 for (g,r),(name,n,identity,prior,status,why,follow,refs) in ROWS.items() if g==pg}
        b = assemble(db,started,completed,docs(pg,p,old),orgs,cases,prefix=p,reviewer=reviewer,page=pg,access_date=DATE)
        for r,u,a in zip(cases,b["person_updates"],b["research_attempts"],strict=True):
            name,_,_,_,_,why,_,refs = ROWS[pg,r]
            a.update(query_variant_type="box709_documentary_review",
                     query_text=f"{name}: printed filing; eligible protected comparison; bounded literal name; earlier roles and institutional records."
                     +(" Documentary sources: "+", ".join(refs)+"." if refs else ""),
                     rejection_reasons=why,
                     candidate_sources_rejected=int((pg,r) in WITHHELD or (pg,r) in {(426,41),(426,43),(426,44),(427,3),(427,4)}))
            priority, = db.execute("SELECT archival_review_priority FROM person_entities WHERE person_id=?",(u["person_id"],)).fetchone()
            if priority:
                u["archival_review_priority"] = priority
        revise(b,pg,p,old)
        for k in fields:
            out[k].extend(b[k])
    return out


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for name,kind in (("database",Path),("army-zip",Path),("started",str),("completed",str)):
        parser.add_argument("--"+name,type=kind,required=True)
    args = parser.parse_args()
    with closing(sqlite3.connect(args.database.resolve().as_uri()+"?mode=ro&immutable=1",uri=True)) as db:
        bundle = build(db,args.army_zip,args.started,args.completed)
    EvidenceBundle.model_validate(bundle)
    OUT.write_text(json.dumps(bundle,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
