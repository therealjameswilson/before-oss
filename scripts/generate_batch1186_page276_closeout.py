"""Close the page 276 first-review queue while retaining unresolved identities."""
import argparse
from contextlib import closing
from datetime import datetime
import json
from pathlib import Path
import sqlite3

from oss_research.evidence import EvidenceBundle
from oss_research.sources.army_bulk import ARMY_BULK_RECORDS, ARMY_BULK_SHA256
from scripts.generate_batch1061_bundle import sources as official
from scripts.generate_batch1064_opening_bundle import A, B, ROOT, source
from scripts.generate_batch1138_page228_army import C
from scripts.generate_batch1160_page250_documentary import supplied_organization
from scripts.generate_batch1163_page253_documentary import result
from scripts.generate_batch1166_page256_documentary import assemble

P = "b1186-p276-close-"
OUT = ROOT / "research/evidence-page276-closeout_batch-1186_2026-12-01.json"
I, R = "needs_identity_review", "requires_archival_review"
REVIEWER = "Before OSS: earlier civilian work, rejected namesakes and archival follow-up"
REVIEWS = {
    1: ("Crosby Lewis",(1,0),R,"Crosby Lewis; wartime and federal records, later ledger",
        "One literal Army name has no printed middle to distinguish it. A NARA ledger names Crosby Lewis in December 1946, after OSS ended; it does not establish the earlier office, status or employer.",
        "Obtain the original appointment and earlier occupation; compare the complete signed name to the later record."),
    3: ("Edgar S Lewis",(32,1),I,"Edgar S. Lewis; second Box 450 filing and independent earlier work",
        "Of 32 literal Army names one has S., but this filing's exact field did not produce a match. The companion Edgar S. Lewis PFC filing remains a separate candidate and supplies no student history for this row.",
        "Compare the signed full names, distinct printed fields and first duty in both dossiers."),
    4: ("Elliott Lewis",(4,0),I,"Elliott Lewis / Eliott Lewis; wartime service and radio actor",
        "Four literal Army names lack a printed middle for comparison. The Los Angeles Times identifies a radio actor in Army broadcasting during the war but does not connect him to the indexed OSS filing. Neither that service nor later network work is transferred.",
        "Verify full signed name, rank and assignment against an independent early radio or personnel record."),
    5: ("Gardner L Lewis",(2,1),I,"Gardner L. Lewis; captain, short field and prior work",
        "The padded comparison returned no candidate. One of two literal Army names agrees on L.; capsule military and earlier work leads do not establish a commission or identical earlier workplace.",
        "Verify full L., field type, commissioning and the first dated assignment."),
    6: ("Harriet V Lewis",(0,0),R,"Harriet V. Lewis; earlier civilian employment and institutional sources",
        "No literal Army name was located. The available Lewis directories and records do not jointly document V., a dated workplace and the original appointment.",
        "Read the signed V., appointment locality and first civilian work statement."),
    7: ("Helen L Lewis",(8,0),I,"Helen L. Lewis; CAF-3, civilian directory and period work",
        "None of eight literal Army names agrees with L. Same-name directory and biographical leads do not establish the original civilian appointment or dated prior employer.",
        "Verify full L., the hiring agency and locality before comparing dated directories."),
    8: ("Henry F Lewis",(197,9),I,"Henry F. Lewis; Army and federal records, contemporary previous work",
        "Nine of 197 literal Army names agree on F. In the absence of a confirmed unit or locality, wartime surname and middle matches are not sufficient to select a workplace.",
        "Find full F. and at least two distinguishing markers, including first unit or locality."),
    10: ("James R Lewis",(867,75),I,"James R. Lewis; WWII Army, original middle and prior work",
         "Seventy-five of 867 literal Army names agree on R. Same-name results do not establish a particular appointment or workplace and are not interchangeable with the James P. filing.",
         "Find full R., service and locality before attributing any civilian job."),
    11: ("Jane E Lewis",(1,0),R,"Jane E. Lewis; civilian appointment, earlier job and school",
         "The single literal Army name does not corroborate E. A period school or directory entry needs separate linkage to the indexed CAF-5 person; no student or employer claim is assigned.",
         "Recover full E., first civilian office and dated work, not just a directory name."),
    12: ("John C Lewis",(850,34),I,"John C. Lewis; commissioned captain and pre-service employment",
         "The padded short-field comparison was negative; 34 of 850 literal names agree on C. The printed captain grade does not identify a unique earlier career among these records.",
         "Read the signed commission, full C., field type and first unit; compare a separate earlier-work source."),
    13: ("Katherine Lewis",(0,0),I,"Katherine Lewis / Katharine Lewis / Catherine Lewis; WWII civilian work",
         "The literal Army comparison is negative. Spelling substitutions and same-name service results do not verify a signed variant or date a workplace for this filing.",
         "Read the complete original given name, employment locality and dated prior occupation."),
    14: ("Kemble S Lewis",(0,0),I,"Kemble S. Lewis / Kemble Lewis; captain, short field and military career",
         "No literal or padded short-field Army candidate appeared. The similarly spelled Kemble, Kemball and surname results do not establish this particular captain’s branch or earlier employment.",
         "Verify signed full S., service branch, field type and first posting."),
    16: ("Lecra C Lewis",(0,0),I,"Lecra C. Lewis / Lecra Lewis; historical library and civilian appointments",
         "The federal education directory records a field librarian as Lecra J. Lewis, with a different middle initial. Its named library job cannot be transferred to the CAF-9 filing without verifying whether the initial differs in underlying records.",
         "Compare the signed C., wartime appointment and documented earlier library identity before adopting any job."),
    17: ("Luthers Lewis",(0,0),I,"Luthers Lewis / Luther S. Lewis; separate printed given name and plausible split",
         "The visual index shows Luthers as the given field. No literal Army match appeared; splitting it to Luther S. would be an unproven alteration, and variants do not establish earlier work.",
         "Verify signed given-name spelling and whether S. is a separate initial, then check locality and work."),
    18: ("Margaret E Lewis",(8,1),I,"Margaret E. Lewis; institutional sources, directory and war work",
         "One of eight literal Army names agrees on E.; broad civilian and historical directory results do not link dates and a prior employer independently.",
         "Compare full E., official starting office and locality with a separately dated earlier employment record."),
    19: ("Mary E Lewis",(25,4),I,"Mary E. Lewis; early civilian appointment and prior job",
         "Four of 25 literal Army names agree on E. Uninitialized or same-initial sources do not justify an employment claim for a common name without independent locality and posting.",
         "Obtain complete E., first locality and hiring office, then match a dated work record."),
    20: ("Penelope B Lewis",(0,0),R,"Penelope B. Lewis; wartime civil sources and earlier work",
         "No literal Army match. The distinctive given name yielded no earlier dated work tied to the original B., wartime locality and appointment.",
         "Find a signed civilian work history, full B., and wartime hiring location."),
    22: ("Raymond Lewis",(170,0),I,"Raymond Lewis; Army captain, short field and prewar employment",
         "The padded short-field lookup returned no candidate. The 170 literal Army names lack a printed middle to distinguish them. The separate Raymond J. Lewis card does not apply.",
         "Verify full signed name, original field type, commission and locality."),
    24: ("Robert H Lewis",(762,46),I,"Robert H. Lewis; earlier employer and official wartime sources",
         "Forty-six of 762 literal Army names agree on H. Search returns do not independently pair a dated job and a wartime identity marker. The nearby M. and V. filings are separate.",
         "Match full H., first duty, locality and a second dated marker."),
    25: ("Robert M Lewis",(762,32),I,"Robert M. Lewis; exact field, unusual grade and pre-OSS employment",
         "No exact protected-field hit. Thirty-two of 762 literal Army names agree on M.; the printed grade does not resolve them or establish a prior unit.",
         "Check the original field and grade meaning, full M. and first station."),
    26: ("Robert V Lewis",(762,16),I,"Robert V. Lewis; exact Army field, private grade and earlier job",
         "No exact protected-field hit, despite 16 of 762 literal Army names agreeing on V. The rank and common name cannot establish a dated civilian or military affiliation.",
         "Read signed full V. and service and locality evidence before adopting any work."),
    27: ("Ruth B Lewis",(5,0),R,"Ruth B. Lewis; wartime civil work, location and directories",
         "None of five literal Army names confirms B. City directory and historical sources do not independently link a dated prior workplace to this filing.",
         "Check the full B., signed appointment and prior address locality without publishing address details."),
    28: ("Ruth M Lewis",(5,1),I,"Ruth M. Lewis; earlier employer and contemporaneous civil directories",
         "One of five literal Army names agrees on M., not enough to supply an earlier workplace or merge the separate Ruth B. and M. dossiers.",
         "Compare the signed full M., appointment and dated local work evidence."),
    29: ("Sybil E Lewis",(0,0),R,"Sybil E. Lewis / Sibyl E. Lewis; period civil work and surname variants",
         "No literal Army result. The given-name spelling variant does not establish a documented prior employer or an earlier appointment.",
         "Recover signed spelling, full E. and the dated work history."),
    30: ("William Lewis",(919,0),I,"William Lewis; CU-3 filing, Army and federal sources",
         "The 919 literal Army names are not distinguished by a printed middle. Later authors, officials and military namesakes cannot be selected using the grade alone.",
         "Read complete name, original grade, first duty and separate date/locality evidence."),
    32: ("Roger C L'Hereault",(0,0),I,"Roger C. L’Hereault / L’Héreault / Lhereault; captain and Canadian or Allied sources",
         "No literal or exact Army name match. Later francophone same-name records omit the printed C. and do not document this commissioned person's earlier work.",
         "Verify the accented signed name, full C., branch and first wartime appointment."),
    34: ("Paul J L'Hoest",(0,0),I,"Paul J. L’Hoest / Lhoest; Dutch and French sources and earlier employer",
         "No literal Army hit. A Dutch bank archival result for the surname does not establish the same initials and a verified wartime appointment; a modern namesake does not date earlier employment.",
         "Compare the signed initials and locality with original bank or Allied records before assigning any affiliation."),
    35: ("Earle B L'Hommedieu",(0,0),I,"Earle B. L’Hommedieu / Lhommedieu; wartime Army, signal officer and occupation",
         "No literal Army hit. Officer-training results and surname variants do not independently identify the complete B. and wartime branch for this filing.",
         "Verify full B., apostrophe and first duty against a signed roster or work statement."),
    36: ("Dimitri A Liamin",(0,0),I,"Dimitri A. Liamin / Dmitri Liamin / Liamine; patents and wartime files",
         "The padded short-field lookup and literal Army comparison returned no candidate. US patent records identify an inventor named Dimitri Liamin, not the full A.; no independently matched marker connects the patent filer to the OSS dossier. A patent does not prove employment in any event.",
         "Verify the full signed middle name, earlier nationality or locality and duties before attaching the inventor’s technical work."),
    39: ("Joseph A Libardi",(0,0),"needs_temporal_review","Joseph A. Libardi Jr.; Stockbridge, Army entry and Home Comfort Insulation",
         "The Italian historical inventory and Syracuse's service list agree with the initialized original and technician fifth grade. The Stockbridge account dates his Army draft and confirms the suffix, and La Repubblica identically describes his earlier life and names the insulation company. Only that reporting supplies the firm; it does not name his duties.",
         "Compare the signed October 1942 draft and work statement with a period company record or local directory. No modern same-name insulation company is assumed to be the historical employer."),
    40: ("Alice Libby",(0,0),R,"Alice Libby; P-2, civilian service, institutional and newspaper sources",
         "No literal Army match. Other Alice Libby listings lack a dated earlier workplace and a separately corroborated match to this P-2 filing.",
         "Find the signed hiring location and initial appointment, then a dated earlier employer record."),
    42: ("Frank Liberti",(3,0),I,"Frank Liberti / Francesco Liberti; wartime Army and civilian work",
         "Three literal Army names cannot be distinguished with no middle printed. Francesco and Frank are search variants, not proof that any same-name biography supplies this person’s workplace.",
         "Read complete signed name and locality and compare first duty to a dated work record."),
    43: ("Jan F Libich",(0,0),I,"Jan F. Libich / Libich; OSS and later ledger, Czech variants",
         "No literal Army name. A December 1946 ledger lists the surname Libich without given names or a prewar workplace; modern namesakes and broad Czech records cannot establish an earlier career.",
         "Locate signed full name and first appointment and check any prewar Czech civilian work separately."),
    45: ("Victor Librizzi",(0,0),I,"Victor Librizzi; exact Army field and wartime prior work",
         "No literal name or exact field result. The printed Army technician designation does not itself verify another Librizzi record, unit or dated employer.",
         "Verify the signed spelling, first unit and prior occupation using a separate period record."),
    46: ("Harry J Lichtenberger",(4,0),I,"Harry J. Lichtenberger / Henry J. Lichtenberger; cross-page dossier and named work",
         "None of four literal Harry Lichtenberger names agrees on J. Harry and Henry are separately printed on pages 276 and 277. A same-name modern biography does not independently establish a wartime appointment or prewar job.",
         "Compare both signed given names, initials, service chronology and earlier work without asserting that Harry was a nickname."),
}


def validate(db, comparison, census):
    pin = ARMY_BULK_SHA256, ARMY_BULK_RECORDS
    if (comparison["payload_sha256"],comparison["source_records_scanned"]) != pin or (
        census["payload_sha256"],census["army_records_audited"],census["source_page"]
    ) != (*pin,276):
        raise ValueError("Recheck pinned page 276 comparisons.")
    pending = {row for row, in db.execute("""
        SELECT s.source_row_number FROM source_records s JOIN person_source_links l USING(source_record_id)
        JOIN person_entities p USING(person_id) WHERE s.source_page=276 AND p.research_status='not_started'
    """)}
    if pending != REVIEWS.keys():
        raise ValueError("Recheck page 276 first-review cohort.")
    for row,(_,count,*_) in REVIEWS.items():
        v = census["counts_by_printed_row"][str(row)]
        if (sum(v.values()),v.get("middle_agrees",0)) != count:
            raise ValueError(f"Recheck the literal-name census for 276/{row}.")
    padded, exact = "seven_digit_zero_padded_lead", "exact_eight_digit"
    expected = {(row,padded,False,0) for row in (5,12,14,22,36)} | {
        (row,exact,False,0) for row in (3,25,26,32,39,45)
    }
    if {(r["row"],r["comparison_basis"],r["shared_identifier"],len(r["matches"]))
        for r in comparison["rows"] if r["page"] == 276 and r["row"] in pending} != expected:
        raise ValueError("Recheck the proper nonhit scope of the bounded comparison.")
    for group,wanted in (
        ("p276-edgar-s-lewis-b620",[(276,2),(276,3)]),
        ("p276-277-harry-henry-j-lichtenberger-b620",[(276,46),(277,1)]),
    ):
        rows = db.execute("""
            SELECT s.source_page,s.source_row_number,l.person_id FROM source_records s
            JOIN person_source_links l USING(source_record_id) JOIN person_entities p USING(person_id)
            WHERE p.possible_duplicate_group=? ORDER BY 1,2
        """,(group,)).fetchall()
        if [r[:2] for r in rows] != wanted or len({r[2] for r in rows}) != 2:
            raise ValueError(f"Recheck pair {group} without merging records.")


def build(db, comparison, census, started, completed):
    if datetime.fromisoformat(completed) < datetime.fromisoformat(started):
        raise ValueError("Review end must follow its beginning.")
    validate(db,comparison,census)
    idx,army,*_ = official()
    docs = [
        dict(idx,key=P+"index",stable_url=idx["stable_url"]+"#page=276",
             archival_identifier="RG 226, Entry A1-224, Boxes 450–452",locator="Printed p. 276; protected fields withheld"),
        dict(idx,key=P+"index-277",stable_url=idx["stable_url"]+"#page=277",
             locator="Printed p. 277/1, Henry J. Lichtenberger: distinct filing"),
        dict(army,key=P+"army",locator="Literal-name census and six exact and five bounded short-field comparison nonhits"),
        dict(source(P+"ledger","https://www.archives.gov/files/research/jfk/releases/2022/104-10165-10132.pdf#page=11",
                    "December 1946 ledger in declassified records",None,"National Archives and Records Administration",
                    "1946-12","PDF image 11, December 1946 ledger entries for Crosby Lewis and for the surname Libich",A),
             archival_identifier="NARA release record 104-10165-10132"),
        source(P+"radio","https://www.latimes.com/archives/la-xpm-1990-05-26-mn-300-story.html",
               "Eliott Lewis; Actor, Producer, Mystery Writer",None,"Los Angeles Times","1990-05-26",
               "Career paragraphs for the radio actor and wartime Army radio service; does not identify OSS service",C),
        source(P+"education","https://files.eric.ed.gov/fulltext/ED619473.pdf#page=195",
               "Educational Directory 1920–1925",None,"United States Bureau of Education (ERIC digital copy)",None,
               "PDF image 195, state library table: Lecra J. Lewis, field librarian; different printed middle",A),
        source(P+"patent","https://patents.google.com/patent/US1805669A/en","Metal boat construction","Dimitri Liamin",
               "United States Patent Office (Google Patents digital copy)","1931-05-19",
               "US1805669A, front matter: applicant name and 1928 filed date; employer is not established",A),
        source(P+"repubblica","https://www.repubblica.it/cronaca/2019/03/24/news/world_war_two_italy_the_lost_platoon-222381822/amp/",
               "The lost platoon: the forgotten story of fifteen Italian-American heroes in the World War 2",
               "Raffaella Cortese De Bosis; Marco Patucchi","la Repubblica","2019-03-24",
               "Biographical paragraph on Joseph A. Libardi names Home Comfort Insulation before the Army",C),
        source(P+"stockbridge","https://thelocalyokel.org/wp-content/uploads/2021/10/LYokel-October-2021-web.pdf#page=16",
               "Joseph A. Libardi, Jr.","", "The Local Yokel (West Stockbridge)","2021-10",
               "Printed p. 16, opening paragraphs; October 1942 Army draft and 1944 OSS service",C),
        source(P+"italian","https://www.straginazifasciste.it/wp-content/uploads/schede/PUNTA%20BIANCA%20AMEGLIA%2026.03.1944.pdf#page=1",
               "Punta Bianca, Ameglia, 26.03.1944", "Maurizio Fiorillo","Atlante delle stragi naziste e fasciste in Italia",None,
               "PDF image 1, US Army roster entry for Joseph A. Libardi and technician grade",B),
        source(P+"syracuse","https://ivmf.syracuse.edu/2017/05/26/memorial-day-message-from-dr-mike-haynie/",
               "Memorial Day Message from Dr. Mike Haynie","Mike Haynie","Syracuse University, Institute for Veterans and Military Families",
               "2017-05-26","Personnel list: technician fifth grade Joseph A. Libardi, Stockbridge, MA",B),
    ]
    orgs = [
        dict(supplied_organization(db,"army", "28a26f92-78af-5a1a-9c09-a843eb5975b4","United States Army"),key=P+"army-org"),
        dict(key=P+"comfort",canonical_name="Home Comfort Insulation",historical_name="Home Comfort Insulation",
             organization_type="business (exact legal form unverified)",sector="business_and_industry",
             normalization_notes="Historical firm as named in la Repubblica. No incorporation, plant location, or modern successor is inferred."),
    ]
    refs = {1:("ledger",),4:("radio",),16:("education",),36:("patent",),
            39:("repubblica","stockbridge","italian","syracuse"),43:("ledger",),46:("index-277",)}
    cases = {}
    for row,(name,_,status,query,reason,follow) in REVIEWS.items():
        box = 450 if row < 18 else 451 if row < 41 else 452
        identity = "high_confidence" if row == 39 else "unresolved" if status == R else "ambiguous"
        claims = []
        if row == 39:
            claims = [
                result("comfort","Home Comfort Insulation","Employee (duties unspecified)","employment","medium",C,
                       "Reported before the October 1942 Army draft; exact dates unknown","probable_immediate",
                       "La Repubblica identifies Home Comfort Insulation as Libardi’s employer before he entered the Army in 1942.",
                       "The local account dates Army entry but does not independently name the firm. The named employer is the last civilian job reported, not a verified end date or direct predecessor to OSS.",
                       ("repubblica",),("stockbridge","italian","syracuse"),field="named",last=True),
                result("army-org","U.S. Army","Drafted soldier","military_assignment","high",C,
                       "October 1942 draft; OSS assignment documented by 1944","documented_prewar",
                       "The West Stockbridge account dates Libardi’s U.S. Army draft to October 1942.",
                       "The published chronology places Army entry before documented OSS service; it does not identify his first unit, transfer date, or any intervening assignments.",
                       ("stockbridge","italian"),("syracuse",),start="1942-10",location=(None,None,"United States")),
            ]
        cases[row] = (name,box,"not_started",0,identity,status,["Joseph A. Libardi Jr."] if row==39 else None,
                      reason,f"Box {box}: {follow}",("army",)+refs.get(row,()),claims)
    b = assemble(db,started,completed,docs,orgs,cases,prefix=P,reviewer=REVIEWER,page=276)
    for item in b["sources"]:
        item["access_date"] = "2026-12-01"
    urls = {d["key"][len(P):]:d["stable_url"] for d in docs}
    for a in b["research_attempts"]:
        row = int(a["key"].rsplit("-",1)[1])
        _,_,_,query,reason,_ = REVIEWS[row]
        a.update(query_text=f"Printed p. 276/{row}: {query}; original index and applicable bounded Army check.",
                 query_variant_type="archival_research_and_disambiguation",
                 rejection_reasons=reason)
        if row in refs:
            a["research_notes"] += " Reviewed context: " + "; ".join(urls[key] for key in refs[row]) + "."
    return b


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for arg in ("database","comparison","name-census"):
        parser.add_argument("--"+arg,type=Path,required=True)
    parser.add_argument("--started",required=True)
    parser.add_argument("--completed",required=True)
    args = parser.parse_args()
    with closing(sqlite3.connect(args.database.resolve().as_uri()+"?mode=ro&immutable=1",uri=True)) as db:
        b = build(db,json.loads(args.comparison.read_text()),json.loads(args.name_census.read_text()),
                  args.started,args.completed)
    EvidenceBundle.model_validate(b)
    OUT.write_text(json.dumps(b,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
