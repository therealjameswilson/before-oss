"""Save dated findings for Fossel, Fosset and Fowle, and two archival outcomes."""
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

P = "b1200-p152-documentary-"
OUT = ROOT / "research/evidence-page152-documentary_batch-1200_2026-12-01.json"
HERALD = "https://cdn.manchesterhistory.org/News/Manchester%20Evening%20Hearld_1946-12-24.pdf#page=6"
FOSSET = "https://www.museedelaresistanceenligne.org/media.php?expo=&media=9388"
SHD = "https://www.museedelaresistanceenligne.org/musee/doc/pdf/ressource_source/196.pdf#page=236"


def build(db, started, completed):
    if datetime.fromisoformat(completed) < datetime.fromisoformat(started):
        raise ValueError("Review end must follow its beginning.")
    index, *_ = official()
    boxes = dict((r, (rank, note)) for r, rank, note in db.execute("""
        SELECT source_row_number,rank_raw,notes_raw FROM source_records
        WHERE source_page=152 AND source_row_number IN (2,19,20,43,46)
    """))
    if boxes != {2: ("Comman", None), 19: (None, "USN"), 20: ("S/Lt.", "French"), 43: ("Colonel", "French"),
                 46: (None, "USNR")}:
        raise ValueError("Recheck the five literal grade and branch fields.")
    documents = [
        dict(index, key=P+"index", stable_url=index["stable_url"]+"#page=152",
             archival_identifier="RG 226, Entry A1-224, Boxes 244–245",
             locator="Printed p. 152, rows 2, 19, 20, 43 and 46; protected fields withheld"),
        source(P+"herald", HERALD, "Fossel Named Baldwin Aide", None,
               "Manchester Evening Herald / Manchester Historical Society digital archive", "1946-12-24",
               "PDF image 6, printed p. 11, the appointment item and its biographical paragraph: Roper staff, 1941 Navy entry and OSS during the war", C),
        source(P+"zacek", "https://czasopisma.ipn.gov.pl/index.php/arpl/article/download/2648/2612/3803#page=7",
               "Charles Katek, a Friend Devoted to Our Cause: A Case of American-Czechoslovak Intelligence Cooperation, 1943–1945 (1948)",
               "Pavel Žáček", "Institute of National Remembrance, Aparat Represji w Polsce Ludowej", "2024",
               "Printed p. 311, Table 1, OSS London organization dated July 11, 1944, Lt. Leslie Fossel; DOI 10.48261/arprl242210", C),
        source(P+"roper", "https://ropercenter.cornell.edu/pioneers-polling/elmo-roper",
               "Elmo Roper", None, "Cornell University, Roper Center for Public Opinion Research", None,
               "Biographical note; early practice and changing partnerships, not evidence of Fossel's legal employer", B),
        source(P+"fosset", FOSSET, "Plaque à la mémoire de 5 résistants fusillés par les Allemands, Vendôme",
               "Annie Pennetier", "Musée de la Résistance en ligne / Le Maitron des fusillés et exécutés", None,
               "Contexte historique, Roger Edmond Fosset paragraph: BCRA recruitment in England before 3 July 1944 OSS deployment", B),
        dict(source(P+"shd", SHD, "Dossiers individuels des agents des réseaux",
                    "Service historique de la Défense", "Service historique de la Défense, Vincennes; Fondation de la Résistance scan",
                    None, "PDF image 236, reference GR 28 P 4 174/146, Roger FOSSET and cross-reference GR 16 P 229297", A),
             archival_identifier="GR 28 P 4 174/146"),
        source(P+"sussex", "https://www.plan-sussex-1944.net/fr/missions/mission_colere_salaud_filan.htm",
               "Mission Colère – Salaud – Filan", None, "Plan Sussex historical association", None,
               "Roster identifies sous-lieutenant Roger Fosset and Girard; rank and wartime context, not an earlier employer", C),
        dict(source(P+"fort", "https://archives.ales.fr/ark:/55408/m91q0468zwlg",
                    "Quelques informations sur le réseau Akak (1942–1944)", "Pierre Chevalier",
                    "Archives municipales d’Alès, Le Midi Rouge", "2016-12",
                    "Finding aid and description name Camille Fort as network chief; no dated earlier appointment", B),
             archival_identifier="REV 91"),
        source(P+"fort-museum", "https://www.museedelaresistanceenligne.org/personnedetail_pdf.php?id=20952#page=1",
               "Camille Fort (Rolland)", None, "Musée de la Résistance en ligne / La Résistance en Haute-Garonne",
               None, "PDF image 1: Akak leadership; 1940 occupation not supplied", B),
        source(P+"fourcault", "https://parismuseescollections.paris.fr/fr/musee-jean-moulin/oeuvres/le-colonel-pierre-fourcaud-et-le-general-raoul-magrin-vernerey-dit-monclar",
               "Le colonel Pierre Fourcaud et le général Raoul Magrin-Vernerey (dit Monclar)",
               None, "Paris Musées, Musée de la Libération de Paris – musée du général Leclerc – musée Jean Moulin",
               "1943-02", "Object record contrasts the handwritten 'FOURCAULT' with the museum identification as Pierre Fourcaud", B),
        source(P+"brigade", "https://www.aamtdm.net/images/stories/histoire/historique_brigade_para_om.pdf#page=4",
               "Historique de la brigade de parachutistes d’outre-mer",
               None, "Association des Anciens et des Amis des Troupes de Marine", None,
               "PDF image 4, names Commandant Fourcault without identifying his given name; not a verified OSS handoff", C),
        source(P+"oral", "https://salisburyassociation.org/fowle-william/", "Oral history: William Cowper Fowle",
               "William Cowper Fowle; interview by Bob Steck", "Salisbury Association", "1990-06-07",
               "Opening transcript: Williams degree, teaching and coaching sequence; later section dates U.S. history teaching to 1941", C),
        source(P+"dartmouth", "https://archive.dartmouthalumnimagazine.com/article/1945/2/1/1908",
               "1908: Class notes", "Laurence Symmes, William D. Knight, and Arthur Barnes", "Dartmouth Alumni Magazine",
               "1945-02", "Class notes, paragraph identifying Lieutenant William C. Fowle, U.S. Navy; wartime rank and branch only", B),
        source(P+"dartmouth-1938", "https://archive.dartmouthalumnimagazine.com/article/1938/10/1/1908",
               "1908: Class notes", None, "Dartmouth Alumni Magazine", "1938-10",
               "Class notes print the full name William Cowper Fowle, identity context only", B),
        source(P+"school", "https://www.hotchkiss.org/our-school/our-campus/athletics-facilities",
               "Athletic Facilities", None, "The Hotchkiss School", None,
               "Names the William C. Fowle Gymnasium; corroborates the school connection, not an employment date", B),
    ]
    organizations = [dict(supplied_organization(db, key, oid, name), key=P+key) for key, oid, name in (
        ("navy", "3960fa8e-a551-56cf-8305-b2b9e4961b9d", "United States Navy"),
        ("bcra", "3056684e-4315-514a-b18b-27462862a489", "Bureau Central de Renseignements et d'Action"),
        ("williams", "894f5b03-776a-591f-bdf0-5b85e8c4f8db", "Williams College"),
    )]
    organizations.append(dict(key=P+"roper-staff", canonical_name="Elmo Roper’s polling staff",
        historical_name="Staff of Elmo Roper", aliases=["Elmo Roper"], organization_type="public opinion research practice",
        sector="business_and_industry", city="New York", state_or_region="New York", country="United States",
        normalization_notes="Source names Roper's staff, not the firm's legal name. Do not merge with Fortune, the later Roper Center, or a documented partnership without employment records."))
    organizations.append(dict(key=P+"hotchkiss", canonical_name="The Hotchkiss School",
        historical_name="Hotchkiss School", aliases=["Hotchkiss"], organization_type="independent secondary school",
        sector="academia_and_research", city="Lakeville", state_or_region="Connecticut", country="United States",
        normalization_notes="The oral-history narrator calls the institution Hotchkiss. This is the Lakeville school, not Hotchkiss Gymnasium as a separate employer."))
    cases = {
        2: ("Camille Fort", 244, "not_started", 0, "high_confidence", "requires_archival_review", None,
            "The French archive description names Camille Fort as head of Akak and the museum identifies the same unusual name as a leader of that OSS-linked network. The printed index grade is abbreviated; the sources reviewed do not date earlier employment or service.",
            "Box 244: compare the signed dossier with French network records (Archives nationales 72AJ/35/VII) for Fort’s own earliest appointment and 1940 occupation, rather than assuming the wartime role was already held before OSS.",
            ("fort", "fort-museum"), []),
        19: ("Leslie Truman Fossel", 245, "not_started", 0, "high_confidence", "documented_prewar_employer_found", None,
             "The original spells the distinctive full name and specifies USN. The 1946 notice names Leslie T. Fossel as a Navy officer who served with OSS. The independently sourced July 1944 OSS London table identifies Lt. Leslie Fossel.",
             "Box 245: obtain his 1941 naval appointment and first OSS orders. Identify the exact legal employer and title at Roper and locate dates and employer for the separately mentioned South Dakota journalism.",
             (), [
                result("roper-staff", "staff of Elmo Roper", "Staff member, title not stated", "employment", "high", C,
                       "Several years before Navy entry in 1941; exact employment dates unknown",
                       "strongly_date_bounded",
                       "The December 1946 newspaper profile reports that Fossel worked on public-opinion analyst Elmo Roper’s staff in New York for several years before entering the Navy in 1941.",
                       "This is the last civilian work named in the pre-Navy sequence. The article does not identify the legal company, exact start or end, or an immediate transfer into OSS.",
                       ("herald",), ("index", "zacek", "roper"), last=True, field="named",
                       location=("New York", "New York", "United States")),
                result("navy", "Navy", "Naval officer", "military_assignment", "high", C, "Navy entry reported in 1941",
                       "documented_prewar",
                       "The 1946 profile places Fossel’s Navy entry in 1941 and identifies him as a former Navy officer who served with OSS during the war.",
                       "The Navy entry predates OSS, but the former naval command and first OSS orders are not given. The 1944 OSS roster confirms wartime service, not his first Navy assignment.",
                       ("herald",), ("index", "zacek"), start="1941"),
             ]),
        20: ("Roger Fosset", 245, "not_started", 0, "high_confidence", "requires_archival_review",
             ["Roger Edmond Fosset", "Girard"],
             "The index gives a French sous-lieutenant named Roger Fosset. The museum's account explicitly names his OSS deployment; the Sussex list agrees on name and grade, and the French defense inventory links his individual file.",
             "Box 245 and SHD GR 16 P 229297: verify first BCRA posting and OSS assignment date, earlier civilian work, and reconcile differing reported birth years without adopting either here.",
             (), [
                result("bcra", "BCRA", "French intelligence service member", "government_assignment", "high", B,
                       "Recruited in England before the documented 3 July 1944 deployment; recruitment date unknown",
                       "documented_prewar",
                       "Pennetier records Fosset volunteering in England and being recruited by the BCRA before a documented OSS deployment on July 3, 1944.",
                       "The source establishes earlier BCRA affiliation, not his earliest OSS cooperation or a formal or immediate transfer between agencies.",
                       ("fosset",), ("index", "shd", "sussex"), location=(None, "England", "United Kingdom")),
             ]),
        43: ("Andre Fourcault", 245, "not_started", 0, "ambiguous", "needs_identity_review", None,
             "The index says French Colonel Andre Fourcault. A unit history names a Commandant Fourcault without a given name; a February 1943 photo labelled Fourcault is catalogued by Paris Musées as Pierre Fourcaud. Neither proves the identity of this filing.",
             "Box 245: compare the signature and appointment with the UK SOE file lead HS 9/533/4 (André Delage); inspect the file rather than treating the unverified alias or Pierre Fourcaud's career as belonging to the index person.",
             ("fourcault", "brigade"), []),
        46: ("William C Fowle", 245, "not_started", 0, "probable", "needs_identity_review",
             ["William Cowper Fowle"],
             "The index gives William C Fowle and USNR. A contemporary Dartmouth alumni notice places Lieutenant William C. Fowle in the U.S. Navy; the same publication gives the full name in an earlier notice. The Salisbury oral history and the school's records corroborate the educator's work, but no record explicitly connects him to his first OSS assignment.",
             "Box 245: compare Naval Reserve appointments and first OSS orders with the school employment record. Check any leave before marking Hotchkiss as the last civilian employer.",
             (), [
                result("hotchkiss", "Hotchkiss", "Physical director and teacher (probable identity match)", "employment", "medium", C,
                       "Physical director from 1938; reports beginning U.S. history teaching in 1941",
                       "documented_prewar",
                       "Fowle recalled taking the Hotchkiss physical director appointment in 1938 and starting American history teaching in 1941.",
                       "These earlier appointments are dated for the probable candidate. The exact relationship of the school post to wartime leave is not verified.",
                       ("oral",), ("index", "dartmouth", "dartmouth-1938", "school"), start="1938", field="named",
                       location=("Lakeville", "Connecticut", "United States")),
                result("williams", "Williams College", "Freshman athletics coach (probable identity match)", "employment", "medium", C,
                       "About three years leading up to 1938, after graduation",
                       "documented_prewar",
                       "Fowle recalled returning to Williams after an earlier teaching appointment, coaching freshman athletics and helping scout for the varsity until 1938.",
                       "The coaching is a reported work affiliation, distinct from his student years; the date of initial hire is not recorded.",
                       ("oral",), ("index", "dartmouth", "dartmouth-1938"), end="1938", field="named",
                       location=("Williamstown", "Massachusetts", "United States")),
             ]),
    }
    bundle = assemble(db, started, completed, documents, organizations, cases, prefix=P, page=152,
                      reviewer="Before OSS: contemporary press and dated Franco-American service chronology")
    for doc in bundle["sources"]:
        doc["access_date"] = "2026-12-01"
    for update, attempt in zip(bundle["person_updates"], bundle["research_attempts"], strict=True):
        row = int(attempt["key"].rsplit("-", 1)[1])
        if row == 19:
            update.update(personnel_category="commissioned_naval_officer", commissioned_officer=True)
            attempt["rejection_reasons"] = ("The Roper staff reference gives no corporate identity. The South Dakota press work has no specific employer or date. "
                                             "The St. Olaf lead is undated; the public college digitization route did not supply a dated student record.")
        if row == 20:
            update.update(personnel_category="foreign_or_allied_military_personnel", commissioned_officer=True,
                          allied_or_foreign_personnel=True)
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
