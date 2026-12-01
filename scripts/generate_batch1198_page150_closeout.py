"""Preserve the remaining page 150 disambiguation and archival outcomes."""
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
from scripts.generate_batch1166_page256_documentary import assemble

P = "b1198-p150-close-"
OUT = ROOT / "research/evidence-page150-closeout_batch-1198_2026-12-01.json"
I, R = "needs_identity_review", "requires_archival_review"
# A None census means the printed given-name field has more than one word.
# It is outside the pinned comparison's literal-prefix cohort, not a zero hit.
CASES = {
    1: ("Andrew John Foley", None, I, "Andrew John Foley / Andrew J. Foley; 1939–42 directories, wartime affiliation",
        "The index spells out both given names but supplies no field or grade to link them to a workplace. A modern exact-name corporate filing gives no wartime corroboration; initials-only results are not stronger.",
        "Check signed full name, first posting and dated home region before selecting a pre-appointment directory or employer.", ("companies",)),
    2: ("Elinor C Foley", (0, 0), R, "Elinor C. Foley / Elinor Foley; wartime federal, civic and institutional records",
        "No literal Army comparison candidate, and the ungraded line has no linking identifier. Wartime civilian and archival searches do not independently identify a hiring office or full C.; no appointment is inferred.",
        "Request the signed civilian application or appointment, complete C., and prior residence in order to search a dated workplace.", ()),
    3: ("Ethel M Foley", (0, 0), R, "Ethel M. Foley / Ethel M Foley / Ethel Marie Foley; civilian war employment and census discovery",
        "The Army name comparison supplies no literal candidate. Civilian name variants surfaced no separately dated office linked to this original. Expansion of M. is a search variant, not a biographical finding.",
        "Verify full M., agency and hiring locality in the signed file before treating a directory or census name as this person.", ()),
    5: ("Margaret G Foley", (1, 0), I, "Margaret G. Foley / Margaret G Foley; civil service, wartime office and directory",
        "The one literal Army name does not agree on G. A dated but much later government case record mentions the same name; it establishes neither identity continuity nor a wartime job.",
        "Obtain complete G., original hiring unit and dated locality; require independent contemporary corroboration rather than a later legal namesake.", ("court",)),
    6: ("Mildred V Foley", (0, 0), R, "Mildred V. Foley / Mildred Vivian Foley; wartime employment, public institutional records",
        "There is no literal Army candidate and no rank or protected field on the line. Broad surname, middle-initial and clerical searches did not connect an employer; V. must not be expanded by assumption.",
        "Recover full V., first office and appointment timing, then verify a pre-service job against a contemporaneous employee or city directory.", ()),
    8: ("Thomas F Foley", (122, 17), I, "Thomas F. Foley / Thomas Foley; OSS, 1942–45 service and civilian employment",
        "Seventeen of 122 literal Army names agree on F., yet the eight-digit protected field found no match in the pinned release. An ungraded filing cannot be joined to wartime Thomas Foley results by initials alone.",
        "Identify field type and complete F. on the original, then match independent wartime posting and prewar locality.", ()),
    9: ("Margaret Barr Folk", None, I, "Margaret Barr Folk / Margaret B. Folk / Margaret Barr; wartime occupations and archival authorities",
        "The three-part name is preserved. An institutional biography documents a dancer and teacher named Margaret Barr, not the three-part indexed name or its OSS appointment. Do not adopt that career on partial-name resemblance.",
        "Verify whether Barr is part of the given or family name in the signed papers and use an independent dated locality before matching prior work.", ("barr",)),
    11: ("John K Fols", (0, 0), R, "John K. Fols / John Fols / Jan Fols / Johann Fols; wartime records and civilian occupation",
         "Neither the literal search nor the padded-field comparison corroborates John K. Fols. A historic newspaper's differently specified John Fols was reported dead in 1898; the late nineteenth-century work does not transfer.",
         "Check the original surname spelling, full K. and identifier type without publishing the note or joining the adjacent Louise Fols filing.", ("early-fols",)),
    12: ("Louise Fols", (0, 0), I, "Louise Fols / Louise Folz; wartime U.S., Belgian and French archive discovery",
         "The original spells Fols and gives no grade or linking field. Nearby Folz obituary and genealogy leads have no demonstrated link or dated appointment; they do not authorize a spelling change.",
         "Confirm the signed surname and any official variant, first wartime organization, and prior dated locality. Keep John K. Fols separate.", ()),
    15: ("Morris S Fond", (0, 0), R, "Morris S. Fond / Morris Fond / Morris Fonda; captain, military rosters and 1940 employment",
         "The short field falls outside the exact and seven-digit comparison. No literal Army match or corroborated full S. was found. Fonda is a search alternative, not a demonstrated spelling correction or identity.",
         "Check the signed captain appointment, full S. and protected field type, then compare a separately dated unit or civilian employer.", ()),
    16: ("Peter E Fong", (1, 0), I, "Peter E. Fong / Fong Peter E.; Army interpreter, Chinese-American military collections and earlier work",
         "The only literal Army name does not agree on E. The original lieutenant entry and its interpretation notation help target searches; they do not demonstrate a specific earlier civilian translation employer.",
         "Verify first appointment date, full E., and the language and unit on the signed orders, without transferring a role from Ralph H. or Tze Ching Fong.", ()),
    19: ("Orvin T Fonse", (0, 0), R, "Orvin T. Fonse / Orvin Fonse / Orvin Fonze / Orvin Fønse; wartime records and directories",
         "No literal Army result or independent document links the ungraded original to an earlier occupation. Search variants do not establish a different spelling, nationality or history.",
         "Retrieve the signed name, first office and earlier locality; corroborate any alternate spelling before seeking an employer.", ()),
    20: ("John S Fonseca", (4, 0), I, "John S. Fonseca / Fonseca, John S.; wartime military, maritime service and 1940 occupation",
         "Four literal Army candidates do not corroborate S. and no protected field links the original. A maritime surname match without full name and place does not establish the indexed person's branch or occupation.",
         "Verify full S., branch and first dated posting, then seek a civilian-source match with locality or another independent identifier.", ()),
    21: ("Mary E Fontaine", (0, 0), R, "Mary E. Fontaine / Mary Fontaine; civilian government, wartime press and occupation",
         "The ungraded row and the literal Army check supply no alternate identifier. The wartime surname and clerical searches do not establish a linked full name, office, or earlier appointment.",
         "Find full E. and dated hiring unit or wartime location in the signed file; require a matching pre-appointment employer source.", ()),
    23: ("Paul N Fontaine", (9, 0), I, "Paul N. Fontaine / Paul Fontaine; wartime Army and Navy, earlier employment",
         "None of nine literal Army names agrees on N. and the shortened field lies outside the comparison scope. Same-surname military and burial results offer no linked post or pre-service work.",
         "Check full N., branch and field type, then require a dated first unit and an independent locality or civilian work record.", ()),
    24: ("Gassey Fontenot", (0, 0), I, "Gassey Fontenot / Gassy Fontenot / Gassie Fontenot; Louisiana newspaper and wartime service discovery",
         "The exact protected-field comparison is negative and the literal Army census yielded no match. An exact-name discovery entry is not an independent service record or evidence of a prior employer.",
         "Check signed first-name spelling, field and first assignment. Only then compare an independently dated local directory, census or discharge record.", ()),
    25: ("Stephen T Forbath", (1, 1), I, "Stephen T. Forbath / Stephen Forbath / Forbáth; federal and Hungarian sources, earlier employment",
         "The literal Army corpus has one matching initialized name, but this ungraded index line has no protected field and no independent wartime locality links the card. A later business listing cannot establish a pre-OSS role.",
         "Verify full T., branch and first wartime appointment; seek a dated pre-service occupation only with a second link beyond initials.", ()),
    26: ("Anne Forbes", (0, 0), I, "Anne Forbes; wartime OSS, Oregon newspapers and civilian occupation",
         "Wartime Bend newspaper classifieds contain an exact-name real-estate lead. No additional middle name, independent locality or first posting connects the ungraded OSS filing to the advertiser.",
         "Confirm signed middle name, original office and dated locality; do not assign self-employment or an office based on the Oregon name alone.", ("bend",)),
    27: ("Donald Georg Forbes", None, I, "Donald Georg Forbes / Donald George Forbes; wartime Navy and pre-service work",
         "The original ends the given field with Georg. A cemetery-register transcription lists a similar three-word name in the wartime Navy. The index supplies no grade or independent service field to corroborate that identification or supply an earlier employer.",
         "Read the complete signed name, branch and entry date in the original and require an independent locality before accepting the Navy or work chronology.", ("snelling",)),
    28: ("Harry J Forbes", (19, 6), I, "Harry J. Forbes / Harry James Forbes; USNR lieutenant and earlier employment",
         "Six of 19 literal Army names agree on J., but the USNR notation points to naval appointment records instead. The short protected field is not eligible in the Army comparison and other initials or undated names do not establish this lieutenant.",
         "Use the naval appointment record for complete J., branch grade and first posting; corroborate the civilian timeline separately.", ()),
    31: ("James M Forbes", (57, 5), I, "James M. Forbes / James Forbes; wartime U.S. and Commonwealth service and work",
         "Five of 57 literal Army names agree on M. A separately documented British Royal Army Service Corps prisoner has the same name, but this ungraded original does not link to the British record. Do not import that service history.",
         "Establish full M., national service and dated appointment; compare independently with the relevant roster only after identity is corroborated.", ("rasc",)),
    32: ("Mary Forbes", (2, 0), I, "Mary Forbes; wartime OSS fields, contemporary directories and film-industry namesakes",
         "Two literal Army names occur without a middle field from the index. A screen-performer lead and other names do not supply a dated OSS or appointment match. Membership in the film industry does not establish this filing.",
         "Recover signed full name, civilian hiring office and pre-appointment locality. Require a second dated match before using film credits or employment.", ()),
    33: ("Richard H Forbes", (23, 2), I, "Richard H. Forbes / Richard Forbes; WWII Army or Navy, occupation and directory",
         "Two of 23 literal Army candidates agree on H. The shortened field has no eligible comparison, and wartime roster or cemetery surname results do not connect this ungraded line to a job.",
         "Check complete H., protected field type, first unit or office and an independently dated prior workplace.", ()),
    34: ("Virginia P Forbes", (0, 0), R, "Virginia P. Forbes / Virginia Forbes; wartime government clerical and institutional discovery",
         "There is no literal Army candidate. A name expansion through a family-history discovery result gives no signed middle name, wartime office or pre-OSS employer for the indexed person.",
         "Find signed full P., first appointment and dated locality; match a contemporaneous civil appointment or employer before adding a public fact.", ()),
    36: ("Charles E Ford", (193, 28), I, "Charles E. Ford / Charles Ford; wartime Army, Philippines alternatives and earlier work",
         "Twenty-eight of 193 literal records agree on E. No grade or field in the index identifies a specific Charles Ford; regional and wartime search hits do not justify a Philippine or civilian-work attribution.",
         "Use signed full E., first posting and an independent dated locality or work record. Do not borrow details from adjacent Ford lines.", ()),
    40: ("George W Ford", (170, 29), I, "George W. Ford / George Ford; wartime military, earlier directory and civilian role",
         "Twenty-nine of 170 literal candidates agree on W. and the seven-digit padded comparison is negative. General wartime search results cannot resolve this ungraded original.",
         "Confirm complete W. and identifier type with the signed record, then match first assignment and earlier locality separately.", ()),
    41: ("James A Ford", (370, 24), I, "James A. Ford / James Alfred Ford; government, archaeology and wartime military history",
         "Twenty-four of 370 literal Army names agree on A. An institutional biography describes the archaeologist James Alfred Ford and his early state employment, but the records inspected do not connect his career to this ungraded filing.",
         "Check signed A., first appointment and an independent dated locality before accepting the archaeology candidate or any other employer.", ("archaeology",)),
    43: ("Joseph A Ford", (108, 9), I, "Joseph A. Ford / Joseph Ford; wartime government, military and institutional employment",
         "Nine of 108 literal Army names agree on A. A 1941 Trenton parish history names a Joseph Ford without A. or an OSS corroborator; this does not connect that ministry to the indexed person.",
         "Check complete A., signed office or unit and dated locality; use a separate source before assigning any civilian institution.", ("parish",)),
    45: ("Mimi P Ford", (0, 0), R, "Mimi P. Ford / Mimi Ford; civilian employment, correspondence and wartime archival names",
         "No literal Army result or signed full name was found. The ungraded line does not authorize interpreting Mimi as a nickname for any particular given name or importing a much later namesake.",
         "Check whether Mimi and P. are the signed name, locate first office and dates, and use a dated independent work record for any employer claim.", ()),
    46: ("Patricia Ford", (0, 0), I, "Patricia Ford / Patricia Ford Smith; wartime civilian institutional and archive discovery",
         "The ungraded filing provides no linking identifier. An obituary for one namesake gives a school and family chronology but no wartime OSS connection. Neither that career nor a later married surname is assigned.",
         "Confirm full signed name, any separately documented variants and first wartime hiring office before linking a prior employer or school.", ("patricia",)),
}


def build(db, census, comparison, started, completed):
    if datetime.fromisoformat(completed) < datetime.fromisoformat(started):
        raise ValueError("Review end must follow its beginning.")
    pin = ARMY_BULK_SHA256, ARMY_BULK_RECORDS
    if (census["payload_sha256"], census["army_records_audited"], census["source_page"]) != (*pin, 150):
        raise ValueError("Use the pinned page 150 literal census.")
    if (comparison["payload_sha256"], comparison["source_records_scanned"]) != pin:
        raise ValueError("Use the pinned protected-field comparison.")
    cohort = db.execute("""SELECT s.source_row_number,p.research_attempt_number FROM source_records s
        JOIN person_source_links l USING(source_record_id) JOIN person_entities p USING(person_id)
        WHERE s.source_page=150 AND p.research_status='not_started'""").fetchall()
    if len(cohort) != len(CASES) or set(cohort) != {(r, 0) for r in CASES}:
        raise ValueError("Recheck the remaining first-review profiles.")
    for row, (_, counts, *_) in CASES.items():
        actual = census["counts_by_printed_row"].get(str(row))
        if counts is None and actual is not None or counts is not None and (
            actual is None or (sum(actual.values()), actual.get("middle_agrees", 0)) != counts
        ):
            raise ValueError(f"Recheck the literal census at 150/{row}.")
    outcomes = {(a["row"], a["comparison_basis"], a["shared_identifier"], len(a["matches"])) for a in comparison["rows"]
                if a["page"] == 150 and a["row"] in CASES}
    if outcomes != ({(r, "exact_eight_digit", False, 0) for r in (8, 24)}
                    | {(r, "seven_digit_zero_padded_lead", False, 0) for r in (11, 40)}):
        raise ValueError("Recheck the eligible protected-field comparisons; review any actual hit separately.")
    idx, army, *_ = official()
    docs = [
        dict(idx, key=P+"index", stable_url=idx["stable_url"]+"#page=150", archival_identifier="RG 226, Entry A1-224, boxes 242–243",
             locator="PDF image 150; exact spelling and filing order; protected fields redacted from evidence"),
        dict(army, key=P+"army", locator="Pinned literal census and protected-field comparison; no-hit is not evidence of nonservice"),
        source(P+"companies", "https://find-and-update.company-information.service.gov.uk/company/08610193/filing-history/MzI1NjM3NjY2N2FkaXF6a2N4/document#page=1",
               "Companies House filing: same-name discovery exclusion", None, "UK Companies House", "2020",
               "PDF image 1, matching full name in a modern filing; no wartime evidence", A),
        source(P+"court", "https://cases.justia.com/federal/district-courts/nevada/nvdce/2%3A2010cv01990/77507/29/0.pdf#page=1",
               "Order re notice of change of attorney, 2:10-cv-01990", "U.S. District Court for the District of Nevada",
               "Federal court document, hosted by Justia", "2011-06-30", "Page 1; much later exact-name record, context only", A),
        source(P+"barr", "https://adb.anu.edu.au/biography/barr-margaret-14855",
               "Margaret Barr (1904–1991)", "Garry Lester", "Australian Dictionary of Biography / Australian National University",
               "2014", "Biographical paragraphs; different recorded name and no link to the Folk filing", B),
        source(P+"early-fols", "https://upload.wikimedia.org/wikipedia/commons/2/23/Abendpost_1898-12-24-_Vol_10_Iss_304_%28IA_sim_abendpost-sonntagpost_1.pdf#page=1",
               "Abendpost, December 24, 1898", None, "Abendpost, digitized scan", "1898-12-24",
               "Front page; death notice of John Fols, an earlier namesake; no claim for the indexed person", C),
        source(P+"bend", "https://oregonnews.uoregon.edu/lccn/sn90051770/1944-07-18/ed-1/seq-6/",
               "The Bend Bulletin, July 18, 1944", None, "Historic Oregon Newspapers / University of Oregon Libraries",
               "1944-07-18", "Printed page 6, classified real estate listings; no demonstrated link to the OSS filer", C),
        source(P+"snelling", "https://www.interment.net/data/us/mn/hennepin/ftsnelling/fort-snelling-fonck-foyt.htm",
               "Fort Snelling National Cemetery transcription", None, "Interment.net; Veterans Affairs cemetery data transcription",
               None, "Donald George Forbes name and Navy rating in the register; no independently linked pre-OSS career", C),
        source(P+"rasc", "https://www.roll-of-honour.org.uk/f/html/forbes-james-m.html",
               "James M. Forbes, Royal Army Service Corps", None, "Britain at War Roll of Honour; digitized index-card references",
               None, "Wartime prisoner entry and links to the card images; same-name candidate only", C),
        source(P+"archaeology", "https://www.lahistory.org/resources/dictionary-louisiana-biography/dictionary-louisiana-biography-f/",
               "James Alfred Ford", None, "Dictionary of Louisiana Biography / Louisiana Historical Association",
               None, "Biographical entry; earlier archaeological employment for a same-initialed name, no linked first OSS assignment", B),
        source(P+"parish", "https://www.divineword.org/assets/1/6/communities_of_the_word_bordentown.pdf#page=11",
               "Communities of the Word: Bordentown and Trenton", None, "Society of the Divine Word",
               None, "PDF image 11, early parish history; similarly named priest without verified OSS linkage", B),
        source(P+"patricia", "https://vineyardgazette.com/obituaries/2013/09/18/patricia-ford-smith",
               "Patricia Ford Smith obituary", None, "The Vineyard Gazette", "2013-09-18",
               "Biographical paragraphs; same-name discovery without supported OSS identification", C),
    ]
    descriptions = {}
    for r, (name, counts, status, _, note, action, refs) in CASES.items():
        box = 242 if r < 34 else 243
        context = (("army",) if counts is not None else ()) + refs
        descriptions[r] = (name, box, "not_started", 0, "ambiguous" if status == I else "unresolved", status,
                           None, note, f"Box {box}: {action}", context, [])
    bundle = assemble(db, started, completed, docs, [], descriptions, prefix=P, page=150,
                      reviewer="Before OSS: page 150 original, bounded name disambiguation and archival follow-ups")
    for doc in bundle["sources"]:
        doc["access_date"] = "2026-12-01"
    for attempt in bundle["research_attempts"]:
        row = int(attempt["key"].rsplit("-", 1)[1])
        tail = "; original index and public NARA/CIA discovery."
        if CASES[row][1] is not None:
            tail = "; original index, pinned Army comparison and public NARA/CIA discovery."
        attempt.update(query_text=f"Printed p. 150/{row}: {CASES[row][3]}{tail}",
                       query_variant_type="archival_research_and_disambiguation", rejection_reasons=CASES[row][4])
    return bundle


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    for flag in ("database", "comparison", "name-census"):
        p.add_argument("--"+flag, type=Path, required=True)
    for flag in ("started", "completed"):
        p.add_argument("--"+flag, required=True)
    args = p.parse_args()
    with closing(sqlite3.connect(args.database.resolve().as_uri()+"?mode=ro&immutable=1", uri=True)) as db:
        b = build(db, json.loads(args.name_census.read_text()), json.loads(args.comparison.read_text()),
                  args.started, args.completed)
    EvidenceBundle.model_validate(b)
    OUT.write_text(json.dumps(b, ensure_ascii=False, indent=2)+"\n", encoding="utf-8")
