"""Reassess Box 731 without conflating salary, research funding, school and service."""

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
from scripts.generate_batch1464_box728_closeout import prior_item

BOX, DATE, P = 731, "2026-12-07", "b1467-box731-"
OUT = ROOT / f"research/evidence-box731-closeout_batch-1467_{DATE}.json"
CONFLICT, PREWAR = "conflicting_sources","documented_prewar_employer_found"
SPEISER = ("The Penn archive links the unusual full name and middle initial, precise faculty progression and specific "
           "OSS role. The contemporary fellowship announcement corroborates the academic chronology, not an OSS transfer.")
SPAUR = ("The exact nonshared Army field and full indexed name support the intake card. Fields of Honor matches the "
         "name and February 1943 entry, while the National Park Service history independently corroborates wartime OSS identity. "
         "The biographical source names earlier distillery work but supplies neither job dates nor a college name.")
SPENCER = ("The two immutable Deforest Spencer filings agree on the exact indexed name and protected field and already "
           "link to one entity across Boxes 731 and 732. The field comparison missed in this Army series; it supplies no "
           "employment or prior unit evidence.")
CARDS = {
    (439,39):("031242","736",ENTRY,"SPAGNUOLO DOMINICK",174,"Chauffeurs and drivers, bus, taxi, truck, and tractor","dominick-spagnuolo",899),
    (440,6):("030744","641",ENTRY,"SPARKS WILLIAM L",173,"Occupations in manufacture of paper and pulp","william-l-sparks",900),
    (440,10):("050243","992",ENTRY,"SPAUR ROBERT D",304,"Student","robert-d-spaur",900),
    (440,13):("240343","185",ENTRY,"SPEARS ROBERT S",172,"Salesmen and sales agents, except to consumers","robert-s-spears",900),
    (440,14):("171142","068",ENTRY,"SPECTER MANES",171,"Semiprofessional occupations, not elsewhere classified","manes-specter",900),
    (440,15):("101242","717",RES,"SPECTOR SAMUEL I",174,"Pattern and model makers, except paper","samuel-i-spector",900),
}
PADDED = {(440,r) for r in (12,16,22)}
DISPUTED = {(439,38),(440,18)}
MISSES = PADDED|{(439,46),(440,8),(440,19),(440,26)}
LITERAL = {(439,39):2,(439,41):1,(439,42):2,
           **{(440,r):n for r,n in ((4,1),(5,11),(6,4),(10,1),(11,1),(12,1),(13,1),(14,1),(15,1),(16,1),(22,1))}}
RANKS = {(439,38):"S/Sgt",(439,39):"T/5",(440,7):"1st Lt",(440,12):"1st/Sgt"}
VARIANTS = {(440,10):["Robert Dent Spaur"],(440,20):["Ephraim Avigdor Speiser"]}
EXTRA = {(440,10):("spaur","nps"),(440,20):("penn","jta")}

# Printed name, old status, identity, new status, outcome, next evidence.
ROWS = {439:{
    38:("George Spadero",CONFLICT,"conflicting",CONFLICT,"The exact shared field reaches a materially different Army name. It does not identify this filing or either Spardo filing.","Compare signed jackets and dated records before attributing the Army history."),
    39:("Dominick Spagnuolo",OCC,H,OCC,"The nonshared exact field and name distinguish the card from another literal lead. Its broad driver grouping names no employer or vehicle.","Check a signed work reference and first military unit."),
    40:("Sylvia E Spain",ARCHIVE,U,ARCHIVE,"The printed name and initial do not link an earlier workplace. No relationship to neighboring Spain entries is established.","Seek signed full name and dated work evidence."),
    41:("Walter C Spain",ARCHIVE,U,ID,"A literal Army lead lacks independent identifiers; no work or service is attributed.","Verify signed middle name and independent evidence of earlier work."),
    42:("Charles F Spalding",ARCHIVE,U,ID,"Two literal Army leads and a same-name JFK Library biographical lead do not independently establish the indexed identity or dated workplace.","Compare original signed name, middle name and dated wartime service before adopting any candidate."),
    43:("Merrill T Spalding",ARCHIVE,U,ARCHIVE,"No independently corroborated earlier assignment or employer connects to this filing.","Find signed full name and dated duty or workplace."),
    44:("Beatrice Spang",ARCHIVE,U,ARCHIVE,"The earlier candidates and current bounded comparison do not establish a matched work history.","Check signed full name and seek a dated work reference."),
    45:("Yvonne Spann",ARCHIVE,U,ARCHIVE,"The printed name supplies no additional identity field and the reviewed sources identify no earlier workplace.","Find a signed original and period employer or assignment."),
    46:("Andrew Spanos",ARCHIVE,U,ID,"The exact field comparison missed. A similar name cannot supply an occupation or military appointment.","Verify the original field and independent identity markers."),
},440:{
    4:("Fred A Sparks",ARCHIVE,U,ID,"A literal Army name alone does not establish the indexed identity or employment.","Corroborate the signed middle name and a second dated record."),
    5:("John C Sparks",ARCHIVE,U,ID,"Eleven literal Army candidates lack the two independent identifiers needed for this common-name filing.","Check the signed original and corroborate two dated markers before assigning a lead."),
    6:("William L Sparks",OCC,H,OCC,"A nonshared field and exact indexed name identify the Army intake among four literal candidates. The paper-and-pulp grouping names no plant.","Find a matched company record and first posting."),
    7:("John P Spauldling",ARCHIVE,U,ID,"The 1st Lt grade belongs to this printed filing. Its field is not eligible for the bounded comparison; no independent link establishes the adjacent filing as a duplicate.","Compare both original signed jackets and rank chronology without overwriting either spelling or field."),
    8:("John P Spauldling",ARCHIVE,U,ID,"The exact field in this separate filing missed. The name alone does not justify assigning the adjacent lieutenant's grade or history.","Find a signed cross-reference and two dated markers before linking."),
    9:("Kenneth D Spauldling",ARCHIVE,U,ARCHIVE,"The uncommon printed spelling is preserved; neither the other Spauldling entries nor name variants establish a workplace.","Check signed spelling and an independent dated role."),
    10:("Robert D Spaur",OCC,H,PREWAR,SPAUR,"Locate a contemporary distillery or school record and the dated first assignment; the final civilian role is not established."),
    11:("Orlando A Spear",ARCHIVE,U,ID,"A single literal Army lead has no signed link or corroborated employment chronology.","Find the signed name and dated second identifier."),
    12:("Donald A Spears",ARCHIVE,U,ID,"The padded comparison-only lead missed. The printed enlisted grade does not establish a first duty station or an earlier employer.","Check original field and dated unit or work records."),
    13:("Robert S Spears",OCC,H,OCC,"The nonshared field and exact name corroborate Army intake; the sales-agent grouping names no company or product.","Seek a directory or work reference and separate first duty record."),
    14:("Manes Specter",OCC,H,OCC,"The exact Army field and name support the broad semiprofessional category. A same-name publication lead was not independently linked to this filing or a dated job.","Check a signed earlier job, publisher or institutional appointment before using any candidate."),
    15:("Samuel I Spector",OCC,H,OCC,"The nonshared field and exact name match a reserve card. The code does not name a company and the card does not date active duty.","Find the named employer and independently dated activation."),
    16:("David G Speer",ARCHIVE,U,ID,"A padded miss and one literal name do not provide independent identifying evidence.","Read the original field and verify the signed identity and dated role."),
    17:("Bruce Spegal",ARCHIVE,U,ARCHIVE,"The reviewed print and sources do not establish any named work or military posting.","Find a signed full name and a contemporary work or posting record."),
    18:("Joe G Speigler",CONFLICT,"conflicting",CONFLICT,"The protected field shared with a separately printed Spiegler filing reaches a materially different Army name. No history is attributed from that card.","Compare original signatures and dated corroborators; preserve both printed versions."),
    19:("Louis L Speilman",ARCHIVE,U,ID,"The exact comparison missed. The printed Speilman spelling is not silently corrected to another candidate.","Check signed spelling, original field and two independent clues."),
    20:("Ephraim A Speiser","verified_employer_found",H,"verified_employer_found",SPEISER,"Find Penn leave or appointment records and a dated first OSS order; independently verify whether the announced Baghdad appointment took effect."),
    21:("Francis E Speizer",ARCHIVE,U,ARCHIVE,"No source links the separately spelled Speizer filing to Speiser's position, history or employer.","Verify signed name and dated work without using the neighboring academic biography."),
    22:("Vaughn B Speltz",ARCHIVE,U,ID,"The padded comparison-only lead missed; the sole literal candidate does not resolve the filing.","Verify the original field and an independent dated record."),
    26:("Deforest Spencer",ARCHIVE,H,ARCHIVE,SPENCER,"Keep both box pointers and inspect the underlying signed work or duty documentation."),
}}


def verify(db,archive):
    rows=db.execute("""SELECT s.source_page,s.source_row_number,p.display_name,coalesce(s.rank_raw,''),
        coalesce(s.notes_raw,''),s.archive_location,s.last_name,s.first_name,s.middle_name_or_initial,s.suffix,
        coalesce(s.serial_number_normalized,''),s.source_record_id,p.person_id FROM source_records s
        JOIN person_source_links l USING(source_record_id) JOIN person_entities p USING(person_id)
        WHERE s.box_number=? ORDER BY 1,2""",(BOX,)).fetchall()
    assert [tuple(v)[:6] for v in rows]==[(p,r,v[0],RANKS.get((p,r),""),"","230/86/41/02")
                                          for p,rs in ROWS.items() for r,v in rs.items()]
    adjacent=db.execute("""SELECT s.box_number,p.person_id,s.normalized_name,s.serial_number_normalized
        FROM source_records s JOIN person_source_links l USING(source_record_id)
        JOIN person_entities p USING(person_id) WHERE source_page=440 AND source_row_number IN (26,27)
        ORDER BY source_row_number""").fetchall()
    assert [r[0] for r in adjacent]==[731,732] and adjacent[0][1:]==adjacent[1][1:] and adjacent[0][3]
    duplicate=db.execute("""SELECT s.rank_raw,l.person_id FROM source_records s JOIN person_source_links l USING(source_record_id)
        WHERE source_page=440 AND source_row_number IN (7,8) ORDER BY source_row_number""").fetchall()
    assert duplicate[0][0]=="1st Lt" and not duplicate[1][0] and duplicate[0][1]!=duplicate[1][1]
    ids,diag=plan(db,439,440,True)
    eligible={tuple(v[-2:]):tuple(v[:2]) for v in rows if tuple(v[-2:]) in diag}
    assert set(eligible.values())==set(CARDS)|DISPUTED|MISSES
    for key,v in eligible.items():
        assert diag[key]["shared_identifier"]==(v in DISPUTED)
        assert diag[key]["comparison_basis"]==("seven_digit_zero_padded_lead" if v in PADDED else "exact_eight_digit")
    got={}
    for a in _verified_scan(archive,ids,ARMY_BULK_SHA256)[0]:
        if (v:=eligible.get((a.source_record_id,a.person_id))) is not None:
            assert v not in got
            got[v]=(a.alignment,a.card_layout)
            if v in CARDS:
                assert (a.entry_date_code,a.occupation_code,a.card_layout,a.army_name)==CARDS[v][:4]
    assert got==({v:("name_conflict",ENTRY) for v in DISPUTED}|{v:("name_agrees",d[2]) for v,d in CARDS.items()})
    counts={}
    for start in range(0,len(rows),12):
        probes={(p,r):NameProbe(tuple(_tokens(" ".join(filter(None,(s,f,m,z))))),v,True)
                for p,r,_,_,_,_,s,f,m,z,v,_,_ in rows[start:start+12]}
        counts.update({k:(len(h.leads),h.saturated) for k,h in scan_name_leads_bounded(archive,probes).items()
                       if h.leads or h.saturated})
    assert counts=={v:(n,False) for v,n in LITERAL.items()}


def docs(old,page,prefix):
    idx,army,tech,codes=official()
    loc=("Printed p. 439, rows 38–46" if page==439 else "Printed p. 440, rows 4–22 and 26")
    out=[dict(index_doc(idx,prefix,page,min(ROWS[page]),BOX),locator=loc+"; protected fields withheld"),
         dict(army,key=prefix+"army",locator="Box 731 protected-field and bounded literal comparisons; protected fields withheld"),
         dict(tech,key=prefix+"tech",locator="PDF images 44–46; original enlistment and reserve layouts")]
    for n in ((174,) if page==439 else (171,172,173,174,304)):
        out.append(dict(codes,key=prefix+f"code{n}",stable_url=codes["stable_url"]+f"#page={n}",
                        locator=f"PDF image {n}; Army civilian classification"))
    if page==439:
        return out
    out.extend([
        dict(prior_item(old,"sources","penn-speiser-b900"),key=prefix+"penn",
             locator="UPT 50 S742, biography: fellowship, appointments and wartime section leadership"),
        source(prefix+"jta","https://www.jta.org/archive/dr-ephraim-a-speiser-who-was-among-recipients",
               "News Brief: Ephraim A. Speiser Fellowship","Jewish Telegraphic Agency","Jewish Daily Bulletin",
               "1926-04-21","Bulletin announcement on the Guggenheim award and research purpose",C),
        source(prefix+"spaur","https://memorial.fieldsofhonor.com/case/27663-spaur-robert-dent",
               "Robert Dent Spaur","Fields of Honor Foundation","Fields of Honor",None,
               "Biography; college, distillery work and Army entry dated 5 February 1943","D_correlative_or_secondary"),
        source(prefix+"nps","https://home.nps.gov/articles/oss-in-action-the-mediterranean-and-european-theaters.htm",
               "OSS in Action: The Mediterranean and European Theaters","John Whiteclay Chambers II","National Park Service",None,
               "Wartime Robert D. Spaur paragraph; full indexed name, Kentucky context and OSS service",B),
    ])
    return out


def organizations(db,page,prefix):
    out=[existing_org(db,prefix+"army",ARMY_ID)]
    if page==440:
        out.extend([
            existing_org(db,prefix+"penn","40f6dffe-883f-58ac-8fd0-3f769bfd06fa"),
            dict(key=prefix+"guggenheim",canonical_name="John Simon Guggenheim Memorial Foundation",
                 historical_name="John Simon Guggenheim Memorial Foundation",aliases=["Guggenheim Fellowship"],
                 organization_type="research fellowship foundation",sector="academia_and_research",country="United States",
                 normalization_notes="Recorded as a research grant-making institution, not as Speiser's employer."),
            dict(key=prefix+"green-river",canonical_name="Green River Distillery (as reported)",
                 historical_name="Green River Distillery",organization_type="distillery",sector="business_and_industry",
                 country="United States",normalization_notes="Name as given by the memorial biography. The contemporary legal employer, ownership, worksite and relationship to later trade names are not established."),
        ])
    return out


def roles(v):
    if v==(440,20):
        return [
            result("guggenheim","Guggenheim Fellowship","Research fellow","professional_affiliation","high",B,
                   "Award documented in 1926; duration not stated",EARLY,
                   "Penn's archive and a contemporary bulletin identify Speiser's 1926 Guggenheim research fellowship.",
                   "The award supports an earlier research affiliation, not wages or a separate civilian employer.",
                   ("penn","jta"),start="1926"),
            result("penn","University of Pennsylvania","Assistant professor of Semitics","employment","high",B,
                   "Appointment in 1928; promotion in 1931",EARLY,
                   "The Penn archive dates Speiser's appointment as assistant professor of Semitics to 1928.",
                   "This earlier faculty rank is distinct from the 1931 professorship and later chairmanship.",
                   ("penn",),start="1928",end="1931",location=("Philadelphia","Pennsylvania","United States")),
            result("penn","University of Pennsylvania","Chair, Department of Oriental Studies","employment","high",B,
                   "Chairmanship followed the 1931 promotion; precise dates not stated",EARLY,
                   "The Penn archive places the departmental chairmanship after Speiser's promotion to professor in 1931.",
                   "The chairmanship is a role within Penn, not a second employer or a documented leave date.",
                   ("penn",),location=("Philadelphia","Pennsylvania","United States")),
            result("penn","University of Pennsylvania","Faculty affiliation before wartime OSS service","employment","medium",B,
                   "Wartime sequence inferred from the archival biography; transfer not dated","probable_immediate",
                   "Penn is the probable immediate pre-OSS affiliation; no dated transfer or academic leave record is supplied.",
                   "The sequence is probable, not a documented direct transfer. Last verified civilian employer is a separate assessment.",
                   ("penn",),location=("Philadelphia","Pennsylvania","United States"),immediate=True),
        ]
    if v not in CARDS:
        return []
    dt,_,layout,*_=CARDS[v]
    dep=layout==RES
    when=historical_entry_date(dt)
    events=[result("army","U.S. Army","Enlisted reserve record; activation not established" if dep else "Army intake; first posting not established",
                   "military_assignment","high",A,"Dated Army-card event only",OPEN,
                   f"The reviewed Army card dates {'a reserve event' if dep else 'intake'} to {when}.",
                   "The record does not establish an active duty date, first posting, or OSS transfer." if dep else
                   "The intake record does not identify the effective first duty or OSS appointment.",
                   ("army","tech"),start=when)]
    if v==(440,10):
        events.append(result("green-river","Green River Distillery","Employee; duties not stated","employment","medium",
                       "D_correlative_or_secondary","Reported before February 1943 enlistment; hire and departure dates unknown",EARLY,
                       "The memorial biography reports that Robert Dent Spaur worked for Green River Distillery before Army enlistment.",
                       "The account also reports college, but neither source establishes the order of school and work or the last civilian role.",
                       ("spaur",),("nps","army")))
    return events


def revise(b,old,page,prefix):
    def add(table,key,**edits):
        b[table].append(dict(prior_item(old,table,key),**edits))
    def links(*keys):
        return [dict(source_key=prefix+k) for k in keys]
    for (p,r),(dt,_,layout,_,n,label,name,batch) in CARDS.items():
        if page!=p:
            continue
        why=ROWS[p][r][4]
        when=historical_entry_date(dt)
        timing=(f"The {when} date belongs to the {'reserve' if layout==RES else 'intake'} card. "
                "It does not date civilian work or attendance or identify a first posting.")
        add("affiliations",f"{name}-occupation-b{batch}",occupation=label,
            role_title="Student; institution not recorded" if r==10 else label,start_date=None,end_date=None,
            immediate_pre_oss=False,last_civilian_pre_service=False,pre_oss_temporal_basis=OPEN,
            research_notes=timing,date_precision=f"Army card dated {when}; civilian dates unknown")
        add("claims",f"occupation-{name}-b{batch}",claim_text=f"The {when} Army record gives the civilian category {label.lower()}.",
            evidence_excerpt=None,evidence_paraphrase=f"The Army card and classification support {label.lower()}; no institution or employer is named on the card.",
            identity_match_assessment=why,match_notes=why,temporal_assessment=timing,sources=links("army",f"code{n}"))
    if page!=440:
        return
    add("claims","identity-robert-d-spaur-b900",evidence_excerpt=None,evidence_paraphrase=SPAUR,
        identity_match_assessment=SPAUR,match_notes=SPAUR,
        temporal_assessment="The Army card dates intake; the National Park Service attests the wartime OSS role without supplying an effective transfer.",
        sources=links("army","spaur","nps"))
    timing=("Penn appointed Speiser assistant professor in 1928, promoted him to professor in 1931, and describes "
            "a later chairmanship. It is the last documented civilian employer, but a dated leave or OSS transfer has not been located.")
    add("affiliations","ephraim-speiser-penn-b900",organization_key=prefix+"penn",role_title="Professor of Semitics",
        start_date="1931",end_date=None,immediate_pre_oss=False,pre_oss_temporal_basis=EARLY,
        date_precision="Promotion to professor in 1931; end or leave date not stated",research_notes=timing)
    add("claims","last-civilian-ephraim-speiser-penn-b900",
        claim_text="Penn is Ephraim Speiser's last documented civilian employer; the archive dates his promotion to professor of Semitics to 1931.",
        evidence_excerpt=None,evidence_paraphrase=timing,identity_match_assessment=SPEISER,match_notes=SPEISER,
        temporal_assessment=timing,sources=links("penn"))
    immediate=prefix+"20-4"
    b["claims"]=[c for c in b["claims"] if c["key"]!=immediate+"-claim"]
    add("claims","immediate-ephraim-speiser-penn-b900",affiliation_key=immediate,evidence_excerpt=None,
        evidence_paraphrase=timing,identity_match_assessment=SPEISER,match_notes=SPEISER,
        temporal_assessment="Penn is the probable immediate pre-OSS affiliation, but the specific appointment or leave date is not documented.",
        sources=links("penn"))


def build(db,archive,started,completed):
    if datetime.fromisoformat(started)>datetime.fromisoformat(completed):
        raise ValueError("Review completion precedes start.")
    db.row_factory=sqlite3.Row
    verify(db,archive)
    old=[load_old(n) for n in ("evidence-page439-soustelle-to-spanos-review_batch-899_2026-10-25.json",
                              "evidence-page440-spanum-to-spence-review_batch-900_2026-10-25.json")]
    merged=None
    for page,rs in ROWS.items():
        prefix=P+str(page)+"-"
        cases={r:(name,BOX,prior,1,identity,status,VARIANTS.get((page,r)),why,f"Box {BOX}: {follow}",
                  ("army",*EXTRA.get((page,r),())),roles((page,r)))
               for r,(name,prior,identity,status,why,follow) in rs.items()}
        b=assemble(db,started,completed,docs(old,page,prefix),organizations(db,page,prefix),cases,prefix=prefix,
                   reviewer="Before OSS: Box 731 documentary review and distinct employment chronology",page=page,access_date=DATE)
        for r,u,a in zip(cases,b["person_updates"],b["research_attempts"],strict=True):
            name,_,_,_,why,_=rs[r]
            v=(page,r)
            a.update(query_variant_type="box731_documentary_review",
                     query_text=f'"{name}": printed filing and bounded protected-field and literal comparisons; documentary prior work or service review.',
                     rejection_reasons=why,candidate_sources_rejected=max(0,LITERAL.get(v,0)-int(v in CARDS))+int(v in DISPUTED))
            priority,=db.execute("SELECT archival_review_priority FROM person_entities WHERE person_id=?",(u["person_id"],)).fetchone()
            if priority:
                u["archival_review_priority"]=priority
        revise(b,old,page,prefix)
        if merged is None:
            merged=b
        else:
            for key in ("sources","organizations","affiliations","claims","person_updates","research_attempts"):
                merged[key].extend(b[key])
    return merged


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    for field,kind in (("database",Path),("army-zip",Path),("started",str),("completed",str)):
        parser.add_argument("--"+field,type=kind,required=True)
    args=parser.parse_args()
    with closing(sqlite3.connect(args.database.resolve().as_uri()+"?mode=ro&immutable=1",uri=True)) as db:
        bundle=build(db,args.army_zip,args.started,args.completed)
    EvidenceBundle.model_validate(bundle)
    OUT.write_text(json.dumps(bundle,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
