"""Box 648: validate the skipped row and separate documented occupations from employers."""
import argparse
from contextlib import closing
from datetime import datetime
import json
from pathlib import Path
import sqlite3
from zipfile import ZipFile

from oss_research.evidence import EvidenceBundle
from oss_research.sources.army_bulk import (
    ARMY_BULK_MEMBER, ARMY_BULK_SHA256, ARMY_RECORD_LENGTH, IndexedRow, _field,
    _verified_scan, historical_entry_date,
)
from scripts.compare_reviewed_army_fields import compare
from scripts.generate_batch1061_bundle import sources as official
from scripts.generate_batch1064_opening_bundle import A, B, ROOT, source
from scripts.generate_batch1163_page253_documentary import result
from scripts.generate_batch1166_page256_documentary import assemble
from scripts.generate_batch1270_access_resolutions import index_doc
from scripts.generate_batch1276_box527_recheck import ARCHIVE, C, TEMPORAL, existing_org
from scripts.generate_batch1280_box541_recheck import ARMY_ID

DATE, BOX = "2026-12-05",648
P = "b1384-box648-"
OUT = ROOT / f"research/evidence-box648-closeout_batch-1384_{DATE}.json"
PRIOR = ROOT / "research/evidence-page394-rivera-robbins-review_batch-808_2026-10-15.json"
REVIEWER = "Before OSS: Box 648 documentary review"
H,U,PROBABLE,CONFIRMED = "high_confidence","unresolved","probable","confirmed"
DONE,IDENTITY,OCC = "completed","needs_identity_review","occupation_only_found"
EARLY,OPEN = "documented_prewar","temporal_relation_uncertain"
REG,RES = "enlistment","enlisted_reserve_corps"
ALVIS,ALBERT,RIVCHIN,RIVEGLIA = 39339,39343,39345,39346
ISHMAEL = 39402
RIVERS,RIVES,RIVLIN,ALPHONSE,ANTONIO,OVID = range(39404,39410)
NOTES = {39333:"Record",RIVEGLIA:"also 1st",39403:"Record",RIVERS:"Record",ANTONIO:"extract fr"}
OLD = {ALVIS:IDENTITY,ALBERT:IDENTITY,RIVEGLIA:DONE,ISHMAEL:IDENTITY,RIVLIN:DONE,OVID:DONE}
NUM_ATTEMPTS = {ALVIS:5,RIVLIN:6,ALPHONSE:5}
NO_HIT = {39342,39401,RIVLIN}
CARDS = {
    ALVIS:("name_agrees","261045","356",REG),RIVCHIN:("name_conflict","200942","056",RES),
    ISHMAEL:("name_conflict","180242","688",REG),RIVERS:("name_agrees","170341","316",REG),
    ALPHONSE:("name_agrees","070743","426",REG),ANTONIO:("name_agrees","181142","657",REG),
    OVID:("name_agrees","081243","061",REG),
}
RIVES_ID = ("The exact distinctive full name appears in a contemporary Yale program and a World War I unit roll. "
            "Spinzia’s secondary compilation connects that name to OSS, but the indexed senior civilian filing "
            "does not supply a protected identifier or a signed personnel-file bridge. Treat this as a probable match.")
RIVEGLIA_ID = ("The nine-digit printed field is unaltered. A comparison-only single-deletion candidate agrees "
               "on surname and given name, Rhode Island birth code and 1924 cohort, but the Army card omits the middle initial. "
               "Brown’s memorial, a veteran roster with the indexed grade and a separate veterans register corroborate identity.")
TAILOR_ID = ("The exact Army card confirms the index identity, Monroe County residence, July 1943 entry and tailor category. "
            "Rochester directories independently list Alphonse Rizzo as a tailor in 1938 and 1943 and as in the Army in 1944. "
            "Together the name, county, occupation and wartime change strongly link the directory career without identifying a shop.")
RIVLIN_ID = ("Rivlin’s first-person account names his Brooklyn College graduation, Army study at Penn in 1943 and "
             "assignment to OSS less than six months after a guest lecture. The Brooklyn College record corroborates class of 1942. "
             "The account does not say that the lecture or the training was his last assignment immediately before OSS.")
OVID_ID = ("The exact protected Army record, 1940 New Jersey Guard roster and exact-name amateur callbook agree "
           "on identity and radio context. The hobby listing and 1943 Army occupation code establish neither "
           "a broadcasting employer nor continuity from the earlier Guard unit to OSS.")

ROWS = {
    39333:("Pauline D Ritchey","P-1",U,ARCHIVE,(),
           "The interleaved Box 648 row is preserved. The civilian grade and Record note do not establish a previous organization.",
           "Find the original Record item, signed appointment and earlier work history."),
    39338:("Andre J Rittener","Caf-6",U,ARCHIVE,("rittener-namesake",),
           "The similar Swiss name has different middle names. No signed OSS bridge or civilian appointment connects the candidate to the indexed filing.",
           "Verify original nationality, complete given names and dated employer rather than importing a namesake’s career."),
    39339:("Alvis Ritter","S/Sgt",H,ARCHIVE,("ritter-county","ritter-violin",),
           "The exact protected field and name agree on a late October 1945 Army card. This is identity evidence, not earlier service or a wartime occupation. The later maker’s directory cannot date pre-OSS violin work.",
           "Find signed earlier Army or civilian records; compare the county service-book candidate without assuming the 1945 card records initial entry."),
    39340:("Betty H Ritter","Caf-2",U,ARCHIVE,(),
           "A civilian grade and common name are not a namesake-safe appointment or work record.",
           "Inspect signed employment statement and match a second identifier."),
    39341:("Mabel Ritter","Caf-1",U,ARCHIVE,(),
           "The unexpanded civilian grade does not name an occupation. No earlier employer is attributable to the filing.",
           "Verify full signed name, locality and the appointment chronology."),
    39342:("Walter T Ritter Jr.","Cpl",U,ARCHIVE,(),
           "The suffix is retained; the exact Army comparison did not yield a card. Similar names, rank and surname are insufficient.",
           "Check protected field, earliest assignment and civilian work statement."),
    39343:("Albert Ritzenberg","CPC-2",U,IDENTITY,("ritzenberg-post","ritzenberg-tennis","ritzenberg-hearing"),
           "Independent sources document a same-name candidate’s tennis career before his Army Air Forces service. Neither the biographical record nor a later hearing explains the civilian grade or confirms an OSS filing.",
           "Obtain the original appointment or another independent OSS identifier before publishing the documented candidate job."),
    39344:("Simone B Riulina","",U,ARCHIVE,(),
           "The rare printed spelling has no independently corroborated institution or chronology; alternative spellings were leads only.",
           "Check the original signed name and institution; retain the literal spelling."),
    39345:("William Rivchin","Pvt","ambiguous",IDENTITY,(),
           "An exact-field Reserve card has a badly degraded name, not the intact indexed William Rivchin. It is a lead, not enough to transfer reserve service or coded photography.",
           "Compare the signed service records, verify the name on the original card and seek dated work history."),
    39346:("Fred R Riveglia","T-5",H,TEMPORAL,("riveglia-brown","riveglia-roster","riveglia-va"),
           RIVEGLIA_ID,"Verify the original protected field, first orders and named mill or other workplace. Do not expand also 1st."),
    39401:("Antolino Rivera","Pvt",U,ARCHIVE,(),
           "The exact printed field did not yield an Army card. No nearby Rivera filing or alternative given name is adopted.",
           "Verify signed original name, previous service and dated civilian work."),
    39402:("Ishmael Rivera","Pvt","conflicting",IDENTITY,("rivera-namesake",),
           "The protected field agrees but the Army card reads Ismael Rivera, not printed Ishmael Rivera. No occupation or unit is copied across that discrepancy. A well-known musician born in 1931 is not the adult Army candidate.",
           "Check signed first name and original identifier before attributing the Army date or occupation code."),
    39403:("Michael A Rivera","",U,ARCHIVE,(),
           "This common-name Record filing is distinct from the ranked Rivera rows; no previously named institution is established.",
           "Locate the original Record item and verify signed appointment or work history."),
    39404:("David Rivers","Pvt",CONFIRMED,TEMPORAL,(),
           "Exact identifier and name verify March 1941 Army intake. The farm-hands category gives no farm name, unit, or first OSS appointment.",
           "Find the indexed Record item and a named pre-service farm or employer if documented."),
    39405:("Francis B Rives","Caf-13",PROBABLE,TEMPORAL,("rives-yale","rives-wwi","rives-oss"),
           RIVES_ID,"Find signed OSS appointment and interwar employment. Do not transfer other members of the Rives family’s legal or diplomatic careers."),
    39406:("Benjamin Rivlin","T-4",CONFIRMED,TEMPORAL,("rivlin-memoir","rivlin-brooklyn","rivlin-apsa"),
           RIVLIN_ID,"Obtain dated ASTP graduation and military transfer orders, and check for any separate appointment between training and OSS."),
    39407:("Alphonse Rizzo","Pvt",CONFIRMED,OCC,("rizzo1938","rizzo1943","rizzo1944","county42"),
           TAILOR_ID,"Seek a Rochester business directory or dated employment statement naming the shop; obtain initial OSS assignment orders."),
    39408:("Antonio A Rizzo","T-5",CONFIRMED,TEMPORAL,(),
           "The exact card dates 1942 intake and identifies a rubber-goods production category. It names no manufacturer; extract fr remains literal.",
           "Find a named factory, the full extract note and first wartime transfer."),
    39409:("Ovid Rizzolo","Pfc",CONFIRMED,TEMPORAL,("rizzolo-guard","rizzolo-callbook"),
           OVID_ID,"Verify radio employment with a station roster or signed work statement and trace military orders between the Guard and OSS."),
}
OCCUPATIONS = {
    RIVERS:("Farm hands, general farms",172),ANTONIO:("Rubber-goods production occupations",173),
    OVID:("Radio operators",171),RIVEGLIA:("Weavers, textile",173),
}


def verify(db,file):
    actual=db.execute("""SELECT source_page*100+source_row_number,display_name,coalesce(rank_raw,''),
       coalesce(notes_raw,''),archive_location FROM source_records WHERE box_number=? ORDER BY 1""",(BOX,)).fetchall()
    assert actual==[(k,*v[:2],NOTES.get(k,""),"230/86/39/04") for k,v in ROWS.items()]
    assert db.execute("""SELECT count(distinct person_id) FROM source_records JOIN person_source_links
                         USING(source_record_id) WHERE box_number=?""",(BOX,)).fetchone()==(19,)
    records={a["page"]*100+a["row"]:a for a in compare(db,file,393,394,True,True)["rows"]
             if a["page"]*100+a["row"] in ROWS}
    assert set(records)==set(CARDS)|NO_HIT
    for k,a in records.items():
        hits=[(x["name_alignment"],x["army_entry_date_code"],x["civilian_occupation_code"],
               x["private_card_context"]["layout"]) for x in a["matches"]]
        assert (a["comparison_basis"],a["shared_identifier"],hits)==(
            "exact_eight_digit",False,[CARDS[k]] if k in CARDS else []),k
    # Keep the published nine-digit field untouched. Compare every distinct one-deletion
    # variant in memory and record the presence of unrelated collisions, not the candidate numbers.
    pid,rid,field=db.execute("""SELECT person_id,source_record_id,serial_number_normalized
        FROM source_records JOIN person_source_links USING(source_record_id)
        WHERE box_number=648 AND source_page=393 AND source_row_number=46""").fetchone()
    assert len(field)==9 and field.isascii() and field.isdigit()
    variants={field[:i]+field[i+1:] for i in range(len(field))}
    assert len(variants)==8
    plan={v.encode():[IndexedRow(pid,rid,393,46,"Riveglia","Fred","R",v.encode(),False)] for v in variants}
    candidates,*_=_verified_scan(file,plan,ARMY_BULK_SHA256)
    assert len(candidates)==6 and sum(x.alignment=="name_conflict" for x in candidates)==5
    match,=[x for x in candidates if x.alignment=="surname_given_only"]
    assert (match.army_name,match.entry_date_code,match.occupation_code,match.nativity_code,
            match.birth_year_code,match.card_layout)==("RIVEGLIA FRED","090343","415","15","24",REG)
    # Place of enlistment is distinct from the county of residence. Decode
    # the latter only, and do not treat a Washington induction as a Rochester job.
    ordinal,=[x["record_ordinal"] for x in records[ALPHONSE]["matches"]]
    if file.suffix.lower()==".zip":
        with ZipFile(file) as z,z.open(ARMY_BULK_MEMBER) as stream:
            stream.seek((ordinal-1)*ARMY_RECORD_LENGTH)
            card=stream.read(ARMY_RECORD_LENGTH)
    else:
        with file.open("rb") as stream:
            stream.seek((ordinal-1)*ARMY_RECORD_LENGTH)
            card=stream.read(ARMY_RECORD_LENGTH)
    assert (_field(card,32,34),_field(card,34,37),_field(card,37,41))==("23","055","3490")


def roles(k):
    if k==ALBERT:
        return [result("woodmont","Woodmont Country Club","Teaching tennis professional (identity not established)",
                       "employment","medium",C,"Reported after 1941 graduation and before Army Air Forces service",EARLY,
                       "The newspaper and tennis publication identify Woodmont Country Club as a same-name candidate’s early employer.",
                       "The occupation and employer are documented for the candidate, but not yet linked to the index filing. Keep out of the public timeline and analytics.",
                       ("ritzenberg-post","ritzenberg-tennis"),("ritzenberg-hearing",),field="named")]
    if k==RIVES:
        return [
            result("yale","Yale University Dramatic Association","Student theatrical participant (probable identity)",
                   "student","medium",C,"Contemporary program lists class of 1911; degree not verified",EARLY,
                   "The contemporary Yale Dramatic Association program lists Francis Bayard Rives and the class year 1911.",
                   "The program records student activity rather than an employment term. The link to the later OSS filing remains probable.",
                   ("rives-yale",),("rives-wwi","rives-oss"),location=("New Haven","Connecticut","United States")),
            result("mid","Military Intelligence Division, General Staff","Army officer on intelligence duty (probable identity)",
                   "military_assignment","medium",A,"January 1918 in the published unit chronology; departure day unstated",EARLY,
                   "The World War I service roll records Rives’s attachment to the Military Intelligence Division in Washington.",
                   "This documents an earlier posting, not the immediate pre-OSS role or an intervening civilian employer. The later index bridge is probable.",
                   ("rives-wwi",),("rives-oss",),start="1918-01",location=("Washington","District of Columbia","United States")),
            result("siberia","Headquarters, A.E.F., Siberia","Army officer in liaison and intelligence (probable identity)",
                   "military_assignment","medium",A,"Reported at headquarters 30 September 1918; discharge documented in 1919",EARLY,
                   "The unit service roll places Rives at American Expeditionary Forces headquarters in Vladivostok in 1918.",
                   "The source dates arrival and eventual Army discharge, not an exact ending date for this posting. The later index bridge is probable.",
                   ("rives-wwi",),("rives-oss",),start="1918-09-30",location=("Vladivostok",None,"Russia")),
        ]
    if k==RIVLIN:
        return [result("army","United States Army Specialized Training Program",
                       "Soldier-student in the Army Specialized Training Program on North Africa","military_assignment","high",B,
                       "Army study in 1943; memoir places the OSS assignment within six months of a lecture","probable_immediate",
                       "Rivlin recalled studying in the Army program at the University of Pennsylvania and being assigned to OSS less than six months after Bunche’s lecture.",
                       "The interval is measured from the lecture, not the end of training. He does not explicitly rule out an intervening posting.",
                       ("rivlin-memoir",),("rivlin-brooklyn",),location=("Philadelphia","Pennsylvania","United States"))]
    if k not in {RIVEGLIA,RIVERS,ALPHONSE,ANTONIO,OVID}:
        return []
    date=historical_entry_date("090343" if k==RIVEGLIA else CARDS[k][1])
    before=k==RIVERS
    basis=EARLY if before else OPEN
    support=("army","tech") if k!=RIVEGLIA else ("army","tech","riveglia-brown")
    observations=[
        result("army","U.S. Army","Army intake (unit unknown)","military_assignment","high" if before else "medium",A,
               "Recorded Army date; earlier 1940 Guard duty is separate" if k==OVID else "Recorded Army date",
               basis,f"The {'reviewed' if k==RIVEGLIA else 'exact-field'} Army card records intake on {date}.",
               "The card does not identify the first unit assignment or date transfer into OSS.",
               support,("riveglia-roster","riveglia-va") if k==RIVEGLIA else (),start=date),
    ]
    if k in OCCUPATIONS:
        label,pg=OCCUPATIONS[k]
        code="415" if k==RIVEGLIA else CARDS[k][2]
        observations.append(result(None,None,label+" (Army civilian category)","unknown","medium",A,
                   "Category recorded on Army intake",basis,f"The Army card lists civilian category {code}: {label}.",
                   "This describes a coded occupation group without naming an employer, paid term or specific workplace.",
                   ("army",f"code{pg}")))
    if k==ALPHONSE:
        observations.append(result(None,None,"Tailor","unknown","high",C,
                   "Dated Rochester directory observations in 1938 and 1943; Army listing in 1944",EARLY,
                   "Rochester directories identify Alphonse Rizzo as a tailor before his Army listing; the Army occupation category and Monroe County residence corroborate the match.",
                   "The directories do not name a shop, give a continuous work term, or establish self-employment. Keep this as a named occupation without a named employer.",
                   ("rizzo1938","rizzo1943","rizzo1944","army","code173","county42"),
                   location=("Rochester","New York","United States")))
    if k==OVID:
        observations.append(result(None,None,"Listed amateur radio operator","professional_affiliation","high",C,
                   "Listed in the spring 1936 callbook",EARLY,
                   "The contemporary amateur callbook names Ovid Rizzolo as an amateur radio operator.",
                   "This is an amateur activity, not a payroll job; the independently dated Army radio category does not name a civilian employer.",
                   ("rizzolo-callbook",),("rizzolo-guard","army")))
    return observations


def documents(prefix,page,old):
    idx,army,tech,codebook=official()
    first,last=(33,46) if page==393 else (1,9)
    docs=[dict(index_doc(idx,prefix,page,first,BOX),
               locator=f"Printed p. {page}, rows {first}–{last}"+(" except 34–37" if page==393 else "")+"; Box 648"),
          dict(army,key=prefix+"army",locator=f"Box 648, p. {page}; protected fields withheld"),
          dict(tech,key=prefix+"tech",locator="Physical images 44–46; Army intake, residence and Reserve layouts")]
    for key,pg,note in (("county42",42,"state and county table, Monroe County, New York"),
                       ("code171",171,"civilian occupation table, radio operators"),
                       ("code172",172,"civilian occupation table, general farm hands"),
                       ("code173",173,"civilian occupation table, textiles, tailoring and rubber goods")):
        if page==393 and key!="code173":
            continue
        docs.append(dict(codebook,key=prefix+key,stable_url=codebook["stable_url"]+f"#page={pg}",
                         locator=f"Physical image {pg}; {note}"))
    if page==393:
        specs=(
            ("rittener-namesake","https://www.maerki.com/fotoarchiv_maerki/fotoalbum/images/bonanomi_stammbaum/text/2009-01-10_stammbaum_bonanomi.pdf#page=149",
             "Bonanomi family compilation",None,"Maerki photo archive","2009",
             "Image 149; a differently named candidate only; no work claim derived","E_discovery_only"),
            ("ritter-county","https://worldwartwoveterans.org/wp-content/uploads/2026/05/Men-and-Women-in-the-Armed-Forces-from-Panola-County-SMWM.pdf#page=26",
             "Men and Women in the Armed Forces from Panola County",None,"World War II Veterans Survey digital copy",None,
             "Image 26; Alvis O. Ritter profile, candidate chronology only",C),
            ("ritter-violin","https://amati.com/maker/ritter-alvis-/","Alvis Ritter: maker directory",None,"Amati",None,
             "Maker entry; no verified link or prewar dates",C),
            ("ritzenberg-post","https://www.washingtonpost.com/local/obituaries/allie-ritzenberg-tennis-pro-who-took-washingtons-elite-to-the-court-dies-at-100/2018/12/01/29d49982-f579-11e8-aeea-b85fd44449f5_story.html",
             "Allie Ritzenberg, tennis professional, obituary",None,"The Washington Post","2018-12-01",
             "College, early Woodmont job and military career paragraph; no OSS link",C),
            ("ritzenberg-tennis","https://www.tennis.com/news/articles/meet-allie-ritzenberg-a-true-d-c-living-legend",
             "Meet Allie Ritzenberg, a true D.C. living legend",None,"Tennis.com","2017",
             "Early career summary corroborates Woodmont and wartime interruption",C),
            ("ritzenberg-hearing","https://www.govinfo.gov/content/pkg/GPO-CRECB-1957-pt5/pdf/GPO-CRECB-1957-pt5-2.pdf#page=115",
             "Congressional Record: Albert Ritzenberg specialist grant",None,"U.S. Government Publishing Office","1957",
             "Image 115; same-name postwar tennis work, not OSS identity evidence",A),
            ("riveglia-brown","https://www.brownalumnimagazine.com/obituaries/page/16/",
             "Brown Alumni Magazine memorial: Fred R. Riveglia ’53",None,"Brown University",None,
             "Full name, wartime Army role and direct OSS membership; education and legal work occurred later",B),
            ("riveglia-roster","https://ossog.info/italy/spokane-sewanee.html",
             "Spokane/Sewanee personnel roster (veteran-compiled account)","Caesar Civitella, from Arnold Lorbeer’s report",
             "OSS Operational Groups historical archive",None,"Personnel list, exact given name, surname and T/5 grade",C),
            ("riveglia-va","https://www.interment.net/united-states/rhode-island/veterans-burials/transcription/734.php?page=13&sort=za",
             "Veterans Buried in Rhode Island: cemetery records",None,"Interment.net (VA data transcription)",None,
             "Page 13, Riveglia entry; Rhode Island corroboration, 1924 birth cohort and T-5 grade",C),
        )
    else:
        prior_keys={"rives-oss":"rives-oss-list-b808","rivlin-memoir":"bunche-rivlin-b808","rivlin-brooklyn":"brooklyn-rivlin-b808"}
        by_key={d["key"]:d for d in old["sources"]}
        docs.extend(dict(by_key[value],key=prefix+key) for key,value in prior_keys.items())
        specs=(
            ("rivera-namesake","https://prpop.org/biografias/ismael-rivera/","Ismael Rivera: biografía",None,
             "Fundación Nacional para la Cultura Popular",None,"Opening biography; musician born in 1931, rejected as Army candidate",B),
            ("rives-yale","https://upload.wikimedia.org/wikipedia/commons/a/a5/London_assurance%3B_a_comedy_in_five_acts_%28IA_londonassurancec00bou%29.pdf#page=29",
             "London Assurance: Yale University Dramatic Association production program","Yale University Dramatic Association",
             "Public-domain digital facsimile",None,"Image 29; named participant and class of 1911",C),
            ("rives-wwi","https://museum.dmna.ny.gov/application/files/1116/4614/6002/105th_MG_Bn-roll_of_service.pdf#page=144",
             "Squadron A in the Great War, 1917–1918: Roll of Service",None,"New York State Military Museum",None,
             "Image 144, Rives entry; 1917–19 commissions, military intelligence and Siberia",A),
            ("rivlin-apsa","https://www.cambridge.org/core/services/aop-cambridge-core/content/view/4B8211B75F67348DE9B91CFF0100D2FE/S0003055400057580a.pdf/div-class-title-forty-fifth-annual-meeting-of-the-american-political-science-association-transactions-of-the-executive-council-and-general-business-meeting-div.pdf#page=22",
             "American Political Science Review: News and Notes",None,"American Political Science Association",None,
             "Printed p. 175, postwar Brooklyn College teaching notice; not evidence of an earlier faculty job",C),
            ("rizzo1938","https://www.libraryweb.org/rochcitydir/images/1938/1938q-r.pdf#page=22",
             "Rochester City Directory, 1938",None,"Central Library of Rochester and Monroe County","1938",
             "Image 22, Alphonse Rizzo tailor listing; unrelated residence omitted",C),
            ("rizzo1943","https://www.libraryweb.org/rochcitydir/images/1943/1943q-r.pdf#page=25",
             "Rochester City Directory, 1943",None,"Central Library of Rochester and Monroe County","1943",
             "Image 25, Alphonse Rizzo tailor listing; no shop specified",C),
            ("rizzo1944","https://www.libraryweb.org/rochcitydir/images/1944/1944q-r.pdf#page=25",
             "Rochester City Directory, 1944",None,"Central Library of Rochester and Monroe County","1944",
             "Image 25, same directory identity with USA military notation",C),
            ("rizzolo-guard","https://www.nj.gov/military/museum/NJ%20National%20Guard%201940.pdf#page=86",
             "Historical and Pictorial Review: National Guard of the State of New Jersey, 1940",
             "Army and Navy Publishing Company","National Guard Militia Museum of New Jersey","1940",
             "Image 86, Company C, 113th Infantry roster; Rizzolo, Ovid",A),
            ("rizzolo-callbook","https://leehite.org/callbooks/Spring_1936_Radio_Amateur_Callbook.pdf#page=42",
             "Radio Amateur Call Book Magazine, Spring 1936",None,"Radio Amateur Call Book Magazine; digital facsimile","1936",
             "Image 42, exact-name listing; street address not reproduced, no employer stated",C),
        )
    return docs+[source(prefix+k,*fields) for k,*fields in specs]


def organizations(db,prefix,page):
    orgs=[existing_org(db,prefix+"army",ARMY_ID)]
    if page==393:
        orgs.append(dict(key=prefix+"woodmont",canonical_name="Woodmont Country Club",historical_name="Woodmont Country Club",
                         organization_type="country club",sector="arts_and_culture",country="United States",
                         normalization_notes="Historical club name in the candidate evidence; do not substitute current location for the earlier club site."))
    else:
        orgs.extend([existing_org(db,prefix+"mid","edf9db38-2c00-52b0-b1d0-6e4f6781ea59"),
                     dict(key=prefix+"yale",canonical_name="Yale University Dramatic Association",
                          historical_name="Yale University Dramatic Association",organization_type="university student association",
                          sector="academia_and_research",city="New Haven",state_or_region="Connecticut",country="United States",
                          normalization_notes="Named campus association; do not treat performance participation as payroll employment."),
                     dict(key=prefix+"siberia",canonical_name="American Expeditionary Forces, Siberia",
                          historical_name="A.E.F., Siberia",organization_type="military command",sector="military",
                          normalization_notes="Historical Army command as named in the World War I chronology; no continuity into OSS inferred.")])
    return orgs


def build(db,file,started,completed):
    if datetime.fromisoformat(completed)<datetime.fromisoformat(started):
        raise ValueError("Completion precedes start.")
    verify(db,file)
    old=json.loads(PRIOR.read_text(encoding="utf-8"))
    bundle={k:[] for k in ("sources","organizations","affiliations","claims","person_updates","research_attempts")}
    for page in (393,394):
        prefix=P+f"{page}-"
        cases={}
        for k,(name,_,identity,status,refs,notes,action) in ROWS.items():
            if k//100!=page:
                continue
            checked=(*refs,"army") if k in CARDS or k in NO_HIT or k==RIVEGLIA else refs
            cases[k%100]=(name,BOX,OLD.get(k,ARCHIVE),NUM_ATTEMPTS.get(k,3),identity,status,None,notes,
                          "Box 648: "+action,checked,roles(k))
        part=assemble(db,started,completed,documents(prefix,page,old),organizations(db,prefix,page),cases,
                      prefix=prefix,reviewer=REVIEWER,page=page)
        for a in part["research_attempts"]:
            r=int(a["key"].rsplit("-",1)[1])
            k=page*100+r
            name,_,_,_,_,notes,_=ROWS[k]
            refs=cases[r][8]
            a.update(query_text=f'Box 648 documentary review: "{name}"; '+("; ".join(refs) if refs else
                     "printed index and prior candidate assessment"),query_variant_type="box648_documentary_review",
                     rejection_reasons=notes,candidate_sources_rejected=int(k in {39338,ALVIS,ALBERT,RIVCHIN,ISHMAEL,RIVEGLIA,RIVES}))
        for u in part["person_updates"]:
            u["archival_review_priority"],u["manual_review_required"]=db.execute(
                "SELECT archival_review_priority,manual_review_required FROM person_entities WHERE person_id=?",(u["person_id"],)).fetchone()
        for d in part["sources"]:
            d["access_date"]=DATE
        for key in bundle:
            bundle[key].extend(part[key])
    hold=P+"393-43-1"
    for a in bundle["affiliations"]:
        if a["key"]==hold:
            a["publication_status"]="needs_review"
    for c in bundle["claims"]:
        if c["affiliation_key"]==hold:
            c["publication_status"]="needs_review"
    a,=[a for a in bundle["affiliations"] if a["key"]==P+"394-6-1"]
    c,=[c for c in bundle["claims"] if c["affiliation_key"]==a["key"]]
    a.update(key="benjamin-rivlin-army-b808",occupation="soldier-student")
    c.update(key="immediate-benjamin-rivlin-army-b808",affiliation_key=a["key"],claim_type="other_pre_oss_affiliation")
    return dict(bundle,reviewer=REVIEWER,bundle_version=P+"v1")


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--database",type=Path,required=True)
    parser.add_argument("--army-zip",type=Path,required=True)
    parser.add_argument("--started",required=True)
    parser.add_argument("--completed",required=True)
    args=parser.parse_args()
    with closing(sqlite3.connect(args.database.resolve().as_uri()+"?mode=ro&immutable=1",uri=True)) as db:
        data=build(db,args.army_zip,args.started,args.completed)
    EvidenceBundle.model_validate(data)
    OUT.write_text(json.dumps(data,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
