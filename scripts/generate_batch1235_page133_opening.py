"""Compare exact Army records and document individual paths into OSS on page 133."""
import argparse
from contextlib import closing
import csv
import json
from pathlib import Path
import sqlite3

from oss_research.evidence import EvidenceBundle
from scripts.army_page_review import Case, RESERVE, build_exact_page
from scripts.generate_batch1064_opening_bundle import A, B, ROOT, source
from scripts.generate_batch1138_page228_army import C
from scripts.generate_batch1160_page250_documentary import supplied_organization
from scripts.generate_batch1163_page253_documentary import result
from scripts.generate_batch1166_page256_documentary import assemble
from scripts.list_source_inspection_gaps import select_gaps

P = "b1235-p133-open-"
DATE = "2026-12-01"
PAGE = 133
REVIEWER = "Before OSS: missionary, military and Army field comparisons on page 133"
OUT = ROOT / "research/evidence-page133-opening_batch-1235_2026-12-01.json"
CSV = ROOT / "research/army_review_decisions_2026-12-01_batch1235_page133_opening.csv"
W = "in_progress"
CASES = {
    1: Case("Herbert J Ehrsam", 214, "041243", "097",
            extra="The miscellaneous managerial category supplies no particular office, business or employer."),
    2: Case("John R Ehrsam", 214, "211243", "138", occupation="Stock clerk", image=171,
            extra="No store, warehouse or employer is named. Do not transfer this job to the neighboring Ehrsam entry."),
    3: Case("Frederick V Eich Jr.", 214, "110842", "685", occupation="Welder or flame cutter", image=174,
            extra="The Army record describes a trade group, not a particular shipyard or industrial employer."),
    16: Case("Julio J Eiguren", 215, "130442", "703", occupation="Aircraft building worker, not elsewhere classified",
             image=174, extra="The supplementing study explicitly identifies his OSS file and a wartime transfer, but the aircraft category alone names no manufacturer."),
    18: Case("Irving Einbinder", 215, "170842", "421", layout=RESERVE,
             occupation="Furrier or fur-goods fabrication worker, not elsewhere classified", image=173,
             extra="The reserve record does not distinguish among specific trades in the group or identify a firm."),
    20: Case("Malcolm B Einstein", 215, "120343", "480", occupation="Sheet-metal worker, coppersmith or tinsmith",
             image=174, extra="The category does not by itself establish the actual duties or the name of the shop."),
    23: Case("William E Eisemann", 215, "191142", "682", layout=RESERVE, alignment="name_conflict",
             extra="The conflict applies to both originals, including the separate second-lieutenant entry. No rank or work category is transferred."),
    27: Case("Robert Eisenberg", 215, "170743", "001"),
    28: Case("Lorenz E.A. Eitner", 215, "230443", "992", preserve_status=W, prior_attempts=2,
             extra="The April 1943 card supports the Princeton memorial’s educational chronology but names no school and does not date the transition to OSS. Keep the existing documentary study claim separate."),
    31: Case("Vito Elarde", 215, "191142", "794", layout=RESERVE, occupation="Apprentice machinist", image=175,
             extra="The match supplies neither a shop nor the apprenticeship dates."),
    38: Case("John G Eldracher", 215, "090643", "992", layout=RESERVE, occupation="Student", image=304,
             extra="The indexed initialized name is also in the OSS director's microfilm inventory. The category names no school and is not evidence for the separate John J. entry."),
    39: Case("John J Eldracher", 215, "240740", "781", alignment="name_conflict",
             extra="Read separately from John G. Eldracher. A conflicting exact field is not a reason to combine these dossiers."),
    43: Case("Randolph D Eley", 216, "030241", "724", occupation="Brick or stone mason or tile setter", image=174,
             extra="The record does not name a contractor, project or client. Do not attach this category to Randolph F. Eley."),
    46: Case("Peter C Elgin", 216, "140342", "071", occupation="Hotel or restaurant manager", image=171,
             extra="The category does not distinguish a hotel from a restaurant or name a proprietor or establishment."),
}
CENSUS = {
    1: (2, 1, 0), 2: (3, 1, 0), 3: (1, 1, 0), 9: (0, 0, 0), 10: (0, 0, 0),
    16: (1, 1, 0), 18: (2, 0, 0), 20: (1, 1, 0), 23: (1, 0, 0), 24: (1, 0, 0),
    27: (13, 0, 0), 28: (1, 1, 0), 31: (1, 0, 0), 38: (3, 1, 0), 39: (3, 0, 0),
    43: (1, 1, 0), 46: (1, 1, 0),
}
JULIO = "https://buber.net/Basque/2020/11/30/fighting-basques-objective-burma-julio-eiguren-the-basque-spy-who-did-not-exist/"
ORAL = "https://www2.wheaton.edu/bgc/archives/transcripts/cn092t01.pdf#page=13"
MILITARY = "https://www.archives.gov/files/research/jfk/releases/104-10165-10120.pdf#page=113"


def build(db, comparison, census, started, completed):
    pending = select_gaps(db, page=PAGE, limit=46)
    if pending["people_matching"] != 43 or not (CASES.keys() - {28} | {9, 10, 12, 21, 30}) <= {
        p["row_in_page"] for p in pending["people"]
    }:
        raise ValueError("Recheck page 133 first-inspection population.")
    for row, expected in CENSUS.items():
        d = census["counts_by_printed_row"][str(row)]
        if (sum(d.values()), d.get("middle_agrees", 0), d.get("middle_absent", 0)) != expected:
            raise ValueError(f"Recheck literal Army name census on page {PAGE}, row {row}.")
    rows = {v["row"]: v for v in comparison["rows"] if v["page"] == PAGE}
    printed_eide = db.execute("""
        SELECT source_row_number, person_id, serial_number_normalized
        FROM source_records JOIN person_source_links USING(source_record_id)
        WHERE source_page=? AND source_row_number IN (9,10) ORDER BY source_row_number
    """, (PAGE,)).fetchall()
    if (len(printed_eide) != 2 or printed_eide[0][1] == printed_eide[1][1]
        or printed_eide[0][2] == printed_eide[1][2]
        or any(len(serial or "") != 8 for _, _, serial in printed_eide)):
        raise ValueError("Recheck the two separate Eide originals before relying on the reviewed roster comparisons.")
    one, two = rows[23], rows[24]
    if (one["person_id"] != two["person_id"] or one["source_record_id"] == two["source_record_id"]
        or one["matches"] != two["matches"] or any(x["shared_identifier"] for x in (one, two))):
        raise ValueError("Recheck the two Eisemann originals and the existing person link.")
    links = db.execute("""
        SELECT source_row_number,person_id,source_record_id,box_number FROM source_records
        JOIN person_source_links USING(source_record_id)
        WHERE source_page=? AND source_row_number IN (23,24) ORDER BY source_row_number
    """, (PAGE,)).fetchall()
    if links != [(r, rows[r]["person_id"], rows[r]["source_record_id"], 215) for r in (23, 24)]:
        raise ValueError("Recheck the page and box for the Eisemann originals.")
    adjusted = dict(comparison, rows=[v for v in comparison["rows"] if (v["page"], v["row"]) != (PAGE, 24)])
    bundle, decisions = build_exact_page(db, comparison=adjusted, census=census, page=PAGE, prefix=P,
        cases=CASES, reviewer=REVIEWER, access_date=DATE, started=started, completed=completed,
        review_after_loc_discovery=True)

    def candidate(r):
        x = rows[r]
        oid, = db.execute("""SELECT candidate_match_id FROM candidate_matches WHERE person_id=?
            AND json_extract(evidence_json,'$.source_record_id')=?
            AND json_extract(evidence_json,'$.bulk_record_ordinal')=? AND match_assessment='unreviewed'
        """, (x["person_id"], x["source_record_id"], x["matches"][0]["record_ordinal"])).fetchone()
        return oid

    _, state, message = next(d for d in decisions if d[0] == candidate(23))
    decisions.append((candidate(24), state, message))
    (paired,) = [a for a in bundle["research_attempts"] if a["person_id"] == one["person_id"]]
    paired["query_text"] += " Also inspect row 24, Box 215; both original rows remain in the inventory."

    held = rows[27]["person_id"]
    reason = ("One nonshared field and the uninitialized name agree, but thirteen literal Robert Eisenberg Army names "
              "and no independent middle name, signed locality or dated assignment leave the identity uncorroborated.")
    action = "Box 215: compare signed name, dated locality and Army posting before accepting the candidate or publishing its work category."
    (u,) = [a for a in bundle["person_updates"] if a["person_id"] == held]
    (a,) = [a for a in bundle["research_attempts"] if a["person_id"] == held]
    u.update(identity_status="ambiguous", identity_evidence=reason, research_status="needs_identity_review",
             archival_review_priority="high", next_action=action)
    a.update(research_notes=reason, rejection_reasons="No civilian occupation is transferred from this candidate.", next_action=action)
    decisions = [(k, "plausible", reason) if k == candidate(27) else (k, d, n) for k, d, n in decisions]
    return add_documentary(db, bundle, decisions, rows, started, completed)


def add_documentary(db, bundle, decisions, rows, started, completed):
    docs = []
    for k, url, title, creator, repo, date, locator, quality, arch in (
        ("oral", ORAL, "Oral history interview with Robert Brainerd Ekvall, tape 1", "Robert Brainerd Ekvall; Robert Shuster",
         "Billy Graham Center Archives, Wheaton College", "1979-10-11", "Transcript pp. 2, 12–13, 15–16; named speaker, mission career, internment, repatriation, and recruitment sequence",
         B, "CN 092, T1"),
        ("oral2", "https://www2.wheaton.edu/bgc/archives/transcripts/cn092t02.pdf#page=2",
         "Oral history interview with Robert Brainerd Ekvall, tape 2", "Robert Brainerd Ekvall; Robert Shuster",
         "Billy Graham Center Archives, Wheaton College", "1980-09-18", "Transcript opening; assignment to the Tibet frontier and account of his mission work",
         B, "CN 092, T2"),
        ("mission", "https://www.si.edu/object/archives/sova-naa-photolot-2003-12?edan_fq%5B0%5D=-type%3A%22ead_component%22&edan_fq%5B1%5D=online_visual_material%3A%22true%22",
         "Robert Brainerd Ekvall and Betty Ekvall photographs of Tibet, China and Vietnam", None,
         "Smithsonian National Anthropological Archives", None, "Biographical note; identifies Ekvall's own mission affiliation and the 1941 departure",
         B, "NAA Photo Lot 2003-12"),
        ("julio", JULIO, "Fighting Basques: Objective Burma — Julio Eiguren", "Guillermo Tabernilla; Pedro J. Oiarzabal",
         "Fighting Basques / Sancho de Beurko Association", "2020-11-30", "Opening career paragraph and February 14, 1944 transfer paragraph; authors report consulting the NARA file",
         C, None),
        ("eidsheim-award", MILITARY, "Award recommendations: continuation sheet identifying Norwegian Navy personnel",
         None, "National Archives and Records Administration", None, "PDF image 113; identifies Sub-Lt. Ingvald O. Eidsheim as Norwegian Navy",
         A, "104-10165-10120, image 113"),
        ("hitra-school", "https://ttt.skoletjenesten.no/wp-content/uploads/2018/10/KNM%20HITRA.pdf#page=17",
         "KNM Hitra", None, "Den kulturelle skolesekken / Skoletjenesten", None,
         "PDF image 17, Ingvald Eidsheim section; Navy service near Iceland and spring 1942 transfer to Shetland",
         C, None),
        ("hitra-history", "https://kringom.no/en/node/5487", "Nordsjøfarten – KNM Hitra og Sogn og Fjordane", None,
         "Kringom regional heritage portal", None, "Unit history and identification of Ingvald Eidsheim as skipper of Hitra",
         B, None),
        ("eide-cia", "https://www.cia.gov/readingroom/docs/CIA-RDP79M00467A000200100009-0.pdf#page=2",
         "CIA Director Reminisces about Wartime in Norway", "Arve Hoff", "Aftenposten; CIA Reading Room (translation)",
         "1975-10-13", "PDF images 1–2; reported OSS/NORSO reunion and Leif Eide of Minneapolis",
         C, "CIA-RDP79M00467A000200100009-0"),
        ("eide-99th", "https://minds.wisconsin.edu/bitstream/handle/1793/80932/Vinje.pdf#page=53",
         "Sabotaging the Nazis: Norwegian Resistance of World War II", "Michele Marie Vinje", "University of Wisconsin digital repository",
         "2002", "PDF image 53, printed p. 48; names Leif Eide as a member of the American 99th Battalion and cites Nyquist, p. 172",
         C, None),
        ("norso", "https://www.norwegianamerican.com/norso-and-the-norwegian-connection/",
         "NORSO and the Norwegian connection", None, "The Norwegian American", None,
         "Roster paragraph names Leif Eide among the group; no chronology for Olav J. Eide",
         C, None),
        ("bolland", "https://dokumen.pub/among-the-firsts-lieutenant-colonel-gerhard-l-bollands-unconventional-war-d-day-82nd-airborne-paratrooper-oss-special-forces-commander-of-operation-rype-9781636241210-9781636241227-1636241212.html",
         "Among the Firsts: Lieutenant Colonel Gerhard L. Bolland’s Unconventional War", "Matthew T. Bolland",
         "Casemate Publishers (digital copy)", "2022", "Printed pp. 105–106, 99th Battalion OSS selection and two separately named Eide roster entries; protected fields withheld",
         C, None),
        ("eiselen-wellesley", "https://core.ac.uk/download/pdf/217002995.pdf#page=34", "Report of the President 1942",
         "Wellesley College", "Wellesley College Presidents' Reports (digital copy)", "1942",
         "PDF image 34, printed p. 31, lists the candidate as a Geology and Geography appointee and gives Union College 1934–1937",
         B, "Presidents’ Reports, book 52"),
        ("eiselen-papers", "https://archives.wellesley.edu/repositories/2/archival_objects/49181", "Eiselen, Elizabeth",
         None, "Wellesley College Archives", None, "Faculty publications; box 3, folder 40; career lead, no primary OSS crosswalk",
         B, "3PP, box 3, folder 40"),
        ("eldracher-oss", "https://www.archives.gov/files/iwg/declassified-records/rg-226-oss/directors-microfilm-roll-list.pdf#page=313",
         "OSS Directors’ Microfilm Roll List", "National Archives and Records Administration", "National Archives and Records Administration",
         None, "PDF image 313; roll 135, personnel file interval 730–749 ends with John G. Eldracher",
         A, "Roll 135"),
    ):
        d = dict(source(P+k, url, title, creator, repo, date, locator, quality), access_date=DATE)
        if arch:
            d["archival_identifier"] = arch
        docs.append(d)
    orgs = [dict(supplied_organization(db, k, oid, n), key=P+k) for k, oid, n in (
        ("army-org", "28a26f92-78af-5a1a-9c09-a843eb5975b4", "United States Army"),
        ("battalion", "a520c0e7-81d8-5aea-90d7-ddb0b2ce5eff", "United States Army, 99th Infantry Battalion (Separate)"),
        ("nor-navy", "10e18fbd-09f9-5e3f-936b-423ea593c6e3", "Royal Norwegian Navy"),
        ("wellesley", "4d27bf23-407b-52dc-8d4a-5862f301b835", "Wellesley College"),
    )]
    orgs.append(dict(key=P+"mission-alliance", canonical_name="Christian and Missionary Alliance",
        historical_name="Christian and Missionary Alliance", organization_type="missionary organization",
        sector="labor_nonprofit_and_religion",
        normalization_notes="The affiliation is with the named mission organization, not with a university or the later Army."))
    documentary = {
        9: ("Leif Eide", 214, W, 1, "confirmed", "occupation_only_found", None,
            "Bolland's selection roster and the index agree exactly on Leif Eide's name and distinct protected field. The reunion coverage and 99th Battalion history independently name him. The co-listed Olaf is a different individual. The exact Army bulk comparison had no hit.",
            "Box 214: obtain the dated 99th posting, original OSS orders and signed civilian work history.",
            ("army", "eide-cia", "norso"), [
            result("battalion", "99th Infantry Battalion (Separate)", "Battalion member selected for further OSS training",
                "military_assignment", "high", C, "Wartime selection from the 99th; formal transfer date not verified",
                "explicit_immediate",
                "Bolland names Leif Eide on the roster of personnel selected from the 99th Infantry Battalion and sent for further OSS training. Vinje independently identifies him as a battalion member.",
                "The unit before selection is documented. This does not establish a precise reporting date or an earlier civilian employer.",
                ("bolland", "eide-99th"), ("index", "eide-cia", "norso"), immediate=True),
        ]),
        10: ("Olav J Eide", 214, W, 1, "confirmed", "occupation_only_found", ["Olaf J. Eide"],
            "Bolland's selection roster gives Olaf J. Eide and an exact match to this row's distinct protected field. The middle initial and last name agree; preserve Olav exactly as printed. Leif is separately co-listed with a different field. The exact Army bulk comparison had no hit.",
            "Box 214: confirm the signed given name spelling, first official OSS posting, and earlier civilian employer from the individual file.",
            ("army",), [
            result("battalion", "99th Infantry Battalion (Separate)", "Battalion member selected for further OSS training",
                "military_assignment", "high", C, "Wartime selection from the 99th; formal transfer date not verified",
                "explicit_immediate",
                "The published selection roster identifies Olaf J. Eide as one of the men from the 99th Infantry Battalion sent for additional OSS training.",
                "The protected field and rank at selection are documented in the roster; its spelling is retained as a variant. No earlier civilian employment or dated OSS transfer orders were found in this review.",
                ("bolland",), ("index",), immediate=True),
        ]),
        12: ("Ingvalg O Eidsheim", 214, W, 1, "confirmed", "occupation_only_found", ["Ingvald O. Eidsheim"],
            "A declassified award sheet names Sub-Lt. Ingvald O. Eidsheim of the Norwegian Navy. The exact surname, middle initial, rank and national service distinguish him and resolve the printed given-name variant without replacing it.",
            "Box 214: determine whether the file records Allied liaison, an award, or a separate appointment; confirm any earlier civilian maritime employer from dated crew records.",
            ("eidsheim-award", "hitra-history"), [
            result("nor-navy", "Marinen / Norw. Navy", "Norwegian naval service near Iceland",
                "military_assignment", "high", A, "Service near Iceland before a documented spring 1942 Shetland posting",
                "documented_prewar",
                "The Norwegian account describes Eidsheim entering the Navy and serving on ships near Iceland before leading a convoy to Shetland in spring 1942. The award sheet independently identifies his naval branch and rank.",
                "The early service is documented; the file may represent Allied collaboration rather than OSS employment. Do not designate this as an immediate military transfer or infer a civilian shipping employer.",
                ("hitra-school", "eidsheim-award"), ("index", "hitra-history")),
        ]),
        16: ("Julio J Eiguren", 215, W, 1, "high_confidence", "occupation_only_found", ["Julio Eiguren Bermeasolo"],
            "The exact protected Army field and printed name agree, and the independent documented biography reports the same April 13, 1942 Army entry and an individual transfer from the Army to OSS.",
            "Box 215: obtain the original Army transfer orders and identify his civilian aircraft workplace, if named in a hiring or service record.",
            ("index", "tech", "codes"), [
            result("army-org", "U.S. Army", "U.S. Army service before OSS transfer", "military_assignment",
                "high", C, "Enlisted April 13, 1942; transfer reported February 14, 1944", "explicit_immediate",
                "The Fighting Basques authors date Eiguren’s Army-to-OSS transfer to February 14, 1944. The matched Army record corroborates the April 1942 Army entry.",
                "The study reports an earlier Fort Myer posting, but the final unit at transfer is not independently established. The reproduced transfer image could not be opened; the transfer date here comes from the authors’ transcription.",
                ("julio", "army"), ("index",), start="1942-04-13", end="1944-02-14", immediate=True),
        ]),
        21: ("Elizabeth Eiselen", 215, W, 1, "probable", "needs_identity_review", None,
            "The exact-name Wellesley candidate has a documented wartime geography appointment and an earlier Union College affiliation. No independent wartime agency record yet establishes that the professor is the person in the unnumbered OSS filing.",
            "Box 215: compare wartime appointment and first assignment with the faculty record and check for leave or temporary federal service. Do not publish the faculty job under this index name without that link.",
            ("eiselen-papers",), [
            result("wellesley", "Wellesley College", "Instructor in Geology and Geography — candidate only",
                "employment", "medium", B, "Listed in Wellesley’s 1942 president’s report; OSS start unverified",
                "temporal_relation_uncertain",
                "Wellesley’s 1942 president’s report gives Elizabeth Eiselen an instructor appointment in Geology and Geography.",
                "The appointment is directly documented for the faculty member, but her identity and job chronology relative to the indexed OSS filing are not yet secure.",
                ("eiselen-wellesley",), ("index", "eiselen-papers"), field="named",
                location=("Wellesley", "Massachusetts", "United States")),
        ]),
        30: ("Robert B Ekvall", 215, W, 1, "confirmed", "occupation_only_found", ["Robert Brainerd Ekvall"],
            "The distinctive full initialized name agrees with the interview introduction and the Smithsonian collection. Ekvall independently describes his own mission work, OSS recruitment and first OSS service.",
            "Box 215: obtain the OSS entry record and Army commission date to pin down the transition; seek mission appointment and support records before classifying his mission service as a salaried job.",
            ("index", "oral", "mission"), [
            result(None, None, "Repatriated civilian following wartime internment",
                "unknown", "high", B, "Internment August 1941–October 1943 as recalled in 1979; OSS entry date unknown",
                "explicit_immediate",
                "Ekvall recalls being approached by OSS aboard ship while returning to the United States after internment in French Indochina, then serving in OSS before receiving an Army commission.",
                "This describes his status at recruitment, not an employer or grounds to label him unemployed. The Smithsonian collection gives 1944 for his return; the precise date and formal OSS appointment require contemporary records.",
                ("oral",), ("index", "mission"), immediate=True),
            result("mission-alliance", "Christian and Missionary Alliance", "Missionary on the China–Tibet frontier",
                "professional_affiliation", "high", B, "Documented before the 1941 departure for Indochina",
                "documented_prewar",
                "The Smithsonian’s photographic archive identifies Robert Brainerd Ekvall as a missionary with the Christian and Missionary Alliance. Ekvall recalls his years in mission service and leaving the frontier in 1941.",
                "This is an earlier professional affiliation. Internment and repatriation intervened before recruitment, and the documentation does not establish a salaried post or a formal end date.",
                ("mission", "oral", "oral2")),
        ]),
    }
    doc = assemble(db, started, completed, docs, orgs, documentary, prefix=P, reviewer=REVIEWER, page=PAGE)
    for item in (*doc["affiliations"], *doc["claims"]):
        if item["key"].startswith(P+"21-"):
            item["publication_status"] = "needs_review"
    pid = rows[16]["person_id"]
    for key in ("person_updates", "research_attempts"):
        bundle[key] = [item for item in bundle[key] if item["person_id"] != pid]
    for key in ("sources", "organizations", "person_updates", "research_attempts", "affiliations", "claims"):
        bundle.setdefault(key, []).extend(doc[key])
    for r, context in ((16, "julio"), (38, "eldracher-oss")):
        (claim,) = [a for a in bundle["claims"] if a["key"] == P+f"{r}-category-claim"]
        claim["sources"].append(dict(source_key=P+context, support_type="context_only"))
    (a38,) = [a for a in bundle["research_attempts"] if a["person_id"] == rows[38]["person_id"]]
    a38["sources_reviewed"] += 1
    a38["query_text"] += " Also inspect the OSS directors' roll 135 personnel inventory."
    (a16,) = [a for a in bundle["research_attempts"] if a["person_id"] == pid]
    a16["last_error_redacted"] = "Reproduced transfer image inaccessible; not counted as inspected."
    if (len(bundle["research_attempts"]), len(bundle["claims"]), len(decisions)) != (19, 16, 15):
        raise ValueError("Recheck inspections, individual findings, and Army candidate decisions.")
    return bundle, decisions


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for flag in ("database", "comparison", "name-census"):
        parser.add_argument("--" + flag, type=Path, required=True)
    for flag in ("started", "completed"):
        parser.add_argument("--" + flag, required=True)
    args = parser.parse_args()
    with closing(sqlite3.connect(args.database.resolve().as_uri() + "?mode=ro&immutable=1", uri=True)) as db:
        b, decisions = build(db, json.loads(args.comparison.read_text()), json.loads(args.name_census.read_text()),
                             args.started, args.completed)
    EvidenceBundle.model_validate(b)
    OUT.write_text(json.dumps(b, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    with CSV.open("w", encoding="utf-8", newline="") as stream:
        writer = csv.writer(stream, lineterminator="\n")
        writer.writerow(("target_type", "target_id", "decision", "rationale", "reviewer", "decision_version"))
        writer.writerows(("candidate_match", key, d, n, REVIEWER, b["bundle_version"]) for key, d, n in decisions)
