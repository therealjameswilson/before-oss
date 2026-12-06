"""Close out Box 683 without equating Army intake with OSS transfer."""

import argparse
from contextlib import closing
from datetime import datetime
import json
from pathlib import Path
import sqlite3

from oss_research.evidence import EvidenceBundle
from oss_research.sources.army_bulk import ARMY_BULK_SHA256, _tokens, _verified_scan, historical_entry_date
from oss_research.sources.army_name_leads import NameProbe, scan_name_leads_bounded
from scripts.compare_reviewed_army_fields import plan
from scripts.generate_batch1061_bundle import sources as official
from scripts.generate_batch1064_opening_bundle import A, B, ROOT, source
from scripts.generate_batch1163_page253_documentary import result
from scripts.generate_batch1166_page256_documentary import assemble
from scripts.generate_batch1270_access_resolutions import index_doc
from scripts.generate_batch1276_box527_recheck import ARCHIVE, C, TEMPORAL, existing_org
from scripts.generate_batch1280_box541_recheck import ARMY_ID
from scripts.generate_batch1388_box652_closeout import EARLY, ENTRY, OPEN, RES

DATE, BOX, PAGE, P = "2026-12-06", 683, 412, "b1419-box683-"
OUT = ROOT / f"research/evidence-box683-closeout_batch-1419_{DATE}.json"
REVIEWER = "Before OSS: Box 683 documentary review"
H, U, X, PR = "high_confidence", "unresolved", "conflicting", "probable"
ID, VER, OCC, CON = "needs_identity_review", "verified_employer_found", "occupation_only_found", "conflicting_sources"
SCHLES = ("The byline and wartime chronology in Arthur M. Schlesinger Jr.'s first-person account match "
          "the presidential-library biography and NYPL papers description. A contemporary college newspaper identifies "
          "the same initialized and suffixed name as a Henry award recipient. The later intake card is not his first OSS appointment.")
SCHLANGEN = ("The National Park Service names the uncommon exact Robert Schlangen and places his arrival from the State "
             "Department in a June 1942 training class. It does not identify the State Department title or first payroll date. "
             "The unnumbered filing has no independent bridge to the literal Army lead.")

# Printed name and grade; prior review state and count; revised assessment.
ROWS = {
    19: ("Leo J Schick", "", ARCHIVE, 3, U, ARCHIVE, (), None,
         "The unnumbered filing has neither a bounded literal Army hit nor an independent bridge to a similar obituary name.",
         "Find the signed name, branch or locality before assigning a dated employer."),
    20: ("William O Schieffelin", "M SGT", ARCHIVE, 3, H, OCC, (), None,
         "Exact initialized name and unshared field select a February 1942 Army intake recording a financial-institution clerks category. "
         "That category does not name a bank; William J. and William Jay Schieffelin are not this match.",
         "Find the named institution and first Army posting, not a namesake's company."),
    21: ("Robert M Schiff", "", ARCHIVE, 3, U, ID, (), None,
         "The unnumbered filing returns the same literal candidate as the adjacent numbered PFC filing. Only row 22 can link to the Army card by its protected field.",
         "Compare both signed jackets. Keep both profiles and withhold the numbered filing's career from this one."),
    22: ("Robert M Schiff", "PFC", ARCHIVE, 3, H, TEMPORAL, (), None,
         "The rank-bearing filing's exact Army match dates March 1943 intake and a miscellaneous manufacturing category. "
         "The unnumbered neighbor remains a separate person entity pending independent evidence.",
         "Find the named manufacturer and first date or unit of OSS assignment."),
    23: ("Gertrude M Schiffauer", "CAF-5", ARCHIVE, 3, U, ARCHIVE, (), None,
         "The civilian grade, exact initialized name, and same-surname Pennsylvania newspaper index leads do not provide a dated appointment or corroborating identifier.",
         "Request the signed appointment and evidence of earlier civilian work."),
    24: ("Marcus A Schillace", "CPL", ARCHIVE, 5, H, TEMPORAL, (), None,
         "Exact field and name select an April 1942 intake and salespersons category, without employer or sales specialty. No dated local work record corroborates an organization.",
         "Find the employer and first military posting; salespersons is a broad category."),
    25: ("Marian M Schillinger", "CAF-5", ARCHIVE, 5, U, ARCHIVE, (), None,
         "This civilian-grade row lacks a direct pre-OSS appointment and the exact-name checks do not resolve a federal employer.",
         "Seek the signed work-history statement or a matching department roster."),
    26: ("Hollis R Schilt", "T-5", ARCHIVE, 5, H, TEMPORAL, (), None,
         "The December 1942 exact Army card records Enlisted Reserve Corps intake, not activation or a first assignment. The civilian category is not resolved.",
         "Identify active-duty orders and a separately dated civilian workplace."),
    27: ("Stuart B Schimmel", "", ARCHIVE, 5, H, TEMPORAL, ("bookplate",), None,
         "Exact Army name and full field identify March 1944 intake. The auction catalogue's later book collector has an agreeing name and birth year, "
         "but does not name any wartime service or early job.",
         "Request the intake work statement and original assignment; a later collecting interest is not employment."),
    28: ("Charles J Schimpf", "", ARCHIVE, 5, H, TEMPORAL, (), None,
         "Exact initialized name and Army field date July 1943 intake. The occupational group heading does not identify a specialty or named employer.",
         "Locate signed duty orders and a contemporaneous civilian job record."),
    29: ("B P Schinchirimini", "", ARCHIVE, 5, U, ARCHIVE, (), None,
         "The PDF prints B in the first-name column and P in the middle-initial column. There is no evidence that this is either an expanded name or the adjacent Peter F. filing.",
         "Find the signed full name and compare the two jackets without presuming a link."),
    30: ("Peter F Schinchirimini", "T-5", CON, 5, X, CON, (), None,
         "The nonshared exact field selects a materially different Army name and the initialized literal probe does not resolve it. "
         "Neither that alternate record nor the B. P. filing supplies Peter's chronology.",
         "Compare his signed Army and OSS names and fields. Withhold the contradictory card's facts."),
    31: ("James C Schindler", "", ARCHIVE, 5, H, TEMPORAL, (), None,
         "Exact name and field identify a November 1942 reserve-component entry and a draftsmen category. Neither indicates an employing drafting firm or an activation date.",
         "Find the civilian firm and the first active-duty orders."),
    32: ("Harold H Schiowitz", "", ARCHIVE, 5, U, ID, (), None,
         "One unlinked literal Army card cannot connect the unnumbered OSS filing to the candidate's earlier job or duty.",
         "Seek a protected comparison field or independently documented locality and posting."),
    33: ("Charles N Schirone", "", ARCHIVE, 5, U, ARCHIVE, (), None,
         "An initialized name without rank or an Army literal hit does not distinguish the possible directory candidates.",
         "Find the complete signed name and a wartime unit or earlier workplace in a dated source."),
    34: ("Francis J Schlack", "", ARCHIVE, 5, H, TEMPORAL, (), None,
         "Name and nonshared exact field identify September 1942 Army intake and a combined chauffeuring and driving category, not a vehicle actually driven or company.",
         "Find the specific civilian work and date of the first OSS assignment."),
    35: ("Louis A Schlafani", "", ARCHIVE, 5, H, OCC, (), ["Louis A. Sclafani"],
         "The unique complete field and Louis A. link the printed Schlafani to the Army's Sclafani spelling. The June 1941 record lists "
         "a residual construction group, without contractor. Preserve both spellings.",
         "Verify the signed name and find the construction employer and first posting."),
    36: ("Adrian A Schlaht", "", ARCHIVE, 6, H, TEMPORAL, (), None,
         "Exact initialized name and field identify February 1943 intake and the welders and flame-cutters group, not a named shop or either exact trade individually.",
         "Find the earlier employer without guessing from the occupational group."),
    37: ("Kermit F Schlamb", "", ARCHIVE, 5, U, ARCHIVE, (), None,
         "The literal Army probe missed; distinctive initials alone do not establish pre-OSS work.",
         "Find signed appointment and a contemporary source that identifies his earlier role."),
    38: ("Robert Schlangen", "", "completed", 5, H, "completed", ("nps",), None,
         SCHLANGEN, "Request the original State Department posting and OSS entry orders; do not assign an earlier occupation from the literal lead."),
    39: ("Frederick C Schlein", "", ARCHIVE, 5, U, ID, (), None,
         "There is one literal Army lead, but the printed field is outside the exact eight-character comparison. "
         "The separately indexed Frederick C. Schlien, with its own unresolved discrepancy, has not been linked.",
         "Compare the original Schlein and Schlien signed jackets before attributing the literal entry."),
    40: ("Arthur M Schlesinger", "", VER, 6, H, VER,
         ("memoir", "chace", "lbj", "nypl-arthur", "crimson", "harvard", "rg208", "pringle"), None,
         SCHLES, "Find the signed appointment and payroll dates for both information offices. Do not project the later Army intake backward."),
    41: ("Edmond Schlesinger", "", ARCHIVE, 5, PR, ID, ("nypl-edmond", "louisville-edmond"), ["Schlesinger, Edmond"],
         "The NYPL wartime correspondence files name Edmond Robert Schlesinger and the Louisville record describes a soldier and journalist. "
         "The likely candidate remains unlinked to an OSS posting. Neither the spelling Edmund nor another European namesake is a documented alias.",
         "Resolve the candidate from signed records; locate the newspaper name and dates before attributing employment."),
    42: ("Aline B Schletter", "", ARCHIVE, 5, U, ARCHIVE, (), None,
         "The prefixed field is outside the exact Army intake crosswalk and the unexpanded name returned no bounded literal candidate.",
         "Find the signed appointment and dated previous work without assuming the prefix indicates a particular branch."),
}

# Compact comparison signatures only; no service fields or conflicting name retained.
CARDS = {
    20: ("name_agrees", "250242", "106", ENTRY),
    22: ("name_agrees", "110343", "513", ENTRY),
    24: ("name_agrees", "070442", "175", ENTRY),
    26: ("name_agrees", "121142", "992", RES),
    27: ("name_agrees", "310344", "992", ENTRY),
    28: ("name_agrees", "100743", "400", ENTRY),
    30: ("name_conflict", "070543", "992", ENTRY),
    31: ("name_agrees", "201142", "048", RES),
    34: ("name_agrees", "240942", "736", ENTRY),
    35: ("name_conflict", "260641", "732", ENTRY),
    36: ("name_agrees", "080243", "485", ENTRY),
    40: ("name_agrees", "070345", "097", ENTRY),
}
LITERAL = {20, 21, 22, 24, 26, 27, 28, 31, 32, 34, 36, 38, 39, 40}
CODES = {
    20: (171, "Financial institution clerks, not elsewhere classified"),
    22: (174, "Occupations in the manufacture of miscellaneous products"),
    24: (171, "Salespersons"),
    31: (171, "Draftsmen"),
    34: (174, "Chauffeurs and drivers: bus, taxi, truck, and tractor"),
    35: (174, "Construction occupations, not elsewhere classified"),
    36: (174, "Welders and flame cutters"),
}
ARMY_ROLES = set(CARDS) - {30, 40}


def verify(db, archive):
    printed = db.execute("""SELECT source_row_number,display_name,coalesce(rank_raw,''),
      coalesce(notes_raw,''),archive_location FROM source_records WHERE box_number=? AND source_page=?
      ORDER BY 1""", (BOX, PAGE)).fetchall()
    assert printed == [(r, *v[:2], "", "230/86/40/02") for r, v in ROWS.items()]
    assert db.execute("SELECT count(*) FROM source_records WHERE box_number=?", (BOX,)).fetchone() == (len(ROWS),)
    ids, review = plan(db, PAGE, PAGE, True)
    selected = {k: v["row"] for k, v in review.items() if v["row"] in ROWS}
    assert set(selected.values()) == set(CARDS)
    assert all(not review[k]["shared_identifier"] and review[k]["comparison_basis"] == "exact_eight_digit" for k in selected)
    found = {}
    for card in _verified_scan(archive, ids, ARMY_BULK_SHA256)[0]:
        if row := selected.get((card.source_record_id, card.person_id)):
            assert row not in found
            found[row] = (card.alignment, card.entry_date_code, card.occupation_code, card.card_layout)
            if row == 35:
                assert tuple(_tokens(card.army_name)) == ("SCLAFANI", "LOUIS", "A")
    assert found == CARDS
    raw = db.execute("""SELECT source_row_number,last_name,first_name,middle_name_or_initial,suffix,
        coalesce(serial_number_normalized,'') FROM source_records WHERE box_number=? ORDER BY 1""", (BOX,)).fetchall()
    assert [(first, middle) for row, _, first, middle, _, _ in raw if row == 29] == [("B", "P")]
    probes = {}
    for chunk in (raw[:12], raw[12:]):
        probes.update(scan_name_leads_bounded(archive, {
            str(r): NameProbe(tuple(_tokens(" ".join(filter(None, (s, f, m, x))))), v, True)
            for r, s, f, m, x, v in chunk
        }))
    assert not any(v.saturated for v in probes.values())
    assert {int(k): len(v.leads) for k, v in probes.items() if v.leads} == {k: 1 for k in LITERAL}
    lead_21, = probes["21"].leads
    lead_22, = probes["22"].leads
    assert (lead_21.name, lead_21.entry_code, lead_21.occupation_code) == (
        lead_22.name, CARDS[22][1], CARDS[22][2])
    assert lead_22.entry_code == CARDS[22][1] and lead_22.digit_differences == 0


def documents(old, prior):
    idx, army, tech, code = official()
    ds = [
        dict(index_doc(idx, P, PAGE, min(ROWS), BOX), locator="Printed p. 412, rows 19–42; Box 683, 230/86/40/02"),
        dict(army, key=P+"army", locator="Box 683 protected field and bounded literal-name comparisons"),
        dict(tech, key=P+"tech", locator="Enlistment and reserve card layout; civilian category, not employer field"),
        source(P+"nps", "https://www.nps.gov/parkhistory/online_books/oss/chap7.pdf#page=21",
               "OSS Training in the National Parks and Service Abroad in World War II", "John Whiteclay Chambers II",
               "National Park Service", "2008", "Chapter 7, PDF image 21, June 1942 class", B),
        source(P+"bookplate", "https://www.bookplatesociety.org/Auction96/Auction96Results.pdf#page=3",
               "Auction 96: Results", None, "The Bookplate Society", None, "PDF image 3, lot 224; later book collector only", C),
        source(P+"memoir", "https://znaci.org/00001/294.pdf#page=70", "The London Operation: Recollections of a Historian",
               "Arthur Schlesinger, Jr.", "National Archives and Records Administration, in The Secrets War (George C. Chalou, ed.)",
               "1992", "Printed pp. 61–62, PDF images 70–71; first-person account of leaving OWI in April and joining OSS in May 1943", B),
        source(P+"chace", "https://www.nybooks.com/articles/2000/12/21/the-age-of-schlesinger/",
               "The Age of Schlesinger", "James Chace", "The New York Review of Books", "2000-12-21",
               "Wartime section of the review of A Life in the Twentieth Century; distinguishes the Office of Facts and Figures from OWI", C),
        source(P+"nypl-arthur", "https://nyplorg-data-archives.s3.amazonaws.com/uploads/collection/generated_finding_aids/mss17775.pdf#page=2",
               "Guide to the Arthur M. Schlesinger, Jr. papers", "Lee Spilberg", "New York Public Library", None,
               "Biographical note, PDF image 2, Harvard, Cambridge, OWI, and OSS", B),
        source(P+"crimson", "https://www.thecrimson.com/article/1938/2/14/four-harvard-men-are-recipients-of/",
               "Four Harvard Men Are Recipients of the Henry Awards", None, "The Harvard Crimson", "1938-02-14",
               "List of recipients and Arthur Schlesinger section; the fellowship was for study", C),
        source(P+"harvard", "https://news.harvard.edu/gazette/story/2007/03/arthur-schlesinger-jr-dies-at-89/",
               "Arthur Schlesinger Jr. dies at 89", None, "Harvard Gazette", "2007-03-01",
               "Biographical opening, Henry Fellow at Peterhouse in 1938–39", B),
        source(P+"rg208", "https://www.archives.gov/research/guide-fed-records/groups/208.html#208.1",
               "Records of the Office of War Information [OWI]", "National Archives",
               "National Archives and Records Administration", None,
               "RG 208, administrative history, consolidation of the Office of Facts and Figures into OWI in June 1942", A),
        source(P+"pringle", "https://findingaids.loc.gov/repositories/19/resources/5017",
               "Henry F. Pringle Papers", "Manuscript Division", "Library of Congress", None,
               "Scope and Contents: OFF–OWI records, staff, and later resignations; the finding aid's July date is not proof of Schlesinger's individual departure", B),
    ]
    for pg, desc in ((171, "financial clerks, salespersons and draftsmen"),
                     (174, "miscellaneous products, construction, driving, and welding or flame cutting")):
        ds.append(dict(code, key=P+f"code{pg}", stable_url=code["stable_url"]+f"#page={pg}", locator=f"PDF image {pg}: {desc}"))
    for new, key, bundle in (("lbj", "discover-lbj-arthur-schlesinger-biography", old),
                             ("nypl-edmond", "nypl-edmond-schlesinger-b845", prior),
                             ("louisville-edmond", "louisville-edmond-schlesinger-b845", prior)):
        doc, = (d for d in bundle["sources"] if d["key"] == key)
        ds.append(dict(doc, key=P+new))
    return ds


def roles(row):
    if row == 40:
        return [
            result("off", "Office of Facts and Figures", "Information writing staff", "government_assignment", "high", C,
                   "Early 1942; agency functions consolidated in June 1942", EARLY,
                   "Before his OWI work, Schlesinger worked for its predecessor, the Office of Facts and Figures.",
                   "Chace names the predecessor explicitly. Schlesinger recalls arriving in Washington in early 1942 under "
                   "the later office name. The National Archives dates the consolidation, not his personnel action.",
                   ("chace", "rg208"), ("memoir", "pringle"), start="1942", end="1942-06",
                   location=("Washington", "District of Columbia", "United States")),
            result("peterhouse", "Peterhouse, Cambridge University", "Henry Fellow", "student", "high", B,
                   "Academic year 1938–1939", EARLY,
                   "Schlesinger studied at Peterhouse as a Henry Fellow from 1938 to 1939.",
                   "The contemporary award announcement and university biographical account identify funded study, not payroll employment.",
                   ("harvard", "crimson"), ("nypl-arthur",), start="1938", end="1939",
                   location=("Cambridge", "England", "United Kingdom")),
        ]
    if row not in ARMY_ROLES:
        return []
    _, code_date, _, layout = CARDS[row]
    date = historical_entry_date(code_date)
    basis = EARLY if row in {20, 24, 35} else OPEN
    is_reserve = layout == RES
    org = "U.S. Army Enlisted Reserve Corps" if is_reserve else "U.S. Army"
    records = [result("army", org, "Enlisted Reserve Corps intake" if is_reserve else "Army intake; first posting not established",
                      "military_assignment", "high", A, "Intake date only; first duty and OSS transfer not dated", basis,
                      f"The reviewed exact Army card dates {'Enlisted Reserve Corps' if is_reserve else 'Army'} intake to {date}.",
                      "A reserve entry does not date activation or the first assignment." if is_reserve else
                      "Army intake does not date the initial unit or the transfer to OSS.",
                      ("army", "tech"), start=date)]
    if row in CODES:
        pg, label = CODES[row]
        records.append(result(None, None, label, "unknown", "medium", A, "Civilian category recorded at Army intake", basis,
                              f"The Army card records the category: {label}.",
                              "An intake category does not name an employer, establish an exact job, or show the last civilian position.",
                              ("army", f"code{pg}")))
    return records


def build(db, archive, started, completed):
    assert datetime.fromisoformat(started) <= datetime.fromisoformat(completed)
    verify(db, archive)
    old = json.loads((ROOT/"research/evidence_official-pathways_batch-010_2026-07-29.json").read_text())
    prior = json.loads((ROOT/"research/evidence-page412-schillace-schluter-review_batch-845_2026-10-16.json").read_text())
    orgs = [
        existing_org(db, P+"army", ARMY_ID),
        existing_org(db, P+"off", "567ed37c-b0f6-55ab-b481-eee672f82a16"),
        existing_org(db, "united-states-office-of-war-information", "d907505c-05ff-502a-810c-e6189e186543"),
        dict(key=P+"peterhouse", canonical_name="Peterhouse, Cambridge", historical_name="Peterhouse",
             organization_type="university college", sector="academia_and_research", city="Cambridge",
             state_or_region="England", country="United Kingdom",
             normalization_notes="Cambridge college; not a substitute for the university or evidence of university employment."),
    ]
    cases = {r: (n, BOX, old_state, n_attempt, ident, status, variants, assessment, f"Box {BOX}: {step}",
                 ("army", *refs), roles(r))
             for r, (n, _, old_state, n_attempt, ident, status, refs, variants, assessment, step) in ROWS.items()}
    bundle = assemble(db, started, completed, documents(old, prior), orgs, cases,
                      prefix=P, reviewer=REVIEWER, page=PAGE, access_date=DATE)
    for row, update, attempt in zip(ROWS, bundle["person_updates"], bundle["research_attempts"], strict=True):
        n, _, _, _, ident, _, _, _, assessment, _ = ROWS[row]
        priority, = db.execute("SELECT archival_review_priority FROM person_entities WHERE person_id=?",
                               (update["person_id"],)).fetchone()
        if priority:
            update["archival_review_priority"] = priority
        if row == 41:
            update["replace_name_variants"] = True
        attempt.update(query_variant_type="box683_documentary_review",
                       query_text=f"{n}: printed filing, eligible Army field and exact-name comparison; dated pre-OSS work or duty.",
                       rejection_reasons=assessment,
                       candidate_sources_rejected=int(ident in {U, PR, X} or row in {20, 27, 38, 40}))
    # Update the same OWI affiliation and claim IDs; never create competing copies.
    immediate, = (a for a in old["affiliations"] if a["key"] == "arthur-schlesinger-office-war-information")
    chronology = ("Schlesinger recalls leaving OWI in April and taking up OSS Research and Analysis in May 1943. "
                  "The successor office was only created in June 1942, so his recollected early-1942 Washington start is "
                  "recorded under the predecessor separately. No individual payroll effective day is inferred.")
    bundle["affiliations"].append(dict(immediate, role_title="Writers Bureau, Domestic Branch",
        start_date="1942", end_date="1943-04", date_precision="OWI service from 1942; resignation in April 1943",
        pre_oss_temporal_basis="explicit_immediate", city="Washington", state_or_region="District of Columbia",
        research_notes=chronology))
    claim, = (c for c in old["claims"] if c["key"] == "claim-schlesinger-immediate-owi")
    bundle["claims"].append(dict(claim,
        claim_text="Arthur M. Schlesinger Jr. resigned from the Office of War Information in April 1943 and joined OSS in May.",
        evidence_paraphrase="Schlesinger's account describes work in the Domestic Branch Writers Bureau, an April departure, and a May OSS appointment.",
        identity_match_assessment=SCHLES, match_notes=SCHLES, temporal_assessment=chronology,
        sources=[dict(source_key=P+k) for k in ("memoir", "lbj", "chace")] +
                [dict(source_key=P+"rg208", support_type="context_only")]))
    return bundle


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for key, kind in (("database", Path), ("army-zip", Path), ("started", str), ("completed", str)):
        parser.add_argument(f"--{key}", type=kind, required=True)
    args = parser.parse_args()
    with closing(sqlite3.connect(args.database.resolve().as_uri()+"?mode=ro&immutable=1", uri=True)) as db:
        bundle = build(db, args.army_zip, args.started, args.completed)
    EvidenceBundle.model_validate(bundle)
    OUT.write_text(json.dumps(bundle, ensure_ascii=False, indent=2)+"\n", encoding="utf-8")
