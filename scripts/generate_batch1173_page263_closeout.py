"""Record row-specific evidence and referrals for page 263's last 23 reviews."""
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

P = "b1173-p263-close-"
OUT = ROOT / "research/evidence-page263-closeout_batch-1173_2026-11-30.json"
I, R = "needs_identity_review", "requires_archival_review"
NAMES = {
    3: ("Roger Lafont", 427, (0, 0)),
    4: ("Andre Lafontaine", 427, (0, 0)),
    6: ("Charles R Lafrance", 427, (0, 0)),
    7: ("Marie L Lagarde", 427, (1, 1)),
    8: ("Dominick Lagatta", 427, (0, 0)),
    10: ("Joseph W Lagattuta", 427, (0, 4)),
    12: ("Clinton A9? Lageson", 427, (0, 0)),
    13: ("Joseph Lagioia", 427, (0, 0)),
    15: ("Bernard Lahasky", 427, (0, 0)),
    18: ("E. Cecily Lahr", 427, (0, 0)),
    20: ("[fnu] Lahti", 428, (0, 0)),
    21: ("Alan F Laidlaw", 428, (1, 1)),
    23: ("Wilfred Lailes", 428, (0, 0)),
    24: ("Kenneth A Lain", 428, (1, 1)),
    25: ("Richard B Laing", 428, (2, 5)),
    26: ("Robert Laing", 428, (0, 11)),
    27: ("Barbara V Laird", 428, (0, 0)),
    29: ("Paul O Laitinen", 428, (1, 1)),
    33: ("Julie E Lake", 428, (0, 0)),
    34: ("Pauline E Lake", 428, (0, 0)),
    39: ("Rosella J Lalli", 428, (0, 0)),
    43: ("Victoria E Lamacchia", 428, (0, 0)),
    45: ("Robert F Lamar", 428, (1, 13)),
}

# Search actually conducted; why a claim was held; next archival action; contextual citations.
HELD = {
    6: (R, "Charles R. Lafrance, La France, and army/civilian work",
        "The literal Army census found no agreement; nearby French/Canadian military and work references lack the exact initialized name or a second identifier.",
        "Verify the signed spelling, full R., and original position and prior employer.", ()),
    7: (I, "Marie L. Lagarde, La Garde and WAC/WAAC service",
        "One literal Army entry agrees on L.; the OSS field is prefixed and was not compared in the ordinary Army number pass. Later family indexes do not supply an independent wartime identity or earlier work.",
        "Verify the women's Army personnel file and exact number class before adopting its entry date or identifying a civilian employer.", ()),
    8: (R, "Dominick Lagatta, Dominic, Domenic and La Gatta; nearby Vincent row checked separately",
        "Neither the exact number nor literal name agreed with the Army corpus. Different first names, spellings and nearby index rows cannot transfer an occupation.",
        "Compare signed forms and protected Army fields; obtain the first dated assignment and application.", ()),
    10: (I, "Joseph W. Lagattuta, La Gattuta, military registers and ship records",
         "None of four literal Army names agrees on W.; the shorter field gave no comparison hit. Passenger and later burial references with a plausible name do not independently establish the prior employer or military posting.",
         "Request the full W., commission and earlier service/education record before attaching travel or cemetery evidence.", ()),
    13: (R, "Joseph Lagioia, La Gioia and Lagioja; Navy/Army service and commercial directories",
         "No literal Army name matched. A supplementary zero-padded Army comparison did not match and is not a search of naval muster rolls; no checked source attaches an earlier civilian job.",
         "Verify printed grade, number type and branch; then compare the signed original to service and civilian-work records.", ()),
    15: (I, "Bernard Lahasky, B. Lahasky and earlier dated medical or Army materials",
         "No exact or literal Army corroboration. The LSU alumni magazine places a Bernard Lahasky in its 1949 medical class; that graduation is not evidence of work or study before OSS.",
         "Obtain the Army identity and first OSS date before tracing any earlier training or employment.", ("lahasky",)),
    18: (R, "E. Cecily Lahr, Cecily Lahr and alternate initial usage in historical directories",
         "Maryland's later archival index has the exact unusual form, but no independent OSS bridge or earlier work appears in the record examined. Army name comparison gave no corroboration.",
         "Confirm whether Cecily is a middle or preferred name, then use the original application to locate the earlier employer.", ("lahr",)),
    20: (R, "Lahti, warrant officer, U.S. and Finnish wartime records, no forename supplied",
         "The rendered index explicitly prints [fnu]. A warrant-style prefixed field is outside the ordinary Army comparison, and surname-only namesakes are not evidence of nationality, identity, or prior work.",
         "Retrieve the original warrant/appointment to recover the given name and branch before searching employers or units.", ()),
    23: (I, "Wilfred Lailes, Lails and Lyles; Army registers and earlier work",
         "An Army cemetery transcription names Wilfred Lailes and WWII service, with a later grade; the exact field and literal name had no Army bulk agreement. The burial register supplies no dated first Army assignment or civilian job.",
         "Verify membership, first posting and original service field; do not adopt the later grade as the OSS appointment grade.", ("lailes",)),
    24: (I, "Kenneth A. Lain, Laine and Lane; Army captain and dated job leads",
         "One literal Army surname/given name agrees on A.; the shorter field did not yield a match. None of the alternate surname results supplies independent identity evidence or an earlier job.",
         "Find the full middle name, commission and protected field on the original records.", ()),
    25: (I, "Richard B. Laing, Richard Laing and Laing/Lang variants; Army captain and civil work",
         "Two of five literal Army candidates agree on B.; the shorter field comparison matched neither. Robert Laing is a separate index row and his records do not resolve Richard.",
         "Distinguish both B. candidates with the Army commission, number, and recruitment-location chronology.", ()),
    26: (I, "Robert Laing, Robert Lang, Palestine wartime and prewar institutional search",
         "NARA describes a same-name Palestine field representative in OSS files covering roughly 1943–46. This is useful wartime context, not a pre-OSS job or a verified link for the unnumbered civilian row. Eleven Army names do not give a distinct match.",
         "Review the selected RG 226 file and signed Box 428 application to verify the first appointment and prior employer.", ("laing-oss",)),
    27: (R, "Barbara V. Laird, Barbara Laird and V. Laird; civilian applications and earlier work",
         "The literal Army census is negative; uninitialized newspaper and alumni names lack a wartime identity or earlier-employer link.",
         "Obtain the original civilian appointment and full names, verify any name changes, then trace a dated job.", ()),
    29: (I, "Paul O. Laitinen, Laytinen and Lehtinen candidate spellings; WWII and occupation",
         "One literal Army entry carries O.; no independent service field establishes that the name belongs to this unnumbered filing. Alternate surname results do not corroborate an earlier employer or nationality.",
         "Recover full O., locality and signed papers before comparing Army or civilian histories.", ()),
    33: (R, "Julie E. Lake, Julia E. Lake and J. E. Lake; civil-service grades and 1940s work",
         "No literal Army match or independently corroborated contemporary civilian evidence. Neither the neighboring civilian Lake row nor results for Julia establish this exact person.",
         "Request the CAF-3 form and earlier employer; independently verify the exact form Julie or Julia.", ()),
    34: (R, "Pauline E. Lake, Pauline Lake and P. E. Lake; civil-service and earlier work",
         "No literal Army match or contemporaneous work evidence with independent identifiers. The neighboring Lake entries do not substantiate a relationship or shared job.",
         "Verify CAF-4 enlistment/employment paperwork, full E. and earlier workplace; keep the Lake rows separate.", ()),
    39: (R, "Rosella J. Lalli, Rosella Lalli and Rosa Lalli; CAF-4 and earlier work",
         "A later Maryland archival index repeats the initialized name, but does not corroborate the OSS identity or employment. No literal Army match.",
         "Recover the civilian application, signed name and prior job; do not transfer Dominic Lalli’s military information.", ("lalli",)),
    43: (R, "Victoria E. Lamacchia, La Macchia, and Victoria LaMacchia; civilian work and WWII",
         "No literal Army match; period and later Lamacchia entries lacked the exact forename or independent identifiers, and do not establish a prior job.",
         "Recover the full name, any recorded earlier surname and dated work statement in the original dossier.", ()),
    45: (I, "Robert F. Lamar, La Mar and Lemar; major, officer registers and work",
         "One of thirteen literal Army candidates carries F. No protected-field comparison or independently linked appointment supports a prior duty station. Records for other Robert Lamar military candidates are not transferable.",
         "Compare the original commission and full F. against the name candidates before adopting prior service or a civilian career.", ()),
}


def check_cohort(db, comparison, census):
    pin = ARMY_BULK_SHA256, ARMY_BULK_RECORDS
    if (comparison["payload_sha256"], comparison["source_records_scanned"]) != pin or (
        census["payload_sha256"], census["army_records_audited"], census["source_page"]
    ) != (*pin, 263):
        raise ValueError("Use the pinned page 263 Army comparisons.")
    compared = {r["row"]: r for r in comparison["rows"] if r["page"] == 263}
    for basis, rows in (("exact_eight_digit", (8, 12, 15, 23)),
                        ("seven_digit_zero_padded_lead", (10, 13, 21, 24, 25))):
        for r in rows:
            item = compared[r]
            if (item["comparison_basis"], item["matches"], item["shared_identifier"]) != (basis, [], False):
                raise ValueError(f"Recheck the Army field comparison at 263/{r}.")
    for r, (_, _, expected) in NAMES.items():
        count = census["counts_by_printed_row"][str(r)]
        if (count.get("middle_agrees", 0), sum(count.values())) != expected:
            raise ValueError(f"Recheck the literal Army census at 263/{r}.")
    remaining = db.execute("""
        SELECT s.source_row_number
        FROM source_records s JOIN person_source_links l USING (source_record_id)
        JOIN person_entities p USING (person_id)
        WHERE s.source_page=263 AND p.research_status='not_started'
    """).fetchall()
    if {r for (r,) in remaining} != set(NAMES):
        raise ValueError("Recheck this page's unreviewed cohort.")


def build(db, comparison, census, started, completed):
    if datetime.fromisoformat(completed) < datetime.fromisoformat(started):
        raise ValueError("Review end must follow its beginning.")
    check_cohort(db, comparison, census)
    idx, army, *_ = official()
    docs = [
        dict(idx, key=P+"index", stable_url=idx["stable_url"]+"#page=263",
             archival_identifier="RG 226, Entry A1-224, Boxes 427–428", locator="Printed p. 263; protected fields withheld"),
        dict(army, key=P+"army", locator="Pinned literal-name and bounded number comparisons; negative results are not comprehensive"),
        source(P+"lafont-career","https://www.aassdn.org/FLEURS.pdf#page=19",
               "Lafont Roger, Marcel, François: military chronology",None,"Amicale des anciens des services spéciaux de la Défense nationale",
               None,"PDF image 19; postings dated May 28, 1918, and February 9, 1923",B),
        dict(source(P+"lafont-shd","https://www.servicehistorique.sga.defense.gouv.fr/sites/default/files/2020-01/SHDGR_REP_8YE_F-N.pdf#page=341",
                    "French Army officers' individual files: names F–N",None,"Service historique de la Défense",
                    None,"PDF image 341; entry for Roger Marcel François Lafont, eventual colonel; separate Roger André entry",A),
             archival_identifier="SHD GR 8 YE 100672"),
        source(P+"lafontaine-1943","https://www.cnd-castille.org/wp-content/uploads/2021/10/infiltrations_into_france.pdf#page=81",
               "History of WWII Infiltrations into France, appendix 36","Pierre Tillet","CND-Castille",
               "2021","PDF image 81; June 15, 1943 entry identifying André Lafontaine in an SIS radio role",C),
        source(P+"lafontaine-1944","https://www.resistance-brest.net/IMG/pdf/infiltrations_en_francedec2024.pdf#page=181",
               "Historique 2ième GM Infiltrations en France, appendix 36","Pierre Tillet","Résistance Brest",
               "2024","PDF image 181; August 1944 same individual, now in a joint assignment naming OSS; updated edition by the same compiler",C),
        dict(source(P+"lafontaine-shd","https://www.museedelaresistanceenligne.org/musee/doc/pdf/ressource_source/137b.pdf#page=126",
                    "Inventaire de la sous-série GR 28 P 4",None,"Service historique de la Défense / Musée de la Résistance en ligne",
                    None,"PDF image 126; individual dossier name and cross-reference to resistance personnel proceedings",A),
             archival_identifier="SHD GR 28 P 4 120-8 and GR 16 P 329654"),
        source(P+"lageson-nd","https://www.veterans.nd.gov/sites/www/files/documents/resource/L.pdf#page=4",
               "North Dakota military service record compilation: L",None,"North Dakota Department of Veterans Affairs",
               None,"PDF image 4, Clinton A. Lageson; Army entry November 24, 1942 and listed grade PFC",A),
        source(P+"lageson-obit","https://www.genlookups.com/mn/webbbs_config.pl/noframes/read/1856",
               "Clinton Lageson obituary: newspaper death notice transcription",None,"GenLookups; original newspaper not named by the transcription",
               "2004","Clinton Lageson section; school graduation, CCC bridge building, then Army, training at Long Beach, and OSS appointment",C),
        dict(source(P+"laidlaw-1932","https://storage.googleapis.com/mnhs-finding-aids-public/library/findaids/01305/pdfa/01305-00013.pdf#page=82",
                    "University of Minnesota Board of Regents proceedings: January–June 1932",None,"Minnesota Historical Society",
                    "1932","PDF image 82, University of Minnesota forestry degree list, Alan Fulmer Laidlaw",A),
             archival_identifier="Minnesota Historical Society, Board of Regents minutes, 01305-00013"),
        source(P+"laidlaw-1939","https://doczz.net/doc/1861653/the-gopher-peavey-1939---department-of-forest-resources",
               "The Gopher Peavey, 1939","University of Minnesota School of Forestry","University of Minnesota / digitized institutional publication",
               "1939","Alumni News and alumni directory: Al Laidlaw, class of 1932, as Project Biologist; directory names Alan F. Laidlaw",B),
        source(P+"laidlaw-va","https://www.interment.net/united-states/colorado/denver/fort-logan-national-cemetery/transcription/88.php?page=752",
               "Fort Logan National Cemetery: burial transcription",None,"Interment.net, transcribed from the Department of Veterans Affairs",
               None,"Alan F. Laidlaw, WWII Army and later listed rank Major; not a documented transfer to OSS",C),
        source(P+"lahasky","https://www.medschool.lsuhsc.edu/alumni_affairs/docs/Medicinews%202018%20Spring.pdf#page=4",
               "Medicinews, Spring 2018",None,"Louisiana State University Health Sciences Center",
               "2018","PDF image 4, Bernard Lahasky appears as class of 1949, after OSS",B),
        source(P+"lahr","https://msa.maryland.gov/megafile/msa/coagserm/cm800/cm800/000000/000002/pdf/msa_cm800_000002.pdf#page=38",
               "Maryland State Archives: archival index, MSA CM800-2",None,"Maryland State Archives",
               None,"PDF image 38, E. Cecily Lahr; later name evidence only",A),
        source(P+"lailes","https://www.interment.net/united-states/new-mexico/veterans-burials/records.php?page=463&sort=za",
               "New Mexico veterans burials: transcription",None,"Interment.net",
               None,"Wilfred Lailes entry; Army WWII, no earlier posting documented",C),
        dict(source(P+"laing-oss","https://www.archives.gov/files/iwg/declassified-records/rg-226-oss/entry-210.pdf#page=112",
                    "Records of the Office of Strategic Services: Entry 210",None,"National Archives and Records Administration",
                    None,"PDF image 112, records by and relating to Robert Laing in Palestine, circa 1943–1946",A),
             archival_identifier="RG 226, Entry 210, WN 12016"),
        source(P+"lalli","https://msa.maryland.gov/megafile/msa/stagserm/sm200/sm224/000000/000025/pdf/msa_sm224_000025.pdf#page=25",
               "Maryland State Archives: archival index, MSA SM224-25",None,"Maryland State Archives",
               None,"PDF image 25, Rosella J. Lalli; name-only clue after WWII",A),
    ]
    existing = {
        "army-org": ("28a26f92-78af-5a1a-9c09-a843eb5975b4", "United States Army"),
        "ccc": ("1ff0bd9b-094a-5700-abfc-ee495e8a8fd2", "Civilian Conservation Corps"),
        "minnesota": ("a7d41a87-9f88-51a4-9eb3-fb8de0ce10a1", "University of Minnesota"),
        "sis": ("582a0de1-69be-5880-a1a4-5b44035c7d39", "Secret Intelligence Service (United Kingdom)"),
    }
    orgs = [dict(supplied_organization(db, k, *v), key=P+k) for k, v in existing.items()]
    for k,n,t,sector,country,note in (
        ("ri139","139e régiment d’infanterie","French Army regiment","military","France","Historical regiment as named for the 1918 appointment."),
        ("bcr-saar","Bureau de centralisation des renseignements (Saar)","French Army staff office","military","France","French Army office under the commander of the troops stationed in the Saar; French organization, not a geographic label for the territory."),
        ("scs","Soil Conservation Service","federal agency","federal_government","United States","Historical USDA agency; do not substitute the successor Natural Resources Conservation Service."),
    ):
        orgs.append(dict(key=P+k, canonical_name=n, historical_name=n, organization_type=t, sector=sector,
                         country=country, normalization_notes=note))
    cases = {}
    for r,(status, _, why, follow, refs) in HELD.items():
        name, box, _ = NAMES[r]
        cases[r] = (name, box, "not_started", 0, "ambiguous" if status==I else "unresolved", status,
                    None, why, f"Box {box}: {follow}", ("army", *refs), [])

    def dossier(r, confidence, status, variants, why, follow, refs, claims):
        name, box, _ = NAMES[r]
        cases[r] = (name, box, "not_started", 0, confidence, status, variants, why, f"Box {box}: {follow}", refs, claims)

    dossier(3, "probable", I, None,
        "A French military chronology identifies Roger Marcel François Lafont as a French officer whose career passes through lieutenant colonel. The French military archive confirms his full name and separately lists Roger André Lafont. The OSS row agrees on name and lieutenant-colonel rank, but has no protected matching field or verified appointment link.",
        "Compare the OSS filing with French officer dossier GR 8 YE 100672 and verify the first OSS association; do not substitute Roger André or Roger Vincent Lafont.",
        ("lafont-shd",), [
            result("ri139","139ème Régiment d'infanterie","Second lieutenant (candidate)","military_assignment","medium",B,
                   "Joined on May 28, 1918","documented_prewar",
                   "The French military chronology records Lafont joining the 139th Infantry Regiment as a second lieutenant in May 1918.",
                   "Dated French Army appointment for the candidate; independent OSS identity has not been confirmed.",
                   ("lafont-career",),("lafont-shd",),start="1918-05-28"),
            result("bcr-saar","Bureau de Centralisation des Renseignements","Deputy head (candidate)","military_assignment","medium",B,
                   "Appointed on February 9, 1923","documented_prewar",
                   "The chronology records a February 1923 appointment as deputy to the head of the office under the French troop command in the Saar.",
                   "This is an earlier dated military assignment, not proven immediate before OSS. The office is French Army staff.",
                   ("lafont-career",),("lafont-shd",),start="1923-02-09"),
        ])
    dossier(4, "probable", I, ["André Lafontaine"],
        "The historical compilation gives the same initialized-free name, radio function and documentary alias in an SIS context in 1943 and in the 1944 assignment naming OSS. The French military finding aid separately names André Lafontaine and supplies a corrected dossier cross-reference; the unnumbered NARA row does not supply an independent person-specific identifier.",
        "Compare the original Box 427 filing with SHD GR 28 P 4 120-8 and GR 16 P 329654. The latter is the corrected nominal cross-reference, not the erroneous identifier in an earlier edition's 1944 entry.",
        ("lafontaine-shd","lafontaine-1944"), [
            result("sis","SIS","Radio operator (candidate)","government_assignment","medium",C,
                   "Dated June 1943; separate OSS-linked evidence dated August 1944","documented_prewar",
                   "Tillet's compilation places André Lafontaine in an SIS radio role in June 1943, before the August 1944 assignment naming OSS.",
                   "Both dated reports come from the same compiler, not independent accounts. This does not establish payroll, formal transfer or a first OSS date.",
                   ("lafontaine-1943",),("lafontaine-1944","lafontaine-shd"),start="1943-06"),
        ])
    dossier(12, "high_confidence", "completed", ["Clinton A. Lageson"],
        "The obituary names the distinctive Clinton A. Lageson and explicitly states that he was appointed to OSS; the North Dakota service register agrees on full name, birth date and place and on the PFC grade printed in the index. Seven of eight digits agree across the register and index, but one differs. The index literally reads A9?; neither the protected field nor the initial is silently corrected.",
        "Compare original enlistment and OSS appointment records to resolve the digit discrepancy, get the effective reporting date and determine whether the CCC was the final civilian work.",
        ("army","lageson-nd"), [
            result("ccc","Civilian Conservation Corps","Bridge-building enrollee","government_assignment","high",C,
                   "After finishing high school and before wartime Army service; years not given","documented_prewar",
                   "The obituary places Lageson in the Civilian Conservation Corps building bridges in Minnesota and South Dakota before joining the Army.",
                   "This is documented work-relief program participation. The original CCC camp records and dates, and whether another job intervened before service, remain unknown.",
                   ("lageson-obit",),("lageson-nd",)),
            result("army-org","AUS","Army serviceman","military_assignment","high",A,
                   "November 24, 1942 entry; the obituary places Army training before OSS appointment","documented_prewar",
                   "North Dakota's service register records Army entry at Fort Snelling on November 24, 1942; the obituary places Army training before the OSS appointment.",
                   "Sequence is documented, but first unit and effective transfer date are not. The Army affiliation is not marked immediate.",
                   ("lageson-nd","lageson-obit"),start="1942-11-24",location=("Fort Snelling","Minnesota","United States")),
        ])
    dossier(21, "probable", I, None,
        "The university degree list expands Alan Fulmer Laidlaw, and its forestry publication ties the same class and initialized name to the Soil Conservation Service. The cemetery transcription supports WWII Army service and later rank; the shorter protected index field had no match and no document links the forester directly to OSS.",
        "Confirm full name, Army commission and earlier job from the signed Box 428 records. Do not assign another WWII officer named Laidlaw to this filing.",
        ("army","laidlaw-va"), [
            result("scs","Soil Conservation Service","Project biologist (candidate)","employment","medium",B,
                   "Reported in the 1939 alumni publication","documented_prewar",
                   "The university forestry publication identifies Laidlaw as a Soil Conservation Service project biologist at Coon Valley, Wisconsin.",
                   "The publication's directory gives Alan F. and the same organization. The earlier job is established for the candidate, not the OSS identity or a last civilian date.",
                   ("laidlaw-1939",),("laidlaw-1932","laidlaw-va"),field="named",location=("Coon Valley","Wisconsin","United States")),
            result("minnesota","University of Minnesota","Forestry student (candidate)","student","medium",A,
                   "Forestry degree listed in 1932","documented_prewar",
                   "The Board of Regents proceedings list Alan Fulmer Laidlaw in the forestry degree program in 1932.",
                   "The degree list is evidence of education, not of paid employment, and does not confirm the OSS filing's identity.",
                   ("laidlaw-1932",),("laidlaw-1939",),end="1932",location=("Minneapolis","Minnesota","United States")),
        ])
    bundle = assemble(db, started, completed, docs, orgs, cases, prefix=P, page=263,
                      reviewer="Before OSS: dated work, military and educational evidence and targeted archival referrals")
    urls = {d["key"][len(P):]: d["stable_url"] for d in docs}
    for attempt in bundle["research_attempts"]:
        r = int(attempt["key"].rsplit("-", 1)[1])
        if r in HELD:
            _, query, why, _, _ = HELD[r]
            attempt.update(query_text=f"Printed p. 263/{r}: {query}; official OSS index, Army comparisons, exact names and variants, work or archival sources.",
                           query_variant_type="archival_research_and_disambiguation", rejection_reasons=why)
        refs = [urls[k] for k in cases[r][9] if k!="army"]
        if refs:
            attempt["research_notes"] += " Reviewed context: " + "; ".join(refs) + "."
    return bundle


if __name__=="__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for option in ("database", "comparison", "name-census"):
        parser.add_argument("--"+option, type=Path, required=True)
    parser.add_argument("--started", required=True)
    parser.add_argument("--completed", required=True)
    args = parser.parse_args()
    with closing(sqlite3.connect(args.database.resolve().as_uri()+"?mode=ro&immutable=1", uri=True)) as db:
        bundle = build(db, json.loads(args.comparison.read_text()), json.loads(args.name_census.read_text()), args.started, args.completed)
    EvidenceBundle.model_validate(bundle)
    OUT.write_text(json.dumps(bundle, ensure_ascii=False, indent=2)+"\n", encoding="utf-8")
