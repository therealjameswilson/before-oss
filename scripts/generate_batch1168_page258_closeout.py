"""Checkpoint the remaining reviewed p. 258 records and guarded archival referrals."""
import argparse
from contextlib import closing
from datetime import datetime
import json
from pathlib import Path
import sqlite3

from oss_research.evidence import EvidenceBundle
from oss_research.sources.army_bulk import ARMY_BULK_RECORDS, ARMY_BULK_SHA256
from scripts.generate_batch1064_opening_bundle import B, ROOT, source
from scripts.generate_batch1138_page228_army import C, DATE
from scripts.generate_batch1168_page258_documentary import P, documentary

OUT = ROOT / "research/evidence-page258-closeout_batch-1168_2026-11-30.json"
I, R = "needs_identity_review", "requires_archival_review"
# Row => indexed rendering, (agreeing initialized names, literal names), status, search, finding, next step.
CASES = {
    2: ("Rudolph R Kozisek", (0,0), R, "Rudolph R. Kozisek, Rudolph Kozisek, Greek battalion and prior service",
        "The Greek operational roster and group commemoration establish wartime OSS context. The association between the 122nd and the OSS unit does not establish Kozisek's individual prior assignment; the airborne lead concerns discharge, not entry. The bounded Army comparison found no match.",
        "Compare signed individual assignment dates with the 122nd Infantry Battalion muster rolls and earlier civilian work."),
    3: ("Alfred Kozlik", (0,1), I, "Alfred Kozlik, Alfred F. Kozlik, Kozlík and earlier work",
        "The one Army literal-name entry cannot be separated from namesakes using the uninitialized index line. The biography of Austrian social scientist Adolf Kozlik is for a different given name.",
        "Recover full given names, any service number, and an earlier place of residence or appointment."),
    4: ("Henry S Kozlowski", (0,17), I, "Henry S. Kozlowski, Henry Kozlowski and H. S. Koslowski in the Greek roster",
        "The exact Army field gave no match; none of 17 literal first-and-last-name candidates has an agreeing middle initial in the available Army file. The similarly initialized OSS Greek entry spells the surname differently and does not by itself establish the earlier assignment.",
        "Cross-check original signed assignment and full middle name; keep this row separate from John A. Koslowski."),
    5: ("Edward L Kozubal", (0,0), I, "Edward L. Kozubal, Edward Kozubal, service indices and dated institutional sources",
        "Neither a wartime military discovery index without the underlying record nor a later college-listing candidate establishes earlier work or identity. The official literal comparison found no hit.",
        "Seek the unnumbered file's signature, branch and earlier locality, then obtain the underlying military or school record."),
    6: ("Frank Krababac", (0,0), R, "Frank and Francis Krababac, surname variants, wartime units and period directories",
        "The official literal search yielded no hit. Orthographically similar discovery results did not connect this spelling to a dated pre-OSS job or unit.",
        "Verify original spelling and reported earlier place, citizenship and military or civilian path on the signed papers."),
    8: ("William H Kraemer Jr.", (2,9), I, "William H. Kraemer Jr., William H. Kraemer, Kramer and Cremer alternatives",
        "Two of nine literal Army names agree on H.; names and initials alone do not determine the Jr. filing. The spelling alternatives can add unrelated people, not independent identifiers.",
        "Verify suffix, full middle name and earlier locality or posting before taking either Army candidate forward."),
    9: ("Ann V Krafft", (0,0), R, "Ann V. Krafft, Ann Krafft, Anne and Anna variants, wartime institution and earlier work",
        "No literal Army name or period institutional result with a verifiable link to the initialized index line. The Kraft variant is a search alias, not a correction or identity match.",
        "Find full middle name, any earlier surname, and signed appointment or civilian work history."),
    15: ("Bauer E Kramer", (0,0), R, "Bauer E. Kramer, Bauer Kramer, Kraemer and reversed given-name searches",
        "The literal Army comparison gave no result. Matches treating Bauer as the surname or substituting a different given name did not establish the index identity or dated work.",
        "Verify the signed given names and initials, appointment chronology and earlier geographic clues."),
    17: ("Ellsworth R Kramer", (0,0), R, "Ellsworth R. Kramer, Ellsworth Kramer, Kraemer and wartime service",
        "Neither the literal Army census nor variant military or occupational discovery produced an inspected source linking this name to an earlier employer or posting.",
        "Request signed application, previous locality and actual full middle name before checking branch and prewar directories."),
    20: ("Sidney Kramer", (0,16), I, "Sidney and Sydney Kramer, publishing, biographies and wartime service",
        "Sixteen literal Army names cannot identify the uninitialized filing. Publishing history names a Sidney Kramer in the later paperback business, but does not establish his OSS identity or earliest wartime chronology.",
        "Recover middle names, earlier locality and at least one independently recorded service or appointment identifier before evaluating the publishing lead."),
    21: ("Walter Kramer", (0,29), I, "Walter Kramer and Kraemer variants, Army and exact wartime or employment sources",
        "The bounded exact Army field returned no match; twenty-nine literal candidates cannot be narrowed using middle data absent from the index. An employer cannot be adopted from any of these names alone.",
        "Check the protected field type and branch; require full names and an independently dated prior assignment or occupation."),
    22: ("Steve Kranik", (0,1), I, "Steve and Stephen Kranik, Krainik and Kranick variants; Army short field and prior occupation",
        "A sole Army name agrees only on a zero-padded interpretation of the shorter printed field. The printed field is not an exact eight-digit comparison. A juvenile novel about the Nautilus and later bare name results are not identity or military evidence.",
        "Check the field on signed Army or personnel papers and confirm branch and date before decoding any civilian occupation or calling the 1939 Army lead a match."),
    25: ("Walter M Kranzier", (0,0), R, "Walter M. Kranzier, Walter Kranzier, and Krantzier or Kranzler variants",
        "No literal Army entry or independently linked wartime or earlier work document. Similar surnames alone cannot identify the indexed person.",
        "Verify the original surname and middle name against the signed file, then search in a confirmed locality."),
    27: ("Lyle U Krasin", (1,1), I, "Lyle U. Krasin, Lyle Krasin and wartime scrapbook variant",
        "The literal Army result agrees on U. but there is no comparable protected field on the index line. The public library's wartime scrapbook index prints Lyle V., which may be an error but cannot be treated as proof.",
        "Check the original scrapbook item and prior locality against the signed OSS file before accepting the U. enlistment record."),
    29: ("Anton C Krasovec", (1,1), I, "Anton C. Krasovec, Anton Krasovec, wartime military and engineering directories",
        "One literal Army name agrees on C. without a protected field on the index line. The Army Air Forces cemetery entry and 1960 radio engineering directory do not link the candidate to the OSS filing or date the engineer's work before it.",
        "Verify full names and first Army Air Forces and OSS orders. Do not assign the later electronics position or employers in adjacent directory entries."),
    33: ("Gusteve J Krause", (0,0), R, "Gusteve J. Krause, Gustave J. Krause, and Gustav Krause with major and Army register terms",
        "The printed spelling is Gusteve. The short field is outside the exact comparison rule; literal Army entries and variant officer leads do not establish the branch or a prior posting.",
        "Recover the officer's commission or appointment and verify the printed name and short field against signed papers."),
    34: ("Paul L Krauss", (0,3), I, "Paul L. Krauss and Paul L. Kraus, adjacent row, branch and earlier occupational evidence",
        "No agreeing middle initial among the three literal double-s Army candidates. The single-s indexed record has its own exact Army link; that does not justify transferring its work classification to this unnumbered row.",
        "Request both Box 419 filings; compare signatures, earlier history and service identifiers before any identity merge."),
    38: ("Gustave Kravtzoff", (0,0), I, "Gustave Kravtzoff, Kravtzov, Kravtsov and proposed Gustave Kraft alias",
        "A transcription points to a British Special Operations Executive group file, HS 9/862, with a candidate alias. The underlying item was not accessible in this review; the date range is a file range, not a personally dated assignment.",
        "Retrieve UK National Archives HS 9/862 and Box 420; compare signatures, aliases, earlier work and dates without merging separately indexed Kraft entries."),
    39: ("Rudolph E Krazalkovich", (1,1), I, "Rudolph E. and Rudolf Krazalkovich spellings, wartime and burial records",
        "One literal Army entry agrees on E. Army burial transcription agrees with the unusual name, but the prefixed printed field was not an exact enlistment comparison. No independent record established the earlier posting or paid work.",
        "Compare the protected field, full middle name and effective first assignment against signed personnel and separation papers."),
    41: ("Hanna P Krebs", (0,0), I, "Hanna P. Krebs, Hanna Krebs, Packer finding aid and wartime Metraux report",
        "An archival citation identifies Hanna Krebs as co-author of a July 1944 German morale study; it does not specify P. or a first OSS date. A school biographical-file finding aid does not prove attendance or employment. A modern activist is not assigned this wartime history.",
        "Consult RG 243, Entry 6, Box 586, Folder 64b t (1)1 and the Packer file; compare appointment chronology and earlier own work with Box 420."),
    43: ("Hilda S Krech", (0,0), I, "Hilda S. Krech, Hilda Sidney Krech and Gruenberg in the Library of Congress and press",
        "The Gruenberg papers and obituary identify a writer, but published books and later civic roles do not establish the work preceding her first OSS date. File headings and a relative's employment are not her employment.",
        "Compare signed earlier application and dated manuscript or appointment records; do not substitute a relative's wartime career."),
    46: ("Bertrsm R Kreis", (0,0), R, "Bertrsm R. Kreis as printed, Bertram R. Kreis and Bert Kreis alternatives",
        "The source image confirms the unusual printed spelling Bertrsm. The exact Army field and literal name census yielded no hit. Bertram is a search variant and has not been verified as a correction or an employer link.",
        "Request a signed name, protected field confirmation, date of appointment and previous role from the original dossier."),
}

EXTRAS = {2:("greek","monument"), 4:("greek",), 27:("scrapbook",), 29:("electronics","burials"),
          41:("packer","dafinger"),43:("gruenberg","krech-obit")}


def build(db, comparison, census, started, completed):
    if datetime.fromisoformat(completed) < datetime.fromisoformat(started):
        raise ValueError("Review end must follow its beginning.")
    pin = ARMY_BULK_SHA256, ARMY_BULK_RECORDS
    if (comparison["payload_sha256"],comparison["source_records_scanned"]) != pin or (
        census["payload_sha256"], census["army_records_audited"], census["source_page"]
    ) != (*pin,258):
        raise ValueError("Use the pinned page 258 comparisons.")
    compared = {r["row"]:r for r in comparison["rows"] if r["page"]==258}
    for r in (2,4,21,23,28,46):
        if (compared[r]["comparison_basis"],compared[r]["matches"]) != ("exact_eight_digit",[]):
            raise ValueError(f"Recheck negative exact comparison on 258/{r}.")
    k = compared[22]
    if (k["comparison_basis"],tuple(m["name_alignment"] for m in k["matches"])) != ("seven_digit_zero_padded_lead",("name_agrees",)):
        raise ValueError("Recheck the short-field candidate on 258/22.")
    rows = db.execute("""
        SELECT s.source_row_number,p.person_id,p.display_name,s.box_number,p.research_attempt_number
        FROM source_records s JOIN person_source_links l USING(source_record_id)
        JOIN person_entities p USING(person_id) WHERE s.source_page=258 AND p.research_status='not_started' ORDER BY 1
    """).fetchall()
    if {r[0] for r in rows} != {*CASES,23,28}:
        raise ValueError("Recheck the first-review cohort on p. 258.")
    b = documentary(db, started, completed)
    other_docs = [
        source(P+"greek","https://ossog.info/personnel.html","OSS Operational Groups personnel",None,"OSS Operational Groups roster",None,
               "Greek personnel section, Kozisek and variant Koslowski; assignment context only",C),
        source(P+"monument","https://uswarmemorials.org/html/monument_details.php?MemID=1865&SiteID=1414&file=monument_details.php&page=2",
               "Greek Operational Group memorial",None,"American War Memorials Overseas",None,"Roster and description of the 122nd Infantry Battalion connection; not individual transfer evidence",C),
        source(P+"scrapbook","https://www.mcmillanlibrary.org/history/elsies-scrapbook-index","Elsie’s World War II Scrapbook: index",None,
               "McMillan Memorial Library",None,"Index under Krasin; middle initial appears as V., not U.",B),
        source(P+"electronics","https://w140.com/tekwiki/images/e/ec/IRE-Directory-1960-Members.pdf#page=265",
               "IRE Directory of Members, 1960","Institute of Radio Engineers","Institute of Radio Engineers, digital copy at TekWiki","1960",
               "Printed p. 254, Anton C. Krasovec; postwar career only",C),
        source(P+"burials","https://www.interment.net/united-states/illinois/veterans-burials/records.php?page=1365&sort=za",
               "Veterans buried in Illinois cemeteries, data transcription",None,"Interment.net",None,"Anton C. Krasovec; Army Air Forces veteran, earlier chronology not shown",C),
        source(P+"packer","https://findingaids.library.nyu.edu/cbh/arms_2014_019_packer/all/","Packer Collegiate Institute records: finding aid",None,
               "Center for Brooklyn History",None,"Box 163, Folder 15; name in individual file descriptions, no date of attendance inferred",B),
        source(P+"dafinger","https://opus.bibliothek.uni-augsburg.de/opus4/frontdoor/deliver/index/docId/79105/file/Dafinger%2B9783515126601.pdf#page=60",
               "Die Lehren des Luftkriegs","Sophia Dafinger","Franz Steiner Verlag","2020","PDF image 60, printed p. 58, note 110; citation to 1944 report, not personnel appointment",C),
        source(P+"gruenberg","https://findingaids.loc.gov/exist_collections/ead3pdf/mss/2016/ms016068.pdf#page=21",
               "Benjamin C. Gruenberg and Sidonie Matsner Gruenberg Papers",None,"Library of Congress Manuscript Division",None,
               "Image 21, Writings File; Box 122, Hilda Sidney Krech",B),
        source(P+"krech-obit","https://www.sfgate.com/bayarea/article/hilda-krech-dies-wrote-several-books-3213972.php",
               "Hilda Krech dies – wrote several books","David Perlman","San Francisco Chronicle","2009-10-16","Career biography; not a dated OSS appointment or pre-OSS employment record",C),
    ]
    b["sources"].extend(dict(d,access_date=DATE) for d in other_docs)
    for r,pid,name,box,prior in rows:
        if r not in CASES:
            continue
        expected, counts, status, query, why, follow = CASES[r]
        actual = census["counts_by_printed_row"][str(r)]
        if (name,(actual.get("middle_agrees",0),sum(actual.values())),prior,box) != (
            expected,counts,0,418 if r<=5 else 419 if r<=36 else 420
        ):
            raise ValueError(f"Recheck printed row and census at 258/{r}.")
        keys = {P+d for d in EXTRAS.get(r,())}
        urls = [d["stable_url"] for d in other_docs if d["key"] in keys]
        action = f"Box {box}: {follow}"
        b["person_updates"].append(dict(person_id=pid,identity_status="high_confidence" if r==2 else "ambiguous" if status==I else "unresolved",
            identity_evidence=why,research_status=status,manual_review_required=True,
            archival_review_priority="high" if status==I else "medium",next_action=action))
        b["research_attempts"].append(dict(key=P+f"attempt-{r}",person_id=pid,source_adapter="manual_primary_source_review",
            attempt_number=1,started_at=started,completed_at=completed,
            query_text=f"Printed 258/{r}, Box {box}; index and pinned Army data, plus discovery: {query}.",
            query_variant_type="archival_research_and_disambiguation",outcome="source_reviewed",sources_reviewed=2+len(urls),
            research_notes=why+(" Reviewed: "+"; ".join(urls)+"." if urls else ""),
            rejection_reasons=why,next_action=action,research_agent_version=P+"v1"))
    return b


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    for k in ("database","comparison","name-census"):
        p.add_argument("--"+k,type=Path,required=True)
    p.add_argument("--started",required=True)
    p.add_argument("--completed",required=True)
    a = p.parse_args()
    with closing(sqlite3.connect(a.database.resolve().as_uri()+"?mode=ro&immutable=1",uri=True)) as db:
        b = build(db,json.loads(a.comparison.read_text()),json.loads(a.name_census.read_text()),a.started,a.completed)
    EvidenceBundle.model_validate(b)
    OUT.write_text(json.dumps(b,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
