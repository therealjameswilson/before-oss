"""Review page 125 Army leads and document the Dreux and Drymalski careers."""
import argparse
from contextlib import closing
import csv
from datetime import datetime
import json
from pathlib import Path
import sqlite3

from oss_research.evidence import EvidenceBundle
from scripts.army_page_review import Case, build_exact_page
from scripts.generate_batch1064_opening_bundle import B, ROOT, source
from scripts.generate_batch1138_page228_army import C
from scripts.generate_batch1160_page250_documentary import supplied_organization
from scripts.generate_batch1163_page253_documentary import result
from scripts.generate_batch1166_page256_documentary import assemble
from scripts.list_source_inspection_gaps import select_gaps

P = "b1217-p125-opening-"
DATE = "2026-12-01"
REVIEWER = "Before OSS: page 125 originals, pinned Army cards, and Dreux's documented career"
OUT = ROOT / "research/evidence-page125-army-and-dreux_batch-1217_2026-12-01.json"
CSV = ROOT / "research/army_review_decisions_2026-12-01_batch1217_page125_army.csv"
ACCEPTED = "accepted"

CASES = {
    7:Case("Howard W Dreyer",199,"121042","993",layout="enlisted_reserve_corps",prior_candidate_assessment=ACCEPTED,
           extra="One of two literal Army names gives W.; the nonshared field agrees. The reserve-entry code does not name a job or school and supplies no evidence of unemployment."),
    10:Case("Robert L Drinan",199,"310343","137",occupation="Stenographers and typists",image=171,prior_candidate_assessment=ACCEPTED,
            extra="The sole literal Army name agrees on L. and the nonshared field. Do not assign the separate biography of Robert Frederick Drinan or infer a named office from the category."),
    21:Case("Martin L Druckenmiller",200,"120243","134",preserve_status="requires_archival_review",prior_attempts=2,
            prior_candidate_assessment=ACCEPTED,extra="Preserve the previously reviewed original and avoid a second count."),
    33:Case("Henry J Dubaniewicz",201,"080441","226",occupation="Cooks, except private family",image=172,prior_candidate_assessment=ACCEPTED,
            extra="The sole literal Army name includes the printed J. and the exact field is nonshared. The group does not name the kitchen, employer or dates of actual work."),
    35:Case("Raymond G Dube",201,"010343","415",prior_candidate_assessment=ACCEPTED),
    37:Case("George N Dubina",201,"080443","878",occupation="Machine shop and related occupations, not elsewhere classified",
            image=174,prior_candidate_assessment=ACCEPTED,
            extra="Of two literal Army names only one gives N., and the nonshared field agrees. The group does not name a machine shop or employer."),
    42:Case("John L Dubois",201,"270743","713",prior_candidate_assessment=ACCEPTED),
    45:Case("Clisby B DuBose",201,"150344","006",alignment="name_conflict",spacing_only=True,prior_candidate_assessment=ACCEPTED),
}

LITERAL = {
    7:("DREYER HOWARD W",2,1,0),10:("DRINAN ROBERT L",1,1,0),21:("DRUCKENMILLER MARTIN L",2,1,0),
    33:("DUBANIEWICZ HENRY J",1,1,0),35:("DUBE RAYMOND G",11,2,0),37:("DUBINA GEORGE N",2,1,0),
    42:("DUBOIS JOHN L",17,3,1),45:("DU BOSE CLISBY B",0,0,0),
}
HOLDS = {
    35:("Two of eleven literal Army names give G. The exact field is an important lead but no separately dated locality, prior job or assignment resolves the second possibility.",
        "Verify the signed full G., a separate date and locality, and a primary workplace or unit record before using the occupational category."),
    42:("Three of 17 literal Army names give L.; one omits the middle marker. The nonshared field provides a candidate, not another independent identifier for this common name.",
        "Require a separately dated assignment and workplace or locality, in addition to the full L., before attributing the Army work category."),
    45:("The printed surname DuBose and Army form Du Bose agree when spacing is normalized, and the nonshared field agrees. Earlier South Carolina notices refer to Clisby DuBose of New York without the B., but do not identify a dated job or separately corroborate the Army entry.",
        "Compare full signed B., a dated workplace or services record and an independent locality. The spelling lead does not by itself establish the author or reporter category."),
}


def build(db,comparison,census,started,completed):
    if datetime.fromisoformat(started)>datetime.fromisoformat(completed):
        raise ValueError("Review end must follow its start.")
    pending=select_gaps(db,page=125,limit=50)
    if pending["people_matching"]!=44 or not ((CASES.keys()-{21})|{3,29})<={p["row_in_page"] for p in pending["people"]}:
        raise ValueError("Recheck the page 125 cohort.")
    bundle,decisions=build_exact_page(db,comparison=comparison,census=census,page=125,prefix=P,cases=CASES,
        reviewer=REVIEWER,access_date=DATE,started=started,completed=completed,review_after_loc_discovery=True)
    rows={r["row"]:r for r in comparison["rows"] if r["page"]==125}
    for row,(name,total,initial,omitted) in LITERAL.items():
        item=rows[row]
        hit,=item["matches"]
        counts=census["counts_by_printed_row"][str(row)]
        key,stored=db.execute("""SELECT candidate_match_id,json_extract(evidence_json,'$.army_name')
          FROM candidate_matches WHERE person_id=? AND json_extract(evidence_json,'$.source_record_id')=?
          AND json_extract(evidence_json,'$.bulk_record_ordinal')=? AND match_assessment=?
        """,(item["person_id"],item["source_record_id"],hit["record_ordinal"],CASES[row].prior_candidate_assessment)).fetchone()
        if (stored,sum(counts.values()),counts.get("middle_agrees",0),counts.get("middle_absent",0))!=(name,total,initial,omitted):
            raise ValueError(f"Recheck literal comparisons at 125/{row}.")
        if row==21:
            if not db.execute("SELECT 1 FROM research_attempts WHERE person_id=? AND sources_reviewed>0",(item["person_id"],)).fetchone():
                raise ValueError("Verify the earlier Druckenmiller inspection.")
            decisions=[(k,d,r) for k,d,r in decisions if k!=key]
        if row in HOLDS:
            reason,follow=HOLDS[row]
            pid=item["person_id"]
            change,=(u for u in bundle["person_updates"] if u["person_id"]==pid)
            attempt,=(u for u in bundle["research_attempts"] if u["person_id"]==pid)
            if any(a["person_id"]==pid for a in bundle["affiliations"]):
                raise ValueError("A held match cannot transfer an earlier role.")
            action=f"Box {CASES[row].box}: {follow}"
            change.update(identity_status="ambiguous",research_status="needs_identity_review",identity_evidence=reason,
                          archival_review_priority="high",next_action=action)
            attempt.update(research_notes=reason,rejection_reasons="No earlier occupation or date transferred from a held candidate.",
                           next_action=action,sources_reviewed=attempt["sources_reviewed"]+(row==45))
            decisions=[(k,"plausible",reason) if k==key else (k,d,r) for k,d,r in decisions]
    dreux=rows[3]
    if (dreux["comparison_basis"],len(dreux["matches"]),census["counts_by_printed_row"]["3"])!=(
        "seven_digit_zero_padded_lead",0,{"middle_agrees":1}
    ):
        raise ValueError("Recheck Dreux's literal lead and the negative padded comparison.")
    rank,*_=db.execute("SELECT rank_raw FROM source_records WHERE source_page=125 AND source_row_number=3").fetchone()
    prior=db.execute("""SELECT a.source_adapter,a.outcome,a.sources_reviewed FROM source_records s
      JOIN person_source_links USING(source_record_id) JOIN research_attempts a USING(person_id)
      WHERE s.source_page=125 AND s.source_row_number=3""").fetchall()
    if rank!="Capt" or prior!=[("loc","no_result",0)]:
        raise ValueError("Recheck the printed grade and previous discovery for Dreux.")
    prior_civic=db.execute("""SELECT a.source_adapter,a.outcome,a.sources_reviewed FROM source_records s
      JOIN person_source_links USING(source_record_id) JOIN research_attempts a USING(person_id)
      WHERE s.source_page=125 AND s.source_row_number=29""").fetchall()
    if prior_civic!=[("loc","no_result",0)] or census["counts_by_printed_row"].get("29")!={} or 29 in rows:
        raise ValueError("Recheck Drymalski's documentary-only match.")
    docs=[
        source(P+"camp","https://www.nps.gov/articles/daily-life-in-camp-park-and-town.htm",
               "Daily Life in Camp Park and Town","John Whiteclay Chambers II","U.S. National Park Service",None,
               "Early recruitment paragraph and note 4: Army enlistment, Infantry lieutenant, Fort Benning OCS, and June 1943 interview; identifies him as a young New Orleans lawyer",B),
        source(P+"nps","https://www.nps.gov/articles/oss-in-action-the-mediterranean-and-european-theaters.htm",
               "OSS in Action: The Mediterranean and European Theaters","John Whiteclay Chambers II","U.S. National Park Service",None,
               "Brittany section: matches William B. Dreux, Captain, New Orleans, and dates OSS training to fall 1943",B),
        source(P+"alum","https://archives.nd.edu/Alumnus/VOL_0017/VOL_0017_ISSUE_0005.pdf#page=22",
               "The Notre Dame Alumnus, March–April 1939",None,"University of Notre Dame Archives","1939",
               "Printed p. 153, PDF image 22, New Orleans entry: William B. Dreux, A.B., Class of 1933",B),
        source(P+"report","https://archives.nd.edu/ndr/NDR-26/NDR-1996-11-01.pdf#page=4",
               "Notre Dame Report, November 1, 1996: Dreux family endowment notice",None,
               "University of Notre Dame Archives","1996-11-01",
               "PDF image 4, identifies the OSS captain and reports Tulane law degree and Hurley & Dreux practice without dates",B),
        source(P+"dubose","https://historicnewspapers.sc.edu/lccn/sn86063785/1937-05-28/ed-1/seq-5/",
               "Yorkville Enquirer, May 28, 1937: Complimented Visitors",None,
               "Yorkville Enquirer / Historical Newspapers of South Carolina","1937-05-28",
               "Printed p. 5, notice names Clisby DuBose of New York; contextual only, no work or middle marker",C),
        source(P+"council","https://chicityclerk-stage.s3.us-west-2.amazonaws.com/s3fs-public/document_uploads/journals-proceedings/1993/032693.pdf#page=13",
               "Chicago City Council Journal of Proceedings: resolution honoring Raymond P. Drymalski",
               "Mayor and City Council of Chicago","Office of the City Clerk, City of Chicago","1993-03-26",
               "PDF image 13, resolution recites law school, earlier legal posts, election as city treasurer, Navy and OSS service",B),
        source(P+"draugas","https://draugas.org/archive/1943_reg/1943-04-08-DRAUGASo.pdf#page=8",
               "Draugas, April 8, 1943: Chicago election returns",None,"Draugas Historical Archive","1943-04-08",
               "Printed p. 8, city treasurer returns name Raymond P. Drymalski and give his winning vote total",C),
    ]
    orgs=[
        dict(supplied_organization(db,"usa","28a26f92-78af-5a1a-9c09-a843eb5975b4","United States Army"),key=P+"usa"),
        dict(supplied_organization(db,"nd","146e7a57-c7ec-5bcf-8175-86ba48dc46f0","University of Notre Dame"),key=P+"nd"),
        dict(supplied_organization(db,"usaondil","9bfb4562-e079-55a5-bfca-f3b76ef00d38","U.S. Attorney's Office for the Northern District of Illinois"),key=P+"usaondil"),
        dict(key=P+"treasurer",canonical_name="City Treasurer's Office, Chicago",historical_name="City Treasurer's Office",
             organization_type="municipal office",sector="state_or_local_government",city="Chicago",state_or_region="Illinois",country="United States",
             normalization_notes="The legal staff appointment and elected treasurership are different roles in the same municipal office."),
        dict(key=P+"cook",canonical_name="Cook County State's Attorney's Office",historical_name="Cook County State's Attorney's Office",
             organization_type="county prosecutorial office",sector="state_or_local_government",state_or_region="Illinois",country="United States",
             normalization_notes="Distinct from the federal U.S. Attorney's Office and the City of Chicago."),
        dict(key=P+"nwu",canonical_name="Northwestern University Law School",historical_name="Northwestern University Law School",
             organization_type="law school",sector="academia_and_research",city="Chicago",state_or_region="Illinois",country="United States",
             normalization_notes="Historical name used in the resolution; do not substitute the school's current branded name."),
    ]
    cases={3:("William B Dreux",199,"in_progress",1,"high_confidence","occupation_only_found",[],
        "The NPS history and the university report match William B. Dreux, captain, and the OSS service. The 1939 Notre Dame alumni register names the same New Orleans William B. Dreux and 1933 A.B. The earlier Army interview is independently dated in the institutional history; a negative padded comparison does not alter the index or identify a new Army record.",
        "Box 199: obtain the signed interagency transfer or first OSS order, the dated Tulane register, and proof of the date he first worked for any New Orleans firm. Do not backdate his undated Hurley & Dreux role.",
        ("army","tech","report"),[
          result("usa","Army, Infantry","Infantry lieutenant; Officer Candidate School graduate at Fort Benning","military_assignment","high",B,
                 "Completed OCS by June 1943 interview; first OSS training documented in fall 1943","strongly_date_bounded",
                 "The National Park Service identifies Dreux as an Army infantry lieutenant with completed officer training at Fort Benning when interviewed for OSS in June 1943. The history places his OSS training that fall.",
                 "The last documented military affiliation before recruitment is the Army. The record does not give the exact detachment order or an intervening unit.",
                 ("camp","nps"),("index","report"),immediate=True,location=("Fort Benning","Georgia","United States")),
          result(None,None,"Lawyer from New Orleans; firm not established for the earlier period","unknown","high",B,
                 "Identified as a lawyer by the June 1943 recruitment account; actual practice and dates not established","documented_prewar",
                 "The National Park Service describes Dreux as a young lawyer from New Orleans at the time of his Army-to-OSS recruitment.",
                 "The characterization appears before the documented OSS training. The later Notre Dame account does not date the Tulane degree or his work at Hurley & Dreux; neither a particular employer nor final civilian job is asserted.",
                 ("camp",),("index","report"),location=("New Orleans","Louisiana","United States")),
          result("nd","Notre Dame","Undergraduate; A.B. class of 1933","student","high",B,
                 "1933 degree year given in 1939 alumni register; exact enrollment start unverified","documented_prewar",
                 "The 1939 Notre Dame alumni publication lists William B. Dreux of New Orleans with an A.B. and class year of 1933.",
                 "The alumni record predates the 1943 recruitment. University study is an earlier affiliation, not an employer.",
                 ("alum",),("index","report","nps"),end="1933",location=("Notre Dame","Indiana","United States")),
        ])}
    cases[29]=("Raymond P Drymalski",200,"in_progress",1,"high_confidence","verified_employer_found",[],
        "The adopted city resolution independently matches the exact initialized name and states that he served in the Navy with OSS. The contemporaneous election report gives the same exact name and office in 1943. The differently initialized later Chicago lawyer is not substituted.",
        "Box 200: verify the exact Navy entry and first OSS duty dates, appointment dates for each earlier legal office, and the formal municipal leave record.",
        ("army","council","draugas"),[
         result("treasurer","City of Chicago","Elected city treasurer","government_assignment","high",B,
                "Elected in 1943 before Navy entry later that year; exact leave date and duration not asserted","strongly_date_bounded",
                "The city resolution and contemporary election returns establish Drymalski's election as Chicago treasurer in 1943. The resolution places his entry into the Navy later that year and names his OSS service.",
                "This is the last documented civilian office before his Navy service. The resolution reports that he completed his municipal term after wartime service; it does not establish a formal resignation or the first OSS day.",
                ("council","draugas"),("index",),start="1943",last=True,location=("Chicago","Illinois","United States")),
         result("treasurer","City Treasurer's office","Attorney in the City Treasurer's office","employment","high",B,
                "Earlier municipal legal post listed before the 1943 election; exact dates not given","documented_prewar",
                "The council's career resolution identifies Drymalski as an attorney in the City Treasurer's office before discussing his election as treasurer and subsequent wartime service.",
                "The earlier staff role is distinct from the elected office; the source gives no employment dates or immediate sequence between the earlier legal posts.",
                ("council",),("index",),field="named",location=("Chicago","Illinois","United States")),
         result("cook","Cook County","Assistant state's attorney","employment","high",B,
                "Earlier appointment after law school; dates not given","documented_prewar",
                "The Chicago City Council resolution records an earlier appointment as an assistant state's attorney for Cook County.",
                "The legal appointments appear in the portion of the career account preceding the 1943 election and wartime service. Do not infer exact years or the order of all three legal posts.",
                ("council",),("index",),field="named",location=(None,"Illinois","United States")),
         result("usaondil","Northern District of Illinois","Assistant United States attorney","employment","high",B,
                "Earlier appointment after law school; dates not given","documented_prewar",
                "The Chicago City Council resolution records an earlier appointment as an assistant United States attorney for the Northern District of Illinois.",
                "The source records this federal role among his earlier legal posts, before the 1943 election and wartime service. It does not establish which legal office immediately preceded the elected position.",
                ("council",),("index",),field="named",location=(None,"Illinois","United States")),
         result("nwu","Northwestern University Law School","Law student; graduation reported","student","high",B,
                "Graduation precedes the reported earlier legal posts; no year supplied","documented_prewar",
                "The resolution names Drymalski as a graduate of Northwestern University Law School before his earlier legal appointments.",
                "Education is reported before the named early legal roles and the 1943 election. No degree year or Northwestern employment is inferred.",
                ("council",),("index",),location=("Chicago","Illinois","United States")),
        ])
    documentary=assemble(db,started,completed,docs,orgs,cases,prefix=P,reviewer=REVIEWER,page=125)
    for doc in documentary["sources"]:
        doc["access_date"]=DATE
    bundle["research_attempts"]=[a for a in bundle["research_attempts"] if a["person_id"]!=rows[21]["person_id"]]
    for k in ("sources","affiliations","claims","person_updates","research_attempts"):
        bundle[k]+=documentary[k]
    bundle["organizations"]=documentary["organizations"]
    if (len(decisions),len(bundle["claims"]),len(bundle["research_attempts"]))!=(7,11,9):
        raise ValueError("Unexpected page 125 opening totals.")
    return bundle,decisions


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    for flag in ("database","comparison","name-census"):
        parser.add_argument("--"+flag,type=Path,required=True)
    for flag in ("started","completed"):
        parser.add_argument("--"+flag,required=True)
    args=parser.parse_args()
    with closing(sqlite3.connect(args.database.resolve().as_uri()+"?mode=ro&immutable=1",uri=True)) as db:
        bundle,decisions=build(db,json.loads(args.comparison.read_text()),json.loads(args.name_census.read_text()),args.started,args.completed)
    EvidenceBundle.model_validate(bundle)
    OUT.write_text(json.dumps(bundle,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    with CSV.open("w",encoding="utf-8",newline="") as stream:
        writer=csv.writer(stream,lineterminator="\n")
        writer.writerow(("target_type","target_id","decision","rationale","reviewer","decision_version"))
        writer.writerows(("candidate_match",key,d,n,REVIEWER,bundle["bundle_version"]) for key,d,n in decisions)
