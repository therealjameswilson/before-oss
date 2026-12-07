"""Auditable Box 742 review, including independent civilian and Navy histories."""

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
from scripts.generate_batch1433_box697_closeout import H, ID, OCC, U, load_old
from scripts.generate_batch1464_box728_closeout import prior_item

BOX, DATE, P = 742, "2026-12-07", "b1478-box742-"
OUT = ROOT / f"research/evidence-box742-closeout_batch-1478_{DATE}.json"
OLD = ("evidence-page446-steele-to-steiker-review_batch-911_2026-10-25.json",
       "evidence-page446-steimack-to-steinhope-review_batch-912_2026-10-25.json")
CONF, PROB, DONE = "confirmed", "probable", "completed"
PRE, VERIFIED, TIME = "documented_prewar_employer_found", "verified_employer_found", "needs_temporal_review"
STEICHEN = ("An exact nonshared protected field and initialized name match the Army card. The Board interview agrees on the name "
            "and April 7, 1942 Army intake. Its available transcription differs from the index reference by one character; "
            "high confidence until the original reference can be reread.")
STEHLI = ("The uncommon name and documented wartime record support the link to Henry Emil Stehli. The contemporary article "
          "establishes his Stehli Silks executive role in 1932, not a departure date or the immediately preceding job.")
STEINBERG = ("Yale, the artist's Foundation and National Gallery document the same artist's prewar study and work, February 1943 "
              "Naval Reserve commission and subsequent wartime OSS service. A differently dated and aged Army namesake is not used.")
STEINBERG_TIMING = ("Commission and Navy reporting are dated; the China post had joint Navy–OSS involvement, while "
                    "the December 1943 reassignment to direct OSS duty is more clearly dated. No exact first OSS date is imposed.")
ESTELLE = ("The contemporary resignation table records a rare exact name at the Civilian Pilot Training Division. "
           "It does not name the next employer or identify the date of her OSS entry; the index match stays probable.")
JONAS = ("The exact nonshared field links the indexed spelling to the Steigmann Army variant, corroborated by a separate "
         "community veterans history. The grade field does not yield a reliably interpretable rank.")

# Name, previous identity/status/attempt count, revised identity/status, assessment, next action.
ROWS = {
    15:("Henry E Stehli",H,VERIFIED,1,H,VERIFIED,STEHLI,"Seek dated silk-company payroll or resignation and the first signed wartime appointment."),
    18:("Nicholas J Steichen",CONF,OCC,1,H,DONE,STEICHEN,"Read the original Board image and the signed Air Forces finance and OSS orders; find civilian work records."),
    19:("Nicholas J Steichen",U,ARCHIVE,1,U,ID,"This second Nicholas J. Steichen row has a different protected field. The padded comparison missed; the one literal Army card belongs to the first filing.",
        "Examine this separate personnel file and do not copy the first filing's occupation or military training."),
    20:("Sidney G Steifel",PROB,PRE,1,PROB,PRE,"The 1937 city directory records a same-name mattress-company driver. Later directory leads do not establish continuity, a 1941 job, or a wartime filing match.",
        "Check wartime hiring papers and the original 1939–1942 city-directory entries."),
    21:("Seymour Steiger",U,ARCHIVE,1,U,ARCHIVE,"The padded comparison missed; there is no initialized-name record or independent wartime posting bridge.",
        "Verify original protected field, birthplace or dated occupation without relying on the name alone."),
    22:("Jonas Steigman",H,OCC,1,H,OCC,JONAS,"Seek original Camp Ritchie attendance and assignment orders, and identify any earlier retail employer."),
    23:("Jerome A Steiker",U,ARCHIVE,1,U,ARCHIVE,"The exact comparison missed. Jerome J. Steiker has a different middle initial and no confirmed filing bridge.",
        "Seek the original application and signed full name or work history."),
    25:("Albert S Stein",U,ARCHIVE,3,U,ARCHIVE,"The exact comparison missed; no alternate candidate has two independent identifiers corresponding to this wartime filing.",
        "Check signed name and initial, appointment records and previous occupational history."),
    26:("Bernard Stein",H,OCC,1,H,OCC,"One exact field distinguishes the October 1943 Army intake among twenty literal Army names. The typesetting category does not name a press, publisher or company.",
        "Find dated work history or trade-union records and personal military orders."),
    27:("Eleanor M Stein",U,ARCHIVE,1,U,ARCHIVE,"The initialized name alone does not tie civil directory or genealogical namesakes to this filing.",
        "Find a signed appointment and independent occupation evidence."),
    28:("Jack A Stein",H,OCC,1,H,OCC,"The exact Army Reserve card predates any established OSS appointment; the shipping and receiving category does not name an employer.",
        "Verify active-duty reporting date and an earlier work statement."),
    29:("Kenneth W Stein",U,ARCHIVE,1,U,ID,"Two literal enlisted-name leads date to 1942. Neither is independently linked to the indexed second lieutenant.",
        "Compare the original commissioning order and signed career statement before using either enlisted lead."),
    30:("Maldwin Stein",U,ARCHIVE,1,U,ARCHIVE,"The separate NARA name index is an administrative research lead, not a dated employer or appointment.",
        "Read the Washington administrative file and this dossier to verify the identity and establish earlier work."),
    31:("Morris I Stein",H,ARCHIVE,1,H,ARCHIVE,"The exact field identifies November 1944 Army intake. Code 037 is not interpreted from the checked list. The NYU namesake's later academic career does not establish pre-OSS work.",
        "Seek signed civilian history and wartime orders; check other contemporary codebook editions without guessing."),
    32:("Patricia A Stein",U,ARCHIVE,1,U,ARCHIVE,"The initialized name has no corroborated wartime appointment or named employer in the reviewed material.",
        "Check signed name and recruiting or assignment correspondence."),
    33:("Robert L Stein",H,OCC,1,H,OCC,"A nonshared field distinguishes the October 1942 Army Reserve entry from other literal names. Salesperson coding does not name a store or employer.",
        "Find his active-duty orders and signed civilian work chronology."),
    34:("Sol W Stein",H,OCC,1,H,OCC,"The exact card records a broad manufacturing category. The malformed grade field and later literary namesakes do not establish rank or a particular civilian role.",
        "Verify grade and named work in original orders or hiring papers."),
    35:("Wilbur Stein",U,ARCHIVE,1,U,ARCHIVE,"The NARA name index identifies a wartime finance-file lead; it does not show the prior employer or first OSS appointment.",
        "Read the Kunming finance file and compare it against this dossier, without treating a wartime office as pre-OSS."),
    36:("Estelle H Steinacker",PROB,TIME,1,PROB,TIME,ESTELLE,"Seek a dated appointment and the resignation paperwork identifying her next employer."),
    37:("Frederick E Steinbach",H,OCC,1,H,OCC,"The exact Reserve card identifies a broad bookkeeping and cashier category; it does not identify a bank, workplace or active-duty date.",
        "Locate original work evidence and the date of active reporting."),
    38:("Rudolph R Steinbeck",U,ARCHIVE,1,U,ARCHIVE,"No initialized Army lead or corroborated earlier affiliation distinguishes the published variants.",
        "Establish signed spellings and dated appointment or prior job."),
    39:("Arthur J Steinberg",U,ARCHIVE,1,U,ID,"A June 1941 literal Army candidate lacks a filing-specific corroborating identifier; commercial and patent namesakes do not identify earlier work.",
        "Find original signed orders and another independent identifier."),
    40:("Howard O Steinberg",U,ARCHIVE,1,U,ID,"A September 1942 Reserve name lead lacks independent corroboration for this filing.",
        "Check the original signed name, branch or appointment and prior employer."),
    41:("Saul Steinberg",H,DONE,1,H,DONE,STEINBERG,"Locate dated OWI end, contract correspondence and first administrative order distinguishing Navy and OSS duty."),
    42:("Ernest W Steinbrenner",U,ARCHIVE,1,U,ID,"One August 1942 literal Reserve lead is not in itself a match. Local references cannot date or establish pre-OSS work.",
        "Seek a signed transfer or appointment and independent prior work evidence."),
    43:("Alvin E Steiner",U,ARCHIVE,1,U,ARCHIVE,"The exact comparison missed; similarly named veterans are not assigned to the filing.",
        "Verify signed name, branch and protected field."),
    44:("Francis B Steiner",U,ARCHIVE,1,U,ARCHIVE,"The initialized name and place or surname-only leads do not establish a wartime match.",
        "Seek an original dated assignment and signed work statement."),
    45:("Stephen Steinhardt",U,ARCHIVE,1,U,ARCHIVE,"Research results about Laurence Steinhardt do not identify the indexed Stephen. No literal Army lead distinguishes his prehistory.",
        "Find signed names and employment or service identifiers in the original dossier."),
}
RANKS={29:"2nd LT",33:"PFC"}
PINS={18:("070442","097","name_agrees",ENTRY),22:("210942","072","name_conflict",ENTRY),
      26:("251043","444","name_agrees",ENTRY),28:("151242","134","name_agrees",RES),
      31:("091144","037","name_agrees",ENTRY),33:("021042","175","name_agrees",RES),
      34:("150345","713","name_agrees",ENTRY),37:("250842","101","name_agrees",RES)}
MISSES={19,21,23,25,43}
PAD={19,21}
LITERAL={18:1,19:1,26:20,28:1,29:2,31:1,33:5,34:1,37:1,39:1,40:1,41:1,42:1}
OCC_KEY={18:("nicholas-j-steichen",911,171),22:("jonas-steigman",911,171),26:("bernard-stein",912,173),
         28:("jack-a-stein",912,171),33:("robert-l-stein",912,171),34:("sol-w-stein",912,174),
         37:("frederick-e-steinbach",912,171)}
REFS={15:("time","williams","cia"),18:("board",),20:("sidney-dir",),22:("jonas-vets",),
      30:("index-guide",),31:("tech","code171","nyu"),35:("index-guide",),36:("estelle",),
      41:("yale","foundation","milano","nga","newyorker-1941")}


def verify(db,archive):
    rows=db.execute("""SELECT s.source_page,s.source_row_number,p.display_name,coalesce(s.rank_raw,''),
        coalesce(s.notes_raw,''),s.archive_location,s.source_record_id,p.person_id,p.identity_status,
        s.last_name,s.first_name,s.middle_name_or_initial,s.suffix,coalesce(s.serial_number_normalized,'')
        FROM source_records s JOIN person_source_links l USING(source_record_id)
        JOIN person_entities p USING(person_id) WHERE s.box_number=? ORDER BY 1,2""",(BOX,)).fetchall()
    assert [r[:6] for r in rows]==[(446,k,v[0],RANKS.get(k,""),"","230/86/41/03") for k,v in ROWS.items()]
    assert len({r[7] for r in rows})==len(rows)==28
    assert all(r[8]==ROWS[r[1]][1] for r in rows)
    assert db.execute("SELECT count(*) FROM source_records WHERE source_page=446 AND source_row_number IN (16,17,24,46) AND box_number=743").fetchone()==(4,)
    plans,diag=plan(db,446,446,True)
    keys={r[6:8]:r[1] for r in rows if r[6:8] in diag}
    assert set(keys.values())==PINS.keys()|MISSES
    assert all(not diag[r]["shared_identifier"] for r in keys)
    assert {r for k,r in keys.items() if diag[k]["comparison_basis"]=="seven_digit_zero_padded_lead"}==PAD
    selected={n:[x for x in group if (x.source_record_id,x.person_id) in keys] for n,group in plans.items()}
    observed={}
    for card in _verified_scan(archive,{k:v for k,v in selected.items() if v},ARMY_BULK_SHA256)[0]:
        r=keys[card.source_record_id,card.person_id]
        assert r not in observed
        observed[r]=(card.entry_date_code,card.occupation_code,card.alignment,card.card_layout)
        if r==22:
            assert card.army_name=="STEIGMANN JONAS"
    assert observed==PINS
    leads={}
    for offset in range(0,len(rows),24):
        probes={r[1]:NameProbe(tuple(_tokens(" ".join(filter(None,r[9:13])))),r[13],True) for r in rows[offset:offset+24]}
        leads.update(scan_name_leads_bounded(archive,probes))
    assert not any(x.saturated for x in leads.values())
    assert {r:len(x.leads) for r,x in leads.items() if x.leads}==LITERAL
    assert leads[41].leads[0].birth_year_code=="17"


def documents(old):
    idx,army,tech,codes=official()
    docs=[dict(index_doc(idx,P,446,15,BOX),locator="Printed p. 446, rows 15, 18–23, and 25–45"),
          dict(army,key=P+"army",locator="Box 742 bounded name and protected-field comparisons; protected values withheld"),
          dict(tech,key=P+"tech",locator="Physical PDF images 44–46, Army entry and civilian category fields; reserve layout checked")]
    for page in (171,173,174):
        docs.append(dict(codes,key=P+f"code{page}",stable_url=codes["stable_url"]+f"#page={page}",
                         locator=f"Physical PDF p. {page}, broad occupational category definitions"))
    for short,key in (("time","time-silk-reprint-b911"),("williams","williams-spies-congo-b911"),
                      ("cia","cia-review-stehli-b911"),("sidney-dir","digitalnc-steifel-1937-b911"),
                      ("jonas-vets","rinat-veterans-jonas-b911"),("index-guide","nara-oss-index-guide-b912"),
                      ("estelle","congress-steinacker-b912"),("yale","yale-steinberg-papers-b912")):
        docs.append(dict(prior_item(old,"sources",key),key=P+short))
    docs.append(dict(prior_item(old,"sources","hoover-oss-cairo-board-b911"),key=P+"board",
                     stable_url="https://digitalcollections.hoover.org/internal/media/dispatcher/331585/full#page=30",
                     locator="Physical image 30, section XXII; April 1942 Army and March 1943 OSS chronology; protected reference withheld"))
    for key,url,title,author,publisher,date,locator,quality in (
        ("foundation","https://saulsteinbergfoundation.org/chronology/1940s/","Saul Steinberg: 1940s chronology",
         "Saul Steinberg Foundation","Saul Steinberg Foundation",None,
         "1941–1943 entries: publications, May 1942 contributor contract, November OWI, and February/March Navy chronology",B),
        ("milano","https://saulsteinbergfoundation.org/essay/early-years-bucharest-milan/","Early Years: Bucharest & Milan",
         "Saul Steinberg Foundation","Saul Steinberg Foundation",None,"Paragraphs on Bertoldo and Settebello; dated specimen publications",B),
        ("nga","https://ngabiographies.org/biographies/saulsteinberg","Saul Steinberg",
         "National Gallery of Art","National Gallery of Art",None,"Early education, press contributions and 1943 Naval Reserve commission",B),
        ("newyorker-1941","https://www.newyorker.com/contributors/saul-steinberg","Saul Steinberg contributor archive",None,
         "The New Yorker",None,"Publication archive; descriptions of contributor work, not payroll",B),
        ("nyu","https://findingaids.library.nyu.edu/archives/mc_319/all/","New York University Archives Portrait Files",
         "New York University Archives","NYU Special Collections",None,"Dr. Morris I. Stein, 1961 and 1972; later namesake context only",B),
    ):
        docs.append(source(P+key,url,title,author,publisher,date,locator,quality))
    return docs


def roles(r):
    if r==41:
        return [
            result("owi","Office of War Information, Graphics Division","Civilian graphics consultant","government_assignment","high",B,
                   "Consultancy reported in November 1942; end date and employment contract unstated",EARLY,
                   "The Foundation dates Steinberg's appointment as a civilian graphics consultant to the Office of War Information in November 1942.",
                   "This dated assignment precedes the February 1943 commission, but no end date or last-employer statement is known.",
                   ("foundation",),("yale",),start="1942-11",location=("New York","New York","United States")),
            result("oni","Office of Naval Intelligence","Naval Reserve officer reporting for duty","military_assignment","high",B,
                   "Reported March 2, 1943; later direct OSS transfer date uncertain",OPEN,
                   "The Foundation chronology dates Steinberg's report to the Office of Naval Intelligence to March 2, 1943.",
                   STEINBERG_TIMING,("foundation",),("yale","nga"),start="1943-03-02"),
            result("bertoldo","Bertoldo","Cartoon contributor","professional_affiliation","high",B,
                   "Contributions beginning in 1936; publications also survive from other years",EARLY,
                   "The Foundation and Yale identify Bertoldo as an early Milan publication for Steinberg's cartoons.",
                   "The dated publication record does not establish payroll, continuous employment, or a last pre-OSS employer.",
                   ("milano","yale"),("nga",),start="1936",location=("Milan",None,"Italy")),
            result("settebello","Settebello","Editorial-board member","professional_affiliation","high",B,
                   "Editorial-board role beginning April 1938; exact departure date unstated",EARLY,
                   "The Foundation places Steinberg on Settebello's editorial board beginning in April 1938.",
                   "The sources distinguish this editorial role from earlier cartoon contributions; a salary or employment contract is not established.",
                   ("milano","yale"),("nga",),start="1938-04"),
        ]
    if r==18:
        return [result("air","Air Forces","Army finance training (school not named)","military_assignment","high",A,
                       "Training reported before March 1943 OSS finance duty; dates unstated",EARLY,
                       "In the Board interview, Steichen said that he attended an Army finance course before his OSS finance work.",
                       "No school name, civilian employer, or separate last duty unit is identified.",("board",),("army",))]
    if r not in {22,26,28,31,33,34,37}:
        return []
    date,_,_,layout=PINS[r]
    when=historical_entry_date(date)
    if layout==RES:
        return [result("army-org","Enlisted Reserve Corps","Enlisted Reserve Corps intake","military_assignment","high",A,
                       "Dated Reserve card; active duty reporting date unknown",OPEN,
                       f"The matching Enlisted Reserve Corps card is dated {when}.",
                       "The Reserve record does not establish active-duty entry, a unit, civilian dates, or an OSS transfer.",("army","tech"),start=when)]
    return [result("army-org","U.S. Army","Army intake; first posting not established","military_assignment",
                   "medium" if r==22 else "high",A,"Dated intake record; OSS relationship not established",OPEN,
                   f"The matched Army intake card{' under Steigmann' if r==22 else ''} is dated {when}.",
                   "This dates the Army card, not the first unit, work dates, or OSS entry.",("army","tech"),
                   ("jonas-vets",) if r==22 else (),start=when)]


def revise(bundle,old):
    def edit(table,k,**changes):
        bundle[table].append(dict(prior_item(old,table,k),**changes))
    def links(*keys):
        return [dict(source_key=P+k,support_type="supports" if i==0 else "context_only") for i,k in enumerate(keys)]

    edit("affiliations","henry-stehli-silks-b911",organization_key=P+"silk",start_date=None,end_date=None,
         immediate_pre_oss=False,last_civilian_pre_service=False,pre_oss_temporal_basis=EARLY,
         date_precision="Named secretary and treasurer in September 1932; actual employment span unknown",research_notes=STEHLI)
    edit("claims","employer-henry-stehli-silks-b911",claim_type="other_pre_oss_affiliation",
         claim_text="A contemporary 1932 account names Henry E. Stehli as secretary and treasurer of Stehli Silks Corporation.",
         evidence_excerpt=None,evidence_paraphrase="The September 1932 trade article records a named role with the firm; the historical study corroborates earlier work.",
         temporal_assessment="Verified earlier employer; the sources do not establish that it was his final civilian employer or the immediate OSS predecessor.",
         sources=links("time","williams","cia"))
    edit("affiliations","nicholas-steichen-usaaf-b911",organization_key=P+"air",identity_confidence=H,
         role_title="Army Air Forces service; later Technician Third Grade",
         research_notes="The dates mark Army intake and OSS entry, not the beginning or end of the technician grade.")
    edit("claims","identity-nicholas-j-steichen-b911",claim_text="The first Nicholas J. Steichen filing has a high-confidence Army and OSS identity match.",
         claim_confidence="high",evidence_excerpt=None,evidence_paraphrase=STEICHEN,identity_match_assessment=STEICHEN,match_notes=STEICHEN,
         temporal_assessment="The original interview image is needed to adjudicate the transcription discrepancy.",sources=links("army","index","board"))
    edit("claims","immediate-nicholas-steichen-usaaf-b911",evidence_excerpt=None,
         identity_match_assessment=STEICHEN,match_notes="The interview chronology is linked only to the first filing; the second file is unresolved.",
         sources=links("board","army"))
    for r,(stem,batch,page) in OCC_KEY.items():
        when=historical_entry_date(PINS[r][0])
        extra=dict(identity_confidence=H) if r==18 else {}
        edit("affiliations",f"{stem}-occupation-b{batch}",relationship_type="unknown",end_date=None,
             date_precision=f"Army record dated {when}; civilian dates and employer unstated",research_notes=ROWS[r][6],**extra)
        assessment=dict(identity_match_assessment=STEICHEN,match_notes=STEICHEN) if r==18 else {}
        edit("claims",f"occupation-{stem}-b{batch}",evidence_excerpt=None,evidence_paraphrase=ROWS[r][6],
             temporal_assessment="The record's date does not identify a work end date or the first OSS appointment.",
             sources=links("army",f"code{page}","tech"),**assessment)
    edit("affiliations","jonas-steigman-army-b911",organization_key=P+"army-org",start_date=None,
         date_precision="Community account reports Ritchie participation; no program dates or OSS order",research_notes=JONAS)
    edit("claims","army-jonas-steigman-b911",evidence_excerpt=None,
         temporal_assessment="Army intake and reported Ritchie affiliation are separate. No course date or OSS transfer is known.",
         sources=links("jonas-vets","army"))
    edit("affiliations","estelle-steinacker-cptd-b912",organization_key=P+"caa",end_date=None,
         date_precision="Listed among resignations since December 7, 1941, in the July 14, 1942 record; exact date not stated",
         research_notes=ESTELLE)
    edit("claims","other-estelle-steinacker-cptd-b912",evidence_excerpt=None,identity_match_assessment=ESTELLE,
         temporal_assessment="The table does not identify the next employer or relate the dated resignation window to OSS.",
         sources=links("estelle","index"))
    edit("affiliations","saul-steinberg-usnr-b912",organization_key=P+"navy",start_date="1943-02",end_date=None,
         date_precision="February 1943 commission; original date of direct OSS appointment unknown",research_notes=STEINBERG_TIMING)
    edit("claims","immediate-saul-steinberg-usnr-b912",evidence_excerpt=None,temporal_assessment=STEINBERG_TIMING,
         sources=[dict(source_key=P+k) for k in ("foundation","yale","nga")])
    edit("affiliations","saul-steinberg-new-yorker-b912",organization_key=P+"newyorker",end_date=None,
         date_precision="First publication October 25, 1941; right-of-first-refusal contract May 1942; continued contributions",
         research_notes="Permission to publish work and payment for drawings do not establish salaried magazine employment.")
    edit("claims","other-saul-steinberg-new-yorker-b912",evidence_excerpt=None,
         evidence_paraphrase="A first byline in 1941 and a May 1942 right-of-first-refusal agreement are documented. Other magazines also commissioned his work.",
         temporal_assessment="Contributions preceded and continued during service; they do not identify a staff job or last employer.",
         sources=links("foundation","yale","newyorker-1941"))


def build(db,archive,started,completed):
    if datetime.fromisoformat(completed)<datetime.fromisoformat(started):
        raise ValueError("Review completion precedes start.")
    old=[load_old(f) for f in OLD]
    ids={"army-org":ARMY_ID,"air":"75a3a185-5c26-548b-8be6-9bcdf51bc4eb",
         "owi":"b685a211-98e3-5936-bd79-4f9b9438bff0","oni":"c3688c2f-efdd-57a5-86f6-2f4b78e8640a",
         "newyorker":"d952a5bf-420f-5b7e-8c11-2bfa39fccfed","navy":"1b90fcf6-604d-588b-8a30-7bb08c930c6f",
         "silk":"5bf9cca0-5d1a-5946-a9c6-91c9f3db0ac0","caa":"c0e16776-7da4-582b-88fc-8799a1ada294"}
    orgs=[existing_org(db,P+k,oid) for k,oid in ids.items()]
    for key,name in (("bertoldo","Bertoldo"),("settebello","Settebello")):
        orgs.append(dict(key=P+key,canonical_name=name,historical_name=name,organization_type="illustrated humor newspaper",
                         sector="journalism_and_media",country="Italy",normalization_notes="Historical title as printed; no payroll status presumed."))
    cases={r:(name,BOX,prior,n,identity,status,None,note,f"Box {BOX}: {todo}",
              ("army",*REFS.get(r,()),*(("tech",f"code{OCC_KEY[r][2]}") if r in OCC_KEY else ())),roles(r))
           for r,(name,_,prior,n,identity,status,note,todo) in ROWS.items()}
    bundle=assemble(db,started,completed,documents(old),orgs,cases,prefix=P,
                    reviewer="Before OSS Box 742: index, original reports, institutional sources and bounded comparison",
                    page=446,access_date=DATE)
    for r,u,a in zip(ROWS,bundle["person_updates"],bundle["research_attempts"],strict=True):
        a.update(query_text=f'"{ROWS[r][0]}": printed p. 446 row {r}; field, name and documentary review as applicable.',
                 query_variant_type="box742_documentary_review",rejection_reasons=ROWS[r][6],
                 candidate_sources_rejected=int(r in (15,18,19,20,21,23,25,29,31,34,38,39,40,41,42,43,45)))
        u["archival_review_priority"],=db.execute("SELECT archival_review_priority FROM person_entities WHERE person_id=?",(u["person_id"],)).fetchone()
        if r in (20,22,36):
            a["sources_reviewed"]-=1
    for label,key in (("williams","williams-spies-congo-b911"),("sidney-dir","digitalnc-steifel-1937-b911"),
                      ("jonas-vets","rinat-veterans-jonas-b911"),("estelle","congress-steinacker-b912")):
        # These passages were previously reviewed; this pass did not re-fetch their full original text.
        next(s for s in bundle["sources"] if s["key"]==P+label)["access_date"]=prior_item(old,"sources",key)["access_date"]
    bundle["research_attempts"][0]["sources_reviewed"]-=1
    revise(bundle,old)
    EvidenceBundle.model_validate(bundle)
    verify(db,archive)
    return bundle


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    for field,kind in (("database",Path),("army-zip",Path),("started",str),("completed",str),("output",Path)):
        parser.add_argument("--"+field,type=kind,required=field!="output",default=OUT if field=="output" else None)
    args=parser.parse_args()
    with closing(sqlite3.connect(args.database.resolve().as_uri()+"?mode=ro&immutable=1",uri=True)) as db:
        bundle=build(db,args.army_zip,args.started,args.completed)
    args.output.write_text(json.dumps(bundle,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
