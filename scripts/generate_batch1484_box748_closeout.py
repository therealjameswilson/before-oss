"""Review the noncontiguous Box 748 index cohort and explicitly date the evidence."""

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
from scripts.generate_batch1388_box652_closeout import EARLY, ENTRY, OPEN
from scripts.generate_batch1433_box697_closeout import AMB, H, ID, OCC, POSS, U, load_old
from scripts.generate_batch1464_box728_closeout import prior_item

BOX, DATE, P = 748, "2026-12-07", "b1484-box748-"
OUT = ROOT / f"research/evidence-box748-closeout_batch-1484_{DATE}.json"
OLD = ("evidence-page449-sties-to-stiteler-review_batch-918_2026-10-26.json",
       "evidence-page450-stites-to-henry-stokes-review_batch-919_2026-10-26.json")
TEMP = "needs_temporal_review"
STIX = ("An original wartime report names Lieutenant Tom Stix in Greece; the near-contemporary OSS series and "
        "the dissertation name the same officer in the Evvia assignment. The American Field Service roster matches the "
        "volunteer's name and supports his prior history. The partly comparable Army record is not used as a protected match; "
        "the Princeton physicist is a different candidate.")
STIVER = ("The exact unusual initialized name appears in the Grattan papers with a Coordinator of Information label. "
          "The Nelson T. Johnson papers corroborate the name in a postwar federal context, not a previous personal appointment. "
          "The archival folder label is not a signed dated transfer or job description.")
STIPPICK = ("The 1940 callbook names John A. Stippick. QST matches the same call sign to Stippick in a 1941 Signal Corps unit "
            "and then to J. A. Stippick in a 1944 caption. This links the radio and military records to one another but "
            "does not independently bridge the unnumbered OSS filing.")
STOCKLY = ("The dated Navy history project list names Lieutenant (junior grade) Louise T. Stockly in Naval Air Transport "
           "Service. The Navy guide independently describes her authorship under the Women's Reserve. No direct personnel "
           "file bridge or OSS start date establishes the sequence.")

# Indexed name, prior identity and status, reviewed identity and status, evidence and next action.
ROWS = {
    449:{
        25:("Meredith R Stiff",U,ARCHIVE,U,ARCHIVE,
            "The printed note '?move t' does not name a destination. The literal and external wartime searches did not establish work or a posting.",
            "Read the original folder note and use signed name and dated work or unit papers before interpreting any move."),
        32:("Margaret H Stilp",U,ARCHIVE,U,ARCHIVE,
            "Neither the initialized name nor the literal Army comparison connected the filing to an independently dated role.",
            "Use the full signed middle name and a period employment or military assignment record."),
        33:("Stephen Stimac",U,ARCHIVE,U,ID,
            "The padded comparison missed. One literal February 1941 Army lead does not verify the printed field or a wartime employer.",
            "Reread the original field and compare a dated unit, service name and location before assigning the Army record."),
        34:("Bradford J Stimpson",POSS,ARCHIVE,POSS,ID,
            "The exact initialized Signal Corps OCS roster entry is plausible. A same-name October 1942 Reserve card is not an officer-field match or evidence of reporting for active duty.",
            "Seek the commission order and dated first posting, then compare the OCS and Reserve records with the OSS file."),
        35:("Harry F Stimpson",AMB,ARCHIVE,AMB,ID,
            "The candidate attorney and wartime Navy officer is named with a suffix in the sources. The index does not establish his suffix or service branch.",
            "Compare signed full name and wartime branch before attributing the candidate's legal practice or military history."),
        36:("Clifford E Stine",U,ARCHIVE,U,ID,
            "Two literal candidates include an October 1942 Reserve entry and a separate 1946 intake. A county veteran list gives no filing bridge.",
            "Check the signed full name and dated wartime posting; do not put the later Army card before OSS."),
        37:("Nell C Stine",U,ARCHIVE,U,ARCHIVE,
            "The initialized name did not yield a corroborating wartime title, employer or earlier assignment.",
            "Seek the signed name and prior work statement, comparing dated institutional records only after identity is established."),
        38:("Charter D Stinespring",H,OCC,H,OCC,
            "The exact nonshared card dates March 1943 Army intake. A derivative obituary account mentions DuPont, retail and oil activity without proving any pre-service date.",
            "Obtain a dated DuPont or store personnel record or signed application. Do not classify later or undated oil activity as pre-OSS employment."),
        39:("Harriet M Stinson",U,ARCHIVE,U,ARCHIVE,
            "Wartime title and employment searches did not distinguish this filing from other Stinson references.",
            "Recover the signed middle name and contemporaneous civilian or unit evidence."),
        40:("John D Stinson",H,OCC,H,OCC,
            "The exact nonshared field identifies one of five literal cards and dates December 1942 intake. The radio and phonograph manufacturing category names no company.",
            "Look for a signed work statement and independent period manufacturing staff records, then date the first Army assignment."),
        41:("Woodrow W Stinson",U,ARCHIVE,U,TEMP,
            "One zero-padded match dates Army intake to December 1945, after OSS dissolution. It cannot establish an earlier work or wartime assignment.",
            "Locate wartime service papers and identify what the printed field refers to; do not project the postwar record backwards."),
        42:("Branko Stipanovic",AMB,ARCHIVE,AMB,ID,
            "A 1949 congressional listing preserves a potentially relevant spelling variant but supplies no wartime assignment or filing-specific corroboration.",
            "Confirm the original wartime name and purpose of the OSS filing before linking the postwar name variant."),
        43:("John A Stippick",U,ARCHIVE,POSS,ID,STIPPICK,
            "Find a signed dossier identifier and independent Army-to-OSS link. A radio license does not identify a civilian job."),
        44:("Mary J Stirling",U,ARCHIVE,U,ARCHIVE,
            "The literal and period searches did not locate a second marker for the initialized index name; other wartime Stirlings are not matched.",
            "Seek a signed name, first appointment and dated application."),
        45:("Walter E Stirnus",H,OCC,H,OCC,
            "The exact field confirms October 1942 Army intake, and the 10th Mountain roster identifies 86th Infantry headquarters. No dates prove which unit immediately preceded OSS.",
            "Find the individual 86th Infantry orders and a named earlier employer. The broad telegraph, telephone and power category is not a company."),
        46:("Leroy G Stiteler",H,OCC,H,OCC,
            "A nonshared exact Army match dates September 1942 intake; the residual mechanics and repair category does not name a workplace.",
            "Find the original work statement and a dated first posting."),
    },
    450:{
        1:("Louis E Stites",U,ARCHIVE,U,ID,
           "The exact and literal Army searches missed, and period results did not supply an independent filing link.",
           "Reread the protected field in the signed personnel record before matching an employer or unit."),
        2:("Michael L Stiver",POSS,ARCHIVE,POSS,TEMP,STIVER,
           "Inspect Grattan MS-1700 folder 6.11 and the signed OSS file for the date, function and terms of the agency relationship."),
        3:("Frederick Stix",U,ARCHIVE,U,ID,
           "A single July 1942 literal Army lead does not corroborate the unnumbered filing. It is not Tom Stix's record.",
           "Identify the signed middle name and first unit and independently compare the work record."),
        4:("Tom Stix",H,ARCHIVE,H,TEMP,STIX,
           "Locate the original OSS acceptance and Army release orders and verify the term dates; the sources name no last civilian employer."),
        5:("Albert B Stock",U,ARCHIVE,U,ID,
           "One literal September 1943 Army candidate has no independent period bridge to the unnumbered filing.",
           "Check signed middle name, unit and period work before assigning the candidate."),
        6:("Grace K Stock",U,ARCHIVE,U,ARCHIVE,
           "The initialized and wartime institutional searches supplied no case-specific employer or posting.",
           "Recover the full signed name and look for a dated work or service reference."),
        7:("George J Stocker",U,ARCHIVE,U,ID,
           "A single literal March 1943 Army lead does not establish that the unnumbered filing belongs to the same person.",
           "Seek the signed name and corroborating period geography or unit before attributing a work category."),
        8:("Louise T Stockly",U,ARCHIVE,POSS,TEMP,STOCKLY,
           "Find the signed application and Navy orders; the dated naval posting alone cannot be put before OSS recruitment."),
        9:("Robert A Stockton",U,ARCHIVE,U,ID,
           "The padded search missed. Two literal Army candidates include a postwar intake; neither is attributed to the indexed filing.",
           "Verify signed middle name, original field and wartime unit before selecting an earlier job."),
        11:("Gertrude Stoddard",U,ARCHIVE,U,ARCHIVE,
            "The bare name and wartime work results supplied no corroborating identifier or hiring evidence.",
            "Recover the signed full name and dated first appointment before assigning any institutional role."),
        12:("Louis Stoddard",U,ARCHIVE,U,ARCHIVE,
            "The padded and literal Army scans missed. Differently initialized Stoddard careers do not explain this uninitialized dossier.",
            "Compare the original field and full signed name with early work and service documents."),
        13:("Janie E Stodghill",U,ARCHIVE,U,ARCHIVE,
            "The exact initialized search did not distinguish a period workplace, unit or other independently dated affiliation.",
            "Check the signed name and wartime hiring papers. Keep Stogdill and Stodghill distinct without a documented bridge."),
    },
}
PINS={(449,38):("150343","983"),(449,40):("301242","698"),(449,45):("151042","753"),(449,46):("070942","783")}
PAD={(449,33),(449,41),(450,4),(450,9),(450,12)}
OCCS={(449,38):"charter-d-stinespring",(449,40):"john-d-stinson",(449,45):"walter-e-stirnus",(449,46):"leroy-g-stiteler"}
REFS={(449,34):("ocs",),(449,35):("stimpson-state","stimpson-obit"),(449,36):("stine-county",),
      (449,38):("stinespring-lead",),(449,41):("timeline",),(449,42):("resolution",),
      (449,43):("callbook","qst41","qst44"),(449,45):("mountain",),
      (450,2):("grattan","johnson","timeline"),(450,4):("elia","greece","bluebook","afs","congress","usafime","physicist"),
      (450,8):("navy-roster","navy-history")}


def verify(db,archive):
    rows=db.execute("""SELECT s.source_page,s.source_row_number,p.display_name,coalesce(s.rank_raw,''),
        coalesce(s.notes_raw,''),s.archive_location,s.source_record_id,p.person_id,p.identity_status,
        s.last_name,s.first_name,s.middle_name_or_initial,s.suffix,coalesce(s.serial_number_normalized,'')
        FROM source_records s JOIN person_source_links l USING(source_record_id)
        JOIN person_entities p USING(person_id) WHERE s.box_number=? ORDER BY 1,2""",(BOX,)).fetchall()
    ranks={(449,34):"2nd LT",(450,4):"1ST LT"}
    assert [x[:6] for x in rows]==[(pg,r,v[0],ranks.get((pg,r),""),"?move t" if (pg,r)==(449,25) else "",
                                   "230/86/41/04") for pg,band in ROWS.items() for r,v in band.items()]
    assert len({x[7] for x in rows})==len(rows)==28 and all(x[8]==ROWS[x[0]][x[1]][1] for x in rows)
    assert db.execute("SELECT box_number FROM source_records WHERE source_page=450 AND source_row_number=10").fetchone()==(749,)
    plans,diag=plan(db,449,450,True)
    keys={x[6:8]:x[:2] for x in rows}
    assert {keys[k] for k in diag if k in keys}==PINS.keys()|PAD|{(450,1)}
    assert all(not d["shared_identifier"] and d["comparison_basis"]==
               ("seven_digit_zero_padded_lead" if keys[k] in PAD else "exact_eight_digit")
               for k,d in diag.items() if k in keys)
    selected={n:[x for x in group if (x.source_record_id,x.person_id) in keys] for n,group in plans.items()}
    found={}
    for c in _verified_scan(archive,{k:v for k,v in selected.items() if v},ARMY_BULK_SHA256)[0]:
        r=keys[c.source_record_id,c.person_id]
        assert r not in found and c.alignment=="name_agrees" and c.card_layout==ENTRY
        found[r]=(c.entry_date_code,c.occupation_code)
    assert found=={**PINS,(449,41):("171245","114")}
    hits={}
    for start in range(0,len(rows),24):
        hits.update(scan_name_leads_bounded(archive,{f"{x[0]}/{x[1]}":NameProbe(
            tuple(_tokens(" ".join(filter(None,x[9:13])))),x[13],True) for x in rows[start:start+24]}))
    assert not any(v.saturated for v in hits.values())
    assert {k:len(v.leads) for k,v in hits.items() if v.leads}=={
        "449/33":1,"449/34":1,"449/36":2,"449/38":1,"449/40":5,"449/41":1,
        "449/45":1,"449/46":1,"450/3":1,"450/4":1,"450/5":1,"450/7":1,"450/9":2}
    assert hits["449/34"].leads[0].card_layout=="enlisted_reserve_corps"


def documents(old,page,prefix):
    idx,army,tech,_=official()
    docs=[dict(index_doc(idx,prefix,page,min(ROWS[page]),BOX),
               locator="Printed p. 449 row 25 and rows 32–46" if page==449 else "Printed p. 450 rows 1–9 and 11–13"),
          dict(army,key=prefix+"army",locator="Box 748 exact, padded and literal Army comparisons; protected fields omitted"),
          dict(tech,key=prefix+"tech",locator="PDF images 44–46: Army entry date, card type and occupation fields")]
    inherited={
        449:{"code":"army-codes-b918","mountain":"denver-10th-mountain-walter-stirnus-b918",
             "ocs":"signal-ocs-bradford-stimpson-b918","resolution":"govinfo-branko-stipanovic-b918",
             "stimpson-state":"state-harry-stimpson-b918","stimpson-obit":"legacy-harry-stimpson-b918"},
        450:{"timeline":"nara-oss-timeline-b919","elia":"elia-oss-stix-b919","greece":"ohiolink-stix-b919"},
    }
    for k,old_key in inherited[page].items():
        d=dict(prior_item(old,"sources",old_key),key=prefix+k)
        if k=="elia":
            d.update(stable_url=d["stable_url"]+"#page=13", locator="PDF image 13, Part II, Journey; names Lieutenant Tom Stix")
        docs.append(d)
    if page==449:
        docs.append(dict(prior_item(old,"sources",inherited[450]["timeline"]),key=prefix+"timeline"))
    added={
        449:(
            ("stine-county","https://www.coles.illinoisgenweb.org/military/wwiimen.htm",
             "World War II Men of Coles County, Illinois",None,"Coles County ILGenWeb",None,
             "Clifford E. Stine entry; compiled list, insufficient to distinguish the two Army leads",C),
            ("stinespring-lead","https://www.doddridgecountyroots.com/tng/getperson.php?personID=I16587&tree=dcr",
             "Charter Dale Stinespring research entry",None,"Doddridge County Roots",None,
             "Biographical note derived from an obituary; workplace chronology absent; discovery only","E_discovery_only"),
            ("callbook","https://leehite.org/callbooks/Spring_1940_Radio_Amateur_Callbook.pdf#page=169",
             "Radio Amateur Call Book Magazine, Spring 1940",None,"Radio Amateur Call Book Magazine","1940",
             "PDF image 169, printed p. 161; John A. Stippick; relevant name and call sign only",C),
            ("qst41","https://www.worldradiohistory.com/INTERNATIONAL/QST/QST-1941-08.pdf#page=42",
             "In the Services",None,"QST / American Radio Relay League","1941-08",
             "PDF image 42, printed p. 40; reports Corporal Stippick in 50th Signal Battalion, Camp McCoy",C),
            ("qst44","https://www.worldradiohistory.com/Archive-DX/QST/40s/QST-1944-07.pdf#page=30",
             "In the Services",None,"QST / American Radio Relay League","1944-07",
             "PDF image 30, printed p. 28; caption identifies M/Sgt. J. A. Stippick with the same call sign",C),
        ),
        450:(
            ("grattan","https://research.hrc.utexas.edu/fasearch/pdf/01097.pdf#page=82",
             "C. Hartley Grattan Papers: finding aid",None,"Harry Ransom Center, University of Texas at Austin",
             None,"MS-1700, printed p. 82, folder 6.11; correspondence index gives Coordinator of Information context",B),
            ("johnson","https://findingaids.loc.gov/exist_collections/ead3pdf/mss/2012/ms012128.pdf#page=9",
             "Nelson T. Johnson Papers: finding aid",None,"Library of Congress Manuscript Division",
             None,"Printed p. 9, Box 69, Stiver, Michael L., 1946–1947; corroboration of the name only",B),
            ("bluebook","https://osssociety.org/pdfs/Behind%20the%20Lines%20Series%20Compilation.pdf#page=97",
             "With the Greek Underground","Richard M. Kelly","The Blue Book Magazine / OSS Society digital compilation",
             "1947-07","Vol. 85, no. 3, PDF image 97, printed p. 91; Yale, AFS, Army in Cairo and February 1944 OSS acceptance",C),
            ("afs","https://the-afs-archive.org/grouping/unit-me-1",
             "Unit ME 1: World War II driver roster","American Field Service","The AFS Archive",
             None,"Named listing for Tom Stix in the ME 1 group; no dispatch date used",B),
            ("congress","https://www.govinfo.gov/content/pkg/GPO-CRECB-1941-pt3/pdf/GPO-CRECB-1941-pt3-19-1.pdf#page=17",
             "Congressional Record, April 18, 1941",None,"U.S. Government Publishing Office","1941-04-18",
             "PDF image 17, list of signatories; Tom Stix identified with New Haven, not a degree or employer record",A),
            ("usafime","https://history.state.gov/historicaldocuments/frus1945v08/d47",
             "Position of the United States Army Forces in Egypt","J. E. Jacobs","U.S. Department of State, Foreign Relations of the United States",
             "1945-01-10","Enclosure to document 47, opening paragraph; names the command, not the individual's orders",A),
            ("physicist","https://aries.pppl.gov/FPA/ARC01/fpn01-29.shtml",
             "Fusion Pioneer Tom Stix Dies at 76",None,"Fusion Power Associates / Princeton Plasma Physics Laboratory",
             "2001-04-17","Different 1924-born Army veteran Thomas Howard Stix; his later education is not assigned to the OSS lieutenant",B),
            ("navy-roster","https://assets.cengage.com/gale/psm/9500798C.pdf#page=171",
             "Individuals Assigned to Administrative History Project, June 4, 1945",None,
             "U.S. Navy Naval History Division; scanned copy available via Gale","1945-06-04",
             "Appendix A, printed p. 153; Chief of Naval Operations, Naval Air Transport Service",A),
            ("navy-history","https://www.history.navy.mil/research/library/bibliographies-and-research-guides/research-guides/guide-us-naval-administrative-histories-wwii.html",
             "Guide to United States Naval Administrative Histories of World War II","William C. Heimdahl and Edward J. Marolda",
             "Naval History Division, Department of the Navy","1976",
             "Annotated Guide, pp. 66–67; credits Stockly with history work under the Naval Reserve's Women's Reserve",B),
        ),
    }
    docs.extend(source(prefix+k,url,title,author,publisher,date,loc,quality)
                for k,url,title,author,publisher,date,loc,quality in added[page])
    return docs


def organizations(db,old,page,prefix):
    if page==449:
        orgs=[existing_org(db,prefix+"army-org",ARMY_ID),
              dict(prior_item(old,"organizations","signal-ocs-b918"),key=prefix+"signal-ocs"),
              dict(prior_item(old,"organizations","86th-infantry-b918"),key=prefix+"86th")]
        orgs.append(dict(key=prefix+"50th-signal",canonical_name="50th Signal Battalion",
                         historical_name="50th Signal Battalion",organization_type="army signal battalion",sector="military",
                         country="United States",normalization_notes="QST abbreviates the Army battalion; no later similarly numbered unit is inferred."))
        return orgs
    orgs=[existing_org(db,prefix+k,oid) for k,oid in (
        ("afs-org","393fb75c-520a-5a51-91d6-0df0f0983f58"),("command","2f509b33-cf0b-51a8-a09c-549c9f23cc69"),
        ("yale","918dedde-f9d1-5db1-8304-5c218a06b9b5"),("yale-law","779938ea-1d26-5c1f-81a8-9155c71c0a64"),
        ("coi","0b83aa42-d805-5c8a-bf39-fdf29c36b719"),
    )]
    orgs.append(dict(key=prefix+"nats",canonical_name="Naval Air Transport Service",
                     historical_name="Naval Air Transport Service",organization_type="naval transport command",sector="military",
                     country="United States",normalization_notes="Navy command named in the 1945 Navy history project roster; not a civilian airline."))
    return orgs


def roles(page,r):
    if (page,r) in PINS:
        date=historical_entry_date(PINS[page,r][0])
        return [result("army-org","U.S. Army","Army intake; first posting not established","military_assignment","high",A,
                       "Recorded Army intake; first OSS appointment not stated",OPEN,
                       f"The matched Army card dates intake to {date}.",
                       "The card does not date the end of civilian work, the first posting or an OSS transfer.",
                       ("army","tech"),start=date)]
    if (page,r)==(449,43):
        return [result("50th-signal","50th Sig. Bn.","Corporal, Camp McCoy (likely match)","military_assignment","medium",C,
                       "Reported in the August 1941 QST issue; term dates not given",EARLY,
                       "The 1941 radio journal places a likely John A. Stippick match in the 50th Signal Battalion.",
                       "The 1940 callbook and two QST reports connect the radio and Army records. The unnumbered OSS dossier still needs corroboration; no immediate assignment is claimed.",
                       ("qst41","callbook"),("qst44",),location=("Camp McCoy","Wisconsin","United States"))]
    if (page,r)==(450,4):
        return [
            result("command","Middle East command in Cairo","U.S. Army officer in Cairo","military_assignment","high",C,
                   "OSS acceptance reported in February 1944; Army orders and exact posting dates not located","explicit_immediate",
                   "The OSS history series describes Stix volunteering for OSS after his Army posting in Cairo and being accepted in February 1944.",
                   "The original report establishes OSS lieutenant service and the diplomatic record identifies the theater command. No exact reporting day or first department is asserted.",
                   ("bluebook",),("elia","greece","usafime"),immediate=True,location=("Cairo",None,"Egypt")),
            result("afs-org","American Field Service","Volunteer ambulance driver (ME 1)","volunteer","high",B,
                   "Before Army service; individual AFS dates not established",EARLY,
                   "The AFS driver roster names Tom Stix in unit ME 1, and the OSS history places the volunteer work before his U.S. Army service.",
                   "British Eighth Army support is not the same as enlistment in the British Army or a paid job.",
                   ("afs","bluebook"),("elia",)),
            result("yale","Yale","Undergraduate student","student","medium",C,
                   "Graduation reported in 1938; degree record not inspected",EARLY,
                   "The postwar OSS series reports Stix graduated from Yale in 1938.",
                   "Earlier reported education, not employment; the Yale degree register has not been inspected.",
                   ("bluebook",),("congress",),location=("New Haven","Connecticut","United States")),
            result("yale-law","Yale law","Law student","student","medium",C,
                   "Law school graduation reported in 1941; degree record not inspected",EARLY,
                   "The postwar OSS series reports Yale law graduation in 1941. A contemporary Congressional Record entry places Tom Stix in New Haven that spring.",
                   "New Haven corroborates place and chronology, not the degree itself. No law firm or bar practice is inferred.",
                   ("bluebook",),("congress",),location=("New Haven","Connecticut","United States")),
        ]
    if (page,r)==(450,8):
        return [result("nats","Naval Air Transport Service","Naval Reserve officer, Administrative History Project","military_assignment","medium",A,
                       "Named on a June 4, 1945 roster; posting dates or OSS sequence not established",OPEN,
                       "A June 1945 Navy roster names a likely Louise T. Stockly match under Naval Air Transport Service.",
                       "A second Navy reference credits her historical work. This does not date an OSS transfer or establish that the Navy role came first.",
                       ("navy-roster","navy-history"),location=(None,None,"United States"))]
    return []


def revise(b,old,page,prefix):
    def edit(table,key,**changes):
        b[table].append(dict(prior_item(old,table,key),**changes))

    def cite(*keys,context=()):
        return [dict(source_key=prefix+k) for k in keys]+[
            dict(source_key=prefix+k,support_type="context_only") for k in context]

    for (pg,r),stem in OCCS.items():
        if pg!=page:
            continue
        date=historical_entry_date(PINS[pg,r][0])
        edit("affiliations",f"{stem}-occupation-b918",relationship_type="unknown",end_date=None,
             pre_oss_temporal_basis=OPEN,date_precision=f"Recorded at Army intake on {date}; civilian job dates unstated",
             research_notes=ROWS[pg][r][5])
        edit("claims",f"occupation-{stem}-b918",evidence_excerpt=None,
             temporal_assessment="The day belongs to Army intake, not the end of civilian work, the first posting or an OSS transfer.",
             sources=cite("army","code",context=("tech",)))
    if page==449:
        edit("affiliations","bradford-stimpson-signal-ocs-b918",organization_key=prefix+"signal-ocs",
             role_title="Signal Corps officer candidate (likely match)",
             research_notes="The alumni roster dates a 1944 graduation; it does not link the 1942 Reserve card or date active-duty reporting.")
        edit("claims","signal-ocs-bradford-stimpson-b918",evidence_excerpt=None,
             identity_match_assessment=ROWS[449][34][5],match_notes=ROWS[449][34][5],
             sources=cite("ocs",context=("army","tech")))
        edit("affiliations","walter-stirnus-86th-infantry-b918",organization_key=prefix+"86th",
             research_notes="The wartime 86th Infantry headquarters assignment is documented; neither personnel posting nor transfer order was located.")
        edit("claims","military-assignment-walter-stirnus-b918",evidence_excerpt=None,sources=cite("mountain",context=("army",)))
        return
    edit("affiliations","michael-l-stiver-coi-b919",organization_key=prefix+"coi",
         relationship_type="professional_affiliation",role_title="Correspondent associated with the Coordinator of Information",
         date_precision="Agency active 1941–1942; no personal dates established",immediate_pre_oss=False,last_civilian_pre_service=False,
         research_notes="The finding aid gives agency context, not a title, employment contract, named salary payer or direct OSS transition.")
    edit("claims","coi-michael-l-stiver-b919",evidence_excerpt=None,
         claim_text="Qualified association with the Coordinator of Information",
         evidence_paraphrase="The Grattan papers identify Michael L. Stiver under Coordinator of Information in the correspondent index for folder 6.11.",
         identity_match_assessment=STIVER,match_notes=STIVER,
         temporal_assessment="COI's existence predates OSS, but the letter and an appointment record were not reviewed; no personal work dates or immediate transfer are asserted.",
         sources=cite("grattan",context=("johnson","timeline")))
    edit("claims","identity-tom-stix-b919",evidence_excerpt=None,
         identity_match_assessment=STIX,match_notes=STIX,sources=cite("elia","greece","bluebook",context=("afs","physicist")))


def build(db,archive,started,completed):
    if datetime.fromisoformat(completed)<datetime.fromisoformat(started):
        raise ValueError("Review completion precedes start.")
    verify(db,archive)
    old=[load_old(f) for f in OLD]
    combined={}
    for page,rows in ROWS.items():
        prefix=f"{P}p{page}-"
        docs=documents(old,page,prefix)
        prior_code_date=next((d["access_date"] for d in docs if d["key"]==prefix+"code"),None)
        cases={}
        for r,v in rows.items():
            refs=("army",*REFS.get((page,r),()),*(("code","tech") if (page,r) in OCCS else ()))
            cases[r]=(v[0],BOX,v[2],2,v[3],v[4],None,v[5],f"Box {BOX}: {v[6]}",refs,roles(page,r))
        b=assemble(db,started,completed,docs,organizations(db,old,page,prefix),cases,prefix=prefix,page=page,access_date=DATE,
                   reviewer="Before OSS Box 748: contemporary service, volunteer and institutional evidence")
        if prior_code_date:
            next(d for d in b["sources"] if d["key"]==prefix+"code")["access_date"]=prior_code_date
        for r,u,a in zip(rows,b["person_updates"],b["research_attempts"],strict=True):
            v=rows[r]
            a.update(query_text=f'"{v[0]}": printed p. {page} row {r}; literal and eligible protected Army comparisons; '
                     "wartime role, employers, period publications and named institutions where applicable.",
                     query_variant_type="box748_documentary_review",rejection_reasons=v[5],
                     candidate_sources_rejected=int((page,r) in {(449,33),(449,35),(449,36),(449,38),(449,40),
                         (449,41),(449,42),(449,43),(450,3),(450,4),(450,5),(450,7),(450,9)}))
            u["archival_review_priority"],=db.execute("SELECT archival_review_priority FROM person_entities WHERE person_id=?",
                                                        (u["person_id"],)).fetchone()
            if (page,r) in OCCS:
                a["sources_reviewed"]-=1
        revise(b,old,page,prefix)
        for k,v in b.items():
            if isinstance(v,list):
                combined.setdefault(k,[]).extend(v)
            else:
                combined[k]=v
    combined["bundle_version"]=P+"v1"
    EvidenceBundle.model_validate(combined)
    return combined


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    for field,kind in (("database",Path),("army-zip",Path),("started",str),("completed",str),("output",Path)):
        parser.add_argument("--"+field,type=kind,required=field!="output",default=OUT if field=="output" else None)
    args=parser.parse_args()
    with closing(sqlite3.connect(args.database.resolve().as_uri()+"?mode=ro&immutable=1",uri=True)) as db:
        bundle=build(db,args.army_zip,args.started,args.completed)
    args.output.write_text(json.dumps(bundle,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
