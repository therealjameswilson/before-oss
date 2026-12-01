"""Finish the individual review of the remaining page 261 index rows."""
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

P = "b1171-p261-close-"
OUT = ROOT / "research/evidence-page261-closeout_batch-1171_2026-11-30.json"
I, R, F = "needs_identity_review", "requires_archival_review", "conflicting_sources"
CASES = {
    2: ("Howard W Kunkle", 424, (2, 4), "ambiguous", I,
        "Howard W. Kunkle, Kunkel, Wesley, WWII service and period work",
        "The shorter protected field yielded no bounded Army match. Two of four literal Army names agree on W.; the Kunkel spelling on a veterans memorial and a separate Kunkle clipping index are not enough to choose one.",
        "Verify the signed name, full W. and branch before testing wartime locality and earlier employer.", ("kunkle",)),
    3: ("James D Kuntuzos", 424, (0, 0), "high_confidence", R,
        "James D. Kuntuzos, Kountouzos, Minnesota infantry and civilian history",
        "The published cemetery register agrees on James D. Kuntuzos and the exact printed numeric field, confirmed in a comparison that did not retain any returned protected value. The regimental casualty register also records the initialized name and infantry grade. The November 1944 observation does not establish when the unit assignment began or its relationship to OSS.",
        "Obtain the signed career history and initial OSS orders. Do not adopt the later namesake's commercial sales post or project the dated casualty entry backward.", ("kuntuzos","kuntuzos-unit")),
    5: ("Dorothy A Kunzig", 424, (0, 0), "probable", R,
        "Dorothy A. Kunzig, Dorothy Kunzig, National Archives voucher and period employer checks",
        "A declassified 1947 voucher gives the exact initialized name and a clerk role, but it postdates OSS. The undated educational administrative listing and several Kunzig names do not establish a pre-OSS job.",
        "Review the original personnel folder and dated civilian application; seek contemporary payroll or assignment evidence before the first OSS appointment.", ("kunzig",)),
    6: ("Michael L Kupiszewski", 424, (1, 1), "ambiguous", I,
        "Michael L. Kupiszewski, Michael Kupiszewski, Michael Kupiszewsky and Army records",
        "One literal Army result agrees on L., without a protected field in the OSS original. Published family indexes are not an independent service or workplace match.",
        "Recover full given names, branch and earlier locality, then compare an independent employment or military record.", ()),
    7: ("Ruth B Kupiszewski", 424, (0, 0), "unresolved", R,
        "Ruth B. Kupiszewski, Ruth Kupiszewski, Kupiszewsky, institutional and city directories",
        "No literal Army entry was found. A postwar community directory with separate Ruth and Kupiszewski entries does not identify an earlier employer or wartime assignment for Ruth B.",
        "Check the full B., any earlier surname and the first wartime appointment before using local directories.", ()),
    10: ("Jean W Kurek", 424, (0, 0), "unresolved", R,
        "Jean W. Kurek, Jean Kurek, contemporary employment and government service",
        "A Maryland death index gives the initialized name but no wartime role. Similar renderings in county or veterans indexes lack corroborating middle or wartime evidence.",
        "Identify the wartime locality and full name from appointment records; verify the candidate and earlier occupation in the appropriate period directory.", ("kurek",)),
    15: ("John D Kurtz", 424, (6, 62), "ambiguous", I,
         "John D. Kurtz, John Kurtz, middle and spelling variants, military and period archives",
         "Six of 62 literal Army entries agree on D., without another identifier in this filing. The same initialized name appears in unrelated modern records and in records with incompatible chronology; none can be assigned here.",
         "Obtain full middle name, locality and original personnel category. Require corroborating war service before attaching civilian work.", ()),
    18: ("Herman L Kurz", 424, (1, 2), "ambiguous", I,
         "Herman L. Kurz, Herman Kurz, Kurtz and German-form variants, wartime work or assignment",
         "Two literal Army names include one matching L., but the unnumbered filing supplies no second comparison field. Other European or differently initialized names do not identify this person.",
         "Compare the signed middle name, birthplace or locality and initials in the original earlier work and assignment records.", ()),
    19: ("Willa M Kurz", 424, (0, 0), "unresolved", R,
         "Willa M. Kurz, Willa Kurz, Kurtz and other surname searches, civil service and wartime directories",
         "No literal Army match. A modern death index reproduces this initialized name but does not establish a wartime workplace or an OSS link. No contemporary employer was corroborated.",
         "Find the signed full name, any earlier or alternate surname, wartime locality and dated employer.", ()),
    20: ("Anthony Kurzinski", 424, (0, 0), "ambiguous", I,
         "Anthony Kurziński as indexed, Kurzinski and Kurzynski, service and workplace variants",
         "No literal Army name. A WWI veterans-register entry and a later similarly named man cannot be connected to this WWII index row by name alone.",
         "Compare signed surname diacritics, middle name, locality and military or civilian assignment before selecting a candidate.", ()),
    21: ("Frank Kusak", 424, (0, 0), "unresolved", R,
         "Frank Kusak, Francis Kusak, Kuśak and Kuszak, Army/Navy and wartime employer searches",
         "Neither the bounded exact Army field nor the literal name matched. Navy historical entries with different initials do not establish this Frank's earlier role or employer.",
         "Identify what the protected field represents, then check the original military or civilian appointment and work history.", ()),
    22: ("Monica H Kusch", 424, (0, 0), "probable", I,
         "Monica H. Kusch, Monica Henrietta Kusch, university records and pre-1946 work",
         "An Illinois register gives the expanded name, but the documented Illinois appointment is dated September 1946. The 1955 Wyoming minutes are later. Neither establishes pre-OSS teaching or independently links the instructor to the original filing.",
         "Recover the first OSS personnel record; look for dated professional appointments or degree records before September 1946.", ("kusch-register","kusch-illinois","kusch-wyoming")),
    24: ("Mary Kuschke", 424, (0, 1), "ambiguous", I,
         "Mary Kuschke, Mary C. Kuschke and Mary-Carson forms; compare both same-box originals",
         "The uninitialized filing does not have the grade, identifier or initial needed to independently connect it to Mary-Carson Kuschke. A literal Army candidate and the adjacent initialized filing are leads, not reasons to transfer the mission role.",
         "Review both Box 424 folders and signed paperwork before merging or reusing the initialized row's evidence.", ("kuschke-wac","kuschke-school")),
    26: ("Edward J Kush", 424, (0, 2), "unresolved", R,
         "Edward J. Kush, Edward Kush, Kusch, wartime Army and Navy service and civilian work",
         "No exact Army field agrees and both literal names have different middle information. The same-initial Korean War obituary lacks a WWII or OSS connection.",
         "Verify the protected field's type, full middle name, service era and occupational chronology from original records.", ()),
    30: ("Estelle S Kussner", 425, (0, 0), "unresolved", R,
         "Estelle S. Kussner, Estelle Kussner, Kusner and Küssner, directories and wartime offices",
         "No literal Army entry; nearby names in the community records do not give the same first and middle names or a wartime workplace.",
         "Identify full names and travel or wartime locality in the dossier, then obtain a dated work or transfer record.", ()),
    32: ("Joanna P Kutas", 425, (1, 1), "ambiguous", I,
         "Joanna P. Kutas, Joanna Kutas, Johanna and Polish surname forms, Army and civilian searches",
         "One literal Army result agrees on P., but the printed field was not one of the compared eligible ordinary numeric forms. The foreign genealogical discovery results do not establish her identity or work.",
         "Check the original protected field, woman's signed name and service papers to independently compare the candidate.", ()),
    33: ("Armet Kutchi", 425, (0, 0), "unresolved", R,
         "Armet Kutchi, possible Ahmet Kuçi/Kutci renderings, Albanian institutions and wartime archives",
         "No literal Army result. An Ahmet Kuçi entry in a national bibliography is a similar historical rendering; no direct source connects it to Armet or supplies an earlier institutional role for this filing.",
         "Establish the signed language and name, country or locality, and first OSS role before assigning any transliteration or occupation.", ("kutchi",)),
    34: ("Braho Kute", 425, (0, 0), "ambiguous", I,
         "Braho Kute and Kute Braho, Kutë, Albanian archival and military name-order searches",
         "The two original rows on pages 49 and 261 reverse name order and share a protected field, but point to Boxes 76 and 425. Neither that field nor the literal name returned an Army entry. A nearby Albanian place name does not establish nationality or role.",
         "Compare both signed dossiers to confirm ordering and locality; retain both original rows and do not assume that either supplies an employer.", ("braho-index",)),
    36: ("Gust N Kuvaras", 425, (0, 0), "unresolved", R,
         "Gust N. Kuvaras, Gus Kuvaras, Gust Gustav and Greek variants, earlier employment",
         "No exact Army field or literal Army name agrees. Similar first names or Greek surname renderings without contemporary corroboration do not establish a military branch or job.",
         "Determine given names, branch and earlier residence from the signed papers; check the relevant period directory or service file.", ()),
    40: ("Walter M Kuznecoff", 425, (1, 1), "conflicting", F,
         "Walter M. Kuznecoff, Walter Michael Kuznecoff, Russian transliteration variants and competing p. 485 filing",
         "The original protected field also belongs to differently named James Volosen on page 485. One literal Army record agrees on M. without a comparable field. A later obituary reports a Casey Jones aviation education without a date; neither it nor a cemetery entry resolves the collision or proves timing before OSS.",
         "Review both archival files and signed Army history; obtain original aviation school dates. Do not transfer education or rank across the collision.", ("kuznecoff-vet",)),
    42: ("Bheula M Kvavli", 425, (0, 0), "unresolved", R,
         "Bheula M. Kvavli as printed, Beulah Kvavli, Kvaavli and Scandinavian name variants",
         "No literal Army entry or independent occupational source matches this original spelling. Beulah is a search variant, not a published correction.",
         "Verify signed original name and wartime locality; check dated education or employer records only after finding a secure identity.", ()),
    43: ("Peter Kwan", 425, (0, 0), "ambiguous", I,
         "Peter Kwan, Peter C. K. Kwan, Chinese name-order variants and theater work",
         "No literal Army result. An educational memorial for Peter C. K. Kwan names institutions, but no source independently connects that man to the uninitialized OSS filing. No transliteration, country or consultancy is presumed.",
         "Identify original-character name if recorded, earlier location, rank or workplace and first appointment to compare the candidates.", ()),
    46: ("Adolph L Kwilosz", 425, (0, 0), "unresolved", R,
         "Adolph L. Kwilosz, Adolf Kwilosz, Kwiłosz, Army and Navy roster checks",
         "No bounded Army field or literal match. A Navy muster discovery-index result has not been confirmed against a primary document; related surnames and differently initialized veterans do not establish his branch or prior job.",
         "Check signed enlistment and exact field, then inspect the underlying wartime Navy roster or civilian employment papers as warranted.", ()),
}


def build(db, comparison, census, started, completed):
    if datetime.fromisoformat(completed) < datetime.fromisoformat(started):
        raise ValueError("Review end must follow its beginning.")
    pin = ARMY_BULK_SHA256, ARMY_BULK_RECORDS
    if (comparison["payload_sha256"], comparison["source_records_scanned"]) != pin or (
        census["payload_sha256"], census["army_records_audited"], census["source_page"]
    ) != (*pin, 261):
        raise ValueError("Use the pinned page 261 comparisons.")
    compared = {r["row"]: r for r in comparison["rows"] if r["page"] == 261}
    for r in (2, 3, 21, 26, 34, 36, 40, 46):
        kind = "seven_digit_zero_padded_lead" if r in (2, 3, 40) else "exact_eight_digit"
        observed = compared[r]
        if (observed["comparison_basis"], observed["shared_identifier"], observed["matches"]) != (
            kind, r in (34,40), []
        ):
            raise ValueError(f"Recheck the held comparison at 261/{r}.")
    pair = db.execute("""
        SELECT s.source_row_number,p.person_id,p.possible_duplicate_group,s.serial_number_normalized IS NOT NULL
        FROM source_records s JOIN person_source_links l USING(source_record_id)
        JOIN person_entities p USING(person_id) WHERE s.source_page=261 AND s.source_row_number IN(23,24)
        ORDER BY 1
    """).fetchall()
    if len(pair) != 2 or pair[0][1] == pair[1][1] or not pair[0][2] or pair[0][2] != pair[1][2] or (
        [(r,present) for r,_,_,present in pair] != [(23,1),(24,0)]
    ):
        raise ValueError("Recheck the separate Mary Kuschke filings.")
    outstanding = db.execute("""
        SELECT s.source_row_number,p.research_attempt_number,a.source_adapter,a.outcome,a.sources_reviewed
        FROM source_records s JOIN person_source_links l USING(source_record_id)
        JOIN person_entities p USING(person_id)
        JOIN research_attempts a ON a.person_id=p.person_id AND a.attempt_number=1
        WHERE s.source_page=261 AND p.research_status='in_progress'
    """).fetchall()
    if {r[0] for r in outstanding} != {*CASES,23,39} or any(
        (n,adapter,reviewed) != (1,"loc",0) or outcome not in {"no_result","candidate_found"}
        for _,n,adapter,outcome,reviewed in outstanding
    ):
        raise ValueError("Recheck the unclosed row set and discovery-only history.")
    assembled = {}
    for r,(name,box,expected,identity,status,query,reason,follow,refs) in CASES.items():
        counts = census["counts_by_printed_row"][str(r)]
        if (counts.get("middle_agrees",0),sum(counts.values())) != expected:
            raise ValueError(f"Recheck the literal Army-name census at 261/{r}.")
        assembled[r] = (name,box,"in_progress",1,identity,status,None,reason,f"Box {box}: {follow}",("army",*refs),[])
    idx, army, *_ = official()
    journal = "https://opc.org/cfh/guardian/"
    docs = [
        dict(idx,key=P+"index",stable_url=idx["stable_url"]+"#page=261",
             archival_identifier="RG 226, Entry A1-224, Boxes 424–425",locator="Printed p. 261; p. 261/25 is filed in Box 422; protected fields withheld"),
        dict(idx,key=P+"braho-index",stable_url=idx["stable_url"]+"#page=49",
             archival_identifier="RG 226, Entry A1-224, Box 76",locator="Printed p. 49, row 21; possible reversed-name filing"),
        dict(army,key=P+"army",locator="Pinned literal-name census and bounded protected-field comparison for page 261"),
        source(P+"kunkle","https://nwlehighvetsmemorial.org/veterans-names-submitted/",
               "Veterans Names Submitted",None,"Northwestern Lehigh Veterans Memorial",None,"Kunkel and Kunkle entries; spelling variant, distinct from signed Army records",C),
        source(P+"kuntuzos","https://www.interment.net/data/bel/henri-chapelle-american-cemetery/records-k-l.htm",
               "Henri-Chapelle American Cemetery register transcription",None,"Interment.net; military cemetery register transcription",None,
               "James D. Kuntuzos entry; numeric field checked in memory; no protected field retained or repeated",C),
        source(P+"kuntuzos-unit","https://18infantry.org/Worl_War_II_-_KIA.php","World War II: killed-in-action list",
               None,"18th Infantry Regiment Association",None,"Kuntuzos entry; supports initialized name and wartime infantry grade, not prior dates",B),
        dict(source(P+"kunzig","https://www.archives.gov/files/research/jfk/releases/104-10165-10139.pdf#page=191",
                    "Voucher for payment, Dorothy A. Kunzig",None,"National Archives, JFK Records Collection",
                    "1947","PDF image 191, clerk role documented after OSS",A),archival_identifier="104-10165-10139"),
        source(P+"kurek","https://msa.maryland.gov/megafile/msa/stagsere/se100/se151/000000/000014/pdf/mdsa_se151_14.pdf#page=368",
               "Maryland death index, 1986",None,"Maryland State Archives","1986","Image 368, Jean W Kurek; no wartime information",A),
        source(P+"kusch-register","https://libsysdigi.library.uiuc.edu/OCA/Books2010-02/annualregister/annualregister194647univ/annualregister194647univ.pdf#page=62",
               "University of Illinois Annual Register, 1946–47","University of Illinois","University of Illinois","1946",
               "PDF image 62; expanded name in postwar staff entry",A),
        source(P+"kusch-illinois","https://uihistories.library.illinois.edu/REPOSITORYCACHE/19/4Iw62UYJhP7QY9jofvU5waf39v6dHw1APLMns0j80K5c1Zn8BBjz4Fj3RP3vEJ38ym4m6s0cvMZus71ta6P2umy81SGRMTTX28OPwA12FM58_6312.pdf#page=139",
               "University of Illinois appointments, 1946","University of Illinois Board of Trustees","University of Illinois Archives","1946",
               "PDF image 139; Kusch’s appointment, September 1946",A),
        source(P+"kusch-wyoming","https://www.uwyo.edu/trustees/_files/docs/bot-archive-minutes/1955/1955_Oct%2013-14_BOT%20Minutes.pdf#page=4",
               "University of Wyoming Board of Trustees minutes","University of Wyoming Board of Trustees","University of Wyoming",
               "1955-10","PDF image 4, Kusch’s appointment; not a prewar record",A),
        source(P+"kuschke-school","https://www.wyomingseminary.org/uploaded/journal/journal_fall13.pdf#page=58",
               "Mary Carson Kuschke obituary",None,"Wyoming Seminary Journal","2013",
               "Fall 2013, PDF image 58, institutional obituary links the full name to Army and OSS service",B),
        source(P+"kuschke-wac",journal+"Volume_13/1944-04-10.pdf#page=14",
               "With the armed forces",None,"The Presbyterian Guardian","1944-04-10",
               "Printed p. 114; WAC grade and wartime posting, not a starting date for OSS",C),
        source(P+"kuschke-plan",journal+"Volume_8/1940-07-25.pdf#page=15",
               "Farewell Dinner Held at Quarryville for Corays",None,"The Presbyterian Guardian","1940-07-25",
               "Printed p. 31; announcement of Kuschke as a missionary helper in Harbin; image verified",C),
        source(P+"kuschke-departure",journal+"Volume_8/1940-09-25.pdf#page=16",
               "Mission Situation in Japan Still Unsettled",None,"The Presbyterian Guardian","1940-09-25",
               "Printed p. 96, report of sailing on August 31 with the Manchurian mission group; image verified",C),
        source(P+"kutchi","https://www.bksh.al/uploads/_/originals/3cb6acb8-2405-4919-88df-d53cd44554c4.pdf#page=7",
               "Bibliografia 1928 (II): author index",None,"National Library of Albania",None,
               "PDF image 7, Ahmet S. Kuçi is an unlinked spelling lead, not a correction",B),
        source(P+"kuznecoff-vet","https://www.interment.net/united-states/virginia/arlington-county/arlington-national-cemetery/records.php?page=2137",
               "Arlington National Cemetery register transcription",None,"Interment.net",None,
               "Walter Michael Kuznecoff register entry; not an Army field or dated academic record",C),
        source(P+"kuzmuk-uav","https://www.uavets.org/wp-content/uploads/UAV-Tribune-2021-June.pdf#page=15",
               "Walter Kuzmuk: Ukrainian American Special Ops Soldier and CIA Officer","Len Kondratiuk","Ukrainian American Veterans Tribune","2021-06",
               "Printed p. 15; Ohio University, Army entry, infantry training, transfer to OSS; reported regiment not accepted without reconciliation",C),
        source(P+"kuzmuk-ohio","https://cdn.zephyrcms.com/d31cb538-9b75-4cc1-affe-cad127e79e68/-/inline/yes/theta-chi-fall-07-final.pdf#page=34",
               "The Rattle of Theta Chi, Chapter Eternal",None,"Theta Chi Fraternity","2007",
               "PDF image 34; Ohio University Alpha Tau entry, Walter P. Kuzmuk, 1942 designation",B),
        source(P+"kuzmuk-cia","https://www.cia.gov/resources/csi/static/e25dc160cfaf4180e358b0bdd1c1d8f4/LairMemoir-May2022-Web.pdf#page=48",
               "From ‘Forlorn Decrepitude’ to ‘Fraternity’","James William Lair","CIA Center for the Study of Intelligence","2022",
               "PDF image 48, firsthand retrospective OSS service context; not documentation of pre-OSS regiment",C),
        source(P+"kuzmuk-regiment","https://www.abmc.gov/news-events/news/why-would-anyone-jump-out-perfectly-good-airplane-part-3-517th-parachute/",
               "The 517th Parachute Regimental Combat Team",None,"American Battle Monuments Commission",None,
               "Regimental movement in 1944 does not confirm the particular individual’s reported June assignment",B),
    ]
    orgs = [dict(supplied_organization(db,"army-org","28a26f92-78af-5a1a-9c09-a843eb5975b4","United States Army"),key=P+"army-org"),
            dict(key=P+"opc",canonical_name="Orthodox Presbyterian Church, Committee on Foreign Missions",
                 historical_name="Committee on Foreign Missions of The Orthodox Presbyterian Church",organization_type="denominational mission board",
                 sector="labor_nonprofit_and_religion",country="United States",
                 normalization_notes="Sponsoring committee; Harbin is the documented destination of the individual mission posting, not a headquarters or payroll location."),
            dict(key=P+"ohio",canonical_name="Ohio University",historical_name="Ohio University",organization_type="university",
                 sector="academia_and_research",city="Athens",state_or_region="Ohio",country="United States",
                 normalization_notes="Ohio University in Athens, not Ohio State University or Ohio Wesleyan University.")]
    assembled.update({
        23: ("Mary C Kuschke",424,"in_progress",1,"high_confidence","completed",["Mary Carson Kuschke","Mary-Carson Kuschke"],
             "An institutional obituary gives the expanded name and WWII Army OSS service. The 1944 church journal independently reports the hyphenated name in WAC. Two issues of the same church journal identify the earlier mission and document departure. These records support the initialized row only; the neighboring uninitialized row is not merged.",
             "Box 424: compare both signed dossiers, first WAC and OSS orders and any 1940 mission contract or support records. Verify whether she arrived and how long she stayed before claiming a dated work interval.",
             ("kuschke-wac","kuschke-school"),[
                 result("opc","Committee on Foreign Missions of The Orthodox Presbyterian Church","Missionary helper",
                        "professional_affiliation","high",C,"Role announced July 1940; departure reported August 31; arrival and duration not established",
                        "documented_prewar",
                        "Church notices named Mary Carson Kuschke as a missionary helper for a Harbin posting and reported that she sailed with the mission party on August 31, 1940.",
                        "The announcement and subsequent report establish the mission connection and departure. Harbin was the intended site. They do not establish arrival date, full year of service, compensation, or the last role before OSS.",
                        ("kuschke-plan","kuschke-departure"),("kuschke-school","kuschke-wac"),
                        start="1940-08-31",location=("Harbin",None,"Manchukuo (Japanese-occupied China)")),
             ]),
        39: ("Walter P Kuzmuk",425,"in_progress",1,"high_confidence","completed",None,
             "The Ukrainian American Veterans biography identifies the lieutenant and explicitly places an Army infantry career before transfer to OSS. The agency memoir independently identifies Walter Kuzmuk in wartime OSS, and the fraternity record corroborates the full initialized name linked to Ohio University.",
             "Box 425: verify the September 1943 accession and the precise regiment and transfer date against the signed orders. The regiment and divisional attribution in the retrospective account are not established by the independent 517th history.",
             ("kuzmuk-ohio","kuzmuk-regiment"),[
                 result("army-org","US Army","Army infantry officer","military_assignment","high",C,
                        "Entered September 1943 according to the veterans biography; precise OSS order date unverified","explicit_immediate",
                        "The veterans biography places Kuzmuk in the Army as an infantry officer before his transfer to OSS. A separate first-person account confirms wartime OSS duty.",
                        "The Army predecessor is established at branch level; the cited accounts do not reconcile his individual regiment or station with the published regimental chronology. An OSS transfer need not have ended military service.",
                        ("kuzmuk-uav",),("kuzmuk-cia","kuzmuk-regiment"),start="1943-09",immediate=True),
                 result("ohio","Ohio University","University student","student","high",B,
                        "Early 1940s; a fraternity record has a 1942 designation, while the veterans biography reports graduation in 1943","documented_prewar",
                        "The veterans biography reports Kuzmuk attended Ohio University, and the Theta Chi chapter listing corroborates his initialized name and the institution.",
                        "The dates refer to different records and need not describe the same event. Attendance is supported; no exact graduation date or employment at the university is inferred.",
                        ("kuzmuk-ohio","kuzmuk-uav"),location=("Athens","Ohio","United States")),
             ]),
    })
    bundle = assemble(db,started,completed,docs,orgs,assembled,prefix=P,page=261,
                      reviewer="Before OSS: individual period-source reviews, audited closeout and archival questions")
    refs = {d["key"][len(P):]:d["stable_url"] for d in docs}
    for attempt in bundle["research_attempts"]:
        r = int(attempt["key"].rsplit("-",1)[1])
        context = assembled[r][9]
        if r in CASES:
            query, reason = CASES[r][5:7]
            attempt.update(query_text=f"Printed p. 261/{r}: {query}; exact and meaningful variants, work and institutional leads, index and Army comparison.",
                           query_variant_type="archival_research_and_disambiguation", rejection_reasons=reason)
        urls = [refs[k] for k in context if k!="army"]
        if urls:
            attempt["research_notes"] += " Reviewed context: " + "; ".join(urls) + "."
    return bundle


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for option in ("database","comparison","name-census"):
        parser.add_argument("--"+option,type=Path,required=True)
    parser.add_argument("--started",required=True)
    parser.add_argument("--completed",required=True)
    args = parser.parse_args()
    with closing(sqlite3.connect(args.database.resolve().as_uri()+"?mode=ro&immutable=1",uri=True)) as db:
        bundle = build(db,json.loads(args.comparison.read_text()),json.loads(args.name_census.read_text()),
                       args.started,args.completed)
    EvidenceBundle.model_validate(bundle)
    OUT.write_text(json.dumps(bundle,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
