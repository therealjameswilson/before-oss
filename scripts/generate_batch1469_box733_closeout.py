"""Review 36 Box 733 filings through 33 active profiles, preserving the linked pairs."""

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

BOX, PAGE, DATE, P = 733, 441, "2026-12-07", "b1469-box733-"
OUT = ROOT / f"research/evidence-box733-closeout_batch-1469_{DATE}.json"
CONFLICT, PREWAR, VERIFIED = "conflicting_sources","documented_prewar_employer_found","verified_employer_found"
DUPLICATES = {26:25,28:27,30:29}
SPIEGEL = ("The exact nonshared Army comparison, documented teaching and biographies explicitly identifying OSS "
           "service support Henry William Spiegel. Berlin and Wisconsin degrees and Cornell fellowship are "
           "education and funding, not employers. Duquesne is a separate named employment relationship.")
SPINELLI = ("The archival profile and Treccani link the distinctive indexed name to the former FIAT employee, "
            "French Foreign Legion member and later U.S. soldier. OSS contact is not proof of formal appointment.")
SPINGARN = ("Bowdoin's class and wartime account identify Edward David Woodberry Spingarn and place a "
            "Field Artillery Reserve commission during Trinity teaching, before 1942–1944 Signal Corps service.")
SPIROFF = ("The two linked index filings refer to the same active profile with corroborated Library of Congress "
           "wartime identity. The padded 1939 card is comparison-only, not a dated personal entry or named civilian job.")
CARDS = {
    4:("061042","175",ENTRY,"SPEYER GUNTHER J",171,"Salespersons","gunther-j-speyer",902),
    7:("281141","776",ENTRY,"SPIDELL JOHN B",175,"Inspectors, not elsewhere classified","john-b-spidell",902),
    8:("131042","011",ENTRY,"SPIEGEL HENRY W",170,"College presidents, professors, and instructors","henry-w-spiegel",902),
    9:("171142","932",RES,"SPIEGEL IRVING H",174,"Construction occupations, not elsewhere classified","irving-h-spiegel",902),
    14:("260743","992",ENTRY,"SPIEZER FRANCIS E",304,"Student","francis-e-spiezer",902),
    16:("310743","735",ENTRY,"SPIKE ISAAC P",174,"Routemen","isaac-p-spike",902),
    19:("070743","524",ENTRY,"SPINELLI SAVERIO",174,"Brick and stone masons, and tile setters","saverio-spinelli",902),
    25:("241042","688",ENTRY,"SPIRO PETER",174,"Occupations in mechanical treatment of metals, not elsewhere classified","peter-spiro",903),
    29:("150942","061",RES,"SPIROPOULOS WILLIAM J",171,"Radio operators","william-j-spiropoulos",903),
    34:("240742","072",RES,"SPIVAK LOUIS",171,"Retail managers","louis-spivack",903),
    39:("201041","736",ENTRY,"SPLAWSKI CHESTER J",174,"Chauffeurs and drivers, bus, taxi, truck, and tractor","chester-j-splawski",903),
}
PADDED={13,17,27,28}
MISSES={5,13,17,18,22,33}
LITERAL=dict.fromkeys((4,6,7,8,10,11,12,13,14,15,16,17,25,26,27,28,29,30,31,35,39),1)|{9:3,19:2}
RANKS={4:"T/5",11:"T/4"}
VARIANTS={8:["Henry William Spiegel"],9:["Irving H Spiegel"],21:["Edward David Woodberry Spingarn"],
          27:["Boris Robert Spiroff"],34:["Louis Spivak"]}
EXTRA={8:("post","hagemann","gugg"),20:("antic","treccani"),21:("bowdoin","bowdoin-obit"),27:("spiroff",)}

# Indexed name, previous disposition, identity, current disposition, outcome, next evidence.
ROWS={
    1:("Ann Sperry",ARCHIVE,U,ID,"The Ann and Anne spellings are separate printed filings with no independent signed bridge. Neither supplies the other's work.","Compare signed originals and two dated identifying details."),
    2:("Anne Sperry",ARCHIVE,U,ID,"No independent marker links Anne to Ann Sperry or identifies her earlier workplace.","Check original spelling, signed given name and dated employment."),
    3:("Edith Sperry",ARCHIVE,U,ARCHIVE,"The surname shared with nearby rows does not corroborate any employer or earlier service.","Find signed full name and a separate dated work or duty record."),
    4:("Gunther J Speyer",OCC,H,OCC,"Exact name and nonshared field identify the intake card. Salespersons is an occupational category, not a named workplace.","Find a verified employer and first duty record."),
    5:("Vincent H Spezia",ARCHIVE,U,ID,"The eligible exact field missed, and the name alone does not corroborate prior employment.","Verify the original field and match a dated work or service record."),
    6:("Astor R Spezzano",ARCHIVE,U,ID,"A literal Army candidate lacks a second independent marker or a documented employer link.","Check signed middle name and dated corroboration."),
    7:("John B Spidell",OCC,H,OCC,"The matching nonshared Army field documents intake in November 1941; its inspector category does not name a company.","Seek a period work reference and separately dated Army duty."),
    8:("Henry W Spiegel",VERIFIED,H,VERIFIED,SPIEGEL,"Find the dated Army posting and OSS appointment; distinguish degree and fellowship records from employers."),
    9:("Irving Spiegel",OCC,H,OCC,"The nonshared field matches a reserve card naming Irving H Spiegel, distinct from Henry. Construction is a broad category and the card does not date active duty.","Find the actual employer and first active duty record."),
    10:("Nathan Spiegel",ARCHIVE,U,ID,"The literal Army lead does not supply an independent identity bridge. No nearby Spiegel employment is attributed.","Check full signed name and independent dated evidence."),
    11:("Joe G Spiegler",CONFLICT,"conflicting",CONFLICT,"The shared field returns the spelling of this filing, but the distinct p. 440 Speigler filing carries the same field. This alone does not resolve the conflict.","Compare both signed jackets and independently dated service or work records."),
    12:("Alan G Spielman",ID,"ambiguous",ID,"The first printed filing and the literal name do not establish it as a duplicate of the second.","Compare signed names and dated personnel evidence for both rows."),
    13:("Alan G Spielman",ID,"ambiguous",ID,"The second printed filing's padded comparison missed. A matching name is insufficient to link the adjacent filing.","Verify the original field and independent dated identity before any merge."),
    14:("Francis E Spiezer",OCC,H,OCC,"The matching nonshared Army field identifies Spiezer and a student category. It does not link the separately spelled Speizer filing or suggest a school.","Find school attendance and dated first service record."),
    15:("James M Spigner",ARCHIVE,U,ID,"One literal candidate lacks independent corroboration of this filing or any earlier employment.","Check signed full name and dated earlier duty or work."),
    16:("Isaac P Spike",OCC,H,OCC,"The matching nonshared field identifies the Army card. Its routemen category names neither employer nor precise duties.","Seek a documented workplace and first posting."),
    17:("David H Spiller",ARCHIVE,U,ID,"The padded comparison-only plan missed. One literal lead cannot identify the indexed person.","Check the original field and independent signed or dated evidence."),
    18:("Frank W Spiller",ARCHIVE,U,ID,"The exact field missed; no namesake's work history is safely attributed.","Verify the original field and corroborate signed full name."),
    19:("Saverio Spinelli",OCC,H,OCC,"The nonshared field and exact name distinguish the match among two literal leads. The masonry category names no employer and does not connect him to Veniero.","Identify a contractor or worksite and verify first duty independently."),
    20:("Veniero Spinelli",PREWAR,H,PREWAR,SPINELLI,"Seek original dated military assignments; do not infer paid employment or OSS appointment from travel or association."),
    21:("Edward Spingarn",VERIFIED,H,VERIFIED,SPINGARN,"Locate dated Trinity and Reserve orders and the actual wartime transfer; distinguish concurrent reserve and teaching roles."),
    22:("Merle J Spirek",ARCHIVE,U,ID,"The exact protected comparison missed and supplies no earlier work or service for the printed spelling.","Check the signed spelling and a dated second identifier."),
    23:("Grace M Spiro",ID,"ambiguous",ID,"No signed identity or dated employment connects this Grace filing to the adjacent one.","Compare the two jackets; do not attach a candidate to both."),
    24:("Grace M Spiro",ID,"ambiguous",ID,"This second filing remains separately indexed and lacks a direct independent corroborator.","Find dated service or work records and compare the original signatures."),
    25:("Peter Spiro",OCC,H,OCC,"Both printed rows already link to one profile and return the same exact Army intake card. The metalworking grouping names no plant.","Confirm the separately preserved jackets and identify any earlier named workplace."),
    27:("Boris Spiroff","completed","confirmed","completed",SPIROFF,"Use dated signed service or work records to verify the reported early Army service; do not promote the padded result."),
    29:("William J Spiropoulos",OCC,H,OCC,"The two printed rows already share one person and one exact reserve card. The radio operator grouping names no employer.","Find the named employer or training record and an independently dated activation."),
    31:("Milton A Spitz",ARCHIVE,U,ID,"One literal name does not independently confirm a job or posting for this filing.","Check original signed name and corroborate prior work or service."),
    32:("Walter F Spitzform",ARCHIVE,U,ARCHIVE,"The printed uncommon spelling is preserved without adapting it to another person's career.","Check original signature and a dated role."),
    33:("Leo X Spitzmiller",ARCHIVE,U,ID,"The exact field missed. The printed X is not expanded without evidence.","Verify the original protected field and independently corroborate the full name."),
    34:("Louis Spivack",OCC,H,OCC,"The nonshared exact field, matching given name and one-letter Spivak variant support the previously reviewed reserve card. The retail category names no employer.","Verify the signed spelling, retail employer and separate active-duty date."),
    35:("Sydney S Spivack",ARCHIVE,U,ID,"A literal lead does not identify this filing or connect Sydney to Louis Spivack.","Obtain two independent markers and a dated role."),
    39:("Chester J Splawski",OCC,H,OCC,"The Box 733 nonshared field and exact name match an October 1941 intake. The broad driver code supplies no employer, and this does not resolve the separate Box 734 filing.","Compare independently dated work and duty records before linking the two Chester filings."),
}


def verify(db,archive):
    rows=db.execute("""SELECT s.source_row_number,p.display_name,coalesce(s.rank_raw,''),
        coalesce(s.notes_raw,''),s.archive_location,s.last_name,s.first_name,s.middle_name_or_initial,s.suffix,
        coalesce(s.serial_number_normalized,''),s.source_record_id,p.person_id FROM source_records s
        JOIN person_source_links l USING(source_record_id) JOIN person_entities p USING(person_id)
        WHERE s.box_number=? AND s.source_page=? ORDER BY 1""",(BOX,PAGE)).fetchall()
    expected=sorted(set(ROWS)|set(DUPLICATES))
    assert [tuple(v)[:5] for v in rows]==[(r,ROWS[DUPLICATES.get(r,r)][0],RANKS.get(r,""),"","230/86/41/02") for r in expected]
    fields={r:(v,pid) for r,_,_,_,_,_,_,_,_,v,_,pid in rows}
    assert len({pid for _,pid in fields.values()})==len(ROWS)
    assert all(fields[a]==fields[b] and fields[a][0] for a,b in DUPLICATES.items())
    assert db.execute("SELECT count(*) FROM source_records WHERE box_number=?",(BOX,)).fetchone()[0]==36
    ids,diag=plan(db,PAGE,PAGE,True)
    eligible={tuple(v[-2:]):v[0] for v in rows if tuple(v[-2:]) in diag}
    assert set(eligible.values())==set(CARDS)|{11,26,27,28,30}|MISSES
    for key,r in eligible.items():
        assert diag[key]["shared_identifier"]==(r==11)
        assert diag[key]["comparison_basis"]==("seven_digit_zero_padded_lead" if r in PADDED else "exact_eight_digit")
    got={}
    for a in _verified_scan(archive,ids,ARMY_BULK_SHA256)[0]:
        if (r:=eligible.get((a.source_record_id,a.person_id))) is not None:
            assert r not in got
            got[r]=(a.alignment,a.card_layout)
            if DUPLICATES.get(r,r) in CARDS:
                assert (a.entry_date_code,a.occupation_code,a.card_layout,a.army_name)==CARDS[DUPLICATES.get(r,r)][:4]
            if r in {27,28}:
                assert a.army_name=="SPIROFF BORIS"
    assert got==({11:("name_agrees",ENTRY),27:("name_agrees",ENTRY),28:("name_agrees",ENTRY),
                 26:("name_agrees",ENTRY),30:("name_agrees",RES)}|
                 {r:("name_conflict" if r==34 else "name_agrees",d[2]) for r,d in CARDS.items()})
    counts={}
    for start in range(0,len(rows),12):
        probes={r:NameProbe(tuple(_tokens(" ".join(filter(None,(s,f,m,z))))),v,True)
                for r,_,_,_,_,s,f,m,z,v,_,_ in rows[start:start+12]}
        counts.update({k:(len(h.leads),h.saturated) for k,h in scan_name_leads_bounded(archive,probes).items()
                       if h.leads or h.saturated})
    assert counts=={r:(n,False) for r,n in LITERAL.items()}


SOURCES = {
    "post":"washington-post-spiegel-obituary-b902","hagemann":"cambridge-hagemann-spiegel-b902",
    "gugg":"guggenheim-spiegel-list-b902","antic":"antifascistispagna-spinelli-b902",
    "treccani":"treccani-spinelli-b902","bowdoin":"bowdoin-fall-2005-spingarn-b902",
    "bowdoin-obit":"bowdoin-spingarn-obituary-b902","spiroff":"loc-boris-spiroff-b903",
}
ORG = {
    "army":ARMY_ID,"army-existing":"24facf23-e75a-54f2-a37a-0ef1509bc18a",
    "duquesne":"b38130b4-1e07-55ad-af44-bbecd16f1244","berlin":"3fecdf0a-1887-500d-bd71-c9cf6e3d1f84",
    "cornell":"e1357e85-f9f9-5409-b56d-a75b4c3326fa","wisconsin":"887835f0-4cc0-571a-80db-c01301e96130",
    "fiat":"1bafd60a-9020-5008-8854-898f004b873f","legion":"1a41cf2e-f9b1-554e-b5d9-db1dc4193761",
    "erc":"1a331b62-5230-5f2d-b133-20d802a4aada","trinity":"3611f129-00af-5d0b-b341-84258238aa04",
    "signal":"b74385f0-d945-50be-af5c-5127da015fbf","harvard":"2566673f-b5f3-5264-bbcf-482524c1e77e",
}


def docs(old):
    idx,army,tech,codes=official()
    out=[dict(index_doc(idx,P,PAGE,1,BOX),locator="Printed p. 441, rows 1–35 and 39; protected fields withheld"),
         dict(army,key=P+"army",locator="Box 733 protected-field and bounded literal comparisons; protected fields withheld"),
         dict(tech,key=P+"tech",locator="PDF images 44–46; enlistment and reserve layouts")]
    out.extend(dict(codes,key=P+f"code{n}",stable_url=codes["stable_url"]+f"#page={n}",
                    locator=f"PDF image {n}; Army civilian classification") for n in (170,171,174,175,304))
    out.extend(dict(prior_item(old,"sources",key),key=P+k) for k,key in SOURCES.items())
    return out


def organizations(db):
    return [existing_org(db,P+k,oid) for k,oid in ORG.items()]+[
        dict(key=P+"field-reserve",canonical_name="U.S. Army Field Artillery Reserve",
             historical_name="U.S. Army Field Artillery Reserve",organization_type="Army reserve branch",
             sector="military",country="United States",parent_organization_id=ARMY_ID,
             normalization_notes="Reserve commission reported by Bowdoin; distinct from subsequent Signal Corps service."),
    ]


def roles(r):
    forms=[]
    if r==8:
        forms.extend([
            result("berlin","University of Berlin","Doctorate in law","student","high",C,"Degree dated 1933; enrollment dates unknown",EARLY,
                   "Hagemann's scholarly article dates Spiegel's doctorate in law at the University of Berlin to 1933.",
                   "This is a degree, not a teaching appointment or an employer.",("hagemann",),end="1933",location=("Berlin",None,"Germany")),
            result("cornell","Cornell University","Study fellowship","professional_affiliation","high",C,
                   "Reported after leaving Germany and before the 1939 Wisconsin degree; exact dates unknown",EARLY,
                   "The obituary places Spiegel at Cornell on a study fellowship before his Wisconsin doctorate.",
                   "Neither wages nor the fellowship sponsor are established by this account.",("post",),location=("Ithaca","New York","United States")),
            result("wisconsin","University of Wisconsin","Doctorate in economics","student","high",C,"Degree dated 1939; attendance dates unknown",EARLY,
                   "Hagemann dates Spiegel's Wisconsin doctorate in economics to 1939.",
                   "This is separate from his paid Duquesne teaching.",("hagemann",),("post",),end="1939",location=("Madison","Wisconsin","United States")),
        ])
    if r==20:
        return [
            result("legion","Legione Straniera","French Foreign Legion service","military_assignment","high",B,
                   "Enlistment reported at the outbreak of the European war; discharge not dated",EARLY,
                   "The archival biographical profile places Spinelli in the French Foreign Legion at the outbreak of World War II.",
                   "This is separate from the later U.S. Army service; no rank, unit, or exact enlistment date is given.",
                   ("antic",),("treccani",),start="1939"),
            result("erc","Emergency Rescue Committee","Collaborated with the Emergency Rescue Committee","professional_affiliation","medium",B,
                   "Reported during the U.S. period before his Army enlistment; dates and terms absent",OPEN,
                   "The archival biographical profile reports that Spinelli collaborated with the Emergency Rescue Committee after reaching the United States.",
                   "Collaboration is documented as an affiliation, not salary, a named job title, or an immediate OSS predecessor.",
                   ("antic",),("treccani",)),
        ]
    if r==21:
        return [
            result("harvard","Harvard University","Graduate student in history and economics","student","high",B,
                   "Master's degree in 1934 and PhD in 1940; attendance intervals not stated",EARLY,
                   "Bowdoin reports Spingarn's Harvard master's in history in 1934 and doctorate in economics in 1940.",
                   "Degree dates establish study, not a Harvard appointment.",("bowdoin",),end="1940",location=("Cambridge","Massachusetts","United States")),
            result("field-reserve","U.S. Army Field Artillery Reserve","Second lieutenant, Field Artillery Reserve","military_assignment","high",B,
                   "Commissioned while teaching; effective date not given",EARLY,
                   "Bowdoin places his Field Artillery Reserve commission during his employment at Trinity College.",
                   "The reserve commission does not date active duty or the end of his teaching; Signal Corps service is separate.",
                   ("bowdoin",)),
        ]
    if r not in CARDS:
        return forms
    raw,_,layout,*_=CARDS[r]
    reserve=layout==RES
    when=historical_entry_date(raw)
    early=r in {7,39}
    return forms+[result("army","U.S. Army","Enlisted reserve record; activation not established" if reserve else "Army intake; first posting not established",
                         "military_assignment","high",A,"Dated Army-card event only",EARLY if early else OPEN,
                         f"The reviewed Army card dates {'a reserve event' if reserve else 'intake'} to {when}.",
                         "The card does not give an activation date, first duty posting, or OSS appointment." if reserve else
                         "The Army intake date is not a first posting or OSS appointment.",
                         ("army","tech"),start=when)]


def revise(b,old):
    def add(table,key,**changes):
        b[table].append(dict(prior_item(old,table,key),**changes))
    def links(*keys):
        return [dict(source_key=P+k) for k in keys]
    for r,(raw,_,layout,_,n,label,name,batch) in CARDS.items():
        when=historical_entry_date(raw)
        why=ROWS[r][4]
        timing=f"The {when} date belongs to the Army {'reserve record' if layout==RES else 'intake record'}, not to work dates, active duty, or an OSS appointment."
        add("affiliations",f"{name}-occupation-b{batch}",occupation=label,
            role_title="Student; institution not recorded" if r==14 else label,start_date=None,end_date=None,
            immediate_pre_oss=False,last_civilian_pre_service=False,pre_oss_temporal_basis=OPEN,
            research_notes=timing,date_precision=f"Army card dated {when}; civilian dates unknown")
        add("claims",f"occupation-{name}-b{batch}",claim_text=f"The {when} Army record gives the civilian category {label.lower()}.",
            evidence_excerpt=None,evidence_paraphrase=f"The matched card and classification list give {label.lower()}; no organization is named.",
            identity_match_assessment=why,match_notes=why,temporal_assessment=timing,sources=links("army",f"code{n}"))
    note="Duquesne is the last documented civilian employer. The 1939–1942 department service is reported by year; the precise departure and OSS appointment are not stated."
    add("affiliations","henry-spiegel-duquesne-b902",organization_key=P+"duquesne",research_notes=note,
        date_precision="Reported in Duquesne's economics department from 1939 to 1942; exact dates unknown")
    add("claims","last-civilian-henry-spiegel-duquesne-b902",evidence_excerpt=None,evidence_paraphrase=note,
        identity_match_assessment=SPIEGEL,match_notes=SPIEGEL,temporal_assessment=note,
        sources=links("post","hagemann","gugg"))
    timing="The archival biography places the job before the July 1931 arrest; it does not give a hire date, separation date, job title or an OSS transition."
    add("affiliations","veniero-spinelli-fiat-b902",organization_key=P+"fiat",end_date=None,
        date_precision="Job documented before July 1931 arrest; employment dates not given",research_notes=timing)
    add("claims","earlier-veniero-spinelli-fiat-b902",evidence_excerpt=None,evidence_paraphrase=timing,
        identity_match_assessment=SPINELLI,match_notes=SPINELLI,temporal_assessment=timing,sources=links("antic"))
    timing=("The archival biography dates permission to enlist and reported U.S. Army service to 1943. Treccani corroborates his U.S. soldier "
            "status and OSS contact but does not date an OSS appointment. No precise enlistment date is given.")
    add("affiliations","veniero-spinelli-us-army-b902",organization_key=P+"army-existing",start_date=None,
        date_precision="Enlistment authorized and service reported in 1943; effective appointment unknown",research_notes=timing)
    add("claims","military-veniero-spinelli-us-army-b902",
        claim_text="An archival biography places Spinelli's U.S. Army service in 1943; his OSS appointment is not established.",
        evidence_excerpt=None,evidence_paraphrase=timing,identity_match_assessment=SPINELLI,match_notes=SPINELLI,
        temporal_assessment=timing,sources=links("antic","treccani"))
    timing="Bowdoin places the Field Artillery Reserve commission while he was teaching at Trinity. Later active Signal Corps service is dated separately; the end of teaching is not dated."
    add("affiliations","edward-spingarn-trinity-b902",organization_key=P+"trinity",end_date=None,
        date_precision="Teaching documented concurrent with reserve commission; exact tenure unknown",research_notes=timing)
    add("claims","last-civilian-edward-spingarn-trinity-b902",evidence_excerpt=None,evidence_paraphrase=timing,
        identity_match_assessment=SPINGARN,match_notes=SPINGARN,temporal_assessment=timing,sources=links("bowdoin"))
    timing="Bowdoin dates Signal Corps service in 1942–1944 and OSS service in 1944–1945; the individual transfer order date is unknown."
    add("affiliations","edward-spingarn-signal-corps-b902",organization_key=P+"signal",pre_oss_temporal_basis="strongly_date_bounded",
        date_precision="Reported 1942–1944; exact transfer date not given",research_notes=timing)
    add("claims","immediate-edward-spingarn-signal-corps-b902",evidence_excerpt=None,evidence_paraphrase=timing,
        identity_match_assessment=SPINGARN,match_notes=SPINGARN,temporal_assessment=timing,sources=links("bowdoin"))
    add("affiliations","boris-spiroff-us-army-b903",organization_key=P+"army-existing",research_notes=SPIROFF)
    add("claims","immediate-boris-spiroff-army-b903",evidence_excerpt=None,identity_match_assessment=SPIROFF,
        match_notes=SPIROFF,sources=links("spiroff","index"))
    add("claims","identity-louis-spivack-b903",evidence_excerpt=None,evidence_paraphrase=ROWS[34][4],
        identity_match_assessment=ROWS[34][4],match_notes=ROWS[34][4],
        temporal_assessment="The reserve card does not date active duty or prior civilian employment.",sources=links("index","army","tech"))


def build(db,archive,started,completed):
    if datetime.fromisoformat(started)>datetime.fromisoformat(completed):
        raise ValueError("Review completion precedes start.")
    db.row_factory=sqlite3.Row
    verify(db,archive)
    old=[load_old(n) for n in ("evidence-page441-sperry-to-spiro-review_batch-902_2026-10-25.json",
                              "evidence-page441-spiro-to-sporborg-review_batch-903_2026-10-25.json")]
    cases={r:(name,BOX,prior,1,identity,status,VARIANTS.get(r),why,f"Box {BOX}: {follow}",
              ("army",*EXTRA.get(r,())),roles(r)) for r,(name,prior,identity,status,why,follow) in ROWS.items()}
    b=assemble(db,started,completed,docs(old),organizations(db),cases,prefix=P,
               reviewer="Before OSS: Box 733 documentary and linked-filing review",page=PAGE,access_date=DATE)
    primary_to_other={v:k for k,v in DUPLICATES.items()}
    for r,u,a in zip(cases,b["person_updates"],b["research_attempts"],strict=True):
        name,_,_,_,why,_=ROWS[r]
        filing=f"printed rows {r} and {primary_to_other[r]}" if r in primary_to_other else f"printed row {r}"
        a.update(query_variant_type="box733_documentary_review",
                 query_text=f'"{name}": {filing}; bounded protected and literal comparison; dated prior work or service.',
                 rejection_reasons=why,candidate_sources_rejected=max(0,LITERAL.get(r,0)-int(r in CARDS or r==27))+int(r==11))
        priority,=db.execute("SELECT archival_review_priority FROM person_entities WHERE person_id=?",(u["person_id"],)).fetchone()
        if priority:
            u["archival_review_priority"]=priority
    revise(b,old)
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
