"""Reconcile Box 669's 27 index filings without borrowing namesake careers."""

import argparse
from contextlib import closing
from datetime import datetime
import json
from pathlib import Path
import sqlite3

from oss_research.evidence import EvidenceBundle, _stable_id
from oss_research.sources.army_bulk import ARMY_BULK_SHA256, _tokens, _verified_scan, historical_entry_date
from oss_research.sources.army_name_leads import NameProbe, scan_name_leads_bounded
from scripts.compare_reviewed_army_fields import plan
from scripts.generate_batch1061_bundle import sources as official
from scripts.generate_batch1064_opening_bundle import ROOT, source, organization
from scripts.generate_batch1163_page253_documentary import result
from scripts.generate_batch1166_page256_documentary import assemble
from scripts.generate_batch1270_access_resolutions import index_doc
from scripts.generate_batch1276_box527_recheck import ARCHIVE, C, TEMPORAL, existing_org
from scripts.generate_batch1280_box541_recheck import ARMY_ID
from scripts.generate_batch1388_box652_closeout import A, B, EARLY, ENTRY, OPEN
from scripts.generate_batch1399_box663_closeout import revise

DATE, BOX, PAGE, P = "2026-12-05", 669, 405, "b1405-box669-"
OUT = ROOT / f"research/evidence-box669-closeout_batch-1405_{DATE}.json"
REVIEWER = "Before OSS: Box 669 earlier work, education, naval name variants, and Army intake"
U, F, H, AMB = "unresolved", "confirmed", "high_confidence", "ambiguous"
ID, EMP, D = "needs_identity_review", "verified_employer_found", "D_correlative_or_secondary"
ELLIS = ("The Shield profile gives Ellis Wilson Ryan's complete name, Army commission and recruitment into OSS. "
         "The fraternity memorial describes the same insurance broker and sports-venue organizer, and adds earlier work.")
JUNIOR = ("The obituary gives the distinctive four-part name, matching suffix, Air Forces officer service and an explicit OSS detail. "
          "It dates the UCLA certificate separately, without dating the detail or either wartime specialty.")
LOUIS = ("The protected Army field returns Louie Ruzich, while the index and two historical accounts use Louis. "
         "The shared surname and field plus the separate corroboration of his OSS record support a variant; the underlying jacket has not been compared.")
WINTHROP = ("The Marine bibliography agrees on captain, the index spelling and wartime service with OSS. "
            "The separate official Marine roster puts Winthrop Rutherfurd Jr. in the same grade and posting context. "
            "The unusually specific roster name and suffix match the 1936 rowing report.")

# Name, printed grade, current identity assessment, research status, accepted variants,
# additional citation keys, finding/limits, and the next document to check.
ROWS = {
 1:("William J Rust","PFC",F,TEMPORAL,None,("code177",),"The unique agreeing field records March 1943 Army intake and a residual machine-shop category; two other literal names do not match the field.","Obtain the shop or employer name and dated Army and OSS orders."),
 2:("William G Ruthenberg","",U,ID,None,(),"One literal Army lead has no comparable field or dated indicator distinguishing the ungraded OSS filing.","Get the signed work history and confirm branch or civilian status before using the Army lead."),
 3:("Arthur B Rutherford","1ST LT",U,ID,None,(),"One Army lead lacks a dated commission or independent link to the indexed first lieutenant.","Find the signed commission and earliest unit before attaching a civilian job."),
 4:("John P Rutherford","LT NR",U,ID,None,("paw",),"The Navy Reserve notation is indexed. One Army name lead does not corroborate it; Princeton alumnus John P. Rutherfurd is not independently linked to this Naval Reserve entry.","Find naval appointment or muster and a second identifier before applying an alternate spelling or educational history."),
 5:("Katherine A Rutherford","CAF-4",U,ARCHIVE,None,(),"No literal Army name and no corroborated earlier civilian office. CAF-4 alone is not an earlier job.","Check the signed civilian appointment and dated employment statement."),
 6:("Winthrop Rutherford","CAPT",H,ARCHIVE,["Winthrop Rutherfurd Jr."],("roster","bibliography","pampa","regatta","paw"),WINTHROP,"Find original Marine accession and OSS detail papers; date any prewar employment. The postwar Coast Metals activity does not establish a prewar job."),
 7:("Walter F Rutkowski","1ST LT",U,ID,None,(),"The seven-digit comparison and bounded literal initialized-name probe miss this filing; neither is evidence of absence from Army service.","Obtain his dated commission and a second identity marker before considering earlier roles."),
 8:("Homer T Rutledge","CPL",U,ID,None,(),"The exact printed field and the bounded literal initialized-name probe miss in the Army payload.","Compare the original field, signed name and earlier work statement."),
 9:("John M Rutledge","1ST LT",U,ID,None,(),"Three literal Army candidates lack a matched field or dated commission.","Request the original commissioning paper and a second corroborating identifier."),
 10:("Thomas W Rutter","",U,ID,None,(),"Two literal Army candidates do not establish which, if either, belongs to the ungraded filing.","Seek a signed full name, dated predecessor role, and branch or civilian appointment."),
 11:("David Rutzisky","PVT",F,TEMPORAL,None,("code172",),"The exact agreeing field identifies the February 1942 Army card and a waiting-service occupation, not an employer.","Locate an employer or directory entry and the orders connecting Army and OSS."),
 12:("Florence M Ruysellaere","",U,ARCHIVE,None,(),"The bounded search of the printed name yields no Army candidate. No other source ties the rare spelling to an earlier workplace.","Compare the original signature and document any name variants and employer separately."),
 13:("Louis Ruzich","CPL",H,ARCHIVE,["Louie Ruzich"],("local","awon"),LOUIS,"Check the signed name, draft and intake dates, trade and postings. Do not attribute the card’s occupation while the spelling and intake chronology are under review."),
 14:("Henry F Ruzza","CAPT",U,ARCHIVE,None,(),"No literal initialized-name Army lead or corroborated earlier employer was found.","Confirm branch, complete name and dated captain’s appointment in the original file."),
 15:("Vada T Ryal","CAF-7",U,ARCHIVE,None,(),"The distinct printed name did not yield a corroborated Army or pre-OSS employment source.","Use the original civilian appointment to verify spelling and a dated prior employer."),
 16:("Andrew J Ryan","PFC",F,TEMPORAL,None,("code171",),"The unique agreeing field selects the February 1943 Army card from eight literal candidates; the civilian code denotes a stock clerk.","Find the stockroom employer and exact chronology into OSS."),
 17:("Daniel E Ryan","",U,ID,None,(),"Six nominal Army leads have no anchored field or independent work-history link to the ungraded filing.","Obtain a signed appointment, branch or program and two identity markers."),
 18:("Ellis W Ryan","MAJ",H,EMP,["Ellis Wilson Ryan"],("shield50","shield66"),ELLIS,"Seek dated General Electric and crew records, the Toledo business chronology, and the exact Randolph Field and OSS orders."),
 19:("Frank T Ryan","",U,ID,None,(),"Three literal Army candidates are not independently linked to this ungraded filing.","Retrieve the signed appointment and two independent identifiers before assigning work."),
 20:("Frederick L Ryan","P-6",U,ID,None,(),"A literal Army name lead and the published economist of this name do not establish the identity of the P-6 filer.","Find an OSS appointment or dated institutional record that links the same person to the civilian grade."),
 21:("Ingrid T Ryan","CAF-4",U,ARCHIVE,None,(),"No literal Army name or confirmed earlier employer was found for this civilian filing.","Seek the signed CAF appointment, spelling and dated prior work."),
 22:("James J Ryan","SGT",U,ID,None,(),"The exact field misses. The separate literal-name probe exceeded its review cap and is saturated, not a miss.","Start with the original Army and OSS fields, geography and unit; do not choose a common-name candidate without corroboration."),
 23:("Joseph A Ryan","SGT",F,TEMPORAL,None,("code171",),"The unique agreeing field selects the July 1943 card from 31 literal leads. The civilian category combines stenographers and typists.","Find a named office and dated orders rather than assuming a pre-OSS employer or duty."),
 24:("Joseph M F Ryan Jr.","2D LT",H,TEMPORAL,["Joseph Michael Francis Ryan Jr."],("post",),JUNIOR,"Find the Army Air Forces posting and OSS detail orders. Date Saint Joseph’s attendance before treating it as pre-OSS."),
 25:("Keith W Ryan","1ST LT",U,ID,None,(),"The seven-digit comparison and literal initialized-name probe miss; neither establishes his commission or prior work.","Request the original signed commission, dated unit, and earlier civilian appointment."),
 26:("Mary A Ryan","CAF-4",U,ID,None,(),"The one literal Army candidate lacks an independent bridge to the civilian CAF-4 filer.","Check the civilian application and two corroborating identifiers before attributing a job."),
 27:("Theodore Ryan","",AMB,ID,None,(),"One literal Army name and the adjacent Theodore S. Ryan CAF-2 filing do not distinguish this ungraded, no-initial entry.","Compare both signed jackets. Do not merge Box 669 with Box 670 on the name alone."),
}
CARDS = {
 1:("name_agrees","250343","478",ENTRY,"23","72"),
 11:("name_agrees","030242","227",ENTRY,"20","23"),
 13:("name_conflict","130142","688",ENTRY,"15","61"),
 16:("name_agrees","250243","138",ENTRY,"22","32"),
 23:("name_agrees","070543","137",ENTRY,"23","48"),
}
LITERALS = {1:3,2:1,3:1,4:1,9:3,10:2,11:1,16:8,17:6,19:3,20:1,23:31,26:1,27:1}
EARLIER = {
 1:("code177","Skilled machine-shop or related work, not elsewhere classified",OPEN),
 11:("code172","Waiter or waitress, except in a private household",EARLY),
 16:("code171","Stock clerk category",OPEN),
 23:("code171","Stenographer or typist category",OPEN),
}


def verify(db, archive):
    printed = db.execute("""SELECT source_row_number,display_name,coalesce(rank_raw,''),coalesce(notes_raw,''),archive_location
        FROM source_records WHERE source_page=? AND box_number=? ORDER BY 1""",(PAGE,BOX)).fetchall()
    assert printed == [(r,*v[:2],"","230/86/39/07") for r,v in ROWS.items()]
    assert db.execute("SELECT display_name,box_number FROM source_records WHERE source_page=? AND source_row_number=28",
                      (PAGE,)).fetchone() == ("Theodore S Ryan",670)
    indexed, reviews = plan(db,PAGE,PAGE,True)
    selected = {k:v for k,v in reviews.items() if v["row"] in ROWS}
    assert {v["row"] for v in selected.values()} == set(CARDS)|{7,8,22,25}
    assert {v["row"] for v in selected.values() if v["comparison_basis"]!="exact_eight_digit"} == {7,25}
    assert not any(v["shared_identifier"] for v in selected.values())
    observed = {}
    for card in _verified_scan(archive,indexed,ARMY_BULK_SHA256)[0]:
        if selected_row := selected.get((card.source_record_id,card.person_id)):
            row = selected_row["row"]
            assert row not in observed
            observed[row] = (card.alignment,card.entry_date_code,card.occupation_code,
                             card.card_layout,card.birth_year_code,card.nativity_code)
            if row == 13:
                assert tuple(_tokens(card.army_name)) == ("RUZICH","LOUIE")
    assert observed == CARDS
    probes = {r:NameProbe(tuple(_tokens(" ".join(filter(None,(last,first,mi,suffix))))),field or "",True)
              for r,last,first,mi,suffix,field in db.execute("""SELECT source_row_number,last_name,first_name,middle_name_or_initial,
                  suffix,serial_number_normalized FROM source_records WHERE source_page=? AND box_number=? ORDER BY 1""",(PAGE,BOX))}
    results = {int(k):v for group in (range(1,25),range(25,28)) for k,v in
               scan_name_leads_bounded(archive,{str(k):probes[k] for k in group}).items()}
    assert {k:len(v.leads) for k,v in results.items() if v.leads} == LITERALS
    assert {k for k,v in results.items() if v.saturated} == {22}


def documents():
    idx,army,tech,code = official()
    records = [dict(index_doc(idx,P,PAGE,1,BOX),locator="Printed p. 405, rows 1–27; Box 669"),
               dict(army,key=P+"army",locator="Exact and comparison-only fields and bounded name probes; fields withheld"),
               dict(tech,key=P+"tech",locator="PDF images 45–46; entry and occupation fields")]
    for page,label in ((171,"stenographers, typists and stock clerks"),(172,"waiters and waitresses"),(177,"machine-shop categories")):
        records.append(dict(code,key=P+f"code{page}",stable_url=code["stable_url"]+f"#page={page}",locator=f"PDF image {page}; {label}"))
    for key,url,title,creator,publisher,date,locator,quality in (
      ("shield50","https://www.phikappapsi.com/wp-content/uploads/2019/06/1949-50_vol70_no1-4.pdf#page=92",
       "Ellis Ryan, Sports Fan, Soldier, Is Head of Cleveland Indians",None,"The Shield of Phi Kappa Psi","1950-01",
       "Volume 70, pp. 86–87; PDF images 92–93; schooling, insurance, arenas and June 1942 commission",C),
      ("shield66","https://phikappapsiarchive.com/wp-content/uploads/2012/03/1966-67_vol87_no1-4.pdf#page=68",
       "Ellis Wilson Ryan memorial",None,"The Shield of Phi Kappa Psi","1966",
       "Volume 87, PDF image 68; memorial notes earlier General Electric and lake-freighter work",D),
      ("post","https://www.washingtonpost.com/archive/local/2002/08/02/joseph-ryan-jr/81751ceb-ca23-4a29-97aa-d7e305446e2d/",
       "Joseph Ryan Jr.",None,"The Washington Post","2002-08-02",
       "Opening paragraphs; full name, Army Air Forces and OSS detail, distinct 1943 UCLA certificate",C),
      ("local","https://jcity.center/wp-content/uploads/2025/10/2511JCAN-BS-final-corrected.pdf#page=7",
       "A Family's Ultimate Sacrifice: The Ruzichs of Johnston City",None,"JCity Arrow News","2025-11",
       "PDF image 7; retrospective draft date and Corps of Engineers to OSS sequence",D),
      ("awon","https://www.west-point.org/family/awon/star/issue59.PDF#page=5",
       "New Memorial Marks Exact Site Uncle Fell","Judy Bezjak","American WWII Orphans Network","2010-12",
       "The Star, issue 59, printed p. 5; validates wartime OSS service, not pre-service occupation; family also supplied testimony for the local article",D),
      ("bibliography","https://www.marines.mil/Portals/1/Publications/An%20Annotated%20Bibliography%20of%20The%20United%20States%20Marine%20Corps%20in%20the%20Second%20World%20War%20%20PCN%2019000411400.pdf?ver=2012-10-11-163158-533#page=34",
       "An Annotated Bibliography of the United States Marine Corps in the Second World War","History and Museums Division",
       "United States Marine Corps","1986","Printed p. 26, entry 186; index spelling and captain's OSS association",B),
      ("pampa","https://newspapers.swco.ttu.edu/server/api/core/bitstreams/48c85bd2-e77e-4921-a3ce-e743190f833f/content#page=10",
       "September 27, 1945 issue: notice naming Marine Captain Winthrop Rutherford",None,"Southwest Collection, Texas Tech University",
       "1945-09-27","PDF image 10; alternate spelling and Marine grade; not evidence of earlier employment",C),
      ("roster","https://www.ibiblio.org/hyperwar/USMC/USMC-OSS/USMC-OSS-Reprise.html",
       "Herringbone Cloak—GI Dagger: Marines of the OSS","Robert E. Mattingly",
       "U.S. Marine Corps History and Museums Division (HyperWar Foundation transcription)","1989",
       "Reprise, printed p. 314, captains; Winthrop Rutherfurd, Jr. and same wartime posting",B),
      ("regatta","https://digital.la84.org/digital/api/collection/p17103coll6/id/5751/download#page=1",
       "American Olympic Committee Report 1936","American Olympic Committee","LA84 Foundation",
       "1936","PDF image 1, double sculls trial at Philadelphia, third-place pair",A),
      ("paw","https://paw.princeton.edu/memorial/hugo-rutherfurd-34","Hugo Rutherfurd ’34",None,"Princeton Alumni Weekly",None,
       "Identifies Winthrop in the class of 1928 and John P. in the class of 1932; no independent Navy link for John",B),
    ):
        records.append(source(P+key,url,title,creator,publisher,date,locator,quality))
    return records


def roles(r):
    if r in EARLIER:
        ref,title,basis = EARLIER[r]
        date = historical_entry_date(CARDS[r][1])
        return [
          result("army","U.S. Army","Army intake; first unit unknown","military_assignment","high",A,
                 "Exact Army intake date; not an OSS assignment date",basis,
                 f"The agreeing name and exact unshared field identify the Army intake dated {date}.",
                 "The record identifies intake, not the first posting or last pre-OSS duty.",("army","tech"),start=date),
          result(None,None,title,"unknown","medium",A,"Civilian category reported at Army intake",basis,
                 f"The Army card records civilian code {CARDS[r][2]}: {title}.",
                 "This category identifies no employer, title within the category, or job dates.",("army",ref)),
        ]
    if r == 6:
        return [result("rowing","Princeton University Rowing Association","Competitive rower","professional_affiliation","medium",A,
            "Reported in 1936 American Olympic Committee report",EARLY,
            "The Olympic Committee report names Winthrop Rutherfurd Jr. on the Princeton association’s double-sculls crew.",
            "The name agrees with the later Marine roster; this is sporting participation, not employment, Olympic team selection or proof of enrollment in 1936.",
            ("regatta",),("roster","paw"),start="1936")]
    if r == 18:
        return [
          result("shaw","Shaw High","Pupil","student","high",C,"Before Ohio State; exact dates unknown",EARLY,
            "The 1950 fraternity profile lists Shaw High among the schools Ryan attended.","Attendance is not employment or proof of graduation.",("shield50",)),
          result("irving","Irving School","Pupil","student","high",C,"Before Ohio State; exact dates unknown",EARLY,
            "The 1950 profile identifies Irving School at Tarrytown in Ryan’s education.","School attendance, not a paid appointment.",("shield50",),
            location=("Tarrytown","New York","United States")),
          result("osu","Ohio State University","Student","student","high",C,"Before entering the insurance business; dates and degree not stated",EARLY,
            "Ryan attended Ohio State before leaving to help with the insurance business.","The source does not claim a degree or an employment relationship.",("shield50",)),
          result("ge","General Electric Co.","Employee; role not given","employment","medium",D,"Reported in his early working years; exact dates unknown",EARLY,
            "The later fraternity memorial identifies General Electric Co. as one of Ryan’s earlier employers.",
            "The memorial gives no position, work site, dates, or exact ordering among the earlier jobs.",("shield66",),field="named"),
          result(None,None,"Lake-freighter deckhand","employment","medium",D,"Reported in his early working years; exact dates unknown",EARLY,
            "The fraternity memorial describes Ryan working as a deckhand aboard a lake freighter.",
            "No vessel, shipping line, dates or home port are named.",("shield66",),field="unnamed"),
        ]
    if r == 24:
        return [result("ucla","University of California at Los Angeles","Physics and meteorology certificate","student","medium",C,
            "Certificate dated to 1943; sequence relative to OSS detail unknown",OPEN,
            "The obituary dates Ryan’s physics and meteorology certificate at UCLA to 1943.",
            "The record does not show whether the certificate preceded the detail or was part of military training; it is not evidence of employment.",
            ("post",),start="1943",location=("Los Angeles","California","United States"))]
    return []


def identity_claim(key, pid, match, refs, grade, status):
    return dict(key=key,person_id=pid,claim_type="identity",claim_text=match,evidence_paraphrase=match,
                identity_match_assessment=match,match_notes=match,
                temporal_assessment="Does not establish the date of transfer into OSS or any unverified employment.",
                source_quality=B,claim_confidence=grade,publication_status=status,
                sources=[dict(source_key=P+ref) for ref in ("index",*refs)])


def build(db, archive, started, completed):
    assert datetime.fromisoformat(started) <= datetime.fromisoformat(completed)
    verify(db,archive)
    original = {
      "ellarmy":("ellis-ryan-army-air-corps-b830","ellis-ryan-army-air-corps-claim-b830"),
      "toledo":("ellis-ryan-toledo-ice-house-b830","ellis-ryan-toledo-ice-house-claim-b830"),
      "insurance":("ellis-ryan-wf-ryan-b830","ellis-ryan-wf-ryan-claim-b830"),
      "arena":("ellis-ryan-cleveland-arena-b830","ellis-ryan-cleveland-arena-claim-b830"),
      "engineers":("louis-ruzich-corps-engineers-b830","louis-ruzich-corps-engineers-claim-b830"),
      "aaf":("joseph-mf-ryan-army-air-forces-b831","joseph-mf-ryan-immediate-b831"),
    }
    known = {"army":ARMY_ID,"osu":"de52c90c-62bc-532e-a99e-a7d9ca019c09","ucla":"bc75e59c-1f1e-5523-a553-f33cc0e88e44"}
    for k,(key,_) in original.items():
        known[k], = db.execute("SELECT organization_id FROM affiliations WHERE affiliation_id=?",(_stable_id("affiliation",key),)).fetchone()
    orgs = [existing_org(db,P+k,v) for k,v in known.items()]
    orgs.extend([
      organization(P+"shaw","Shaw High School","school",city="East Cleveland",state_or_region="Ohio"),
      dict(organization(P+"irving","Irving School (Tarrytown)","school",city="Tarrytown",state_or_region="New York"),historical_name="Irving School"),
      dict(organization(P+"ge","General Electric Company","manufacturer","business_and_industry",
                        normalization_notes="Historical company as named in the memorial; location, division and modern successor are not assigned."),
           historical_name="General Electric Co."),
      organization(P+"rowing","Princeton University Rowing Association","sporting association","arts_and_culture",
                   normalization_notes="Association named in the Olympic committee report. The project does not equate it to an academic appointment."),
    ])
    cases = {r:(name,BOX,EMP if r==18 else ID if r==27 else ARCHIVE,5 if r==18 else 3 if r>=24 else 4,
                identity,status,variants,match,f"Box {BOX}: {follow}",("army",*refs),roles(r))
             for r,(name,_,identity,status,variants,refs,match,follow) in ROWS.items()}
    bundle = assemble(db,started,completed,documents(),orgs,cases,prefix=P,reviewer=REVIEWER,page=PAGE,access_date=DATE)
    ids = {}
    for a in bundle["research_attempts"]:
        r = int(a["key"].rsplit("-",1)[1])
        ids[r] = a["person_id"]
        a.update(query_variant_type="box669_documentary_review",
                 query_text=f"{ROWS[r][0]}: Box 669 exact or comparison-only Army field and bounded literal-name check; " + "; ".join(ROWS[r][5]),
                 candidate_sources_rejected=int(r in {1,2,3,4,6,9,10,17,19,20,23,26,27}),rejection_reasons=ROWS[r][6])
    for r,key,refs in (
      (6,"identity-winthrop-rutherford-b830",("roster","bibliography","pampa","regatta")),
      (13,"identity-louis-ruzich-b830",("army","local","awon")),
    ):
        bundle["claims"].append(identity_claim(key,ids[r],ROWS[r][6],refs,"high","published"))
    bundle["claims"].append(identity_claim(P+"louis-field-discrepancy",ids[13],
        "The name is Louis in the OSS index and Louie on the matching Army field. The local account's draft date and the Army intake date describe different milestones; neither proves when the Corps assignment began.",
        ("army","local"),"conflicting","conflicting"))
    for r in (4,20,27):
        bundle["claims"].append(identity_claim(P+f"unaccepted-lead-{r}",ids[r],ROWS[r][6],
            ("army",*ROWS[r][5]),"low","withheld_low_confidence"))
    revise(db,bundle,*original["ellarmy"],"ellarmy",ELLIS,
        "The 1950 profile places Ryan at Randolph Field after his June 1942 Army Air Corps commission and before selection for OSS.",
        "The profile puts selection roughly a year and a half after commissioning. It does not state an exact detail date.",
        ("shield50",),prefix=P,date_precision="Commission: June 1942; Randolph Field and OSS selection dates not stated")
    revise(db,bundle,*original["toledo"],"toledo",ELLIS,
        "The profile names the Toledo Ice House as Ryan’s new civilian enterprise before he accepted a June 1942 Army commission.",
        "This is the last documented civilian venture before service. The source does not date the transfer or end of his business interest.",
        ("shield50",),prefix=P,end_date=None,date_precision="New venture by the June 1942 commission; no departure or ownership end date")
    revise(db,bundle,*original["insurance"],"insurance",ELLIS,
        "Ryan entered his family’s W. F. Ryan Co. insurance business after attending Ohio State.",
        "The account supplies the sequence, not the dates or an executive title for his early employment.",
        ("shield50",),("shield66",),prefix=P,date_precision="After Ohio State attendance; exact dates and early title not stated")
    revise(db,bundle,*original["arena"],"arena",ELLIS,
        "The 1950 profile records Ryan's part in building the Cleveland Arena and becoming a director in 1937.",
        "The directorship is documented; salary and leaving date are not.",
        ("shield50",),prefix=P)
    revise(db,bundle,*original["engineers"],"engineers",LOUIS,
        "A local history places Louis Ruzich in the Army Corps of Engineers after his reported draft and before his later OSS work.",
        "The local article dates the draft, not the Corps assignment. The Army intake is a separate record, and the family accounts do not establish a named earlier employer.",
        ("local",),("army","awon"),prefix=P,start_date=None,state_or_region=None,date_precision="Reported after draft and before OSS; posting dates unknown")
    revise(db,bundle,*original["aaf"],"aaf",JUNIOR,
        "The obituary reports a wartime detail from the Army Air Forces to OSS, and elsewhere names two wartime specialties.",
        "It does not date the detail or identify his last specialty before it. The separate 1943 date refers to the UCLA certificate.",
        ("post",),prefix=P,start_date=None,role_title="Army Air Forces officer; specific pre-detail duty unknown",occupation=None,
        date_precision="World War II; Army Air Forces posting and OSS detail dates not stated")
    for update in bundle["person_updates"]:
        if update["person_id"]==ids[6]:
            update.update(personnel_category="commissioned_marine_corps_officer",commissioned_officer=True)
        if update["person_id"] in {ids[13],ids[27]}:
            update["archival_review_priority"]="high"
    return bundle


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--database",required=True,type=Path)
    parser.add_argument("--army-zip",required=True,type=Path)
    parser.add_argument("--started",required=True)
    parser.add_argument("--completed",required=True)
    args = parser.parse_args()
    with closing(sqlite3.connect(args.database.resolve().as_uri()+"?mode=ro&immutable=1",uri=True)) as db:
        bundle = build(db,args.army_zip,args.started,args.completed)
    EvidenceBundle.model_validate(bundle)
    OUT.write_text(json.dumps(bundle,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
