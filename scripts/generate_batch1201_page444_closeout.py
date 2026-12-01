"""Save the last 15 first reviews and Joshua Starr's documentary follow-up."""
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
from scripts.generate_batch1163_page253_documentary import result
from scripts.generate_batch1166_page256_documentary import assemble

P = "b1201-p444-closeout-"
OUT = ROOT / "research/evidence-page444-closeout_batch-1201_2026-12-01.json"
I, R = "needs_identity_review", "requires_archival_review"
CASES = {
    25: ("Hattie V Starcher", 738, (0, 0), I, "Hattie V. Starcher / Hattie Starcher; wartime office and 1940 West Virginia discovery",
         "No literal Army name. West Virginia cemetery and census discovery leads give no independent service or work link to this ungraded original.",
         "Find the signed full V., hiring office and locality before assigning an occupation.", ()),
    26: ("Edythe C Staren", 738, (0, 0), R, "Edythe C. Staren / Edith C. Staren; wartime appointments and earlier work",
         "No literal Army entry or publicly corroborated wartime appointment. Later profiles for a different given name and possible relatives cannot identify this filer.",
         "Confirm signed spelling and complete C., then compare the hiring office with dated local records.", ()),
    27: ("John T Stark", 738, (83, 3), I, "John T. Stark / John Stark; wartime military and occupation discovery",
         "Three of 83 literal Army names agree on T. The ungraded original lacks a comparable service field, and no dated work source distinguishes a candidate.",
         "Require full name, first posting and a separate dated locality or workplace.", ()),
    29: ("Annette E Starke", 738, (0, 0), R, "Annette E. Starke / Annette E. Stark; civilian wartime records and early occupations",
         "No literal Army name. Modern school or directory results and different spellings do not supply a wartime appointment.",
         "Confirm surname, full E. and first dated appointment. Stark is a search variant only.", ()),
    30: ("John H Starkey", 738, (27, 5), I, "Capt. John H. Starkey / John Starkey; war rolls, officer lists and earlier work",
         "Five of 27 literal Army entries agree on H. Broad Allied wartime and naval references do not link a given full name, branch or locality to the captain in the index.",
         "Verify the first signed commission, full H. and service branch before looking for an employer in the matching locality.", ()),
    31: ("Marion L Starkey", 738, (2, 2), I, "Marion L. Starkey / Marion Lena Starkey; Hampton and Saugus, earlier work and wartime appointments",
         "The publisher identifies a historian who taught at Hampton Institute and edited the Saugus Herald. Both literal Army candidates agree on L., and the ungraded original supplies no linking field. The author's career is not assigned to this filing.",
         "Find a signed wartime appointment or another independent identifier. Confirm work dates from Hampton or the Herald only after matching the person.", ("starkey",)),
    34: ("Vastella Starks", 739, (0, 0), R, "Vastella Starks / Vastella Stark; wartime civilian staff and earlier occupations",
         "The distinctive literal name has no Army match; exact and variant search discovery did not independently connect a wartime appointment or earlier workplace.",
         "Verify the complete signed name, earliest duty and a prior locality in the original.", ()),
    35: ("Lucy Starling", 739, (0, 0), R, "Lucy Starling / Lucy Sterling; wartime Allied and U.S. civilian records and earlier work",
         "No literal Army entry. Broad war recollection leads and fictional names do not independently tie a dated wartime person to the ungraded row.",
         "Verify signed surname and first duty, plus an earlier dated city or institution.", ()),
    37: ("Margaret W Starnes", 739, (1, 0), I, "Margaret W. Starnes / Margaret Starnes; early directories, archival and obituary discovery",
         "One literal Army result does not agree on W. Regional obituary leads cannot establish that this index person had the same locality, wartime appointment or occupation.",
         "Find full W., earliest appointment and a separate locality marker before pursuing any earlier employer.", ()),
    38: ("Arthur B Starr", 739, (10, 0), I, "Arthur B. Starr / Arthur Starr; Army comparison, historical Georgia directory and service records",
         "No exact Army field match; none of ten literal names agrees on B. A postwar Georgia directory lead does not establish wartime identity or chronology.",
         "Compare the signed name and original protected field, then verify two independent identifiers.", ("albany-postwar",)),
    42: ("Martha J Starr", 739, (1, 0), I, "Martha J. Starr / Martha Starr; wartime appointments and period directories",
         "One literal Army result does not agree on J. A 1941–42 directory discovery lead alone cannot link an entry to this ungraded filer.",
         "Find signed full J. and hiring office, corroborated by an independent locality or dated workplace record.", ("albany-period",)),
    43: ("Natalie D Starr", 739, (0, 0), R, "Natalie D. Starr / Natalie Starr; wartime staff and institutional directories",
         "No literal Army name. Recent or uninitialed institutional discovery results do not link the exact index name to a wartime appointment.",
         "Recover full D., first signed appointment and an independent early work locality.", ()),
    44: ("Ogden Starr", 739, (0, 0), R, "Ogden Starr / Starr, Ogden; wartime rosters and industrial or newspaper discovery",
         "No literal Army match. Broad roster hits can use Ogden as a place rather than a given name. No independently confirmed occupation or earlier organization belongs to this filing yet.",
         "Confirm Ogden is the complete signed given name, then identify first duty and earlier locality.", ()),
    45: ("Roger S Starr", 739, (1, 1), I, "Roger S. Starr / Roger Starr; Mukden wartime records and pre-service work or education",
         "NARA's records guide identifies a Roger Starr in wartime OSS recordings without a middle initial. The adjacent identical printed name has one exact Army comparison; this row has no comparable field. The guide cannot assign the wartime record or a civilian biography to either original.",
         "Compare both separate Box 739 dossiers with the Mukden records; verify signed full name, first posting and dates before using a civilian biography.",
         ("roger",)),
}


def build(db, census, started, completed):
    if (census["payload_sha256"],census["army_records_audited"],census["source_page"]) != (
        ARMY_BULK_SHA256, ARMY_BULK_RECORDS, 444
    ) or datetime.fromisoformat(started) > datetime.fromisoformat(completed):
        raise ValueError("Use the pinned page 444 name census and an ordered review window.")
    remaining = {r for r, in db.execute("""
        SELECT s.source_row_number FROM source_records s JOIN person_source_links USING(source_record_id)
        JOIN person_entities p USING(person_id) WHERE s.source_page=444 AND p.research_status='not_started'
    """)}
    if remaining != CASES.keys() | {39}:
        raise ValueError("Recheck the complete unstarted page 444 cohort.")
    for row, case in CASES.items():
        counts = census["counts_by_printed_row"][str(row)]
        if (sum(counts.values()), counts.get("middle_agrees", 0)) != case[2]:
            raise ValueError(f"Recheck the Army name census at 444/{row}.")
    rank, note = db.execute("SELECT rank_raw,notes_raw FROM source_records WHERE source_page=444 AND source_row_number=39").fetchone()
    if (rank, note) != ("Lt. Col", "Br. Army"):
        raise ValueError("Recheck the original George R Starr grade and branch.")
    index, army, *_ = official()
    docs = [
        dict(index, key=P+"index", stable_url=index["stable_url"]+"#page=444",
             archival_identifier="RG 226, Entry A1-224, Boxes 738–739", locator="Printed p. 444; protected fields withheld"),
        dict(army, key=P+"army", locator="Literal-name census and protected field comparison; no employer inferred from the group's code"),
        source(P+"starkey", "https://www.penguinrandomhouse.com/authors/29544/marion-l-starkey/",
               "Marion L. Starkey", None, "Penguin Random House", None,
               "Author biography names the Saugus Herald and Hampton Institute; no link to the OSS filing", C),
        source(P+"albany-postwar", "https://dlg.usg.edu/record/zgn_albcd_dir-albany1949-50",
               "Miller’s Albany, Georgia city directory, 1949–1950", None, "Digital Library of Georgia", "1949",
               "Postwar directory discovery only; no prewar work or personal identifiers reproduced", B),
        source(P+"albany-period", "https://dlg.usg.edu/record/zgn_albcd_dir-albany1941-42",
               "Miller’s Albany, Georgia city directory, 1941–1942", None, "Digital Library of Georgia", "1941",
               "Unverified directory lead; no personal identifiers reproduced", B),
        dict(source(P+"roger", "https://www.archives.gov/research/guide-fed-records/groups/226.html",
                    "Records of the Office of Strategic Services", "National Archives and Records Administration",
                    "National Archives and Records Administration", None, "Sound Recordings, comments by Roger Starr on Mukden, China, 1945; guide omits the middle initial", A),
             archival_identifier="Record Group 226"),
        source(P+"legion", "https://branches.britishlegion.org.uk/branches/brussels-branch/history/remembrance/lt-col-george-starr-dso-mc/",
               "Decorated, daring and dauntless, Lieutenant Colonel George Starr DSO MC", None,
               "Royal British Legion, Brussels Branch", None, "Early Years: work at Madeley Wood and Mavor and Coulson, Brussels assignment and 1934 loan to a Spanish company", B),
        source(P+"memoire", "https://mvr.asso.fr/starr/",
               "STARR — George Reginald", None, "Mémoire Vive de la Résistance", None,
               "Early career: British coal-mining apprenticeship and Mavor and Coulson employment during the 1930s", C),
        dict(source(P+"balu", "https://journals.gold.ac.uk/index.php/bjmh/article/download/1426/1539/1685#page=11",
                    "Anne-Marie Walters vs. George Starr: Reflections on Gendered Representations Within the Special Operations Executive",
                    "Raphaële Balu", "British Journal for Military History", "2021",
                    "PDF image 11, note 45 cites Starr’s SOE personnel file; identity and branch context", C),
             archival_identifier="Cites The National Archives (UK), HS 9/1407/1"),
        source(P+"outlook", "https://iiif.library.cmu.edu/file/OUT_1940_012_010_08091940/OUT_1940_012_010_08091940.pdf#page=5",
               "American Jewish Outlook, August 9, 1940", None,
               "American Jewish Outlook / Carnegie Mellon University Libraries", "1940-08-09",
               "PDF image 5; notice of Dr. Joshua Starr's move from American Jewish Congress research to the Conference on Jewish Relations", C),
        source(P+"robison", "https://www.jewishdatabank.org/content/upload/bjdb/517/Jewish_Population_Studies_1943_Robison__Multiple_Studies_Included.pdf#page=1",
               "Jewish Population Studies, 1943", "Sophia M. Robison, with assistance from Joshua Starr",
               "Conference on Jewish Relations / Berman Jewish DataBank", "1943",
               "Title pages credit assistance and identify the publisher; no payroll or end date", C),
        source(P+"judaica", "https://www.encyclopedia.com/religion/encyclopedias-almanacs-transcripts-and-maps/starr-joshua",
               "Starr, Joshua", None, "Encyclopaedia Judaica / Encyclopedia.com", None,
               "Opening biography: historical scholarship, 1933–35 research student and American Jewish Congress staff", C),
    ]
    orgs = [dict(key=P+k, canonical_name=n, historical_name=n, aliases=aliases, organization_type=t,
                 sector=s, city=c, state_or_region=reg, country=country, normalization_notes=why)
            for k,n,aliases,t,s,c,reg,country,why in (
        ("mavor", "Mavor and Coulson Ltd", ["Mavor and Coulson", "Mavor & Coulson"],
         "mining-machinery manufacturer", "business_and_industry", "Glasgow", "Scotland", "United Kingdom",
         "Historical Glasgow manufacturer; Belgian locations are work assignments. Neither the company nor a mine is classified as an oil employer."),
        ("congress", "American Jewish Congress", [], "nonprofit and advocacy organization",
         "labor_nonprofit_and_religion", "New York", "New York", "United States",
         "The 1940 notice identifies the research department of the American Jewish Congress, not the American Jewish Committee or World Jewish Congress."),
        ("conference", "Conference on Jewish Relations", [], "scholarly association",
         "academia_and_research", "New York", "New York", "United States",
         "Historical name on the 1943 publication; do not conflate it with the American Jewish Congress or the publisher's later activities."),
        ("school", "American School of Oriental Research (Jerusalem)", ["American School of Oriental Research in Jerusalem"],
         "research and academic institution", "academia_and_research", "Jerusalem", None, "Mandate Palestine",
         "Name used by the biographical reference for the 1930s institution; no employment or degree inferred."),
    )]
    outcomes = {}
    for row, (name, box, _, status, _, match, follow, refs) in CASES.items():
        outcomes[row] = (name, box, "not_started", 0, "ambiguous" if status == I else "unresolved",
                         status, None, match, f"Box {box}: {follow}", ("army",)+refs, [])
    outcomes[39] = ("George R Starr", 739, "not_started", 0, "high_confidence", "documented_prewar_employer_found",
        ["George Reginald Starr", "Hilaire"],
        "The original gives George R. Starr, lieutenant colonel, British Army. The Legion agrees on name and grade; the French account expands the R. to Reginald and the UK file cited by Balu corroborates special-service identity. The OSS filing alone does not make him a U.S. OSS employee.",
        "Box 739 and UK HS 9/1407/1: compare the signed dossier and UK service record for the civil-to-military transition and the basis and date of this Allied filing.",
        (), [
            result("mavor", "Mavor and Coulson Ltd", "Mining-equipment installation supervisor", "employment", "high", B,
                   "Documented during the 1930s, including loan to a Spanish company in 1934",
                   "documented_prewar",
                   "The Royal British Legion and Mémoire Vive describe Starr working for Glasgow mining-machinery manufacturer Mavor and Coulson, with assignments on the European continent.",
                   "The sources date this earlier work but not the precise employer at the time of British Army entry. The Spanish host is not named, and no OSS transfer is established.",
                   ("legion","memoire"), ("index","balu"), field="named", location=("Brussels",None,"Belgium")),
            result(None, None, "Coal miner at Madeley Wood Colliery", "employment", "high", B,
                   "About two years after leaving school, before his later engineering work", "documented_prewar",
                   "The Legion names Madeley Wood Colliery in Shropshire as Starr’s early worksite; the French biography corroborates early coal-mining work in Shropshire.",
                   "The named colliery is the worksite. These sources do not identify the operating employer or give specific payroll dates.",
                   ("legion","memoire"), ("index","balu"), field="unnamed", location=(None,"Shropshire","United Kingdom")),
        ])
    outcomes[41] = ("Joshua Starr", 739, "occupation_only_found", 1, "probable", I, None,
        "The unique exact Army name and protected field identify the index and Army record. The Army’s civilian writing and editing group agrees with the historian's contemporary work, but the press and academic records do not independently link him to the indexed wartime appointment. These are qualified candidate affiliations.",
        "Box 739: obtain the signed career statement and first orders to confirm the historian match and establish when he left the Conference.",
        ("army",), [
            result("congress", "American Jewish Congress", "Research department staff (probable identity match)", "employment",
                   "medium", C, "Before the move reported August 9, 1940", "documented_prewar",
                   "The August 1940 notice says that Dr. Joshua Starr left the American Jewish Congress research department for a new appointment.",
                   "The exact start date and research job title are unspecified. The notice does not connect this role to a wartime transfer.",
                   ("outlook",), ("index","army","judaica"), field="named"),
            result("conference", "Conference on Jewish Relations", "Executive secretary (probable identity match)", "employment",
                   "medium", C, "Appointment reported by August 9, 1940", "documented_prewar",
                   "The same notice reports that Starr became executive secretary of the Conference on Jewish Relations.",
                   "The 1943 volume credits his research assistance but does not prove he still held the executive job in 1943, was paid throughout, or transferred directly to OSS.",
                   ("outlook",), ("index","army","robison"), field="named"),
            result("school", "American School of Oriental Research in Jerusalem", "Research student (probable identity match)", "student",
                   "medium", C, "1933–1935, as reported", "documented_prewar",
                   "The Encyclopaedia Judaica biography identifies Joshua Starr as a research student in Jerusalem from 1933 to 1935.",
                   "This is earlier education, not employment, and remains qualified pending independent identification.",
                   ("judaica",), ("index","outlook"), start="1933", end="1935", location=("Jerusalem",None,"Mandate Palestine")),
        ])
    bundle = assemble(db, started, completed, docs, orgs, outcomes, prefix=P, page=444,
                      reviewer="Before OSS: final first-pass reviews and dated early careers on page 444")
    for doc in bundle["sources"]:
        doc["access_date"] = "2026-12-01"
    for update, attempt in zip(bundle["person_updates"], bundle["research_attempts"], strict=True):
        row = int(attempt["key"].rsplit("-", 1)[1])
        if row in CASES:
            attempt.update(query_text=f"Printed p. 444/{row}: {CASES[row][4]}; original index and literal Army census.",
                           rejection_reasons=CASES[row][5], query_variant_type="archival_research_and_disambiguation")
            update["archival_review_priority"] = "high" if CASES[row][3] == I else "medium"
        if row == 39:
            update.update(personnel_category="foreign_or_allied_military_personnel", commissioned_officer=True,
                          allied_or_foreign_personnel=True)
    return bundle


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for flag in ("database", "name-census"):
        parser.add_argument("--"+flag, type=Path, required=True)
    for flag in ("started", "completed"):
        parser.add_argument("--"+flag, required=True)
    args = parser.parse_args()
    with closing(sqlite3.connect(args.database.resolve().as_uri()+"?mode=ro&immutable=1", uri=True)) as db:
        bundle = build(db, json.loads(args.name_census.read_text()), args.started, args.completed)
    EvidenceBundle.model_validate(bundle)
    OUT.write_text(json.dumps(bundle, ensure_ascii=False, indent=2)+"\n", encoding="utf-8")
