"""Review Box 747 without transferring occupations or careers between filings."""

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
from scripts.generate_batch1138_page228_army import C
from scripts.generate_batch1163_page253_documentary import result
from scripts.generate_batch1166_page256_documentary import assemble
from scripts.generate_batch1270_access_resolutions import index_doc
from scripts.generate_batch1276_box527_recheck import ARCHIVE, existing_org
from scripts.generate_batch1280_box541_recheck import ARMY_ID
from scripts.generate_batch1388_box652_closeout import EARLY, ENTRY, OPEN
from scripts.generate_batch1433_box697_closeout import AMB, H, ID, OCC, POSS, U, load_old
from scripts.generate_batch1464_box728_closeout import prior_item

BOX, PAGE, DATE, P = 747, 449, "2026-12-07", "b1483-box747-p449-"
OUT = ROOT / f"research/evidence-box747-closeout_batch-1483_{DATE}.json"
OLD = ("evidence-page449-stewart-to-stiefel-review_batch-917_2026-10-26.json",
       "evidence-page449-sties-to-stiteler-review_batch-918_2026-10-26.json")
TEMP, CONFLICT = "needs_temporal_review", "conflicting_sources"
OSWALD = ("The distinctive name and the reported 1945 transfer connect the MIT mechanical-engineering graduate to "
          "OSS. A May 1943 military news dispatch separately identifies Captain Oswald Stewart in India, consistent with "
          "the obituary's theater. MIT verifies the class year. The protected officer field is not independently verified.")
STEWEN = ("The Finnish military history names Martin Kasimir Stewen and his prewar War College appointment. Lund and "
          "the War Department's 1946 SSU report identify the Finnish military attaché in Stockholm. A US intelligence "
          "report discussing him does not establish employment or identify his unnumbered index dossier.")
ODDBERG = ("Bolland's printed selection roster names Oddberg Stiansen and matches the protected field; the Norwegian "
           "operational roster independently supplies the middle initial and later T/5 grade. This is stronger than "
           "the unsuccessful exact search in the Army enlistment card data.")
KAREL = ("The two printed index filings have different fields. Both literal probes returned the same 1944 Army lead, "
         "which does not match the searchable protected field. The heritage institute establishes a wartime American "
         "officer of this name, but neither assigns him to a particular filing nor places him on the family firm's payroll.")
ERNEST = ("The court-hosted exhibit and German biography establish a strong insurance-law candidate, but do not link "
          "the indexed number or distinguish the two Ernest C. Stiefel dossiers. No Army exact match was recovered. "
          "No candidate assignment is transferred from one row to the other.")

# Printed name, prior identity/status/attempt, adjudication, evidence summary, next action.
ROWS = {
    7:("Mary Stewart",U,ARCHIVE,1,U,ID,
       "The bare index name has no second identifying field. A documented OSS employee with the same maiden name is a plausible lead, not an index match.",
       "Seek the signed application and first OSS appointment, then compare the candidate's graduation year and posting before assigning any college or work."),
    8:("Oswald Stewart",H,ARCHIVE,1,H,TEMP,OSWALD,
       "Find the 1945 transfer order and final Army unit. Seek a dated record for the weather-balloon employer, currently unnamed and undated."),
    9:("Susan S Stewart",U,ARCHIVE,1,U,ARCHIVE,
       "The literal Army and initialized wartime searches did not connect an earlier position to this filing.",
       "Obtain the signed middle name and earliest appointment and compare any contemporary work reference."),
    10:("William D Stewart",H,OCC,1,H,OCC,
        "One exact nonshared match dates intake among 39 literal cards. The general farmer category names no farm or employer and does not establish self-employment.",
        "Check the signed work statement, then identify the workplace and the first Army posting."),
    11:("William R Stewart",U,ARCHIVE,1,U,ID,
        "The literal-name search exceeded its cap. No local source ties an earlier job to this unnumbered OSS filing.",
        "Use the signed full middle name, unit or posting, and dated employment to narrow the common-name pool."),
    12:("Martin K Stewen",H,ARCHIVE,1,POSS,ID,STEWEN,
        "Find the original file to verify that the Finnish officer is the indexed person and distinguish liaison or reporting from OSS employment."),
    13:("Constantine Stiakakis",H,ARCHIVE,1,H,ARCHIVE,
        "The named Greek Operational Group memorial corroborates the distinctive index name. Its unit-wide recruitment account is not an individual posting order.",
        "Find signed transfer or 122nd Infantry Battalion muster entries and record the last assignment and any civilian position separately."),
    14:("Oddberg P Stiansen",H,ARCHIVE,1,H,TEMP,ODDBERG,
        "Find the person-specific 99th Infantry Battalion muster or OSS transfer order and independently identify any pre-service work."),
    15:("Karel C Stiassni",AMB,ARCHIVE,1,AMB,ID,KAREL,
        "Request both numbered files and compare any signed names, biographical summary and Army commission orders."),
    16:("Karel C Stiassni",AMB,ARCHIVE,1,AMB,ID,KAREL,
        "Request both files; check whether separate appointment and enlisted records explain the forms rather than assuming one person."),
    17:("Betty A Stich",U,ARCHIVE,1,U,ARCHIVE,
        "The initialized literal and period work searches supplied no corroborating dossier marker.",
        "Find the signed full name and original civilian or government application and compare a dated workplace."),
    18:("Shirlene J Stich",U,ARCHIVE,1,U,ARCHIVE,
        "The distinctive spelling did not yield a filing-specific wartime assignment or earlier job. No variant spelling is promoted.",
        "Verify the full spelling in signed personnel papers before following candidate directories or school records."),
    19:("Howard L Stickney",U,ARCHIVE,1,U,ARCHIVE,
        "Period military and employment discovery did not confirm the initialized name with a specific unit or dated workplace.",
        "Seek a signed middle name and wartime posting rather than matching a name from a military roster without corroboration."),
    20:("Ernest C Stiefel",AMB,ARCHIVE,1,AMB,ID,ERNEST,
        "Locate the numbered dossier's orders and prior work statement; compare the agency's contemporary title and dates."),
    21:("Ernest C Stiefel",AMB,ARCHIVE,1,AMB,ID,ERNEST,
        "Use the signed identity and work chronology to distinguish the unnumbered dossier from its numbered neighbor."),
    22:("Rudolph C Stiefel",U,ARCHIVE,1,U,ID,
        "One literal February 1941 Army lead exists, but the original longer protected field cannot establish a match.",
        "Reread the field in the actual personnel file and compare a second independent period feature before assigning the intake or occupation."),
    23:("Sidney G Stiefel",U,ARCHIVE,1,U,ARCHIVE,
        "The bounded literal and zero-padded comparisons missed. Similar independently documented surnames do not identify Sidney G.",
        "Look for the original signed name and protected field plus a dated work reference or service assignment."),
    24:("Bernard J Sties",H,OCC,3,H,OCC,
        "The exact nonshared card adds Jr. and dates the May 1941 intake. The general-office classification identifies no office, employer or departure.",
        "Find period work evidence with the recorded suffix and separate Army orders that date the first posting."),
    26:("Gus Stikas",H,OCC,2,H,OCC,
        "The matched 1943 card includes J. Its sailors and deckhands category gives no ship, mariner status or employer. Later court records do not establish a wartime link.",
        "Find a dated pre-service shipping, employment or first posting record under the matched initialized name."),
    27:("Lois Stiles",U,ARCHIVE,2,U,ARCHIVE,
        "The unnumbered name lacks a dated work or service match. Similar wartime listings cannot supply a middle name or institutional relationship.",
        "Find signed identity and a contemporary work or appointment record."),
    28:("Ralph S Stillman",U,ARCHIVE,2,U,ID,
        "Later banking material uses the same initialized name but supplies no pre-OSS or file-specific evidence.",
        "Corroborate a signed full name and wartime chronology before attributing any financial institution."),
    29:("William R Stillman",H,OCC,2,H,OCC,
        "Both literal and protected comparisons identify the January 1941 intake. The architecture category identifies neither a firm nor independent practice.",
        "Check signed employment history and period professional directories, then obtain the first posted assignment."),
    30:("Marjorie Stillwell",U,ARCHIVE,2,U,ARCHIVE,
        "A same-name Canadian work history concerns a child during the OSS period; no independently matched period employer was located for the indexed person.",
        "Recover the signed full name and review the original application for both prior work and first OSS assignment."),
    31:("Robert E Stillwell","conflicting",CONFLICT,2,"conflicting",CONFLICT,
        "The protected match carries single-L Stilwell. A separate literal two-L record is not the protected match. The index spelling is preserved and neither Army record is assigned.",
        "Compare the original signed name and service field, then check unit, geography and dates before assigning a civilian code or Army entry."),
}
PINS={10:("280442","306"),24:("010541","105"),26:("010543","948"),29:("270141","003")}
MISS={14,15,20,23}
OCCS={10:("william-d-stewart",917),24:("bernard-j-sties",918),26:("gus-stikas",918),29:("william-r-stillman",918)}
REFERENCES={7:("mary-obit","swarthmore"),8:("oswald-obit","mit","citizen"),
            12:("finland","lund","pajunen","ssu-stewen"),13:("greek-memorial",),
            14:("bolland","vesterheim","norso"),15:("npu",),16:("npu",),20:("stiefel-panel","ndb"),
            21:("stiefel-panel","ndb"),26:("stikas-later",),28:("stillman-later",),30:("stillwell-namesake",)}


def verify(db, archive):
    rows=db.execute("""SELECT s.source_row_number,p.display_name,coalesce(s.rank_raw,''),coalesce(s.notes_raw,''),
        s.archive_location,s.source_record_id,p.person_id,p.identity_status,s.last_name,s.first_name,
        s.middle_name_or_initial,s.suffix,coalesce(s.serial_number_normalized,'')
        FROM source_records s JOIN person_source_links l USING(source_record_id)
        JOIN person_entities p USING(person_id) WHERE s.source_page=? AND s.box_number=? ORDER BY 1""",(PAGE,BOX)).fetchall()
    assert [x[:5] for x in rows] == [(r,v[0],"T/5" if r==13 else "","","230/86/41/04") for r,v in ROWS.items()]
    assert len({x[6] for x in rows}) == len(rows) == 24 and all(x[7]==ROWS[x[0]][1] for x in rows)
    assert db.execute("SELECT box_number FROM source_records WHERE source_page=? AND source_row_number=25",(PAGE,)).fetchone()==(748,)
    fields={x[0]:x[12] for x in rows}
    assert all(fields[r] for r in (15,16,20)) and fields[15]!=fields[16] and not fields[21]
    plans,diag=plan(db,PAGE,PAGE,True)
    keys={x[5:7]:x[0] for x in rows}
    expected=set(PINS)|MISS|{31}
    assert {keys[k] for k in diag if k in keys}==expected
    assert all(not d["shared_identifier"] and d["comparison_basis"]==
               ("seven_digit_zero_padded_lead" if keys[k]==23 else "exact_eight_digit")
               for k,d in diag.items() if k in keys)
    selected={n:[x for x in group if (x.source_record_id,x.person_id) in keys] for n,group in plans.items()}
    found={}
    for c in _verified_scan(archive,{k:v for k,v in selected.items() if v},ARMY_BULK_SHA256)[0]:
        r=keys[c.source_record_id,c.person_id]
        assert r not in found and c.card_layout==ENTRY
        found[r]=(c.entry_date_code,c.occupation_code)
        assert c.alignment==("name_conflict" if r==31 else "name_agrees")
        if r in (24,26,31):
            assert c.army_name=={24:"STIES BERNARD J JR",26:"STIKAS GUS J",31:"STILWELL ROBERT E"}[r]
    assert found=={**PINS,31:("300742","099")}
    probes={str(x[0]):NameProbe(tuple(_tokens(" ".join(filter(None,x[8:12])))),x[12],True) for x in rows}
    hits=scan_name_leads_bounded(archive,probes)
    assert {int(r) for r,v in hits.items() if v.saturated}=={11}
    assert {int(r):len(v.leads) for r,v in hits.items() if v.leads}=={10:39,15:1,16:1,22:1,29:1,31:1}
    assert hits["15"].leads[0].entry_code==hits["16"].leads[0].entry_code=="260444"
    assert hits["15"].leads[0].digit_differences not in (None,0)
    assert hits["31"].leads[0].entry_code=="020840"
    aliases={n:tuple(q.split()) for n,q in (
        ("english","STIEFEL ERNEST"),("german","STIEFEL ERNST"),("alternate","STEEFEL ERNEST"),
        ("charles","STIASSNI CHARLES"),("stiasny","STIASNY CHARLES"))}
    assert all(not v.leads and not v.saturated for v in scan_name_leads_bounded(
        archive,{n:NameProbe(q,require_all_tokens=False) for n,q in aliases.items()}).values())


def documents(old):
    idx,army,tech,*_=official()
    docs=[dict(index_doc(idx,P,PAGE,7,BOX),locator="Printed p. 449 rows 7–24 and 26–31; row 25 belongs to Box 748"),
          dict(army,key=P+"army",locator="Box 747 exact, padded and literal name comparisons; protected values withheld"),
          dict(tech,key=P+"tech",locator="PDF images 44–46; meaning of Army intake and civilian occupation fields")]
    for short,old_key in (
        ("code917","army-codes-b917"),("oswald-obit","express-times-oswald-stewart-b917"),("mit","mit-alumni-oswald-stewart-b917"),
        ("finland","finland-ndu-stewen-b917"),("lund","lund-stewen-b917"),("greek-memorial","war-memorials-stiakakis-b917"),
        ("norso","ossog-stiansen-b917"),("vesterheim","vesterheim-stiansen-b917"),("npu","npu-karel-stiassni-b917"),
        ("stiefel-panel","us-court-ernst-stiefel-b917"),("ndb","deutsche-biographie-stiefel-b917"),("post","washington-post-stiefel-b917"),
    ):
        docs.append(dict(prior_item(old,"sources",old_key),key=P+short))
    docs.append(dict(prior_item(old,"sources","army-codes-b918"),key=P+"code918"))
    for short,url,title,author,repository,date,locator,quality in (
        ("mary-obit","https://www.legacy.com/us/obituaries/bostonglobe/name/mary-trageser-obituary?id=56187741",
         "Mary Stewart Trageser obituary",None,"The Boston Globe","2024",
         "Biography, Swarthmore graduation in 1943 followed by OSS work; indexed dossier not distinguished",C),
        ("swarthmore","https://magazine.swarthmore.edu/issue/winter-2025/",
         "Winter 2025: In Memoriam, Mary Stewart Trageser ’43",None,"Swarthmore College","2025",
         "Named alumni notice, English literature degree and OSS work; possible match only",B),
        ("citizen","https://downloads.densho.org/ddr-pc-15/ddr-pc-15-21-mezzanine-a0057d5a37.pdf#page=3",
         "Nisei Sergeant in India Wants First Crack at Japanese",None,"Pacific Citizen / Densho","1943-05-27",
         "PDF image 3; military news dispatch identifies Captain Oswald Stewart in India",C),
        ("pajunen","https://www.doria.fi/bitstream/handle/10024/175295/Simelius_Ven%C3%A4l%C3%A4inen%20taktiikka_sotataidon%20klassikko8_net%281%29.pdf?isAllowed=y&sequence=1#page=26",
         "Puna-armeijan taktiikka, Simeliuksen tuomio ja talvisodan todellisuus","Jussi Pajunen","National Defence University of Finland",
         "2019","PDF image 26, printed p. 21; thesis assessors and footnote 2 (Kansallisarkisto SKK-1:298)",B),
        ("ssu-stewen","https://www.cia.gov/readingroom/docs/ONODERA%2C%20MAKOTO%20201-0000047%20%20%20VOL.%202_0022.pdf#page=22",
         "War Department SSU report on Japanese military attachés in Stockholm and Helsinki","Strategic Services Unit, War Department",
         "CIA FOIA Electronic Reading Room","1946-09-30","Printed p. 22, § IV.2: identifies Colonel Stewen as Finnish military attaché; postwar interview, not an OSS hiring record",A),
        ("bolland","https://www.casematepublishers.com/9781636241210/among-the-firsts-lieutenant-colonel-gerhard-l-bollands-unconventional-war/",
         "Among the Firsts: Lieutenant Colonel Gerhard L. Bolland’s Unconventional War","Matthew T. Bolland",
         "Casemate Publishers","2022","ISBN 978-1-63624-121-0; pp. 104–108 (p. 107, named selection roster personally checked); protect roster identifiers",C),
        ("stikas-later","https://www.leagle.com/decision/198542763mdapp3641399",
         "Zazanis v. Gold Coast Mall, Inc.","Court of Special Appeals of Maryland","Maryland Appellate Reports / Leagle","1985-05-22",
         "63 Md. App. 364: namesake only; later civil case cannot identify a 1943 employer or ship",A),
        ("stillman-later","https://whorulesamerica.ucsc.edu/power/bohemian_grove_appendix.html",
         "Bohemian Grove: Appendix of Heavies","G. William Domhoff","University of California, Santa Cruz",
         None,"Ralph S. Stillman entry names a banking title without pre-OSS dates; lead not assigned",C),
        ("stillwell-namesake","https://www.collectionscanada.gc.ca/obj/thesescanada/vol2/002/MR80709.PDF#page=54",
         "We Had to Make a Life: Women in the Forest Industries",None,"Library and Archives Canada, Theses Canada",
         None,"Printed p. 45; same-name interview subject was born during the OSS period and is excluded",C),
    ):
        docs.append(source(P+short,url,title,author,repository,date,locator,quality))
    return docs


def organizations(db,old):
    orgs=[existing_org(db,P+short,oid) for short,oid in (
        ("army-org",ARMY_ID),("mit-org","c254b90a-52af-5598-a9f9-9ac1d4406f16"),
        ("finland-org","1d84ab6b-d293-50c8-bfc3-4122d0407cf9"),("99th","a520c0e7-81d8-5aea-90d7-ddb0b2ce5eff"),
    )]
    orgs.append(dict(prior_item(old,"organizations","board-economic-warfare-b917"),key=P+"bew"))
    orgs.append(dict(key=P+"war-college",canonical_name="Finnish War College",historical_name="Sotakorkeakoulu",
                     aliases=["Finnish Staff College"],organization_type="military staff college",sector="military",
                     country="Finland",normalization_notes="The 1939 source names Sotakorkeakoulu. The modern military university hosts the edition and is not the historical employer."))
    return orgs


def roles(r):
    if r in PINS:
        date=historical_entry_date(PINS[r][0])
        return [result("army-org","U.S. Army","Army intake; first posting not established","military_assignment","high",A,
                       "Dated Army intake record; first OSS appointment not stated",EARLY if date<"1942-06-13" else OPEN,
                       f"The matched Army card dates intake to {date}.",
                       "The recorded date is not the end of civilian work or the date of an OSS transfer.",
                       ("army","tech"),start=date)]
    if r==12:
        return [result("war-college","Sotakorkeakoulu","General tactics instructor","military_assignment","medium",B,
                       "Documented in 1939; term dates not supplied",EARLY,
                       "The Finnish military history identifies Lieutenant Colonel Martin Kasimir Stewen as a general tactics instructor at the War College in 1939.",
                       "The dated prewar assignment is documented for the likely candidate, not proved to be an immediate precursor to OSS.",
                       ("pajunen",),("ssu-stewen","lund"),location=(None,None,"Finland"))]
    if r==14:
        return [result("99th","99th Infantry Battalion (Separate)","Possible preceding Army battalion","military_assignment","medium",C,
                       "1943 OSS selection context; individual unit orders not yet inspected","probable_immediate",
                       "The selection roster names Stiansen among the soldiers sent onward to OSS training in an account of recruiting from the 99th Infantry Battalion.",
                       "The protected field matches. The account and the museum history support the 99th as likely, not a person-specific transfer or company assignment.",
                       ("bolland",),("vesterheim","norso"),immediate=True,location=(None,None,"United States"))]
    return []


def revise(bundle,old):
    def edit(table,key,**changes):
        bundle[table].append(dict(prior_item(old,table,key),**changes))

    def cite(*keys,context=()):
        return [dict(source_key=P+k) for k in keys]+[dict(source_key=P+k,support_type="context_only") for k in context]

    for r,(stem,batch) in OCCS.items():
        date=historical_entry_date(PINS[r][0])
        edit("affiliations",f"{stem}-occupation-b{batch}",relationship_type="unknown",end_date=None,
             pre_oss_temporal_basis=OPEN,date_precision=f"Recorded at Army intake {date}; civilian work dates unstated",
             research_notes=ROWS[r][6])
        edit("claims",f"occupation-{stem}-b{batch}",evidence_excerpt=None,
             temporal_assessment="The recorded date belongs to Army intake. It does not date the start or end of a civilian job or an OSS transfer.",
             sources=cite("army",f"code{batch}",context=("tech",)))
    edit("affiliations","oswald-stewart-army-anti-aircraft-b917",organization_key=P+"army-org",
         role_title="Army antiaircraft officer; captain by May 1943",start_date=None,end_date=None,
         date_precision="In India by May 1943; OSS transfer reported in 1945; exact antiaircraft posting dates not established",
         research_notes="The 1940–1946 Army years and reported 1945 OSS transfer are not the exact dates of the antiaircraft posting.")
    edit("claims","immediate-oswald-stewart-army-b917",
         claim_text="Reported transfer from Army antiaircraft service into OSS in 1945",
         evidence_excerpt=None,identity_match_assessment=OSWALD,match_notes=OSWALD,
         evidence_paraphrase="The Express-Times reports a 1945 transfer from Army antiaircraft service. A May 1943 dispatch places Captain Oswald Stewart in India.",
         temporal_assessment="The contemporary article supports the earlier military assignment. The transfer year comes from the obituary, not a dated transfer order.",
         sources=cite("oswald-obit","citizen",context=("mit",)))
    edit("affiliations","oswald-stewart-mit-student-b917",organization_key=P+"mit-org")
    edit("claims","prewar-oswald-stewart-mit-b917",evidence_excerpt=None,sources=cite("mit","oswald-obit"))
    edit("affiliations","martin-stewen-finland-attache-b917",organization_key=P+"finland-org",
         identity_confidence=POSS,role_title="Military attaché in Stockholm")
    edit("claims","wartime-martin-stewen-attache-b917",evidence_excerpt=None,identity_match_assessment=STEWEN,
         match_notes=STEWEN,sources=cite("finland","lund","ssu-stewen"),
         temporal_assessment="Finland's attaché posting is documented in 1942–1944. The SSU report is dated 1946 and cannot establish an OSS assignment or sequence.")
    edit("claims","identity-martin-kasimir-stewen-b917",claim_confidence="medium",publication_status="publish_qualified",
         claim_text="Likely identification: the Finnish officer Martin Kasimir Stewen",
         evidence_excerpt=None,identity_match_assessment=STEWEN,match_notes=STEWEN,
         evidence_paraphrase="Finnish and Swedish scholarship name the officer, and an SSU report identifies Colonel Stewen in the same attaché role.",
         temporal_assessment="Neither a dated wartime OSS assignment nor a direct link to the indexed folder is established.",
         sources=cite("finland","lund","pajunen","ssu-stewen"))
    edit("claims","identity-oddberg-p-stiansen-b917",evidence_excerpt=None,
         identity_match_assessment=ODDBERG,match_notes=ODDBERG,sources=cite("bolland","norso","vesterheim"))
    for r in (20,21):
        edit("affiliations",f"ernest-c-stiefel-board-economic-warfare-row{r}-b917",
             organization_key=P+"bew",immediate_pre_oss=False,end_date=None,pre_oss_temporal_basis=OPEN,
             research_notes="Unassigned candidate. An earlier economic warfare role is reported; exact agency nomenclature, dates and filing linkage remain open.")
        edit("claims",f"candidate-immediate-ernest-c-stiefel-row{r}-b917",claim_type="other_pre_oss_affiliation",
             claim_text="Unassigned candidate: wartime economic warfare consulting before Army service",
             evidence_excerpt=None,identity_match_assessment=ERNEST,match_notes=ERNEST,
             evidence_paraphrase="The court-hosted exhibit and the German biography describe the candidate's economic warfare consulting followed by Army service.",
             temporal_assessment="Not shown to be immediate to OSS; the candidate's consulting title and indexed dossier need separate corroboration.",
             sources=cite("stiefel-panel","ndb",context=("post",)))
    mary=next(a["person_id"] for a in bundle["research_attempts"] if a["key"]==P+"attempt-7")
    bundle["claims"].append(dict(key=P+"mary-stewart-candidate",person_id=mary,claim_type="identity",
        claim_text="Unassigned candidate: Mary Stewart Trageser",
        evidence_paraphrase="The obituary and college notice document a 1943 graduate who went to work for OSS under a matching maiden name.",
        identity_match_assessment=ROWS[7][6],match_notes=ROWS[7][6],
        temporal_assessment="The education chronology belongs to the candidate and is not transferred to the indexed profile.",
        source_quality=B,claim_confidence="low",publication_status="withheld_low_confidence",sources=cite("mary-obit","swarthmore")))


def build(db,archive,started,completed):
    if datetime.fromisoformat(completed)<datetime.fromisoformat(started):
        raise ValueError("Review completion precedes start.")
    verify(db,archive)
    old=[load_old(f) for f in OLD]
    variants={8:["Oswald Stewart II"],12:["Martin Kasimir Stewen"],24:["Bernard J Sties Jr."],26:["Gus J Stikas"]}
    cases={}
    for r,v in ROWS.items():
        refs=("army",*REFERENCES.get(r,()),*((f"code{OCCS[r][1]}","tech") if r in OCCS else ()))
        cases[r]=(v[0],BOX,v[2],v[3],v[4],v[5],variants.get(r),v[6],f"Box {BOX}: {v[7]}",refs,roles(r))
    docs=documents(old)
    bundle=assemble(db,started,completed,docs,organizations(db,old),cases,prefix=P,page=PAGE,access_date=DATE,
                    reviewer="Before OSS Box 747: identity, Army intake and institutional evidence")
    original_dates={d["key"]:d["access_date"] for d in docs if "access_date" in d}
    # Distinguish this inspection from a codebook reused from the earlier review.
    for d in bundle["sources"]:
        if d["key"] in {P+"code917",P+"code918"}:
            d["access_date"]=original_dates[d["key"]]
    for r,u,a in zip(ROWS,bundle["person_updates"],bundle["research_attempts"],strict=True):
        a.update(query_text=f'"{ROWS[r][0]}": printed p. {PAGE} row {r}; bounded literal and eligible protected comparisons; '
                 "wartime OSS, work and unit searches or documentary source review.",
                 query_variant_type="box747_documentary_review",rejection_reasons=ROWS[r][6],
                 candidate_sources_rejected=int(r in {7,10,15,16,20,21,22,26,28,30,31}))
        u["archival_review_priority"],=db.execute("SELECT archival_review_priority FROM person_entities WHERE person_id=?",
                                                    (u["person_id"],)).fetchone()
        if r in OCCS:
            a["sources_reviewed"]-=1
    revise(bundle,old)
    EvidenceBundle.model_validate(bundle)
    return bundle


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    for field,kind in (("database",Path),("army-zip",Path),("started",str),("completed",str),("output",Path)):
        parser.add_argument("--"+field,type=kind,required=field!="output",default=OUT if field=="output" else None)
    args=parser.parse_args()
    with closing(sqlite3.connect(args.database.resolve().as_uri()+"?mode=ro&immutable=1",uri=True)) as db:
        bundle=build(db,args.army_zip,args.started,args.completed)
    args.output.write_text(json.dumps(bundle,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
