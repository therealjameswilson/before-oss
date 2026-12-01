"""Record the remaining individually reviewed page 269 cases."""
import argparse
from contextlib import closing
import csv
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

P = "b1179-p269-close-"
OUT = ROOT / "research/evidence-page269-closeout_batch-1179_2026-11-30.json"
DECISIONS = ROOT / "research/army_review_decisions_2026-11-30_batch1179_page269_closeout.csv"
REVIEWER = "Before OSS: source-specific historical review, exact auxiliary field, and original dossier referrals"
I, R = "needs_identity_review", "requires_archival_review"
# Name, box, literal Army candidate count and middle agreements, disposition, inspected query families,
# what the evidence actually supports or fails to support, next archival question, and source keys.
HELD = {
    3: ("Eleanor M Lay",438,(0,0),R,"Eleanor M. Lay / Eleanor Lay; wartime civilian employment and local newspapers",
        "The literal Army census is empty and does not test civilian service. A 1947 South Carolina newspaper return did not name Eleanor in context. No independent workplace or OSS hiring record substantiates this exact initial.",
        "Find a signed full middle name, duty location and prior-work statement.",()),
    5: ("Robert G/J Layer",438,(3,1),I,"Robert G. Layer / Robert J. Layer; Army officer and employment searches",
        "The G/J field does not establish either expansion. The short Army comparison returned no hit and the literal census yields three names, only one agreeing with the encoded middle comparison. Online biographies for much later namesakes are not wartime evidence.",
        "Verify the written initial, officer commission and signed prewar work.",()),
    6: ("Nannie B Layfield",438,(1,1),I,"Nannie B. Layfield / Nan Layfield / Nannie Bell Layfield; WAC, London, Texas institutional records",
        "One literal Army name agrees, but the original printed auxiliary field did not match. A dealer's listing describes later letters by a Sgt. Nan Layfield and is a discovery lead, not inspected correspondence. The 1923 college catalog gives a contemporary fuller name but does not establish that the student is the indexed person, or that she became a teacher.",
        "Verify the auxiliary field and full B. in the signed dossier; request the surviving letters, first OSS orders and signed work history before assigning college or employment.",("layfield-college",)),
    8: ("Irvin S Layton",438,(2,0),I,"Irvin S. Layton / Irvin Layton; lieutenant, Army and period records",
        "Neither of the two literal Army names agrees on S. and the short comparison returned no hit. Broader results for wartime Laytons do not corroborate this officer or name a civilian workplace.",
        "Obtain the first commission date, full S., and prior branch or locality.",()),
    10: ("Victor J Layton",438,(2,2),I,"Victor J. Layton / Victor Layton; wartime grade, Navy and Army rosters",
         "Both literal Army names agree on J.; neither corroborates the printed field in the exact comparison. Same-surname casualty and unit searches do not resolve that difference.",
         "Compare the signed service field, previous assignment and full middle name; do not borrow Henry or Robert Layton's records.",()),
    12: ("George A Lazarnick",438,(1,1),I,"George A. Lazarnick / George Lazarnick; photographers, studio and archival papers",
         "The one literal Army name agrees on A. but there is no comparable printed field to corroborate it. A 1942 New York Public Library finding aid lists Lazarnick, Inc. as a photographer without naming George A. as its employee. Later directory and photographic attributions do not bridge that gap.",
         "Find the full A., first OSS appointment and a dated personal employment or studio contract; do not substitute a same-surname photographer.",("lazarnick-nypl",)),
    15: ("Frank G Lazarus",438,(3,1),I,"Frank G. Lazarus / Frank Lazarus; civilian wartime jobs and military variant searches",
         "One of three literal Army names agrees on G., but an Army namesake is not an independent match to the civilian-grade docket. Other wartime Lazarus records are not evidence for this person's job.",
         "Obtain full G. and hiring locality; compare a signed prior employer or civilian payroll entry.",()),
    17: ("Vladimir J Lazovich",438,(0,0),I,"Vladimir J. Lazovich / V. J. Lazovich / Lazović; wartime Yugoslav archival correspondence",
         "The National and University Library of Slovenia catalogs 1943 correspondence with V. J. Lazovich. Those initials and surname agree, but the inventory does not establish the writer's full name, OSS appointment or paid employment. No literal Army name was located in the bounded census.",
         "Inspect the letter and enclosure for signature, organization and date; compare the signed Box 438 civilian hiring record.",("lazovich-nuk",)),
    18: ("Albert G Lazzerini",438,(0,0),R,"Albert G. Lazzerini / Albert Lazzerini; wartime Army records and Italian-name variants",
         "Neither the printed field nor literal Army name yielded a match. Italian cultural and wartime search returns do not corroborate this enlisted filing, birthplace, civilian language work or employer.",
         "Verify the Army field and full G. from the original; use an independent identifying marker before selecting a work record.",()),
    19: ("Hazel P Leab",438,(1,1),"occupation_only_found","Hazel P. Leab / Hazel Leab; printed auxiliary prefix and dated military and civilian categories",
         "The nonshared printed auxiliary field plus full initialized name agree with a single July 1943 auxiliary Army record. The recorded secretarial category and auxiliary status are independent descriptions within that same record, not two identities or proof of a civilian payroll.",
         "Obtain the original civilian work statement and signed date of the first OSS posting; verify the effective auxiliary-to-WAC transition for this person.",("tech","waac-history")),
    20: ("Alfred W Leach",438,(6,0),I,"Alfred W. Leach / Alfred Leach; civilian and Seabee historical records",
         "None of the six literal Army names agrees on W. The naval and banking history results did not establish the link to this civilian-grade dossier. No prior occupation is assigned from service or surname fragments.",
         "Confirm the full W., civilian appointment date and location, then compare named civilian workplaces.",()),
    21: ("Catherine M Leach",438,(1,0),I,"Catherine M. Leach / Katherine M. Leach; period civilian employment and directory variants",
         "The sole literal Army name does not agree on M. An unrelated modern personnel result is not wartime evidence; the civilian grade alone does not identify a government department or private employer.",
         "Recover full M., wartime hiring office and date, then identify the preceding employer from the signed paperwork.",()),
    22: ("Francis O Leach",438,(7,1),I,"Francis O. Leach / Francis Leach; wartime and historical work sources",
         "One of seven literal Army names agrees on O. but there is no independently corroborated identifier selecting that record, and the open references do not establish the indexed person's status or work.",
         "Confirm the full O., first assignment and location from the signed filing before using a same-initial record.",()),
    25: ("Lowell L Leake",438,(0,0),R,"Lowell L. Leake / Lowell Leake / Lowell Leak; wartime civilian work and historical records",
         "No literal Army candidate. Broad surname and directory results did not identify the exact civilian work history, and the civilian grade by itself is not an occupation.",
         "Confirm the spelling and full L., then determine original hiring locality and dated employer history.",()),
    27: ("James H Lear",439,(14,2),I,"James H. Lear / James Lear; civilian appointment and earlier workplace",
         "Two of fourteen literal Army names agree on H. and there is no independent marker to choose either. Emergency-agency and historical roster returns do not connect a named employer with this specific civilian grade.",
         "Use full H., original hiring office and location as independent identifiers; seek the signed chronology.",()),
    28: ("Leslie A Lear",439,(2,1),I,"Leslie A. Lear / Leslie Lear; commissioned officer and previous posting",
         "One of two literal Army names agrees on A. but the short comparison is negative. No independent officer list or contemporary job record resolves this linkage.",
         "Obtain the original commission, protected field type and dated posting or employer.",()),
    30: ("William G Leary",439,(38,1),I,"William G. Leary / William Leary; wartime chronology and work, separate from Lewis Leary",
         "One of thirty-eight Army literal names agrees on G. No independent marker corroborates that name or a published civilian biography. Lewis Leary's separately cited academic jobs do not belong to this filing.",
         "Check full G., personnel grade and first duty in the original file before resolving a name or job.",()),
    32: ("Claude M Leathers",439,(1,0),I,"Claude M. Leathers / Claude Leathers; military commission and civilian directories",
         "The sole literal Army name does not agree on M.; generic family history entries do not establish a wartime commission or job.",
         "Request the signed full M., commission and prior assignment or civilian work.",()),
    33: ("William H Leathers",439,(12,2),I,"William H. Leathers / William Leathers; early work and service chronology",
         "Two of twelve literal Army names agree on H. The archival evidence does not link either with two independent markers. The separately printed William R. records cannot select an employer for William H.",
         "Verify the written H., grade and locality before attaching a job or dated posting.",()),
    34: ("William R Leathers",439,(12,1),I,"William R. Leathers / William Leathers; earlier Army posting and civilian records",
         "One of twelve literal Army names agrees on R.; the shortened comparison did not corroborate it. William H. is separately printed and search results do not justify consolidation.",
         "Locate the signed commission and a separate record giving the full middle name and wartime locality.",()),
    35: ("Jean Leave",440,(0,0),R,"Jean Leave / Jean Leavé / Jean Levé; Allied and civilian archival variants",
         "No literal Army name. The French and British archive searches returned contextual accounts, not a corroborated indexed person, and the name variants by themselves establish neither nationality nor work.",
         "Request the original civilian record in Box 440, not Box 439, for signed spelling, hiring location, and former affiliation.",()),
    36: ("Richard B Leavitt",439,(7,0),I,"Richard B. Leavitt / Richard Leavitt; military commission and university or civilian records",
         "None of seven literal Army names agrees on B. and the short comparison returned no hit. The search returned unrelated surnames in scholarly papers and wartime rosters; those do not identify a unit or employer.",
         "Confirm the full B., commission and first posting; do not combine with Robert W. or Ruthe M.",()),
    38: ("Ruthe M Leavitt",439,(0,0),R,"Ruthe M. Leavitt / Ruthe Leavitt / Ruth M. Leavitt; period civilian appointments",
         "No literal Army name. Broader spellings and exact-name searches did not corroborate the civilian grade or work chronology. The neighboring Leavitt filings cannot identify this person or her employer.",
         "Seek signed spelling, full M., directory location and earlier employment records in the civilian dossier.",()),
    39: ("James Leavy",439,(10,0),I,"James Leavy / James Leavey; wartime rosters, award and occupation sources",
         "The ten literal Army names have no printed middle or protected field to distinguish them. A Marine award for the same bare name does not independently establish the OSS file or civilian chronology.",
         "Request the signed branch, full name and date/location markers before using the Marine award or a candidate's workplace.",("leavy-award",)),
    41: ("Albert Lebail",439,(1,0),I,"Albert Lebail / Albert Le Bail; enlisted status, French resistance and prewar professions",
         "The sole padded Army hit has a substantively different recorded name. The French National Assembly biography of Albert Le Bail establishes a different documented career but no link to the indexed enlisted filing. It cannot supply this person's legal or parliamentary work.",
         "Check signed name spacing, Army identifier and first duty in Box 439; require separate corroboration before linking French records.",("lebail-france",)),
    45: ("Robert J Leblanc",439,(2,1),I,"Robert J. Leblanc / Robert J. LeBlanc; Army officer and contemporary work histories",
         "One of two literal Army names agrees on J.; the protected field is outside the evaluated match formats and no independent evidence settles the match. The Julius Leblanc conflicts are another dossier.",
         "Verify full J., commission and protected field type; compare a second marker before attaching military or civilian roles.",()),
    46: ("Harry A Lebo",439,(3,2),I,"Harry A. Lebo / Harry Lebo; military branches and earlier employment",
         "Two of three literal Army names agree on A.; the short comparison is negative. No authoritative candidate reviewed identifies this exact officer and his prewar work.",
         "Check the original commission, full A. and first posting before selecting a namesake or prior employer.",()),
}


def build(db, comparison, census, auxiliary, started, completed):
    if datetime.fromisoformat(completed) < datetime.fromisoformat(started):
        raise ValueError("Review end must follow its beginning.")
    pin = ARMY_BULK_SHA256, ARMY_BULK_RECORDS
    if (comparison["payload_sha256"],comparison["source_records_scanned"]) != pin or (
        census["payload_sha256"],census["army_records_audited"],census["source_page"]
    ) != (*pin,269):
        raise ValueError("Use the pinned Army comparison and literal name census.")
    for row, agreements in ((6,0),(19,1)):
        a = auxiliary[str(row)]
        if (a["bulk_file_sha256"],a["bulk_records_scanned"],a["source_page"],a["row_start"],a["row_end"],
            a["waac_printed_prefix_fields_considered"],a["waac_printed_prefix_name_agreements"],
            a["identity_candidates_total"]) != (*pin,269,row,row,1,agreements,agreements):
            raise ValueError(f"Recheck auxiliary comparison for 269/{row}.")
    rows = {r["row"]:r for r in comparison["rows"] if r["page"]==269}
    for r in (5,8,10,18,28,34,36,46):
        item = rows[r]
        want = "exact_eight_digit" if r in (10,18) else "seven_digit_zero_padded_lead"
        if (item["comparison_basis"],item["shared_identifier"],item["matches"]) != (want,False,[]):
            raise ValueError(f"Recheck negative comparison for 269/{r}.")
    pad, = rows[41]["matches"]
    if rows[41]["comparison_basis"] != "seven_digit_zero_padded_lead" or pad["name_conflict_class"] != "substantive_name_difference":
        raise ValueError("A padding-only hit cannot be used for Lebail.")
    outstanding = db.execute("""
        SELECT s.source_row_number FROM source_records s JOIN person_source_links l USING(source_record_id)
        JOIN person_entities p USING(person_id) WHERE s.source_page=269 AND p.research_status='not_started'
    """).fetchall()
    if {r for r, in outstanding} != HELD.keys():
        raise ValueError("Recheck the outstanding profile cohort for page 269.")
    cid, raw = db.execute("""
        SELECT c.candidate_match_id,c.evidence_json FROM candidate_matches c JOIN person_source_links l USING(person_id)
        JOIN source_records s USING(source_record_id) WHERE s.source_page=269 AND s.source_row_number=19
        AND c.match_assessment='unreviewed' AND json_extract(c.evidence_json,'$.source_record_id')=s.source_record_id
        AND json_extract(c.evidence_json,'$.identifier_comparison_basis')='waac_prefix_as_printed'
    """).fetchone()
    check = json.loads(raw)
    if (check["name_alignment"],check["identifier_shared_by_multiple_index_people"],check["army_entry_date_code"],
        check["civilian_occupation_code"],check["army_grade_code"],check["private_identifier_agreement"]
    ) != ("name_agrees",False,"090743","133","AUX",True):
        raise ValueError("Re-review the corroborated July auxiliary entry.")
    idx,army,tech,codes = official()
    docs = [
        dict(idx,key=P+"index",stable_url=idx["stable_url"]+"#page=269",locator="Printed p. 269; protected fields withheld"),
        dict(army,key=P+"army",locator="Bounded Army field and literal-name comparison; Hazel P. Leab July 1943 auxiliary entry"),
        dict(tech,key=P+"tech",locator="Army technical layouts and grade, branch, date and civilian occupation fields"),
        dict(codes,key=P+"codes",stable_url=codes["stable_url"].split("#",1)[0]+"#page=171",
             locator="PDF image 171, three-digit civilian category 1-33, secretaries"),
        source(P+"waac-history","https://history.army.mil/Portals/143/Images/Publications/Publication%20By%20Title%20Images/W%20PDF/CMH_Pub_11-8.pdf?ver=cRE8sLGGRoH1DLuyyLIMlw%3D%3D#page=248",
               "The Women's Army Corps","Mattie E. Treadwell","U.S. Army Center of Military History","1954",
               "Printed p. 221; the July–September 1943 conversion did not take effect automatically for each person",B),
        source(P+"layfield-college","https://texashistory.unt.edu/ark:/67531/metadc1836264/m1/169/",
               "Catalog of North Texas State Teachers College, July 1923","North Texas State Teachers College",
               "University of North Texas Libraries, Portal to Texas History","1923-07",
               "Printed p. 167; Nannie Bell Layfield listed, not evidence of teaching employment or OSS identity",B),
        source(P+"lazarnick-nypl","https://nyplorg-data-archives.s3.amazonaws.com/uploads/collection/pdf_finding_aid/theclbro.pdf#page=88",
               "Chamberlain and Lyman Brown Papers: finding aid",None,"New York Public Library",None,
               "PDF image 88, Folder 15, Lazarnick, Inc. (Photographer), 1942; no employee named",B),
        dict(source(P+"lazovich-nuk","https://prz.nuk.si/Public/Home/DetailsZbirka?zbirkaId=772",
                    "Zbirka Ms 1858: Louis Adamič papers",None,"National and University Library of Slovenia",None,
                    "Correspondence register, V. J. Lazovich, one letter and one attachment, 1943",A),archival_identifier="Ms 1858"),
        source(P+"leavy-award","https://www.sonsoflibertymuseum.org/award-citations/james-leavy-silver-star-september-27-1942-1st-marine-division-19442819.cfm",
               "Silver Star citation: James Leavy",None,"Sons of Liberty Museum, award transcription",None,
               "James Leavy, Marine service context; does not link the bare name to the OSS filing",C),
        source(P+"lebail-france","https://www2.assemblee-nationale.fr/sycomore/fiche/7539?legislature=42",
               "Albert Le Bail: parliamentary biography",None,"Assemblée nationale",None,
               "Biography, lawyer and elected deputy; contextual comparison, not evidence of identity with OSS index",A),
    ]
    organization = supplied_organization(db,"waac","13cb93ac-0a5a-5267-8bc3-4a0c36294476","Women's Army Auxiliary Corps")
    orgs = [dict(organization,key=P+"waac")]
    cases = {}
    for r, (name,box,expected,status,_,reason,follow,refs) in HELD.items():
        counts = census["counts_by_printed_row"][str(r)]
        if (sum(counts.values()),counts.get("middle_agrees",0)) != expected:
            raise ValueError(f"Recheck the literal name census at 269/{r}.")
        identity = "high_confidence" if r==19 else "ambiguous" if status==I else "unresolved"
        cases[r] = (name,box,"not_started",0,identity,status,None,reason,f"Box {box}: {follow}",("army",*refs),[])
    cases[19][-1].extend([
        result(None,None,"Secretary (civilian occupational category)","unknown","medium",A,
               "Category recorded at the July 9, 1943 auxiliary entry","temporal_relation_uncertain",
               "The July 9, 1943 auxiliary record classifies the civilian occupation as secretary.",
               "This is a coded occupation, not the name of a workplace or an established last job before military or OSS service.",
               ("army","codes"),("tech",)),
        result("waac","AUX","Auxiliary (Army entry record)","military_assignment","medium",A,
               "Auxiliary entry dated July 9, 1943, during the WAAC-to-WAC transition","temporal_relation_uncertain",
               "The Army record dates Hazel P. Leab's entry as an auxiliary to July 9, 1943.",
               "The 1943 conversion did not occur on one day for all individuals. No exact conversion, OSS posting, civilian employer, or transfer order is established.",
               ("army","tech"),("waac-history",),start="1943-07-09"),
    ])
    bundle = assemble(db,started,completed,docs,orgs,cases,prefix=P,reviewer=REVIEWER,page=269)
    urls = {d["key"][len(P):]:d["stable_url"] for d in docs}
    for attempt in bundle["research_attempts"]:
        row = int(attempt["key"].rsplit("-",1)[1])
        attempt.update(query_text=f"Printed p. 269/{row}: {HELD[row][4]}; original index and bounded Army comparison.",
                       query_variant_type="archival_research_and_disambiguation")
        if HELD[row][7]:
            attempt["research_notes"] += " Reviewed context: " + "; ".join(urls[k] for k in HELD[row][7]) + "."
        if row != 19:
            attempt["rejection_reasons"] = HELD[row][5]
    return bundle, cid


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for option in ("database","comparison","name-census","layfield-auxiliary","leab-auxiliary"):
        parser.add_argument("--"+option,type=Path,required=True)
    parser.add_argument("--started",required=True)
    parser.add_argument("--completed",required=True)
    args = parser.parse_args()
    with closing(sqlite3.connect(args.database.resolve().as_uri()+"?mode=ro&immutable=1",uri=True)) as db:
        bundle,cid = build(db,json.loads(args.comparison.read_text()),json.loads(args.name_census.read_text()),
                           {"6":json.loads(args.layfield_auxiliary.read_text()),"19":json.loads(args.leab_auxiliary.read_text())},
                           args.started,args.completed)
    EvidenceBundle.model_validate(bundle)
    OUT.write_text(json.dumps(bundle,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    with DECISIONS.open("w",newline="",encoding="utf-8") as fh:
        w = csv.writer(fh,lineterminator="\n")
        w.writerow(("target_type","target_id","decision","rationale","reviewer","decision_version"))
        w.writerow(("candidate_match",cid,"accepted",HELD[19][5],REVIEWER,bundle["bundle_version"]))
