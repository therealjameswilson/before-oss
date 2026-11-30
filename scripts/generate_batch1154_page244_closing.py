"""Record individual first outcomes for the remaining page 244 filings."""
import argparse
from contextlib import closing
import json
from pathlib import Path
import sqlite3

from oss_research.evidence import EvidenceBundle
from oss_research.sources.army_bulk import ARMY_BULK_RECORDS, ARMY_BULK_SHA256
from scripts.generate_batch1064_opening_bundle import ROOT
from scripts.generate_batch1138_page228_army import DATE

P = "b1154-p244-closing-"
OUT = ROOT / "research/evidence-page244-closing_batch-1154_2026-11-30.json"
I, R = "needs_identity_review", "requires_archival_review"
N, M = "unresolved", "ambiguous"
NY = ("https://museum.dmna.ny.gov/unit-history/conflict/world-war-2-1939-1945/"
      "27th-infantry-division-world-war-two/27th-infantry-division-world-war-two-men-who-were-federalized-1940/"
      "27th-infantry-division-world-war-two-men-who-were-federalized-1940-last-names-beginning-k")
# Confirmed-in-context items reviewed for a possible association; links are
# kept in the attempt log, not published as claims assigning those careers.
PAPERS = {
    "kellam": "https://www.loc.gov/static/collections/women-of-protest/images/portrait_list.pdf#page=12",
    "kehoe": "https://www.cacti35th.org/regiment/roster/roster_show.php?company=Lastname1",
    "ny": NY,
    "kehlenbeck": "https://www.ifz-muenchen.de/heftarchiv/2009_3.pdf#page=43",
    "kellenyi": "https://www.digifind-it.com/redbank/data/yearbooks/rbc/1947.pdf#page=12",
    "petaluma": "https://petalumahistorian.com/category/george-h-keller/",
    "rex1945": "https://www.buchananlibrary.org/files/d0656e728/1945-07-12_BCR.pdf#page=1",
    "rex1956": "https://www.buchananlibrary.org/files/870f51afd/1956-01-05_BCR.pdf#page=12",
    "frank1944": "https://www.buchananlibrary.org/files/398be33e1/1944-03-02_BCR.pdf#page=1",
    "frank-fccj": "https://www.fccj.or.jp/sites/default/files/2022-05/October%20issue.pdf#page=4",
    "frank-nara": "https://www.archives.gov/publications/record/1998/05/oss-project.html",
}
# Exact original spelling, archival box, review status, identity status,
# expected Army census total and corroborating-initial count, query details,
# finding, next archival step, opened item pointers, excluded candidates.
CASES = {
    4: ("Elizabeth A Keeney",395,R,N,0,0,
        "Elizabeth A. Keeney and Elizabeth Keeney; wartime WAAC, occupation and contemporary directory discovery",
        "The Army census has no same given-name and surname entry. The Keeney leads do not establish an exact wartime assignment, an employing office or enough information to distinguish an unnumbered filing.",
        "Find the expanded A. and the office or region from the original Box 395 cover sheet, and use those to select a period directory.",(),0),
    9: ("Evelyn R Keffas",396,R,N,0,0,
        "Evelyn R. Keffas and Evelyn Keffas; wartime clerical and employment searches",
        "No Army name hit. A later namesake reference does not establish the indexed middle initial or the person’s own wartime work. A different person's service does not corroborate this filing.",
        "Read the signature, any earlier surname and first appointment in Box 396 before applying a civilian record.",(),0),
    11: ("H E Kehlenbeck",396,R,N,0,0,
        "H. E. Kehlenbeck and H E Kehlenbeck; surname-only wartime archival and period directory searches",
        "Initials alone gave no Army match or dated professional association. The German historical journal’s Kehlenbeck citation is to Paul, bibliographic context rather than evidence for H. E.",
        "Request the original heading, full given names, filing purpose and any country or service branch in Box 396.",("kehlenbeck",),1),
    14: ("Robery T Kehoe",396,I,M,0,0,
        "Robery T. Kehoe and Robert T. Kehoe with first sergeant; official and military roster discovery",
        "The scan prints Robery; Robert is only a query variant. There is no Army result under Robery. A regimental list hit concerns a different named sergeant in the Vietnam period, not the printed wartime first sergeant.",
        "Inspect the original signed given name, service field and Army unit for the Box 396 first sergeant.",("kehoe",),1),
    17: ("Lorraine Keiter",420,R,N,0,0,
        "Lorraine Keiter; wartime occupation and office variants; CIA, Catalog and LoC discovery",
        "The printed grade is E and the box is 420, unlike most entries on this page. Neither the abbreviation nor generic clerical and roster results identify a career. No Army name result.",
        "Pull Box 420 at location 230/86/34/06 rather than Box 396. Check what the E field represents and date the first appointment.",(),0),
    18: ("Bettie M Keith",396,R,N,0,0,
        "Bettie M. Keith and Bettie Keith; contemporary papers and wartime office searches",
        "No Army name hit and no dated Bettie M. appearance with a corroborating OSS identifier. A broader Keith search does not justify substituting an unrelated person.",
        "Read the full given and middle names and the hiring office in Box 396 before searching historical newspapers by region.",(),0),
    20: ("Anthony B Keizer",396,I,M,1,1,
        "Anthony B. Keizer and Anthony Keizer; wartime Army employment and official discovery",
        "One Army entry agrees on B., but the index has no protected field or grade. Public Catalog discovery did not expose an inspectable item for comparison. The name alone does not establish the Army candidate's job as this person's.",
        "Compare birth year and service unit or identifier in Box 396 with the pinned Army entry before decoding any civilian category.",(),0),
    22: ("Amy J Kellam",396,R,N,0,0,
        "Amy J. Kellam and Amy Kellam; wartime newspaper and National Woman’s Party finding-aid discovery",
        "The Library of Congress portrait list uses a married title for a Kellam; it does not give the printed Amy J. name or an OSS link. No Army name hit or attributable employment.",
        "Find the full initial expansion and any documented variant surname in Box 396; then review attributable institutional records.",("kellam",),1),
    24: ("James E Kelleher",396,I,M,40,0,
        "James E. Kelleher; wartime officer, military archives and New York State Museum mobilization roster",
        "The short printed field is outside the pinned Army field comparison; no Army exact given-name and surname entry has E. The New York mobilization entry is James T., not E.; its military assignment is not transferred.",
        "Check the short field’s meaning and initial in Box 396, then request the actual branch register or orders.",("ny",),1),
    26: ("Mary A Kellenyi",396,I,M,0,0,
        "Mary A. Kellenyi and Mary Kellenyi; Red Bank Catholic alumni discovery and 1947 yearbook",
        "Alumni discovery gives a potentially similar Mary name, but the inspected 1947 school yearbook lists Joseph Kellenyi, not the indexed Mary A. Neither confirms her OSS link or employment.",
        "Verify an original middle name and any prior school, employer or duty station in Box 396 before following the Red Bank lead.",("kellenyi",),1),
    28: ("Arthus S Keller",396,I,M,0,0,
        "Arthus S. Keller and Arthur S. Keller; wartime Army and employment discovery and New York mobilization roster",
        "Arthus is the printed given name. The New York wartime roll identifies Arthur G., not the printed S. It does not justify normalizing the given name or adopting an assignment.",
        "Check the signed given and middle names in Box 396; use a matching wartime branch or grade to test Arthur as a variant.",("ny",),1),
    31: ("George H Keller",396,I,M,119,5,
        "George H. Keller; wartime Army and work records, Army name census and Petaluma history",
        "Five Army results share H.; twelve lack a middle initial. The Petaluma George H. Keller died in 1876, and the other broad results do not link one Army record to this unnumbered OSS filing.",
        "Use verified middle name, birth year and unit from Box 396 before attaching any Army occupation or civilian workplace.",("petaluma",),1),
    32: ("Henry R Keller",396,I,M,36,1,
        "Henry R. Keller; wartime Army, Air Forces and technical employment; CIA and NARA discovery",
        "One Army entry agrees with R. but nine others omit a middle name. The index contains neither a service identifier nor branch. The initialized name alone does not establish that candidate or any trade.",
        "Use Box 396 to compare original branch plus birth year or service identifier before linking an Army or technical record.",(),0),
    34: ("Margaret T Keller",396,I,M,2,0,
        "Margaret T. Keller; wartime clerical, women’s service and local-directory discovery",
        "One Army name has a different middle initial and one omits it. Civilian-directory discovery does not identify this particular Margaret T. as an OSS employee.",
        "Check the full middle or alternate surname and prior employer in Box 396, then search the correct locality.",(),0),
    35: ("Marion M Keller",396,I,M,1,0,
        "Marion M. Keller; Army, Navy and pre-service clerical employment discovery",
        "The only Army given-name and surname entry has another middle initial. Neither branch nor civilian status can be inferred from the name. No official result linked a workplace.",
        "Request the signed full name, appointment and date of entry in Box 396 before mapping any service or job.",(),0),
    37: ("Rex E Keller",396,I,M,3,1,
        "Rex E. Keller, Rex Keller and Rexford Keller; contemporary Berrien County Record, wartime employment, archives and Army name census",
        "The July 1945 newspaper names an Ohio Wesleyan music professor selected to teach for the Army in France; the 1956 issue identifies that professor as Rexford Curtis Keller. He is not established as the indexed E. The same-initial Army entry is not reconciled to the shorter protected field.",
        "Read the full E. and the field's label in Box 396, then compare an independent Army unit or civilian personnel statement. Do not attach Ohio Wesleyan.",("rex1945","rex1956"),1),
    38: ("Theodore C Keller",397,R,N,10,0,
        "Theodore C. Keller; wartime Army, civilian occupation and LoC discovery",
        "Nine Army candidates have different initials and one omits an initial. Wartime service and directory discovery do not connect a named employer or unit to the exact printed Theodore C.",
        "Check the first assignment and any alternate surname, given name or grade in Box 397 before considering candidates.",(),0),
    40: ("Daniel P Kelley",397,I,M,24,1,
        "Daniel P. Kelley and Daniel P. Kelly; WWII military, employment and contemporary directory discovery",
        "One Army result agrees with P.; five omit an initial. The printed row has no service number, grade or independent evidence of branch. Different surname spelling is only a search alias.",
        "Compare original military unit, expanded P. and service field with an independent record. Keep Kelley and Kelly separate.",(),0),
    42: ("Essie Kelley",397,R,N,0,0,
        "Essie Kelley; wartime government-office, newspaper and historical directory discovery",
        "No Army name result; modern directory and generic historical namesake leads give no wartime identity or employer. The unnumbered index line establishes neither civilian nor military status.",
        "Use the Box 397 hiring-office or filing cover sheet to identify a region or role before reconsidering historical records.",(),0),
    43: ("Frank Kelley",397,I,M,60,0,
        "Frank Kelley; OSS, wartime press, New York Herald Tribune, Berrien County Record and official archival discovery",
        "Sixty Army entries share the unsuffixed name. The 1944 Michigan newspaper and the Foreign Correspondents’ Club account do not link their mentions to this unnamed-initial filing. The NARA project history identifies Ed Kelley, not Frank. No journalism employer is attached.",
        "Find expanded name, assignment and original work statement in Box 397 before testing a reporter or military candidate.",("frank1944","frank-fccj","frank-nara"),1),
}


def build(db, census):
    if (census["source_page"],census["payload_sha256"],census["army_records_audited"]) != (
            244,ARMY_BULK_SHA256,ARMY_BULK_RECORDS):
        raise ValueError("Use the validated page 244 Army name census.")
    rows = db.execute("""
        SELECT r.source_row_number,p.person_id,p.display_name,r.box_number,
               r.rank_raw,r.archive_location,length(coalesce(r.serial_number_normalized,'')),
               p.research_status,coalesce(a.n,0)
        FROM source_records r JOIN person_source_links l USING(source_record_id)
        JOIN person_entities p USING(person_id)
        LEFT JOIN (SELECT person_id,count(*) n FROM research_attempts
                   WHERE outcome<>'planned' GROUP BY person_id) a USING(person_id)
        WHERE r.source_page=244 ORDER BY r.source_row_number
    """).fetchall()
    if len(rows)!=46 or {r[0] for r in rows if r[-2]=="not_started"}!=set(CASES):
        raise ValueError("Page 244 links or prior completion state changed.")
    updates,attempts=[],[]
    for row,pid,display,box,rank,location,field_length,status,prior_attempts in rows:
        if row not in CASES:
            if not prior_attempts:
                raise ValueError(f"Earlier review is missing an attempt on row {row}.")
            continue
        name,expected_box,next_status,identity,total,initial,query,note,next_action,docs,rejected=CASES[row]
        if (display,box,rank or "",location,field_length,prior_attempts)!=(
            name,expected_box,{14:"1st Sgt",17:"E"}.get(row,""),
            "230/86/34/06" if row==17 else "230/86/34/03",{24:5,37:6}.get(row,0),0):
            raise ValueError(f"Printed fields or prior attempts changed on row {row}.")
        counts=census["counts_by_printed_row"][str(row)]
        if (sum(counts.values()),counts.get("middle_agrees",0))!=(total,initial):
            raise ValueError(f"Army name census changed on row {row}.")
        pointers=tuple(PAPERS[d] for d in docs)
        updates.append(dict(person_id=pid,identity_status=identity,identity_evidence=note,
            research_status=next_status,manual_review_required=True,archival_review_priority="high",next_action=next_action))
        attempts.append(dict(key=P+f"attempt-{row}",person_id=pid,source_adapter="manual_primary_source_review",
            attempt_number=1,started_at=DATE+"T13:21:55-05:00",completed_at=DATE+"T13:26:00-05:00",
            query_text=f"Printed p. 244/{row}, Box {box}; {query}. NARA index, pinned Army name census and site-restricted CIA/LoC/Catalog discovery.",
            query_variant_type="index_archive_career_and_namesake_checks",outcome="source_reviewed",
            sources_reviewed=2+len(pointers),candidate_sources_rejected=rejected,
            research_notes=note+(" Reviewed item pointers: "+"; ".join(pointers) if pointers else ""),
            rejection_reasons=note,next_action=next_action,research_agent_version=P+"v1"))
    return dict(bundle_version=P+"v1",reviewer="Before OSS evidence review: page 244 closeout",
                person_updates=updates,research_attempts=attempts)


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--database",type=Path,required=True)
    parser.add_argument("--name-census",type=Path,required=True)
    args=parser.parse_args()
    with closing(sqlite3.connect(args.database.resolve().as_uri()+"?mode=ro&immutable=1",uri=True)) as db:
        bundle=build(db,json.loads(args.name_census.read_text()))
    EvidenceBundle.model_validate(bundle)
    OUT.write_text(json.dumps(bundle,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")


if __name__=="__main__":
    main()
