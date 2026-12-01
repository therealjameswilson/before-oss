"""Save all 27 remaining first-review outcomes for printed page 152."""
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

P = "b1200-p152-closeout-"
OUT = ROOT / "research/evidence-page152-closeout_batch-1200_2026-12-01.json"
I, R = "needs_identity_review", "requires_archival_review"
CASES = {
    1: ("Betty C Fort", 244, (0, 0), R, "Betty C. Fort / Bettie C. Fort; 1940 directories and civilian wartime records",
        "No literal Army name or independently linked wartime office was found. Modern similar-name records cannot identify the ungraded filing.",
        "Find the signed name, full C., initial hiring agency and a dated pre-appointment locality.", ()),
    3: ("Robert Wallac Fort", 244, None, I, "Robert Wallac Fort / Robert Wallace Fort / Robert W. Fort; military, alumni and early work records",
        "The original ends the given field with Wallac. Search expansion is not a correction. The multiword field is outside the literal name census; the ungraded row supplies no independent service or locality link.",
        "Check the signed spelling and full name, first posting and a separately dated work or student record.", ()),
    4: ("Emery F Forte", 244, (0, 0), R, "Emery F. Forte / Emery Forte / Emery F. Forté; wartime service, directories and 1940 occupation",
        "No literal Army name or relevant dated occupation was substantiated. Search hits combining the independent words Emery and forte do not identify a person. The accent is not documented.",
        "Recover the full F., signed surname and earliest appointment, then compare a directory matching that locality.", ()),
    6: ("Harold Fortier", 244, (3, 0), I, "Harold Fortier / Harold L. Fortier; military notices and earlier civilian work",
        "Three literal Army names and a Michigan serviceman notice without independent corroboration do not distinguish the ungraded, uninitialed entry. The L. is not adopted.",
        "Compare the complete signed name, first posting and independently matching locality before pursuing civilian work.", ("ludington",)),
    10: ("Eda Fortunata", 245, (0, 0), R, "Eda Fortunata / Edda Fortunata; Italian and U.S. wartime archives and earlier occupation",
        "No literal Army match, identified grade or hiring office. Italian searches retrieved separate given names and neighboring words rather than a verified Eda Fortunata. Edda is a search alternative only.",
        "Verify signed spelling, wartime institution and prior locality. Keep the adjacent Captain Frank Fortunata filing separate.", ()),
    11: ("Frank Fortunata", 245, (0, 0), I, "Captain Frank Fortunata / Frank Fortunato; Army officer records and 1938–40 Rochester directories",
        "A Rochester directory lists a laborer as Frank under another surname, with Fortunata as a parenthetical personal name. It gives no corroborated military appointment for the indexed captain.",
        "Verify the officer’s full name, written commission and separate work locality; do not import the directory’s laborer entry.", ("rochester",)),
    13: ("Helen M Fosen", 245, (0, 0), I, "Helen M. Fosen / Helen Fosen / Helen M. Fossen; city directories and wartime civilian work",
        "Directory search output put an unrelated Helen M. clerk near a Fosen heading. That is not the same indexed name, and no literal Army entry supplies a bridge. No bank job transfers.",
        "Check indexed spelling and full M., an exact dated directory line and independent wartime office or locality.", ("sfdirectory",)),
    14: ("Al Foss", 245, (0, 0), I, "Al Foss / A. Foss / Albert Foss / Alfred Foss; wartime and earlier occupation discovery",
        "No literal Army record corroborates the ungraded row. Al does not by itself expand to Albert, Alfred or any other given name, and broad OSS searches produced different people.",
        "Find the complete signed name, grade or duty, and a corroborating locality before attributing earlier work.", ()),
    16: ("Elizabeth Foss", 245, (0, 0), I, "Elizabeth Foss / Elizabeth Fosse / Elizabeth Foss(e); 1940–44 personnel sources and earlier occupation",
        "The ungraded record has no linking field, and the Army census is empty. The Treasury diary search did not corroborate a connected Elizabeth Foss appointment or a dated earlier role.",
        "Check the signed middle name if present, first wartime office and earlier locality; do not correct the surname from a search variant.", ()),
    17: ("Florence C Foss", 245, (0, 0), I, "Florence C. Foss / Florence Foss; census discovery, early city directories and civilian appointments",
        "The same-initialed genealogy lead is not supported by a military or civilian appointment linking this index row. No separate literal Army result supports an occupation or locale.",
        "Find full C., employer or filing agency from the signed papers and cross-check dated civilian sources.", ()),
    18: ("Orvin T Fosse", 245, (0, 0), R, "Orvin T. Fosse / Orvin Fosse; pinned Army record, wartime service and dated civilian sources",
        "The eight-digit field has no exact result and no literal Army name. Modern aggregation is not reliable wartime evidence; unrelated personal identifiers have not been retained.",
        "Check the protected field type, complete T. and earliest assignment, then consult a locality-specific historical source.", ()),
    23: ("Arthur N Foster", 245, (52, 2), I, "Lt. Arthur N. Foster / Arthur Foster; officer names and earlier employment",
        "Two of 52 literal Army names agree on N. The printed 1st Lt. field has additional characters; neither a unit nor the candidate’s exact identity can be inferred from the ambiguous grade string.",
        "Check the original commissioning order, exact grade notation, full N. and an additional locality or unit marker.", ()),
    25: ("Edith E Foster", 245, (0, 0), I, "Edith E. Foster / Edith Foster; CIA historical discovery, civilian appointment and earlier workplace",
        "The ungraded row gives no linking field. Reading Room documents that mention another Edith Foster by a different full name do not establish a dated appointment for this original. No literal Army candidate corroborates it.",
        "Seek a signed full E. and first dated hiring office; compare earlier directories only after establishing a locality.", ()),
    26: ("Edward Willia Foster", 245, None, I, "Edward Willia Foster / Edward William Foster / Edward W. Foster; wartime OSS and earlier work",
        "The original says Willia; the multiword field is outside the literal census. Closely named wartime people and damaged OCR do not corroborate William as the signed name or connect an occupation.",
        "Verify the full signed middle name, grade, earliest unit and a separate dated locality.", ()),
    27: ("Fred W Foster", 245, (53, 4), R, "Lt. Fred W. Foster / Fred Foster / Frederick W. Foster; Naval Reserve rosters and pre-service work",
        "The original explicitly gives lieutenant and USNR. Four of 53 literal Army names have W. but their branch does not establish this Navy officer’s sequence. Frederick is not an attested expansion.",
        "Locate the Naval Reserve commissioning or duty order and the signed full name before linking earlier work.", ()),
    30: ("John S Foster", 245, (403, 9), I, "John S. Foster / John Foster; 1940 occupation and WWII roster or appointment",
        "Nine of 403 literal Army records give S.; the ungraded original has no service field. Exact initials alone are insufficient and broad archival hits apply to multiple namesakes.",
        "Require signed full S. plus a dated office and another independent identifier such as early locality.", ()),
    32: ("Leonard T Foster", 245, (28, 0), I, "Leonard T. Foster / Leonard Foster; Army records and civilian occupations before 1945",
        "None of the 28 literal Army records agrees on T. The original gives no protected field or grade, and no independent service or employer tied to that exact initial was found.",
        "Find full T., dated wartime role and an earlier locality; check any named occupation with a separate source.", ()),
    33: ("Page Foster", 245, (0, 0), I, "Page Foster / Paige Foster; OSS, civil appointments and 1940 records",
        "No literal Army name or independent marker corroborates Page. Search output about other Fosters does not assign a pre-OSS post. Paige is only a discovery spelling.",
        "Confirm whether Page is the complete signed name, then find first wartime agency and prior locality.", ()),
    34: ("Patricia Foster", 245, (1, 0), I, "Patricia Foster / Patricia F. Foster; civilian war records, newspaper and appointment checks",
        "One same-name Army entry offers no independent link to the ungraded original. Published wartime fiction and namesakes do not establish branch, earlier occupation or employer.",
        "Obtain signed full name, hiring agency and location or unit, then corroborate an earlier workplace.", ()),
    35: ("Ray H Foster", 245, (18, 2), I, "1st Lt. Ray H. Foster / Ray Foster / Raymond H. Foster; Army appointments and earlier work",
        "Two of 18 literal Army entries match H. and the seven-digit padded check gives no result. The lieutenant grade alone cannot connect a name expansion, posting or occupation.",
        "Recover signed name, protected field type and dated duty; require a second matching locality or career detail.", ()),
    36: ("Reginald C Foster", 245, (4, 0), I, "Reginald C. Foster / Reginald Foster; wartime civilian records and earlier work",
        "None of four literal Army records corroborates C. A recent Massachusetts same-name appointment is outside the period and provides no wartime identity bridge.",
        "Verify complete C. and first wartime office; date any candidate employer independently rather than using later offices.", ("needham",)),
    37: ("Rosalind L Foster", 245, (0, 0), R, "Rosalind L. Foster / Rosalind Foster; historical education, civilian employment and war records",
        "The Army census is empty and the ungraded line has no linking field. Modern and uninitialed candidates do not establish a dated relationship to the original.",
        "Find full L., signed hiring notice, and an earlier dated city or institution.", ()),
    38: ("Sidney Foster", 245, (8, 0), I, "Sidney Foster / Sydney Foster; wartime directories, concert records and OSS identity",
        "An institutional biography identifies an American concert pianist and a wartime institutional chronology records a concert. Neither bridges that career to this ungraded filing among eight literal Army names.",
        "Find an OSS, wartime military or signed employment record linking full name and two distinct markers before attaching music or education.", ("pianist", "chronicle")),
    39: ("Stanley J Foster", 245, (28, 2), I, "Stanley J. Foster / Stanley Foster; wartime rosters and earlier employment",
        "Two of 28 literal Army names agree on J. A British WWI namesake falls before OSS, and a modern professional directory is not a wartime appointment.",
        "Check full J., first wartime post and a separate matching locality or earlier employer.", ("stanley",)),
    41: ("Marion L Fostner", 245, (0, 0), I, "Marion L. Fostner / Marion Fostner / Marion L. Forstner; wartime San Francisco directories",
        "The 1944 directory transcription has the exact initialized name, a typist category and GESCorp. The abbreviation key expands it as General Electric Supply Corp, not General Engineering. Neither the loose match nor the 1944 listing proves this indexed person's identity or an earlier date.",
        "Verify the original directory image and locate signed OSS appointment or locality and an earlier dated employment source; retain this as a lead.", ("fostner", "directory-key")),
    44: ("Norman L Fournier", 245, (8, 0), I, "Norman L. Fournier / Norman Fournier; military and wartime employer or institutional searches",
        "None of eight literal Army records agrees on L. Other surnamed servicemen and French records do not identify this individual. Branch and nationality are not inferred from Fournier.",
        "Check complete L., branch and first assignment, then corroborate a dated hometown or civilian employer.", ()),
    45: ("Gassey Foutenot", 245, (0, 0), I, "Gassey Foutenot / Gassey Fontenot / Gassie Fontenot; Louisiana and national wartime sources",
        "Page 150 separately prints Gassey Fontenot. The shared given name and similar surname merit a comparison, but this ungraded row has no protected field and neither an exact supporting work record nor a signed alias connects the originals.",
        "Compare Box 245 against the separate page 150 filing and dated first assignments. Preserve both spellings and both original rows; do not merge them.", ("p150",)),
}


def build(db, comparison, census, started, completed):
    if datetime.fromisoformat(completed) < datetime.fromisoformat(started):
        raise ValueError("Review end must follow its beginning.")
    pin = ARMY_BULK_SHA256, ARMY_BULK_RECORDS
    if (census["payload_sha256"], census["army_records_audited"], census["source_page"]) != (*pin, 152) or (
        comparison["payload_sha256"], comparison["source_records_scanned"]
    ) != pin:
        raise ValueError("Use the pinned page 152 comparisons.")
    cohort = db.execute("""SELECT s.source_row_number,p.research_attempt_number FROM source_records s
        JOIN person_source_links l USING(source_record_id) JOIN person_entities p USING(person_id)
        WHERE s.source_page=152 AND p.research_status='not_started'""").fetchall()
    if len(cohort) != 27 or set(cohort) != {(row, 0) for row in CASES}:
        raise ValueError("Recheck the remaining 27 first reviews.")
    for row, (_, _, expected, *_) in CASES.items():
        counts = census["counts_by_printed_row"].get(str(row))
        actual = (sum(counts.values()), counts.get("middle_agrees", 0)) if counts is not None else None
        if actual != expected:
            raise ValueError(f"Recheck the literal name census at 152/{row}.")
    checks = {(r["row"], r["comparison_basis"], r["shared_identifier"], len(r["matches"]))
              for r in comparison["rows"] if r["page"] == 152 and r["row"] in CASES}
    if checks != {(18, "exact_eight_digit", False, 0), (35, "seven_digit_zero_padded_lead", False, 0)}:
        raise ValueError("Recheck eligible fields; any hit needs separate review.")
    if db.execute("SELECT rank_raw,notes_raw FROM source_records WHERE source_page=152 AND source_row_number=27").fetchone() != ("Lt.", "USNR"):
        raise ValueError("Recheck the printed Naval Reserve note behind the classification correction.")
    index, army, *_ = official()
    docs = [
        dict(index, key=P+"index", stable_url=index["stable_url"]+"#page=152", archival_identifier="RG 226, Entry A1-224, Boxes 244–245",
             locator="Printed p. 152, 27 remaining first reviews; protected numbers not reproduced"),
        dict(index, key=P+"p150", stable_url=index["stable_url"]+"#page=150", archival_identifier="RG 226, Entry A1-224, printed p. 150",
             locator="Separate Gassey Fontenot original; similar surname, not a merger"),
        dict(army, key=P+"army", locator="Literal census plus eligible field comparisons; a no-hit outcome does not show nonservice"),
        source(P+"ludington", "https://newspaperarchive.com/ludington-daily-news-mar-11-1944-p-2/", "Military address notices",
               None, "Ludington Daily News", "1944-03-11", "Page 2, same given and family name with L.; discovery exclusion only", C),
        source(P+"rochester", "https://www.libraryweb.org/rochcitydir/images/1940/1940q-r.pdf#page=37", "Rochester city directory",
               None, "Central Library of Rochester and Monroe County, City Directory Collection", "1940", "PDF image 37, parenthetical personal name; no military link", C),
        source(P+"sfdirectory", "https://www.library.sfgenealogy.org/directory/san-francisco-county-directory/1941/1941_492.pdf#page=1",
               "San Francisco directory, 1941", None, "San Francisco Genealogy Library scan", "1941",
               "Scan 492, alphabetical columns near Fosen and Foss; separate clerk entry, not an established match", C),
        source(P+"needham", "https://needhamma.gov/Calendar.aspx?EID=24283&calType=0&day=10&month=1&year=2023",
               "Needham Housing Authority Board of Commissioners", None, "Town of Needham", "2023", "Modern same-initialed official; exclusion only", A),
        source(P+"pianist", "https://honorsandawards.iu.edu/awards/honoree/3198.html", "Sidney Foster: University Honors and Awards",
               None, "Indiana University", None, "Pianist biography; no established OSS identity link", B),
        source(P+"chronicle", "https://www.stcloudstate.edu/library/archives/_files/documents/histories/chronicle-chronology.pdf#page=172",
               "Chronicle chronology", None, "St. Cloud State University Libraries, archives", None,
               "PDF image 172, wartime concert context; does not establish the OSS identity", B),
        source(P+"stanley", "https://mail.roll-of-honour.com/Cambridgeshire/HistonandImpington.html", "Histon and Impington Roll of Honour",
               None, "Roll of Honour historical transcription", None, "Stanley Jack Foster, WWI namesake; excluded", C),
        source(P+"fostner", "https://ldsgenealogy.com/CA/books/Polks-Crocker-Langley-San-Francisco-city-directory-1944-part-207.htm",
               "Polk’s Crocker-Langley San Francisco City Directory, 1944", None, "R. L. Polk; historical transcription",
               "1944", "Part 207, Marion L. Fostner typist entry, context only; do not reproduce residential fields", C),
        source(P+"directory-key", "https://ldsgenealogy.com/CA/books/Polks-Crocker-Langley-San-Francisco-city-directory-1944-part-14.htm",
               "Polk’s 1944 directory abbreviation key", None, "R. L. Polk; historical transcription", "1944",
               "Part 14, GESCorp refers to General Electric Supply Corp; supports the expansion only", C),
    ]
    outcomes = {}
    for row, (name, box, literal, status, _, note, action, refs) in CASES.items():
        context = (("army",) if literal is not None else ()) + refs
        outcomes[row] = (name, box, "not_started", 0, "ambiguous" if status == I else "unresolved",
                         status, None, note, f"Box {box}: {action}", context, [])
    bundle = assemble(db, started, completed, docs, [], outcomes, prefix=P, page=152,
                      reviewer="Before OSS: page 152 archived first reviews; distinct identity and work claims")
    for doc in bundle["sources"]:
        doc["access_date"] = "2026-12-01"
    for update, attempt in zip(bundle["person_updates"], bundle["research_attempts"], strict=True):
        row = int(attempt["key"].rsplit("-", 1)[1])
        attempt.update(query_text=f"Printed p. 152/{row}: {CASES[row][4]}; original index and applicable Army comparison.",
                       query_variant_type="archival_research_and_disambiguation", rejection_reasons=CASES[row][5])
        if row == 27:
            update.update(personnel_category="commissioned_naval_officer", commissioned_officer=True)
    return bundle


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for flag in ("database", "comparison", "name-census"):
        parser.add_argument("--"+flag, type=Path, required=True)
    for flag in ("started", "completed"):
        parser.add_argument("--"+flag, required=True)
    args = parser.parse_args()
    with closing(sqlite3.connect(args.database.resolve().as_uri()+"?mode=ro&immutable=1", uri=True)) as db:
        bundle = build(db, json.loads(args.comparison.read_text()), json.loads(args.name_census.read_text()),
                       args.started, args.completed)
    EvidenceBundle.model_validate(bundle)
    OUT.write_text(json.dumps(bundle, ensure_ascii=False, indent=2)+"\n", encoding="utf-8")
