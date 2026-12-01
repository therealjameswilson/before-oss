"""Save individual page 259 referrals without transferring namesake claims."""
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

P = "b1169-p259-close-"
OUT = ROOT / "research/evidence-page259-closeout_batch-1169_2026-11-30.json"
R,I = "requires_archival_review","needs_identity_review"
# Each row is individually reviewed; a search result or census alone is not verification.
CASES = {
    1: ("Karl F Kreisser",0,0,R,"Karl F. Kreisser, Carl Kreisser, Kreiser and signed wartime variants",
        "No bounded zero-padded field hit or literal Army hit. German archival discovery identifies similarly spelled but differently named people; this does not establish the index identity or an earlier role.",
        "Confirm the original short field, names, branch and immediate predecessor from the signed folder."),
    4: ("Edward K Kreml",0,0,R,"Edward K. Kreml, Edward Kreml, military rosters and earlier work",
        "The literal census offers no Army hit and the printed protected field is not eligible for the bounded eight-digit or zero-padded rule. Wartime discovery yields no independently corroborated candidate.",
        "Check what the printed field denotes and full middle name; search dated earlier affiliations in a confirmed locality."),
    5: ("Emil C Krempasky",1,1,I,"Emil C. Krempasky, Emil Krempasky, veteran notices and school dates",
        "One literal Army entrant agrees on C. without a comparable protected field on the source row. Later exact-name cemetery and bare biographical indexes cannot prove the filing’s Army dates, education or prior work. The differently initialized Emil P. is not this match.",
        "Seek signed service dates, age and locality in the unnumbered filing before attaching an Army or local candidate."),
    6: ("Vona G Kressly",0,0,R,"Vona G. Kressly, Vona Kressly, institutional, press and earlier occupation search",
        "No literal Army result and no institutional or period employment source verified for this initialized name. Similar spellings do not corroborate the filing.",
        "Check the full names and earlier locality, and whether the appointment was military or civilian, in signed papers."),
    8: ("Donald J Kreuter",0,1,I,"Donald J. Kreuter, Donald Kreuter, period city directories and service records",
        "The single literal Army candidate omits middle information needed to connect J. The Fort Snelling veteran Donald Laverne has different middle data, and a modern exact-initial candidate was born after the war.",
        "Verify full middle name, prewar locality and federal or branch connection before adopting any directory entry."),
    9: ("Andrew R Kreutz",0,0,I,"Andrew R. Kreutz, Andrew Kreutz and Andreas variants; dated employment and branch",
        "Neither the bounded field comparison nor literal Army census yielded a hit. A later grave-directory name does not establish the filed identity or a prior posting.",
        "Compare original field and full middle name with service, local press and prewar employment applications."),
    11: ("Eleanor C Kribben",0,0,R,"Eleanor C. Kribben, Eleanor Kribben and name variants in institutional memorials",
        "A similarly named institutional memorial does not establish the same person, an earlier appointment or a date of OSS work. The Army name comparison offers no additional evidence.",
        "Check full maiden or alternative names, appointment date and prewar local or institutional records."),
    12: ("Joseph R Krichena",0,0,I,"Joseph R. Krichena, Joseph Krichena, veteran and occupational records",
        "Both bounded Army comparisons failed to find a matching entry. An uninitialized locality or later family notice does not corroborate the indexed middle initial or wartime service. No family's employer is attributed to him.",
        "Check the signed middle name and field against the personnel and separation papers, then locate earlier pay or work records."),
    13: ("Anita G Krickman",0,0,R,"Anita G. Krickman, Anita Krickman and surname alternatives before 1946",
        "Variant and occupational searches uncovered no dated evidence tying the initialized person to an institution. Later unmatched notices and similar surnames do not establish employment.",
        "Establish the full signed name, earlier locality, and whether the index surname was in use before the war."),
    14: ("Sly Krickovich",0,0,R,"Sly Krickovich, Sylvester Krickovich, Krikovich and orthographic variants",
        "The printed given name is Sly; the seven-digit zero-padded comparison and literal census returned no result. Sylvester is a search hypothesis only. Similar names from other wartime sources cannot be assigned here.",
        "Recheck the original name and field, branch and locality using signed OSS and external military records."),
    16: ("Robert I Krider",0,5,I,"Robert I. Krider, Robert Krider, name-similar institutional and Army candidates",
        "Four of five Army candidates have other initials; one lacks middle data. A Marine filing for Robert A. and a later institutional mention of Robert I. do not establish the identified earlier military or work path.",
        "Obtain full names, prior residence at country or city level, service and exact pre-OSS appointment."),
    19: ("George Kriegman",0,0,I,"George Kriegman, exact-name wartime clinical articles, Army and earlier occupation",
        "The exact distinctive name appears on a 1944 article and later professional papers. A scholarly byline does not establish earlier employment or the OSS connection. Neither literal Army nor short-field comparison yielded a hit.",
        "Verify full names and department or unit on signed papers, then determine sequence relative to the 1944 publication."),
    21: ("Shirley E Kripke",0,0,R,"Shirley E. Kripke, Shirley Kripke, wartime institutional and period occupation",
        "Neither the literal Army comparison nor the institutional and employment searches identified a dated role tied to the initialized filing. Similar family names from later notices provide no link.",
        "Recover full names, earlier locality and appointing agency; verify a separate dated civil or military record."),
    24: ("Elizabeth Krishna",0,1,I,"Elizabeth Krishna and name variants; numbered original filing, wartime directories and institutions",
        "This is the original filing with a protected field. It is outside the bounded Army comparison rule; the literal Army name count does not connect it to either OSS folder. A later Oxford memorial is for someone born too late for WWII service.",
        "Pull both Box 421 entries; compare full names, field type, appointment and earlier locality without assuming duplication."),
    25: ("Elizabeth Krishna",0,1,I,"Elizabeth Krishna and name variants; separate unnumbered filing and institutional candidates",
        "This separate original row has no comparable protected field. The matching printed name and box cannot establish that the two dossiers are the same person; the later Oxford namesake is excluded by date.",
        "Check signed records for each filing and whether one is an alternate filing. No occupational findings transfer between them."),
    26: ("Einar M Kristiansen",0,0,I,"Einar M. Kristiansen, Einar Kristiansen and Christiansen; Norwegian wartime sources",
        "Neither Army comparison yielded a matching entry. Norwegian maritime results contain an uninitialized Einar, not a corroborated match to M. Do not apply records from the separately indexed Randolf M. Kristiansen.",
        "Verify the field, full middle name, country and date of service; compare signed assignment records to the Norwegian register."),
    31: ("John J Krizek Jr.",0,1,I,"John J. Krizek Jr., John J. Krizek, John Krizek and Křížek variants",
        "No bounded eight-digit match. The only literal Army record has different middle data. Remembrance and burial results with incomplete initials cannot establish the Jr. filing or its earlier role.",
        "Seek full middle name, suffix and original service and locality from the signed application and orders."),
    32: ("Thomas A Krock",0,0,R,"Thomas A. Krock, Thomas A. P. Krock, wartime OSS, U.S. Army and earlier press",
        "A 1949 contemporary news item places Thomas Krock in OSS during the war, and Ford Library correspondence agrees on a longer initialized name and officer title. The cited public-relations career is described after the war. Available reports on the Spanish Civil War do not identify his unit and dates sufficiently for acceptance here.",
        "Find dated prewar military and civilian entries from the signed employment history; do not assign a parent’s journalism or the postwar consultancy."),
    33: ("Alexander Y Kroff",0,0,I,"Alexander Y. Kroff, Alexander Kroff, surname and middle-initial variants, military and bibliographic evidence",
        "The bounded protected-field and literal Army comparisons returned no hit. A later copyright or publishing name is not a first OSS date, proof of earlier authorship or employer evidence.",
        "Check the printed field, middle name and original appointment history before considering later bibliographic references."),
    35: ("Francis J Krolikowski",0,0,R,"Francis J. Krolikowski, Francis Krolikowski, Krolikowsky and Królikowski wartime records",
        "Neither Army comparison identifies an entrant, and period notices for other initialized Krolikowskis do not establish J. or an earlier job or unit.",
        "Verify original field type, spelling and full names; seek the dated civilian or military work history in the file."),
    36: ("Werner Kronenberg",0,1,I,"Werner Kronenberg, Werner Cronenberg, corporal, wartime service and employment",
        "The exact bounded field returned no hit. A sole literal Army candidate with no middle information on the OSS line cannot be accepted by name alone. Later German educational biographies did not bridge the rank or wartime chronology.",
        "Obtain rank promotion or first duty orders and independently confirm protected fields and earlier work."),
    40: ("Richard F Krouse",0,2,I,"Richard F. Krouse, Richard Krouse, Krause spelling and wartime first lieutenant rosters",
        "Both literal Army candidates have different middle data. Initials in contemporary county and unit lists or visually similar Krouse/Krause names do not establish this first lieutenant’s assignment.",
        "Check the first commission and assignment with an independent unit or appointment record and recover any earlier civilian position."),
    43: ("Francis S Kruckosky",0,1,I,"Francis S. Kruckosky, Francis Kruckosky, Francis J. comparison, wartime work",
        "The only literal Army entrant has different middle data. The neighboring Francis J. Kruckosky’s exact comparison does not supply a driving classification for the unnumbered S. row.",
        "Request the original S. and J. folders and compare the full middle names and independent identifiers before considering a merge."),
}

EXTRAS={8:("snelling",),19:("article",),24:("oxford",),25:("oxford",),26:("norway",),32:("1949","ford")}


def build(db, comparison, census, started, completed):
    if datetime.fromisoformat(completed) < datetime.fromisoformat(started):
        raise ValueError("Review end must follow its beginning.")
    pin=ARMY_BULK_SHA256,ARMY_BULK_RECORDS
    if (comparison["payload_sha256"],comparison["source_records_scanned"])!=pin or (
        census["payload_sha256"],census["army_records_audited"],census["source_page"]
    )!=(*pin,259):
        raise ValueError("Use the page 259 pinned records.")
    compared={x["row"]:x for x in comparison["rows"] if x["page"]==259}
    for r in (1,9,12,14,19,26,31,33,35,36):
        basis="seven_digit_zero_padded_lead" if r in (1,14,19) else "exact_eight_digit"
        if (compared[r]["comparison_basis"],compared[r]["matches"]) != (basis,[]):
            raise ValueError(f"Recheck bounded comparison for p. 259/{r}.")
    duplicate=db.execute("""
        SELECT s.source_row_number,p.person_id,p.possible_duplicate_group,s.serial_number_normalized IS NOT NULL
        FROM source_records s JOIN person_source_links l USING(source_record_id)
        JOIN person_entities p USING(person_id) WHERE s.source_page=259 AND s.source_row_number IN(24,25) ORDER BY 1
    """).fetchall()
    if len(duplicate)!=2 or duplicate[0][1]==duplicate[1][1] or not duplicate[0][2] or duplicate[0][2]!=duplicate[1][2] or (
        [(d[0],d[3]) for d in duplicate] != [(24,1),(25,0)]
    ):
        raise ValueError("Revalidate both Elizabeth Krishna filings.")
    rows=db.execute("""
        SELECT s.source_row_number,p.person_id,p.display_name,s.box_number,p.research_attempt_number
        FROM source_records s JOIN person_source_links l USING(source_record_id)
        JOIN person_entities p USING(person_id) WHERE s.source_page=259 AND p.research_status='not_started' ORDER BY 1
    """).fetchall()
    if {r[0] for r in rows}!=CASES.keys():
        raise ValueError("Check the remaining first-review cohort.")
    idx,army,*_=official()
    docs=[
        dict(idx,key=P+"index",stable_url=idx["stable_url"]+"#page=259",archival_identifier="RG 226, Entry A1-224, Boxes 420–422",locator="Printed p. 259"),
        dict(army,key=P+"army",locator="Pinned literal Army census and bounded protected field comparison; no values public"),
        source(P+"snelling","https://www.interment.net/data/us/mn/hennepin/ftsnelling/fort-snelling-kremen-ksilander.htm",
               "Fort Snelling National Cemetery transcription",None,"Interment.net",None,"Donald Laverne Kreuter, a candidate with nonmatching middle information",C),
        source(P+"article","https://doi.org/10.1111/j.1939-0025.1944.tb04875.x","Intelligence Level and Psychotherapy with Problem Children",
               "George Kriegman and Josephine R. Hansen","American Journal of Orthopsychiatry","1944","Byline only; no inference of work before OSS from the publication",C),
        source(P+"oxford","https://www.lmh.ox.ac.uk/sites/default/files/documents/2023-10/LMH%20The%20Brown%20Book%202023%20-%20Accessible.pdf#page=74",
               "The Brown Book: In Memoriam",None,"Lady Margaret Hall, Oxford","2023","PDF image 74, different Elizabeth Krishna identified by a 1937 birth",B),
        source(P+"norway","https://krigsseilerregisteret.no/no/sok?page=54&q=Alf+Kristiansen","Krigsseilerregisteret, name register browse",None,
               "Norwegian War Sailor Register",None,"Einar Kristiansen listed without the matching middle initial; lead only",B),
        source(P+"1949","https://files.core.ac.uk/download/pdf/232831625.pdf#page=3","Arkansas Baptist, 4 August 1949: An Object Lesson",
               "Religious News Service","Arkansas Baptist, preserved by Ouachita Baptist University","1949-08-04",
               "Printed p. 2; wartime OSS role and public-relations occupation as described in 1949",C),
        source(P+"ford","https://www.fordlibrarymuseum.gov/sites/default/files/pdf_documents/library/document/0442/121641632.pdf#page=3",
               "Krock, Thomas A. P.",None,"Gerald R. Ford Presidential Library",None,"PDF image 3, later correspondence; expanded initialized name and colonel title",B),
    ]
    updates,attempts=[],[]
    for r,pid,name,box,n in rows:
        expected,agree,total,status,query,reason,follow=CASES[r]
        count=census["counts_by_printed_row"][str(r)]
        if (name,count.get("middle_agrees",0),sum(count.values()),n,box)!=(expected,agree,total,0,420 if r<=15 else 421 if r<=36 else 422):
            raise ValueError(f"Revalidate printed row and name census at p. 259/{r}.")
        urls=[d["stable_url"] for d in docs if d["key"] in {P+k for k in EXTRAS.get(r,())}]
        follow=f"Box {box}: {follow}"
        updates.append(dict(person_id=pid,identity_status="high_confidence" if r==32 else "ambiguous" if status==I else "unresolved",
            identity_evidence=reason,research_status=status,manual_review_required=True,
            archival_review_priority="high" if status==I else "medium",next_action=follow))
        attempts.append(dict(key=P+f"attempt-{r}",person_id=pid,source_adapter="manual_primary_source_review",
            attempt_number=1,started_at=started,completed_at=completed,query_text=f"Printed p. 259/{r}, Box {box}; index, pinned Army and discovery: {query}.",
            query_variant_type="archival_research_and_disambiguation",outcome="source_reviewed",sources_reviewed=2+len(urls),
            research_notes=reason+(" Reviewed: "+"; ".join(urls)+"." if urls else ""),rejection_reasons=reason,
            next_action=follow,research_agent_version=P+"v1"))
    return dict(bundle_version=P+"v1",reviewer="Before OSS: independent page 259 archival referrals and duplicate safeguards",
                sources=[dict(d,access_date=DATE) for d in docs],person_updates=updates,research_attempts=attempts)


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    for k in ("database","comparison","name-census"):
        p.add_argument("--"+k,type=Path,required=True)
    p.add_argument("--started",required=True)
    p.add_argument("--completed",required=True)
    a=p.parse_args()
    with closing(sqlite3.connect(a.database.resolve().as_uri()+"?mode=ro&immutable=1",uri=True)) as db:
        b=build(db,json.loads(a.comparison.read_text()),json.loads(a.name_census.read_text()),a.started,a.completed)
    EvidenceBundle.model_validate(b)
    OUT.write_text(json.dumps(b,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
