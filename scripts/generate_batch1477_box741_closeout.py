"""Document the 29 Box 741 filings with versioned, replayable evidence."""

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
from scripts.generate_batch1433_box697_closeout import H, ID, OCC, U, load_old
from scripts.generate_batch1464_box728_closeout import prior_item

BOX, DATE, P = 741, "2026-12-07", "b1477-box741-"
OUT = ROOT / f"research/evidence-box741-closeout_batch-1477_{DATE}.json"
OLD = ("evidence-page445-stavanja-to-steele-review_batch-910_2026-10-25.json",
       "evidence-page446-steele-to-steiker-review_batch-911_2026-10-25.json")
CONF, PROB, CONFLICT = "confirmed", "probable", "conflicting"
PRE, VERIFIED, DONE = "documented_prewar_employer_found", "verified_employer_found", "completed"
EXPLICIT = "explicit_immediate"
D = "D_correlative_or_secondary"
STEES = ("The June 1944 Board report agrees with the initialized name and the exact normalized protected officer reference. "
         "It names First Lieutenant Ernest W. Stees in the Signal Corps and dates recruitment from the North Africa Replacement Pool to January 1944.")
STEFAN = ("Two biographies agree on the rare name and Army-to-OSS pathway. An initialized-name Army card matches the "
          "April 10, 1942 intake date in the first account, but the printed officer field does not directly match that enlisted card.")
STEFAN_DATES = ("The Tirana Observatory dates OSS entry to August 18, 1943; Tirana Times reports November 1943. "
                "Both place Army service first, but neither resolves the separate dates with a signed order.")
NORAH = ("The distinctive initialized name agrees with Norah Dowell Stearns, documented in USGS publications and the "
         "Society of Woman Geographers archive. Aude Vincent tentatively connects her to OSS but does not show the original transfer; identity stays probable.")
PHILIP = ("The Princeton memorial names the graduate and his later OSS volunteering; the athletics record independently "
          "confirms the initialized name, college and class year. The index separately records major; no transfer or commissioning order establishes the intervening years.")
FRANCIS = ("The uncommon indexed name matches the writer linked to wartime OSS by a biographical account. Columbia's papers "
           "and the contemporary byline establish publication as a New Yorker contributor, not a salaried job or an exact OSS start date.")
GOLDA = ("The two original university directories distinguish the stenographer from her later student status without assuming "
         "continuous employment. The rare literal name fits the filing; the later federal reference does not establish an OSS appointment.")

# Row numbers are unambiguous across these two particular page ranges.
# Name, base identity/status/attempt count, revised identity/status, finding and follow-up.
ROWS = {
    32:("Constance D Stearns",U,ARCHIVE,1,U,ARCHIVE,"Name and middle initial lack a contemporaneous wartime match.",
        "Check signed name and dated hiring correspondence."),
    33:("Edward B Stearns",U,ARCHIVE,1,U,ARCHIVE,"No literal initialized Army lead supports the ungraded filing or a directory namesake.",
        "Require two dated identity points before using a civilian record."),
    34:("Norah D Stearns",PROB,OCC,1,PROB,PRE,NORAH,
        "Find the signed appointment and dated USGS departure; keep Brown education distinct."),
    35:("Parks H Stearns",U,ARCHIVE,1,U,ID,"One January 1944 literal Army lead is not connected to the index by a protected field or independent wartime record.",
        "Verify the name and first military posting in the original file."),
    36:("Paul E Stearns",U,ARCHIVE,1,U,ID,"One May 1942 literal Army lead lacks independent filing-level corroboration.",
        "Require matching signed name plus service or employer evidence."),
    37:("Philip O Stearns",H,ARCHIVE,1,H,ARCHIVE,PHILIP,
        "Seek the dated Army commission, first OSS appointment and any work between graduation and OSS."),
    38:("Rose H Stearns",U,ARCHIVE,1,U,ARCHIVE,"The exact initialized query yielded no compatible literal Army lead; unbridged namesakes do not establish prior employment.",
        "Find an original signed name and dated work evidence."),
    39:("Homer A Stebbins",U,ARCHIVE,1,U,ID,"The 1936 congressional election return documents a contemporary political candidate of the exact name. It does not connect him to the OSS filing.",
        "Check wartime signed appointment and geography before assigning a candidate's earlier career."),
    40:("Michael L Steck",U,ARCHIVE,1,U,ARCHIVE,"Search results for an older public official are not the wartime filer. No exact initialized Army lead supports an alternative.",
        "Check original signed name and prior employer."),
    41:("Ernest H Steed",CONFLICT,"conflicting_sources",1,CONFLICT,"conflicting_sources",
        "One of two initialized Army cards agrees on the exact field, but the same field is printed or normalized on the distinct Streed filing. Neither occupation is assigned.",
        "Compare the two physical dossiers and determine which signed name belongs to the shared field."),
    42:("James R Steed",U,ARCHIVE,1,U,ID,"The exact field misses; a July 1942 literal Army lead does not match this identified filing.",
        "Verify the protected reference and original wartime orders."),
    43:("Francis J Steegmuller",H,OCC,1,H,OCC,FRANCIS,
        "Look for a dated contributor contract, separate payroll evidence and a signed OSS appointment."),
    44:("Charles C Steele",U,ARCHIVE,1,U,ID,"A March 1945 literal Army candidate lacks independent corroboration and no civilian workplace is identified.",
        "Find signed appointment or posting and another independent identity marker."),
    45:("Daniel H Steele",U,ARCHIVE,1,U,ARCHIVE,"No literal initialized Army lead connects same-name results to this filing.",
        "Identify a signed fuller name and dated work history before assigning a candidate."),
    46:("Francis R Steele",U,ARCHIVE,1,U,ID,"A postwar missionary publication provides a same-name lead; it does not document a wartime OSS link or earlier employment for this filing.",
        "Seek wartime appointment identity before inferring any mission affiliation."),
    1:("Leroy Steele",U,ARCHIVE,1,U,ID,"Four literal Army leads and a reported aircraft-industry namesake require disambiguation; no employer is attached.",
       "Find the original full signed name and two corroborating identifiers."),
    2:("Richard J Steele",H,OCC,1,H,OCC,"A nonshared exact name-and-field match identifies an October 1942 Army record; six initialized leads do not alter the exact match. The broad metals category names no employer.",
       "Locate a signed work statement and first assignment."),
    3:("Robert L Steele",H,OCC,1,H,OCC,"The exact nonshared field distinguishes one March 1941 Army card among twenty literal names. Its sales category does not name a store or employer.",
       "Look for dated work and first orders; do not use another literal Army record."),
    4:("Benjamin F Steely",U,ARCHIVE,1,U,ARCHIVE,"The exact comparison misses and the bounded initialized name scan supplies no corroborating lead.",
       "Check signed name, original field, earlier assignment or employer."),
    5:("Barry Steen",CONFLICT,"conflicting_sources",2,CONFLICT,"conflicting_sources",
       "The shared protected-field candidate reads Barry Stern, matching a different indexed name. Both profiles and the conflicting card remain separate.",
       "Compare both originals and signed appointment records before assigning either occupation."),
    6:("Henry V Steenberghe",U,ARCHIVE,1,U,ARCHIVE,"The Belgian note is printed. Searches with spaced and Dutch/French spelling variants do not identify a wartime match.",
       "Verify signed spelling, whether V is part of the surname, and a named Belgian institution or assignment."),
    7:("Ernest W Stees",U,ARCHIVE,1,CONF,DONE,STEES,
       "Check the commissioning order and original signed civilian work history; the report identifies no civilian employer."),
    8:("Thomas E Stefan",H,VERIFIED,1,H,VERIFIED,STEFAN+" "+STEFAN_DATES,
       "Find the transfer order and verify the education and Tavern dates from contemporary records."),
    9:("Michael J Stefancich",U,ARCHIVE,1,U,ARCHIVE,"Exact initialized Army comparison supplies no literal lead. Later namesakes do not establish a wartime career.",
       "Find signed spelling and early service or employer documents."),
    10:("Rino C Stefani",U,ARCHIVE,1,U,ARCHIVE,"Exact Army field comparison misses. The printed technician grade and variable surnames are not enough to identify an earlier employer.",
        "Check the original grade, service field and personnel history."),
    11:("John Stefen",U,ARCHIVE,1,U,ARCHIVE,"Spelling variants do not establish that any distinct Army namesake is this exact filing.",
        "Verify signed name variation and prior workplace or branch."),
    12:("George E Stefo",H,OCC,1,H,OCC,"The exact nonshared October 1942 Army card records the cooks category, not a workplace or military posting.",
        "Check a dated employment record and original posting orders."),
    13:("Charles L Stegman",U,ARCHIVE,1,U,ARCHIVE,"The exact Army comparison misses; later ranch and rodeo leads do not identify this wartime filer.",
        "Seek signed name and an independent wartime identifier before attributing earlier work."),
    14:("Golda I Stegner",PROB,PRE,1,PROB,PRE,GOLDA,
        "Find an original civilian OSS hiring or transfer record and any wartime employer before calling the older university job immediate."),
}
RANKS={37:"MAJ",8:"Capt",10:"T/4"}
PINS={41:("030242","316","name_agrees"),2:("021042","688","name_agrees"),
      3:("190341","170","name_agrees"),5:("210342","108","name_conflict"),12:("101042","226","name_agrees")}
MISSES={42,4,7,8,10,13}
SHARED={41,5}
PAD={7,8}
LITERAL={35:1,36:1,41:2,42:1,44:1,1:4,2:6,3:20,7:1,8:1,12:1}
OCC_KEY={2:("richard-j-steele",174),3:("robert-l-steele",171),12:("george-e-stefo",172)}
REFS={34:("vincent","vincent-oss","usgs","brown"),37:("princeton","crew"),39:("election",),
      43:("columbia","tny","francis-oss"),7:("board",),8:("stefan","times"),14:("umn-work","umn-student")}


def verify(db,archive):
    records=db.execute("""SELECT s.source_page,s.source_row_number,p.display_name,coalesce(s.rank_raw,''),
        coalesce(s.notes_raw,''),s.archive_location,s.source_record_id,p.person_id,p.identity_status,
        s.last_name,s.first_name,s.middle_name_or_initial,s.suffix,coalesce(s.serial_number_normalized,'')
        FROM source_records s JOIN person_source_links l USING(source_record_id)
        JOIN person_entities p USING(person_id) WHERE s.box_number=? ORDER BY 1,2""",(BOX,)).fetchall()
    assert [r[:6] for r in records]==[(445 if k>=32 else 446,k,v[0],RANKS.get(k,""),
        "Belgian" if k==6 else "","230/86/41/03") for k,v in ROWS.items()]
    assert len({r[7] for r in records})==len(records)==29
    assert all(r[8]==ROWS[r[1]][1] for r in records)
    planned,diag=plan(db,445,446,True)
    keys={r[6:8]:r[1] for r in records if r[6:8] in diag}
    assert set(keys.values()) == PINS.keys()|MISSES
    assert {r for k,r in keys.items() if diag[k]["shared_identifier"]}==SHARED
    assert {r for k,r in keys.items() if diag[k]["comparison_basis"]=="seven_digit_zero_padded_lead"}==PAD
    subset={n:[x for x in g if (x.source_record_id,x.person_id) in keys] for n,g in planned.items()}
    observed={}
    for card in _verified_scan(archive,{k:v for k,v in subset.items() if v},ARMY_BULK_SHA256)[0]:
        r=keys[card.source_record_id,card.person_id]
        assert r not in observed
        observed[r]=(card.entry_date_code,card.occupation_code,card.alignment,card.card_layout)
    assert observed=={r:(*pin,ENTRY) for r,pin in PINS.items()}
    name_results={}
    for offset in range(0,len(records),24):
        probes={r[1]:NameProbe(tuple(_tokens(" ".join(filter(None,r[9:13])))),r[13],True) for r in records[offset:offset+24]}
        name_results.update(scan_name_leads_bounded(archive,probes))
    assert not any(h.saturated for h in name_results.values())
    assert {k:len(h.leads) for k,h in name_results.items() if h.leads}==LITERAL
    for row,when in ((7,"031141"),(8,"100442")):
        assert name_results[row].leads[0].entry_code==when


def documents(old):
    idx,army,tech,codes=official()
    docs=[dict(index_doc(idx,P,445,32,BOX),locator="Printed p. 445, rows 32–46"),
          dict(index_doc(idx,P,446,1,BOX),key=P+"index-next",locator="Printed p. 446, rows 1–14; Belgian note retained"),
          dict(army,key=P+"army",locator="Complete bounded Box 741 name and protected-field comparisons; no protected values retained"),
          dict(tech,key=P+"tech",locator="PDF images 44–46: card dates and civilian-occupation fields")]
    for page in (171,172,174):
        docs.append(dict(codes,key=P+f"code{page}",stable_url=codes["stable_url"]+f"#page={page}",
                         locator=f"PDF physical p. {page}, broad NARA occupational categories"))
    for label,key in (("usgs","usgs-stearns-water-bearing-b910"),("princeton","princeton-stearns-memorial-b910"),
                      ("francis-oss","lithub-steegmuller-oss-b910"),("stefan","tirana-observatory-stefan-b911"),
                      ("times","tirana-times-stefan-b911"),("umn-work","umn-directory-1922-b911"),
                      ("umn-student","umn-address-book-1928-b911")):
        docs.append(dict(prior_item(old,"sources",key),key=P+label))
    for label,url,title,creator,repo,date,loc,quality in (
        ("board","https://digitalcollections.hoover.org/internal/media/dispatcher/331577/full#page=3",
         "Interim Report of the Board of Officers, North African Theater","Office of Strategic Services",
         "Hoover Institution Library & Archives","1944-06-29",
         "HIA-GOODFELLOW-4-A-9-13-4, physical image 3; personnel entry for Ernest W. Stees",A),
        ("vincent","https://adgeo.copernicus.org/articles/53/129/2020/","Reclaiming the memory of pioneer female geologists 1800–1929",
         "Aude Vincent","Advances in Geosciences","2020","Section 8: Norah Dowell Stearns; USGS Groundwater Division and bibliography",C),
        ("vincent-oss","https://trowelblazers.com/2020/10/26/norah-dowell-stearns/","Norah Dowell Stearns",
         "Aude Vincent","TrowelBlazers","2020-10-26","Closing career paragraph: tentative, undated transition and imprecise agency chronology",D),
        ("brown","https://library.brown.edu/theses/theses.php?advisorid=1413&task=search","Brown University thesis catalog",
         "Brown University Library","Brown University Library",None,"Norah E. Dowell entry, PhD 1916",B),
        ("crew","https://goprincetontigers.com/documents/download/2020/1/23/MLW_Crew_RecordBook2019_Letterwinners.pdf",
         "Princeton men's lightweight rowing letterwinners","Princeton University Athletics","Princeton University",None,
         "Listed as Philip O. Stearns ’40; independent Princeton class-year evidence",B),
        ("election","https://clerk.house.gov/member_info/electioninfo/1936election.pdf#page=25","Statistics of the Congressional Election of November 3, 1936",
         "Clerk of the U.S. House of Representatives","U.S. House of Representatives","1936",
         "Physical PDF p. 25, New York District 25; same name, not an OSS bridge",A),
        ("columbia","https://www.columbia.edu/cu/libraries/inside/projects/findingaids/scans/pdfs/42_STE-SY_02.pdf#page=1",
         "Francis Steegmuller papers: finding aid","Columbia University Libraries","Columbia University",None,
         "PDF image 1, biography, writing and magazine contributions",B),
        ("tny","https://www.newyorker.com/magazine/1935/03/16/friends-of-the-professor","Friends of the Professor",
         "Francis Steegmuller","The New Yorker","1935-03-16","Dated primary publication and writer byline; payroll and contract not established",C),
    ):
        docs.append(source(P+label,url,title,creator,repo,date,loc,quality))
    return docs


def roles(row):
    if row==7:
        return [
            result("pool","Replacement Pool in North Africa","Army officer awaiting assignment","military_assignment","confirmed",A,
                   "Recruitment to OSS reported for January 1944; pool arrival and transfer day unstated",EXPLICIT,
                   "The June 1944 Board report says Stees was recruited into OSS in January 1944 from the North Africa Replacement Pool.",
                   "This is his evidenced immediate military affiliation; it does not identify a civilian employer.",("board",),("army",),
                   end="1944-01",immediate=True),
            result("signal","Signal Corps","Signal Corps service; first lieutenant by Board review","military_assignment","high",A,
                   "Earlier service discussed in June 1944; exact appointment and posting dates unstated",EARLY,
                   "The Board identifies Stees as a Signal Corps first lieutenant and reports prior Signal Corps service.",
                   "The branch and rank are documented; a November 1941 enlisted-name lead does not independently date commissioning.",
                   ("board",),("army",)),
        ]
    if row==43:
        return [result("newyorker","The New Yorker","Published contributor","professional_affiliation","high",B,
                       "Byline on March 16, 1935; employment and duration not established",EARLY,
                       "The magazine published a March 1935 piece under Francis Steegmuller's byline. His papers identify him as a contributor.",
                       "The publication date establishes a prewar contribution, not staff employment, a contract or a last job.",
                       ("tny","columbia"),("francis-oss",))]
    if row==34:
        return [result("brown-org","Brown University","Doctoral student (qualified identity)","student","medium",B,
                       "PhD awarded in 1916; enrollment date unstated",EARLY,
                       "Brown lists Norah E. Dowell among its 1916 PhD recipients; Vincent links the degree to the later hydrogeologist.",
                       "Brown catalogs the degree under economics; the scholarly profile describes geography. Neither identifies Brown as an employer.",
                       ("brown","vincent"))]
    if row==37:
        return [result("brooks","The Brooks School","Preparatory student (reported)","student","medium",B,
                       "Before Princeton; school attendance and completion dates unstated",EARLY,
                       "The Princeton memorial says Stearns prepared at the Brooks School before attending Princeton.",
                       "An educational affiliation, not employment or the immediate OSS precursor.",("princeton",),("crew",))]
    if row==14:
        return [result("umn","University of Minnesota","Student listed in 1924–1925 (qualified identity)","student","medium",B,
                       "Listed in the 1924–1925 address book; enrollment span unstated",EARLY,
                       "A later university directory lists Golda I. Stegner as a student, after the earlier stenographer listing.",
                       "Being listed as a student does not show continuous employment or identify later work; the OSS filing match remains probable.",
                       ("umn-student",),("umn-work",))]
    if row==8:
        return [
            result("army-org","U.S. Army","Military intelligence school (reported)","military_assignment","high",C,
                   "Both biographies place Army training before OSS; school name and dates unstated",EARLY,
                   "The biographies report Stefan attended Army intelligence school before joining OSS.",
                   "No named school or first duty unit is established; the dates of his subsequent OSS appointment disagree.",
                   ("stefan","times"),("army",)),
            result("suffolk","Suffolk Law School","Law student (reported)","student","medium",C,
                   "Reported in his Boston period beginning in 1939; attendance and degree not independently dated",EARLY,
                   "The Tirana Times biography places Stefan at Suffolk Law School while he worked in Boston.",
                   "Education, not employment by Suffolk or evidence of law practice.",("times",),("stefan",)),
            result("marietta","Marietta College","College student (reported)","student","medium",C,
                   "Reported before Boston move in 1939; no original enrollment dates",EARLY,
                   "The Tirana Times biography reports Stefan attended Marietta College before moving to Boston.",
                   "The newspaper does not establish a degree or employment by the college.",("times",)),
        ]
    if row not in OCC_KEY:
        return []
    when=historical_entry_date(PINS[row][0])
    return [result("army-org","U.S. Army","Army intake; unit not established","military_assignment","high",A,
                   "Dated Army card; first posting and OSS appointment unstated",EARLY if row==3 else OPEN,
                   f"The exact nonshared Army card records intake on {when}.",
                   "The card dates intake, not work at any named employer or an OSS appointment.",("army","tech"),start=when)]


def revise(bundle,old):
    def edit(table,key,**changes):
        bundle[table].append(dict(prior_item(old,table,key),**changes))
    def links(*keys):
        return [dict(source_key=P+k,support_type="supports" if i==0 else "context_only") for i,k in enumerate(keys)]

    edit("affiliations","norah-stearns-usgs-b910",organization_key=P+"usgs-org",start_date=None,end_date=None,
         date_precision="In USGS Groundwater Division by 1924; work documented through publications; departure date unknown",
         research_notes=NORAH)
    edit("claims","affiliation-norah-stearns-usgs-b910",evidence_excerpt=None,
         evidence_paraphrase="Vincent dates Norah Dowell Stearns's USGS employment by 1924; her published work corroborates the research affiliation.",
         identity_match_assessment=NORAH,match_notes=NORAH,
         temporal_assessment="Documented earlier employment if the identity is correct; no departure or dated transfer to OSS is established.",
         sources=[dict(source_key=P+"vincent"),dict(source_key=P+"usgs"),dict(source_key=P+"vincent-oss",support_type="context_only")])
    edit("affiliations","philip-stearns-princeton-b910",organization_key=P+"princeton-org",immediate_pre_oss=False,
         pre_oss_temporal_basis=EARLY,date_precision="Princeton class of 1940; exact dates of later service not established",research_notes=PHILIP)
    edit("claims","student-philip-stearns-princeton-b910",claim_type="other_pre_oss_affiliation",
         claim_text="Philip O. Stearns graduated from Princeton in 1940 and later volunteered for OSS duty; Princeton is not classified as his employer.",
         evidence_excerpt=None,evidence_paraphrase="The Princeton memorial describes graduation with honors in art and archaeology and later wartime service.",
         temporal_assessment="The class year is 1940; no signed order or date rules out intervening work or service.",
         identity_match_assessment=PHILIP,match_notes=PHILIP,sources=links("princeton","crew"))
    for row,(key,n) in OCC_KEY.items():
        when=historical_entry_date(PINS[row][0])
        edit("affiliations",key+"-occupation-b911",relationship_type="unknown",end_date=None,pre_oss_temporal_basis=OPEN,
             date_precision=f"Category recorded at intake on {when}; dates of civilian work unknown",research_notes=ROWS[row][6])
        edit("claims","occupation-"+key+"-b911",evidence_excerpt=None,evidence_paraphrase=ROWS[row][6],
             temporal_assessment="Record date, not an employment end date or OSS appointment.",sources=links("army",f"code{n}","tech"))
    edit("affiliations","thomas-stefan-army-b911",organization_key=P+"army-org",role_title="U.S. Army service; later commissioned",
         end_date=None,date_precision="Army intake April 10, 1942; OSS entry reported in August or November 1943",research_notes=STEFAN_DATES)
    edit("claims","immediate-thomas-stefan-army-b911",evidence_excerpt=None,evidence_paraphrase=STEFAN+" "+STEFAN_DATES,
         temporal_assessment=STEFAN_DATES,sources=[dict(source_key=P+"stefan"),dict(source_key=P+"times"),
                                                 dict(source_key=P+"army",support_type="context_only")])
    edit("affiliations","thomas-stefan-arch-street-b911",organization_key=P+"tavern",end_date=None,
         date_precision="Named Boston restaurant before departure for the Army; no payroll or work-end date",
         research_notes="The named employer is supported by the historical interview-based account, not the Army occupation code.")
    edit("claims","last-civilian-thomas-stefan-arch-street-b911",evidence_excerpt=None,
         temporal_assessment="Strongly date-bounded as the last named civilian work before Army entry, not an exact departure date.",
         sources=links("stefan","times"))


def build(db,archive,started,completed):
    if datetime.fromisoformat(completed)<datetime.fromisoformat(started):
        raise ValueError("Review completion precedes start.")
    old=[load_old(f) for f in OLD]
    ids={"army-org":ARMY_ID,"usgs-org":"2f86ca96-907f-5ec1-9b5a-4549d30ab108",
         "princeton-org":"ad6bb38c-850a-50e4-b092-d33163c93875","brown-org":"dfc9e35b-88f9-593d-874e-01edd9a69d7a",
         "marietta":"b2daba73-c104-5053-8033-68d4319cedc6","newyorker":"d952a5bf-420f-5b7e-8c11-2bfa39fccfed",
         "signal":"37fe0e48-9745-5a0a-8e04-6be9bc7c5c91","tavern":"fb9de81d-66c4-5dfc-94f9-446d26401195",
         "umn":"a7d41a87-9f88-51a4-9eb3-fb8de0ce10a1"}
    orgs=[existing_org(db,P+k,oid) for k,oid in ids.items()]
    for k,n,typ,sector,country,note in (
        ("pool","North Africa Replacement Pool (U.S. Army)","military personnel pool","military",None,
         "Descriptive name from the Board report; specific unit identifier and site not established."),
        ("brooks","Brooks School","preparatory school","academia_and_research","United States","Educational attendance only."),
        ("suffolk","Suffolk Law School","law school","academia_and_research","United States","Name as used by the newspaper for the Boston law school."),
    ):
        orgs.append(dict(key=P+k,canonical_name=n,organization_type=typ,sector=sector,country=country,normalization_notes=note))
    cases={r:(name,BOX,prior,n,identity,status,None,note,f"Box {BOX}: {todo}",
              ("army",*REFS.get(r,()),*(("tech",f"code{OCC_KEY[r][1]}") if r in OCC_KEY else ())),roles(r))
           for r,(name,_,prior,n,identity,status,note,todo) in ROWS.items()}
    docs=documents(old)
    params=dict(prefix=P,reviewer="Before OSS Box 741: institution, Board report, Army and exact field checks",access_date=DATE)
    bundle=assemble(db,started,completed,[d for d in docs if d["key"]!=P+"index-next"],orgs,
                    {r:d for r,d in cases.items() if r>=32},page=445,**params)
    latter=assemble(db,started,completed,[dict(d,key=P+"index") for d in docs if d["key"]==P+"index-next"],[],
                   {r:d for r,d in cases.items() if r<32},page=446,**params)
    bundle["sources"].extend(dict(d,access_date=DATE) for d in docs if d["key"]==P+"index-next")
    for table in ("affiliations","claims","person_updates","research_attempts"):
        bundle[table].extend(latter[table])
    for row,u,a in zip(ROWS,bundle["person_updates"],bundle["research_attempts"],strict=True):
        page=445 if row>=32 else 446
        a.update(query_text=f'"{ROWS[row][0]}": printed p. {page} row {row}; bounded name/field scan and documentary sources as applicable.',
                 query_variant_type="box741_documentary_review",rejection_reasons=ROWS[row][6],
                 candidate_sources_rejected=int(row in {1,5,6,33,35,36,38,39,40,41,42,44,45,46}))
        u["archival_review_priority"],=db.execute("SELECT archival_review_priority FROM person_entities WHERE person_id=?",(u["person_id"],)).fetchone()
        if row==7:
            u.update(personnel_category="commissioned_army_officer",commissioned_officer=True)
        if row==14:
            # The directories were previously read; this pass checked the modern catalog route and chronology.
            a["sources_reviewed"]-=2
    for label,key in (("umn-work","umn-directory-1922-b911"),("umn-student","umn-address-book-1928-b911")):
        next(s for s in bundle["sources"] if s["key"]==P+label)["access_date"]=prior_item(old,"sources",key)["access_date"]
    revise(bundle,old)
    EvidenceBundle.model_validate(bundle)
    verify(db,archive)
    return bundle


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    for field,kind in (("database",Path),("army-zip",Path),("started",str),("completed",str),("output",Path)):
        parser.add_argument("--"+field,type=kind,required=field!="output",default=OUT if field=="output" else None)
    args=parser.parse_args()
    with closing(sqlite3.connect(args.database.resolve().as_uri()+"?mode=ro&immutable=1",uri=True)) as db:
        bundle=build(db,args.army_zip,args.started,args.completed)
    EvidenceBundle.model_validate(bundle)
    args.output.write_text(json.dumps(bundle,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
