"""Create the reviewed Box 752 evidence bundle from the pinned Army bulk file."""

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

BOX, DATE, P = 752, "2026-12-07", "b1488-box752-"
OUT = ROOT / f"research/evidence-box752-closeout_batch-1488_{DATE}.json"
OLD = ("evidence-page442-squillacioti-to-st-sauveur-review_batch-905_2026-10-25.json",
       "evidence-page452-carl-strahle-to-william-j-strauss-review_batch-923_2026-10-26.json",
       "evidence-page452-william-s-strauss-to-theophanes-g-strimenos-review_batch-924_2026-10-26.json")
PRE, VER, CF, TEMP = "documented_prewar_employer_found","verified_employer_found","conflicting_sources","needs_temporal_review"
STRANOVA = ("The nonshared protected comparison links the index spelling Sranova to the Army spelling Stranova. The Wilkes-Barre "
            "obituary independently agrees on the full initialized name and World War II Army service, and reports automobile repair "
            "work without dating it. That undated work does not displace the textile classification on the January 1942 card.")
STRAUBRIDGE = ("The September–October 1959 Aero Service bulletin and two institutional memorials identify the Philadelphia Princeton "
               "graduate of 1933. The bulletin dates his first Campbell Soup job to 1940, says Army service interrupted it, and "
               "distinguishes the 1946 return. St. Paul's documents Army and OSS service beginning with the February 1941 Army period, "
               "not an exact OSS transfer date. The sources do not date his individual Campbell duties before the interruption.")
STRASMICH = ("The exact Army record and independent institutional biography identify Irving H Strasmich, later known as Irving Stowe. "
             "The 1942 Providence directory lists both the Division of Taxation and legal practice. The bar history dates admission, "
             "not hiring. Neither directory entry establishes the last day of work, the order of departure, or a named law firm.")
STRATTON = ("Bowdoin documents Arthur Mills Stratton's 1942–1944 teaching at Robert College and describes joining OSS in 1944. "
            "The Drew faculty register independently corroborates the teaching years, not the OSS appointment date. "
            "American Field Service's history documents earlier volunteer ambulance service in 1942; it was not employment.")
STRAUSS = ("The French lieutenant in the OSS index matches the named OSS-era French assignment lead. The original French "
           "BCRA inventory independently records Jean Strauss under Jean Sagan, dossier 2536. It verifies the alias and "
           "supplies a second archival reference, not the dates or rank of prior service in the cited Free French unit.")

# Prior identity and research status, number of saved attempts, new identity and status, decision, next step.
ROWS = {
 442:{30:("Joseph T Sranova",H,OCC,1,H,OCC,STRANOVA,"Identify the mill or factory from a signed work history and check the date of automotive work separately.")},
 445:{7:("William T Starube",U,ARCHIVE,1,U,ARCHIVE,"The lower printed line clearly reads Starube. Neither the exact name nor the transposed Straube search establishes a wartime identity; the latter is not a correction.","Read the signature and first posting or civilian employment from the original Box 752 filing.")},
 452:{
  5:("Mario C Strambi",U,ARCHIVE,3,U,ARCHIVE,"The printed protected field has no full Army card and no exact literal match. Other Strambi wartime references do not identify Mario C.","Compare the signed name, nationality if documented, and personnel number before trying expanded Italian spellings."),
  6:("Carl O Strand",U,ARCHIVE,3,U,ID,"The padded comparison misses. Two literal Army cards have different intake dates and work categories; neither has enough independent identifiers.","Check the unpadded original field and confirm branch, birth context and first posting before accepting either."),
  7:("Philip R Strand",U,ARCHIVE,3,U,ID,"The October 1942 literal card records Enlisted Reserve Corps intake; the index is unnumbered. Neither active duty nor a civilian job follows from the match.","Inspect Reserve-to-active orders and verify the signed name and location against the personnel file."),
  8:("Gloria Strashun",U,ARCHIVE,3,U,ARCHIVE,"The Army literal probe was empty. Period search hits for Olga Strashun and for names printed on unrelated lines do not identify Gloria.","Obtain the original signed work history or wartime hiring record before pursuing candidate employers."),
  9:("David T Strasinger",H,OCC,3,H,OCC,"The exact card records April 1943 Enlisted Reserve Corps intake and a student category, not a college or active-service date. A 1985 patent is too late.","Find the school record and active-duty reporting order; do not backdate the patent assignee."),
 10:("Irving H Strasmich",H,VER,3,H,TEMP,STRASMICH,"Confirm the appointment and departure from the state tax division and private practice; compare the first Army and OSS assignments."),
 11:("John G Stratford",U,ARCHIVE,3,U,ID,"A November 1942 literal Army lead is compatible with the printed PFC but not linked by a protected field or independent unit evidence.","Corroborate the middle name, hometown and actual unit before applying the Army card or its occupation."),
 12:("Ralph N Stratis","conflicting",CF,3,"conflicting",CF,"An official honor roll and the OSS memorial identify the named wartime serviceman. The current index-protected Army card returns a different name. Its occupation is withheld.","Compare the signed jacket and the official honor-roll identity with the exact literal-card candidate before assigning its work or intake."),
 13:("Arthur Stratton",H,VER,3,H,VER,STRATTON,"Inspect the faculty contract and wartime appointment; check the start and end of American Field Service volunteering independently."),
 14:("Donald Stratton",H,OCC,3,H,OCC,"The nonshared card dates Army intake to October 1940. Its general-clerk code is not an employer, and a second literal card and the USS Arizona namesake are distinct candidates.","Find a named workplace and first posting using the signed Army identity; do not apply naval service."),
 15:("Joseph M Straub",H,OCC,3,H,OCC,"The exact Army card dates January 1941 intake. The historical cook category does not name a restaurant, institution or employer.","Obtain the civilian work statement and first unit orders."),
 16:("Suzanne Straub",U,ARCHIVE,3,U,ARCHIVE,"No literal Army bridge or corroborated period source links the index name to a workplace. The row alone does not establish military versus civilian status.","Locate signed personnel or appointment papers and check the employer and dates they report."),
 17:("Charles Straughn",U,ARCHIVE,3,U,ARCHIVE,"The zero-padded comparison and exact literal probe miss; unrelated Straughn Army mentions do not verify a shortened protected field.","Re-read the original identifier and seek the middle name, hometown and first unit."),
 18:("Kenneth H Straus",H,OCC,3,H,OCC,"The exact June 1943 Army card classifies a student, without a school or enrollment dates. Do not transfer evidence from a Strauss filing.","Find the school in the signed work and education statement and confirm dated orders."),
 19:("Walter Straus",H,OCC,3,H,OCC,"Only the exact March 1943 card is accepted; the earlier literal card is not adopted. The agents-and-appraisers residual category does not identify work, workplace or employer.","Verify signed employment and the chronology of Army and OSS service."),
 20:("Frances C Strauss",U,ARCHIVE,3,U,ARCHIVE,"Neither the Army literal probe nor initialized OSS search yields a dated workplace linked to this filing. Similar given names and the Strauss surname are insufficient.","Use the full name and wartime appointment from the original filing before matching period directories."),
 21:("Jean S Strauss",H,ARCHIVE,3,H,TEMP,STRAUSS,"Request SHD GR 28 P 11 / 111, dossier 2536, and GR 28 P 4 394/74; compare the original assignment date and grade with Box 752."),
 22:("Otto Strauss",H,OCC,3,H,OCC,"The exact October 1942 Army card differs from a December literal candidate. The residual manufacturing code supplies neither factory nor exact job title.","Locate the work history and appointment rather than inferring a factory or adopting the literal namesake."),
 23:("William J Strauss",H,OCC,3,H,OCC,"Only one of four literal candidates matches the protected field. The March 1943 card's dairy farmer code does not identify a farm, owner, employee or employment dates.","Check named agricultural employment and full service sequence; do not use the other William Strauss cards."),
 24:("William S Strauss",U,ARCHIVE,3,U,ID,"Two 1943 literal cards compete and the index provides no matching protected field. Neither occupation is applied.","Compare full signature, hometown and earliest unit; preserve this line apart from William J."),
 25:("George Strawbridge",H,PRE,3,H,VER,STRAUBRIDGE,"Seek Campbell personnel records to establish his 1940 duties and the Army appointment and OSS reassignment orders."),
 26:("Ernest H Streed","conflicting",CF,3,"conflicting",CF,"The exact shared field matches a card for Steed, not Streed. No literal Streed card corroborates the printed row; do not backfill the conflicting occupation.","Compare original signatures and identifier fields for both people and confirm first unit independently."),
 27:("Elmer E Streeter",H,OCC,5,H,OCC,"The nonshared June 1943 card matches Elmer E and gives a machinist-apprentice category with no named shop, employer or dates. It does not belong to the adjacent Elmer S.","Seek the apprenticeship agreement and dated posting using the confirmed initials; keep both filings distinct."),
 28:("Elmer S Streeter",U,ARCHIVE,3,U,ID,"This protected field misses and the literal scan does not return Elmer S. Elmer E's exact Army card is not a match to this printed filing.","Check original initials and identifier from both signed jackets and require a direct bridge before merging."),
 29:("Norman E Streeter",H,OCC,3,H,OCC,"The exact March 1945 intake matches the printed row; the February 1943 literal card is not accepted. The driver's category names no employer and has no established relationship to the date of his OSS posting.","Find the service chronology and civilian work statement; do not date the end of driving work to the intake."),
 },
}

# Match codes are audited in memory. No service numbers leave the scanner.
PINS={
 (442,30):("1942-01-20","819","name_conflict",ENTRY),
 (452,9):("1943-04-02","992","name_agrees",RES), (452,10):("1943-10-27","022","name_agrees",ENTRY),
 (452,12):("1942-09-04","736","name_conflict",ENTRY), (452,14):("1940-10-15","105","name_agrees",ENTRY),
 (452,15):("1941-01-27","226","name_agrees",ENTRY), (452,18):("1943-06-11","992","name_agrees",ENTRY),
 (452,19):("1943-03-15","148","name_agrees",ENTRY), (452,22):("1942-10-16","965","name_agrees",ENTRY),
 (452,23):("1943-03-08","304","name_agrees",ENTRY), (452,26):("1942-02-03","316","name_conflict",ENTRY),
 (452,27):("1943-06-03","794","name_agrees",ENTRY), (452,29):("1945-03-20","736","name_agrees",ENTRY),
}
PADDED={(452,6),(452,17)}
LITERAL={ (452,row): n for row,n in {6:2,7:1,9:1,10:1,11:1,12:1,14:2,15:1,18:1,19:2,22:2,23:4,24:2,27:1,29:2}.items()}
OCCS={(442,30):("joseph-t-sranova","b905"), **{(452,r):(stem,"b923") for r,stem in
      {9:"david-t-strasinger",14:"donald-stratton",15:"joseph-m-straub",18:"kenneth-h-straus",19:"walter-straus",
       22:"otto-strauss",23:"william-j-strauss"}.items()}, (452,27):("elmer-e-streeter","b924"),(452,29):("norman-e-streeter","b924")}


def verify(db,archive):
    rows=db.execute("""
      SELECT s.source_page,s.source_row_number,s.display_name,coalesce(s.rank_raw,''),
             coalesce(s.notes_raw,''),s.archive_location,s.source_record_id,p.person_id,p.identity_status,
             s.last_name,s.first_name,s.middle_name_or_initial,s.suffix,coalesce(s.serial_number_normalized,'')
      FROM source_records s JOIN person_source_links l USING(source_record_id) JOIN person_entities p USING(person_id)
      WHERE s.box_number=? ORDER BY 1,2""",(BOX,)).fetchall()
    ranks={11:"PFC",21:"LT",29:"T/5"}
    assert len(rows)==len({x[7] for x in rows})==27
    assert [x[:6] for x in rows]==[(pg,r,v[0],ranks.get(r,"") if pg==452 else "","French" if (pg,r)==(452,21) else "",
                                   "230/86/41/05") for pg,band in ROWS.items() for r,v in band.items()]
    assert all(x[8]==ROWS[x[0]][x[1]][1] for x in rows)
    keys={x[6:8]:x[:2] for x in rows}
    fields, observed = {}, {}
    for pg in ROWS:
        plans,diag=plan(db,pg,pg,True)
        for k,group in plans.items():
            fields.setdefault(k,[]).extend(x for x in group if (x.source_record_id,x.person_id) in keys)
        observed.update({keys[k]:(v["comparison_basis"],v["shared_identifier"]) for k,v in diag.items() if k in keys})
    assert set(observed)==set(PINS)|PADDED|{(452,5),(452,28)}
    assert {k for k,v in observed.items() if v[0]=="seven_digit_zero_padded_lead"}==PADDED
    assert {k for k,v in observed.items() if v[1]}=={(452,26)}
    hits={}
    for x in _verified_scan(archive,{k:v for k,v in fields.items() if v},ARMY_BULK_SHA256)[0]:
        pos=keys[x.source_record_id,x.person_id]
        assert pos not in hits
        hits[pos]=(historical_entry_date(x.entry_date_code),x.occupation_code,x.alignment,x.card_layout)
    assert hits==PINS
    exact={}
    for start in range(0,27,24):
        exact.update(scan_name_leads_bounded(archive,{x[:2]:NameProbe(tuple(_tokens(" ".join(filter(None,x[9:13])))),x[13],True)
                                                     for x in rows[start:start+24]}))
    assert not any(x.saturated for x in exact.values())
    assert {k:len(v.leads) for k,v in exact.items() if v.leads}==LITERAL
    assert exact[452,7].leads[0].card_layout==RES


def documents(old,pg,p):
    idx,army,tech,_=official()
    lo,hi=min(ROWS[pg]),max(ROWS[pg])
    block=f"Printed p. {pg}; "+(f"rows {lo}–{hi}" if lo!=hi else f"row {lo}")
    docs=[dict(index_doc(idx,p,pg,lo,BOX),locator=block),
          dict(army,key=p+"army",locator="Box 752 exact, padded and literal comparisons; protected fields omitted"),
          dict(tech,key=p+"tech",locator="PDF images 44–46; Army intake dates, category and card layout")]
    aliases={442:{"codes":"army-codes-b905"},
             452:{"codes":"army-codes-b923","codes-late":"army-codes-b924","bowdoin":"bowdoin-arthur-stratton-b923",
                  "prov":"providence-directory-irving-strasmich-b923","bar":"rijha-irving-strasmich-b923",
                  "memorial":"special-operations-memorial-ralph-stratis-b923","princeton":"princeton-george-strawbridge-b924",
                  "sps":"st-paul-george-strawbridge-b924"}}
    docs.extend(dict(prior_item(old,"sources",key),key=p+k) for k,key in aliases.get(pg,{}).items())
    new={
      442:[("obit","https://archive.timesleader.com/article/1124114/joseph-t-jake-stranova-91-of-shavertown-died-fr-2",
            "Joseph T. Stranova obituary",None,"Times Leader","2007-07-15","Obituary; Army service and undated mechanic work",C)],
      452:[
       ("aero","https://static1.squarespace.com/static/60317da24a2da7473469e513/t/6321cb78e9532900f048e1d7/1663159163590/PW1959-SEPT_%2BOCT.pdf#page=2",
        "George Strawbridge Joins Aero as Majority Stockholder","Aero Service Corporation","Prop Wash","1959",
        "September–October issue; PDF image 2, right column below portrait",B),
       ("afs","https://the-afs-archive.org/files/item/AFSwiththeFrenchArmies.pdf#page=21",
        "Friends of France: The American Field Service with the French Armies","L. D. Getter","American Field Service Archives","1990",
        "Printed pp. 16–17; PDF images 20–21; AFS ambulance volunteers in 1942",B),
       ("drew","https://digitalcollections.drew.edu/UniversityArchives/ThesesAndDissertations/THEO/PhD/2017/Petrov/openaccess/NVPetrov.pdf#page=331",
        "Robert College of Constantinople: Crossroads of Faiths, Cultures and Empires, 1863–1913","Nikolay V. Petrov","Drew University","2017",
        "PDF image 331; appendix faculty list under Arthur Stratton",C),
       ("rc","https://columbia.edu/cu/libraries/inside/projects/findingaids/scans/pdfs/Robert_College.pdf#page=33",
        "Robert College Records finding aid","Rare Book and Manuscript Library","Columbia University Libraries",None,
        "Printed p. 32; Series VI, Box 32; Faculty records including a list of former American teachers",A),
       ("green","https://www.greenpeace.org/aotearoa/story/irving-and-dorothy-stowe-mentors-to-a-movement/",
        "Irving and Dorothy Stowe: Mentors to a Movement","Rex Weyler","Greenpeace Aotearoa","2021-08-10",
        "Early life and wartime section; identity and OSS service",B),
       ("bcra","https://museedelaresistanceenligne.org/musee/doc/pdf/ressource_source/229.pdf#page=222",
        "Inventory of BCRA Files on Agents of Resistance Networks","Service historique de la Défense","Musée de la Résistance en ligne (digital copy)",None,
        "PDF image 222; GR 28 P 11 / 111, dossier 2536, Jean Strauss / Jean Sagan",A),
       ("honor","https://nara-media-001.s3.amazonaws.com/arcmedia/media/images/28/31/28-3059a.gif",
        "World War II Honor List of Dead and Missing Army and Army Air Forces Personnel from Massachusetts",
        "War Department, Adjutant General's Office","National Archives","1946",
        "NAID 305294, printed p. 27, Middlesex County, middle column; name and grade independently compared",A),
       ("patent","https://patents.google.com/patent/US4597197A/en",
        "US Patent 4,597,197: Personalized boot pullstrap","U.S. Patent and Trademark Office","Google Patents (facsimile)","1986-07-01",
        "Cover and bibliographic entry; dated postwar lead, not an employer claim",A)
      ],
    }
    docs.extend(source(p+k,url,title,author,pub,date,loc,q) for k,url,title,author,pub,date,loc,q in new.get(pg,()))
    # Existing source remains only contextual if its current copy cannot be revisited.
    if pg==452:
        c=prior_item(old,"claims","preoss-jean-strauss-free-french-b923")
        for k in sorted({x["source_key"] for x in c["sources"]}):
            docs.append(prior_item(old,"sources",k))
    return docs


def organizations(db,p,pg,old):
    if pg==445:
        return []
    orgs=[existing_org(db,p+"army-org",ARMY_ID)]
    if pg==452:
        orgs.append(existing_org(db,p+"afs-org","393fb75c-520a-5a51-91d6-0df0f0983f58"))
        orgs.extend(prior_item(old,"organizations",k) for k in ("campbell-soup-b924","free-french-forces-b923","robert-college-b923",
                                                             "rhode-island-division-taxation-b923"))
    return orgs


def roles(pg,r):
    if (pg,r) in {(442,30),(452,14),(452,15),(452,9),(452,10),(452,29)}:
        date,_,_,layout=PINS[pg,r]
        pre=(pg,r) in {(442,30),(452,14),(452,15)}
        reserve=layout==RES
        title="Enlisted Reserve Corps intake; active reporting unstated" if reserve else "Army intake; first posting not established"
        note=("The Reserve card records intake, not active duty or a named unit." if reserve else
              "This is an intake date, not a posting or transfer order, and says nothing about civilian employment end dates.")
        return [result("army-org","U.S. Army",title,"military_assignment","high" if pre else "medium",A,
                       "Day of intake; not an assignment date",EARLY if pre else OPEN,
                       f"The matched Army card records intake on {date}.",note,
                       ("army","tech"),(("obit",) if pg==442 else ()),start=date)]
    if (pg,r)==(452,13):
        return [result("afs-org","American Field Service","Volunteer ambulance driver","volunteer","high",B,
                       "Volunteer service attested in 1942, not the dates of enrollment or departure",EARLY,
                       "The American Field Service archive history names Arthur Stratton among its ambulance volunteers in 1942.",
                       "The report and Bowdoin chronology establish earlier service, but neither fixes the length of this volunteer role.",
                       ("afs",),("bowdoin",))]
    if (pg,r)==(452,25):
        return [
            result(None,None,"Securities sales representative; firm unnamed","employment","medium",B,
                   "After Princeton graduation in 1933 and before joining Campbell in 1940",
                   EARLY,"The Aero Service bulletin describes earlier securities sales but does not identify a firm.",
                   "The later named brokerage is not projected backward into the 1930s.",("aero",),("princeton",),field="unnamed"),
            result("army-org","Quartermaster Corps, U.S. Army","Wartime Army service; OSS transfer date unknown","military_assignment","medium",B,
                   "Army service began February 1941; Quartermaster Corps posting dates not specified",EARLY,
                   "St. Paul's reports Army service, including Quartermaster Corps and OSS, beginning in February 1941.",
                   "This establishes broad Army service before OSS was formed; the exact corps-to-OSS sequence is not established.",
                   ("sps",),("aero","princeton"),start="1941-02")
        ]
    return []


def build(db,archive,started,completed):
    if datetime.fromisoformat(completed)<datetime.fromisoformat(started):
        raise ValueError("Review completion precedes start.")
    verify(db,archive)
    old=[load_old(f) for f in OLD]
    out={}
    for pg,rows in ROWS.items():
        p=f"{P}p{pg}-"
        refs={442:{30:("codes","obit")}, 452:{
            9:("patent",),10:("prov","bar","green"),12:("honor","memorial"),13:("bowdoin","afs","drew","rc"),
            21:("bcra",),25:("aero","sps","princeton")}}.get(pg,{})
        variants={(442,30):["Joseph T Stranova"],(452,10):["Irving Harold Strasmich","Irving Stowe"],
                  (452,13):["Arthur Mills Stratton"],(452,21):["Jean Strauss","Jean Sagan"]}
        cases={r:(v[0],BOX,v[2],v[3],v[4],v[5],variants.get((pg,r)),v[6],f"Box 752: {v[7]}",
                  ("army",*refs.get(r,()),*(("tech","codes-late" if r>=27 and pg==452 else "codes")
                  if (pg,r) in OCCS else ())),roles(pg,r)) for r,v in rows.items()}
        b=assemble(db,started,completed,documents(old,pg,p),organizations(db,p,pg,old),cases,prefix=p,page=pg,access_date=DATE,
                   reviewer="Before OSS Box 752: employer and military chronology, French inventory and contested protected identities")

        def amend(kind,key,**updates):
            b[kind].append(dict(prior_item(old,kind,key),**updates))

        def cite(*keys,context=()):
            return [dict(source_key=p+k) for k in keys]+[dict(source_key=p+k,support_type="context_only") for k in context]

        for (page,r),(stem,batch) in OCCS.items():
            if page!=pg:
                continue
            code="codes-late" if r>=27 and pg==452 else "codes"
            day,_,_,layout=PINS[pg,r]
            timing=f"{day} dates {'Reserve Corps' if layout==RES else 'Army'} intake, not the end of civilian work or enrollment."
            amend("affiliations",f"{stem}-occupation-{batch}",relationship_type="student" if pg==452 and r in {9,18} else "unknown",
                  end_date=None,employer_name_status=None,pre_oss_temporal_basis=OPEN,date_precision=timing,research_notes=timing)
            amend("claims",f"occupation-{stem}-{batch}",evidence_excerpt=None,temporal_assessment=timing,
                  sources=cite("army",code,context=("tech",)))
        if pg==442:
            amend("claims","identity-joseph-t-sranova-b905",identity_match_assessment=STRANOVA,
                  match_notes=STRANOVA,sources=cite("index","army",context=("obit",)))
        if pg==452:
            amend("affiliations","george-strawbridge-campbell-b924",start_date="1940",end_date=None,role_title=None,occupation=None,
                  date_precision="Joined in 1940; service interrupted the job by the reported February 1941 Army entry",
                  pre_oss_temporal_basis="strongly_date_bounded",claim_confidence="high",publication_status="published",
                  employer_name_status="named",research_notes=STRAUBRIDGE)
            amend("claims","prewar-george-strawbridge-campbell-b924",claim_text="Campbell Soup Company was George Strawbridge's documented last civilian employer before Army service.",
                  evidence_excerpt=None,evidence_paraphrase=STRAUBRIDGE,identity_match_assessment=STRAUBRIDGE,match_notes=STRAUBRIDGE,
                  temporal_assessment=STRAUBRIDGE,claim_confidence="high",publication_status="published",sources=cite("aero","princeton",context=("sps",)))
            amend("affiliations","irving-strasmich-ri-taxation-b923",start_date=None,end_date=None,last_civilian_pre_service=False,
                  pre_oss_temporal_basis=EARLY,date_precision="Recorded in 1942; appointment and end dates unstated",research_notes=STRASMICH)
            amend("claims","last-civilian-irving-strasmich-tax-b923",claim_type="other_pre_oss_affiliation",
                  claim_text="Irving H Strasmich was listed as tax research director for the Rhode Island Division of Taxation in 1942.",
                  evidence_excerpt=None,evidence_paraphrase=STRASMICH,temporal_assessment=STRASMICH,match_notes=STRASMICH,
                  sources=cite("prov",context=("bar","army","green")))
            amend("affiliations","irving-strasmich-law-practice-b923",start_date=None,end_date=None,last_civilian_pre_service=False,
                  organization_name_as_found=None,employer_name_status=None,relationship_type="unknown",pre_oss_temporal_basis=EARLY,
                  date_precision="Listed in 1942; dates and name of firm not established",claim_confidence="medium",
                  publication_status="publish_qualified",research_notes=STRASMICH)
            amend("claims","last-civilian-irving-strasmich-law-b923",claim_type="occupation",
                  claim_text="The 1942 directory separately listed Irving H Strasmich as a lawyer without naming a firm.",
                  evidence_excerpt=None,evidence_paraphrase=STRASMICH,temporal_assessment=STRASMICH,match_notes=STRASMICH,
                  claim_confidence="medium",publication_status="publish_qualified",sources=cite("prov",context=("bar","army","green")))
            amend("affiliations","arthur-stratton-robert-college-b923",research_notes=STRATTON)
            amend("claims","immediate-arthur-stratton-b923",evidence_excerpt=None,evidence_paraphrase=STRATTON,
                  match_notes=STRATTON,sources=cite("bowdoin",context=("drew","rc","afs")))
            amend("affiliations","jean-strauss-free-french-b923",end_date=None,role_title="Reported former Free French military service",
                  date_precision="Noted as former in July 1944; original posting and OSS entry dates unstated",
                  pre_oss_temporal_basis=OPEN,research_notes=STRAUSS)
            prior=prior_item(old,"claims","preoss-jean-strauss-free-french-b923")
            amend("claims","preoss-jean-strauss-free-french-b923",claim_text="A compiled roster reports prior Free French military service for Jean Strauss.",
                  evidence_excerpt=None,evidence_paraphrase=STRAUSS,temporal_assessment=STRAUSS,match_notes=STRAUSS,
                  sources=prior["sources"]+cite(context=("bcra",)))
            amend("claims","identity-jean-strauss-b923",evidence_excerpt=None,evidence_paraphrase=STRAUSS,match_notes=STRAUSS,
                  identity_match_assessment=STRAUSS,sources=cite("index","bcra"))
            amend("claims","identity-ralph-stratis-b923",evidence_excerpt=None,
                  evidence_paraphrase="The Middlesex County Army honor roll independently records Ralph Stratis and his grade. The memorial confirms the initialized name and OSS service; neither supplies a civilian employer.",
                  match_notes=ROWS[452][12][6],sources=cite("honor","memorial","index",context=("army",)))
        for r,u,a in zip(rows,b["person_updates"],b["research_attempts"],strict=True):
            v=rows[r]
            u["archival_review_priority"],=db.execute("SELECT archival_review_priority FROM person_entities WHERE person_id=?",(u["person_id"],)).fetchone()
            a.update(query_text=f'"{v[0]}": printed p. {pg} row {r}; Army comparison; exact and variant name, period work and archival context.',
                     query_variant_type="box752_documentary_review",rejection_reasons=v[6],
                     candidate_sources_rejected=int(pg==445 or (pg==452 and r in {6,7,9,11,12,14,19,22,23,24,26,28,29})))
        for k,v in b.items():
            if isinstance(v,list):
                out.setdefault(k,[]).extend(v)
            else:
                out[k]=v
    out["bundle_version"]=P+"v1"
    EvidenceBundle.model_validate(out)
    return out


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    for field,kind in (("database",Path),("army-zip",Path),("started",str),("completed",str),("output",Path)):
        parser.add_argument("--"+field,type=kind,required=field!="output",default=OUT if field=="output" else None)
    args=parser.parse_args()
    with closing(sqlite3.connect(args.database.resolve().as_uri()+"?mode=ro&immutable=1",uri=True)) as db:
        bundle=build(db,args.army_zip,args.started,args.completed)
    args.output.write_text(json.dumps(bundle,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
