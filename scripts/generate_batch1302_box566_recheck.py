"""Review the eleven outstanding single-log dispositions in Box 566."""

import argparse
from contextlib import closing
from datetime import datetime
import json
from pathlib import Path
import sqlite3
from zipfile import ZipFile

from oss_research.evidence import EvidenceBundle
from oss_research.sources.army_bulk import (
    ARMY_BULK_MEMBER, ARMY_BULK_RECORDS, ARMY_BULK_SHA256, PRINTED_BASIS,
    _eligible_rows, _verified_scan, historical_entry_date,
)
from scripts.audit_protocol_dispositions import audit_dispositions
from scripts.compare_reviewed_army_fields import compare
from scripts.count_army_name_candidates import count_candidate_prefixes
from scripts.generate_batch1061_bundle import sources as official
from scripts.generate_batch1064_opening_bundle import A, ROOT, source
from scripts.generate_batch1163_page253_documentary import result
from scripts.generate_batch1166_page256_documentary import assemble
from scripts.generate_batch1270_access_resolutions import TIMELINE, index_doc
from scripts.generate_batch1276_box527_recheck import ARCHIVE, B, C, HQ, IDENTITY, OCCUPATION, OLD, Case, existing_org

DATE = "2026-12-03"
OUT = ROOT / f"research/evidence-box566-recheck_batch-1302_{DATE}.json"
PAGE, BOX, P, LOCATION = 346, 566, "b1302-p346-", "230/86/37/06"
OAKE, OAKLEY = 12, 18
MUSIC = "https://www.worldradiohistory.com/Archive-All-Music/"
YALE = "https://ead-pdfs.library.yale.edu/10707.pdf"
PBS = "https://www.pbs.org/wnet/americanmasters/archive/interview/helen-oakley-dance/"
DESS = "https://ellingtongalaxy.org/wp-content/uploads/2016/04/dess_2001-3_bulletin.pdf#page=8"
GLASER_MAY = MUSIC+"International-Musician/30s/International-Musician-1938-05.pdf#page=4"
GLASER_OCT = MUSIC+"Billboard/30s/1938/BB-1938-10-15.pdf#page=5"
MASTER = "https://dokumen.pub/aampr-pioneers-architects-of-american-roots-music-on-record-2017023304-9780826521750-9780826521774.html"
DOWNBEAT = MUSIC+"DownBeat/30s/Down-Beat-1937-06-4-5.pdf#page=11"
WAC_HISTORY = "https://history.army.mil/portals/143/Images/Publications/catalog/70-57.pdf#page=96"
OAKES_BROWN_1940 = "https://www.sar.org/wp-content/uploads/2019/12/XXXIV-NO-3_JANUARY-1940.pdf#page=17"
OAKES_BROWN_1942 = "https://rijha.org/wp-content/uploads/voiceandherald/volumes-1942/1942-01-02.pdf#page=5"
OAKE_POLAND = "https://sbc.org.pl/Content/419599/PDF/ii3294-1930_1931-00-0001.pdf#page=6"

CASES = {
    OAKE: Case("Roger B Oake", (0,0,0), "probable", IDENTITY,
        "The 1940 bulletin names Roger B. Oake on the Brown faculty and a January 1942 Providence newspaper also names Roger Oake of Brown. A Polish school report names Roger B. Oake in 1930–31. The distinctive name is a lead, but those records do not independently connect the unranked OSS filing with the academic. No workplace is assigned to the filing.",
        "Request the full signed name, affiliation when appointed, and OSS appointment dates. Compare with the Brown faculty Oake before accepting any employer.",
        ("brown-1940","brown-1942","poland")),
    13: Case("Frank E Oakes", (0,0,8), "unresolved", ARCHIVE,
        "The protected field yields no exact Army hit. The eight literal Army name records have different middle initials. None securely identifies the indexed T-5.",
        "Verify signed full name and protected field, first Army and OSS postings and civilian employer."),
    15: Case("Ruth P Oakes", (0,0,0), "unresolved", ARCHIVE,
        "The printed Caf-3 grade gives no workplace. Checked school and newspaper name leads omit P and do not supply an OSS connection.",
        "Request full signed civilian application and preceding employer."),
    17: Case("Emma B Oakley", (0,0,0), "unresolved", ARCHIVE,
        "The Caf-3 file is distinct from the adjacent Helen Oakley filing. Neither name resemblance nor an unrelated Oakley in press results identifies an employer.",
        "Confirm signed middle name, civilian appointment and prior job."),
    OAKLEY: Case("Helen M Oakley", (0,0,0), "high_confidence", "documented_prewar_employer_found",
        "The published jazz account gives the full maiden name Helen Margaret Oakley. Yale's finding aid identifies the same jazz producer and her wartime OSS work and describes her OSS-era letters and photograph. The Army auxiliary tradition fits the indexed T-3 grade, but the eligible literal protected-field comparison returned no hit. A later same-name obituary is not the jazz producer.",
        "Check the Box 566 jacket and Yale MSS 62 Box 22 for a signed assignment, enlistment/auxiliary date and last civilian work. Do not infer the exact date of entry or a sole final civilian employer.",
        ("yale-bio","yale-file","pbs","dess","wac-history")),
    19: Case("Robert L Oakley", (3,1,26), "ambiguous", IDENTITY,
        "Three literal L-compatible Army records, one without an initial and 26 with different initials do not distinguish the unranked filing. A later same-name diplomatic or business lead is not an earlier employer.",
        "Obtain full middle name and two independent matching facts beyond the name; check signed appointment."),
    22: Case("William R Oates", (1,2,23), "ambiguous", IDENTITY,
        "The index gives Lt. A seven-digit padded search did not match the protected field. A literal R-compatible Army record does not corroborate rank or this appointment. Searches did not establish military branch, commission or preceding posting.",
        "Request commission, precise branch and first OSS orders; keep separate from William J Oates."),
    26: Case("Julian F Oberg", (0,0,0), "unresolved", ARCHIVE,
        "An exact name in later directory material does not link to the unranked wartime filing or document a pre-OSS workplace. No Army literal name-band record checked corroborates the filing.",
        "Check signed full name, status at accession and employment; do not project a later directory entry backward."),
}
# Name, literal name band, date, category code, manual image, category and Army card layout.
CARDS = {
    20: ("Hugh F Oates",(2,0,1),"020942","097",171,"Manager or official, not elsewhere classified","enlistment"),
    21: ("William J Oates",(4,2,20),"010944","736",174,"Chauffeur or bus, taxi, truck or tractor driver","enlistment"),
    27: ("Roger W Oberg",(1,0,0),"060842","175",171,"Salesperson","enlisted_reserve_corps"),
}
RANKS = {12:None,13:"T-5",15:"Caf-3",17:"Caf-3",18:"T-3",19:None,20:"T-4",21:"Pvt",22:"Lt",26:None,27:None}


def validate_baseline(db, archive):
    selected = {r["source_row_number"] for r in audit_dispositions(db,limit=500,single_attempt=True)["people"]
                if (r["source_page"],r["box_number"]) == (PAGE,BOX)}
    if selected != CASES.keys()|CARDS.keys():
        raise ValueError("Recheck selection of single-log filings.")
    fields = {r["row"]:r for r in compare(db,archive,PAGE,PAGE,True,True)["rows"] if r["row"] in selected}
    if fields.keys() != CARDS.keys()|{13,22}:
        raise ValueError("Recheck eligible protected fields.")
    for r,f in fields.items():
        hits = [(m["name_alignment"],m["army_entry_date_code"],m["civilian_occupation_code"],
                 m["private_card_context"]["layout"]) for m in f["matches"]]
        expected = [("name_agrees",*CARDS[r][2:4],CARDS[r][-1])] if r in CARDS else []
        basis = "seven_digit_zero_padded_lead" if r == 22 else "exact_eight_digit"
        if f["shared_identifier"] or f["comparison_basis"] != basis or hits != expected:
            raise ValueError(f"Recheck Army field comparison for row {r}.")
    factory = db.row_factory
    try:
        db.row_factory = sqlite3.Row
        prefixed,_ = _eligible_rows(db,source_page=PAGE,row_start=OAKLEY,row_end=OAKLEY,include_waac_prefix=True)
    finally:
        db.row_factory = factory
    refs = [r for group in prefixed.values() for r in group]
    if len(refs) != 1 or refs[0].comparison_basis != PRINTED_BASIS or refs[0].shared_identifier:
        raise ValueError("Recheck eligible literal auxiliary prefix and width.")
    if _verified_scan(archive,prefixed,ARMY_BULK_SHA256)[0]:
        raise ValueError("Recheck the expected lack of a prefixed-field hit.")
    names = []
    for r,l,f,m,rank,location in db.execute("""SELECT source_row_number,last_name,first_name,middle_name_or_initial,
           rank_raw,archive_location FROM source_records WHERE source_page=? AND box_number=?""",(PAGE,BOX)):
        if r in selected:
            if (rank,location) != (RANKS[r],LOCATION):
                raise ValueError(f"Recheck printed rank or location at {r}.")
            names.append((r,l,f,m))
    with ZipFile(archive) as z,z.open(ARMY_BULK_MEMBER) as stream:
        bands,n,digest = count_candidate_prefixes(names,stream)
    if (n,digest) != (ARMY_BULK_RECORDS,ARMY_BULK_SHA256) or bands.keys() != selected-{OAKLEY}:
        raise ValueError("Recheck pinned corpus and cohort name-band coverage.")
    for r,b in bands.items():
        actual = b["middle_agrees"]+b["middle_not_required"],b["middle_absent"],b["middle_differs"]
        if actual != (CARDS[r][1] if r in CARDS else CASES[r].counts):
            raise ValueError(f"Recheck literal name band at {r}.")


def build(db,archive,started,completed):
    if datetime.fromisoformat(completed) < datetime.fromisoformat(started):
        raise ValueError("End precedes start.")
    db.execute("PRAGMA temp_store=MEMORY")
    validate_baseline(db,archive)
    idx,army,tech,codes = official()
    docs = [
        dict(index_doc(idx,P,PAGE,12,BOX),locator=f"Printed p. {PAGE}, selected Box {BOX} rows, {LOCATION}"),
        dict(army,key=P+"army",locator="Pinned Army extract; exact and prefixed field checks, civilian categories and literal name-band counts"),
        dict(tech,key=P+"tech",locator="Images 44–46; Army enlistment and Enlisted Reserve Corps card layouts"),
        source(P+"timeline",TIMELINE,"Office of Strategic Services: Timeline",None,"National Archives",None,
               "Formal OSS creation in June 1942; date needed separately for each appointment",A),
        source(P+"hq",HQ,"OSS HQ & HQ DET: Personnel Lists and Card Files","Office of Strategic Services","National Archives",
               None,"Box 100 locator only, not inspection of an individual jacket",A),
    ]
    for img in sorted({r[4] for r in CARDS.values()}):
        docs.append(dict(codes,key=P+f"code-{img}",stable_url=codes["stable_url"]+f"#page={img}",
                         locator=f"PDF image {img}; historical civilian category visually checked"))
    for k,url,title,creator,repo,date,loc,quality in (
        ("yale-bio",YALE+"#page=4","Papers of Stanley Dance and Helen Oakley Dance: Biographical / Historical",None,
         "Irving S. Gilmore Music Library, Yale University",None,
         "MSS 62, p. 4; reporting, Chicago Rhythm Club, production for Mills, Ellington work and wartime OSS service",B),
        ("yale-file",YALE+"#page=17","Papers of Stanley Dance and Helen Oakley Dance: Helen Oakley Dance files",None,
         "Irving S. Gilmore Music Library, Yale University",None,"MSS 62 Box 22; recording lists and OSS-era letters and photograph",A),
        ("pbs",PBS,"Helen Oakley Dance interview, American Masters Digital Archive","Helen Oakley Dance, interviewee",
         "PBS / American Masters","1993-03-10","Transcript passage on turning down Goodman and accepting a recording job in the Mills office",A),
        ("dess",DESS,"Helen Oakley Dance","Duke Ellington Society of Sweden","DESS Bulletin","2001",
         "Image 8; full maiden name, press work, freelance credits, entry into Army auxiliary service and reported Daytona Beach training",C),
        ("glaser-may",GLASER_MAY,"International Musician: orchestra and band news",None,"American Federation of Musicians",
         "1938-05","PDF image 4; Glaser's office adds Oakley to lead promotional work",C),
        ("glaser-oct",GLASER_OCT,"The Billboard: publicity and show business",None,"The Billboard",
         "1938-10-15","Printed and PDF p. 5; identifies Oakley as former publicist for Moe Gale and Joe Glaser",C),
        ("master",MASTER,"A&R Pioneers: Architects of American Roots Music on Record","Brian Ward and Patrick Huber",
         "Vanderbilt University Press","2018","Master Records Inc. section; named 1936 hire, sessions and label distinctions",C),
        ("downbeat",DOWNBEAT,"Down Beat, June 1937: Hot Club account",None,"Down Beat",
         "1937-06","Printed p. 11; period account of Oakley's organization duties and Mills and Master Records context",C),
        ("wac-history",WAC_HISTORY,"Biennial Reports of the Chief of Staff of the United States Army",
         "George C. Marshall","U.S. Army Center of Military History",None,"PDF image 96; WAAC training centers, including Daytona Beach",A),
        ("brown-1940",OAKES_BROWN_1940,"Quarterly Bulletin, National Society Sons of the American Revolution",None,
         "National Society Sons of the American Revolution","1940-01","PDF image 17; Roger B. Oake named as Brown faculty",C),
        ("brown-1942",OAKES_BROWN_1942,"The Jewish Herald, Providence, January 2, 1942",None,"Rhode Island Jewish Historical Association",
         "1942-01-02","PDF image 5; Roger Oake of Brown University, without an OSS connection",C),
        ("poland",OAKE_POLAND,"Sprawozdanie Dyrekcji Czteroklasowej Koedukacyjnej Szkoły Handlowej w Rybniku, 1930/31",
         "Czteroklasowa Szkoła Handlowa w Rybniku","Silesian Digital Library",
         "1931","PDF image 6; Roger B. Oake listed as teaching English in the 1930–31 year, OSS identity not corroborated",C),
    ):
        docs.append(source(P+k,url,title,creator,repo,date,loc,quality))
    orgs = [
        existing_org(db,P+"wac","6de4acc9-1159-53e0-b9aa-887ba656b902"),
        dict(key=P+"master-org",canonical_name="Master Records, Inc.",historical_name="Master Records Inc.",
             organization_type="recording company",sector="arts_and_culture",city="New York",state_or_region="New York",country="United States",
             normalization_notes="Historical company, not the Master and Variety labels separately, and not a later record company."),
        dict(key=P+"glaser-org",canonical_name="Joe Glaser’s booking office",historical_name="Joe Glaser’s office",
             organization_type="booking agency",sector="arts_and_culture",city="New York",state_or_region="New York",country="United States",
             normalization_notes="The contemporary report describes Glaser's office and does not state its legal corporate name; do not substitute a later brand."),
        dict(key=P+"downbeat-org",canonical_name="Down Beat",historical_name="Down Beat",aliases=["DownBeat","Downbeat"],
             organization_type="music publication",sector="journalism_and_media",city="Chicago",state_or_region="Illinois",country="United States",
             normalization_notes="Historical publication title; not proof of who issued a contributor's paycheck."),
        dict(key=P+"club",canonical_name="Chicago Rhythm Club",historical_name="Chicago Rhythm Club",
             organization_type="music association",sector="arts_and_culture",city="Chicago",state_or_region="Illinois",country="United States",
             normalization_notes="Chicago organization; not merged into the wider Hot Club movement."),
    ]
    cases = {r:(c.name,BOX,OLD,2,c.identity,c.status,None,c.assessment,f"Box {BOX}: {c.follow}",("army","hq",*c.refs),[])
             for r,c in CASES.items()}
    c = list(cases[OAKLEY])
    c[6] = ["Helen Margaret Oakley", "Helen Oakley Dance"]
    c[-1] = [
        result("master-org","Master Records Inc.","Recording producer and session supervisor","employment","high",C,
               "Hired in 1936; recording work documented in 1937","documented_prewar",
               "Oakley recalled taking the Mills office recording job. Ward and Huber identify the venture as Master Records Inc. and describe her documented 1937 sessions.",
               "The company is distinguished from its Master and Variety labels. Later reissues do not date her employment; the end date and last employer are not established.",
               ("pbs","master"),("yale-bio","downbeat"),start="1936",field="named",location=("New York","New York","United States")),
        result("glaser-org","Joe Glaser’s office","Publicist and promotional lead","employment","high",C,
               "Named as newly added in May 1938; called former publicist in October 1938","documented_prewar",
               "International Musician reports that Glaser added Oakley to head promotional work. An October Billboard note describes her as former publicist for Moe Gale and Joe Glaser.",
               "Contemporary records establish work in 1938. Later accounts place a Glaser role after Chick Webb's 1939 death; a return or a retrospective dating error has not been resolved.",
               ("glaser-may","glaser-oct"),("dess",),start="1938",field="named",location=("New York","New York","United States")),
        result("downbeat-org","Down Beat","Contributing jazz journalist","professional_affiliation","high",B,
               "From the mid-1930s, reported through 1941","documented_prewar",
               "Yale identifies Down Beat coverage in Chicago. The jazz society account dates her regular contributions from 1934 to 1941.",
               "A contributor affiliation, not a proven staff job or employment contract.",("yale-bio","dess"),
               start="1934",end="1941",location=("Chicago","Illinois","United States")),
        result("club","Chicago Rhythm Club","Founder and concert organizer","professional_affiliation","high",B,
               "Chicago years in the mid-1930s","documented_prewar",
               "The Yale finding aid identifies Oakley as founder of the Chicago Rhythm Club and describes the concerts it hosted.",
               "This organization is separate from her reporting and record label employment. No salary or contract is stated.",
               ("yale-bio",),("pbs",),location=("Chicago","Illinois","United States")),
        result(None,"Duke Ellington","Worked with Duke Ellington; arrangement not stated","professional_affiliation","medium",B,
               "From 1939 according to the Yale biographical note","documented_prewar",
               "Yale reports that Oakley began working for Duke Ellington in 1939.",
               "The finding aid does not specify a legal employer, role title, salary or end date. Do not equate the artist with a corporate payroll or the last civilian employer.",
               ("yale-bio",),("master",),start="1939"),
        result(None,None,"Freelance public relations organizer and record producer","self_employment","medium",C,
               "Freelance work reported through 1942","documented_prewar",
               "The jazz society retrospective reports freelance publicity and production work through 1942.",
               "The account provides neither a single firm nor the precise dates of her individual engagements. No final civilian employer is asserted.",
               ("dess",),("yale-bio",),end="1942"),
        result("wac","Women’s Army Corps","Army auxiliary training at Daytona Beach (reported)","military_assignment","medium",C,
               "After August 1942; exact intake and OSS assignment dates unverified","probable_immediate",
               "The jazz society account reports Army auxiliary volunteering and basic training at Daytona Beach before her OSS assignment.",
               "The retrospective uses the later WAC name. The official 1941–43 report calls the corps WAAC. No signed intake or transfer order establishes her date, exact legal component or any intervening posting.",
               ("dess",),("yale-file","wac-history"),immediate=True,location=("Daytona Beach","Florida","United States")),
    ]
    cases[OAKLEY] = tuple(c)
    for r,(name,_,date_code,code,image,label,layout) in CARDS.items():
        date = historical_entry_date(date_code)
        card = "Army Enlisted Reserve Corps" if layout == "enlisted_reserve_corps" else "Army enlistment"
        variant = ["William J Oates Jr."] if r == 21 else None
        bridge = f"The exact nonshared protected field and name match the {date} {card} record."
        if r == 21:
            bridge += " The prior review identifies Jr. in the Army record; do not conflate with the adjacent lieutenant."
        follow = f"Box {BOX}: request the first OSS orders and signed civilian job history; the card names no employer."
        timing = "The card does not establish the dates of the civilian activity relative to the individual's first OSS appointment."
        if r == 27:
            timing += " Reserve entry is not evidence of the date of active-duty induction."
        roles = [result(None,None,f"{label} (Army civilian category)","unknown","medium",A,
                        f"Recorded {date}","temporal_relation_uncertain",f"The matched card records civilian category {code}: {label.lower()}.",
                        timing,("army",f"code-{image}"),("tech","timeline"))]
        cases[r] = (name,BOX,OLD,2,"high_confidence",OCCUPATION,variant,bridge,follow,("army","hq","tech"),roles)
    out = assemble(db,started,completed,docs,orgs,cases,page=PAGE,prefix=P,reviewer="Before OSS: Box 566 documentary review")
    out["bundle_version"] = "b1302-box566-v1"
    for doc in out["sources"]:
        doc["access_date"] = DATE
    for a in out["research_attempts"]:
        r = int(a["key"].rsplit("-",1)[-1])
        counts = CARDS[r][1] if r in CARDS else CASES[r].counts
        reject = ("No employer or appointment date is inferred from the occupation code." if r in CARDS else cases[r][7])
        notes = ("Printed first-name field includes M; excluded from the literal one-token name-band pass. The as-printed eligible protected field was checked independently."
                 if r == OAKLEY else f"Literal Army name band: {counts[0]} compatible or initial not required, {counts[1]} missing initial, {counts[2]} differing initial. Records, not people.")
        a.update(query_text=f"{cases[r][0]}: index filing and Army context, exact and variant OSS searches, dated civilian work, press and institutional sources.",
                 query_variant_type="single_log_disposition_manual_revisit",rejection_reasons=reject,
                 research_notes=notes)
    for u in out["person_updates"]:
        old, = db.execute("SELECT archival_review_priority FROM person_entities WHERE person_id=?",(u["person_id"],)).fetchone()
        if old in {"high","critical"}:
            u["archival_review_priority"] = old
    return out


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--database",type=Path,required=True)
    cli.add_argument("--army-zip",type=Path,required=True)
    cli.add_argument("--started",required=True)
    cli.add_argument("--completed",required=True)
    args = cli.parse_args()
    with closing(sqlite3.connect(args.database.resolve().as_uri()+"?mode=ro&immutable=1",uri=True)) as db:
        bundle = build(db,args.army_zip,args.started,args.completed)
    EvidenceBundle.model_validate(bundle)
    OUT.write_text(json.dumps(bundle,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
