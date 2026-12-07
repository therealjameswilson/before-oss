"""Box 730 documentary review: dated work, Allied assignments, and non-appointment cases."""

import argparse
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
from scripts.generate_batch1163_page253_documentary import result
from scripts.generate_batch1166_page256_documentary import assemble
from scripts.generate_batch1270_access_resolutions import index_doc
from scripts.generate_batch1276_box527_recheck import ARCHIVE, C, existing_org
from scripts.generate_batch1280_box541_recheck import ARMY_ID
from scripts.generate_batch1388_box652_closeout import EARLY, ENTRY, OPEN, RES
from scripts.generate_batch1433_box697_closeout import H, ID, OCC, U, load_old
from scripts.generate_batch1464_box728_closeout import prior_item

BOX, DATE, P = 730, "2026-12-06", "b1466-box730-"
OUT = ROOT / f"research/evidence-box730-closeout_batch-1466_{DATE}.json"
CONFLICT, PREWAR, TIME = "conflicting_sources","documented_prewar_employer_found","needs_temporal_review"
SOULIER = ("The distinctive surname, given-name variant, French sublieutenant grade and Sussex record support the "
           "match. His biographical account explicitly sequences Spahi service, BCRA assignment in London, then OSS "
           "attachment for Sussex. The exact transfer date is not stated.")
SOUSTELLE = ("The parliamentary and Académie biographies agree on the uncommon full name, ethnology career, "
             "teaching and Free French service. The 1937 appointment uses the Trocadéro museum's historical name; "
             "the later Musée de l'Homme name is not backdated. Neither source gives an OSS appointment.")
SOUTHWORTH = ("The unusual name, documented wartime information work and a scholarly account citing the OSS file "
              "support identity. The file account explicitly distinguishes recommendation, rejection and continuing "
              "OWI service. An index filing does not establish employment by OSS.")
CARDS = {
    1:("070543","138",ENTRY,"SORISI GENE",171,"Stock clerks","gene-sorisi",898),
    2:("160942","688",RES,"SORKIN ERWIN",174,"Occupations in mechanical treatment of metals, not elsewhere classified","erwin-sorkin",898),
    8:("061146","059",ENTRY,"SORRELS LYMAN F",None,None,None,898),
    9:("050440","000",ENTRY,"SORRESE HENRY",None,None,None,898),
    12:("150840","999",ENTRY,"SOTER THOMAS G",None,None,None,898),
    14:("111242","627",ENTRY,"SOTTILE EDMOND",173,"Occupations in fabrication of textile products, not elsewhere classified","edmond-sottile",898),
    33:("030341","105",ENTRY,"SOWLES LEWIS W",171,"Clerks, general office","lewis-w-sowles",899),
    36:("210943","736",ENTRY,"SPACK JOSEPH J",174,"Chauffeurs and drivers, bus, taxi, truck, and tractor","joseph-j-spack",899),
    37:("120243","316",ENTRY,"SPADE JOHN W",172,"Farm hands, general farms","john-w-spade",899),
}
DISPUTED = {(440,2)}
PADDED = {(439,r) for r in (9,11,13)}
SHARED = {(439,13),(440,2)}
MISSES = {(439,r) for r in (11,13,16,21,25)}
LITERAL = {(439,r):1 for r in (1,2,8,9,11,12,14,19,31,32,33,37)}|{(439,25):3,(439,36):2}
RANKS = {10:"Lt",14:"T/4",15:"Maj",16:"1st Sgt",17:"Capt",18:"S/Lt",31:"MAJ"}
NOTES = {4:"Norwegi",15:"French",18:"French",24:"Fr. Civili"}
VARIANTS = {4:["Rolf Sørlie"],15:["Frédéric Henri Charles Souard"],18:["Georges Emmanuel Antoine Soulier"],
            23:["Jacques Émile Yves Soustelle"],28:["Herbert Rutledge Southworth"]}
EXTRA = {4:("tekna","nia"),11:("soskice","soskice-memorial"),15:("shd","cmh"),
         18:("sussex","soulier-report"),19:("elia",),23:("academy","parlement"),
         28:("aha","faber","guardian","nara-fis","nara-owi"),35:("noite","diaries")}

# Display name, prior disposition, confidence, resulting disposition, review rationale, next evidence.
ROWS = {439:{
    1:("Gene Sorisi",OCC,H,OCC,"The nonshared exact field and name link the Army card; stock clerk is a category, not a named job or employer.","Find a period work reference and dated first posting."),
    2:("Erwin Sorkin",OCC,H,OCC,"The nonshared exact name and field link a reserve card. The broad metal-working category names no workplace and does not date active duty.","Find the plant and separate dated activation record."),
    3:("Mildred Sorkin",ARCHIVE,U,ARCHIVE,"The printed name alone does not support a shared identity or employer with any Sorkin.","Check signed full name and dated earlier work."),
    4:("Rolf Sorlie",OCC,H,OCC,"The printed Norwegian note and distinctive name accord with accounts of engineer Rolf Sørlie. His role does not identify an employer.","Check dated training and work records; do not infer a job at the operation's target."),
    5:("Morris B Soroka",ARCHIVE,U,ARCHIVE,"The name and initial were verified in print; no independently linked earlier work was established.","Find signed full name and a dated workplace."),
    7:("Steve S Sorota",ARCHIVE,"ambiguous",ID,"The separate Stephen S Sorota in Box 729 has a tentative coaching biography. The Steve filing has no independently corroborated bridge to it.","Compare original signatures and dated service; keep both filings separate."),
    8:("Lyman F Sorrels",ARCHIVE,H,ARCHIVE,"The nonshared matching Army card dates to November 1946, after OSS dissolved. It does not establish a prior occupation or posting.","Find wartime rather than later Army records."),
    9:("Henry Sorrese",ARCHIVE,U,ID,"The name agrees on a padded comparison-only lead, not a verified original field; no independent second identifier supports attribution.","Read the original field and independently confirm identity."),
    10:("Victor L Soskice",ARCHIVE,"ambiguous",ID,"The printed L differs from the identified Victor A filing. Rank and surname do not resolve the different middle initial.","Compare both original signed jackets with named school and service records."),
    11:("Victor A Soskice",ARCHIVE,H,ARCHIVE,"The distinct name, wartime memorial and biographical sources match Victor Andrew Soskice. The padded Army-field comparison missed.","Find the dated Georgetown enrollment and signed first service appointment; do not link the L filing."),
    12:("Thomas G Soter",ARCHIVE,H,ARCHIVE,"The nonshared exact Army field and full indexed name date Army intake in August 1940. Code 999 does not identify a civilian occupation.","Find the initial Army posting and a named civilian work record."),
    13:("Alexander J Soto",CONFLICT,"conflicting",CONFLICT,"The shared field remains a conflict; a padded comparison missed and does not resolve the other named filing.","Verify signed evidence for each person before attributing an occupation."),
    14:("Edmond Sottile",OCC,H,OCC,"The matching nonshared Army field and name support the textile-fabrication code, not a textile company.","Find a dated work-history reference and initial assignment."),
    15:("Frederic Souard",ARCHIVE,H,ARCHIVE,"The French grade, defense-archive name and U.S. Army history support Frédéric Henri Charles Souard; wartime posts are not a dated OSS transfer.","Check last French posting and whether the OSS jacket records an attachment."),
    16:("Romeo A Soucy",ARCHIVE,U,ID,"The exact-field Army comparison missed; the printed grade alone supplies no earlier unit or work.","Verify signed field and earlier duty or employer."),
    17:("John I Soule",ARCHIVE,U,ARCHIVE,"The printed I and Capt do not identify a specific earlier employer or branch.","Check the full signed middle name and a second contemporary identifier."),
    18:("George Soulier",ARCHIVE,H,TIME,SOULIER,"Retrieve dated French posting and OSS detachment orders; no civilian employer established."),
    19:("Thomas P Soullas",ARCHIVE,H,ARCHIVE,"The Greek archive's named wartime source corroborates this filing, not the single Army-name lead or pre-service employer.","Find a signed earlier service or appointment record and match a second field."),
    20:("Bohuslav Soumar",ARCHIVE,"ambiguous",ID,"Earlier transliteration candidates lack a signed link to this name; the printed spelling is retained.","Seek original signature, nationality context and a dated earlier assignment."),
    21:("Robert W Sours",ARCHIVE,U,ID,"The eligible exact field missed. This is Sours as printed, not an adjacent Sorenson.","Check the original field and independently document identity."),
    22:("Mary Sousa",ARCHIVE,U,ARCHIVE,"No name-only candidate reliably identifies earlier employment for this filing.","Find signed full name and corroborating period work reference."),
    23:("Jacques Soustelle",PREWAR,H,PREWAR,SOUSTELLE,"Find the appointment orders and track earlier roles independently of the OSS index association."),
    24:("M J Soustelle",ARCHIVE,U,ARCHIVE,"The two initials and French civilian note do not connect this record to Jacques Soustelle or establish a prior employer.","Read the original signed full name and appointment."),
    25:("James R Southern",ARCHIVE,U,ID,"The exact field missed and three literal Army leads do not resolve the common-name identity.","Check original field and two period identifiers."),
    26:("Richard Southgate",ARCHIVE,U,ARCHIVE,"Neither the earlier candidates nor the bounded literal scan supplies a dated independent work link.","Corroborate signed name and earlier organization."),
    27:("Faye F Southworth",ARCHIVE,U,ARCHIVE,"The surname does not connect this filing to Herbert Southworth or to any named employer.","Find original signed name and dated work reference."),
    28:("Herbert Southworth",PREWAR,H,PREWAR,SOUTHWORTH,"Seek the original application and dated government appointment; distinguish SIB, other paid research, FIS and OWI."),
    29:("Irene Souza",ARCHIVE,U,ARCHIVE,"No independent period record safely identifies this filing's earlier employer.","Verify signed middle name and a culturally or geographically specific period record."),
    30:("Katherine F Souza",ARCHIVE,U,ARCHIVE,"The middle initial and surname alone do not connect any earlier work to this filing.","Check signed full name and a dated employer or appointment."),
    31:("Pedro M Souza",ARCHIVE,U,ID,"The literal Army lead supplies no independent link to the printed major's rank or identity.","Verify country, service and signed full name before attributing a unit."),
    32:("Karel Sovak",ARCHIVE,U,ID,"The single literal Army lead does not resolve the indexed spelling or earlier employer.","Confirm original spelling and corroborating signed period evidence."),
    33:("Lewis W Sowles",OCC,H,OCC,"The matching nonshared field establishes March 1941 Army intake; the clerical category names no employer.","Find employment reference and initial Army posting."),
    34:("Santino R Sozio",ARCHIVE,U,ARCHIVE,"An independently matched dated workplace or earlier posting has not been established.","Check signed middle name and corroborated period duty or work."),
    35:("Katherine H Spaatz",TIME,H,TIME,"The period newspaper and later Air University source support identity and Red Cross context, but do not establish hire, Red Cross dates relative to OSS, or an earlier employer.","Locate dated Red Cross records and the OSS jacket without using family employment as evidence."),
    36:("Joseph J Spack",OCC,H,OCC,"The nonshared exact field and name distinguish the indexed Army intake from the other literal lead. The broad driver category does not establish a specific vehicle or employer.","Check a signed work history and first duty record."),
    37:("John W Spade",OCC,H,OCC,"The exact matching nonshared field documents intake and a broad farm labor category, not a particular farm or occupation interval.","Find a dated, independently corroborated farm or assignment record."),
},440:{
    1:("Mildred S Spanum",ARCHIVE,U,ARCHIVE,"The printed Spanum spelling is retained. The bounded scan does not support substituting Spanos or another spelling.","Verify a signed name and dated record before considering variants."),
    2:("George Spardo",CONFLICT,"conflicting",CONFLICT,"The shared field for Spardo and Spadero yields a different Army name. Neither the different record nor its work is attributed.","Compare signed Spardo and Spadero jackets independently before linking any variant."),
    3:("Giorgio Spardo",ARCHIVE,U,ID,"No signed link permits equating Giorgio with George or the nearby Spadero filing.","Compare the signed languages, dates and work history before resolving possible variants."),
}}


def verify(db,archive):
    rows=db.execute("""SELECT s.source_page,s.source_row_number,p.display_name,coalesce(s.rank_raw,''),
        coalesce(s.notes_raw,''),s.archive_location,s.last_name,s.first_name,s.middle_name_or_initial,s.suffix,
        coalesce(s.serial_number_normalized,''),s.source_record_id,p.person_id FROM source_records s
        JOIN person_source_links l USING(source_record_id) JOIN person_entities p USING(person_id)
        WHERE s.box_number=? ORDER BY 1,2""",(BOX,)).fetchall()
    assert [tuple(v)[:6] for v in rows]==[(p,r,v[0],RANKS.get(r,"") if p==439 else "",
                  NOTES.get(r,"") if p==439 else "","230/86/41/02") for p,rs in ROWS.items() for r,v in rs.items()]
    ids,diag=plan(db,439,440,True)
    eligible={tuple(v[-2:]):tuple(v[:2]) for v in rows if tuple(v[-2:]) in diag}
    assert set(eligible.values())=={(439,r) for r in CARDS}|DISPUTED|MISSES
    for key,v in eligible.items():
        assert diag[key]["shared_identifier"]==(v in SHARED)
        assert diag[key]["comparison_basis"]==("seven_digit_zero_padded_lead" if v in PADDED else "exact_eight_digit")
    got={}
    for a in _verified_scan(archive,ids,ARMY_BULK_SHA256)[0]:
        if (v:=eligible.get((a.source_record_id,a.person_id))) is not None:
            assert v not in got
            got[v]=(a.alignment,a.card_layout)
            if v[0]==439:
                assert (a.entry_date_code,a.occupation_code,a.card_layout,a.army_name)==CARDS[v[1]][:4]
    assert got==({v:("name_conflict",ENTRY) for v in DISPUTED}|{(439,r):("name_agrees",d[2]) for r,d in CARDS.items()})
    counts={}
    for start in range(0,len(rows),12):
        probes={(p,r):NameProbe(tuple(_tokens(" ".join(filter(None,(s,f,m,z))))),v,True)
                for p,r,_,_,_,_,s,f,m,z,v,_,_ in rows[start:start+12]}
        counts.update({k:(len(h.leads),h.saturated) for k,h in scan_name_leads_bounded(archive,probes).items()
                       if h.leads or h.saturated})
    assert counts=={v:(n,False) for v,n in LITERAL.items()}


SOURCES = {
    "tekna":"tekna-rolf-sorlie-b898","nia":"nia-rolf-sorlie-b898",
    "soskice":"tribune-soskice-two-b898","soskice-memorial":"us-war-memorials-soskice-b898",
    "shd":"shd-souard-b898","cmh":"cmh-souard-b898","soulier-report":"cnd-soulier-b898",
    "elia":"elia-soullas-b898","academy":"academie-soustelle-b898",
    "aha":"aha-southworth-b899","faber":"faber-southworth-b899",
    "noite":"a-noite-spaatz-b899","diaries":"air-university-spaatz-b899",
}
ORG = {
    "army":ARMY_ID,"texas-tech":"c594dce9-d761-51ed-8083-0d2e47b3bd45",
    "loc":"11a2ad2b-e917-5a2a-abe3-9c391b43a51a","sib":"e84406a0-77fa-5078-b4b4-8d0e31ac6bc2",
    "fis":"80673d7f-1048-5e23-b526-3377e0cb13f2","owi":"c48b74b9-1a67-5480-bb47-8dd73d10abf4",
    "musee":"a4e64f13-1519-51e7-836c-1f7870958b4f","college":"548c9e8a-b7ca-5423-b6c2-153228c1e5c2",
    "ecole":"38bf4aa8-375c-59c8-8cab-9732e70a6fd6",
}


def docs(old,page,prefix):
    idx,army,tech,codes=official()
    out=[dict(index_doc(idx,prefix,page,min(ROWS[page]),BOX),locator=
              ("Printed p. 439, rows 1–5 and 7–37" if page==439 else "Printed p. 440, rows 1–3")+"; protected fields withheld"),
         dict(army,key=prefix+"army",locator="Box 730 protected-field and bounded literal comparisons; protected fields withheld")]
    if page==440:
        return out
    out.append(dict(tech,key=prefix+"tech",locator="PDF images 44–46; enlistment and reserve layouts"))
    out.extend(dict(codes,key=prefix+f"code{n}",stable_url=codes["stable_url"]+f"#page={n}",
                    locator=f"PDF image {n}; historical Army civilian classification") for n in (171,172,173,174))
    out.extend(dict(prior_item(old,"sources",key),key=prefix+k) for k,key in SOURCES.items())
    for k,url,title,author,publisher,date,loc,grade in (
        ("sussex","https://www.plan-sussex-1944.net/fr/biographies/soulier.htm","Georges, Emmanuel, Antoine Soulier — Biographie",
         None,"Plan Sussex 1943–1944 historical project",None,"Opening biography; enlistment at Tlemcen, BCRA appointment and subsequent OSS detachment",B),
        ("parlement","https://www2.assemblee-nationale.fr/sycomore/fiche/6892?legislature=46",
         "Jacques, Émile, Yves Soustelle: parliamentary biography",None,"Assemblée nationale",None,
         "Biography; 1937 Trocadéro appointment and subsequent teaching at Collège de France",B),
        ("guardian","https://www.theguardian.com/news/1999/nov/09/guardianobituaries","Herbert Southworth",
         "Paul Preston","The Guardian","1999-11-09","Prewar work and document-department employment at the Library of Congress",C),
        ("nara-fis","https://www.archives.gov/research/military/ww2/oss/timeline","OSS timeline",None,
         "National Archives and Records Administration",None,"1940–1941 section; institutional formation of COI and its Foreign Information Service",A),
        ("nara-owi","https://www.archives.gov/research/holocaust/finding-aid/civilian/rg-208.html","Civilian Agency Records RG 208",None,
         "National Archives and Records Administration",None,"RG 208, Overseas Operations Branch; 1942 succession to the Foreign Information Service",A),
    ):
        out.append(source(prefix+k,url,title,author,publisher,date,loc,grade))
    return out


def organizations(db,prefix,page):
    if page==440:
        return []
    return [existing_org(db,prefix+k,oid) for k,oid in ORG.items()]+[
        dict(key=prefix+"spahis",canonical_name="2e régiment de spahis algériens",
             historical_name="2e Régiment de Spahis Algériens",aliases=["2e RSA","2nd Algerian Spahi Regiment"],
             organization_type="French cavalry regiment",sector="military",country="Algeria",city="Tlemcen",
             normalization_notes="Tlemcen is the enlistment location in the source, not an assertion about the regiment's entire history."),
        dict(key=prefix+"bcra-london",canonical_name="Bureau central de renseignements et d’action (London)",
             historical_name="B.C.R.A.",aliases=["BCRA (London)"],organization_type="Free French government service",
             sector="federal_government",country="United Kingdom",city="London",
             normalization_notes="The biography places this posting in London; do not merge it with the separately catalogued Algiers office."),
        dict(key=prefix+"trocadero",canonical_name="Musée d’ethnographie du Trocadéro",
             historical_name="Musée d'ethnographie du Trocadéro",aliases=["Trocadéro Ethnographic Museum"],
             organization_type="museum",sector="academia_and_research",country="France",city="Paris",
             successor_organization_id=ORG["musee"],
             normalization_notes="Historical museum name used for the 1937 appointment; the parliamentary biography identifies the Musée de l'Homme as its successor."),
    ]


def roles(page,r):
    if page!=439:
        return []
    if r==18:
        return [
            result("spahis","2e Régiment de Spahis Algériens","Enlisted in the 2nd Algerian Spahi Regiment","military_assignment","high",B,
                   "Enlistment dated; end not exactly dated",EARLY,
                   "The biographical account dates Soulier's enlistment at Tlemcen to 14 March 1941.",
                   "This earlier French posting preceded the London BCRA assignment and later OSS attachment.",
                   ("sussex",),("soulier-report",),start="1941-03-14",location=("Tlemcen",None,"Algeria")),
            result("bcra-london","B.C.R.A.","French sublieutenant assigned to BCRA in London","military_assignment","high",B,
                   "Explicit sequence; effective transfer date unknown","explicit_immediate",
                   "The biography puts Soulier in the BCRA in London before his detachment to OSS for Sussex.",
                   "The account identifies the predecessor, not the dated transfer order or a civilian employer.",
                   ("sussex",),("soulier-report",),location=("London",None,"United Kingdom"),immediate=True),
        ]
    if r==23:
        return [result("trocadero","Musée d'ethnographie du Trocadéro","Deputy director","employment","high",B,
                       "Appointment year documented; end not stated",EARLY,
                       "The parliamentary biography dates Soustelle's deputy directorship at the Trocadéro museum to 1937.",
                       "The museum name is as of the appointment; the end of tenure and any OSS appointment are not dated.",
                       ("parlement",),("academy",),start="1937",location=("Paris",None,"France"))]
    if r==28:
        return [
            result("texas-tech","Texas Technological College","College library worker","employment","high",C,
                   "Student employment before departing for Washington in 1934",EARLY,
                   "The AHA biography identifies paid work in the Texas Technological College library while Southworth studied there.",
                   "Distinct from the later Library of Congress position; no precise hire or departure dates are given.",
                   ("aha",),("guardian",),location=("Lubbock","Texas","United States")),
            result(None,None,"Copper mine worker","employment","medium",C,
                   "Before unemployment following the 1929 price collapse; mine and job dates unnamed",EARLY,
                   "The AHA account places Southworth at an unnamed copper mine in Morenci, Arizona.",
                   "Neither the mine operator nor a particular job title is established.",
                   ("aha",),("guardian",),location=("Morenci","Arizona","United States"),field="unnamed"),
            result(None,"Jay Allen","Researcher hired by journalist Jay Allen","employment","medium",C,
                   "Reported in the late-1930s research chronology; contract dates not established",EARLY,
                   "Faber reports that Jay Allen hired Southworth as a researcher for his work on the Spanish Civil War.",
                   "This paid work is distinct from publishing reviews and from the Spanish Information Bureau. No organization or exact dates are inferred.",
                   ("faber",)),
        ]
    if r not in CARDS or r in {8,9}:
        return []
    raw,_,layout,*_=CARDS[r]
    when=historical_entry_date(raw)
    reserve=layout==RES
    return [result("army","U.S. Army","Enlisted reserve record; activation not established" if reserve else "Army intake; first posting not established",
                   "military_assignment","high",A,"Dated military record only",EARLY if r in {12,33} else OPEN,
                   f"The matched Army card records {'a reserve event' if reserve else 'intake'} on {when}.",
                   "The card does not date an active-duty posting or OSS entry." if reserve else
                   "This intake date does not establish the first posting or OSS entry.",
                   ("army","tech"),start=when)]


def revise(b,old,prefix):
    def add(table,key,**edits):
        b[table].append(dict(prior_item(old,table,key),**edits))
    def links(*keys):
        return [dict(source_key=prefix+k) for k in keys]
    for r,(raw,_,layout,_,page,label,name,batch) in CARDS.items():
        if not label:
            continue
        when=historical_entry_date(raw)
        why=ROWS[439][r][4]
        timing=(f"The {when} date belongs to the Army {'reserve' if layout==RES else 'intake'} card. It does not "
                "date civilian employment, establish an employer, or identify the OSS predecessor.")
        add("affiliations",f"{name}-occupation-b{batch}",occupation=label,role_title=label,start_date=None,end_date=None,
            immediate_pre_oss=False,last_civilian_pre_service=False,pre_oss_temporal_basis=OPEN,
            research_notes=timing,date_precision=f"Army card dated {when}; civilian dates unknown")
        add("claims",f"occupation-{name}-b{batch}",claim_text=f"The {when} Army record gives the civilian category {label.lower()}.",
            evidence_excerpt=None,evidence_paraphrase=f"The reviewed Army card and classification support {label.lower()}; no employer is named.",
            identity_match_assessment=why,match_notes=why,temporal_assessment=timing,sources=links("army",f"code{page}"))
    for oldkey,neworg,role in (("musee","musee","deputy director"),("college","college","lecturer"),("enfom","ecole","lecturer")):
        note="The institutional biography documents this pre-Free French role but does not supply precise tenure dates."
        if oldkey=="musee":
            note+=" The 1937 appointment at the Trocadéro predecessor is separately documented."
        add("affiliations",f"jacques-soustelle-{oldkey}-b898",organization_key=prefix+neworg,end_date=None,
            date_precision="Reported before the Free French period; dates not established",research_notes=note)
        add("claims",f"employer-jacques-soustelle-{oldkey}-b898",evidence_excerpt=None,
            identity_match_assessment=SOUSTELLE,match_notes=SOUSTELLE,
            temporal_assessment=note,sources=links("academy",*(("parlement",) if oldkey!="enfom" else ())))
    timing="Biographical sources describe work in the Library of Congress document department; the exact starting day and departure day are not stated."
    add("affiliations","herbert-southworth-loc-b899",organization_key=prefix+"loc",role_title="Library employee, document department",
        research_notes=timing)
    add("claims","employer-herbert-southworth-loc-b899",
        claim_text="Southworth worked in the document department of the Library of Congress before joining the Spanish Information Bureau.",
        evidence_excerpt=None,evidence_paraphrase=timing,identity_match_assessment=SOUTHWORTH,match_notes=SOUTHWORTH,
        temporal_assessment=timing,sources=links("aha","guardian","faber"))
    timing=("Faber dates the Spanish Information Bureau job from February 1938 to February 1939 and also reports "
            "separate paid research for Jay Allen. The latter dates are not established, so neither can be ranked as the last civilian employer.")
    add("affiliations","herbert-southworth-sib-b899",organization_key=prefix+"sib",last_civilian_pre_service=False,
        pre_oss_temporal_basis=EARLY,research_notes=timing)
    add("claims","last-civilian-herbert-southworth-sib-b899",claim_type="other_pre_oss_affiliation",
        claim_text="Southworth worked for the Spanish Information Bureau from February 1938 to February 1939; his last civilian employer is not established.",
        evidence_excerpt=None,evidence_paraphrase=timing,identity_match_assessment=SOUTHWORTH,match_notes=SOUTHWORTH,
        temporal_assessment=timing,sources=links("faber","aha"))
    timing=("Faber reports a return to government work in September 1939 and names FIS, but NARA dates the COI "
            "Foreign Information Service to 1941. The timing and institutional home of any earlier government "
            "work are undetermined. FIS functions moved into OWI in June 1942.")
    add("affiliations","herbert-southworth-fis-b899",organization_key=prefix+"fis",start_date=None,end_date=None,
        claim_confidence="medium",publication_status="publish_qualified",pre_oss_temporal_basis=OPEN,
        date_precision="Reported FIS work; the published starting date predates the agency",research_notes=timing)
    add("claims","government-herbert-southworth-fis-b899",
        claim_text="Faber identifies Southworth as an Iberian specialist with FIS; his appointment date is unresolved.",
        evidence_excerpt=None,evidence_paraphrase=timing,identity_match_assessment=SOUTHWORTH,match_notes=SOUTHWORTH,
        temporal_assessment=timing,claim_confidence="medium",publication_status="publish_qualified",
        sources=links("faber","nara-fis","nara-owi"))
    timing=("The archival study describes OWI work and an unsuccessful June 1942 OSS application. "
            "The application is not an appointment or transfer, and the date of his OWI appointment is not documented here.")
    add("affiliations","herbert-southworth-owi-b899",organization_key=prefix+"owi",start_date=None,end_date=None,
        immediate_pre_oss=False,pre_oss_temporal_basis=OPEN,date_precision="Wartime OWI work; precise appointment date not given",research_notes=timing)
    add("claims","immediate-herbert-southworth-owi-b899",claim_type="other_pre_oss_affiliation",
        claim_text="Southworth worked for OWI and was recommended for OSS, but the reported OSS application was not accepted.",
        evidence_excerpt=None,evidence_paraphrase=timing,identity_match_assessment=SOUTHWORTH,match_notes=SOUTHWORTH,
        temporal_assessment=timing,sources=links("faber","aha","nara-owi"))


def build(db,archive,started,completed):
    if datetime.fromisoformat(started)>datetime.fromisoformat(completed):
        raise ValueError("Review completion precedes start.")
    db.row_factory=sqlite3.Row
    verify(db,archive)
    old=[load_old(n) for n in ("evidence-page439-sorisi-to-soustelle-review_batch-898_2026-10-25.json",
                              "evidence-page439-soustelle-to-spanos-review_batch-899_2026-10-25.json")]
    merged=None
    for page,rs in ROWS.items():
        prefix=P+str(page)+"-"
        cases={r:(name,BOX,prior,1,identity,status,VARIANTS.get(r) if page==439 else None,why,f"Box {BOX}: {follow}",
                  ("army",*(EXTRA.get(r,()) if page==439 else ())),roles(page,r))
               for r,(name,prior,identity,status,why,follow) in rs.items()}
        b=assemble(db,started,completed,docs(old,page,prefix),organizations(db,prefix,page),
                   cases,prefix=prefix,reviewer="Before OSS: Box 730 documentary and chronology review",
                   page=page,access_date=DATE)
        for r,u,a in zip(cases,b["person_updates"],b["research_attempts"],strict=True):
            name,_,_,_,why,_=rs[r]
            v=(page,r)
            a.update(query_variant_type="box730_documentary_review",
                     query_text=f'"{name}": printed filing, bounded protected-field and literal Army comparisons and earlier chronology.',
                     rejection_reasons=why,
                     candidate_sources_rejected=max(0,LITERAL.get(v,0)-int(page==439 and r in CARDS and v not in PADDED))+int(v in DISPUTED))
            priority,=db.execute("SELECT archival_review_priority FROM person_entities WHERE person_id=?",(u["person_id"],)).fetchone()
            if priority:
                u["archival_review_priority"]=priority
        if page==439:
            revise(b,old,prefix)
        if merged is None:
            merged=b
        else:
            for key in ("sources","organizations","affiliations","claims","person_updates","research_attempts"):
                merged[key].extend(b[key])
    return merged


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    for field,kind in (("database",Path),("army-zip",Path),("started",str),("completed",str)):
        parser.add_argument("--"+field,type=kind,required=True)
    args=parser.parse_args()
    with closing(sqlite3.connect(args.database.resolve().as_uri()+"?mode=ro&immutable=1",uri=True)) as db:
        bundle=build(db,args.army_zip,args.started,args.completed)
    EvidenceBundle.model_validate(bundle)
    OUT.write_text(json.dumps(bundle,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
