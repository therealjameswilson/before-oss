"""Document Box 749 while keeping reserve intake, work and OSS transitions distinct."""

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
from scripts.generate_batch1388_box652_closeout import EARLY, ENTRY, OPEN, RES
from scripts.generate_batch1433_box697_closeout import H, ID, OCC, POSS, U, load_old
from scripts.generate_batch1464_box728_closeout import prior_item

BOX, PAGE, DATE, P = 749, 450, "2026-12-07", "b1485-box749-"
OUT = ROOT / f"research/evidence-box749-closeout_batch-1485_{DATE}.json"
OLD = ("evidence-page450-stites-to-henry-stokes-review_batch-919_2026-10-26.json",
       "evidence-page450-isabel-stokes-to-franklin-stone-review_batch-920_2026-10-26.json")
TEMP, CONFLICT, VERIFIED = "needs_temporal_review", "conflicting_sources", "verified_employer_found"
STOCK = ("The obituary explicitly connects Stockwitz, Stokwitz and Stokwisz. Chambers independently cites an August 1944 "
         "OSS memorandum under the wartime spelling, supporting the distinctive first name and OSS context. The obituary "
         "compresses Army entry and OSS membership, which were not the same event.")
STOJAK = ("The Polish institute study identifies Private Adolph Stojak in an OSS wartime group. The unusual full name "
          "agrees with an earlier Army card only after zero padding; this is stronger than a literal lead but not an exact printed-field match.")
STON = ("The original OSS examination names Thomas H. W. Stonborough, identifies him as a civilian and gives July 1943 "
        "OSS entry. The trade journal independently gives the initialized name and market research in 1942. Earlier education "
        "and the unnamed New York financial firm are separate from his market research business and federal assignment.")

# Prior status and attempts are independently checked by assemble. No dossier is merged.
ROWS = {
    10:("Stanley Stockwitz",POSS,ARCHIVE,2,H,TEMP,STOCK,"Secure Army entry and unit orders before using the 1940 date as established or naming a pre-OSS posting."),
    14:("Clemence F Stodolka",U,ARCHIVE,2,POSS,ID,"The printed surname is Stodolka. A burial register transcription records the exact initialized name and Army grade, but supplies neither wartime orders nor a match to the protected field.","Verify original service field and compare an official discharge or Minnesota service record before attributing branch or unit."),
    15:("Graham D Stoessel",U,ARCHIVE,2,U,ARCHIVE,"The indexed name and spelling variants did not yield a filing bridge. The naval casualty George Simon Stoessel has different given names.","Check signed full name and dated personnel or service papers; do not substitute the naval namesake."),
    16:("Joan M Stoffel",U,ARCHIVE,2,U,ID,"A single March 1943 Army candidate is literal-only. Unmapped occupation code 993 does not identify a job or branch.","Compare signed wartime branch and name and a dated work statement. Keep Margaret B Stoffle separate."),
    17:("Margaret B Stoffle",U,ARCHIVE,2,U,ARCHIVE,"The literal and initialized wartime search supplied no distinct work or service marker. The adjacent Stoffel filing has different given names.","Find the signed name and first appointment and any dated pre-service work."),
    18:("Lloyd K Stogdill",U,ARCHIVE,2,U,TEMP,"One literal Army lead was recorded in November 1945, after OSS dissolved. It does not establish this filing's pre-OSS history.","Find signed wartime service evidence; keep the later intake and adjacent Stodghill spelling separate."),
    19:("Andrew W Stohl",U,ARCHIVE,2,U,ID,"One literal August 1942 intake is not independently linked to this unnumbered filing.","Compare signed full name, wartime unit and intake locality before using any coded occupation."),
    20:("Adolph Stojak",U,ARCHIVE,3,POSS,ID,STOJAK,"Check the original personnel field and first posting; match the dated wartime unit before adopting the earlier occupation code."),
    21:("Alexander C Stokes",U,ARCHIVE,2,U,ID,"One literal February 1941 Army card is a lead, not a protected match or proof of this unnumbered filing's work history.","Find the signed full name, Army reporting location or unit and subsequent appointment."),
    22:("Fraser R Stokes",H,OCC,2,H,OCC,"The nonshared exact initialized card dates June 1943 intake. The historical actors and actresses category supplies no employer or individual role.","Seek a dated theatrical program or employment record and the first posting order."),
    23:("Henry C Stokes",U,ARCHIVE,2,U,ID,"Four literal Army cards cannot be resolved by name alone.","Compare signed middle name and two independent facts such as branch, unit or birth year."),
    24:("Isabel Stokes",U,ARCHIVE,4,U,ARCHIVE,"The uninitialized name did not resolve to a dated role; other period Stokes results do not establish this filing's identity.","Request the signed full name and employment application; match dated geography and role before adopting external evidence."),
    25:("James W Stokes",H,OCC,3,H,OCC,"The nonshared protected field distinguishes the May 1942 Reserve card among nine literal leads; Reserve accession is not active duty or the end of civilian work.","Look for call-up orders and a civilian work statement before interpreting the sequence."),
    26:("James K Stokes","conflicting",CONFLICT,3,"conflicting",CONFLICT,"The exact protected field points to James E. Stokes. A separate literal James K card does not repair the disagreement. Neither person's occupation or date is attributed.","Request the original protected field plus dated unit and full signed middle name before accepting a candidate."),
    27:("James R Stokes",H,OCC,3,H,OCC,"The technical-sergeant index line has a nonshared exact name and field among nine literal Army leads. September 1941 intake predates OSS, but the card does not identify his first unit or employer.","Find the first unit order and dated OSS transfer and identify the workplace independently of the civilian category."),
    28:("Robert Stokes",U,ARCHIVE,3,U,ID,"Twelve literal Army leads and no middle initial make name assignment unsafe.","Obtain a signed full name, service branch and a second independent marker before linking any result."),
    29:("Alice O Stolb",U,ARCHIVE,3,U,ARCHIVE,"The exact initialized name did not produce a dated workplace or posting. Robert F Stolb's protected card belongs only to his filing.","Check the signed original and earlier civilian role; do not transfer the adjacent Stolb filing's evidence."),
    30:("Robert F Stolb",H,OCC,3,H,OCC,"The nonshared exact card dates Army intake in May 1942 before OSS existed. The card's civilian category does not establish where he worked.","Find the named work establishment and first posting before claiming an immediate pathway."),
    31:("John A Stolba",U,ARCHIVE,3,U,ID,"The unnumbered filing has one literal November 1942 candidate. Morning-report search listings lack inspected item-level corroboration.","Inspect a signed name and first Army unit and request an item-level morning report rather than adopting a preview."),
    32:("Samuel J Stolin","confirmed",OCC,3,"confirmed",OCC,"The nonshared exact Army card dates October 1942 intake; the OSS awards list directly identifies the wartime master sergeant. The stock-clerk category names no firm.","Use service orders and work references for an intervening unit, transfer date and civilian employer."),
    33:("Carrol J Stoll",U,ARCHIVE,3,U,ARCHIVE,"The printed Carrol has one terminal l. Searches including Carroll supplied no independently matched wartime candidate.","Preserve Carrol; check the signed file and any dated employment or assignment rather than editorially correcting it."),
    34:("Carl Stolle",H,OCC,3,H,OCC,"The nonshared exact October 1942 Army card supports an occupation category only; it does not name a shop or establish OSS chronology.","Find a signed employer statement and first posting or transfer orders."),
    35:("Norman E Stoller",H,OCC,3,H,OCC,"The nonshared field and uncommon given and family names agree; the December 1942 Reserve card omits E without contradicting it. It is not an active assignment or end of work date.","Recover the call-up and first posting orders, confirm the full middle name and seek independent work evidence."),
    36:("Edwin R Stolp",U,ARCHIVE,3,U,ARCHIVE,"Exact and literal Army comparisons missed; other Stolp and Stolpa results do not bridge the personnel field.","Check the signed original field and date a specific assignment or employer before linking any spelling variant."),
    37:("George W Stolte",U,ARCHIVE,3,U,ID,"The protected field missed and name searches surfaced multiple men with the same initials. No bridge to the indexed file identifies their records with this person.","Confirm signed date or place of birth and wartime unit before selecting a same-name listing."),
    38:("William J Stolte",U,ARCHIVE,3,U,ID,"Exact and literal Army checks missed; the banking director's published age places him after OSS, and a later police reference does not bridge the file.","Find the original protected field and dated occupation or service branch; reject the younger executive."),
    39:("Thomas Stonborough",H,VERIFIED,3,H,VERIFIED,STON,"Seek signed service application and business records for the trading name, term dates and identity of the earlier brokerage firm."),
    40:("Bruce D Stone",H,OCC,4,H,OCC,"The nonshared exact February 1943 card distinguishes two literal leads; a broad occupation code does not identify a workplace or the first posting.","Use the signed work statement and dated first assignment rather than later namesake careers."),
    41:("Charlotte B Stone",U,ARCHIVE,3,U,ARCHIVE,"Indexed, employment and wartime institutional searches did not supply the additional identifiers needed for this common surname.","Find the signed full name, civilian work statement and dated first appointment."),
    42:("Edward A Stone",U,ARCHIVE,3,U,ID,"Eight literal Army leads and competing biographical references supply no filing-specific bridge.","Find signed middle name plus independent date and unit markers; do not select a namesake by military service alone."),
}
PINS={20:("010340","032","name_agrees",ENTRY),22:("060743","101","name_agrees",ENTRY),
      25:("180542","002","name_agrees",RES),26:("170940","736","middle_disagreement",ENTRY),
      27:("150941","105","name_agrees",ENTRY),30:("050542","653","name_agrees",ENTRY),
      32:("231042","138","name_agrees",ENTRY),34:("121042","497","name_agrees",ENTRY),
      35:("111242","175","surname_given_only",RES),40:("110243","499","name_agrees",ENTRY)}
EXACT_MISSES={14,36,37,38}
LITERAL={16:1,18:1,19:1,20:1,21:1,22:1,23:4,25:9,26:1,27:9,28:12,30:1,31:1,32:1,34:1,40:2,42:8}
OCC_KEYS={22:"fraser-r-stokes",25:"james-w-stokes",27:"james-r-stokes",30:"robert-f-stolb",32:"samuel-j-stolin",
          34:"carl-stolle",35:"norman-e-stoller",40:"bruce-d-stone"}
REFS={10:("omps","timeline","chambers"),14:("burial",),15:("naval-casualty",),18:("timeline",),20:("ipn","timeline"),
      26:("tech",),27:("timeline",),30:("timeline",),32:("award",),37:("stolte-cemetery",),38:("banking",),
      39:("board","journal","brennan","schlick")}


def verify(db,archive):
    rows=db.execute("""SELECT s.source_row_number,p.display_name,coalesce(s.rank_raw,''),coalesce(s.notes_raw,''),
        s.archive_location,s.source_record_id,p.person_id,p.identity_status,s.last_name,s.first_name,
        s.middle_name_or_initial,s.suffix,coalesce(s.serial_number_normalized,'')
        FROM source_records s JOIN person_source_links l USING(source_record_id) JOIN person_entities p USING(person_id)
        WHERE s.source_page=? AND s.box_number=? ORDER BY 1""",(PAGE,BOX)).fetchall()
    assert len(rows)==len({x[6] for x in rows})==30
    assert [x[:5] for x in rows]==[(r,v[0],"T SGT" if r==27 else "","","230/86/41/04") for r,v in ROWS.items()]
    assert all(x[7]==ROWS[x[0]][1] for x in rows)
    assert db.execute("SELECT box_number FROM source_records WHERE source_page=450 AND source_row_number BETWEEN 11 AND 13 ORDER BY 1").fetchall()==[(748,)]*3
    plans,diag=plan(db,PAGE,PAGE,True)
    keys={x[5:7]:x[0] for x in rows}
    assert {keys[k] for k in diag if k in keys}==PINS.keys()|EXACT_MISSES
    assert all(not d["shared_identifier"] and d["comparison_basis"]==
               ("seven_digit_zero_padded_lead" if keys[k]==20 else "exact_eight_digit") for k,d in diag.items() if k in keys)
    selected={n:[v for v in group if (v.source_record_id,v.person_id) in keys] for n,group in plans.items()}
    found={}
    for c in _verified_scan(archive,{k:v for k,v in selected.items() if v},ARMY_BULK_SHA256)[0]:
        r=keys[c.source_record_id,c.person_id]
        assert r not in found
        found[r]=(c.entry_date_code,c.occupation_code,c.alignment,c.card_layout)
    assert found==PINS,found
    hits={}
    for start in range(0,len(rows),24):
        hits.update(scan_name_leads_bounded(archive,{x[0]:NameProbe(
            tuple(_tokens(" ".join(filter(None,x[8:12])))),x[12],True) for x in rows[start:start+24]}))
    assert not any(v.saturated for v in hits.values())
    assert {k:len(v.leads) for k,v in hits.items() if v.leads}==LITERAL
    assert hits[18].leads[0].entry_code.endswith("45")


def documents(old):
    idx,army,tech,_=official()
    docs=[dict(index_doc(idx,P,PAGE,10,BOX),locator="Printed p. 450 row 10 and rows 14–42"),
          dict(army,key=P+"army",locator="Box 749 exact, padded and literal comparisons; protected fields omitted"),
          dict(tech,key=P+"tech",locator="PDF images 44–46; Army date, card type and civilian occupation fields")]
    inherited={"code":"army-codes-b920","fraser-code":"army-codes-b919","timeline":"nara-oss-timeline-b919",
               "omps":"omps-stockwitz-b919","award":"nara-oss-awards-stolin-b920","board":"hoover-oss-board-stonborough-b920"}
    fragment={"award":"#page=183","board":"#page=7"}
    for k,v in inherited.items():
        d=prior_item(old,"sources",v)
        docs.append(dict(d,key=P+k,stable_url=d["stable_url"]+fragment.get(k,"")))
    docs.extend(source(P+k,url,title,author,publisher,date,loc,quality) for k,url,title,author,publisher,date,loc,quality in (
        ("chambers","https://irma.nps.gov/DataStore/Reference/Profile/2205578","OSS Training in the National Parks and Service Abroad in World War II",
         "John Whiteclay Chambers II","National Park Service","2008","Printed p. 202 notes; Stokwitz to Files, August 7, 1944, RG 226 Entry 136 Box 177 Folder 1885",C),
        ("burial","https://www.interment.net/united-states/minnesota/veterans-burials/transcription/644.php?page=66&sort=za",
         "Minnesota Veterans in Miscellaneous Cemeteries",None,"Interment.net, transcription of veterans burial records",None,
         "Transcription p. 66, Clemence F. Stodolka entry; no service dates or unit","D_correlative_or_secondary"),
        ("naval-casualty","https://museum.dmna.ny.gov/soldiers-and-sailors/service-records/state-summary-war-casualties-new-york-united-states-navy-dept-office-information-washington-dc-united-states-government-printing/S",
         "State Summary of War Casualties: New York, U.S. Navy, surname S","U.S. Navy Department Office of Information","New York State Military Museum",None,
         "George Simon Stoessel entry; nonmatch",A),
        ("ipn","https://www.polska1918-89.pl/pdf/agenci-soe%2C2030.pdf#page=9","‘Agenci’ SOE? Polscy spadochroniarze w okupowanej Europie","Waldemar Grabowski",
         "Instytut Pamięci Narodowej",None,"PDF image 9, printed p. 106; notes list Pvt. Adolph Stojak",C),
        ("stolte-cemetery","https://www.interment.net/data/us/nj/middlesex/stmary/mary_lz.htm","Saint Mary Cemetery, Middlesex County, New Jersey, Surnames L–Z",
         None,"Interment.net",None,"George W. Stolte name candidate; no wartime identity bridge","D_correlative_or_secondary"),
        ("banking","https://investors.hanmi.com/sec-filings/all-sec-filings/content/0001193125-12-194805/0001193125-12-194805.pdf#page=6",
         "Hanmi Financial Corporation, Amendment No. 1 to Form 10-K","Hanmi Financial Corporation","Hanmi Financial investor filing archive","2012",
         "PDF image 6; William J. Stolte biographical table, wrong generation",A),
        ("journal","https://journals.sagepub.com/toc/jmxa/7/2","Journal of Marketing, October 1942 table of contents",None,
         "Journal of Marketing / Sage","1942-10-01","Vol. 7 no. 2, pp. 129–138; Fixed Panels in Consumer Research, by Thomas H. W. Stonborough; bibliographic evidence only",C),
        ("brennan","https://tile.loc.gov/storage-services/master/gdc/gdcebookspublic/20/20/71/53/63/2020715363/2020715363.pdf#page=64",
         "Wives, Mothers, and the Red Menace: Conservative Women and the Crusade against Communism","Mary C. Brennan",
         "University Press of Colorado; Library of Congress digital copy","2008","PDF image 64, Who Were These Women?; university doctorate and unnamed exchange firm",C),
        ("schlick","https://www.wbt.uni-rostock.de/storages/uni-rostock/Alle_PHF/IPH/media/MS_Nachlassverzeichnis.pdf#page=55",
         "Moritz Schlick papers inventory",None,"University of Rostock, Vienna Circle research","1928",
         "PDF image 55, item 435/E.21; Stonborough's dissertation and Bühler's dated approval recommendation",B),
    ))
    return docs


def roles(r):
    if r in {27,30}:
        date=historical_entry_date(PINS[r][0])
        return [result("army-org","U.S. Army","Army intake; first posting not established","military_assignment","high",A,
                       "Dated Army intake predates the creation of OSS",EARLY,
                       f"A nonshared exact Army record dates intake to {date}.",
                       "The intake date predates OSS; it is not a unit order, an OSS transfer date or a civilian job end date.",
                       ("army","tech"),("timeline",),start=date)]
    if r==10:
        return [result("army-org","United States Army","Reported entry into the Army","military_assignment","medium",C,
                       "1940 reported retrospectively; enlistment orders not located",EARLY,
                       "A retrospective obituary dates Army entry to 1940. An independent history documents the later OSS association.",
                       "The obituary's claim of OSS membership in 1940 is inconsistent with the agency's formation in 1942. The Army date remains unverified; no unit or immediate posting is assigned.",
                       ("omps",),("chambers","timeline"))]
    if r==20:
        return [result("army-org","U.S. Army","Army intake (likely match)","military_assignment","medium",A,
                       "March 1940 card; comparable field after padding rather than an exact match",EARLY,
                       "A likely Adolph Stojak match has a March 1940 Army intake card; the same unusual name appears in a later OSS roster study.",
                       "Identity remains qualified. The field compares only after padding and the later roster does not establish a first unit, prior employer, citizenship or immediate posting.",
                       ("army",),("tech","ipn","timeline"),start="1940-03")]
    if r==39:
        return [result("vienna","University of Vienna","Doctoral student","student","high",B,
                       "Dissertation dated 1928; award date not inspected",EARLY,
                       "The Schlick archive inventory lists Stonborough's 1928 dissertation and a contemporary recommendation for approval. Brennan identifies the University of Vienna doctorate.",
                       "Neither source establishes university employment or an exact award date.",("schlick","brennan"),("board",),location=("Vienna",None,"Austria")),
                result(None,None,"Worked for an unnamed exchange firm","employment","medium",C,
                       "Reported around 1939; exact title and work dates are unknown",EARLY,
                       "Brennan reports that Stonborough worked for an unnamed firm on the New York Stock Exchange.",
                       "The account neither identifies the firm nor makes the exchange his employer. It is not claimed as the final civilian job.",
                       ("brennan",),("board",),location=("New York","New York","United States"),field="unnamed")]
    return []


def build(db,archive,started,completed):
    if datetime.fromisoformat(completed)<datetime.fromisoformat(started):
        raise ValueError("Review completion precedes start.")
    verify(db,archive)
    old=[load_old(f) for f in OLD]
    docs=documents(old)
    orgs=[existing_org(db,P+k,oid) for k,oid in (("army-org",ARMY_ID),("vienna","7dc533cf-ba5f-56dc-b64a-bd9c31d1b740"))]
    orgs.extend(prior_item(old,"organizations",k) for k in ("opa-b920","stonborough-market-research-b920"))
    cases={r:(v[0],BOX,v[2],v[3],v[4],v[5],{10:["Stanley Stephen Stokwitz","Stanley Stephen Stockwitz","Stanley Stokwisz"],
             39:["Thomas H. W. Stonborough"]}.get(r),v[6],f"Box 749: {v[7]}",("army",*REFS.get(r,())),roles(r)) for r,v in ROWS.items()}
    b=assemble(db,started,completed,docs,orgs,cases,prefix=P,page=PAGE,access_date=DATE,
               reviewer="Before OSS Box 749: original testimony, Army card chronology and independent identity evidence")
    for d in b["sources"]:
        if d["key"] in {P+"code",P+"fraser-code"}:
            d["access_date"]="2026-10-26"

    def edit(table,key,**changes):
        b[table].append(dict(prior_item(old,table,key),**changes))

    def cite(*keys,context=()):
        return [dict(source_key=P+k) for k in keys]+[dict(source_key=P+k,support_type="context_only") for k in context]

    for r,stem in OCC_KEYS.items():
        suffix="b919" if r==22 else "b920"
        date=historical_entry_date(PINS[r][0]); label="Reserve accession" if r in {25,35} else "Army intake"
        timing=f"{date} is the recorded {label.lower()} date, not a job end date, active posting or OSS transfer."
        edit("affiliations",f"{stem}-occupation-{suffix}",relationship_type="unknown",end_date=None,
             pre_oss_temporal_basis=OPEN,date_precision=f"{label}: {date}; civilian job dates unstated",research_notes=timing)
        edit("claims",f"occupation-{stem}-{suffix}",evidence_excerpt=None,temporal_assessment=timing,
             sources=cite("army","fraser-code" if r==22 else "code",context=("tech",)))
    edit("claims","identity-stanley-stockwitz-b919",claim_text="High-confidence spelling and wartime identity link; enlistment chronology remains qualified.",
         evidence_excerpt=None,evidence_paraphrase=STOCK,identity_match_assessment=STOCK,match_notes=STOCK,
         temporal_assessment="The 1944 memo is documented. The chronology of Army enlistment and OSS appointment is not settled by the obituary.",
         sources=cite("index","omps","chambers",context=("timeline",)))
    edit("claims","identity-thomas-stonborough-b920",evidence_excerpt=None,identity_match_assessment=STON,
         match_notes=STON,sources=cite("index","board",context=("journal",)))
    for k in ("immediate-thomas-stonborough-opa-b920","last-civilian-thomas-stonborough-market-research-b920"):
        edit("claims",k,evidence_excerpt=None,sources=cite("board",context=("journal",)))
    for k in ("thomas-stonborough-opa-b920","thomas-stonborough-market-research-b920"):
        edit("affiliations",k)
    edit("claims","identity-samuel-j-stolin-b920",evidence_excerpt=None,sources=cite("index","army","award"))
    edit("claims","conflict-james-k-stokes-b920",match_notes=ROWS[26][6],sources=cite("index",context=("army","tech")))
    for r,u,a in zip(ROWS,b["person_updates"],b["research_attempts"],strict=True):
        v=ROWS[r]
        u["archival_review_priority"],=db.execute("SELECT archival_review_priority FROM person_entities WHERE person_id=?",(u["person_id"],)).fetchone()
        a.update(query_text=f'"{v[0]}": printed p. 450 row {r}; exact and literal Army comparison when available; wartime identity, chronology and civilian work review.',
                 query_variant_type="box749_documentary_review",rejection_reasons=v[6],
                 candidate_sources_rejected=int(r in {14,15,16,17,18,19,21,23,24,26,28,29,31,33,36,37,38,41,42}))
        if r in OCC_KEYS:
            a["sources_reviewed"]+=1
    EvidenceBundle.model_validate(b)
    return b


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    for field,kind in (("database",Path),("army-zip",Path),("started",str),("completed",str),("output",Path)):
        parser.add_argument("--"+field,type=kind,required=field!="output",default=OUT if field=="output" else None)
    args=parser.parse_args()
    with closing(sqlite3.connect(args.database.resolve().as_uri()+"?mode=ro&immutable=1",uri=True)) as db:
        bundle=build(db,args.army_zip,args.started,args.completed)
    args.output.write_text(json.dumps(bundle,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
