"""Checkpoint the page 269 teaching, editorial and Coast Artillery evidence."""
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

P = "b1179-p269-doc-"
OUT = ROOT / "research/evidence-page269-documentary_batch-1179_2026-11-30.json"
CAIRO = (
    "https://www.elia.org.gr/userfiles/pdf_archieve/1945%204-1645%20Peloponnesus%2C%20"
    "Kalamata%2C%20Meligalas%2C%20OSS%20Missions%2C%20Helot%2C%20Gibson%2C%20Fatseas%2C%20"
    "%5B7%20pgs%5D%20226-190-Folder%2062%20%28Admin%29.pdf#page=1"
)
SAIBIGAIN = (
    "https://www.academia.edu/33477933/El_enigma_del_mito_y_la_historia_Basque_code_talkers_en_la_"
    "Segunda_Guerra_Mundial_La_OSS_y_el_Servicio_Vasco_de_Informaci%C3%B3n_la_Organizaci%C3%B3n_Airedale"
)
AES = (
    "https://americanethnologist.org/online-content/collections/legacies-and-genealogies-in-"
    "feminist-anthropology/eleanor-burke-leacock-and-historical-transformations-of-gender-beyond-timeless-patriarchy/"
)


def build(db, started, completed):
    if datetime.fromisoformat(completed) < datetime.fromisoformat(started):
        raise ValueError("Review end must follow its beginning.")
    idx, *_ = official()
    docs = [
        dict(idx, key=P+"index", stable_url=idx["stable_url"]+"#page=269",
             archival_identifier="RG 226, Entry A1-224, Boxes 438–439",
             locator="Printed p. 269, source rows 24, 29 and 40"),
        dict(source(P+"leary-cairo", CAIRO, "Report on HELOT mission: covering memorandum",
                    "Lewis Leary, Office of Strategic Services", "Greek Literary and Historical Archive (ELIA)",
                    "1945-04-16", "PDF image 1, name and official position; identity context only", A),
             archival_identifier="RG 226, Entry 190, Folder 62"),
        source(P+"walhout", "https://api.pageplace.de/preview/DT0400.9780755634156_A40252179/"
               "preview-9780755634156_A40252179.pdf#page=28",
               "Arab Intellectuals and American Power: Edward Said, Charles Malik, and the US in the Middle East",
               "M. D. Walhout", "I.B. Tauris / Bloomsbury", "2021",
               "Printed p. 21, PDF image 28; short-term teaching contracts and later Cairo recruitment", C),
        source(P+"tequesta", "https://ufdcimages.uflib.ufl.edu/UF/00/10/14/46/00001/00041_1.pdf#page=1",
               "Tequesta, volume 1, number 1: masthead", "Historical Association of Southern Florida",
               "Historical Association of Southern Florida / University of Florida Digital Collections", "1941-03",
               "PDF image 1, masthead naming the editor and the publication’s relationship to the university", C),
        source(P+"parks", "https://ufdcimages.uflib.ufl.edu/UF/00/10/14/46/00050/00090_1.pdf#page=73",
               "The First Fifty Years", "Arva Moore Parks",
               "Tequesta / Historical Association of Southern Florida", "1990",
               "Tequesta no. 50, p. 73, introduction to the index of volumes I–L; first editor and his professorship", B),
        dict(source(P+"lebaigue-study", SAIBIGAIN,
                    "El enigma del mito y la historia: Basque code talkers en la Segunda Guerra Mundial",
                    "Pedro J. Oiarzabal and Guillermo Tabernilla", "Saibigain / Asociación Sancho de Beurko Elkartea", "2017",
                    "No. 3, printed pp. 132–133, Jacques L. LeBaigue, note 358; papers in Box 439 and 1942–43 chronology", C),
             archival_identifier="ISSN 2530-0245; cited RG 226, Entry A1-224, Box 439"),
        dict(source(P+"lebaigue-orders", "https://valor.militarytimes.com/hero/22373/",
                    "Distinguished Service Cross citation: Jacques Lucien LeBaigue",
                    "Headquarters, European Theater of Operations, U.S. Army", "Military Times, Hall of Valor (transcription)",
                    "1945-05-09", "General Orders no. 87; name, commissioning branch and wartime OSS service", C),
             archival_identifier="ETOUSA General Orders No. 87, 9 May 1945"),
        dict(source(P+"lebaigue-france",
                    "https://www.vd-communication.fr/wp-content/uploads/2022/06/exportIr_compressed-1.pdf#page=161",
                    "Guerre de 1939–1945 : répertoire méthodique de la sous-série 72AJ",
                    "Patricia Gillet", "Archives nationales (France)", "2021",
                    "PDF image 161, 72AJ/1941, Région R 5; wartime OSS identity context", A),
             archival_identifier="FRAN_IR_054523, 72AJ/1941"),
        source(P+"leacock-aes", AES,
               "Eleanor Burke Leacock and Historical Transformations of Gender: Beyond Timeless Patriarchy",
               "Christine Ward Gailey", "American Ethnological Society", None,
               "Opening biographical paragraphs, Radcliffe in 1939; no link to the OSS index entry", B),
        source(P+"leacock-michigan",
               "https://blogs.lib.umich.edu/beyond-reading-room/eleanor-burke-leacock-feminist-anthropologist",
               "Eleanor Burke Leacock, Feminist Anthropologist", "Juli McLoone", "University of Michigan Library",
               "2015-03-30", "Guide to Leacock’s papers; Radcliffe, Barnard and assistantship not awarded", B),
    ]
    existing = {
        "aub": ("f5b83bfe-79ae-5a11-9e24-f9de61e4e5f3", "American University of Beirut"),
        "coast": ("991cf5cd-e4da-5c68-8028-f4f57adb2086", "United States Army Coast Artillery Corps"),
    }
    orgs = [dict(supplied_organization(db, k, *v), key=P+k) for k, v in existing.items()]
    orgs.extend([
        dict(key=P+"miami", canonical_name="University of Miami", historical_name="University of Miami",
             organization_type="university", sector="academia_and_research", state_or_region="Florida", country="United States",
             normalization_notes="The Florida university, not Miami University in Ohio or the journal it co-published."),
        dict(key=P+"tequesta-org", canonical_name="Tequesta (journal)", historical_name="Tequesta",
             organization_type="historical journal", sector="journalism_and_media", state_or_region="Florida", country="United States",
             normalization_notes="Journal of the Historical Association of Southern Florida, also a University of Miami bulletin in 1941."),
    ])
    cases = {
        24: ("Eleanor B Leacock", 438, "not_started", 0, "probable", "needs_identity_review", None,
             "The initialized name agrees with the name Eleanor Burke Leacock in institutional biographies. Those biographies document her education but do not identify her in OSS. The indexed person is not assigned the candidate’s schooling or later work.",
             "Box 438: verify expanded name and initial appointment. If the candidate match is confirmed, seek any paid work before that date; enrollment is not employment.",
             ("leacock-aes", "leacock-michigan"), []),
        29: ("Lewis Leary", 439, "not_started", 0, "high_confidence", "documented_prewar_employer_found",
             ["Lewis G. Leary, Jr."],
             "The exact uninitialized index name appears on an April 1945 OSS Cairo memorandum. Walhout names Lewis G. Leary, Jr., connects his earlier Beirut teaching with the same Cairo office, and identifies his recruiter. The 1941 masthead and the journal’s institutional history agree on the editor’s name and date.",
             "Box 439: obtain the first appointment date, pre-appointment employment statement and any approved leave. Compare Duke faculty registers and Miami departure records; the last civilian employer and immediate predecessor are not established.",
             ("leary-cairo",), [
                 result("aub", "AUB", "Short-term teacher", "employment", "high", C,
                        "Late 1920s; exact start and end not established", "documented_prewar",
                        "Walhout places Lewis G. Leary, Jr. among the university’s short-term teaching staff in the late 1920s.",
                        "The appointment is specifically described as contract teaching. The source does not establish a subject, academic rank, or separation date.",
                        ("walhout",), ("leary-cairo",), field="named", location=("Beirut", None, "Lebanon")),
                 result("miami", "University of Miami", "English professor", "employment", "high", B,
                        "Documented by the 1941 launch of Tequesta; appointment dates unknown", "documented_prewar",
                        "The journal’s anniversary history identifies its founding editor, Lewis Leary, as a University of Miami English professor in 1941.",
                        "The contemporaneous masthead locates his editorship at the university; the anniversary history independently identifies the faculty role. Neither establishes that this was his final civilian job.",
                        ("parks",), ("tequesta", "leary-cairo"), field="named", location=(None, "Florida", "United States")),
                 result("tequesta-org", "Tequesta", "Founding editor", "professional_affiliation", "high", C,
                        "First issue published March 1941", "documented_prewar",
                        "The inaugural issue names Lewis Leary as editor, and the journal’s anniversary history calls him its first editor.",
                        "The masthead establishes the editorial role but not a separate salary, employer, or contract with the historical association.",
                        ("tequesta", "parks"), ("leary-cairo",), location=(None, "Florida", "United States")),
             ]),
        40: ("Jacques L Lebaigue", 439, "not_started", 0, "high_confidence", "completed", ["Jacques Lucien LeBaigue"],
             "Oiarzabal and Tabernilla reference the same initialized name, rank and Box 439 personnel file. The general-orders transcription corroborates the expanded name, Coast Artillery affiliation and OSS service; the French national archive independently indexes the same initialized name and military grade in an OSS report.",
             "Box 439: ask for the 1943 assignment and OSS orders and signed civilian occupational history. No civilian employer was established by the inspected sources.",
             ("lebaigue-france",), [
                 result("coast", "Cuerpo de Artillería de Costa", "Army officer, Coast Artillery Corps",
                        "military_assignment", "high", C,
                        "Between commissioning on May 6, 1943 and OSS recruitment in September 1943",
                        "strongly_date_bounded",
                        "An archival study places Jacques LeBaigue in the Coast Artillery Corps after commissioning and before OSS recruitment in September 1943.",
                        "The study cites his Box 439 file and gives the sequence; the orders transcription independently identifies his branch. This is the last documented military assignment before recruitment, not a civilian employer or an exact transfer date.",
                        ("lebaigue-study",), ("lebaigue-orders", "lebaigue-france"), immediate=True),
             ]),
    }
    bundle = assemble(db, started, completed, docs, orgs, cases, prefix=P, page=269,
                      reviewer="Before OSS: teaching, editorial, archival military chronology and cautious namesake review")
    sources = {item["key"][len(P):]: item["stable_url"] for item in docs}
    claim_urls = {
        24: ("leacock-aes", "leacock-michigan"),
        29: ("walhout", "tequesta", "parks", "leary-cairo"),
        40: ("lebaigue-study", "lebaigue-orders", "lebaigue-france"),
    }
    for attempt in bundle["research_attempts"]:
        row = int(attempt["key"].rsplit("-", 1)[1])
        attempt["research_notes"] += " Inspected: " + "; ".join(sources[key] for key in claim_urls[row]) + "."
        attempt["rejection_reasons"] = cases[row][7]
    return bundle


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--database", type=Path, required=True)
    parser.add_argument("--started", required=True)
    parser.add_argument("--completed", required=True)
    args = parser.parse_args()
    with closing(sqlite3.connect(args.database.resolve().as_uri()+"?mode=ro&immutable=1", uri=True)) as db:
        bundle = build(db, args.started, args.completed)
    EvidenceBundle.model_validate(bundle)
    OUT.write_text(json.dumps(bundle, ensure_ascii=False, indent=2)+"\n", encoding="utf-8")
