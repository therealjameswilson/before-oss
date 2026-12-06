"""Review Box 682 and reconcile the two independently documented Marsales/Scheibe filings."""
import argparse
from contextlib import closing
import csv
from datetime import datetime
import json
from pathlib import Path
import sqlite3

from oss_research.evidence import EvidenceBundle, _stable_id
from oss_research.sources.army_bulk import ARMY_BULK_SHA256, _tokens, _verified_scan, historical_entry_date
from oss_research.sources.army_name_leads import NameProbe, scan_name_leads_bounded
from scripts.compare_reviewed_army_fields import plan
from scripts.generate_batch1061_bundle import sources as official
from scripts.generate_batch1064_opening_bundle import B, ROOT, source
from scripts.generate_batch1163_page253_documentary import result
from scripts.generate_batch1166_page256_documentary import assemble
from scripts.generate_batch1270_access_resolutions import index_doc
from scripts.generate_batch1276_box527_recheck import ARCHIVE, C, TEMPORAL, existing_org
from scripts.generate_batch1280_box541_recheck import ARMY_ID
from scripts.generate_batch1388_box652_closeout import A, EARLY, ENTRY, OPEN

P, BOX, DATE = "b1418-box682-", 682, "2026-12-06"
OUT = ROOT / f"research/evidence-box682-closeout_batch-1418_{DATE}.json"
DECISIONS = ROOT / f"research/box682-identity-decisions_batch-1418_{DATE}.csv"
REVIEWER = "Before OSS: Box 682 documentary review"
CANON = "8c645beb-4287-5b8d-b020-3418dcf097b1"
ALIAS = "7441d56d-1b5a-5ce6-a724-8e42dfaa1ba8"
H,U,X,PR,AMB = "high_confidence","unresolved","conflicting","probable","ambiguous"
ID,VER,OCC,CONFLICT = "needs_identity_review","verified_employer_found","occupation_only_found","conflicting_sources"
HILDE = ("The OSS index prints Hildegarde R. Marsales in Box 485 and Hildegarde R. Scheibe in Box 682. "
         "The University of Wisconsin uses Marsales with initial R for the 1943 German appointment and Scheibe with R "
         "for the 1947 German assistantship. The family obituary supplies the Marsales "
         "birth surname, Wisconsin graduate study and OSS German translation under the later name. "
         "The obituary styles her Hildegarde M. Scheibe; both index spellings and the alternate initial remain visible.")
SCHEHL = ("The published study traces Franz Schehl's appointment in Graz, exile research in Bristol, and classics work "
          "in Rhode Island before OSS. It transcribes his signature as Francis W. Schehl. The memorial records "
          "the same career and distinguishes Bristol scholarship support from the Portsmouth teaching appointment.")
PAUL = ("The OSS Director's Office finding aid explicitly identifies journalist Paul Scheffer. The scholarly biography "
        "and a contemporary 1936 newspaper identify the editor and correspondent by the same name and career. "
        "The finding aid's date range describes the files, not an OSS contract start.")
JOSEPH = ("The distinctive name, published biographical note, and institutional memorial link the indexed Schechtmann "
          "to Joseph B. Schechtman and his OSS work on population movements. The 1949 book places the research bureau "
          "before documented 1944–45 OSS work; IJA duties can overlap and a final payroll date is not separately supplied.")
STANFORD = ("Both unnumbered Stanford L. Schewel filings produce the same one literal Army card. The July 1945 Foreign "
            "Service Journal places an initialized Stanford L. Schewel with Amsterdam in its Visitors column, not a "
            "formal appointment notice. The Army and diplomatic results do not identify either printed filing individually.")

# Printed identity and grade; previous review state; revised assessment and next step.
ROWS = {
 (411,37):("Edgar Schauber","PFC",ARCHIVE,2,H,TEMPORAL,(),None,
    "The literal name and full field agree on an April 1943 Army intake. No specific civilian occupation can be recovered from the category.",
    "Find the first service unit and named civilian work in the signed file."),
 (411,38):("Edward L Scheaf","CPL",ARCHIVE,2,H,ARCHIVE,("timeline",),None,
    "The full field and name select an Army card dated October 27, 1945, after OSS dissolution; it cannot stand as earlier employment or first enlistment.",
    "Find the actual wartime service chronology and an independently dated civilian role."),
 (411,39):("Joseph B Schechtmann","P-4",VER,2,H,VER,("cojs","jabo","aja"),["Joseph B. Schechtman"],JOSEPH,
    "Look for dates of research bureau and Institute work and transfer papers; retain the previously documented last work without extending it by inference."),
 (411,40):("Rachel D Schechtmann","CAF-4",ARCHIVE,2,U,ARCHIVE,(),None,
    "The civilian-grade filing and adjacent surname do not identify a department or connect this person to someone else's employment.",
    "Verify the signed civilian appointment, full name, and first employing office."),
 (411,41):("Paul Scheffer","",OCC,2,H,"documented_prewar_employer_found",("entry210","ndb","press1936"),None,PAUL,
    "Request the actual start document in WN#13482. Do not label any occasional journal contributor relationship as a last employer."),
 (411,42):("Delbert R Schefhle","PFC",ARCHIVE,3,U,ARCHIVE,(),None,
    "The full field and literal search miss. Similar directory surnames do not resolve the printed spelling or connect him to an employer.",
    "Check the personal signature and comparable service field, then a dated workplace."),
 (411,43):("Francis Schehl","P-2",VER,2,H,VER,("wlach","graz"),["Franz Schehl","Francis W. Schehl"],SCHEHL,
    "Locate original Bristol appointment or fellowship papers to establish terms, and the dated Portsmouth-to-OSS handoff."),
 (411,44):("Hildegarde R Scheibe","",ID,2,H,VER,("marsales-index","uw1943","uw1947","hilde-obit"),["Hildegarde R. Scheibe","Hildegarde M. Scheibe"],HILDE,
    "Read both personnel jackets and verify the end of the Wisconsin appointment and Washington hiring date; do not read the 1947 post backward."),
 (411,45):("Erich Scheiber","",ARCHIVE,2,U,ARCHIVE,(),None,
    "The unnumbered filing lacks a documented branch or dated job. Modern namesakes and other Scheiber filings do not resolve it.",
    "Obtain the signed biographical or employment statement with a second identifier."),
 (411,46):("Franklin O Scheiber","S SGT",CONFLICT,2,X,CONFLICT,("timeline",),None,
    "The exact protected field selects a materially different name and post-OSS Army date. No bounded literal result bridges this filing.",
    "Compare original signed papers and field. Do not carry over the unrelated Army job or enlistment."),
 (412,1):("Henry Scheiber III","LT",ARCHIVE,3,U,ARCHIVE,(),None,
    "The unnumbered lieutenant and suffix did not resolve to a literal record or an independently dated branch appointment.",
    "Read the full commission and suffix as filed. Distinguish the other indexed Scheibers."),
 (412,2):("Richard L Scheibker","LT",ARCHIVE,3,U,ARCHIVE,(),None,
    "The literal probe did not resolve the unnumbered officer. Nearby spellings are unverified search variants only.",
    "Find the signed full name and military branch, then earlier dated employer."),
 (412,3):("Albert L Scheiner","T-4",ARCHIVE,4,U,ID,(),None,
    "The short-field comparison missed. A literal Army lead does not independently identify the T-4 jacket or his civilian trade.",
    "Compare the signed name and field before attributing the literal candidate."),
 (412,4):("John Scheiner","T-5",ARCHIVE,3,U,ID,(),None,
    "The unnumbered T-5 lacks a bridge to the one literal Army lead; the nearby Scheiner grades do not distinguish personal identity.",
    "Identify the complete service field or an independent posting and dated work record."),
 (412,5):("George J Schell","S SGT",ARCHIVE,3,H,TEMPORAL,("code175",),None,
    "The full field and initialized name agree on March 1942 Army entry. The motor-vehicle repair group neither names a shop nor defines his actual work.",
    "Find the named shop and dated first military posting; preserve the difference between occupation and employer."),
 (412,6):("James W Schenider","SGT",ARCHIVE,3,H,TEMPORAL,("code171",),["James W. Schneider"],
    "The full Army field, given name and middle initial agree. The Army surname Schneider differs from printed Schenider "
    "only by transposing two adjacent letters. The recorded wholesale management group cannot identify a firm.",
    "Find the signed spelling and sales or management employer. The dated intake is not the OSS transfer."),
 (412,7):("Gustave E Schenk","CSP P",ARCHIVE,3,U,ARCHIVE,(),None,
    "A padded Army comparison did not match. Preserve the printed CSP P without assuming the abbreviated specialty or employer.",
    "Find the original naval or other specialty appointment and a dated earlier job."),
 (412,8):("Samuel L Schepps","PFC",ARCHIVE,3,H,TEMPORAL,("code175",),None,
    "The unshared complete field and initialized name agree on a May 1942 Army intake. The grouped repair occupation does not identify a shop.",
    "Find a dated actual employer or job title and the first posting; no trade establishment has been inferred."),
 (412,9):("Frank P Scherl","SK1C",ARCHIVE,3,U,ARCHIVE,(),None,
    "The shorter comparison and literal Army name search missed. These results do not settle a naval filing.",
    "Find the original naval personnel record and earlier civilian chronology."),
 (412,10):("Frederick J Scherman","PFC",ARCHIVE,3,U,ARCHIVE,(),None,
    "Neither the exact field nor the literal initialized probe returned an attributable card.",
    "Verify the protected field and original wartime unit; do not substitute Sherman or another similar surname."),
 (412,11):("Robert Scheuer","SGT",CONFLICT,3,X,CONFLICT,(),None,
    "The complete field selects a materially different name. A literal one-digit near-field lead has a different entry date "
    "and no independent bridge. Neither card's role can be attached to this filing.",
    "Compare the signed jacket and both field variants; withhold the tempting near-match until corroborated."),
 (412,12):("Ludwig R Scheur","M SGT",ARCHIVE,3,H,TEMPORAL,("code171",),None,
    "The full Army field selects a card with the same given name and middle initial. The Army surname is split into "
    "two tokens on the card; rejoining them yields the printed Scheur. The sales-clerk category gives no store.",
    "Find the signed spelling, store or employer, and first military assignment without guessing from the civilian category."),
 (412,13):("Richard D Scheurmann","SGT",ARCHIVE,3,U,ARCHIVE,(),None,
    "The exact field and initialized literal search miss; a surname variant is not a service or employer link.",
    "Read the signed field and identify an independently documented wartime unit before assigning an employer."),
 (412,14):("Stanford L Schewel","",ARCHIVE,3,AMB,ID,("schewel-afsa",),None,STANFORD,
    "Compare both original digital or physical jackets. Seek a signed date and job independent of the other filing."),
 (412,15):("Stanford L Schewel","",ARCHIVE,3,AMB,ID,("schewel-afsa",),None,STANFORD,
    "Compare both original digital or physical jackets. No attorney or consular role is assigned on name agreement."),
 (412,16):("Elwood L Schexmayder","PFC",ARCHIVE,5,H,ARCHIVE,("elwood-obit","elwood-index"),["Elwood Louis Schexnayder"],
    "The obituary describes Elwood Louis Schexnayder's OSS service and postwar employment with Shell. The reviewed two-filing "
    "link already preserves the different spelling on the neighboring Box 686 row. No full field or bounded literal hit dates earlier work.",
    "Find the signed wartime appointment and earlier workplace. Shell Oil remains postwar."),
 (412,18):("Alfred D Schiaffo","1ST LT",ARCHIVE,3,PR,ID,("ocs",),None,
    "The exact initialized Signal Corps OCS roster entry is consistent with the indexed lieutenant and a literal early 1942 Army lead. "
    "The shorter field comparison misses; the commission is not linked by a full field or dated personal document.",
    "Find signed appointment or training evidence connecting the OCS candidate to this OSS filing. No civilian employer is attributed."),
}

CARDS = {
 (411,37):("name_agrees","170443","992"),(411,38):("name_agrees","271045","008"),
 (411,46):("name_conflict","151245","256"),(412,5):("name_agrees","030342","781"),
 (412,6):("name_conflict","090243","073"),(412,8):("name_agrees","050542","583"),
 (412,11):("name_conflict","270243","108"),(412,12):("name_conflict","200641","170"),
}
FULL_MISSES = {(411,42),(412,10),(412,13),(412,16)}
SHORT_MISSES = {(412,3),(412,7),(412,9),(412,18)}
LITERAL = {(411,37):1,(411,38):1,(412,3):1,(412,4):1,(412,5):1,(412,8):1,
           (412,11):1,(412,14):1,(412,15):1,(412,18):1}
CODES = {(412,5):(175,"Motor vehicle mechanics and repairmen category"),
         (412,6):(171,"Wholesale managers category"),(412,8):(175,"Other mechanics and repairmen category"),
         (412,12):(171,"Sales clerks category")}


def verify(db, archive):
    printed=db.execute("""SELECT source_page,source_row_number,display_name,coalesce(rank_raw,''),
      coalesce(notes_raw,''),archive_location FROM source_records WHERE box_number=? ORDER BY 1,2""",(BOX,)).fetchall()
    assert printed==[(*k,*v[:2],"","230/86/40/02") for k,v in ROWS.items()]
    assert db.execute("""SELECT r.box_number,r.display_name,l.person_id FROM source_records r
      JOIN person_source_links l USING(source_record_id) WHERE r.source_page=296 AND r.source_row_number=16""").fetchone()==(485,"Hildegarde R Marsales",CANON)
    assert db.execute("""SELECT r.box_number,r.display_name FROM source_records r WHERE r.source_page=412 AND r.source_row_number=17""").fetchone()==(686,"Elwood L Schexnayder")
    ids,review=plan(db,411,412,True)
    selected={k:(v["page"],v["row"]) for k,v in review.items() if (v["page"],v["row"]) in ROWS}
    assert set(selected.values())==set(CARDS)|FULL_MISSES|SHORT_MISSES
    assert all(not review[k]["shared_identifier"] and review[k]["comparison_basis"]==
               ("seven_digit_zero_padded_lead" if coord in SHORT_MISSES else "exact_eight_digit") for k,coord in selected.items())
    found={}
    for card in _verified_scan(archive,ids,ARMY_BULK_SHA256)[0]:
        if coord:=selected.get((card.source_record_id,card.person_id)):
            assert coord not in found and card.card_layout==ENTRY
            found[coord]=(card.alignment,card.entry_date_code,card.occupation_code)
            if coord==(412,6):
                assert tuple(_tokens(card.army_name))==("SCHNEIDER","JAMES","W")
            if coord==(412,12):
                assert tuple(_tokens(card.army_name))==("SCHEU","R","LUDWIG","R")
    assert found==CARDS
    queries=db.execute("""SELECT source_page,source_row_number,last_name,first_name,middle_name_or_initial,suffix,
        coalesce(serial_number_normalized,'') FROM source_records WHERE box_number=? ORDER BY 1,2""",(BOX,)).fetchall()
    probes={}
    for chunk in (queries[:14],queries[14:]):
        probes.update(scan_name_leads_bounded(archive,{f"{p}:{r}":NameProbe(tuple(_tokens(" ".join(filter(None,(s,f,m,x))))),v,True)
                                                      for p,r,s,f,m,x,v in chunk}))
    assert not any(v.saturated for v in probes.values())
    assert {tuple(map(int,k.split(":"))):len(v.leads) for k,v in probes.items() if v.leads}==LITERAL
    assert [a.digit_differences for a in probes["412:11"].leads]==[1]
    assert probes["412:14"].leads==probes["412:15"].leads


def sources(p,page,b843,b844,b1041):
    idx,army,tech,code=official()
    ds=[dict(index_doc(idx,p,page,min(r for pg,r in ROWS if pg==page),BOX),
             locator=("Printed p. 411, rows 37–46, or p. 412, rows 1–16 and 18, as applicable; Box 682 at 230/86/40/02")),
        dict(army,key=p+"army",locator="Box 682 protected comparisons, bounded name checks and separate editorial spelling review"),
        dict(tech,key=p+"tech",locator="Army card layout and civilian occupation field; entry date is not an OSS start")]
    def old(out,key,bundle):
        prev,=(d for d in bundle["sources"] if d["key"]==key)
        ds.append(dict(prev,key=p+out))
    if page==411:
        ds.append(dict(index_doc(idx,p,296,16,485),key=p+"marsales-index",
                       locator="Printed p. 296, row 16, Hildegarde R. Marsales, Box 485"))
        for out,key,bundle in (
            ("jabo","jabotinsky-schechtman-b843",b843),("cojs","cojs-schechtman-b843",b843),("aja","aja-schechtman-b843",b843),
            ("entry210","nara-entry210-scheffer-b843",b843),("ndb","deutsche-biographie-scheffer-b843",b843),
            ("graz","graz-schehl-b843",b843),("wlach","austriaca-schehl-b843",b843),
            ("uw1943","uw-hildegarde-marsales-b1041",b1041),("uw1947","uw-scheibe-b843",b843),
            ("hilde-obit","cress-hildegarde-marsales-b1041",b1041)):
            old(out,key,bundle)
        ds.extend((
           source(p+"timeline","https://www.archives.gov/research/military/ww2/oss/timeline",
                  "Office of Strategic Services: Timeline","National Archives","National Archives",None,
                  "OSS established June 1942, dissolved October 1, 1945",A),
           source(p+"press1936","https://sbc.org.pl/Content/371256/PDF/iv4459-1936-51-0001.pdf#page=11",
                  "Notizen aus dem III. Reich",None,"Silesian Digital Library, newspaper facsimile","1936-12-20",
                  "No. 51, PDF image 11, section Sie müssen kapitulieren!: names Scheffer as editor-in-chief",C),
        ))
    else:
        ds.append(dict(index_doc(idx,p,412,17,686),key=p+"elwood-index",
                       locator="Printed p. 412, rows 16–17; two spellings in separate boxes"))
        old("elwood-obit","advocate-schexnayder-b844",b844)
        old("ocs","signal-ocs-schiaffo-b844",b844)
        ds.append(source(p+"schewel-afsa","https://afsa.org/sites/default/files/fsj-1945-07-july_0.pdf#page=65",
                         "The American Foreign Service Journal, July 1945",None,"American Foreign Service Association","1945-07",
                         "Printed pp. 62–63, Visitors column continued; Stanford L. Schewel, Amsterdam",C))
        for pg,label in ((171,"wholesale managers and sales clerks"),(175,"mechanics and repairmen")):
            ds.append(dict(code,key=p+f"code{pg}",stable_url=code["stable_url"]+f"#page={pg}",locator=f"PDF image {pg}: {label}"))
    return ds


def organizations(p,page,db):
    if page==412:
        return [existing_org(db,p+"army",ARMY_ID),existing_org(db,p+"signal","37fe0e48-9745-5a0a-8e04-6be9bc7c5c91")]
    orgs=[existing_org(db,k,v) for k,v in (
        (p+"army",ARMY_ID),(p+"berliner","fde5519f-5135-5163-a8f3-b286381a6ff4"),
        (p+"vassar","7e20f55b-66aa-5e95-968d-39c338c86193"),
        (p+"uw","8ee65218-102f-5434-96d1-b015ab60f5b2"),
    )]
    for k,name,kind,sector,city,country,note in (
      ("graz-university","University of Graz","university","academia_and_research","Graz","Austria",
       "Identified under Universität Graz in the archival study."),
      ("bristol","University of Bristol","university","academia_and_research","Bristol","United Kingdom",
       "A research affiliation supported by a reported scholarship, not demonstrated university payroll."),
      ("hollandsch","Hollandsch Nieuwsbüro","news agency","journalism_and_media",None,"Netherlands",
       "Historical title as printed in Neue Deutsche Biographie. Do not substitute a modern news agency."),
    ):
        orgs.append(dict(key=p+k,canonical_name=name,historical_name=name,organization_type=kind,sector=sector,city=city,
                         country=country,normalization_notes=note))
    return orgs


def roles(page,r):
    k=(page,r)
    if k==(411,41):
        return [
          result("berliner","Berliner Tageblatt","Editor-in-chief","employment","high",C,
                 "From April 1934 to late 1936; distinct from foreign correspondence",EARLY,
                 "The scholarly chronology and December 1936 issue identify Scheffer as editor-in-chief of Berliner Tageblatt.",
                 "The December press reports a prospective change. The chronology places his editorial departure late in 1936, not his final work for the paper.",
                 ("ndb","press1936"),("entry210",),start="1934-04",end="1936",location=("Berlin",None,"Germany"),field="named"),
          result("hollandsch","Hollandsch Nieuwsbüro","German correspondent","professional_affiliation","high",C,
                 "From 1916; subsequent Berliner Tageblatt reporting began in 1919",EARLY,
                 "Neue Deutsche Biographie identifies him as the Dutch news bureau’s correspondent in Germany from 1916.",
                 "The exact contract or whether the 1919 appointment immediately ended this affiliation is not stated.",
                 ("ndb",),start="1916",location=(None,None,"Germany")),
        ]
    if k==(411,43):
        return [
          result("graz-university","Universität Graz","Professor of ancient history (Extraordinarius)","employment","high",C,
                 "1936–1938, appointed Extraordinarius; exact term dates not established",EARLY,
                 "The archival study lists Schehl as Extraordinarius in ancient history at Graz from 1936 to 1938.",
                 "The position preceded his Bristol research and the wartime Portsmouth appointment. It was not his final civilian job.",
                 ("wlach","graz"),start="1936",end="1938",location=("Graz",None,"Austria"),field="named"),
          result("bristol","Universität von Bristol","Research placement supported by a scholarship","professional_affiliation","high",C,
                 "1939–1940, before relocation to the United States",EARLY,
                 "The archival study places Schehl in a Bristol research position; the memorial describes a one-year scholarship.",
                 "The institution is established, but a salary or employment contract is not. This is a research affiliation.",
                 ("wlach","graz"),start="1939",end="1940",location=("Bristol","England","United Kingdom")),
        ]
    if k==(411,44):
        return [
          result("vassar","Vassar College","Undergraduate student in German","student","medium",C,
                 "Degree in 1936; attendance start not verified",EARLY,
                 "The career account identifies Vassar and the 1936 German degree.",
                 "This is educational status, not employment or a dated earlier job.",("hilde-obit",),("uw1943",),end="1936",
                 location=("Poughkeepsie","New York","United States")),
          result("uw","University of Wisconsin","Graduate study in German","student","high",C,
                 "Graduate study beginning 1939; departure date not established",EARLY,
                 "The obituary dates graduate study to 1939; the university's summer appointment separately documents paid work.",
                 "Do not conflate student status with the 1943 university position or claim that graduation immediately preceded OSS.",
                 ("hilde-obit",),("uw1943","uw1947"),start="1939",location=("Madison","Wisconsin","United States")),
        ]
    if k==(412,18):
        return [result("signal","Signal Corps Officer Candidate School, Fort Monmouth",
                 "Officer candidate, Class 10-42","military_assignment","medium",C,
                 "Class graduation November 16, 1942; first OSS posting unknown",OPEN,
                 "The class roster lists Alfred D. Schiaffo as an officer candidate at Fort Monmouth.",
                 "The uncommon initialized name and indexed lieutenant grade fit this candidate; the shorter field misses and exact appointment is unverified.",
                 ("ocs",),("army",),end="1942-11-16",location=(None,"New Jersey","United States"))]
    if k not in CODES and k!=(411,37):
        return []
    day=historical_entry_date(CARDS[k][1])
    basis=EARLY if k in {(412,5),(412,8),(412,12)} else OPEN
    items=[result("army","U.S. Army","Army intake; first assignment not dated","military_assignment","high",A,
                  "Army intake date only; OSS transfer not dated",basis,
                  f"The reviewed full-field comparison records Army entry on {day}.",
                  "An entry date is not evidence of an initial unit, rank promotion, or immediate OSS transfer.",
                  ("army","tech"),start=day)]
    if k in CODES:
        pg,label=CODES[k]
        items.append(result(None,None,label,"unknown","medium",A,"Civilian category recorded at Army entry",basis,
                            f"The Army card lists the civilian group: {label}.",
                            "The group does not name a workplace, establish a specific job title, or identify the last employer.",
                            ("army",f"code{pg}")))
    return items


def identity_correction(part,p,b843,b1041):
    for seq in ("affiliations","claims","person_updates","research_attempts"):
        for item in part[seq]:
            if item["person_id"]==ALIAS:
                item["person_id"]=CANON
                if seq=="research_attempts":
                    item["attempt_number"]+=1  # includes existing review of the Box 485 filing
    part["claims"].append(dict(key=p+"marsales-scheibe-link",person_id=CANON,claim_type="identity",
        claim_text="Hildegarde R. Marsales and Hildegarde R. Scheibe are the same person filed under two documented names.",
        evidence_paraphrase="Both index filings retain R; university minutes place both names in the German department. The obituary connects her Marsales birth name, Scheibe name, Wisconsin career and OSS translation.",
        identity_match_assessment=HILDE,match_notes=HILDE,
        temporal_assessment="The university's summer 1943 paid appointment precedes the described OSS translation work. The 1947 record corroborates name and specialty, not pre-OSS employment.",
        source_quality=A,claim_confidence="high",publication_status="published",sources=[
            dict(source_key=p+k) for k in ("index","marsales-index","uw1943","uw1947","hilde-obit")]))
    uw,=(a for a in b1041["affiliations"] if a["key"]=="hildegarde-r-marsales-uw-b1041")
    part["affiliations"].append(dict(uw,organization_key=p+"uw",role_title="German Department summer appointment",
        occupation=None,date_precision="The Board lists a paid 15-week summer appointment in 1943 under German.",
        research_notes="The department and paid appointment are documented, but the minutes do not give her exact title. The OSS hiring date is not established."))
    for key,statement in (
      ("uw-hildegarde-r-marsales-immediate-b1041","The documented probable immediate affiliation is a paid German Department appointment at the University of Wisconsin in 1943."),
      ("uw-hildegarde-r-marsales-last-civilian-b1041","The University of Wisconsin is her last documented civilian employer before OSS work."),
    ):
        prev,=(c for c in b1041["claims"] if c["key"]==key)
        part["claims"].append(dict(prev,claim_text=statement,identity_match_assessment=HILDE, match_notes=HILDE,
          evidence_paraphrase="The 1943 Board minutes list the paid summer appointment under German; the obituary describes the later OSS language work.",
          temporal_assessment="The 1943 appointment is dated, but a titled teaching position and exact transition to OSS are not shown.",
          sources=[dict(source_key=p+"uw1943"),dict(source_key=p+"hilde-obit")]))
    old,=(a for a in b843["affiliations"] if a["key"]=="paul-scheffer-berliner-b843")
    part["affiliations"].append(dict(old,organization_key=p+"berliner",role_title="Foreign correspondent",
        start_date="1919",end_date=None,date_precision="Correspondence began in 1919; later reporting is documented without a reliable end date",
        research_notes="The 1934–36 editor appointment is modeled separately. A press mention of prospective travel is not a dated assignment."))
    before,=(c for c in b843["claims"] if c["key"]=="paul-scheffer-berliner-claim-b843")
    part["claims"].append(dict(before,claim_text="Paul Scheffer began foreign correspondence for the Berliner Tageblatt in 1919.",
        evidence_paraphrase="Bärbel Holtz dates the newspaper correspondence to 1919 and distinguishes it from Berlin editorial roles and subsequent freelance work.",
        identity_match_assessment=PAUL,match_notes=PAUL,temporal_assessment="This is documented earlier employment, not a verified final affiliation before OSS.",
        sources=[dict(source_key=p+"ndb"),dict(source_key=p+"entry210",support_type="context_only")]))


def review_rows():
    ver="batch-1418-v1"
    return [
       ("person_entity",ALIAS,"merge_into:"+CANON,HILDE,REVIEWER,ver),
       ("claim",_stable_id("claim","identity-hildegarde-scheibe-b843"),"rejected",
        "Superseded by the joint two-filing identity claim with official university records under both names.",REVIEWER,ver),
       *[(kind,_stable_id(kind,key),"rejected","Superseded by the canonical chronology; retain the older claim in the decision trail.",REVIEWER,ver)
         for kind,key in (
           ("claim","hildegarde-scheibe-knox-claim-b843"),("claim","hildegarde-scheibe-uw-claim-b843"),
           ("affiliation","hildegarde-scheibe-knox-b843"),("affiliation","hildegarde-scheibe-uw-b843"))],
    ]


def build(db,archive,started,completed):
    assert datetime.fromisoformat(started)<=datetime.fromisoformat(completed)
    verify(db,archive)
    b843=json.loads((ROOT/"research/evidence-page411-schaefer-scheiber-review_batch-843_2026-10-16.json").read_text())
    b844=json.loads((ROOT/"research/evidence-page412-scheiber-schiffauer-review_batch-844_2026-10-16.json").read_text())
    b1041=json.loads((ROOT/"research/evidence-page296-richard-s-marnocha-to-robert-f-marszalek-review_batch-1041_2026-11-05.json").read_text())
    out=dict(bundle_version=P+"v1",reviewer=REVIEWER,sources=[],organizations=[],affiliations=[],claims=[],person_updates=[],research_attempts=[])
    for page in (411,412):
        p=P+f"p{page}-"
        cases={r:(("Elwood L Schexnayder" if (pg,r)==(412,16) else n),BOX,prior,cnt,ident,status,
                  variants,match,f"Box {BOX}: {next_}",("army",*refs),roles(pg,r))
               for (pg,r),(n,_,prior,cnt,ident,status,refs,variants,match,next_) in ROWS.items() if pg==page}
        part=assemble(db,started,completed,sources(p,page,b843,b844,b1041),organizations(p,page,db),cases,
                      prefix=p,reviewer=REVIEWER,page=page,access_date=DATE)
        if page==411:
            identity_correction(part,p,b843,b1041)
        for r,u,a in zip(cases,part["person_updates"],part["research_attempts"],strict=True):
            ident,match=ROWS[(page,r)][4],ROWS[(page,r)][8]
            a.update(query_variant_type="box682_documentary_review",
                     query_text=f"{ROWS[(page,r)][0]}: verify printed filing, eligible Army comparisons and dated or institutional evidence.",
                     rejection_reasons=match,candidate_sources_rejected=int(ident in {U,X,AMB,PR} or (page,r) in {(411,38),(412,16)}))
            priority,=db.execute("SELECT archival_review_priority FROM person_entities WHERE person_id=?",(u["person_id"],)).fetchone()
            if priority:
                u["archival_review_priority"]=priority
            if (page,r) in {(412,14),(412,15)}:
                u["possible_duplicate_group"]="stanford-l-schewel-page412-b844"
        for key in ("sources","organizations","affiliations","claims","person_updates","research_attempts"):
            out[key].extend(part[key])
    return out


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    for key,typ in (("database",Path),("army-zip",Path),("started",str),("completed",str)):
        p.add_argument(f"--{key}",type=typ,required=True)
    a=p.parse_args()
    with closing(sqlite3.connect(a.database.resolve().as_uri()+"?mode=ro&immutable=1",uri=True)) as db:
        b=build(db,a.army_zip,a.started,a.completed)
    EvidenceBundle.model_validate(b)
    OUT.write_text(json.dumps(b,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    with DECISIONS.open("w",encoding="utf-8",newline="") as handle:
        writer=csv.writer(handle,lineterminator="\n")
        writer.writerow(("target_type","target_id","decision","rationale","reviewer","decision_version"))
        writer.writerows(review_rows())
