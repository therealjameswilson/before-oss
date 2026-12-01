"""Close the 25 first reviews on page 151, preserving qualified and held findings."""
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

P = "b1199-p151-close-"
OUT = ROOT / "research/evidence-page151-closeout_batch-1199_2026-12-01.json"
I, R = "needs_identity_review", "requires_archival_review"
MUSEUM = "https://museedelaresistanceenligne.org/media10360-Jean-Forman"
SHD = "https://www.servicehistorique.sga.defense.gouv.fr/sites/default/files/2019-10/SHDGR_INV_28P4_DOSSIERS_DES_AGENTS_DES_RESEAUX_0.pdf#page=257"
CENSUS = {
    1: (1, 0), 2: (344, 47), 7: None, 9: (14, 2), 12: (0, 0), 13: None,
    15: (0, 0), 16: (0, 0), 18: (0, 0), 19: (1, 1), 23: (0, 0), 24: (3, 0),
    25: (6, 0), 27: (0, 0), 30: (0, 0), 31: (0, 0), 35: (0, 0), 37: (0, 0),
    38: (4, 0), 40: (21, 0), 41: (0, 0), 42: (0, 0), 43: (0, 0),
    44: (23, 1), 45: (23, 0),
}
EXACT_NO_HIT = {7, 18, 23, 27, 42}
PADDED_NO_HIT = {2, 15, 38, 40}
PADDED_HELD = {9: "191042", 19: "101139", 44: "091145"}

# Display name, filing box, research status, query variants, reviewed outcome,
# specific requirement for a stronger match, other inspected source keys.
CASES = {
    1: ("Reuben Ford", 243, I, "Reuben Ford / Ruben Ford; USDA, photographers, 1941 directory and OSS Field Photographic name search",
        "An official 1941 USDA directory identifies a chief photographer named Reuben Ford. The ungraded OSS row supplies no protected field, and no separate assignment ties this photographer to it. One literal Army name offers no independent bridge.",
        "Look for the agency detail or signed hiring form linking the USDA photographer to Box 243. Do not infer a Field Photographic assignment from his profession.", ("usda",)),
    2: ("Robert L Ford", 243, I, "Captain Robert L. Ford / Ford, Robert L.; Army officer register, wartime unit and earlier occupation",
        "Forty-seven of 344 literal Army names agree on L. The seven-digit field has no padded hit; the printed captain grade alone cannot distinguish the candidates or establish an employer.",
        "Use the original officer number format, full L. and a dated assignment or locality independent of the name.", ()),
    7: ("Frank Charles Forella", 243, R, "Frank Charles Forella / Frank C. Forella / Frank Forella; wartime records and earlier directory",
        "The nonshared eight-digit field has no exact match in this Army corpus. The two-word printed given field is outside the literal prefix census. No independent wartime grade, locality or earlier work source securely identifies this filing.",
        "Verify both given names and service-field type from the signed application; look for a dated civilian record tied to the verified locality.", ()),
    9: ("Paul L Foreman", 243, I, "Paul L. Foreman / Foreman, Paul L.; dated Army entry, 1940 work and institutional notices",
        "The seven-digit comparison yields only a padded lead dated October 1942. Two Army candidates agree on L.; the recent municipal exact-name result cannot corroborate a wartime identity. No earlier job or grade transfers.",
        "Verify full L., the original field type and a separate dated unit or place. Do not count padding as an exact match.", ()),
    12: ("Helen Forest", 244, I, "Helen Forest / Helen Forrest; wartime civilian appointments and teacher or office records",
        "The index has no rank or protected field and the literal Army census is empty. Wartime SOE search results under a different given name do not corroborate her; the second spelling remains a search variant only.",
        "Read the signed spelling, any documented alternate surname, hiring office, dates and earlier locality from the filing.", ()),
    13: ("Arthur William Forester", 243, I, "Arthur William Forester / Arthur W. Forester / Arthur Forster / Arthur Forrester; wartime Army, merchant and earlier occupation",
        "The undivided printed given field is outside the single-name census and supplies no rank or linking field. Maritime directory candidates with different names or spelling do not establish this man's service or civilian work.",
        "Verify the signed two given names and branch; require a second locator in an official service, shipping or employment record.", ()),
    15: ("Lucien L Forget", 243, R, "Lucien L. Forget / Lucien Forget; Canadian and French records, wartime service and earlier work",
        "The seven-digit padded comparison and the literal Army census are negative. Civil and wartime surname searches do not distinguish the initialized original. The surname alone does not prove nationality, branch or language duties.",
        "Find the full L., exact grade or appointment and earlier locality in the original before selecting a Canadian or French record.", ()),
    18: ("Jerry Formanek", 243, I, "Jerry Formanek / Jerry Formánek / Yaroslav Formanek and Karel Tulka; Prague press, Shanghai archival index and wartime records",
        "A 1939 Cedar Rapids retrospective names a reporter Jerry Formanek traveling with Charles Tulka; the Shanghai police finding aid names Yaroslav Formanek with Karel Tulka. Neither independently links those names to the OSS filing. The retrospective masthead date is not the event date, and the Army exact and literal checks are negative.",
        "Check the OSS filing for full signed name, migration and dated occupation; compare the Shanghai report and original contemporary newspaper item before assigning press employment.", ("gazette", "shanghai")),
    19: ("William J Formeca", 244, I, "William J. Formeca / William Formeca / W. G. Formeca / William Formica; 1939 Army, wartime rosters and earlier employment",
        "A 1939 Army entry agrees on J. only after padding the seven-digit field. The Italy roster names William Formeca without a middle initial; the organization roster also lists W. G. Formeca in a separate group. The relationship between those entries is not established. The 1973 same-initial federal case is too late to establish earlier work.",
        "Compare signed 1939 and wartime records, rank and posting before joining rosters, adjusting the middle initial or publishing the early Army date or civilian code.", ("spokane", "roster", "gao")),
    23: ("Alex G Forney", 244, R, "Alex G. Forney / Alexander G. Forney / Alex Forney; Army and earlier roster or directories",
        "The nonshared eight-digit field has no exact hit and there is no literal Army candidate. Surname-only wartime results supply neither G. nor a link to this filing. Alex is not expanded to Alexander as fact.",
        "Find the signed given names, branch and discriminator locality, then check a dated pre-service directory.", ()),
    24: ("David G Forney", 244, I, "David G. Forney / David Forney; civil or military files and prewar occupation",
        "None of three literal Army names agrees on G. The ungraded original has no linking number. Wartime surname rosters and variants cannot separate this David from namesakes.",
        "Verify full G., first wartime organization and independent dated home or workplace locality.", ()),
    25: ("George Forney", 244, R, "Lt. George Forney / Forney, George; USNR officer lists and earlier work",
        "The original prints Lt. and expressly notes USNR, which outranks the generic Army default for Lt. None of the six surname/given Army entries can establish a Naval Reserve chronology. Navy searches identified no linked earlier posting or civilian employer.",
        "Consult the wartime Naval Reserve officer register and Box 244 for commissioning, complete name and the unit or civilian work before OSS.", ()),
    27: ("Theodore S Fornowski", 244, R, "Theodore S. Fornowski / Theodore Fornowski / T. S. Fornowski; OSS Yugoslavia, Army and occupation",
        "The Institute of National Remembrance roster discussion gives the exact initialized name and grade T/5, and the OSS organization roster gives the corresponding initials and grade. Both concern OSS-era service, not preceding work. No exact or literal Army hit verifies his earlier service or full identifier.",
        "Obtain the signed personnel document and earlier Army unit or civilian role. Do not attach career details of another person discussed in adjacent text.", ("ipn", "roster")),
    30: ("Emma L Forrester", 244, I, "Emma L. Forrester / Emma Forrester / Emma L. Forester; 1940 census and civilian appointment",
        "A 1940 Iowa census transcription supplies a same-name lead, not a signed OSS link. The ungraded original has no protected field and no literal Army candidate. Neither an Iowa locality nor an employer is attributed.",
        "Find complete L., appointment locality and corroborating dates before comparing any original census image or employment listing.", ()),
    31: ("Melville J Forrester", 244, I, "Melville J. Forrester / Melville Forrester / Jack Melville Forrester; studio histories, production and wartime assignment",
        "A film-history thesis names Jack Melville Forrester and his Universal and French film work. The indexed order is Melville J. and no wartime role or signed name bridges it to the producer. The identity and studio employment remain unassigned.",
        "Check full J., possible name-order variant and original OSS assignment; confirm film work only if a wartime source bridges the identity.", ("film",)),
    35: ("Jean Forster", 244, I, "Jean Forster / Jean Foster / Jean Forrester; 1940–44 civilian personnel and prewar institutional records",
        "A scanned 1925 yearbook uses the exact uninitialed name but does not connect its school secretary listing to the OSS filing. Rank, number and literal Army linkage are absent. The school office is neither attributed nor treated as employment.",
        "Verify full signed name, hiring office and dated locality before matching any school or workplace. Do not combine with Jean Forman.", ("yearbook",)),
    37: ("George Forstner", 244, I, "George Forstner / Georg Forstner / George Foerstner; wartime U.S. and European records and occupation",
        "The original has no rank or protected field. The 1850 Missouri agricultural schedule is an earlier namesake, and similar wartime surnames are not demonstrated name variants. The literal Army comparison is negative.",
        "Find the signed first name and spelling, first wartime location and grade, then seek an independently linked dated employer.", ("missouri",)),
    38: ("Carl S Forsyth", 244, I, "Carl S. Forsyth / Carl Forsyth / Carl S. Forsythe; second lieutenant, Army officer lists and earlier employment",
        "Four literal Army candidates supply no matching S.; the seven-digit padded check is negative. A generic roster or similar surname cannot establish the original officer’s commission or previous unit.",
        "Verify the signed full S., commission date and exact officer field type; use two independent links before attributing work or training.", ()),
    40: ("John Forsyth", 244, I, "John Forsyth / John Forsythe; wartime OSS, service and earlier directories",
        "Twenty-one literal Army names and a negative padded comparison do not distinguish the ungraded line. Historical diplomatic namesakes have the wrong period; no occupation, grade or dates transfer.",
        "Require the complete middle name or signature, first posting and a second locality or unit marker before linking civilian records.", ()),
    41: ("Maryanna P Forsyth", 244, R, "Maryanna P. Forsyth / Maryanna Forsyth / Mary Anna P. Forsyth; civilian war offices and newspapers",
        "The literal Army census yielded no name and the ungraded filing provides no protected field. Mary Anna is a search variant, not a correction; no civilian appointment is identified by it.",
        "Locate the signed name, full P., wartime hiring agency and prior locality before attributing employment.", ()),
    42: ("Max A Forsyth", 244, R, "Cpl. Max A. Forsyth / Max Forsyth / Max A. Forsythe; wartime unit and pre-service work",
        "The nonshared eight-digit field has no exact Army hit, and no literal name is returned. The printed corporal grade does not identify a unit or an earlier civilian occupation.",
        "Check the original protected field and full A., first unit and place; avoid transferring careers from later same-initialed names.", ()),
    43: ("Rena Forsyth", 244, I, "Rena Forsyth / Rena Forsythe; 1940 city directory, wartime civil service and earlier occupation",
        "The ungraded filing has no middle information or protected field; searches for earlier city directories give unrelated first-name and county references, not a linked Rena Forsyth. The literal Army corpus supplies no separate match.",
        "Check the signed filed name, any documented prior surname and first office before treating a same-name directory entry as the indexed person.", ()),
    44: ("Robert H Forsyth", 244, I, "Robert H. Forsyth / Robert Forsyth / Robert H. Forsythe; WWII rosters, 1945 entry and occupation",
        "The 9 November 1945 padded-only Army lead is after OSS dissolution. One of 23 literal Army names supplies H., but the lead neither establishes an earlier occupation nor identifies this filing. Keep the adjacent technical sergeant separate.",
        "Confirm full H., protected field type and independent pre-October 1945 evidence before attributing any work or service.", ()),
    45: ("Robert Forsyth", 244, I, "T/Sgt. Robert Forsyth / Robert Forsyth / Robert Forsythe; unit rosters, US–UK disambiguation and earlier job",
        "The uninitialized index name and technical-sergeant grade meet 23 literal Army possibilities without an exact field. A British Scots Guards namesake listed in the wartime memorial held a different grade and is not assigned. Do not join the adjacent Robert H. filing.",
        "Verify full signed name, first unit and pre-service locality independently of any nearby filing or different-branch burial record.", ("scots",)),
}


def build(db, comparison, census, started, completed):
    if datetime.fromisoformat(completed) < datetime.fromisoformat(started):
        raise ValueError("Review end must follow its beginning.")
    pin = ARMY_BULK_SHA256, ARMY_BULK_RECORDS
    if (census["payload_sha256"], census["army_records_audited"], census["source_page"]) != (*pin, 151) or (
        comparison["payload_sha256"], comparison["source_records_scanned"]
    ) != pin:
        raise ValueError("Use the pinned page 151 comparisons.")
    cohort = db.execute("""SELECT s.source_row_number,p.research_attempt_number FROM source_records s
        JOIN person_source_links l USING(source_record_id) JOIN person_entities p USING(person_id)
        WHERE s.source_page=151 AND p.research_status='not_started'""").fetchall()
    if set(cohort) != {(r, 0) for r in (*CASES, 16)} or len(cohort) != 25 or set(CENSUS) != {r for r, _ in cohort}:
        raise ValueError("This review is bounded to all 25 remaining first reviews.")
    printed_grades = dict((row, (middle, rank, note)) for row, middle, rank, note in db.execute("""
        SELECT source_row_number,middle_initial_raw,rank_raw,notes_raw FROM source_records
        WHERE source_page=151 AND source_row_number IN (16,25)
    """))
    if printed_grades != {16: ("Lt.", None, "French"), 25: (None, "Lt.", "USNR")}:
        raise ValueError("Recheck the two handwritten or printed branch/grade conjunctions.")
    for row, expected in CENSUS.items():
        counts = census["counts_by_printed_row"].get(str(row))
        actual = (sum(counts.values()), counts.get("middle_agrees", 0)) if counts is not None else None
        if expected != actual:
            raise ValueError(f"Recheck the literal census at 151/{row}.")
    hits = {r["row"]: r for r in comparison["rows"] if r["page"] == 151 and r["row"] in CENSUS}
    if set(hits) != EXACT_NO_HIT | PADDED_NO_HIT | set(PADDED_HELD):
        raise ValueError("Recheck which fields are eligible for comparison.")
    for row, item in hits.items():
        basis = "exact_eight_digit" if row in EXACT_NO_HIT else "seven_digit_zero_padded_lead"
        expected = [("name_agrees", PADDED_HELD[row])] if row in PADDED_HELD else []
        observed = [(h["name_alignment"], h["army_entry_date_code"]) for h in item["matches"]]
        if item["shared_identifier"] or item["comparison_basis"] != basis or observed != expected:
            raise ValueError(f"Recheck the exact or padded comparison at 151/{row}.")
    index, army, *_ = official()
    docs = [
        dict(index, key=P+"index", stable_url=index["stable_url"]+"#page=151",
             archival_identifier="RG 226, Entry A1-224, Boxes 243–244",
             locator="Printed p. 151; names, grades and branch notes visually checked; protected fields withheld"),
        dict(army, key=P+"army", locator="Pinned literal census and separate exact and padded comparisons; absence does not establish nonservice"),
        source(P+"usda", "https://upload.wikimedia.org/wikipedia/commons/4/44/Directory_of_organization_and_field_activities_of_the_Department_of_Agriculture%2C_1941_%28IA_directoryoforgan431step%29.pdf#page=15",
               "Directory of organization and field activities of the Department of Agriculture",
               "United States Department of Agriculture", "USDA, scanned by Internet Archive", "1941",
               "PDF image 15, chief photographer; candidate context only", A),
        dict(source(P+"forman", MUSEUM, "Jean Forman: portrait, signed enlistment and biography",
               "Hadrien Bachelerie and Joris Brouard", "Musée de la Résistance en ligne / Fondation de la Résistance", None,
               "Légende: signed September 14, 1940; Contexte historique: Paris trade, Navy and Free French service", B),
             archival_identifier="SHD GR 28 P 4 230/10; GR 16 P 228711"),
        dict(source(P+"shd", SHD, "Dossiers individuels des agents des réseaux",
               "Service historique de la Défense", "Service historique de la Défense, Vincennes", None,
               "PDF image 257, individual dossier, first group; linked file covers 1940–1948", A),
             archival_identifier="GR 28 P 4 230/10"),
        source(P+"gazette", "https://newspaperarchive.com/cedar-rapids-gazette-dec-14-1939-p-58/",
               "10-20-30 Years Ago In The Gazette Highlights", None, "Cedar Rapids Gazette", "1939-12-14",
               "Archive image locator 58, retrospective press-tour mention; not an established match", C),
        source(P+"shanghai", "https://www.virtualshanghai.net/Asset/Source/bnBook_ID-2712_No-01.pdf#page=7",
               "Index to Shanghai Municipal Police records", None, "Virtual Shanghai, archival inventory", None,
               "PDF image 7, Box 2, Roll 1, file 81; paired names only, not the file contents", B),
        source(P+"roster", "https://ossog.info/personnel.html", "Office of Strategic Services Operational Groups: Personnel",
               None, "OSS Operational Groups veteran history project", None,
               "Yugoslavia roster, T. S. Fornowski; France group entry, W. G. Formeca; not evidence of earlier work", C),
        source(P+"spokane", "https://ossog.info/italy/spokane-sewanee.html", "Spokane: participant history and roster",
               "Caesar Civitella, from Arnold Lorbeer's report", "OSS Operational Groups veteran history project", None,
               "Personnel section, William Formeca without a middle initial, listed in 1945", C),
        source(P+"gao", "https://www.gao.gov/products/b-179079", "Decision B-179079",
               "U.S. General Accounting Office", "Government Accountability Office", "1973-11-13",
               "Same initialized name in a later federal decision; excluded from wartime chronology", A),
        source(P+"ipn", "https://archiwum.ipn.gov.pl/download/1/18434/1-34074.pdf#page=108",
               "Biuletyn Instytutu Pamięci Narodowej, nos. 8–9 (2011)", None, "Institute of National Remembrance",
               "2011", "PDF image 108, paragraph listing Polish names in OSS Yugoslavia, grade T/5; no pre-service employer", B),
        source(P+"film", "https://fileserver-az.core.ac.uk/download/pdf/61968284.pdf#page=142",
               "Film history thesis, discussion of international production", None, "CORE repository copy", None,
               "PDF image 142, note 378, Jack Melville Forrester; lack of wartime bridge", C),
        source(P+"yearbook", "https://upload.wikimedia.org/wikipedia/commons/8/8b/The_Scottonian_%28IA_scottonian1925tole%29.pdf#page=127",
               "The Scottonian", None, "Scottonian yearbook, Internet Archive scan", "1925",
               "PDF image 127, exact name with a school role; not linked to OSS", C),
        source(P+"missouri", "https://www.sos.mo.gov/CMSImages/Archives/Census/Ag_1850/Ag_1850_Shelby.pdf#page=1",
               "1850 U.S. census of agriculture: Shelby County", "United States Census", "Missouri State Archives",
               "1850", "PDF image 1, nineteenth-century George Forstner; earlier namesake", A),
        source(P+"scots", "https://lochgellywm.wordpress.com/ww2-names/", "Lochgelly War Memorial: Second World War names",
               None, "Lochgelly War Memorial historical transcription", None,
               "Robert Forsyth identified as a Scots Guards guardsman, not corroboration of the OSS technical sergeant", C),
    ]
    orgs = [dict(supplied_organization(db, key, oid, name), key=P+key) for key, oid, name in (
        ("ffl", "e69cd54a-0807-54a9-b819-01cae8268999", "Free French Forces"),
        ("navy", "dfa80bf9-ae5a-5d14-a3dd-6a6aa87fa192", "French Navy"),
    )]
    reviews = {}
    for row, (name, box, status, _, explanation, action, context) in CASES.items():
        reviews[row] = (name, box, "not_started", 0, "ambiguous" if status == I else "unresolved",
                        status, None, explanation, f"Box {box}: {action}", ("army",)+context, [])
    forman_id = ("The original prints Jean Forman, places Lt. in the adjacent middle field, and marks him French. "
                 "The French defense inventory locates an individual file in this name, and the museum biography, based on the defense files, dates promotion to lieutenant in June 1943. "
                 "This is a high-confidence match, not proof of a direct OSS transfer or start date.")
    reviews[16] = ("Jean Forman", 243, "not_started", 0, "high_confidence", R, None, forman_id,
                   "Box 243: compare the OSS and French defense personnel files for the first American liaison or posting and any intervening duty.",
                   (), [
        result(None, None, "Leather-goods worker", "employment", "high", B, "Prewar Paris; exact dates unknown", "documented_prewar",
               "The archive-based biography places Forman in the Paris leather-goods trade before he specialized as an electrician.",
               "It names no leather-goods firm and does not establish this was his last civilian job before service.",
               ("forman",), ("index", "shd"), field="unnamed", location=("Paris", None, "France")),
        result("navy", "Marine", "Navy electrician; quartier-maître de 1re classe", "military_assignment", "high", B,
               "At general mobilization; exact Navy dates unstated", "documented_prewar",
               "The biography records Forman serving in the French Navy as a first-class quartermaster, using his electrical specialty after mobilization.",
               "This is military duty, not a civilian electrician job. The biography places it before the Free French affiliation.",
               ("forman",), ("index", "shd")),
        result("ffl", "Forces françaises libres", "Free French Forces serviceman", "military_assignment", "high", B,
               "Biographical incorporation date July 11, 1940; signed September 14, 1940", "documented_prewar",
               "Forman signed the Free French Forces enlistment on September 14, 1940. The museum separately reports incorporation in July and reassignment to air infantry that November.",
               "The signed date is not the date of first incorporation, separation or a U.S. appointment. No immediate OSS handoff is established.",
               ("forman",), ("index", "shd"), start="1940-07-11"),
    ])
    bundle = assemble(db, started, completed, docs, orgs, reviews, prefix=P, page=151,
                      reviewer="Before OSS: page 151 documentary and disambiguation closeout")
    for doc in bundle["sources"]:
        doc["access_date"] = "2026-12-01"
    for update, attempt in zip(bundle["person_updates"], bundle["research_attempts"], strict=True):
        row = int(attempt["key"].rsplit("-", 1)[1])
        query = CASES[row][3] if row != 16 else "Jean Forman / Forman, Jean; French defense files, French Navy, Free French enlistment and before-war occupation"
        notes = CASES[row][4] if row != 16 else "No immediate OSS appointment, civilian electrical employer, or last civilian date inferred."
        attempt.update(query_text=f"Printed p. 151/{row}: {query}; original index and applicable pinned comparison.",
                       query_variant_type="archival_research_and_disambiguation", rejection_reasons=notes)
        if row == 16:
            update.update(commissioned_officer=True, allied_or_foreign_personnel=True)
        if row == 25:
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
