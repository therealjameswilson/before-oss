"""Review Box 758: period firm names, planned wartime departures, and Thai diplomatic records."""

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
from scripts.generate_batch1276_box527_recheck import ARCHIVE, existing_org
from scripts.generate_batch1280_box541_recheck import ARMY_ID
from scripts.generate_batch1388_box652_closeout import EARLY, OPEN
from scripts.generate_batch1433_box697_closeout import H, ID, OCC, U, load_old
from scripts.generate_batch1464_box728_closeout import prior_item

BOX, DATE, P = 758, "2026-12-07", "b1494-box758-"
OUT = ROOT / f"research/evidence-box758-closeout_batch-1494_{DATE}.json"
OLD = (
    "evidence-page455-john-l-sullivan-to-elinor-h-summers-review_batch-930_2026-10-27.json",
    "evidence-page456-erwin-summers-to-stanley-sussman-review_batch-931_2026-10-27.json",
)
AMB, CF, VER = "ambiguous", "conflicting_sources", "verified_employer_found"
FIRM = "Sulloway, Piper, Jones, Hollis & Godfrey"
SULLOWAY = ("The original 1943 federal register identifies Alvah W Sulloway in OSS. The Historical Society finding aid "
            "places Harvard Law School graduation in 1941 and his father's Concord firm next, before his 1942 OSS work. "
            "The court's agreed facts place the five-name partnership in existence by 1938; a 1949 opinion independently "
            "names him with that same firm after the war. Harvard's short obituary describes Connecticut practice without "
            "the Concord sequence; it cannot date the start of his pre-OSS career.")
SUMI = ("The dated Amache typescript names this person and the prospective Office of Strategic Services employment "
        "under the heading for approved indefinite leave. The scheduled departure is not a confirmed exit. Pencil lines "
        "cross both entries and others on the list; their significance is unknown. The indexed OSS name and planned employer "
        "corroborate identity, but no payroll record or actual travel date was reviewed.")
KONTHI = ("The UN's original English candidate biography and the independently sourced Thai institutional study "
          "agree on the early university and diplomatic career. The State Department's February 1945 memorandum "
          "identifies the Foreign Ministry official Konthi Suphamongkhon as Suni Theparaksa; the Siam Society note traces "
          "the same alias to his published account. The NARA spelling is preserved. The original OSS relationship is not dated.")
SURH = ("The February 1945 Army card's name agrees with Surh, but its protected field is also printed for Charles M Joe "
        "on a different OSS filing. The unnumbered Sang P Suh filing is a separate possible spelling lead, not the source of "
        "the shared field. No school, employer or Army civilian code is attributed to any other filing.")

# Name, source rank (empty if blank), identity, prior status, outcome, finding, next action.
ROWS = {
 455: {
  37:("Alvah W Sulloway","",H,VER,VER,SULLOWAY,"Check original personnel actions and a signed 1941 agreement for the final day and exact dates of the law practice."),
  38:("Leonard Sultan","",U,ARCHIVE,ID,"Two literal Army leads lack corroborating markers for the unnumbered filing.","Recover the original signed full name, wartime branch and an independent city or date."),
  39:("Alfred F Sumabat","",U,ARCHIVE,ARCHIVE,"The distinctive initialized name has no corroborating Army or independent dated employment record.","Find the signature and firsthand proof of earlier work without inferring a nationality or branch."),
  40:("Mercedes Sumi","",H,ARCHIVE,ARCHIVE,SUMI,"Seek dated WRA departure and OSS entry paperwork and an earlier employer; do not transfer Shingo's identity or assume kinship."),
  41:("Shingo Sumi","",H,ARCHIVE,ARCHIVE,SUMI+" Modern electronics-industry namesakes do not establish wartime work.","Seek signed prior work and actual release dates; compare a civilian record using independent identifiers."),
  42:("Helen P Summerlin","",U,ARCHIVE,ARCHIVE,"No accepted literal lead or dated employer identifies this person; adjacent Summerlin is not an identity bridge.","Seek signed full name and appointment or signed work statement in the folder."),
  43:("Roy C Summerlin","2nd Lt",U,ARCHIVE,ID,"The printed second-lieutenant grade is clear. A literal Army candidate is not independently linked by the index.","Check original branch and commissioning order, then look for dated prior training or employment."),
  44:("Charnelle H Summers","",U,ARCHIVE,ARCHIVE,"A recent similarly named person is not wartime evidence. No independently linked early workplace was established.","Use the original signature and early government appointment, not recent name matches."),
  45:("Donald B Summers","",U,ARCHIVE,ID,"One literal Army candidate has no independent corroborating marker in this filing.","Compare original signature and a separate dated military or civilian record."),
  46:("Elinor H Summers","",U,ARCHIVE,ARCHIVE,"The printed Elinor spelling and middle initial are clear; no grounded employer match was established.","Seek an expanded middle name and dated institutional evidence; do not normalize to Eleanor without support."),
 },
 456: {
  1:("Erwin Summers","",U,ARCHIVE,ARCHIVE,"The literal probe did not identify this unnumbered person or a workplace.","Check original signature and branch; do not silently fold this spelling into Irving."),
  2:("Homer B Summers","",H,OCC,OCC,"The exact July 1942 Army card groups telegraph, telephone and power line work. It does not distinguish the industry or name a utility or employer.","Find the original signed job description and independent locality."),
  3:("James Summers","",H,OCC,OCC,"The exact September 1943 Army card lists a non-process firemen category, not a named employer or a specific fire department. Other literal candidates are not substituted.","Find the original signed job history and Army or OSS appointment orders."),
  4:("John W Summers","",AMB,ARCHIVE,ID,"The first same-name filing is unnumbered and the bounded name search includes fourteen candidates.","Keep this folder distinct and compare signatures and independent branch or residence evidence before merging."),
  5:("John W Summers","",AMB,ARCHIVE,ID,"A repeated printed name does not establish that the second filing is the same person.","Locate each filing separately and match the original date and service identifiers; copy no employer."),
  6:("John B Summers","",H,OCC,OCC,"The exact Army card groups accountants and auditors at July 1943 intake. It cannot establish an employer.","Check the signed earlier work statement independently of the John W files."),
  7:("Edna J Sumner","",U,ARCHIVE,ARCHIVE,"No independent wartime link or literal record identifies an employer for the unnumbered filing.","Seek the original middle name, civilian appointment and dated work history."),
  8:("H Y Sun","",U,ARCHIVE,ARCHIVE,"Two given-name initials and a frequent surname are insufficient for a credible employer lookup.","Recover original script and signed expanded name before linking any candidate."),
  9:("Robert G Sunday","",H,OCC,OCC,"The exact May 1943 Army card provides a machine-shop category, not a named employer or last civilian work date.","Find the signed work statement and separately date the first posting."),
  10:("John Sunde","",H,OCC,OCC,"The exact September 1942 Army card lists metal-product fabrication without a named manufacturer. A Norwegian OSS roster names Cpl John Sunde; no transfer order or corroborating personal marker was located in that roster.","Compare original Army and OSS assignments; seek a period employment record rather than choosing a manufacturer by trade."),
  11:("Jane Sunderland","",U,ARCHIVE,ARCHIVE,"No corroborated literal or institutional match supports an employer. The Jeanne M filing remains separate.","Seek the signed full name and independent time and place markers in both files."),
  12:("Jeanne M Sunderland","",U,ARCHIVE,ARCHIVE,"No Army or verified work record independently identifies this initialized spelling.","Find the original paperwork and avoid attaching Jane Sunderland's evidence by resemblance."),
  13:("Ragnor N Sundstrom","",U,ARCHIVE,ARCHIVE,"The original prints Ragnor. Variant searching does not establish Ragnar as a documented alternate or identify a workplace.","Obtain original signature and dated work history before assigning an alternate spelling."),
  14:("Edward S Sununu","",U,ARCHIVE,ARCHIVE,"No corroborated Army or contemporary work match; later namesakes and family biographies are not identity evidence.","Request signed service and prior employment details."),
  15:("Konthi Suphamonkol","",H,ARCHIVE,ARCHIVE,KONTHI,"Find the first dated OSS personnel or liaison action and a university staff register; preserve the inconsistent ministry starting years."),
  16:("Joan Supple","",U,ARCHIVE,ARCHIVE,"No independently dated wartime record identifies the unnumbered person or an employer.","Check the original signed full name and appointing office."),
  17:("Dorothy E Suratt","",U,ARCHIVE,ARCHIVE,"The printed surname with one r is preserved; similarly named biographies are not tied to this filing.","Find a signed name and a distinct dated corroborator, then an actual named workplace."),
  18:("Sang P Surh","", "conflicting",CF,CF,SURH,"Compare original Box 758 and Box 374 folders and the separate Box 756 spelling lead. Do not share an appointment, code or identity."),
 },
}
EXACT = {
 2:("1942-07-21","553"),3:("1943-09-18","770"),6:("1943-07-06","001"),
 9:("1943-05-21","878"),10:("1942-09-07","893"),18:("1945-02-15","068"),
}
OCC_KEYS = {2:"homer-b-summers",3:"james-summers",6:"john-b-summers",9:"robert-g-sunday",10:"john-sunde"}
HITS = {(455,38):2,(455,43):1,(455,45):1,(456,3):7,(456,4):14,(456,5):14,
        (456,6):5,(456,9):1,(456,10):1,(456,18):1}
THAI_URL = "https://kpi.ac.th/wp-content/uploads/2025/11/03-December-2567.pdf#page=4"
ROLFE_URL = "https://livefreeordie.legal/judiciary/cases/94-nh-85/opinions/1946-05-07-sulloway-et-al-v-richard-s-rolfe-0085-01json/"
FINDING_URL = ("https://www.nhhistory.org/getContentAsset/9e2be980-0d27-4a9a-843c-c34e4edf4056/"
               "1b103fb5-b037-435e-b72a-f277c10dd1fd/RS24855_Sulloway_Alvah_Papers_2007-035.pdf?language=en#page=2")


def verify(db, archive):
    rows=db.execute("""
      SELECT s.source_page,s.source_row_number,s.display_name,coalesce(s.rank_raw,''),p.identity_status,
             coalesce(s.notes_raw,''),s.archive_location,s.source_record_id,p.person_id,
             s.last_name,s.first_name,s.middle_name_or_initial,s.suffix,coalesce(s.serial_number_normalized,'')
      FROM source_records s JOIN person_source_links USING(source_record_id) JOIN person_entities p USING(person_id)
      WHERE s.box_number=? ORDER BY 1,2
    """,(BOX,)).fetchall()
    if len({x[8] for x in rows})!=28 or [x[:7] for x in rows]!=[
        (pg,r,v[0],v[1],v[2],"","230/86/41/06") for pg,band in ROWS.items() for r,v in band.items()]:
        raise ValueError("Box 758 no longer matches the visually inspected filing map.")
    pos={x[7:9]:x[:2] for x in rows}
    plans, info=plan(db,455,456,True)
    scoped={pos[k]:v for k,v in info.items() if k in pos}
    if set(scoped)!={(456,r) for r in EXACT} or any(
        v["comparison_basis"]!="exact_eight_digit" or v["shared_identifier"]!=(k==(456,18))
        for k,v in scoped.items()):
        raise ValueError("Box 758 protected comparison scope changed.")
    selected={k:[v for v in vals if (v.source_record_id,v.person_id) in pos] for k,vals in plans.items()}
    cards=_verified_scan(archive,{k:v for k,v in selected.items() if v},ARMY_BULK_SHA256)[0]
    exact={pos[c.source_record_id,c.person_id][1]:(historical_entry_date(c.entry_date_code),c.occupation_code) for c in cards}
    if len(cards)!=len(EXACT) or exact!=EXACT or any(c.alignment!="name_agrees" or c.card_layout!="enlistment" for c in cards):
        raise ValueError("Box 758 pinned Army comparison changed.")
    literal={}
    for off in range(0,len(rows),24):
        literal.update(scan_name_leads_bounded(archive,{
            x[:2]:NameProbe(tuple(_tokens(" ".join(filter(None,x[9:13])))),x[13],True) for x in rows[off:off+24]}))
    if any(v.saturated for v in literal.values()) or {k:len(v.leads) for k,v in literal.items() if v.leads}!=HITS:
        raise ValueError("Box 758 literal candidate counts changed.")
    other=db.execute("""SELECT source_page,source_row_number,display_name FROM source_records
                        WHERE serial_number_normalized=(SELECT serial_number_normalized FROM source_records
                        WHERE source_page=456 AND source_row_number=18) AND box_number<>758""").fetchall()
    if other!=[(231,29,"Charles M Joe")]:
        raise ValueError("Box 758 shared field did not match the pinned other filing.")


def docs(old,pg,p):
    idx,army,tech,codes=official()
    out=[dict(idx,key=p+"index",stable_url=idx["stable_url"]+f"#page={pg}",
              archival_identifier="RG 226, Entry A1-224, Box 758",locator=f"Printed p. {pg}; printed Box 758 rows inspected."),
         dict(army,key=p+"army",locator="Box 758 protected-field and bounded literal comparisons."),
         dict(tech,key=p+"tech",locator="PDF images 44–46; occupation and military intake fields."),
         dict(codes,key=p+"codes",locator="Civilian code descriptions; do not convert them to a named employer.")]

    def add(k,url,title,creator,pub,date,loc,grade):
        out.append(source(p+k,url,title,creator,pub,date,loc,grade))

    def prior(k,alias):
        out.append(dict(prior_item(old,"sources",k),key=p+alias))

    if pg==455:
        prior("official-register-1943-b930","register")
        out.append(dict(prior_item(old,"sources","nhhs-sulloway-finding-aid-b930"),key=p+"finding",
                        stable_url=FINDING_URL,author_creator="Sandra Wheeler",publication_record_date="2008",
                        archival_identifier="New Hampshire Historical Society, 2007.035",
                        locator="Finding aid pp. 2–3; Harvard education, Concord practice then OSS, and postwar return."))
        add("rolfe",ROLFE_URL,"Sulloway et al. v. Rolfe, 94 N.H. 85","New Hampshire Supreme Court",
            "New Hampshire Reports / LFoD Legal","1946-05-07",
            "Printed pp. 85–86; caption identifies the firm, and agreed facts date the partnership change to 1938. Full indexed opinion text reviewed.",A)
        add("cobleigh","https://www.leagle.com/decision/194994785fsupp8621741",
            "Cobleigh v. Epping Brick Co., 85 F. Supp. 862","United States District Court for the District of New Hampshire",
            "Federal Supplement / Leagle","1949-08-16","Counsel names on printed p. 862; firm and Alvah's postwar return, contextual naming corroboration.",A)
        add("harvard","https://hls.harvard.edu/today/in-memoriam-spring-2007-bulletin/",
            "In Memoriam, Spring 2007 Bulletin","Harvard Law News Staff","Harvard Law School","2007-04-01",
            "Class of 1941, entry for Alvah W. Sulloway. Short account gives Connecticut without the earlier Concord sequence.",B)
        add("bar","https://www.martindale.com/attorney/alvah-w-sulloway-611988/","Alvah W. Sulloway — Education and Credentials",
            None,"Martindale-Hubbell",None,"New Hampshire admission and Harvard dates only; no other personal fields used.",C)
        add("pioneer","https://digicoll.lib.berkeley.edu/record/174635/files/cubanc_35_1_01249806ta.pdf#page=85",
            "Granada Pioneer records: indefinite leave notice","Granada Pioneer",
            "Bancroft Library, University of California, Berkeley","1944-07-20",
            "PDF image 85, typed entries 3–4 and heading. Pencil marks cross several entries; both OSS jobs are prospective.",A)
    else:
        prior("un-ilc-biographical-statement-b931","un")
        prior("siam-society-review-b931","siam-review")
        add("thai",THAI_URL,"Konthi Suphamonkol: biographical account",None,"King Prajadhipok’s Institute",
            "2024-12","Newsletter PDF image 4; earlier study, university work, foreign scholarship and return to the ministry in 1941.",B)
        add("frus","https://history.state.gov/historicaldocuments/frus1945v06/d930",
            "Foreign Relations of the United States, 1945, Volume VI, document 930","Joseph W. Ballantine",
            "U.S. Department of State, Office of the Historian","1945-02-22",
            "Printed pp. 1252–53, editorial footnote 1 identifies the Thai ministry official by both names.",A)
        add("alias","https://thesiamsociety.org/wp-content/uploads/1987/03/JSS_075_0j_ThanetAphornsuvan_USAndCoupOf1947.pdf#page=25",
            "The United States and the Coming of the Coup of 1947 in Siam","Thanet Aphornsuvan","Journal of the Siam Society",
            "1987","Printed p. 211, note 40 cites the alias and the diplomat's own account at p. 149.",C)
        add("sunde","https://ossog.info/norway/norso_02.html","Norwegian OG personnel roster","Art Frizzell",
            "OSS Operational Groups historical archive",None,"Personnel roster names Corporal John Sunde; no pre-OSS employment or protected field supplied.",C)
        out.append(dict(idx,key=p+"joe",stable_url=idx["stable_url"]+"#page=231",
                        archival_identifier="RG 226, Entry A1-224, Box 374",
                        locator="Printed p. 231 row 29; other filing sharing the protected field."))
        out.append(dict(idx,key=p+"suh",stable_url=idx["stable_url"]+"#page=455",
                        archival_identifier="RG 226, Entry A1-224, Box 756",
                        locator="Printed p. 455 row 4; separate unnumbered Sang P Suh filing."))
    return out


def build(db,archive,started,completed):
    if datetime.fromisoformat(completed)<datetime.fromisoformat(started):
        raise ValueError("Review completion precedes start.")
    verify(db,archive)
    old=[load_old(f) for f in OLD]
    combined={}
    for pg, rows in ROWS.items():
        p=f"{P}p{pg}-"
        orgs=[]
        refs={}
        roles={}
        variants={}
        if pg==455:
            orgs.extend([
                dict(prior_item(old,"organizations","sulloway-hollis-b930"),canonical_name=FIRM,historical_name=FIRM,
                     aliases=["Sulloway & Hollis"],
                     active_dates="Five-name partnership documented from the 1938 realignment into 1949",
                     normalization_notes="The finding aid uses Sulloway & Hollis. The 1946 decision names five partners after a 1938 change, and the 1949 case names the same firm with Alvah."),
                prior_item(old,"organizations","granada-relocation-center-b930"),
                existing_org(db,p+"harvard-college","4b0261ed-1fe7-58cf-bbf3-c521c0b84164"),
                existing_org(db,p+"harvard-law","3d1888ab-d78e-5a6c-a6f9-b517448ae986"),
            ])
            refs={37:("finding","register","rolfe","cobleigh","harvard","bar"),40:("pioneer",),41:("pioneer",)}
            variants[37]=["Alvah Woodbury Sulloway"]
            roles[37]=[
                result("harvard-college","Harvard College","Undergraduate student","student","high",B,
                       "A.B. documented in 1938; enrollment start unknown",EARLY,
                       "The finding aid and legal directory place Sulloway's undergraduate degree at Harvard in 1938.",
                       "An academic credential is not employment or a statement about the first day of attendance.",
                       ("finding","bar"),end="1938",location=("Cambridge","Massachusetts","United States")),
                result("harvard-law","Harvard Law School","Law student","student","high",B,
                       "Graduated in 1941; admission and start dates unknown",EARLY,
                       "Harvard and the collection finding aid identify Sulloway as a member of the law class of 1941.",
                       "The law degree precedes the documented Concord practice and does not imply Harvard employment.",
                       ("finding","harvard"),("bar",),end="1941",location=("Cambridge","Massachusetts","United States")),
            ]
        else:
            orgs.extend([existing_org(db,p+"army-org",ARMY_ID),
                         prior_item(old,"organizations","siam-foreign-ministry-b931"),
                         existing_org(db,p+"moral-university","e10503ba-ddaf-5dbb-b036-e7ebbf2aaba9")])
            refs={10:("sunde",),15:("un","thai","frus","alias","siam-review"),18:("joe","suh","codes","tech")}
            variants[15]=["Konthi Suphamongkhon","Suni Theparaksa","กนต์ธีร์ ศุภมงคล"]
            roles[15]=[result("moral-university","มหาวิทยาลัยวิชาธรรมศาสตร์และการเมือง",
                              "University staff member while studying","employment","medium",B,
                              "Before the French scholarship in 1937; exact appointment dates and position unknown",EARLY,
                              "King Prajadhipok’s Institute separately reports that Konthi worked at the University of Moral and Political Sciences while studying there.",
                              "This is reported university work, not an inferred job from his degree. It is separate from the public-finance lectureship reported in 1944.",
                              ("thai",),("un","frus"),field="named",location=("Bangkok",None,"Siam (Thailand)"))]
            for r in OCC_KEYS:
                day=EXACT[r][0]
                roles[r]=[result("army-org","U.S. Army","Army intake; first assignment unknown","military_assignment","medium",A,
                                  "Army accession dated; initial OSS and posting dates unknown",OPEN,
                                  f"The exact Army card dates military intake to {day}.",
                                  "The intake does not establish the immediate pre-OSS assignment or civilian separation.",
                                  ("army","tech"),start=day)]
        cases={r:(name,BOX,prior,1,identity,status,variants.get(r),note,"Box 758: "+follow,
                  ("army",*refs.get(r,()),*(("codes","tech") if pg==456 and r in OCC_KEYS else ())),roles.get(r,[]))
               for r,(name,_,identity,prior,status,note,follow) in rows.items()}
        b=assemble(db,started,completed,docs(old,pg,p),orgs,cases,prefix=p,page=pg,access_date=DATE,
                   reviewer="Before OSS: Box 758 documentary and chronology review")

        def amend(table,k,**kw):
            b[table].append(dict(prior_item(old,table,k),**kw))

        def cite(*support,context=()):
            return [dict(source_key=p+k) for k in support]+[
                dict(source_key=p+k,support_type="context_only") for k in context]

        if pg==455:
            timing="After Harvard Law School graduation in 1941 and before documented OSS service from 1942; exact tenure and first OSS appointment unknown."
            amend("affiliations","alvah-sulloway-sulloway-hollis-b930",end_date=None,
                  date_precision=timing,research_notes=SULLOWAY)
            for k,text in [
                ("alvah-sulloway-immediate-law-firm-b930",f"Alvah W Sulloway practiced law at {FIRM} in Concord after Harvard Law School and before OSS."),
                ("alvah-sulloway-last-civilian-law-firm-b930",f"The Concord firm {FIRM} is his best-supported last civilian employer before OSS."),
            ]:
                amend("claims",k,claim_text=text,evidence_excerpt=None,evidence_paraphrase=SULLOWAY,
                      identity_match_assessment=SULLOWAY,match_notes=SULLOWAY,temporal_assessment=timing,
                      sources=cite("finding","rolfe",context=("cobleigh","register","harvard","bar")))
            for stem,name in (("mercedes","Mercedes Sumi"),("shingo","Shingo Sumi")):
                timing="The July 20, 1944 typescript records a proposed July 22 departure and prospective OSS employment. It gives neither the actual exit date nor the first work day."
                amend("affiliations",f"{stem}-sumi-amache-b930",organization_name_as_found="Amache, Colorado",end_date=None,
                      role_title="Incarcerated resident listed for indefinite leave",immediate_pre_oss=False,
                      date_precision=timing,pre_oss_temporal_basis=OPEN,research_notes=SUMI)
                amend("claims",f"{stem}-sumi-immediate-amache-b930",claim_type="other_pre_oss_affiliation",
                      claim_text=f"An Amache leave notice lists {name} with a planned departure and identifies OSS as the prospective employer.",
                      evidence_excerpt=None,evidence_paraphrase=SUMI,identity_match_assessment=SUMI,match_notes=SUMI,
                      temporal_assessment=timing,sources=cite("pioneer",context=("index",)))
                amend("claims",f"identity-{stem}-sumi-b930",evidence_excerpt=None,evidence_paraphrase=SUMI,
                      identity_match_assessment=SUMI,match_notes=SUMI,temporal_assessment=timing,sources=cite("index","pioneer"))
        else:
            for r,stem in OCC_KEYS.items():
                timing=f"{EXACT[r][0]} dates Army intake, not the civilian work end date."
                amend("affiliations",f"{stem}-occupation-b931",end_date=None,relationship_type="unknown",
                      employer_name_status=None,pre_oss_temporal_basis=OPEN,date_precision=timing,research_notes=timing)
                amend("claims",f"occupation-{stem}-row{r}-b931",evidence_excerpt=None,
                      match_notes=rows[r][5],identity_match_assessment=rows[r][5],temporal_assessment=timing,
                      sources=cite("army","codes",context=("tech",)))
            timing=("The UN biography gives 1940–42 for the political-division post; the Thai institutional biography "
                    "places return and ministry service in 1941. The post is documented but the first year is disputed.")
            amend("affiliations","konthi-foreign-ministry-1940-b931",start_date=None,date_precision=timing,research_notes=timing)
            amend("claims","other-konthi-foreign-ministry-b931",evidence_excerpt=None,evidence_paraphrase=timing,
                  claim_text="Konthi served as chief of section in the Siamese Foreign Ministry's Political Division by 1941; the sources differ on the start year.",
                  temporal_assessment=timing,identity_match_assessment=KONTHI,match_notes=KONTHI,
                  sources=cite("un","thai",context=("frus","alias")))
            amend("claims","identity-konthi-suphamonkol-b931",evidence_excerpt=None,evidence_paraphrase=KONTHI,
                  identity_match_assessment=KONTHI,match_notes=KONTHI,
                  sources=cite("index","un","frus","alias",context=("thai","siam-review")))
            amend("claims","conflict-sang-p-surh-army-b931",evidence_excerpt=None,evidence_paraphrase=SURH,
                  identity_match_assessment=SURH,match_notes=SURH,
                  temporal_assessment="The February 1945 Army date does not fix OSS intake or identify an earlier civilian job.",
                  sources=cite("index","army","joe",context=("suh","tech")))
        for r,u,a in zip(rows,b["person_updates"],b["research_attempts"],strict=True):
            name,_,_,_,status,note,_=rows[r]
            priority,=db.execute("SELECT archival_review_priority FROM person_entities WHERE person_id=?",(u["person_id"],)).fetchone()
            u["archival_review_priority"]="high" if (pg,r) in {(455,40),(455,41),(456,4),(456,5),(456,15),(456,18)} else priority
            a.update(query_text=f'"{name}": Box 758, printed row {pg}/{r}; original index, prior sources, Army comparison and listed records.',
                     query_variant_type="box758_documentary_review",rejection_reasons=note,
                     candidate_sources_rejected=int(status in {ID,CF} or (pg,r) in {(455,41),(455,44),(456,13),(456,14)}))
        for k,v in b.items():
            if isinstance(v,list):
                combined.setdefault(k,[]).extend(v)
            else:
                combined[k]=v
    combined["bundle_version"]=P+"v1"
    EvidenceBundle.model_validate(combined)
    return combined


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    for field in ("database","army-archive"):
        parser.add_argument("--"+field,type=Path,required=True)
    parser.add_argument("--started",required=True)
    parser.add_argument("--completed",required=True)
    parser.add_argument("--output",type=Path,default=OUT)
    args=parser.parse_args()
    with closing(sqlite3.connect(args.database.resolve().as_uri()+"?mode=ro&immutable=1",uri=True)) as db:
        bundle=build(db,args.army_archive,args.started,args.completed)
    args.output.write_text(json.dumps(bundle,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
