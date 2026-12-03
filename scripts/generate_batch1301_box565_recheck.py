"""Review twelve single-log dispositions in Box 565 across two printed pages."""

import argparse
from contextlib import closing
from datetime import datetime
import json
from pathlib import Path
import sqlite3
from zipfile import ZipFile

from oss_research.evidence import EvidenceBundle
from oss_research.sources.army_bulk import (
    ARMY_BULK_MEMBER, ARMY_BULK_RECORDS, ARMY_BULK_SHA256, historical_entry_date,
)
from scripts.audit_protocol_dispositions import audit_dispositions
from scripts.compare_reviewed_army_fields import compare
from scripts.count_army_name_candidates import count_candidate_prefixes
from scripts.generate_batch1061_bundle import sources as official
from scripts.generate_batch1064_opening_bundle import A, ROOT, source
from scripts.generate_batch1163_page253_documentary import result
from scripts.generate_batch1166_page256_documentary import assemble
from scripts.generate_batch1270_access_resolutions import TIMELINE, index_doc
from scripts.generate_batch1276_box527_recheck import ARCHIVE, C, HQ, OCCUPATION, OLD, TEMPORAL, Case, existing_org
from scripts.generate_batch1280_box541_recheck import ARMY_ID

DATE = "2026-12-03"
OUT = ROOT / f"research/evidence-box565-recheck_batch-1301_{DATE}.json"
BOX, LOCATION = 565, "230/86/37/06"
NUNEZ, NUNN, NYARADY = (345, 41), (345, 43), (346, 4)
INTERVIEW = "https://digitalcollections.hoover.org/internal/media/dispatcher/331573/full#page=22"
ROSTER = "https://digitalcollections.hoover.org/internal/media/dispatcher/331574/full#page=14"
SAE = "https://saearchives.net/wp-content/uploads/2023/10/"
STUDENT = SAE + "1937_Mar_the_record_Vol57_No1__.pdf#page=34"
CAPTAIN = SAE + "1945_Aug_the_record_Vol65_No3__.pdf#page=18"
OXY = "https://www.oxy.edu/academics/global-engagement/young-initiative/events/unburying-operation-sparrow-dr-jason-bell-oxys"
FRYE = "https://dokumen.pub/the-correspondence-of-northrop-frye-and-helen-kemp-1932-1939-volume-2-9781442681040.html"
DAVIN = "https://api.pageplace.de/preview/DT0400.9781988592350_A49451634/preview-9781988592350_A49451634.pdf#page=25"
WMC = "https://www.marxists.org/history/usa/pubs/new-masses/1943/v46n06-feb-09-1943-NM.pdf#page=23"
WMC_TESTIMONY = "https://ncph.org/wp-content/uploads/2025/03/World-War-II-and-the-American-Home-Front-Volume-2.pdf#page=107"
UAW = "https://reuther231.lib.wayne.edu/node/15450"
DEHN = "https://sirismm.si.edu/EADpdfs/AAA.dehnadop.pdf#page=14"
NYDEN = "https://uniset.ca/ps21/barbarasatenberg_engagement.pdf#page=1"

CASES = {
    (345, 39): Case("Amelia O Nuessle", (0, 0, 0), "unresolved", ARCHIVE,
        "The Smithsonian Dehn finding aid lists Amelia Nuessle without the initial or individual correspondence dates. The file span crosses the war and does not prove a job. P-1 is the printed grade.",
        "Inspect the signed appointment, dated correspondence and previous civilian work; verify the middle name.", ("dehn",)),
    (345, 42): Case("Grace A Nunn", (0, 0, 1), "unresolved", ARCHIVE,
        "The one literal Army candidate has a different initial. The printed civilian Caf-4 grade cannot identify a workplace; no inspected contemporary namesake had a second bridge.",
        "Obtain the signed civilian application, middle name and previous employer."),
    (345, 44): Case("Jean C Nunn", (0, 1, 1), "unresolved", ARCHIVE,
        "One Army name-band record omits the initial and one differs. Wartime newspaper references to a Jean Nunn without C or an OSS link do not establish this P-2 filing's identity or a preceding institution.",
        "Request the signed full name, civilian appointment and work history."),
    (345, 45): Case("Jeane M Nunn", (0, 0, 0), "unresolved", ARCHIVE,
        "The printed given name ends in e and the initial is M. Jean and Jeanne searches did not link a candidate to the Caf-4 filing or earlier work. Jean C Nunn remains a distinct filing.",
        "Check signed spelling, middle name and original appointment before researching any namesake."),
    (346, 2): Case("David T Nutt", (1, 0, 3), "unresolved", ARCHIVE,
        "The index supplies no rank or protected reference. One literal Army candidate has T and three differ. A same-name modern military reference does not document WWII service or a prior civilian job.",
        "Verify signed full name and military or civilian status, then check dated work history."),
    (346, 3): Case("Gloria Nuttal", (0, 0, 0), "unresolved", ARCHIVE,
        "The index gives Caf-4 and the single-l surname Nuttal. A much later British namesake notice does not connect the name to an OSS appointment; double-l leads likewise lack a bridge.",
        "Verify signed surname, prior names if recorded, civilian appointment and prior work."),
    (346, 5): Case("Margaret G Nyberg", (0, 0, 0), "unresolved", ARCHIVE,
        "The P-1 filing gives initial G and no protected reference. Dated namesake leads do not corroborate the full name, wartime appointment or pre-OSS work.",
        "Request signed full name, date of civilian appointment and prior employer."),
    (346, 6): Case("Paul Y Nyden", (0, 0, 0), "unresolved", ARCHIVE,
        "A later local newspaper names Paul Y. Nyden in public welfare. It does not establish that the P-2 filing belongs to the same person or identify pre-OSS work.",
        "Verify the signed full name, original civilian appointment and earlier work; do not project the later role backward.", ("nyden",)),
    (346, 8): Case("June M Nygaro", (0, 0, 0), "unresolved", ARCHIVE,
        "The print gives Nygaro and Caf-8. Searches using the exact name and variants do not corroborate a replacement spelling or a workplace.",
        "Inspect the original jacket for the signed spelling, appointment date and prior employer."),
}

# Printed name, literal name band, entry date code, civilian code, manual image, category.
CARDS = {
    NUNEZ: ("Jose R Nunez", (2, 2, 11), "100543", "449", 173, "Printing and publishing occupation, not elsewhere classified"),
    NUNN: ("Guy T Nunn", (1, 0, 0), "240443", "039", 171, "Professional occupation, not elsewhere classified"),
    NYARADY: ("Julius Nyarady", (1, 0, 0), "060442", "043", 171, "Decorator or window dresser"),
}
RANKS = {
    (345, 39): "P-1", NUNEZ: "Sgt", (345, 42): "Caf-4", NUNN: "M/Sgt",
    (345, 44): "P-2", (345, 45): "Caf-4", (346, 2): None, (346, 3): "Caf-4",
    NYARADY: "T-4", (346, 5): "P-1", (346, 6): "P-2", (346, 8): "Caf-8",
}


def validate_baseline(db, archive):
    selected = {(r["source_page"], r["source_row_number"]) for r in
                audit_dispositions(db, limit=500, single_attempt=True)["people"]
                if r["box_number"] == BOX}
    if selected != CASES.keys() | CARDS.keys():
        raise ValueError("Recheck the original Box 565 single-log dispositions.")
    fields = {(r["page"], r["row"]): r for r in compare(db, archive, 345, 346, True, True)["rows"]
              if (r["page"], r["row"]) in selected}
    if fields.keys() != CARDS.keys():
        raise ValueError("Recheck protected-field eligibility for Box 565.")
    for k, field in fields.items():
        hits = [(m["name_alignment"], m["army_entry_date_code"], m["civilian_occupation_code"],
                 m["private_card_context"]["layout"]) for m in field["matches"]]
        if (field["shared_identifier"] or field["comparison_basis"] != "exact_eight_digit"
                or hits != [("name_agrees", *CARDS[k][2:4], "enlistment")]):
            raise ValueError(f"Recheck the nonshared comparison at {k}.")
    names = []
    for pg,r,l,f,m,loc,rank in db.execute("""SELECT source_page,source_row_number,last_name,first_name,
        middle_name_or_initial,archive_location,rank_raw FROM source_records
        WHERE source_page BETWEEN 345 AND 346 AND box_number=?""", (BOX,)):
        k = pg, r
        if k in selected:
            if (loc, rank) != (LOCATION, RANKS[k]):
                raise ValueError(f"Recheck printed location or rank at {k}.")
            names.append((k, l, f, m))
    with ZipFile(archive) as z, z.open(ARMY_BULK_MEMBER) as stream:
        bands, n, digest = count_candidate_prefixes(names, stream)
    if (n, digest) != (ARMY_BULK_RECORDS, ARMY_BULK_SHA256) or bands.keys() != selected:
        raise ValueError("Recheck the pinned Army corpus and Box 565 names.")
    for k, b in bands.items():
        actual = b["middle_agrees"] + b["middle_not_required"], b["middle_absent"], b["middle_differs"]
        if actual != (CARDS[k][1] if k in CARDS else CASES[k].counts):
            raise ValueError(f"Recheck the literal Army name band at {k}.")


def page_bundle(db, page, started, completed):
    p = f"b1301-p{page}-"
    idx, army, tech, codes = official()
    docs = [
        dict(index_doc(idx, p, page, 39 if page == 345 else 2, BOX),
             locator=f"Printed p. {page}, selected Box {BOX} rows, {LOCATION}"),
        dict(army, key=p+"army", locator="Pinned Army extract; mutually checked names, protected references and selected civilian category fields"),
        dict(tech, key=p+"tech", locator="PDF images 44–46; enlistment card layout, Army entry and civilian fields"),
        source(p+"timeline", TIMELINE, "Office of Strategic Services: Timeline", None, "National Archives", None,
               "Formal OSS creation in June 1942; not a date of individual appointment", A),
        source(p+"hq", HQ, "OSS HQ & HQ DET: Personnel Lists and Card Files", "Office of Strategic Services", "National Archives", None,
               "Box 100, locating aids only, not inspection of the signed jacket", A),
    ]
    for img in sorted({card[4] for k, card in CARDS.items() if k[0] == page}):
        docs.append(dict(codes, key=p+f"code-{img}", stable_url=codes["stable_url"]+f"#page={img}",
                         locator=f"PDF image {img}; visually checked historical civilian category"))
    orgs = [existing_org(db, p+"army-org", ARMY_ID)]
    if page == 345:
        orgs += [
            existing_org(db, p+"oxy-org", "2edee5f1-742f-5f1c-9caf-e4aa52037367"),
            existing_org(db, p+"wmc-org", "0d10f6c3-7e28-5022-bab2-4a167e95d889"),
            dict(key=p+"merton", canonical_name="Merton College, University of Oxford", historical_name="Merton College",
                 organization_type="university college", sector="academia_and_research", city="Oxford", country="United Kingdom",
                 parent_organization_id="2541747c-7e73-57f7-9369-83da5b0abfac",
                 normalization_notes="Merton College is a particular Oxford college. Student affiliation, not evidence of university employment."),
        ]
        details = (
            ("dehn", DEHN, "Adolf Dehn and Virginia Dehn papers: finding aid", None, "Archives of American Art, Smithsonian Institution",
             None, "Box 2, N–O correspondence, collection folder range rather than a date for Amelia Nuessle", A),
            ("student", STUDENT, "Guy Nunn Named Rhodes Scholar", None, "The Record of Sigma Alpha Epsilon",
             "1937-03", "Image 34; reports Occidental senior status and December 1936 scholarship selection", C),
            ("captain", CAPTAIN, "Capt. Guy T. Nunn, Jr.", None, "The Record of Sigma Alpha Epsilon",
             "1945-08", "Image 18; exact service name with suffix, captain, Occidental College and Rhodes scholarship", C),
            ("oxy", OXY, "Unburying Operation Sparrow: Dr. Jason Bell on Oxy’s Secret War Hero",
             "Luke Wentzien and Ariani Ray", "Occidental College", "2026-10-07",
             "Alumnus profile ties the scholarship student and Rhodes Scholar to wartime OSS service", "B_authoritative_institutional"),
            ("frye", FRYE, "The Correspondence of Northrop Frye and Helen Kemp, 1932–1939, Volume 2",
             "Northrop Frye; edited by Robert D. Denham", "University of Toronto Press", "1996",
             "Letter 239 (January 12, 1939), pp. 840–841; biographical directory, Guy T. Nunn, p. 929", C),
            ("davin", DAVIN, "The General and the Nightingale: Dan Davin’s War Stories",
             "Janet Wilson, editor", "Otago University Press", "2020",
             "Introduction, PDF image 25; includes Guy Nunn among the American Rhodes scholars at Oxford in Davin’s circle", C),
            ("wmc", WMC, "New Masses: report on the Sleepy Lagoon case", None, "New Masses", "1943-02-09",
             "Printed p. 22; describes Guy Nunn as War Manpower Commission minority-groups representative", C),
            ("wmc-study", WMC_TESTIMONY, "Latino History of the World War II Home Front",
             None, "National Park Service (National Council on Public History copy)", None,
             "Printed p. 97 and note 106; cites Guy T. Nunn’s October 8, 1942 testimony, Carey McWilliams Papers, Box 27", C),
            ("uaw", UAW, "UAW Radio Department Records", None, "Walter P. Reuther Library, Wayne State University",
             None, "Department history; postwar broadcasting work, not evidence of pre-OSS employment", "B_authoritative_institutional"),
        )
    else:
        orgs.append(dict(key=p+"fifth", canonical_name="U.S. Fifth Army", historical_name="Fifth Army",
                         organization_type="field army", sector="military", country="United States",
                         parent_organization_id=ARMY_ID,
                         normalization_notes="The interview says Fifth Army in Italy. Do not narrow it to Headquarters or a named subordinate unit."))
        details = (
            ("interview", INTERVIEW, "OSS examination board interviews at Caserta", "Office of Strategic Services",
             "Hoover Institution Library & Archives", "1944-05",
             "Image 22, printed p. 22, interview LXXXIX; Army entry and transfer from Fifth Army, Italy", A),
            ("roster", ROSTER, "Index of OSS examination board interviews", "Office of Strategic Services",
             "Hoover Institution Library & Archives", None, "Image 14, entry 393; Julius Nyarady, corporal", A),
            ("nyden", NYDEN, "The Herald Statesman, Yonkers: later local notices", None, "The Herald Statesman (Old Fulton reproduction)",
             None, "Image 1, later Paul Y. Nyden public welfare mention; neither wartime appointment nor earlier employer", C),
        )
    for detail in details:
        docs.append(source(p+detail[0], *detail[1:]))
    cases = {r: (c.name, BOX, OLD, 2, c.identity, c.status, None, c.assessment,
                 f"Box {BOX}: {c.follow}", ("army", "hq", *c.refs), [])
             for (pg, r), c in CASES.items() if pg == page}
    for k, (name, _, date_code, code, image, label) in CARDS.items():
        pg, r = k
        if pg != page:
            continue
        day = historical_entry_date(date_code)
        bridge = f"The indexed name and exact nonshared protected field match the {day} Army entry card."
        refs = ["army", "tech", "timeline", f"code-{image}"]
        status, identity, variants = OCCUPATION, "high_confidence", None
        follow = "Request the named printing or publishing workplace and first dated OSS orders."
        basis = "documented_prewar" if k == NYARADY else "temporal_relation_uncertain"
        timing = ("The card records the category before formal OSS creation, but does not give a workplace or dates of civilian work."
                  if k == NYARADY else "The 1943 card records a civilian occupation category, not a job title, employer or individual OSS start date.")
        roles = [result(None, None, f"{label} (Army civilian category)", "unknown", "medium", A,
                        f"Recorded {day}", basis, f"The matched card records civilian category {code}: {label.lower()}.",
                        timing, ("army", f"code-{image}"), ("tech", "timeline"))]
        if k == NUNN:
            bridge += (" The 1945 fraternity report names Guy T. Nunn Jr. and connects him to Occidental and the Rhodes award. "
                       "Occidental independently connects its alumnus to OSS. The index grade M/Sgt and later reported captain are "
                       "separate observations; no commission date was established.")
            status, variants = TEMPORAL, ["Guy T. Nunn Jr."]
            follow = ("Request the first OSS transfer and original commission orders. Check the signed War Manpower Commission "
                      "appointment and departure date and obtain the October 1942 testimony from the McWilliams Papers.")
            refs += ["student", "captain", "oxy", "frye", "davin", "wmc", "wmc-study", "uaw"]
            roles += [
                result("army-org", "United States Army", "Army entry", "military_assignment", "high", A,
                       "Matched Army entry April 24, 1943; OSS service documented later", "documented_prewar",
                       "The matched Army card records Army entry in April 1943 before the documented 1944 OSS service.",
                       "The specific Army unit and intervening orders are unverified. This is not described as a direct transfer.",
                       ("army",), ("tech", "captain", "oxy"), start=day),
                result("oxy-org", "Occidental College", "Undergraduate student", "student", "high", C,
                       "Senior at time of the December 1936 Rhodes selection, reported March 1937", "documented_prewar",
                       "The March 1937 fraternity report names Guy Nunn as an Occidental senior and Rhodes Scholar.",
                       "The later obituary-style wartime notice and the college confirm affiliation. The evidence is attendance, not employment.",
                       ("student", "captain"), ("oxy",), start="1936", location=("Los Angeles", "California", "United States")),
                result("merton", "Merton College", "Rhodes Scholar and undergraduate", "student", "high", C,
                       "Contemporary letter January 1939 and B.A. in 1939 reported in its scholarly edition", "documented_prewar",
                       "The Frye correspondence and scholarly directory identify Guy T. Nunn, California Rhodes Scholar, with Merton College and a 1939 B.A.",
                       "The degree and student connection do not establish employment or continuous residence through the separately reported 1943 M.A.",
                       ("frye",), ("student", "davin"), end="1939", location=("Oxford", None, "United Kingdom")),
                result("wmc-org", "War Manpower Commission", "Minority-groups representative (qualified match)",
                       "government_assignment", "medium", C, "October 1942 testimony; February 1943 contemporary report",
                       "documented_prewar",
                       "A contemporary report identifies Guy Nunn as a War Manpower Commission representative in Los Angeles. A historical study cites testimony by Guy T. Nunn.",
                       "Name, initial, region and chronology agree, but a signed personnel crosswalk was not located. Start and departure dates and last-employer status are unverified.",
                       ("wmc", "wmc-study"), ("army",), location=("Los Angeles", "California", "United States")),
            ]
        elif k == NYARADY:
            identity, status = "confirmed", TEMPORAL
            bridge += (" At Caserta the OSS board records the same complete name and matching protected reference. "
                       "The interview gives corporal, while the personnel index gives T-4; both are preserved without inferring a promotion date.")
            follow = "Retrieve original Fifth Army subunit and March 1944 transfer orders, and the named civilian decorating or display-work employer."
            refs += ["interview", "roster"]
            roles += [
                result("fifth", "Fifth Army", "Military assignment; subordinate unit not stated", "military_assignment", "confirmed", A,
                       "Explicit transfer from Fifth Army in Italy in March 1944", "explicit_immediate",
                       "Nyarady’s own interview records assignment to OSS from Fifth Army in Italy in March 1944.",
                       "The interview names the field army, not an exact subunit, first assignment date or signed effective day. The next interview’s civilian stonecutting is not his.",
                       ("interview",), ("roster", "army"), immediate=True, location=(None, None, "Italy")),
                result("army-org", "Army", "Army entry and infantry basic training", "military_assignment", "high", A,
                       "Army entry dated April 6, 1942 by the matched card; interview agrees on month",
                       "documented_prewar", "The matched card dates April 1942 entry, and the OSS interview records infantry basic training.",
                       "The entry predates formal OSS creation and is separate from the later Fifth Army assignment; no training location is stated.",
                       ("army", "interview"), ("tech", "timeline"), start=day),
            ]
        cases[r] = (name, BOX, OLD, 2, identity, status, variants, bridge, f"Box {BOX}: {follow}", tuple(refs), roles)
    out = assemble(db, started, completed, docs, orgs, cases, page=page, prefix=p, reviewer="Before OSS: Box 565 documentary review")
    for doc in out["sources"]:
        doc["access_date"] = DATE
    for a in out["research_attempts"]:
        r = int(a["key"].rsplit("-", 1)[-1])
        k = page, r
        n = CARDS[k][1] if k in CARDS else CASES[k].counts
        a.update(query_text=f"{cases[r][0]}: NARA index and Army context, exact and variant names, OSS, employment and institutional or press sources.",
                 query_variant_type="single_log_disposition_manual_revisit",
                 research_notes=f"Literal Army name band: {n[0]} compatible or initial not required, {n[1]} missing initial, {n[2]} differing initial. Records, not people.",
                 rejection_reasons=cases[r][7] if k in CASES else
                 "No exact named civilian employer was verified; a category code, later workplace, or uncertain commission does not establish one.")
    for u in out["person_updates"]:
        old, = db.execute("SELECT archival_review_priority FROM person_entities WHERE person_id=?", (u["person_id"],)).fetchone()
        if old in {"high", "critical"}:
            u["archival_review_priority"] = old
    return out


def build(db, archive, started, completed):
    if datetime.fromisoformat(completed) < datetime.fromisoformat(started):
        raise ValueError("End precedes start.")
    db.execute("PRAGMA temp_store=MEMORY")
    validate_baseline(db, archive)
    left, right = (page_bundle(db, page, started, completed) for page in (345, 346))
    left["bundle_version"] = "b1301-box565-v1"
    for k in ("sources", "organizations", "affiliations", "claims", "person_updates", "research_attempts"):
        left[k].extend(right[k])
    return left


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--database", type=Path, required=True)
    cli.add_argument("--army-zip", type=Path, required=True)
    cli.add_argument("--started", required=True)
    cli.add_argument("--completed", required=True)
    args = cli.parse_args()
    with closing(sqlite3.connect(args.database.resolve().as_uri() + "?mode=ro&immutable=1", uri=True)) as db:
        bundle = build(db, args.army_zip, args.started, args.completed)
    EvidenceBundle.model_validate(bundle)
    OUT.write_text(json.dumps(bundle, ensure_ascii=False, indent=2)+"\n", encoding="utf-8")
