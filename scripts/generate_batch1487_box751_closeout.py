"""Review Box 751 and verify the original Storrs career record before publication."""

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
from scripts.generate_batch1388_box652_closeout import EARLY, ENTRY, OPEN, RES
from scripts.generate_batch1433_box697_closeout import H, ID, OCC, POSS, U, load_old
from scripts.generate_batch1464_box728_closeout import prior_item

BOX, DATE, P = 751, "2026-12-07", "b1487-box751-"
OUT = ROOT / f"research/evidence-box751-closeout_batch-1487_{DATE}.json"
OLD = ("evidence-page451-franz-stone-to-william-stoppe-review_batch-921_2026-10-26.json",
       "evidence-page451-robert-storey-to-eli-strahinic-review_batch-922_2026-10-26.json",
       "evidence-page452-carl-strahle-to-william-j-strauss-review_batch-923_2026-10-26.json",
       "evidence-storrs-early-work_batch-1146_2026-11-30.json")
TEMP, PRE, CONFLICT = "needs_temporal_review","documented_prewar_employer_found","conflicting_sources"
STOREY = ("Contemporary court counsel and the legal institute biography identify the elder Dallas attorney. The Congressional Record "
          "documents earlier public offices. The two literal Army candidates have incompatible birth-year codes, and the 1960 named "
          "firm cannot identify the employer in the 1941 court record.")
HANS = ("The printed sergeant grade and Norwegian note match the military context of the institutional accounts. The Industrial Workers "
        "Museum gives December 1940 for travel and joining in Scotland. The Resistance Museum and the Ulstein historical society's "
        "account instead place his departure in August 1941, after the company's reported March 1941 formation. These accounts do not "
        "fix the individual enrollment date, and no OSS transfer order was found.")
STORRS = ("The original Yale obituary scan expands the distinctive middle name and directly identifies Army major and OSS service. "
          "The contemporary Oregon notice independently corroborates identity and wartime service; period business directories confirm "
          "the named firms, not his personal hire or departure dates.")
STRAHLE = ("The indexed captain's grade and exact initialized name agree with the original OSS awards table. The obituary independently "
           "describes OSS service and printing work in New York; the cemetery transcription agrees on name, grade and birth date. "
           "Neither the later same-name printing firm nor the work of another printer establishes this person's pre-OSS employer.")
STRAIT = ("The university history and the 1942 newspaper name the missionary. Sakhong uses the mission's original letters and distinguishes "
          "the June 1925 appointment, April 1926 arrival, end of the second term in 1940 and January 1941 departure from Hakha. "
          "The reported wartime chaplaincy does not establish the date or nature of his OSS relationship.")

# Name / prior identity, status and attempt number / resulting identity and status / assessment / follow-up.
ROWS = {
 451:{
  21:("David K Stookey",U,ARCHIVE,3,U,ID,"One April 1944 literal Army candidate lacks a protected or independent service bridge. The Foreign Service Journal's diplomat is Robert W. Stookey, not the David K. from its neighboring entry.","Compare signed full name, dated first posting and a documented workplace before adopting the literal record."),
  22:("Berthold J Stoos",U,ARCHIVE,3,POSS,ID,"The 1911 Chicago directory transcription gives the rare initialized name and a clerk's occupation, but does not name a firm or connect this individual to the OSS filing. It is a candidate only.","Inspect the original directory and signed jacket; confirm age and service context before attributing the earlier clerk role."),
  23:("William R Stoppe",H,OCC,3,H,OCC,"The nonshared exact card dates May 1943 Army intake. The residual unskilled bakery-products category names neither a bakery nor a work period.","Find the named employer, dates of work and first unit orders."),
  24:("Robert G Storey",H,PRE,1,H,PRE,STOREY,"Request the original duty orders and a 1940–41 Dallas Bar directory or law-firm register; the court appearance does not determine a payroll, final civilian date or immediate transfer."),
  25:("Hans Storhaug",H,ARCHIVE,1,H,TEMP,HANS,"Get the original 1941 individual accession or movement order and the purpose of the OSS dossier; obtain a dated work statement before assigning any civilian organization."),
  26:("Lee Storm",U,ARCHIVE,1,U,ARCHIVE,"The uninitialized name and literal Army check did not distinguish a reliable wartime workplace or posting. Other Storm and Storms results are not equivalents.","Request signed name, branch and first appointment paperwork; search occupational records once a second identifier is available."),
  27:("Eileen R Stormberg",U,ARCHIVE,1,U,ARCHIVE,"Exact initialized and variant searches did not recover corroborated service or earlier work for the unnumbered filing.","Recover signed full middle name, wartime appointment and prior employment statement."),
  28:("William H Stormont",U,ARCHIVE,1,U,ID,"A December 1942 Reserve card is a literal lead, not a protected match, active posting or proof of his last civilian work.","Find the signed name, Reserve call-up and a second independent marker before linking the record."),
  29:("Leroy W Storms",U,ARCHIVE,1,U,ARCHIVE,"The exact initialized and literal comparisons found no earlier role; other Storms records do not supply an identifier for this filing.","Use the signed middle name and wartime branch, then check a period work statement or directory."),
  30:("William W Storms",U,ARCHIVE,1,U,ID,"The six-digit printed field is outside the exact Army lane. The single June 1942 Reserve candidate is literal-only; it does not establish active service or a workplace.","Read the original protected field and first report-for-duty order; distinguish the similarly named Stormont filing."),
  31:("Cleveland H Storrs",H,PRE,2,H,PRE,STORRS,"Seek original recall and OSS entry orders and dated brokerage personnel records; the two advisory firms share a reported span, not an established sequence or last employer."),
  32:("Charles D Story",U,ARCHIVE,1,U,ID,"Two literal candidates include an April 1946 intake that is too late for pre-OSS history. The other card lacks a direct match.","Compare signed name and first dated unit; do not substitute Storrs or Storey names."),
  33:("Willard E Stott",H,OCC,1,H,OCC,"The exact nonshared field dates December 1941 Army intake. The general-farm worker category does not identify a farm or employer.","Find named agricultural work and dates, first unit and original OSS assignment orders."),
  34:("Bernard C Stough",H,OCC,3,H,OCC,"The exact Army match records a machinist category in January 1944. No shop, company, civilian job term or date of OSS entry is established.","Find employer or union records and a dated first posting from original paperwork."),
  35:("Charles Stout",U,ARCHIVE,1,U,ID,"Three literal Army candidates for the bare name lack corroborating person-level identifiers.","Recover signed full name and two independent markers before choosing any civilian or military record."),
  36:("David B Stout",U,ARCHIVE,1,U,ID,"The single July 1942 literal Army candidate does not verify the unnumbered dossier.","Compare signed middle name and posting locality or first unit with the earlier card before adopting the work category."),
  37:("Junius J Stout",U,ARCHIVE,1,U,ARCHIVE,"The initialized and literal searches did not locate a linked period workplace or service record. Other Junius Stout results lack a wartime bridge.","Obtain complete signed name and its location or occupational clues before checking institutional records."),
  38:("Robert Stout",U,ARCHIVE,1,U,ID,"Four literal Army leads cannot be resolved by the uninitialized name, including a substantially earlier cohort. No named work or transfer is assigned.","Obtain exact signed middle name, wartime branch or unit, and another independent discriminator."),
  39:("Ruth E Stout",U,ARCHIVE,1,U,ARCHIVE,"A same-name cemetery entry does not supply an independent wartime identity, employment or a documented place of work.","Verify signed full name and dated wartime personnel papers before comparing the external name lead."),
  40:("Cecil C Stovall","conflicting",CONFLICT,1,"conflicting",CONFLICT,"The exact protected field instead names Cecil O. Stovall. No literal Cecil C card resolved the discrepancy and no occupation is assigned.","Re-read the signed original field and corroborate the middle name and first unit before accepting or correcting a record."),
  41:("Dean M Stover",U,ARCHIVE,1,U,ARCHIVE,"No literal Army lead or period result bridged the signed identity to earlier employment. Do not transfer Harris Stover's evidence.","Obtain the full signed name and dated work or service history from this filing."),
  42:("Harris Stover",H,OCC,1,H,OCC,"The nonshared field agrees, with an additional middle initial on the July 1943 card. The school is unstated; the later Collins Radio patent is not pre-OSS employment.","Confirm the middle initial and seek a dated enrollment record and first unit or assignment."),
  43:("Deborah L Stowe",U,ARCHIVE,1,U,ARCHIVE,"The initialized index name could not be tied to a dated earlier employer or unit. Similar Stow and Stover references lack an identity bridge.","Use the signed original name and wartime hiring date to target period records."),
  44:("John L Stoyka",H,OCC,1,H,OCC,"The exact nonshared card and official OSS history establish this identity. The December 1942 teacher/instructor occupation code gives no named school, location or dates of instruction.","Locate the signed work and teaching statement and dated Army-to-OSS personnel action. Do not import differently initialized Stoyka biographies."),
  45:("Lelah M Strader",U,ARCHIVE,1,U,ID,"The one literal January 1944 intake has no matching protected field in the index and no independent appointment evidence.","Compare the signed name and first service assignment; look for a named civilian workplace only with corroboration."),
  46:("Eli Strahinic",U,ARCHIVE,1,U,ARCHIVE,"The printed name, spelling variants and the Army literal comparison did not yield an independent wartime role. Surname is not nationality evidence.","Get the original signed spelling and documented branch or nationality, then target period archives."),
 },
 452:{
  1:("Carl A Strahle",U,ARCHIVE,5,"confirmed",TEMP,STRAHLE,"Find a prewar New York trade or city directory entry with a signed full-name match and original Army posting dates. Do not backdate the 1979 corporate filing."),
  2:("David C Strain",H,OCC,3,H,OCC,"The nonshared exact Army card dates March 1941 intake. Its meatcutting category is not a butcher shop or packing company, and it supplies no civilian work dates.","Find earlier workplace details and first unit and appointment orders."),
  3:("Chester U Strait",H,PRE,3,H,PRE,STRAIT,"Compare American Baptist missionary file B.251 and reel FM-341 with Box 751 and the chaplain's personnel records. No direct civilian-to-OSS transition is inferred."),
 },
}
PINS={(451,23):("120543","802"),(451,33):("291241","316"),(451,34):("270144","475"),
      (451,42):("080743","992"),(451,44):("011242","032"),(452,2):("310341","558")}
LITERAL={(451,21):1,(451,23):1,(451,24):2,(451,28):1,(451,30):1,(451,32):2,(451,33):1,(451,34):1,
         (451,35):3,(451,36):1,(451,38):4,(451,44):1,(451,45):1,(452,2):1}
OCCUPATIONS={(451,23):("william-stoppe","b921","code-stoppe"),(451,33):("willard-e-stott","b922","code"),
             (451,34):("bernard-c-stough","b922","code"),(451,42):("harris-stover","b922","code"),
             (451,44):("john-l-stoyka","b922","code"),(452,2):("david-c-strain","b923","code")}
YALE="https://web.archive.org/web/20160303165128id_/http://mssa.library.yale.edu/obituary_record/1925_1952/1949-50.pdf#page=113"
SAKHONG="https://www.burmalibrary.org/docs08/In_Search_of_Chin_Identity.pdf"
AWARDS="https://www.archives.gov/files/research/jfk/releases/104-10165-10120.pdf"


def verify(db,archive):
    rows=db.execute("""SELECT s.source_page,s.source_row_number,p.display_name,coalesce(s.rank_raw,''),coalesce(s.notes_raw,''),
        s.archive_location,s.source_record_id,p.person_id,p.identity_status,s.last_name,s.first_name,
        s.middle_name_or_initial,s.suffix,coalesce(s.serial_number_normalized,'')
        FROM source_records s JOIN person_source_links l USING(source_record_id) JOIN person_entities p USING(person_id)
        WHERE s.box_number=? ORDER BY 1,2""",(BOX,)).fetchall()
    ranks={(451,25):"SGT",(452,1):"Capt"}
    assert len(rows)==len({x[7] for x in rows})==29
    assert [x[:6] for x in rows]==[(pg,r,v[0],ranks.get((pg,r),""),"Norwegi" if (pg,r)==(451,25) else "","230/86/41/05")
                                   for pg,band in ROWS.items() for r,v in band.items()]
    assert all(x[8]==ROWS[x[0]][x[1]][1] for x in rows)
    assert db.execute("SELECT box_number FROM source_records WHERE source_page=452 AND source_row_number=4").fetchone()==(736,)
    plans,diag=plan(db,451,452,True)
    keys={x[6:8]:x[:2] for x in rows}
    assert {keys[k] for k in diag if k in keys}==PINS.keys()|{(451,40),(452,1)}
    assert all(not d["shared_identifier"] and d["comparison_basis"]==
               ("seven_digit_zero_padded_lead" if keys[k]==(452,1) else "exact_eight_digit") for k,d in diag.items() if k in keys)
    selected={n:[v for v in group if (v.source_record_id,v.person_id) in keys] for n,group in plans.items()}
    found={}
    for c in _verified_scan(archive,{k:v for k,v in selected.items() if v},ARMY_BULK_SHA256)[0]:
        r=keys[c.source_record_id,c.person_id]
        assert r not in found
        found[r]=(c.entry_date_code,c.occupation_code,c.alignment,c.card_layout)
    assert found=={**{r:(*pair,"name_agrees",ENTRY) for r,pair in PINS.items()},(451,40):("081242","427","middle_disagreement",ENTRY)}
    hits={}
    for start in range(0,len(rows),24):
        hits.update(scan_name_leads_bounded(archive,{x[:2]:NameProbe(tuple(_tokens(" ".join(filter(None,x[9:13])))),x[13],True)
                                                    for x in rows[start:start+24]}))
    assert not any(v.saturated for v in hits.values())
    assert {k:len(v.leads) for k,v in hits.items() if v.leads}==LITERAL
    assert all(hits[k].leads[0].card_layout==RES for k in ((451,28),(451,30)))


def documents(old,page,p):
    idx,army,tech,_=official()
    block="Printed p. 451 rows 21–46" if page==451 else "Printed p. 452 rows 1–3"
    docs=[dict(index_doc(idx,p,page,min(ROWS[page]),BOX),locator=block),
          dict(army,key=p+"army",locator="Box 751 exact, padded and literal comparisons; protected fields omitted"),
          dict(tech,key=p+"tech",locator="PDF images 44–46; Army intake date, card type and civilian occupation fields")]
    inherited={451:{"code":"army-codes-b922","code-stoppe":"army-codes-b921","court":"usreports-robert-storey-b922",
                    "law":"cail-robert-storey-b922","smu":"smu-robert-storey-b922","nia":"nia-hans-storhaug-b922",
                    "press":"b1146-storrs-early-press","stoyka":"nps-john-stoyka-b922"},
               452:{"code":"army-codes-b923","ccu":"ccu-chester-strait-b923","bend":"oregon-news-chester-strait-b923"}}
    for k,v in inherited[page].items():
        d=prior_item(old,"sources",v)
        docs.append(dict(d,key=p+k,stable_url=d["stable_url"]+("#page=24" if k=="court" else "")))
    more={451:(
      ("yale",YALE,"Obituary Record of Graduates of the Undergraduate Schools Deceased During the Year Ending July 1, 1950",
       "Yale University","Bulletin of Yale University; Wayback capture of Yale Manuscripts and Archives scan","1951-01-01",
       "Series 47 no. 1, obituary record 109, printed pp. 111–112, PDF images 112–113; career paragraph visually verified",B),
      ("rand41","https://fraser.stlouisfed.org/files/docs/publications/rmbd/rmbd_194103_12_investmentbankersassoc.pdf#page=14",
       "Rand McNally Bankers Directory, First 1941 Edition: Investment Bankers Association and Stock Exchange Members",None,
       "Rand McNally / FRASER, Federal Reserve Bank of St. Louis","1941","PDF image 14; Fuller, Rodney & Co. and Shearson, Hammill & Co. separately listed",C),
      ("rand39","https://fraser.stlouisfed.org/files/docs/publications/rmbd/rmbd_1939final_10_investmentbankersassociation.pdf#page=14",
       "Rand McNally Bankers Directory, Final 1939 Edition: Investment Bankers Association",None,"Rand McNally / FRASER","1939",
       "PDF image 14; Fuller, Rodney & Redmond listing",C),
      ("rand32","https://fraser.stlouisfed.org/files/docs/publications/rmbd/rmbd_193207_11_localstockexchangefirms.pdf#page=3",
       "Rand McNally Bankers Directory, July 1932: Local Stock Exchange Firms",None,"Rand McNally / FRASER","1932-07",
       "PDF image 3; Smith, Graham & Rockwell listing",C),
      ("senate","https://www.govinfo.gov/content/pkg/GPO-CRECB-1960-pt3/pdf/GPO-CRECB-1960-pt3-1.pdf#page=60",
       "Congressional Record, Senate, February 17, 1960",None,"U.S. Government Publishing Office","1960-02-17",
       "Printed p. 2768, profile of Robert Gerald Storey; Texas office, regency, Dallas board and later named law firm",A),
      ("regents","https://www.utsystem.edu/board-of-regents/former-regents","Former Regents",None,"The University of Texas System",None,
       "Robert Gerald Storey listing; January 1924 through April 1929",A),
      ("cail2016","https://www.cailaw.org/other-programs/events/2016/nuremberg.html","The Nuremberg Trials: 70 Years Later",None,
       "The Center for American and International Law","2016","About Robert G. Storey; elder Dallas lawyer, 1921–23 attorney general role and both wartime services",B),
      ("norway-museum","https://www.forsvarshistoriskmuseum.no/utstillinger/fredagsforum-hans-kyllingen-storhaug",
       "Fredagsforum: Hans ‘Kyllingen’ Storhaug",None,"Norges Hjemmefrontmuseum",None,"Event note gives August 1941 travel; confirms earlier Norwegian service",B),
      ("ulstein","https://ulsteinhistorielag.no/personer/mann/flogut-med-krigsinnsats-og-lokalt-engasjement/",
       "Fløgut med krigsinnsats og lokalt engasjement",None,"Ulstein Historielag",None,
       "August 1941 departure account, explicitly names Storhaug with the group; not the individual enlistment order",C),
      ("formation","https://snl.no/Kompani_Linge","Kompani Linge",None,"Store norske leksikon",None,
       "History section; formal organization in March 1941, not date of individual accession",C),
      ("stoos","https://ldsgenealogy.com/IL/books/The-Lakeside-annual-directory-of-the-city-of-Chicago-1911-part-1193.htm",
       "The Lakeside annual directory of the city of Chicago, 1911",None,"Lakeside directory; transcription hosted by LDS Genealogy","1911",
       "Part 1193, Stoos entry; candidate clerk only, no named employer",D),
      ("foreign","https://afsa.org/sites/default/files/fsj-1947-02-february_0.pdf#page=34","The Foreign Service Journal, February 1947",
       None,"American Foreign Service Association","1947-02","Printed p. 34, Robert W. Stookey; a different surname belongs to the David K. entry",C),
      ("patent","https://patents.google.com/patent/US3400397A/en","United States Patent 3,400,397",None,"U.S. Patent Office; facsimile on Google Patents",
       "1968-09-03","Title page; later Harris A. Stover candidate, not prewar employer evidence",A),
    ),452:(
      ("award",AWARDS+"#page=146","OSS awards and decorations board records", "Office of Strategic Services","National Archives and Records Administration","1945",
       "Release 104-10165-10120, PDF images 137 and 146, internal pp. 53 and 44; name and captain's grade in the R&D branch",A),
      ("obit","https://www.legacy.com/us/obituaries/tucson/name/carl-strahle-obituary?id=25799592","Carl A. Strahle obituary",None,
       "Arizona Daily Star, via Legacy","2006","Biographical paragraph; early printing work and wartime Army OSS, no company or start date",C),
      ("cemetery","https://www.interment.net/data/us/ny/suffolk/national/records-sti-str.htm","Long Island National Cemetery burial register (Sti–Str)",None,
       "U.S. veterans burial data; transcription at Interment.net",None,"Carl A. Strahle entry; Army captain and dates agree with obituary",D),
      ("fec","https://www.fec.gov/files/legal/murs/940.pdf#page=113","Federal Election Commission, matter 940",None,
       "Federal Election Commission","1979","PDF image 113, 1979 payment record to named printing business; no pre-OSS employment shown",A),
      ("sakhong",SAKHONG+"#page=196","In Search of Chin Identity: A Study in Religion, Politics and Ethnic Identity in Burma",
       "Lian H. Sakhong","NIAS Press; Online Burma/Myanmar Library copy","2003",
       "Printed pp. 171–172, 185 and 264; PDF images 196–197, 210 and 289; quotes mission correspondence FM-259, FM-303 and FM-341",C),
      ("bend13","https://oregonnews.uoregon.edu/lccn/sn90051770/1942-05-13/ed-1/seq-1/","The Bend Bulletin, May 13, 1942",None,
       "The Bend Bulletin / Historic Oregon Newspapers","1942-05-13","Image 1; reports Strait's address to the Oregon Baptist convention",C),
    )}
    docs.extend(source(p+k,url,title,author,publisher,date,loc,q) for k,url,title,author,publisher,date,loc,q in more[page])
    return docs


D = "D_correlative_or_secondary"
STORRS_ROLES=(
    ("smith","Smith, Graham & Rockwell","Partner","self_employment","1932","1934","rand32"),
    ("graham","Graham & Company","Partner","self_employment","1934","1937",None),
    ("redmond","Fuller, Rodney & Redmond","Broker","employment","1937","1939","rand39"),
    ("fuller","Fuller, Rodney & Company","Investment advisory department manager","employment",None,None,"rand41"),
    ("shearson","Shearson, Hammill & Company","Investment advisory department manager","employment",None,None,"rand41"),
)


def organizations(db,old,pg,p):
    exists={451:{"army-org":ARMY_ID,"norway":"d15c4cdb-f670-546e-8003-72ceebf301f8"},
            452:{"army-org":ARMY_ID,"umn":"a7d41a87-9f88-51a4-9eb3-fb8de0ce10a1"}}
    orgs=[existing_org(db,p+k,oid) for k,oid in exists[pg].items()]
    if pg==451:
        inherited=("norwegian-independent-company-1-b922",*(f"b1146-storrs-early-{k}" for k in ("oil","investments","board")))
        for k,n,typ,sector,city,region in (
            ("texas-law","Office of the Attorney General of Texas","state law office","state_or_local_government","Austin","Texas"),
            ("dallas-parks","Dallas Park Board","municipal board","state_or_local_government","Dallas","Texas"),
            ("texas-regents","Board of Regents, University of Texas","public university governing board","academia_and_research","Austin","Texas"),
            *((k,n,"investment firm","finance_and_banking",None,None) for k,n,*_ in STORRS_ROLES),
        ):
            orgs.append(dict(key=p+k,canonical_name=n,historical_name=n,organization_type=typ,sector=sector,
                             city=city,state_or_region=region,country="United States",
                             normalization_notes="Period organization as named; no successor, merger or personal payroll status inferred."))
    else:
        inherited=("american-baptist-foreign-mission-society-b923",)
        orgs.append(dict(key=p+"baptist-school",canonical_name="Berkeley Baptist Divinity School",historical_name="Berkeley Baptist Divinity School",
                         organization_type="divinity school",sector="academia_and_research",city="Berkeley",state_or_region="California",
                         country="United States",normalization_notes="Historical school name; not the University of California, Berkeley."))
    orgs.extend(prior_item(old,"organizations",k) for k in inherited)
    return orgs


def roles(pg,r):
    if (pg,r) in ((451,33),(452,2)):
        date=historical_entry_date(PINS[pg,r][0])
        return [result("army-org","U.S. Army","Army intake; first posting not established","military_assignment","high",A,
                       "Army intake predates OSS formation",EARLY,f"The exact matched Army record dates intake to {date}.",
                       "This is not an individual posting order or a civilian job end date. No immediate assignment is asserted.",("army","tech"),start=date)]
    if (pg,r)==(451,24):
        return [result("texas-law","assistant attorney general of Texas","Assistant attorney general for criminal appeals","government_assignment","high",A,
                       "1921–1923, year precision",EARLY,"Storey's former Texas appeals post is recorded in the Congressional Record and the law institute's biography.",
                       "This earlier public role is not his last civilian legal practice or immediate OSS predecessor.",("senate","cail2016"),start="1921",end="1923"),
                result("dallas-parks","park board, city of Dallas","Board president","government_assignment","high",A,
                       "1938–1941, year precision",EARLY,"The Congressional Record identifies him as president of the Dallas Park Board in 1938–1941.",
                       "A civic office is not the law firm's payroll or evidence of exclusive employment; appointment dates are not given.",("senate",),("court",),start="1938",end="1941"),
                result("texas-regents","regent, University of Texas","Regent","professional_affiliation","high",A,
                       "Began 1924; the institutional register ends April 1929 while a congressional biography gives 1930",EARLY,
                       "The university register and the Congressional Record agree on the role and first year but disagree about the end of the term.",
                       "Both sources are retained. No precise end date or professorship is inferred; service on a governing board is not teaching or evidence of a paid university job.",
                       ("regents","senate"),start="1924")]
    if (pg,r)==(451,25):
        return [result("norway","Norwegian forces","Soldier in the Norwegian Army in 1940","military_assignment","high",B,
                       "April 1940 service reported; regiment not established here",EARLY,
                       "The Norwegian museum accounts identify Storhaug in Norwegian military service in April 1940.",
                       "This role predates OSS. Neither source establishes an exact original accession, employer or later OSS posting.",("nia","norway-museum"),start="1940-04")]
    if (pg,r)==(451,31):
        records=[]
        for k,n,title,kind,start,end,directory in STORRS_ROLES:
            span=f"{start}–{end}, year precision in Yale's obituary" if start else "Named in a shared 1940–1941 span; individual firm dates not given"
            why=("This historical partnership is named only by the obituary; no successor or other Graham firm is inferred." if not directory else
                 "Period directory corroborates the firm as a distinct organization. It does not establish Storrs's personal hire, departure or payroll dates.")
            if start is None:
                why+=" The order and any overlap between the two advisory firms are not established."
            records.append(result(k,n,title,kind,"high",B,span,EARLY,
                f"The original Yale alumni bulletin records Storrs as {title.lower()} at {n} within the reported period.",
                why+" No immediate or last-civilian designation is assigned.",("yale",), ("press",*((directory,) if directory else ())),
                start=start,end=end,field="named" if kind=="employment" else None))
        return records
    if (pg,r)==(452,1):
        return [result(None,None,"Reported early printing work in New York","employment","medium",C,
                       "Reported as early in his career; exact work and Army dates unstated",OPEN,
                       "Strahle's obituary describes early printing work in New York without giving the firm's name, exact role or dates.",
                       "The contemporary OSS record verifies the identity, not the printing employer. A same-name company in an unrelated 1979 filing is not backdated.",
                       ("obit",),("award","cemetery"),field="unnamed",location=(None,"New York","United States"))]
    if (pg,r)==(452,3):
        return [result("umn","University of Minnesota","Undergraduate student","student","medium",C,
                       "B.A. reported in 1923; exact enrollment dates not established",EARLY,
                       "Sakhong's researched biography reports a University of Minnesota B.A. in 1923.",
                       "This is education, not university employment, and is not his final pre-OSS affiliation.",("sakhong",),("ccu",),end="1923"),
                result("baptist-school","Berkeley Baptist Divinity School","Divinity and theology student","student","medium",C,
                       "Degrees reported in 1925, 1932 and 1933; two later degrees during furlough",EARLY,
                       "Sakhong reports divinity and theology degrees at the Baptist Divinity School, including doctoral work during furlough.",
                       "The dates establish study milestones, not uninterrupted enrollment or institutional employment.",("sakhong",),end="1933"),
                result("army-org","army","Reported wartime chaplain","military_assignment","medium",C,
                       "World War II; commission and posting dates not established",OPEN,
                       "Sakhong reports that Strait served as an Army chaplain during the war.",
                       "No original chaplain's appointment or direct link to an earlier pre-OSS posting was found.",("sakhong",),("bend13",))]
    return []


def build(db,archive,started,completed):
    if datetime.fromisoformat(completed)<datetime.fromisoformat(started):
        raise ValueError("Review completion precedes start.")
    verify(db,archive)
    old=[load_old(f) for f in OLD]
    merged={}
    for pg,rows in ROWS.items():
        p=f"{P}p{pg}-"
        refs={21:("foreign",),22:("stoos",),24:("court","law","smu","senate","regents","cail2016"),
              25:("nia","norway-museum","ulstein","formation"),31:("yale","press","rand32","rand39","rand41"),
              42:("patent",),44:("stoyka",)} if pg==451 else {1:("award","obit","cemetery","fec"),3:("ccu","bend","bend13","sakhong")}
        variants={(451,24):["Robert Gerald Storey","R. G. Storey"],(451,31):["Cleveland Hitchcock Storrs"],
                  (452,3):["Chester U. Strait"]}
        cases={r:(v[0],BOX,v[2],v[3],v[4],v[5],variants.get((pg,r)),v[6],f"Box 751: {v[7]}",
                  ("army",*refs.get(r,()),*(("tech",OCCUPATIONS[pg,r][2]) if (pg,r) in OCCUPATIONS else ())),roles(pg,r))
               for r,v in rows.items()}
        b=assemble(db,started,completed,documents(old,pg,p),organizations(db,old,pg,p),cases,prefix=p,page=pg,access_date=DATE,
                   reviewer="Before OSS Box 751: original sources, dated work and conflicting military chronology")

        def edit(table,key,**updates):
            b[table].append(dict(prior_item(old,table,key),**updates))

        def cite(*keys,context=(),contradicts=()):
            return [dict(source_key=p+k) for k in keys]+[dict(source_key=p+k,support_type="context_only") for k in context]+[
                    dict(source_key=p+k,support_type="contradicts") for k in contradicts]

        for d in b["sources"]:
            if d["key"] in {p+"code",p+"code-stoppe"}:
                d["access_date"]="2026-10-26"
        for (page,r),(stem,batch,code) in OCCUPATIONS.items():
            if page!=pg:
                continue
            day=historical_entry_date(PINS[pg,r][0])
            timing=f"{day} dates Army intake, not the end of civilian work, enrollment or an OSS transfer."
            edit("affiliations",f"{stem}-occupation-{batch}",relationship_type="student" if r==42 else "unknown",
                 end_date=None,pre_oss_temporal_basis=OPEN,date_precision=f"Recorded at Army intake on {day}; personal dates unstated",research_notes=timing)
            edit("claims",f"occupation-{stem}-{batch}",evidence_excerpt=None,temporal_assessment=timing,sources=cite("army",code,context=("tech",)))
        if pg==451:
            edit("affiliations","robert-storey-dallas-law-b922",research_notes=STOREY)
            edit("claims","last-civilian-robert-storey-b922",evidence_excerpt=None,match_notes=STOREY,
                 sources=cite("court",context=("smu","cail2016","senate")))
            edit("affiliations","hans-storhaug-nic1-b922",start_date=None,date_precision="Service in 1941 established; disputed accession date",research_notes=HANS)
            edit("claims","prewar-hans-storhaug-nic1-b922",claim_text="Hans Storhaug served in Norwegian Independent Company 1 in 1941; the exact accession date is disputed.",
                 evidence_excerpt=None,evidence_paraphrase=HANS,temporal_assessment=HANS,match_notes=HANS,
                 sources=cite("nia","norway-museum",context=("ulstein","formation")))
            pid=b["person_updates"][list(rows).index(25)]["person_id"]
            b["claims"].append(dict(key=p+"storhaug-date-conflict",person_id=pid,affiliation_key="hans-storhaug-nic1-b922",
                claim_type="other_pre_oss_affiliation",claim_text="Sources disagree about Storhaug's travel to join the Norwegian unit.",
                evidence_paraphrase=HANS,identity_match_assessment="The disagreement concerns chronology, not the identity of the indexed Norwegian sergeant.",
                temporal_assessment="Supported 1941 unit affiliation remains distinct from the disputed month of arrival or enlistment.",
                source_quality=B,claim_confidence="conflicting",publication_status="conflicting",match_notes=HANS,
                sources=cite("nia",context=("formation",),contradicts=("norway-museum","ulstein"))))
            for k in ("oil","investments","board"):
                aff=f"b1146-storrs-early-{k}-aff"
                claim=f"b1146-storrs-early-{k}-claim"
                edit("affiliations",aff,claim_confidence="high",publication_status="published")
                edit("claims",claim,claim_confidence="high",publication_status="published",identity_match_assessment=STORRS,
                     match_notes=STORRS,sources=cite("yale",context=("index","press")))
        else:
            edit("affiliations","chester-strait-baptist-mission-b923",start_date="1925-06-02",
                 date_precision="Appointment June 2, 1925; reached Hakha April 5, 1926; second term closed 1940; left January 3, 1941",
                 research_notes=STRAIT)
            edit("claims","prewar-chester-strait-b923",evidence_excerpt=None,identity_match_assessment=STRAIT,match_notes=STRAIT,
                 temporal_assessment=STRAIT,sources=cite("sakhong","ccu",context=("bend","bend13")))
            pid=b["person_updates"][list(rows).index(1)]["person_id"]
            b["claims"].append(dict(key=p+"identity-carl-strahle",person_id=pid,claim_type="identity",
                claim_text="The indexed Captain Carl A Strahle is confirmed by the original OSS awards records.",
                evidence_paraphrase="The award-review pages identify Captain Carl A. Strahle in the OSS Research and Development Branch.",
                identity_match_assessment=STRAHLE,temporal_assessment="The awards record documents wartime identity, not the date of commissioning or prior civilian employment.",
                source_quality=A,claim_confidence="confirmed",publication_status="published",match_notes=STRAHLE,
                sources=cite("index","award",context=("obit","cemetery"))))
        for r,u,a in zip(rows,b["person_updates"],b["research_attempts"],strict=True):
            v=rows[r]
            u["archival_review_priority"],=db.execute("SELECT archival_review_priority FROM person_entities WHERE person_id=?",(u["person_id"],)).fetchone()
            a.update(query_text=f'"{v[0]}": printed p. {pg} row {r}; protected and literal Army comparison when available; named wartime and earlier-work records.',
                     query_variant_type="box751_documentary_review",rejection_reasons=v[6],
                     candidate_sources_rejected=int((pg==451 and r in {21,22,24,26,28,29,30,32,35,36,38,39,40,42,44,45,46}) or (pg,r)==(452,1)))
        for k,v in b.items():
            if isinstance(v,list):
                merged.setdefault(k,[]).extend(v)
            else:
                merged[k]=v
    merged["bundle_version"]=P+"v1"
    EvidenceBundle.model_validate(merged)
    return merged


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    for field,kind in (("database",Path),("army-zip",Path),("started",str),("completed",str),("output",Path)):
        parser.add_argument("--"+field,type=kind,required=field!="output",default=OUT if field=="output" else None)
    args=parser.parse_args()
    with closing(sqlite3.connect(args.database.resolve().as_uri()+"?mode=ro&immutable=1",uri=True)) as db:
        bundle=build(db,args.army_zip,args.started,args.completed)
    args.output.write_text(json.dumps(bundle,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
