"""Document the Box 657 records on three printed pages; never expose Army fields."""

import argparse
from contextlib import closing
from datetime import datetime
import json
from pathlib import Path
import sqlite3

from oss_research.evidence import EvidenceBundle, _stable_id
from oss_research.sources.army_bulk import ARMY_BULK_SHA256, _verified_scan, historical_entry_date
from oss_research.sources.army_name_leads import NameProbe, scan_name_leads
from scripts.compare_reviewed_army_fields import plan
from scripts.generate_batch1061_bundle import sources as official
from scripts.generate_batch1064_opening_bundle import ROOT, source
from scripts.generate_batch1163_page253_documentary import result
from scripts.generate_batch1166_page256_documentary import assemble
from scripts.generate_batch1270_access_resolutions import index_doc
from scripts.generate_batch1276_box527_recheck import ARCHIVE, C, TEMPORAL, existing_org
from scripts.generate_batch1280_box541_recheck import ARMY_ID
from scripts.generate_batch1388_box652_closeout import A, B, EARLY, ENTRY, OCC, OPEN

DATE, BOX, P = "2026-12-05",657,"b1393-box657-"
OUT=ROOT/f"research/evidence-box657-closeout_batch-1393_{DATE}.json"
LEGACY=ROOT/"research/evidence-page399-roman-roosevelt-review_batch-818_2026-10-15.json"
PREVIOUS=ROOT/"research/evidence-box656-closeout_batch-1392_2026-12-05.json"
REVIEWER="Before OSS: Box 657 documentary review"
U,H,F,PR,ID,X="unresolved","high_confidence","confirmed","probable","needs_identity_review","conflicting_sources"
FOUND,DOCUMENTED="verified_employer_found","documented_prewar_employer_found"
RELLER=(388,22)
ROHE,ROHLFING,ROHR,ROHRBAUGH,ROHRLICH,CHARLENE,ROLAND,ROLKA,ROLL,ROLLINS,JOSEPH,THOMAS,ROLLOW,ROLOFF=(
    (398,i) for i in (27,29,31,32,33,34,35,38,39,42,43,44,45,46))
ROMAN,ROMANO,ROMANOSKI,ROMEO,FEDENCIO,ROMERO,ROMNEY,ROMUALDI=((399,i) for i in (2,3,4,7,8,9,10,11))
CARDS={
    ROHR:("100942","736","ROHR JOHN A",174,"Chauffeurs and drivers (bus, taxi, truck and tractor)"),
    ROHRBAUGH:("071041","316","ROHRBAUGH EMMETT E",172,"Farm hands, general farms"),
    ROLAND:("241141","134","ROLAND JAMES V",171,"Shipping and receiving clerks"),
    ROLKA:("170441","583","ROLKA EDWARD J",175,"Mechanics and repairmen, not elsewhere classified"),
    ROLL:("190243","992","ROLL HENDRIK B",304,"Student category; institution unknown"),
    ROLLINS:("160942","644","ROLLINS LAWRENCE A",173,"Compositors and typesetters"),
    JOSEPH:("191043","002","ROLLO JOSEPH A",170,"Actors and actresses"),
    ROLOFF:("180144","992","ROLOFF ALBERT G",304,"Student category; institution unknown"),
    ROMAN:("040243","949","ROMAN THOMAS",174,"Transportation occupations, not elsewhere classified"),
    ROMANO:("191142","716","ROMANO EDWARD F",174,"Painters, except construction and maintenance"),
    ROMERO:("241042","999","ROMERO JOSE",None,None),
    ROMNEY:("211042","236","ROMNEY KENNETH JR",None,None),
}
OTHER_MATCHES={
    RELLER:("name_conflict","141242","105","ROLLER HERBERT G","enlisted_reserve_corps"),
    ROHE:("name_agrees","160846","363","ROHE KARL R",ENTRY),
    THOMAS:("name_agrees","290646","352","ROLLO THOMAS A",ENTRY),
    ROMEO:("name_conflict","210144","992","BURDETTE HAROLD",ENTRY),
    FEDENCIO:("name_conflict","031245","373","ROMERO FIDENCIO J N N",ENTRY),
}
NO_HIT={ROHLFING,ROLLOW,ROMANOSKI}
PADDED={ROLLOW,ROMANOSKI}
PROBES={
    RELLER:(("RELLER HERBERT G",True,()),("ROLLER HERBERT G",True,(("ROLLER HERBERT G","141242",0),))),
    ROHE:(("ROHE KARL",False,(("ROHE KARL R","160846",0),)),),
    ROHLFING:(("ROHLFING HARRY L",True,(("ROHLFING HARRY L","020843",7),)),),
    (398,36):(("ROLAND JOSEPH M",True,()),),
    (398,41):(("ROLLER JOHN S",True,()),),
    THOMAS:(("ROLLO THOMAS A",True,(("ROLLO THOMAS A","290646",0),)),),
    ROLLOW:(("ROLLOW CECIL B",True,(("ROLLOW CECIL B","081242",None),)),),
    ROMANOSKI:(("ROMANOSKI EDWIN P",True,(("ROMANOSKI EDWIN P","081042",None),)),),
    ROMEO:(("ROMEO SAM V",True,(("ROMEO SAM V","200743",1),)),),
    FEDENCIO:(("ROMERO FEDENCIO J",False,()),("ROMERO FIDENCIO J",False,(("ROMERO FIDENCIO J N N","031245",0),))),
}
ROMNEY_MATCH=("The exact nonshared Army record agrees on name and suffix and dates October 1942 induction. "
              "The January 1943 Broadcasting notice gives the same name, radio news editorship and wartime induction. "
              "A 1946 firsthand account independently names Kenneth Romney Jr., his radio return and later OSS service.")
ROMNEY_FOLLOW=("Obtain WMAL appointment or payroll dates and transfer orders after Fort Stevens. "
               "The 1943 notice does not identify his last Army unit before OSS.")
ROMUALDI_MATCH=("Cornell's Kheel Center chronology and the named 1944 NARA Entry 210 records identify Romualdi "
                "and distinguish his earlier ILGWU employment from the federal Inter-American Affairs assignment. "
                "The replacement collection pointer and accessible guide are not evidence of a reviewed personnel jacket.")
# Printed grade, initial database disposition, research attempt count, assessed
# identity and disposition, source-based outcome, next action, extra sources.
ROWS={
    RELLER:("Herbert G Reller","CPL",X,3,"conflicting",X,"The printed surname is unmistakably Reller, despite this filing’s Box 657 placement out of sequence. The exact nonshared field is an Army Reserve entry for Roller, Herbert G.; there is no literal Reller Army card. The similar surname is not a documented alias.","Check the jacket and original Reserve card side by side before associating any training or clerk category.",()),
    ROHE:("Karl Rohe","T SGT",ARCHIVE,2,F,ARCHIVE,"The only Army name candidate with the exact field is Karl R. Rohe’s August 1946 card. It confirms a compatible name and field, not a wartime enlistment or pre-OSS occupation.","Find his earlier entry or re-enlistment history in the 1942–1945 orders.",()),
    ROHLFING:("Harry L Rohlfing","",ARCHIVE,2,U,ID,"The exact printed field misses. The one initialized-name Army card differs in seven digits and gives no corroborating earlier employer.","Confirm the original field and full signed name before linking an Army card.",()),
    (398,30):("Gladys F Rohloff","CAF-2",ARCHIVE,2,U,ARCHIVE,"The initialized name and civilian grade do not connect directory namesakes to a dated OSS hiring record; no defensible workplace emerged.","Request signed appointment and earlier employment statement.",()),
    ROHR:("John A Rohr","T-5",ARCHIVE,2,F,TEMPORAL,"The exact nonshared Army card records September 1942 entry and a broad driver category. No employer, vehicle type, or before-OSS transfer date is given.","Find the dated civilian workplace, first posting and OSS transfer.",()),
    ROHRBAUGH:("Emmett E Rohrbaugh","PFC",ARCHIVE,2,F,OCC,"The October 1941 matching Army record predates formal OSS and specifies a general farmhand category without a named farm.","Locate a contemporary farm or employer record and first military posting.",()),
    ROHRLICH:("George F Rohrlich","WAE",DOCUMENTED,2,H,DOCUMENTED,"The contemporary notice reports a Sweet Briar appointment and says he was formerly of Brookings, not whether that relationship was payroll employment. His authored 1944 article corroborates Sweet Briar. The German Historical Institute points to a separate archival collection that may date the transition.","Consult the George F. Rohrlich papers at UAlbany and Box 657 for Brookings appointment, exact employer and WAE start.",("apsr","qje","ghi")),
    CHARLENE:("Charlene Roland","",ARCHIVE,2,U,ARCHIVE,"The printed P-3 text is visually in the middle-initial column, is preserved in raw row text, and is already normalized as P-3. It is not a personal initial or an employer. No dated work record distinguishes the person.","Seek signed full name and the P-3 appointment; do not overwrite the verbatim column snapshot.",()),
    ROLAND:("James V Roland","CPL",ARCHIVE,2,F,OCC,"The matching November 1941 Army card records the shipping and receiving clerk category, not a named firm or exact work dates.","Find dated civilian payroll or trade directory and the first Army unit.",()),
    (398,36):("Joseph M Roland","ENS",ARCHIVE,2,U,ARCHIVE,"No exact-name Army card or independently identified Navy appointment was inspected. The Army enlisted corpus cannot exclude naval service.","Use an ensign commissioning record or naval muster list with matching original identifiers.",()),
    (398,37):("Mary O Rolater","CAF-2",ARCHIVE,2,U,ARCHIVE,"Similar names in historical searches do not supply a signed OSS link or establish earlier civilian employment.","Request appointment and work history and check variants without equating them.",()),
    ROLKA:("Edward J Rolka","CPL",ARCHIVE,2,F,OCC,"The April 1941 matching Army record gives the general mechanics and repairmen category. No industry, employer or particular duties are established.","Find the named workshop, trade records and first posting.",()),
    ROLL:("Hendrik B Roll","CPL",ARCHIVE,2,F,TEMPORAL,"The matching February 1943 Army record codes Students. It identifies neither the institution nor degree or prior payroll. The interval to OSS is undated.","Seek dated enrollment and transfer papers; keep school attendance distinct from employment.",()),
    (398,40):("Loma E Roll","CAF-3",ARCHIVE,2,U,ARCHIVE,"No independent source ties the initialized civilian name and CAF-3 grade to a specific wartime organization or prior job.","Find signed appointment and previous workplace.",()),
    (398,41):("John S Roller","LT COL",ARCHIVE,2,U,ARCHIVE,"No exact initialized-name card was found in the Army enlistment file. That does not exclude a commissioned career. The Herbert G. Roller card does not identify this lieutenant colonel.","Identify service branch and commission history first.",()),
    ROLLINS:("Lawrence A Rollins","T SGT",ARCHIVE,2,F,TEMPORAL,"The September 1942 exact-field Army card codes compositors and typesetters, not a named press, position or employer.","Find an identified print shop or press, first posting and OSS dates.",()),
    JOSEPH:("Joseph A Rollo","CPL",ARCHIVE,2,F,TEMPORAL,"The matched October 1943 card contains the actors and actresses code. It does not identify an employer, production or entertainment venue.","Check dated theatre and personnel sources for employers and wartime sequence.",()),
    THOMAS:("Thomas A Rollo","M SGT",ARCHIVE,2,F,ARCHIVE,"The sole exact-name Army card agrees on the protected field but dates June 1946. It cannot be substituted for pre-OSS entry or work.","Seek earlier military or civilian chronology, including any re-enlistment record.",()),
    ROLLOW:("Cecil B Rollow","1ST LT",ARCHIVE,2,PR,ID,"One exact-name December 1942 Army card is a candidate; the comparison-only leading-zero search misses the index field. The candidate’s enlistment does not identify the officer filing.","Check signed commissioning service records and keep occupation unassigned until corroborated.",()),
    ROLOFF:("Albert G Roloff","T-5",ARCHIVE,4,F,TEMPORAL,"The exact January 1944 card gives the student category, but school, attendance dates and timing relative to OSS are not stated.","Seek enrollment or school records and signed transfer date.",()),
    (399,1):("Howard E Roman","P-4",ARCHIVE,2,U,ARCHIVE,"No inspected civil source independently connects the P-4 filing to an earlier workplace. Same-name military records are not assigned.","Request signed appointment and dated employer evidence.",()),
    ROMAN:("Thomas Roman","SGT",ARCHIVE,2,F,TEMPORAL,"The matching February 1943 card gives a general transportation category. There is no defensible inference of a particular carrier, industry, or post.","Verify the named employer and exact assignment from personnel papers.",()),
    ROMANO:("Edward F Romano","PFC",ARCHIVE,3,F,TEMPORAL,"The exact November 1942 card gives painters excluding construction and maintenance. It does not establish fine art, a company, or exact role.","Find the named employer and actual chronological transition to OSS.",()),
    ROMANOSKI:("Edwin P Romanoski","2D LT",ARCHIVE,2,PR,ID,"An exact-name October 1942 entrant is plausible but the padded check returned no exact index-field result. No commission links the two records.","Check commissioned officer orders and retain the Army namesake’s work unassigned.",()),
    (399,5):("Mildred M Romans","CAF-4",ARCHIVE,2,U,ARCHIVE,"No independently linked appointment or dated prior employer was found for this initialized name and civilian grade.","Compare hiring and earlier work records in the signed jacket.",()),
    (399,6):("Ada P Rome","CAF-5",ARCHIVE,2,U,ARCHIVE,"No documentary link from the indexed civilian grade to a uniquely identified wartime career. Search hits with similar names do not establish an employer.","Locate signed full name, wartime appointment and earlier work history.",()),
    ROMEO:("Sam V Romeo","CPl",X,2,"conflicting",X,"The exact printed field retrieves Harold Burdette. A separate July 1943 Army card for Sam V. Romeo differs by one digit, but no independently corroborated original field or signed OSS link resolves the conflict.","Read original orders and compare the two Army candidates; do not assign the same-name card’s student category.",()),
    FEDENCIO:("Fedencio J Romero","PVT",ARCHIVE,2,H,ARCHIVE,"The exact field and middle initial still support the already documented Fidencio spelling lead. The Army card is dated December 1945, after OSS dissolved, and does not document a pre-OSS job or posting.","Check the wartime jacket and preexisting service; preserve the printed Fedencio form.",()),
    ROMERO:("Jose Romero","PVT",ARCHIVE,2,F,TEMPORAL,"The exact nonshared October 1942 Army card supports the identity. Its occupation field does not yield a specific civilian role or employer.","Confirm first assignment, employer, and dates from independent contemporaneous evidence.",()),
    ROMNEY:("Kenneth Romney Jr.","T SGT",OCC,2,F,FOUND,ROMNEY_MATCH,ROMNEY_FOLLOW,("broadcast","robert","fort")),
    ROMUALDI:("Serafino Romualdi","",FOUND,2,H,FOUND,ROMUALDI_MATCH,"Request deposit 5459 access through Cornell and the Box 657 jacket for the exact ILGWU payroll and OSS transfer dates.",("cornell","cornell-collection","entry210")),
}


def verify(db,army_zip):
    printed=db.execute("""SELECT source_page,source_row_number,display_name,coalesce(rank_raw,''),
                           coalesce(notes_raw,''),archive_location FROM source_records
                           WHERE box_number=? ORDER BY 1,2""",(BOX,)).fetchall()
    assert printed==[(p,r,*d[:2],"","230/86/39/05") for (p,r),d in ROWS.items()]
    assert db.execute("""SELECT rank_raw,rank_normalized,instr(raw_row_text,'P-3')>0
                         FROM source_records WHERE source_page=398 AND source_row_number=34""").fetchone()==(None,"P-3",1)
    keys,scoped={},{}
    for first,last in ((388,388),(398,399)):
        index,recs=plan(db,first,last,True)
        for field,rows in index.items():
            keys.setdefault(field,[]).extend(rows)
        scoped.update({k:v for k,v in recs.items() if (v["page"],v["row"]) in ROWS})
    assert {(r["page"],r["row"]) for r in scoped.values()}==set(CARDS)|set(OTHER_MATCHES)|NO_HIT
    assert {(r["page"],r["row"]) for r in scoped.values() if r["comparison_basis"]=="seven_digit_zero_padded_lead"}==PADDED
    assert not any(r["shared_identifier"] for r in scoped.values())
    found={}
    for c in _verified_scan(army_zip,keys,ARMY_BULK_SHA256)[0]:
        meta=scoped.get((c.source_record_id,c.person_id))
        if meta:
            key=meta["page"],meta["row"]
            assert key not in found
            found[key]=c.alignment,c.entry_date_code,c.occupation_code,c.army_name,c.card_layout
    assert found==OTHER_MATCHES|{k:("name_agrees",*d[:3],ENTRY) for k,d in CARDS.items()}
    probes,expected={},{}
    for (page,row),variants in PROBES.items():
        (field,)=db.execute("""SELECT coalesce(serial_number_normalized,'') FROM source_records
                               WHERE source_page=? AND source_row_number=?""",(page,row)).fetchone()
        for i,(name,exact,observation) in enumerate(variants):
            key=f"{page}/{row}/{i}"
            probes[key]=NameProbe(tuple(name.split()),field,exact)
            expected[key]=observation
    matches=scan_name_leads(army_zip,probes)
    assert {k:tuple((c.name,c.entry_code,c.digit_differences) for c in v) for k,v in matches.items()}==expected


def documents():
    idx,army,tech,code=official()
    docs=[
        dict(index_doc(idx,P,388,22,BOX),key=P+"index388",locator="Printed p. 388, row 22; out-of-sequence Box 657 filing"),
        dict(index_doc(idx,P,398,27,BOX),key=P+"index398",locator="Printed p. 398, rows 27 and 29–46; Box 657"),
        dict(index_doc(idx,P,399,1,BOX),key=P+"index399",locator="Printed p. 399, rows 1–11; Box 657"),
        dict(army,key=P+"army",locator="Reviewed exact fields and bounded name comparisons; protected fields withheld"),
        dict(tech,key=P+"tech",locator="Physical images 45–46; Army entry records and civilian occupation column"),
    ]
    docs.extend(dict(code,key=P+f"code{i}",stable_url=code["stable_url"]+f"#page={i}",
                     locator=f"Physical image {i}; visually checked civilian occupation groups") for i in (170,171,172,173,174,175,304))
    for key,url,title,author,repo,date,locator,grade in (
        ("broadcast","https://www.worldradiohistory.com/Archive-All-BC/Broadcasting-Magazine/BC-1943/1943-01-04-BC.pdf#page=32","Behind the Mike",None,"Broadcasting and Broadcast Advertising; World Radio History","1943-01-04","Printed p. 32; Kenneth Romney’s WMAL news editorship, Army induction and Fort Stevens posting",C),
        ("robert","https://newspapers.swco.ttu.edu/bitstreams/7117c5b6-4cc8-4a7c-83ca-e7aa0761ee55/download#page=4","Washington Digest", "H. R. Baukhage","The Robert Lee Observer; Texas Tech University Libraries","1946-09-06","Printed p. 4; named colleague Kenneth Romney Jr., resumed radio duties and later OSS service",C),
        ("fort","https://stateparks.oregon.gov/index.cfm?do=park.profile&parkId=129","Fort Stevens State Park",None,"Oregon Parks and Recreation Department",None,"History of the former Army post; contextual only, not an individual assignment record",A),
        ("apsr","https://www.cambridge.org/core/services/aop-cambridge-core/content/view/BF89B798DFEA80DC4E2DB04F4E2EC9E9/S0003055400046189a.pdf/personal_and_miscellaneous.pdf#page=6","Personal and Miscellaneous","Frederic A. Ogg","American Political Science Review","1942-08","Printed p. 722; Sweet Briar appointment and earlier Brookings association",C),
        ("qje","https://academic.oup.com/qje/article-abstract/58/3/482/1896917","Equalization Schemes in German Unemployment Compensation","George F. Rohrlich","Quarterly Journal of Economics","1944-05","Vol. 58, issue 3, pp. 482–497; author’s institutional affiliation",C),
        ("ghi","https://www.ghi-dc.org/fileadmin/publications/Ref-Guides/rg24.pdf#page=122","German Jews in the United States: A Guide to Archival Collections",None,"German Historical Institute",None,"Printed p. 111, UAlbany’s George F. Rohrlich Papers, 1939–1997; collection pointer only",B),
        ("cornell","https://ilgwu.ilr.cornell.edu/collectionGuides/internationalAffairs.html","ILGWU Collection Guides: International Affairs",None,"Kheel Center, Cornell University Library",None,"Collection 5459, Serafino Romualdi chronology; Newspaper, ILGWU, Free Italy, and federal Labor Division",B),
        ("cornell-collection","https://guides.library.cornell.edu/latinxlabor/Romualdi","Kheel LatinX Labor Collections Guide: Serafino Romualdi",None,"Kheel Center, Cornell University Library",None,"Collection 5459; links to the replacement archival catalog URL /repositories/4/resources/10075",B),
        ("entry210","https://www.archives.gov/iwg/declassified-records/rg-226-oss/entry-210.pdf","Records of the Office of Strategic Services: Entry 210","National Archives and Records Administration","National Archives and Records Administration",None,"RG 226, Entry 210, Boxes 297 and 339, WN#12189 and WN#12869",A),
    ):
        docs.append(source(P+key,url,title,author,repo,date,locator,grade))
    return docs


def roles(where):
    if where==ROMNEY:
        return [
            result("wmal","WMAL, Washington","News editor","employment","high",C,
                   "By October 1942 Army entry; start and payroll end not given","strongly_date_bounded",
                   "A January 1943 broadcasting trade notice identifies Romney as WMAL’s news editor and reports his Army induction.",
                   "The exact Army record dates induction in October 1942. The sources establish the last documented civilian employer before service, not a direct WMAL-to-OSS move.",
                   ("broadcast","army"),("robert",),field="named",last=True,
                   location=("Washington","District of Columbia","United States")),
            result("fort","Fort Stevens, Ore.","Army posting (unit unknown)","military_assignment","high",C,
                   "At Fort Stevens by the January 4, 1943 notice",EARLY,
                   "The trade notice places Romney at Fort Stevens, Oregon, after induction and before later OSS duty.",
                   "The newspaper recollection puts OSS in the latter part of his service. Neither gives a last posting before OSS, exact Fort Stevens dates, or an Army unit at the fort.",
                   ("broadcast","robert"),("fort",),location=(None,"Oregon","United States")),
        ]
    if where not in CARDS:
        return []
    entry,occupation,_,page,label=CARDS[where]
    date=historical_entry_date(entry)
    grade,basis=("high",EARLY) if where in (ROHRBAUGH,ROLAND,ROLKA) else ("medium",OPEN)
    roles_=[result("army","U.S. Army","Army entry (unit unknown)","military_assignment",grade,A,
                  "Army intake date",basis,f"The exact Army record dates entry to {date}.",
                  "Army entry is not proof of a named initial posting or transfer into OSS.",("army","tech"),start=date)]
    if label:
        roles_.append(result(None,None,label,"student" if occupation=="992" else "unknown",grade,A,
                      "Civilian category at Army intake",basis,
                      f"The matching Army card records the civilian category {occupation}: {label}.",
                      "The field identifies a category, not a dated independent work record, employer, school, or exact role.",
                      ("army",f"code{page}")))
    return roles_


def refresh_romualdi(db,b,old):
    """Add inspectable context without removing either archived citation or claims."""
    supporting={"romualdi-il-mundo-claim-b818","romualdi-ilgwu-claim-b818",
                "romualdi-free-italy-claim-b818","romualdi-ociaa-claim-b818"}
    set_of_claims=[c for c in old["claims"] if c["key"] in supporting]
    for i,claim in enumerate(set_of_claims):
        key=claim["affiliation_key"]
        # Reuse the exact affiliation and organization currently in SQLite,
        # including any later independent normalization decisions.
        stmt=db.execute("SELECT * FROM affiliations WHERE affiliation_id=?",(_stable_id("affiliation",key),))
        current=dict(zip((col[0] for col in stmt.description),stmt.fetchone(),strict=True))
        org=existing_org(db,P+f"romualdi-org-{i}",current.pop("organization_id"))
        b["organizations"].append(org)
        for col in ("affiliation_id","created_at","updated_at"):
            current.pop(col)
        b["affiliations"].append(dict(current,key=key,organization_key=org["key"]))
        b["claims"].append(dict(claim,sources=[*claim["sources"],dict(source_key=P+"cornell",
                           locator_override="Collection 5459, chronological biographical note")]))


def build(db,army_zip,started,completed):
    assert datetime.fromisoformat(started)<=datetime.fromisoformat(completed)
    verify(db,army_zip)
    old=json.loads(LEGACY.read_text(encoding="utf-8"))
    docs=documents()
    relevant={d["source_key"] for c in old["claims"] if c["key"] in {
        "romualdi-il-mundo-claim-b818","romualdi-ilgwu-claim-b818","romualdi-free-italy-claim-b818",
        "romualdi-ociaa-claim-b818"} for d in c["sources"]}
    earlier=[s for s in old["sources"] if s["key"] in relevant]
    orgs=[existing_org(db,P+"army",ARMY_ID),
          dict(key=P+"wmal",canonical_name="WMAL (Washington, D.C.)",historical_name="WMAL",
               organization_type="radio station",sector="journalism_and_media",city="Washington",
               state_or_region="District of Columbia",country="United States",
               normalization_notes="The 1943 notice names the station, not a parent network or legal payroll entity."),
          dict(key=P+"fort",canonical_name="Fort Stevens (Oregon)",historical_name="Fort Stevens",
               organization_type="Army post",sector="military",state_or_region="Oregon",country="United States",
               normalization_notes="Historic U.S. Army post in Oregon; not the D.C. fort or the later state park as employer.")]
    b=None
    for page in (388,398,399):
        cases={}
        for where,(name,_,before,n,identity,status,assessment,follow,refs) in ROWS.items():
            if page!=where[0]:
                continue
            variants=(["Fedencio J. Romero","Fidencio J. Romero"] if where==FEDENCIO else
                      ["Kenneth Romney, Jr.","Kenneth Romney Jr"] if where==ROMNEY else None)
            keys=(*refs,"army") if where in CARDS or where in OTHER_MATCHES or where in PROBES else refs
            cases[where[1]]=(name,BOX,before,n,identity,status,variants,assessment,f"Box 657: {follow}",keys,roles(where))
        page_batch=assemble(db,started,completed,docs,orgs,cases,prefix=P,reviewer=REVIEWER,page=page,access_date=DATE)
        for attempt in page_batch["research_attempts"]:
            row=int(attempt["key"].rsplit("-",1)[1])
            attempt.update(key=f"{P}attempt-{page}-{row}",query_variant_type="box657_documentary_review",
                          query_text=f"{cases[row][0]}: printed row, exact name and variants, relevant earlier role; "
                          + ("; ".join(cases[row][9]) or "wartime archival and institutional sources and prior candidate review"),
                          rejection_reasons=cases[row][7],candidate_sources_rejected=int((page,row) in {
                             RELLER,ROHE,ROHLFING,(398,30),CHARLENE,(398,36),(398,37),(398,40),(398,41),
                             THOMAS,ROLLOW,(399,1),ROMANOSKI,(399,5),(399,6),ROMEO,FEDENCIO}))
        for claim in page_batch["claims"]:
            for lib in claim["sources"]:
                if lib["source_key"]==P+"index":
                    lib["source_key"]=P+f"index{page}"
        if b is None:
            b=page_batch
        else:
            for k in ("affiliations","claims","person_updates","research_attempts"):
                b[k].extend(page_batch[k])
    b["sources"].extend(earlier)  # preserve original access dates and locators
    # Both batches were inspected Dec. 5 in New York. Repair only the
    # preceding bundle's known copied template date, using stable source IDs.
    prior=json.loads(PREVIOUS.read_text(encoding="utf-8"))
    b["sources"].extend(dict(d,access_date=DATE) for d in prior["sources"] if d["key"].startswith("b1392-box656-"))
    refresh_romualdi(db,b,old)
    attempts={tuple(map(int,a["key"].rsplit("-",2)[1:])):a["person_id"] for a in b["research_attempts"]}
    for key in (RELLER,ROLLOW,ROMANOSKI,ROMEO):
        page,row=key
        match,next_step=ROWS[key][6:8]
        b["claims"].append(dict(key=f"{P}candidate-{page}-{row}",person_id=attempts[key],
            claim_type="identity",claim_text=match,evidence_paraphrase=match,
            identity_match_assessment="Unconfirmed alternate Army identity, not usable as an affiliation.",
            temporal_assessment="Army card date is a candidate observation, not an identified prior role.",
            match_notes=next_step,source_quality=A,claim_confidence="low",
            publication_status="withheld_low_confidence",
            sources=[dict(source_key=P+f"index{page}",locator_override=f"Printed p. {page}, row {row}"),
                     dict(source_key=P+"army")]))
    romney=next(c for c in old["claims"] if c["key"]=="occupation-kenneth-romney-radio-b818")
    b["claims"].append(dict(romney,claim_text="Kenneth Romney Jr. was a radio news editor before military service.",
        evidence_excerpt=None,evidence_paraphrase="The 1943 trade notice documents news work at WMAL before Army induction; a 1946 colleague reported that Romney returned to broadcasting after his service.",
        identity_match_assessment=ROMNEY_MATCH,temporal_assessment="WMAL precedes Army entry. The 1946 report is evidence of a return to radio, not proof of the same postwar and prewar employer.",
        match_notes="The 1943 trade notice independently names WMAL. No parent network or postwar employer is read back into the earlier appointment.",
        sources=[dict(source_key=P+"broadcast"),dict(source_key=P+"robert")]))
    return b


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--database",type=Path,required=True)
    parser.add_argument("--army-zip",type=Path,required=True)
    parser.add_argument("--started",required=True)
    parser.add_argument("--completed",required=True)
    args=parser.parse_args()
    with closing(sqlite3.connect(args.database.resolve().as_uri()+"?mode=ro&immutable=1",uri=True)) as db:
        bundle=build(db,args.army_zip,args.started,args.completed)
    EvidenceBundle.model_validate(bundle)
    OUT.write_text(json.dumps(bundle,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
