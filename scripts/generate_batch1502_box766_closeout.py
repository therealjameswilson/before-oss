"""Recheck Box 766 identities, earlier roles, and dated versus undated transitions."""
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
from scripts.generate_batch1276_box527_recheck import ARCHIVE
from scripts.generate_batch1388_box652_closeout import EARLY, ENTRY, OPEN, RES
from scripts.generate_batch1433_box697_closeout import H, ID, OCC, U, load_old
from scripts.generate_batch1464_box728_closeout import prior_item

BOX, PAGE, DATE, P = 766, 461, "2026-12-07", "b1502-box766-"
OUT = ROOT / f"research/evidence-box766-closeout_batch-1502_{DATE}.json"
OLD = (
    "evidence-page461-ray-l-tarbox-to-jack-h-tattersall-review_batch-941_2026-10-28.json",
    "evidence-page461-bernard-tatz-to-jeanne-h-taylor-review_batch-942_2026-10-28.json",
)
AMB, CON, CF, DOC, DONE = ("ambiguous","conflicting","conflicting_sources","documented_prewar_employer_found","completed")
TARG = ("The Greek Desk report names one John Targakis; neither of the two unnumbered index filings "
        "has an independent bridge to that person. The same literal lead cannot select either filing.")
ORI = ("Tassinari's own account distinguishes early schooling and unnamed work, a compulsory militia-band role, "
       "and later wartime affiliations. The Parri guide describes taking up ORI and OSS roles concurrently; "
       "ANPI describes the formation and subsequent OSS training. A distinct ORI-to-OSS transfer and an ORI "
       "end date are not established.")
TAU = ("Lukes's interview-based study puts Taub at Schenker u. Co. in Prague from 1926 and dates a 1943 Camp "
       "Croft assignment. The Liberec thesis, citing Pacner, reports an unnamed Boston upholstery shop and "
       "a later Army Counter Intelligence Corps role. This does not establish the Prague job's end, the Boston "
       "shop's name or exact dates, or the effective date of an OSS transfer.")
TAY = ("The Washington University finding aid documents Tribune employment and COI preceding OSS. Taylor's "
       "December 1940 journal contributor note dates the Paris bureau leadership to 1933–40, and TIME describes "
       "him as a former Tribune correspondent by August 1941. Two scholarly sources identify private Committee "
       "for National Morale involvement, not paid committee employment or a final civilian job.")
TAUS = ("A Cornell law enrollment record and the newspaper account support a John Geyer Tausig candidate. "
        "The latter reports private legal work in 1940 and later Army Air Forces service. Neither names an OSS "
        "appointment or identifies which of the two filed forms, if either, is his.")
TATE1 = ("A literal same-name Army lead does not link the first filing; padding the protected field did not match. "
         "The second filing's confirmed evidence must not be reassigned to the first.")
TATE2 = ("The exact matched Army card dates accession to October 1, 1940. The separately dated 1944 order "
         "places this identified person in an OSS Middle East unit by that time, not in an independently identified "
         "posting immediately before OSS. The card's sales category names no employer.")
DISPUTE = "The Army card selected by the protected index field disagrees on name. The prior assignment of its occupation and date is withdrawn."

PIN = {
    5:("name_agrees","1943-07-13","736",ENTRY),
    10:("name_agrees","1942-09-03","497",RES),
    12:("name_conflict","1942-01-27","004",ENTRY),
    13:("name_agrees","1943-05-11","788",ENTRY),
    17:("name_agrees","1942-04-01","721",ENTRY),
    18:("name_conflict","1941-09-24","227",ENTRY),
    20:("name_agrees","1940-10-01","175",ENTRY),
    23:("name_agrees","1942-11-27","050",ENTRY),
    24:("name_agrees","1942-12-11","175",RES),
}
HITS = {3:1,4:1,5:1,7:1,10:1,13:1,17:1,19:1,20:1,23:1,25:1,30:9,32:6,36:16}
OCCS = {
    5:("louis-tarmina-b941","Chauffeurs and drivers, bus, taxi, truck, and tractor"),
    10:("louis-j-taschler-b941","Electricians"),
    13:("milton-v-tassi-b941","Warehousing, storekeeping, handling, loading, unloading and related work"),
    17:("oliver-tassotti-b941","Miners and mining-machine operators"),
    20:("solon-h-tate-b941","Salespersons"),
    23:("jack-h-tattersall-b941","Laboratory technicians and assistants"),
    24:("bernard-tatz-b942","Salespersons"),
}

def occupation_note(row):
    _,day,_,kind = PIN[row]
    return (f"The concordant protected-field card dates {'reserve accession' if kind==RES else 'Army accession'} "
            f"to {day}. The card's civilian category is {OCCS[row][1]}. It does not date a job, name "
            "an employer, or establish an active-duty posting or OSS transfer.")

# Index row, printed name, prior and reviewed state, finding, next action.
ROWS = {
    3:("John Targakis",AMB,CF,AMB,CF,TARG,"Compare both signed folders with the Greek Desk record."),
    4:("John Targakis",AMB,CF,AMB,CF,TARG,"Compare both signed folders; do not infer a duplicate."),
    5:("Louis Tarmina",H,OCC,H,OCC,occupation_note(5),"Seek the named carrier, employer and actual first Army posting."),
    6:("Louis Tarnrinn",U,ARCHIVE,U,ARCHIVE,"The printed Tarnrinn is distinct from neighboring Tarmina; no corroborated previous work.","Compare the original signed name and employer statement."),
    7:("Warren J Tarrant",U,ARCHIVE,U,ID,"One literal Army lead is not independently linked to the unnumbered index filing.","Obtain the full name and independent dated service or work record."),
    8:("Frank Tartaro",U,ARCHIVE,U,ARCHIVE,"No corroborated earlier job for the unnumbered filing in the checked evidence.","Locate signed application and former-work history."),
    9:("Lewis S Taschler",U,ARCHIVE,U,ARCHIVE,"Prior searches and the literal Army screen do not connect the filing to an accepted earlier employer. The differently initialized Louis J has a distinct record.","Check the original full name and signed work or assignment records."),
    10:("Louis J Taschler",H,OCC,H,OCC,occupation_note(10),"Identify employer and distinguish reserve from active-duty entry."),
    11:("Esther Tash",U,ARCHIVE,U,ARCHIVE,"No independently linked earlier employment or role.","Seek signed full name and dated work statement."),
    12:("Yukio Tashiro",H,OCC,CON,CF,DISPUTE,"Check the original personnel record and protected field; find independent wartime identity evidence."),
    13:("Milton V Tassi",H,OCC,H,OCC,occupation_note(13),"Seek named firm and specific role, not inferred from the broad category."),
    14:("Gloria P Tassin",U,ARCHIVE,U,ARCHIVE,"No corroborated earlier work or independent name bridge to a candidate.","Find signed full name and dated affiliation."),
    15:("Ennio Tassinari",H,DONE,H,DONE,ORI,"Inspect dated original ORI/OSS documentation and identify any childhood or later civilian employer."),
    16:("Richard M Tasso",U,ARCHIVE,U,ARCHIVE,"No independently linked earlier employer for the initialized filing.","Check signed prior work and first appointment dates."),
    17:("Oliver Tassotti",H,OCC,H,OCC,occupation_note(17),"Find the mine, employer and detailed pre-service role."),
    18:("Rudolf Tate",H,OCC,CON,CF,DISPUTE,"Review the original signatures separately from the Solon Tate filings."),
    19:("Solon H Tate",AMB,CF,AMB,CF,TATE1,"Inspect original protected field and signed evidence independently of row 20."),
    20:("Solon H Tate","confirmed",DONE,"confirmed",DONE,TATE2,"Find the unit immediately before OSS and named sales employer, if any."),
    21:("Alice Tatham",U,ARCHIVE,U,ARCHIVE,"No independently identified prior role; nearby Eddison is a separate filing.","Obtain signed employment or appointment evidence."),
    22:("Eddison C Tatham",U,ARCHIVE,U,ARCHIVE,"No corroborated prior work; preserve the printed Eddison.","Check full signed name and dated work history."),
    23:("Jack H Tattersall",H,OCC,H,OCC,occupation_note(23),"Find the named laboratory and actual employer."),
    24:("Bernard Tatz",H,OCC,H,OCC,occupation_note(24),"Find the business and distinguish reserve accession from activation."),
    25:("Kurt L Taub",H,DONE,H,DOC,TAU,"Find the Boston shop and individually dated Camp Croft, CIC and OSS paperwork."),
    26:("J G Tausig",AMB,CF,AMB,CF,TAUS,"Check signed files against Cornell and wartime records; do not merge on initials."),
    27:("John G Tausig",AMB,CF,AMB,CF,TAUS,"Find direct Army Air Forces or OSS linkage and independently dated employer."),
    28:("Ed E Taves",U,ARCHIVE,U,ARCHIVE,"No accepted link to an earlier workplace or a documented expansion of Ed.","Verify the exact signed name and dated work."),
    29:("William Y Tayenaka",U,ARCHIVE,U,ARCHIVE,"No accepted earlier employer or wartime bridge in checked evidence.","Find signed name variants and documented prior work."),
    30:("Allen Taylor",U,ARCHIVE,U,ID,"Nine literal Army candidates, none independently linked to this uninitialized filing.","Require two independent identifying details before attributing earlier work."),
    31:("Anne V Taylor",U,ARCHIVE,U,ARCHIVE,"No corroborated earlier role; common surname and initials are insufficient.","Find the complete name and dated affiliation records."),
    32:("Chester L Taylor",U,ARCHIVE,U,ID,"The padded comparison misses; six literal leads are not independently tied to the filing.","Verify full name, original protected field and distinct service evidence."),
    33:("Dorothy L Taylor",U,ARCHIVE,U,ARCHIVE,"No independently linked job or appointment with this common name.","Require two independent corroborating identifiers."),
    34:("Earle F Taylor",U,ARCHIVE,U,ARCHIVE,"Keep Earle as printed; no matched former workplace or service posting.","Check original initials, signed spelling and dated work."),
    35:("Edmond L Taylor",H,DONE,H,DOC,TAY,"Check the last paid civilian employer and first COI appointment separately from committee membership."),
    36:("Edward H Taylor",U,ARCHIVE,U,ID,"Sixteen literal Army leads did not identify the filing; no career is selected.","Require full name and two independent markers; do not conflate with Edmond."),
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
        (PAGE,r,v[0],"","Italian Ci" if r==15 else "","230/86/41/07",v[1]) for r,v in ROWS.items()
    ]:
        raise ValueError("Box 766 original print or prior linkage changed.")
    pos = {x[7:9]:x[1] for x in rows}
    all_plans, info = plan(db,PAGE,PAGE,True)
    scoped = {pos[k]:v for k,v in info.items() if k in pos}
    plans = {k:[v for v in vals if (v.source_record_id,v.person_id) in pos] for k,vals in all_plans.items()}
    padded = {19,32}
    if set(scoped) != set(PIN)|padded or any(
        v["shared_identifier"] or v["comparison_basis"] != (
            "seven_digit_zero_padded_lead" if k in padded else "exact_eight_digit") for k,v in scoped.items()
    ):
        raise ValueError("Box 766 protected-field comparisons changed.")
    cards = _verified_scan(archive,{k:v for k,v in plans.items() if v},ARMY_BULK_SHA256)[0]
    if Counter((pos[c.source_record_id,c.person_id],c.alignment,historical_entry_date(c.entry_date_code),
                c.occupation_code,c.card_layout) for c in cards) != Counter((r,*v) for r,v in PIN.items()):
        raise ValueError("Box 766 pinned Army results changed.")
    literal = {}
    for off in range(0,len(rows),24):
        literal.update(scan_name_leads_bounded(archive,{
            x[1]:NameProbe(tuple(_tokens(" ".join(filter(None,x[9:13])))),x[13],True) for x in rows[off:off+24]
        }))
    if any(v.saturated for v in literal.values()) or {r:len(v.leads) for r,v in literal.items() if v.leads} != HITS:
        raise ValueError("Box 766 literal Army name results changed.")


def build(db, archive, started, completed):
    if datetime.fromisoformat(completed) < datetime.fromisoformat(started):
        raise ValueError("Review completion precedes start.")
    old = [load_old(f) for f in OLD]
    idx, army, tech, codes = official()
    docs = [
        dict(idx,key=P+"index",stable_url=idx["stable_url"]+"#page=461",
            archival_identifier="RG 226, Entry A1-224, Box 766",locator="Printed p. 461 rows 3–36, visually checked."),
        dict(army,key=P+"army",locator="Box 766 concordant and discrepant records, with Army fields withheld in the public display."),
        dict(tech,key=P+"tech",locator="PDF images 44–46: Army accession/reserve records and civilian category fields."),
        dict(codes,key=P+"codes",locator="Historical civilian category definitions: 050, 175, 497, 721, 736 and 788; not employer records."),
    ]
    for key,original,anchor in (
        ("greek","oss-greek-desk-targakis-b941",16),("tate","cia-oss-me-solon-tate-b941",1),
        ("anpi","anpi-ennio-tassinari-b941",14),("siusa","siusa-ori-tassinari-b941",None),
        ("lukes","ifz-kurt-taub-b942",13),("tul","tul-kurt-taub-b942",32),("washu","washu-edmond-taylor-b942",None),
    ):
        s = dict(prior_item(old,"sources",original),key=P+key)
        if anchor:
            s["stable_url"] += f"#page={anchor}"
        docs.append(s)
    docs.extend([
        source(P+"memoir","https://www.anpi.it/patria-indipendente/media/uploads/patria/2006/7/30-31_TASSINARI.pdf#page=1",
            "Io partigiano combattente ed anche ex comunista","Ennio Tassinari","Patria Indipendente / ANPI","2006",
            "PDF image 1, printed p. 30; first-person account of schooling, work in childhood, and compulsory band service.",C),
        source(P+"parri","https://www.istitutoparri.eu/archivio/fondi-cartacei/","Fondi Cartacei: Fondo Tassinari Ennio",
            "Istituto storico Parri","Istituto storico Parri",None,"Ennio Tassinari fonds entry; 1943 ORI and contemporaneous OSS affiliation.",B),
        source(P+"poq","https://academic.oup.com/poq/article-abstract/4/4/630/1820939",
            "Democracy Demoralized: The French Collapse","Edmond Taylor","Public Opinion Quarterly","1940-12",
            "Contributor biography on the abstract page; exact Paris bureau leadership years, 1933–40.",C),
        source(P+"time","https://time.com/archive/6765292/the-press-mad-at-mccormick/","The Press: Mad at McCormick",
            None,"TIME","1941-08-11","Article identifies Taylor as a former Tribune correspondent and a speaker.",C),
        source(P+"turner","https://fredturner.stanford.edu/sites/g/files/sbiybj27111/files/media/file/turner-family-of-man-pc-24.11.pdf#page=10",
            "The Family of Man and the Politics of Attention in Cold War America","Fred Turner","Public Culture","2012",
            "PDF image 10, printed p. 64; names Taylor among Committee for National Morale participants.",C),
        source(P+"know","https://www.journals.uchicago.edu/doi/full/10.1086/710328",
            "Knowing the Enemy: Propaganda Experts, Intelligence, and Total War (1941–1945)",None,
            "KNOW: A Journal on the Formation of Knowledge","2020","Discussion of Taylor and the private Committee for National Morale.",C),
        source(P+"cornell","https://ecommons.cornell.edu/server/api/core/bitstreams/f7e63189-0eba-4010-9580-624136662a4d/content#page=33",
            "Cornell University directory of students","Cornell University","Cornell University Library",None,
            "PDF image 33; names John Geyer Tausig in law-school list and notes Cornell A.B. 1938.",A),
        source(P+"tausig-obit","https://www.washingtonpost.com/archive/local/1992/12/29/herbert-blunck-hotel-executive-dies/afb46f45-812b-4b93-b2da-8fdb4620e756/",
            "John Geyer Tausig obituary",None,"The Washington Post","1992-12-29",
            "Named subsection; Cornell studies, private law practice from 1940, and WWII Army Air Forces, but no OSS date.",C),
    ])
    orgs = [prior_item(old,"organizations",k) for k in (
        "us-army-existing-b941","ori-b941","us-army-existing-b942","coi-existing-b942","schenker-b942","chicago-tribune-b942")]
    orgs.extend([
        dict(orgs[0],key=P+"army-org"),
        dict(key=P+"croft",canonical_name="Camp Croft",historical_name="Camp Croft",
            organization_type="Army installation",sector="military",state_or_region="South Carolina",country="United States",
            normalization_notes="Lukes names the post; no specific unit or tenure inferred."),
        dict(key=P+"morale",canonical_name="Committee for National Morale",historical_name="Committee for National Morale",
            organization_type="private committee",sector="labor_nonprofit_and_religion",country="United States",
            normalization_notes="Not an agency or a paid position by inference; distinct from Fight for Freedom."),
    ])
    refs = {3:("greek",),4:("greek",),15:("memoir","anpi","siusa","parri"),19:("tate",),20:("tate",),
            25:("lukes","tul"),26:("cornell","tausig-obit"),27:("cornell","tausig-obit"),
            35:("washu","poq","time","turner","know")}
    cases = {}
    for r,(name,_,before,identity,status,note,follow) in ROWS.items():
        roles = []
        if r in OCCS and r != 20:
            _,day,_,layout = PIN[r]
            accession = "Reserve accession; activation unknown" if layout==RES else "Army accession; posting unknown"
            roles.append(result("army-org","U.S. Army",accession,"military_assignment","medium",A,
                "Accession date, not an active-duty posting or OSS transfer",OPEN,
                f"The exact Army card dates {accession.split(';')[0].lower()} to {day}.",note,("army","tech"),start=day))
        if r == 15:
            roles.extend([
                result(None,None,"Elementary school student; institution unnamed","student","medium",C,"Earlier schooling; dates unstated",EARLY,
                    "Tassinari says he received an elementary education.","The school and dates are not named.",("memoir",),("parri",)),
                result(None,None,"Childhood work, type and employer unnamed","unknown","medium",C,"Earlier work; dates unstated",EARLY,
                    "Tassinari recalls starting work as a child.","No specific occupation, employer, or end date is stated.",("memoir",),("parri",)),
                result(None,"banda della milizia","Reported compulsory militia-band assignment","military_assignment","medium",C,
                    "Described before 1940 events; individual posting not dated",EARLY,
                    "Tassinari reports being ordered to play in the militia band.","No regiment, formal rank, or salary is stated.",("memoir",),("parri",)),
            ])
        if r == 25:
            roles.append(result("croft","Camp Croft","U.S. Army posting","military_assignment","high",C,
                "Reported 1943 posting; individual order and term unknown",EARLY,
                "Lukes's account places Kurt Taub at Camp Croft in South Carolina after entering the Army in 1943.",
                "This is a reported posting separate from later OSS service, not a dated transfer.",("lukes",),("tul",),
                start="1943",location=(None,"South Carolina","United States")))
        if r == 35:
            roles.append(result("morale","Committee for National Morale","Committee participant","professional_affiliation","high",C,
                "Early wartime committee; individual start and end dates not established",EARLY,
                "Two scholarly accounts name Edmond Taylor as a participant in the private Committee for National Morale.",
                "Membership is not employment; the sources do not date an exit or prove the committee role displaced other work.",
                ("turner","know"),("washu",)))
        cases[r] = (name,BOX,before,14 if r==9 else 1,identity,status,None,note,"Box 766: "+follow,
                    ("army",*refs.get(r,()),*(("tech","codes") if r in PIN else ())),roles)
    b = assemble(db,started,completed,docs,orgs,cases,prefix=P,page=PAGE,access_date=DATE,
                 reviewer="Before OSS: Box 766 employment chronology and protected-field disagreements")

    def amend(table,key,**values):
        b[table].append(dict(prior_item(old,table,key),**values))

    def cite(*support,context=()):
        return [dict(source_key=P+k) for k in support]+[
            dict(source_key=P+k,support_type="context_only") for k in context]

    def recite(key,note,timing,*support,context=(),**values):
        amend("claims",key,evidence_excerpt=None,evidence_paraphrase=note,match_notes=note,
              identity_match_assessment=note,temporal_assessment=timing,sources=cite(*support,context=context),**values)

    for r,(key,label) in OCCS.items():
        who,batch = key.split("-b")
        aff = f"{who}-occupation-b{batch}"
        amend("affiliations",aff,relationship_type="unknown",role_title=label,start_date=None,end_date=None,
              pre_oss_temporal_basis=OPEN,date_precision="Occupation category at accession; work dates not stated.",
              research_notes=occupation_note(r) if r!=20 else TATE2)
        recite("occupation-"+key,occupation_note(r),"The civilian category is reported at accession, not a work interval.",
               "army","codes",context=("tech",))
        recite("identity-"+key,TATE2 if r==20 else occupation_note(r),"Army date is accession, not an OSS appointment.",
               "index","army",*(("tate",) if r==20 else ()),context=("tech",))
    for who in ("yukio-tashiro","rudolf-tate"):
        amend("affiliations",f"{who}-occupation-b941",relationship_type="unknown",occupation=None,
              role_title="Attribution withdrawn",start_date=None,end_date=None,pre_oss_temporal_basis=OPEN,
              identity_confidence=CON,claim_confidence="low",publication_status="withheld_low_confidence",
              date_precision="No date attributed.",research_notes=DISPUTE)
        recite(f"occupation-{who}-b941",DISPUTE,"Not attributable to the indexed person.","index","army",
               claim_text=DISPUTE,claim_confidence="low",publication_status="withheld_low_confidence")
        recite(f"identity-{who}-b941",DISPUTE,"No accession date or prior role is transferred from the discrepant card.",
               "index","army",context=("tech",),claim_text=DISPUTE,claim_confidence=CON,publication_status=CON)
    for r in (3,4):
        recite(f"conflict-john-targakis-row{r}-b941",TARG,"The report documents wartime service, not prior employment or an indexed folder.","index","greek",
               context=("army",))
    amend("affiliations","ennio-tassinari-ori-b941",start_date=None,end_date=None,immediate_pre_oss=False,
          role_title="ORI formation and wartime participation",pre_oss_temporal_basis=OPEN,
          date_precision="ORI and OSS affiliations reported in 1943; precise sequence and tenure not established.",research_notes=ORI)
    recite("immediate-ennio-tassinari-ori-b941",ORI,"The institutional sources describe an overlapping wartime pathway, not a discrete last role.",
           "parri","anpi",context=("siusa","memoir"),claim_type="other_pre_oss_affiliation",
           claim_text="Ennio Tassinari participated in ORI formation and wartime work; the exact transition to OSS is not established.")
    amend("affiliations","solon-h-tate-us-army-b941",organization_name_as_found="U.S. Army",
          role_title="Army accession; later OSS Middle East service is separately attested",end_date=None,
          immediate_pre_oss=False,pre_oss_temporal_basis=EARLY,
          date_precision="Army accession October 1940; 1944 OSS order does not identify intervening duty.",research_notes=TATE2)
    recite("immediate-solon-h-tate-army-b941",TATE2,"An accession and a later wartime order do not bound an immediate prior posting.",
           "army","tate",context=("tech",),claim_type="other_pre_oss_affiliation",
           claim_text="The second Solon H. Tate filing is linked to a 1940 Army accession; the immediate posting before OSS is not established.")
    amend("affiliations","kurt-taub-us-army-b942",end_date=None,pre_oss_temporal_basis="probable_immediate",
          date_precision="Army entered in 1943; CIC and OSS sequence reported; transfer date unstated.",research_notes=TAU)
    recite("immediate-kurt-taub-army-b942",TAU,"Likely military pathway; individual orders and dates not established.","lukes","tul")
    amend("affiliations","kurt-taub-boston-upholstery-b942",start_date=None,end_date=None,pre_oss_temporal_basis="probable_immediate",
          date_precision="Reported after arrival in the U.S. and before Army service in 1943; work dates unknown.",research_notes=TAU)
    recite("last-civilian-kurt-taub-b942",TAU,"Later pre-Army employment is described without a named firm or a termination date.",
           "tul",context=("lukes",))
    amend("affiliations","kurt-taub-schenker-b942",end_date=None,date_precision="Employment reported from 1926; departure date unverified.",research_notes=TAU)
    recite("earlier-kurt-taub-schenker-b942",TAU,"Job found in Prague in 1926; flight chronology does not date the job's end.",
           "lukes","tul")
    amend("affiliations","edmond-taylor-chicago-tribune-b942",
          date_precision="Tribune work from 1928 in finding aid; Paris bureau leadership 1933–40 in 1940 journal biography.",research_notes=TAY)
    recite("earlier-edmond-taylor-tribune-b942",TAY,"1940 ends the documented Paris bureau leadership; no final civilian job is established.",
           "washu","poq","time")
    amend("affiliations","edmond-taylor-coi-b942",research_notes=TAY)
    recite("immediate-edmond-taylor-coi-b942",TAY,"COI precedes OSS; summer 1941 speaking work need not be paid or precede COI.",
           "washu",context=("time","turner","know"))

    for r, u, a in zip(ROWS,b["person_updates"],b["research_attempts"],strict=True):
        name,_,_,_,status,note,_ = ROWS[r]
        priority, = db.execute("SELECT archival_review_priority FROM person_entities WHERE person_id=?",(u["person_id"],)).fetchone()
        u["archival_review_priority"] = "high" if r in {3,4,12,15,18,19,26,27} else priority
        if r in {26,27}:
            b["claims"].append(dict(key=P+f"tausig-disambiguation-{r}",person_id=u["person_id"],claim_type="identity",
                claim_text="The John Geyer Tausig candidate cannot be independently linked to this indexed filing.",
                evidence_paraphrase=TAUS,match_notes=TAUS,identity_match_assessment=TAUS,
                temporal_assessment="Prewar education and work are candidate evidence; OSS relationship is unknown.",
                source_quality=C,claim_confidence=CON,publication_status=CON,sources=cite("index",context=("cornell","tausig-obit"))))
        a.update(query_text=f'"{name}": Box 766 p. 461/{r}; original index, bounded Army comparisons, and cited sources.',
                 query_variant_type="box766_documentary_review",rejection_reasons=note,candidate_sources_rejected=int(status in {ID,CF}))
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
