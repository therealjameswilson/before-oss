"""Rebuild Box 678's cited work, institutional and Army history."""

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
from scripts.generate_batch1064_opening_bundle import B, ROOT, source
from scripts.generate_batch1163_page253_documentary import result
from scripts.generate_batch1166_page256_documentary import assemble
from scripts.generate_batch1270_access_resolutions import index_doc
from scripts.generate_batch1276_box527_recheck import ARCHIVE, C, TEMPORAL, existing_org
from scripts.generate_batch1280_box541_recheck import ARMY_ID
from scripts.generate_batch1388_box652_closeout import A, EARLY, ENTRY, OPEN

DATE, BOX, PAGE, P = "2026-12-05", 678, 409, "b1414-box678-"
OUT = ROOT / f"research/evidence-box678-closeout_batch-1414_{DATE}.json"
REVIEWER = "Before OSS: Box 678 Army fields, AHEPA issues, academic rosters and officer-candidate class"
H,U,X,AMB,PR = "high_confidence","unresolved","conflicting","ambiguous","probable"
ID,CONFLICT,OCC,PRE = ("needs_identity_review","conflicting_sources",
                      "occupation_only_found","documented_prewar_employer_found")
EARL_GROUP = "page409-earl-satagofiel-saterfield"
EARL_NOTE = ("The two T-5 filings already form a possible-duplicate group. Neither the exact Saterfield field "
             "nor the literal Satagofiel or Saterfield name produces a match. A doubled-t surname candidate differs "
             "in six field positions. Neither record inherits the other's spelling or occupation.")
SAROS = ("The unshared Army field and exact name select one of two literal cards. The accepted card has the legal "
         "profession code; contemporary and retrospective AHEPA records agree on the uncommon name, New Jersey "
         "association, wartime service, and return to law.")
SARTIANO = ("The infantry OCS roster names Joseph F. Sartiano in class 257-43; the obituary names Joseph Frank "
            "Sartiano, Fort Benning, his commission and subsequent OSS recruitment. The only initialized Army "
            "enlistment lead has consistent birth year, state, and music category, but an enlisted field cannot "
            "be equated with his officer accession field.")
SARVIS = ("The dated federal correspondence is signed Byron C. Sarvis. The KU degree list names Byron Charles "
          "Sarvis and his psychology degrees; its separate faculty timeline uses Byron Sarvis in some years but "
          "also prints Bryon and the initial E. The faculty match is qualified rather than silently normalized.")
SARVIS_TIME = ("KU's faculty history lists Byron Sarvis in 1938–39 and 1943–44. Rosters can include faculty on leave, "
               "and the leave notations and initials do not establish annual duties, exact departure or the last civilian employer.")
SAUL = ("The alumni register names Francis W. Saul of the USMA Class of 1943 and the Army burial record names "
        "a captain. The indexed first lieutenant is a plausible match, but original personal or commissioning "
        "orders do not yet connect the two.")

ROWS = {
 20:("Peter R Sarni","S SGT",ARCHIVE,H,TEMPORAL,("code175",),None,
     "The unshared field and initialized name date Army intake to August 1942. The motor-vehicle repair category does not name a garage or oil company.",
     "Identify the shop or employer and find orders for the first posting and OSS appointment."),
 21:("Barbara Saro","CAF-3",ARCHIVE,U,ARCHIVE,(),None,
     "The civilian filing has no comparable Army field. A literal-name probe misses; unrelated place and surname matches do not identify her.",
     "Obtain the signed civilian appointment and dated work history."),
 22:("Nicholas Saros","PFC",OCC,H,OCC,("code171","ahepa37","ahepa42","ahepa46"),None,SAROS,
     "Find the law firm or other employing organization, exact end of law work, and the dated OSS accession. Do not classify AHEPA as the law employer."),
 23:("Harry Sarris","PVT",ARCHIVE,U,ARCHIVE,(),None,
     "The exact protected field and bounded literal probe both miss. No separately dated occupation or assignment is attributable.",
     "Compare the signed name and field; retain distinct Sarris and Saros candidates."),
 24:("Joseph F Sartiano","CAPT",PRE,H,PRE,("ocs","obit","local-obit","code171","nativity"),["Joseph Frank Sartiano"],SARTIANO,
     "Seek the enlistment-to-commission cross-reference, exact OCS and OSS dates, and a contemporary name or directory for the music school."),
 25:("Francis J Sartorio","T-5",ARCHIVE,H,TEMPORAL,("code174",),None,
     "The exact unshared field and name date Army intake to December 1942. The code records welding or flame cutting, not a named shop.",
     "Find employer and first posting; do not infer an industry from the trade."),
 26:("Dwight G Sartwell","SGT",ARCHIVE,H,TEMPORAL,("code172",),None,
     "The exact field and initialized name agree. The card groups police and detective work in public service without identifying the agency, city, rank or duties.",
     "Locate a dated government personnel roster and Army posting; do not name a department without evidence."),
 27:("Charles L Sarver","PFC",ARCHIVE,H,TEMPORAL,("code171",),None,
     "The exact field and initialized name date Army intake to April 1942. The athletics category covers several occupations and does not identify a particular sport or employer.",
     "Seek an earlier team, school or sports association, and orders dating any transition through COI or OSS."),
 28:("Byron C Sarvis","CAPT",PRE,H,TEMPORAL,("ku","degree","federal"),["Byron Charles Sarvis"],SARVIS,
     "Locate original KU appointment and leave orders and a wartime military record. Do not date a transfer from a 1946 personnel letter."),
 29:("Joseph J Sascavitz","PFC",ID,X,CONFLICT,(),None,
     "The exact field belongs to a materially different name. One of two literal cards differs by one digit and has the same occupational category, but the records are several days apart and no signed source bridges them.",
     "Inspect the jacket and compare original signatures and assignment history; withhold both candidate occupations."),
 30:("Michael F Sasko","S SGT",ARCHIVE,H,TEMPORAL,("code304",),None,
     "The complete field and literal name agree on a March 1943 Army intake. The student category names no institution; a later court opinion does not establish earlier work or study.",
     "Find a dated student register or signed career history and the initial OSS appointment."),
 31:("Samuel K Saslaw","",ID,AMB,ID,("saslaw",),None,
     "No comparable field or literal Army lead. A later obituary identifies an initialized court reporter, but supplies no WWII employer bridge to the unnumbered index entry.",
     "Obtain the signed identity and date before assigning the reporter or physician records retained as leads."),
 32:("Frankie W Sass","PFC",ARCHIVE,H,ARCHIVE,("code175",),None,
     "The exact name and field date Army intake to November 1941. The residual automobile-manufacturing category supplies no business, plant or trade.",
     "Find a dated employer or union record and first active posting; do not assign an automaker from the industry code."),
 33:("Agnes L Sassoer","CAF-2",ARCHIVE,U,ARCHIVE,(),None,
     "No comparable Army field or literal match. Neither an exact initialized name nor a surname spelling variant yielded a linked workplace.",
     "Find the signed appointment, verify the printed surname against the jacket, and identify earlier work."),
 34:("Earl Satagofiel","T-5",ID,AMB,ID,("pair-index",),None,EARL_NOTE,
     "Compare both signed personnel jackets and contemporaneous military records; neither filing is merged or attributed."),
 35:("James H Satcher","SP X 3C",ARCHIVE,U,ARCHIVE,(),None,
     "The shorter comparison field and bounded literal Army name probe both miss; the specialist grade is not itself an assignment or employer.",
     "Use the original personnel file and appropriate branch records to identify the appointment and prior work."),
 36:("Earl Saterfield","T-5",ID,AMB,ID,("pair-index",),None,EARL_NOTE,
     "Compare both signed personnel jackets. Keep the doubled-t candidate private pending a field or direct service bridge."),
 37:("Eve Satner","CAF-5",ARCHIVE,U,ARCHIVE,(),None,
     "The unnumbered civilian entry and its printed grade do not establish an identity relationship with the neighboring Satner.",
     "Check Eve's original signed appointment and work history independently."),
 38:("Tom Satner","CAPT",ARCHIVE,U,ARCHIVE,(),None,
     "No padded-field or initialized name match was found in the Army bulk file. Nothing links the adjacent civilian filing's work to this officer.",
     "Find the original commission and a dated military or scholarly record attributable to this person."),
 39:("Robert Y P Sato","P-2",ARCHIVE,U,ARCHIVE,("densho",),None,
     "Public archival results contain several people named Robert Sato but do not reproduce the literal Y P initials with an independent OSS marker.",
     "Compare signed name forms and grades. Do not infer nationality, interpreting work, or employment from the name."),
 40:("Takashi T Sato","P-1",ARCHIVE,U,ARCHIVE,(),None,
     "No full initialized Army match and no independent institutional record bridges this P-1 filing to a namesake or earlier job.",
     "Confirm name form and work history in the signed appointment; do not infer shared affiliation from the adjacent Sato filing."),
 41:("Elizabeth W Sauer","P-1",ARCHIVE,U,ARCHIVE,(),None,
     "The unnumbered P-1 filing has no independently tied workplace or literal Army record.",
     "Locate a signed appointment and a personally attributable contemporary directory or personnel record."),
 42:("Francis W Saul","1ST LT",ARCHIVE,PR,ID,("westpoint","saul-burial"),None,SAUL,
     "Find original USMA or Army orders tying the indexed officer to the class and a posting; graduation year alone does not date OSS."),
 43:("Edith J Saull","CAF-4",ARCHIVE,U,ARCHIVE,(),None,
     "No literal initialized Army lead or dated workplace was confirmed. The different surname and civilian grade do not bridge to Francis Saul.",
     "Request the signed CAF-4 appointment and look for a dated earlier civilian role."),
 44:("Bruce E Saunders","2ND LT",ARCHIVE,U,ID,(),None,
     "The padded field misses. Two exact initialized Army leads have divergent dates; one is postwar and the wartime candidate lacks an independent commission link.",
     "Find the signed commissioning file and an independent dated assignment before attributing either card's work."),
}
CARDS = {
 20:("name_agrees","080842","781"),22:("name_agrees","110543","022"),
 25:("name_agrees","311242","685"),26:("name_agrees","071242","266"),
 27:("name_agrees","280442","057"),29:("name_conflict","120543","221"),
 30:("name_agrees","310343","992"),32:("name_agrees","121141","702"),
}
EXACT_MISSES, SHORT_MISSES = {23,36}, {24,35,38,44}
LITERALS = {20:1,22:2,24:1,25:1,26:1,27:1,29:2,30:1,32:1,44:2}
OCCUPATIONS = {
 20:(175,"Motor-vehicle mechanics and repair workers category"),
 22:(171,"Lawyers and judges category"),
 25:(174,"Welders and flame cutters category"),
 26:(172,"Police officers and detectives in public service category"),
 27:(171,"Athletes, sports instructors and sports officials category"),
 30:(304,"Student category on the Army card"),
 32:(175,"Automobile-manufacturing occupations, not elsewhere classified"),
}


def verify(db, archive):
    actual = db.execute("""SELECT source_row_number,display_name,coalesce(rank_raw,''),
        coalesce(notes_raw,''),archive_location FROM source_records WHERE source_page=? AND box_number=? ORDER BY 1""",
        (PAGE,BOX)).fetchall()
    assert actual == [(r,*v[:2],"","230/86/40/01") for r,v in ROWS.items()]
    ids,review = plan(db,PAGE,PAGE,True)
    chosen = {k:v["row"] for k,v in review.items() if v["row"] in ROWS}
    assert set(chosen.values()) == set(CARDS) | EXACT_MISSES | SHORT_MISSES
    assert all(not review[k]["shared_identifier"] and
        review[k]["comparison_basis"] == ("seven_digit_zero_padded_lead" if r in SHORT_MISSES else "exact_eight_digit")
        for k,r in chosen.items())
    results = {}
    for card in _verified_scan(archive,ids,ARMY_BULK_SHA256)[0]:
        if r := chosen.get((card.source_record_id,card.person_id)):
            assert r not in results and card.card_layout == ENTRY
            results[r]=(card.alignment,card.entry_date_code,card.occupation_code)
    assert results == CARDS
    rows = db.execute("""SELECT source_row_number,last_name,first_name,middle_name_or_initial,suffix,
        coalesce(serial_number_normalized,'') FROM source_records WHERE box_number=? ORDER BY 1""",(BOX,)).fetchall()
    probes = {r:NameProbe(tuple(_tokens(" ".join(filter(None,(last,first,mi,suffix))))),field,True)
              for r,last,first,mi,suffix,field in rows}
    literal = {int(k):v for batch in (rows[:13],rows[13:]) for k,v in
        scan_name_leads_bounded(archive,{str(row[0]):probes[row[0]] for row in batch}).items()}
    assert not any(v.saturated for v in literal.values())
    assert {k:len(v.leads) for k,v in literal.items() if v.leads} == LITERALS
    sartiano, = literal[24].leads
    assert (sartiano.entry_code,sartiano.birth_year_code,sartiano.nativity_code,sartiano.occupation_code) == ("160242","13","32","024")
    assert sorted((x.digit_differences,x.entry_code,x.occupation_code) for x in literal[29].leads) == [(1,"070543","221"),(8,"230940","987")]
    alternate = scan_name_leads_bounded(archive,{"satterfield":NameProbe(("SATTERFIELD","EARL"),probes[36].protected_field),
        "sascavage":NameProbe(("SASCAVAGE","JOSEPH"),probes[29].protected_field,False)})
    assert not alternate["sascavage"].leads and not any(v.saturated for v in alternate.values())
    assert [x.digit_differences for x in alternate["satterfield"].leads] == [6]


def documents(b838,b839):
    idx,army,tech,book = official()
    docs = [dict(index_doc(idx,P,PAGE,20,BOX),locator="Printed p. 409, rows 20–44, Box 678"),
        dict(index_doc(idx,P,PAGE,34,BOX),key=P+"pair-index",locator="Printed p. 409, rows 34 and 36; two separate Earl T-5 filings"),
        dict(army,key=P+"army",locator="Box 678 compared fields and bounded literal name probes; protected fields withheld"),
        dict(tech,key=P+"tech",locator="PDF images 44–46, Army intake dates and civilian occupation field")]
    for pg,key,label in ((157,"nativity","code 70, Pennsylvania"),(171,"code171","law, music, and sport categories"),
        (172,"code172","public-service police and detectives"),(174,"code174","welders and flame cutters"),
        (175,"code175","motor-vehicle repair and residual automobile production"),(304,"code304","9-92 students")):
        docs.append(dict(book,key=P+key,stable_url=book["stable_url"]+f"#page={pg}",locator=f"PDF image {pg}: {label}"))
    additions = (
        ("ahepa37","https://ahepahistory.org/History-of-the-Order-of-AHEPA-1922-1972-George-Leber/part-III-chapter-six-the-years-1934-1939.html",
         "History of the Order of AHEPA, 1922–1972","George Leber","Order of AHEPA","1972",
         "Printed p. 309; August 16–21, 1937 Syracuse convention; Elizabeth, New Jersey delegate",B),
        ("ahepa42","https://ahepahistory.org/AHEPA-Magazines/1942-Ahepa-Magazines-Opt.pdf#page=184",
         "The Ahepan: Our District Lodges","Order of AHEPA","The Ahepan","1942-11/1942-12",
         "Printed p. 27, PDF image 184; Garden State District No. 5; visually verified issue date and lieutenant governor title",B),
        ("ocs","https://nationalinfantrymuseum.org/wp-content/uploads/2018/01/OCS-by-Name.pdf#page=53",
         "OCS by Name","National Infantry Museum","National Infantry Museum","2017-10-31",
         "Printed p. 53; Joseph F. Sartiano, class 257-43; 1996 is the induction year",B),
        ("local-obit","https://reverejournal.com/2017/03/17/obituaries-03-15-2017/","Joseph Sartiano obituary",
         None,"Revere Journal","2017-03-17","Joseph Sartiano section; earlier Johnstown music, Fort Benning and subsequent recruitment; parallel obituary account",C),
        ("saslaw","https://library.byuh.edu/0000017b-415d-dec6-ab7b-7d7d67830000/s-1996#page=26",
         "Honolulu Advertiser and Star-Bulletin obituary compilations",
         None,"Brigham Young University–Hawaii library","1996",
         "PDF image 26; Samuel K. Saslaw; later court work, identity lead only",C),
        ("densho","https://ddr.densho.org/ddr-densho-67-156/",
         "Testimony of Robert Sato",None,"Densho Digital Repository","1981",
         "Item ddr-densho-67-156; different or unbridged Robert Sato lead only",B),
    )
    docs.extend(source(P+key,*args) for key,*args in additions)
    for alias,key,old in (
        ("ahepa46","ahepa-nicholas-saros-b838",b838),("obit","sartiano-obituary-b839",b839),
        ("ku","ku-psychology-faculty-b839",b839),("degree","ku-degree-list-b839",b839),
        ("federal","nara-jfk-sarvis-b839",b839),("westpoint","west-point-register-saul-b839",b839),
        ("saul-burial","west-point-cemetery-saul-b839",b839)):
        item, = (x for x in old["sources"] if x["key"]==key)
        docs.append(dict(item,key=P+alias))
    return docs


def roles(r):
    if r == 24:
        return [result("army","U.S. Army","Candidate Army enlistment record","military_assignment","medium",A,
            "February 16, 1942 on the literal-name lead; not the commission date",EARLY,
            "An Army enlistment lead for Joseph F. Sartiano is consistent with the independent birth year, Pennsylvania birthplace and earlier music occupation.",
            "The lead is not a matched officer field. The 1943 OCS record and OSS recruitment are separate events.",
            ("army","tech","nativity"),("obit","ocs"),start="1942-02-16")]
    if r not in OCCUPATIONS:
        return []
    page,title = OCCUPATIONS[r]
    start = historical_entry_date(CARDS[r][1])
    basis = EARLY if r == 32 else OPEN
    roles_here = [result("army","U.S. Army","Army intake; first posting not dated","military_assignment","high",A,
        "Entry field, not OSS accession",basis,f"The matched intake card dates Army entry to {start}.",
        "This is not a dated military posting or evidence of the immediate OSS handoff.",("army","tech"),start=start)]
    if r == 22:
        roles_here.extend([
            result("ahepa","Order of AHEPA","Syracuse convention delegate from Elizabeth, New Jersey",
                "professional_affiliation","high",B,"Recorded at the August 1937 convention",EARLY,
                "The Order's institutional history lists Nicholas Saros as an Elizabeth, New Jersey delegate at the 1937 Syracuse convention.",
                "An earlier fraternal affiliation, not paid employment and not the last civilian job.",
                ("ahepa37",),("ahepa42","ahepa46"),start="1937-08",end="1937-08",
                location=("Syracuse","New York","United States")),
            result("ahepa","Order of AHEPA, Garden State District No. 5","District lieutenant governor",
                "professional_affiliation","high",B,"Listed in the November–December 1942 issue; tenure not dated",OPEN,
                "The November–December 1942 Ahepan lists Nicholas Saros as lieutenant governor of the New Jersey district.",
                "The roster predates his May 1943 Army intake. It does not establish paid employment, an entire term, or an OSS accession date.",
                ("ahepa42",),("ahepa37","ahepa46","army"),location=(None,"New Jersey","United States")),
        ])
        return roles_here
    notes = "The code does not identify an institution, named employer, exact duties or the date work ended."
    if r==30:
        notes = "Student status alone does not identify a school, degree, field of study or paid job."
    roles_here.append(result(None,None,title,"student" if r==30 else "unknown","medium",A,
        "Civilian category reported at intake",basis,f"The attributable Army card records the category: {title}.",
        notes,("army",f"code{page}")))
    return roles_here


def replace(b, old, aid, cid, ref_names, match, note, *, record, claim=None):
    """Edit stable keys in place rather than accumulating incompatible claims."""
    prior, = (a for a in old["affiliations"] if a["key"]==aid)
    b["affiliations"].append(dict(prior,**record,research_notes=note))
    prior_claim, = (c for c in old["claims"] if c["key"]==cid)
    fields = dict(claim or {})
    b["claims"].append(dict(prior_claim,**fields,identity_match_assessment=match,
        temporal_assessment=note,match_notes=match,sources=[dict(source_key=P+k) for k in ref_names]))


def build(db, archive, started, completed):
    assert datetime.fromisoformat(started)<=datetime.fromisoformat(completed)
    verify(db,archive)
    b838 = json.loads((ROOT/"research/evidence-page409-santulli-sarris-review_batch-838_2026-10-16.json").read_text())
    b839 = json.loads((ROOT/"research/evidence-page409-sartiano-saunders-review_batch-839_2026-10-16.json").read_text())
    docs = documents(b838,b839)
    orgs = [existing_org(db,P+k,oid) for k,oid in (("army",ARMY_ID),("ahepa","d00923c4-e9cb-5c56-97a2-0396effbba81"))]
    for a,label in (("joseph-sartiano-music-b839","music-org"),("byron-sarvis-ku-b839","ku-org"),("francis-saul-usma-b839","usma")):
        prior, = (x for x in b839["affiliations"] if x["key"]==a)
        oid, = db.execute("SELECT organization_id FROM affiliations WHERE person_id=? AND role_title=?",
                          (prior["person_id"],prior["role_title"])).fetchone()
        if oid is not None:
            orgs.append(existing_org(db,P+label,oid))
    cases = {r:(name,BOX,prior,6 if r==44 else 5,identity,status,variants,match,f"Box {BOX}: {todo}",
                ("army",*refs),roles(r))
             for r,(name,_,prior,identity,status,refs,variants,match,todo) in ROWS.items()}
    b = assemble(db,started,completed,docs,orgs,cases,prefix=P,reviewer=REVIEWER,page=PAGE,access_date=DATE)
    people = {}
    for r,u,a in zip(ROWS,b["person_updates"],b["research_attempts"],strict=True):
        people[r] = a["person_id"]
        row = ROWS[r]
        a.update(query_variant_type="box678_documentary_review",query_text=f"{row[0]}: printed row, bounded Army checks, and archival and institutional follow-up; "+", ".join(row[5]),
            candidate_sources_rejected=int(r in {21,23,28,29,31,33,34,35,36,38,39,40,41,42,43,44}),rejection_reasons=row[7])
        if r in {29,34,36}:
            u["archival_review_priority"]="critical"
        if r in {34,36}:
            u["possible_duplicate_group"]=EARL_GROUP
    conflict = ROWS[29][7]
    b["claims"].append(dict(key="identity-joseph-sascavitz-conflict-b839",person_id=people[29],claim_type="identity",
        claim_text=conflict,evidence_paraphrase=conflict,identity_match_assessment=conflict,match_notes=conflict,
        temporal_assessment="Neither intake date is safely attributable to the indexed person.",source_quality=A,
        claim_confidence=X,publication_status=X,sources=[dict(source_key=P+k) for k in ("index","army")]))
    replace(b,b838,"nicholas-saros-law-practice-b838","nicholas-saros-law-practice-b838",("army","code171","ahepa46"),
        SAROS,"The 1946 account reports resumed practice in Newark, and the earlier Army card corroborates the broad legal profession. "
        "No firm, employment relationship, exclusive prior job or exact end date is established.",
        record=dict(organization_key=None,organization_name_as_found=None,relationship_type="unknown",
            last_civilian_pre_service=False,end_date=None,city=None,state_or_region=None,
            date_precision="Earlier occupation reported at May 1943 Army intake; exact law-practice dates unknown",pre_oss_temporal_basis=OPEN),
        claim=dict(claim_type="occupation",claim_text="Civilian legal work is supported, but no employer is identified.",
            evidence_paraphrase="The Army card records the legal profession group; the 1946 AHEPA profile reports returning to law practice in Newark."))
    replace(b,b839,"joseph-sartiano-army-b839","immediate-joseph-sartiano-army-b839",("ocs","obit"),
        SARTIANO,"The obituary explicitly puts recruiting after OCS and commissioning. The roster lists class 257-43; it gives no individual graduation or OSS accession day.",
        record=dict(organization_key=P+"army",role_title="Fort Benning officer candidate and second lieutenant",
            date_precision="OCS class 257-43; exact graduation and OSS accession dates unknown"),
        claim=dict(claim_text="Sartiano served in the U.S. Army before OSS recruitment, including Fort Benning OCS class 257-43 and commissioning.",
            evidence_paraphrase="The OCS roster gives class 257-43, and the obituary says OSS recruited him after OCS and commissioning."))
    replace(b,b839,"joseph-sartiano-music-b839","last-civilian-joseph-sartiano-b839",("obit",),
        SARTIANO,"The obituary documents earlier teaching and leading the band before Army service. It does not date the end of the work, give the school's name, or prove it was the last civilian position.",
        record=dict(organization_key=P+"music-org" if any(o["key"]==P+"music-org" for o in orgs) else None,
            end_date=None,date_precision="Earlier work before his Army service; exact dates unknown",last_civilian_pre_service=False,pre_oss_temporal_basis=EARLY),
        claim=dict(claim_type="other_pre_oss_affiliation"))
    music_claim, = (c for c in b839["claims"] if c["key"]=="occupation-joseph-sartiano-b839")
    b["claims"].append(dict(music_claim,temporal_assessment="Both activities preceded Army service; their exact dates are not established.",
                           sources=[dict(source_key=P+"obit")]))
    replace(b,b839,"byron-sarvis-ku-b839","last-civilian-byron-sarvis-b839",("ku","degree","federal"),
        SARVIS,SARVIS_TIME,
        record=dict(organization_key=P+"ku-org",start_date=None,end_date=None,last_civilian_pre_service=False,
            date_precision="1938–39 assistant professorship listed; later appointments and leave dates uncertain",pre_oss_temporal_basis=EARLY),
        claim=dict(claim_type="other_pre_oss_affiliation",
            claim_text="University of Kansas records support earlier work as an assistant professor of psychology; the identity and wartime timing remain qualified.",
            evidence_paraphrase="The departmental timeline names Byron Sarvis on some rosters with no initial and gives Bryon or E elsewhere. The degree list prints Byron Charles Sarvis."))
    replace(b,b839,"francis-saul-usma-b839","student-francis-saul-b839",("westpoint","saul-burial"),
        SAUL,"The alumni register supports a possible class identity, not his original commission, class completion date or the sequence relative to OSS.",
        record=dict(organization_key=P+"usma",end_date=None,pre_oss_temporal_basis=OPEN,
            date_precision="Class of 1943 attribution in the alumni register; earlier and later dates not established"))
    return b


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    for k,t in (("database",Path),("army-zip",Path),("started",str),("completed",str)):
        p.add_argument(f"--{k}",type=t,required=True)
    args=p.parse_args()
    with closing(sqlite3.connect(args.database.resolve().as_uri()+"?mode=ro&immutable=1",uri=True)) as db:
        bundle=build(db,args.army_zip,args.started,args.completed)
    EvidenceBundle.model_validate(bundle)
    OUT.write_text(json.dumps(bundle,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
