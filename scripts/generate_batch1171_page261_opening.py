"""Record reviewed page 261 evidence without promoting a mismatched Army entry."""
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

P = "b1171-p261-opening-"
OUT = ROOT / "research/evidence-page261-opening_batch-1171_2026-11-30.json"
REVIEWER = "Before OSS: original p. 261, Army accession, period newspapers and institutional records"


def build(db, comparison, started, completed):
    if datetime.fromisoformat(completed) < datetime.fromisoformat(started):
        raise ValueError("Review end must follow its beginning.")
    if (comparison["payload_sha256"], comparison["source_records_scanned"]) != (ARMY_BULK_SHA256, ARMY_BULK_RECORDS):
        raise ValueError("Use the pinned p. 261 comparison.")
    hits = {x["row"]: x for x in comparison["rows"] if x["page"] == 261}
    for row, alignment, code, entry in (
        (8, "name_conflict", "736", "230343"),
        (12, "name_agrees", "736", "260341"),
    ):
        match, = hits[row]["matches"]
        if (hits[row]["comparison_basis"], match["name_alignment"],
            match["civilian_occupation_code"], match["army_entry_date_code"]) != ("exact_eight_digit", alignment, code, entry):
            raise ValueError(f"Recheck the original protected fields on p. 261 row {row}.")

    idx, army, technical, codebook = official()
    docs = [
        dict(idx, key=P+"index", stable_url=idx["stable_url"]+"#page=261",
             archival_identifier="RG 226, Entry A1-224, Box 424", locator="Printed p. 261; protected fields withheld"),
        dict(army, key=P+"army", locator="Bounded comparison for p. 261 rows 8 and 12; source fields withheld"),
        dict(technical, key=P+"technical", locator="PDF images 44–46, accession date and civilian-occupation fields"),
        dict(codebook, key=P+"codebook", stable_url=codebook["stable_url"].split("#")[0]+"#page=174",
             locator="PDF image 174, original civilian category 7-36"),
        source(P+"java", "https://javadc.org/media/document/java-advocate/JAVA-Advocate-Winter-2015.pdf#page=5",
               "OSS Detachment 101, China, Burma, India Theater",
               "Ralph Yempuku", "Japanese American Veterans Association", "2015", "JAVA Advocate, Winter 2015, printed p. 5; spelling Shoichi and training chronology", C),
        source(P+"jacl", "https://www.placerjacl.org/roster.htm", "Roster of Placer County World War II Soldiers",
               "Placer County JACL", "Japanese American Citizens League, Placer County", None,
               "Roster entry 50, Takumi F. Kurimoto; local association and WWII service", B),
        source(P+"ki-1943", "https://dailyiowan.lib.uiowa.edu/DI/1943/di1943-09-30.pdf#page=3",
               "Kenneth Kurihara To Teach Japanese", None, "The Daily Iowan / University of Iowa Libraries", "1943-09-30",
               "Printed p. 3; previous Philippines lecturer post, degrees, and announced Army assignment", C),
        source(P+"ki-1941", "https://dailyiowan.lib.uiowa.edu/DI/1941/di1941-11-12.pdf#page=8",
               "Philippine Student Will Speak at Tea", None, "The Daily Iowan / University of Iowa Libraries", "1941-11-12",
               "Printed p. 8; Kenneth Kurihara, graduate student in economics with prior Philippines connection", C),
        source(P+"ki-1946", "https://pacificcitizen.org/wp-content/uploads/archives-menu/Vol.023_%2311_Sep_21_1946.pdf#page=2",
               "Three Nisei Appointed to East Schools", None, "Pacific Citizen", "1946-09-21",
               "Printed p. 2; Dr. Kenneth Kurihara’s wartime OSS work and later university appointment", C),
        source(P+"ki-alias", "https://www.archives.gov/kansas-city/finding-aids/alien-statements-iowa.html",
               "Alien Statements, Iowa: finding aid", None, "National Archives at Kansas City", None,
               "Indexed Kenneth and Kenkichi Kurihara entry; name corroboration only", A),
        dict(source(P+"yale-astp", "https://ead-pdfs.library.yale.edu/2768.pdf#page=6",
                    "Guide to the Army Specialized Training Division, Yale University, Records", None, "Yale University Library",
                    None, "PDF image 6, Japanese training records in 1943; program context rather than individual payroll", B),
             archival_identifier="Yale University Library, RU 89"),
        source(P+"ku-pc", "https://pacificcitizen.org/wp-content/uploads/archives-menu/Vol.034_%2301_Jan_05_1952.pdf#page=2",
               "Part of The Rev. Kuroda’s War Story Is Still Secret", "Herb Gordon", "Pacific Citizen", "1952-01-05",
               "Printed p. 2; Andrew Y. Kuroda interview and account of May 1944 transition from Army teaching to OSS", C),
        source(P+"ku-uu", "https://www.uudb.org/kuroda-andrew-yoshinobu/", "Kuroda, Andrew Yoshinobu",
               "Alan Seaburg", "Dictionary of Unitarian & Universalist Biography", "2007-01-31",
               "Early-career paragraphs; schools, pastorates, 1943–44 Army teaching and next OSS appointment", B),
        source(P+"ku-archives", "https://files.meadville.edu/files/resources/kuroda.pdf#page=1", "Andrew Y. Kuroda biographical note",
               None, "Meadville Lombard Theological School", None,
               "PDF image 1, coursework and earlier church posts; do not use its differing birth year", B),
        source(P+"ku-salem", "https://oregonnews.uoregon.edu/lccn/sn90066132/1941-07-03/ed-1/seq-2/",
               "Capital Journal, July 3, 1941", None, "Capital Journal / University of Oregon Libraries", "1941-07-03",
               "Printed p. 2, Hazel Green church column identifies Andrew Kuroda in the Wapato–Salem exchange pastorate", C),
        source(P+"ku-post", "https://www.washingtonpost.com/archive/local/1997/02/27/the-rev-andrew-kuroda-dies/120d0a56-c0dc-42c3-bde0-ac55e9bd604a/",
               "The Rev. Andrew Kuroda Dies", None, "The Washington Post", "1997-02-27",
               "Career chronology independently identifies the pastorates, military instruction at Michigan, and wartime OSS", C),
    ]
    existing = {
        "army-org": ("28a26f92-78af-5a1a-9c09-a843eb5975b4", "United States Army"),
        "up": ("a0d4db9d-8485-5d1c-801c-c8423a15b417", "University of the Philippines"),
        "iowa": ("a62d5f71-ab4d-52cb-a043-d9788e29fbd8", "University of Iowa"),
        "ohio": ("82ec98d3-36a7-50f7-901d-733e140223e3", "Ohio Wesleyan University"),
        "oberlin": ("16dafe5b-0c9d-540b-bc4c-51008fc287fa", "Oberlin College"),
    }
    orgs = [dict(supplied_organization(db, k, *v), key=P+k) for k,v in existing.items()]
    for k, n, kind, sector, city, region, country, notes in (
        ("yale", "U.S. Army Specialized Training Program at Yale University", "Army language course", "military",
         "New Haven", "Connecticut", "United States", "Host university is not assumed to be the payroll employer."),
        ("michigan", "U.S. Army Japanese Language School at the University of Michigan", "Army language school", "military",
         "Ann Arbor", "Michigan", "United States", "Keep this assignment distinct from the university and its separately organized Japanese ASTP course."),
        ("salem", "Salem Japanese Community Church", "religious congregation", "labor_nonprofit_and_religion",
         "Salem", "Oregon", "United States", "Congregation as named in the biographical account, not a modern successor."),
        ("wapato", "Japanese Methodist Church (Wapato)", "religious congregation", "labor_nonprofit_and_religion",
         "Wapato", "Washington", "United States", "Source description with locality, not an inferred formal corporate name."),
        ("auburn", "Auburn Theological Seminary", "seminary", "academia_and_research",
         "Auburn", "New York", "United States", "The documented 1934–37 attendance was at Auburn."),
        ("biblical", "Biblical Seminary in New York", "seminary", "academia_and_research",
         "New York", "New York", "United States", "Retain the historical name rather than substituting the later New York Theological Seminary."),
        ("meiji", "Meiji Gakuin College", "college", "academia_and_research",
         "Tokyo", None, "Japan", "Contemporary institution named by the biography; no college employment inferred."),
    ):
        orgs.append(dict(key=P+k, canonical_name=n, historical_name=n, organization_type=kind, sector=sector,
                         city=city, state_or_region=region, country=country, normalization_notes=notes))
    cases = {
        8: ("Shoishi Kurahashi", 424, "in_progress", 1, "conflicting", "conflicting_sources", None,
            "The printed original reads Shoishi. A wartime participant’s account identifies a similarly named Shoichi Kurahashi in Army training and subsequent OSS service, but the exact protected-field Army result has a substantive name disagreement. Neither candidate’s history is assigned to this filing.",
            "Box 424: reconcile the protected field and signed spelling with Army accession and training records. Do not merge the two renderings or assign a training or occupation claim from the disputed match.",
            ("army", "java"), []),
        11: ("Kenneth Kurihara", 424, "in_progress", 1, "high_confidence", "documented_prewar_employer_found",
             ["Kenkichi Kurihara", "Kenneth K. Kurihara"],
            "The 1946 Pacific Citizen identifies Dr. Kenneth Kurihara by exact printed name and wartime OSS service. The 1941 and 1943 Iowa reports match the distinctive full name, economics degree path and Philippines association. The National Archives Iowa finding aid records the given-name variant.",
            "Box 424: verify first OSS appointment and the formal employer for wartime teaching. Cross-check the Army program’s staffing files at Yale; the Philippine lecturer appointment is documented earlier work, not presumed last.",
            ("ki-1946", "ki-alias"), [
                result("up", "University of the Philippines", "Lecturer in economics", "employment", "high", C,
                       "Three years reported in 1943; start and departure dates not given", "documented_prewar",
                       "A 1943 notice states that Kenneth Kurihara had previously served three years as a lecturer in economics at the University of the Philippines.",
                       "The 1941 Iowa story corroborates his Philippines connection and supplies a separate student observation. Neither fixes the lecturer’s appointment dates or proves that it was his final civilian job.",
                       ("ki-1943",), ("ki-1941", "ki-1946"), field="named"),
                result("yale", "army specialized training program at Yale university", "Japanese instructor (announced)", "government_assignment", "medium", C,
                       "Announced September 30, 1943, for an October departure; attendance and end dates unverified", "temporal_relation_uncertain",
                       "The Daily Iowan announced that Kurihara would go to Yale to teach Japanese in an Army program. Yale preserves records of that program.",
                       "This is an announced appointment, not direct proof he reported, who paid him, or whether it immediately preceded OSS. Do not count Yale as an employer.",
                       ("ki-1943",), ("yale-astp", "ki-1946"), location=("New Haven","Connecticut","United States")),
                result("iowa", "University of Iowa", "Graduate student in economics", "student", "high", C,
                       "Student reported in November 1941; doctorate in July 1942", "documented_prewar",
                       "The university newspaper identifies Kurihara as an economics graduate student in 1941 and reports a doctorate in July 1942.",
                       "This documents education and degree month, not a start date or employment.",
                       ("ki-1941", "ki-1943"), end="1942-07", location=("Iowa City","Iowa","United States")),
                result("ohio", "Ohio Wesleyan", "Undergraduate student", "student", "medium", C,
                       "Degree in 1935 as reported in 1943", "documented_prewar",
                       "The Daily Iowan reports Kurihara’s bachelor’s degree at Ohio Wesleyan in 1935.",
                       "Retrospective degree year only; no payroll or exact attendance dates.",
                       ("ki-1943",), end="1935", location=("Delaware","Ohio","United States")),
                result("oberlin", "Oberlin college", "Graduate student", "student", "medium", C,
                       "Degree in 1936 as reported in 1943", "documented_prewar",
                       "The Daily Iowan reports Kurihara’s master’s degree at Oberlin College in 1936.",
                       "Retrospective degree year only; no payroll or exact attendance dates.",
                       ("ki-1943",), end="1936", location=("Oberlin","Ohio","United States")),
            ]),
        12: ("Takumi F Kurimoto", 424, "in_progress", 1, "high_confidence", "occupation_only_found", None,
             "An Army accession agrees with the full initialized name and exact protected field. The Placer County JACL roster independently lists Takumi F. Kurimoto with wartime military service. The Army entry records an occupation category, not the employing business.",
             "Box 424: identify the named business or self-employment from the signed history and establish the effective OSS date and intervening postings.",
             ("technical", "jacl"), [
                 result(None, None, "Chauffeur or bus, taxi, truck, or tractor driver", "unknown", "high", A,
                        "Single civilian occupation observation on the March 1941 Army record", "documented_prewar",
                        "The Army accession records a civilian occupational classification for chauffeurs or drivers of buses, taxis, trucks or tractors.",
                        "The category is broad. It neither selects a vehicle nor names a firm or distinguishes employment from independent work.",
                        ("army", "codebook"), ("technical", "jacl")),
                 result("army-org", "United States Army", "Private at Army entry", "military_assignment", "high", A,
                        "Army entry on March 26, 1941; no transfer or discharge date shown", "documented_prewar",
                        "A matching Army enlistment record dates Kurimoto’s accession as a private to March 26, 1941.",
                        "Dates initial service only. No unit or immediate predecessor to OSS is established.",
                        ("army",), ("technical", "jacl"), start="1941-03-26"),
             ]),
        14: ("Andrew Y Kuroda", 424, "in_progress", 1, "high_confidence", "completed", ["Andrew Yoshinobu Kuroda"],
             "A 1952 interview with Andrew Y. Kuroda matches the exact initialized name and explicitly dates his movement from Army language instruction into OSS. The institutional biography supplies Yoshinobu and the same service sequence. A 1941 newspaper independently documents the exchange pastorate which both biographical sources report.",
             "Box 424: compare the Army teaching appointment, civilian employment forms and OSS reporting order. Verify the payroll entity and any intervening paid civilian work; the two pastorates are documented, but salary is not.",
             ("ku-post",), [
                 result("michigan", "army language school at the University of Michigan", "Japanese-language instructor", "government_assignment", "high", C,
                        "Mid-1943 through May 1944, per the interview", "explicit_immediate",
                        "In a 1952 interview account, Kuroda’s Army Japanese teaching at Michigan lasted until May 1944, when he joined OSS.",
                        "The profile identifies an Army assignment hosted at the University of Michigan. Neither a university contract nor military rank is established.",
                        ("ku-pc", "ku-uu"), ("ku-post",), start="1943", end="1944-05",
                        immediate=True, location=("Ann Arbor","Michigan","United States")),
                 result("salem", "Salem Japanese Community Church", "Pastor", "professional_affiliation", "high", C,
                        "1941–42", "documented_prewar",
                        "A contemporary newspaper records Kuroda’s assignment to the local Japanese church; institutional sources name the Salem Japanese Community Church and date the pastorate to 1941–42.",
                        "This was the later of two documented pastorates. No payroll arrangement or continuous employment through wartime disruption is inferred.",
                        ("ku-salem", "ku-uu"), ("ku-archives", "ku-pc"), start="1941", end="1942",
                        location=("Salem","Oregon","United States")),
                 result("wapato", "Japanese Methodist Church at Wapato", "Pastor", "professional_affiliation", "high", C,
                        "1938–41", "documented_prewar",
                        "The 1941 exchange notice identifies Kuroda as the outgoing Wapato minister. The biography dates the Methodist pastorate to 1938–41.",
                        "The notice and biography document a church role. They do not state a compensation arrangement or a formal registered church name.",
                        ("ku-salem", "ku-uu"), ("ku-archives",), start="1938", end="1941",
                        location=("Wapato","Washington","United States")),
                 result("auburn", "Auburn Theological Seminary", "Seminary student", "student", "high", C,
                        "Reported 1934–37; degree in 1937", "documented_prewar",
                        "Kuroda’s interview and theological school biography place him at Auburn Theological Seminary in the 1930s.",
                        "Study, not employment; three-year period corroborated by the degree account.",
                        ("ku-pc","ku-archives","ku-uu"), start="1934", end="1937", location=("Auburn","New York","United States")),
                 result("biblical", "Biblical Seminary in New York", "Seminary student", "student", "high", B,
                        "Degree awarded in 1938", "documented_prewar",
                        "The seminary biography identifies Kuroda’s 1938 sacred theology degree from the Biblical Seminary in New York.",
                        "The degree establishes study rather than payroll or an exact start date.",
                        ("ku-archives","ku-uu"), end="1938", location=("New York","New York","United States")),
                 result("meiji", "Meiji Gakuin College", "College student", "student", "high", B,
                        "Bachelor’s study before U.S. seminary enrollment", "documented_prewar",
                        "The theological school note identifies Kuroda as a graduate of Meiji Gakuin College in Tokyo.",
                        "Earlier study is corroborated by independent accounts. No college job is documented.",
                        ("ku-archives","ku-uu","ku-post"), location=("Tokyo",None,"Japan")),
             ]),
    }
    return assemble(db, started, completed, docs, orgs, cases, prefix=P, page=261, reviewer=REVIEWER)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--database", type=Path, required=True)
    parser.add_argument("--comparison", type=Path, required=True)
    parser.add_argument("--started", required=True)
    parser.add_argument("--completed", required=True)
    args = parser.parse_args()
    with closing(sqlite3.connect(args.database.resolve().as_uri()+"?mode=ro&immutable=1", uri=True)) as db:
        bundle = build(db, json.loads(args.comparison.read_text()), args.started, args.completed)
    EvidenceBundle.model_validate(bundle)
    OUT.write_text(json.dumps(bundle, ensure_ascii=False, indent=2)+"\n", encoding="utf-8")
