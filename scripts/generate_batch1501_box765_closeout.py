"""Recheck all Box 765 filings; keep earlier work distinct from OSS transitions."""
import argparse
from collections import Counter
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
from scripts.generate_batch1138_page228_army import C
from scripts.generate_batch1163_page253_documentary import result
from scripts.generate_batch1166_page256_documentary import assemble
from scripts.generate_batch1276_box527_recheck import ARCHIVE, existing_org
from scripts.generate_batch1388_box652_closeout import EARLY, ENTRY, OPEN
from scripts.generate_batch1433_box697_closeout import H, ID, OCC, U, load_old
from scripts.generate_batch1464_box728_closeout import prior_item

BOX, DATE, P = 765, "2026-12-07", "b1501-box765-"
OUT = ROOT / f"research/evidence-box765-closeout_batch-1501_{DATE}.json"
OLD = "evidence-page460-jefferson-m-tancil-to-mary-b-tarbet-review_batch-940_2026-10-28.json"
AMB, CON, CF, PROB, DOC, DONE = ("ambiguous", "conflicting", "conflicting_sources",
                                "probable", "documented_prewar_employer_found", "completed")

TANI = ("The 2002 roster places Saburo Tani among teachers at the wartime University of Colorado Navy school. "
        "The Army history describes the institutional employer. The list's 1942–46 range does not give his "
        "personal start and end dates. A same-name civilian appears in a separate Army school registry; "
        "neither school independently links to his indexed OSS file.")
TANIMOTO = ("The April 1945 OSS order identifies Noboru Mori Tanimoto, but the adjacent Noboru Tamimoto "
            "filing in Box 764 remains a distinct candidate. No prior career or merger is warranted.")
TANISAKI = ("The two contemporary issues identify Fujiwo Tanisaki in Japanese Section staff roles. The 1945 "
            "OSS order expands the given name to Fujiwo Bob. The dated mastheads do not establish pay, "
            "continuous tenure, or what immediately preceded the OSS appointment.")
TANZ = ("The ALBA account distinguishes law school, legal work with the International Labor Defense, "
        "two periods of service in Spain, later pro bono legal work, Army entry and OSS recruitment. "
        "Neither it nor the 1938 newspaper report identifies an employing law firm or establishes self-employment.")
TAPE = ("The protected-field Army card disagrees on name. A literal Army name lead does not resolve the "
        "disagreement. The veterans' account names Ruby Kim Tape and reports Selective Service Board work "
        "before Army service; it does not bridge that conflict or identify an employer with confidence.")
TAQUEY = ("The contemporary French Army account and U.S. Army journal independently support different "
          "military roles. The obituary dates the prior French financial attaché assignment to 1937–40. "
          "The U.S. Army journal documents the role by 1943 but not when it ended or when OSS service began.")
TARASOV = ("The 1941 committee guide names Helen Tarasov of the Commerce Department's Industrial Economics "
           "Division as coauthor of Who Pays the Taxes? The 1940 federal catalog and the October 1941 Survey "
           "cite the same work, not additional appointments or an end date. The indexed identity is probable, "
           "with no independent OSS appointment linkage.")
TARBERT = ("The obituary reports University of Maryland graduation in 1943 and later names wartime Army/OSS "
           "service. Graduation is not employment or proof of the date of immediate transfer.")
JOE = ("The exact nonshared Army field and name agree. Army accession was December 12, 1942; "
       "the card's category is farm hands, general farms, with no named workplace.")
CARMINE = ("The exact nonshared Army field and name agree. The historical date format gives September 7, 1944, "
           "not July 9, 1944. Code 992 identifies student status, not a school or paid employer.")
MARIO = ("The exact nonshared Army field and name agree. The historical date format gives May 12, 1943, "
         "not December 5, 1943. No reliable civilian occupation, employer or school follows from code 993.")

# Printed page and row, indexed name, prior and reviewed states, findings and archival next action.
ROWS = {
 (460,19):("Hajime W Tanaka",U,ARCHIVE,U,ID,"The exact comparison and literal screen found no Army card; this does not rule out service or identify employment.","Verify the signed name and type of protected field."),
 (460,20):("Linda Y Tanaka",U,ARCHIVE,U,ARCHIVE,"No independently linked previous work in the checked references. Do not copy the career of another Tanaka.","Find the signed name, appointment and work statement."),
 (460,21):("Paul H Tanaka",U,ARCHIVE,U,ID,"One literal Army lead lacks independent linkage and does not establish earlier occupation.","Verify full name and two independent identifiers."),
 (460,22):("Sugumu Tanaka",U,ARCHIVE,U,ARCHIVE,"Keep the printed Sugumu; no alternate spelling has an independent bridge.","Check original signed spelling and prior work."),
 (460,23):("Yasuo Tanaka",U,ARCHIVE,U,ID,"One literal Army lead does not connect to this unnumbered filing.","Check original protected evidence and dated employment."),
 (460,24):("Jefferson M Tancil",U,ARCHIVE,U,ARCHIVE,"Neither literal Army review nor accessible checked sources establish earlier work or an appointing institution.","Request the signed personal history and first appointment."),
 (460,25):("Ernest O Tancous",U,ARCHIVE,U,ID,"One literal Army lead; neither it nor the index establishes the person's first posting or civilian job.","Verify the middle name and signed entry or work history."),
 (460,26):("Jeanne C Taneyhill",U,ARCHIVE,U,ARCHIVE,"No corroborated former employer for the indexed initialized name.","Find the signed appointment name and work history."),
 (460,27):("Louis L Tang",U,ARCHIVE,U,ARCHIVE,"No independently resolved prior work. Do not infer nationality, role or identity from the surname.","Check full names in the original file and individually dated prior work."),
 (460,28):("T Y Tang",U,ARCHIVE,U,ARCHIVE,"Initials only; orthographic variants do not supply a corroborated name or workplace.","Verify original name, dated work history and variant spellings."),
 (460,29):("Wen Shun Tang",U,ARCHIVE,U,ARCHIVE,"No documentary bridge from this filing to an earlier job or military posting.","Locate signed original names in evidence, then check dated work."),
 (460,30):("Corrine M Tanguay",U,ARCHIVE,U,ARCHIVE,"No supported earlier role; retain Corrine rather than silently substituting a more common spelling.","Seek signed original and prior work record."),
 (460,31):("Saburo Tani",PROB,DOC,PROB,DOC,TANI,"Find separately dated appointments at each school and a direct OSS linkage."),
 (460,32):("Noboru M Tanimoto",AMB,CF,AMB,CF,TANIMOTO,"Compare signed files from both boxes with the 1945 order; do not merge."),
 (460,33):("Bob F Tanisaki",H,DONE,H,DONE,TANISAKI,"Check appointment and pay records and any intervening work."),
 (460,34):("Jane M Tanner",U,ARCHIVE,U,ID,"One literal Army lead does not identify the unnumbered filing.","Require independent evidence linking the full name and service."),
 (460,35):("Joe W Tanner",H,OCC,H,OCC,JOE,"Identify the actual farm or other employer and any intervening work."),
 (460,36):("Walter J Tanner",U,ARCHIVE,U,ID,"Two literal Army leads with no independent link to the filing.","Compare signed name and independent dated details before assigning either career."),
 (460,37):("Alfred L Tanz",H,DONE,H,DONE,TANZ,"Verify employer or practice arrangements and obtain original Army-to-OSS transfer."),
 (460,38):("Ruby K Tape",CON,CF,CON,CF,TAPE,"Distinguish the signed original OSS file, wartime record and Selective Service Board appointment."),
 (460,39):("Charles H Taquey",H,DOC,H,DOC,TAQUEY,"Verify the individually dated U.S. Army posting and actual OSS transfer."),
 (460,40):("Antielle Taralle",U,ARCHIVE,U,ARCHIVE,"No corroborated career or signed spelling; nearby Tarallo filings are not evidence of a variant.","Inspect the original signed name and prior-work records."),
 (460,41):("Carmine Tarallo",H,OCC,H,OCC,CARMINE,"Identify the school and civilian work, if any, without using another Tarallo's record."),
 (460,42):("Frank J Tarallo",U,ARCHIVE,U,ID,"One Army name lead does not identify the unnumbered filing or link it to Carmine.","Check full name and independent service history."),
 (460,43):("Mario Tarantino",H,DONE,H,DONE,MARIO,"Verify signed civilian work history and any separate posting or transfer."),
 (460,44):("Helen Tarasov",PROB,DOC,PROB,DOC,TARASOV,"Find original Commerce appointment and termination and named OSS appointment."),
 (460,45):("William L Tarbert",H,DONE,H,DONE,TARBERT,"Seek separately dated Army entry and any former paid work."),
 (460,46):("Mary B Tarbet",U,ARCHIVE,U,ARCHIVE,"No corroborated earlier work. Similar adjacent Tarbert spelling does not identify the person.","Verify the printed Tarbet against signed documents."),
 (461,1):("Ray L Tarbox",U,ARCHIVE,U,ID,"The seven-digit padded comparison misses; it is not a definitive unit, branch or employment test.","Verify the type and original form of the protected field."),
 (461,2):("Laurier R Tardiff",U,ARCHIVE,U,ID,"One literal Army lead does not identify the unnumbered filing.","Check the signed middle name and separate dates before attributing any work."),
}
PIN = {
    (460,35):("name_agrees","1942-12-12","316",ENTRY),
    (460,38):("name_conflict","1946-01-10","268",ENTRY),
    (460,41):("name_agrees","1944-09-07","992",ENTRY),
    (460,43):("name_agrees","1943-05-12","993",ENTRY),
}
HITS = {(460,r):n for r,n in {21:1,23:1,25:1,34:1,35:3,36:2,37:1,38:1,39:1,41:1,42:1,43:1,45:2}.items()}
HITS[(461,2)] = 1


def verify(db, archive):
    rows = db.execute("""
        SELECT s.source_page,s.source_row_number,s.display_name,coalesce(s.rank_raw,''),coalesce(s.notes_raw,''),
               s.archive_location,p.identity_status,s.source_record_id,p.person_id,s.last_name,s.first_name,
               s.middle_name_or_initial,s.suffix,coalesce(s.serial_number_normalized,'')
        FROM source_records s JOIN person_source_links USING(source_record_id)
        JOIN person_entities p USING(person_id) WHERE s.box_number=? ORDER BY 1,2
    """, (BOX,)).fetchall()
    if len({x[8] for x in rows}) != 30 or [x[:7] for x in rows] != [
        (*pos, v[0], "", "", "230/86/41/07", v[1]) for pos,v in ROWS.items()
    ]:
        raise ValueError("Box 765 index rows or prior identity state changed.")
    pos = {x[7:9]:x[:2] for x in rows}
    plans, scoped = {}, {}
    for page in (460,461):
        prepared, info = plan(db, page, page, True)
        scoped.update({pos[k]:v for k,v in info.items() if k in pos})
        for k, vals in prepared.items():
            for v in vals:
                if (v.source_record_id,v.person_id) in pos:
                    plans.setdefault(k, []).append(v)
    padded = {(460,39), (461,1)}
    if set(scoped) != set(PIN) | padded | {(460,19)} or any(
        v["shared_identifier"] or v["comparison_basis"] != (
            "seven_digit_zero_padded_lead" if k in padded else "exact_eight_digit") for k,v in scoped.items()
    ):
        raise ValueError("Box 765 protected-field comparison plan changed.")
    cards = _verified_scan(archive, plans, ARMY_BULK_SHA256)[0]
    if Counter((pos[c.source_record_id,c.person_id],c.alignment,historical_entry_date(c.entry_date_code),
                c.occupation_code,c.card_layout) for c in cards) != Counter((r,*v) for r,v in PIN.items()):
        raise ValueError("Box 765 pinned Army comparisons changed.")
    literal = {}
    for off in range(0,len(rows),24):
        literal.update(scan_name_leads_bounded(archive,{
            x[:2]:NameProbe(tuple(_tokens(" ".join(filter(None,x[9:13])))),x[13],True) for x in rows[off:off+24]
        }))
    if any(v.saturated for v in literal.values()) or {r:len(v.leads) for r,v in literal.items() if v.leads} != HITS:
        raise ValueError("Box 765 literal comparison counts changed.")


def build(db, archive, started, completed):
    if datetime.fromisoformat(completed) < datetime.fromisoformat(started):
        raise ValueError("Review completion precedes start.")
    old = [load_old(OLD)]
    idx, army, tech, codes = official()
    docs = [
        dict(idx,key=P+"index",stable_url=idx["stable_url"]+"#page=460",
             archival_identifier="RG 226, Entry A1-224, Box 765",locator="Printed p. 460 rows 19–46; checked visually."),
        dict(idx,key=P+"index-461",stable_url=idx["stable_url"]+"#page=461",
             archival_identifier="RG 226, Entry A1-224, Box 765",locator="Printed p. 461 rows 1–2; checked visually."),
        dict(idx,key=P+"adjacent",stable_url=idx["stable_url"]+"#page=460",
             archival_identifier="RG 226, Entry A1-224, Box 764",locator="Printed p. 460 row 14; neighboring Noboru Tamimoto filing."),
        dict(army,key=P+"army",locator="Unrestricted Army merged file; Box 765 number-free identity comparison findings."),
        dict(tech,key=P+"tech",locator="PDF images 44–46; historical date and occupation fields; proper month and day decoding."),
        dict(codes,key=P+"codes",locator="Code list: 316 farm hands, general farms; 992 students. No occupation assigned from 993."),
    ]
    prior = {
        "order":"oss-travel-orders-existing-b940", "tani":"pacific-citizen-saburo-tani-b940",
        "mis":"java-mis-registry-saburo-tani-b940", "linguists":"army-nisei-linguists-b940",
        "mf43":"manzanar-free-press-1943-tanisaki-b940", "mf44":"manzanar-free-press-1944-tanisaki-b940",
        "alba":"alba-alfred-tanz-b940", "star":"loc-evening-star-alfred-tanz-b940",
        "ruby":"cathay-ruby-tape-b940", "post":"washington-post-charles-taquey-b940",
        "french":"field-artillery-charles-taquey-b940", "us":"field-artillery-charles-taquey-us-army-b940",
        "committee":"govinfo-helen-tarasov-b940", "tarbert":"legacy-william-tarbert-b940",
    }
    anchors = {"order":11,"tani":5,"alba":20,"ruby":11,"committee":19}
    for k, original in prior.items():
        d = dict(prior_item(old,"sources",original),key=P+k)
        if k in anchors:
            d["stable_url"] += f"#page={anchors[k]}"
        if k == "ruby":
            d["locator"] = "PDF images 10–11; veteran account of earlier Selective Service Board work and Army service."
        docs.append(d)
    docs.extend([
        source(P+"catalog","https://bl-libg-doghill.ads.iu.edu/gpd-web/popnames/popnames.pdf#page=199",
               "Popular Names of U.S. Government Reports",None,"Indiana University Libraries (digital copy)",
               None,"Entry 1144; Government Printing Office 1940 and Monthly Catalog p. 1544; same monograph.",B),
        source(P+"survey","https://apps.bea.gov/scb/issues/1941/scb-1941-october.pdf#page=8",
               "Survey of Current Business, October 1941","U.S. Department of Commerce","Bureau of Economic Analysis",
               "1941-10","PDF image 8, note 1; cites the same TNEC monograph, not a later appointment.",A),
    ])
    orgs = [prior_item(old,"organizations",k) for k in (
        "us-army-existing-b940","university-colorado-existing-b940","university-maryland-existing-b940",
        "commerce-existing-b940","french-army-existing-b940","manzanar-free-press-b940",
        "lincoln-battalion-b940","french-foreign-service-b940")]
    orgs.append(dict(orgs[0],key=P+"army-org"))
    for k,name,kind,sector,note in (
        ("ccny","City College of New York","college","academia_and_research","ALBA says City College; do not infer a degree."),
        ("nyls","New York Law School","law school","academia_and_research","ALBA reports graduation, without a date."),
        ("ild","International Labor Defense","legal-defense organization","labor_nonprofit_and_religion","Membership and legal assistance; no paid employer established."),
    ):
        found = db.execute("SELECT organization_id FROM organizations WHERE canonical_name=? ORDER BY organization_id LIMIT 1",(name,)).fetchone()
        orgs.append(existing_org(db,P+k,found[0]) if found else dict(key=P+k,canonical_name=name,
            historical_name=name,organization_type=kind,sector=sector,country="United States",normalization_notes=note))

    refs = {
        31:("tani","mis","linguists"),32:("order","adjacent"),33:("order","mf43","mf44"),
        35:("tech","codes"),37:("alba","star"),38:("ruby","tech"),39:("post","french","us"),
        41:("tech","codes"),43:("tech","codes"),44:("committee","catalog","survey"),45:("tarbert",),
    }
    by_page = {460:{},461:{}}
    for (pg,r),(name,_,before,identity,status,note,follow) in ROWS.items():
        roles = []
        if (pg,r) in PIN and r != 38:
            day = PIN[(pg,r)][1]
            roles.append(result("army-org","U.S. Army","Army accession; first posting unknown","military_assignment","medium",A,
                "Army accession only; posting and OSS transfer dates unknown",OPEN,
                f"The exact Army record dates accession to {day}.",note,("army","tech"),start=day))
        if r == 31:
            roles.append(result(None,None,"Civilian faculty in the Military Intelligence Service Language School registry",
                "employment","low",B,"Registry lists civilian faculty, no tenure date",OPEN,
                "A separate Army school registry lists Saburo Tani as civilian faculty.",
                "The name alone does not bridge both faculty rosters to this OSS filing.",("mis",),("tani",)))
        if r == 37:
            for key,name_as_found,role,kind,grade,statement in (
                ("ccny","City College","College student","student","high","ALBA reports that Alfred Tanz attended City College."),
                ("nyls","New York Law School","Law student and graduate","student","high","ALBA reports that Alfred Tanz graduated from New York Law School."),
                ("ild","International Labor Defense","Member and attorney","professional_affiliation","medium",
                 "ALBA describes Tanz as a member who helped with a legal defense."),
            ):
                roles.append(result(key,name_as_found,role,kind,grade,B,"Earlier role; precise dates not established",EARLY,
                    statement,"Education and membership are not evidence of employment or compensation.",("alba",)))
        if r == 38:
            roles.append(result(None,"Selective Service Board","Board work reported by veterans' account",
                "professional_affiliation","low",C,"Before wartime Army service in retrospective account; no precise dates",OPEN,
                "The veterans' account reports Selective Service Board work before Ruby Kim Tape entered the Army.",
                "There is no independently verified pay status, board appointment, or bridge to the disputed military record.",
                ("ruby",),("army",)))
        by_page[pg][r] = (name,BOX,before,1,identity,status,None,note,"Box 765: "+follow,
                         ("army",*refs.get(r,()),*(("index-461",) if pg==461 else ())),roles)
    b = assemble(db,started,completed,docs,orgs,by_page[460],prefix=P,page=460,access_date=DATE,
                 reviewer="Before OSS: Box 765 Army dates, institutional appointments and unresolved chronology")
    second = assemble(db,started,completed,docs,orgs,by_page[461],prefix=P,page=461,access_date=DATE,reviewer=b["reviewer"])
    for field in ("affiliations","claims","person_updates","research_attempts"):
        b[field].extend(second[field])
    for field in ("affiliations","claims"):
        for row in b[field]:
            if row["claim_confidence"] == "low":
                row["publication_status"] = "withheld_low_confidence"

    def amend(table,key,**values):
        b[table].append(dict(prior_item(old,table,key),**values))

    def recite(key,note,timing,*support,context=(),**values):
        amend("claims",key,evidence_excerpt=None,evidence_paraphrase=note,match_notes=note,
              identity_match_assessment=note,temporal_assessment=timing,
              sources=[dict(source_key=P+k) for k in support]+[
                  dict(source_key=P+k,support_type="context_only") for k in context],**values)

    for who,key,note,kind,description in (
        ("joe-w-tanner","joe-w-tanner-b940",JOE,"unknown","General farm hand"),
        ("carmine-tarallo","carmine-tarallo-b940",CARMINE,"student","Student"),
    ):
        amend("affiliations",f"{who}-occupation-b940",relationship_type=kind,role_title=description,
              start_date=None,end_date=None,pre_oss_temporal_basis=OPEN,date_precision="Category at Army entry; no work or study dates.",research_notes=note)
        recite("occupation-"+key,note,"Accounted for at Army entry, not a work interval or immediate OSS transfer.","army","codes",
               context=("tech",),claim_text=note)
        recite("identity-"+key,note,"Entry date decoded from historical Army fields.","index","army",context=("tech",))
    recite("identity-mario-tarantino-army-b940",MARIO,"Army accession May 12, 1943; no occupation or posting dated by the card.",
           "index","army",context=("tech","codes"))
    amend("affiliations","saburo-tani-university-colorado-b940",start_date=None,end_date=None,
          date_precision="Roster covers 1942–46; individual teaching tenure and relation to OSS unknown.",research_notes=TANI)
    recite("employment-saburo-tani-colorado-b940",TANI,"The school-era date range is not a personal work interval.","tani","linguists",
           claim_text="The University of Colorado wartime Navy school roster lists Saburo Tani as a teacher; individual dates and OSS linkage remain uncertain.")
    recite("conflict-noboru-tanimoto-tamimoto-b940",TANIMOTO,"A wartime order identifies a full name without resolving the two separate filings.",
           "index","adjacent","order")
    amend("affiliations","bob-tanisaki-manzanar-free-press-b940",start_date=None,end_date=None,pre_oss_temporal_basis=EARLY,
          role_title="Japanese Section staff member; later listed as chairman",
          date_precision="Observed December 22, 1943 and June 17, 1944; tenure bounds unknown.",research_notes=TANISAKI)
    recite("pre-oss-bob-tanisaki-manzanar-b940",TANISAKI,
           "Two dated staff listings precede the 1945 OSS order; precise start and end unknown.","mf43","mf44",context=("order",))
    amend("affiliations","alfred-tanz-us-army-b940",end_date=None,
          date_precision="Army entry in 1942; OSS recruitment follows without an exact date.",research_notes=TANZ)
    recite("immediate-alfred-tanz-army-b940",TANZ,"Enlistment precedes OSS recruitment; effective transfer date unknown.","alba")
    amend("affiliations","alfred-tanz-law-practice-b940",start_date=None,end_date=None,relationship_type="unknown",
          last_civilian_pre_service=False,role_title="Attorney; earlier legal and pro bono work",
          pre_oss_temporal_basis=EARLY,date_precision="Legal work before Spain, and pro bono work after his 1938 return; exact bounds unknown.",research_notes=TANZ)
    recite("last-civilian-alfred-tanz-law-b940",TANZ,"Earlier legal work is documented; not an established final paid job.",
           "alba","star",claim_type="occupation",claim_text="Alfred L. Tanz was an attorney; no employer or self-employment is established.")
    recite("conflict-ruby-tape-joseph-army-b940",TAPE,"No date or job from the discrepant Army card is attributed to Ruby Tape.",
           "index","army","ruby",context=("tech",))
    amend("affiliations","charles-taquey-us-army-b940",end_date=None,
          date_precision="Army entry reported in 1942; field artillery role observed by April 1943; OSS transfer unknown.",research_notes=TAQUEY)
    recite("immediate-charles-taquey-us-army-b940",TAQUEY,"Probable service sequence, not a dated Army-to-OSS transfer.","us","post")
    amend("affiliations","charles-taquey-french-army-b940",start_date=None,end_date=None,
          date_precision="Role documented in June 1940, not the bounds of his posting.",research_notes=TAQUEY)
    amend("affiliations","charles-taquey-french-foreign-service-b940",pre_oss_temporal_basis=EARLY,
          date_precision="Obituary dates financial attaché assignment to 1937–40, before French military service.",research_notes=TAQUEY)
    recite("last-civilian-charles-taquey-french-service-b940",TAQUEY,
           "Reported final civilian appointment before French Army service, not before immediate OSS entry.","post",context=("french","us"))
    amend("affiliations","helen-tarasov-commerce-b940",start_date=None,end_date=None,occupation=None,
          role_title="Industrial Economics Division; monograph coauthor",
          date_precision="Coauthorship documented in work cataloged in 1940; described by 1941 committee guide.",research_notes=TARASOV)
    recite("prewar-helen-tarasov-commerce-b940",TARASOV,"The committee identifies the division; publication dates do not date tenure or OSS.",
           "committee",context=("catalog","survey"),
           claim_text="The congressional guide names Helen Tarasov of the U.S. Department of Commerce as coauthor of Who Pays the Taxes?")
    amend("affiliations","william-tarbert-maryland-student-b940",pre_oss_temporal_basis=EARLY,
          date_precision="Obituary reports graduation in 1943; Army entry date and earlier employment not stated.",research_notes=TARBERT)
    recite("pre-oss-william-tarbert-maryland-b940",TARBERT,"Earlier education; no evidence it was the immediate predecessor to service.","tarbert",
           claim_text="William L. Tarbert is reported to have graduated from the University of Maryland in 1943 before later wartime Army and OSS service.")

    for ((pg,r),row),u,a in zip(ROWS.items(),b["person_updates"],b["research_attempts"],strict=True):
        name,_,_,_,status,note,_ = row
        priority, = db.execute("SELECT archival_review_priority FROM person_entities WHERE person_id=?",(u["person_id"],)).fetchone()
        u["archival_review_priority"] = "high" if pg == 460 and r in {31,32,38,39,44} else priority
        a.update(query_text=f'"{name}": Box 765 p. {pg}/{r}; original index, bounded Army comparisons and cited sources.',
                 query_variant_type="box765_documentary_review",rejection_reasons=note,candidate_sources_rejected=int(status in {ID,CF}))
    EvidenceBundle.model_validate(b)
    verify(db, archive)
    return b


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--database",type=Path,required=True)
    parser.add_argument("--army-archive",type=Path,required=True)
    parser.add_argument("--started",required=True)
    parser.add_argument("--completed",required=True)
    parser.add_argument("--output",type=Path,default=OUT)
    args = parser.parse_args()
    with closing(sqlite3.connect(args.database.resolve().as_uri()+"?mode=ro&immutable=1",uri=True)) as db:
        data = build(db,args.army_archive,args.started,args.completed)
    args.output.write_text(json.dumps(data,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
