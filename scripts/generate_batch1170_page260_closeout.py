"""Record page 260 archival referrals and preserve incompatible or unproved matches."""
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
from scripts.generate_batch1138_page228_army import C, DATE
from scripts.generate_batch1170_page260_documentary import CRANFORD

P = "b1170-p260-close-"
OUT = ROOT / "research/evidence-page260-closeout_batch-1170_2026-11-30.json"
I,R = "needs_identity_review","requires_archival_review"
CASES = {
    1: ("Clarence Kruger",0,4,I,"Clarence Kruger, Krüger and longer name variants; military and period work sources",
        "Four Army literal names lack comparable middle data in the index. The contemporary-era family and local history leads do not independently connect a specific Clarence to OSS or a prior role.",
        "Identify full names, wartime locality, branch, and independently documented prior work from the unnumbered dossier."),
    3: ("John W Kruissink",1,1,I,"John W. Kruissink, John Kruissink, Dutch name forms, patent and wartime records",
        "The bounded zero-padded comparison did not match the printed field. An Army literal name agrees on W. without another identifier. The Dentin manufacturing patent assignment falls in the 1960s and cannot establish employment before OSS.",
        "Compare signed military or civilian records and first OSS date. Seek any dated earlier employer rather than projecting the later patent backward."),
    5: ("Robert M Krupinski",1,1,I,"Robert M. Krupinski, Polish Krupiński and Army or period employment leads",
        "The one literal Army candidate agrees on M. but the printed field is outside the bounded ordinary matching rule. Discovery indexes did not securely tie the candidate to the index field; other Krupinski veterans do not corroborate him.",
        "Recover the field definition and full middle name; disambiguate the Army candidate on dated original enlistment and work documents."),
    8: ("Frank N Kruske",0,0,I,"Frank N. Kruske, Frank Kruske, suffix variants and the 1938 Wichita discovery lead",
        "A marriage affidavit index supplies an initialized name in Wichita in 1938, not an employer or OSS link. A later organization listing and separate Jr. renderings cannot supply wartime or prewar employment.",
        "Check complete names and earlier locality in the signed file before evaluating contemporaneous Wichita occupational directories."),
    9: ("Eleanor E Krute",0,0,R,"Eleanor E. Krute, Eleanor Krute, Wilkes College archives and wartime personnel history",
        "The Wilkes college newspaper explicitly records Eleanor E. Krute’s civilian OSS service during the war, and the alumni publication corroborates the wartime sequence. Both put her 1949 college class after overseas work, not before her OSS entry. Neither identifies a reliable pre-OSS employer.",
        "Ask for the initial civilian application in Box 422. Keep the later Wilkes degree and peacetime WAC record out of the pre-OSS pathway."),
    10: ("Bernard A Kruzensk",0,0,I,"Bernard A. Kruzensk, Bernard Anthony Kruzensk, suffix and wartime city directory variants",
        "The modern Air Force memorial donor roll and a 1943 directory name are discovery leads, not wartime orders or an earlier job. Later Jr. military entries refer to a younger person. Nothing ties the index field to the candidate’s signed role.",
        "Review the original box for branch, suffix, field type and earlier work; do not adopt modern rank or work dates."),
    11: ("Peter J Ktistes",0,0,I,"Peter J. Ktistes, Peter Ktistes, Gloucester directories and earlier military or civilian work",
        "A later Gloucester directory gives the printed initialized name and an employer, but is too late for the pre-OSS period. The earlier 1925 result with a restaurant is under a different surname in the directory column; it must not be read across entries.",
        "Obtain the original filing and local identity, then search a verified prewar directory edition and signed employment papers."),
    13: ("William O Kubat",0,2,I,"William O. Kubat, William Kubat, Kubát; wartime military and work sources",
        "The exact field comparison returned no entry. One of two literal first-and-last-name candidates has other initials; one lacks a middle initial. None can be assigned to the printed O. without separate corroboration.",
        "Check printed service field and full O., capture verified branch and locality, then compare a signed work statement."),
    14: ("Katherine J Kube",0,0,R,"Katherine J. Kube, Katherine Kube, Catherine and Katharine variants and wartime offices",
        "No literal Army name or dated institutional evidence links the available variant results to this filing. Do not adopt the occupation of a differently initialized Kube.",
        "Verify earliest appointment, earlier or changed surname and relevant locality from the signed papers."),
    17: ("Frank S Kubin",0,2,I,"Frank S. Kubin, Frank Kubin, Kubín and separately spelled wartime names",
        "The bounded exact field returned no result. The two literal names have missing or nonmatching middle information. A foreign service record for Franz Kubin does not identify Frank S.",
        "Compare the original signed given names, field, country and chronology before attaching any alternate spellings or jobs."),
    18: ("Louis E Kubler",0,2,I,"Louis E. Kubler, Louis Kübler and Kuebler, lieutenant colonel and earlier postings",
        "Both literal Army candidates have different middle data. Nearby rank or surname results in cemeteries and military rosters do not supply a corroborated pre-OSS role for E.",
        "Recover commission, branch and full middle names and compare a signed wartime posting and earlier career history."),
    19: ("Joseph Kubuchka",0,0,I,"Joseph Kubuchka, Kubachka alternate hypothesis, Army and earlier school or work",
        "This unnumbered printed spelling has no literal Army name result. The other printed Kubachka row has separate exact Army evidence and a documented school lead. Neither may transfer to Kubuchka by phonetic similarity alone.",
        "Pull both printed filings and check signed names and work history before deciding whether they are alternates."),
    20: ("Mildred C Kuch",0,0,R,"Mildred C. Kuch, Mildred Kuch and C.-initial wartime work leads",
        "No literal Army candidate and no reviewed employer record tying C. to this filing. Newspaper and veterans results for other individuals do not support the identity or a prior role.",
        "Find full names and earliest locality, then use period employer records or a dated civilian application."),
    21: ("Virginia J Kuch",1,1,I,"Virginia J. Kuch, Virginia Josephine Kuch, targeted printed A-prefix comparison and both original rows",
        "The targeted printed-prefix Army comparison produced no corroborating entry, despite one literal name. The 1942 newspaper and 1944 rank evidence support the separate technical-sergeant row; the two filings are not independently linked by the unverified printed field.",
        "Compare signed records for both Box 423 entries; do not transfer the graded row’s Linde employment without an independent bridge."),
    23: ("Nick Kuchopolus",0,0,I,"Nick or Nicholas Kuchopolus, Kuchopoulos and Greek spellings, Army and wartime rosters",
        "Neither the exact protected field nor Army literal name matched. Someone with a similar Greek rendering or an uninitialized first name is not an independently verified identity or employer.",
        "Establish original transliteration and full given name, branch and documented local employment from the signed dossier."),
    28: ("Robert S Kuenzli",0,0,I,"Robert S. Kuenzli, Kenzli, surname variants and wartime branch",
        "The literal Army comparison has no result for this first and last name. An index result with possible Kenzli spelling is unverified, while other Robert Kuenzli biographies differ by middle data or service era.",
        "Check complete name, earlier locality and first duty in the unnumbered file; corroborate before assigning alternate variants."),
    29: ("Egar M Kugler",0,0,R,"Egar M. Kugler as printed, Edgar M. Kugler variant, wartime and occupation sources",
        "The index image confirms Egar. The exact field returned no Army match and the literal count is zero. Edgar remains a discovery spelling only, with no evidence to correct the original or assign an employer.",
        "Verify the signed name and protected field from Box 423, then obtain independent work or appointment evidence."),
    32: ("Mary C Kuhn",0,0,I,"Mary C. Kuhn, Mary Kuhn, military and wartime institutional work",
        "Institutional and veterans records with visually similar names are not a separately corroborated match to C. No literal Army names or verified dated employer were found for this original filing.",
        "Find full earlier names and a wartime appointment or personnel form before using local directories."),
    33: ("Richard F Kuhn",1,22,I,"Richard F. Kuhn, Richard Kuhn and Kuehn forms; Army major and period workplaces",
        "Of twenty-two literal Army candidates only one agrees on F.; no eligible ordinary comparison ties it to the printed officer field. The grade or other common-name histories cannot identify his prior posting or civilian work.",
        "Compare commission, full middle name, locality and prior assignment before assigning a candidate or employer."),
    35: ("Milan Kukor",0,1,I,"Milan Kukor, Kukor wartime names and regional or Army records",
        "One literal entrant lacks comparable middle data in the unnumbered index. Geographic and biographical hits treating Kukor as a place or describing later people are not a match.",
        "Verify full names, prior country or locality and first appointment; then compare local or military employment records."),
    36: ("Dorothy M Kulak",0,0,R,"Dorothy M. Kulak, Dorothy Kulak, alternate or prior names before 1946",
        "No literal Army entry and no corroborated period identity in institutional or employment discovery. Names listed with different initials or different surnames are not transferred.",
        "Locate the original application and earlier locality; distinguish later civic or work references from the first wartime appointment."),
    39: ("Martin V Kulesza",0,0,R,"Martin V. Kulesza, Martin Kulesza and Kulesa spelling variants; WWII and employment",
        "Neither exact field nor literal Army name produced a match. Results with similar surnames or modern personal information were excluded from research evidence.",
        "Check the signed earlier name, wartime locality and branch; obtain a dated work or duty record to corroborate identity."),
    43: ("Robert I Kull",1,9,I,"Robert I. Kull, Robert Kull and middle-initial variants, second lieutenant and earlier occupation",
        "Only one of nine literal Army results agrees on I., without a paired index field. International and American results with no date or different service do not substantiate his commission or pre-OSS employment.",
        "Recover the full I., branch and earlier military and civilian chronology from signed appointments."),
}
EXTRAS={3:("patent",),8:("wichita",),9:("wilkes","alumni"),10:("airforce",),
        11:("gloucester",),17:("rg319",),21:("kuch1942","kuch1944")}


def build(db, comparison, census, prefix_check, started, completed):
    if datetime.fromisoformat(completed) < datetime.fromisoformat(started):
        raise ValueError("Review end must follow its beginning.")
    pin=ARMY_BULK_SHA256,ARMY_BULK_RECORDS
    if (comparison["payload_sha256"],comparison["source_records_scanned"])!=pin or (
        census["payload_sha256"],census["army_records_audited"],census["source_page"]
    )!=(*pin,260):
        raise ValueError("Use the pinned page 260 comparisons.")
    if tuple(prefix_check[k] for k in (
        "bulk_file_sha256","bulk_records_scanned","source_page","row_start","row_end",
        "eligible_index_rows","waac_printed_prefix_fields_considered","waac_printed_prefix_name_agreements","identity_candidates_total"
    )) != (*pin,260,21,21,1,1,0,0):
        raise ValueError("Recheck Kuch’s narrow printed-prefix diagnostic.")
    compared={a["row"]:a for a in comparison["rows"] if a["page"]==260}
    for r in (3,13,17,23,29,39):
        typ="seven_digit_zero_padded_lead" if r==3 else "exact_eight_digit"
        if (compared[r]["comparison_basis"],compared[r]["matches"])!=(typ,[]):
            raise ValueError(f"Recheck bounded no-match evidence on 260/{r}.")
    kuch=db.execute("""
        SELECT s.source_row_number,p.person_id,p.possible_duplicate_group,s.serial_number_normalized IS NOT NULL,s.rank_raw
        FROM source_records s JOIN person_source_links l USING(source_record_id)
        JOIN person_entities p USING(person_id) WHERE s.source_page=260 AND s.source_row_number IN(21,22) ORDER BY 1
    """).fetchall()
    if len(kuch)!=2 or kuch[0][1]==kuch[1][1] or not kuch[0][2] or kuch[0][2]!=kuch[1][2] or (
        [(r,p,rank) for r,_,_,p,rank in kuch] != [(21,1,None),(22,0,"T/Sgt")]
    ):
        raise ValueError("Recheck both separate Kuch filings and role evidence.")
    rows=db.execute("""
        SELECT s.source_row_number,p.person_id,p.display_name,s.box_number,p.research_attempt_number
        FROM source_records s JOIN person_source_links l USING(source_record_id)
        JOIN person_entities p USING(person_id) WHERE s.source_page=260 AND p.research_status='not_started' ORDER BY 1
    """).fetchall()
    if {r[0] for r in rows}!=CASES.keys():
        raise ValueError("Recheck the remaining page 260 cohort.")
    idx,army,*_=official()
    docs=[
        dict(idx,key=P+"index",stable_url=idx["stable_url"]+"#page=260",archival_identifier="RG 226, Entry A1-224, Boxes 422–423",locator="Printed p. 260"),
        dict(army,key=P+"army",locator="Pinned literal Army census, bounded field and targeted prefix diagnostics"),
        source(P+"patent","https://patentimages.storage.googleapis.com/79/c0/18/ed420486e270e3/US3266545.pdf#page=2",
               "U.S. patent 3,266,545", "John W. Kruissink","United States Patent Office","1966","Image 2, assignee named; only a postwar association",B),
        source(P+"wichita","https://mhgswichita.org/marriage/Kon-Lewe-2.html","Index to marriage affidavits, 1922–1941",None,
               "Midwest Historical and Genealogical Society",None,"Frank N. Kruske line, 1938; no dated occupation",C),
        source(P+"wilkes","https://omeka.wilkes.edu/omeka/files/original/83949a0331ade3f5b7c8bdb1c4b2b719.pdf#page=3",
               "Eleanor Krute, Class of ’49, In Third Peacetime W.A.C. Officer Training Group",None,"The Wilkes College Beacon",None,
               "Image 3; first-person and campus account of wartime civilian OSS service and later classes",C),
        source(P+"alumni","https://omeka.wilkes.edu/omeka/files/original/68132795b58a3d3294bf1d77d3ce2523.pdf#page=10",
               "Wilkes College alumni news",None,"Wilkes University Archives",None,"Image 10; Eleanor E. Krute’s wartime overseas work precedes her Wilkes studies",B),
        source(P+"airforce","https://www.afdw.af.mil/Portals/31/documents/Air%20Force%20Memorial/AFM%20Donor%20List.pdf?ver=ZqAkJsECJXf534p3N9FMMA%3D%3D#page=1860",
               "Air Force Memorial donor roll",None,"Air Force District of Washington",None,"Image 1860, initialized name; not personal evidence of date or prior posting",B),
        source(P+"gloucester","https://ldsgenealogy.com/MA/books/Gloucester-Essex-County-Mass-city-directory-1960-part-28.htm",
               "Gloucester city directory, 1960",None,"Gloucester directory, digital transcription", "1960","Peter J. Ktistes; later employer only, protected personal details withheld",C),
        source(P+"rg319","https://www.archives.gov/iwg/declassified-records/rg-319-army-staff/personal-name-files.html",
               "Army Staff personal name files",None,"National Archives",None,"RG 319 index; Franz Kubin, not a verified match to Frank S. Kubin",B),
        source(P+"kuch1942",CRANFORD+"1942/1942-12-31.pdf#page=1","The Cranford Citizen and Chronicle, December 31, 1942",None,
               "The Cranford Citizen and Chronicle","1942-12-31","Front page; linked to the graded row only",C),
        source(P+"kuch1944",CRANFORD+"1944/1944-10-26.pdf#page=1","The Cranford Citizen and Chronicle, October 26, 1944",None,
               "The Cranford Citizen and Chronicle","1944-10-26","Front page; identifies grade, not the field on the separate ungraded row",C),
    ]
    updates,attempts=[],[]
    for r,pid,name,box,n in rows:
        expected,agree,total,status,query,reason,follow=CASES[r]
        counts=census["counts_by_printed_row"][str(r)]
        if (name,counts.get("middle_agrees",0),sum(counts.values()),n,box)!=(expected,agree,total,0,422 if r<=11 else 423):
            raise ValueError(f"Recheck original row and literal census at 260/{r}.")
        urls=[d["stable_url"] for d in docs if d["key"] in {P+k for k in EXTRAS.get(r,())}]
        follow=f"Box {box}: {follow}"
        updates.append(dict(person_id=pid,identity_status="high_confidence" if r==9 else "ambiguous" if status==I else "unresolved",
            identity_evidence=reason,research_status=status,manual_review_required=True,
            archival_review_priority="high" if status==I else "medium",next_action=follow))
        attempts.append(dict(key=P+f"attempt-{r}",person_id=pid,source_adapter="manual_primary_source_review",attempt_number=1,
            started_at=started,completed_at=completed,query_text=f"Printed p. 260/{r}, Box {box}; index, official Army and discovery: {query}.",
            query_variant_type="archival_research_and_disambiguation",outcome="source_reviewed",sources_reviewed=2+len(urls),
            research_notes=reason+(" Reviewed: "+"; ".join(urls)+"." if urls else ""),rejection_reasons=reason,
            next_action=follow,research_agent_version=P+"v1"))
    return dict(bundle_version=P+"v1",reviewer="Before OSS: page 260 independent archival and namesake referrals",
                sources=[dict(d,access_date=DATE) for d in docs],person_updates=updates,research_attempts=attempts)


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    for k in ("database","comparison","name-census","prefix-check"):
        p.add_argument("--"+k,type=Path,required=True)
    p.add_argument("--started",required=True)
    p.add_argument("--completed",required=True)
    a=p.parse_args()
    with closing(sqlite3.connect(a.database.resolve().as_uri()+"?mode=ro&immutable=1",uri=True)) as db:
        b=build(db,*(json.loads(p.read_text()) for p in (a.comparison,a.name_census,a.prefix_check)),a.started,a.completed)
    EvidenceBundle.model_validate(b)
    OUT.write_text(json.dumps(b,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
