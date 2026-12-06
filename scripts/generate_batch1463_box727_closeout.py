"""Recheck Box 727 and document separate early Polish and Allied affiliations."""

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
from scripts.generate_batch1064_opening_bundle import A, ROOT, source
from scripts.generate_batch1163_page253_documentary import result
from scripts.generate_batch1166_page256_documentary import assemble
from scripts.generate_batch1270_access_resolutions import index_doc
from scripts.generate_batch1276_box527_recheck import ARCHIVE, C, existing_org
from scripts.generate_batch1280_box541_recheck import ARMY_ID
from scripts.generate_batch1388_box652_closeout import EARLY, ENTRY, OPEN
from scripts.generate_batch1433_box697_closeout import H, ID, OCC, U, load_old

BOX, PAGE, DATE, P = 727, 437, "2026-12-06", "b1463-box727-"
OUT = ROOT / f"research/evidence-box727-closeout_batch-1463_{DATE}.json"
SC = ("The uncommon exact Polish name, branch and compatible grade progression connect the indexed major, the "
      "1945 OSS award record, the Polish Army officer register and order correction, and the prewar assignment "
      "documented in scholarship from personnel records. The 1921 and 1936 assignments are dated independently; "
      "none establishes the last unit or an effective transfer date into OSS.")
JS = ("The rare exact name and Polish Army notation agree with the named Polish personnel in Micgiel's OSS "
      "archival history. Its index cross-references Zygfryd Kowalski, a research variant. The roster does not "
      "identify an earlier employer, earlier unit, or transfer date; leave those fields unresolved.")
ARTHUR = ("The exact protected field reaches an Army card that transposes letters in the common given name to Arthru. "
          "The surname and initial agree, but a second independent corroborator is absent. The prior occupation "
          "is withheld pending a signed or dated cross-reference to this filing.")
JOHN = ("The exact protected field reaches an Army card with a materially different given name and surname. "
        "Neither its work nor its Army entry is assigned to John T Snyder.")
JACQUES = ("The exact full name and nonshared protected field agree on the Army intake card. The National Park Service "
           "narrative uses Jacques F Snyder and independently identifies prior Canadian service, Army Air Corps "
           "language training and OSS recruitment. Its memoir footnotes use a different middle initial; the "
           "narrative is retained with that caveat rather than silently equating the footnote to the index.")
SNOWER = ("The uncommon exact name, Harvard's contemporary degree list and the obituary's matching degree, year and "
          "wartime OSS account support William Snower Jr. The obituary distinguishes Andover graduation, Harvard "
          "study and the Army language program. These are not named employers.")
TH = ("The National Park Service places language training during Army Air Corps service and before OSS recruitment. "
      "It does not give an exact training interval, a dated transfer order or the exact final posting.")
VARIANTS = {6:["William K Snedeker"],19:["William Snower Jr"],22:[],38:["Zygfryd Kowalski"]}

# Indexed display name, prior disposition, current identity, new disposition, evidence, next action
ROWS = {
    4:("James F Snapp",ARCHIVE,U,ID,"One literal Army lead lacks an independent documentary bridge; name similarity does not identify an employer.",
       "Verify signed full name and a period occupational or posting record."),
    5:("Paul A Snearline",ARCHIVE,U,ID,"The comparison-only padded field missed. One literal lead without a second bridge does not identify the earlier workplace.",
       "Verify the original field and a signed dated work history."),
    6:("William K Snedecker",OCC,H,OCC,"The nonshared protected field, exact given name and initial connect the uncommon Snedecker filing to Army form Snedeker, which omits one letter. The architects code names no firm or license.",
       "Find a signed work record and identify the employer independently of the occupational category."),
    7:("Daniel T Snell",ARCHIVE,U,ID,"One literal Army lead cannot attach an occupation or rank to the indexed row.",
       "Check signed full name and corroborate initial service or work."),
    8:("Harry D Snell",ARCHIVE,U,ID,"The eligible exact field misses in the Army series. Neither an enlistment nor a workplace can be assigned without independent documentation.",
       "Check the original field and dated identity clues."),
    9:("William M Snelling",ARCHIVE,U,ARCHIVE,"The bounded literal check and earlier candidate reviews do not connect a named employer to the indexed person.",
       "Find a signed middle name, geography or unit and a dated earlier employer."),
    10:("Charles C Snider",ARCHIVE,U,ID,"The eligible exact field misses. Similar Snyder spellings and proximate Charles filings cannot supply a job.",
        "Check the signed spelling and original field against an independent record."),
    11:("R H Snider",ARCHIVE,U,ARCHIVE,"The index supplies two initials without a corroborated expansion. No work or military branch is attributed.",
        "Find the signed name and initial appointment or work history before expanding either initial."),
    12:("Paul C Snodgrass",ARCHIVE,U,ID,"The printed Snodgrass filing has a protected field not eligible for this bounded Army comparison. The parallel Snodgress spelling does not document a duplicate.",
        "Compare the two original signed jackets and their prior work or unit dates before considering a cross-link."),
    13:("Roy L Snodgrass",OCC,H,OCC,"The exact nonshared field and name identify the May 1942 Army record. The mechanical-treatment-of-metals group does not name an employer, plant or specific trade.",
        "Identify the actual company or worksite and first duty posting."),
    14:("Paul C Snodgress",ARCHIVE,U,ID,"The printed Snodgress filing lacks a protected field. No record permits adopting the similarly spelled Paul C Snodgrass filing as its identity.",
        "Compare signed names and independent date, unit and employment evidence rather than merging the rows."),
    15:("Davis W Snow",ARCHIVE,U,ARCHIVE,"The exact spelling has no corroborated workplace or earlier service record in the sources reviewed.",
        "Find signed full name and dated organizational or service clues."),
    16:("Harold C Snow",ARCHIVE,U,ARCHIVE,"The earlier candidates and the current literal scan establish no dated earlier affiliation for this filing.",
        "Find an original application or work reference and independently confirm the middle name."),
    17:("Charles R Snowden",ARCHIVE,U,ID,"Two literal Army candidates cannot distinguish this Charles R Snowden. The first filing lacks a protected bridge to the second.",
        "Compare both jackets' signatures and independent dated documentation without transferring either person's history."),
    18:("Charles R Snowden",ARCHIVE,U,ID,"The second filing supplies a separate protected field, but no acceptable Army match or independently corroborated employer.",
        "Check the original protected field and signed identity against period work and assignment sources."),
    19:("William Snower",ARCHIVE,H,OCC,SNOWER,
        "Check the precise University of Minnesota training and transfer date; do not infer paid work from education."),
    20:("Joseph Snoy",ARCHIVE,U,ID,"The exact protected comparison misses. Uncorroborated similarly named civilian histories are not assigned.",
        "Verify signed name and an independently dated workplace or assignment."),
    21:("Andrew J Snyder",ARCHIVE,H,ARCHIVE,"The name and field match an Army entry dated November 19, 1945, after formal dissolution of OSS. The civilian classification has no established meaning; the card supplies no pre-OSS event.",
        "Obtain direct earlier work or service evidence before drawing a relationship to the indexed OSS filing."),
    22:("Arthur L Snyder",OCC,"conflicting",ID,ARTHUR,
        "Find a signed given name and an independent posting or employment record before reinstating an occupation."),
    23:("Clarke C Snyder",ARCHIVE,U,ARCHIVE,"The printed Clarke spelling remains in the index. No securely linked contemporary work or institutional record follows from the variant searches.",
        "Check signed full name and earlier appointment rather than substituting Clark."),
    24:("Edwin N Snyder",OCC,H,OCC,"The exact protected field and name date the June 1942 Army intake. The routemen category specifies no employer, product or route.",
        "Find the company and the chronological relationship of the first posting to OSS."),
    25:("Fred R Snyder",OCC,H,OCC,"The exact field distinguishes the July 1943 Army card. The miner and mining-machine grouping does not name a mine, company or oil employer.",
        "Identify actual worksite and unit; keep occupations separate from the transfer chronology."),
    26:("Horace Snyder",ARCHIVE,U,ID,"The eligible protected comparison misses. The name without a middle field is not proof of a specific earlier job.",
        "Find original signed name, dated location and unit or earlier employer."),
    27:("Jacques F Snyder",ARCHIVE,H,OCC,JACQUES,
        "Verify the exact language school, branch of Canadian service and effective OSS transfer date."),
    28:("John C Snyder",ARCHIVE,U,ID,"Sixteen literal Army names lack a protected or independently verified bridge. The John T filing does not corroborate this person.",
        "Get the signed middle name and two independently corroborating identity clues."),
    29:("John T Snyder",ARCHIVE,"conflicting",ID,JOHN,
        "Compare the original protected field and signature with dated military or employment documentation."),
    30:("Kinsley D Snyder",ARCHIVE,U,ID,"The padded comparison misses. The unusual printed name alone does not identify a job or wartime assignment.",
        "Check original field and signed full name before attributing a civilian record."),
    31:("Mary J Snyder",ARCHIVE,U,ID,"One literal Army lead is insufficient without an independently linked earlier role or personnel record.",
        "Read the signed complete name and initial appointment or last known civilian work."),
    32:("Robert P Snyder",ARCHIVE,U,ID,"The eligible field misses, and eight literal Army leads do not close the identity gap left by prior inspections.",
        "Seek original field and signature, and require separate contemporary work or unit corroboration."),
    33:("Robert M Snyder",ARCHIVE,U,ID,"Twelve literal Army leads lack a separate protected bridge. Keep the M and P filings independent.",
        "Obtain signed middle name and two period identity details before evaluating the workplace."),
    34:("William T Snyder",ARCHIVE,U,ID,"Five literal leads are not tied to the indexed filing by rank, protected field or work documentation.",
        "Find the signed full name and a dated workplace or service record."),
    35:("John N Soares",ARCHIVE,U,ARCHIVE,"The literal and contextual sources do not establish his earlier employment. Leonard F's protected Army record is for a separate name.",
        "Read the signed middle name and work statement or official orders."),
    36:("Leonard F Soares",OCC,H,OCC,"Exact name and protected field identify the May 1943 Army record. The retail-managers code supplies no store or named employer.",
        "Locate a signed prior employer and first assignment."),
    37:("Franciszek Sobecki",ARCHIVE,"confirmed","needs_temporal_review",SC,
        "Check the final wartime Polish Army assignment and relationship to OSS without treating the 1945 award as a transfer order."),
    38:("Julian Sobiechowski",ARCHIVE,H,ARCHIVE,JS,
        "Locate the wartime Polish Army personnel and original OSS liaison records to corroborate the alias and earlier post."),
    39:("Amato D Soccorsy",ARCHIVE,U,ID,"The sole literal Army lead does not connect this distinctive name to the indexed jacket or any named workplace.",
        "Verify the signed name and prior appointment before using the Army candidate."),
    40:("Gloria H Soderberg",ARCHIVE,U,ARCHIVE,"Earlier spelling variants and the literal band provide no independently linked employer.",
        "Obtain original signed name and a documented earlier role."),
    41:("M Soegihadji",ARCHIVE,U,ARCHIVE,"The first field is the initial M. No safely corroborated Dutch East Indies or Allied record expands the name or identifies earlier work.",
        "Verify signed full name and period transliteration in the original jacket."),
    42:("Louis T Sofa",ARCHIVE,U,ARCHIVE,"No independent record corroborates a dated workplace or military history for this spelling and initial.",
        "Check the signed full name and a contemporary service or work document."),
}

# Reviewed card date, historical category, layout, Army spelling, code-list image, category, original affiliation key.
CARDS = {
    6:("060342","003",ENTRY,"SNEDEKER WILLIAM K",170,"Architects","william-k-snedecker-occupation-b894"),
    13:("040542","688",ENTRY,"SNODGRASS ROY L",174,"Occupations in mechanical treatment of metals, not elsewhere classified","roy-l-snodgrass-occupation-b894"),
    21:("191145","195",ENTRY,"SNYDER ANDREW J",None,None,None),
    24:("170642","735",ENTRY,"SNYDER EDWIN N",174,"Routemen","edwin-n-snyder-occupation-b895"),
    25:("080743","521",ENTRY,"SNYDER FRED R",174,"Miners and mining-machine operators","fred-r-snyder-occupation-b895"),
    27:("180942","031",ENTRY,"SNYDER JACQUES F",171,"Teachers (secondary school) and principals","jacques-f-snyder-occupation-b895"),
    36:("150543","072",ENTRY,"SOARES LEONARD F",171,"Retail managers","leonard-f-soares-occupation-b895"),
}
PADDED = {5,30}
MISSES = PADDED|{8,10,19,20,26,32}
LITERAL = {4:1,5:1,7:1,13:1,17:2,18:2,21:6,22:6,24:1,25:2,27:1,28:16,29:14,31:1,32:8,33:12,34:5,36:1,39:1}
RANKS = {27:"1st Lt",37:"Maj"}
EXTRA = {19:("snower-obit","crimson"),27:("nps",),37:("award","pol-order","pol-register","kol"),38:("micgiel",)}


def verify(db,archive):
    rows=db.execute("""SELECT s.source_row_number,p.display_name,coalesce(s.rank_raw,''),
        coalesce(s.notes_raw,''),s.archive_location,s.last_name,s.first_name,s.middle_name_or_initial,s.suffix,
        coalesce(s.serial_number_normalized,''),s.source_record_id,p.person_id FROM source_records s
        JOIN person_source_links l USING(source_record_id) JOIN person_entities p USING(person_id)
        WHERE s.box_number=? AND s.source_page=? ORDER BY 1""",(BOX,PAGE)).fetchall()
    assert [tuple(v)[:5] for v in rows]==[(r,v[0],RANKS.get(r,""),"Polish Ar" if r in {37,38} else "",
                                             "230/86/41/01") for r,v in ROWS.items()]
    assert db.execute("SELECT count(*) FROM source_records WHERE box_number=?",(BOX,)).fetchone()[0]==len(rows)
    ids,diag=plan(db,PAGE,PAGE,True)
    keys={tuple(v[-2:]) for v in rows}
    selected={k:v["row"] for k,v in diag.items() if k in keys}
    assert len(selected)==17 and set(selected.values())==set(CARDS)|{22,29}|MISSES
    assert all(not diag[k]["shared_identifier"] and diag[k]["comparison_basis"]==
               ("seven_digit_zero_padded_lead" if r in PADDED else "exact_eight_digit") for k,r in selected.items())
    actual={}
    conflicts={}
    for a in _verified_scan(archive,ids,ARMY_BULK_SHA256)[0]:
        r=selected.get((a.source_record_id,a.person_id))
        if r is None:
            continue
        assert r not in actual and r not in conflicts
        if a.alignment=="name_conflict":
            conflicts[r]=a.army_name
        if r in CARDS:
            actual[r]=(a.entry_date_code,a.occupation_code,a.card_layout,a.army_name)
    assert actual=={r:v[:4] for r,v in CARDS.items()}
    assert set(conflicts)=={6,22,29} and conflicts[6]==CARDS[6][3] and conflicts[22]=="SNYDER ARTHRU L"
    assert {"SNYDER","JOHN"}.isdisjoint(conflicts[29].split())
    counts={}
    for start in range(0,len(rows),12):
        probes={r:NameProbe(tuple(_tokens(" ".join(filter(None,(s,f,m,z))))),v,True)
                for r,_,_,_,_,s,f,m,z,v,_,_ in rows[start:start+12]}
        counts.update({k:(len(h.leads),h.saturated) for k,h in scan_name_leads_bounded(archive,probes).items()
                       if h.leads or h.saturated})
    assert counts=={r:(v,False) for r,v in LITERAL.items()}


def roles(r):
    if r==37:
        return [
            result("regiment","78 Pułk Piechoty","Second lieutenant, 78th Infantry Regiment",
                   "military_assignment","high",A,"1921 order correction; duration not stated",EARLY,
                   "A Polish Army order corrects Franciszek Sobecki's posting from the Warsaw infantry officer-cadet school to the 78th Infantry Regiment.",
                   "This dates an earlier Polish Army posting, not a later OSS assignment or transfer.",
                   ("pol-order","pol-register"),("award",),start="1921"),
            result("second","Oddział II","Captain in a communications command assignment",
                   "military_assignment","high",C,"Documented from 1936; end of this role not established",EARLY,
                   "Kołakowski, citing Polish service records, identifies Captain Franciszek Sobecki in command of a Second Department communications post from 1936.",
                   "The prewar date is supported; the assignment is not identified as the last one before OSS.",
                   ("kol",),("award",),start="1936"),
        ]
    if r==19:
        return [result("andover","Phillips Academy","1940 graduate","student","medium",C,"Graduation reported in 1940; enrollment start not given",EARLY,
                       "Snower's obituary dates graduation from Phillips Academy in Andover to 1940.",
                       "This is an education record, not an employer or a duration of paid work.",
                       ("snower-obit",),("crimson",),end="1940",location=("Andover","Massachusetts","United States"))]
    if r not in CARDS or r==21:
        return []
    when=historical_entry_date(CARDS[r][0])
    early=r in {6,13}
    return [result("army","U.S. Army","Army intake; first posting not established","military_assignment","high",A,
                   "Dated Army-card event only",EARLY if early else OPEN,f"The reviewed Army record dates intake to {when}.",
                   "The intake predates formal OSS but does not establish COI service or first posting." if early else
                   "The intake is dated, but neither the first Army unit nor the first OSS assignment is dated by this record.",
                   ("army","tech"),start=when)]


def docs(old):
    idx,army,tech,codes=official()
    out=[dict(index_doc(idx,P,PAGE,4,BOX),locator="Printed p. 437, rows 4–42; protected fields withheld"),
         dict(army,key=P+"army",locator="Bounded Box 727 field and literal comparisons; protected fields withheld"),
         dict(tech,key=P+"tech",locator="PDF images 44–46; entry date and civilian grouping fields")]
    for n in (170,171,174):
        out.append(dict(codes,key=P+f"code{n}",stable_url=codes["stable_url"]+f"#page={n}",locator=f"PDF image {n}; Army civilian classification"))
    for k,old_key,locator in (
        ("snower-obit","kansas-city-star-william-snower-b894","Education, Army language training and later OSS service"),
        ("crimson","harvard-crimson-william-snower-b894","May 27, 1943 degree list; government, magna cum laude"),
        ("nps","nps-jacques-snyder-b895","Body text on Canadian service, Air Corps training and recruitment; memoir footnote initial differs"),
        ("award","nara-oss-awards-104-10165-10120-b895","PDF image 79; July 19, 1945, OSS Mission to France certificate record"),
    ):
        prior,=(s for b in old for s in b["sources"] if s["key"]==old_key)
        out.append(dict(prior,key=P+k,locator=locator))
    for k,url,title,author,repo,date,loc,q in (
        ("pol-order","https://zbrojownia.cbw.wp.mil.pl/Content/13958/04075_INW_437_1921_NR_082_.pdf#page=2",
         "Polish Army order no. 82: correction of Sobecki's posting","Polish Army","Central Military Library (Poland)","1921",
         "PDF image 2; correction to order no. 45/21, item 5; 78th Infantry Regiment",A),
        ("pol-register","https://zbrojownia.cbw.wp.mil.pl/Content/3557/0022_spis_alfabetyczny.pdf#page=344",
         "Polish Army officer register, alphabetical index",None,"Central Military Library (Poland)",None,
         "Printed p. 878, PDF image 344; Franciszek Sobecki, second lieutenant, 78th Infantry",A),
        ("kol","https://rcin.org.pl/Content/191347/WA303_225754_A507-DN-R-53-1_Kolakowski.pdf#page=3",
         "Z działalności polskiego radiowywiadu na kierunku niemieckim w latach trzydziestych XX w.",
         "Piotr Kołakowski","Dzieje Najnowsze / Institute of History, Polish Academy of Sciences","2021",
         "Vol. 53, no. 1, PDF image 3, note 4; names Captain Sobecki and cites his November 1939 service record",C),
        ("micgiel","https://www.universitas.com.pl/pl/ksiazki/1167-2123-project-eagle-polscy-wywiadowcy-w-raportach-i-dokumentach-wojennych-amerykanskiego-biura-sluzb-strategicznych.html",
         "Project Eagle: Polscy wywiadowcy w raportach i dokumentach wojennych amerykańskiego Biura Służb Strategicznych",
         "John S. Micgiel","Universitas","2019",
         "ISBN 9788324235490; named Polish roster in the decorations discussion, note 227; name index under Kowalski, Zygfryd",C),
    ):
        out.append(source(P+k,url,title,author,repo,date,loc,q))
    return out


def organizations(db):
    existing={
        "army":ARMY_ID,"second":"35d74a0d-5424-5c96-b147-45022d798a1a",
        "andover":"10e3d23c-79af-5b41-b2e9-d3b47e1a69d7","astp":"f3c2644a-1bef-5648-b7bc-5b3cf6896bdf",
        "harvard":"4b0261ed-1fe7-58cf-bbf3-c521c0b84164","air-corps":"27378252-f855-504f-b916-d3fb6fb40fd0",
    }
    return [existing_org(db,P+k,oid) for k,oid in existing.items()]+[
        dict(key=P+"regiment",canonical_name="78th Infantry Regiment (Polish Army)",
             historical_name="78 Pułk Piechoty",aliases=["Słucki Pułk Piechoty"],organization_type="infantry regiment",
             sector="military",country="Poland",parent_organization_id="77cdabb3-e2ae-5666-b1b6-3619b77f4d60",
             normalization_notes="Polish Army regiment as named in the correction to the posting order and the officer register."),
    ]


def revise(b,old,pids):
    def add(table,key,**edits):
        prior,=(a for v in old for a in v[table] if a["key"]==key)
        b[table].append(dict(prior,**edits))
    def links(*keys):
        return [dict(source_key=P+k) for k in keys]
    for r,(dt,_,_,_,n,label,k) in CARDS.items():
        identity="identity-jacques-f-snyder-b895" if r==27 else f"identity-page437-row{r}-b{894 if r<24 else 895}"
        why=ROWS[r][4]
        timing=("The matched Army intake was on 1945-11-19; it does not establish an earlier event." if r==21 else
                "The civilian category is the one on the dated card, not a named employer, exact job, tenure dates or the OSS predecessor.")
        add("claims",identity,evidence_excerpt=None,evidence_paraphrase=why,identity_match_assessment=why,match_notes=why,
            temporal_assessment=TH if r==27 else timing,sources=links("index","army","tech",*(("nps",) if r==27 else ())),
            **({"claim_text":"The Army record and National Park Service narrative identify the indexed Jacques F Snyder."} if r==27 else {}))
        if k is None:
            continue
        add("affiliations",k,occupation=label,role_title=label,start_date=None,end_date=None,immediate_pre_oss=False,
            last_civilian_pre_service=False,pre_oss_temporal_basis=OPEN,research_notes=timing,
            date_precision=f"Army card dated {historical_entry_date(dt)}; civilian dates unknown")
        batch=894 if r<24 else 895
        add("claims","occupation-"+k.replace(f"-occupation-b{batch}",f"-b{batch}"),
            claim_text=f"The matched Army civilian category is {label.lower()}.",evidence_excerpt=None,
            evidence_paraphrase=f"The reviewed card and Army code list support {label.lower()}.",
            identity_match_assessment=why,match_notes=why,temporal_assessment=timing,sources=links("army",f"code{n}"))
    withheld=dict(claim_confidence="low",publication_status="withheld_low_confidence")
    add("affiliations","arthur-l-snyder-occupation-b894",identity_confidence="conflicting",start_date=None,end_date=None,
        pre_oss_temporal_basis=OPEN,research_notes=ARTHUR,**withheld)
    add("claims","occupation-arthur-l-snyder-b894",claim_text="The uncorroborated Army card establishes no civilian occupation for this filing.",
        evidence_excerpt=None,evidence_paraphrase=ARTHUR,identity_match_assessment=ARTHUR,match_notes=ARTHUR,
        temporal_assessment="No earlier work or Army entry date is assigned from the disputed card.",sources=links("index","army"),**withheld)
    add("claims","identity-page437-row22-b894",claim_text="The Army card and OSS index disagree on the given-name spelling.",
        evidence_excerpt=None,evidence_paraphrase=ARTHUR,identity_match_assessment=ARTHUR,match_notes=ARTHUR,
        temporal_assessment="The unmatched given name prevents attributing an earlier service chronology.",
        claim_confidence="conflicting",publication_status="conflicting",sources=links("index","army"))
    for r,k,statement,why,q,status,timing,src in (
        (29,"john-t-name-conflict","The exact-field Army record names a different person.",JOHN,"conflicting","conflicting",
         "No earlier event is attributed from the discrepant name.",("index","army")),
        (38,"julian-sobiechowski-identity","A scholarly roster of wartime OSS collaborators identifies the indexed Polish Army person.",JS,"high","published",
         "This is evidence of wartime identification, not an earlier role or transfer date.",("index","micgiel")),
    ):
        b["claims"].append(dict(key=P+k,person_id=pids[r],claim_type="identity",claim_text=statement,evidence_paraphrase=why,
            identity_match_assessment=why,match_notes=why,temporal_assessment=timing,source_quality=A if r==29 else C,
            claim_confidence=q,publication_status=status,sources=links(*src)))
    add("claims","identity-franciszek-sobecki-b895",evidence_excerpt=None,evidence_paraphrase=SC,
        identity_match_assessment=SC,match_notes=SC,temporal_assessment="Earlier Polish postings are dated independently; OSS award recognition is in July 1945.",
        sources=links("index","award","pol-order","pol-register","kol"))
    add("affiliations","jacques-snyder-army-air-corps-language-school-b895",organization_key=P+"air-corps",
        pre_oss_temporal_basis="probable_immediate",start_date=None,end_date=None,claim_confidence="medium",
        publication_status="publish_qualified",date_precision="Wartime training preceded recruitment; no precise training or OSS transfer dates",
        research_notes=TH)
    add("claims","military-jacques-snyder-air-corps-b895",claim_text="The best-supported immediate affiliation is probably U.S. Army Air Corps language training in Tennessee.",
        evidence_excerpt=None,evidence_paraphrase=TH,identity_match_assessment=JACQUES,match_notes=JACQUES,
        temporal_assessment=TH,claim_confidence="medium",publication_status="publish_qualified",sources=links("nps","army"))
    add("affiliations","jacques-snyder-canadian-forces-b895",
        research_notes="The institutional narrative sequences Canadian service before U.S. Army Air Corps service; no Canadian branch is identified.")
    add("claims","military-jacques-snyder-canadian-forces-b895",evidence_excerpt=None,identity_match_assessment=JACQUES,
        match_notes="The NPS narrative states this earlier Canadian service but does not name the branch; its memoir footnotes use a differing initial.",
        sources=links("nps","army"))
    add("affiliations","william-snower-army-astp-b894",organization_key=P+"astp",start_date=None,end_date=None,
        date_precision="During wartime Army service after 1943 degree; dates of the course and OSS transfer not given",
        research_notes="The obituary places the program immediately prior in its reported sequence, not at a precise transfer date.")
    add("claims","military-william-snower-army-astp-b894",evidence_excerpt=None,identity_match_assessment=SNOWER,
        match_notes=SNOWER,sources=links("snower-obit","crimson"))
    add("affiliations","william-snower-harvard-college-b894",organization_key=P+"harvard",date_precision=
        "1943 degree date; reported as Class of 1944; dates of attendance not established")
    add("claims","student-william-snower-harvard-b894",evidence_excerpt=None,identity_match_assessment=SNOWER,
        match_notes=SNOWER,sources=links("snower-obit","crimson"))


def build(db,archive,started,completed):
    if datetime.fromisoformat(started)>datetime.fromisoformat(completed):
        raise ValueError("Review completion precedes start.")
    db.row_factory=sqlite3.Row
    verify(db,archive)
    old=[load_old(n) for n in ("evidence-page437-smyth-to-snyder-review_batch-894_2026-10-18.json",
                              "evidence-page437-snyder-to-soha-review_batch-895_2026-10-18.json")]
    cases={r:(name,BOX,prior,15 if r==32 else 1,identity,status,VARIANTS.get(r),why,f"Box {BOX}: {follow}",
              ("army",*EXTRA.get(r,())),roles(r)) for r,(name,prior,identity,status,why,follow) in ROWS.items()}
    b=assemble(db,started,completed,docs(old),organizations(db),cases,prefix=P,
               reviewer="Before OSS: Box 727 documentary review and Polish Army chronology",page=PAGE,access_date=DATE)
    pids={}
    for r,u,a in zip(cases,b["person_updates"],b["research_attempts"],strict=True):
        name,_,_,_,why,_=ROWS[r]
        pids[r]=u["person_id"]
        a.update(query_variant_type="box727_documentary_review",
                 query_text=f'"{name}": printed filing, bounded protected and literal Army comparisons, earlier work, service and identity evidence.'
                            +(" Sources: "+", ".join(EXTRA[r])+"." if r in EXTRA else ""),
                 rejection_reasons=why,candidate_sources_rejected=max(0,LITERAL.get(r,0)-int(r in CARDS))+int(r in {22,29}))
        priority,=db.execute("SELECT archival_review_priority FROM person_entities WHERE person_id=?",(u["person_id"],)).fetchone()
        if priority:
            u["archival_review_priority"]=priority
    revise(b,old,pids)
    return b


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    for field,kind in (("database",Path),("army-zip",Path),("started",str),("completed",str)):
        parser.add_argument("--"+field,type=kind,required=True)
    args=parser.parse_args()
    with closing(sqlite3.connect(args.database.resolve().as_uri()+"?mode=ro&immutable=1",uri=True)) as db:
        bundle=build(db,args.army_zip,args.started,args.completed)
    EvidenceBundle.model_validate(bundle)
    OUT.write_text(json.dumps(bundle,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
