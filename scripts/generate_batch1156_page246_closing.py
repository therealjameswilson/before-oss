"""Checkpoint the remaining individual first reviews on printed page 246."""
import argparse
from contextlib import closing
import json
from pathlib import Path
import sqlite3

from oss_research.evidence import EvidenceBundle
from oss_research.sources.army_bulk import ARMY_BULK_RECORDS, ARMY_BULK_SHA256
from scripts.generate_batch1064_opening_bundle import ROOT
from scripts.generate_batch1138_page228_army import DATE

P = "b1156-p246-closing-"
OUT = ROOT / "research/evidence-page246-closing_batch-1156_2026-11-30.json"
I, R = "needs_identity_review", "requires_archival_review"
BETTY, MARIAN = "p246-betty-kennedy-b617", "p246-marian-marion-kennedy-b617"
SOURCES = {
    "ny": ("https://museum.dmna.ny.gov/unit-history/conflict/world-war-2-1939-1945/"
           "27th-infantry-division-world-war-two/27th-infantry-division-world-war-two-men-who-were-federalized-1940/"
           "27th-infantry-division-world-war-two-men-who-were-federalized-1940-last-names-beginning-k"),
    "fla": "https://www.floridamemory.com/items/show/210491",
    "post": "https://www.washingtonpost.com/archive/local/2004/07/02/john-b-kenkel-washington-l/ea0e711e-cb6d-4029-8ff8-ba7573fa91bf/",
    "bar": "https://www.fcba.org/wp-content/uploads/2023/01/fcba_news_aug_04-1.pdf#page=4",
    "yale": "https://ead-pdfs.library.yale.edu/4169.pdf#page=4",
    "china": "https://www.wsproject.org/archive/reference/profiles/kennedy.html",
}
DISCOVERY_ONLY = {
    10: ("Portal to Texas History scrapbook, 1934–1946 (record metapth836156); item not inspected in this review. "
         "The surfaced material and contemporary magazine leads do not identify the OSS row: "
         "https://texashistory.unt.edu/ark:/67531/metapth836156/"),
    37: ("Library of Congress photograph description names Marion Kennedy, but item access/context did not establish an OSS "
         "identity or employment in this review: https://www.loc.gov/item/2014699861/"),
}
# Actual reviewed names, dated discovery routes, exclusions and pull-list actions.
# The numeric census fields are total given/surname hits and agreeing initials.
CASES = {
    2: ("Jane L Kemon",0,0,R,"Jane L. Kemon and Jane Kemon; period directory and occupational discovery",
        "The pinned Army corpus has no same given-name and surname entry. Modern or surname-only discovery does not identify Jane L. or an attributable wartime workplace.",
        "Read the signed name and office or locality in Box 398 before choosing an historical directory.",(),0),
    3: ("Clinton C Kemp",2,1,I,"Clinton C. Kemp; wartime service discovery and mobilization roll",
        "One of two Army entries agrees with C. The short printed value is not an exact Army comparison, and the New York roll’s Kemp entries do not supply this person’s branch or a workplace.",
        "Identify the field’s original label and independently compare C., unit or location in Box 398.",("ny",),0),
    4: ("Harold S Kemp",12,0,I,"Harold S. Kemp; WWII Army, occupation and contemporary historical discovery",
        "Eleven Army entries have a different initial, one omits it, and none agrees with S. The New York Kemp roll does not corroborate this initialized entry.",
        "Check the full S. and service branch or an earlier workplace in Box 398 before adding a vital or work record.",("ny",),0),
    5: ("Marcella Kemp",0,0,R,"Marcella Kemp; wartime newspaper, archive and occupational discovery",
        "No Army name hit, and retrieved newspaper or archive discovery does not supply this name with a wartime employer or an independent OSS identifier.",
        "Request the original name, hiring office and any variant surname in Box 398, then review the corresponding local record.",(),0),
    8: ("Billie Kemper",0,0,R,"Billie Kemper; historical newspaper, civilian work and official archive discovery",
        "No exact Army name hit or attributable dated job. Billie is retained as printed; William, Billy, and Kemp family namesakes are not identities for this entry.",
        "Compare the signed given name, any recorded expansion, and wartime office in Box 398.",(),0),
    10: ("Mary J Kempner",0,0,I,"Mary J. Kempner and Mary Jean/Jeane Kempner; Portal to Texas History scrapbook and wartime magazine discovery",
        "Archival discovery identifies a possible Mary Jean/Jeane namesake but not a same-person OSS document. A scrapbook catalog title or a magazine hit establishes neither a payroll job nor the filing’s identity. No Army name hit.",
        "Compare the full J., prior employer or duty office in Box 398 with the identified archival scrapbook. Do not infer that a photographed or mentioned person worked for the publisher.",(),0),
    11: ("Henry M Kendall",7,0,I,"Henry M. Kendall; WWII occupation and military discovery; compare Henry names and the other Kendall filings",
        "The seven Army given/surname results use other initials. General wartime sources did not link the printed Henry M. to a named office or employer.",
        "Verify M., locality and original appointment or prior employer in Box 399.",(),0),
    12: ("Sherman Kendall",0,0,R,"Sherman Kendall; period Army, directories, employer and official archive discovery",
        "No Army given-name and surname hit, and broad wartime references to people named Kendall do not corroborate this unnumbered filing.",
        "Use the original name, locality or employer from Box 399 to narrow the period searches.",(),0),
    14: ("Odis G Kendrick Jr.",1,1,I,"Odis G. Kendrick Jr. and Odis Gilben Kendrick; Florida Memory WWI record and WWII Army-register discovery",
        "The one Army G. entry omits Jr. Florida Memory documents an Odis Gilben Kendrick in its World War I collection, without an independent bridge to this Junior. The short printed field is not an exact Army comparison.",
        "Inspect the original suffix and identifier type in Box 399. Confirm birth year and WWII service before assigning an older same-name record.",("fla",),0),
    15: ("Phoebe M Kendrick",0,0,R,"Phoebe M. Kendrick and Phoebe Kendrick; 1940s work, newspaper, and official discovery",
        "No Army name hit or attributable institutional employment. Generic Kendrick records and differently named Phoebes cannot supply the employer.",
        "Find the signed name, any recorded alternate surname, and hiring office in Box 399.",(),0),
    16: ("Kenneth R Kenerick",0,0,R,"Kenneth R. Kenerick, Kenrick and Kennerick as search variants; wartime officer and work discovery",
        "Kenerick is printed. The Army name census under that spelling finds no hit, and the five-digit field is not treated as an eight-digit Army identifier. Variants are not evidence of identity.",
        "Request the signed spelling, field label and branch or department in Box 399 before adopting an alternate surname.",(),0),
    17: ("Karoon Kengradomyin",0,0,R,"Karoon Kengradomyin and Karoon/Garoon with Kengradomian/Kengradomyan; period and transliteration discovery",
        "The source image confirms the printed form Kengradomyin. No Army hit or contemporaneous corroborating identifier linked a proposed spelling to this filing or a named employer.",
        "Check the signed original, any language or original-script spelling, and location or filing purpose in Box 399.",(),0),
    18: ("John B Kenkel",1,0,I,"John B. Kenkel and John Bonaventure Kenkel; bar and newspaper obituaries, Navy V-12 and radio service",
        "The professional association and newspaper establish that a same-name lawyer enlisted in the Navy after Pearl Harbor and served as a radioman. The newspaper dates his CIA work to after the war. Neither establishes the OSS filing as his. The Army surname and given-name hit uses another initial.",
        "Compare the original Box 399 file with Navy orders, the Dartmouth V-12 roll and first civilian paperwork. Do not treat postwar CIA work as wartime OSS evidence.",("post","bar"),0),
    19: ("Spencer J Kennard",1,0,I,"Spencer J. Kennard and Spencer Kennard; archive, military and wartime work discovery",
        "The Army given/surname match has another initial, and institutional discovery does not connect the printed Spencer J. to dated employment or OSS. Later same-name material is not pre-OSS evidence.",
        "Check J., signed surname, and official duty or employer in Box 399 before using later organizational records.",(),0),
    20: ("Betty B Kennedy",1,0,I,"Betty B. Kennedy and Betty Kennedy; wartime government, women’s service and press discovery",
        "The Army result has a different initial. The adjacent Betty M. record is not a match merely because both rows lack service fields. No independent workplace marker resolves B.",
        "Compare original middle names and wartime offices in both Box 399 files. Keep the B. and M. biographies separate.",(),0),
    21: ("Betty M Kennedy",1,0,I,"Betty M. Kennedy; contemporary WAC and office employment discovery; compare adjacent Betty B.",
        "The only Army given/surname hit does not agree with M. Neither wartime women’s service discovery nor a same-name census listing establishes identity or a workplace.",
        "Inspect the signed M. and role in Box 399, checking the neighboring B. filing independently.",(),0),
    23: ("Douglas R Kennedy",15,1,I,"Douglas R. Kennedy; WWII military, named workplace and occupation discovery",
        "One Army entry agrees with R. and one omits the initial. The short printed field is not an exact Army match. No reviewed document links the field or civilian career to that candidate.",
        "Compare original field type, branch and date or wartime unit in Box 399 before attribution.",(),0),
    24: ("Edward F Kennedy",148,14,I,"Edward F. Kennedy; wartime Army and Navy; New York mobilization and veterans discovery",
        "Fourteen Army entries agree with F. and eleven omit middle initials. New York mobilization entries include Edward and Edward S., not corroboration for F. The short field is not reconciled.",
        "The Box 399 file must supply F., branch and original service field before a roster, memorial or job can be assigned.",("ny",),0),
    26: ("George A Kennedy",149,6,I,"George A. Kennedy and George Alexander Kennedy; Yale archival papers and wartime Chinese-language training documentation",
        "Yale records Professor George Alexander Kennedy's appointment in 1938 and direction of wartime Chinese training. The papers and institutional biography do not connect that professor to the unnumbered index row. Six Army given/surname hits match A.; alternatives are not ruled out.",
        "Compare the Box 399 original full name, prewar employer and duty office to Yale MS 308 before crediting any university or course.",("yale","china"),0),
    30: ("J D Kennedy",13,4,I,"J. D. Kennedy and J D Kennedy; initials-only wartime Army and occupation discovery",
        "Four Army entries agree even under the literal first initial and D. No expanded name, year or branch distinguishes them or supplies an employer.",
        "Obtain both spelled-out names and an assignment in Box 399. Do not expand either initial on this evidence.",(),0),
    31: ("Jean C Kennedy",2,2,I,"Jean C. Kennedy; wartime Army, university instruction, office work and press discovery",
        "Both Army given/surname results match C., but the unnumbered filing has no second identifier. A wartime history mentioning a Jean Kennedy does not establish the printed C. or an OSS employment link.",
        "Request the full C., hiring office and signed civilian previous-work statement from Box 399.",("china",),0),
    35: ("Marcella F Kennedy",0,0,R,"Marcella F. Kennedy and Marcella Kennedy; contemporary employment and official archival discovery",
        "No Army name hit or attributable workplace. The index's short note is recorded verbatim under the source entry; it does not establish any allegation, personnel role or employer.",
        "Seek the original Box 399 cover or circulation record to establish the note’s meaning and signed personnel identity.",(),0),
    36: ("Marian E Kennedy",2,0,I,"Marian E. Kennedy and Marian Kennedy; separate Marion spelling; contemporary press and wartime bureau discovery",
        "Both Army given/surname results have different initials. The other printed Marion Kennedy record is uninitialized and differs in given-name spelling; the present evidence does not resolve the possible duplicate.",
        "Compare signed spelling, middle name and prior employer in the original Box 399 file before linking the other record.",(),0),
    37: ("Marion Kennedy",8,0,I,"Marion Kennedy; wartime office discovery, Library of Congress photograph discovery, and comparison with Marian E.",
        "Eight Army entries match the given name and surname without an indexed initial. Neither photograph discovery nor the near spelling of Marian E. supplies an independent identifier or a wartime employer.",
        "Request the Box 399 original for full name, office, and any cross-reference to Marian E. Do not transfer a career.",(),0),
    38: ("Marjory M Kennedy",0,0,R,"Marjory M. Kennedy and search alias Marjorie M. Kennedy; period directories and occupation discovery",
        "The original image gives Marjory. No Army entry under the printed given name and surname and no original record supports the alternate spelling or an employer.",
        "Find the original signature, M., and workplace or department in Box 399.",(),0),
    39: ("Mary L Kennedy",6,2,I,"Mary L. Kennedy; period newspaper, civilian work and military directory discovery",
        "Two Army given/surname entries agree with L. and four differ. Contemporary and later same-name discovery does not establish a second marker or dated workplace.",
        "Use the full middle name and hiring office or locality from Box 400 before following a directory or institutional record.",(),0),
    42: ("Robert O Kennedy",323,6,I,"Robert O. Kennedy; wartime Army appointment, public archival and occupation discovery",
        "Six Army entries agree with O. and eighteen lack an initial. Without a printed service field or unit, those entries do not identify this person or their civilian work.",
        "Compare the expanded O., original unit and service or birth year from Box 400.",(),0),
    45: ("William D Kennedy",437,13,I,"William D. Kennedy; 1940s Army and occupation discovery and later same-name exclusions",
        "Thirteen Army entries agree with D. and seventeen omit an initial. The short field is outside exact Army comparison; Vietnam-era same-name career discovery does not resolve this OSS filing.",
        "Inspect the signed name, suffix, branch and original field type in Box 400 before choosing a record.",(),0),
}


def build(db, census):
    if (census["source_page"],census["payload_sha256"],census["army_records_audited"]) != (
        246,ARMY_BULK_SHA256,ARMY_BULK_RECORDS
    ) or census["suffix_counts_by_printed_row"]["14"]!={"suffix_absent":1}:
        raise ValueError("Use the verified suffix-aware page 246 name census.")
    rows=db.execute("""
        SELECT r.source_row_number,p.person_id,p.display_name,r.box_number,r.rank_raw,
            length(coalesce(r.serial_number_normalized,'')),p.possible_duplicate_group,p.research_status,
            coalesce(r.notes_raw,''),coalesce(a.n,0)
        FROM source_records r JOIN person_source_links l USING(source_record_id)
        JOIN person_entities p USING(person_id)
        LEFT JOIN (SELECT person_id,count(*) n FROM research_attempts WHERE outcome<>'planned' GROUP BY person_id) a
            USING(person_id)
        WHERE r.source_page=246 ORDER BY r.source_row_number
    """).fetchall()
    if len(rows)!=46 or {r[0] for r in rows if r[-3]=="not_started"}!=set(CASES):
        raise ValueError("Page 246 links or first-review coverage changed.")
    attempts,updates=[],[]
    for row,pid,display,box,rank,length,group,prior,notes,completed in rows:
        if row not in CASES:
            if not completed:
                raise ValueError(f"Earlier profile is missing its saved attempt: row {row}.")
            continue
        name,total,initial,status,query,note,action,checked,rejected=CASES[row]
        if (display,box,rank or "",length,group,notes,completed)!=(
            name,398 if row<=10 else 399 if row<39 else 400,"",
            5 if row==16 else 6 if row in (3,14,23,24,45) else 0,
            BETTY if row in (20,21) else MARIAN if row in (36,37) else None,
            "charged" if row==35 else "",0
        ):
            raise ValueError(f"Printed row or related group changed on row {row}.")
        names=census["counts_by_printed_row"][str(row)]
        if (sum(names.values()),names.get("middle_agrees",0))!=(total,initial):
            raise ValueError(f"Name census changed on row {row}.")
        pointers=tuple(SOURCES[s] for s in checked)
        detail=note+(" Opened item pointers: "+"; ".join(pointers)+"." if pointers else "")
        if row in DISCOVERY_ONLY:
            detail+=" Discovery only: "+DISCOVERY_ONLY[row]
        updates.append(dict(person_id=pid,identity_status="ambiguous" if status==I else "unresolved",
            identity_evidence=note,research_status=status,manual_review_required=True,
            archival_review_priority="high",next_action=action))
        attempts.append(dict(key=P+f"attempt-{row}",person_id=pid,source_adapter="manual_primary_source_review",
            attempt_number=1,started_at=DATE+"T14:15:30-05:00",completed_at=DATE+"T14:19:15-05:00",
            query_text=f"Printed p. 246/{row}, Box {box}: {name}; {query}. NARA index, pinned Army name census and public CIA/LoC/Catalog discovery.",
            query_variant_type="index_official_discovery_career_and_namesake_checks",outcome="source_reviewed",
            sources_reviewed=2+len(pointers),candidate_sources_rejected=rejected,research_notes=detail,
            rejection_reasons=note,next_action=action,research_agent_version=P+"v1"))
    return dict(bundle_version=P+"v1",reviewer="Before OSS evidence review: page 246 closeout",
                person_updates=updates,research_attempts=attempts)


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--database",type=Path,required=True)
    parser.add_argument("--name-census",type=Path,required=True)
    args=parser.parse_args()
    with closing(sqlite3.connect(args.database.resolve().as_uri()+"?mode=ro&immutable=1",uri=True)) as db:
        bundle=build(db,json.loads(args.name_census.read_text()))
    EvidenceBundle.model_validate(bundle)
    OUT.write_text(json.dumps(bundle,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
