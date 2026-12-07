"""Record a reversible Box 744 source review without attributing namesakes."""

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
from scripts.generate_batch1276_box527_recheck import ARCHIVE, existing_org
from scripts.generate_batch1280_box541_recheck import ARMY_ID
from scripts.generate_batch1388_box652_closeout import ENTRY, OPEN, RES
from scripts.generate_batch1433_box697_closeout import H, ID, OCC, U, load_old
from scripts.generate_batch1464_box728_closeout import prior_item

BOX, PAGE, DATE, P = 744, 447, "2026-12-07", "b1480-box744-"
OUT = ROOT / f"research/evidence-box744-closeout_batch-1480_{DATE}.json"
OLD = "evidence-page447-stenzel-to-stern-review_batch-914_2026-10-25.json"
AMB, CON = "ambiguous", "conflicting"
CONFLICT = "conflicting_sources"
STENZEL = ("The index prints two Joachim A. Stenzel rows with different protected fields; only row 23 gives lieutenant. "
           "The separate October 6, 1945 Nuremberg document names Joachim Stenzel as a private and interpreter, "
           "after OSS dissolution. It confirms neither filing nor a pre-OSS assignment; neither Army comparison matched.")
STEPANIAK = ("The Smithsonian artist and the one initialized Army name candidate agree in name and birth year, but "
             "the padded field comparison with the OSS filing missed. The artwork's subject and later National Park "
             "Service transfer do not prove CCC employment, nor is the Army card assigned to this profile.")
BARRY = ("The exact Army card has the spelling Barry Stern, but its field is shared with the separately indexed Barry "
         "Steen in Box 741. Neither the March 1942 intake nor the civilian work category is attached to either person.")

# Name, previous identity/status, new identity/status, findings, next archival question.
ROWS = {
    23: ("Joachim A Stenzel",AMB,ARCHIVE,AMB,ID,STENZEL,
         "Compare both signed files, commissioning records, and any contemporary interpreter posting; preserve the two filings."),
    24: ("Joachim A Stenzel",AMB,ID,AMB,ID,STENZEL,
         "Read the signed identity, original field, and an independently dated posting; do not inherit the lieutenant rank."),
    25: ("Joseph J Stepaniak",U,ARCHIVE,U,ID,STEPANIAK,
         "Compare the signed OSS and Army names and full birth records; seek a dated artist's contract or CCC personnel record if the identity is established."),
    26: ("Chica M Stephens",U,ARCHIVE,U,ARCHIVE,
         "The distinctive indexed name remains uncorroborated. Variant and wartime institutional searches produced no signed appointment or dated work record.",
         "Verify the signed spelling and full middle name before attaching a workplace."),
    27: ("Edward J Stephens",U,ARCHIVE,U,ID,
         "Two literal Army candidates have different birth-year and entry data; no two independent identifiers connect either to the unnumbered filing.",
         "Establish the full middle name and a dated branch, employer, or period geography in the original file."),
    28: ("John Stephens",U,ARCHIVE,U,ID,
         "The padded comparison missed and eleven literal Army candidates remain. The missing middle name and corroborating identifiers prevent attribution.",
         "Read the signed full name and original field; corroborate the specific assignment or workplace with a second dated source."),
    29: ("Lillian S Stephens",U,ARCHIVE,U,ARCHIVE,
         "The initialized name does not link a period directory or institutional appointment to this filing.",
         "Find signed middle name, wartime appointment and civilian career evidence."),
    30: ("Raymond R Stephens",H,OCC,H,OCC,
         "The exact nonshared field distinguishes a March 1943 Army card from four other literal names. Its barber, beauty and manicure occupational category names no shop or employer.",
         "Check signed work history and a period occupational directory for a workplace; find the dated OSS order."),
    31: ("Robert G Stephens",U,ARCHIVE,U,ID,
         "Three initialized Army candidates do not match the birth year and entry chronology of the documented Georgia law graduate. His university and Nuremberg records establish his own history, not a link to this OSS filing.",
         "Find the signed full middle name, service chronology and independent corroboration before assigning any candidate's history."),
    32: ("William R Stephens",U,ARCHIVE,U,ID,
         "Sixteen initialized Army candidates remain. Neither the index nor the reviewed wartime results distinguish one with the two necessary independent markers.",
         "Obtain signed full name, branch and dated period geography or workplace to narrow the candidate set."),
    33: ("Bernice T Stephenson",U,ARCHIVE,U,ARCHIVE,
         "No initialized Army or wartime institutional record supplies an independent match. Similar given names and later records do not establish pre-OSS work.",
         "Verify the signed full name and seek an original dated prior employment statement."),
    34: ("Eleanor F Stephenson",U,ARCHIVE,U,ARCHIVE,
         "Exact-name and period-source searches produced no corroborated work or wartime appointment. Civil directory variants are not assigned by surname alone.",
         "Read the signed full name and identify an independently documented early employer or institution."),
    35: ("John H Stephenson",H,OCC,H,OCC,
         "The nonshared Army field identifies the May 1943 card under John H. Stephenson Jr. The suffix does not change the printed spelling. The broad bakery-production category names no bakery.",
         "Seek signed work references and any dated pre-OSS posting; retain Jr. as an Army-record variant."),
    36: ("Otis V Stephenson",U,ARCHIVE,U,ARCHIVE,
         "The initialized Army search missed and similar names in local material do not independently match this filing or establish the wartime sequence.",
         "Check the signed name and a dated personnel or employer record before adopting a namesake."),
    37: ("William S Stephenson",U,ARCHIVE,U,ID,
         "The initialized U.S. Army candidate has a substantially later birth year than the well-documented British liaison. No two independent identifiers connect either career with this index filing.",
         "Read the full signed name and first wartime appointment; do not import the liaison's biography without a filing-specific link."),
    38: ("Harry J Steppenbacke",U,ARCHIVE,U,ARCHIVE,
         "The spelling is visible in the index. The literal comparison missed; alternate Steppenbacher and Steppenbacker results establish neither the identity nor a dated employer.",
         "Verify the written surname on the original file and locate a signed occupation or assignment record."),
    39: ("Henry S Sterling",U,ARCHIVE,U,ARCHIVE,
         "The literal Army lookup missed; other period Henry Sterling results do not corroborate the middle name, role or original appointment.",
         "Compare the signed full name, branch and prior dated work history."),
    40: ("Aaron R Stern",H,OCC,H,OCC,
         "Exact nonshared field and initialized name identify the August 1942 Enlisted Reserve Corps card. Manufacturing foreman is a category, not a firm; the Reserve date does not date active reporting.",
         "Find a signed active-duty order and named civilian work record."),
    41: ("Alfred Stern",H,OCC,H,OCC,
         "The exact nonshared field distinguishes the May 1943 Army candidate among six literal names. The broad driver category names no employer. A prominent older same-name biography is not attributed.",
         "Verify a named employer from a dated work history and find the initial service assignment."),
    42: ("Barry Stern",CON,CONFLICT,CON,CONFLICT,BARRY,
         "Compare the signed Stern and Steen originals before assigning the single Army card or any workplace."),
}

PINS = {
    30:("090343","232","name_agrees",ENTRY),
    35:("130543","402","name_agrees",ENTRY),
    40:("270842","592","name_agrees",RES),
    41:("120543","736","name_agrees",ENTRY),
    42:("210342","108","name_agrees",ENTRY),  # shared: not usable evidence of either person's history
}
PADDED = {23,25,28}
MISSES = PADDED|{24}
LITERAL = {25:1,27:2,28:11,30:5,31:3,32:16,35:3,37:1,40:1,41:6,42:1}
ALT = {
    "stenzel":(("STENZEL","JOACHIM"),False,0),
    "stephens":(("STEPHENS","ROBERT","G"),False,3),
    "stepaniak":(("STEPANIAK","JOSEPH","J"),False,1),
    "junior":(("STEPHENSON","JOHN","H","JR"),True,2),
    "steen":(("STEEN","BARRY"),False,0),
}
RANKS = {23:"LT",40:"SGT"}
OCCUPATIONS = {30:"raymond-r-stephens",35:"john-h-stephenson",40:"aaron-r-stern",41:"alfred-stern"}
REFS = {
    23:("imtn", "dissolution"),24:("imtn","dissolution"),25:("painting","artist","code"),
    30:("code","tech"),31:("uga","oral"),35:("code","tech"),37:("intrepid",),
    40:("code","tech"),41:("code","tech","lostlift"),42:("steen-index",),
}


def verify(db, archive):
    rows=db.execute("""SELECT s.source_row_number,p.display_name,coalesce(s.rank_raw,''),
        coalesce(s.notes_raw,''),s.archive_location,s.source_record_id,p.person_id,p.identity_status,
        s.last_name,s.first_name,s.middle_name_or_initial,s.suffix,coalesce(s.serial_number_normalized,'')
        FROM source_records s JOIN person_source_links l USING(source_record_id)
        JOIN person_entities p USING(person_id) WHERE s.box_number=? AND s.source_page=? ORDER BY 1""",
        (BOX,PAGE)).fetchall()
    assert [x[:5] for x in rows]==[(r,v[0],RANKS.get(r,""),"","230/86/41/04") for r,v in ROWS.items()]
    assert len({x[6] for x in rows})==len(rows)==20
    assert all(x[7]==ROWS[x[0]][1] for x in rows)
    assert db.execute("SELECT count(*) FROM source_records WHERE box_number=?",(BOX,)).fetchone()==(20,)
    shared=db.execute("""SELECT s.source_page,s.source_row_number,s.display_name
        FROM source_records s JOIN source_records b USING(serial_number_normalized)
        WHERE b.source_page=447 AND b.source_row_number=42 ORDER BY 1,2""").fetchall()
    assert shared==[(446,5,"Barry Steen"),(447,42,"Barry Stern")]
    plans,diag=plan(db,PAGE,PAGE,True)
    keys={x[5:7]:x[0] for x in rows if x[5:7] in diag}
    assert set(keys.values())==PINS.keys()|MISSES
    assert {r for k,r in keys.items() if diag[k]["shared_identifier"]}=={42}
    assert {r for k,r in keys.items() if diag[k]["comparison_basis"]=="seven_digit_zero_padded_lead"}==PADDED
    selected={n:[x for x in group if (x.source_record_id,x.person_id) in keys] for n,group in plans.items()}
    observed={}
    for card in _verified_scan(archive,{k:v for k,v in selected.items() if v},ARMY_BULK_SHA256)[0]:
        r=keys[card.source_record_id,card.person_id]
        assert r not in observed
        observed[r]=(card.entry_date_code,card.occupation_code,card.alignment,card.card_layout)
        if r==35:
            assert card.army_name=="STEPHENSON JOHN H JR"
    assert observed==PINS
    leads=scan_name_leads_bounded(archive,{str(x[0]):NameProbe(tuple(_tokens(" ".join(filter(None,x[8:12])))),x[12],True)
                                          for x in rows})
    assert not any(v.saturated for v in leads.values())
    assert {int(k):len(v.leads) for k,v in leads.items() if v.leads}==LITERAL
    assert leads["25"].leads[0].birth_year_code=="12"
    assert [v.birth_year_code for v in leads["31"].leads]==["28","22","18"]
    assert leads["37"].leads[0].birth_year_code=="17"
    alt=scan_name_leads_bounded(archive,{k:NameProbe(t,"",exact) for k,(t,exact,_) in ALT.items()})
    assert all(not v.saturated and len(v.leads)==ALT[k][2] for k,v in alt.items())


def documents(old):
    index,army,tech,_=official()
    docs=[
        dict(index_doc(index,P,PAGE,23,BOX),locator="Printed p. 447, rows 23–42; protected fields withheld"),
        dict(index_doc(index,P,446,5,741),key=P+"steen-index",locator="Printed p. 446 row 5, separate Barry Steen filing"),
        dict(army,key=P+"army",locator="Pinned Army file; Box 744 exact, padded, literal and variant comparisons"),
        dict(tech,key=P+"tech",locator="Physical PDF images 44–46, Army intake and civilian occupation field definitions"),
        dict(prior_item(old,"sources","army-codes-b914"),key=P+"code"),
    ]
    for key,url,title,creator,repository,date,locator,quality in (
        ("imtn","https://biotech.law.lsu.edu/Books/blue/pdf/NT_Vol-XXXV.pdf#page=626",
         "Trial of the Major War Criminals before the International Military Tribunal, vol. XXXV",
         "International Military Tribunal","International Military Tribunal; Louisiana State University digital copy",
         "1945-10-06","Physical image 626 and adjacent certification; Stenzel's rank and interpreter credit only",A),
        ("dissolution","https://www.archives.gov/research/guide-fed-records/groups/226.html",
         "Records of the Office of Strategic Services","National Archives and Records Administration",
         "National Archives and Records Administration",None,"Section 226.1, dissolution effective October 1, 1945",A),
        ("artist","https://americanart.si.edu/artist/joseph-j-stepaniak-4626","Joseph J. Stepaniak",
         "Smithsonian American Art Museum","Smithsonian American Art Museum",None,
         "Artist record; name and birth year, no employer",B),
        ("painting","https://americanart.si.edu/artwork/ccc-boys-sea-22995","CCC Boys by the Sea","Joseph J. Stepaniak",
         "Smithsonian American Art Museum","ca. 1933–1942","Object 1965.18.27; creator, date range, and later transfer",B),
        ("uga","https://sclfind.libs.uga.edu/catalog/RBRL177RGS_III","Robert Grier Stephens, Jr. Papers, Series III",
         None,"University of Georgia Libraries, Richard B. Russell Library",None,
         "RBRL177RGS_III, biographical note; law degree, 1941 Army entry and later Nuremberg service",B),
        ("oral","https://dlg.usg.edu/record/uwg_phc_stephens19980618","Oral history interview with Robert Grier Stephens, Jr.",
         "University of West Georgia. Georgia Political Papers and Oral History Program",
         "University of West Georgia Special Collections and Digital Library of Georgia","1998-06-18",
         "Biographical note and interview overview; candidate history, not an OSS identity match",B),
        ("intrepid","https://intrepid-society.org/personal-history/","Personal History of Sir William Stephenson",
         "The Intrepid Society","The Intrepid Society",None,
         "Early years and business ventures; not evidence for the unnumbered Box 744 filing",B),
        ("lostlift","https://www.lostlift.dsm.museum/de/detail/person/8927a3bd-dfe0-477f-bb1a-7a2a38c347d5",
         "Alfred Stern, LostLift database","Deutsches Schifffahrtsmuseum","Deutsches Schifffahrtsmuseum",None,
         "Separate candidate context; no OSS or Army identifying bridge",B),
    ):
        docs.append(source(P+key,url,title,creator,repository,date,locator,quality))
    return docs


def roles(r):
    if r not in OCCUPATIONS:
        return []
    when=historical_entry_date(PINS[r][0])
    if r==40:
        return [result("army-org","Enlisted Reserve Corps","Enlisted Reserve Corps intake",
                       "military_assignment","high",A,"Dated Reserve card; active duty reporting date unknown",OPEN,
                       f"The matching Enlisted Reserve Corps card is dated {when}.",
                       "The card does not date reporting for active duty, the first unit, or the OSS appointment.",
                       ("army","tech"),start=when)]
    return [result("army-org","U.S. Army","Army intake; first posting not established",
                   "military_assignment","high",A,"Dated Army intake; OSS chronology unestablished",OPEN,
                   f"The matched Army intake card is dated {when}.",
                   "The card supplies an intake date, not a civilian work departure date, unit or first OSS attachment.",
                   ("army","tech"),start=when)]


def build(db,archive,started,completed):
    if datetime.fromisoformat(completed)<datetime.fromisoformat(started):
        raise ValueError("Review completion precedes start.")
    verify(db,archive)
    old=[load_old(OLD)]
    cases={r:(v[0],BOX,v[2],1,v[3],v[4],None,v[5],f"Box {BOX}: {v[6]}",
              ("army",*REFS.get(r,())),roles(r)) for r,v in ROWS.items()}
    bundle=assemble(db,started,completed,documents(old),[existing_org(db,P+"army-org",ARMY_ID)],cases,
                    prefix=P,reviewer="Before OSS Box 744: index, Army cross-check and independent source review",
                    page=PAGE,access_date=DATE)
    next(s for s in bundle["sources"] if s["key"]==P+"code")["access_date"]=prior_item(old,"sources","army-codes-b914")["access_date"]
    for r,u,a in zip(ROWS,bundle["person_updates"],bundle["research_attempts"],strict=True):
        v=ROWS[r]
        a.update(query_text=f'"{v[0]}": printed p. {PAGE} row {r}; literal Army comparison, '
                 "variant and documentary checks where applicable.",
                 query_variant_type="box744_documentary_review",rejection_reasons=v[5],
                 candidate_sources_rejected=int(r in (23,24,25,27,28,31,32,35,36,37,38,39,41,42)))
        u["archival_review_priority"],=db.execute("SELECT archival_review_priority FROM person_entities WHERE person_id=?",
                                                  (u["person_id"],)).fetchone()
        if r not in OCCUPATIONS:
            continue
        a["sources_reviewed"]-=1
        stem=OCCUPATIONS[r]
        when=historical_entry_date(PINS[r][0])
        bundle["affiliations"].append(dict(prior_item(old,"affiliations",f"{stem}-occupation-b914"),
            relationship_type="unknown",end_date=None,date_precision=f"Army card dated {when}; civilian dates and employer unstated",
            research_notes=v[5]))
        bundle["claims"].append(dict(prior_item(old,"claims",f"occupation-{stem}-b914"),
            evidence_excerpt=None,identity_match_assessment=v[5],match_notes=v[5],
            temporal_assessment="The report-date is not a civilian work end date or an OSS appointment date.",
            sources=[dict(source_key=P+"army"),dict(source_key=P+"code"),
                     dict(source_key=P+"tech",support_type="context_only")]))
    bundle["research_attempts"][2]["sources_reviewed"]-=1
    EvidenceBundle.model_validate(bundle)
    return bundle


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    for field,kind in (("database",Path),("army-zip",Path),("started",str),("completed",str),("output",Path)):
        parser.add_argument("--"+field,type=kind,required=field!="output",default=OUT if field=="output" else None)
    args=parser.parse_args()
    with closing(sqlite3.connect(args.database.resolve().as_uri()+"?mode=ro&immutable=1",uri=True)) as db:
        bundle=build(db,args.army_zip,args.started,args.completed)
    args.output.write_text(json.dumps(bundle,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
