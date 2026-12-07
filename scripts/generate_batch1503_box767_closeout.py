"""Adjudicate Box 767 documentary claims and bounded Army comparisons."""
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

BOX, DATE, P = 767, "2026-12-07", "b1503-box767-"
OUT = ROOT / f"research/evidence-box767-closeout_batch-1503_{DATE}.json"
OLD = (
    "evidence-page461-bernard-tatz-to-jeanne-h-taylor-review_batch-942_2026-10-28.json",
    "evidence-page462-john-f-taylor-to-francis-m-tchitcherine-review_batch-943_2026-10-28.json",
    "evidence-page462-ivan-m-tchok-to-harry-m-templeton-review_batch-944_2026-10-28.json",
    "evidence_official-pathways_batch-008_2026-07-29.json",
)
AMB, CON, CF, PROB, DOC, DONE = ("ambiguous","conflicting","conflicting_sources","probable",
    "documented_prewar_employer_found","completed")
JACK = ("The Navy Memorial reports Los Angeles dentistry, Naval Reserve line duty in 1941 and a first shipboard "
        "posting, then OSS recruitment. The CIA history gives August 1942 for joining OSS; the Navy account "
        "puts initial OSS activity earlier in 1942. Neither source names a dental employer or dates a practice's end.")
JEANNE = ("The CIA account distinguishes graphic design and Index of American Design supervision in the 1930s "
          "from OSS work documented by 1944. National Gallery records identify works held by the project. "
          "Neither gives the middle initial H or dates her personal departure; the indexed identity remains probable.")
COk = ("Slovenska biografija explicitly bridges Ivan M Tchok and Ivan Marija Čok. It describes law school, two "
       "periods of Trieste legal work separated by public service, London broadcasting, and committee leadership. "
       "The signed November 1942 memorandum dates the presidency independently of the Biber study's OSS chronology. "
       "Neither the committee work nor the broadcasting proves employment or an exact transition.")
LEONARD = ("The nonshared protected-field Army record agrees on surname and middle initial but prints Lenord. "
           "This specific close spelling variant differs from the adjacent middle-initial conflicts. No job, "
           "school or employer is documented by the occupation placeholder.")
RAWLEIGH = ("The unusual expanded name agrees in the Woodberry institutional notice and the wartime roster "
            "summary, independently of the nonconfirmatory padded Army comparison. The class year is an "
            "educational observation, not an employer or a military reporting date.")
FRANCIS = ("The dated OSS personnel bulletin names Francis M. Tchitcherine in an internal censorship "
           "administrative role. It confirms an OSS-period affiliation, not an earlier employer or a first "
           "appointment. An apparent namesake outside that bulletin lacks a documented bridge.")
JOHN_G = ("The printed John G Taylor filings remain separate. The numerous literal Army leads do not "
          "select a filing, and the first filing's padded-field comparison missed.")
PIN = {
    (461,40):("name_agrees","1941-10-09","105",ENTRY), (461,42):("name_agrees","1941-02-21","149",ENTRY),
    (461,43):("name_agrees","1943-02-04","316",ENTRY), (461,45):("middle_disagreement","1942-12-29","699",ENTRY),
    (462,1):("name_agrees","1942-05-19","134",ENTRY), (462,4):("name_agrees","1943-02-15","992",ENTRY),
    (462,5):("name_agrees","1942-10-13","048",ENTRY), (462,6):("name_agrees","1941-10-14","849",ENTRY),
    (462,8):("name_conflict","1942-04-25","999",ENTRY), (462,12):("name_agrees","1942-05-15","123",ENTRY),
    (462,16):("name_agrees","1942-10-31","760",ENTRY), (462,17):("name_agrees","1942-11-07","699",ENTRY),
    (462,19):("middle_disagreement","1945-01-02","525",ENTRY), (462,20):("name_agrees","1942-07-18","105",ENTRY),
}
HITS = {(461,r):n for r,n in {39:6,40:14,42:8,43:20,44:9}.items()}
HITS.update({(462,r):n for r,n in {2:31,3:31,6:2,7:1,8:2,10:4,12:1,18:16,19:13,20:8,21:30,22:37}.items()})
SATURATED = {(461,45), (462,1), (462,4), (462,5), (462,16), (462,17)}
OCCS = {
    (461,40):("george-s-taylor-b942","General office clerk"),
    (461,42):("gordon-l-taylor-b942","Clerical and kindred occupations, not elsewhere classified"),
    (461,43):("harry-e-taylor-b942","Farm hands, general farms"),
    (462,1):("john-f-taylor-b943","Shipping and receiving clerk"),
    (462,4):("john-h-taylor-b943","Student"),
    (462,5):("john-c-taylor-b943","Draftsman"),
    (462,6):("joseph-o-taylor-b943","Printing and publishing occupation, not elsewhere classified"),
    (462,12):("parks-t-taylor-b943","Messenger, errand, and office-worker category"),
    (462,16):("robert-l-taylor-b943","Filling-station and parking-lot attendant"),
    (462,17):("robert-w-taylor-b943","Radio and phonograph manufacturing occupation"),
    (462,20):("vernon-e-taylor-b943","General office clerk"),
}

def occupation_note(p,r):
    broad = ("The literal screen saturated; this result depends on the nonshared, exact protected-field comparison. "
             if (p,r) in SATURATED else "")
    return (broad + f"The concordant Army card dates accession to {PIN[p,r][1]} and records "
            f"{OCCS[p,r][1]}. It does not name a civilian employer, a school, or an immediate OSS predecessor.")

MIDDLE = "The protected-field Army record disagrees on the middle initial; no occupation, accession or prior workplace is assigned to the indexed person."
ROWS = {
    (461,37):("Eleanor V Taylor",U,ARCHIVE,U,ARCHIVE,"No independently identified previous work for this initialized common name.","Seek the complete name and dated original appointment."),
    (461,38):("Ellen Taylor",U,ARCHIVE,U,ARCHIVE,"No corroborated earlier workplace; the uninitialized filing cannot select a namesake.","Compare signed identity and prior-work records."),
    (461,39):("Fred J Taylor",U,ARCHIVE,U,ID,"Exact-field comparison misses; six literal Army leads lack independent linkage.","Verify protected field, full name and two identifying details."),
    (461,40):("George S Taylor",H,OCC,H,OCC,occupation_note(461,40),"Find actual office employer and service posting."),
    (461,41):("Geraldine B Taylor",U,ARCHIVE,U,ARCHIVE,"No documented previous work linked to the filing.","Find signed name and dated civilian history."),
    (461,42):("Gordon L Taylor",H,OCC,H,OCC,occupation_note(461,42),"Identify the establishment and exact clerical work."),
    (461,43):("Harry E Taylor",H,OCC,H,OCC,occupation_note(461,43),"Seek the actual farm and any intervening assignment."),
    (461,44):("Jack H Taylor","confirmed",DONE,"confirmed",DONE,JACK,"Check dated Navy entry and first OSS appointment; seek contemporary Los Angeles dental practice evidence."),
    (461,45):("James C Taylor",CON,CF,CON,CF,MIDDLE,"Compare the signed original with the disagreeing middle initial; the literal screen saturated."),
    (461,46):("Jeanne H Taylor",PROB,ID,PROB,ID,JEANNE,"Find original WPA payroll or OSS personnel record giving the middle initial and dated transition."),
    (462,1):("John F Taylor",H,OCC,H,OCC,occupation_note(462,1),"Seek the shipping or receiving employer, independently of similarly named filings."),
    (462,2):("John G Taylor",AMB,CF,AMB,CF,JOHN_G,"Inspect the first signed file and field type independently."),
    (462,3):("John G Taylor",AMB,CF,AMB,CF,JOHN_G,"Inspect the second signed file; do not assign a career chosen from the Army leads."),
    (462,4):("John H Taylor",H,OCC,H,OCC,occupation_note(462,4),"Identify school and any documented paid employment."),
    (462,5):("John C Taylor",H,OCC,H,OCC,occupation_note(462,5),"Find the named drafting employer and work dates."),
    (462,6):("Joseph O Taylor",H,OCC,H,OCC,occupation_note(462,6),"Find the named printer, publisher or other employer."),
    (462,7):("Kathleen Taylor",U,ARCHIVE,U,ID,"One literal Army lead does not independently link the unnumbered filing.","Identify signed name and independent wartime details."),
    (462,8):("Leonard P Taylor",H,ARCHIVE,H,ARCHIVE,LEONARD,"Verify the original spelling and signed occupation statement."),
    (462,9):("Lily R Taylor",U,ARCHIVE,U,ARCHIVE,"No corroborated earlier role for this initialized common name.","Check full name and dated application."),
    (462,10):("Louis L Taylor",U,ARCHIVE,U,ID,"The padded comparison misses; four literal leads cannot select the filing.","Check source-field type and two independent dated markers."),
    (462,11):("Norma J Taylor",U,ARCHIVE,U,ARCHIVE,"No accepted prior employer or independent link to a namesake.","Inspect the original employment statement."),
    (462,12):("Parks T Taylor",H,OCC,H,OCC,occupation_note(462,12),"Find the actual employer and duties."),
    (462,13):("Phillip W Taylor",U,ARCHIVE,U,ID,"Exact protected-field comparison misses; no independent work or service match.","Verify the original Phillip spelling and protected field."),
    (462,14):("Prentiss T Taylor",AMB,ID,AMB,ID,"The artist's documented career has not been tied to the index middle initial or an individually dated OSS record.","Find direct signature, service or personnel-file linkage first."),
    (462,15):("Rawleigh W Taylor",H,ARCHIVE,H,ARCHIVE,RAWLEIGH,"Locate individual orders and civilian work after school; do not use the Army miss as a disproof."),
    (462,16):("Robert L Taylor",H,OCC,H,OCC,occupation_note(462,16),"Identify the business; do not infer an oil-company employer from the occupation category."),
    (462,17):("Robert W Taylor",H,OCC,H,OCC,occupation_note(462,17),"Find actual manufacturer and specific worker role."),
    (462,18):("Roy L Taylor",U,ARCHIVE,U,ID,"Sixteen literal leads do not select a career for this filing.","Require two independent identity facts before attributing work."),
    (462,19):("Thomas R Taylor",CON,CF,CON,CF,MIDDLE,"Verify the original signed middle initial and independently dated service."),
    (462,20):("Vernon E Taylor",H,OCC,H,OCC,occupation_note(462,20),"Find the office or employer and separate accession and posting."),
    (462,21):("Walter Taylor",U,ARCHIVE,U,ID,"Thirty literal leads do not identify an uninitialized common-name filing.","Require full name and two dated identity markers."),
    (462,22):("William W Taylor",U,ARCHIVE,U,ID,"Thirty-seven literal leads do not identify this filing.","Verify signed middle name and independent wartime linkage."),
    (462,23):("Francis M Tchitcherine",H,ARCHIVE,H,ARCHIVE,FRANCIS,"Find initial OSS appointment, earlier employer and original form of given name; do not use wartime internal title as pre-OSS."),
    (462,24):("Ivan M Tchok",H,DOC,H,DOC,COk,"Review cited original dates for broadcasting and first OSS appointment; identify compensation or contracts only where stated."),
}


def verify(db, archive):
    rows = db.execute("""
        SELECT s.source_page,s.source_row_number,s.display_name,coalesce(s.rank_raw,''),coalesce(s.notes_raw,''),
               s.archive_location,p.identity_status,s.source_record_id,p.person_id,s.last_name,s.first_name,
               s.middle_name_or_initial,s.suffix,coalesce(s.serial_number_normalized,'')
        FROM source_records s JOIN person_source_links USING(source_record_id)
        JOIN person_entities p USING(person_id) WHERE s.box_number=? ORDER BY 1,2
    """,(BOX,)).fetchall()
    if len({x[8] for x in rows}) != 34 or [x[:7] for x in rows] != [
        (*pos,v[0],"","","230/86/41/07",v[1]) for pos,v in ROWS.items()
    ]:
        raise ValueError("Box 767 original print or prior linkage changed.")
    pos = {x[7:9]:x[:2] for x in rows}
    plans, scoped = {}, {}
    for page in (461,462):
        all_plans, info = plan(db,page,page,True)
        scoped.update({pos[k]:v for k,v in info.items() if k in pos})
        for k, vals in all_plans.items():
            for v in vals:
                if (v.source_record_id,v.person_id) in pos:
                    plans.setdefault(k,[]).append(v)
    padded = {(462,2),(462,10),(462,15)}
    if set(scoped) != set(PIN)|padded|{(461,39),(462,13)} or any(
        v["shared_identifier"] or v["comparison_basis"] != (
            "seven_digit_zero_padded_lead" if k in padded else "exact_eight_digit") for k,v in scoped.items()
    ):
        raise ValueError("Box 767 protected-field comparison plan changed.")
    cards = _verified_scan(archive,plans,ARMY_BULK_SHA256)[0]
    if Counter((pos[c.source_record_id,c.person_id],c.alignment,historical_entry_date(c.entry_date_code),
                c.occupation_code,c.card_layout) for c in cards) != Counter((r,*v) for r,v in PIN.items()):
        raise ValueError("Box 767 pinned Army results changed.")
    leonard = next(c for c in cards if pos[c.source_record_id,c.person_id]==(462,8))
    if _tokens(leonard.army_name) != ["TAYLOR","LENORD","P"]:
        raise ValueError("Lenord spelling cannot be verified.")
    literal = {}
    for off in range(0,len(rows),24):
        literal.update(scan_name_leads_bounded(archive,{
            x[:2]:NameProbe(tuple(_tokens(" ".join(filter(None,x[9:13])))),x[13],True) for x in rows[off:off+24]
        }))
    if {r for r,v in literal.items() if v.saturated} != SATURATED or {r:len(v.leads) for r,v in literal.items() if v.leads} != HITS:
        raise ValueError("Box 767 bounded literal comparison counts changed.")


def build(db, archive, started, completed):
    if datetime.fromisoformat(completed) < datetime.fromisoformat(started):
        raise ValueError("Review completion precedes start.")
    old = [load_old(f) for f in OLD]
    idx, army, tech, codes = official()
    docs = [dict(idx,key=P+s,stable_url=idx["stable_url"]+f"#page={page}",
                archival_identifier="RG 226, Entry A1-224, Box 767",locator=f"Printed p. {page}, {rows}; visually checked.")
            for s,page,rows in (("index",461,"rows 37–46"),("index-462",462,"rows 1–24"))]
    docs.extend([
        dict(army,key=P+"army",locator="Box 767 concordant, discrepant and bounded literal comparisons."),
        dict(tech,key=P+"tech",locator="PDF images 44–46; accession versus civilian-occupation fields."),
        dict(codes,key=P+"codes",locator="Army historical occupational categories; do not infer employing organizations."),
    ])
    for k,original,anchor in (
        ("medics","cia-oss-medics-jack-taylor-b942",9),("navy","navy-memorial-jack-taylor-b942",None),
        ("woodberry","woodberry-rawleigh-taylor-b943",None),("rawleigh","ossog-rawleigh-taylor-b943",None),
        ("isral","isral-rawleigh-taylor-b943",1),("francis","cia-francis-tchitcherine-b943",123),
        ("slov","slovenska-biografija-tchok-b944",None),("lithograph","nga-jeanne-taylor-factory-ruins",None),
    ):
        d = dict(prior_item(old,"sources",original),key=P+k)
        if anchor:
            d["stable_url"] += f"#page={anchor}"
        if k=="francis":
            d["locator"] = "PDF image 123, personnel bulletin headed April 1944; names a current internal OSS role, not the first appointment."
        docs.append(d)
    docs.extend([
        source(P+"biber","https://ojs.inz.si/index.php/pnz/sl/article/download/2607/2955/7005#page=8",
            "Dr. Ivan Marija Čok kot uslužbenec OSS","Dušan Biber","Prispevki za novejšo zgodovino","2000",
            "English summary, PDF image 8; wartime broadcasting and subsequent OSS years.",C),
        source(P+"cok-memorandum","https://www.sistory.si/media/legacy/publikacije/41001-42000/41696/memurandum_committee_from_Italy.pdf#page=9",
            "Memorandum of the Committee of the Yugoslavs from Italy","Ivan M. Cok","Committee of the Yugoslavs from Italy / SIstory digital copy",
            "1942-11-12","PDF image 9, signed presidency and New York date.",A),
        source(P+"jeanne-cia","https://www.cia.gov/stories/story/glorious-amateurs-of-oss-sisterhood-of-spies/",
            "The ‘Glorious Amateurs’ of OSS: A Sisterhood of Spies","Central Intelligence Agency","Central Intelligence Agency",None,
            "Jeanne Taylor section; two schools, WPA design supervisor and OSS graphic designer in 1944.",B),
        source(P+"jeanne-nga","https://www.nga.gov/artists/8118-jeanne-taylor","Jeanne Taylor",
            "National Gallery of Art","National Gallery of Art",None,
            "Artist records including Factory Ruins (1939) and Crock (c. 1940); artwork dates are not employment endpoints.",B),
        dict(source(P+"iad","https://www.nga.gov/sites/default/files/2025-03/nga-archives-iad.pdf#page=1",
            "Finding Aid for the Index of American Design Records","National Gallery of Art Archives","National Gallery of Art",
            "2023-10","PDF image 1, historical note; program under Federal Art Project and WPA.",B),archival_identifier="SC.044"),
    ])
    orgs = [prior_item(old,"organizations",k) for k in (
        "us-army-existing-b942","us-navy-existing-b942","woodberry-forest-school-b943",
        "self-employed-legal-practice-b944","zveza-jugoslovanskih-emigrantov-b944","works-progress-administration-index-american-design")]
    orgs.append(dict(orgs[0],key=P+"army-org"))
    for key,name,kind,sector,city,country,note in (
        ("bbc","British Broadcasting Corporation","public broadcaster","journalism_and_media","London","United Kingdom","BBC broadcast participation, not a payroll finding."),
        ("triglav","Radio Triglav","wartime broadcaster","journalism_and_media","London","United Kingdom","Distinct from BBC broadcasts; formal employment not established."),
        ("cok-committee","Committee of the Yugoslavs from Italy","émigré committee","labor_nonprofit_and_religion",
         None,None,"Name as signed in 1942. Distinct from the earlier émigré union dissolved in 1940."),
        ("delegation","Kingdom of Serbs, Croats and Slovenes peace delegation","diplomatic delegation","federal_government",
         None,None,"Named government delegation to the Paris Peace Conference, not the later United States committee."),
        ("stpaul","St. Paul School of Art","art school","academia_and_research","Saint Paul","United States","Attendance only."),
        ("asl","Art Students League of New York","art school","academia_and_research","New York","United States","Attendance only."),
    ):
        found = db.execute("SELECT organization_id FROM organizations WHERE canonical_name=? ORDER BY organization_id LIMIT 1",(name,)).fetchone()
        orgs.append(existing_org(db,P+key,found[0]) if found else dict(key=P+key,canonical_name=name,historical_name=name,
            organization_type=kind,sector=sector,city=city,country=country,normalization_notes=note))

    refs = {(461,44):("medics","navy"),(461,46):("jeanne-cia","jeanne-nga","lithograph","iad"),
            (462,15):("woodberry","rawleigh","isral"),(462,23):("francis",),(462,24):("biber","slov","cok-memorandum")}
    by_page = {461:{},462:{}}
    for (p,r),(name,_,before,identity,status,note,follow) in ROWS.items():
        roles = []
        if (p,r) in OCCS or (p,r)==(462,8):
            day = PIN[p,r][1]
            roles.append(result("army-org","U.S. Army","Army accession; first posting unknown","military_assignment",
                "medium",A,"Army accession only; first posting and OSS transfer unknown",OPEN,
                f"The reviewed protected-field Army card dates accession to {day}.",note,("army","tech"),start=day))
        if (p,r)==(461,46):
            for k,name_as_found in (("stpaul","St. Paul School of Art"),("asl","Art Students League of New York")):
                roles.append(result(k,name_as_found,"Art student (probable identity)","student","medium",B,
                    "Earlier study; enrollment dates and degree not stated",EARLY,
                    f"The CIA's artist biography reports study at {name_as_found}.",
                    "The middle initial is not corroborated, and attendance does not establish employment.",
                    ("jeanne-cia",),("jeanne-nga",)))
        if (p,r)==(462,24):
            roles.extend([
                result("delegation","Yugoslav delegation at the Paris Peace Conference","Ethnographic section member",
                    "government_assignment","high",B,"Documented from January 1919; departure not dated",EARLY,
                    "The institutional biography places Čok in the delegation's ethnographic section from January 1919.",
                    COk,("slov",),start="1919-01",location=("Paris",None,"France")),
                result(None,None,"Early legal work after doctorate","unknown","high",B,
                    "After 1911 doctorate; precise commencement and interruption not established",EARLY,
                    "The biography describes early Trieste legal work after the doctorate, before later public service.",
                    "The earlier practice is distinct from the documented 1920 resumption.",("slov",),location=("Trieste",None,None)),
                result("bbc","BBC (British Broadcasting Corporation)","Contributor to Slovene-language broadcasts",
                    "professional_affiliation","medium",B,"During wartime London residence before the U.S. period",EARLY,
                    "The institutional biography reports participation in Slovene-language BBC broadcasts.",
                    "Participation is not payroll or proof that BBC employed him.",("slov",),("biber",),location=("London",None,"United Kingdom")),
                result("triglav","radijska postaja Triglav","Announcer",
                    "professional_affiliation","high",B,"London in the early 1940s; individual appointment dates not established",EARLY,
                    "The institutional biography and Biber identify Čok as a broadcaster for Radio Triglav.",
                    "This role is distinct from BBC contributions and committee presidency. Compensation is not stated.",
                    ("slov","biber"),location=("London",None,"United Kingdom")),
                result("cok-committee","Committee of the Yugoslavs from Italy","President",
                    "professional_affiliation","high",A,"Signed as president in New York on November 12, 1942; tenure ends unstated",EARLY,
                    "The November 1942 memorandum names Ivan M. Cok as president of the committee.",
                    "The signature dates the observed role, not the appointment, termination, employer or last role before OSS.",
                    ("cok-memorandum","slov"),("biber",),location=("New York",None,"United States")),
            ])
        context = ("army",) + refs.get((p,r),()) + (("tech","codes") if (p,r) in PIN else ())
        by_page[p][r] = (name,BOX,before,2 if (p,r)==(461,46) else 1,identity,status,None,note,"Box 767: "+follow,context,roles)
    b = assemble(db,started,completed,docs,orgs,by_page[461],prefix=P,page=461,access_date=DATE,
                 reviewer="Before OSS: Box 767 documentary roles and exact versus literal Army evidence")
    second = assemble(db,started,completed,docs,orgs,by_page[462],prefix=P,page=462,access_date=DATE,reviewer=b["reviewer"])
    for field in ("affiliations","claims","person_updates","research_attempts"):
        b[field].extend(second[field])

    def amend(table,key,**values):
        b[table].append(dict(prior_item(old,table,key),**values))

    def cite(*support,context=()):
        return [dict(source_key=P+k) for k in support]+[
            dict(source_key=P+k,support_type="context_only") for k in context]

    def recite(key,note,timing,*support,context=(),**values):
        amend("claims",key,evidence_excerpt=None,evidence_paraphrase=note,match_notes=note,
              identity_match_assessment=note,temporal_assessment=timing,sources=cite(*support,context=context),**values)

    for (p,r),(k,label) in OCCS.items():
        who, batch = k.split("-b")
        amend("affiliations",f"{who}-occupation-b{batch}",relationship_type="student" if (p,r)==(462,4) else "unknown",
            role_title=label,start_date=None,end_date=None,pre_oss_temporal_basis=OPEN,
            date_precision="Category at Army accession; not a dated work or enrollment interval.",research_notes=occupation_note(p,r))
        recite("occupation-"+k,occupation_note(p,r),"Army accession date does not establish the limits of earlier work or study.",
               "army","codes",context=("tech",),claim_text=occupation_note(p,r))
        recite("identity-"+k,occupation_note(p,r),"Entry date is an Army accession only.",
               "index" if p==461 else "index-462","army",context=("tech",))
    for name,index in (("james-c-taylor-army-b942","index"),("thomas-r-taylor-army-b943","index-462")):
        recite("conflict-"+name,MIDDLE,"No date or prior occupation passed from discrepant card.",index,"army",context=("tech",))
    recite("identity-leonard-p-taylor-b943",LEONARD,"The corroborated one-letter variant supports accession, not an earlier job.",
           "index-462","army",context=("tech",))
    amend("affiliations","jack-taylor-us-navy-b942",end_date=None,pre_oss_temporal_basis="probable_immediate",
          role_title="U.S. Naval Reserve line officer",
          date_precision="Line duty in 1941; reported first shipboard posting; OSS transfer date not settled.",research_notes=JACK)
    recite("immediate-jack-taylor-navy-b942",JACK,"1941 Navy duty precedes OSS; sources differ on OSS timing in 1942.","navy","medics")
    amend("affiliations","jack-taylor-dental-practice-b942",end_date=None,pre_oss_temporal_basis="probable_immediate",
          date_precision="Reported pre-Navy dentistry in Los Angeles; no employer or precise end date.",research_notes=JACK)
    recite("last-civilian-jack-taylor-dentist-b942",JACK,"Dentistry reported before Navy entry; practice's actual departure date is unknown.",
           "navy","medics")
    amend("affiliations","jeanne-taylor-wpa-index",date_precision="CIA describes 1930s supervision. Dates of artworks are not staff tenure.",
          research_notes=JEANNE)
    recite("jeanne-taylor-wpa-prewar",JEANNE,"1930s work is reported; no signed appointment end or immediate OSS transition.",
           "jeanne-cia",context=("jeanne-nga","lithograph","iad"))
    amend("affiliations","rawleigh-taylor-woodberry-b943",date_precision="Class of 1938 documented; attendance dates and diploma not independently stated.",
          research_notes=RAWLEIGH)
    recite("prewar-rawleigh-taylor-woodberry-b943",RAWLEIGH,"A class year, not a job, does not date transition to earlier military service.",
           "woodberry",context=("rawleigh","isral"))
    recite("identity-francis-m-tchitcherine-b943",FRANCIS,"An internal OSS role does not identify the predecessor.","index-462","francis")
    amend("affiliations","ivan-tchok-legal-practice-b944",start_date="1920",
          date_precision="Resumed Trieste legal work after returning in 1920; the institutional account gives exile in 1928.",research_notes=COk)
    recite("prewar-ivan-tchok-legal-b944",COk,"Law practice resumed in 1920; do not imply an unbroken practice from his 1911 doctorate.",
           "slov",claim_text="Ivan Marija Čok resumed legal practice in Trieste in 1920, before his exile in 1928.")
    amend("affiliations","ivan-tchok-zveza-b944",research_notes=COk)
    recite("prewar-ivan-tchok-zveza-b944",COk,"The 1931–40 émigré union is distinct from the committee named in his 1942 memorandum.",
           "slov",context=("cok-memorandum",))
    recite("identity-ivan-m-tchok-b944",COk,"The corroborated name variant spans work before documented 1943 OSS employment.",
           "index-462","slov","biber","cok-memorandum")

    for (p,r),u,a in zip(ROWS,b["person_updates"],b["research_attempts"],strict=True):
        name,_,_,_,status,note,_ = ROWS[p,r]
        priority, = db.execute("SELECT archival_review_priority FROM person_entities WHERE person_id=?",(u["person_id"],)).fetchone()
        u["archival_review_priority"] = "high" if (p,r) in {(461,44),(461,45),(461,46),(462,2),(462,3),(462,19),(462,23),(462,24)} else priority
        a.update(query_text=f'"{name}": Box 767 p. {p}/{r}; original index, bounded Army comparisons and cited sources.',
            query_variant_type="box767_documentary_review",rejection_reasons=note,candidate_sources_rejected=int(status in {ID,CF}))
    EvidenceBundle.model_validate(b)
    verify(db,archive)
    return b


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--database",type=Path,required=True)
    parser.add_argument("--army-archive",type=Path,required=True)
    parser.add_argument("--started",required=True)
    parser.add_argument("--completed",required=True)
    parser.add_argument("--output",type=Path,default=OUT)
    a=parser.parse_args()
    with closing(sqlite3.connect(a.database.resolve().as_uri()+"?mode=ro&immutable=1",uri=True)) as db:
        data=build(db,a.army_archive,a.started,a.completed)
    a.output.write_text(json.dumps(data,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
