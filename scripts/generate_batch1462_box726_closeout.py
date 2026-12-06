"""Review Box 726 and tighten the chronology of civilian, academic and Army records."""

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
from scripts.generate_batch1276_box527_recheck import ARCHIVE, C, existing_org
from scripts.generate_batch1280_box541_recheck import ARMY_ID
from scripts.generate_batch1388_box652_closeout import EARLY, ENTRY, OPEN, RES
from scripts.generate_batch1433_box697_closeout import H, ID, OCC, U, load_old

BOX, DATE, P = 726, "2026-12-06", "b1462-box726-"
OUT = ROOT / f"research/evidence-box726-closeout_batch-1462_{DATE}.json"
FRANK = ("The exact protected field retrieves both one Army card that agrees on name and another card with a different "
         "given name and surname. No independently linked record resolves the collision. The previously attributed "
         "civilian classification and intake date are withheld pending signed or independently corroborated records.")
JANE = ("The unusual exact name connects the index to the Georgetown OSS finding aid and Ridgefield's dated "
        "civic lecture. The speaker's own activity is documented, but neither employer nor exact OSS appointment "
        "date is established; her relatives' appointments are not evidence of her employment.")
EDWARD = ("The Gazette names Edward Charles Smith-Ross in the Royal Air Force in 1936, as an acting squadron "
          "leader in the Reserve of Air Force Officers in 1944, and as a wing commander in 1946. The consistent "
          "official identity is not evidence of continuous tenure at one rank, a particular unit or a direct transfer to OSS.")
RICHARD = ("The exact protected field and name agree with a December 1942 Enlisted Reserve Corps card. "
           "Institutional records document a 1944 Penn State graduation independently. The two records do not "
           "establish where he studied in December 1942, when he entered active duty, or his first OSS assignment.")
HOWARD = ("The exact unusual full name, professional field, dated 1940 Berkeley conference and Army "
          "author biography link the professor to the OSS veteran. The contemporary record anchors teaching to "
          "1940. The precise Berkeley tenure and sequence into OSS are not established by those sources.")
WILLIAM_A = ("The exact protected field and name agree with a May 1944 Army card that reports commercial art. "
             "The artist biography reports newspaper sketch work and later freelancing. Independent records support "
             "his identity as the illustrator, but not the employers' contracts or the precise dates of that work.")
TEMP = "needs_temporal_review"
DOCUMENTED = "documented_prewar_employer_found"

# Exact display name, prior disposition, assessed identity, new disposition, evidence, next archival check.
ROWS = {
    (436,19):("Wilfred A Smith",ARCHIVE,U,ID,"Five literal Army leads have no linkage to this filing. The old directory leads are either of an earlier generation or otherwise uncorroborated.",
              "Find the signed full name and at least two contemporaneous identifying facts."),
    (436,20):("Wilfred J Smith",ARCHIVE,U,ID,"The printed Lt Col and six name-only Army leads do not establish prior employment or independently verify the officer's identity.",
              "Read signed full name, commission and first duty records."),
    (436,21):("Willard A Smith",OCC,H,OCC,"The exact nonshared protected field identifies the January 1942 intake. The secondary-school teaching and principal category names no school and does not identify an exact role.",
              "Find the school's name and appointment dates; distinguish Willard A from Williard E."),
    (436,22):("William F Smith",ARCHIVE,U,ID,"The literal band saturated. No protected field or other reliable corroborator supports assigning a namesake's employment.",
              "Obtain the signed middle name and two independent period identifiers."),
    (436,23):("William W Smith",OCC,H,OCC,"The exact protected field identifies a February 1942 Army intake despite the saturated name band. The driving category names no employer or specific driving work.",
              "Find the actual workplace and first posting or OSS transfer."),
    (436,24):("William M Smith",ARCHIVE,U,ID,"The comparison-only padded field misses and the common-name literal band saturated.",
              "Examine the original unpadded field, signed identity and employment or service record."),
    (436,25):("William H Smith",ARCHIVE,H,ARCHIVE,"The protected field and name agree, but the Army card dates to January 1946, after formal OSS dissolution, and its civilian code has no established meaning. It does not establish a pre-OSS event.",
              "Find an earlier independently dated service or work record; do not turn this later intake into a pre-OSS posting."),
    (436,26):("William C Smith",OCC,H,OCC,"The exact identifier resolves the April 1943 Army card, which indicates a broad chauffeur and driver category. No company is named.",
              "Identify the workplace and check earliest service orders."),
    (436,27):("William A Smith",DOCUMENTED,H,DOCUMENTED,WILLIAM_A,
              "Verify the earlier newspapers and illustration clients from contemporaneous bylines or work records and locate the first OSS appointment."),
    (436,28):("William Smith",ARCHIVE,U,ID,"The uninitialed name saturated the literal Army band and offers no secure bridge to one of the neighboring initialed records.",
              "Obtain the signed full name and independent earlier work or service identifiers."),
    (436,29):("William J Smith",ARCHIVE,U,ID,"The padded comparison is nonunique and provides no acceptable card. The literal name band saturated; do not assume this identifies another William Smith.",
              "Verify the original protected field and two period identity clues."),
    (436,30):("Williard E Smith",ARCHIVE,U,ARCHIVE,"The printed Williard spelling is distinct from Willard A. Available literal results do not link a dated workplace to this jacket.",
              "Read the signed name and first dated employment or duty."),
    (436,31):("Wilma D Smith",ARCHIVE,U,ARCHIVE,"No independently linked earlier employer follows from the available exact and variant leads.",
              "Find a signed full name and earlier work or appointment in the original records."),
    (436,32):("Wingate Smith",ARCHIVE,U,ARCHIVE,"The indexed Capt and unusual given name have no corroborated full-name bridge to a particular officer's biography or prior employer.",
              "Verify signed name, branch and exact appointment before assigning an earlier record."),
    (436,33):("Wylie D Smith",ARCHIVE,U,ID,"One literal Army lead remains uncorroborated, and the comparison-only padded field misses.",
              "Read the original unpadded field and signature and check the earliest work statement."),
    (436,34):("F E Smither",ARCHIVE,U,ARCHIVE,"The two printed initials do not establish a full name. Comparable Smith and Smither filings cannot supply his or her identity or work.",
              "Identify the person from a signed original and independently dated employment or duty paperwork."),
    (436,35):("Jane Smith-Hutton",ARCHIVE,H,TEMP,JANE,
              "Request the dated appointment or signed work history and examine Georgetown's biographical material. Do not infer when the civic talk fell relative to OSS."),
    (436,36):("Frank R Smithka",ARCHIVE,U,ID,"The exact protected field missed in the bounded Army comparison. Similar surnames do not verify a dated role for this filing.",
              "Check original spelling, protected field and branch before matching another record."),
    (436,37):("Edward C Smith-Ross",ARCHIVE,H,ARCHIVE,EDWARD,
              "Find the actual order or attachment date into OSS and the last RAF unit; do not use the printed grade as a unit or transfer date."),
    (436,38):("Andre V Smolianinoff",ARCHIVE,H,ARCHIVE,"The exact rare surname and first name appear in the Hoover OSS narrative. It documents wartime service, not a civilian employer, prior Navy assignment or the last pre-OSS affiliation.",
              "Request the signed personnel and naval records; test Roman-letter variants without replacing the printed spelling."),
    (436,39):("Frank G Smolinski",OCC,"conflicting",ID,FRANK,
              "Check the original protected field and an independently dated duty or work record to resolve the two Army records."),
    (436,40):("Carl A Smollar",ARCHIVE,U,ID,"A single literal Army lead provides no protected bridge to row 40. The exact agreement for row 41 is not transferred to this filing.",
              "Compare both signed original files and record whether they independently support the same identity."),
    (436,41):("Carl A Smollar",OCC,H,OCC,"The exact nonshared field identifies the January 1942 Army intake for row 41 only. The mining-machine and miner category names no mine, operator or petroleum company.",
              "Find the mine or prior employer and retain the distinction from row 40."),
    (436,42):("Nick Smoltz",ARCHIVE,U,ARCHIVE,"No independently linked evidence expands the printed name to Nicholas or assigns a dated workplace.",
              "Verify signed full name, spelling and earliest documented employment or military duty."),
    (436,43):("Roy W Smurr",ARCHIVE,U,ID,"The nonshared exact protected comparison misses. Uncorroborated namesakes do not supply an employer.",
              "Check original identifier and signed spellings, then verify a period workplace or assignment."),
    (436,44):("Laura Z Smusz",ARCHIVE,U,ARCHIVE,"No evidence independently links the earlier name or spelling variants to this indexed filing and a dated workplace.",
              "Verify signed full name and earlier work from the original folder."),
    (436,45):("Rost R Smylie",OCC,H,OCC,"The rare exact name and protected field date the February 1943 intake and broad manufacturing-foreman classification. A later similarly named company does not identify the 1943 employer.",
              "Find a period work statement or independently dated employer directory."),
    (436,46):("Richard D Smyser",OCC,H,OCC,RICHARD,
              "Find dated attendance, activation and OSS records; keep the degree separate from the reserve card's generic student classification."),
    (437,1):("Howard M Smyth","verified_employer_found",H,DOCUMENTED,HOWARD,
             "Find Berkeley personnel records and the original OSS appointment to test continuity, tenure and the last civilian employer."),
    (437,2):("Edith W Smythe",ARCHIVE,U,ARCHIVE,"No independently corroborated employment record follows from the exact and variant leads. The spelling differs from the preceding Smyth filing.",
             "Verify signed full name and dated appointment or prior work."),
    (437,3):("Sarah E Smythe",ARCHIVE,U,ARCHIVE,"The surname and initials do not establish a link to another Smyth or Smythe career. No dated employer is securely identified.",
             "Obtain signed original identity and work or institution references."),
}

# Factual Army events and original code labels, independently bounded.
CARDS = {
    (436,21):("030142","031",ENTRY,"SMITH WILLARD A",171,"Teachers (secondary school) and principals","willard-a-smith-row21"),
    (436,23):("100242","736",ENTRY,"SMITH WILLIAM W",174,"Chauffeurs and drivers, bus, taxi, truck, and tractor","william-w-smith-row23"),
    (436,25):("180146","345",ENTRY,"SMITH WILLIAM H",None,None,None),
    (436,26):("130443","736",ENTRY,"SMITH WILLIAM C",174,"Chauffeurs and drivers, bus, taxi, truck, and tractor","william-c-smith"),
    (436,27):("290544","044",ENTRY,"SMITH WILLIAM A",171,"Commercial artists","william-a-smith"),
    (436,39):("200443","316",ENTRY,"SMOLINSKI FRANK G",172,"Farm hands, general farms","frank-g-smolinski"),
    (436,41):("300142","721",ENTRY,"SMOLLAR CARL A",174,"Miners and mining-machine operators","carl-a-smollar-row41"),
    (436,45):("110243","592",ENTRY,"SMYLIE ROST R",175,"Foremen, manufacturing","rost-r-smylie"),
    (436,46):("151242","992",RES,"SMYSER RICHARD D",304,"Student",None),
}
EXCLUDED = {(436,25),(436,39)}
PADDED = {(436,24),(436,29),(436,33)}
MISSES = PADDED|{(436,36),(436,43)}
LITERAL = {19:5,20:6,21:19,33:1,39:1,40:1,41:1,45:1,46:1}
SATURATED = {22,23,24,25,26,27,28,29}
RANK = {20:"Lt Col",27:"Sgt",32:"Capt",37:"Wing C"}


def verify(db,archive):
    rows=db.execute("""SELECT s.source_page,s.source_row_number,p.display_name,coalesce(s.rank_raw,''),
        coalesce(s.notes_raw,''),s.archive_location,s.last_name,s.first_name,s.middle_name_or_initial,s.suffix,
        coalesce(s.serial_number_normalized,''),s.source_record_id,p.person_id FROM source_records s
        JOIN person_source_links l USING(source_record_id) JOIN person_entities p USING(person_id)
        WHERE s.box_number=? ORDER BY 1,2""",(BOX,)).fetchall()
    assert [tuple(v)[:6] for v in rows]==[(g,r,v[0],RANK.get(r,"") if g==436 else "",
                                            "","230/86/41/01") for (g,r),v in ROWS.items()]
    ids,diag=plan(db,436,437,True)
    keys={tuple(v[-2:]) for v in rows}
    selected={k:(v["page"],v["row"]) for k,v in diag.items() if k in keys}
    assert len(selected)==14 and set(selected.values())==set(CARDS)|MISSES
    assert all(diag[k]["shared_identifier"]==(pos==(436,29)) and diag[k]["comparison_basis"]==
               ("seven_digit_zero_padded_lead" if pos in PADDED else "exact_eight_digit") for k,pos in selected.items())
    actual={}
    conflicts=[]
    for a in _verified_scan(archive,ids,ARMY_BULK_SHA256)[0]:
        pos=selected.get((a.source_record_id,a.person_id))
        if pos is None:
            continue
        if a.alignment=="name_conflict":
            assert "SMOLINSKI" not in a.army_name.split() and "FRANK" not in a.army_name.split()
            conflicts.append(pos)
        else:
            assert a.alignment=="name_agrees" and pos not in actual
            actual[pos]=(a.entry_date_code,a.occupation_code,a.card_layout,a.army_name)
    assert actual=={pos:v[:4] for pos,v in CARDS.items()} and conflicts==[(436,39)]
    counts={}
    for start in range(0,len(rows),12):
        probes={f"{g}-{r}":NameProbe(tuple(_tokens(" ".join(filter(None,(s,f,m,z))))),v,True)
                for g,r,_,_,_,_,s,f,m,z,v,_,_ in rows[start:start+12]}
        counts.update({k:(len(h.leads),h.saturated) for k,h in scan_name_leads_bounded(archive,probes).items()
                       if h.leads or h.saturated})
    assert counts==({f"436-{r}":(v,False) for r,v in LITERAL.items()}|{f"436-{r}":(0,True) for r in SATURATED})


def roles(pos):
    if pos==(436,35):
        return [result("lwv","League of Women Voters","Guest speaker at a civic meeting","professional_affiliation","medium",C,
                       "Local chronology reports April 5, 1943",OPEN,
                       "Ridgefield's historical chronology records Jane Smith-Hutton speaking to the local League of Women Voters.",
                       "This dates a civic engagement, not membership, pay, a job, or its relation to an OSS appointment.",
                       ("ridgefield",),("georgetown",),start="1943-04-05",end="1943-04-05",
                       location=("Ridgefield","Connecticut","United States"))]
    if pos==(437,1):
        return [result("aha-branch","Pacific Coast Branch of the American Historical Association",
                       "Chair of the local arrangements committee","professional_affiliation","high",A,
                       "December 29–31, 1940 conference; not appointment tenure",EARLY,
                       "The contemporary proceedings identify Howard McGaw Smyth as chair of local arrangements for the Berkeley meeting.",
                       "The conference role predates formal OSS and is separate from university employment. The association is not a second employer.",
                       ("aha",),("army-history",),start="1940-12-29",end="1940-12-31",
                       location=("Berkeley","California","United States"))]
    if pos not in CARDS or pos in EXCLUDED:
        return []
    dt,_,layout,*_=CARDS[pos]
    when=historical_entry_date(dt)
    event="Enlisted Reserve Corps entry" if layout==RES else "Army intake"
    early=pos in {(436,21),(436,23),(436,41)}
    timing=("Reserve entry does not date active-duty reporting, attendance, first posting or OSS entry." if layout==RES else
            "The intake predates formal OSS but does not identify COI service or the first unit." if early else
            "The card dates Army intake, not a specific unit, posting or OSS transfer.")
    return [result("army","U.S. Army",event+"; first posting not established","military_assignment","high",A,
                   "Dated Army-card event only",EARLY if early else OPEN,f"The Army card records {event} on {when}.",
                   timing,("army","tech"),start=when)]


EXTRA = {
    (436,27):("smith-bio","smith-md"),
    (436,35):("georgetown","ridgefield"),
    (436,37):("raf36","raf44","raf46"),
    (436,38):("hoover",),
    (436,46):("uaa","penn-history"),
    (437,1):("army-history","aha"),
}


def docs(g,p,old):
    idx,army,tech,codes=official()
    out=[dict(index_doc(idx,p,g,19 if g==436 else 1,BOX),
              locator=f"Printed p. {g}, "+("rows 19–46" if g==436 else "rows 1–3")+"; protected fields withheld")]
    def prior(k,previous,**changes):
        rec,=(a for v in old for a in v["sources"] if a["key"]==previous)
        out.append(dict(rec,key=p+k,**changes))
    if g==436:
        out.extend([dict(army,key=p+"army",locator="Bounded Box 726 field and literal comparisons; protected fields withheld"),
                    dict(tech,key=p+"tech",locator="PDF images 44–46; entry types, date and civilian classification fields")])
        for n in (171,172,174,175,304):
            out.append(dict(codes,key=p+f"code{n}",stable_url=codes["stable_url"]+f"#page={n}",
                            locator=f"PDF image {n}; Army civilian classification"+("; change no. 11, students" if n==304 else "")))
        for k,old_key in (("smith-bio","william-arthur-smith-biography-b893"),("smith-md","mdta-william-arthur-smith-b893"),
                          ("georgetown","georgetown-jane-smith-hutton-b893"),("raf36","london-gazette-smith-ross-1936-b893"),
                          ("raf46","london-gazette-smith-ross-1946-b893"),("hoover","hoover-oss-smolianinoff-b893"),
                          ("uaa","uaa-richard-d-smyser-b893")):
            prior(k,old_key)
        for k,url,title,author,repo,date,loc,q in (
            ("ridgefield","https://ridgefieldhistoricalsociety.org/wp-content/uploads/2023/08/JFS-RIDGEFIELD-TIMELINE-4-27-21.pdf#page=290",
             "Ridgefield Timeline","Jack Sanders","Ridgefield Historical Society",None,
             "PDF image 290; entry dated April 5, 1943, records Jane Smith-Hutton speaking",C),
            ("raf44","https://www.thegazette.co.uk/London/issue/36309/supplement/18/data.pdf#page=1",
             "Supplement to The London Gazette, New Year Honours","The London Gazette","The National Archives (United Kingdom)",
             "1944-01-01","Supplement p. 18; acting Squadron Leader, Reserve of Air Force Officers; protected field omitted",A),
            ("penn-history","https://www.psu.edu/news/campus-life/story/university-park-pennsylvania",
             "University Park, Pennsylvania","Penn State","Penn State",None,
             "Institutional history and the 1953 change from college to university",B),
        ):
            out.append(source(p+k,url,title,author,repo,date,loc,q))
    else:
        prior("army-history","cmh-howard-mcgaw-smyth-b894",locator="The Authors, printed p. viii; names the universities and distinguishes OSS from later State work")
        prior("aha","aha-howard-mcgaw-smyth-b894",locator="Printed p. 89, PDF image 113; December 29–31, 1940; Berkeley professor, paper and arrangements committee")
    return out


def orgs(g,p,db):
    if g==437:
        return [
            existing_org(db,p+"berkeley","dd5d0a44-0368-5e91-a5d3-074de36840ed"),
            dict(key=p+"aha-branch",canonical_name="Pacific Coast Branch of the American Historical Association",
                 historical_name="Pacific Coast Branch of the American Historical Association",
                 organization_type="professional association branch",sector="academia_and_research",country="United States",
                 parent_organization_id="88fa86b3-ca6f-54ea-befc-b4c08c8b2739",
                 normalization_notes="Historical association branch identified by its own proceedings; separate from both the parent association and the meeting host."),
        ]
    penn=existing_org(db,p+"penn","70ef178b-497f-572c-b7b7-1a45c0d39135")
    if "Pennsylvania State College" not in penn["aliases"]:
        penn["aliases"].append("Pennsylvania State College")
    renaming="Pennsylvania State College was the institutional name in 1944; Pennsylvania State University dates to 1953."
    penn["normalization_notes"]=" ".join(filter(None,(penn["normalization_notes"],renaming)))
    return [existing_org(db,p+"army",ARMY_ID),penn,dict(key=p+"lwv",canonical_name="League of Women Voters (Ridgefield)",
             historical_name="League of Women Voters",organization_type="local civic association",sector="labor_nonprofit_and_religion",
             city="Ridgefield",state_or_region="Connecticut",country="United States",
             normalization_notes="The local chapter hosted a documented civic talk; no membership or paid role is inferred.")]


def revise(b,old,g,p):
    def add(table,key,**edits):
        prior,=(a for v in old for a in v[table] if a["key"]==key)
        b[table].append(dict(prior,**edits))
    def links(*keys):
        return [dict(source_key=p+k) for k in keys]
    if g==437:
        timing="Berkeley teaching and academic activity are documented in December 1940. The exact tenure, last civilian employer and OSS transfer date are not established."
        old_key="howard-mcgaw-smyth-uc-berkeley-b894"
        add("affiliations",old_key,organization_key=p+"berkeley",start_date=None,end_date=None,
            date_precision="Documented by December 1940; full tenure not established",
            immediate_pre_oss=False,last_civilian_pre_service=False,pre_oss_temporal_basis=EARLY,research_notes=timing)
        add("claims","employment-"+old_key,claim_type="other_pre_oss_affiliation",
            claim_text="Howard McGaw Smyth taught modern European history at the University of California, Berkeley; he is documented there by December 1940.",
            evidence_excerpt=None,evidence_paraphrase=HOWARD,identity_match_assessment=HOWARD,match_notes=HOWARD,
            temporal_assessment=timing,sources=links("aha","army-history"))
        add("claims","identity-howard-mcgaw-smyth-b894",evidence_excerpt=None,evidence_paraphrase=HOWARD,
            identity_match_assessment=HOWARD,match_notes=HOWARD,temporal_assessment=timing,sources=links("index","aha","army-history"))
        return
    for pos,(dt,_,_,_,n,label,slug) in CARDS.items():
        r=pos[1]
        key=f"identity-{slug}-b892" if r in {21,23} else f"identity-page436-row{r}-b893"
        why=ROWS[pos][4]
        if r==39:
            continue
        if r==25:
            timing="The matched Army intake is dated 1946-01-18. It supplies no pre-OSS service, occupation or employer."
        else:
            timing=("The reserve card records a date and broad student category, not active duty or a college." if r==46
                    else "This is the reported civilian classification on a dated card, not a dated employer or OSS predecessor.")
        add("claims",key,evidence_excerpt=None,evidence_paraphrase=why,identity_match_assessment=why,
            match_notes=why,temporal_assessment=timing,sources=links("index","army","tech"))
        if not slug:
            continue
        batch=892 if r in {21,23} else 893
        add("affiliations",f"{slug}-occupation-b{batch}",occupation=label,role_title=label,start_date=None,end_date=None,
            immediate_pre_oss=False,last_civilian_pre_service=False,pre_oss_temporal_basis=OPEN,
            date_precision=f"Army card dated {historical_entry_date(dt)}; civilian dates unknown",research_notes=timing)
        add("claims",f"occupation-{slug}-b{batch}",claim_text=f"The matched Army civilian category is {label.lower()}.",
            evidence_excerpt=None,evidence_paraphrase=f"The matched Army card and code list support {label.lower()}.",
            identity_match_assessment=why,match_notes=why,temporal_assessment=timing,sources=links("army",f"code{n}"))
    add("affiliations","frank-g-smolinski-occupation-b893",identity_confidence="conflicting",
        claim_confidence="low",publication_status="withheld_low_confidence",pre_oss_temporal_basis=OPEN,research_notes=FRANK)
    add("claims","occupation-frank-g-smolinski-b893",claim_text="The two matching protected fields do not establish the indexed person's civilian occupation.",
        claim_confidence="low",publication_status="withheld_low_confidence",evidence_excerpt=None,evidence_paraphrase=FRANK,
        identity_match_assessment=FRANK,match_notes=FRANK,temporal_assessment="No early work date is accepted from the conflicting comparison.",
        sources=links("index","army"))
    add("claims","identity-page436-row39-b893",claim_text="Two Army cards agree on a protected field but disagree on the printed name.",
        claim_confidence="conflicting",publication_status="conflicting",evidence_excerpt=None,evidence_paraphrase=FRANK,
        identity_match_assessment=FRANK,match_notes=FRANK,temporal_assessment="Neither candidate establishes the OSS or work chronology without resolving the collision.",
        sources=links("index","army"))
    add("affiliations","richard-d-smyser-penn-state-b893",organization_key=p+"penn",role_title="1944 graduate",
        date_precision="Degree year is 1944; attendance dates and the date of entry to OSS are not established",
        pre_oss_temporal_basis=OPEN,research_notes=RICHARD)
    add("claims","student-richard-d-smyser-penn-state-b893",
        claim_text="Richard D Smyser graduated from Penn State in 1944. His separately dated reserve card records student status without naming a school.",
        evidence_excerpt=None,evidence_paraphrase=RICHARD,identity_match_assessment=RICHARD,match_notes=RICHARD,
        temporal_assessment="The 1944 graduation and December 1942 reserve entry do not prove attendance dates or sequence relative to OSS.",
        sources=links("uaa","army","code304")+[dict(source_key=p+"penn-history",support_type="context_only")])
    add("claims","identity-jane-smith-hutton-b893",identity_match_assessment=JANE,match_notes=JANE,
        evidence_excerpt=None,evidence_paraphrase=JANE,temporal_assessment="The earlier OSS appointment and named employment remain unverified.",
        sources=links("index","georgetown","ridgefield"))
    add("claims","identity-edward-c-smith-ross-b893",identity_match_assessment=EDWARD,match_notes=EDWARD,
        evidence_excerpt=None,evidence_paraphrase=EDWARD,temporal_assessment="The three Gazette snapshots do not establish when he entered OSS.",
        sources=links("index","raf36","raf44","raf46"))
    add("claims","identity-andre-v-smolianinoff-b893",identity_match_assessment=ROWS[(436,38)][4],
        match_notes=ROWS[(436,38)][4],temporal_assessment="The narrative documents an OSS role rather than an earlier posting.",
        sources=links("index","hoover"))


def build(db,archive,started,completed):
    if datetime.fromisoformat(started)>datetime.fromisoformat(completed):
        raise ValueError("Review completion precedes start.")
    db.row_factory=sqlite3.Row
    verify(db,archive)
    old=[load_old(n) for n in ("evidence-page436-smith-review_batch-892_2026-10-18.json",
         "evidence-page436-smith-to-smyser-review_batch-893_2026-10-18.json",
         "evidence-page437-smyth-to-snyder-review_batch-894_2026-10-18.json")]
    fields=("sources","organizations","affiliations","claims","person_updates","research_attempts")
    out={k:[] for k in fields}
    out.update(bundle_version=P+"v1",reviewer="Before OSS: Box 726 documentary review and archive chronology")
    for g in (436,437):
        p=P+f"p{g}-"
        cases={r:(name,BOX,prior,1,identity,status,None,why,f"Box {BOX}: {follow}",
                  (*(("army",) if g==436 else ()),*EXTRA.get((g,r),())),roles((g,r)))
               for (page,r),(name,prior,identity,status,why,follow) in ROWS.items() if g==page}
        b=assemble(db,started,completed,docs(g,p,old),orgs(g,p,db),cases,
                   prefix=p,reviewer=out["reviewer"],page=g,access_date=DATE)
        for r,u,a in zip(cases,b["person_updates"],b["research_attempts"],strict=True):
            pos=(g,r)
            name,_,_,_,why,_=ROWS[pos]
            a.update(query_variant_type="box726_documentary_review",
                     query_text=f'"{name}": printed filing, bounded Army and prior search comparisons, and earlier employment or assignment chronology.'
                                +(" Documentary sources: "+", ".join(EXTRA[pos])+"." if pos in EXTRA else ""),
                     rejection_reasons=why,candidate_sources_rejected=
                     max(0,LITERAL.get(r,0)-int(pos in CARDS)) if g==436 else 0)
            if pos==(436,39):
                a["candidate_sources_rejected"]+=1
            priority,=db.execute("SELECT archival_review_priority FROM person_entities WHERE person_id=?",(u["person_id"],)).fetchone()
            if priority:
                u["archival_review_priority"]=priority
        revise(b,old,g,p)
        for k in fields:
            out[k].extend(b[k])
    return out


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    for field,kind in (("database",Path),("army-zip",Path),("started",str),("completed",str)):
        parser.add_argument("--"+field,type=kind,required=True)
    args=parser.parse_args()
    with closing(sqlite3.connect(args.database.resolve().as_uri()+"?mode=ro&immutable=1",uri=True)) as db:
        bundle=build(db,args.army_zip,args.started,args.completed)
    EvidenceBundle.model_validate(bundle)
    OUT.write_text(json.dumps(bundle,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
