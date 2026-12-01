"""Save individual reviews for the remaining printed page 126 originals."""
import argparse
from contextlib import closing
from datetime import datetime
import json
from pathlib import Path
import sqlite3

from oss_research.evidence import EvidenceBundle
from oss_research.sources.army_bulk import ARMY_BULK_RECORDS, ARMY_BULK_SHA256
from scripts.generate_batch1061_bundle import sources as official
from scripts.generate_batch1064_opening_bundle import B, ROOT, source
from scripts.generate_batch1138_page228_army import C
from scripts.generate_batch1160_page250_documentary import supplied_organization
from scripts.generate_batch1163_page253_documentary import result
from scripts.generate_batch1166_page256_documentary import assemble
from scripts.list_source_inspection_gaps import select_gaps

P = "b1220-p126-closeout-"
DATE = "2026-12-01"
OUT = ROOT / "research/evidence-page126-closeout_batch-1220_2026-12-01.json"
I, R, T = "needs_identity_review", "requires_archival_review", "needs_temporal_review"
PRESS = {8,18,20,33,40,42}
# Literal Army counts: total / agrees / no middle token; None = given name is an initial.
CENSUS = {
    1:(0,0,0),2:None,6:(1,0,0),7:(0,0,0),8:(62,3,1),9:(0,0,0),10:(7,1,2),12:(2,0,0),
    13:(1,1,0),14:(0,0,0),15:(1,1,0),16:(2,0,0),18:None,20:(39,0,0),21:(0,0,0),25:(8,0,0),
    26:(0,0,0),27:(0,0,0),28:(0,0,0),29:(3,1,1),30:(3,2,0),33:(28,0,0),35:(0,0,0),36:(0,0,0),
    37:(1,1,0),38:(0,0,0),40:(54,5,1),42:None,44:(0,0,0),
}
# Printed name / review disposition / sources and comparisons / rejected inference / follow-up.
HOLDS = {
    1: ("Gilbert M Duby",R,"Army name census and contemporary Teaneck newspaper scrapbook",
        "No literal Army name. The newspaper’s wartime Duby item refers to another named individual, not the printed Gilbert M.; it does not independently verify his earlier work or Army service.",
        "Confirm the full signed M., place and first appointment, then find dated work by that name."),
    2: ("G Ducasso",I,"original French S/Lt notation and the French official prisoner list",
        "The filing prints no complete given name. The French 1941 list has Joseph Ducasso, whose name and lieutenant entry do not corroborate the printed G. or establish the same person. The literal Army census excludes initial-only given names.",
        "Obtain the signed given name and earliest French commission or posting. Compare French service registers once the full given name is known."),
    6: ("Frank Dudiak",I,"literal Army comparison and name-variant wartime discovery",
        "One literal candidate lacks independent corroborating locality or branch. Similar Dudak and Dudiak spellings are leads, not corrections or evidence that an earlier job belongs to this filing.",
        "Verify signed full name, spelling and a separately dated locality and posting."),
    7: ("Fiedler S Dudley",R,"literal Army census and Fiedler/Dudley wartime searches",
        "No literal Army name. Press and roster results pairing Fiedler and Dudley as unrelated surnames do not establish a person with the indexed given name, S., or prior employer.",
        "Confirm the original field type and signed full name; match a dated workplace or service entry independently."),
    8: ("John J Dudley",I,"Army name and nonshared exact comparison, Cpl notation and saved newspaper discovery",
        "Three of 62 Army names give J. and one lacks a middle token. The exact field has no pinned hit. The newspaper leads remain unverified; occupational and service information from other Dudleys is not attributed.",
        "Corroborate full signed J., branch, unit and locality before testing the given dates or an earlier job."),
    9: ("Rosa M Dudley",R,"literal Army name census and initialized civilian and wartime discovery",
        "No literal Army name. Uninitialized or differently initialized Rosa Dudley references do not establish the printed filing’s identity, date or job.",
        "Check signed full M., first appointment and a separate period workplace or enrollment record."),
    10: ("Vernon E Dudley",I,"initialized Army names, civilian and wartime discovery",
         "One of seven literal Army names gives E. and two have no middle token. An exact initialized name without a second service or locality correspondence is insufficient.",
         "Compare signed full E., dated posting and a civilian directory from an independently corroborated locality."),
    12: ("Anthony Dudzinski",I,"Army comparisons, 1931 Rochester directory and variant names",
         "Two Army records give the blank-middle literal name. The Rochester directory marks one namesake as deceased before OSS, so that entry cannot be accepted. Alternate spellings and differently initialized veterans are not merged.",
         "Verify signed full name, branch and an independent locality and date before assigning any civilian work."),
    13: ("Charlotte R Due",I,"captain-grade original, initialized Army census and Army appointment discovery",
         "The single Army name agrees on R. The index records captain but does not independently establish this candidate’s branch or a link to the printed protected field. Similar-name personnel are not proof of a particular occupation or corps.",
         "Check signed full R., field type, date and branch of commission, and a separately documented earlier workplace."),
    14: ("Donald F Duenseing",R,"literal Army census and distinct surname and punctuation discovery",
         "No literal Army name. Similar letter sequences do not establish a documented spelling correction, military appointment, named employer, or date.",
         "Check the signed full F. and surname against the original handwritten forms, branch and dated place of work."),
    15: ("Kenneth E Duerr",I,"initialized Army census and later carrier roster",
         "The one Army name agrees on E. A roster also gives Kenneth E. Duerr, but its 1959 date cannot show an earlier assignment; separate initial-less Duerr leads are not the same match.",
         "Confirm signed full E., first service and corroborating locality; locate dated prewar work or schooling."),
    16: ("John Dufala",I,"Army literal and comparison-only padding; 1939–40 and 1941 Akron directories",
         "Two Army names lack a separate connection to this filing; the padded field has no hit. Akron reverse directories show a John Dufala but do not record his work or link him to this filing’s service.",
         "Confirm the field type, signed name and locality in the dossier. Compare the alphabetical directories and a separately dated service record; do not infer a job from a neighboring business."),
    18: ("J A Duff",I,"initials-only original and saved Waterbury and Brownsville newspaper leads",
         "The literal Army census deliberately excludes initial-only given names. The unverified newspaper pointers cannot choose a given-name expansion, a branch, or an earlier occupation.",
         "Find the signed given and middle names before revisiting the newspaper pages, and corroborate locality independently."),
    20: ("William Duff",I,"second-lieutenant original, Army names, comparison-only padding and 1906 discovery pointer",
         "Thirty-nine Army records give the literal name, none selected by the negative padded-field check. The other William Duff has a different index field and no printed grade. A 1906 newspaper pointer cannot establish the identity of this lieutenant.",
         "Preserve both filings and verify signed full names, commission, locality and a dated pre-service job separately."),
    25: ("Jack Duffy",I,"literal Army census and Jack/John and wartime archive discovery",
         "Eight Army names give Jack Duffy, with no independently linked locality or service details. John is a discovery variant only; neither a same-surname service record nor later popular accounts verify an earlier employer.",
         "Check signed given name and branch, a separate dated locality, and the relevant unit or employment record."),
    26: ("Katherne Duffy",R,"visual name check, Army census and Katherine discovery spelling",
         "The original actually reads Katherne. No literal Army name; the alumni list contains a Katherine Duffy with an additional surname, but no signed link to the original spelling or employment.",
         "Keep Katherne as printed. Check signed name, earlier locality and a corroborated school or job; keep Katherine only as a search variant until documented."),
    28: ("Jean J Dufresne",R,"Army literal and nonshared exact comparison; service and accented-name discovery",
         "The literal name and exact protected field both return no pinned Army hit. Differently initialized Dufresne or Du Fresne veterans do not match J., a confirmed locality or dated earlier duty.",
         "Verify signed full J., field type and a separately dated posting or employer; do not infer nationality from the given name."),
    29: ("Wilfred C Dufresne",I,"three literal Army candidates and a separate comparison-only padded lead",
         "One literal entry agrees on C. and one lacks a middle token. The padded field retrieves the initialized 1940 candidate, but the added zero is not printed and the code names no job. A repeated derivative of the same Army record is not independent evidence.",
         "Check the field type and original full C., and corroborate the 1940 entry and earlier employer independently."),
    30: ("Samuel E Dugan",I,"literal Army census, negative padded comparison and Dugan/Duggan variants",
         "Two of three Army names agree on E.; the comparison-only leading zero supplies no hit. Same-surname wartime rosters and spelling variants cannot select the candidate.",
         "Confirm full signed E., field type, branch and first posting plus an independently dated workplace."),
    33: ("William E Duggan",T,"Army census, congressional award legislation and saved Connecticut press leads",
         "All 28 literal Army names have other middle markers. The 1958 private law links the exact initialized name to Marine Corps service and retrospective wartime recognition, not to the claimed earlier National Guard commission or a civilian job. The newspaper leads do not establish either.",
         "Box 202: obtain the dated commission and first orders. Verify the earlier National Guard claim from original orders or muster rolls before publication; do not backdate the Marine grade in the statute."),
    35: ("Jeanne S Duiker",I,"first printed Jeanne S. Duiker original and Army census; later institutional name reference",
         "No literal Army name. A university-published acknowledgement uses the same initialized name but gives no association with either filing or prewar role. Identical printed wording does not prove the two originals describe one person.",
         "Compare the first physical folder’s signed name, role and dates independently with the second entry. Do not merge on name and box."),
    36: ("Jeanne S Duiker",I,"second printed Jeanne S. Duiker original and Army census; distinct filing check",
         "No literal Army name. This is the second separately printed entry. A postwar name reference supplies neither a linkage to this original nor a dated job.",
         "Compare the second folder’s identifiers and assignment with the first. Do not transfer a role or date unless both originals can be linked."),
    38: ("Sara B Dukaten",R,"Army census and Sara/Sarah and surname variant discovery",
         "No literal Army name. Historical text sometimes uses dukaten as a currency term; that is not a personnel citation. Similar surname spellings do not establish the indexed B., a workplace or a locality.",
         "Confirm the full signed B. and original surname, then look for a dated local directory or institutional appointment."),
    40: ("Charles L Duke",I,"Army census and separate 1940 and later same-surname newspaper leads",
         "Five of 54 literal Army names match L. and one has no middle token. Several press pointers are also attached to Charles N. Duke; neither the shared pointers nor the common surname separates the candidates.",
         "Require full signed L., earlier locality and a dated posting. Compare the original newspapers against those facts before using any occupational information."),
    42: ("L C Duke",I,"initials-only original and saved prewar press references",
         "The given field is initial-only and does not enter the literal Army census. Several newspaper pointers with the same initials do not resolve the name or its link to the filing, even where the date is plausible.",
         "Find the signed full L. and C., independently verify locality and assignment, then revisit the press sources."),
    44: ("Jeanne Duker",R,"Army census and separate Duker and Duiker original comparison",
         "No literal Army name. The index distinguishes Duker without a middle marker from the two Jeanne S. Duiker filings. No signed source establishes a variant or an earlier role.",
         "Verify signed spelling, first appointment and earlier occupation. Keep all three originals distinct."),
}


def build(db, comparison, census, started, completed):
    pin = (ARMY_BULK_SHA256,ARMY_BULK_RECORDS)
    if (comparison["payload_sha256"],comparison["source_records_scanned"])!=pin or (
        census["payload_sha256"],census["army_records_audited"],census["source_page"]
    )!=(*pin,126) or datetime.fromisoformat(started)>datetime.fromisoformat(completed):
        raise ValueError("Use pinned, canonical page 126 inputs and ordered timestamps.")
    pending = select_gaps(db,page=126,limit=50)
    if pending["people_matching"]!=len(CENSUS) or {p["row_in_page"] for p in pending["people"]}!=CENSUS.keys() or (
        HOLDS.keys()|{21,27,37}
    )!=CENSUS.keys():
        raise ValueError("Recheck the page 126 closeout population.")
    exact,short="exact_eight_digit","seven_digit_zero_padded_lead"
    compared={r["row"]:(r["comparison_basis"],len(r["matches"])) for r in comparison["rows"]
              if r["page"]==126 and r["row"] in CENSUS}
    if compared!={8:(exact,0),16:(short,0),20:(short,0),27:(exact,0),28:(exact,0),
                  29:(short,1),30:(short,0),37:(short,0)}:
        raise ValueError("Recheck every applicable field comparison.")
    for row,count in CENSUS.items():
        d=census["counts_by_printed_row"].get(str(row))
        found=None if d is None else (sum(d.values()),d.get("middle_agrees",0),d.get("middle_absent",0))
        if found!=count:
            raise ValueError(f"Recheck literal Army census at 126/{row}.")
        prior=db.execute("""SELECT a.source_adapter,a.outcome,a.sources_reviewed FROM source_records s
          JOIN person_source_links USING(source_record_id) JOIN research_attempts a USING(person_id)
          WHERE s.source_page=126 AND s.source_row_number=?""",(row,)).fetchall()
        if prior!=[("loc","candidate_found" if row in PRESS else "no_result",0)]:
            raise ValueError(f"Recheck prior discovery at 126/{row}.")
    idx,army,*_=official()
    docs=[
        dict(idx,key=P+"index",stable_url=idx["stable_url"]+"#page=126",
             archival_identifier="RG 226, Entry A1-224, boxes 201–203",locator="Printed page 126, names and column context checked against image; protected fields withheld"),
        dict(army,key=P+"army",locator="Pinned literal Army census and applicable exact or comparison-only field checks"),
        source(P+"teaneck","https://archive.teanecklibrary.org/scrapbook/MarApr1944.pdf#page=12",
               "Teaneck wartime scrapbook, March–April 1944",None,"Teaneck Public Library","1944",
               "PDF image 12, First Bergen County Wave Joins Legion in Teaneck; different given name, no identity link",C),
        source(P+"prisoners","https://stalags.org/_donotlist/lopg/100.pdf#page=14",
               "Liste officielle des prisonniers de guerre français, no. 100",None,"Centre national d’information sur les prisonniers de guerre / Stalags.org","1941-06-15",
               "PDF image 14, Joseph Ducasso, different given name",B),
        source(P+"rochester","https://www.libraryweb.org/rochcitydir/images/1931/1931d-f.pdf#page=53",
               "Rochester city directory, 1931",None,"Rochester Public Library","1931","PDF image 53, same name and prewar death notation; no addresses reproduced",C),
        source(P+"carrier","https://ussfranklindroosevelt.com/wp-content/uploads/FDR_Rosters/FDR1959%20Roster-Alpha.htm",
               "USS Franklin D. Roosevelt, 1959 rosters",None,"USS Franklin D. Roosevelt association","1959",
               "Alphabetical Duerr, Kenneth E. line; postwar only",C),
        source(P+"akron40","https://www.akronlibrary.org/images/SpecCol/akroncitydir1939-1940-2.pdf#page=622",
               "Akron city directory, 1939–1940",None,"Burch Directory Company / Akron-Summit County Public Library","1940","PDF image 622, reverse directory name entry only",C),
        source(P+"akron41","https://www.akronlibrary.org/images/SpecCol/akroncitydir1941-2.pdf#page=650",
               "Akron city directory, 1941",None,"Burch Directory Company / Akron-Summit County Public Library","1941","PDF image 650, reverse directory name entry only",C),
        source(P+"duffletter","https://www.img.unibe.ch/e40437/e40444/e153944/section154575/files154583/CorrespondenceHenryE.Sigerist-GregoryZilboorg_ger.pdf#page=89",
               "Correspondence Henry E. Sigerist – Gregory Zilboorg, 1931–1956: March 20, 1940 letter",
               "Kathleen Duffield; edited by Marcel H. Bickel","Institute of the History of Medicine, University of Bern","1940-03-20",
               "PDF image 89, letter from Zilboorg’s secretary, signed by Duffield as secretary",B),
        source(P+"columbia","https://findingaids.library.columbia.edu/pdf/cul-6304207.pdf#page=14",
               "Columbiana Manuscripts: One Park Avenue, or a Good Address",None,"Columbia University Libraries","1932-12",
               "Item 43; 1932 manuscript typed and signed by Kathleen Duffield, no middle initial or staff appointment",B),
        source(P+"highschool","https://lincolnhighlynx.org/beyondTheReef.php","Beyond the Reef",None,
               "Lincoln Lynx Alumni Association",None,"1942 section contains a different spelling and an additional surname; contextual only",C),
        source(P+"duf-book","https://www.indianamilitary.org/30TH/References/001-Workhorse/001.pdf#page=13",
               "Workhorse of the Western Front: The Story of the 30th Infantry Division","Robert L. Hewitt",
               "Infantry Journal Press / Indiana Military Organization","1946-08","Digitized p. 13, awards roster gives Pvt Roley J. Dufrene and 120th Infantry",C),
        source(P+"duf-roster","https://www.indianamilitary.org/30TH/UNITS/120Inf/120th-Book.htm",
               "120th Infantry wartime roster and awards compilation",None,"Indiana Military Organization",None,
               "Dufrene entry, cited roster/awards references; same name and protected field, role dated October 1944",C),
        source(P+"duggan","https://www.govinfo.gov/content/pkg/STATUTE-72/pdf/STATUTE-72-PgA159-3.pdf#page=21",
               "Private Law 85–704: Department of the Navy entry for William E. Duggan","United States Congress",
               "United States Statutes at Large / GovInfo","1958-08-27","72 Stat. A179, Marine Corps officer and recognition for wartime service; no prewar dates",B),
        source(P+"duiker","https://digicoll.lib.berkeley.edu/record/58513", "Indochina Research Monograph, no. 1",None,
               "University of California, Berkeley",None,"Acknowledgements, PDF image 10; exact initialized name, no wartime or employment evidence",B),
        source(P+"dukas-post","https://www.washingtonpost.com/archive/local/2001/04/14/obituaries/74ae07cd-912e-44e0-a036-29edc4ccef2e/",
               "Obituaries: Alexander Nicholas Dukas, Army Officer",None,"The Washington Post","2001-04-14",
               "Named obituary section: New York, Army career and assignment to wartime OSS; earlier unit and entry date not specified",C),
        source(P+"dukas-roster","https://museum.dmna.ny.gov/unit-history/conflict/world-war-2-1939-1945/27th-infantry-division-world-war-two/27th-infantry-division-world-war-two-men-who-were-federalized-1940/27th-infantry-division-world-war-two-men-who-were-federalized-1940-last-names-beginning-d",
               "27th Infantry Division: Men Who Were Federalized in 1940, letter D",None,"New York State Military Museum",None,
               "Alexander N. Dukas line, 245th Coast Artillery; chronology does not establish the known OSS officer’s earlier unit",B),
    ]
    orgs=[
        dict(supplied_organization(db,"army-org","28a26f92-78af-5a1a-9c09-a843eb5975b4","United States Army"),key=P+"army-org"),
        dict(key=P+"120inf",canonical_name="120th Infantry Regiment, U.S. Army",historical_name="120th Infantry Regiment",
             organization_type="Army infantry regiment",sector="military",country="United States",
             normalization_notes="Wartime regiment of the 30th Infantry Division; no company inferred from the roster."),
        dict(key=P+"zilboorg",canonical_name="Gregory Zilboorg (secretarial office)",historical_name="Dr. Gregory Zilboorg",
             organization_type="individual professional office",sector="medicine_and_public_health",city="New York",
             state_or_region="New York",country="United States",
             normalization_notes="The letter names the physician served; it does not name a hospital, clinic, or separate payroll entity."),
    ]
    context={1:("teaneck",),2:("prisoners",),12:("rochester",),15:("carrier",),16:("akron40","akron41"),
             26:("highschool",),33:("duggan",),35:("duiker",),36:("duiker",)}
    cases={}
    for row,(name,status,query,reason,action) in HOLDS.items():
        box=201 if row<=2 else 202 if row<=33 else 203
        cases[row]=(name,box,"candidate_found" if row in PRESS else "in_progress",1,
                    "ambiguous" if status==I else "probable" if status==T else "unresolved",status,None,reason,
                    action if action.startswith("Box ") else f"Box {box}: {action}",("army",)+context.get(row,()),[])
    cases[21]=("Kathleen A Duffield",202,"in_progress",1,"probable",I,None,
        "Signed New York correspondence links Kathleen Duffield to secretarial work in 1940; a Columbia finding aid independently names a typist of the same name in 1932. Neither gives the A. printed in the OSS index or an independent wartime link.",
        "Box 202: verify signed full A., locality, employment and the first OSS appointment. The Columbia manuscript does not establish employment by the university.",
        ("army","columbia"),[
            result("zilboorg","Dr. Zilboorg","Secretary to Gregory Zilboorg (probable identity match)","employment","medium",B,
                   "Dated letter of March 20, 1940; start and end dates not known","documented_prewar",
                   "Kathleen Duffield signed a March 1940 letter as secretary and managed correspondence about Gregory Zilboorg’s seminar schedule.",
                   "The correspondence establishes the writer’s role at that date, not the identity of the OSS filing or a final job. No hospital employer or separate corporate entity is asserted.",
                   ("duffletter",),("index","columbia"),field="named",location=("New York","New York","United States")),
    ])
    cases[27]=("Roley J Dufrene",202,"in_progress",1,"high_confidence",T,None,
        "The divisional history lists the unusual initialized name and regiment. The compiled roster agrees on that name, unit and exact protected field. The separate pinned Army enlistment collection has no hit and does not negate the regimental sources.",
        "Box 202: check original 120th Infantry personnel orders and the exact first OSS assignment. The sources do not verify a civilian employer or an immediately preceding Army unit.",
        ("army",),[
            result("120inf","120th Infantry","U.S. Army private, 120th Infantry Regiment","military_assignment","medium",C,
                   "Regimental entry dated October 1944; earlier or later tenure not established","temporal_relation_uncertain",
                   "The divisional history identifies Roley J. Dufrene as a private in the 120th Infantry, and the matching roster records the affiliation in October 1944.",
                   "The military unit is documented, but the record does not establish whether this service preceded or overlapped OSS. Treat it as a dated wartime affiliation only.",
                   ("duf-book","duf-roster"),("index",)),
    ])
    cases[37]=("Alexander N Dukas",203,"in_progress",1,"high_confidence",T,None,
        "The Washington Post gives Alexander Nicholas Dukas, a New York Army career officer assigned to OSS during World War II. That independently corroborates the unusual initialized name, officer status and OSS connection. The state roster’s birth chronology is inconsistent with the obituary’s reported age, so its artillery posting is not transferred.",
        "Box 203: request original Army entry, the first wartime assignment and OSS transfer orders. Resolve the state roster’s conflicting biographical chronology before attributing its unit.",
        ("army","dukas-roster"),[
            result("army-org","Army","U.S. Army officer assigned to OSS","military_assignment","medium",C,
                   "Wartime transition reported retrospectively; initial Army entry and OSS assignment dates unknown","temporal_relation_uncertain",
                   "The obituary describes Alexander Nicholas Dukas’s Army career and says he was assigned to OSS during the war.",
                   "The source verifies the broad Army pathway, not the last unit immediately before OSS or a dated pre-OSS assignment. Do not attribute the incompatible state roster’s artillery unit.",
                   ("dukas-post",),("index","dukas-roster")),
    ])
    bundle=assemble(db,started,completed,docs,orgs,cases,prefix=P,page=126,
                    reviewer="Before OSS: page 126 originals, pinned Army comparisons and individually assessed documentary leads")
    for doc in bundle["sources"]:
        doc["access_date"]=DATE
    for update,attempt in zip(bundle["person_updates"],bundle["research_attempts"],strict=True):
        row=int(attempt["key"].rsplit("-",1)[1])
        if row in HOLDS:
            name,status,query,reason,_=HOLDS[row]
            attempt.update(query_text=f"p. 126/{row}, {name}: {query}",query_variant_type="archival_and_identity_followup",
                           rejection_reasons=reason)
            update["archival_review_priority"]="high" if status==I else "medium"
            if CENSUS[row] is None:
                attempt["sources_reviewed"]-=1  # Do not count a literal Army comparison not performed.
    return bundle


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    for flag in ("database","comparison","name-census"):
        parser.add_argument("--"+flag,type=Path,required=True)
    for flag in ("started","completed"):
        parser.add_argument("--"+flag,required=True)
    args=parser.parse_args()
    with closing(sqlite3.connect(args.database.resolve().as_uri()+"?mode=ro&immutable=1",uri=True)) as db:
        bundle=build(db,json.loads(args.comparison.read_text()),json.loads(args.name_census.read_text()),args.started,args.completed)
    EvidenceBundle.model_validate(bundle)
    OUT.write_text(json.dumps(bundle,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
