"""Keep prewar education, uncertain military chronology and identifications separate."""
import argparse
from contextlib import closing
from datetime import datetime
import json
from pathlib import Path
import sqlite3

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1061_bundle import sources as official
from scripts.generate_batch1064_opening_bundle import A, B, ROOT, source
from scripts.generate_batch1138_page228_army import C
from scripts.generate_batch1160_page250_documentary import supplied_organization
from scripts.generate_batch1163_page253_documentary import result
from scripts.generate_batch1166_page256_documentary import assemble

P = "b1198-p150-doc-"
OUT = ROOT / "research/evidence-page150-documentary_batch-1198_2026-12-01.json"
MARYLAND = "https://archive.hshsl.umaryland.edu/bitstream/10713/3875/1/1938-1948.pdf#page=63"
AWARDS = "https://www.archives.gov/files/research/jfk/releases/2018/104-10165-10141.pdf#page=6"
FOLTZ = "https://www.armysignalocs.com/archived/ww2/42_09.html"
FONTAINE = "https://www.armysignalocs.com/classes/ww2/42_08.html"
THAI = "https://assets.cambridge.org/97805218/36012/frontmatter/9780521836012_frontmatter.pdf#page=7"
REGENTS = "https://asset.library.wisc.edu/1711.dl/VQNTLWYSEUNFD9D/E/file-49a19.pdf?dl=#page=19"
DIRECTORY = ("https://upload.wikimedia.org/wikipedia/commons/8/8d/SSID-11458074_"
             "%E6%97%85%E7%BE%8E%E4%B8%AD%E5%9C%8B%E5%90%8C%E4%BA%BA%E9%8C%84.pdf#page=42")


def build(db, started, completed):
    if datetime.fromisoformat(completed) < datetime.fromisoformat(started):
        raise ValueError("Review end must follow its beginning.")
    index, *_ = official()
    docs = [
        dict(index, key=P+"index", stable_url=index["stable_url"]+"#page=150",
             archival_identifier="RG 226, Entry A1-224, Box 242", locator="PDF image 150; rows 10, 14, 18, 22 and 29"),
        dict(source(P+"maryland", MARYLAND, "University of Maryland Commencement Exercises, June 7, 1941",
                    "University of Maryland", "University of Maryland, Baltimore, Digital Archive", "1941-06-07",
                    "1941 program heading; PDF image 63, College of Agriculture, Bachelor of Science candidates", B),
             archival_identifier="hdl:10713/3875"),
        dict(source(P+"oss", AWARDS, "Battle Participation Awards",
                    "Office of Strategic Services, European Theater of Operations, U.S. Army", "National Archives",
                    "1944-12", "PDF image 6; Ian Forbes, Jr. roster entry; protected fields withheld", A),
             archival_identifier="104-10165-10141"),
        source(P+"postwar", "https://archive.lib.msu.edu/tic/golfd/article/1947sep3.pdf#page=8",
               "Golfdom, September 1947: Green Section staff changes", None, "Golfdom / Michigan State University Libraries",
               "1947-09", "PDF image 8, postwar Green Section move; contextual only", C),
        source(P+"foltz", FOLTZ, "World War II Signal OCS: Class 42-09",
               "Army Signal Corps Officer Candidate School Association", "Army Signal Corps OCS Association",
               None, "Class 09-1942, October 16, 1942 graduation; Richard Edward Foltz roster entry", B),
        source(P+"fontaine", FONTAINE, "World War II Signal OCS: Class 08-42",
               "Army Signal Corps Officer Candidate School Association", "Army Signal Corps OCS Association",
               None, "Class 08-42, September 12, 1942 graduation; Odilon Joseph Fontaine roster entry", B),
        source(P+"thai", THAI, "Thailand’s Secret War: The Free Thai, OSS, and SOE During World War II",
               "E. Bruce Reynolds", "Cambridge University Press", "2004",
               "PDF image 7, list of photographs, no. 2: Thai volunteers posing with friends on the Thai Legation grounds; December 1942", C),
        dict(source(P+"regents", REGENTS, "Minutes of the regular meeting of the Board of Regents of the University of Wisconsin, September 27, 1941",
                    "Board of Regents of the University of Wisconsin", "University of Wisconsin–Madison Libraries",
                    "1941-09-27", "Appointments, printed p. 6, item 21 (PDF image 19); academic year 1941–42", B),
             archival_identifier="UW Digital Collections: NYITTKATNEHKR8H"),
        source(P+"directory", DIRECTORY, "Directory of Chinese University Graduates & Students in America",
               None, "1945 directory; digitized volume hosted by Wikimedia Commons", "1945",
               "PDF image 42, Tze-Ching Fong entry; university and company listing as of the directory only", C),
    ]
    orgs = [
        dict(supplied_organization(db, "umd", "57b220a8-e7c0-53d8-8565-a287d3bc6bd7", "University of Maryland"), key=P+"umd"),
        dict(supplied_organization(db, "wisconsin", "887835f0-4cc0-571a-80db-c01301e96130", "University of Wisconsin"),
             key=P+"wisconsin"),
        dict(supplied_organization(db, "ocs", "ab15dd6f-4314-52ab-9215-ea74ecf3960c",
                                   "U.S. Army Signal Corps Officer Candidate School"), key=P+"ocs"),
    ]
    cases = {
        10: ("Chamrat Follett", 242, "not_started", 0, "probable", "requires_archival_review", None,
             "A scholarly wartime history identifies this distinctive name in a December 1942 group photograph. Its caption distinguishes newly commissioned volunteers from their friends but does not identify Follett as either, or link the photograph to a specific OSS appointment.",
             "Box 242: compare the original signed name and dates with the archival photograph and seek a personnel or Thai Legation appointment record. Do not infer nationality, pay, commission or employment from appearing in a group photograph.",
             ("thai",), []),
        14: ("Richard E Foltz", 242, "not_started", 0, "probable", "needs_temporal_review", None,
             "The Signal Corps alumni roster gives Richard Edward Foltz in a 1942 officer course. The full name is consistent with the indexed lieutenant, but the index does not name the Signal Corps or prove this is the same commission.",
             "Box 242: compare the signed full middle name and commission against Class 42-09; find the first OSS assignment date and a separate dated civilian work record.",
             (), [result("ocs", "Army Signal Corps OCS", "Signal Corps officer candidate training (possible match)",
                         "military_assignment", "medium", B, "Class graduation listed October 16, 1942; start date unknown",
                         "temporal_relation_uncertain",
                         "The Signal Corps alumni roster lists Richard Edward Foltz in the class graduating October 16, 1942. This may be the lieutenant indexed as Richard E. Foltz.",
                         "The course date is documented for the candidate, but the OSS intake date and original branch are not. The roster alone does not demonstrate a transfer or earlier civilian work.",
                         ("foltz",), ("index",), end="1942-10-16")]),
        18: ("Tze Ching Fong", 242, "not_started", 0, "probable", "needs_identity_review", None,
             "The distinctive fully spelled name appears in the indexed row and the university minutes. The contemporary directory corroborates the Wisconsin connection of the chemical-engineering candidate, but neither source verifies the ungraded OSS linkage.",
             "Box 242: confirm the signed name, Wisconsin background and OSS appointment date independently; verify the actual start date of the separately listed Shell association before classifying it as pre-OSS.",
             (), [result("wisconsin", "University of Wisconsin", "Chemical engineering instructor (probable match)",
                         "employment", "medium", B, "Academic year 1941–42 as printed; exact work dates unknown",
                         "documented_prewar",
                         "The University of Wisconsin Regents’ 1941 minutes list the appointment of Tze Ching Fong as a chemical engineering instructor for 1941–42. The match to the OSS index is probable, not independently confirmed.",
                         "The appointment was recorded before OSS formation. The later directory lists a Shell affiliation in 1945 without a starting date; neither that entry nor the appointment establishes the immediate transfer or last civilian job.",
                         ("regents",), ("index", "directory"), start="1941", end="1942", field="named",
                         location=("Madison", "Wisconsin", "United States"))]),
        22: ("Odilon J Fontaine", 242, "not_started", 0, "high_confidence", "needs_temporal_review",
             ["Odilon Joseph Fontaine"],
             "The distinctive initialized name and the lieutenant and Signal Corps designations in the index agree with the separate roster for Odilon Joseph Fontaine in the Army Signal Corps officer school.",
             "Box 242: verify the exact appointment and sworn career chronology, then compare the Signal Corps graduation with dated first OSS orders. Do not infer a civilian occupation from training.",
             (), [result("ocs", "Army Signal Corps OCS", "Signal Corps officer candidate training", "military_assignment",
                         "medium", B, "Class graduation listed September 12, 1942; start date unknown",
                         "temporal_relation_uncertain",
                         "The Signal Corps alumni roster lists Odilon Joseph Fontaine in the class graduating September 12, 1942.",
                         "The training date is documented, but the first OSS posting date is not. No civilian employer or transfer is assigned from this roster.",
                         ("fontaine",), ("index",), end="1942-09-12")]),
        29: ("Ian Forbes Jr.", 242, "not_started", 0, "high_confidence", "requires_archival_review", None,
             "The wartime OSS roster agrees on full name, suffix and the numeric sequence of the shorter indexed field. The separately dated Maryland agriculture program gives the same distinctive complete name. Do not equate the graduate candidate listing with a conferred degree, or conflate Forbes with Ian Forbes Fraser.",
             "Box 242: request first Army and OSS posting dates, university degree record, and dated pre-service Green Section or Agriculture Department appointment before naming a civilian employer.",
             ("postwar",), [result("umd", "University of Maryland, College of Agriculture", "Bachelor of Science candidate in agriculture",
                         "student", "high", B, "Named in the June 7, 1941 commencement program",
                         "documented_prewar",
                         "The University of Maryland's June 7, 1941 program lists Ian Forbes, Jr. as a Bachelor of Science candidate under the College of Agriculture.",
                         "This record predates OSS formation. It lists degree candidates rather than verified degree conferrals; it is not employment and does not establish his last civilian affiliation.",
                         ("maryland",), ("index", "oss"), end="1941-06-07")]),
    }
    bundle = assemble(db, started, completed, docs, orgs, cases, prefix=P, page=150,
                      reviewer="Before OSS: contemporary university and OSS documents and checked institutional rosters")
    for doc in bundle["sources"]:
        doc["access_date"] = "2026-12-01"
    queries = {
        10: ("Chamrat Follett / Chamrat Follet / Chumrat Follett; NARA, CIA, Thai Legation, Free Thai, Cambridge history and wartime occupations.",
             "The dated photo establishes presence, not a commission, nationality or work relationship."),
        14: ("Richard E. Foltz / Richard Edward Foltz; archival, lieutenant, New Jersey, prewar occupation and Signal Corps school sources.",
             "No secure branch or full middle name link in the OSS index; no earlier civilian work verified."),
        18: ("Tze Ching Fong / Tze-Ching Fong / Fong Tze Ching / 方子勤; official university, federal and OSS discovery sources, and dated Chinese-American career directory.",
             "A modern same-name listing is chronologically incompatible. The 1945 directory gives no Shell start date and does not link the candidate to an OSS appointment."),
        22: ("Odilon J. Fontaine / Odilon Joseph Fontaine; wartime Signal Corps officers, signed assignment, prior work and OCS graduation.",
             "Training does not establish the first assignment date or a named civilian employer."),
        29: ("Ian Forbes Jr. / Ian Forbes, Jr.; official OSS roster comparison, 1941 university program, USGA/USDA employment history and wartime chronology.",
             "A postwar Green Section item is not dated evidence of the first employer or the last civilian job. A same-name researcher cannot supply an early occupation without a dated appointment."),
    }
    for attempt in bundle["research_attempts"]:
        row = int(attempt["key"].rsplit("-", 1)[1])
        query, rejection = queries[row]
        attempt.update(query_text=query, rejection_reasons=rejection)
    return bundle


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--database", type=Path, required=True)
    p.add_argument("--started", required=True)
    p.add_argument("--completed", required=True)
    args = p.parse_args()
    with closing(sqlite3.connect(args.database.resolve().as_uri()+"?mode=ro&immutable=1", uri=True)) as db:
        bundle = build(db, args.started, args.completed)
    EvidenceBundle.model_validate(bundle)
    OUT.write_text(json.dumps(bundle, ensure_ascii=False, indent=2)+"\n", encoding="utf-8")
