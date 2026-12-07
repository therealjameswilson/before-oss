"""Review all 17 Box 738 filings, separating occupations from Army intake."""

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
from scripts.generate_batch1388_box652_closeout import EARLY, ENTRY, OPEN
from scripts.generate_batch1433_box697_closeout import H, ID, OCC, U, load_old
from scripts.generate_batch1464_box728_closeout import prior_item

BOX, DATE, P = 738, "2026-12-07", "b1474-box738-"
OUT = ROOT / f"research/evidence-box738-closeout_batch-1474_{DATE}.json"
AMB, CONF, PREWAR = "ambiguous", "confirmed", "documented_prewar_employer_found"
D = "D_correlative_or_secondary"
B908 = "evidence-page444-stanley-to-stapleton-review_batch-908_2026-10-25.json"
B1201 = "evidence-page444-army_batch-1201_2026-12-01.json"
B1281 = "evidence-box542-corsica_batch-1281_2026-12-01.json"
WPA = "https://www.archives.gov/files/about/history/sources/reports/1936-annual-report.pdf#page=57"
BU = "https://open.bu.edu/server/api/core/bitstreams/ba0c0439-188f-4999-8d7e-63a757de9fdd/content#page=33"
ILCA = "https://lightningclass.org/content.aspx?club_id=93488&module_id=449162&page_id=22"
ROTARY = "https://jbrucerotary.org/xxVeterans_Walk/Database/Output_Display.php"
MEMOIR = "https://doczz.net/doc/1265565/my-autobiography---the-house-of-gutenberg"
STANZIOLA = ("The exact, nonshared field and name agree. The 1945 instruction does not establish student status at this earlier intake. "
             "The compiled table shows a correction but does not establish its effective date for this February 1943 card.")
STARAHS = ("The nonshared protected field and rare initialized name match the Army card. The 1951 association yearbook independently "
           "corroborates the Army spelling with Jr., a suffix omitted from the index. Neither identifies an earlier school or employer.")
RADIO = ("The exact, nonshared field and initials support the enlisted-name variant Staple; the final s differs from the index. "
         "The Army radio-operator category does not establish a job, unit, or a link to the adjacent lieutenant.")
CYRIL = ("The 1936 Archivist's report records Cyril D. Stapleton on Georgia's WPA Survey of Federal Archives. A compatible education and "
         "military career do not establish that the documented candidate is the indexed captain. No exact filing link is established.")
GEORGE = ("The 1944 OSS board minutes already match this person's indexed initialized name and protected officer reference. "
          "The memorial lists a compatible officer and both world wars, but does not provide specific dates, postings or promotion orders.")
MARION = ("A wartime Boston University notice identifies the historian as a WAC private and former Hampton Institute teacher. "
          "A separate same-name wartime Army veteran and the lack of rank or identifier in this filing prevent an identity assignment.")

# Row: name, previous identity and status, attempt count, new identity and status,
# documentary finding, and the remaining archival question.
ROWS = {
    15: ("W T Stanton", U, ARCHIVE, 1, U, ARCHIVE,
         "Initials alone do not distinguish the ungraded filing; no confirmed expanded name was found.",
         "Find the signed given names and independently dated work or service."),
    16: ("Willis A Stanton", U, ARCHIVE, 1, U, ARCHIVE,
         "The exact eligible protected-field comparison missed. Same-name military and obituary leads lack an independent link.",
         "Confirm the original protected field and obtain the signed work history."),
    17: ("Bernard N Stanziola", H, OCC, 1, H, ARCHIVE, STANZIOLA,
         "Find dated education or work records and the initial Army and OSS posting orders."),
    18: ("Henry L Staples", U, ARCHIVE, 1, U, ARCHIVE,
         "The common name and middle initial do not identify a compatible earlier occupation.",
         "Check the signed full name and two independent wartime or work markers."),
    19: ("John H Staples", U, ARCHIVE, 1, U, ID,
         "A padded field comparison missed. Four literal Army leads and a decorated namesake do not establish a case-level identity.",
         "Confirm the original field and branch, then locate a signed prior-service record."),
    20: ("Richard F Staples", H, ARCHIVE, 1, H, ARCHIVE,
         "The official scholarly history names the lieutenant in a late OSS assignment in Java; it does not date his entry into OSS or identify an earlier job.",
         "Find the initial Army posting, OSS transfer order and earlier civilian record."),
    21: ("Richard F Staples", H, OCC, 1, H, OCC, RADIO,
         "Confirm the correct surname spelling, first Army posting and whether civilian radio work can be dated and named."),
    22: ("Cyril D Stapleton", AMB, ARCHIVE, 1, AMB, ID, CYRIL,
         "Seek a signed officer or appointment record before connecting the WPA work or the reported Atlanta newspaper employment to this filing."),
    23: ("George A Stapleton", CONF, PREWAR, 2, CONF, PREWAR, GEORGE,
         "Check Detroit court appointment and pay records for the exact dates; locate first Army duty and the OSS transfer order."),
    24: ("John J Starahs", AMB, ID, 1, H, ARCHIVE, STARAHS,
         "Request the signed work history and initial orders; establish education from a dated enrollment or graduation record."),
    25: ("Hattie V Starcher", AMB, ID, 1, AMB, ID,
         "A burial register supplies a possible expanded name; the older archive correspondence has no independent filing link. Neither establishes wartime work.",
         "Find signed full name and a dated hiring or transfer record."),
    26: ("Edythe C Staren", U, ARCHIVE, 1, U, ARCHIVE,
         "Neither the earlier checks nor the bounded name comparison identified a corroborated wartime assignment.",
         "Preserve the spelling and verify the signed middle name and earlier dated work."),
    27: ("John T Stark", AMB, ID, 1, AMB, ID,
         "Two compatible bounded name leads lack independent corroboration for the ungraded filing.",
         "Require a signed full name and corroborating duty or protected-field evidence."),
    28: ("Sidney A Stark", H, OCC, 1, H, OCC,
         "The exact name and protected field support the driver category; neither the vehicle nor any employer is established.",
         "Check signed civilian work history and original Army orders."),
    29: ("Annette E Starke", U, ARCHIVE, 1, U, ARCHIVE,
         "The printed spelling and middle initial are certain; similar modern names do not establish a dated career.",
         "Obtain contemporaneous employment and entry papers, without assuming a variant spelling."),
    30: ("John H Starkey", AMB, ID, 1, AMB, ID,
         "Four bounded Army candidates and an earlier namesake lead do not corroborate the printed captain's identity.",
         "Check full signed name and independent commissioning and prior-duty records."),
    31: ("Marion L Starkey", AMB, ID, 1, AMB, ID, MARION,
         "Seek a direct personnel-file match before publishing either candidate's prior work."),
}
PINS = {
    17: ("080243", "992", "STANZIOLA BERNARD N", "name_agrees"),
    21: ("111143", "061", "STAPLE RICHARD F", "name_conflict"),
    24: ("030343", "992", "STARAHS JOHN J JR", "name_agrees"),
    28: ("260245", "736", "STARK SIDNEY A", "name_agrees"),
}
MISSES = {16,19,20}
PADDED = {19,20}
LITERAL = {17:1,19:4,20:1,21:1,23:1,27:2,28:1,30:4,31:2}
RANKS = {20:"1ST Lt",22:"Capt",23:"Lt Col",30:"Capt"}


def verify(db, archive):
    rows = db.execute("""SELECT s.source_row_number,p.display_name,coalesce(s.rank_raw,''),
        coalesce(s.notes_raw,''),s.archive_location,s.last_name,s.first_name,s.middle_name_or_initial,s.suffix,
        coalesce(s.serial_number_normalized,''),s.source_record_id,p.person_id FROM source_records s
        JOIN person_source_links l USING(source_record_id) JOIN person_entities p USING(person_id)
        WHERE s.source_page=444 AND s.box_number=? ORDER BY 1""",(BOX,)).fetchall()
    assert [r[:5] for r in rows]==[(r,v[0],RANKS.get(r,""),"","230/86/41/03") for r,v in ROWS.items()]
    assert len(rows)==len({r[-1] for r in rows})==17
    richards=[r[-3] for r in rows if r[0] in (20,21)]
    assert len(richards)==2 and all(richards) and richards[0]!=richards[1]
    plans,diag=plan(db,444,444,True)
    keys={tuple(r[-2:]):r[0] for r in rows if tuple(r[-2:]) in diag}
    assert set(keys.values())==PINS.keys()|MISSES
    for ident,r in keys.items():
        assert not diag[ident]["shared_identifier"]
        assert diag[ident]["comparison_basis"]==("seven_digit_zero_padded_lead" if r in PADDED else "exact_eight_digit")
    subset={n:[item for item in g if (item.source_record_id,item.person_id) in keys] for n,g in plans.items()}
    observed={}
    for card in _verified_scan(archive,{n:g for n,g in subset.items() if g},ARMY_BULK_SHA256)[0]:
        r=keys[card.source_record_id,card.person_id]
        assert r not in observed
        observed[r]=(card.entry_date_code,card.occupation_code,card.army_name,card.alignment,card.card_layout)
    assert observed=={r:(*v,ENTRY) for r,v in PINS.items()}
    seen={}
    for offset in range(0,len(rows),12):
        probes={r[0]:NameProbe(tuple(_tokens(" ".join(filter(None,r[5:9])))),r[-3],True) for r in rows[offset:offset+12]}
        seen.update({k:(len(h.leads),h.saturated) for k,h in scan_name_leads_bounded(archive,probes).items() if h.leads or h.saturated})
    assert seen=={k:(n,False) for k,n in LITERAL.items()}
    return {r[0]:r[-1] for r in rows}


def documents(old):
    idx,army,tech,codes=official()
    index=dict(index_doc(idx,P,444,15,BOX),locator="Printed p. 444, rows 15–31; protected fields withheld")
    return [index,
        dict(army,key=P+"army",locator="Box 738 restricted comparisons and dated Army card entries; protected fields withheld"),
        dict(tech,key=P+"tech",locator="PDF images 44–46, record fields; images 50 and 63, distinct manual covers; image 65, November 1945 conversion rule"),
        *[dict(codes,key=P+f"code{page}",stable_url=codes["stable_url"]+f"#page={page}",locator=loc) for page,loc in (
            (171,"PDF physical p. 171; radio-operator group"),(174,"PDF physical p. 174; chauffeur and driver group"),
            (304,"PDF physical p. 304; later amended student code, not a February or March 1943 school record"))],
        dict(prior_item(old,"sources","cia-rust-staples-b908"),key=P+"rust",
             stable_url="https://www.cia.gov/resources/csi/static/Transitioning-into-CIA.pdf#page=5",
             locator="PDF physical p. 5; Lt. Richard F. Staples arriving in Java, 15 September 1945"),
        dict(prior_item(old,"sources","b1281-p444-minutes"),key=P+"minutes"),
        source(P+"wpa",WPA,"Second Annual Report of the Archivist of the United States",
               "Archivist of the United States","National Archives","1936",
               "PDF physical p. 57, printed p. 94; WPA Survey of Federal Archives, Georgia assistant",A),
        dict(source(P+"memoir",MEMOIR,"My Family and Me: Autobiography","Cy Stapleton","Family memoir, Doczz copy",None,
                    "Opening biographical section; newspaper inventory work and Camp Lee recollection",D),
             rights_notes="Private discovery note. Family details and unrelated personal material not retained."),
        dict(prior_item(old,"sources","gatech-cyril-stapleton-b908"),key=P+"gatech"),
        dict(prior_item(old,"sources","army-aviation-cyril-stapleton-b908"),key=P+"aviation"),
        source(P+"ilca",ILCA,"Lightning Class Association Year Book, 1951","Russ Luchtenberg, editor",
               "International Lightning Class Association","1951","1951 volume, PDF image 165; name and Jr. suffix only",B),
        source(P+"rotary",ROTARY,"Veterans Walk Database",None,"Jekyll Island Rotary Club Veterans Walk",None,
               "Roster entry 1629, George A. Stapleton; Army Infantry, World Wars I and II, OSS",D),
        source(P+"bu",BU,"Bostonia: The Boston University Alumni Magazine",None,"Boston University, OpenBU","1944",
               "Volume 17, PDF image 33, alumni item on Marion L. Starkey; Hampton Institute and WAC training",B),
        source(P+"publisher","https://www.penguinrandomhouse.com/authors/29544/marion-l-starkey/",
               "Marion L. Starkey","Penguin Random House","Penguin Random House",None,
               "Biographical note; Saugus Herald and teaching roles",B),
        source(P+"army-vet","https://www.interment.net/united-states/florida/veterans-burials/records.php?page=673&sort=za",
               "Veterans Buried in Florida Cemeteries",None,"Interment.net",None,
               "Marion L Starkey, World War II Army technician; distinct chronology",D),
        source(P+"hattie","https://ahgp.org/nm/OklaTexas/westlawns4.html",
               "Westlawn Cemetery transcriptions",None,"American History and Genealogy Project",None,
               "Starcher, Hattie Virginia; name lead only, no work or service history",D),
        source(P+"mcwhorter","https://sustainableheritagenetwork.org/system/files/atoms/file/dsc2.10.pdf#page=106",
               "Guide to the Lucullus Virgil McWhorter Papers 1848–1945",None,
               "Washington State University Libraries / Sustainable Heritage Network",None,
               "PDF image 106: a correspondent named Hattie Starcher; no OSS identity link",B),
    ]


def roles(row):
    if row==23:
        return [result("army-org","US Army Infantry","U.S. Army service in World War I (reported)","military_assignment","medium",D,
                       "World War I; dates and unit not stated",EARLY,
                       "A commemorative roster attributes World War I Army service to George A. Stapleton.",
                       "The OSS board confirms the officer's identity and earlier civilian jobs, but does not establish the memorial's specific World War I assignment.",
                       ("rotary",),("minutes",))]
    if row not in PINS:
        return []
    when=historical_entry_date(PINS[row][0])
    return [result("army-org","U.S. Army","Army intake; first posting not established","military_assignment",
                  "medium" if row==21 else "high",A,
                  "Dated Army intake record; first posting unknown",OPEN,
                  (f"The exact-field Army card under the variant Staple records intake on {when}."
                   if row==21 else f"The matching Army card records Army intake on {when}."),
                  "This is not a posting order or proof of the date of OSS service.",
                  ("army","tech"),("ilca",) if row==24 else (),start=when)]


def add_private(bundle, pid, key, org, role, kind, year, text, assessment, timing, refs, quality):
    bundle["affiliations"].append(dict(key=key,person_id=pid,organization_key=org,role_title=role,relationship_type=kind,
        start_date=year,date_precision=timing,pre_oss_temporal_basis=OPEN,identity_confidence=AMB,claim_confidence="low",
        source_quality=quality,publication_status="needs_review",research_notes=assessment))
    bundle["claims"].append(dict(key=key+"-claim",person_id=pid,affiliation_key=key,claim_type="other_pre_oss_affiliation",
        claim_text=text,evidence_paraphrase=text,identity_match_assessment=assessment,temporal_assessment=timing,match_notes=assessment,
        source_quality=quality,claim_confidence="low",publication_status="needs_review",
        sources=[dict(source_key=P+k,support_type="supports" if i==0 else "context_only") for i,k in enumerate(refs)]))


def revisions(bundle, old, people):
    def edit(table,key,**changes):
        bundle[table].append(dict(prior_item(old,table,key),**changes))

    def links(*keys):
        return [dict(source_key=P+k) for k in keys]

    stan_key="bernard-n-stanziola-row17-occupation-b908"
    edit("affiliations",stan_key,relationship_type="unknown",occupation=None,start_date=None,end_date=None,
         pre_oss_temporal_basis=OPEN,claim_confidence="unresolved",publication_status="rejected",
         date_precision="Army card dated 1943-02-08; student interpretation not established for this date",research_notes=STANZIOLA)
    edit("claims","occupation-"+stan_key.replace("-occupation",""),claim_text="An earlier student interpretation is not established by the February 1943 Army card.",
         evidence_excerpt=None,evidence_paraphrase=STANZIOLA,identity_match_assessment=STANZIOLA,temporal_assessment=STANZIOLA,
         claim_confidence="unresolved",publication_status="rejected",match_notes=STANZIOLA,sources=links("army","code304","tech"))
    rich_key="richard-f-staples-row21-occupation-b908"
    edit("affiliations",rich_key,relationship_type="unknown",role_title="Radio operators",start_date=None,end_date=None,
         pre_oss_temporal_basis=OPEN,date_precision="Army card dated 1943-11-11; civilian dates unknown",research_notes=RADIO)
    edit("claims","occupation-"+rich_key.replace("-occupation",""),claim_text="The 1943-11-11 Army card records the radio-operator category.",
         evidence_excerpt=None,evidence_paraphrase=RADIO,identity_match_assessment=RADIO,match_notes=RADIO,
         temporal_assessment="The Army card does not date civilian work or name a firm, station or military unit.",sources=links("army","code171"))
    edit("claims","identity-richard-f-staples-officer-b908",evidence_excerpt=None,
         evidence_paraphrase="The study identifies Lieutenant Richard F. Staples as an OSS communications officer arriving in Java on September 15, 1945.",
         temporal_assessment="A late OSS assignment; no earlier posting or first OSS appointment is established.",
         sources=links("index","rust"))
    edit("claims","candidate-cyril-d-stapleton-b908",evidence_paraphrase=CYRIL,identity_match_assessment=CYRIL,match_notes=CYRIL,
         temporal_assessment="The WPA role is documented in 1936; the dates of any newspaper departure, military posting or OSS transfer remain uncertain.",
         sources=links("index","wpa","memoir","gatech","aviation"))
    add_private(bundle,people[22],P+"cyril-survey",None,"Assistant to the regional director (candidate)","government_assignment","1936",
                "The official 1936 report lists Cyril D. Stapleton as the Georgia regional director's assistant on the WPA Survey of Federal Archives.",
                CYRIL,"Listed in the 1936 report; precise service dates or payroll employer are not given.",("wpa","gatech"),A)
    add_private(bundle,people[22],P+"cyril-news",None,"Newspaper paper inventory work (candidate)","employment","1934",
                "A family memoir attributes inventory work at The Atlanta Constitution to the candidate around 1934.",
                CYRIL,"Reported for 1934; exact dates and continuity not independently established.",("memoir",),D)
    add_private(bundle,people[31],P+"marion-hampton",None,"English professor (candidate)","employment",None,
                "The wartime Bostonia notice names Hampton Institute as Marion L. Starkey's former teaching institution.",
                MARION,"Teaching preceded the 1944 notice; start, departure and any OSS appointment not established.",("bu","publisher"),B)


def build(db,archive,started,completed):
    if datetime.fromisoformat(completed)<datetime.fromisoformat(started):
        raise ValueError("Review completion precedes start.")
    people=verify(db,archive)
    old=[load_old(n) for n in (B908,B1201,B1281)]
    refs={17:("tech","code304"),20:("rust",),21:("tech","code171"),22:("wpa","memoir","gatech","aviation"),
          23:("minutes","rotary"),24:("tech","code304","ilca"),25:("hattie","mcwhorter"),
          28:("tech","code174"),31:("bu","publisher","army-vet")}
    cases={}
    for row,(name,prior_id,prior_status,n,identity,status,note,next_step) in ROWS.items():
        current=db.execute("SELECT identity_status FROM person_entities WHERE person_id=?",(people[row],)).fetchone()
        assert current==(prior_id,)
        cases[row]=(name,BOX,prior_status,n,identity,status,["John J. Starahs Jr."] if row==24 else None,
                    note,f"Box {BOX}: {next_step}",("army",*refs.get(row,())),roles(row))
    bundle=assemble(db,started,completed,documents(old),[existing_org(db,P+"army-org",ARMY_ID)],cases,
                    prefix=P,reviewer="Before OSS: Box 738 documented intake, code chronology and identity checks",
                    page=444,access_date=DATE)
    for row,update,attempt in zip(cases,bundle["person_updates"],bundle["research_attempts"],strict=True):
        # The board citation was already inspected for Batch 1281; the dispatcher
        # returned an access error on this pass. Keep its earlier access date.
        if row==23:
            attempt["sources_reviewed"]-=1
        name,_,_,_,_,_,note,_=ROWS[row]
        attempt.update(query_text=f'"{name}": printed p. 444 row {row}; index, Army and documentary sources as applicable.',
                       query_variant_type="box738_documentary_review",rejection_reasons=note,
                       candidate_sources_rejected=max(0,LITERAL.get(row,0)-int(row in PINS))+int(row in (17,22,25,31)))
        if row==22:
            update["identity_evidence"]="A documented candidate's civilian work is not linked to the indexed captain by a signed or independent record."
            update["next_action"]="Box 738: find an independently linked appointment or officer record before assigning earlier work."
        if row==31:
            update["identity_evidence"]="Different same-name wartime candidates remain possible; this filing supplies no linking rank or identifier."
        update["archival_review_priority"],=db.execute(
            "SELECT archival_review_priority FROM person_entities WHERE person_id=?",(update["person_id"],)).fetchone()
    prior_minutes=prior_item(old,"sources","b1281-p444-minutes")
    next(d for d in bundle["sources"] if d["key"]==P+"minutes")["access_date"]=prior_minutes["access_date"]
    revisions(bundle,old,people)
    return bundle


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    for field,kind in (("database",Path),("army-zip",Path),("started",str),("completed",str),("output",Path)):
        parser.add_argument("--"+field,type=kind,required=field!="output",default=OUT if field=="output" else None)
    args=parser.parse_args()
    with closing(sqlite3.connect(args.database.resolve().as_uri()+"?mode=ro&immutable=1",uri=True)) as db:
        bundle=build(db,args.army_zip,args.started,args.completed)
    EvidenceBundle.model_validate(bundle)
    args.output.write_text(json.dumps(bundle,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
